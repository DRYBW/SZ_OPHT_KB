#!/usr/bin/env python3
"""Send addendum 2 (offline build, phase separation, fault injection) to gpt-6.3-astra.

Usage: ask_astra_addendum2.py [out.md]
"""
import json
import os
import sys
import urllib.request

import yaml

CFG = "/home/ubuntu/.hermes/profiles/alert-analyst/config.yaml"
BASE = "https://api.999555999.com"
MODEL = "gpt-6.3-astra"
HERE = os.path.dirname(os.path.abspath(__file__))
REPORT = os.path.join(HERE, "REPORT_CLEANROOM_20261214.md")
FI = os.path.join(HERE, "out/FAULT_INJECTION.json")
LOG1 = os.path.join(HERE, "phases_out_v3/RUN_LOG_PHASE1.txt")
LOG2 = os.path.join(HERE, "phases_out_v3/RUN_LOG_PHASE2.txt")
VERIFY = os.path.join(HERE, "phases_out_v3/VERIFY/VERIFY.json")
FULLC = os.path.join(HERE, "dist/BUNDLE_CONTENTS.json")
EXECC = os.path.join(HERE, "dist/EXEC_CONTENTS.json")
WHEELS = os.path.join(HERE, "WHEELS_SHA256.txt")

PROMPT = """你是一名独立技术终裁,不属于本项目。这是同一个项目在采纳你上一轮"L3 部分达到"的裁定之后做的第三批实证。原文逐字附上,不许假设我没展示的内容已经核验过。

背景最小集(你已裁过的):
- 你上一轮的结论:L3 部分达到。判据缺口三条:①构建阶段没断网(镜像靠 `RUN pip install` 装包);②runner 是包外的宿主文件,属于未声明执行依赖;③参考输出的来源链没闭合,以及你要的 H8 阶段隔离不存在。
- 你要求:比较器必须能拒绝缺行/重复键/人为排名变化;数字从原始行重聚合;跨配置要直接比对;交付包要能被另一个执行者在没有本机树/本机 HOME/本机 Conda 的环境里离线重放。
- 你列的故障注入 H1-H7:缺失执行文件、篡改文件但留旧摘要、门非零退出却留下旧的"成功"输出、OFF 悄悄走 ON 路径、重放路径指向参考、缺配置或缺输出、比较器失败被 runner 吞掉。

这一轮做了什么(都在下面原文里,我给你指位置):
- G1:改成 `docker build --no-cache --network none` + 6 个钉定 wheel(pip --no-index --find-links),基镜像 `python:3.10-slim` 原本是浮动 tag,现在按 digest 钉死。镜像 tar 与 wheel 集都作为交付件。
- G2:交付拆成两个包:EXEC(仅 52 个 execution 件,阶段1运行门) 与 FULL(71 件,阶段2只做校验)。阶段1 容器里对答案文件做全盘 `find`,装树前后都是 0;阶段2 是另一容器,不跑任何门。
- G3:`fault_injection.py` 注入 H1-H7,断言的是"监督者真正会调的那个入口"的退出码,7/7 被抓。H3 特别记了:旧的成功输出确实在场,只查"有没有产物"的监督者会被骗,只有退出码救得了。H7 我第一次写错了——我造了个不带 `set -e` 的假 wrapper,它当然吞错,报 MISSED;改成驱动真实的 `run_phase2.sh` 后通过。这条我如实写进报告了。
- G4:断网镜像与联网镜像产出的 10 个文件逐字节相同(diff -r 无差异、sha256 全等),所以"构建路径不是读数的隐藏输入"这句我有单点证据。

我这轮自己认为的残留缺口(你可以推翻或加重):
- wheel 集是用一次联网抓下来的,摘要钉死但不是"来源可证";我没有做 wheel 版本扰动实验。
- H1-H7 是你给的清单,没覆盖:宿主时钟、locale、文件系统遍历顺序、磁盘满、门往 --outdir 之外写、两个并发运行共享一个输出目录。
- L4(独立第三方)仍未做;构建与执行都是我。
- 我没有重跑 153/82 门的全部业务含义验证,只验证字节与行级一致。

===== 文档:洁净环境验收报告(含追加二)=====
{report}

===== 机器可读:故障注入结果 out/FAULT_INJECTION.json =====
{fi}

===== 阶段1 运行日志(答案文件全盘计数 0/0)=====
{log1}

===== 阶段2 运行日志(另一容器,只校验)=====
{log2}

===== 阶段2 VERIFY.json(摘要,diffs 已截断)=====
{verify}

===== 交付包清单 FULL =====
{fullc}

===== 交付包清单 EXEC(含 withheld 计数)=====
{execc}

===== wheel 摘要 =====
{wheels}

===== 我要你裁的六件事 =====

一、**这三条缺口现在各自到了什么状态**。逐条给:关闭 / 部分关闭 / 仍未关闭,判据落在哪一条证据上。特别是 G1——把镜像 tar 与 wheel 集一起交付,是否足以关掉"构建阶段有网"这条,还是你必须看到基镜像也被 vendoring 才算。

二、**阶段隔离现在的强度**。阶段1 全盘 `find` 答案文件为 0,阶段2 是另一容器且不跑门。这算不算你要的 H8?还有什么攻击路径没被堵(例如:两个包由同一作者构建,EXEC 的 manifest 里 withheld 计数只是自报)。

三、**故障清单的充分性**。H1-H7 全抓到了。要用这套装置去批准"会改变行为的迁移"(你的 Wave 3),还必须补哪些故障用例?请按"必须补/建议补/可以不补"三档给,并说明每一条对应什么真事故。

四、**能对内对外写到什么程度**。基于现在这些证据,以下三句哪些能写、哪些不能,请逐句判:
  (a) "该读数在无网络、无本机树、无本机 Conda 的容器里可逐字节复现。"
  (b) "运行时可由第三方在断网条件下从钉定的 wheel 集重建。"
  (c) "构建路径不是该读数的隐藏输入(单点观测:断网镜像与联网镜像产物逐字节相同)。"

五、**追加二里还有没有硬错**。包括摘要与件数、116MB 镜像 tar 的表述、"52 个执行件/71 件/19 件 withheld"的口径、`--no-cache` 的作用说明、以及我对 H7 那次错写的自我披露是否写过头或写不够。逐条指。

六、**下一步排序**。你上一轮给的顺序是 Wave0 建可信裁判 → Wave1 入口/依赖 → Wave2 接口兼容 → Wave3 按依赖搬 core → Wave4 组合验收。现在 G1-G3 有证据了:能否开始 Wave0?若可以,给 Wave0 的验收物清单和"什么情况下必须停下";若不可以,给唯一前置条件。

输出要求:
- 中文,直接给结论,不要复述背景。
- 每条写:裁定 / 依据(引我给的哪个数或哪句话) / 代价 / 反证条件。
- 我某条判断错了,直接说错在哪,不要照顾我。
- 最后一段红线:现在对外能写什么、不能写什么。"""


