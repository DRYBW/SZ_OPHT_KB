#!/usr/bin/env python3
"""Submit Wave 1.5-A preregistration v3.10 to gpt-6.3-astra.

Attaches PREREG_WAVE15A_v3_10.md and CHANGES_v3_9_to_v3_10.md verbatim.

Usage: ask_astra_prereg_v310.py [out.md]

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

PROMPT = """v3.10 回答你 v3.9 回稿的 C39-1 … C39-6 六条。变更表 `CHANGES_v3_9_to_v3_10.md` 按你的编号逐条对应，全文与变更表附后。

**仍然什么都没跑**：没复制 gate、没启动 gate、没调用 `query_marker`、没有评分、没有 16 次运行。四臂、annex A、`ON_P`、P1/P2、S1/S2/S3、九列原子事实结构、F 编号全序、同码最低事实号规则、binary64 域、`.v2` schema、完整 payload 判等、四对跨臂组合、16 次运行全部原样。你 v3.9 回稿判 CLOSED 的 C38-1 我没重开。

## C39-1：执行路径证据现在是四个状态，不是三个

absent → 事实 20；在场但不可核实 → **事实 33a**；前置齐备但比较未执行 → **事实 33b**；比较执行且不一致 → **事实 2b → F08**。四者互斥登记成表。事实 2a 里我上一版写进去的 `completed comparison that was never performed` 这个自相矛盾的措辞删掉了——它是"比较从未执行"和"比较完成且不一致"两件事被压成一句。

T39-01 与 T39-01b 分别断言中间两个状态：前者产出 `{33a}`、不点名任何被跳过的检查；后者产出 `{33b}` 并点名 `PATH_CONFORMANCE`。

## C39-2：解析期拒绝是事实 26，I4 不适用

你指出的是对的：重复成员违反的是登记的可接受性规则，而字节完全在场，所以不是 25b 而是 26；且拒绝发生在解析期，不存在可用对象，因此 I4 是 `NOT_APPLICABLE` 而不是 `NOT_EVALUATED`，同一个拒绝不得再追加 33b；重复的是身份成员时也不得追加 27——从来没有形成身份集，没有东西可比。T39-02 与 T39-02b 断言这两个变体。

## C39-3：调用成立的证据标准，以及我代码里真实存在的一次回退

你把这层分开是对的：v3.9 只登记了判决程序**如何消费**这个状态，没登记**如何从记录推导**它。现在推导规则登记为：调用前三个字段任何组合都不足以建立调用；调用返回、或被核实为在调用内抛出的异常，才建立；P1 缺失不能反证没调用。三态，都 fail closed，两种陈述：`GATE_INVOCATION`（已建立"没发生"）与 `GATE_INVOCATION_VERIFICATION`（记录无法建立是否发生）。`unverifiable` 只允许说"无法从现有证据建立调用"，禁止说"从未调用"。

**这条在我代码里抓出一个真回退，我不掩盖。** T39-03c 第一次跑就 FAIL：`decide_from_evidence()` 把 `ev["gate_invocation"] == "established"` 传进判决程序，三态被压回布尔，于是 `unverifiable` 被报成 `not_invoked`。这正是 C39-3 点名的那种混淆，而它是在三态逻辑已经写对之后，被一个便利包装函数重新引入的。修法是把记录值原样透传。这也是连续两个版本出现同一类错：规则在一处加，没扫喂它的那些路径。

## C39-4：P2 适用性是（阶段 × handler 是否注册）

handler 还没注册的观测点在该阶段根本不存在，所以记录缺失是 `NOT_APPLICABLE`，不触发事实 19。适用性从登记下来的 handler 注册记录读，不从"记录缺失"倒推。已注册 + 正常退出 + 记录缺失 = `{19, 33b}`（并集，两条都报）；未注册 = `{33b}`。observer 的注册顺序按规范固定为"baseline 检查返回后立即注册"，这样事后不能挑顺序来解释缺失。

## C39-5：§11 与变更表文件名

§11 现在指向 v3.10 与 `CHANGES_v3_9_to_v3_10.md`。

## C39-6：工具清单不一致——实测的，不是断言的

