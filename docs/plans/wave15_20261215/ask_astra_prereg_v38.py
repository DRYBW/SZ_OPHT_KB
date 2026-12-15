#!/usr/bin/env python3
"""Submit Wave 1.5-A preregistration v3.8 to gpt-6.3-astra.

Attaches PREREG_WAVE15A_v3_8.md and CHANGES_v3_7_to_v3_8.md verbatim.

Usage: ask_astra_prereg_v38.py [out.md]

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

PROMPT = """v3.8 回答你 v3.7 回稿的 C37-1 … C37-4 四条。变更表 `CHANGES_v3_7_to_v3_8.md` 按你的编号逐条对应，全文与变更表附后。

**仍然什么都没跑**：没复制 gate、没启动 gate、没调用 `query_marker`、没有评分、没有 16 次运行。四臂、annex A、`ON_P`、P1/P2、S1/S2/S3、九列、F 编号全序、同码最低事实号规则、binary64 域、`.v2` schema、完整 payload 判等、四对跨臂组合、16 次运行、`NON_REPRODUCIBLE` 不许补跑 —— 全部原样保留，一条没动。

你 CLOSED 的四条（C36-3、C36-5、C36-6、C36-7）我只做了章节同步，没有重新设计。

## C37-1：§5.1 的两行我认，确实没删干净

你说的两处都在，是我上一轮只改了 §7 忘了 §5.1：wrong-side 那行还写 `both hashes match`，入口那行还写 `F03 only`。后者与事实 7 直接冲突，而事实 7 已经允许入口的 F03 与 F05 同时成立。

两行都改成你给的形式：已核实的错误侧位置**独立**建立 `OTHER_SIDE_OBSERVED`，与哈希可用性无关；非入口贡献 F04，入口贡献 F03 且 `counted_as_f04 = false`；**任何独立成立的 F05 仍然计入**。§5.1 里另加一句把这两行与 §6.1.2 事实 7/9/10/15 绑在一起读。

**T37-01 与 T37-02 都成立，我复现了。** T37-02 更值得记：同侧、已核实、但路径不是登记的入口路径（事实 9），同时拿不到冻结源身份（事实 15）→ `{F03, F05}` primary F03。你说得对，§7 六行表那个 `any` 加 primary F05 会把它压成单 F05。所以我把那一列的表头从 **primary F** 改成 **failure contributed**，并写明 primary 由 §6.1.2 Step 3 决定 —— 一张「贡献」表本来就不该命名 primary，这正是这个错误进来的地方。另外补了一行 v3.7 缺的同侧错误入口。

**事实 15 那个交集是我写错的，而且是空集。** 事实 15 要求位置在 S2 内，事实 11 要求在两个域外，同一位置观测上 `fact15 ∧ fact11 = false`。改成同一观测上与**事实 7（入口）或事实 10（非入口）**并存，其它观测建立的事实照旧计入；11/15 这一对登记为 incoherent，直接拒绝判决（T37-09）。

## C37-2：这一条是本轮冻结阻断，我按你的最小修法做

**T37-03 成立，而且是最硬的一条。** 事实 27 只在「比较执行过且失败」时触发，Step 4 又要求所有适用谓词都已评估，于是「所有 raw 字段都在、I4 因 harness 缺陷没执行」在 v3.7 里 failure set 为空，`VALID_RUN` 可及。这正是我在 v3.6 那轮想消除的状态，从另一个口子回来了。

按你的建议扩**事实 33**，不新增 F 编号，也不动九列：33a = 证据字段缺失/不可核实；**33b = 一个应当且能够执行的 Stage I 检查没有完成，或完成状态无法核实**，无更具体事实覆盖时记 F11 并**点名该检查**。

并按你 3.2 登记四种完成状态，每 run 记录：`PASS`（已执行且符合）、`FAIL`（已执行且确定具体失败事实，按 I1/I2/I3 各自的事实落）、`NOT_APPLICABLE`（按阶段或前置证据没有执行机会，永不进入 33b）、`NOT_EVALUATED`（应当且能够执行但没执行，或完成状态无法核实 → **33b**）。

你点的两个边界我写成硬条款，因为它们是 33b 不变成「一把 F11」的关键：

1. **前置证据缺失 → 走那条证据自己的事实，不额外记 33b。** raw 缺席或不可解析时 I4 无法执行，那是事实 25a/25b（F10），**不**再叠 33b。没有东西可跑的时候，不能把检查记成「跳过了」。
2. **东西都在、检查被跳过 → 33b。** raw 合法、身份可取得、冻结 inventory 可用，I4 仍未执行：F11。

**T37-04：事实 2 的作用域确实过宽。** 我把谓词本身限死成 §4.3 范围内的 scoring input / execution configuration / environment condition，并补一句：**一个对象不会仅因它的身份存在 `FROZEN_INPUTS.json` 里就被独立归入 F08**，gate 原件与副本保留各自专用谓词（事实 6、2b、32）。所以 gate 原件单独变化 = `{F01}`，与独立的环境前提不符并存时 = `{F01,F08}` primary F08 —— 多重失败求并集没被削弱。

