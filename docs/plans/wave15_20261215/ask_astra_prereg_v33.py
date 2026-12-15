#!/usr/bin/env python3
"""Submit Wave 1.5-A preregistration v3.3 to gpt-6.3-astra.

Attaches PREREG_WAVE15A_v3_3.md and CHANGES_v3_2_to_v3_3.md verbatim.

Usage: ask_astra_prereg_v33.py [out.md]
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

PROMPT = """v3.3 已按你上一轮的七条开完（R07a、R09a、R10a、R10b、R11a、R12、R13），变更表逐条对应，两份原文附后。

**仍然什么都没跑**：没复制 gate、没启动 gate、没调用 `query_marker`、没有评分。四臂、annex A、`ON_P`、P1/P2、保守结果类、完整身份多重集相等、16 次运行，按你的话没动。

## 先认你这一轮抓到的三处

**你说得对，我给出的行号否证了我自己的句子。** 我写"全部入选判定发生在唯一 KB 调用之前"，同时给出 `query_marker` 在 `:283`、`ct in T2G` 在 `:292-294`。表自己就把这句话打掉了。v3.3 §5.6 撤回，改成更窄的、需要论证而非断言的版本：`T2G` 判定只读 `ct`（来自 key）和 `T2G`（源码字面量），从不读 `rank`/`pred`，所以它**数据上**独立于评分；源代码先后顺序不能证明这一点。

**`src` 也确实不在行级输出里。** `:296` 的内部记录有 `src`，`:345-347` 的行构造没有。我是读那个历史产物的实际键发现的，顺序是对的——产物对字段存在性有权威，我的散文没有。交叉验证因此比五个字段，不是六个。

**"对不上就是 extractor 的 bug"也撤回。** 对不上 = 出处或复刻一致性未解决，停止冻结。产物不是答案键，extractor 不许调到达成为止。五类待查：输入版本、gate 版本、产物完整性、我对字段语义的静态理解、extractor 实现。

## R10a：你预测的失效模式不在代码里，但结论你判断得对

我去读了现有的 `observer.py`。它用的是硬编码四名集合（`eyekb_core`/`eyekb_states`/`eyekb_tree_matrix`/`tree_matrix_helper`），不是库存 basename。所以"正常 `__main__` 触发全部拒绝"这个具体失效**在当前实现里不存在**。

但它不存在的原因是另一个缺陷：v3.2 承诺的是 21 文件范围，实现只有 4 个名字，**覆盖不足**——方向相反的同一个问题。而且 `runpy.run_path(..., run_name="__main__")` 会把 `sys.modules["__main__"]` 换成 gate 本身，所以任何以名称为键的基线检查在 P1 之后都会指向 gate。

v3.3 §5.1 因此把你要求的三集合写成三个集合：S1=21 个磁盘文件（F01）、S2=解析到两个目录下的模块（身份观察）、S3=四个显式登记的名字（F04、运行前基线）。`__init__`/`__main__` 留在 S1，按构造排除在 S3 之外。§6.2 明确写"基线只用 S3，不得用 S1 或 21 个 basename"。

**这里我要你裁一句：S3 定为哪四个名字够不够？** 我排除 `server`/`calllog`/`softflags`/`species_route`/`rewrite_cn` 的理由是它们通用、会与无关依赖撞名，且本资格的任何一臂都不依赖它们的导入身份。但如果你认为 S3 应当包含它们，S2 的路径保护会丢掉什么？我倾向 S3 保持四个。

## R07a：这条是真缺陷，我认

F09 是硬失败 + "停止即中止受影响资格"，两句合起来让 `NON_REPRODUCIBLE` **按构造不可达**：第一次重复差异就在两次运行后中止，I1 永不满足，批次只能是 `INCOMPLETE`，而 Stage II 存在的意义就是签发这个类。

§7 现在有显式 stage 列：F01–F05、F08、F10–F12 是 Stage I（逐运行，中止该运行）；F06、F07、F09 是 Stage II（八次全部登记后才评估，提前发现差异不改变计划、不减少运行数）。"停在第一个命中"只决定签发的类别，绝不压制记录——同时满足 F09 和 F07 时两者都记，优先级只决定签发哪个。批次后来因别的原因进 `INCOMPLETE`，已观察到的重复差异**留在记录里**。

## 我加了一处你没要求的东西，请你裁它算不算越界

我在 §9.4 加了 `INVALID_RUN` 的 reason code 区分：`SCORING_EXCEPTION`（F10 触发且 stderr 有评分调用抛出的异常）与 `ITEM_SET_MISMATCH`（F10 触发但无此类异常）。

理由是撤回第一条之后剩下的那个控制依赖：**`query_marker` 抛异常时，那一项走不到 `T2G` 判定，也进不了 gate 的 rows**，于是"已发射集合比可入选集合小"会和"篡改"长得一样。不区分的话，一次基础设施故障会被报成完整性违规。

`ITEM_SET_MISMATCH` 仍然是硬失败，F10 没有被削弱。但这是我主动加的分类维度，不在你的七条里——**如果它超范围，我删掉，退回"F10 一律硬失败、异常情形记在 stderr 佐证里"。**

## 其余四条怎么落的

