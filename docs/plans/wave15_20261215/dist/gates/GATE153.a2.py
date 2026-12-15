#!/usr/bin/env python3
"""基于 stats_full.npz 的秒级复评 + 面板诊断。

用法:
  stats_eval.py stats_full.npz [patch.json]            # 打分（默认口径 = 生产 t2g，复现 130/153）
  stats_eval.py stats_full.npz --diag CLASS [patch.json]  # 逐面板基因诊断
  选项: --merged   用孪生合并后的真值映射（评测口径修正，需单独报）
        --fail     列失败明细
        --topn N   默认 100
"""
import sys, os, json, collections
import numpy as np
sys.path.insert(0, os.environ.get("EYEKB_GATE_CORE_ROOT", "/mnt/D/EyeKB/mcp_server"))
import eyekb_core as kb

ARGS = [a for a in sys.argv[1:]]
NPZ = ARGS[0]
PATCH = None
DIAG = None
MERGED = "--merged" in ARGS
FAIL = "--fail" in ARGS
TOPN = 100
for i, a in enumerate(ARGS):
    if a == "--diag":
        DIAG = ARGS[i + 1]
    if a == "--topn":
        TOPN = int(ARGS[i + 1])
    if a.endswith(".json") and (i == 0 or ARGS[i - 1] not in ("--dump", "--json")):
        PATCH = json.load(open(a))

MIN_CELLS, MIN_DET = 200, 0.10
SRC_LEGEND = {0: "HRCA", 1: "HRA000728_tm_cb", 2: "HRA006282_optic_nerve", 3: "D002_ocularsurface"}

# ---------------- 真值映射：原始口径（== coverage_eval_v2.py，用于复现 130/153） ----------------
T2G_O = {}
def t2g(g, ns):
    for n in ns:
        T2G_O[n] = g

t2g("Corneal Endothelium", ["corneal endothelial cell", "Corneal Endothelium"])
t2g("Fibroblasts", ["fibroblast", "keratocyte"])
t2g("Endothelium", ["capillary endothelial cell", "endothelial cell of artery",
                    "endothelial cell of lymphatic vessel", "endothelial cell of venule",
                    "blood vessel endothelial cell", "endothelial cell"])
t2g("Melanocytes", ["melanocyte"]); t2g("Pericytes", ["pericyte"])
t2g("Smooth Muscle Cells", ["smooth muscle cell", "vascular associated smooth muscle cell"])
t2g("Schwann Cells", ["Schwann cell", "myelinating Schwann cell"])
t2g("Epithelium", ["conjunctival epithelial cell", "epithelial cell"])
t2g("Immune Cells", ["macrophage", "monocyte", "lymphocyte", "B cell", "mast cell", "T cell"])
t2g("TM", ["trabecular meshwork cell"]); t2g("CM", ["ciliary muscle cell"])
t2g("NPCE", ["non-pigmented ciliary epithelial cell"]); t2g("PCE", ["pigmented ciliary epithelial cell"])
t2g("Oligodendrocyte", ["oligodendrocyte"]); t2g("OPC", ["oligodendrocyte precursor cell"])
t2g("Mural_cell", ["vascular associated smooth muscle cell"])
for c in ["AC", "BC", "Cone", "HC", "MG", "Microglia", "RGC", "RPE", "Rod"]:
    t2g(c, [c])
t2g("Astro", ["Astrocyte", "astrocyte", "retinal astrocyte"])
t2g("Epithelium", ["Epithelium"]); t2g("Fibroblasts", ["Fibroblasts", "Fibroblast"])
t2g("Endothelium", ["Endothelium", "Endothelial_cell"])
t2g("Melanocytes", ["Melanocytes", "Melanocyte"]); t2g("Pericytes", ["Pericytes", "Pericyte"])
t2g("Smooth Muscle Cells", ["Smooth Muscle Cells", "Smooth_Muscle"])
t2g("Schwann Cells", ["Schwann Cells", "Schwann Cell"])
t2g("Immune Cells", ["Immune Cells", "Immune Cell", "Macrophage", "Macrophages", "Immune"])
t2g("TM", ["TM", "Trabecular_Meshwork"]); t2g("PCE", ["CB_PCE", "PCE"]); t2g("NPCE", ["CB_NPCE", "NPCE"])
t2g("CM", ["Ciliary_Muscle", "CM"]); t2g("Oligodendrocyte", ["Oligodendrocyte"])
t2g("OPC", ["OPC", "Oligodendrocyte_precursor_cell"]); t2g("Mural_cell", ["Mural_cell"])
t2g("Lens", ["Lens", "lens epithelial cell", "lens fiber cell"]); t2g("Progenitor", ["progenitor cell", "Progenitor"])

