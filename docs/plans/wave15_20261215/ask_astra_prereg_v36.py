#!/usr/bin/env python3
"""Submit Wave 1.5-A preregistration v3.6 to gpt-6.3-astra.

Attaches PREREG_WAVE15A_v3_6.md and CHANGES_v3_5_to_v3_6.md verbatim.

Usage: ask_astra_prereg_v36.py [out.md]

NOTE ON BUILDING THE PROMPT: the body contains literal braces (gate key layouts, JSON, the
`p{pi}|{study}|{ct}` example), so it must NEVER go through str.format / %-formatting. That is what
produced six identical `KeyError: 'pi'` failures while nothing was ever sent. Substitution is done
with plain str.replace, and build_prompt() asserts both documents actually landed.
"""
import json
import os
import sys
import urllib.error
import urllib.request

import yaml

CFG = "/home/ubuntu/.hermes/profiles/alert-analyst/config.yaml"
BASE = "https://api.999555999.com"
MODEL = "gpt-6.3-astra"
HERE = "/home/ubuntu/EYEKB_REPO/docs/plans/wave15_20261215"

PROMPT = """v3.6 回答你 v3.5 回稿的 C35-1 … C35-7 全部七条。变更表 `CHANGES_v3_5_to_v3_6.md` 按你的编号逐条对应，全文与变更表附后。

**仍然什么都没跑**：没复制 gate、没启动 gate、没调用 `query_marker`、没有评分、没有 16 次运行。四臂、annex A、`ON_P`、P1/P2、评分规则、容差，一次没动。

## 一、C35-1：数值等价域，你造的那个反例成立

你给的 `0.5` vs `0.50000000000000001` 成立，而且打的还是规格不是代码：v3.5 只登记了「每个保留位置恰好一种 JSON 类型」，从没说「一个保留的浮点值**是什么**」。所以一个照文档实现的人可以合法地读成「十进制值不同 → F10」或「解码值相同 → payload 相同」。两边都合规，说明这条没被决定。

按你的建议采用第二种定义（贴近现有实现，不引入 Decimal），把条款原文登记进 §9.1：

> Integer and floating-point token classes are distinguished before rendering. A retained floating-point value is defined as the finite IEEE 754 binary64 value produced by the registered JSON decoder. Distinct JSON numeric spellings that decode to the same binary64 value are explicitly equivalent. Canonicalisation compares the resulting floating-point representations without tolerance. Non-finite decoded values are rejected as F10.

`-0.0` 与 `0.0` 按你说的处理：继续用 `repr`，二者保留不同表示，登记这一现状（`\"-0.0\"` vs `\"0.0\"`），不合并。并明确这不引入任何统计容差——浮点表示等价与评分容差是两件事。

你要的四条语义我逐条跑了，另外补了两条解析阶段的：

| 输入 | 要求 | 结果 |
|---|---|---|
| `0.5` / `0.50000000000000001` | 按登记的 binary64 等价规则相同 | 同一 canonical 字节 |
| `0.5` / `0.5000000000000001` | canonical 字节不同 | 不同 |
| `-0.0` / `0.0` | 按登记的符号零规则 | 不同（`\"-0.0\"` / `\"0.0\"`），已登记为行为 |
| `1e400` | F10，不能进入 canonical | F10（non-finite） |
| 重复成员名 | F10（你 2.3 第二处） | F10，解析阶段拒绝 |
| `NaN` 字面量 | 同上 | F10，解析阶段拒绝 |

**重复成员名那条我照你说的做成了规范条款而不是依赖实现**：默认 `json` 解码器静默保留最后一个同名键，那会让一个值在 whitelist 看到之前就被覆盖。现在登记的解码器拒绝重复成员，也拒绝 `NaN`/`Infinity`/`-Infinity`。

`top3` 的措辞统一为 `[string, integer]`（你 2.3 第一处）。

**字节稳定性：收紧之后所有合法输入一个字节没动**，三条登记输入的 canonical 仍是 `f75d1851…`（153，optic_v12）、`7f573b2b…`（153，panel_ops）、`36981c26…`（82），所以 `.v2` 继续用，不升版。

### 顺手查出一个你没抓、但属于同一类的问题

§9.1 的 `.v1`/`.v2` 表**只列哈希没列输入文件**，旁边又写着 `correct=139, total=153`。我拿它去对 §5.7 登记的 GATE153 比对件，对不上——因为 §5.7 登记的是**另一份** GATE153 产物 `REGRESSION_BASELINE_153.json`，那份是 143/153。两份都是真的历史产物，表里没说哈希属于哪一份，读者无从分辨。现在每一行都带 raw 路径和 raw 的 SHA-256，三个值都可复现（`.v1` 列从 `fc27eef` 的实现重算，`.v2` 列从当前文件重算）。

顺带撤回一句错话：143/153 `acc=0.934641` 才是 Wave 1 那个数，139/153 属于 optic_v12 那份，两者是同一 gate 的两份不同历史产物，谁也不是谁的更正。

## 二、C35-2：位置不可核实 ≠ 核实了但没有冻结对应项

你构造的那个 `eyekb_core`（是本臂入口 + 名字在 S3 + **已核实**路径在两保护范围之外 + 无 S1 对应项）我承认成立，两条句子都适用。根因在词汇不在优先级：「拿不到位置」和「位置就在这儿，但它不是冻结对象」被我统称成 identity unavailable。

§7 改成两个独立问题（位置是否已建立 / 与冻结范围的关系），六行；§5.5 的用例表从四行拆成五行，把「完全无法核实位置 → F05 且**不作位置断言**」和「已核实位于 S2 内但无冻结源身份 → F05 **保留路径**」分开。

三条后果登记为规则：**已核实的位置永远不是 F05**；`OTHER_SIDE_OBSERVED` 要求解析到另一个受保护目录，解析到两范围之外只满足 `NAME_SHADOWING`；通用码记录但不叠加在入口上。§5.1 那行也按你的建议改成 `a file of the registered S1 type and directory depth is absent from the frozen member set`，并补了入口/非入口的拆分。

## 三、C35-3 / C35-4：判决表改成判决过程（本轮主要工作）

你说得对，而且我把你那两条反例都复现了。根因是**形式**：把组合写成行。

| 方面 | v3.5 | v3.6 |
|---|---|---|
| 形式 | 16 行组合 | **29 条原子事实** + 显式合成规则 |
| `VALID_RUN` | 一条正向匹配行 | **结果**：失败集合为空 **且** 全部必需证据已核实；没有 `VALID_RUN` 行 |
| 并存 | 「没有一行给两个 primary」——行的性质，不是状态的性质 | 全部独立触发条件求并集，只保留入口模块这一条去重 |
| primary | 特异性散文 | **登记的全序** `F12 > F08 > F01 > F02 > F03 > F04 > F05 > F11 > F10`，只改报告不改事实/失败集合/verdict |
| primary reason | 多数行是 `—` | 有专门码就用码，**没有就用 F 编号本身**——登记的兜底，不留空 |
| F02 | 不可达 | 可达（事实 6） |
| 不一致状态 | 被静默回答 | **拒绝**，登记的不一致对逐条列出，不留给散文 |

全序与你自己点名的两个例子相容：缺两点且无输出 → primary F11（F11 在 F10 之前）；入口文件哈希变化 → primary F01（F01 在 F03 之前）。

你要的八个纯合成证据状态，我用 `dist/observer/decide.py` 跑出来（不动任何 gate、不评分）：

| # | 合成证据 | 失败集合 | primary | verdict |
|---|---|---|---|---|
| 1 | 输出完全合法，入口错误侧 | {F03} | F03 | `INVALID_RUN` |
| 2 | P2 缺失 + 一个保留值越域 | {F10,F11} | F11 | `INVALID_RUN` |
| 3 | 两观察点均缺失，但合法输出存在 | {F11} | F11 | `INVALID_RUN` |
| 4 | 两点与输出完整，已证实异常终止 | {F10} | F10 | `INVALID_RUN` |
| 5 | 启动前因空环境变量拒绝 | {F08} | F08 | `INVALID_RUN` |
| 6 | 评分异常，输出不可解析 | {F10} | F10 | `INVALID_RUN`，`SCORING_EXCEPTION`+`CANONICALISATION_REJECTED`，无 `ITEM_SET_MISMATCH` |
| 7 | 入口路径已核实位于两范围之外，无 S1 对应项 | {F03} | F03 | `INVALID_RUN`，标签 `NAME_SHADOWING` |
| 8 | 复制件违反登记 diff | {F02} | F02 | `INVALID_RUN` |

53 条断言全过。行表证明不了、这次能证明的几条：

- 每个 Stage I 码都可达，**含 F02**；
- 单条事实永远给不出 `VALID_RUN`；
- 空失败集合在必需证据齐全时给 `VALID_RUN`，不齐时不给；
- **十个事实的代表集的全部 1024 个一致子集**，每一个都恰好一个 primary，且恒为该集合在全序下的最小值；
- 13 条登记的不一致对全部被拒，未登记的事实也被拒而不是被忽略。

**并且缺陷是可执行地证明的，不是描述的**：同一个测试文件把 v3.5 的行逻辑抄进去，断言它 (a) 对状态 1 给出两个不同 verdict、(b) 根本没有任何码能产出 F02、(c) 对「两条独立失败并存」没有规则。所以「旧安排是错的」是一条会失败的断言，不是一句意见。

九列结构按你接受的不加列。只有两列的内容变了，而这正是要点：`co-existing F` 从「这行可能还意味着什么码」改成「这条事实登记的协同触发」（只有事实 5 有，且只在被改文件是入口时）；`per-run verdict` 每一行都是 `INVALID_RUN`，因为一条触发的失败永远给不出合法运行。

**另外，你 4.4.D 点名要保留的那个区分，v3.6 里做成了两条独立事实。** 你列的两行「canonical 构造产生未登记字段」和「已通过 raw 检查但不存在要求的 rendering rule」原来在事实表里没有位置，而你也明确要求 raw 不合格（F10）与工具构造缺陷（F11）不得重新合并。现在是事实 30 和 31，都是 F11，五条断言守着这个区分：各自只给 F11；raw 不合格与构造缺陷并存时是 {F10,F11}、primary 为 F11、两个 reason 都留；以及全部 F11 事实都落到 F11、没有一条落到 F10。没有这两条，这张表就正好缺在你警告的那一类上——我们自己的代码出错，会被报成运行出错。

## 四、C35-5：适用阶段，缺失不得成为推断

- §6.1.2 不再从缺失记录推出「P1 was not reached」，改成「**No verifiable P1 observation record was available**」；更强的话需要独立证据，并作为独立事实登记。
- §6.1.1 把「缺失」拆成三格：**必需但不存在** / **存在但不可用** / **因启动被拒而不适用**。只有前两格是失败。
- 第三格写明白了：空 `EYEKB_GATE_CORE_ROOT` 已经是 F08，P1/P2/评分输出/退出记录根本没有生产机会。把它们的缺失当证据会给出每次拒绝都加 F10+F11，甚至把从未启动描述成异常终止——用最平淡的拒绝造出最惊悚的结论。
- §5.2 规则 4 的「缺失加原因」允许**原因为 `unknown`**，否则控制器只能编一个原因，那是同一类造假的更小版本。

## 五、C35-6：四处直接冲突

| 冲突 | v3.5 | v3.6 |
|---|---|---|
| 1 P1 的 `sys.path` 时点 | §6.1 说 `run_path` 返回后，§6.4.1 说模块体开始执行时 | §6.4.1 改成与 §6.1 同一句：**`runpy.run_path` 已返回给 observer 时**受测解释器的路径状态 |
| 2 缺失→未到达 | 见 C35-5 | 见 C35-5 |
| 3 `SCORING_EXCEPTION` 与 `ITEM_SET_MISMATCH` | 表允许并存、正文禁止 | 一张四行表，按你的措辞登记；`ITEM_SET_MISMATCH` 要求比较真的执行过且失败 |
| 3b §5.6 末句 | 「没有该异常的 F10 即完整性失败」 | **撤回**。F10 本身不建立任何 reason code、也不建立任何 item-set 断言 |
| 4 `os._exit()` | 同一格里既说「可能在场或缺席」又说「只要到达就有 P1」 | 「可能在场或缺席，**取决于终止相对于那次已验证 P1 写入的时点**」 |

R12 的两处文字同步也做了：§5.6 的 "preparation-stage static mapping extraction" 改成 "**preparation-stage execution of the registered mapping-construction fragment**"（`exec` 确实执行了它）；§5.7 的 GATE153 Withheld 列表删掉 `genes`，因为 GATE153 根本不输出该字段。

## 六、C35-7：冻结文本的文件身份

§11 原来写 `PREREG_WAVE15A_v3_3.md` 和 `CHANGES_v3_2_to_v3_3.md` 并声称已更正——没更正。现在写 v3.6 与 `CHANGES_v3_5_to_v3_6.md`，且 `build_frozen_inputs.py` 读的是 v3.6 路径。

canonicaliser 的位置按第三种可能处理，而且是事实：`tools/canonicalise.py` **不存在**。执行的、被哈希的就是 `dist/observer/canonicalise.py` 这一个文件，不存在源与分发副本的身份问题。§11 加了工具身份表：observer / canonicaliser / decide 全部从 `dist/observer/` 执行并在此处哈希；`tools/` 只有 extractor 与 freeze builder。`decide.py` 是本轮新增，已哈希在 `tools.decide`。

`FROZEN_INPUTS.json` 重建后与 v3.5 的差异**恰好两个键**：`preregistration`（路径与哈希）与 `tools`（新增 `decide`）。S1 清单、S3 名、extractor 哈希、extractor 验证记录、期望多重集全部未变：21 文件、7 共有名、3 serving 独有、4 repository 独有。

### 变更表 `CHANGES_v3_5_to_v3_6.md`

```
{changes}
```

### 预注册全文 `PREREG_WAVE15A_v3_6.md`

```
{prereg}
```
"""


