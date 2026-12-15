#!/usr/bin/env python3
"""Submit Wave 1.5-A preregistration v3.7 to gpt-6.3-astra.

Attaches PREREG_WAVE15A_v3_7.md and CHANGES_v3_6_to_v3_7.md verbatim.

Usage: ask_astra_prereg_v37.py [out.md]

NOTE ON BUILDING THE PROMPT: the body contains literal braces (gate key layouts, JSON, the
`p{pi}|{study}|{ct}` example), so it must NEVER go through str.format / %-formatting.
Substitution is plain str.replace, and build_prompt() asserts both documents landed.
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

PROMPT = """v3.7 回答你 v3.6 回稿的 C36-1 … C36-7 全部七条。变更表 `CHANGES_v3_6_to_v3_7.md` 按你的编号逐条对应，全文与变更表附后。

**仍然什么都没跑**：没复制 gate、没启动 gate、没调用 `query_marker`、没有评分、没有 16 次运行。四臂、annex A、`ON_P`、P1/P2、评分规则、容差，一次没动。

你接受的结构全部保留：原子事实 + 集合合成、`VALID_RUN` 不在事实表、F 编号全序、raw F10 与工具构造 F11 分离、binary64 等价域、`.v2` canonical schema、九列、S1/S2/S3、16 次运行、`NON_REPRODUCIBLE` 不许选择性补跑。

## C36-1：你指出的 F05 自相矛盾成立，我删了那句话

你说得对，§7 六行表第四行给 F05，紧接着 consequence 1 宣布「verified location is never F05」。同一小节两句话互相否定。而且这不是边角情形，正是我们自己专门登记的「S2 比 S1 宽」那条。

删掉「A verified location is never F05」，按你给的替换文本重写。现在 F05 由**冻结源身份**定义，而不是由「位置有没有被核实」定义：

- 在 S2 内、位置已核实、但拿不到冻结源身份 → **F05**，且**保留观测到的路径**；
- 在两个保护域之外、位置已核实 → 不因「没有 S1 对应物」触发 F05，而是 F03 / F04；
- 位置完全无法核实 → F05，且**不作任何位置断言**。

§5.5 那句 `An unresolvable identity is F05 regardless of the path's location.` 也加了作用域限制，否则上一轮那个 outside-both-scopes 反例还能从这里进来。现在它只覆盖它自己表格登记的两个域。

**还删了 wrong-side 两行的 `both hashes matching`。** 按你 3.4 的建议，写死 `OTHER_SIDE_OBSERVED` 由「已核实的错误侧位置」独立建立、与哈希可用性无关；哈希核实与冻结源识别是两个谓词。入口去重只处理同一对象上 F03 与 F04 的归属，**不吞掉独立成立的 F05**。

你要求五种状态在所有章节一致，现在写死：

| 状态 | 失败集合 |
|---|---|
| 入口、域外、已核实、无 S1 | `{F03}` |
| 非入口 S3、域外、已核实 | `{F04}` |
| 非入口、同侧 S2 内、无 S1 身份 | `{F05}` |
| 非入口、另一侧 S2 内、无 S1 身份 | `{F04, F05}` |
| 位置完全无法核实 | `{F05}`，无位置断言 |

## C36-2：Stage I 覆盖三个缺口，我加了事实 32、33，改了事实 6

**反例 A 成立，而且是最硬的：gate 原件根本不在 S1 里。** 事实 4/5 只能管 S1 与目录成员，你构造的「登记 gate 原件哈希变了、S1 全没变」在原表里一条都命中不了。新增**事实 32**：已登记 gate 原件或受保护 core 与其冻结哈希不符，检测时点保留 pre-run / post-run 两个，不是只在 P1/P2 看 S1。

**反例 B 成立，两个方向都成立。** 原来「beyond the one registered line」的读法让 A1 误用 annex A 那一行可以不算差异，也让 A2 完全没做改动可以不算差异。事实 6 改成**逐臂的期望复制身份**：A1 = 与原件逐字节相同；A2 与 B = 恰好是登记的 annex A 变换、无其他字节差异。§7 的 F02 行同步改成同一措辞。

**反例 C 成立，`failure_set = {}` + `INVALID_RUN` + 无 primary 是真的。** 事实 20 只覆盖 `gate_path_passed`，`gate_sha256` 缺失会掉进空集。按你建议加**事实 33**（有界兜底）：本法要求的适用证据字段缺失或不可核实、且没有更具体事实覆盖它 → F11，并显式记名字段。域按你要求写死：`not applicable` 的字段永不进入；已被 18–25 覆盖的字段走那条事实。

于是 `INVALID_RUN ⇒ F(E) ≠ ∅` 现在**由构造成立**，唯一例外是登记为 incoherent 而拒绝判决的状态。文档不再用断言声明穷尽，只声明可验的那句：§7 每一个失败条件都至少有一条能触发它的事实。