T2G_M = dict(T2G_O)
T2G_M.update({"Schwann Cells": "Schwann Cells", "Pericytes": "Pericytes", "Fibroblasts": "Fibroblasts",
              "Melanocytes": "Melanocytes", "Smooth Muscle Cells": "Smooth Muscle Cells"})

KB2G = {}
def k2g(g, ns):
    for n in ns:
        KB2G[n] = g

k2g("Corneal Endothelium", ["Corneal Endothelium"])
k2g("Fibroblasts", ["Fibroblast", "Keratocytes", "Limbus_Sclera_fibroblast_C1", "Myofibroblast"])
k2g("Endothelium", ["Endo", "Endo_Patho"]); k2g("Melanocytes", ["Melanocyte"])
k2g("Pericytes", ["Pericyte"]); k2g("Smooth Muscle Cells", ["SMC"]); k2g("Schwann Cells", ["Schwann"])
k2g("Epithelium", ["corneal epithelial cell", "conjunctival epithelial cell", "basal cell", "goblet cell",
                   "transit amplifying cell", "Conj_epithelium_basal", "Conj_epithelium_superficial",
                   "Conj_epithelium_suprabasal"])
k2g("Immune Cells", ["B", "T", "NK", "Plasma", "Granulocyte", "Mono_Classical", "Mono_Nonclassical",
                     "Mac_Tissue", "Mac_DAM_LAM", "cDC1", "cDC2", "pDC", "mast cell", "APC_MHCII_high",
                     "Micro", "Microglia"])
k2g("TM", ["trabecular meshwork cell"]); k2g("CM", ["ciliary muscle cell"])
k2g("NPCE", ["non-pigmented ciliary epithelial cell"]); k2g("PCE", ["pigmented ciliary epithelial cell"])
for c in ["AC", "BC", "Cone", "HC", "MG", "RGC", "RPE", "Rod"]:
    k2g(c, [c])
k2g("Astro", ["Astro"]); k2g("Oligodendrocyte", ["Oligodendrocyte", "oligodendrocyte"])
k2g("OPC", ["OPC", "Oligodendrocyte_precursor_cell"]); k2g("Mural_cell", ["Mural_cell"])
k2g("Lens", ["lens epithelial cell", "lens fiber cell"]); k2g("Progenitor", ["progenitor cell"])
k2g("Microglia", ["Microglia", "Micro"])
# v12 increment 用 CL 规范名（CL:0002453 / CL:0000129）；只为新名字注册映射，
# 不动既有名字 → 基线 130/153 的计分完全不变
KB2G["oligodendrocyte precursor cell"] = "OPC"
KB2G["microglial cell"] = "Microglia"
# mural cell（CL:0008034）是 pericyte 与 vascular smooth muscle 的父类；仅当该类被装配进来时才生效
KB2G.setdefault("mural cell", "Mural_cell")
# 同名孪生合并（同一 CL 概念在库里有两个名字）：只统一计分名，不改任何面板
TWIN = {
 "corneal endothelial cell": "Corneal Endothelium",
 "Microglia": "Microglia", "Micro": "Microglia", "microglial cell": "Microglia",
 "Schwann Cell": "Schwann Cells", "Schwann": "Schwann Cells",
 "Pericytes": "Pericytes", "Pericyte": "Pericytes",
 "Fibroblast": "Fibroblasts", "Fibroblasts": "Fibroblasts",
 "Melanocytes": "Melanocytes", "Melanocyte": "Melanocytes",
 "SMC": "Smooth Muscle Cells", "vascular associated smooth muscle cell": "Smooth Muscle Cells",
 "Endothelium": "Endothelium", "Endothelial_cell": "Endothelium", "Endo": "Endothelium",
}
if "--twin" in ARGS:
    for k, v in TWIN.items():
        KB2G[k] = v


