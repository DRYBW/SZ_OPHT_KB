"""Submit Wave 1.5-A preregistration v3.12 to gpt-6.3-astra.

Attaches PREREG_WAVE15A_v3_12.md and CHANGES_v3_11_to_v3_12.md verbatim.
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

PROMPT = """v3.12 只回答你 v3.11 回稿里剩下的唯一阻断项 C311-1，以及你在第 10 节列的那一处非阻断文字。变更表 `CHANGES_v3_11_to_v3_12.md` 按你的编号逐条对应，全文与变更表附后。

**没跑的东西没变**：没复制 gate、没启动 gate、没调用 `query_marker`、没有评分、没有 16 次运行。四臂、annex A、`ON_P`、P1/P2、S1/S2/S3、九列原子事实结构、F 编号全序、同码最低事实号规则、binary64 域、`.v2` schema、完整 payload 判等、四对跨臂组合、16 次运行全部原样。你判 CLOSED 的 C310-1、C310-2 与更早的 C38-1、C39-1、C39-2、C39-5、C39-6 我一项没重开。

## 一、C311-1：你说的两条表对同一状态给出两个答案

我认。§6.1.2 Step 0 上面那张阶段表写着 `GATE_INVOCATION` 与 `POST_GATE` 都 applicable，紧接下面的注册证据表却没写自己的适用域，于是 `not_registered`／不可核实可以把同一个"记录缺失"变成 `NOT_APPLICABLE` 或 33a。你的 T311-01 是精确的例子：调用已建立、P2 缺失、注册证据不可核实，一种读法 `{19}` + `OBSERVATION_MISSING`，另一种 `{33a}` + `F11`。判决和 F 编号都不变，primary reason 变了——我同意这已达到阻断标准。T311-01b 更硬：注册证据核实为 `not_registered`、而调用已核实发生，按第二种读法**一个事实都不产生**，离 `VALID_RUN` 只差别处没有独立失败。

## 二、我按你第 5.1 节的措辞原样登记了作用域

§6.1.2 Step 0 现在有这段规范文字（英文原文照录你的文本）：

> **Where gate invocation has been established, the P2 observation record is required under the `GATE_INVOCATION` and `POST_GATE` stage rules. Its absence establishes fact 19 independently of the availability or verification state of the handler-registration evidence.**
>
> **Where gate invocation has not been established, including both verified non-invocation and unverifiable invocation following a confirmed launch, P2 applicability is determined from the registered handler-registration evidence when the P2 record is absent.**
>
> **A verified non-registration does not waive an observation requirement already established independently by the applicable stage. A registration-evidence defect contributes fact 33a only where that registration field is independently required and no more specific fact covers the defect.**
>
> **Where P2 applicability is independently established by verified gate invocation, registration evidence is not additionally required solely to establish that applicability.**
>
> **These registration-evidence rules concern P2 only. They do not establish or remove the applicability of P1.**

第四段就是你第 5.3 节推荐的那条最小规则。

## 三、33a 是否与 19 共存：我选你推荐的第一种

你给了 `{19}` 与 `{19, 33a}` 两个都能成立的设计，推荐第一种。我登记 `{19}`，理由是它可以从第四段推出来：P2 适用性已被调用独立建立时，注册证据不再为"建立适用性"而被要求，因此同一观察点上不存在独立的注册字段义务可以报成 33a。选它同时把失败集留在 `{F11}`、primary reason 留在 `OBSERVATION_MISSING`，与阶段行本身已经蕴含的一致。这一段在正文里写成三条推论（共存问题已裁定、核实过的 `not_registered` 不能清空失败集、P1 不在这张表的范围内），不留给实现者自行选择。

## 四、注册证据表删掉了对事实 18 的交叉控制

你第 10 节要求的那一项。原表写 `an absent record is facts 18/19`，但 P1 是调用前观察点，没有 P2 handler registration 这个前置条件，所以 `registered` 行现在只写事实 19，另外两处 `no 18/19` 改成 `no fact 19 from P2 absence alone`。

删掉交叉控制会留下一个必须补上的缺口：P1 的缺失由什么决定。我把它放在 C310-1 与阶段规则已经给定的位置——调用已核实时，P1 缺失是事实 18，与注册字段无关；调用不可核实且启动已确认时，事实 18 本来就被 C310-1 扣住。前一半用 T311-01d 断言（注册字段四种取值逐一跑），这样"删掉 18"不会静默改掉任何旧行。

## 五、实现改动只有一处短路

