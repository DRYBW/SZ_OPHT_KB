"""R10 【KB-CN-REF-AUDIT】CN-v2 参考标签与叶表来源只读审计
口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

只读：不写任何参考件，不重建树。所有输出只落 /mnt/D/EyeKB/plans/coord_20261222/cn_ref_audit/ 。

复算入口：
  /mnt/D/EyeKB/envs/ctm_venv/bin/python /mnt/D/EyeKB/plans/coord_20261222/cn_ref_audit/01_audit_cn_ref_v2.py
"""
import os, json, hashlib, collections, datetime
import numpy as np, pandas as pd, h5py, anndata as ad

OUT = "/mnt/D/EyeKB/plans/coord_20261222/cn_ref_audit"
REFMAP = "/mnt/D/EyeKB/plans/refmap_plan_20261201"
REF_V2 = f"{REFMAP}/cn_ref_v2.h5ad"
D002 = "/mnt/D/OcularKB/data/D002_ocularsurface/D002_allcells_578K.h5ad"
H5_CE = "/mnt/D/OcularKB/data/0f7d022a_ocularsurface/9ddcf89a-1329-46a6-b476-d8d3de1f7051.h5ad"
CHEN = {"chen_cornea", "chen_limbus", "chen_sclera", "chen_pub_GSE153515"}
SEED, CAP = 2026, 1500

def rd(h, k, o=None):
    d = (o if o is not None else h["obs"])[k]
    if isinstance(d, h5py.Group):
        cats = [x.decode() if isinstance(x, bytes) else str(x) for x in d["categories"][:]]
        return np.array(cats, dtype=object)[d["codes"][:]]
    v = d[:]
    return np.array([x.decode() if isinstance(x, bytes) else x for x in v], dtype=object)

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

log = []
def P(*a):
    s = " ".join(str(x) for x in a); log.append(s); print(s)

now = datetime.datetime.now().isoformat(timespec="seconds")
P(f"# R10 CN-v2 参考标签审计  run_at={now}")

# ---------- 1. cn_ref_v2 per-leaf ----------
a = ad.read_h5ad(REF_V2, backed="r"); obs = a.obs.copy(); n_obs = a.n_obs
P(f"[ref] {REF_V2} n_obs={n_obs} n_var={a.n_vars} sha256={sha(REF_V2)}")
rows = []
for leaf, sub in obs.groupby("cell_type", observed=True):
    st = sub["study"].astype(str).value_counts().sort_index()
    rows.append(dict(leaf=str(leaf), majorclass=str(sub["majorclass"].astype(str).mode()[0]),
                     n_cells=int(len(sub)), n_donors=int(sub["donor_id"].nunique()),
                     n_studies=int(sub["study"].nunique()),
                     studies=";".join(f"{k}:{v}" for k, v in st.items()),
                     count_mode=";".join(sorted(sub["count_mode"].astype(str).unique()))))
leaf_tab = pd.DataFrame(rows).sort_values(["n_cells", "leaf"], ascending=[False, True])
leaf_tab.to_csv(f"{OUT}/CN_REF_V2_PER_LEAF.tsv", sep="\t", index=False)
P(f"[ref] 19叶表 -> CN_REF_V2_PER_LEAF.tsv  总={leaf_tab.n_cells.sum()}  叶数={len(leaf_tab)}")
P(f"[ref] 满1500上限的叶数={int((leaf_tab.n_cells==CAP).sum())}")
P("[ref] study 计数: " + str(obs["study"].astype(str).value_counts().to_dict()))
P("[ref] majorclass 计数: " + str(obs["majorclass"].astype(str).value_counts().to_dict()))
P("[ref] donor_id 唯一数=" + str(obs["donor_id"].nunique()))
# author_cell_type 是否保留更细一层（叶表是否丢弃）
auth_keep = {leaf: obs.loc[obs["cell_type"].astype(str) == leaf, "author_cell_type"].astype(str).nunique()
             for leaf in leaf_tab["leaf"]}
P("[ref] author_cell_type 保留：nulls=" + str(int(obs["author_cell_type"].isna().sum())) +
  "  各叶 author 层数=" + json.dumps(auth_keep, ensure_ascii=False))
a.file.close()