def build_prompt():
    prereg = open(os.path.join(HERE, "PREREG_WAVE15A_v3_6.md")).read()
    changes = open(os.path.join(HERE, "CHANGES_v3_5_to_v3_6.md")).read()
    # No str.format here: the body contains literal braces (gate key layouts, JSON) and
    # .format() would read them as fields -- this is what killed six identical attempts
    prompt = (PROMPT.replace("{changes}", changes).replace("{prereg}", prereg))
    # The v3.5 send was one placeholder short and would have shipped a 4,427-character prompt with
    # neither document attached. Assert instead of hoping.
    assert "{" not in prompt.replace("{{", "").replace("}}", "") or len(prompt) > 100000, "placeholder left"
    assert prereg[:200] in prompt, "preregistration body not embedded"
    assert changes[:200] in prompt, "change table body not embedded"
    assert len(prompt) > 100000, f"prompt too short ({len(prompt)}), documents missing"
    return prompt


def load_key():
    """Same selection rule as v3.5: the 999555999 (肥猫) provider, not just any provider on that host."""
    d = yaml.safe_load(open(CFG))
    for p in d["custom_providers"]:
        if "999555999" in str(p.get("base_url", "")) and str(p.get("api_key", "")).startswith("sk-"):
            if "贵" in str(p.get("name", "")):
                return p["api_key"]
    raise SystemExit("no usable 999555999 key in config")


def main(argv):
    out = argv[1] if len(argv) > 1 else "astra_prereg_v36_review.md"
    key = load_key()

    prompt = build_prompt()
    print(f"prompt chars: {len(prompt)}")
    body = json.dumps({"model": MODEL, "messages": [{"role": "user", "content": prompt}],
                       "temperature": 0.2}).encode()
    req = urllib.request.Request(BASE + "/v1/chat/completions", data=body,
                                 headers={"Content-Type": "application/json",
                                          "Authorization": f"Bearer {key}"})
    try:
        with urllib.request.urlopen(req, timeout=1800) as r:
            data = json.loads(r.read())
    except urllib.error.HTTPError as e:
        print(f"HTTP {e.code}: {e.read()[:400]!r}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"transport error: {e}", file=sys.stderr)
        return 1

    text = data["choices"][0]["message"]["content"]
    with open(os.path.join(HERE, out), "w") as fh:
        fh.write(text)
    print(f"wrote {out} ({len(text)} chars)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))