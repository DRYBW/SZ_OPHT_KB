#!/usr/bin/env python3
"""Render an EyeKB annotation-evidence report from one result directory.

The renderer is deliberately narrow: it reads a result directory (never
writes to it), merges the structured evidence JSON with the evaluation CSV by
cluster, draws every figure from those records, and writes one self-contained
English HTML file.  Nothing is fetched from the network and no value is
invented: a field that was not supplied is rendered as "Not available" and a
warning is printed.

Usage
-----
    python render_eyekb_report.py --result-dir results/CX04_cowan_fovea \
        --out report.html [--strict] [--dataset-id CX04_cowan_fovea]

Exit codes
----------
    0  report written, no blocking problem
    2  required input structure missing (always fatal)
    3  --strict only: CJK / full-width characters or disallowed vocabulary
       found in the rendered document, or a required field was missing
"""

from __future__ import annotations

import argparse
import base64
import csv
import hashlib
import io
import json
import re
import sys
from collections import Counter, OrderedDict
from datetime import datetime, timezone
from html import escape as _esc
from html import unescape
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape
from markupsafe import Markup

VERSION = "1.0.0"
NA = "Not available"
HERE = Path(__file__).resolve().parent
TEMPLATE_DIR = HERE / "templates"
SCHEMA_PATH = HERE / "schema.json"

GRADE_ORDER = ["evidence_consistent", "mixed_or_insufficient", "needs_review"]
GRADE_LABELS = {
    "evidence_consistent": "Evidence consistent",
    "mixed_or_insufficient": "Mixed or insufficient evidence",
    "needs_review": "Needs review",
}
VERDICT_ORDER = ["C", "R", "D", "N", "M"]
VERDICT_LABELS = {
    "C": "Concordance",
    "R": "Related annotation",
    "D": "Discordance",
    "N": "Reference out of domain (not a verdict on the cluster)",
    "M": "Mixed or insufficient evidence",
}
VERDICT_COLORS = {"C": "#2f6f98", "R": "#9c7621", "D": "#b34259",
                  "N": "#5c6e9b", "M": "#687687"}
# [MODE-SPLIT 2026-11-16] no reference annotation supplied -> neutral, never a comparison colour
VERDICT_COLOR_ABSENT = "#9aa4ab"

def vcolor(c):
    return VERDICT_COLORS.get(c.get("verdict"), VERDICT_COLOR_ABSENT)

def vtext(c):
    return c.get("verdict") or "no reference"
GRADE_COLORS = {
    "evidence_consistent": "#304c65",
    "mixed_or_insufficient": "#879db2",
    "needs_review": "#c5cfd9",
}
INK = "#263d52"
MUTED = "#52687c"
LINE = "#dbe3e9"

# [TWO-CHANNEL 2026-12-08] Provenance grades for the reference annotation used in the comparison.
# Order matters: it is the display order, worst last.
PROVENANCE_LEVELS = ["clean", "partial", "selfeval", "unknown"]
PROVENANCE_LABELS = {
    "clean": "Reference shares no donor with this dataset",
    "partial": "Reference shares donors, but an isolated reference was rendered and read",
    "selfeval": "Reference and dataset share all donors: no independent reading exists",
    "unknown": "Provenance not stated by the result directory",
}
PROVENANCE_COLORS = {"clean": "#2f6f98", "partial": "#9c7621",
                     "selfeval": "#b34259", "unknown": "#687687"}
# Short forms for the per-cluster panel: the long label stays in the cover strip.
PROVENANCE_CHIP = {"clean": "CLEAN", "partial": "PARTIAL",
                   "selfeval": "SELF-EVAL", "unknown": "UNKNOWN"}
PROVENANCE_SHORT = {
    "clean": "shares no donor",
    "partial": "isolated reference read",
    "selfeval": "shares all donors",
    "unknown": "not stated",
}

CJK_RE = re.compile(
    "[\u2e80-\u2eff\u3000-\u303f\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff"
    "\uf900-\ufaff\ufe30-\ufe4f\uff00-\uffef\U00020000-\U0002ffff]"
)


# --------------------------------------------------------------------------
# small helpers
# --------------------------------------------------------------------------
def e(value) -> str:
    """Escape a value for HTML text and attribute context."""
    return _esc("" if value is None else str(value), quote=True)


def is_empty(value) -> bool:
    if value is None:
        return True
    if isinstance(value, str) and not value.strip():
        return True
    return False


def dig(obj, dotted, default=None):
    """Read a dotted path; empty strings, empty dicts and None are 'absent'."""
    cur = obj
    for key in dotted.split("."):
        if isinstance(cur, dict) and key in cur:
            cur = cur[key]
        elif isinstance(cur, list) and key.isdigit() and int(key) < len(cur):
            cur = cur[int(key)]
        else:
            return default
    return default if is_empty(cur) else cur


def num(value) -> str:
    """Thousands-separated integer, or 'Not available'."""
    if value is None:
        return NA
    try:
        return f"{int(round(float(value))):,}"
    except (TypeError, ValueError):
        return NA


def g(value) -> str:
    """Compact decimal (6 significant digits, trailing zeros removed)."""
    if value is None:
        return NA
    try:
        f = float(value)
    except (TypeError, ValueError):
        return NA
    if f == int(f):
        return str(int(f))
    return f"{f:.6g}"


def pct(value) -> str:
    return f"{g(value)}%" if value is not None else NA


def one_dec(value) -> str:
    if value is None:
        return NA
    return f"{float(value):.1f}"


def join_and(items) -> str:
    items = [str(i) for i in items]
    if not items:
        return NA
    if len(items) == 1:
        return items[0]
    if len(items) == 2:
        return f"{items[0]} and {items[1]}"
    return ", ".join(items[:-1]) + " and " + items[-1]


def code(value) -> Markup:
    """Escaped inline code element (for identifiers taken from the data)."""
    return Markup(f"<code>{e(value)}</code>")


def sha256_file(path: Path) -> str:
    path = Path(path)
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def natural_key(text):
    return [int(p) if p.isdigit() else p.lower() for p in re.split(r"(\d+)", str(text))]


# --------------------------------------------------------------------------
# inputs
# --------------------------------------------------------------------------
def load_json(path):
    path = Path(path)
    with path.open(encoding="utf-8") as fh:
        return json.load(fh)


