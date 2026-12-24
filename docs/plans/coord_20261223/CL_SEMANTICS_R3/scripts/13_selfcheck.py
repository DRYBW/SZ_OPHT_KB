#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""KB-CL-SEMANTICS-R3 (t_10e03e68) · step 13 · 只读复核
逐项断言：
  1. 归档已冻 117 件零改动：`sha256sum -c MANIFEST.sha256` @ CN_V4_CANDIDATE_ARCHIVE_20261223 → 117/117 OK；
     且 `ARCHIVE_FREEZE.sha256`（ARCHIVE_README.md + MANIFEST.sha256）OK；
     且归档冻结锚未被本卡改动（MANIFEST sha == a5c78c19…）。
  2. `cn_ref_v4.h5ad` sha == 5545ae1c…（归档件未动）。
  3. 补件（归档子目录 R1_R2_MAPS_20261223）：2 json + readme + script + manifest 存在；
     子目录 `sha256sum -c` 4/4 OK；R1 22 叶 19 mapped/3 unresolved；R2 3 fallback=CL:0000575；
     19 继承叶逐叶等于 `CN-v2__leaf_to_cl.json`；与评分脚本 hard-coded leaf2cl_R1/R2 语义一致。
  4. 盲评底册 T01：22 行、含 CNV4:L01..L22、**无得分列**（列名与内容 grep 禁用词）。
  5. T02/T03 与 work/*.json 存在非空。
  6. 本目录 MANIFEST.sha256（若已生成）`sha256sum -c` rc=0。
输出：写 work/selfcheck.json（确定性，无时间戳）并打印；不改任何其它文件。
"""
import hashlib
import json
import os
import shutil
import subprocess

ROOT = "/mnt/D/EyeKB/plans/coord_20261223/CL_SEMANTICS_R3"
ARCH = "/mnt/D/EyeKB/plans/coord_20261223/CN_V4_CANDIDATE_ARCHIVE_20261223"
SUB = f"{ARCH}/R1_R2_MAPS_20261223"
V2MAP = "/mnt/D/EyeKB/plans/w7_leaf_cl_20261206/CN-v2__leaf_to_cl.json"
WORK = f"{ROOT}/work"

EXPECT = {
    "archive_manifest_sha": "a5c78c19e4ddb85e8f6e883f956c88c22af671d70d85a433b866b5e4466b85bd",
    "cn_ref_v4_sha": "5545ae1c9660cb7ccd10e41fbf78ee32bbc971e6c5c980fd13916f0e299faea3",
    "R1_sha": "28f2b3c3b5c73aaad3a6d4b569a9885e247d6e9f11642a6d674f2ca634d0f930",
    "R2_sha": "9624eb40d611db6b8efa7c10f6255af9476183c8d11c4b4199dc4098b04aaf68",
}
NEW_LEAVES = ["Corneal_superficial_TDC", "Corneal_suprabasal_PMC", "Corneal_basal_lTAC"]
FALLBACK_CL = "CL:0000575"


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def run_check(cwd):
    exe = shutil.which("sha256sum") or "/usr/bin/sha256sum"
    r = subprocess.run([exe, "-c", "MANIFEST.sha256"], cwd=cwd, capture_output=True, text=True)
    ok = sum(1 for l in r.stdout.splitlines() if l.endswith(": OK"))
    bad = [l for l in r.stdout.splitlines() if not l.endswith(": OK")]
    return {"rc": r.returncode, "ok": ok, "bad": bad[:10],
            "n_lines": len(r.stdout.splitlines()), "stderr": r.stderr.strip()[:200]}


def main():
    checks, fails = {}, []

    def ck(name, cond, detail=None):
        checks[name] = {"pass": bool(cond), "detail": detail}
        if not cond:
            fails.append(name)

    # 1. 归档零改动
    r_arch = run_check(ARCH)
    ck("archive_manifest_117_ok", r_arch["rc"] == 0 and r_arch["ok"] == 117, r_arch)
    ck("archive_manifest_sha_unchanged", sha(f"{ARCH}/MANIFEST.sha256") == EXPECT["archive_manifest_sha"],
       sha(f"{ARCH}/MANIFEST.sha256"))
    exe = shutil.which("sha256sum") or "/usr/bin/sha256sum"
    rf = subprocess.run([exe, "-c", "ARCHIVE_FREEZE.sha256"], cwd=ARCH, capture_output=True, text=True)
    ck("archive_freeze_ok", rf.returncode == 0 and rf.stdout.count(": OK") == 2, rf.stdout.strip()[-200:])
    files_arch = sorted(os.listdir(ARCH))
    ck("archive_supplement_dir_present", "R1_R2_MAPS_20261223" in files_arch, files_arch)

    # 2. 归档件未被本卡动
    ck("cn_ref_v4_sha_unchanged", sha(f"{ARCH}/cn_ref_v4.h5ad") == EXPECT["cn_ref_v4_sha"],
       sha(f"{ARCH}/cn_ref_v4.h5ad"))

    # 3. 补件
    r_sub = run_check(SUB)
    ck("supplement_manifest_ok", r_sub["rc"] == 0 and r_sub["ok"] >= 4, r_sub)
    p_r1, p_r2 = f"{SUB}/CN-v4__leaf_to_cl.R1_namemap.json", f"{SUB}/CN-v4__leaf_to_cl.R2_concept_fallback.json"
    d_r1, d_r2 = json.load(open(p_r1, encoding="utf-8")), json.load(open(p_r2, encoding="utf-8"))
    ck("R1_sha_recorded", sha(p_r1) == EXPECT["R1_sha"], sha(p_r1))
    ck("R2_sha_recorded", sha(p_r2) == EXPECT["R2_sha"], sha(p_r2))
    leaves1, leaves2 = sorted(d_r1["map"]), sorted(d_r2["map"])
    ck("R1_22_leaves", len(leaves1) == 22 and leaves1 == leaves2, len(leaves1))
    m1 = [k for k, v in d_r1["map"].items() if v["cl_id"]]
    un1 = sorted(k for k, v in d_r1["map"].items() if not v["cl_id"])
    ck("R1_19_mapped_3_unresolved", len(m1) == 19 and un1 == sorted(NEW_LEAVES), un1)
    fb = sorted(k for k, v in d_r2["map"].items() if v["cl_id"] == FALLBACK_CL)
    ck("R2_3_fallback", fb == sorted(NEW_LEAVES), fb)
    v2 = json.load(open(V2MAP, encoding="utf-8"))["map"]
    bad19 = [k for k in v2 if d_r1["map"].get(k, {}).get("cl_id") != v2[k]["cl_id"]]
    ck("R1_reproduces_cn_v2_19_of_19", not bad19, bad19)
    exp_R1 = {k: (v2[k]["cl_id"] if k in v2 else "") for k in leaves1}
    exp_R2 = {k: (v2[k]["cl_id"] if k in v2 else FALLBACK_CL) for k in leaves1}
    ck("R1_R2_match_scorer_semantics",
       {k: (d_r1["map"][k]["cl_id"] or "") for k in leaves1} == exp_R1
       and {k: (d_r2["map"][k]["cl_id"] or "") for k in leaves1} == exp_R2)

    # 4. 盲评底册无得分
    import csv
    rows = list(csv.DictReader(open(f"{ROOT}/tables/T01_BLIND_LEAF_DOSSIER_22LEAVES.tsv", encoding="utf-8"),
                              delimiter="\t"))
    ck("dossier_22_rows", len(rows) == 22, len(rows))
    ck("dossier_ids", [r["local_leaf_id"] for r in rows] == [f"CNV4:L{i:02d}" for i in range(1, 23)])
    forbidden_cols = ("score", "verdict", "correct", "wide", "strict", "hit", "R1", "R2", "cluster")
    cols = list(rows[0].keys())
    badcols = [c for c in cols if any(t.lower() in c.lower() for t in forbidden_cols)]
    ck("dossier_no_score_columns", not badcols, {"columns": cols, "badcols": badcols})
    blob = open(f"{ROOT}/tables/T01_BLIND_LEAF_DOSSIER_22LEAVES.tsv", encoding="utf-8").read()
    tokens = ["same_cl", "subsumed", "mismatch", "vote_frac", "verdict", "CL:0000575", "0000575"]
    hit = [t for t in tokens if t in blob]
    ck("dossier_no_score_tokens", not hit, hit)

    # 5. 其它交付件存在非空
    for rel in ["00_README.md", "01_R3_SEMANTIC_PROJECTION_CONTRACT_v1.md", "01b_R3_CONTRACT_SCHEMA_v1.json",
                "02_R1_R2_MAPPING_SUPPLEMENT.md", "03_EPITHELIAL_CELL_RENAME_PROPOSAL.md",
                "04_INDEPENDENT_ADJUDICATION_PLAN_v0.1.md", "tables/T02_EPITHELIAL_RESIDUAL_COMPOSITION.tsv",
                "tables/T03_LIMBAL_CL_ANCHOR_CANDIDATES.tsv", "work/r1_r2_build.json",
                "work/epithelial_composition.json"]:
        p = f"{ROOT}/{rel}"
        ck(f"exists_nonempty:{rel}", os.path.isfile(p) and os.path.getsize(p) > 200,
           os.path.getsize(p) if os.path.isfile(p) else None)

    # 6. 本目录 MANIFEST（若已生成）——只打印到 stdout，**不写进 selfcheck.json**
    #    （否则 json 含 manifest sha、manifest 含 json sha → 自指循环，-c 永远破）
    p_man = f"{ROOT}/MANIFEST.sha256"
    own = {"pass": None, "detail": "MANIFEST.sha256 not generated yet (run 12)"}
    man_sha = None
    if os.path.isfile(p_man):
        r_own = run_check(ROOT)
        own = {"pass": bool(r_own["rc"] == 0 and r_own["bad"] == []), "detail": r_own}
        man_sha = sha(p_man)
        if not own["pass"]:
            fails.append("own_manifest_ok")

    out = {
        "card": "t_10e03e68", "n_checks": len(checks),
        "n_fail": len(fails), "fails": fails, "checks": checks,
    }
    with open(f"{WORK}/selfcheck.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")
    print(json.dumps({"n_checks": len(checks), "n_fail": len(fails), "fails": fails,
                      "own_manifest": own, "own_manifest_sha": man_sha},
                     ensure_ascii=False, indent=1))
    raise SystemExit(1 if fails else 0)


if __name__ == "__main__":
    main()