# ---------- 2. 1500 均衡算术 ----------
h = h5py.File(D002, "r")
ct, study, donor, lg = rd(h, "cell_type"), rd(h, "study"), rd(h, "donor_id"), rd(h, "celltype_legency")
fetal = np.array(["Fetal" in x for x in lg])
m_chen = np.isin(study, list(CHEN))
df = pd.DataFrame(dict(cell_type=ct, study=study, donor_id=donor, fetal=fetal))[m_chen]
df = df[~df.fetal]
donors = sorted(df["donor_id"].astype(str).unique())
rng = np.random.default_rng(SEED); rng.shuffle(donors)
dev = set(donors[:20])
pool = df[df["donor_id"].astype(str).isin(dev)]
avail = pool.groupby("cell_type", observed=True).size().rename("avail_dev20donor_pool")
cap_tab = avail.to_frame()
cap_tab["sampled_n"] = cap_tab["avail_dev20donor_pool"].clip(upper=CAP)
cap_tab["hit_cap_1500"] = cap_tab["avail_dev20donor_pool"] >= CAP
cap_tab["shortfall_vs_1500"] = (CAP - cap_tab["sampled_n"]).clip(lower=0)
cap_tab = cap_tab.sort_values("sampled_n", ascending=False)
cap_tab.to_csv(f"{OUT}/CN_REF_V2_CAP_ARITHMETIC.tsv", sep="\t")
P(f"[cap] chen 池 供者={len(donors)} dev20={len(dev)}；18叶理论上限=27000 实测v1={int(cap_tab.sampled_n.sum())} "
  f"欠量={int(cap_tab.shortfall_vs_1500.sum())}；未满上限叶={int((~cap_tab.hit_cap_1500).sum())}")
P("[cap] 未满1500的叶: " + "; ".join(f"{i}:{int(r.sampled_n)}" for i, r in cap_tab[~cap_tab.hit_cap_1500].iterrows()))
P(f"[cap] 19叶若全部满上限 = {19*CAP}；实际 22869 = v1({int(cap_tab.sampled_n.sum())}) + CE(1500)")
# 断言：实测 18 叶细胞数 == min(dev20 池可用, 1500)，逐叶相等
obs18 = leaf_tab[leaf_tab["leaf"].isin(cap_tab.index)][["leaf", "n_cells"]].set_index("leaf")["n_cells"]
chk = pd.concat([obs18, cap_tab["sampled_n"]], axis=1).dropna()
mism = chk[chk["n_cells"].astype(int) != chk["sampled_n"].astype(int)]
P(f"[cap] 逐叶实测==min(可用,1500) 断言: 比对 {len(chk)} 叶, 不符 {len(mism)}")
assert len(chk) == 18 and len(mism) == 0, mism
h.close()

# ---------- 3. 源数据原始标签扫描 ----------
scan_rows = []
for tag, path in [("D002_chen4", D002), ("0f7d022a_snrna_sanes", H5_CE)]:
    h = h5py.File(path, "r")
    cols = [k for k in h["obs"].keys() if k not in ("_index",)]
    study = rd(h, "study"); donor = rd(h, "donor_id")
    groups = {"ALL": np.ones(len(study), bool)}
    for s in sorted(set(study.astype(str))):
        groups[s] = study.astype(str) == s
    for c in cols:
        try:
            v = rd(h, c)
        except Exception as e:
            continue
        if v.dtype.kind not in ("O", "U"):
            continue
        try:
            low = np.array([str(x).lower() for x in v], dtype=object)
        except Exception:
            continue
        for grp, m in groups.items():
            hit_gob = low[m] == "goblet cell"
            hit_gob_any = np.array(["goblet" in str(x) for x in low[m]])
            hit_ce = low[m] == "corneal epithelial cell"
            n_ce_any = int(sum(str(x).lower() == "corneal epithelial cell" for x in low[m]))
            if hit_gob_any.any() or hit_ce.any():
                scan_rows.append(dict(source=tag, study=grp, col=c, n_cells=int(m.sum()),
                                      n_goblet_contains=int(hit_gob_any.sum()),
                                      n_goblet_exact=int(hit_gob.sum()),
                                      n_corneal_epithelial_cell=int(hit_ce.sum())))
    h.close()
scan = pd.DataFrame(scan_rows)
scan.to_csv(f"{OUT}/SOURCE_LABEL_SCAN.tsv", sep="\t", index=False)
P("[scan] 命中行: " + (scan.to_string(index=False) if len(scan) else "无"))

# D002 里 "corneal epithelial cell" 是否被并入更粗的 'epithelial cell'
h = h5py.File(D002, "r")
ct, study, donor, act = rd(h, "cell_type"), rd(h, "study"), rd(h, "donor_id"), rd(h, "author_cell_type")
m_chen = np.isin(study, list(CHEN))
m_epi = np.logical_and(m_chen, ct == "epithelial cell")
P(f"[src-D002] chen 四研究 cell_type='epithelial cell' = {int(m_epi.sum())} / {len(set(donor[m_epi]))} 供者（角膜+角膜缘上皮被合并到此粗标签）")
sub_author = pd.Series(act[m_epi]).value_counts()
sub_author.to_csv(f"{OUT}/SOURCE_D002_EPITHELIAL_AUTHOR_LABELS.tsv", sep="\t", header=["n_cells"])
P("[src-D002] 其 author_cell_type 细分: " + json.dumps(sub_author.to_dict(), ensure_ascii=False))
P("[src-D002] 四研究 cell_type 水平数: " + str(len(set(ct[m_chen]))) +
  " 含 corneal epithelial cell? " + str(bool((ct[m_chen] == "corneal epithelial cell").any())) +
  " 含 goblet? " + str(bool(np.array(["goblet" in str(x).lower() for x in ct[m_chen]]).any())))
