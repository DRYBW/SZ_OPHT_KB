import anndata as ad, numpy as np, pandas as pd, json, hashlib
from scipy import sparse
B1="/mnt/D/EyeKB/plans/p0_4_external_run/01_download/B1/97fc8fab-39b6-4a99-b1e2-2c9bf260cc96.h5ad"
R="/mnt/D/EyeKB/plans/refmap_plan_20261201/ref_dev_ret_v1_lab.h5ad"
a=ad.read_h5ad(B1,backed="r"); n,nv=a.shape
nz=np.zeros(nv,dtype=np.int64)
for s in range(0,n,20000):
    blk=sparse.csr_matrix(a.raw.X[s:s+20000]); nz+=np.asarray((blk>0).sum(axis=0)).ravel().astype(np.int64)
det=nz/float(n)
r=ad.read_h5ad(R,backed="r"); Xr=r.X
nzr=np.zeros(r.n_vars,dtype=np.int64)
for s in range(0,r.n_obs,20000):
    blk=sparse.csr_matrix(Xr[s:s+20000]); nzr+=np.asarray((blk>0).sum(axis=0)).ravel().astype(np.int64)
detr=nzr/float(r.n_obs)
out={"ref":"DEV-RET-v1","note":"alignment sensitivity: same detection arrays, two name columns"}
for col in ["feature_name","gene_symbols"]:
    names=np.asarray(a.var[col].astype(str))
    q=pd.DataFrame({"gene":names,"det_q":det}).groupby("gene",as_index=False).max()
    rr=pd.DataFrame({"gene":r.var_names.astype(str).values,"det_ref":detr})
    m=rr.merge(q,on="gene")
    rho=float(m.det_ref.corr(m.det_q,method="spearman"))
    rbm=np.array([bool(pd.Series([g]).str.upper().str.match(r"^RP[LS]\d|^RPLP\d|^RPSA$").iloc[0]) for g in names]) if False else None
    import re
    pat=re.compile(r"^RP[LS]\d|^RPLP\d|^RPSA$")
    mask=np.array([bool(pat.match(g.upper())) for g in names])
    ribo_q=float(np.median(det[mask])) if mask.sum()>=10 else float("nan")
    print(col,"shared",len(m),"C1",round(rho,6),"ribo_q",round(ribo_q,6),"n_ribo",int(mask.sum()),"C2",round(abs(ribo_q-0.5835817928841185),6))
    out[col]={"shared_genes":int(len(m)),"C1":rho,"ribo_q":ribo_q,"n_ribo_q":int(mask.sum()),"C2_vs_ref_0.583582":abs(ribo_q-0.5835817928841185)}
json.dump(out,open("/mnt/D/EyeKB/plans/coord_20261224/B1_BOUNDARY/tables/B1_GATE_ALIGNMENT_SENSITIVITY.json","w"),indent=1)