def load_csv_rows(path):
    path = Path(path)
    with path.open(encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        rows = list(reader)
        return reader.fieldnames or [], rows


def find_asset(result_dir: Path, stem: str, exts=("png", "jpg", "jpeg")):
    """First existing figures/<stem>.<ext>; returns (path, tried names)."""
    tried = [f"figures/{stem}.{ext}" for ext in exts]
    for ext in exts:
        candidate = result_dir / "figures" / f"{stem}.{ext}"
        if candidate.is_file():
            return candidate, tried
    return None, tried


class ImagePayload:
    """Base64 data URI plus intrinsic size, or None when unavailable."""

    def __init__(self, data_uri: str, width: int, height: int, source: str, path: Path | None = None):
        self.src = data_uri
        self.width = width
        self.height = height
        self.source = source
        self.path = path
        self.bytes = path.stat().st_size if path and path.is_file() else None
        self.sha256 = sha256_file(path) if path and path.is_file() else None

    @staticmethod
    def from_pil(im, source: str, path: Path | None = None) -> "ImagePayload":
        buf = io.BytesIO()
        im.save(buf, format="PNG", optimize=True)
        payload = base64.b64encode(buf.getvalue()).decode("ascii")
        return ImagePayload(f"data:image/png;base64,{payload}", im.width, im.height, source, path)


def _trim_blank(im, pad: int = 6):
    """Trim uniform white margins so the embedded figure carries no dead space."""
    from PIL import ImageChops

    gray = im.convert("L")
    diff = ImageChops.difference(gray, gray.point(lambda p: 255))
    bbox = diff.getbbox()
    if not bbox:
        return im
    left, top, right, bottom = bbox
    return im.crop(
        (
            max(0, left - pad),
            max(0, top - pad),
            min(im.width, right + pad),
            min(im.height, bottom + pad),
        )
    )


def _split_stacked(im):
    """Split a vertically stacked two-panel figure at the blank band nearest 50%.

    The band is located from row ink density so the cut never crosses drawn
    content; the halves are returned in reading order.
    """
    import numpy as np

    arr = np.asarray(im.convert("RGB")).astype("int16")
    ink = (arr.sum(axis=2) < 735).sum(axis=1)
    height = arr.shape[0]
    blank = ink <= 2
    runs, start = [], None
    for y, flag in enumerate(blank):
        if flag and start is None:
            start = y
        elif not flag and start is not None:
            runs.append((start, y - 1))
            start = None
    if start is not None:
        runs.append((start, height - 1))
    lo, hi = int(height * 0.30), int(height * 0.70)
    candidates = [r for r in runs if r[1] >= lo and r[0] <= hi and (r[1] - r[0]) >= 4]
    if candidates:
        cut = min(candidates, key=lambda r: abs((r[0] + r[1]) / 2 - height / 2))
        split_at = (cut[0] + cut[1]) // 2
    else:
        split_at = height // 2
    top = im.crop((0, 0, im.width, split_at))
    bottom = im.crop((0, split_at, im.width, im.height))
    if top.height < height * 0.15 or bottom.height < height * 0.15:
        top = im.crop((0, 0, im.width, height // 2))
        bottom = im.crop((0, height // 2, im.width, height))
    return top, bottom


def prepare_figures(result_dir: Path, warnings):
    """Return the three embedded figures (two UMAP panels, one composition)."""
    figures: dict = {"umap_upper": None, "umap_lower": None, "composition": None}
    try:
        from PIL import Image
    except ImportError:  # pragma: no cover - documented dependency
        warnings.append("Pillow is not installed: figures cannot be split or embedded")
        return figures

    umap_path, umap_tried = find_asset(result_dir, "umap_compare")
    if umap_path:
        try:
            im = Image.open(umap_path).convert("RGB")
            upper, lower = _split_stacked(im)
            figures["umap_upper"] = ImagePayload.from_pil(
                _trim_blank(upper), "figures/" + umap_path.name, umap_path
            )
            figures["umap_lower"] = ImagePayload.from_pil(
                _trim_blank(lower), "figures/" + umap_path.name, umap_path
            )
        except Exception as exc:  # noqa: BLE001 - reported, never fatal here
            warnings.append(f"figures/{umap_path.name}: could not be split ({exc})")
    else:
        warnings.append("missing asset " + " | ".join(umap_tried) + " -> Not available")

    comp_path, comp_tried = find_asset(result_dir, "cluster_composition")
    if comp_path:
        try:
            im = Image.open(comp_path).convert("RGB")
            figures["composition"] = ImagePayload.from_pil(
                _trim_blank(im), "figures/" + comp_path.name, comp_path
            )
        except Exception as exc:  # noqa: BLE001
            warnings.append(f"figures/{comp_path.name}: could not be read ({exc})")
    else:
        warnings.append("missing asset " + " | ".join(comp_tried) + " -> Not available")

    # Optional declared figure set: a result directory may name additional panels
    # in figure_set.json.  Absent manifest means no such section at all, so every
    # report that does not use it renders exactly as before.
    figures["panels"] = []
    manifest_path = result_dir / "figure_set.json"
    if manifest_path.is_file():
        try:
            decl = json.loads(manifest_path.read_text(encoding="utf-8"))
        except Exception as exc:  # noqa: BLE001
            figures["panel_errors"] = [f"figure_set.json is unreadable ({exc})"]
            return figures
        for item in decl.get("panels") or []:
            rel = str(item.get("file", "")).strip()
            path = (result_dir / rel).resolve() if rel else None
            if path is None or not path.is_file():
                figures.setdefault("panel_errors", []).append(
                    f"figure_set.json declares {rel!r} but no such file exists")
                continue
            try:
                im = Image.open(path).convert("RGB")
            except Exception as exc:  # noqa: BLE001
                figures.setdefault("panel_errors", []).append(
                    f"{rel}: could not be read ({exc})")
                continue
            payload = ImagePayload.from_pil(_trim_blank(im), rel, path)
            figures["panels"].append({
                "id": str(item.get("id", "")).strip(),
                "title": str(item.get("title", "")).strip(),
                "caption": str(item.get("caption", "")).strip(),
                "src": payload.src,
                "source": rel,
                "sha256": payload.sha256 or "",
            })
    return figures


# --------------------------------------------------------------------------
# SVG figures (all drawn from the supplied records)
# --------------------------------------------------------------------------
def _svg_open(width, height, label, title=None) -> list:
    title = title or label
    return [
        f'<svg aria-label="{e(label)}" role="img" '
        f'style="font-family:Arial,Helvetica,sans-serif" viewBox="0 0 {width} {height}" '
        f'xmlns="http://www.w3.org/2000/svg">',
        f"<title>{e(title)}</title>",
    ]


def svg_grades(grade_counts):
    """Stacked bar of rule-based QC grades with an in-figure legend."""
    total = sum(n for _, n in grade_counts) or 1
    parts = _svg_open(900, 108, "Rule-based QC grade counts")
    parts.append(f'<text fill="{INK}" font-size="16" font-weight="700" x="0" y="18">Rule-based QC grades</text>')
    x = 0.0
    for key, n in grade_counts:
        width = round(900 * n / total, 2)
        fill = GRADE_COLORS.get(key, "#c5cfd9")
        parts.append(f'<rect fill="{fill}" height="34" width="{width}" x="{x}" y="32"></rect>')
        if n:
            text_fill = "#fff" if key != "needs_review" else INK
            parts.append(
                f'<text fill="{text_fill}" font-size="18" font-weight="700" '
                f'text-anchor="middle" x="{round(x + width / 2, 2)}" y="55">{n}</text>'
            )
        x = round(x + width, 2)
    lx, ly = 0, 88
    for key, n in grade_counts:
        label = f"{key} ({n})"
        advance = 17 + len(label) * 6.9 + 26
        if lx + advance > 900:
            lx, ly = 0, ly + 16
        parts.append(f'<rect fill="{GRADE_COLORS.get(key, "#c5cfd9")}" height="10" rx="2" width="10" x="{round(lx, 1)}" y="{ly}"></rect>')
        parts.append(f'<text fill="{INK}" font-size="13" x="{round(lx + 17, 1)}" y="{ly + 10}">{e(label)}</text>')
        lx += advance
    parts.append("</svg>")
    return Markup("".join(parts))


def svg_coverage(clusters):
    """One dot per cluster: filled = named top-1 candidate, open = none."""
    n = len(clusters)
    pitch, radius = 35, 12
    per_row = max(1, min(25, 880 // pitch))
    rows = (n + per_row - 1) // per_row
    height = 46 + rows * pitch + 26
    parts = _svg_open(
        900,
        height,
        f"Named top-1 candidate coverage for {n} clusters; cluster IDs are shown in each dot",
    )
    parts.append(f'<text fill="{INK}" font-size="16" font-weight="700" x="0" y="18">Top-1 candidate coverage</text>')
    for i, c in enumerate(clusters):
        col, row = i % per_row, i // per_row
        cx = 17 + col * pitch
        cy = 47 + row * pitch
        filled = bool(c["pred_top1"])
        fill = INK if filled else "#fff"
        text_fill = "#fff" if filled else INK
        parts.append(
            f'<circle cx="{cx}" cy="{cy}" fill="{fill}" r="{radius}" stroke="{INK}" stroke-width="1.5"></circle>'
        )
        parts.append(
            f'<text fill="{text_fill}" font-size="10" font-weight="600" text-anchor="middle" '
            f'x="{cx}" y="{cy + 4}">{e(c["num"])}</text>'
        )
    parts.append(
        f'<text fill="{INK}" font-size="13" x="0" y="{47 + rows * pitch + 6}">'
        "Filled = named top-1 candidate; open = no named top-1 candidate</text>"
    )
    parts.append("</svg>")
    return Markup("".join(parts))


def svg_verdict_bars(clusters):
    """Cell counts per cluster, coloured by the four-level comparison."""
    ordered = sorted(clusters, key=lambda c: (-(c["n_cells"] or 0), natural_key(c["id"])))
    top = max((c["n_cells"] or 0) for c in ordered) or 1
    row_h = 25
    height = 74 + row_h * len(ordered) + 26
    parts = _svg_open(900, height, "Cell counts by cluster, coloured by reference comparison")
    parts.append(
        f'<text fill="{INK}" font-size="16" font-weight="700" x="0" y="18">'
        "Top-1 candidate vs reference annotation</text>"
    )
    for i, c in enumerate(ordered):
        y = 39 + i * row_h
        label = f"C{c['num']:02d} {c['pred_top1'] or 'No candidate'}"
        width = round(430 * (c["n_cells"] or 0) / top, 2)
        color = vcolor(c)
        parts.append(f'<text fill="{INK}" font-size="14" font-weight="600" x="0" y="{y + 14}">{e(label)}</text>')
        parts.append(f'<rect fill="{color}" height="17" rx="2" width="{width}" x="365" y="{y}"></rect>')
        parts.append(
            f'<text fill="{color}" font-size="14" font-weight="600" x="803" y="{y + 14}">'
            f"{num(c['n_cells'])} &#183; {vtext(c)}</text>"
        )
    parts.append(
        f'<text fill="{INK}" font-size="14" x="365" y="{39 + row_h * len(ordered) + 22}">'
        "Cluster size (cells); bars start at zero</text>"
    )
    parts.append("</svg>")
    return Markup("".join(parts))


def svg_priority(ranked):
    """Rank / cluster / N / U / N x U strip chart for every cluster."""
    top = max((c["priority"] or 0) for c in ranked) or 1
    row_h = 25
    height = 54 + row_h * len(ranked) + 30
    parts = _svg_open(900, height, "All clusters ranked by cell count multiplied by review-trigger count")
    parts.append(
        f'<text fill="{INK}" font-size="16" font-weight="700" x="0" y="19">'
        "Curation priority - cell count x review-trigger count</text>"
    )
    for text, anchor, x in (
        ("Rank / Cluster / Top-1", "start", 0),
        ("N", "end", 525),
        ("U", "end", 567),
        ("N x U", "end", 883),
    ):
        parts.append(
            f'<text fill="{INK}" font-size="14" text-anchor="{anchor}" x="{x}" y="44">{e(text)}</text>'
        )
    for i, c in enumerate(ranked):
        y = 54 + i * row_h
        if i % 2 == 0:
            parts.append(f'<rect fill="#f4f7f9" height="{row_h}" width="900" x="0" y="{y}"></rect>')
        color = vcolor(c)
        width = round(280 * (c["priority"] or 0) / top, 2)
        parts.append(
            f'<a href="#cluster-{e(c["id"])}">'
            f'<text fill="{INK}" font-size="14" font-weight="600" x="6" y="{y + 17}">'
            f'{c["rank"]:02d}  C{c["num"]:02d}  {e(c["pred_top1"] or "No candidate")}</text>'
            f'<text fill="{INK}" font-size="14" text-anchor="end" x="525" y="{y + 17}">{num(c["n_cells"])}</text>'
            f'<text fill="{INK}" font-size="14" text-anchor="end" x="567" y="{y + 17}">{c["u"]}</text>'
            f'<rect fill="{color}" height="16" rx="2" width="{width}" x="587" y="{y + 4}"></rect>'
            f'<text fill="{color}" font-size="14" font-weight="600" text-anchor="end" x="883" y="{y + 17}">'
            f'{num(c["priority"])} &#183; {c["verdict"]}</text></a>'
        )
    parts.append(
        f'<text fill="{INK}" font-size="11" x="587" y="{54 + row_h * len(ranked) + 24}">'
        "Curation priority (cells x review triggers); bars start at zero</text>"
    )
    parts.append("</svg>")
    return Markup("".join(parts))


def svg_index(clusters):
    """Five-per-row matrix of cluster ID, comparison code and candidate."""
    cols, cell_w, cell_h, gap_x, gap_y = 5, 165, 56, 13, 9
    rows = (len(clusters) + cols - 1) // cols
    height = 33 + rows * (cell_h + gap_y) + 8
    parts = _svg_open(890, height, "Cluster reference-comparison matrix with text codes C, R, D, N and M")
    parts.append(
        f'<text fill="{INK}" font-size="16" font-weight="700" x="0" y="18">'
        "Cluster reference-comparison matrix</text>"
    )
    for i, c in enumerate(clusters):
        col, row = i % cols, i // cols
        x = col * (cell_w + gap_x)
        y = 33 + row * (cell_h + gap_y)
        color = vcolor(c)
        parts.append(
            f'<a href="#cluster-{e(c["id"])}">'
            f'<rect fill="{color}" fill-opacity="0.08" height="{cell_h}" rx="5" '
            f'stroke="{color}" stroke-opacity="0.35" width="{cell_w}" x="{x}" y="{y}"></rect>'
            f'<text fill="{color}" font-size="16" font-weight="700" x="{x + 12}" y="{y + 23}">'
            f'C{c["num"]:02d}  {c["verdict"]}</text>'
            f'<text fill="{color}" font-size="12" x="{x + 12}" y="{y + 43}">'
            f'{e(c["pred_top1"] or "No candidate")}</text></a>'
        )
    parts.append("</svg>")
    return Markup("".join(parts))


def svg_track(tc):
    """Observed proportion against the donor IQR on a fixed 0-100% scale."""
    if not tc["present"]:
        return None
    width, left, right = 330, 12.0, 306.0
    scale = lambda v: round(left + (right - left) * max(0.0, min(100.0, float(v))) / 100.0, 3)  # noqa: E731
    parts = _svg_open(
        width,
        46,
        f"Observed {g(tc['observed_pct'])} percent; reference IQR {g(tc['q1'])} to {g(tc['q3'])} percent; fixed 0 to 100 percent scale",
    )
    parts.append(f'<line stroke="#d9e2e9" stroke-width="2" x1="{left}" x2="{right}" y1="18" y2="18"></line>')
    for tick in (0, 25, 50, 75, 100):
        x = scale(tick)
        parts.append(f'<line stroke="#b7c3cf" x1="{x}" x2="{x}" y1="15" y2="22"></line>')
        label = "100%" if tick == 100 else str(tick)
        parts.append(
            f'<text fill="{INK}" font-size="10" text-anchor="middle" x="{x}" y="40">{label}</text>'
        )
    q1x, q3x, mx = scale(tc["q1"]), scale(tc["q3"]), scale(tc["median"])
    bar_w = max(round(q3x - q1x, 2), 2.5)  # a zero-width IQR stays visible
    parts.append(f'<rect fill="#b8c9d8" height="14" rx="1" width="{bar_w}" x="{q1x}" y="11"></rect>')
    parts.append(f'<line stroke="#304c65" stroke-width="1.5" x1="{mx}" x2="{mx}" y1="9" y2="27"></line>')
    parts.append(f'<circle cx="{scale(tc["observed_pct"])}" cy="18" fill="#bd7545" r="4" stroke="#fff" stroke-width="1"></circle>')
    parts.append("</svg>")
    return Markup("".join(parts))


def svg_track_absent(flag):
    """Same 0-100% scale as svg_track, drawn empty and labelled as absent."""
    parts = _svg_open(330, 46, "No reference baseline row; fixed 0 to 100 percent scale shown for reference")
    parts.append('<line stroke="#d9e2e9" stroke-width="2" x1="12" x2="306" y1="18" y2="18"></line>')
    for tick in (0, 25, 50, 75, 100):
        x = round(12 + 294 * tick / 100.0, 3)
        parts.append(f'<line stroke="#b7c3cf" x1="{x}" x2="{x}" y1="15" y2="22"></line>')
        label = "100%" if tick == 100 else str(tick)
        parts.append(f'<text fill="{INK}" font-size="10" text-anchor="middle" x="{x}" y="40">{label}</text>')
    parts.append(
        f'<text fill="{MUTED}" font-size="10" text-anchor="middle" x="159" y="15">'
        f"no reference row ({e(flag or 'not supplied')})</text>"
    )
    parts.append("</svg>")
    return Markup("".join(parts))


def svg_composition(clusters):
    """Observed share vs reference IQR for every cluster that has a baseline row."""
    rows = [c for c in clusters if c["tc"]["present"]]
    if not rows:
        return None
    left, right = 250.0, 830.0
    row_h = 24
    height = 64 + row_h * len(rows) + 42
    parts = _svg_open(
        900,
        height,
        "Observed cluster share against the reference donor distribution, fixed 0 to 100 percent scale",
    )
    parts.append(
        f'<text fill="{INK}" font-size="16" font-weight="700" x="0" y="18">'
        "Observed share vs reference donor distribution</text>"
    )
    scale = lambda v: round(left + (right - left) * max(0.0, min(100.0, float(v))) / 100.0, 3)  # noqa: E731
    for tick in (0, 25, 50, 75, 100):
        x = scale(tick)
        parts.append(f'<line stroke="{LINE}" x1="{x}" x2="{x}" y1="30" y2="{34 + row_h * len(rows)}"></line>')
        parts.append(
            f'<text fill="{MUTED}" font-size="11" text-anchor="middle" x="{x}" y="{30 + row_h * len(rows) + 16}">'
            f"{tick}{'%' if tick == 100 else ''}</text>"
        )
    for i, c in enumerate(rows):
        tc = c["tc"]
        y = 34 + i * row_h
        q1x, q3x, mx = scale(tc["q1"]), scale(tc["q3"]), scale(tc["median"])
        color = vcolor(c)
        parts.append(
            f'<a href="#cluster-{e(c["id"])}">'
            f'<text fill="{INK}" font-size="12" font-weight="600" x="0" y="{y + 15}">'
            f'C{c["num"]:02d}  {e(c["pred_top1"] or "No candidate")}</text>'
            f'<rect fill="#b8c9d8" height="8" rx="1" width="{max(round(q3x - q1x, 2), 2.5)}" x="{q1x}" y="{y + 5}"></rect>'
            f'<line stroke="#304c65" stroke-width="1.5" x1="{mx}" x2="{mx}" y1="{y + 2}" y2="{y + 16}"></line>'
            f'<circle cx="{scale(tc["observed_pct"])}" cy="{y + 9}" fill="#bd7545" r="3.6" stroke="#fff" stroke-width="1"></circle>'
            f'<text fill="{color}" font-size="11" font-weight="600" x="860" y="{y + 14}">{pct(tc["observed_pct"])}</text></a>'
        )
    ly = 34 + row_h * len(rows) + 34
    for i, (label, fill) in enumerate(
        (("Reference IQR", "#b8c9d8"), ("Reference median", "#304c65"), ("Observed share", "#bd7545"))
    ):
        x = 0 + i * 200
        if label == "Reference median":
            parts.append(f'<line stroke="{fill}" stroke-width="1.5" x1="{x}" x2="{x + 10}" y1="{ly - 4}" y2="{ly + 4}"></line>')
        else:
            parts.append(f'<rect fill="{fill}" height="8" rx="1" width="10" x="{x}" y="{ly - 4}"></rect>')
        parts.append(f'<text fill="{MUTED}" font-size="11" x="{x + 16}" y="{ly + 4}">{e(label)}</text>')
    parts.append("</svg>")
    return Markup("".join(parts))


# --------------------------------------------------------------------------
# model
# --------------------------------------------------------------------------
def _prov_counts(clusters):
    """Provenance grades actually stated by the result directory, in display order."""
    seen = Counter(c["ref_provenance"] for c in clusters if c["ref_provenance"])
    return [(k, seen.get(k, 0)) for k in PROVENANCE_LEVELS if seen.get(k)]


def _prov_summary(clusters):
    """One value when every row agrees, 'mixed' when they do not, None when nothing is stated."""
    seen = {c["ref_provenance"] for c in clusters if c["ref_provenance"]}
    if not seen:
        return None
    return seen.pop() if len(seen) == 1 else "mixed"


def _dual_conflicts(clusters):
    """Clusters where the two channels sit on different ontology branches, largest first."""
    bad = [c for c in clusters if c["dual_verdict"] == "D"]
    bad.sort(key=lambda c: (-(c["n_cells"] or 0), c["num"]))
    return bad


def svg_dual_matrix(clusters, verdict_counts):
    """Two-channel comparison matrix: one cell per category (counts only), reading notes below."""
    cells = sum(c for _, _, c in verdict_counts) or 1
    gw, gh, gap, gy = 434, 62, 16, 32
    rows = 2
    notes_y = gy + rows * gh + (rows - 1) * gap + 26
    w, h = 900, notes_y + 4 * 17 + 6
    parts = _svg_open(w, h, "Two-channel comparison matrix")
    parts.append(f'<text fill="{INK}" font-size="16" font-weight="700" x="0" y="18">'
                 f'Two-channel comparison matrix</text>')
    for i, (code, n, ncells) in enumerate(verdict_counts):
        col, row = i % 2, i // 2
        x = col * (gw + gap)
        y = gy + row * (gh + gap)
        color = VERDICT_COLORS.get(code, VERDICT_COLOR_ABSENT)
        parts.append(f'<rect fill="{color}" fill-opacity="0.09" height="{gh}" rx="4" '
                     f'stroke="{color}" stroke-opacity="0.45" width="{gw}" x="{x}" y="{y}"></rect>')
        parts.append(f'<rect fill="{color}" height="{gh}" rx="4" width="5" x="{x}" y="{y}"></rect>')
        parts.append(f'<text fill="{color}" font-size="12.5" font-weight="700" x="{x + 16}" '
                     f'y="{y + 20}">{code} | {e(VERDICT_LABELS[code])}</text>')
        parts.append(f'<text fill="{INK}" font-size="21" font-weight="700" x="{x + 16}" '
                     f'y="{y + 46}">{n}</text>')
        unit = "cluster" if n == 1 else "clusters"
        parts.append(f'<text fill="{MUTED}" font-size="11.5" x="{x + 46}" y="{y + 46}">'
                     f'{unit} | {num(ncells)} cells | '
                     f'{one_dec(100.0 * ncells / cells)}% of cells</text>')
    notes = [
        "C and R mean the two channels are compatible: they agree, or one answer is an ancestor of the other.",
        "D is a conflict inside the tree\'s domain; N means the tree has no leaf for that "
        "cell type, so its name cannot contradict the candidate.",
        "M means one channel returned no candidate. It is a legal outcome, not an error.",
        "Cell share uses every cell in the dataset as the denominator.",
    ]
    for i, t in enumerate(notes):
        parts.append(f'<text fill="{MUTED}" font-size="11.5" x="0" y="{notes_y + i * 17}">{e(t)}</text>')
    parts.append("</svg>")
    return Markup("".join(parts))


def normalise_verdict(token, tokens, warnings, where):
    """Map a supplied comparison token to C/R/D/M without guessing."""
    if token is None:
        return None
    key = str(token).strip()
    if not key:
        return None
    if key in tokens:
        return tokens[key]["code"]
    lowered = key.lower()
    for candidate, meta in tokens.items():
        if candidate.lower() == lowered:
            return meta["code"]
    aliases = {
        "c": "C", "r": "R", "d": "D", "m": "M", "n": "N",
        "concordance": "C", "concordant": "C",
        "related": "R", "related annotation": "R",
        "discordance": "D", "discordant": "D",
        "mixed": "M", "mixed_or_insufficient": "M", "insufficient": "M",
        "reference out of domain": "N", "reference_out_of_domain": "N",
        "out of domain": "N", "out_of_domain": "N",
    }
    if lowered in aliases:
        return aliases[lowered]
    warnings.append(f"{where}: comparison token {key!r} is not in the schema mapping -> treated as M")
    return "M"


def build_tc(raw, warnings, where):
    """Cell-type proportion block with explicit absence handling."""
    tc = {
        "present": False, "flag": None, "observed_pct": None, "median": None,
        "q1": None, "q3": None, "min": None, "max": None, "baseline_id": None,
        "candidate": None, "baseline_class": None, "note": None, "usage": None,
    }
    if not isinstance(raw, dict):
        warnings.append(f"{where}: tissue_composition absent -> Not available")
        return tc
    tc["baseline_id"] = dig(raw, "baseline_entry_id")
    tc["usage"] = dig(raw, "usage_redline")
    ovb = raw.get("observed_vs_baseline") or {}
    tc["flag"] = dig(ovb, "flag")
    tc["note"] = dig(ovb, "note")
    tc["candidate"] = dig(ovb, "candidate")
    tc["baseline_class"] = dig(ovb, "baseline_class")
    observed = ovb.get("observed_pct")
    iqr = ovb.get("donor_iqr_pct") or []
    full = ovb.get("donor_range_pct") or []
    if observed is not None and len(iqr) >= 2:
        tc.update(
            present=True,
            observed_pct=float(observed),
            median=float(ovb["donor_median_pct"]) if ovb.get("donor_median_pct") is not None else None,
            q1=float(iqr[0]),
            q3=float(iqr[1]),
            min=float(full[0]) if len(full) >= 2 else None,
            max=float(full[1]) if len(full) >= 2 else None,
        )
    elif tc["flag"] not in (None, "no_candidate", "no_baseline_row"):
        warnings.append(f"{where}: composition flag {tc['flag']!r} has no observed value -> Not available")
    return tc


def build_literature(raw, candidate_order, warnings, where):
    """Candidate-specific snippets first, gene-level retrieval kept separate."""
    lit = {"selected": None, "items": [], "gene_items": [], "gene_query": None,
           "note": None, "degraded": None, "total": 0}
    if not isinstance(raw, dict):
        warnings.append(f"{where}: literature absent -> Not available")
        return lit
    per = raw.get("per_celltype") or {}
    items = []
    for label in candidate_order:
        block = per.get(label) or {}
        for hit in block.get("results") or []:
            items.append((label, hit))
    for label, block in per.items():
        if label in candidate_order:
            continue
        for hit in (block or {}).get("results") or []:
            items.append((label, hit))
    dedup, seen = [], set()
    for label, hit in items:
        key = (label, str(hit.get("pmid")), (hit.get("snippet") or "")[:80])
        if key in seen:
            continue
        seen.add(key)
        dedup.append((label, hit))
    lit["items"] = dedup
    lit["total"] = len(dedup)
    if dedup:
        label, hit = dedup[0]
        lit["selected"] = {
            "cell_type": label,
            "pmid": dig(hit, "pmid") or NA,
            "title": dig(hit, "title") or NA,
            "journal": dig(hit, "journal") or NA,
            "year": dig(hit, "year") or NA,
            "section": dig(hit, "section") or NA,
            "snippet": dig(hit, "snippet") or NA,
        }
    gq = raw.get("gene_query") or {}
    if (gq.get("results") or []):
        lit["gene_query"] = {
            "query": dig(gq, "query") or NA,
            "degraded": gq.get("degraded"),
            "note": dig(gq, "note"),
        }
        lit["gene_items"] = [(None, h) for h in (gq.get("results") or [])]
    return lit


DECISION_KINDS = ("accept", "modify", "abstain")


def load_decisions(path, clusters, warnings, errors):
    """Read the manual curation file. Nothing is inferred when it is absent.

    Header: cluster,decision,label,reason,reviewer,date
    Decision is one of accept / modify / abstain. A blank decision cell means the
    cluster is still pending. "modify" must carry a label; a file that does not line
    up with the evidence is an error, not a warning.
    """
    import csv

    known = {str(c["id"]) for c in clusters}
    decisions = {}
    with open(path, encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        header = [h.strip().lower() for h in (reader.fieldnames or [])]
        missing = [c for c in ("cluster", "decision") if c not in header]
        if missing:
            errors.append(f"decisions file {path}: missing column(s) {', '.join(missing)}")
            return decisions
        for lineno, row in enumerate(reader, 2):
            row = {(k or "").strip().lower(): (v or "").strip() for k, v in row.items()}
            cid = row.get("cluster", "")
            if not cid:
                continue
            if cid not in known:
                errors.append(f"decisions file {path} line {lineno}: cluster {cid} is not in the evidence file")
                continue
            kind = row.get("decision", "").lower()
            if not kind:
                continue  # undecided row: stays pending, never inferred
            if kind not in DECISION_KINDS:
                errors.append(f"decisions file {path} line {lineno}: decision {kind!r} is not one of "
                              + " / ".join(DECISION_KINDS))
                continue
            label = row.get("label", "") or row.get("label_if_modify", "")
            if kind == "modify" and not label:
                errors.append(f"decisions file {path} line {lineno}: modify without a label")
                continue
            if kind in ("accept", "abstain") and label:
                warnings.append(f"decisions file {path} line {lineno}: label given for {kind} -> ignored")
                label = ""
            decisions[cid] = {"kind": kind, "label": label, "reason": row.get("reason", ""),
                              "reviewer": row.get("reviewer", ""), "date": row.get("date", "")}
    return decisions


def decision_text_for(c, decision):
    """One footer sentence. Absent file stays an explicit gap, never a default."""
    if not decision:
        return "Manual curation decision not supplied"
    tail = [x for x in (decision.get("reviewer"), decision.get("date"), decision.get("reason")) if x]
    suffix = f" ({'; '.join(tail)})" if tail else ""
    kind = decision["kind"]
    if kind == "accept":
        return f"Manual curation decision: accept — {c['pred_top1'] or 'top-1 candidate'} retained{suffix}"
    if kind == "modify":
        return f"Manual curation decision: modify — {decision['label']}{suffix}"
    return f"Manual curation decision: abstain{suffix}"


def build_cluster(jc, row, idx, tokens, warnings, errors):
    """Merge one JSON evidence record with its CSV evaluation row."""
    cid = str(jc.get("cluster")).strip() if jc.get("cluster") is not None else None
    where = f"clusters[{idx}] (cluster {cid})"
    if cid is None:
        errors.append(f"{where}: required field 'cluster' missing")
        cid = f"row{idx}"

    n_cells = jc.get("n_cells")
    if n_cells is None:
        errors.append(f"{where}: required field 'n_cells' missing")
    grade = dig(jc, "confidence")
    if grade is None:
        errors.append(f"{where}: required field 'confidence' missing")
        grade = NA

    kb = jc.get("kb_marker") or {}
    ranking = [r for r in (kb.get("celltype_ranking") or []) if isinstance(r, dict)]
    candidates = [
        {
            "label": dig(r, "cell_type") or NA,
            "n_shared": r.get("n_shared"),
            "genes": [str(x) for x in (r.get("shared_genes") or [])],
        }
        for r in ranking
    ]

    row = row or {}
    pred_top1 = dig(row, "pred_top1")
    if row and not pred_top1:
        pred_top1 = None
    pred_n = dig(row, "pred_n_shared")
    try:
        pred_n = int(pred_n) if pred_n is not None else None
    except (TypeError, ValueError):
        pred_n = None
    verdict = normalise_verdict(dig(row, "verdict"), tokens, warnings, where)
    # [MODE-SPLIT 2026-11-16] No reference row means no comparison category exists. It used to
    # default to M, which silently mixed "no reference supplied" into the comparison counts and
    # into the review-priority arithmetic. An unmapped token in a PRESENT row still maps to M
    # (after a warning), because there the row does claim a verdict.
    verdict = (verdict or "M") if row else None

    ref_family = dig(row, "ref_family")
    pred_family = dig(row, "pred_family")

    # [TWO-CHANNEL 2026-12-08] Optional second annotation channel and the reference provenance grade.
    # All four columns are pure add-ons: a comparison table without them yields exactly the same
    # report as before, so the contract stays backward compatible.
    tree_top1 = dig(row, "tree_top1") or None
    tree_cl = dig(row, "tree_cl") or None
    arb_fused = dig(row, "arb_fused") or None
    # arb_verdict is the relation between the top-1 candidate and the reference TREE.
    # The `verdict` column keeps its original meaning (candidate vs supplied reference),
    # so the two comparisons are never silently merged.
    arb_verdict = str(dig(row, "arb_verdict") or "").strip().upper() or None
    if arb_verdict and arb_verdict not in ("C", "R", "D", "N", "M"):
        warnings.append(f"{where}: arb_verdict {arb_verdict!r} is not one of C, R, D, N, M -> ignored")
        arb_verdict = None
    provenance = str(dig(row, "ref_provenance") or "").strip().lower() or None
    if provenance and provenance not in PROVENANCE_LEVELS:
        warnings.append(
            f"{where}: ref_provenance {provenance!r} is not one of "
            f"{', '.join(PROVENANCE_LEVELS)} -> shown as stated, treated as unknown"
        )
        provenance = "unknown"
    # The arbitration rule is derived from the recorded category so the table and the prose cannot
    # disagree; the outcome itself is never recomputed from the two labels.
    arb_rule = {
        "C": "both channels agree",
        "R": "compatible; coarser retained",
        "D": "conflict, not decided",
        "N": "knowledge layer retained; reference tree out of domain here",
        "M": "one channel only",
    }.get(verdict)

    rules = [str(r) for r in (jc.get("confidence_rules_fired") or [])]
    rule_names = [r.split(":")[0].strip() for r in rules]

    tc = build_tc(jc.get("tissue_composition"), warnings, where)
    lit = build_literature(jc.get("literature"), [c["label"] for c in candidates], warnings, where)

    lit_count = lit["total"] + len(lit["gene_items"])
    triggers = []
    if not pred_top1:
        triggers.append("no_named_marker_candidates")
    if lit["total"] == 0:
        triggers.append("no_literature_results")
    if "weak_marker_match" in rule_names:
        triggers.append("weak_marker_match")
    if "candidate_tie" in rule_names:
        triggers.append("candidate_tie")
    if tc["flag"] in ("within_range_outside_iqr", "outside_range", "no_baseline_row"):
        triggers.append(f"composition:{tc['flag']}")
    if verdict in ("R", "D"):
        triggers.append(f"comparison:{verdict}")

    fraction = jc.get("fraction_pct")
    fraction_derived = False
    if fraction is None:
        fraction_derived = True
        warnings.append(f"{where}: optional field 'fraction_pct' absent -> derived from n_cells")

    cluster = {
        "id": cid,
        "num": int(cid) if cid.isdigit() else 0,
        "n_cells": int(n_cells) if n_cells is not None else None,
        "fraction_pct": float(fraction) if fraction is not None else None,
        "fraction_derived": fraction_derived,
        "grade": grade,
        "grade_label": GRADE_LABELS.get(grade, grade),
        "rules": rules,
        "rule_names": rule_names,
        "candidates": candidates,
        "pred_top1": pred_top1,
        "pred_n_shared": pred_n,
        "pred_top3": dig(row, "pred_top3"),
        "top_genes": [str(x) for x in (jc.get("top_genes") or [])],
        "ref_cell_type": dig(row, "ref_cell_type"),
        "ref_top3": dig(row, "ref_cell_type_top3"),
        "ref_author": dig(row, "ref_author"),
        "tree_top1": tree_top1,
        "tree_cl": tree_cl,
        "arb_verdict": arb_verdict,
        "dual_verdict": arb_verdict or verdict,
        "arb_fused": arb_fused,
        "arb_rule": arb_rule if arb_fused else None,
        "ref_provenance": provenance,
        "provenance_label": PROVENANCE_LABELS.get(provenance) if provenance else None,
        "provenance_short": PROVENANCE_SHORT.get(provenance) if provenance else None,
        "provenance_chip": PROVENANCE_CHIP.get(provenance) if provenance else None,
        "provenance_color": PROVENANCE_COLORS.get(provenance) if provenance else None,
        "ref_family": ref_family,
        "pred_family": pred_family,
        "verdict": verdict,
        "verdict_label": VERDICT_LABELS[verdict] if verdict else "No reference comparison supplied",
        "verdict_raw": dig(row, "verdict"),
        "tc": tc,
        "lit": lit,
        "lit_count": lit_count,
        "triggers": triggers,
        "u": len(triggers),
        "priority": (int(n_cells) if n_cells is not None else 0) * len(triggers),
        "has_row": bool(row),
        "scope": {
            "status": dig(row, "tissue_scope_status"),
            "mode": dig(row, "tissue_scope_mode"),
            "guard": dig(row, "antseg_guard_status"),
        },
        "antseg": {
            "demoted": dig(row, "antseg_demoted"),
            "demoted_n": row.get("antseg_demoted_n"),
        },
        "disease": jc.get("disease_prior") or {},
        "state": jc.get("cell_state") or {},
        "source_index": idx,
        "baseline_entry": dig(jc, "tissue_composition.baseline_entry_id"),
    }

    # shared marker genes for the top-1 candidate, taken from the ranking record;
    # a bare label can match a namespaced candidate such as "retina_v6::BC"
    top = _resolve_candidate(candidates, pred_top1)
    cluster["shared_genes"] = top["genes"] if top else []
    cluster["candidate_match_note"] = None
    if top and top["label"] != pred_top1 and pred_top1:
        cluster["candidate_match_note"] = (
            f"Marker genes are taken from {top['label']}, the ranked candidate that matches "
            f"the bare top-1 label {pred_top1}."
        )
    if cluster["pred_n_shared"] is None and top:
        cluster["pred_n_shared"] = top["n_shared"]
    if not row:
        warnings.append(f"{where}: no comparison row -> reference comparison Not available")
    if cluster["shared_genes"] and cluster["pred_n_shared"] is not None and len(cluster["shared_genes"]) != cluster["pred_n_shared"]:
        warnings.append(
            f"{where}: n_shared={cluster['pred_n_shared']} but {len(cluster['shared_genes'])} shared genes listed"
        )
    return cluster


def review_reasons(c):
    """Deterministic curation rationale assembled only from recorded facts."""
    out = []
    if not c["pred_top1"]:
        out.append(
            "No candidate label reached the shared-marker threshold, so no top-1 candidate is "
            "carried forward for comparison."
        )
    else:
        listed = c["shared_genes"]
        genes = ", ".join(listed) if listed else "no shared genes listed"
        n_shared = c["pred_n_shared"]
        # The input may carry a truncated gene list beside the full count. Printing
        # "n_shared = 30, supported by: <12 genes>" would state a count the list cannot
        # support, so the sentence names the listed length whenever the two differ.
        if n_shared is not None and listed and len(listed) != n_shared:
            count_clause = f"{n_shared} shared marker genes ({len(listed)} named)"
        elif n_shared is not None:
            count_clause = f"{n_shared} shared marker genes"
        else:
            count_clause = "no shared-marker count available"
        out.append(
            f"The top-1 candidate is <b>{e(c['pred_top1'])}</b>; {count_clause}, "
            f"supported by: {e(genes)}."
        )
    if "candidate_tie" in c["rule_names"]:
        labels = [x["label"] for x in c["candidates"] if x["n_shared"] == (c["candidates"][0]["n_shared"] if c["candidates"] else None)]
        namespaces = {lab.split("::")[0] for lab in labels if "::" in lab}
        bare = [lab for lab in labels if "::" not in lab]
        if namespaces and bare:
            suffix = bare[0]
            same = [lab for lab in labels if lab.split("::")[-1] == suffix]
            if len(same) == len(labels):
                out.append(
                    "Top-1 and top-2 are tied on shared-gene count, and the tied labels are the same "
                    "cell type under different source namespaces. Check whether they are duplicates "
                    "before treating them as competing lineages."
                )
            else:
                out.append(
                    "Top-1 and top-2 are tied on shared-gene count and come from different source "
                    "namespaces; the ordering between them is not evidence of a better label."
                )
        else:
            out.append(
                "Top-1 and top-2 are tied on shared-gene count; the ordering between them is not "
                "evidence of a better label."
            )
    # [TIE-CONCEPT 2026-11-16] one concept carried by several libraries is provenance, not a
    # competing candidate; the stage records it as a note and it never raises the review grade.
    for rule in c.get("rules") or []:
        if str(rule).startswith("same_concept_multiple_sources:"):
            detail = str(rule).split(":", 1)[1].strip()
            detail = detail.split(";")[0].strip()          # drop the stage's own tail clause
            out.append(
                "The candidate list carries one cell type under more than one library: "
                f"{e(detail)}. That is recorded as provenance, not as a competing candidate, and it "
                "does not raise the review grade."
            )
            break
    if "weak_marker_match" in c["rule_names"]:
        out.append(
            "The leading candidate shares at most one marker gene with the marker library, which is "
            "weak support for a subtype-level call."
        )
    tc = c["tc"]
    if tc["present"]:
        if tc["flag"] == "within_range_outside_iqr":
            out.append(
                f"The observed share of {pct(tc['observed_pct'])} falls outside the reference IQR "
                f"[{g(tc['q1'])}, {g(tc['q3'])}]% but inside the full donor range "
                f"[{g(tc['min'])}, {g(tc['max'])}]%."
            )
        elif tc["flag"] == "outside_range":
            out.append(
                f"The observed share of {pct(tc['observed_pct'])} falls outside the full donor range "
                f"[{g(tc['min'])}, {g(tc['max'])}]%."
            )
        elif tc["flag"] == "within_iqr":
            out.append(
                f"The observed share of {pct(tc['observed_pct'])} lies inside the reference IQR "
                f"[{g(tc['q1'])}, {g(tc['q3'])}]%."
            )
    elif tc["flag"] == "no_baseline_row":
        out.append("No reference baseline row was supplied for this candidate, so no share comparison is available.")
    if c["verdict"] in ("R", "D"):
        out.append(
            f"The reference annotation is {e(c['ref_cell_type'] or NA)}; the supplied comparison records "
            f"<b>{vtext(c)}</b> ({e(c['verdict_label'])}), which marks a difference to review rather "
            "than a label change."
        )
    elif c["verdict"] == "M":
        if c["pred_top1"]:
            out.append(
                "The supplied comparison records <b>M</b> (mixed or insufficient evidence), so the "
                "top-1 candidate is not confirmed by this comparison."
            )
        else:
            out.append(
                "The supplied comparison records <b>M</b> (mixed or insufficient evidence); the cluster "
                "remains unresolved by this comparison."
            )
    if c["lit"]["total"] == 0:
        out.append("No candidate-specific literature snippet was returned for the candidate labels.")
    if not out:
        out.append("No review trigger fired for this cluster.")
    return out


def _resolve_candidate(candidates, label):
    """Exact label first, then a namespaced candidate with the same final segment."""
    if not candidates:
        return None
    if not label:
        return candidates[0]
    for cand in candidates:
        if cand["label"] == label:
            return cand
    for cand in candidates:
        if cand["label"].split("::")[-1] == label:
            return cand
    return candidates[0]


def _tc_record_text(c) -> str:
    """One-line reproduction of the recorded composition row."""
    tc = c["tc"]
    if tc["present"]:
        return (
            f"(baseline row {tc['baseline_id'] or NA}): flag={tc['flag']}; observed "
            f"{g(tc['observed_pct'])}% vs donor median {g(tc['median'])}% "
            f"(IQR [{g(tc['q1'])}, {g(tc['q3'])}], range [{g(tc['min'])}, {g(tc['max'])}])"
        )
    if tc["flag"]:
        note = f"; {tc['note']}" if tc["note"] else ""
        return f"(baseline row {tc['baseline_id'] or NA}): flag={tc['flag']}{note}"
    return "Not available: no composition record was supplied."


def _disease_text(raw) -> str:
    if not isinstance(raw, dict) or not raw:
        return "Not available: no disease-prior record was supplied."
    enabled = raw.get("enabled")
    reason = dig(raw, "reason")
    if enabled:
        return "Applied: " + (reason or "the record reports an enabled comparison")
    if reason:
        return "Not applied: " + reason
    return "Not applied (no reason recorded)."


def _state_text(raw) -> str:
    """One readable line for the state layer, or an honest 'not supplied'.

    A state is not a cell type. The wording here keeps that separation visible in the report:
    the cluster already has a cell-type call, and this line says what state those cells are in,
    or that the state panel was not measurable here.
    """
    if not isinstance(raw, dict) or not raw:
        return "Not available: no state-layer record was supplied for this cluster."
    progs = raw.get("programs") or []
    if not progs:
        ident = raw.get("identity") or "this identity"
        return f"None scored: no state program is defined for {ident}."
    det = [p for p in progs if p.get("verdict") == "DETECTED"]
    ins = [p for p in progs if p.get("verdict") == "INSUFFICIENT"]
    neg = [p for p in progs if p.get("verdict") == "NOT_DETECTED"]
    bits = []
    for p in det:
        z = p.get("mean_z")
        zs = f", z={z}" if z not in (None, "") else ""
        tier = p.get("specificity_tier") or ""
        bs = f" ({tier})" if tier else ""
        bits.append(f"{p.get('canonical')}{bs}{zs}")
    if bits:
        head = "Detected: " + "; ".join(bits) + "."
    else:
        head = "No state program was detected."
    if neg:
        head += " Not detected: " + "; ".join(str(p.get("canonical")) for p in neg) + "."
    if ins:
        head += (" Not assessable here (panel not measurable at this cluster's detection floor, "
                 "which is not a negative result): "
                 + "; ".join(str(p.get("canonical")) for p in ins) + ".")
    disc = raw.get("disclosure")
    if disc:
        head += " " + str(disc)
    return head


def _scope_text(c) -> str:
    parts = [
        f"tissue_scope_status={c['scope']['status'] or NA}",
        f"mode={c['scope']['mode'] or NA}",
        f"antseg_guard_status={c['scope']['guard'] or NA}",
        f"antseg_demoted={c['antseg']['demoted'] or 'empty'}",
        f"antseg_demoted_n={c['antseg']['demoted_n'] if c['antseg']['demoted_n'] is not None else NA}",
    ]
    return "; ".join(parts) + "."


def truncate(text, limit: int = 240) -> str:
    """Cut a snippet at a word boundary; never invents or completes text."""
    if text is None:
        return NA
    flat = re.sub(r"\s+", " ", str(text)).strip()
    if len(flat) <= limit:
        return flat
    cut = flat[:limit].rsplit(" ", 1)[0].rstrip(" ,;:.")
    return cut + "..."


def build_model(result_dir: Path, schema, dataset_id=None, region=None, mode="auto", decisions_path=None):
    warnings, errors = [], []
    rd = result_dir
    if not rd.is_dir():
        raise FileNotFoundError(f"result directory not found: {rd}")

    evidence_path = rd / "annotation_evidence_report.json"
    if not evidence_path.is_file():
        raise FileNotFoundError(f"required input missing: {evidence_path}")
    evidence = load_json(evidence_path)

    # ---- top-level required structure
    for path in schema["json_required"]:
        if dig(evidence, path) is None:
            errors.append(f"annotation_evidence_report.json: required key '{path}' missing")
    clusters_raw = evidence.get("clusters") or []
    if not clusters_raw:
        raise ValueError("annotation_evidence_report.json: no clusters to report")

    species = dig(evidence, "inputs.species")
    tissue = dig(evidence, "inputs.tissue")
    if species is None:
        warnings.append("inputs.species absent -> Not available")
    if tissue is None:
        warnings.append("inputs.tissue absent -> Not available")

    # ---- comparison table
    # [MODE-SPLIT 2026-11-16] Two report modes share one renderer. `evidence` reports what the
    # annotation stage recorded and needs no reference annotation; `evaluation` adds the reference
    # comparison. The contract used to say "comparison_table.csv required" in README while
    # schema.json said required:false and the code recorded a hard error for its absence — a
    # collaborator without a reference annotation could not tell whether a report was legal.
    # Now the mode decides: in evidence mode there is no agreement statistic at all (it is not
    # defaulted to any category), and the absence is reported, not treated as a defect.
    csv_path = rd / "comparison_table.csv"
    rows, columns, csv_present = {}, [], False
    if csv_path.is_file():
        csv_present = True
        columns, csv_rows = load_csv_rows(csv_path)
        missing_cols = [c for c in schema["csv_required_columns"] if c not in columns]
        for col in missing_cols:
            errors.append(f"comparison_table.csv: required column '{col}' missing")
        for row in csv_rows:
            key = str(row.get("cluster", "")).strip()
            if key in rows:
                warnings.append(f"comparison_table.csv: duplicate row for cluster {key}; first row kept")
                continue
            rows[key] = row

    if mode not in ("auto", "evidence", "evaluation"):
        raise ValueError(f"unknown report mode: {mode!r}")
    report_mode = ("evaluation" if csv_present else "evidence") if mode == "auto" else mode
    comparison_available = report_mode == "evaluation" and csv_present
    if report_mode == "evaluation" and not csv_present:
        errors.append("required input missing in evaluation mode: comparison_table.csv")
    elif not csv_present:
        warnings.append("no reference annotation supplied: this is an evidence report; "
                        "no agreement statistic is computed or implied")

    tokens = schema["verdict_tokens"]
    clusters = []
    for idx, jc in enumerate(clusters_raw):
        key = str(jc.get("cluster")).strip()
        row = rows.get(key)
        if row is None and csv_present:
            warnings.append(f"cluster {key}: no comparison_table.csv row -> reference comparison Not available")
        clusters.append(build_cluster(jc, row, idx, tokens, warnings, errors))

    decisions, decision_errors = {}, []
    if decisions_path:
        if not Path(decisions_path).is_file():
            decision_errors.append(f"decisions file not found: {decisions_path}")
        else:
            decisions = load_decisions(decisions_path, clusters, warnings, decision_errors)
        errors.extend(decision_errors)
    for c in clusters:
        c["decision"] = decisions.get(c["id"])
        c["decision_text"] = decision_text_for(c, c["decision"])

    total_cells = sum(c["n_cells"] or 0 for c in clusters)
    for c in clusters:
        if c["fraction_pct"] is None and total_cells:
            c["fraction_pct"] = round(100.0 * (c["n_cells"] or 0) / total_cells, 3)
    clusters.sort(key=lambda c: (c["num"], natural_key(c["id"])))

    ranked = sorted(clusters, key=lambda c: (-c["priority"], -(c["n_cells"] or 0), c["num"]))
    for i, c in enumerate(ranked, 1):
        c["rank"] = i
    for c in clusters:
        c["track_svg"] = svg_track(c["tc"]) or svg_track_absent(c["tc"]["flag"])
        c["review"] = Markup(" ".join(review_reasons(c)))
        labels = [x["label"] for x in c["candidates"]]
        spaces = sorted({lab.split("::")[0] for lab in labels if "::" in lab})
        c["namespace_text"] = (
            "Source namespaces retained in the candidate list: " + ", ".join(spaces) + "."
            if spaces else None
        )
        c["tc_record_text"] = _tc_record_text(c)
        c["disease_text"] = _disease_text(c["disease"])
        c["state_text"] = _state_text(c["state"])
        c["scope_text"] = _scope_text(c)
        c["lit"]["limit_items"] = c["lit"]["items"][:6]

    grade_counter = Counter(c["grade"] for c in clusters)
    grade_counts = [(k, grade_counter.get(k, 0)) for k in GRADE_ORDER]
    for key, n in sorted(grade_counter.items()):
        if key not in GRADE_ORDER:
            grade_counts.append((key, n))
    verdict_counter = Counter(c["verdict"] for c in clusters)
    cells_by_verdict = Counter()
    for c in clusters:
        cells_by_verdict[c["verdict"]] += c["n_cells"] or 0

    named = [c for c in clusters if c["pred_top1"]]
    concordant = [c for c in clusters if c["verdict"] == "C"]
    concordant_cells = sum(c["n_cells"] or 0 for c in concordant)
    named_cells = sum(c["n_cells"] or 0 for c in named)
    # [MODE-SPLIT 2026-11-16] agreement is defined only against a supplied reference table.
    concordance_pct = (round(100.0 * concordant_cells / total_cells, 1)
                       if (comparison_available and total_cells) else None)
    coverage_cells_pct = round(100.0 * named_cells / total_cells, 1) if total_cells else None

    figures = prepare_figures(rd, warnings)
    # [2026-12-08] A result directory may honestly have no embedding, and may have no
    # supplied composition figure while still carrying per-cluster cell counts. The
    # evidence file can declare either case; the report then states it instead of
    # printing an empty frame. Undeclared absence stays a blocking error.
    fig_decl = {}
    if isinstance(evidence, dict):
        fig_decl = evidence.get("figures") or {}
    decl_umap = str(fig_decl.get("umap", "")).strip().lower()
    decl_comp = str(fig_decl.get("composition", "")).strip().lower()
    umap_absent = decl_umap in ("absent", "not_supplied", "none")
    comp_derived = decl_comp in ("derived_from_cell_counts", "derived")
    if figures["umap_upper"] is None and not umap_absent:
        errors.append("required asset missing: figures/umap_compare.png|jpg")
    if figures["composition"] is None and not comp_derived:
        errors.append("required asset missing: figures/cluster_composition.png|jpg")
    if comp_derived and figures["composition"] is None:
        errors.append("figures.composition declares derived_from_cell_counts "
                      "but figures/cluster_composition.png is missing")
    # A declared panel that cannot be loaded is fatal: the manifest claims a figure
    # that the report cannot show, which is exactly the kind of silent gap --strict
    # exists to catch.
    for err in figures.get("panel_errors") or []:
        errors.append(err)
    figures["umap_absent"] = bool(umap_absent and figures["umap_upper"] is None)
    figures["composition_derived"] = bool(comp_derived)

    # ---- source records
    sources = []
    for name, role in (
        ("annotation_evidence_report.json", "cluster evidence, marker candidates, composition flags, literature"),
        ("comparison_table.csv", "reference annotation, four-level comparison, annotation-family mapping"),
        ("run_summary.json", "run duration, grade distribution, next step (optional)"),
    ):
        path = rd / name
        sources.append(
            {
                "name": name,
                "role": role,
                "present": path.is_file(),
                "bytes": path.stat().st_size if path.is_file() else None,
                "sha256": sha256_file(path) if path.is_file() else None,
            }
        )
    for key in ("umap_upper", "composition"):
        payload = figures.get(key)
        if payload:
            sources.append(
                {
                    "name": payload.source,
                    "role": (
                        "source figure, split into two panels and embedded without recalculation"
                        if key == "umap_upper"
                        else "source figure, embedded unchanged"
                    ),
                    "present": True,
                    "bytes": payload.bytes,
                    "sha256": payload.sha256,
                }
            )
        else:
            label = "figures/umap_compare" if key == "umap_upper" else "figures/cluster_composition"
            sources.append(
                {
                    "name": label + " (Not available)",
                    "role": "source figure; file was not supplied",
                    "present": False,
                    "bytes": None,
                    "sha256": None,
                }
            )

    run_summary = None
    run_path = rd / "run_summary.json"
    if run_path.is_file():
        try:
            run_summary = load_json(run_path)
        except json.JSONDecodeError as exc:
            warnings.append(f"run_summary.json: could not be parsed ({exc})")
    else:
        warnings.append("run_summary.json absent -> optional run-level fields Not available")

    doc = {
        "dataset_id": dataset_id or rd.name,
        "region": region,
        "species": species or NA,
        "tissue": tissue or NA,
        "eyebrow": " / ".join(x.upper() for x in [species, tissue, region] if x) or NA,
        "generated_at": dig(evidence, "generated_at") or NA,
        "rendered_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
        "renderer_version": VERSION,
        "quadrant": None,
    }

    summary = {
        "n_clusters": len(clusters),
        "n_cells": total_cells,
        "n_named": len(named),
        "named_cells": named_cells,
        "coverage_cells_pct": coverage_cells_pct,
        "concordant_cells": concordant_cells,
        "concordance_pct": concordance_pct,
        "comparison_available": comparison_available,
        "report_mode": report_mode,
        "concordance_label": "Cell-count-weighted cluster-level concordance with the modal reference annotation",
        "n_concordant": len(concordant),
        "grade_counts": grade_counts,
        "grade_phrase": ", ".join(f"{n} {k}" for k, n in grade_counts if n),
        "verdict_counts": [(v, verdict_counter.get(v, 0), cells_by_verdict.get(v, 0)) for v in VERDICT_ORDER],
        # ---- [TWO-CHANNEL 2026-12-08] optional second channel + reference provenance
        # Every field below is inert when the comparison table carries none of the four new
        # columns, so a legacy result directory renders exactly as before.
        "dual_available": any(c["tree_top1"] for c in clusters),
        "n_tree_channel": sum(1 for c in clusters if c["tree_top1"]),
        "n_arbitrated": sum(1 for c in clusters if c["arb_fused"]),
        "provenance_counts": _prov_counts(clusters),
        "provenance_summary": _prov_summary(clusters),
        "provenance_stated": any(c["ref_provenance"] for c in clusters),
        "dual_conflicts": _dual_conflicts(clusters),
        "n_dual_conflicts": sum(1 for c in clusters if c["dual_verdict"] == "D"),
        "dual_conflict_cells": sum(c["n_cells"] or 0 for c in clusters if c["dual_verdict"] == "D"),
        "dual_verdict_counts": [
            (v,
             sum(1 for c in clusters if c["dual_verdict"] == v),
             sum(c["n_cells"] or 0 for c in clusters if c["dual_verdict"] == v))
            for v in VERDICT_ORDER
        ],
        "n_with_baseline": sum(1 for c in clusters if c["tc"]["present"]),
        "n_no_baseline": sum(1 for c in clusters if c["tc"]["flag"] == "no_baseline_row"),
        "n_no_candidate": sum(1 for c in clusters if not c["pred_top1"]),
        "n_no_share": sum(1 for c in clusters if not c["tc"]["present"]),
        "no_share_text": ", ".join(
            f"{n} {flag}" for flag, n in Counter(
                c["tc"]["flag"] for c in clusters if not c["tc"]["present"]
            ).most_common()
        ),
        "n_rows": sum(1 for c in clusters if c["has_row"]),
        "trigger_counts": [(t, sum(1 for c in clusters if t in c["triggers"])) for t in
                           ("no_named_marker_candidates", "no_literature_results", "weak_marker_match",
                            "candidate_tie", "composition:within_range_outside_iqr", "composition:outside_range",
                            "composition:no_baseline_row", "comparison:R", "comparison:D")],
    }
    summary["trigger_counts"] = [(t, n) for t, n in summary["trigger_counts"] if n]

    # [PROVENANCE 2026-12-10] Optional reference declaration written by the pipeline. An absent
    # file leaves every field None, so a legacy result directory renders exactly as before.
    # Nothing here changes a number; it only names the reference that was actually compared.
    refprov = {}
    _rp = result_dir / "reference_provenance.json"
    if _rp.exists():
        try:
            refprov = load_json(_rp)
        except (ValueError, OSError) as exc:
            warnings.append(f"reference_provenance.json present but unreadable: {exc}")
    if refprov:
        _parts = []
        if refprov.get("tree_leaves"):
            _parts.append(f"{int(refprov['tree_leaves'])} leaves")
        if refprov.get("reference_cells"):
            _parts.append(f"{int(refprov['reference_cells']):,} reference cells")
        if refprov.get("reference_donors"):
            _parts.append(
                f"{len(refprov['reference_donors'])} donors"
                + (f" ({', '.join(map(str, refprov['reference_studies']))})"
                   if refprov.get("reference_studies") else "")
            )
        _parts.append(f"{len(refprov.get('donor_overlap') or [])} shared with this dataset")
        summary["ref_declared"] = True
        summary["ref_name"] = refprov.get("tree_id") or NA
        summary["ref_detail"] = " · ".join(_parts)
        summary["ref_note"] = refprov.get("note") or ""
        summary["ref_external_truth"] = bool(refprov.get("external_truth", False))
    else:
        summary["ref_declared"] = False
        summary["ref_name"] = None
        summary["ref_detail"] = None
        summary["ref_note"] = ""
        summary["ref_external_truth"] = None

    # cross-field audit sentences
    cross = [c for c in clusters if c["grade"] == "evidence_consistent" and c["verdict"] in ("R", "D")]
    fam = [c for c in clusters if c["ref_family"] and c["pred_family"] and c["ref_family"] != c["pred_family"]]
    audit = []
    if cross:
        ids = join_and([f"C{c['num']:02d}" for c in cross])
        audit.append(
            f"{len(cross)} clusters ({ids}) carry <code>evidence_consistent</code> while the reference "
            "comparison records R or D. The two measures answer different questions and are not "
            "reconciled in this report."
        )
    if fam:
        detail = "; ".join(
            f"C{c['num']:02d}: {c['ref_family']} -> {c['pred_family']}" for c in fam
        )
        audit.append(
            f"The annotation-family mapping differs between reference and candidate for {len(fam)} "
            f"clusters ({e(detail)}). The supplied families are retained; no class was reassigned."
        )
    if not audit:
        audit.append(
            "No cross-field difference between the rule-based grade and the reference comparison was "
            "detected in the supplied records."
        )

    grade_vs_csv = [c for c in clusters if c["has_row"] and c["grade"] != dig(rows.get(c["id"], {}), "grade")]
    if grade_vs_csv:
        warnings.append(
            "grade differs between JSON confidence and CSV grade for clusters "
            + ", ".join(c["id"] for c in grade_vs_csv)
            + "; the JSON confidence value is reported"
        )

    # Optional tree-channel manifest. When absent (any result directory produced before
    # 2026-12-08), the 01A section is skipped and the document is otherwise unchanged.
    trees_doc = None
    _tree_path = result_dir / "tree_arms.json"
    if _tree_path.exists():
        try:
            trees_doc = load_json(_tree_path)
        except (ValueError, OSError) as exc:
            warnings.append(f"tree_arms.json present but unreadable, 01A skipped: {exc}")

    model = {
        "doc": doc,
        "summary": summary,
        "trees": trees_doc,
        "clusters": clusters,
        "ranked": ranked,
        "figures": {
            "umap_upper": figures["umap_upper"],
            "umap_lower": figures["umap_lower"],
            "composition": figures["composition"],
            "umap_absent": figures.get("umap_absent", False),
            "composition_derived": figures.get("composition_derived", False),
            "panels": figures.get("panels", []),
        },
        "svgs": {
            "grades": svg_grades(grade_counts),
            "coverage": svg_coverage(clusters),
            "verdicts": svg_verdict_bars(clusters),
            "priority": svg_priority(ranked),
            "index": svg_index(clusters),
            "composition": svg_composition(clusters),
            "dual_matrix": svg_dual_matrix(clusters, summary["dual_verdict_counts"]),
        },
        "sources": sources,
        "audit": [Markup(a) for a in audit],
        "recorded": {
            "redlines": [str(x) for x in (evidence.get("redlines") or [])],
            "mcp_total": dig(evidence, "mcp_calls.total"),
            "mcp_errors": dig(evidence, "mcp_calls.errors"),
            "llm_enabled": dig(evidence, "llm_assist.enabled"),
            "llm_note": dig(evidence, "llm_assist.note"),
            "baseline_entry": dig(evidence, "baseline_entry.entry_id") or NA,
            "baseline_frozen": dig(evidence, "baseline_entry.frozen_date"),
            "baseline_error": dig(evidence, "baseline_entry.error"),
            "top_genes_n": dig(evidence, "inputs.top_genes_n"),
            "group_col_enabled": dig(evidence, "inputs.group_col_enabled"),
            "disease_queried": dig(evidence, "inputs.disease_queried"),
            "evidence_schema": dig(evidence, "schema"),
        },
        "run": run_summary,
        "decision_errors": decision_errors,
        "decisions": {
            "supplied": bool(decisions_path),
            "file": Path(decisions_path).name if decisions_path else None,
            "n_recorded": len(decisions),
            "n_clusters": len(clusters),
        },
        "csv_present": csv_present,
        "warnings": warnings,
        "errors": errors,
    }
    return model


# --------------------------------------------------------------------------
# scans
# --------------------------------------------------------------------------
def visible_text(html: str) -> str:
    """Text a reader sees: markup, styles, scripts and base64 payloads removed."""
    body = re.sub(r"<script.*?</script>", " ", html, flags=re.S | re.I)
    body = re.sub(r"<style.*?</style>", " ", body, flags=re.S | re.I)
    body = re.sub(r"data:[a-z/+.-]+;base64,[A-Za-z0-9+/=\s]+", " ", body)
    body = re.sub(r"<!--.*?-->", " ", body, flags=re.S)
    body = re.sub(r"<[^>]+>", " ", body)
    return re.sub(r"\s+", " ", unescape(body))


def scan_cjk(text: str):
    hits = []
    for m in CJK_RE.finditer(text):
        start = max(0, m.start() - 24)
        hits.append({"char": m.group(0), "codepoint": f"U+{ord(m.group(0)):04X}",
                     "context": text[start:m.start() + 24]})
    return hits


def scan_banned(text: str, patterns, allowed_phrases):
    cleaned = text
    for phrase in allowed_phrases:
        cleaned = re.sub(re.escape(phrase), " ", cleaned, flags=re.I)
    found = []
    for pattern in patterns:
        for m in re.finditer(pattern, cleaned, flags=re.I):
            start = max(0, m.start() - 30)
            found.append({"pattern": pattern, "match": m.group(0),
                          "context": cleaned[start:m.end() + 30]})
    return found


# --------------------------------------------------------------------------
# render
# --------------------------------------------------------------------------
def render(model, schema) -> str:
    env = Environment(
        loader=FileSystemLoader(str(TEMPLATE_DIR)),
        autoescape=select_autoescape(["html", "j2"]),
        trim_blocks=True,
        lstrip_blocks=True,
    )
    env.filters["num"] = num
    env.filters["g"] = g
    env.filters["pct"] = pct
    env.filters["one"] = one_dec
    env.filters["dv"] = lambda v: NA if is_empty(v) else v
    env.filters["code"] = code
    env.filters["trunc"] = truncate
    template = env.get_template("report.html.j2")
    css = (TEMPLATE_DIR / "report.css").read_text(encoding="utf-8")
    if model["summary"]["dual_available"]:
        dual_css = TEMPLATE_DIR / "report_dual.css"
        if dual_css.exists():
            css = css + "\n" + dual_css.read_text(encoding="utf-8")
    return template.render(css=css, **model)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Render an EyeKB annotation-evidence report from a result directory.",
    )
    parser.add_argument("--result-dir", required=True, help="directory holding the evidence JSON and CSV")
    parser.add_argument("--out", required=True, help="output HTML file")
    parser.add_argument("--strict", action="store_true",
                        help="fail when a required field is missing or the output contains CJK/full-width characters")
    parser.add_argument("--dataset-id", default=None, help="display name for the dataset (default: directory name)")
    parser.add_argument("--region", default=None, help="optional region label shown on the cover")
    parser.add_argument("--decisions", default=None,
                        help="manual curation CSV: cluster,decision,label,reason,reviewer,date")
    parser.add_argument("--quiet", action="store_true", help="suppress the warning list")
    parser.add_argument("--mode", default="auto", choices=["auto", "evidence", "evaluation"],
                        help="auto = evaluation when comparison_table.csv is present, otherwise evidence; "
                             "evidence = no reference annotation, so no agreement statistic is computed; "
                             "evaluation = the reference table is required")
    args = parser.parse_args(argv)

    schema = load_json(SCHEMA_PATH)
    result_dir = Path(args.result_dir).resolve()
    try:
        model = build_model(result_dir, schema, dataset_id=args.dataset_id, region=args.region,
                            mode=args.mode, decisions_path=args.decisions)
    except (FileNotFoundError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    # A decision file that does not line up with the evidence is fatal even
    # without --strict: rendering it would put a decision next to the wrong
    # cluster or silently drop it.
    if args.decisions and model.get("decision_errors"):
        print("\ndecisions file problems:", file=sys.stderr)
        for err in model["decision_errors"]:
            print(f"  - {err}", file=sys.stderr)
        print("nothing was rendered; decision errors are not warnings", file=sys.stderr)
        return 2

    html = render(model, schema)
    out_path = Path(args.out).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(html, encoding="utf-8")

    text = visible_text(html)
    raw_clean = re.sub(r"data:[a-z/+.-]+;base64,[A-Za-z0-9+/=\s]+", " ", html)
    cjk = scan_cjk(text)
    cjk_raw = scan_cjk(raw_clean)
    banned = scan_banned(text, schema["disallowed_patterns"], schema.get("allowed_phrases", []))
    banned_raw = scan_banned(raw_clean, schema["disallowed_patterns"], schema.get("allowed_phrases", []))

    print(f"renderer      : v{VERSION}")
    print(f"result dir    : {result_dir}")
    print(f"output        : {out_path} ({out_path.stat().st_size:,} bytes)")
    print(f"mode          : {model['summary']['report_mode']}"
          f"  (reference comparison {'supplied' if model['summary']['comparison_available'] else 'not supplied'})")
    print(f"clusters      : {model['summary']['n_clusters']}  cells: {model['summary']['n_cells']:,}")
    print(f"figures       : {sum(1 for k, f in model['figures'].items() if f and k in ('umap_upper', 'umap_lower', 'composition'))} embedded"
          f"  declarations: umap={'absent' if model['figures'].get('umap_absent') else 'supplied'}"
          f" composition={'derived' if model['figures'].get('composition_derived') else 'supplied'}"
          f"  panels: {len(model['figures'].get('panels') or [])}"
          f"  svg: {html.count('<svg')}")
    print(f"cjk/fullwidth : {len(cjk)} (visible text) / {len(cjk_raw)} (whole document)")
    print(f"disallowed    : {len(banned)} (visible text) / {len(banned_raw)} (whole document)")

    for hit in cjk[:10]:
        print(f"  cjk {hit['codepoint']} {hit['char']!r} ...{hit['context']}...")
    for hit in banned[:10]:
        print(f"  banned {hit['pattern']!r} -> {hit['match']!r} ...{hit['context']}...")

    if model["errors"]:
        print("\nrequired input problems:", file=sys.stderr)
        for err in model["errors"]:
            print(f"  - {err}", file=sys.stderr)
    if model["warnings"] and not args.quiet:
        print(f"\nwarnings ({len(model['warnings'])}):")
        for warn in model["warnings"][:40]:
            print(f"  - {warn}")
        if len(model["warnings"]) > 40:
            print(f"  - ... {len(model['warnings']) - 40} further warnings")

    blocking = bool(model["errors"]) or bool(cjk) or bool(cjk_raw) or bool(banned) or bool(banned_raw)
    if args.strict and blocking:
        print("\nstrict mode: blocking problems found, report kept for inspection but exit code 3",
              file=sys.stderr)
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main())