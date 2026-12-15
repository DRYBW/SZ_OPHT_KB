#!/usr/bin/env python3
"""Submit Wave 1.5-A preregistration v3.4 to gpt-6.3-astra.

Attaches PREREG_WAVE15A_v3_4.md and CHANGES_v3_3_to_v3_4.md verbatim.

Usage: ask_astra_prereg_v34.py [out.md]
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

PROMPT = """v3.4 只做一件事：关 R09a（你标为"当前最大的冻结阻塞项"）。变更表 `CHANGES_v3_3_to_v3_4.md` 逐条对应，全文与变更表附后。

**仍然什么都没跑**：没复制 gate、没启动 gate、没调用 `query_marker`、没有评分。四臂、annex A、`ON_P`、P1/P2、保守结果类、16 次运行，按你的话一次没动。

## 一、你给的编号我要先认错

我上一轮汇报里把剩余项写成 R07b/R09b/R10c/R11b/R12a/R12b，和你原文对不上。你原文是：R07a 关闭、R09a 未关闭、R10b 部分关闭、R11a 未关闭、R12 部分关闭、R13 关闭。**以你的编号为准**，我按你的用。

## 二、R09a：你说的两种合法 canonical 表示，是三种

你指出 §5.4 与 §9.1 冲突。实际是**三处定义互不相同**——§5.4 一张手写映射表、§9.1 的正文、以及 `canonicalise.py` 的实现各是一版。四处冲突：

| v3.3 §5.4 | §9.1 与产物 | 若照 §5.4 实现的后果 |
|---|---|---|
| 153 的 `agg` = `{total, correct, acc, topn, twin}` | `topn`/`twin` 排除；`by_src`/`by_study` 在 `agg` 内 | 只有 `by_study` 不同 → 哈希不动（**你的 FC1 破**）；只有 `topn` 不同 → 哈希动（**FC2 破**） |
| 82 的 `mode`/`collapse` 只在 `agg` 里 | 成员相同，但 §9.1 把它们放在 payload 顶层（仅 82） | 同一输入两种合法布局（**FC3 破**） |
| 行级 `identity` + `evidence` 是**具名**字典 | 行是**定位置数组**，identity 在首位 | 同一输入两种字节序列（**FC3 破**） |
| `top3[1]` 走 `repr(float)`，"两边都不是整数" | 两边都是 `int`，实测 396/396、242/242 | int `10` 编成 `"10.0"`（**FC5 破**） |

**处理方式是删，不是改。** §5.4 现在只定义 raw 白名单，并明写"构造只在 §9.1 定义一次，此处不复述"。补一张改正后的副本仍然是第二份定义，仍会漂。

**这一条被做成了载入期断言，不是承诺**：`canonicalise.py` 在 import 时断言 `aggregates ∪ {rows} ∪ excluded == whitelist`，且 `excluded ⊆ whitelist`、`aggregates ∩ excluded = ∅`。将来谁把某字段从 aggregates 拿掉却没加进 excluded，工具**拒绝载入**。所以未登记字段无法经由 excluded 列表静默消失（**你的 FC4**）。

## 三、你要求的四道检查，我原来是三个且第一个是错的

> identity uniqueness — ... this is the multiset check of §5.1, restated at the item level

这句撤回。`expected = {A:2, B:1}`、`observed = {A:2, B:1}` 多重集完全相等，身份仍不唯一。四道分开登记：

| # | 检查 | 阶段 | 失败 |
|---|---|---|---|
| I1 | 预期身份每个 multiplicity 恰为 1 | 冻结 | 停冻结 |
| I2 | 派生排序键在相异身份间唯一 | 冻结 | 停冻结 |
| I3 | 身份元素类型在登记集合内，**不做转换** | 冻结 | 停冻结 |
| I4 | 观测身份多重集等于冻结的预期多重集 | 每次运行 | F10 |

**I3 就是你点的那条"没有完整给出的转换规则"。** 我原来写"after the registered coercion"却从没给出规则，而代码在用 `str()`：`str(None)` 是 `"None"`，一个缺失值被变成看起来合法的身份。现在身份值必须**本来就是** JSON 字符串；`None`、数字、布尔、列表、空串各自 F10，一律不转换。

**而且 I1/I2/I3 在 extractor 里根本不存在**——只写在正文里。`tools/extract.py` 现在在写冻结件之前强制这三道，失败即非零退出且不写任何文件。现有冻结件确实唯一（153/153、82/82），但那是缺陷的不在场，不是检查的证据。现在按构造成立。

**I1 与 I2 在实现里真的是两道。** 排序键 `"|".join(identity)` 现在是**派生、不入 payload**；payload 存列表。v3.3 存的是拼串，于是这两道检查在代码里是同一次集合查找，而且 `("A|B","C")` 与 `("A","B|C")` 被报成 `duplicate identity 'A|B|C'`——诊断错误：重复的修法是找重复项，碰撞的修法是改分隔符或键构造。现在 I1 先跑、I2 后跑，碰撞报 `sort-key collision` 并列出两个身份。**顺序反了会把每个真重复项都标成碰撞。**

## 四、FC5：`1` vs `1.0`

