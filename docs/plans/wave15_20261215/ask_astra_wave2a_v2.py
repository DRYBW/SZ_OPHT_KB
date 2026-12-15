"""Submit Wave 2-A v4 (FREEZE-02/03/05/06) to gpt-6.3-astra for freezing review.

Attaches: the v4 pre-registration, the v3→v4 change record, the executed applicability-check record,
and the per-arm manifest summary.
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

ATTACH = [
    "PREREG_WAVE2A_ALIAS_v4.md",
    "CHANGES_v3_to_v4.md",
    "prep_wave2a/APPARATUS_CHECKS_WAVE2A.json",
    "FROZEN_INPUTS_WAVE2A_SUMMARY.json",
]

PROMPT = """按你上一轮放的执行范围做完预执行准备了，四份材料附后。**8 次评分运行没有起、没算任何分数、没读评分输入、没动生产树。** 编号接续 A01–A17，请从 A18 起。

## 一、先把六项冻结前阻塞的现状摆出来

| 项 | 状态 |
|---|---|
| FREEZE-01 机制分解 88/40/2 | 已完成（上轮 A12 之后） |
| FREEZE-02 干预身份 | **已完成**：两棵树从同一份快照打补丁长出来，`R0`=`d8a2f22d…`（与快照逐位相同）、`R1`=`195c95a3…`；代码补丁 `97816d30…`、数据补丁 `b30f6aab…`；改前/改后 core `f6e19925…`→`41f404da…`、crosswalk `8e0702c9…`→`d0f2aeaf…`。两个补丁用 `patch(1)` 打到干净临时树上逐字节复现 `R1`，所以 `R1` 的身份不靠产出它的那段字符串手术。 |
| FREEZE-03 历史行集 | **已完成**：13 个集合全部落成"组合键清单 + 摘要"，`D` 130/29、`E` 12/12、`D∩E` 10/7、`E\\D` 2/5、`H00` 11/23、`H01` 12/12、`H10` 0/0、`H11` 130/47、`D_code_only` 88/0、`D_data_only` 40/29、`D_code_and_data` 2/0。没被两棵树验证过的数我不写。 |
| FREEZE-04 静态预测 | 已完成 |
| FREEZE-05 装置适用性 | **部分闭合**（见第二节） |
| FREEZE-06 新批 manifest | **已完成**：两臂各一份，`R0`=`69886fdd…`、`R1`=`e3ce054d…`，父件 `cb5e180b…` 未改（父件哈希写进子件，所以"没改"是可查的） |

## 二、C1–C5，逐条用跑出来的证据说话

- **C1 闭合。** 用无评分桩门真起了两次 observer：`arm` 原样写进记录（`R0`／`R1`），两次都 `VALID_RUN`、零 class。装置里根本没有臂名校验，所以这条本来不会失败——但现在是跑过的，不是看过的。
- **C2 闭合并带条件。** 用每臂自己的 manifest（把该臂的树注册成 `repository` 作用域）：`target_side=repository`、无 `NAME_SHADOWING`、`VALID_RUN`。**反例对照**用父 manifest 起同一个臂：`target_side=other`、`F04 NAME_SHADOWING`、`INVALID_RUN`。所以"拷贝的 core 能不能被接住"的答案是：只有当那份拷贝本身是被注册的作用域时才行；这个检查是活的，不是空过的。
- **C3 前提不成立。** `COPY_DIFFERS_FROM_ARM_IDENTITY` 在启动路径上**没有任何地方发出**。它的对象自始至终是 annex A 下的门拷贝，不是 core。做法是把父 manifest 里某个门拷贝的登记哈希改掉再跑校验：行状态 `MISMATCH`，`blocking_facts` 为空——即门拷贝被换了也不会成为阻断事实。对照组：把预注册哈希改掉，`blocking_facts=["GOVERNING_DOC_CHANGED"]`，证明这个探针不是空转。所以"两臂故意在 core 字节上不同时 F02 会怎样"的答案是：什么都不会发生，因为它从不被触发；core 的差异由 S1（F01 族）和 `target_side`（F04 族）管。
- **C4 闭合。** 两臂矩阵喂给冻结的 §9.4 分类器：`state=INCOMPLETE`、`class=None`、缺 A0/A1/A2/B 八格。`ARMS` 就是 `A0/A1/A2/B`；`controller.py --arm R0` 退 2、报 `invalid choice`。所以两臂矩阵不可能发出 §9.4 class。
- **C5 没闭合，也到不了。** 封印在控制器的单次运行路径里，这两臂进不去（C4 与 C2 已证）。我按"登记为 OPEN、不模拟"处理。