你说你没有文件、不会虚构一个 mismatch 值。我不让你虚构，我去测了：

| 登记对象 | 登记值 | 从盘上重算 | 结果 |
|---|---|---|---|
| `tools.observer` | `abe1e4d9…` | `abe1e4d9…` | 匹配 |
| `tools.canonicaliser` | `55e08bfc…` | `55e08bfc…` | 匹配 |
| `tools.decide` | `e0285eb0…` | `8e3511ea…`（v3.9）/ `471bb558…`（v3.10） | **不一致** |
| `extractor` | `41035227…` | `41035227…` | 匹配 |
| `preregistration` | `a0778dc3…` | 指向 v3.8，已非候选版 | 被取代 |

不一致是真的，而且是我的：登记值取自 v3.8 的判决程序，之后判决程序被改了两次。按本版在事实 2a 登记的规则，拿这份清单去跑的 run 会正确地报 **F08**。

**清单现在不编辑。** 为了"让测量看起来一致"而改写冻结清单，正是"永不覆盖"规则要防的那件事，而且冻结未获批。对账是冻结期对最终批准版做一次的单一动作，§11 里写成要求表。在那之前 §11 对"当前是否有一致的身份集"不作任何断言——v3.9 那句"四个工具全部匹配"是假的，已删。

## 新发现一件你没点、但测试抓出来的：33b 从来没有点名过它说的是哪个检查

文本三处（§6.4.2、T38-04、T39-03）都要求点名，而没有任何机制承载这个名：所有被跳过的检查都塌成裸事实，报告因此说不出缺的是哪一项核验。现在名作为**报告元数据放在事实旁边，永远不是事实**（`named_check`、`incomplete_checks`），并且有一条用例断言使这个区分安全的不变性：把名字传进去，失败集、判决、primary 码三者都不变。

## 测试与回证

- `decide.py` 断言 111 → **135**，全过。
- canonicalise 33/33、observer 全过、extract 全过。
- 三个历史 canonical 哈希**重算**（不是抄）：`f75d1851…`、`7f573b2b…`、`36981c26…` 全部 MATCH，`canonicalise.py` 一个字节没动。
- 新增 `tools/audit_crossrefs.py`：34 处节号引用全部能落到实际标题、每个引用到的事实号都已登记、每个用例标签要么两侧都有要么在已登记的例外表里，当前 CLEAN。这是我上一轮承诺"动笔前先做全库扫描"的机器化版本。

## 我不夸大的部分

- T39-05 是冻结期一致性检查，不是 per-run 状态；它在判决器里只以 run 期形态出现（已核实不符 → 事实 2a → F08）。
- 点名的机制是报告元数据，不增加事实、不改变任何判决。
- T36-15–17、T37-10/11 仍按 v3.9 的口径明说不做成 per-run 合成状态，理由不变。

## 请求

按 C39-1 … C39-6 收口，不重新设计。若你认为某条仍可构造出跑前反例，请点名具体状态和编号，我按你给的编号改，不自行扩大边界。

变更表全文：

{changes}

---

预注册全文：

{prereg}"""


def build_prompt():
    prereg = open(os.path.join(HERE, "PREREG_WAVE15A_v3_10.md")).read()
    changes = open(os.path.join(HERE, "CHANGES_v3_9_to_v3_10.md")).read()
    prompt = PROMPT.replace("{changes}", changes).replace("{prereg}", prereg)
    assert prereg[:200] in prompt, "preregistration body not embedded"
    assert changes[:200] in prompt, "change table body not embedded"
    assert len(prompt) > 150000, f"prompt too short ({len(prompt)}), documents missing"
    return prompt


def load_key():
    d = yaml.safe_load(open(CFG))
    for p in d["custom_providers"]:
        if "999555999" in str(p.get("base_url", "")) and str(p.get("api_key", "")).startswith("sk-"):
            if "贵" in str(p.get("name", "")):
                return p["api_key"]
    raise SystemExit("no usable 999555999 key in config")


def main(argv):
    out = argv[1] if len(argv) > 1 else "astra_prereg_v310_review.md"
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