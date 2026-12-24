#!/usr/bin/env python3
"""S3: flatten GEO ocular-surface esummary, mark USED vs NEW, shortlist plausible candidates.

USED sources (union):
  - registered_union.txt (247) / registered_toolbench.txt (192)
  - evalset freeze accessions (grep'd list below, frozen 2026-09-24 + errata)
  - tree registry studies: CN-v2 7 studies (chen_*/sanes_* -> 0f7d022a + 63d03351 collections),
    CN-v3 chen_snrna, ON-v3/v4 (CXG 05e3d0fc HRA006282), etc.
Output: geo_os_screen_20261223.tsv + geo_os_new_shortlist_20261223.tsv
"""
import json, os, csv, re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
X8 = "/mnt/D/EyeKB/plans/toolbenchmark_20261014_retlatest/x8_logs"

EVALSET_ACC = {
    "GSE137400", "GSE155288", "GSE137537", "GSE148077", "GSE226108", "GSE243413",
    "GSE268630", "GSE165784", "GSE188280", "GSE196235", "GSE208434", "GSE265801",
    "GSE237204", "GSE199013", "GSE206026", "GSE338982", "GSE186433", "GSE157474",
}
TREE_ACC = {"GSE199013", "GSE299152", "GSE245561", "GSE294329"}
OS_TERMS = ["cornea", "corneal", "conjunctiv", "limbus", "limbal", "ocular surface"]

EXCL_TERMS = [
    "organoid", "ipsc", "induced pluripotent", "hesc", "embryonic stem", "es cell",
    "tumor", "tumour", "cancer", "carcinoma", "melanoma", "squamous cell carcinoma",
    "choroid plexus", "keratoconus", "pterygium", "fuchs", "bullous", "dystrophy",
]


def load_lines(p):
    s = set()
    with open(p, encoding="utf-8", errors="ignore") as f:
        for ln in f:
            a = ln.strip()
            if a:
                s.add(a.split("\t")[0].strip())
    return s


def main():
    used = load_lines(os.path.join(X8, "registered_union.txt")) | load_lines(os.path.join(X8, "registered_toolbench.txt"))
    used |= EVALSET_ACC | TREE_ACC
    esum = json.load(open(os.path.join(HERE, "geo_os_esummary_20261223.json")))
    rows = []
    for k, r in esum.items():
        if k == "uids":
            continue
        acc = r.get("accession", "")
        txt = ((r.get("title") or "") + " " + (r.get("summary") or "")).lower()
        rows.append({
            "accession": acc,
            "n_samples": r.get("n_samples"),
            "gdstype": r.get("gdstype"),
            "taxon": r.get("taxon"),
            "pdat": r.get("pdat"),
            "pubmedids": ";".join(r.get("pubmedids") or []),
            "bioproject": r.get("bioproject"),
            "platform": r.get("gpl") if not isinstance(r.get("gpl"), dict) else json.dumps(r.get("gpl")),
            "title": (r.get("title") or "")[:300],
            "summary": (r.get("summary") or "")[:600],
            "USED": "USED" if acc in used else "NEW",
            "os_term_hit": ";".join(t for t in OS_TERMS if t in txt),
        })
    rows.sort(key=lambda x: (x["USED"], x["accession"]))
    out = os.path.join(HERE, "geo_os_screen_20261223.tsv")
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), delimiter="\t")
        w.writeheader(); w.writerows(rows)
    new = [r for r in rows if r["USED"] == "NEW"]
    print("total", len(rows), "used", len(rows) - len(new), "new", len(new))
    # modality flag from gdstype + title/summary words
    SC = ["single cell", "single-cell", "scrna", "single nucleus", "single-nucleus", "snrna"]
    cand = []
    for r in new:
        if r["taxon"] != "Homo sapiens":
            continue
        gd = (r["gdstype"] or "").lower()
        if "expression profiling" not in gd and "single cell" not in gd:
            continue
        txt = (r["title"] + " " + r["summary"]).lower()
        if any(t in txt for t in EXCL_TERMS):
            continue
        if not any(s in txt or s in gd for s in SC):
            continue
        cand.append(r)
    print("NEW human single-cell-ish ocular-surface shortlist:", len(cand))
    for r in cand:
        print(f"  {r['accession']} n={r['n_samples']} | {r['gdstype']} | {r['pdat']} | {r['title'][:90]}")
    with open(os.path.join(HERE, "geo_os_new_shortlist_20261223.tsv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), delimiter="\t")
        w.writeheader(); w.writerows(cand)


if __name__ == "__main__":
    main()
