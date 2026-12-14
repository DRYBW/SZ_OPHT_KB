#!/usr/bin/env python3
"""Send the provenance result to gpt-6.3-astra for adjudication.

Attaches REPORT_PROVENANCE_20261215.md verbatim, plus the machine table (slimmed to the
fields a reviewer needs), the baseline manifest summary, and the self-test transcript.

Usage: ask_astra_provenance.py [out.md]
"""
import json
import os
import subprocess
import sys
import urllib.request

import yaml

CFG = "/home/ubuntu/.hermes/profiles/alert-analyst/config.yaml"
BASE = "https://api.999555999.com"
MODEL = "gpt-6.3-astra"
REPO = "/home/ubuntu/EYEKB_REPO"
HERE = "docs/plans/wave0_20261215"

PROMPT = """你是一名独立技术终裁,不属于本项目。上一轮你只放行了一件事:闭合参考输出来源链,并给了替代路径——"找不到原始执行证据就把缺失列为限制,另建一条有完整记录的迁移起始基线,旧基线保留独立身份"。我按这条做了。原文逐字附上。

背景最小集:
- 一个 marker 库排序引擎(mcp_server/eyekb_core.py)对外提供"给一组基因,返回细胞类型排名"的服务,支撑一篇方法学论文。
- 线上 core 与仓里 core 已双向分叉;你定的路线是先冻结→建可重放基线→等价迁移→逐项整合→统一发布;Wave 0 放行、Wave 3(搬 core)不放行。
- 项目纪律:任何进入交付物的数字必须能回答"哪个脚本算的、从盘上哪个文件的哪一列读的、重跑能否得到同一个值"。

这次做了什么:
- 给 19 个此前交付过的数字各建一行:值→产出文件+字段→产出文件 sha256→生成脚本 sha256→输入 sha256→解释器版本与开关状态。
- 状态只有四种:VERIFIED(生成对象按内容钉住且重跑一致)/ REPRODUCED_ONLY(今天算得出同值但历史生成对象钉不住)/ UNRESOLVED(缺脚本或缺证据)/ MISMATCH。结果 15 / 3 / 1 / 0。
- 四个发现:① 153 门的参考输出与 2026-12-03 10:39 的产物逐字节相同,所以这条链回到 12 天前而不是回到重放当天;② 锚点层五个产物的 mtime 早于生成脚本 mtime(20:47 产物 / 21:03 脚本),git 解开了:fc00a3f(20:48:08 提交)那一版脚本是自包含的,跑它逐字节复现全部五个产物;③ 键序那条只有产物没有脚本,判 UNRESOLVED,我自己此前引用过它,现在撤回;④ 21 与 33 两个残余细胞数改成从 moves 表推导而不是从散文里抄。
- 表格自己先被验伪:第一次构建时,对"用专门规则计算的行"根本没读它声明的抽取规则,所以把规则改成不存在的字符串仍然报 PASS。加哨兵后三种注入(值错、产物换错、规则不存在)全部被抓。
- 新建 MIGRATION_BASELINE_v1:13 个参考产物 + 清单(含 18 个输入、4 个生成器、解释器、每个配置的 EYEKB_* 开关)+ reproduce.py;今天实测 13/13 逐字节复现,30 秒。旧基线 REGRESSION_BASELINE_153.json 的 sha256 记进清单但文件未动。

以下是文档原文。

===== 文档:来源链报告 =====
{report}

===== 机器可读:来源链表(19 行,已省略 claimed_in 行号清单)=====
{table}

===== 机器可读:迁移基线清单摘要 =====
{manifest}

===== 自检输出(建表器先被验伪)=====
{selftest}

===== 我要你裁的五件事 =====

一、**来源链算不算闭合了**。你上一轮把"参考输出来源链"标为唯一未关闭项。现在 19 行里 15 行 VERIFIED、3 行 REPRODUCED_ONLY、1 行 UNRESOLVED。请判:(a)这算闭合,还是只算"把缺口写清楚了";(b)如果只算后者,缺的那一环具体是什么。

二、**我对 VERIFIED 这个词是否用得太宽**。其中最关键的一条链,证据结构是:产物 mtime(12-03 10:39)> 脚本 mtime(12-03 10:16)、输入 mtime(12-02)、产物与今天的重跑逐字节相同、且产物与冻结档里的副本 sha256 相同。没有任何 12-03 当天的运行日志。我把这条判成 VERIFIED 并把"mtime 不是签名"写进 residual_risk。请判这个判法对不对;如果你认为该降成 REPRODUCED_ONLY,我就降——但那会让 15 行里 7 行一起降,只剩锚点层那条还算 VERIFIED。

三、**fc00a3f 那次归属站不站得住**。我的推理是:产物 mtime 20:47:31,提交时间 20:48:08(晚 37 秒),该提交信息就是"实现并测量锚点层,对照 G1-G7",且该版本脚本自包含(锚点表当时在脚本里,21:03 才抽成 anchor_layer.py),跑它逐字节复现五个产物。请判这是"钉住生成对象"还是"事后能复现的巧合",反证条件是什么。

四、**新基线有没有满足你的替代路径**。条件有两半:①完整记录;②旧基线保留独立身份。我的做法是把旧基线 sha256 记进清单、文件一字不动,另建 MIGRATION_BASELINE_v1(13 产物 + 18 输入 + 4 生成器 + reproduce.py,13/13 通过)。请判:这算"另建一条有完整记录的基线",还是我只是把你点名的那批数字抄了一份到仓里;如果是后者,缺什么。

五、**下一步做哪件**。候选:(a)Wave 1(入口与依赖);(b)先把键序缺陷做成可复现脚本(它现在 UNRESOLVED,是唯一一行没有生成器的);(c)补三行 REPRODUCED_ONLY 的重跑。给一件,并给反证条件。

输出要求:
- 中文,直接给结论,不要复述背景。
- 每条写:裁定 / 依据(引我给的哪个数或哪句话) / 代价 / 反证条件。
- 我上面某条判断错了,直接说错在哪,不要顾全。
- 最后一段红线:现在能对外写什么、不能写什么。"""