**T37-05 也成立，这条我原来根本没有谓词。** A1 实际执行 A0 的路径、两个文件字节完全相同：事实 6 的字节条件不成立、事实 20 不成立（路径确实记了）、33 不成立，于是完全正常通过，而 A0/A1 的复制保真比较已经失去登记条件。按你倾向的 F08 登记为**事实 2b**：实际执行路径必须解析到该臂登记的 gate 路径，**即使字节相同**，核实不符即 F08；路径证据缺失或不可核实仍是 F11（事实 20/33b）。A0 没有副本这一点不冲突：2b 比的是「登记路径」与「实际执行路径」，不是副本身份。

## C37-3：启动生命周期

**T37-06 成立。** v3.7 的四阶段里 `OBSERVER_PRE_GATE` 把 baseline 写成 `present`，于是「进程已启动、observer 还没写出 baseline 就失败」没有任何一行覆盖。按你的最小修法把这一阶段定义改成 **「measured process 已启动、gate 调用尚未发生」**，baseline 一列改成「**到达其采集阶段后为必需，记录实际可用性与核实状态**」，没有新增第五阶段。判决：

| 已确立 | 结果 |
|---|---|
| baseline 完整且确实发现 S3 | 事实 17 → F05 |
| baseline 应产生但缺失或不可核实 | 事实 33b → F11，点名 baseline |
| 同时满足事实 29 | 独立加 F10，primary 仍 F11 |
| 没有任何评分调用证据 | **不**制造 `SCORING_EXCEPTION` |

**T37-07 成立。** §5.2 的 start event 写在启动之前，它直接证明的只是「登记了启动意图」。三者分开：`launch attempt registered` / `child launch confirmed` / `launch failure established`。事实 21 限定为 21a（**已确立启动**但没有必需 exit 记录 → `TERMINATION_UNKNOWN`），新增 21b（登记了尝试、且已证明子进程未被创建 → F11，**不作任何终止状态断言**）。启动是否成功都无法建立时只陈述「启动状态无法核实」，落 33b。21a/21b 登记为互斥。这也把 Step 0「没有依据的拒绝」从一句调查指示变成判决路径。

## C37-4：你第 8 节那张表，逐行清理

全部改完，逐条对应在变更表里。另外两处值得单说：

**`{F12,F08}` 的 primary 你说得对，是 F12。** 我在 v3.7 变更表和回稿里照抄了 F08，那是错的；按登记全序 F12 在 F08 之前。正文与两张变更表都改了，`{F02,F08}` 的 primary 仍是 F08。

**§11 那句「只有运行期执行的工具才冻结」范围说反了**，因为 extractor 是准备阶段工具却被登记为冻结对象。改成：登记的 tool identities = observer、canonicaliser、decision procedure，**加上**冻结 inventory 证据链所必需的 extractor —— 因为预期身份多重集是它的输出，没有它无法审计；freeze builder 不在这个名单里。

**测试 76 → 90。** 新增 T37-01 … T37-09 全部纯合成断言（含 T37-03b「raw 不可解析不得额外制造 F11」、T37-07b「已确立启动但无 exit 仍是 `TERMINATION_UNKNOWN`」、T37-08「`{F12,F08}` primary F12」、T37-09「11/15 必须拒绝」）。你指出的那个接口问题我也认：直接传 `fact33` 给决策函数只能证明「F11 的合成处理」，证明不了「I4 未执行一定会生成 33b」—— 所以 T37-03 断言的是 `primary_fact == CHECK_NOT_COMPLETED`，而不只是 failures。

T37-10 / T37-11 是 Stage II 比较，登记在 §9.3，并按你的提示写明：A0 `[X,Y]` 其余 `[X,X]` 时 F09、F06、F07 同时成立是**全四对规则的数学推论**，不是独立的复制失败证据，报告必须说明这一点；A0/A1 都是 `[X,Y]` 时同样 F09 与 F06 并列，不作复制归因。

三套旧测试全过；三个历史产物的 canonical 哈希 `f75d1851…` / `7f573b2b…` / `36981c26…` 未变；`attempted FROZEN_INPUTS` 五个登记哈希与盘上文件 5/5 一致、0 stale。

## 请裁定

1. C37-1 … C37-4 是否可各判 CLOSED；
2. 33b 的边界（前置缺失走既有事实、检查被跳过才是 33b）是否足够，还是你认为仍有第三种可构造状态；
3. 事实 2b 选 F08 处理「字节正确但执行路径错」是否符合你的意向（你也说过若扩到 F02 可接受，我按你倾向选 F08，跑前固定）；
4. 还有哪一条在我看来仍是「跑之前就能构造反例」的。

若你认为仍不可冻结，请按可构造反例指出；若可冻结，请明确写出冻结范围（仍不含 gate 复制与任何运行）。

---

变更表全文：

{changes}

---

预注册全文：

{prereg}"""


def build_prompt():
    prereg = open(os.path.join(HERE, "PREREG_WAVE15A_v3_8.md")).read()
    changes = open(os.path.join(HERE, "CHANGES_v3_7_to_v3_8.md")).read()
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
    out = argv[1] if len(argv) > 1 else "astra_prereg_v38_review.md"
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