T2G = T2G_M if MERGED else T2G_O

# ---------------- 面板补丁 ----------------
def load_dbs():
    dbs = [(n, p, json.loads(json.dumps(d))) for n, p, d in kb._load_marker_dbs("all")]
    if PATCH:
        for _, _, d in dbs:
            for cls, genes in (PATCH.get("remove") or {}).items():
                cur = d.get("markers", {}).get(cls)
                if cur is not None:
                    drop = {x.upper() for x in genes}
                    d["markers"][cls] = [g for g in cur if g.upper() not in drop]
            for cls, genes in (PATCH.get("add") or {}).items():
                cur = d.get("markers", {}).get(cls)
                if cur is not None:
                    have = {g.upper() for g in cur}
                    d["markers"][cls] = list(cur) + [g for g in genes if g.upper() not in have]
        if PATCH.get("append_lib"):
            spec = PATCH["append_lib"]
            dbs.append((spec.get("name", "optic_nerve_v12"), "/virtual/" + spec.get("name", "v12"),
                        {"version": spec.get("version", "v12"), "markers": dict(spec["markers"])}))
        if PATCH.get("new_class"):
            d = dbs[0][2]
            for cls, spec in PATCH["new_class"].items():
                d.setdefault("markers", {})[cls] = list(spec["panel"])
    return dbs

PATCHED = load_dbs()

# 组织闸补丁：把新类名从非目标组织排除（只改内存里的 crosswalk，不落盘）
if PATCH and PATCH.get("crosswalk_exclude"):
    _cw = json.load(open(kb._crosswalk_path()))
    for tissue, names in PATCH["crosswalk_exclude"].items():
        rec = (_cw.get("tissues") or {}).get(tissue)
        if not rec:
            continue
        cur = list(rec.get("excluded_classes") or [])
        rec["excluded_classes"] = cur + [n for n in names if n not in cur]
    kb._CROSSWALK = {"loaded": True, "data": _cw}
TIS_ALIAS = {
 "macula lutea": "retina", "fovea centralis": "retina",
 "peripheral region of retina": "retina", "macula lutea proper": "retina",
 "ciliary body": "ciliary_body",
 "eye trabecular meshwork": "eye_trabecular_meshwork",
 "corneo-scleral junction": "corneo-scleral_junction",
 "ocular surface region": "ocular_surface_region",
 "corneal endothelium": "corneal_endothelium",
 "corneal epithelium": "cornea", "substantia propria of cornea": "cornea",
 "tunica fibrosa of eyeball": "sclera",
 "cranial nerve II": "optic_nerve", "optic disc": "optic_nerve",
}
NORM = "--tisnorm" in ARGS
_orig = kb._load_marker_dbs
kb._load_marker_dbs = lambda library="all": (PATCHED if (library or "all").lower() == "all" else _orig(library))

# ---------------- 载入统计（逐件 parts，按并集轴重排） ----------------
import glob
PARTS = sorted(glob.glob(os.path.join(NPZ, "part_*.npz")))
if not PARTS:
    raise SystemExit(f"no part_*.npz under {NPZ}")
union, gidx = [], {}
S_list, SS_list, NZ_list, N_list, keys, tis, srcs = [], [], [], [], [], [], []
for pi, fp in enumerate(PARTS):
    z = np.load(fp, allow_pickle=True)
    g = [str(x) for x in z["genes"]]
    pos = []
    for x in g:
        if x not in gidx:
            gidx[x] = len(union); union.append(x)
        pos.append(gidx[x])
    pos = np.array(pos, dtype=np.int64)
    ncol = len(union)  # grows; pad later
    S_list.append((z["S"].astype(np.float64), pos))
    SS_list.append((z["SS"].astype(np.float64), pos))
    NZ_list.append((z["NZ"].astype(np.float64), pos))
    N_list.append(z["N"].astype(np.float64))
    keys += [f"p{pi}|{k}" for k in z["keys"]]
    tis += [str(x) for x in z["tissue"]]
    srcs += [pi] * len(z["keys"])
NCOL = len(union)


def expand(item):
    M, pos = item
    out = np.zeros((M.shape[0], NCOL), dtype=np.float64)
    out[:, pos] = M
    return out


