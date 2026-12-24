#!/usr/bin/env python3
"""S6: BioStudies / ArrayExpress metadata rescan (2026-12-24) for P1 and P2 eye tissues."""
import json, os, time, urllib.request, urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
API = "https://www.ebi.ac.uk/biostudies/api/v1/search"
TERMS = {
    "P1": ["cornea", "conjunctiva", "limbus", "ocular surface"],
    "P2": ["sclera", "lacrimal", "eyelid", "iris", "ciliary body", "trabecular meshwork",
           "choroid", "lens", "vitreous", "uvea", "anterior segment"],
}


def search(term, page_size=100):
    q = urllib.parse.urlencode({"query": term, "pageSize": page_size, "page": 1})
    req = urllib.request.Request(f"{API}?{q}", headers={"Accept": "application/json", "User-Agent": "Mozilla/5.0"})
    for i in range(4):
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
                return json.loads(r.read().decode())
        except Exception as e:
            print("retry", i, e)
            time.sleep(4)
    raise RuntimeError(term)


def main():
    out = {}
    for grp, terms in TERMS.items():
        for t in terms:
            j = search(t)
            hits = j.get("hits", [])
            total = j.get("totalHits")
            print(grp, t, "total", total, "returned", len(hits))
            keep = []
            for h in hits:
                title = h.get("title") or ""
                keep.append({"accno": h.get("accession"), "title": title[:200],
                             "type": h.get("type"), "released": h.get("released") or h.get("release_time")})
            out.setdefault(grp, {})[t] = {"total": total, "hits": keep}
            time.sleep(0.4)
    json.dump(out, open(os.path.join(HERE, "biostudies_eye_rescan_20261224.json"), "w"), ensure_ascii=False, indent=1)
    # print eye + single-cell-ish candidates
    import re
    KEY = re.compile(r"cornea|conjunctiv|limb|sclera|lacrimal|eyelid|iris|ciliary body|trabecular|choroid|uvea|\blens\b|vitreous|anterior segment", re.I)
    SC = re.compile(r"single[- ]cell|single[- ]nucle|scRNA|snRNA|10x|chromium", re.I)
    seen = {}
    for grp, d in out.items():
        for t, v in d.items():
            for h in v["hits"]:
                if h["accno"] and h["accno"] not in seen and KEY.search(h["title"]) and SC.search(h["title"]):
                    seen[h["accno"]] = (t, h["title"])
    print("\nBioStudies eye + single-cell titles:", len(seen))
    for a, (t, title) in seen.items():
        print(" ", a, "|", t, "|", title[:130])


if __name__ == "__main__":
    main()
