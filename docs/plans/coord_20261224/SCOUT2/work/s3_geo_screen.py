#!/usr/bin/env python3
"""S3: flatten GEO esummary (round 2) into a screen table + new-since-12-23 diff."""
import csv, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
R1 = "/mnt/D/EyeKB/plans/coord_20261223/EXTCOHORT_SCOUT/work/geo_os_ids_20261223.json"
USED = "/mnt/D/EyeKB/plans/toolbenchmark_20261014_retlatest/x8_logs/registered_union.txt"
TOOLBENCH = "/mnt/D/EyeKB/plans/toolbenchmark_20261014_retlatest/x8_logs/registered_toolbench.txt"

SC_RE = re.compile(r"single[- ]cell|single[- ]nucle|scRNA|snRNA|snRNAseq|10x|10X|chromium|drop-seq|smart-seq|seq-well|CITE-seq", re.I)
EXCL_TYPE = re.compile(r"Genome binding|SNP genotyping|methylation|array|non coding RNA|protein profiling|Expression profiling by RT-PCR|ChIP", re.I)


def main():
    es = json.load(open(os.path.join(HERE, "geo2_esummary_20261224.json")))
    p1 = json.load(open(os.path.join(HERE, "geo2_p1_ids_20261224.json")))
    p2 = json.load(open(os.path.join(HERE, "geo2_p2_ids_20261224.json")))
    r1 = json.load(open(R1))
    r1u = set(r1["os_sn"]) | set(r1["os_sc"]) | set(r1["os_sc_all"])
    u1 = set(p1["os_sn"]) | set(p1["os_sc"]) | set(p1["os_sc_all"])
    u2 = set().union(*[set(v) for v in p2.values()])
    used = {l.strip() for l in open(USED) if l.strip()} | {l.strip() for l in open(TOOLBENCH) if l.strip()}

    print("P1 ids now:", len(u1), "round1:", len(r1u))
    print("P1 new vs round1:", sorted(u1 - r1u), "removed:", sorted(r1u - u1))

    tissue_of = {}
    for t, ids in p2.items():
        for i in ids:
            tissue_of.setdefault(i, set()).add(t)

    rows = []
    for uid in sorted(u1 | u2):
        d = es.get(uid)
        if not d:
            continue
        txt = (d.get("title") or "") + " " + (d.get("summary") or "") + " " + (d.get("seriestitle") or "")
        rows.append({
            "uid": uid,
            "accession": d.get("accession"),
            "pdat": d.get("pdat"),
            "taxon": d.get("taxon"),
            "n_samples": d.get("n_samples"),
            "gdstype": d.get("gdstype"),
            "title": (d.get("title") or "").replace("\t", " "),
            "sc_term": "YES" if SC_RE.search(txt) else "NO",
            "used_registry": "USED" if d.get("accession") in used else "NEW",
            "p1": "P1" if uid in u1 else "",
            "p2_tissues": ";".join(sorted(tissue_of.get(uid, []))),
            "pubmed": ";".join(d.get("pubmedids") or []) if isinstance(d.get("pubmedids"), list) else (d.get("pubmedids") or ""),
            "suppfile": d.get("suppfile"),
            "uid_dir": d.get("uid"),
        })
    out = os.path.join(HERE, "geo2_screen_20261224.tsv")
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), delimiter="\t")
        w.writeheader()
        w.writerows(rows)
    print("rows:", len(rows), "->", out)

    # NEW since 12-23 by pdat
    recent = [r for r in rows if r["pdat"] and r["pdat"] >= "2026/12/20"]
    print("\nPDAT >= 2026/12/20:", len(recent))
    for r in sorted(recent, key=lambda x: x["pdat"]):
        print(" ", r["pdat"], r["accession"], r["taxon"], r["sc_term"], r["used_registry"], r["p1"], r["p2_tissues"], "|", r["title"][:90])

    # candidate shortlist: human + sc term + not used + not excluded type
    cand = [r for r in rows if r["taxon"] == "Homo sapiens" and r["sc_term"] == "YES"
            and r["used_registry"] == "NEW" and not EXCL_TYPE.search(r["gdstype"] or "")]
    print("\nshortlist (human+SC+NEW+not-excluded-type):", len(cand))
    for r in cand:
        print(" ", r["pdat"], r["accession"], r["p1"], "|", r["p2_tissues"], "|", r["title"][:110])
    with open(os.path.join(HERE, "geo2_shortlist_20261224.tsv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), delimiter="\t")
        w.writeheader()
        w.writerows(cand)


if __name__ == "__main__":
    main()
