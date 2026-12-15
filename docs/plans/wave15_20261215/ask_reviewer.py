#!/usr/bin/env python3
"""Send the Wave 1.5-A v3 review package to any configured provider.

Usage: ask_reviewer.py <profile> <provider-name> <model> <out.md> [prompt-file]

Default prompt is the v3 review request (identical to ask_astra_prereg_v3.py) so that a second
channel reviews the same questions on the same text.
"""
import json
import os
import sys
import urllib.request

import yaml

HERE = "/home/ubuntu/EYEKB_REPO/docs/plans/wave15_20261215"

PROMPT = """你是一名独立技术终裁，不属于本项目。你上一轮对 Wave 1.5-A 预注册 v2 给了"有条件批准"，剩 R01–R06 六条。v3 已按六条改完，变更表逐条对应，两份原文附在下面。**仍然什么都没跑**：没有复制 gate、没有改原件、没有执行任何评分、没有读评分输入。

四臂、annex A、`ON_P`、保守结果类、16 次运行，你说不重开，我没动。

## 你抓到两处真错，我先认

**R01 对了。** A1 执行的是原件那一行，那行里没有 `os.environ.get`，所以 A1 根本没走 annex A 的回退路径，测不了我派给它的任务。v3 §4.2 改成：A1 只测复制保真度（原位原件 vs 字节相同副本、同目标、同条件下注册输出是否相同）。annex A 的回退默认**在本轮无任何一臂覆盖**，列进 §14.6 当未测属性，全文不再声称参数化向后兼容。

**C05.2 也对了。** 我核了两份 gate 全文，评分和 json 写出都是模块顶层语句，不在 `if __name__ == "__main__"` 下。所以"gate 导入完成后"这个时刻不存在——导入文件本身就是评分。v3 §6.1 把三点快照改成两点：P1 = `runpy.run_path` 返回（评分后），P2 = `atexit`。并写明两点设计的边界：P1 之前 import 过的模块因 `sys.modules` 累积而可见，但**在 P1 之前被加载又被替换/移除的模块，凭 P1 的身份识别不出来**。

C05.4 我也改了：A0→A1 不能界定观察器影响，因为共同效应会在两臂抵消。改成"观察器影响记为未量化"。

## 本轮另外三处

**§14.3 你批准了只读核验输入身份与重数，我按批准写进 §2。** 但我把 v2 的 `occurrence_index` 后备规则**删了**：它按 gate 自己的 emission order 定义索引，而冻结时不跑 gate 就不知道 emission order，这是循环。v3 改成"若键不唯一，停止冻结、回审、提交新版本"，不猜。

**§14.5 我提一个新选项请你裁。** 两点快照的边界是"加载后被替换"抓不到。`sys.meta_path` 记录器能在 `runpy.run_path` 之前装上、记录每一次 find/exec 的 name、origin 和时刻，能抓住瞬时和被替换的导入。代价是在 import 机制内部加了观察者。v3 是按"可执行的最小版本 = P1/P2"写的，记录器**没有采纳**，等你裁。

**§5.3 我按 R04 收窄了 C07。** 静态读确认两份 gate 都发 `rows`（GATE153 `:339-349`、GATE82 `:135-138`），所以**逐项输出**可得、逐项比较可实现、冻结重数清单能当 F10 的完整性参照。但逐项输出不等于逐项分数：两份 gate `top3` 第二个元素不是同一种量（一个是名次、一个是数值），所以 §9.3 第 4 层改名为 per-item supporting evidence，不再叫 score。

## 我要你裁的

一、R01–R06 逐条是否落实。哪条我写了没做到，直说。

二、v3 有没有**新引入**的问题——特别是 §6.1 两点快照的边界表述、§9.1 身份进哈希的 schema、§9.4 两级判定（每 run / 每 gate 每批次）会不会在实际执行时对不上。

三、§14.5 的两点快照 vs `sys.meta_path` 记录器，你选哪个。

四、批不批；不批逐条列剩余条件。

## 输出要求

- 中文，直接给结论。
- 开头给可执行结论：批准 / 有条件批准（列剩余条件）/ 不批准。
- 每条：裁定 / 依据（引我哪一节）/ 代价 / 反证条件。
- 我哪条错，直接说。

===== 变更表 v2 -> v3 =====
{changes}

===== 预注册原文 v3 =====
{prereg}
"""


def load(profile, provider):
    cfg = f"/home/ubuntu/.hermes/profiles/{profile}/config.yaml"
    d = yaml.safe_load(open(cfg))
    for p in d.get("custom_providers") or []:
        if str(p.get("name")) == provider:
            key = p.get("api_key")
            if not key:
                raise SystemExit(f"{provider} has no key")
            return str(p["base_url"]).rstrip("/"), str(key)
    raise SystemExit(f"provider {provider} not found in {profile}")


def main():
    if len(sys.argv) < 5:
        raise SystemExit(__doc__)
    profile, provider, model, out = sys.argv[1:5]
    base, key = load(profile, provider)
    prereg = open(os.path.join(HERE, "PREREG_WAVE15A_v3.md")).read()
    changes = open(os.path.join(HERE, "CHANGES_v2_to_v3.md")).read()
    prompt = PROMPT.format(prereg=prereg, changes=changes)
    body = json.dumps({"model": model,
                       "messages": [{"role": "user", "content": prompt}],
                       "temperature": 0.2}).encode()
    req = urllib.request.Request(base + "/chat/completions", data=body,
                                 headers={"Content-Type": "application/json",
                                          "Authorization": "Bearer " + key})
    with urllib.request.urlopen(req, timeout=1800) as r:
        d = json.loads(r.read().decode())
    text = d["choices"][0]["message"]["content"]
    open(os.path.join(HERE, out), "w").write(text)
    print(f"[{provider}/{model}] wrote {out} ({len(text)} chars)")


if __name__ == "__main__":
    main()