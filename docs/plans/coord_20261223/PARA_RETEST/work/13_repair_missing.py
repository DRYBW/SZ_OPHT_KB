#!/usr/bin/env python3
"""Repair helper: re-ask a reviewer for any anon_id without a parsed record (max_tokens 1200)."""
import json
import sys
import time
from pathlib import Path

OUT = Path("/mnt/D/EyeKB/plans/coord_20261223/PARA_RETEST")
V1 = Path("/mnt/D/EyeKB/plans/coord_20261221/PARA_EVIDENCE_AUDIT_M1_20261221")
sys.path.insert(0, str(OUT / "work"))
import reviewlib as RL  # noqa: E402


def repair(items_path, out_path, reviewer, model, tag):
    items = {json.loads(l)["anon_id"]: json.loads(l)
             for l in open(items_path, encoding="utf-8")}
    done = RL.load_done(out_path)
    missing = [a for a in items if a not in done]
    print(tag, "missing", len(missing), missing[:6], flush=True)
    if not missing:
        return
    tpl = open(V1 / "PROMPT_REVIEW_v1.0.txt", encoding="utf-8").read()
    if tag == "ceiling":
        tpl = None
        tpl_ceiling = open(OUT / "PROMPT_CEILING_v1.0.txt", encoding="utf-8").read()
        cands = json.load(open(OUT / "part1_ceiling/ceiling_candidates.json"))
        subset = {r["anon_id"]: r for r in __import__("csv").DictReader(
            open(OUT / "part1_ceiling/diag_subset_25.tsv", encoding="utf-8"), delimiter="\t")}
        from importlib import util
        spec = util.spec_from_file_location("rce", OUT / "work/07_review_ceiling.py")
    f = open(out_path, "a", encoding="utf-8")
    for a in missing:
        it = items[a]
        if tag == "ceiling":
            c = cands[a]
            passages = "\n\n".join(
                f"{p['label']} [section: {p.get('section') or '(no section)'}]\n{p['text'].strip()}"
                for p in c["passages"])
            prompt = (tpl_ceiling.replace("{claim_text}", it["claim_text"])
                      .replace("{cell_type}", it["cell_type"]).replace("{gene}", it["gene"])
                      .replace("{tissue}", it["tissue"]).replace("{stage}", it["stage"])
                      .replace("{pmid}", it["pmid"]).replace("{journal}", it.get("journal") or "-")
                      .replace("{year}", it.get("year") or "-").replace("{passages}", passages))
        else:
            prompt = RL.prompt_for_item(it, tpl)
        res = RL.ask("LLM_CHANNEL", model, prompt, max_tokens=1200)
        rec = {"anon_id": a, "reviewer": reviewer, "provider": "LLM_CHANNEL", "model": model,
               "ts": time.strftime("%Y-%m-%dT%H:%M:%S"), "repair": True, **res}
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        f.flush()
        print("repair", a, (res.get("parsed") or {}).get("verdict"), "attempts", res["attempts"])
    f.close()


if __name__ == "__main__":
    items_path, out_path, reviewer, model, tag = sys.argv[1:6]
    repair(items_path, out_path, reviewer, model, tag)
