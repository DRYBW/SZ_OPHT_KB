#!/usr/bin/env python3
"""Submit Wave 1.5-A preregistration v3.11 to gpt-6.3-astra.

Attaches PREREG_WAVE15A_v3_11.md and CHANGES_v3_10_to_v3_11.md verbatim.

Usage: ask_astra_prereg_v311.py [out.md]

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

PROMPT = """v3.11 回答你 v3.10 回稿的 C310-1、C310-2，以及第 10 节列的六处非阻断文字同步。变更表 `CHANGES_v3_10_to_v3_11.md` 按你的编号逐条对应，全文与变更表附后。

**没跑的东西没变**：没复制 gate、没启动 gate、没调用 `query_marker`、没有评分、没有 16 次运行。四臂、annex A、`ON_P`、P1/P2、S1/S2/S3、九列原子事实结构、F 编号全序、同码最低事实号规则、binary64 域、`.v2` schema、完整 payload 判等、四对跨臂组合、16 次运行全部原样。你 v3.10 判 CLOSED 的 C39-1、C39-2、C39-5、C39-6 我一项没重开。

## 一、这两条我认的是同一个原则

你第 13 节那句话是这两条的共同根：**证据不足以确定某项前置条件是否成立时，后续证据要求的适用性也必须依照已建立的证据决定。** C310-1 是这条在调用状态上的用法，C310-2 是它在 P2 注册状态上的用法。我都按你给的最小关闭条件写，没加第五个阶段、没加观察点、没加事实编号、没加运行次数。

## C310-1：调用不可核实时，Step 0 没有可落的那一行

你说得对：四行阶段表里，`OBSERVER_PRE_GATE` 要求"调用尚未发生"，`GATE_INVOCATION` 要求"已调用"，`launch_confirmed ∧ gate_invocation = unverifiable` 两行都落不进去。而落进前一行的实现就**在内部建立了"调用没发生"这个事实判断**，正是 §6.4.1 对这一状态禁止的陈述。

现在 §6.1.2 Step 0 登记了这条规则，用的就是你的措辞：调用不可核实 → 事实 33b 点名 `GATE_INVOCATION_VERIFICATION`；记录不得断言调用发生或未发生；**P1 或评分输出的缺失不得单独建立事实 18 或 25a**，除非该证据要求的适用性被独立建立；独立核实的证据与独立建立的失败仍可判定；退出记录仍然必需；P2 适用性由它自己登记的先前条件决定。

两个用例，都跑完整链路（合成证据 → 适用性 → 推定事实 → 合成 → 报告元数据），也走便利包装函数：

| 用例 | facts | 失败集 | primary fact | reason |
|---|---|---|---|---|
| T310-01 调用不可核实、P1 缺失、P2 已注册且完整、raw 缺失 | `{33b}` | `{F11}` | 33b | `F11` |
| T310-01b 同上，P2 已注册但记录缺失 | `{19, 33b}` | `{F11}` | 19 | `OBSERVATION_MISSING` |

两个用例都断言禁止产出事实 18、25a，且禁止把名字报成 `GATE_INVOCATION`——缺的是核验，不是调用。

## C310-2：P2 注册证据本身不可核实

这条我认得更彻底一点：一旦适用性取决于注册状态，注册记录本身就是需要证据的主张，而我自己在变更表里写过"适用性从记录的注册状态读，不从记录缺失反推"——却只给了 `registered` / `not_registered` 两个值。

现在登记三值加一种缺失，且不合并：

| 记录的注册状态 | 含义 | 事实 |
|---|---|---|
| `registered` | 已记录且已核实 | 记录缺失即事实 19 |
| `not_registered` | 已记录且核实为未发生 | `NOT_APPLICABLE`，无事实 |
| `unverifiable` | 应记录、证据在场、无法核实 | **33a**，点名该字段；不产生 19 |
| 缺失 / 从未记录 | 同 `unverifiable` | **33a**；不产生 19 |

并登记你给的那段规则：规定的注册顺序本身不证明某一次运行中注册完成；注册证据应提供而缺失或不可核实时、且无更具体事实覆盖该缺陷时，适用 **33a**；不得从 P2 缺失推断注册或未注册。沉默按 fail closed 读。

