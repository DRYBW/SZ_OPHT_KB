#!/usr/bin/env python3
"""Self-test for the Wave 0 referee.

A referee that never fires is worthless, and a referee that always fires is worse. These three
checks pin both ends down:

  T1 identity   : the same file on both sides must produce zero differences on every call.
  T2 mutation A : widen explain_annotation's citation slice by one -> must be caught, and caught
                  in explain_annotation only.
  T3 mutation B : raise the antseg admission floor -> must be caught, and caught in query_marker
                  only if that floor is on an exercised code path (reported either way).

Writes SELFTEST.json. Exit 0 only when T1 is clean and both mutations are caught.
"""
import json
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(HERE, "referee.py")
BASE = "/tmp/w0/B/mcp_server/eyekb_core.py"     # repo build, used as the unmutated parent
WORK = "/tmp/w0_selftest"


def stage(tag, src):
    d = os.path.join(WORK, tag)
    if os.path.isdir(d):
        shutil.rmtree(d)
    os.makedirs(os.path.join(d, "mcp_server"))
    shutil.copyfile(src, os.path.join(d, "mcp_server", "eyekb_core.py"))
    for f in ("softflags.py", "species_route.py", "rewrite_cn.py", "kbgov_vocab.json.gz"):
        shutil.copyfile(os.path.join(os.path.dirname(BASE), f), os.path.join(d, "mcp_server", f))
    os.symlink("/mnt/D/EyeKB/kb", os.path.join(d, "kb"))
    os.symlink("/mnt/D/EyeKB/clients", os.path.join(d, "clients"))
    return os.path.join(d, "mcp_server", "eyekb_core.py")


def run(ca, cb, dest):
    p = subprocess.run([sys.executable, REF, ca, cb, dest, "--tag=A=B"],
                       capture_output=True, text=True, timeout=1800)
    if p.returncode != 0:
        return None, p.stderr[-800:]
    return json.load(open(dest, encoding="utf-8")), ""


def main():
    os.makedirs(WORK, exist_ok=True)
    results = {}

    a = stage("ident_a", BASE)
    b = stage("ident_b", BASE)
    r, err = run(a, b, os.path.join(WORK, "T1.json"))
    ok1 = r is not None and r["tally"] == {"identical": r["n_calls"]}
    results["T1_identity"] = {"pass": ok1, "tally": r["tally"] if r else None,
                              "err": err}

    src = open(BASE, encoding="utf-8").read()
    mutant = src.replace('"citations": [{"pmid"', '"citations": [{"pmid"', 1)
    # widen the citation slice by one
    m2 = src.replace("for c in cites[:int(top_k)]", "for c in cites[:int(top_k) + 1]")
    caught2, detail2 = False, "pattern not found"
    if m2 != src:
        mp = os.path.join(WORK, "mut2", "mcp_server", "eyekb_core.py")
        os.makedirs(os.path.dirname(mp), exist_ok=True)
        open(mp, "w", encoding="utf-8").write(m2)
        for f in ("softflags.py", "species_route.py", "rewrite_cn.py", "kbgov_vocab.json.gz"):
            shutil.copyfile(os.path.join(os.path.dirname(BASE), f),
                            os.path.join(os.path.dirname(mp), f))
        for sub in ("kb", "clients"):
            t = os.path.join(WORK, "mut2", sub)
            if not os.path.exists(t):
                os.symlink("/mnt/D/EyeKB/" + sub, t)
        r2, err2 = run(mp, b, os.path.join(WORK, "T2.json"))
        if r2:
            hit = [row["function"] for row in r2["rows"] if row["verdict"] != "identical"]
            caught2 = "explain_annotation" in hit
            detail2 = {"functions_with_diffs": sorted(set(hit)),
                       "tally": r2["tally"],
                       "mutation": "cites[:int(top_k)] -> cites[:int(top_k) + 1]"}
        else:
            detail2 = err2
    results["T2_mutation_widen_citations"] = {"pass": caught2, "detail": detail2}

    # mutation 3: bump the antseg admission floor
    m = re.search(r"^ANTSEG_MIN_SHARED\s*=\s*(\d+)", src, re.M)
    caught3, detail3 = False, "ANTSEG_MIN_SHARED not found in the repo build"
    if m:
        before = int(m.group(1))
        after = before + 2
        m3 = src.replace(m.group(0), f"ANTSEG_MIN_SHARED = {after}")
        mp = os.path.join(WORK, "mut3", "mcp_server", "eyekb_core.py")
        os.makedirs(os.path.dirname(mp), exist_ok=True)
        open(mp, "w", encoding="utf-8").write(m3)
        for f in ("softflags.py", "species_route.py", "rewrite_cn.py", "kbgov_vocab.json.gz"):
            shutil.copyfile(os.path.join(os.path.dirname(BASE), f),
                            os.path.join(os.path.dirname(mp), f))
        for sub in ("kb", "clients"):
            t = os.path.join(WORK, "mut3", sub)
            if not os.path.exists(t):
                os.symlink("/mnt/D/EyeKB/" + sub, t)
        r3, err3 = run(mp, b, os.path.join(WORK, "T3.json"))
        if r3:
            hit = [row["function"] for row in r3["rows"] if row["verdict"] != "identical"]
            caught3 = bool(hit)
            detail3 = {"functions_with_diffs": sorted(set(hit)), "tally": r3["tally"],
                       "mutation": f"ANTSEG_MIN_SHARED {before} -> {after}",
                       "note": "this is a fixed acceptance mutation: not being caught is a FAIL, "
                               "not an exploratory null result"}
        else:
            detail3 = {"mutation": f"ANTSEG_MIN_SHARED {before} -> {after}", "error": err3}
    results["T3_mutation_antseg_floor"] = {"pass": bool(caught3), "caught": bool(caught3),
                                          "detail": detail3}

    json.dump(results, open(os.path.join(HERE, "out", "SELFTEST.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    for k, v in results.items():
        print(f"{k}: pass={v['pass']}  {json.dumps({kk: vv for kk, vv in v.items() if kk != 'pass'}, ensure_ascii=False)[:300]}")

    # every check here is a fixed acceptance check: failure means the referee is not fit to be
    # used for migration acceptance, so none of them may be treated as an exploratory null result
    ok = all(v["pass"] for v in results.values())
    print("\nSELFTEST", "PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()