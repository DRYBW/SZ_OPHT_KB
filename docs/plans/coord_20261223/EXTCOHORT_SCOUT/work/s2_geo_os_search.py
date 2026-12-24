#!/usr/bin/env python3
"""S2: GEO metadata screen for ocular surface (cornea/conjunctiva/limbus), fresh 2026-12-23.

Queries (all metadata via eutils; zero data download):
  os_sn : ocular-surface terms AND single-nucleus terms AND Homo sapiens AND gse
  os_sc : ocular-surface terms AND single-cell terms AND Homo sapiens AND gse
  os_sc_all : ocular-surface terms AND Homo sapiens AND gse (no modality word; catches mixed)
Writes geo_os_ids_20261223.json, geo_os_esummary_20261223.json.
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

QUERIES = {
    "os_sn": f'{OS} AND {SN} AND "Homo sapiens"[Organism] AND gse[Entry Type]',
    "os_sc": f'{OS} AND {SC} AND "Homo sapiens"[Organism] AND gse[Entry Type]',
    "os_sc_all": f'{OS} AND "Homo sapiens"[Organism] AND gse[Entry Type]',
}


def fetch(url):
    for i in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=90) as r:
                return r.read().decode()
        except Exception as e:
            print("retry", i, e)
            time.sleep(4)
    raise RuntimeError(url)


def esearch(term, retmax=1000):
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
    allids = {}
    for k, term in QUERIES.items():
        r = esearch(term)
        allids[k] = r["idlist"]
        print(k, "count=", r["count"], "returned=", len(r["idlist"]))
        time.sleep(0.5)
    json.dump(allids, open(os.path.join(HERE, "geo_os_ids_20261223.json"), "w"))
    uniq = sorted(set(allids["os_sn"]) | set(allids["os_sc"]) | set(allids["os_sc_all"]))
    print("unique ids", len(uniq))
    summ = esummary(uniq)
    json.dump(summ, open(os.path.join(HERE, "geo_os_esummary_20261223.json"), "w"))
    print("summaries", len(summ))


if __name__ == "__main__":
    main()
