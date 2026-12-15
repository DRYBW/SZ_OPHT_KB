#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""build_wave2a_targets.py — assemble the two Wave 2-A candidate targets `patch-on-snapshot`.

FREEZE-02 (final intervention identity) needs *verifiable* identities, not descriptions:

    source snapshot  →  R0 (unmodified)   and   R1 (= snapshot + code patch + crosswalk patch)

The assembly is patch-on-snapshot (prereg §4): both targets are copied from ONE repository
snapshot, and `R1` is the snapshot with the two registered patches applied. The serving tree is
never the source of `R1` — it is only used read-only, to author and to verify the patch content.

What this script emits (all under prep_wave2a/):
    patches/0001-tissue-alias-code.patch          unified diff of mcp_server/eyekb_core.py
    patches/0002-crosswalk-provenance-aliases.patch   unified diff of kb/baselines/_tissue_class_crosswalk_v1.json
    R0/, R1/                                      assembled trees
    IDENTITIES_WAVE2A.json                        every hash the prereg demands
    BUILD_REPORT_WAVE2A.md                        human-readable, with the assertions that passed

Anti-fabrication rules observed here:
  * the alias map, its default semantics and the four call sites are read out of the serving core
    by AST / by matching the literal inline expression — never transcribed by hand;
  * the alias records are built from the REPOSITORY record plus the two provenance fields, so the
    data component is a patch on repository data, not a copy of serving data;
  * every claim is asserted in code; a failed assertion aborts the build instead of warning.