数值渲染改为按 JSON 词法形式定向，**没有任何逐字段例外**：`1` 载入为 int 渲染成 `1`；`1.0` 载入为 float 渲染成 `"1.0"`；`true`/`false` 渲染成 `true`/`false`；`NaN`/`Infinity` 任意深度一律 F10。输入文本在规范化开始前就定死了类型，所以两个合规实现不可能对同一值给出两种编码——这正是你的 FC5。

序列化用 `allow_nan=False`，逃过校验的值会抛错，而不是写出一份无法再解析的 payload。

**两处实测出来的类型事实，不是假设：**

- `ok` 在 153 是 `bool`，在 82 是 **`int` 0/1**。都按原样保存。`ok` 从不跨 gate 比较，所以类型差异造不出假相等。
- `top3[1]` 两边都是 `int`。v3.3 声明"两边都不是整数"并强制 `repr(float)`——那个声明是假的，那条规则本身就是 FC5 的口子。撤回，不是改正。

`mode`/`collapse` 的 `str()`/`bool()` 强转也撤回：`bool(1)` 会接受 int 而 gate 发出的是 JSON 布尔，把漂移藏起来。

**schema 版本从 v1 移到 v2**，因为身份表示变了、字节就变了；字节动了版本不动是没意义的。没有任何一次资格运行跑过，所以没有基线/manifest/产物引用 `.v1` 哈希；`.v1` 是我自测的哈希，记在文里只为将来不被当成结果。

**改动严格限于它声称的范围**：同一份 raw 输入上，153 行与 82 行的 `row[1:]`（证据）逐字节相同、`agg` 逐字节相同、旧 `row[0] == "|".join(新 row[0])`。只有身份表示与 schema 字符串动了。`agg` 仍是 `correct=139, total=153, acc=0.908497` 与 `total=59, n=82, acc=0.719512`，与 Wave 1 的数一致。这是表示修复，不是数据变更。

## 五、你要的合成输入证明，结果如下

| 检查 | 结果 |
|---|---|
| 新测试套跑 v3.4 代码 | **28/28 通过** |
| **同一套跑 v3.3 旧代码**（反向验证） | **17/28，11 条失败** |
| 碰撞用例在旧代码 | 报 `duplicate identity 'A|B|C'`；新代码报 `sort-key collision` |
| `top3` 内 `NaN` 在旧代码 | **接受**（会写出非法 JSON）；新代码拒绝 |
| `identity=None` 在旧代码 | **接受**为 `"None"`；新代码拒绝 |
| `mode=1`/`collapse=1` 在旧代码 | **静默强转**；新代码拒绝 |
| 真实产物各跑两次 | 153 → `f75d1851…`、82 → `36981c26…`，重复一致 |
| v1↔v2 payload 逐行 diff | 235 行证据与 `agg` 逐字节相同 |
| extractor 合成测试 | 全过 |
| `guard_identity_unique` 负例 | **6/6 拒绝**（重复、碰撞、`None`、int、空串、缺键） |

**我不能声称的**：确定性不是正确性。稳定地重复同一个错，哈希也一样。这套证明的是构造是全域的、确定的，且你登记的五条反证条件在现行代码下无法被合法输入满足；它不证明我理解的 payload 内容是对的——那是评审问题，所以这份文件没冻结。

## 六、剩下三条，我要你先裁方向再动手，别让我再白跑一轮

R09a 之外还开着 **R10b（两个边界）、R11a（取证与失败分类仍未唯一）、R12（历史出处与独立提取边界）**。我这轮只改了 R09a 相关，这三条一个字没动。

请你分别给我一句方向：

1. **R10b**：你说的"两个边界须统一"具体指哪两个？我读到的是目录成员比较的类型范围、与 `NAME_SHADOWING` 的归属边界。如果我读对了，我按你原文措辞统一；如果我读错了，直接指出行号。
2. **R11a**：你说"正文仍然没有形成唯一的取证和失败分类规则"。你的意思是应当做成**一张按 (证据类型 × 失败类别) 的单一判决表**，且每一格只有一个答案吗？我准备把 §6.4 与 §8 合并成一张这样的表，不加检测器、不加运行次数。
3. **R12**：历史出处与独立提取的边界，我准备写成"可复现 ≠ 可归因"的两条独立声明，并把独立提取限定在已登记字段范围内。这个方向对吗？

如果你认为 v3.4 的 R09a 仍未关闭，请直接给反证条件失败的那一条；如果已关闭，请明确说"R09a 关闭"，我再动那三条。

## 七、附原文

### 变更表 `CHANGES_v3_3_to_v3_4.md`

{changes}

### 预注册全文 `PREREG_WAVE15A_v3_4.md`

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
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "astra_prereg_v34_review.md")
    prereg = open(os.path.join(HERE, "PREREG_WAVE15A_v3_4.md")).read()
    changes = open(os.path.join(HERE, "CHANGES_v3_3_to_v3_4.md")).read()
    # No str.format here: the body contains literal braces (gate key layouts, JSON) and
    # .format() would read them as fields -- this is what killed six identical attempts
    # with KeyError: 'pi' before anything was sent.
    prompt = (PROMPT.replace("{changes}", changes).replace("{prereg}", prereg))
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