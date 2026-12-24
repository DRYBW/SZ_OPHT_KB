#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 gate_comparability.py 的日志解析成 MODE_GATE.json（P0-4 A4）。

规则（预注册 §3.2/§3.3）：
  gate_state 只按 C1 ∧ C2 判；C3 照报进 gate_metrics；script_rc 与 gate_state 分列。
  解析对象 = 04_gate/*.log 的打印行（不改阈值、不重算）。
"""
import hashlib
import json
import os
import re

RUN = "/mnt/D/EyeKB/plans/p0_4_external_run"
GATE = "/mnt/D/EyeKB/plans/refmap_plan_20261201/gate_comparability.py"
C1MIN, C2MAX, C3MIN = 0.90, 0.25, 0.60

ARMS = [
    ("A4_CN-v2", "tree", "CN-v2", "PRIMARY",
     "/mnt/D/EyeKB/plans/refmap_plan_20261201/cn_ref_v2.h5ad", "04_gate/A4_CN-v2.log"),
    ("A4_CN-v3", "tree", "CN-v3", "ALT_diagnostic",
     "/mnt/D/EyeKB/plans/cornea_on_gap_20261207/ref_CN-v3_raw.h5ad", "04_gate/A4_CN-v3.log"),
]


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def parse(logp):
    txt = open(logp, encoding="utf-8", errors="replace").read()
    ref = re.search(r"参考 (\S+)  n=(\d+)  基因=(\d+)", txt)
    ribo_ref = re.search(r"参考核糖体基因检出中位 = ([0-9.]+)\s+判据 C3.*?→\s*(\S+)", txt)
    row = re.search(r"^input_blind\.h5ad\s+(\d+)\s+(\d+)\s+([0-9.]+)\s+([0-9.]+)\s+([0-9.]+)\s+(\S+)\s*$",
                    txt, re.M)
    passed = "可比性闸：全部通过" in txt
    return dict(ref_path=ref.group(1), ref_n_obs=int(ref.group(2)), ref_n_genes=int(ref.group(3)),
                ribo_ref=float(ribo_ref.group(1)), c3_raw=ribo_ref.group(2),
                n_obs=int(row.group(1)), shared=int(row.group(2)), c1=float(row.group(3)),
                ribo_q=float(row.group(4)), c2=float(row.group(5)),
                script_verdict_row=row.group(6), script_pass=passed)


def main():
    q = os.path.join(RUN, "03_blind/A4/input_blind.h5ad")
    qsha = sha(q)
    arms = []
    for name, kind, tid, role, refp, logrel in ARMS:
        logp = os.path.join(RUN, logrel)
        d = parse(logp)
        c1_ok = d["c1"] >= C1MIN
        c2_ok = d["c2"] <= C2MAX
        state = "COMPATIBLE" if (c1_ok and c2_ok) else "OUT_OF_DOMAIN"
        logtxt = open(logp, encoding="utf-8", errors="replace").read()
        script_rc = 0 if d["script_pass"] else 9
        arms.append({
            "arm": name, "channel": kind, "tree_id": tid, "role": role,
            "gate_script": GATE, "gate_script_sha256": sha(GATE),
            "thresholds": {"C1_spearman_min": C1MIN, "C2_ribo_diff_max": C2MAX, "C3_ref_ribo_min": C3MIN},
            "ref": {"path": refp, "sha256": sha(refp), "n_obs": d["ref_n_obs"], "n_genes": d["ref_n_genes"],
                    "ribo_detection_median": d["ribo_ref"], "C3_pass": d["ribo_ref"] >= C3MIN},
            "query": {"path": q, "sha256": qsha, "n_obs": d["n_obs"], "shared_genes": d["shared"], "C1": d["c1"],
                      "C2": d["c2"], "ribo_query": d["ribo_q"], "rule_C1_pass": c1_ok, "rule_C2_pass": c2_ok},
            "gate_decision_formula": "C1 and C2",
            "gate_state": state, "gate_applicable": "APPLICABLE",
            "script_rc": script_rc, "script_verdict_row": d["script_verdict_row"],
            "log": logp, "log_sha256": sha(logp),
        })
    # KB arm：NOT_APPLICABLE_MARKER_ONLY（预注册 §3.1）
    kb = {
        "arm": "A4_KB", "channel": "kb", "gate_applicable": "NOT_APPLICABLE_MARKER_ONLY",
        "gate_state": "NOT_APPLICABLE", "gate_inputs": {"ref_sha256": None, "query_sha256": qsha},
        "gate_metrics": None,
        "shared_input_attribute": "input_blind.h5ad 的闸读数见 tree 臂（这是共享输入的属性，不是对该注释器本身的适用域判定）",
        "reason_code": "NO_QUERY_MATRIX_REQUIRED_MARKER_ONLY",
    }
    out = {
        "generated_at": __import__("time").strftime("%Y-%m-%d %H:%M:%S"),
        "prereg": "PREREG_EXTERNAL_A4_GSE299152_v1.0.md",
        "arms": arms,
        "kb_arm": kb,
        "primary_arm": "A4_CN-v2",
        "primary_gate_state": next(a["gate_state"] for a in arms if a["role"] == "PRIMARY"),
    }
    op = os.path.join(RUN, "04_gate/MODE_GATE.json")
    json.dump(out, open(op, "w"), ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1)[:2500])
    print("wrote", op)


if __name__ == "__main__":
    main()
