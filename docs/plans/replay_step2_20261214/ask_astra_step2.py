#!/usr/bin/env python3
"""Send the step-2 replay evidence to gpt-6.3-astra for adjudication.

Attaches the step-2 report verbatim plus the machine comparison summary, and asks five numbered
questions. Never prints the API key.

Usage: ask_astra_step2.py [out.md]
"""
import json
import os
import sys
import urllib.request

import yaml

CFG = "/home/ubuntu/.hermes/profiles/alert-analyst/config.yaml"
BASE = "https://api.999555999.com"
MODEL = "gpt-6.3-astra"
REPO = "/home/ubuntu/EYEKB_REPO"
REPORT = "docs/plans/replay_step2_20261214/REPORT_STEP2_REPLAY_20261214.md"
CMP = "docs/plans/replay_step2_20261214/out/REPLAY_COMPARISON.json"
MANIFEST = "docs/plans/replay_step2_20261214/out/FREEZE_MANIFEST_REPLAY_v2.json"

PROMPT = """你是一名独立技术终裁,不属于本项目。下面是同一个项目在采纳你的第 2 步要求之后,今天做出的实证记录。原文逐字附上,不许假设我没展示的内容已经核验过。

背景最小集:
- 一个 marker 库排序引擎(mcp_server/eyekb_core.py)对外提供"给一组基因,返回细胞类型排名"的服务,是产品核心,也支撑一篇方法学论文。
- 上一轮你给的方案:**线上版本只作行为基线,仓必须成为唯一正本;先冻结→建可重放基线→等价迁移→逐项整合→统一发布;任何一边直接覆盖另一边,否决**。你还要求第 2 步"在干净环境里用冻结件重放四种配置,逐组逐簇比对,不是只看总分"。
- 项目纪律:任何进入交付物的数字必须能回答"哪个脚本算的、从盘上哪个文件的哪一列读的、重跑能否得到同一个值"。

这次做了什么(细节见文档):
- 不修改 harness 里任何路径字面量,用私有 mount namespace 把冻结件的 shadow 树只读挂到 /mnt/D/EyeKB 上跑原封不动的脚本。
- 解释器与 numpy 按冻结记录钉死(3.10.20 / 2.2.6),因为今天的交互 shell 已经变成 3.14.4。
- 四种配置(P/A 臂 × optic-v12 开/关)全部复现,940 个逐行条目(153 组 × 4 + 82 簇 × 4)零差异,含 top-3 排名。
- 重跑同一配置输出字节相同。
- 负对照:把 shadow 里的 core 换成仓里那份 10-29 的 core,数字变到 138/137(线上是 143/142),以此证明挂载真的在起作用,并量出分叉在这道门上值 5 组。
- 一跑就发现上一轮的"53 件冻结"根本不足以重放:缺 core 在模块层无条件 import 的三个支撑模块、缺 clients/ocularkb/rag/scripts/stage3_retrieve.py(28KB,core 第 51 行无条件 import)、缺 GATE82 唯一输入 probe_cache。补成 71 件、0 缺失。

以下是文档原文。

===== 文档一:第 2 步重放报告 =====
{report}

===== 机器可读:四配置逐行比对汇总(out/REPLAY_COMPARISON.json)=====
{cmp}

===== 机器可读:冻结清单 v2 的桶与文件数(已省略逐文件哈希)=====
{manifest}

===== 我要你裁的五件事 =====

一、**第 2 步算不算做完了**。用 mount namespace + 只读 bind 的隔离方式、跑未修改的 harness,在你的标准里够不够格称为"第三方在干净环境可重放的生产基线"?不够的话,缺口是容器级隔离、独立机器、还是别的东西?请说清"够/不够/够到哪一层"。

二、**负对照的发现怎么用**。仓里 core 在这道 153 门上比线上低 5 组(138 vs 143),82 门持平。这个数能不能直接当第 3 步"等价迁移"的裁判基准?迁移应按什么顺序(先搬哪一波)?会不会出现"某波单独搬不动、必须两波一起搬"的情况,如何预判?

三、**冻结纪律怎么改**。我上一轮手写清单+逐件哈希,自认为完整,结果一预演就崩。是否应该把"冻结集"改成机械推导(依赖走查/审计钩子抓真实文件访问)而不是人工列清单?这一步的优先级相对第 3 步迁移是前是后?

四、**我的报告里有没有硬错**。包括但不限于:隔离证明的强度、"940 行零差异"这个说法、"行级一致=可复现而非正确"的边界、把 interpretator 钉死写成方法论是否过度、以及这份报告对外能不能用。请逐条指出错在哪。

五、**如果只能再做一件事**,做哪件。按"论文可复现契约/产品正确性/后续维护成本"三维排序给一件,并给反证条件(什么新证据会让你改判)。

输出要求:
- 中文,直接给结论,不要复述背景。
- 每条写:裁定 / 依据(引我给的哪个数或哪句话) / 代价 / 反证条件。
- 我上面某条判断错了,直接说错在哪。
- 最后一段红线:现在能对外写什么、不能写什么。"""


def load_key():
    d = yaml.safe_load(open(CFG))
    for p in d["custom_providers"]:
        if "999555999" in str(p.get("base_url", "")) and str(p.get("api_key", "")).startswith("sk-"):
            if "贵" in str(p.get("name", "")):
                return p["api_key"]
    raise SystemExit("no usable key")


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else \
        "/mnt/D/EyeKB/plans/replay_step2_20261214/astra_step2_review.md"
    report = open(os.path.join(REPO, REPORT)).read()
    cmp_ = json.load(open(os.path.join(REPO, CMP)))
    for k, v in cmp_["configs"].items():
        v["diffs"] = {"153": v["diffs"]["153"][:3], "82": v["diffs"]["82"][:3]}
    man = json.load(open(os.path.join(REPO, MANIFEST)))
    man_slim = {b: [os.path.basename(r.get("archived_as", r.get("source", ""))) for r in recs]
                for b, recs in man["buckets"].items()}
    prompt = PROMPT.format(report=report, cmp=json.dumps(cmp_, ensure_ascii=False, indent=1),
                           manifest=json.dumps(man_slim, ensure_ascii=False, indent=1))

    body = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": "You are an independent terminal reviewer. Be blunt and "
                                          "concrete; refuse to praise. Answer in Chinese."},
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.2,
        "max_tokens": 8000,
    }
    req = urllib.request.Request(
        BASE + "/v1/chat/completions",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json", "Authorization": "Bearer " + load_key(),
                 "User-Agent": "curl/8.7.1"},
    )
    with urllib.request.urlopen(req, timeout=1800) as r:
        resp = json.loads(r.read().decode())
    msg = resp["choices"][0]["message"]["content"]
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w").write(msg)
    print("model:", resp.get("model"), "usage:", resp.get("usage"))
    print("chars:", len(msg), "->", out)
    print("---8<---")
    print(msg)


if __name__ == "__main__":
    main()