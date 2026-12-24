#!/usr/bin/env python3
"""S7: fetch GEO series-matrix metadata + suppl index for round-2 candidates (metadata only, zero data)."""
import os, re, sys, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
SER = os.path.join(HERE, "series_matrix")
SUP = os.path.join(HERE, "suppl_index")
os.makedirs(SER, exist_ok=True)
os.makedirs(SUP, exist_ok=True)

GSE_LIST = sys.argv[1:] or [
    # P1 (newest listings)
    "GSE360952", "GSE326016",
    # P2 candidates
    "GSE361315", "GSE287919", "GSE313736", "GSE308887", "GSE316874", "GSE353371",
    "GSE359345", "GSE326364", "GSE333449", "GSE164403", "GSE325954", "GSE343251",
    "GSE348818", "GSE349231", "GSE263230", "GSE262250", "GSE135092", "GSE149099",
    "GSE206026", "GSE279818", "GSE252058",
]


def gse_dir(g):
    n = g[3:]
    return f"GSE{n[:-3]}nnn" if len(n) > 3 else "GSEnnn"


def fetch(url, out=None):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    for i in range(3):
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
                data = r.read()
            if out:
                open(out, "wb").write(data)
            return data.decode(errors="replace")
        except Exception as e:
            print("  retry", i, url, e)
            time.sleep(4)
    return None


def main():
    for g in GSE_LIST:
        base = f"https://ftp.ncbi.nlm.nih.gov/geo/series/{gse_dir(g)}/{g}"
        sm = os.path.join(SER, f"{g}_series_matrix.txt.gz")
        if not os.path.exists(sm):
            fetch(f"{base}/matrix/{g}_series_matrix.txt.gz", sm)
            time.sleep(0.3)
        sup = os.path.join(SUP, f"{g}_suppl.html")
        if not os.path.exists(sup):
            fetch(f"{base}/suppl/", sup)
            time.sleep(0.3)
        html = open(sup).read() if os.path.exists(sup) else ""
        names = re.findall(r'href="([^"]+)"[^>]*>([^<]+)</a>\s*([0-9-: ]+)?\s*([0-9.]+[KMG]?)?', html)
        fl = os.path.join(SUP, f"{g}_filelist.txt")
        fetch(f"{base}/suppl/filelist.txt", fl)
        print(g, "|", [n[1] for n in names if n[1] not in ("Parent Directory",)][:12])


if __name__ == "__main__":
    main()
