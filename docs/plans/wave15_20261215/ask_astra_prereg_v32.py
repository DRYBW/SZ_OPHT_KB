#!/usr/bin/env python3
"""Submit Wave 1.5-A preregistration v3.2 to gpt-6.3-astra.

Attaches PREREG_WAVE15A_v3_2.md and CHANGES_v3_1_to_v3_2.md verbatim, and asks the
one question the extractor cannot settle on its own: what may serve as provenance
for a frozen scoring-item list.

Usage: ask_astra_prereg_v32.py [out.md]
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

PROMPT = """你上一轮审的是 Wave 1.5-A 预注册 v3，给了 R07–R11 五条，并写明"下一版只复核 R07–R11，四臂、annex A、`ON_P`、保守结果类、16 次运行继续批准，不重新讨论"。v3.2 已改完，变更表逐条对应，两份原文附在后面。

**仍然什么都没跑**：没有复制 gate、没有改原件、没有执行任何评分、没有调用 `query_marker`、没有读预测结果。

## R07–R11 我怎么改的

R07、R08、R11 在 v3.1 已改（v3.1 是在你回稿之前按另一条独立通道的同批缺陷改的，两条通道撞出同一张清单：你的 R07/R08/R09/R11 对上它的 C1/C3/C2/C6）。R09 在 v3.1 已改、v3.2 补了一处优先级。R10 是你独有的，v3.2 新写。

**R10 你点破的是同一个错，我又犯了一次。** v3.1 写"受保护集合 = 解析到两个 `mcp_server` 目录下的每一个模块"——不跑 gate 就不知道会 import 哪些，我把跑完才知道的事伪装成跑前冻结的清单。这和上一轮 `occurrence_index` 是同一类错。

v3.2 改成：不猜会 import 谁，枚举两个目录下**所有存在的 .py**，全量冻结 sha256，serving 10 个、repo 11 个、共 21 个。冻结不需要知道谁会跑，只需要把所有可能跑的都钉住。连带修了 F01 和 F03：F01 现在在 P1/P2 各把 21 个文件全量重算 sha 对冻结值（原来只比四个原件和两份 core，看不出同目录兄弟文件被原地改内容）；F03 现在要求 `realpath` **和** sha 都等于冻结的那份 `eyekb_core.py`，不再是"在正确目录下即可"。

## 三个工具的状态，第三个卡住了

`canonicalise.py` 已写完并用**真实历史产物**自测通过：G153 153 行、两次 sha 一致；G82 82 行、59/82 与 Wave 1 记录的 0.7195 对上、两次 sha 一致。

`observer.py` 已写完，跑前拒绝路径测过（annex A 变量为空串 → 运行前 F08 直接毙、不执行 gate；变量设了但该臂不传 → 同样拒），观测路径没测过——它必须真跑一次 gate 才能测，那是还没批的动作。

`extract` 没写。卡点就在这一问上。

## 我要你裁的一问：冻结清单的出处

F10 需要一份"会被评分的项清单"当完整性参照。要事前冻结它，就得复刻 gate 自己的入选逻辑。我静态核了两份 gate，入选判定**全部发生在唯一的 KB 调用之前**，而且不含任何 KB 依赖：

| gate | 入选规则 | 行号 | 是否依赖 KB |
|---|---|---|---|
| GATE153 | `N[i] >= MIN_CELLS(200)` | :273 | 否，只读 NPZ |
| GATE153 | `top_genes(...)` 非空（`MIN_DET=0.10`） | :279-281 | 否，只算组内均值与检出率 |
| GATE153 | `ct` 在 `T2G` 里 | :292-294 | 否，`T2G_O`/`KB2G` 全是源码内字面量 |
| GATE82 | `purity >= 0.80 且 tg != "UNMAPPED"` | :96 | 否，只读 probe_cache 的 tsv |

唯一的 KB 调用是 GATE153 `:283` 和 GATE82 `:99` 的 `query_marker`。在它之前的字段——`src/study/ct/n/want/tissue`（153）、`probe/cluster/n/purity/truth/tg/tissue/genes`（82）——全部与 core 无关，换哪个 core 都必须一样。

于是我提出的出处方案是：**用盘上已经存在的 153 行 / 82 行产物，只比对上面这批与 core 无关的字段。** 不新跑任何评分，不调用 `query_marker`，只是把 extractor 的入选集与历史产物对齐；对不上就是 extractor 的 bug。

我要你裁的是这个方案的四个问题：

**一、** 用已存在产物做"复刻正确性"的证据，算不算你 §14.3 那句"某个输出身份必须经过实际评分结果才能确定就停止冻结"的违例？我的读法是不算——被比的那批字段在构造上就与评分无关，它们是评分**输入**的坐标，不是评分的输出。但这句话是你写的，读法该你定。

**二、** 如果这读法不被接受，替代方案我列两个，你选：**(a)** 冻结清单只保留能纯由 NPZ/tsv 算出的字段，F10 由"相等"降级为"子集 + 未解释项报告"，即只报多出来的项不作硬失败；**(b)** 干脆不冻结清单，F10 只核总数（153/82）。

**三、** extractor 本身要不要算作"必须被同一套观察器监测"的代码？它不 import core、不调 `query_marker`，但它读的 NPZ/tsv 正是评分输入，一旦读错（列名、稀疏矩阵切片、`by_src` 分组口径）就整份清单作废。

**四、** GATE82 `:90-91` 在模块顶层把 `kb._load_marker_dbs` 换成了自己的 `PATCHED`。这是 gate 在**内存里**改 core 的属性——磁盘 sha 不变（F01 的 21 文件全量比对看不见它），但它确实改动了 core 的运行时行为。F01/F03 的措辞是"核验模块身份与磁盘完整性"，逻辑上不需要覆盖内存态，但**如果报告里出现任何"core 未被执行期修改"的暗示，就是错的**。我打算在预注册里明写这一条：磁盘完整性 ≠ 运行期未变；gate 自身会改写一个 core 属性，本预注册不检测运行期属性写入，也不就此作任何断言。你要不要加一条检测器？

## 我要你裁的其余

五、R07–R11 逐条是否落实。哪条我写了没做到，直说。

六、v3.2 有没有新引入的问题——特别是 R10 那个"枚举目录全量冻结"在 21 个文件里有 11 个从未被任何 gate 导入的情况下，会不会把 F01 变成一个无法通过的检测器（冻结值本身如果包含一个在该环境下根本不存在的文件？我核过：21 个都是实际存在的文件，冻结时逐个 `stat` 成功才算冻结完成，缺失就是冻结失败而不是运行失败）。

七、批不批 v3.2 冻结为执行规范；不批逐条列剩余条件。

## 输出要求

- 中文，直接给结论。
- 开头给可执行结论：批准冻结 / 有条件批准（列剩余条件）/ 不批准。
- 每条：裁定 / 依据（引我哪一节或哪个行号）/ 代价 / 反证条件。
- 我哪条错，直接说。

===== 变更表 v3.1 -> v3.2 =====
{changes}

===== 预注册原文 v3.2 =====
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
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "astra_prereg_v32_review.md")
    prereg = open(os.path.join(HERE, "PREREG_WAVE15A_v3_2.md")).read()
    changes = open(os.path.join(HERE, "CHANGES_v3_1_to_v3_2.md")).read()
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