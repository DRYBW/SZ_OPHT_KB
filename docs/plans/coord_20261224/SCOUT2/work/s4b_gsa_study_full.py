#!/usr/bin/env python3
"""S4b: GSA-Human full eye-tissue study-level rescan (2026-12-24).

Reuses the 27-value eye tissue facet list from plans/val_coverage_20261216/work_round2/gsah_tissue_full.py
(so counts are comparable) plus a few P2 terms. Saves study-level rows -> gsah_eye_studies_20261224.json
"""
import json, os, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
API = "https://ngdc.cncb.ac.cn/gsa-human/advanced-search/api/search/advanced"
EYE_TIS = ["Cornea", "Corneal epithelium", "EYE", "Eye", "Lens epithelium", "Retina", "Trabecular meshwork",
           "anterior chamber of the eye", "choroid", "ciliary body", "conjunctiva", "conjunctival epithelium",
           "cornea", "corneal epithelial cell", "epithelium, retinal pigment", "eye", "eyelid", "iris",
           "lens", "lens capsule", "neural retina", "retina", "retinal pigment epithelial cell",
           "retinal pigment epithelium", "sclera", "vitreous humor", "Retina",
           "lacrimal gland", "Lacrimal gland", "uvea", "anterior segment", "iris "]


def post(payload):
    req = urllib.request.Request(API, data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"})
    for i in range(3):
        try:
            return json.loads(urllib.request.urlopen(req, timeout=120).read().decode())
        except Exception as e:
            print("retry", i, e)
            time.sleep(4)
    raise RuntimeError("gsa query failed")


def main():
    rows, page = [], 1
    while True:
        d = post({"filters": {"tissue_facet": EYE_TIS}, "conditions": [], "page": page,
                  "size": 50, "entryType": "study"})
        r = d["result"]
        rows += r.get("results", [])
        tp = r.get("totalPages") or 1
        print("page", page, "of", tp, "rows", len(rows))
        if page >= tp:
            break
        page += 1
    json.dump(rows, open(os.path.join(HERE, "gsah_eye_rows_20261224.json"), "w"), ensure_ascii=False)
    seen = {}
    for x in rows:
        acc = x.get("study_accession")
        if not acc:
            continue
        s = seen.setdefault(acc, {
            "study_accession": acc, "study_title": x.get("study_title"),
            "tissues": set(), "strategies": set(), "platforms": set(),
            "individuals": x.get("study_individual_count"), "samples": x.get("study_sample_count"),
            "runs": x.get("study_run_count"), "size_gb": round((x.get("study_file_size") or 0) / 1024.0, 3),
            "release_date": x.get("release_date"), "access": x.get("is_controlled_access"),
            "prj": x.get("prj_accession"), "pub": [], "desc": (x.get("study_description") or "")[:700],
            "donors": set(), "diseases": set(),
        })
        s["tissues"].update(x.get("study_tissue_list") or [])
        s["strategies"].update(x.get("study_strategy_list") or [])
        s["platforms"].update(x.get("study_platform_list") or [])
        for p in (x.get("publications") or []):
            key = (p.get("pubmed_id"), p.get("doi"))
            if key not in [(q.get("pubmed_id"), q.get("doi")) for q in s["pub"]]:
                s["pub"].append(p)
        s["donors"].add(x.get("individual_name") or "")
        if x.get("disease_name"):
            s["diseases"].add(x.get("disease_name"))
    out = {}
    for a, s in seen.items():
        out[a] = {k: (sorted(v) if isinstance(v, set) else v) for k, v in s.items()}
    json.dump(out, open(os.path.join(HERE, "gsah_eye_studies_20261224.json"), "w"), ensure_ascii=False, indent=1)
    print("studies", len(out))
    for a, s in sorted(out.items(), key=lambda kv: (kv[1]["release_date"] or "")):
        print((s["release_date"] or "?")[:10], a, "| ind", s["individuals"], "| GB", s["size_gb"],
              "| ctrl", s["access"], "|", (s["study_title"] or "")[:90], "|", ",".join(s["tissues"][:4]))


if __name__ == "__main__":
    main()
