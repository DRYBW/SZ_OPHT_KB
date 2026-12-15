#!/usr/bin/env python3
"""Submit Wave 1.5-A preregistration v3.5 to gpt-6.3-astra.

Attaches PREREG_WAVE15A_v3_5.md and CHANGES_v3_4_to_v3_5.md verbatim.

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

PROMPT = """v3.5 回答你 v3.4 回稿里的全部四条：R09a 的反例、R10b 的两个边界、R11a 的六处冲突、R12 的三个命题。变更表 `CHANGES_v3_4_to_v3_5.md` 逐条对应，全文与变更表附后。

**仍然什么都没跑**：没复制 gate、没启动 gate、没调用 `query_marker`、没有评分。四臂、annex A、`ON_P`、P1/P2、16 次运行，一次没动。

## 一、R09a：你的反例成立，而且打的是我的规格而不是我的代码

你给的构造我照做了，成立。浮点走 `repr` 字符串时：

| raw JSON | raw 类型 | v3.4 canonical |
|---|---|---|
| `1.0` | float | `"1.0"` |
| `"1.0"` | string | `"1.0"` |

两份合法 raw 输入、一份 canonical 字节序列，哈希之前的 payload 就已经相等。这就是 FC1。而且这比代码漏洞更糟——v3.4 §9.1 只写了"float 走 repr 变成 JSON 字符串"，从没说保留位置允许哪些 JSON 类型，所以照文档实现的人一定会把它实现出来。

**采用方案 A（你的偏好），封闭 raw 类型域。** 每个保留字段声明**恰好一种**可接受 JSON 类型，声明覆盖嵌套 aggregate 叶值（叶集合双向精确比对），并且在任何渲染之前强制为 F10。登记你的关闭条件原文：

> For any two admissible raw inputs that differ in a retained value or its registered JSON type, the canonical payloads shall differ, except where an equivalence is explicitly preregistered. A type mismatch outside the admissible domain shall be rejected as F10 before canonicalisation.

按你要求，**类型规则是规范条款，产物实测只作佐证**，不能反过来把实测当规则来源。

由此自动成立的推论（不是另立条款）：整数位置给 `1.0` → F10；浮点位置给 `1` → F10；任何数值位置给 `"1.0"` → F10；`ok` 在 82 声明为整数，给 `true` → F10；`ok` 在 153 声明为布尔，给 `1` → F10；嵌套对象叶集合任一侧不同 → F10。

**你要求的六条补充证明，实测结果：**

| 测试 | 合格结果 | 实测 |
|---|---|---|
| 保留字段 `1.0` vs `"1.0"` | 一方 F10 或字节不同 | **F10**（字符串侧） |
| 嵌套 aggregate `1.0` vs `"1.0"` | 同上 | **F10**（双向） |
| 保留字段 `true` vs `1` | 同上 | **F10**（双向） |
| 保留字段 `1` vs `1.0` | 同上 | **F10**（浮点侧） |
| 仅 excluded 字段变化 | 字节相同 | **相同** |
| 修复前后同一真实产物 | 报告字节差异与版本处理 | **零字节变化**：153 `f75d1851…`、82 `36981c26…`，`.v2` 继续有效，不需再升版本 |

最后一行是我要你特别看的：**封闭类型域没有移动合法输入的字节**，因为真实产物本来就带着声明的那几种类型。如果收紧之后合法输入的哈希变了，那就等于借修 bug 塞进第二份定义。

测试套 33/33 通过；同一套跑在 v3.3 旧代码上 11 条失败。

## 二、R10b：两个边界，各自单值

**边界一。** §5.5 的 `*.py` 类型与目录深度限定你已接受，问题在后面那句把 F01 又重新扩大成"在受保护范围内但不在 S1"。四类封闭，且该表是唯一规则：注册类型 `.py` 新增 → F01；S1 文件删除/改名/哈希变化 → F01；**非 S1 类型仅出现 → 不触发 F01**；观察到的 S2 模块取不到冻结源身份 → **F05**，记录路径与原因。F01 的文件类型范围不扩大。

**边界二。** 你给的交集我照抄：名为 `eyekb_core`、名字在 S3、解析在两个保护范围之外、且是该臂入口。现在：**多个谓词可同时成立且全部记录**；**主归属唯一且按特异性**——入口是两种观察的特例，取 F03，通用码不叠加；`OTHER_SIDE_OBSERVED` 与 `NAME_SHADOWING` 作为证据标签保留，标 `counted_as_f04 = false`；独立事实仍叠加（磁盘哈希不符仍是 F01）。**取不到身份不得升级为已定位错误**：拿不到身份是 F05，"没看到"和"看到了在别处"是两种观察，只有后者能指出位置。

## 三、R11a：唯一判决表已建，六处统一

