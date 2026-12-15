#!/usr/bin/env python3
"""GATE82 —— 82 簇四套探针回归门（B0 = 生产默认口径，不设 EYEKB_SPECIFICITY_RANK）。

用法：
  GATE82.py --json OUT.json [--patch p.json] [--collapse] [--sets cn,tm,as,ret]

口径（与 refmap_plan_20261201/l3e_production_verify.py 一致，仅把开关从 B8 改回 B0）：
  逐套读 probe_cache/<tag>.tsv（cluster,n,purity,truth,tg,tissue,genes）
  keep = purity>=0.80 且 tg != UNMAPPED
  genes = 缓存里的探针基因（簇内检出率>=0.5）
  pred  = kb.query_marker(genes, library="all", tissue=tissue) 的 celltype_ranking 第 1 名
  ok    = KB2G[pred] == tg

patch（在内存里改面板，不落盘）：{"remove": {cls:[genes]}, "add": {cls:[genes]},
  "append_lib": {"name":..,"version":..,"markers":{...}}}
"""
import sys, os, json, collections
import pandas as pd

sys.path.insert(0, os.environ.get("EYEKB_GATE_CORE_ROOT", "/mnt/D/EyeKB/mcp_server"))
os.environ.pop("EYEKB_SPECIFICITY_RANK", None)
import eyekb_core as kb

CACHE = "/mnt/D/EyeKB/plans/refmap_plan_20261201/probe_cache"

ARGS = sys.argv[1:]
PATCH = None
OUTJSON = None
COLLAPSE = "--collapse" in ARGS
SETS = ["cn", "tm", "as", "ret"]
for i, a in enumerate(ARGS):
    if a == "--json":
        OUTJSON = ARGS[i + 1]
    elif a == "--patch":
        PATCH = json.load(open(ARGS[i + 1]))
    elif a == "--sets":
        SETS = ARGS[i + 1].split(",")

K2G = {}
def k2(g, ns):
    for n in ns:
        K2G[n] = g
k2("Corneal Endothelium", ["Corneal Endothelium"])
k2("Fibroblasts", ["Fibroblast", "Keratocytes", "Limbus_Sclera_fibroblast_C1", "Myofibroblast"])
k2("Endothelium", ["Endo", "Endo_Patho"]); k2("Melanocytes", ["Melanocyte"])
k2("Pericytes", ["Pericyte"]); k2("Smooth Muscle Cells", ["SMC"]); k2("Schwann Cells", ["Schwann"])
k2("Epithelium", ["corneal epithelial cell", "conjunctival epithelial cell", "basal cell", "goblet cell",
                  "transit amplifying cell", "Conj_epithelium_basal", "Conj_epithelium_superficial",
                  "Conj_epithelium_suprabasal"])
k2("Immune Cells", ["B", "T", "NK", "Plasma", "Granulocyte", "Mono_Classical", "Mono_Nonclassical",
                    "Mac_Tissue", "Mac_DAM_LAM", "cDC1", "cDC2", "pDC", "mast cell",
                    "APC_MHCII_high", "Micro", "Microglia"])
k2("TM", ["trabecular meshwork cell"]); k2("CM", ["ciliary muscle cell"])
k2("NPCE", ["non-pigmented ciliary epithelial cell"]); k2("PCE", ["pigmented ciliary epithelial cell"])
for c in ["AC", "BC", "Cone", "HC", "MG", "RGC", "RPE", "Rod"]:
    k2(c, [c])
k2("Astro", ["Astro"])
k2("Oligodendrocyte", ["Oligodendrocyte", "oligodendrocyte"])
k2("OPC", ["OPC", "Oligodendrocyte_precursor_cell"])
k2("Mural_cell", ["Mural_cell"])
k2("Microglia", ["Microglia", "Micro"])


def patched_dbs():
    dbs = [(n, p, json.loads(json.dumps(d))) for n, p, d in kb._load_marker_dbs("all")]
    if not PATCH:
        return dbs
    for _, _, d in dbs:
        for cls, genes in (PATCH.get("remove") or {}).items():
            cur = (d.get("markers") or {}).get(cls)
            if cur is not None:
                drop = {str(x).upper() for x in genes}
                d["markers"][cls] = [g for g in cur if str(g).upper() not in drop]
        for cls, genes in (PATCH.get("add") or {}).items():
            cur = (d.get("markers") or {}).get(cls)
            if cur is not None:
                have = {str(g).upper() for g in cur}
                d["markers"][cls] = list(cur) + [g for g in genes if str(g).upper() not in have]
    if PATCH.get("append_lib"):
        spec = PATCH["append_lib"]
        dbs.append((spec.get("name", "virtual"), "/virtual/" + spec.get("name", "virtual"),
                    {"version": spec.get("version", "virtual"), "markers": dict(spec["markers"])}))
    if PATCH.get("new_class"):
        for cls, spec in PATCH["new_class"].items():
            dbs[0][2].setdefault("markers", {})[cls] = list(spec["panel"])
    return dbs


PATCHED = patched_dbs()
_orig = kb._load_marker_dbs
kb._load_marker_dbs = lambda library="all": (PATCHED if (library or "all").lower() == "all" else _orig(library))

rows = []
for tag in SETS:
    d = pd.read_csv(os.path.join(CACHE, tag + ".tsv"), sep="\t")
    keep = d[(d.purity >= 0.80) & (d.tg != "UNMAPPED")]
    for _, r in keep.iterrows():
        genes = [g for g in str(r["genes"]).split(",") if g]
        o = kb.query_marker(genes=genes, library="all", tissue=r["tissue"])
        rank = [(str(e.get("cell_type")).split("::")[-1], e.get("n_shared") or 0)
                for e in (o.get("celltype_ranking") or [])]
        if COLLAPSE:
            seen, col = set(), []
            for c, ns in rank:
                if c in seen:
                    continue
                seen.add(c); col.append((c, ns))
            rank = col
        pred = rank[0][0] if rank else ""
        rows.append(dict(probe=tag, cluster=str(r["cluster"]), n=int(r["n"]), purity=float(r["purity"]),
                         truth=str(r["truth"]), tg=str(r["tg"]), tissue=str(r["tissue"]),
                         pred=pred, ok=int(bool(pred) and K2G.get(pred) == r["tg"]),
                         top3=rank[:3], genes=genes[:12]))

D = pd.DataFrame(rows)
agg = collections.OrderedDict()
for tag in SETS:
    sub = D[D.probe == tag]
    agg[tag] = {"clusters": int(len(sub)), "ok": int(sub.ok.sum())}
tot_c = int(D.ok.sum()); tot_n = int(len(D))

print(f"82簇四套探针门（B0，collapse={COLLAPSE}）")
for tag in SETS:
    a = agg[tag]
    print(f"  {tag}: {a['ok']}/{a['clusters']} = {a['ok']/max(a['clusters'],1):.4f}")
print(f"TOTAL {tot_c}/{tot_n} = {tot_c/max(tot_n,1):.4f}")

fails = D[D.ok == 0]
if len(fails):
    print("\n=== 失败簇 ===")
    for _, x in fails.iterrows():
        print(f"  {x.probe:4s} {x.cluster:>3s} truth={x.truth} want={x.tg} pred={x.pred}")

if OUTJSON:
    payload = {"mode": "B0", "collapse": COLLAPSE, "sets": agg,
               "total": tot_c, "n": tot_n, "acc": round(tot_c / max(tot_n, 1), 6),
               "rows": D.to_dict(orient="records")}
    json.dump(payload, open(OUTJSON, "w"), ensure_ascii=False, indent=1)
    print(f"\njson -> {OUTJSON}")