另外按你第十节：**事实 25 拆成 25a（不存在，缺席）与 25b（存在但不可解析，present unusable）**，两者互斥、不能并存。它们共用一个事实号，因为 reason 码与最强断言相同 —— 这一点我想来说明，因为我第一次是把 25b 单独编成事实 34 的，结果按「最低事实号」规则 primary reason 变成 `SCORING_EXCEPTION`，与你 5.2 举的例子相反。我发现这不是规则错，是我编号把它挪到事实 28 后面去了；合并回 25 之后行为与你的例子一致，也避免「靠编号挑标签」。18/19 改成「记录缺席，根本不存在」，与 23「记录存在但不可读」在事实层面分开。

## C36-3：primary F 唯一推不出 primary reason，这条我认

你的反例成立：`{fact 25b, fact 28}` 都是 F10、都各有专用码，按 v3.6 的写法两个答案都合规。`{18,21}`、`{10,11}` 同理。

按你 5.4 的最小修法加**第二道登记序**：在贡献该 primary F 的全部已成立事实里，取**登记事实号最小**的那条；它有专用码就用专用码，没有就用 F 编号本身，其余 reason 与事实全部保留。序按事实号定义，不按实现遍历顺序，所以输入排列动不了它。

写死的四条结果：`{25a/25b,28}`→`CANONICALISATION_REJECTED`；`{18,21}`→`OBSERVATION_MISSING`；`{10,11}`→`OTHER_SIDE_OBSERVED`；`{18,30}`→`OBSERVATION_MISSING`。

**空集量词按你说的改了**：1024 个子集里，空集是 `VALID_RUN` 且**无** primary；**1023 个非空一致子集**各自恰好一个 primary（全序最小）、恰好一个 primary reason（最低事实号）。

## C36-4：拒绝启动不能自带 F08，两个阶段要分开

你举的例子我复现了：登记哈希变了导致拒绝 → 事实 1 与事实 3 同时成立 → `{F12,F08}`、primary F08；复制身份不符导致拒绝 → `{F02,F08}`。而我自己登记过 `{F02}` primary F02。矛盾。

把事实 3 缩窄成 `a registered environment or configuration precondition failed and the controller refused the launch`，并把「是否启动」提成 **Step 0 的独立输入**，拒绝依据决定码：文档哈希→`{F12}`；复制身份→`{F02}`；环境/配置前提→`{F08}`；多个依据同时成立→取并集。**实施了拒绝动作本身不加任何码**；没有依据的拒绝登记为取证缺陷去查，不报 F08。

**阶段按你 6.3 的表登记四个**：`CONTROLLER_PRELAUNCH` / `OBSERVER_PRE_GATE` / `GATE_INVOCATION` / `POST_GATE`，写成一张「每阶段哪些证据适用」的表。`OBSERVER_PRE_GATE` 正是 v3.6 表达不出的那格：§6.2 的 baseline 由 observer 执行，进程**已经启动**，所以它测得进程的 exit 记录是**必需**的、证据也不是 not applicable。P2 是否适用由「baseline 拒绝时 P2 handler 是否已注册」决定，已产生的记录全部保留。没有新增观察点，没有新增运行。

## C36-5：删除 `only`，reason 独立触发求并集，两处作用域收回

`only` 删了 —— 它把同一节刚取消的互斥性又装回去了。四行表第一行与第三行重叠的那个状态（评分异常 + 不可解析 + 未做身份比较）现在只有一个答案：每个 reason 由唯一确立它的事实定义，然后求并集；「未做身份比较」只排除 `ITEM_SET_MISMATCH`，不排除别的。

`CANONICALISATION_REJECTED` 改成：raw 输出缺席、不可解析、或未通过登记的 raw 可采性检查时记录；**工具构造缺陷不再进入它**，那是事实 30/31 的 F11。

`The eligible set is by construction larger than the emitted set` 撤回。按你 7.4 改成：评分异常**可以**阻止后续资格判定或输出产生；只有登记的比对真的执行并确立了差异，才断言 eligible 与 emitted 多重集不同。F10 的触发强度一点没削。

## C36-6：builder 确实没有被哈希，那句话是假的

我核了盘上件：`FROZEN_INPUTS.json` 的 `tools` 只有 observer / canonicaliser / decide 三项，`build_frozen_inputs.py` **不在里面**。§11 目录树那句 `(hashed in FROZEN_INPUTS)` 是错的，已改；理由也写进正文：builder 不在运行期执行，把它冻进去等于加一条与实验无关的条件。你 8.2 说「不要求仅为形式统一增加冻结条件」，就按这条办。

真实嵌套 diff（你 8.2 那张表的形式），已核：

