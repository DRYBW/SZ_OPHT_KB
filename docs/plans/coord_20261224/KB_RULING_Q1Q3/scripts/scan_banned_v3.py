#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
KB_RULING_Q1Q3 / scan_banned_v3.py
按 BANNED_PHRASES_v3.tsv 扫描稿件/草稿（字面/正则，英文大小写不敏感）。

与上游 coord_20261223/CLAIM_BOUNDARY/scripts/02_scan_banned.py 的差异（仅三处，逐处登记）：
  1) TABLE 指向本目录 BANNED_PHRASES_v3.tsv（而非 v2）；
  2) SKIP_BASENAMES 扩到 v3 表/声明表与本目录脚本自身；
  3) 增加 --table 可选参数（默认本目录 v3 表）。
其余（lcased 匹配、rc 语义 0/1/2、QUALIFY 只提示不影响 rc）与 v2 一致。

用法:
  /usr/bin/python3 scripts/scan_banned_v3.py <file-or-dir> [more ...] [--exclude PATTERN ...] [--json]

退出码: 0 = 无 BANNED 命中；1 = 有 BANNED 命中；2 = 用法错误。
"""
import argparse, csv, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TABLE = os.path.join(ROOT, "BANNED_PHRASES_v3.tsv")
SKIP_BASENAMES = {"BANNED_PHRASES.tsv", "BANNED_PHRASES_v3.tsv", "CLAIMS_v2.tsv", "CLAIMS_v3.tsv",
                  "scan_banned_v3.py", "02_scan_banned.py"}
SKIP_DIRS = {".git", "__pycache__", "logs", "work"}


def load_rules(path=TABLE):
    rules = []
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            pat = row["pattern"]
            rx = re.compile(pat if row["match"] == "regex" else re.escape(pat), re.IGNORECASE)
            rules.append((row, rx))
    return rules


def iter_files(paths, excludes):
    ex_rx = [re.compile(e) for e in excludes]
    for p in paths:
        if os.path.isfile(p):
            if os.path.basename(p) in SKIP_BASENAMES:
                continue
            if any(r.search(p) for r in ex_rx):
                continue
            yield p
            continue
        for dp, dn, fn in os.walk(p):
            dn[:] = [d for d in dn if d not in SKIP_DIRS]
            for f in sorted(fn):
                fp = os.path.join(dp, f)
                if f in SKIP_BASENAMES:
                    continue
                if any(r.search(fp) for r in ex_rx):
                    continue
                yield fp


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--exclude", action="append", default=[])
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--table", default=TABLE)
    ap.add_argument("--max-hits-per-file-rule", type=int, default=3)
    a = ap.parse_args(argv)

    rules = load_rules(a.table)
    hits = []
    nfiles = 0
    for fp in iter_files(a.paths, a.exclude):
        try:
            with open(fp, encoding="utf-8", errors="replace") as fh:
                lines = fh.read().splitlines()
        except (IsADirectoryError, PermissionError, OSError):
            continue
        nfiles += 1
        per = {}
        for i, ln in enumerate(lines, 1):
            for row, rx in rules:
                if rx.search(ln):
                    key = (row["phrase_id"],)
                    per[key] = per.get(key, 0) + 1
                    if per[key] <= a.max_hits_per_file_rule:
                        hits.append(dict(phrase_id=row["phrase_id"], verdict=row["verdict"],
                                         lang=row["lang"], pattern=row["pattern"],
                                         file=fp, line=i,
                                         alt=row["allowed_alternative"],
                                         text=ln.strip()[:240]))

    banned = [h for h in hits if h["verdict"] == "BANNED"]
    qual = [h for h in hits if h["verdict"] == "QUALIFY"]
    if a.json:
        print(json.dumps(dict(files_scanned=nfiles, n_banned=len(banned), n_qualify=len(qual), hits=hits),
                         ensure_ascii=False, indent=2))
    else:
        print("files_scanned=%d  BANNED_hits=%d  QUALIFY_hits=%d" % (nfiles, len(banned), len(qual)))
        for h in banned:
            print("[BANNED %s/%s] %s:%d  «%s»" % (h["phrase_id"], h["lang"], os.path.basename(h["file"]), h["line"], h["pattern"]))
            print("    → 替代: %s" % h["alt"])
        for h in qual:
            print("[QUALIFY %s/%s] %s:%d  «%s»" % (h["phrase_id"], h["lang"], os.path.basename(h["file"]), h["line"], h["pattern"]))
            print("    → 需带限定: %s" % h["alt"])
    return 1 if banned else 0


if __name__ == "__main__":
    sys.exit(main())
