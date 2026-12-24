#!/usr/bin/env python3
"""S2 (round 2): GEO metadata rescan, 2026-12-24.

P1 ocular surface (same 3 queries as round 1, re-run today) + P2 other adult eye tissues
(sclera / lacrimal / eyelid / iris / ciliary body / trabecular meshwork / choroid / lens /
vitreous / uvea). All Homo sapiens + gse[Entry Type]; modality = single cell OR single nucleus.

Writes:
  geo2_p1_ids_20261224.json       P1 id lists
  geo2_p2_ids_20261224.json       P2 id lists (per tissue + union)
  geo2_esummary_20261224.json     esummary for all ids (P1 union + P2 union)
"""
import json, os, time, urllib.request, urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"

OS = ('(cornea[All Fields] OR corneal[All Fields] OR conjunctiva[All Fields] OR conjunctival[All Fields] '
      'OR limbus[All Fields] OR limbal[All Fields] OR "ocular surface"[All Fields])')
SN = ('("single nucleus"[All Fields] OR "single-nucleus"[All Fields] OR "single nuclei"[All Fields] '
      'OR "single-nuclei"[All Fields] OR snRNA[All Fields] OR "snRNA-seq"[All Fields] OR "snRNAseq"[All Fields])')
SC = ('("single cell"[All Fields] OR "single-cell"[All Fields] OR scRNA[All Fields] OR "scRNA-seq"[All Fields] '
      'OR scRNAseq[All Fields])')

P2_TERMS = {
    "sclera": '(sclera[All Fields] OR scleral[All Fields])',
    "lacrimal": '(lacrimal[All Fields])',
    "eyelid": '(eyelid[All Fields] OR palpebral[All Fields])',
    "iris": '(iris[All Fields])',
    "ciliary_body": '("ciliary body"[All Fields] OR ciliary[All Fields])',
    "trabecular_meshwork": '("trabecular meshwork"[All Fields] OR trabecular[All Fields])',
    "choroid": '(choroid[All Fields] OR choroidal[All Fields])',
    "lens": '(lens[All Fields])',
    "vitreous": '(vitreous[All Fields])',
    "uvea": '(uvea[All Fields] OR uveal[All Fields])',
    "anterior_segment": '("anterior segment"[All Fields])',
}

QUERIES_P1 = {
    "os_sn": f'{OS} AND {SN} AND "Homo sapiens"[Organism] AND gse[Entry Type]',
    "os_sc": f'{OS} AND {SC} AND "Homo sapiens"[Organism] AND gse[Entry Type]',
    "os_sc_all": f'{OS} AND "Homo sapiens"[Organism] AND gse[Entry Type]',
}
QUERIES_P2 = {
    k: f'{v} AND ({SC} OR {SN}) AND "Homo sapiens"[Organism] AND gse[Entry Type]'
    for k, v in P2_TERMS.items()
}


def fetch(url):
    for i in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=90) as r:
                return r.read().decode()
        except Exception as e:
            print("retry", i, e)
            time.sleep(5)
    raise RuntimeError(url)


def esearch(term, retmax=2000):
    q = urllib.parse.urlencode({"db": "gds", "term": term, "retmode": "json", "retmax": retmax})
    return json.loads(fetch(BASE + "esearch.fcgi?" + q))["esearchresult"]


def esummary(ids):
    out = {}
    for i in range(0, len(ids), 100):
        chunk = ids[i:i + 100]
        q = urllib.parse.urlencode({"db": "gds", "id": ",".join(chunk), "retmode": "json"})
        j = json.loads(fetch(BASE + "esummary.fcgi?" + q))
        out.update(j.get("result", {}))
        time.sleep(0.4)
    return out


def main():
    p1 = {}
    for k, term in QUERIES_P1.items():
        r = esearch(term)
        p1[k] = r["idlist"]
        print("P1", k, "count=", r["count"], "returned=", len(r["idlist"]))
        time.sleep(0.5)
    json.dump(p1, open(os.path.join(HERE, "geo2_p1_ids_20261224.json"), "w"))

    p2 = {}
    for k, term in QUERIES_P2.items():
        r = esearch(term)
        p2[k] = r["idlist"]
        print("P2", k, "count=", r["count"], "returned=", len(r["idlist"]))
        time.sleep(0.5)
    json.dump(p2, open(os.path.join(HERE, "geo2_p2_ids_20261224.json"), "w"))

    u1 = sorted(set(p1["os_sn"]) | set(p1["os_sc"]) | set(p1["os_sc_all"]))
    u2 = sorted(set().union(*[set(v) for v in p2.values()]))
    print("P1 union", len(u1), "P2 union", len(u2))
    allids = sorted(set(u1) | set(u2))
    summ = esummary(allids)
    json.dump(summ, open(os.path.join(HERE, "geo2_esummary_20261224.json"), "w"))
    print("summaries", len(summ))


if __name__ == "__main__":
    main()
