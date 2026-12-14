#!/usr/bin/env python3
"""Send the Wave 1 entry/dependency inventory to gpt-6.3-astra.

Attaches REPORT_WAVE1.md verbatim plus the nine-question block and the switch inventory.

Usage: ask_astra_wave1.py [out.md]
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
HERE = "docs/plans/wave1_20261215"

PROMPT = """你是一名独立技术终裁,不属于本项目。你上一轮放行的是 Wave 1(入口与依赖),禁止 Wave 2/3。要求是"一份可机器读取的入口依赖清单 + 一份简短的审查说明",并且明确不许借调查之名改 core、统一实现、替换导入路径或修排序行为。我做完了,原文逐字附上。

背景最小集:
- 一个 marker 库排序引擎(mcp_server/eyekb_core.py)对外提供"给一组基因,返回细胞类型排名"的服务,支撑一篇方法学论文。线上与仓里已双向分叉。
- 你上一轮的裁定:来源链按替代路径有条件关闭;MIGRATION_BASELINE_v1 在限定范围内被接受;Wave 1 GO,Wave 3 NO-GO;历史执行证据缺失作为永久可见限制保留。

这次只做只读调查。方法是 ast + 行扫描,不 import 不执行,每一行都带 file:line。核心结果:
- 参考输出只保护线上 core 的一个公开函数。GATE153.py:13 与 GATE82.py:20 都硬编码 sys.path.insert(0, "/mnt/D/EyeKB/mcp_server"),所以 143/153 与 59/82 只证明线上那份 core;仓里 core 的参考覆盖为零。
- 线上 server.py:44 无保护地 import eyekb_tree_matrix,仓里没有这个模块、也不 import 它。
- 两侧开关不同构:线上 15 个、仓里 16 个,共有 9 个;线上独有 6 个(含 EYEKB_ACT_OPTIC —— 整个 v12 A/B 依赖的那个),仓里独有 7 个(含 FALLBACK_WIDEN 三件)。
- 两门只打到 query_marker(3 次)+ 两个私有函数;core 有 58 个顶层函数、7 个公开函数。
- 两个 core 都用 EYEKB_ROOT = Path(__file__).parents[1],各自读自己的 kb/;两边注释都写着 "# /mnt/D/EyeKB",只有线上那份是对的。
- 锚点链不跑引擎:消费 9 个存量 map,执行的是仓里的 anchor_layer。
- 我提议但没做的一件事:让 gate 能选择 core 目录而不是硬编码。这属于"替换导入路径",所以我只提议不执行。

以下是文档原文。

===== 文档:Wave 1 报告 =====
{report}

===== 机器可读:九个问题的答案 =====
{nine}

===== 机器可读:开关清单(每侧默认值与行号)=====
{switches}

===== 我要你裁的五件事 =====

一、**Wave 1 算不算交付了**。你要"入口依赖清单 + 简短审查说明"。我给了 9 问 9 答 + 覆盖缺口表。请判:(a)够不够;(b)如果不够,是缺了某一类依赖(比如文件系统写入、网络出口、并发/线程、缓存),还是缺了某个入口。

二、**我把"参考输出只覆盖线上 core"当成本轮最重要的发现,这个判断对不对**。如果你认为它是早就知道的事实而不构成新发现,请说;如果你认为它应该改变后续计划(比如必须先补仓侧参考输出才能谈搬迁),也请说,并给反证条件。

三、**我提议的那两行改动(让 gate 能选 core 目录)该不该做,什么时候做**。它不改 core、不改行为,只把硬编码路径变成参数;但严格说它改的是评估装置。你上一轮说"不允许借调查之名替换导入路径"。请判:这是 Wave 2 的前置,还是必须先另行预注册?如果要做,验收该怎么写才不算事后凑。

四、**仓侧参考覆盖为零,这件事怎么补才算够**。候选:(a)让同一套 153/82 门对仓 core 跑一遍,把结果记为第四条基线(不是等价性证明);(b)先补 interface 兼容(Wave 2)再谈;(c)承认仓侧永远无法用现有门衡量,另建一套。给一件。

五、**我的报告里有没有硬错或过度声明**。重点看三处:①"reference outputs protect one function of the serving core and nothing else"——我按调用统计得出,但 gate 里 query_marker 会经由 core 内部调用别的函数,这句是不是说小了或缺了限定;②"the repository cannot start the serving dependency graph"——我只核了 import 语句与文件是否存在,没核运行时会怎样;③开关差异我是按 os.environ 读取点统计的,同一开关可能被间接读取(如通过模块级常量),这个统计口径有没有系统性漏。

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
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(REPO, HERE, "astra_wave1_review.md")
    report = open(os.path.join(REPO, HERE, "REPORT_WAVE1.md")).read()
    inv = json.load(open(os.path.join(REPO, HERE, "ENTRY_DEPENDENCY_INVENTORY.json")))
    prompt = PROMPT.format(
        report=report,
        nine=json.dumps(inv["nine_questions"], ensure_ascii=False, indent=1),
        switches=json.dumps(inv["switch_inventory"], ensure_ascii=False, indent=1)[:6000],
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


if __name__ == "__main__":
    main()