#!/usr/bin/env python3
"""S5: SRA metadata rescan (2026-12-24): P1 ocular surface + P2 single-cell eye tissue runs -> studies."""
import json, os, re, time, urllib.request, urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
B = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
SC = ('("single cell"[All Fields] OR "single-cell"[All Fields] OR "single nucleus"[All Fields] '
      'OR "single-nucleus"[All Fields] OR scRNA[All Fields] OR snRNA[All Fields] OR "10x"[All Fields])')
Q = {
    "p1": ('(cornea[All Fields] OR corneal[All Fields] OR conjunctiva[All Fields] OR conjunctival[All Fields] '
           'OR limbus[All Fields] OR limbal[All Fields] OR "ocular surface"[All Fields]) AND "Homo sapiens"[Organism]'),
    "p2sc": ('(sclera[All Fields] OR lacrimal[All Fields] OR eyelid[All Fields] OR iris[All Fields] '
             'OR "ciliary body"[All Fields] OR "trabecular meshwork"[All Fields] OR choroid[All Fields] '
             'OR lens[All Fields] OR vitreous[All Fields] OR uvea[All Fields]) AND ' + SC +
             ' AND "Homo sapiens"[Organism]'),
}
STUDY_RE = re.compile(r'<Study acc="([^"]+)" name="([^"]*)"')


def fetch(url):
    for i in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=120) as r:
                return r.read().decode()
        except Exception as e:
            print("retry", i, e)
            time.sleep(5)
    raise RuntimeError(url)


def esearch(term, retmax=5000):
    q = urllib.parse.urlencode({"db": "sra", "term": term, "retmode": "json", "retmax": retmax})
    return json.loads(fetch(B + "esearch.fcgi?" + q))["esearchresult"]


def esummary(ids):
    out = {}
    for i in range(0, len(ids), 100):
        q = urllib.parse.urlencode({"db": "sra", "id": ",".join(ids[i:i + 100]), "retmode": "json"})
        j = json.loads(fetch(B + "esummary.fcgi?" + q))
        out.update(j.get("result", {}))
        time.sleep(0.3)
    return out


def main():
    studies = {}
    counts = {}
    for k, term in Q.items():
        r = esearch(term)
        counts[k] = int(r["count"])
        ids = r["idlist"]
        print(k, "count", r["count"], "fetched", len(ids))
        s = esummary(ids)
        for uid, d in s.items():
            if uid == "uids":
                continue
            m = STUDY_RE.search(d.get("expxml") or "")
            if m:
                acc, name = m.group(1), m.group(2)
                if acc not in studies:
                    studies[acc] = {"study": acc, "title": name[:200], "queries": []}
                if k not in studies[acc]["queries"]:
                    studies[acc]["queries"].append(k)
        time.sleep(0.5)
    out = {"counts": counts, "n_studies": len(studies), "studies": studies}
    json.dump(out, open(os.path.join(HERE, "sra_eye_studies_20261224.json"), "w"), ensure_ascii=False, indent=1)
    r1 = json.load(open("/mnt/D/EyeKB/plans/coord_20261223/EXTCOHORT_SCOUT/work/sra_os_studies_20261223.json"))
    new = sorted(set(studies) - set(r1))
    print("studies", len(studies), "round1", len(r1), "new vs round1", len(new))
    for a in new[:60]:
        print(" ", a, studies[a]["title"][:110])


if __name__ == "__main__":
    main()
