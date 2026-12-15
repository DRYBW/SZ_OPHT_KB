#!/usr/bin/env python3
"""Submit Wave 1.5-A preregistration to gpt-6.3-astra for approval.

Attaches PREREG_WAVE15A_v1.md verbatim and asks for the approval decision plus rulings on the
four design items flagged in §14.

Usage: ask_astra_prereg.py [out.md]
"""
import json
import os
import sys
import urllib.request

import yaml

CFG = "/home/ubuntu/.hermes/profiles/alert-analyst/config.yaml"
BASE = "https://api.999555999.com"
MODEL = "gpt-6.3-astra"
HERE = "/home/ubuntu/EYEKB_REPO/docs/plans/wave15_20261215"

PROMPT = """你是一名独立技术终裁，不属于本项目。按你上一轮的裁定，Wave 1.5-A 是唯一被批准动手的东西，内容是"评测工具资格验证预注册"。我写完了，原文逐字附在下面。**我还什么都没跑，也没有复制或修改任何 gate。**

你上一轮给的判据我照你的编号全部收进去了：四臂 A0/A1/A2/B、4.1 的冻结清单、4.2 的 F01–F12、4.3 的七条"不得列为硬失败"、4.4 的重复性与比较粒度、4.5 的五类结果。你的原话"同一对象可用哈希相等，不同对象不得要求哈希不同"我作为 §9 的明文规则写进去了。

本轮我自己做了四个设计决定，都在 §14 标为待你裁：

**1. `kb/` 随根目录走。** 门指向仓侧根，仓侧 core 的 `EYEKB_ROOT = Path(__file__).resolve().parents[1]` 就解析到仓侧，于是读仓侧 `kb/`。我提议照实测量并分代码差/数据差报告，而不是假装这一臂只变了一个东西。若你要严格隔离代码与数据，那是另一套设计，我不猜。

顺带我核到一件值得你知道的事：**两侧 `eyekb_core.py:20` 的注释都写着 `# /mnt/D/EyeKB`，仓侧那条注释是错的**（仓侧 `__file__` 解析到仓侧，`EYEKB_ROOT` 是仓侧）。所以注释不能当证据，§6 改为记录解析后的真实路径。

**2. A1 与 A2 不合并。** 你允许"文件内容与执行条件完全一致时合并"。这里不一致：A1 不动那一行，A2 改那一行。合了就分不清"复制的影响"和"参数化的语义"。

**3. 用保守结果类。** 你没有预先批准等价标准，所以按你的建议改用 `VALID_MATCH_OBSERVED` / `VALID_DIFFERENCE_OBSERVED`，而不是 `VALID_EQUIVALENT` / `VALID_DIFFERENT`。

**4. 只在 `ON_P` 配置上资格验证（不设任何开关），四个臂统一。** 理由：这一波验的是仪器不是业务配置。而且有一条硬约束让平衡的四配置设计本来就不可能：**仓侧 core 没有 `EYEKB_ACT_OPTIC`**，所以归档生成器那四配置里的 `OFF_P`/`OFF_A` 在 B 臂根本无法运行。我把它写成"超出仓侧 core 的适用域，不是仪器失败"，而不是记为失败。若你要两个 `ON_*` 配置都资格验证，两侧都能跑，我加上；两个 `OFF_*` 在仓侧不可表示。

改动本身在 §4.1 annex A，就一行：

```python
- sys.path.insert(0, "/mnt/D/EyeKB/mcp_server")
+ sys.path.insert(0, os.environ.get("EYEKB_GATE_CORE_ROOT", "/mnt/D/EyeKB/mcp_server"))
```

`os` 两处都已 import（`GATE153.py:12`、`GATE82.py:17`，均为 `import sys, os, json, collections`），我核过。默认值等于原行为，所以不设变量与 A1 是同一执行。

## 我要你裁的

**一、这份预注册批不批。** 若不批，逐条列缺什么；若批，是否有条件。

**二、§14 那四个决定，逐条判。** 特别是第 4 条 `ON_P` only——它把资格验证缩小到一个配置，我认为合理但你可能有相反意见。第 1 条若你认为"一条臂只应变一个因素"是硬要求，请直说，我会改成另一个设计。

**三、我有没有偷偷放宽或收紧你的判据。** 我把 F01–F12 每条都配了具体检测器（§7 第三列），请查这些检测器是否真的能检出对应条件，还是有哪条我写成了形式上的注册、实际检不出。这是我最担心的一类问题。

**四、`NON_REPRODUCIBLE` 的处置。** 你的表写"暂不接受"。我理解为：该运行不得用于建立基线，但同一对象是否允许改条件后重跑、重跑结果如何记录，你没有明说。请给规则，避免我事后自己放宽。

## 输出要求

- 中文，直接给结论。
- 每条写：裁定 / 依据（引我哪一节） / 代价 / 反证条件。
- 明确给一个可执行的结论：批准 / 有条件批准（列出条件）/ 不批准。
- 我哪条错，直接说。

===== 预注册原文 =====
{prereg}
"""


def load_key():
    d = yaml.safe_load(open(CFG))
    for p in d["custom_providers"]:
        if "999555999" in str(p.get("base_url", "")) and str(p.get("api_key", "")).startswith("sk-"):
            if "贵" in str(p.get("name", "")):
                return p["api_key"]
    raise SystemExit("no usable key")


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "astra_prereg_review.md")
    prereg = open(os.path.join(HERE, "PREREG_WAVE15A_v1.md")).read()
    prompt = PROMPT.format(prereg=prereg)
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