h.close()

# 0f7d022a 里 goblet 的供者/研究 + 角膜上皮细分
h = h5py.File(H5_CE, "r")
ct, study, donor, act = rd(h, "cell_type"), rd(h, "study"), rd(h, "donor_id"), rd(h, "author_cell_type")
m_gob = ct == "conjunctiva goblet cell"
gob = pd.DataFrame(dict(donor=donor[m_gob], study=study[m_gob], author=act[m_gob]))
gob_d = gob.groupby(["study", "donor"], observed=True).size().reset_index(name="n_cells")
gob_d.to_csv(f"{OUT}/SOURCE_GOBLET_DONORS.tsv", sep="\t", index=False)
P(f"[src-0f7d] goblet = {int(m_gob.sum())} 细胞 / {len(set(donor[m_gob]))} 供者 / 研究 {collections.Counter(study[m_gob])}")
P("[src-0f7d] goblet 供者明细: " + gob_d.to_dict("records").__repr__())
m_epi = ct == "epithelial cell"
P(f"[src-0f7d] cell_type='epithelial cell' = {int(m_epi.sum())}，author 细分: " +
  json.dumps(pd.Series(act[m_epi]).value_counts().to_dict(), ensure_ascii=False))
# goblet 的 public_label 分布 / 与参考供者的重叠
pl = rd(h, "public_label")
P("[src-0f7d] goblet public_label: " + json.dumps(pd.Series(pl[m_gob]).value_counts().to_dict(), ensure_ascii=False))
ref_donors = set(obs["donor_id"].astype(str).unique())
gd = set(str(x) for x in donor[m_gob])
P(f"[src-0f7d] goblet 供者与 cn_ref_v2 供者交集: {sorted(gd & ref_donors)}（goblet 共 {len(gd)} 供者）")
# author × cell_type 交叉（角膜/眼表上皮相关）
x = pd.crosstab(pd.Series(act, name="author"), pd.Series(ct, name="cell_type"))
x.to_csv(f"{OUT}/SOURCE_0F7D_AUTHOR_X_CELLTYPE.tsv", sep="\t")
P("[src-0f7d] author×cell_type 已落 SOURCE_0F7D_AUTHOR_X_CELLTYPE.tsv；"
  "典型错配: Corneal_Superficial_Epi 落在 cell_type=" +
  str(pd.Series(ct[act == "Corneal_Superficial_Epi"]).value_counts().to_dict()))
h.close()

# ---------- 4. refmarkers 落点与派生关系 ----------
mk = f"{REFMAP}/cn_ref_markers_v2/reference_markers.h5"
pc = f"{REFMAP}/precomp_cn_v2.h5"
tree_json = "/mnt/D/EyeKB/plans/p0_4_external_run/06_tree/A4_CN-v2/tree_CN-v2.json"
tj = json.load(open(tree_json))
lin = []
for name, p in [("cn_ref_v2.h5ad", REF_V2), ("precomp_cn_v2.h5", pc),
                ("cn_ref_markers_v2/reference_markers.h5", mk),
                ("tree_A4_CN-v2.json", tree_json)]:
    lin.append(dict(artifact=name, path=p, bytes=os.path.getsize(p), sha256=sha(p),
                    mtime=datetime.datetime.fromtimestamp(os.path.getmtime(p)).isoformat(timespec="seconds")))
pd.DataFrame(lin).to_csv(f"{OUT}/CNV2_MARKER_LINEAGE.tsv", sep="\t", index=False)
h2 = h5py.File(mk, "r")
meta = json.loads(h2["metadata"][()].decode() if isinstance(h2["metadata"][()], bytes) else h2["metadata"][()])
pt = json.loads(h2["pair_to_idx"][()].decode() if isinstance(h2["pair_to_idx"][()], bytes) else h2["pair_to_idx"][()])
leaves_mk = sorted(pt["cell_type"].keys())
n_pairs = int(h2["n_pairs"][()])
h2.close()
P(f"[mk] 落点={mk} sha={lin[2]['sha256']} n_pairs={n_pairs}")
P(f"[mk] 生成自 precomputed_path={meta.get('precomputed_path')} timestamp={meta.get('timestamp')}")
P(f"[mk] 叶数={len(leaves_mk)} 叶表={leaves_mk}")
P(f"[mk] A4 tree 臂引用：markers={tj.get('engine', {}).get('markers')} precomp={tj.get('engine', {}).get('precomp')}")
P(f"[mk] A4 tree_id={tj.get('tree_id')} markers_declared_stats={tj.get('engine', {}).get('markers_declared_stats')}")

open(f"{OUT}/RUN_LOG.txt", "w").write("\n".join(log) + "\n")
P("[done]")
