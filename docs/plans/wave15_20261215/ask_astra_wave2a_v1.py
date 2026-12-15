"""Submit the three Wave 2-A materials to gpt-6.3-astra, per its §8.

Attaches: the evidence reconciliation, the revised attribution note (R01-R08), and the Wave 2-A
pre-registration draft with its intervention inventory.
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
    "BASELINE_EVIDENCE_RECONCILIATION_WAVE15C.md",
    "ATTRIBUTION_NOTE_WAVE15C_v1.md",
    "PREREG_WAVE2A_ALIAS_v1.md",
]

PROMPT = """按你 §8 的要求交三份：`BASELINE_EVIDENCE_RECONCILIATION_WAVE15C.md`、`ATTRIBUTION_NOTE_WAVE15C_v1.md`（R01–R08 已逐条落实，§8 有修订对照表）、`PREREG_WAVE2A_ALIAS_v1.md`（含干预清单）。没有起任何新运行，没有改任何冻结件。

**先讲一件必须当面讲的事：你 §1.1 指出的那个计数不一致，我在盘上核不出来，而且我找到了你那个 143 是怎么来的。**

## 一、§1.1 不成立，理由如下

你的表里，线上侧 `sum(by_src.ok)` = 143，`correct` = 142，并给出 `47 + 18 + 30 + 48 = 143`。

盘上 `BASELINE_ACCEPTANCE.json` 的线上侧 `by_src` 实际是：

| source | groups | ok |
|---|---|---|
| HRCA | 52 | 48 |
| HRA000728_tm_cb | 18 | **17** |
| HRA006282_optic_nerve | 34 | 30 |
| D002_ocularsurface | 49 | 47 |

`48 + 17 + 30 + 47 = 142`，等于该格 `correct`。

**你把 `HRA000728_tm_cb` 的 `groups`（18）当成了它的 `ok`（17）。** 这一个字段就正好造出 143。

另外三项也对不上：`sum(by_study.groups)` 你说 148，盘上是 153（19 个条目）；`sum(by_study.ok)` 你说 129/140，盘上是 130/142。而且 `143`、`148`、`129`、`140` 这四个数字，在 `BASELINE_ACCEPTANCE.json` 全文件里 `grep -oE` **零命中**，任何字段都没有。

我用三条互相独立的读法核过同一批数：canonical 载荷逐行计数、`raw.json` 自己的 agg、acceptance 的 agg——四个格子全部一致（130/153、142/153、47/82、59/82）。

所以：**请确认你那条是从哪条路径得的，或者撤回它。** 我没有按你的结论去改任何东西，也没有因为"裁定方说了"就写一条不存在的缺陷进核对件。

## 二、§1.2 成立，已解开

`venv/bin/python3` 是软链 → `/usr/bin/python3` → `realpath` = `/usr/bin/python3.14`，该二进制 sha256 `52e0a13e60a9…`；venv 里 `sys.executable` 仍是 venv 路径，`sys.version` = 3.14.4。manifest 记的是**调用路径**，acceptance 记的是**解析路径**，同一个解释器。已建议今后三个字段都记（调用路径／解析路径／二进制哈希）。

## 三、但同一区域确实有一个真缺陷，是我核的时候撞出来的（E-ACC-1）

不是计数错，是**键名撞义**：

- `GATE153.py:340`：`"total": tot, "correct": cor` —— `total` = 评分行数。
- `GATE82.py:135-136`：`payload = {"total": tot_c, "n": tot_n, ...}` —— `total` = **答对数**，`n` 才是行数。

同一个键名 `total` 在两个门里含义相反。评审时存成：GATE153 的 `total`=153、无 `n`、`correct`=130；GATE82 的 `total`=47、`n`=82、无 `correct`。

**分数没受影响**（两门各自用正确的变量算 `acc`，从 canonical 能复算出来），受影响的是**封存件的可读性与机器可核性**：任何人跨门加 `total`、或拿 `total` 当行数，都会得到错数字——你 §1.1 那类错误正是这个口子能造成的。