S = np.vstack([expand(x) for x in S_list])
SS = np.vstack([expand(x) for x in SS_list])
NZ = np.vstack([expand(x) for x in NZ_list])
N = np.concatenate(N_list)
genes_all = union
srcs = np.array(srcs, dtype=np.int32)
GIDX = gidx


def group_stats(i, same_src_rows):
    """in vs (同源其余格) 的 t 与检出率。"""
    n_in = N[i]
    s_in = S[i]; q_in = SS[i]
    n_out = N[same_src_rows].sum() - n_in
    s_out = S[same_src_rows].sum(0) - s_in
    q_out = SS[same_src_rows].sum(0) - q_in
    m_in = s_in / n_in
    m_out = s_out / n_out
    v_in = np.maximum(q_in / n_in - m_in ** 2, 1e-12)
    v_out = np.maximum(q_out / n_out - m_out ** 2, 1e-12)
    t = (m_in - m_out) / np.sqrt(v_in / n_in + v_out / n_out)
    det_in = NZ[i] / n_in
    det_out = (NZ[same_src_rows].sum(0) - NZ[i]) / n_out
    return t, det_in, det_out, n_in, n_out


def top_genes(i, same_src_rows, k=TOPN):
    t, det_in, det_out, _, _ = group_stats(i, same_src_rows)
    t2 = np.where(det_in >= MIN_DET, t, -np.inf)
    order = np.argsort(-t2)[:k]
    return [genes_all[j] for j in order if np.isfinite(t2[j])], det_in, det_out


by_src = collections.defaultdict(list)
for i, s in enumerate(srcs):
    by_src[int(s)].append(i)

# ---------------- 诊断模式 ----------------
if DIAG:
    panels = {}
    for n, p, d in PATCHED:
        for ct, gs in (d.get("markers") or {}).items():
            panels.setdefault(str(ct).split("::")[-1], set()).update(str(g).upper() for g in gs)
    print(f"panel for {DIAG}: {sorted(panels.get(DIAG, []))}")
    pg = [g for g in panels.get(DIAG, []) if g in GIDX]
    print(f"matched {len(pg)}/{len(panels.get(DIAG,[]))} in assay\n")
    hdr = f"{'study|type':40s} {'n':>8s} {'mean_in':>8s} " + " ".join(f"{g[:9]:>9s}" for g in pg)
    print(hdr)
    for i, k in enumerate(keys):
        if k.rsplit("|", 1)[1] == DIAG:
            t, din, dout, n_in, n_out = group_stats(i, by_src[int(srcs[i])])
            means = S[i] / n_in
            print(f"{k[-40:]:40s} {int(n_in):8d} {'':8s} " + " ".join(f"{means[GIDX[g]]:9.3f}" for g in pg))
            print(f"{'  det_in':40s} {'':8s} {'':8s} " + " ".join(f"{din[GIDX[g]]:9.3f}" for g in pg))
            print(f"{'  det_out':40s} {'':8s} {'':8s} " + " ".join(f"{dout[GIDX[g]]:9.3f}" for g in pg))
            print(f"{'  ratio':40s} {'':8s} {'':8s} " + " ".join(
                f"{(din[GIDX[g]]/max(dout[GIDX[g]],1e-6)):9.2f}" for g in pg))
            order = np.argsort(-t)
            rank = {genes_all[j]: r + 1 for r, j in enumerate(order)}
            print(f"{'  t_rank':40s} {'':8s} {'':8s} " + " ".join(f"{rank.get(g, -1):9d}" for g in pg))
            print()
    sys.exit(0)