`infer_facts` 原来对每个缺失记录都去查 `handlers[point]`，所以"调用已核实 + P2 缺失"可能给出 `{33a}`，`not_registered` 时甚至什么都不给。现在先判阶段已建立的义务并短路注册查询：

```python
if gate_state == "established":
    f.add(absent_name)          # facts 18 / 19 by the applicable stage
    continue
```

注册证据只在阶段没有建立要求时才被查（核实未调用；或对 P1 而言调用不可核实）。**没有改到的地方我专门测了**：T310-02／T310-02b 仍是 `{33a, 33b}`（`not_invoked`），T39-04／T39-04b 仍是 `{19, 33b}` 与 `{33b}`。T311-SCOPE 就是为这条边界写的断言——作用域规则若伸得太远，会静默改掉两行已关闭的用例。

## 六、登记的五条合成状态

| 编号 | 状态 | 事实 | 失败集 | primary 事实 | reason |
|---|---|---|---|---|---|
| T311-01 | 调用已核实、P2 缺失、注册证据不可核实 | `{19}` | `{F11}` | 19 | `OBSERVATION_MISSING` |
| T311-01b | 同上，注册核实为 `not_registered` | `{19}` | `{F11}` | 19 | `OBSERVATION_MISSING` |
| T311-01c | 同上，注册证据从未记录 | `{19}` | `{F11}` | 19 | `OBSERVATION_MISSING` |
| T311-01d | 调用已核实、P1 缺失、注册取四种值 | `{18}` | `{F11}` | 18 | `OBSERVATION_MISSING` |
| T311-SCOPE | 核实未调用、P2 缺失、注册不可核实 | `{33a, 33b}` | `{F11}` | 33a | `F11` |

前三条是你的最小回证；后两条是边界一致性断言，不是新观察点。五条都是准备期合成证据，**资格运行次数仍是 16**。

## 七、两个我自己抓出来的问题

1. **交叉引用审计的作用域本身漏了 T311。** 它的标签正则只认 `T36`–`T39` 与 `T310`，T311 的用例根本不在审计范围内——这正是你在第 4.4 节说的那类覆盖问题，只不过这次发生在审计工具自己身上。已把正则改成通用的 `T3\\d+-\\d+`，本轮 CLEAN（table 61 / suite 62 / 160 断言）。我把它写进变更表，因为"审计 CLEAN"这句话的证明力取决于它到底覆盖了什么。
2. **合并段落时把一句规范文字吃掉了。** 同义词替换的匹配边界落在段中，导致"Silence is therefore read in the fail-closed direction…"那一句的前半被并进了上一段。已按 v3.11 原文恢复，并在提交前逐段对照过 §6.1.2 Step 0 的完整段落序列。

## 八、验证状态

| 项目 | 结果 |
|---|---|
| `test_decide_synthetic.py` | **160/160**（v3.11 是 150） |
| `test_canonicalise_synthetic.py` | 33/33 |
| `test_observer_synthetic.py` | 全过 |
| `tools/test_extract_synthetic.py` | 全过 |
| `tools/audit_crossrefs.py` | CLEAN（标签范围已含 T310/T311） |
| 三件历史 canonical 重算 | `f75d1851…`、`7f573b2b…`、`36981c26…` 全 MATCH |
| `canonicalise.py` | 未改动（git diff 为空） |
| `dist/observer/decide.py` | `0ee5ef4e…`（v3.11 是 `030ff047…`） |

## 九、我不夸大的部分

- 不声称实现此前给出过错误的最终判决。T311-01 此前给出的是与阶段行不一致的 primary reason；T311-01b 此前给出的是本不该为空的事实集。
- 不把当前 `tools.decide` 哈希登记成冻结身份。登记值仍是 `e0285eb0…`，磁盘是 `0ee5ef4e…`，这个不匹配仍是 C39-6 的冻结期对账，本轮没有修复它，也没有改写 `FROZEN_INPUTS.json`。
- 没有新增事实编号、阶段、观察点、gate 副本、gate 执行、`query_marker` 调用、评分或资格运行。

## 请求

按 C311-1 收口，不重新设计。若你仍能构造出跑前反例，请点名具体状态与编号，我按你给的编号改，不自行扩大边界。

变更表全文：

{changes}

---

预注册全文：

{prereg}"""


def build_prompt():
    prereg = open(os.path.join(HERE, "PREREG_WAVE15A_v3_12.md")).read()
    changes = open(os.path.join(HERE, "CHANGES_v3_11_to_v3_12.md")).read()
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
    out = argv[1] if len(argv) > 1 else "astra_prereg_v312_review.md"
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