#!/usr/bin/env python3
"""Submit Wave 1.5-A preregistration v2 (post-C01..C10) to gpt-6.3-astra.

Attaches PREREG_WAVE15A_v2.md and CHANGES_v1_to_v2.md verbatim.

Usage: ask_astra_prereg_v2.py [out.md]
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

PROMPT = """你是一名独立技术终裁，不属于本项目。你上一轮对 Wave 1.5-A 预注册 v1 给了"有条件批准"，列出 C01–C10 十条整改。v2 已按十条改完，变更表逐条对应，两份原文都附在下面。**仍然什么都没跑**：没有复制 gate、没有改任何原件、没有执行任何评分。

四臂设计、annex A 单行改动、`ON_P` 范围、保守结果类，你说不重新打开，我就没动。

## 本轮我要你重点查的

**一、C01–C10 逐条是否落实。** 哪条我写了但没真落实，直说。特别看 C05（我把单次最终快照改成"导入后/评分后/退出前"三次快照）、C06（canonical payload 从没说清到冻结 11 项）、C07（用静态读关闭）。

**二、C07 我自己给了答案，请查我有没有过度。** 静态读两份 gate 的输出构造，结论是逐题证据齐全：

- `GATE153.py:339-349` 的 `rows`：`study, ct, want, n, pred, ok, tissue, top3`
- `GATE82.py:135-138` 的 `rows`：`probe, cluster, n, purity, truth, tg, tissue, pred, ok, top3, genes`

我据此写"逐题比较在 §9 的六层全部可实现，不是aspiration"。请你判这句话有没有说过头——具体说，§9 六层里的第 4 层"逐项 score 字段"，我对 GATE153 只有 `top3` 的第二个元素，而它和 GATE82 的第二个元素**不是同一种量**（一个是名次，一个是数值），我已核过并把两者都按原样保留、不做归一。这算不算"逐项分数"能比，还是只能算"逐项依据能比"？如果只能算后者，我该把六层里的第 4 层改掉。

**三、我发现了 v1 的四个错，请查改对没有。**
1. `eyekb_core.py:21-23` → 实际是 `:20`，而且要说明**两侧注释都写 `# /mnt/D/EyeKB`，仓侧那条是错的**，所以注释不能当 kb 来源证据。
2. v1 §4.1 我断言"不设变量与 A1 是同一执行"——这是未测的等价断言，已删，改成 A1 测它。
3. `top3` 两种量不同，已核，按原样保留。
4. 归档生成器是**四**配置（`ON_P`/`ON_A`/`OFF_P`/`OFF_A`，P/A 是 state guard，ON/OFF 是 optic），不是我在 v1 §14.4 里写成的一种。

**四、我有没有偷偷加范围。** 变更表末尾我声明：没有第五臂、没有 `ON_A` 臂、没有在仓侧模拟 `OFF_*`、没有代码×数据交叉设计、没有第三次重复、没有换知识库、没改任何 core/gate/评分逻辑，资格运行仍是 16 次（2 gate × 4 臂 × 2 进程）。请核实这个声明。

**五、§14 的四个开放问题请裁。** 其中第 3 条我特别要问：冻结时要核 `(study, ct)` / `(probe, cluster)` 的唯一性，得读实际评分输入的数据。我理解这是"读数据"不是"跑实验"，所以打算在冻结时做、结果写进 `FROZEN_INPUTS.json`。如果你认为这已经算实验的一部分，我需要明确授权。

## 输出要求

- 中文，直接给结论，不复述背景。
- 开头给一个可执行结论：批准 / 有条件批准（列出剩余条件）/ 不批准。
- 每条写：裁定 / 依据（引我哪一节） / 代价 / 反证条件。
- 我哪条错，直接说错在哪。

===== 变更表 v1 -> v2 =====
{changes}

===== 预注册原文 v2 =====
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
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "astra_prereg_v2_review.md")
    prereg = open(os.path.join(HERE, "PREREG_WAVE15A_v2.md")).read()
    changes = open(os.path.join(HERE, "CHANGES_v1_to_v2.md")).read()
    prompt = PROMPT.format(prereg=prereg, changes=changes)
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