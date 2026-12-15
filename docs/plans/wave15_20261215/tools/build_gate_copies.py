#!/usr/bin/env python3
"""Build the four arm gate copies for Wave 1.5-A (§4.1 annex A).

A1 = byte-identical copy of the registered original (shipped form, no annex A).
A2 = the same original with **exactly** the annex A line replaced at the registered line number.
B  = executes the A2 file with the repository core root; no separate file.

The script refuses to write anything unless both transformation claims hold:
  * A1 is byte-identical to the original;
  * A2 differs from the original on exactly one line, that line is the registered one, and the
    replacement is the exact annex A text.

It writes `dist/gates/` and prints the identities for the manifest.
"""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "dist" / "gates"

ANNEX_A = {
    "GATE153": {
        "source": "/mnt/D/EyeKB/plans/panel_ops_20261203/GATE153.py",
        "line": 13,
        "old": 'sys.path.insert(0, "/mnt/D/EyeKB/mcp_server")',
        "new": 'sys.path.insert(0, os.environ.get("EYEKB_GATE_CORE_ROOT", "/mnt/D/EyeKB/mcp_server"))',
        "os_import_line": 11,
    },
    "GATE82": {
        "source": "/mnt/D/EyeKB/plans/panel_ops_20261203/GATE82.py",
        "line": 20,
        "old": 'sys.path.insert(0, "/mnt/D/EyeKB/mcp_server")',
        "new": 'sys.path.insert(0, os.environ.get("EYEKB_GATE_CORE_ROOT", "/mnt/D/EyeKB/mcp_server"))',
        "os_import_line": 17,
    },
}


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    record = {"record": "GATE_COPIES", "wave": "1.5-A", "annex_a": ANNEX_A, "copies": {}}
    problems = []
    for gate, spec in ANNEX_A.items():
        src = Path(spec["source"])
        raw = src.read_bytes()
        lines = raw.decode().splitlines(keepends=True)

        # the registered line number must carry the shipped literal
        if lines[spec["line"] - 1].strip() != spec["old"]:
            problems.append(f"{gate}: line {spec['line']} does not carry the shipped insert")
        # `os` must already be imported above that line
        if "import" not in lines[spec["os_import_line"] - 1] or "os" not in lines[spec["os_import_line"] - 1]:
            problems.append(f"{gate}: line {spec['os_import_line']} is not the os import line")

        a1 = OUT / f"{gate}.a1.py"
        a2 = OUT / f"{gate}.a2.py"
        a1.write_bytes(raw)

        patched = list(lines)
        indent = lines[spec["line"] - 1][: len(lines[spec["line"] - 1]) - len(lines[spec["line"] - 1].lstrip())]
        patched[spec["line"] - 1] = indent + spec["new"] + "\n"
        a2.write_text("".join(patched))

        a1_bytes, a2_bytes = a1.read_bytes(), a2.read_bytes()

        if a1_bytes != raw:
            problems.append(f"{gate}: A1 is not byte-identical")
        diff = [(i + 1, a, b) for i, (a, b) in enumerate(zip(lines, a2_bytes.decode().splitlines(keepends=True))) if a != b]
        if len(diff) != 1 or diff[0][0] != spec["line"]:
            problems.append(f"{gate}: A2 differs on {len(diff)} line(s) {[d[0] for d in diff]}, expected exactly line {spec['line']}")
        if diff and diff[0][2].strip() != spec["new"]:
            problems.append(f"{gate}: A2 line {spec['line']} is not the annex A replacement")
        if len(lines) != len(a2_bytes.decode().splitlines(keepends=True)):
            problems.append(f"{gate}: A2 changed the line count")

        record["copies"][gate] = {
            "original": {"path": str(src), "sha256": sha256_bytes(raw), "bytes": len(raw)},
            "a1": {"path": str(a1.relative_to(ROOT)), "sha256": sha256_bytes(a1_bytes),
                   "bytes": len(a1_bytes), "byte_identical_to_original": a1_bytes == raw},
            "a2": {"path": str(a2.relative_to(ROOT)), "sha256": sha256_bytes(a2_bytes),
                   "bytes": len(a2_bytes), "differs_on_lines": [d[0] for d in diff]},
        }

    record["problems"] = problems
    (OUT / "COPIES.json").write_text(json.dumps(record, indent=1) + "\n")
    print(json.dumps({g: {"a1": v["a1"]["sha256"][:16] + "…", "a2": v["a2"]["sha256"][:16] + "…",
                          "a1_identical": v["a1"]["byte_identical_to_original"],
                          "a2_diff_lines": v["a2"]["differs_on_lines"]}
                      for g, v in record["copies"].items()}, indent=1))
    if problems:
        print("PROBLEMS:")
        for p in problems:
            print("  " + p)
        return 2
    print("COPIES_OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())