# ---------------- 打分（GATE153：逐研究 + JSON 输出） ----------------
res = []
for i, k in enumerate(keys):
    n_in = N[i]
    if n_in < MIN_CELLS:
        continue
    seg = k.split("|")
    src_code = seg[0]
    study = seg[1] if len(seg) > 2 else "?"
    ct = seg[-1]
    gs, _, _ = top_genes(i, by_src[int(srcs[i])])
    if not gs:
        continue
    _t = TIS_ALIAS.get(str(tis[i]), tis[i]) if NORM else tis[i]
    o = kb.query_marker(genes=gs, library="all", tissue=_t or None)
    rank = [(str(e.get("cell_type")).split("::")[-1], e.get("n_shared") or 0,
             e.get("shared_genes") or []) for e in (o.get("celltype_ranking") or [])]
    seen, col = set(), []
    for c, ns, sg in rank:
        if c in seen:
            continue
        seen.add(c); col.append((c, ns, sg))
    pred = col[0][0] if col else ""
    want = T2G.get(ct)
    if not want:
        continue
    ok = bool(want) and KB2G.get(pred) == want
    res.append(dict(src=src_code, study=study, ct=ct, want=want or "UNMAPPED", n=int(n_in),
                    pred=pred, ok=bool(ok), rank=col[:3], genes=gs, tissue=str(tis[i])))

tot = len(res); cor = sum(x["ok"] for x in res)
print(f"groups={tot}  correct={cor}  acc={cor/max(tot,1):.4f}   (TOPN={TOPN}, {'MERGED' if MERGED else 'ORIG'} t2g, twin={'--twin' in ARGS})")
print(f"\n{'src':30s} {'groups':>6s} {'ok':>5s} {'acc':>7s} {'cells':>10s}")
by = collections.defaultdict(lambda: [0, 0, 0])
for x in res:
    a = by[x["src"]]; a[0] += 1; a[1] += x["ok"]; a[2] += x["n"]
for s, (n, ok, cells) in sorted(by.items(), key=lambda kv: -kv[1][2]):
    print(f"{SRC_LEGEND.get(int(s[1:]), s)[:30]:30s} {n:6d} {ok:5d} {ok/n:7.4f} {cells:10d}")

print(f"\n{'study':34s} {'groups':>6s} {'ok':>5s} {'acc':>7s}")
bys = collections.defaultdict(lambda: [0, 0])
for x in res:
    a = bys[x["study"]]; a[0] += 1; a[1] += x["ok"]
for s, (n, ok) in sorted(bys.items(), key=lambda kv: kv[1][1] / max(kv[1][0], 1)):
    print(f"{s[:34]:34s} {n:6d} {ok:5d} {ok/n:7.4f}")
print(f"studies={len(bys)}")

print(f"\n{'group':26s} {'g':>3s} {'ok':>3s} {'cells':>10s}  common-wrong")
byg = collections.defaultdict(lambda: [0, 0, collections.Counter(), 0])
for x in res:
    g = byg[x["ct"]]; g[0] += 1; g[1] += x["ok"]; g[3] += x["n"]
    if not x["ok"]:
        g[2][x["pred"]] += 1
for ct, (n, ok, wrong, cells) in sorted(byg.items(), key=lambda kv: kv[1][1] / max(kv[1][0], 1)):
    w = wrong.most_common(1)[0] if wrong else ("", 0)
    print(f"{ct[:26]:26s} {n:3d} {ok:3d} {cells:10d}  {w[0][:28]}")

if FAIL:
    print("\n===== FAILED =====")
    for x in res:
        if not x["ok"]:
            print(f"\n[{x['study']}] {x['ct']} n={x['n']} want={x['want']} pred={x['pred']}")
            for c, ns, sg in x["rank"]:
                print(f"   {c:32s} {ns:3d} {sg}")

OUTJSON = None
for i, a in enumerate(ARGS):
    if a == "--json":
        OUTJSON = ARGS[i + 1]
if OUTJSON:
    payload = {
        "total": tot, "correct": cor, "acc": round(cor / max(tot, 1), 6),
        "topn": TOPN, "twin": "--twin" in ARGS,
        "by_src": {SRC_LEGEND.get(int(s[1:]), s): {"groups": v[0], "ok": v[1], "cells": v[2]}
                   for s, v in by.items()},
        "by_study": {s: {"groups": v[0], "ok": v[1]} for s, v in bys.items()},
        "rows": [{"study": x["study"], "ct": x["ct"], "want": x["want"], "n": x["n"],
                  "pred": x["pred"], "ok": x["ok"], "tissue": x["tissue"],
                  "top3": [[c, ns] for c, ns, _ in x["rank"]]} for x in res],
    }
    json.dump(payload, open(OUTJSON, "w"), ensure_ascii=False, indent=1)
    print(f"\njson -> {OUTJSON}")