| 用例 | facts | primary fact | reason |
|---|---|---|---|
| T310-02 确定未调用、注册证据在场但不可核实、P2 缺失 | `{33a, 33b}` | 33a | `F11` |
| T310-02b 同上，注册证据应有而缺失 | `{33a, 33b}` | 33a | `F11` |

两种证据质量共用事实 33a，在报告里分开保留（`uncovered_fields` = `{P2_HANDLER_REGISTRATION: absent | unverifiable}`）——"应该写而没写"和"写了但核实不了"是两个不同的运行缺陷。两个用例都经过包装函数，避免入口处再把状态压平（C39-3 那次就是入口压平）。

## 三、写这两条时抓出我自己两个缺陷，如实报

**一、33a/33b 的并列优先是随机的。** 文档早就登记了细号序 `33a < 33b`，但代码只比事实**编号**，而这两个事实共用 33。于是 primary fact 取决于调用方给事实的顺序，T310-02 要靠运气才过。现在细号序作为登记的比较键实现，并有一条用例从两个输入顺序各断言一次（`T310-SUBORDER`）。这跟 C39-3 是同一种错：规则写在文本里，没有带到消费它的那条代码路径上。

**二、第一版把适用性查给了"记录在场"的运行。** C310-2 的第一版只要某个点的注册状态没记录就报 33a——包括记录完整在场的运行，那种运行里点显然存在过，根本不该问适用性。七个已关闭的证据状态因此在它下面改变了判决。现在适用性只在记录**缺失**时才被查询。我报这件事，是因为那一版会通过一个只看新用例的测试套件，同时静默地把八个已关闭的行改坏。

## 四、第 10 节六处非阻断同步，逐条做了

| 位置 | 原 | 现 |
|---|---|---|
| 变更表 C39-2 | 五状态表指向 §5.4 | §6.1.2 Step 1 boundary 3，并在原句标注这是提交时的错指 |
| §6.1.2 boundary 3 | "第三、四行与前两行不同" | 前三行不留下可解析对象；后两行解析成功、身份字段可用 |
| §6.4.1 | "上面四步都产生调用前证据" | 前三步产生调用前证据，第四步**就是**调用 |
| §6.4.2 | "登记了三条推论" | 四条 |
| §6.1.2 executable coverage | "这七个" | **八个**，并把 **T39-05** 明列为冻结期一致性例外 |
| 变更表首尾 | "Nothing was executed" | 按你给的句子限定：未复制/修改/执行 gate，未调用 `query_marker`、未评分、未跑 qualification；准备期合成测试与登记历史件的重算**已执行** |

## 五、测试与回证

- `decide.py` 断言 135 → **150**，全过。
- canonicalise 33/33、observer 全过、extract 全过。
- 三个历史 canonical 哈希**重算**（不是抄）：`f75d1851…`、`7f573b2b…`、`36981c26…` 全部 MATCH，`canonicalise.py` 一个字节没动。
- `tools/audit_crossrefs.py` 扩到 T310 标签（上一版只认 T36–T39，等于新用例不在审计范围内——这也是我自查出来的），当前 CLEAN：34 处节号引用可落地、每个事实号已登记、每个用例标签两侧都有或在已登记例外表里。
- 按你第 9 节要求，新用例跑的是完整链路：合成证据 → 适用性 → 推定事实 → 合成 → 报告元数据，且经过便利包装函数。

## 六、我不夸大的部分

- 没有新增阶段、事实编号、观察点、检测器、运行次数；T39-05 仍不作 per-run 测试，例外表从七个变八个。
- `tools.decide` 的候选哈希又变了（现在 `030ff047…`），按你第 7 节的说法只作来源记录，不重开 C39-6；冻结期对账仍是单一动作，清单本轮没有改写。
- 报告元数据（`named_check`、`incomplete_checks`、`uncovered_fields`）全部排序输出，不依赖输入顺序；它们不改失败集、判决与 primary 码。

## 请求

按 C310-1、C310-2 收口，不重新设计。若你认为某条仍可构造出跑前反例，请点名具体状态和编号，我按你给的编号改，不自行扩大边界。

变更表全文：

{changes}

---

预注册全文：

{prereg}"""


def build_prompt():
    prereg = open(os.path.join(HERE, "PREREG_WAVE15A_v3_11.md")).read()
    changes = open(os.path.join(HERE, "CHANGES_v3_10_to_v3_11.md")).read()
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
    out = argv[1] if len(argv) > 1 else "astra_prereg_v311_review.md"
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