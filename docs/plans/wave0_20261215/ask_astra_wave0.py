#!/usr/bin/env python3
"""Send the Wave 0 referee result to gpt-6.3-astra for adjudication.

Attaches REPORT.md verbatim plus the two machine summaries (the native-data run and the
data-held-constant run), slimmed to what the questions need. Never prints the API key.

Usage: ask_astra_wave0.py [out.md]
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
HERE = "docs/plans/wave0_20261215"
REPORT = HERE + "/REPORT.md"
CODE_ONLY = HERE + "/out/REFEREE_code_only_livedata.json"
NATIVE = HERE + "/out/REFEREE_live_vs_repo.json"
DIFF = HERE + "/out/FUNCTION_DIFF.json"
CODELTA = HERE + "/out/CODE_DELTA.json"
SELFTEST = HERE + "/out/SELFTEST.json"

PROMPT = """你是一名独立技术终裁,不属于本项目。下面是我按你上一轮放行的 Wave 0 做出的实证记录。原文逐字附上,不许假设我没展示的内容已经核验过。

背景最小集:
- 一个 marker 库排序引擎(mcp_server/eyekb_core.py)对外提供"给一组基因,返回细胞类型排名"的服务,是产品核心,也支撑一篇方法学论文。
- 你上一轮的四条裁定:①构建期有网=关闭;②包外 runner=关闭;③参考输出来源链=仍未关闭;④只做一件事=保住产生数字的实验对象。并放行 Wave 0("建裁判 + 函数级差异清单"),不放行 Wave 3(搬 core)。
- 既有事实:线上 core 不在 git 对象库里;仓里 core 停在 2026-10-29;分叉点约 2026-10-20/21;此前的结论是"clone 两边都复现不了,直接覆盖任一边都倒退"——但那是按整文件哈希说的。
- 项目纪律:任何进入交付物的数字必须能回答"哪个脚本算的、从盘上哪个文件的哪一列读的、重跑能否得到同一个值"。

这次做了什么(细节见文档):
- 把整文件比较换成逐函数 AST 比较:unit=顶层函数;body_hash=ast.dump(去行号);changed=两侧同名但 body 不同。仓 59 个 unit / 线上 58 个:35 个完全同、11 个改过、13 个只在仓、12 个只在线上;顶层非函数语句也不同。
- 把"改过"再拆成代码行/注释行/docstring 行:11 个里 10 个真有代码差,唯一例外是 search_literature 只差 6 行 docstring——也就是说线上第 8 波(同研究预印本去重)在这个文件里只是文档,机制不在 core 里。
- 写了裁判器:固定 24 个调用覆盖 core 的 8 个公开函数,两侧各起独立子进程,逐叶子比对,把差异分成 additive / text_only / substantive 三个独立标记(而不是一个总判)。
- 关键实验:把数据层钉死(两侧 kb/ 与 clients/ 都软链到线上副本,四个支撑模块两侧本来就字节相同),只让 core 变。结果 14 同 / 5 纯增键 / 5 实质差异。
- 裁判器自检三项:同件对同件 24/24 无差异;把 explain_annotation 的引用切片放宽 1,必须在且只在 explain_annotation 被抓;把 antseg 准入线下调 2,必须被抓。三项全过。

以下是文档原文。

===== 文档一:Wave 0 报告 =====
{report}

===== 机器可读:逐函数清单汇总(已省略逐 unit 明细)=====
{diffsum}

===== 机器可读:代码行/注释行拆分 =====
{codedelta}

===== 机器可读:数据钉死后的 24 调用结论 + 5 个实质差异的全部叶子 =====
{codeonly}

===== 机器可读:裁判器自检 =====
{selftest}

===== 我要你裁的五件事 =====

一、**Wave 0 算不算做完了**。我给的是"逐函数清单 + 一个能自我验伪的裁判器"。在你的标准里这够不够称为"建可信裁判"?不够的缺口是什么——是调用语料覆盖不足、是缺少对分数层的判定、还是裁判器本身缺少某一类验伪?

二、**24 个调用够不够**。我没做覆盖度论证:语料是我按 8 个公开函数各挑几个输入手写的,没有任何"这些输入能代表什么"的证明。请判:(a)这个覆盖度claim我该不该写进报告;(b)如果要论证,最小可行做法是什么;(c)在没论证之前,报告里"14 同 / 5 纯增 / 5 实质"这三个数该怎么措辞才不算过度声明。