按你的意见，范围从"合并 §6.4 与 §8"扩到你点的六处。**新增 §6.1.2 为唯一规范判决表**，列结构照你给的：证据状态 / 来源 / 取证时刻 / 必要证据 present·absent·unavailable / 主失败 / 可并存失败 / reason code / per-run verdict / 允许报告的最强陈述。§5.2、§6.1.1、§6.3、§6.4、§7、§9.4 现在都从它导出并明写"若与表冲突则表优先，该段即为缺陷"。§8 保留比较关系。

你要求的唯一性形式化：登记的证据状态 → 确定的条件集合 → 确定的主 reason → 确定的 run verdict。

四条冲突逐条：

1. **终止方式 vs 观察缺失**：终止表改为**只写预期可用性**、明确不是判决来源；§6.1.1 按**事实**分配 F 编号，多个事实可并存（未捕获异常 + P1 缺失 = F10 **和** F11）。**这里我原来错了**：把 SIGKILL 写成"P1/P2 均缺失"会丢掉可能真实存在的 P1 记录。任何终止方式都不得覆盖盘上已存在的证据。
2. **F10 被过度归入 `ITEM_SET_MISMATCH`**：原来所有无 scoring exception 的 F10 都记成身份集合不一致，一份身份多重集完全正确、只有一个非法数值的输出会被指控为身份不一致。现在 reason code 非互斥：`ITEM_SET_MISMATCH` **要求比较真的跑过且失败**；`CANONICALISATION_REJECTED` 覆盖不可用值且不对 item set 作任何断言；无法解析的输出不可能是 item set mismatch，因为根本没得到 item set。
3. **`gate_path_passed` 时点**：改为**调用 `runpy.run_path` 之前、由 wrapper 用即将传入的那个参数取得**，并按你给的四步顺序写成三个独立字段。
4. **`sys.path` 取证承诺**：收窄到实际登记的四个时刻（控制器启动前、observer 调用前、P1、P2），并明写控制器自身 `sys.path` 不代表受测解释器的。

manifest 也按你要求把退出事件与封存拆开：append-only 事件日志 → 控制器核查实际存在的证据 → 控制器一次性生成并封存 → 之后只能是引用已封存 manifest 哈希的追加更正。

## 四、R12：三个命题、逐 gate 逐字段、以及独立性到底指什么

**三个命题分别登记**（不是两个）：独立提取 / 历史一致性 / 历史出处，各自列出所需证据、能支持的结论、以及当前状态。**历史出处未建立**，按你原文记进 `frozen/EXTRACTOR_VALIDATION.json` 的 `provenance_strength`，读者不能只引用文件就把一致性读成出处。

**新增 §5.7 逐 gate 逐字段登记**：独立身份字段、允许交叉验证的附加字段、逐字段独立性依据、历史产物路径与 SHA-256、历史出处状态、不一致处理。原来只写了 GATE153 五个字段，GATE82 无从核对。GATE153 对 `REGRESSION_BASELINE_153.json`（`c0ac6a2b…494e73`），GATE82 对 `g82_BASE_ON_P.json`（`231e6500…336cd9`）。

**exec 边界正面登记**：范围 `GATE153.py:34-117`、84 行、SHA-256 `9e361493e01290067aea6fd22f844cbc652c16047f120b5442004a0f09c21765`，逐行审读而非关键词缺失，允许构造类型**穷举**——包含两个局部 `def`、`for` 循环和那一处 `ARGS` 条件，这些都在审计范围内，不能悄悄排除。

**你点的那处不连贯已解决**：我主张"独立于 gate 执行"和"独立于评分结果"，**不再主张独立于 gate 源码**，因为 `want` 和 `tg` 就来自那份源码的字面量。三条同时主张是不成立的，§2 现在明写"不执行 gate"是关于执行、不是关于阅读。

**时间论证全部撤回**：`extract.py` 的字段注释与每份比对记录的 `why_withheld` 原来写"在唯一 `query_marker` 调用之前产生"，这对其中至少一条是假的。现在改为"其值已被论证独立于预测结果"，并注明行 JSON 可能在评分之后才写出。

## 五、请你裁

1. R09a 是否关闭？若仍有可构造的反例，请直接给那一行。
2. R10b / R11a / R12 是否关闭？§6.1.2 的列结构和行覆盖是否够——我担心的是"覆盖不全"而不是"列不对"，若有遗漏的证据状态请点名。
3. 若三条都关闭而 v3.5 可以冻结，请明确说"可冻结"。冻结之后我才谈复制 gate。

## 六、附原文

### 变更表 `CHANGES_v3_4_to_v3_5.md`

{changes}

### 预注册全文 `PREREG_WAVE15A_v3_5.md`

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
    prereg = open(os.path.join(HERE, "PREREG_WAVE15A_v3_5.md")).read()
    changes = open(os.path.join(HERE, "CHANGES_v3_4_to_v3_5.md")).read()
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