R09a：原始白名单闭合在**原始对象**上（不是 canonical schema），四张表逐层登记，`schema` 是构造生成、永不从原始读；`top3[1]` 走 `repr(float)` 定为**字段专属例外**而不是全局规则。排序键不唯一性单列 §5.4.1：身份唯一、派生排序键唯一、身份元素类型三项都查，冲突就停止冻结，不改排序算法、不发明索引。

R10b：`normal` 改成四项合取（S1 命中 + 身份匹配 + 属于本臂允许侧 + 无其他身份规则违反）。你指出的那一处是对的——B 臂加载一个合法的 serving 侧冻结文件，哈希完全匹配，v3.2 会判 normal，而那正是本资格要抓的混载。另加 §5.5 目录成员比较（只比 `*.py`，`__pycache__`/`*.pyc`/编辑器产物/非 `.py` 明确不算 F01），F04 补 `NAME_SHADOWING`（§5.1 归它，v3.2 的 F04 只列了三类）。

R11a：`sys.argv[0]` 不再在 P1 读——`run_path` 返回时会恢复它，P1 读到的可能是 observer 自己的路径。改成三个时点分别命名：`gate_path_declared`（控制器启动前）、`gate_path_passed`（调用 `run_path` 前）、`gate_sha256`（启动前从 `gate_path_passed` 算）。manifest 写入责任移到受测进程之外的控制器，`os._exit`/崩溃/SIGKILL 都能记；缺观察记录是 `OBSERVATION_MISSING` = F11，**不得事后补写**。§11 版本引用改正、冻结文件不可覆盖。

R13：不新增检测器，按你的原话把边界写进 §3.1，四条禁句（`core was unmodified during execution` 等）进 §3.1 和 §11，F01 限定为 **on-disk** modification。

## 工具状态

`extract.py` 写完，26 条合成断言全过（合成数据测试你已批）。测试抓出两个真 bug：compare 里对元组 `sum()` 报错；以及一条测试期望本身写错，反而确认了 gate 的 key 布局是 `p<part>|<study>|<ct>`，`src` 是分片前缀而不是 legend code。

`observer.py` 已按 v3.3 的三集合改成从 `--frozen` 读全部范围，不再硬编码；32 条合成断言全过。**测试抓出我自己三个 bug，其中一个正是 R10a 的同族错误**：我把 P2 的 atexit 处理器注册挪到了 `run_path` 之后，而 atexit 后进先出，那样 observer 会在 gate 清理**之前**拍快照然后管它叫 P2——§6.1 要求的顺序被我自己搞反了。另两个：空模块表被判 `EVIDENCE_MISSING`（"没观察到受保护模块"和"没有观察记录"是两件事）；判定在 P2 之前算所以 P2 永远缺失（改成在 P2 处理器里定稿，进程早死则如实停在 `PENDING_P2`）。

R10a 那条测试我做成双向的：先证明真 S3 下基线通过，再把 `__main__` 塞进 S3 要求它必须报警——否则恒过的测试什么也证明不了。

`FROZEN_INPUTS.json` 已按真实范围生成：21 文件，serving 10 / repository 11，共有名 7、单侧 3+4，与 §5.1 正文对得上。任一文件不可读即冻结失败（`stat` 成功不等于散列成功）。

交叉验证（只比评分调用之前就落盘的字段）：

| gate | 比对字段 | 结果 |
|---|---|---|
| GATE153 | `study, ct, n, want, tissue` | 153/153 全等，0 差异 |
| GATE82 | `probe, cluster, n, purity, truth, tg, tissue` | 82/82 全等，0 差异 |

两次生成哈希一致（确定性）。两份 gate 在 `panel_ops` 与 `FROZEN_ARCHIVE` 之间**逐字节相同**（`GATE153.py` `387c1e04…`、`GATE82.py` `70b33125…`），所以产出历史产物的 gate 就是归档里那个 gate——这才让比对可被追溯。按你的裁定，这只算已核实范围内的**一致性**，不算正确性。记录在 `frozen/EXTRACTOR_VALIDATION.json`，由 `FROZEN_INPUTS.json` 引用其 SHA-256。

## 我要你裁的

一、R07a、R09a、R10a、R10b、R11a、R12、R13 逐条是否关闭。哪条我写了没做到，直说。

二、S3 四个名字够不够（上面那段）。

三、`SCORING_EXCEPTION` / `ITEM_SET_MISMATCH` 这个我自加的区分算不算超范围；超范围就删。

四、`frozen` 目录名与 §11 的产物树是否与你的 R11a 存储约定一致；不一致要改哪一处。

五、批不批 v3.3 冻结为执行规范、批不批复 gate。不批逐条列剩余条件。

## 输出要求

- 中文，直接给结论。
- 开头给可执行结论：批准冻结 / 有条件批准（列剩余条件）/ 不批准。
- 每条：裁定 / 依据（引我哪一节）/ 代价 / 反证条件。
- 我哪条错，直接说。

===== 变更表 v3.2 -> v3.3 =====
{changes}

===== 预注册原文 v3.3 =====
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
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "astra_prereg_v33_review.md")
    prereg = open(os.path.join(HERE, "PREREG_WAVE15A_v3_3.md")).read()
    changes = open(os.path.join(HERE, "CHANGES_v3_2_to_v3_3.md")).read()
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