def load_key():
    d = yaml.safe_load(open(CFG))
    for p in d["custom_providers"]:
        if "999555999" in str(p.get("base_url", "")) and str(p.get("api_key", "")).startswith("sk-"):
            if "贵" in str(p.get("name", "")):
                return p["api_key"]
    raise SystemExit("no usable key")


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(REPO, HERE, "astra_provenance_review.md")
    report = open(os.path.join(REPO, HERE, "REPORT_PROVENANCE_20261215.md")).read()

    t = json.load(open(os.path.join(REPO, HERE, "out/SOURCE_TABLE_LEGACY.json")))
    table = {
        "counts": t["counts"],
        "environment": t["environment"],
        "rows": [{k: r[k] for k in ("claim_id", "claim", "value_as_delivered", "status",
                                    "extraction_rule", "extracted_now", "artifact_matches_claim",
                                    "evidence", "residual_risk")} | {
                     "artefact_shas": {k: v[:16] for k, v in r["artifact_sha256"].items()},
                     "generators": r["generators"],
                 } for r in t["rows"]],
    }

    m = json.load(open(os.path.join(REPO, HERE, "MIGRATION_BASELINE_v1/MANIFEST.json")))
    manifest = {
        "environment": m["environment"],
        "old_baseline_untouched": m["old_baseline_untouched"],
        "gate_artefacts": m["gate_chain"]["artefacts"],
        "anchor_artefacts": m["anchor_chain"]["artefacts"],
        "gate_generators": m["gate_chain"]["generators"],
        "anchor_generators": m["anchor_chain"]["generators"],
        "n_inputs": len(m["gate_chain"]["inputs"]) + len(m["anchor_chain"]["inputs"]),
        "note": "input rows carry path + sha256 + bytes; 18 in total (4 npz parts, 4 probe tsv, 9 fold maps, 1 ref matrix)",
    }

    st = subprocess.run([sys.executable, os.path.join(REPO, HERE, "provenance_selftest.py")],
                        capture_output=True, text=True)
    selftest = (st.stdout or "")[-2000:] + (st.stderr or "")[-500:]

    prompt = PROMPT.format(
        report=report,
        table=json.dumps(table, ensure_ascii=False, indent=1),
        manifest=json.dumps(manifest, ensure_ascii=False, indent=1),
        selftest=selftest,
    )
    key = load_key()
    body = json.dumps({"model": MODEL, "messages": [{"role": "user", "content": prompt}],
                       "temperature": 0.2}).encode()
    req = urllib.request.Request(BASE.rstrip("/") + "/v1/chat/completions", data=body,
                                 headers={"Content-Type": "application/json",
                                          "Authorization": "Bearer " + key})
    with urllib.request.urlopen(req, timeout=1800) as r:
        d = json.loads(r.read().decode())
    text = d["choices"][0]["message"]["content"]
    open(out, "w").write(text)
    print(f"wrote {out} ({len(text)} chars)")
    print(text[:3000])


if __name__ == "__main__":
    main()