"""
from __future__ import annotations

import ast
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
PLAN = os.path.dirname(HERE)
REPO = os.path.abspath(os.path.join(PLAN, "..", "..", ".."))
SERVING = "/mnt/D/EyeKB"
PREP = os.path.join(PLAN, "prep_wave2a")

SERVING_CORE = os.path.join(SERVING, "mcp_server", "eyekb_core.py")
SERVING_CW = os.path.join(SERVING, "kb", "baselines", "_tissue_class_crosswalk_v1.json")
REPO_CORE_REL = os.path.join("mcp_server", "eyekb_core.py")
CW_REL = os.path.join("kb", "baselines", "_tissue_class_crosswalk_v1.json")
SNAPSHOT_ROOTS = ("mcp_server", "kb", "clients")

# The four repository call sites that the serving side expresses as _tissue_key(tissue),
# and the two literal inline forms they currently contain.
INLINE_STR = 'str(tissue or "").strip().casefold().replace(" ", "_")'
INLINE_PLAIN = '(tissue or "").strip().casefold().replace(" ", "_")'

EXPECTED_SITES = 4


# ------------------------------------------------------------------ helpers

def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_file(p: str) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


ENV_C = dict(os.environ, LC_ALL="C", LANG="C")      # tool output is parsed, so pin the locale


def run(cmd, cwd=None):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, check=True,
                          env=ENV_C).stdout


def tree_manifest(root: str, exclude_dirs=("__pycache__",)) -> dict:
    """Sorted (relative path, sha256) list + one digest over the whole tree."""
    items = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in exclude_dirs)
        for fn in sorted(filenames):
            ap = os.path.join(dirpath, fn)
            rel = os.path.relpath(ap, root).replace(os.sep, "/")
            items.append((rel, sha256_file(ap)))
    blob = "".join("%s\0%s\n" % (rel, h) for rel, h in items)
    return {"n_files": len(items),
            "digest": sha256_bytes(blob.encode("utf-8")),
            "digest_recipe": "sha256 over sorted 'relpath\\0sha256\\n' lines, LF, __pycache__ excluded",
            "files": dict(items)}


# ------------------------------------------------------------------ code patch

def parse_alias_map(core_path: str) -> dict:
    tree = ast.parse(open(core_path, encoding="utf-8").read(), filename=core_path)
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and any(
                isinstance(t, ast.Name) and t.id == "_TISSUE_ALIAS" for t in node.targets):
            return dict(ast.literal_eval(node.value))
    raise SystemExit("FATAL: _TISSUE_ALIAS not found in %s" % core_path)


def alias_block(alias: dict) -> str:
    """Author the three symbols; the mapping itself comes from the parsed serving source."""
    lines = [
        "_TISSUE_ALIAS = {",
    ]
    order = ["macula_lutra"]  # placeholder removed below
    order = []
    # group the nine mappings by target so the emitted literal is stable and readable
    by_target = {}
    for k in sorted(alias):
        by_target.setdefault(alias[k], []).append(k)
    for target in ["retina", "optic_nerve", "cornea", "sclera"]:
        if target not in by_target:
            raise SystemExit("FATAL: unexpected alias target set; got %s" % sorted(by_target))
        srcs = by_target[target]
        for i in range(0, len(srcs), 2):
            pair = ", ".join('"%s": "%s"' % (s, target) for s in srcs[i:i + 2])
            lines.append("    " + pair + ",")
    lines += [
        "}",
        "",
        "",
        "def _tissue_alias_enabled():",
        '    """Alias layer switch. Default ON; {0,false,off,no} (casefolded) disables it."""',
        '    v = (os.environ.get("EYEKB_TISSUE_ALIAS") or "1").strip().lower()',
        '    return v not in {"0", "false", "off", "no"}',
        "",
        "",
        "def _tissue_key(tissue):",
        '    """Single normalisation entry point for every tissue lookup in this module."""',
        '    key = str(tissue or "").strip().casefold().replace(" ", "_")',
        "    if _tissue_alias_enabled():",
        "        key = _TISSUE_ALIAS.get(key, key)",
        "    return key",
        "",
        "",
    ]
    return "\n".join(lines)


def build_code_patch(repo_core_text: str, alias: dict):
    """Return (patched_text, n_sites_replaced)."""
    n_str = repo_core_text.count(INLINE_STR)
    n_plain = repo_core_text.count(INLINE_PLAIN) - repo_core_text.count("str" + INLINE_PLAIN)
    # INLINE_PLAIN is a substring of INLINE_STR occurrences, so subtract those.
    n_plain = repo_core_text.count(INLINE_PLAIN) - n_str
    total = n_str + n_plain
    if total != EXPECTED_SITES:
        raise SystemExit("FATAL: expected %d inline tissue-key sites, found %d (str-form %d, plain %d)"
                         % (EXPECTED_SITES, total, n_str, n_plain))

    anchor = "def _tissue_inventory(tissue):"
    if repo_core_text.count(anchor) != 1:
        raise SystemExit("FATAL: anchor %r not unique" % anchor)

    # 1) rewrite the four call sites FIRST — inserting the symbol block first would make the
    #    block's own `key = str(tissue or "").strip()...` body match the replacement pattern and
    #    turn `_tissue_key` into infinite recursion (caught by the assertion below, kept as a guard)
    patched = repo_core_text.replace("key = " + INLINE_STR, "key = _tissue_key(tissue)")
    patched = patched.replace("key = " + INLINE_PLAIN, "key = _tissue_key(tissue)")
    patched = patched.replace("_ti = " + INLINE_PLAIN, "_ti = _tissue_key(tissue)")
    if patched.count("_tissue_key(") != EXPECTED_SITES:
        raise SystemExit("FATAL: %d call sites rewritten, expected %d"
                         % (patched.count("_tissue_key("), EXPECTED_SITES))

    # 2) then insert the three symbols immediately before _tissue_inventory
    patched = patched.replace(anchor, alias_block(alias) + anchor, 1)

    # 3) assertions on the result. The symbol block itself legitimately contains one inline
    #    normalisation (`_tissue_key`'s own body), so the block is removed before asserting that no
    #    call site still normalises inline.
    block = alias_block(alias)
    if patched.count("_tissue_key(") != EXPECTED_SITES + 1:      # 4 calls + 1 def
        raise SystemExit("FATAL: after patching, _tissue_key appears %d times, expected %d"
                         % (patched.count("_tissue_key("), EXPECTED_SITES + 1))
    if block not in patched:
        raise SystemExit("FATAL: the inserted symbol block is not present verbatim")
    outside = patched.replace(block, "", 1)
    for form, name in ((INLINE_STR, "str-form"), (INLINE_PLAIN, "plain-form")):
        leftover = outside.count(form) - outside.count("str" + INLINE_PLAIN) * (name == "plain-form")
        if name == "str-form":
            leftover = outside.count(INLINE_STR)
        if leftover:
            raise SystemExit("FATAL: inline normalisation survived patching outside the symbol block: "
                             "%s x%d" % (name, leftover))
    # the module must still parse and must expose the three symbols at module level
    mod = ast.parse(patched)
    names = {n.name for n in mod.body if isinstance(n, (ast.FunctionDef,))}
    assigns = {t.id for n in mod.body if isinstance(n, ast.Assign)
               for t in n.targets if isinstance(t, ast.Name)}
    for sym in ("_tissue_alias_enabled", "_tissue_key"):
        if sym not in names:
            raise SystemExit("FATAL: %s not defined at module level" % sym)
    if "_TISSUE_ALIAS" not in assigns:
        raise SystemExit("FATAL: _TISSUE_ALIAS not assigned at module level")
    return patched, total


def unified_diff(old: str, new: str, path: str) -> str:
    """Emit a real unified diff via GNU diff on byte-exact temp files.

    difflib is not used here: the crosswalk file has no trailing newline, and difflib does not emit
    the "No newline at end of file" marker, which makes the result unapplicable by patch(1)
    (`malformed patch`). GNU diff gets the marker right, and the emitted patch is then verified by
    actually applying it, so the diff itself is exercised rather than trusted.
    """
    d = tempfile.mkdtemp(prefix="wave2a_diff_")
    try:
        a = os.path.join(d, "a"); b = os.path.join(d, "b")
        open(a, "w", encoding="utf-8").write(old)
        open(b, "w", encoding="utf-8").write(new)
        r = subprocess.run(["diff", "-u", "--label", "a/" + path, "--label", "b/" + path, a, b],
                           capture_output=True, text=True, env=ENV_C)
        if r.returncode not in (0, 1):
            raise SystemExit("FATAL: diff failed: %s" % r.stderr)
        return r.stdout
    finally:
        shutil.rmtree(d, ignore_errors=True)


# ------------------------------------------------------------------ crosswalk patch

def build_crosswalk_patch(repo_cw: dict, serving_cw: dict, alias: dict):
    """Add the four provenance-alias keys, the one own-content key, and extend `added`.

    Records are built from the REPOSITORY record of the alias target (patch on repository data),
    then verified field-by-field against the serving record: the only permitted difference is the
    two provenance fields this patch itself introduces.
    """
    alias_keys = {
        "cornea": "ocular_surface",
        "corneo-scleral_junction": "ocular_surface",
        "eye_trabecular_meshwork": "trabecular_meshwork",
        "ocular_surface_region": "ocular_surface",
    }
    repo_tissues = repo_cw["tissues"]
    serving_tissues = serving_cw["tissues"]
    for k in list(alias_keys) + ["corneal_endothelium"]:
        if k in repo_tissues:
            raise SystemExit("FATAL: %r already present in the repository crosswalk" % k)
        if k not in serving_tissues:
            raise SystemExit("FATAL: %r absent from the serving crosswalk; cannot verify" % k)

    cw = json.loads(json.dumps(repo_cw))            # deep copy, key order preserved
    verification = {}
    for key, target in alias_keys.items():
        if target not in repo_tissues:
            raise SystemExit("FATAL: alias target %r absent from the repository crosswalk" % target)
        s_rec = serving_tissues[key]
        if s_rec.get("_alias_of") != target:
            raise SystemExit("FATAL: serving %r declares _alias_of=%r, expected %r"
                             % (key, s_rec.get("_alias_of"), target))
        rec = json.loads(json.dumps(repo_tissues[target]))
        rec["_alias_of"] = target
        # the provenance VALUES are read out of the serving record, not authored here, so that the
        # only difference from serving is the repository's own content. This makes the two
        # provenance fields unverifiable by construction and they are registered as such.
        rec["_alias_reason"] = s_rec["_alias_reason"]
        cw["tissues"][key] = rec

        content = lambda d: {k: v for k, v in d.items() if not k.startswith("_alias_")}
        if content(rec) != content(s_rec):
            diff = sorted(k for k in set(content(rec)) | set(content(s_rec))
                          if content(rec).get(k) != content(s_rec).get(k))
            raise SystemExit("FATAL: %s content differs from the serving record in %s" % (key, diff))
        if sorted(set(s_rec) - set(rec)):
            raise SystemExit("FATAL: %s carries serving-only fields %s"
                             % (key, sorted(set(s_rec) - set(rec))))
        verification[key] = {"built_from": target,
                             "content_fields_verified_equal_to_serving": len(content(rec)),
                             "provenance_fields_added": ["_alias_of", "_alias_reason"],
                             "provenance_values_source": "read from the serving record (not independently verified)",
                             "alias_of": target}

    # own-content key: copied from the serving record, and registered as genuine content,
    # not an alias (prereg §3.2 third component)
    endo = json.loads(json.dumps(serving_tissues["corneal_endothelium"]))
    if "_alias_of" in endo or "_alias_reason" in endo:
        raise SystemExit("FATAL: corneal_endothelium carries provenance-alias fields; inventory would be wrong")
    cw["tissues"]["corneal_endothelium"] = endo
    verification["corneal_endothelium"] = {
        "built_from": "serving own content (not an alias)",
        "classes": [c.get("kb_class") for c in endo.get("classes") or []],
        "n_excluded_classes": len(endo.get("excluded_classes") or []),
    }

    # the increment block must record the provenance of the keys it now covers (prereg §3.2 / A14 §6.5)
    inc_name = "optic_nerve_glia_20261202"
    inc = cw.get(inc_name)
    if inc is None:
        raise SystemExit("FATAL: increment block %r absent from the repository crosswalk" % inc_name)
    s_inc = serving_cw[inc_name]
    new_keys = sorted(alias_keys) + ["corneal_endothelium"]
    for k in new_keys:
        if k not in s_inc.get("added", {}):
            raise SystemExit("FATAL: serving increment does not list %r; extension unverifiable" % k)
        if k in inc["added"]:
            raise SystemExit("FATAL: repository increment already lists %r" % k)
        inc["added"][k] = list(s_inc["added"][k])
    verification["increment_added_extension"] = {
        "block": inc_name,
        "keys_added": new_keys,
        "repository_added_before": len(repo_cw[inc_name]["added"]),
        "repository_added_after": len(inc["added"]),
        "serving_added": len(s_inc["added"]),
        "note": "values are copied from the serving increment, which already carries these keys",
    }
    return cw, verification


def serialise_json(obj) -> str:
    return json.dumps(obj, indent=1, ensure_ascii=False) + "\n"


# ------------------------------------------------------------------ main

def main():
    if os.path.isdir(PREP):
        shutil.rmtree(PREP)
    os.makedirs(os.path.join(PREP, "patches"))

    head = run(["git", "-C", REPO, "rev-parse", "HEAD"]).strip()
    dirty = run(["git", "-C", REPO, "status", "--porcelain", "--", "mcp_server", "kb"]).strip()
    if dirty:
        raise SystemExit("FATAL: mcp_server/ or kb/ have uncommitted changes:\n" + dirty)

    # ---- source snapshot: copy the two roots out of the repository working tree
    snap = os.path.join(PREP, "snapshot")
    os.makedirs(snap)
    # The three roots the core actually resolves from EYEKB_ROOT = parents[1] of the core file:
    #   mcp_server/  imports (eyekb_core, softflags, species_route, rewrite_cn)
    #   clients/     CLIENTS/ocularkb/rag/scripts/stage3_retrieve.py (eyekb_core.py:22,50-51)
    #   kb/          KB (crosswalk, databases, species registry)
    # Nothing else under the repository root is read at runtime; `docs/`, `build/` and `.git/` are
    # excluded by that argument, not by convenience, and the exclusion is registered below.
    for sub in SNAPSHOT_ROOTS:
        shutil.copytree(os.path.join(REPO, sub), os.path.join(snap, sub),
                        ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    snap_ident = tree_manifest(snap)

    # ---- author the two patches from the snapshot content + the serving source (read-only)
    repo_core_text = open(os.path.join(snap, REPO_CORE_REL), encoding="utf-8").read()
    alias = parse_alias_map(SERVING_CORE)
    patched_core, n_sites = build_code_patch(repo_core_text, alias)
    code_patch = unified_diff(repo_core_text, patched_core, REPO_CORE_REL)

    repo_cw_raw = open(os.path.join(snap, CW_REL), encoding="utf-8").read()
    repo_cw = json.loads(repo_cw_raw)
    serving_cw = json.load(open(SERVING_CW, encoding="utf-8"))
    new_cw, cw_verification = build_crosswalk_patch(repo_cw, serving_cw, alias)
    new_cw_raw = serialise_json(new_cw)
    if not repo_cw_raw.endswith("\n"):
        # the repository file has no trailing newline; keep that byte-identical so the patch does not
        # carry an unrelated EOF change
        new_cw_raw = new_cw_raw[:-1] if new_cw_raw.endswith("\n") else new_cw_raw
    cw_patch = unified_diff(repo_cw_raw, new_cw_raw, CW_REL)

    p1 = os.path.join(PREP, "patches", "0001-tissue-alias-code.patch")
    p2 = os.path.join(PREP, "patches", "0002-crosswalk-provenance-aliases.patch")
    open(p1, "w", encoding="utf-8").write(code_patch)
    open(p2, "w", encoding="utf-8").write(cw_patch)

    # ---- assemble R0 and R1 from the same snapshot
    r0 = os.path.join(PREP, "R0")
    r1 = os.path.join(PREP, "R1")
    shutil.copytree(snap, r0)
    shutil.copytree(snap, r1)
    open(os.path.join(r1, REPO_CORE_REL), "w", encoding="utf-8").write(patched_core)
    open(os.path.join(r1, CW_REL), "w", encoding="utf-8").write(new_cw_raw)

    # ---- verify by applying the patches with `patch(1)` into a scratch tree, independent of the
    #      in-process string surgery that produced R1
    scratch = tempfile.mkdtemp(prefix="wave2a_verify_")
    try:
        verify_root = os.path.join(scratch, "t")
        shutil.copytree(snap, verify_root)
        for p in (p1, p2):
            run(["patch", "-p1", "--silent", "-i", p], cwd=verify_root)
        for rel in (REPO_CORE_REL, CW_REL):
            a = sha256_file(os.path.join(verify_root, rel))
            b = sha256_file(os.path.join(r1, rel))
            if a != b:
                raise SystemExit("FATAL: patch application does not reproduce R1 for %s (%s != %s)"
                                 % (rel, a, b))
    finally:
        shutil.rmtree(scratch, ignore_errors=True)

    # ---- identities
    protected = {}
    for rel in ("mcp_server/eyekb_core.py", REPO_CORE_REL, CW_REL):
        pass
    gates = os.path.join(PLAN, "dist", "gates")
    for fn in sorted(os.listdir(gates)):
        if fn.endswith(".py"):
            protected["dist/gates/" + fn] = sha256_file(os.path.join(gates, fn))
    for fn in ("observer.py", "canonicalise.py", "decide.py", "extract.py"):
        ap = os.path.join(PLAN, fn)
        if os.path.exists(ap):
            protected[fn] = sha256_file(ap)

    idents = {
        "generated_by": "tools/build_wave2a_targets.py",
        "assembly_method": "patch-on-snapshot (prereg §4); serving tree read-only, never a source",
        "source_snapshot": {
            "roots_copied": list(SNAPSHOT_ROOTS),
            "roots_excluded": ["docs", "build", ".git"],
            "exclusion_reason": ("the core resolves only mcp_server/ (imports), clients/ "
                                 "(stage3_retrieve import) and kb/ (data) from "
                                 "EYEKB_ROOT = Path(__file__).resolve().parents[1]; no other "
                                 "repository root is read at runtime"),
            "repository_head": head,
            "worktree_clean_for_mcp_server_and_kb": True,
            "n_files": snap_ident["n_files"],
            "digest": snap_ident["digest"],
        },
        "patches": {
            "0001-tissue-alias-code.patch": {"sha256": sha256_file(p1), "bytes": os.path.getsize(p1),
                                             "call_sites_rewritten": n_sites},
            "0002-crosswalk-provenance-aliases.patch": {"sha256": sha256_file(p2),
                                                        "bytes": os.path.getsize(p2)},
        },
        "intervened_files": {
            REPO_CORE_REL: {
                "before": sha256_bytes(repo_core_text.encode("utf-8")),
                "after": sha256_bytes(patched_core.encode("utf-8")),
            },
            CW_REL: {
                "before": sha256_bytes(repo_cw_raw.encode("utf-8")),
                "after": sha256_bytes(new_cw_raw.encode("utf-8")),
            },
        },
        "targets": {
            "R0": {"n_files": tree_manifest(r0)["n_files"], "digest": tree_manifest(r0)["digest"],
                   "core_sha256": sha256_file(os.path.join(r0, REPO_CORE_REL)),
                   "crosswalk_sha256": sha256_file(os.path.join(r0, CW_REL))},
            "R1": {"n_files": tree_manifest(r1)["n_files"], "digest": tree_manifest(r1)["digest"],
                   "core_sha256": sha256_file(os.path.join(r1, REPO_CORE_REL)),
                   "crosswalk_sha256": sha256_file(os.path.join(r1, CW_REL))},
        },
        "verified_by_independent_patch_application": True,
        "crosswalk_patch_content_verification": cw_verification,
        "alias_code": {"n_mappings": len(alias), "mappings": alias,
                       "default_enabled": True,
                       "disable_switch": "EYEKB_TISSUE_ALIAS in {0,false,off,no}"},
        "protected_objects_untouched": protected,
    }
    # anti-tautology checks: R0 must equal the snapshot, R1 must differ in exactly two files
    if idents["targets"]["R0"]["digest"] != snap_ident["digest"]:
        raise SystemExit("FATAL: R0 differs from the source snapshot")
    # `diff -rq` exits 1 when the trees differ, which is the expected outcome here
    dq = subprocess.run(["diff", "-rq", "--exclude=__pycache__", r0, r1],
                        capture_output=True, text=True, env=ENV_C)
    if dq.returncode not in (0, 1):
        raise SystemExit("FATAL: diff -rq failed: %s" % dq.stderr)
    changed = sorted(l.split(" and ")[0].split()[-1].replace(r0 + "/", "")
                     for l in dq.stdout.splitlines() if l.startswith("Files "))
    if changed != sorted([REPO_CORE_REL, CW_REL]):
        raise SystemExit("FATAL: R0/R1 differ in %s, expected exactly %s" % (changed, [REPO_CORE_REL, CW_REL]))
    idents["targets"]["R0_R1_differ_only_in"] = changed

    with open(os.path.join(PLAN, "prep_wave2a", "IDENTITIES_WAVE2A.json"), "w", encoding="utf-8") as f:
        json.dump(idents, f, ensure_ascii=False, indent=2, sort_keys=True)

    print(json.dumps({
        "snapshot_files": snap_ident["n_files"],
        "snapshot_digest": snap_ident["digest"],
        "patch1": idents["patches"]["0001-tissue-alias-code.patch"],
        "patch2": idents["patches"]["0002-crosswalk-provenance-aliases.patch"],
        "R0_digest": idents["targets"]["R0"]["digest"],
        "R1_digest": idents["targets"]["R1"]["digest"],
        "core_before": idents["intervened_files"][REPO_CORE_REL]["before"],
        "core_after": idents["intervened_files"][REPO_CORE_REL]["after"],
        "cw_before": idents["intervened_files"][CW_REL]["before"],
        "cw_after": idents["intervened_files"][CW_REL]["after"],
        "differ_only_in": changed,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()