## 三、同一片区域撞出两个装置缺陷，我都登记了，都没修

**APPARATUS-1：注册的控制器根本起不了这两个臂。** `--arm` 是 `A0/A1/A2/B` 的 argparse 固定选项；manifest 路径是模块级常量。所以那 8 次评分不是"暂未放行"，是**按现有注册装置无法启动**。三条路我都写了，一条也没自己选：①新出一份控制器（新字节、新哈希，加 `R0`/`R1` 并把 manifest 改成参数，绝不覆盖 `controller.py`）；②另写一个 Wave 2-A 专用驱动，只调冻结的 observer，封印与事件链自己承担；③把本批收窄成"8 次 observer 运行 + 单独注册的封印步骤"，控制器不进环路。三条都要动某处已注册的字节，所以这是裁定项、不是补丁项。就地改 `controller.py` 正是你 §9A 禁止的那一类"为了拿到通过"。

**APPARATUS-2：两个已注册的事实不可达。** 门拷贝被换（F02）与门原件被换（F01 那条触发）都只落成校验行，不落成阻断事实。WAVE15 里从未咬到，是因为 38 个登记对象全部 `MATCH`；但那两条触发是"写着可达、实际不可达"。我没有修它，因为修它就是改冻结工具。同时请注意它**不**削弱 WAVE15 的任何结论——那些结论靠的是逐格 canonical 相等，不是靠这两个触发。

## 四、请裁四件事

1. **C2 的条件算不算合规**——把每臂自己的树注册成 `repository` 这个作用域角色，是否污染了单因子比较？我在 §15 里把这个角色的本批含义写明（指本臂的树，不指生产仓侧），但这是语义重定义，得你判。
2. **APPARATUS-1 三条路哪条在 §9A 内**。我自己的倾向是①（新出一份控制器、不覆盖现件），因为它保留封印与事件链语义、只增新字节；但我不自己定。
3. **APPARATUS-2 就这么登记不修、能否冻结**——理由是两个事实都不管这个实验（core 差异由 S1 与 target_side 管）。
4. **FREEZE-05 记 PARTIAL（C5 开着）能否冻结**，还是 C5 是硬前置。

## 五、顺带纠正我上一轮的两个数（这次是我自己撤的）

`P_15C` 我在 v2 里写 5 / 29，盘上没有任何计算支持这两个数。按 §6.4 的定义（`pred` 变、`ok` 没变）实算是 **4 / 4**，两个数全撤，换成落盘清单+摘要。29 恰好等于 GATE82 的 `D`，大概抄错了集合——这是来源说明，不是解释。v3 起改正，`CHANGES_v2_to_v3.md` 有完整记录。

## 六、这轮没做的

没起 gate、没评分、没读评分输入、没碰生产仓侧。`FROZEN_INPUTS.json`、`PREREG_WAVE15A_v3_13.md`、`v3.13`、门、observer、WAVE15C 产物逐字节未变。两棵目标树只在隔离准备目录里，且不进仓索引。"""


def load_key():
    d = yaml.safe_load(open(CFG))
    for p in d["custom_providers"]:
        if "999555999" in str(p.get("base_url", "")) and str(p.get("api_key", "")).startswith("sk-"):
            if "贵" in str(p.get("name", "")):
                return p["api_key"]
    raise SystemExit("no usable 999555999 key in config")


def build_prompt():
    parts = [PROMPT]
    for name in ATTACH:
        path = os.path.join(HERE, name)
        text = open(path, encoding="utf-8").read()
        parts.append(f"\n\n===== ATTACHED: {name} ({len(text)} chars) =====\n\n{text}")
    parts.append("\n\n===== END OF ATTACHMENTS =====\n")
    return "".join(parts)


def main(argv):
    out = argv[1] if len(argv) > 1 else "astra_wave2a_v2_review.md"
    try:
        key = load_key()
    except SystemExit as e:
        print(f"LOCAL_CONFIG_ERROR: {e}", file=sys.stderr)
        return 2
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
    with open(os.path.join(HERE, out), "w", encoding="utf-8") as fh:
        fh.write(text)
    print(f"wrote {out} ({len(text)} chars)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))