#!/usr/bin/env python3
"""S4: GSA-Human metadata rescan (2026-12-24), sample-level search -> unique studies.

POST /gsa-human/advanced-search/api/search/advanced with tissue_facet values covering
P1 (cornea/conjunctiva/limbus) and P2 (sclera/lacrimal/eyelid/iris/ciliary body/TM/choroid/lens/vitreous/uvea).
Zero data download; metadata only.
"""
import json, os, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
API = "https://ngdc.cncb.ac.cn/gsa-human/advanced-search/api/search/advanced"
TISSUES = ["Cornea", "cornea", "corneal", "conjunctiva", "Conjunctiva", "limbus", "Limbus",
           "sclera", "lacrimal gland", "lacrimal", "eyelid", "iris", "ciliary body",
           "Trab meshwork", "trabecular meshwork", "choroid", "Choroid", "uvea", "lens",
           "vitreous humor", "anterior segment"]


def post(page, size=50):
    body = json.dumps({"filters": {"tissue_facet": TISSUES}, "entryType": "study",
                       "size": size, "page": page}).encode()
    req = urllib.request.Request(API, data=body, headers={
        "Content-Type": "application/json", "User-Agent": "Mozilla/5.0"})
    for i in range(3):
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
                return json.loads(r.read().decode())
        except Exception as e:
            print("retry", i, e)
            time.sleep(4)
    raise RuntimeError("gsa search failed")


def main():
    first = post(1)
    res = first["result"]
    total_pages = res.get("totalPages") or 1
    print("total(sample rows):", res.get("total"), "pages:", total_pages)
    rows = list(res["results"])
    for p in range(2, total_pages + 1):
        time.sleep(0.5)
        r = post(p)
        rows.extend(r["result"]["results"])
    print("sample rows fetched:", len(rows))
    studies = {}
    for r in rows:
        k = r.get("prj_accession") or str(r.get("study_id"))
        s = studies.setdefault(k, {
            "prj_accession": k, "study_id": r.get("study_id"), "study_title": r.get("study_title"),
            "study_tissue_list": set(), "n_samples_hit": 0, "n_runs_reported": r.get("study_run_count"),
            "lib_design": r.get("lib_design"), "descriptions": set(),
        })
        s["study_tissue_list"].update(r.get("study_tissue_list") or [])
        s["n_samples_hit"] += 1
        if r.get("public_description"):
            s["descriptions"].add(r["public_description"][:200])
    out = []
    for k, s in studies.items():
        s["study_tissue_list"] = sorted(s["study_tissue_list"])
        s["descriptions"] = sorted(s["descriptions"])[:3]
        out.append(s)
    out.sort(key=lambda x: x["prj_accession"])
    json.dump(out, open(os.path.join(HERE, "gsah_eye_studies_20261224.json"), "w"), ensure_ascii=False, indent=1)
    print("unique studies:", len(out))
    for s in out:
        print(s["prj_accession"], "|", ",".join(s["study_tissue_list"]), "|", (s["study_title"] or "")[:100])


if __name__ == "__main__":
    main()