三、**"两侧都不能原样采纳"这个结论站不站得住**。我的依据是:仓里独有两处缺陷修复(2026-10-28 的 incumbent 白名单修复、发育轴字面量披露),线上独有七波,并且 `_antseg_guard_split` 两侧都动了且互相不兼容——仓用"激活白名单派生在位者集合",线上用"逐候选按自己所属库的 scope_map 判范围",两者答的是不同问题。我的结论是"这个函数需要新实现,不是二选一"。请判这个结论对不对,以及如果对,新实现的验收该怎么预注册才不变成"事后凑一个两边都过的实现"。

四、**我的报告里有没有硬错**。重点看四处:①裁判器的 PROSE_KEYS 分流是我自己判的(哪些字段算散文、哪些算身份),这是判断不是事实,我写进了代码但可能仍过度;②"仓的公开接口是线上接口的严格超集"这句,我只核了三个函数的 kwargs,另外五个函数签名相同;③发育轴那段,我把它降级成"未走到的代码路径"而不是"线上会把 organoid 静默算成成人",因为盘上唯一的组成基线没有成人档,这个降级对不对;④"identity ratio 0.493"这种把同名函数当分母的算法有没有意义。

五、**如果只能再做一件事**。候选:(a)把参考输出来源链闭合(你标为仍未关闭的第 4 优先);(b)按你上一轮的顺序去做 Wave 1/2(入口与依赖、接口兼容);(c)直接开工 `_antseg_guard_split` 的合并实现并把验收预注册。给一件,并给反证条件(什么新证据会让你改判)。

输出要求:
- 中文,直接给结论,不要复述背景。
- 每条写:裁定 / 依据(引我给的哪个数或哪句话) / 代价 / 反证条件。
- 我上面某条判断错了,直接说错在哪。
- 最后一段红线:现在能对外写什么、不能写什么。"""


def load_key():
    d = yaml.safe_load(open(CFG))
    for p in d["custom_providers"]:
        if "999555999" in str(p.get("base_url", "")) and str(p.get("api_key", "")).startswith("sk-"):
            if "贵" in str(p.get("name", "")):
                return p["api_key"]
    raise SystemExit("no usable key")


def slim_native(path):
    """Native-data run: keep the tally and the per-function counts, drop the leaf detail."""
    d = json.load(open(os.path.join(REPO, path)))
    return {
        "note": "native data on both sides: the repository build reads the repository kb, the "
                "serving build reads the serving kb. Differences here mix code AND data.",
        "n_calls": d["n_calls"],
        "tally": d["tally"],
        "by_function": d["by_function"],
    }


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else \
        os.path.join(REPO, HERE, "astra_wave0_review.md")
    report = open(os.path.join(REPO, REPORT)).read()

    fu = json.load(open(os.path.join(REPO, DIFF)))
    diffsum = {
        "summary": fu["summary"],
        "only_repo": fu["only_repo"],
        "only_live": fu["only_live"],
        "changed": fu["changed"],
        "signature_changed": fu["changed_with_signature_change"],
    }
    codedelta = json.load(open(os.path.join(REPO, CODELTA)))

    co = json.load(open(os.path.join(REPO, CODE_ONLY)))
    codeonly = {
        "note": "data held constant (both kb/ and clients/ symlinked to the serving copies, "
                "sibling modules byte-identical on both sides), only eyekb_core.py varies",
        "n_calls": co["n_calls"],
        "tally": co["tally"],
        "by_function": co["by_function"],
        "rows": [r for r in co["rows"]],
    }
    st = json.load(open(os.path.join(REPO, SELFTEST)))
    native = slim_native(NATIVE)

    prompt = PROMPT.format(
        report=report,
        diffsum=json.dumps(diffsum, ensure_ascii=False, indent=1),
        codedelta=json.dumps(codedelta, ensure_ascii=False, indent=1),
        codeonly=json.dumps(codeonly, ensure_ascii=False, indent=1),
        selftest=json.dumps(st, ensure_ascii=False, indent=1),
    ) + "\n\n===== 附加:同样 24 个调用在原生数据下的汇总(仅 tally,用于对比数据层影响)=====\n" \
        + json.dumps(native, ensure_ascii=False, indent=1)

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
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w").write(msg)
    print("model:", resp.get("model"), "usage:", resp.get("usage"))
    print("chars:", len(msg), "->", out)
    print("---8<---")
    print(msg)


if __name__ == "__main__":
    main()