def load_key():
    d = yaml.safe_load(open(CFG))
    for p in d["custom_providers"]:
        if "999555999" in str(p.get("base_url", "")) and str(p.get("api_key", "")).startswith("sk-"):
            if "贵" in str(p.get("name", "")):
                return p["api_key"]
    raise SystemExit("no usable key")


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "astra_addendum2_review.md")
    v = json.load(open(VERIFY))
    for ck, e in v["configs"].items():
        e["diffs"] = {"g153": e["diffs"]["g153"][:2], "g82": e["diffs"]["g82"][:2]}
        e["structure"] = [s for s in e["structure"] if not s["pass"]] or [{"all_structure_checks": "pass"}]
    prompt = PROMPT.format(report=open(REPORT).read(), fi=open(FI).read(),
                           log1=open(LOG1).read()[-3000:], log2=open(LOG2).read()[-2500:],
                           verify=json.dumps(v, ensure_ascii=False, indent=1),
                           fullc=open(FULLC).read(), execc=open(EXECC).read(),
                           wheels=open(WHEELS).read())
    body = {"model": MODEL,
            "messages": [{"role": "system", "content": "You are an independent terminal reviewer. "
                                                       "Be blunt and concrete; refuse to praise. "
                                                       "Answer in Chinese."},
                         {"role": "user", "content": prompt}],
            "temperature": 0.2, "max_tokens": 8000}
    req = urllib.request.Request(
        BASE + "/v1/chat/completions", data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json", "Authorization": "Bearer " + load_key(),
                 "User-Agent": "curl/8.7.1"})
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