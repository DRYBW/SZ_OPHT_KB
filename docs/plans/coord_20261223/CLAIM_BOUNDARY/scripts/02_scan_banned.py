#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CLAIM_BOUNDARY / 02_scan_banned.py
按 BANNED_PHRASES.tsv 扫描稿件/草稿：字面/正则、英文大小写不敏感。

用法:
  /usr/bin/python3 02_scan_banned.py <file-or-dir> [more ...] [--exclude PATTERN ...] [--json]

退出码: 0 = 无 BANNED 命中（QUALIFY 只是提示，不影响 rc）；1 = 有 BANNED 命中；2 = 用法错误。

说明:
  - 本脚本自身、BANNED_PHRASES.tsv、CLAIMS_v2.tsv 永远跳过（它们不含待查稿件的句子，
    且表格里必然出现被禁字面）。
  - 被扫描目录里若是本交付目录，请加 --exclude REPORT_CLAIM_BOUNDARY（该报告用引号复述禁写词）。
  - 只做文本匹配，不做语义判断：命中 = 需要人/模型复核，不等于稿件一定错。
"""
import argparse, csv, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TABLE = os.path.join(ROOT, "BANNED_PHRASES.tsv")
SKIP_BASENAMES = {"BANNED_PHRASES.tsv", "CLAIMS_v2.tsv", "02_scan_banned.py"}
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
    ap.add_argument("--max-hits-per-file-rule", type=int, default=3)
    a = ap.parse_args(argv)

    rules = load_rules()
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
        print(json.dumps(dict(files_scanned=nfiles, n_banned=len(banned), n_qualify=len(qual),
                              hits=hits), ensure_ascii=False, indent=2))
    else:
        print(f"files_scanned={nfiles}  BANNED_hits={len(banned)}  QUALIFY_hits={len(qual)}")
        for h in banned:
            print(f"[BANNED {h['phrase_id']}/{h['lang']}] {os.path.basename(h['file'])}:{h['line']}  «{h['pattern']}»")
            print(f"    → 替代: {h['alt']}")
        for h in qual:
            print(f"[QUALIFY {h['phrase_id']}/{h['lang']}] {os.path.basename(h['file'])}:{h['line']}  «{h['pattern']}»")
            print(f"    → 需带限定: {h['alt']}")
    return 1 if banned else 0


if __name__ == "__main__":
    sys.exit(main())