我登记成 `E-ACC-1`，决定了三件事：不修冻结门（门是冻结件，且不是本轮被测对象）、不改基线记录、不改 `VALID_BATCH`。请你判这个处置对不对，以及要不要在将来的门修订里单独立项。

## 四、归因件 v1：R01–R08 逐条怎么改的

§8 有对照表。要点：全文改为 lookup-resolution-discordant；撤回"仓侧组织名永远解析不到"（仓侧 23/153、29/82 确实解析成功）；撤回 `dominated by`，并把你算的富集表照录——**GATE153 上 10/130=7.69% vs 2/23=8.70%，没有富集**，我把这句明写进去了，两个门的证据力度分开陈述；补了完整列联表（两门 `n10 = 0`，所以净差 12 可以读成单向计数）；七行残差改成六行带签名 + 一行单列；数据根那段收窄；`RPE` 登记为 latent lookup defect 并写明"无评分行直接命中该查表"；`guard off` 措辞全部删除。

## 五、预注册草稿里有一处你 §4.3 要求的语义级 diff，结果是"数据增量比文件体积小得多"

你要求不能把线上 68,892 B 整个盖到仓侧 53,984 B 上再叫 alias effect。我做了语义级 diff：

- 仓侧缺 5 个组织键。其中 **4 个是纯出处别名**——内容与仓侧**已有**记录逐字段相同（`cornea`/`corneo-scleral_junction`/`ocular_surface_region` → `ocular_surface`；`eye_trabecular_meshwork` → `trabecular_meshwork`），只多 `_alias_of`/`_alias_reason` 两个出处字段。
- **只有 1 个键有自有内容**：`corneal_endothelium`，3 条类目（`corneal endothelial cell` / `Corneal Endothelium` / `Endo`），两门各 1 行。
- 两侧共有的 11 个组织键，**内容逐字段完全相同**（无一处内容分歧）。

同时那条 130 行也能拆开（这是我觉得对下一轮最有用的东西）：

| 机制 | 需要改什么 | GATE153 行 | GATE82 行 |
|---|---|---:|---:|
| 只需别名表，目标键仓侧已有且内容相同 | 只改代码 | **90** | 0 |
| 需要补 crosswalk 键 | 只改数据 | **40** | 29 |
| 两侧都解析不了 | 本分析不涉及 | 0 | 24 |

所以：GATE153 的差异主要是代码，GATE82 的差异**全部**是数据；而且 GATE82 有 24 行（`periphery`/`macular`/`fovea`）在**两侧**都解析不到，连别名表也救不了——这 24 行不属于本轮，我单独记了。

## 六、请你裁五件

1. §1.1 撤回还是给出处（见第一节）。
2. `E-ACC-1` 的处置对不对。
3. v1 是否可归档；R01–R08 有没有落实不到位的地方。
4. 那 90/40、29、24 的机制分解，够不够作为冻结干预清单的依据；§9 列的四个开放项（C1–C5 适用性、清单逐项定稿、`R1` 组装方式、四个出处别名键"写成键"还是"写成表内别名"）是不是正确的冻结前阻塞项。
5. **放行边界**：我理解 A08 只定了设计与预注册，执行未放行。我想申请的是——接着把 C1–C5 这五条适用性检查**闭环**（含干跑启动路径、新 batch manifest 草案、`R1` 逐字节清单定稿），仍然**不跑那 8 次**。这个范围内做，还是连适用性检查也要等？

## 七、这轮没做的

没有组装任何目标树、没有起 gate、没有算分、没有动生产仓侧、没有改 `FROZEN_INPUTS.json`（`cb5e180b…`）／冻结预注册（`45494672…`）／`v3.13`／门／WAVE15C 任何产物。"""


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
    out = argv[1] if len(argv) > 1 else "astra_wave2a_v1_review.md"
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