#!/usr/bin/env python3
"""Send the clean-room acceptance evidence to gpt-6.3-astra.

Attaches the report verbatim, the machine verification summary and the container run log. Asks six
numbered questions. Never prints the API key.

Usage: ask_astra_cleanroom.py [out.md]
"""
import json
import os
import sys
import urllib.request

import yaml

CFG = "/home/ubuntu/.hermes/profiles/alert-analyst/config.yaml"
BASE = "https://api.999555999.com"
MODEL = "gpt-6.3-astra"
REPO = "/home/ubuntu/EYEKB_REPO"
HERE = os.path.dirname(os.path.abspath(__file__))
REPORT = os.path.join(HERE, "REPORT_CLEANROOM_20261214.md")
VERIFY = os.path.join(HERE, "cleanroom_out/VERIFY.json")
LOG = os.path.join(HERE, "cleanroom_out/RUN_LOG.txt")
BUNDLE = os.path.join(HERE, "dist/BUNDLE_CONTENTS.json")

PROMPT = """你是一名独立技术终裁,不属于本项目。这是同一个项目在采纳你的"第 2 步第一优先项"之后做出的实证记录。原文逐字附上,不许假设我没展示的内容已经核验过。

背景最小集(你上一轮已经裁过的部分):
- 你上一轮的裁定:第 2 步按"同机受控行为重放"有条件通过(你说的 L2);"第三方干净环境独立重放"未通过;只做一件事的话,做"把冻结归档变成另一个执行者在没有本机树/本机 HOME/本机 Conda 的全新环境里能离线重放的固定交付包"。
- 你的 L3 定义 = 全新执行环境从交付包独立重建并重放;L4 = 独立第三方按公开说明完成重放。
- 你要求过:比较器必须能拒绝缺行、重复键和人为制造的排名变化;数字要从原始行重新聚合;参考输出要有来源;跨配置要直接比对(不能只做"每配置 vs 自己的参考")。

这次做了什么:把 71 件冻结件打成 49.8MB 交付包(每件带 sha256 与 role:execution/reference/historical),用 python:3.10-slim + numpy==2.2.6 + pandas==2.3.3 的容器,`--network none`,只挂 bundle(只读)和输出目录,容器里没有 /home/ubuntu、没有 conda、没有任何本机树。装树脚本只装 role=execution 的 52 件并逐件校验摘要。跑四配置后,用包内 verify.py 做三层校验:结构(行数=声明总数、无重复业务键、总数可由行重算)+ 相等(字节 + 逐行预测/通过/排名)+ 比较器自测(7 种人为破坏必须被抓)。

结果:四配置 143/142/139/138 与 59/82 全部复现,8/8 输出文件与包内参考文件逐字节相同,逐行 0 差异;7 项自测全部检出;跨配置直接比对 ON vs OFF = 153 门 4 处判定 + 20 处排名,82 门 0 处判定 + 1 处排名。容器 Python 是 3.10.22(记录的生产环境是 3.10.20),numpy/pandas 为钉定版本,字节不变。

另外一个自查:我在提交后立刻发现自己写错了非执行件的构成(写成"参考输出 13 + 备份 6",实际是 reference 14 + historical 5),已在发给你之前改了报告正文那一段。这是同一类"数字来源没核"的错,我如实报。

===== 文档:洁净环境验收报告 =====
{report}

===== 机器可读:verify 结果(out/VERIFY.json,摘要去过长 diffs)=====
{verify}

===== 容器内运行日志(RUN_LOG.txt)=====
{log}

===== 交付包清单摘要(dist/BUNDLE_CONTENTS.json)=====
{bundle}

===== 我要你裁的六件事 =====

一、**这次算不算达到你的 L3**。容器同宿主内核、镜像不同 glibc、包由我自己构建、由我自己执行。请明确:达到 L3 / 部分达到 / 未达到,并说清判据落在哪一条证据上。

二、**L4 的最小形态是什么**。项目里除了我,只有 PI(非技术执行者)和外部模型。让 PI 在另一台机器上照 RUN.md 跑一遍算不算 L4?"同一个作者、不同机器"算不算?如果都不算,请给出你认可的最低可执行替代(例如:把包交给一个没有项目背景的人/交给 CI,需要有客观回执)。

三、**比较器自测够不够**。7 种破坏(缺行/多行/重复键/改预测/翻判定/换前二名/双向翻转总数不变)全部检出。还缺什么必须测的破坏类型?现有自测只覆盖比较器,不覆盖 harness 本身,这一点要不要单独立项?

四、**解释器 3.10.20 → 3.10.22 而字节不变**,这句话现在能怎么写。是否可以写"该读数对 Python 补丁级差异不敏感(单点观测)",还是仍然只能写"重放环境与生产环境在补丁级不同,结果未变"?numpy 2.2.6 我钉死了,没有做版本扰动实验。

五、**报告里还有没有硬错**。包括:把"容器里没有本机树"写成强证据是否过度、49.8MB/71 件/52 执行件的表述、"8/8 逐字节相同"有没有被误当成正确性、以及我对 role 划分的解释(哪些是无条件加载、哪些只供比较)。逐条指出。

六、**下一步的排序**。你上轮给了 Wave0-4。现在 L3 这一层已有证据,请确认:是否可以开始 Wave0(core 函数级差异盘点 + 依赖分析),还是必须先补 L4 才能动迁移?如果可开始,给 Wave0 的验收物清单;若不可,给唯一前置条件。

输出要求:
- 中文,直接给结论,不要复述背景。
- 每条写:裁定 / 依据(引我给的哪个数或哪句话) / 代价 / 反证条件。
- 我某条判断错了,直接说错在哪。
- 最后一段红线:现在对外能写什么、不能写什么。"""


def load_key():
    d = yaml.safe_load(open(CFG))
    for p in d["custom_providers"]:
        if "999555999" in str(p.get("base_url", "")) and str(p.get("api_key", "")).startswith("sk-"):
            if "贵" in str(p.get("name", "")):
                return p["api_key"]
    raise SystemExit("no usable key")


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "astra_cleanroom_review.md")
    report = open(REPORT).read()
    v = json.load(open(VERIFY))
    for ck, e in v["configs"].items():
        e["diffs"] = {"g153": e["diffs"]["g153"][:2], "g82": e["diffs"]["g82"][:2]}
    log = open(LOG).read()[-4000:]
    bundle = open(BUNDLE).read()

    prompt = PROMPT.format(report=report, verify=json.dumps(v, ensure_ascii=False, indent=1),
                           log=log, bundle=bundle)
    body = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": "You are an independent terminal reviewer. Be blunt and "
                                          "concrete; refuse to praise. Answer in Chinese."},
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.2,
        "max_tokens": 8000,
    }
    req = urllib.request.Request(
        BASE + "/v1/chat/completions",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json", "Authorization": "Bearer " + load_key(),
                 "User-Agent": "curl/8.7.1"},
    )
    with urllib.request.urlopen(req, timeout=1800) as r:
        resp = json.loads(r.read().decode())
    msg = resp["choices"][0]["message"]["content"]
    open(out, "w").write(msg)
    print("model:", resp.get("model"), "usage:", resp.get("usage"))
    print("chars:", len(msg), "->", out)
    print("---8<---")
    print(msg)


if __name__ == "__main__":
    main()