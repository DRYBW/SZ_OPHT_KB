#!/usr/bin/env python3
"""Submit Wave 1.5-A preregistration v3.9 to gpt-6.3-astra.

Attaches PREREG_WAVE15A_v3_9.md and CHANGES_v3_8_to_v3_9.md verbatim.

Usage: ask_astra_prereg_v39.py [out.md]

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

PROMPT = """v3.9 回答你 v3.8 回稿的 C38-1 … C38-4 四条。变更表 `CHANGES_v3_8_to_v3_9.md` 按你的编号逐条对应，全文与变更表附后。

**仍然什么都没跑**：没复制 gate、没启动 gate、没调用 `query_marker`、没有评分、没有 16 次运行。四臂、annex A、`ON_P`、P1/P2、S1/S2/S3、九列原子事实结构、F 编号全序、同码最低事实号规则、binary64 域、`.v2` schema、完整 payload 判等、四对跨臂组合、16 次运行、`NON_REPRODUCIBLE` 不许补跑 —— 全部原样。你 v3.8 回稿里判 CLOSED 的九项我一项没重开。

## 本轮我最认的三件事

**一、§6.1.2 的 `FAIL` 映射是我凭印象写的，四条里三条错。** 我写 `I1 → 33b`、`I2 → 12/13`、`I3 → 27`，还漏了 I4。你的核对是准的：12/13 是模块身份替换和同侧集合变化，与排序键碰撞毫无关系；27 是"比较执行了且失败"，表达不了身份元素类型不合法；而一个已经完成并判定的 I1 不可能因为它完成而满足"检查没完成"。现在这段不是句子，是从 `§5.4.1` 推出来的表：三个冻结期检查各自"停止冻结、不产生 per-run 事实"，raw 身份元素可接受性 → 事实 26，I4 → 事实 27。

**二、我引了一个不存在的 §6.4.2。** 事实 33b 的 source 列写着 `§6.4.2 completion records`，而 §6.4.1 之后直接进 §7。这跟"写了就算数"是同一个毛病。现在 §6.4.2 写出来了，并且顺手把你指出的量词不一致也合上了：33b 的谓词覆盖"每一项适用的 Stage I 核验"，而 §5.4.1 只登记四个检查、其中一个才 per-run。现在两者是同一个量词，§6.1.2 指向 §6.4.2。

**三、真正的新冻结阻断我认，而且它比表面更严重。** baseline 完整、无拒绝理由、所有适用检查都做完、进程正常退出、gate 从未调用 —— 每个谓词都判"无失败"，失败集空，原来的规则里没有任何一条要求 gate 被调用过。这等于一个从未调用被测对象的 run 可以拿 `VALID_RUN`。现在 `VALID_RUN` 是合取：`launch_confirmed ∧ gate_invocation_established ∧ all_applicable_checks_completed ∧ all_required_evidence_verified ∧ F(E)=∅`，无理由没走到 gate 是 33b 点名 `GATE_INVOCATION`。拒绝仍按自己的理由走，事实 17 仍是 `{F05}` 单一，不额外加 F11。

## C38-1：空交集删净，incoherence 改成按观测

§7 那三格删了（两行 `outside both` 加 `F05 when fact 15 holds`、一行 non-entry 加 `F04 when fact 11 holds`）。你说得对，它们跟我自己登记的 incoherent 表打架。事实 15 现在点名 7、9、10，并明确与 8、11 在同一次观测上互斥——事实 9 那个状态正是 T37-02 自己演示的，我上一版漏了。

**这条我在代码里也真的犯了，不只是文字。** `decide.py` 原来把 `INSIDE_S2_NO_FROZEN_IDENTITY` / `NONENTRY_OUTSIDE_BOTH_SCOPES_S3` 放在同一个扁平列表里，所以两个不同模块分别建立 15 和 11 的 run 会被当成 incoherent 拒掉。现在拆成 `INCOHERENT`（一次 run 只存在一个对象的那些）和 `INCOHERENT_PER_OBSERVATION`（按观测键控）。默认仍是拒绝：只有当两个事实都带显式且不同的观测标识时才判为不同观测。T38-01 现在是 `{F04, F05}`、primary F04、`NAME_SHADOWING`，被判决而不是被拒。

## C38-2：完成状态、§6.4.2、部分前置、工具身份

`NOT_EVALUATED` 按你给的三种情况写（未启动 / 已启动但没产生可核实判定 / 完成状态不可核实），没加第五种。

部分前置证据那个中间状态，我按 I4 自己的三个必要条件定，而不是按 raw 可接受性整体定：raw 可可靠解析、身份字段可完整无歧义取得、冻结 expected multiset 可核实。非身份字段非法不自动取消 I4 的适用性。五种结果做成表（不解析→25b；身份元素非法→26；非身份字段非法且 I4 一致→26；且 I4 不一致→26+27；且 I4 未完成→26+33b）。fail-fast 我明说不留给实现。

