#!/usr/bin/env python3
"""S4: fetch series-matrix metadata + suppl file listing for ocular-surface candidates (metadata only)."""
import os, sys, gzip, json, re, urllib.request, time

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "series_matrix")
os.makedirs(CACHE, exist_ok=True)


def fetch_url(url, timeout=120):
    for i in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            return urllib.request.urlopen(req, timeout=timeout).read()
        except Exception as e:
            print("  retry", i, url.split("/")[-1], e)
            time.sleep(3)
    return None


def get_matrix(acc):
    p = os.path.join(CACHE, acc + ".txt.gz")
    if os.path.exists(p) and os.path.getsize(p) > 500:
        return p
    url = f"https://ftp.ncbi.nlm.nih.gov/geo/series/{acc[:-3]}nnn/{acc}/matrix/{acc}_series_matrix.txt.gz"
    d = fetch_url(url)
    if d is None:
        return None
    open(p, "wb").write(d)
    return p


def parse(p):
    d = {"title": [], "char": [], "source": [], "organism": [], "library": [], "instrument": [], "desc": [], "extract": []}
    with gzip.open(p, "rt", errors="replace") as f:
        for ln in f:
            if ln.startswith("!Sample_title"):
                d["title"] = [x.strip('"') for x in ln.rstrip("\n").split("\t")[1:]]
            elif ln.startswith("!Sample_characteristics_ch1"):
                d["char"].append([x.strip('"') for x in ln.rstrip("\n").split("\t")[1:]])
            elif ln.startswith("!Sample_source_name_ch1"):
                d["source"] = [x.strip('"') for x in ln.rstrip("\n").split("\t")[1:]]
            elif ln.startswith("!Sample_organism_ch1"):
                d["organism"] = [x.strip('"') for x in ln.rstrip("\n").split("\t")[1:]]
            elif ln.startswith("!Sample_library_strategy"):
                d["library"] = [x.strip('"') for x in ln.rstrip("\n").split("\t")[1:]]
            elif ln.startswith("!Sample_instrument_model"):
                d["instrument"] = [x.strip('"') for x in ln.rstrip("\n").split("\t")[1:]]
            elif ln.startswith("!Series_summary"):
                d["desc"].append(ln.rstrip("\n").split("\t")[1].strip('"'))
    return d


def suppl(acc):
    url = f"https://ftp.ncbi.nlm.nih.gov/geo/series/{acc[:-3]}nnn/{acc}/suppl/"
    raw = fetch_url(url, timeout=60)
    if raw is None:
        return []
    t = raw.decode("utf-8", "replace")
    out = []
    for ln in t.splitlines():
        mt = re.search(r'href="([^"]+)"', ln)
        if not mt:
            continue
        name = mt.group(1)
        rest = re.sub("<[^>]+>", " ", ln)
        parts = rest.split()
        size = parts[-1] if parts and re.match(r"^[0-9.]+[KMGT]?B?$", parts[-1]) else "?"
        date = " ".join(parts[-3:-1]) if len(parts) >= 3 else ""
        out.append({"name": name, "date": date, "size": size})
    return out


if __name__ == "__main__":
    for acc in sys.argv[1:]:
        print("=" * 12, acc)
        p = get_matrix(acc)
        if p is None:
            print("  no series matrix")
        else:
            d = parse(p)
            print("  n_samples:", len(d["title"]))
            print("  titles:", d["title"][:6])
            print("  source:", list(dict.fromkeys(d["source"]))[:5])
            print("  organism:", list(dict.fromkeys(d["organism"]))[:3])
            print("  library:", list(dict.fromkeys(d["library"]))[:5], "| instrument:", list(dict.fromkeys(d["instrument"]))[:3])
            keys = {}
            for row in d["char"]:
                for v in row:
                    if ":" in v:
                        k = v.split(":", 1)[0].strip()
                        keys.setdefault(k, []).append(v.split(":", 1)[1].strip())
            for k, vs in keys.items():
                u = list(dict.fromkeys(vs))
                print(f"   char[{k}] n_uniq={len(u)}: {u[:10]}")
            print("  summary:", (d["desc"][0][:300] if d["desc"] else ""))
        sl = suppl(acc)
        print("  suppl:", [(x["name"][:60], x["size"]) for x in sl[:12]], f"(n={len(sl)})")
