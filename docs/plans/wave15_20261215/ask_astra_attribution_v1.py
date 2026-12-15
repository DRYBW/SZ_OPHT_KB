"""Submit ATTRIBUTION_NOTE_WAVE15C_v0 to gpt-6.3-astra: Wave 1.5-C attribution finding + Wave 2 scoping.

Attaches, verbatim: the attribution note, the executed baseline report, the baseline delta v1.1 (the
registered instrument this batch ran under), and the baseline acceptance record.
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
    "ATTRIBUTION_NOTE_WAVE15C_v0.md",
    "BASELINE_REPORT_WAVE15C.md",
    "BASELINE_DELTA_v1_1.md",
    "out/WAVE15C/BASELINE_ACCEPTANCE.json",
]

PROMPT = """正式仓侧基线已经按你批的 8 次矩阵跑完了，你要的四项（8 次、不传 `--twin`、增量登记、带日期主张）全部照办，文件是 `BASELINE_REPORT_WAVE15C.md`。

这一轮不是要新批准，而是**基线拿到之后我顺手做了一次归因核对，结果推翻了我上一轮给你的 A/B/C 三选项里我自己推荐的那个**，需要你重定 Wave 2 的口径。

## 一、基线本身（事实）

- 仓侧：GATE153 130/153 = 0.849673，GATE82 47/82 = 0.573171；线上同期对照 142/153、59/82；每格两次重复 canonical 哈希相同。
- 8 次进程全部有效，执行区间 21:00:14.238 → 21:00:37.817 +08:00，受保护输入 37/37 未变。
- 四个 canonical 哈希与一小时前资格运行逐字节相同；报告里已按你的要求写明这只是结果、不是验收条件。
- 报告按你的要求只记"本批观察到差异"，不归因。

## 二、我为什么要自己做这次归因

Wave 2 要往下走，就必须知道那 12+12 到底是什么。我上一轮给你的菜单是 A（只做接口面）/B（接口+把差异定位到具体函数）/C（直接修 core），推荐 B。做完归因核对，**B 按我原来的写法是不成立的**，原因在下面第三节。

## 三、归因核对的结论（附 `ATTRIBUTION_NOTE_WAVE15C_v0.md`）

三次静态复核，没有起任何新运行、没有算任何新分数：

1. **两棵树在代码、数据、以及"数据根由代码位置决定"这三层上同时不同。** `eyekb_core.py` 928 行不同、`eyekb_states.py` 170、`server.py` 1044；仓侧独有 4 个 py、线上独有 3 个 py。crosswalk 两侧 `8e0702c9…`(53,984 B) vs `dc51795f…`(68,892 B)。
2. **决定性的一条：`EYEKB_ROOT = Path(__file__).resolve().parents[1]`**（`eyekb_core.py:21–23`）。数据根是代码文件自身位置的函数，**任何调用方式都不能把数据和代码分开指向**。所以我上轮设想的"2×2（仓 core × 线上数据）"那一臂根本不可达，除非改 core——而改 core 正是被测对象。
3. **真正的不对称是"组织别名层只在一侧存在"。** 线上 `eyekb_core.py:792–807` 有 `_TISSUE_ALIAS` / `_tissue_alias_enabled()` / `_tissue_key()`（env `EYEKB_TISSUE_ALIAS`，默认开），仓侧 grep 不到任何同名符号。线上那行注释写明它是为了修"组织名与 crosswalk 键不统一 → 组织闸一直 fail-open"。
4. 两侧 `_tissue_scope_enabled()` 默认值语义**完全相同**（都是 default-on），所以开关不是差异源；差异是**仓侧的开关开着、但组织名永远解析不到**，于是闸 fail-open、什么都不过滤。
5. 用两侧各自基线运行的 `raw.json` 逐行重放登记过的键归一化步骤（仓侧 casefold+空格换下划线；线上再加别名表），得到：

| 门 | 行数 | 两侧组织闸状态不同的行 | 12 个失分项落在这个集合里的 | 无法由此解释 |
|---|---|---|---|---|
| GATE153 | 153 | **130**（仓侧解析 23，线上 153） | **10 / 12** | 2 |
| GATE82 | 82 | **29**（仓侧 29，线上 58） | **7 / 12** | 5 |

6. 无法解释的 7 行我列了逐行表格，它们的共同签名不是组织闸：**仓侧胜出的候选是前节类**（`lens epithelial cell` ×3、`trabecular meshwork cell` ×3）。这说明仓侧候选集里有线上不排第一的类，指向候选库清单差异，不是我这条结论能解释的，我把它留成线索、不作主张。
7. 附带发现一条**惰性缺陷**：仓侧 crosswalk 的组织键是大写 `RPE`，而代码查表前 `casefold()`，所以该条目**永远查不到**；线上是小写 `rpe`。这两门的评分行里没有 tissue=`RPE` 的行，所以对这轮分数无影响，只登记不下判。

## 四、我上轮那个 B 错在哪

B 写的是"把 12+12 项差异定位到具体函数"。但两棵树是**成对演进**的：代码缺别名层、数据也配了别名键。这种情形下把差异归到"某个函数写错了"是错的问题——差异主要来自**仓侧缺了一整层特性**，不是某个函数实现有 bug。逐函数比对会把 130 行的系统性 fail-open 拆成 130 个"函数差异"，看不出真因。

## 五、请你裁的四件事

1. 这份归因核对**证据分层是否合规**（我按你上轮的要求标了 `HASH`／`LINE`／`DERIVED`／`NOT CHECKED`，并明写"这条只定位、不裁因果，因果要一次运行才能定"）。有没有越界成"未跑先断"？
2. `ATTRIBUTION_NOTE` 里那些 `DERIVED` 结论，够不够作为**下一步定范围**的依据？还是要先有一次运行才能用？
3. **Wave 2 的口径应该是什么。** 我现在的建议不是 A/B/C 任何一个，而是先做**树状态对齐**（把仓侧缺的别名层特性当作一个整体对象来对齐，含代码与数据两侧），理由是：不做这一步，任何"接口兼容"检查都会把系统性 fail-open 当成 130 个孤立差异；而直接修 core（原 C）会把特性缺失误判成函数 bug。请判这个方向对不对，以及它是否就是你说的 Wave 2，还是应当新编一个号（1.5-D）。
4. 如果方向对，**最小矩阵是什么**。我不会自己定：是先只修仓侧别名层再跑仓侧对照（少运行、单因子），还是必须四臂（含线上侧对照）才能支持任何主张？以及"修仓侧数据键大小写"这种改动算不算修改被测对象、要不要单独预注册。

## 六、我这轮没做的

没有起运行、没有改仓侧任何文件、没有动 `FROZEN_INPUTS.json`／冻结预注册（`45494672…`）／`v3.13`／基线产物；没有把归因核对的结论写进基线报告正文（只另立独立文件）；Wave 2 一步没开始。"""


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
    out = argv[1] if len(argv) > 1 else "astra_attribution_v1_review.md"
    try:
        key = load_key()
    except SystemExit as e:          # local config problem, not a transport problem: never retry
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