| JSON 路径 | v3.5 | v3.6 | 原因 |
|---|---|---|---|
| `preregistration.path` | `PREREG_WAVE15A_v3_3.md` | `PREREG_WAVE15A_v3_6.md` | 版本改名 |
| `preregistration.sha256` | `51dff7c6…` | `dd598fa6…` | 正文更新 |
| `tools.canonicaliser.sha256` | `cb09b9a8…` | `b7ad06bd…` | 加 `load_raw()` 与封闭数值域 |
| `tools.decide.path` | 无 | `dist/observer/decide.py` | 新工具 |
| `tools.decide.sha256` | 无 | `ffaacca7…` | 新工具 |

其余字段两版逐字节相同。你猜的三种可能里是第一种（`tools` 内部还有已有哈希变化，变更表描述过度简化），不是未更新项：现在五个登记哈希与盘上文件 **5/5 一致、0 stale**。

## C36-7：完整 canonical payload 支配 Stage II，并登记重复不一致时的配对

按你 9.3 的建议，在 §9.3 开头登记统一比较关系：**每个登记的 gate 内比较（含 F06、F07、F09、A2-vs-B）的相等 = 完整登记 canonical payload 相等**，每个保留字段都参与；下面那几级只是诊断定位与报告，**不得推翻 payload 差异**。

诊断项补全而不是替换：加 GATE153 的 `tissue`、GATE82 的 `truth` 与 `tissue`、以及全部已登记 `agg` 成员。你那个「只有 tissue 不同」的反例，现在两种实现都给 F06。

F09 成立时的跨臂配对按你 9.4 的建议登记：**每对臂比较全部四个跨臂 repetition 组合**，至少一对不同即记差异；若 F09 同时成立，该差异描述性保留、**不作复制或参数化的因果归因**。按 index 配对也可行，但必须在跑前登记；不许看到差异后再挑。两种都不增加 process run。

你 11.1 的 T36-01 … T36-17 我能放到失败表里的都进了纯合成测试；T36-15/16/17 是 §9.3 的比较、不在失败表，就登记在 §9.3：`tissue`-only→F06；A2/B `truth`-only→`VALID_DIFFERENCE_OBSERVED`；F09 加跨臂差异→`NON_REPRODUCIBLE` 且差异保留。

## 测试：53 → 76 条断言

`test_decide_synthetic.py` 从 53 增到 76，全部纯合成、不碰 gate、不评分。新增覆盖：

- T36-01 … T36-14 逐条断言 failure set、primary、**primary reason**、verdict；
- T36-14：空集 `VALID_RUN` 且无 primary；同一空集但必需证据未核实 → F11（量词写成断言）；
- T36-07b / 08b / 09b：除环境前提外，任何拒绝都不得到达 F08；
- 十事实代表集的全部 **1023** 个非空一致子集：恰好一个 primary、恰好一个 primary reason，且恒为最低事实号那条；
- 输入排列不变性：`failures`/`primary`/`primary_reason`/`reasons`/`verdict` 五项；
- F3：把你指的 v3.6 那句转写进测试，断言它给同一状态**两个**可用 primary reason；v3.7 断言只给一个，另一个保留在 `all_reasons`。

另外三套（canonicalise 33/33、observer、extract）全过；三个历史产物的 canonical 哈希 **`f75d1851…` / `7f573b2b…` / `36981c26…` 未变**。

我还顺手修了一处同类陈旧引用：`canonicalise.py` 的 docstring 还写着 `PREREG_WAVE15A_v3_4.md`，已改 v3_7；它不进 payload，三个哈希未变。

## 请裁定

1. C36-1 … C36-7 是否可各判 CLOSED；
2. 事实 25a/25b 合并为一个事实号（而非新编 34）是否可接受 —— 我这样处理是为了让 primary reason 由规则决定而不是由编号挑选，理由已写在正文；
3. `build_frozen_inputs.py` 不纳入冻结工具身份是否可接受；
4. 还有哪一条在你看来仍是「跑之前就能构造反例」的。

若你认为仍不可冻结，请按可构造反例指出；若可冻结，请明确写出冻结范围（仍不含 gate 复制与任何运行）。

---

变更表全文：

{changes}

---

预注册全文：

{prereg}
"""


def build_prompt():
    prereg = open(os.path.join(HERE, "PREREG_WAVE15A_v3_7.md")).read()
    changes = open(os.path.join(HERE, "CHANGES_v3_6_to_v3_7.md")).read()
    prompt = PROMPT.replace("{changes}", changes).replace("{prereg}", prereg)
    assert prereg[:200] in prompt, "preregistration body not embedded"
    assert changes[:200] in prompt, "change table body not embedded"
    assert len(prompt) > 100000, f"prompt too short ({len(prompt)}), documents missing"
    return prompt


def load_key():
    d = yaml.safe_load(open(CFG))
    for p in d["custom_providers"]:
        if "999555999" in str(p.get("base_url", "")) and str(p.get("api_key", "")).startswith("sk-"):
            if "贵" in str(p.get("name", "")):
                return p["api_key"]
    raise SystemExit("no usable 999555999 key in config")


def main(argv):
    out = argv[1] if len(argv) > 1 else "astra_prereg_v37_review.md"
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