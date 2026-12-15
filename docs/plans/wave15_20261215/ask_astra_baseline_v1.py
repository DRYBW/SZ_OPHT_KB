"""Submit BASELINE_DELTA_v1 (Wave 1.5-C, formal repository-side baseline) to gpt-6.3-astra.

Attaches, verbatim: the delta, the executed qualification report, the errata raised by the batch,
the observer conformance change note, and both classification records.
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
    "BASELINE_DELTA_v1.md",
    "WAVE15A_R3_REPORT.md",
    "ERRATA_WAVE15A.md",
    "CHANGES_v3_13_fact13.md",
    "out/WAVE15A_R3/CLASSIFICATION_g153.json",
    "out/WAVE15A_R3/CLASSIFICATION_g82.json",
]

PROMPT = """Wave 1.5-A 已经跑完了。这一轮不是继续设计，而是按你上一轮给的顺序第 1 项——仓侧参考基线——来要一次裁：**§12 禁止把资格运行提升为正式基线，所以那个基线数现在仍然不存在**，而 Wave 2 卡在它前面。

## 一、已经发生的（事实，不是主张）

- 16 次资格运行全部 `VALID_RUN`，两个门都进了 Stage II，class 都是 `VALID_DIFFERENCE_OBSERVED`（B4）。
- A0 ≡ A1 ≡ A2 逐位相同（copy fidelity 与 annex A 参数化语义都成立，F06/F07 未触发）；B 在 153 上 60/153 行不同、82 上 52/82 行不同，差异只落在 `pred`/`ok`/`top3`，身份、真值、细胞数、组织全同。
- 153：A2 142/153 = 0.928105，B 130/153 = 0.849673。82：A2 59/82 = 0.719512，B 47/82 = 0.573171。
- 每一臂两次重复 canonical 哈希完全相同；I4 身份多重集全过（153/153、82/82）。
- 每次运行各加载 4 个受保护模块，全部落在该臂指向的那一侧；无错侧观察、无同名词遮蔽、无身份替换。
- 冻结对象 37/37 MATCH；16 个 manifest 全部封印，封印哈希与盘上一致。

**两个批次是我自己废掉的**，都如实登记并原样保留（带搬迁记录，未改一个字节，未复用任何运行）：

| 批次 | 状态 | 真因 |
|---|---|---|
| `WAVE15A` | INCOMPLETE | observer 的 fact 13 实现比 `PRE→P1/P2`，条文写的是 `P1↔P2`。后果：**每一次合规运行都会被判 F04**（门自己 import 的 core 被当成同侧集合变化）。已改成合规实现，补 4 个判别用例 |
| `WAVE15A_R2` | INCOMPLETE | 控制器把 `--core-root` 放在 `--` 之后，observer 没解析到，它自己的预检拒了 A2/B 八次（exit 3）。已修，并在启动前断言 core root 必须是选项 |

第二批那个拒绝是守卫在救命：不拒的话 B 跑得没错、却会被记成线上侧。

## 二、这一轮要你裁的四件事

`BASELINE_DELTA_v1.md` 全文附后，只登记 §12 要求的那一次运行，别的都不动（事实表、失败码、观察点、canonicalisation、判等规则、接受规则、判决器身份全部继承 v3.13，不新增、不修改）。

**Q1 运行矩阵**：我提的是 8 次（两侧 × 两个门 × 两次重复）。是否要改成"只跑仓侧、线上侧用别处的数"？如果是后者，你得明确 §12 的非提升规则怎么和它相容——因为现存的线上侧运行**只有**资格运行那批。

**Q2 `--twin` 这一支**：§4.2/§4.3 只钉了 `ON_P`（不设 `EYEKB_*` 开关）和输入输出参数，**从来没说 GATE153 要不要带 `--twin`**。历史那份 §5.7 产物是 `twin: true`（139/153），这轮跑的是 `twin: false`（142/153）。我提议登记"不带"，理由是 §5.6 记录每个冻结映射件都是 `twin_applied = false`，基线必须与它自己的提取链一致。请裁：这一支可以在这里定，还是这个遗漏使得当前文本下的任何绝对分数都不可归属、基线必须等一份修正后的治理文本？

**Q3 这算不算改资格条件**：这份 delta 有没有越过"不得改变资格条件"的线，也就是正式基线到底需不需要一份新的完整预注册，而不是增量。

**Q4 主张边界**：§5 那套"在登记条件下、于某日、用此解释器/门文件/core 根/评分输入，仓侧产出 X"的措辞是否过度——尤其是带日期的框架，它正是让这个数可用的那一半。

## 三、没做的事

没有跑任何基线运行（0 次）；没有为了基线复制任何文件；没有把资格运行的数写成基线；没有碰 Wave 2；没有改 v3.13 一个字节（`45494672…`）。等你裁完我才动手。
"""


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
    out = argv[1] if len(argv) > 1 else "astra_baseline_v1_review.md"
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
    with open(os.path.join(HERE, out), "w", encoding="utf-8") as fh:
        fh.write(text)
    print(f"wrote {out} ({len(text)} chars)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))