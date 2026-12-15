#!/usr/bin/env python3
"""Ask gpt-6.3-astra to resolve an ordering conflict in its own Wave 1 verdict.

The conflict: its verdict table puts "repository-side reference baseline" before Wave 2,
while the same verdict lists "actually running a new repository-side scoring experiment"
among the things NOT approved this round. The baseline *is* that experiment.

Attaches: the two verdict lines, the not-approved block, the new evidence that the
repository's own baseline generators are bound to the serving directory, and the three
self-retractions made this round.

Usage: ask_astra_step1conflict.py [out.md]
"""
import json
import os
import sys
import urllib.request

import yaml

CFG = "/home/ubuntu/.hermes/profiles/alert-analyst/config.yaml"
BASE = "https://api.999555999.com"
MODEL = "gpt-6.3-astra"
HERE = "/home/ubuntu/EYEKB_REPO/docs/plans/wave1_20261215"

PROMPT = """你是一名独立技术终裁，不属于本项目。你上一轮对 Wave 1 给出的裁定表里有两行并列：

```
| Gate 参数化 | 批准预注册，实施待审 |
| 仓侧参考基线 | 选择 (a)，在 Wave 2 前建立 |
```

同一份裁定正文里又写：

```
本轮不批准：
- 修改正式 Gate。
- 替换 Gate 导入路径。
- 实际运行新的仓侧评分实验。
- 顺带修改任何 core 或评分逻辑。
```

并且建议把参数化独立编号为 **Wave 1.5 — Evaluation Harness Qualification**。

我要问的就是这处张力，不是我推断出来的依赖，是你两句话本身的对撞：**"仓侧参考基线在 Wave 2 前建立"要求的东西，就是"实际运行新的仓侧评分实验"；而它被你列进了本轮不批准。** 且该实验唯一的实现路径是先让门能选路径——那正是"替换 Gate 导入路径"。

## 本轮我核到的一条新证据（你上轮送审时看不到）

你当时只被告知线上两个参考门硬编码：

- `/mnt/D/EyeKB/plans/panel_ops_20261203/GATE153.py:13` → `sys.path.insert(0, "/mnt/D/EyeKB/mcp_server")`
- `/mnt/D/EyeKB/plans/panel_ops_20261203/GATE82.py:20` → 同一行同样硬编码

现在补一条：**仓里那两份基线生成器也是同一行、同一个硬编码路径**。

- `/home/ubuntu/EYEKB_REPO/docs/plans/wave0_20261215/MIGRATION_BASELINE_v1/generators/GATE153.py:13`
- `/home/ubuntu/EYEKB_REPO/docs/plans/wave0_20261215/MIGRATION_BASELINE_v1/generators/GATE82.py:20`

也就是说：`MIGRATION_BASELINE_v1` 里的第四/第五基线，是由**绑定线上目录**的门生成的。基线器本身不是中立的，它被测对象的身份由那一行决定。Wave 1 报告里没有写这一条（我复核时发现漏了）。

## 我这轮自己撤了三处，先报备

复核时我把"汇报稿的口述压缩"当成了"落盘件缺陷"，三条质疑全部不成立，逐条撤回：

1. 我质疑开关数"线上 15 / 仓里 16 / 共有 9"复现不出，说我 grep 得 30/30/21。实际 `ENTRY_DEPENDENCY_INVENTORY.json → switch_inventory` 正好 22 条 = 9 + 6 + 7，报告是对的；我用的是"全目录字符串出现"口径，把注释里的回滚说明和 `EYEKB_DB_DIR` 这类路径变量都算成开关了。
2. 我质疑模块名与开关名拼写错误（`eyekbtreematrix` / `EYEKBACTOPTIC`）。报告原文第 28 行是 `import eyekb_tree_matrix as treematrix`，`EYEKB_ACT_OPTIC` 四处全对；错误写法在整个目录零命中。错在口述压缩。
3. 我质疑"仓里没这个模块"会被误读成仓侧跑不起来。报告原文说的是 `serving build is … unguarded`，讲的是线上 build，本来就准确。

这三条不改变任何结论，但如果你认为其中任何一条需要重开，请说。

## 我要你裁的四件事

**一、你这两句话怎么并存。** 请选一个并说明：
(a) 我读错了——"跑一次基线"不属于你说的"新的仓侧评分实验"；
(b) 两句话确实冲突，请给修正后的执行顺序（1 和 1.5 谁先、各自的门槛）；
(c) 仓侧基线必须等到 Wave 1.5 实施完成后才能跑，那么"在 Wave 2 前建立"应改为"在 Wave 1.5 后、Wave 2 前建立"。

**二、新证据改变不改变你对 `MIGRATION_BASELINE_v1` 的判断。** 你上一轮是"维持原有限定接受"。但基线器自带的硬编码意味着：那批基线记录的是线上 core 的分数，而它们被用来当"仓侧迁移"的参照。请判这算不算需要把限制升级为显式声明（例如：基线本身不构成被测对象身份的证明），还是原有"限定接受"已经覆盖了。

**三、我的临时副本做法算不算你禁止的"替换 Gate 导入路径"。** 我的方案是：不动任何原件；复制门到临时目录；只改第 13/20 行那一处；before/after 逐字存档加 sha；跑一次要求产物哈希必须与线上产物的 `d8f57fba…` 不同（否则说明门根本没吃到临时路径，结果作废）；同一副本再跑一次要求哈希相同。我倾向自认为**这已经是在实施参数化**，所以做完前先问你。请判：可以走，还是必须等 Wave 1.5 预注册批下来。

**四、第四基线的判据。** 如果放行，预注册里该写死的失败与停止条件是什么？特别是：**"仓侧分数与线上分数不同"能不能作为"迁移未完成"的证据，还是只能作为"两者不等价"的描述。** 我担心把"不等价"写成"未完成"，事后会变成又一次过度声明。

## 输出要求

- 中文，直接给结论，不复述背景。
- 每条写：裁定 / 依据（引我给的哪一行） / 代价 / 反证条件。
- 我哪条判断错了，直接说错在哪。
- 最后一段：现在能对外写什么、不能写什么。
"""


def load_key():
    d = yaml.safe_load(open(CFG))
    for p in d["custom_providers"]:
        if "999555999" in str(p.get("base_url", "")) and str(p.get("api_key", "")).startswith("sk-"):
            if "贵" in str(p.get("name", "")):
                return p["api_key"]
    raise SystemExit("no usable key")


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "astra_step1conflict_review.md")
    key = load_key()
    body = json.dumps({"model": MODEL, "messages": [{"role": "user", "content": PROMPT}],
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