工具身份按你建议归 F08：事实 2a 明确列入 §11 登记的执行工具身份（observer / canonicaliser / decision procedure），已核实不符就是 F08，即使改后的工具产出完全相同的 canonical 字节。核实不了是 33a，比较没做是 33b，freeze builder 变了什么都不触发。§7 的 F08 detector 补了 2b 和工具身份，比较基准固定为该臂冻结路径，不是两个 manifest 字段互比。

事实 2b 的 moment 从 `pre-launch` 改成 `OBSERVER_PRE_GATE — immediately before run_path`。

## C38-3：生命周期

§5.2 规则 1 和 §9.4 的 `TERMINATION_UNKNOWN` 都改成"**已确认的启动**要求可核实的退出记录；仅登记启动尝试不建立这个要求"。规则 2 的观测记录缺失只对 Step 0 下适用的观测点评估。§5.2 的 append-only 日志现在必须能区分"尝试已登记 / 子进程确认创建 / 子进程确认未创建"以及"启动结果是否可核实"——一条只有时间戳的 start 行撑不起 21a/21b/33b 的区分。

`GATE_INVOCATION` / `POST_GATE` 两行的 baseline 从 `present` 改成"必需，记录实际可用性与核实状态"，跟 `OBSERVER_PRE_GATE` 同样处理。T38-08 那个"gate 已调用但 baseline 记录缺失"不再掉出所有阶段行。

## C38-4：文字与回归

§5.6 的旧段尾删了（"F10 fires and ..." 路由到 `SCORING_EXCEPTION` 那句），事实 28 和独立理由并集保留，并明写"没有任何 reason code 从裸 F10 流出"。`{facts 18,21}` 改 `{18,21a}`。补了细号事实的自然序（2a<2b<3、21a<21b<22、25a<25b<26、33a<33b）。§7 的 F11 补齐 21a/21b/33a/33b 与 §6.4.2。

**§9.4 的 I1/I2 与 §5.4.1 的 I1/I2 撞名这件事我也一并处理了**——你只提了一句"建议至少写成 §5.4.1 I2"，我把全文所有引用都限定了，并在 §9.4 用一句话说明两组各指什么。

另外两处是我自己审出来的：§5.1 的 "Rows two and three" 改成按条件引用（你说得对，现在是第五、六个数据行）；§9.1 那张表里 identity 列含未转义的 `|`，markdown 会渲染成多列，已转义。

## 测试：两层分开，这是你要求的

你上一条说得很准：如果输入本来就是 `facts = {33b}`，再断言 `primary_fact == CHECK_NOT_COMPLETED`，只能证明合成器选了递给它的东西。所以现在有独立的一层 `infer_facts(evidence) → facts`，测试分两块打：

- **evidence → facts**：输入是证据状态（raw 可用性与解析结果、身份可提取性、冻结 inventory 可用性、I4 完成状态、启动与退出记录、baseline 是否在场、gate 调用是否建立），断言产出的**事实集**。v3.7 那个缺口就是在这里证明堵住的：所有字段在场、身份可提取、I4 `NOT_EVALUATED`，产出必须含 33b，而 33b 从没被递进去。
- **facts → failure set → primary → verdict**：输入是事实集，断言合成规则、全序、同码理由序和 `VALID_RUN` 合取。

`decide.py` 90 → **111** 条，全过。canonicalise 33/33、observer 全过、extract 全过。

还有一条我做成性质的：`VALID_RUN ⇒ gate_invocation_established`，两层各穷举一遍（事实层 8 事实的每个一致子集 × 三种 gate 状态；证据层 3×4 组合）。

三个历史 canonical 哈希我**重算**了，不是抄的：`canonicalise.py` 跑三份登记 raw，`f75d1851…`、`7f573b2b…`、`36981c26…` 全部 MATCH，因为 `canonicalise.py` 一个字节没动。

## 覆盖边界（不夸大）

T38-01、01b、02、03、04、04b、05、05b、06a、06b、07、08、09、10 全部登记并断言。`T37-06` 被 `T38-06a/06b` 取代，原来标 `T37-06` 的两条事实层断言已改标。

以下三项我明说不是 per-run 合成状态，写成 per-run 测试会夸大它们证明的东西：`T36-15`–`T36-17` 是 **Stage II** 陈述（由 §9.3 的比较规则判），`T37-10`/`T37-11` 是 §8 关于四对比较穷尽性的**数学论证**。文档里也这样写了。

## 请求

按 C38-1 … C38-4 收口，不重新设计。若你认为某条仍可构造出跑前反例，请点名具体状态，我按你给的编号改，不自行扩大边界。

变更表全文：

{changes}

---

预注册全文：

{prereg}"""


def build_prompt():
    prereg = open(os.path.join(HERE, "PREREG_WAVE15A_v3_9.md")).read()
    changes = open(os.path.join(HERE, "CHANGES_v3_8_to_v3_9.md")).read()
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
    out = argv[1] if len(argv) > 1 else "astra_prereg_v39_review.md"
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