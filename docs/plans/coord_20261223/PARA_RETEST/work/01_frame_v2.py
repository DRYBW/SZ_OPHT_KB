#!/usr/bin/env python3
"""KB-PARA-RETEST step 01: rebuild the claim frame and the (claim x returned-rank) unit frame
under the POST-fix (P-3/P-1/P-2, repo edd9582) release, using the same frozen frame rules as the
v1.0 audit (F-1..F-6 in PROTOCOL_PARA_EVIDENCE_AUDIT_v1.0.md):

  F-1 entries  = active default marker libraries of the deployed core (_load_marker_dbs("all"))
                 + developmental panel lib (_load_marker_dbs("retina_dev")) -> tissue mapped.
  F-2 claim    = (entry, gene) for gene in the entry's stored top-5 panel (stored order).
  F-3 paragraph= citation returned by explain_annotation(C, tissue=T, top_k=5), entry matched by library.
  F-4 candidate_rank = position of C in query_marker(genes=[G], tissue=T) celltype_ranking.
  F-5 availability (mechanical, per claim, from the returned citations): #citations listing G in
      genes_in_text >=2 adequate / 1 little / 0 none.
  F-6 no evidence: entry not in registry (found=False) -> 0 citations -> one unit rank 0.

Writes: part3_hpanel/frame_claims_v2.tsv, part3_hpanel/units_frame_v2.tsv,
        part3_hpanel/evidence_explain_new.json
"""
import csv
import json
import sys
import time

from pathlib import Path

OUT = Path("/mnt/D/EyeKB/plans/coord_20261223/PARA_RETEST")
HP = OUT / "part3_hpanel"
sys.path.insert(0, "/mnt/D/EyeKB/mcp_server")
import eyekb_core as core  # noqa: E402

TISSUE_BY_LIB = {
    "retina": "retina", "retina_interneuron": "retina", "retina_v6": "retina",
    "retina_dev": "retina",
    "membrane": "fibrovascular_membrane", "onfibro_v13": "fibrovascular_membrane",
    "optic_nerve_v12": "optic_nerve", "choroid_v16": "choroid",
}
ANTSEG_KEYS = [("lens", "lens"), ("cornea", "cornea"), ("conj", "conjunctiva"),
               ("conjunctiv", "conjunctiva"), ("ciliary", "ciliary_body"),
               ("iris", "iris"), ("trabec", "trabecular_meshwork")]
CLASS_MAP = {"Astro": "Astrocyte", "Micro": "Microglia", "Microglia": "Microglia", "MG": "MG",
             "oligodendrocyte": "Oligodendrocyte",
             "oligodendrocyte precursor cell": "Oligodendrocyte_precursor_cell",
             "microglial cell": "Microglia"}


def tissue_of(lib, ct, db):
    if lib in TISSUE_BY_LIB:
        return TISSUE_BY_LIB[lib]
    if lib == "antseg_v10":
        for e in (db.get("entries") or []):
            if e.get("class_name") == ct:
                t = " ".join(e.get("tissue") or []).lower()
                for k, tok in ANTSEG_KEYS:
                    if k in t:
                        return tok
        low = ct.lower()
        for k, tok in ANTSEG_KEYS:
            if k in low:
                return tok
    return ""


def baseline_pct(tissue):
    import os
    p = f"/mnt/D/EyeKB/kb/baselines/{tissue}.json"
    if not os.path.isfile(p):
        return {}
    try:
        d = json.load(open(p))
    except Exception:
        return {}
    dl = d.get("donor_level_main")
    if not isinstance(dl, dict):
        return {}
    return {k: (v or {}).get("median_pct") for k, v in dl.items()}


def main():
    t0 = time.time()
    dbs = core._load_marker_dbs("all") + core._load_marker_dbs("retina_dev")
    print("libraries:", [(n, len(d.get("markers", {}))) for n, p, d in dbs], flush=True)
    baseline_cache = {}
    units, claims_rows, ev = [], [], {}
    cid = 0
    for lib, path, db in dbs:
        marks = db.get("markers") or {}
        for ct, gs in marks.items():
            if not gs:
                continue
            T = tissue_of(lib, ct, db)
            if not T:
                continue
            S = "fetal_developing" if lib == "retina_dev" else "adult"
            panel = [str(g).upper() for g in gs[:5]]
            resp = core.explain_annotation(ct, tissue=T, top_k=5)
            ent = None
            if resp.get("found"):
                for e in resp.get("entries", []):
                    if e.get("library") == lib:
                        ent = e
                        break
                if ent is None and len(resp.get("entries", [])) == 1:
                    ent = resp["entries"][0]
            cites = (ent or {}).get("citations", [])
            ev[f"{lib}|{ct}|{T}|{S}"] = {
                "found": bool(resp.get("found")), "matched_by": resp.get("matched_by"),
                "n_matches": resp.get("n_matches"), "entry_matched": (ent or {}).get("entry_id"),
                "n_citations_returned": len(cites),
                "n_empty_snippets": sum(1 for c in cites if not (c.get("snippet") or "")),
                "citations": [{k: c.get(k) for k in ("pmid", "title", "journal", "year", "tissues",
                                                      "gene_match", "genes_in_text", "relevance",
                                                      "evidence_locator", "evidence_source",
                                                      "snippet")} for c in cites],
            }
            if not baseline_cache.get(T):
                baseline_cache[T] = baseline_pct(T)
            bl = baseline_cache[T]
            for g in panel:
                cid += 1
                nc = len(cites)
                n_g = sum(1 for x in cites if g in [str(z).upper() for z in (x.get("genes_in_text") or [])])
                avail = "adequate" if n_g >= 2 else ("little" if n_g == 1 else "none")
                q = core.query_marker(genes=[g], tissue=T)
                order = [x.get("cell_type") for x in (q.get("celltype_ranking") or [])]
                pos = None
                for i, x in enumerate(order, 1):
                    if x == ct or x == f"{lib}::{ct}":
                        pos = i
                        break
                bcls = CLASS_MAP.get(ct, ct)
                pct = bl.get(bcls)
                if pct is None:
                    for k2, v2 in bl.items():
                        if k2.lower().replace("_", " ") == bcls.lower().replace("_", " ") or k2.lower() == bcls.lower():
                            pct = v2
                            break
                rarity = "common" if (pct is not None and pct >= 1.0) else "rare"
                cidstr = f"PER2-{cid:04d}"
                claim_text = (f"In {T}, {g} is a marker gene of {ct}"
                              + (" (developmental / fetal stage)" if S == "fetal_developing" else " (adult)"))
                claims_rows.append({
                    "claim_id": cidstr, "library": lib, "cell_type": ct, "tissue": T, "stage": S,
                    "gene": g, "panel": ";".join(panel), "panel_size": len(gs),
                    "candidate_rank": (pos if pos is not None else "none"), "n_ranking": len(order),
                    "n_citations_entry": nc, "n_cit_gene": n_g, "availability": avail,
                    "baseline_pct": (pct if pct is not None else ""), "rarity": rarity,
                    "claim_text": claim_text,
                })
                base_attr = {k: claims_rows[-1][k] for k in
                             ("claim_id", "library", "cell_type", "tissue", "stage", "gene", "panel",
                              "panel_size", "candidate_rank", "baseline_pct", "rarity", "claim_text")}
                for r in range(1, nc + 1):
                    cit = cites[r - 1]
                    gset = [str(z).upper() for z in (cit.get("genes_in_text") or [])]
                    units.append({**base_attr,
                                  "unit_id": f"{cidstr}@r{r}", "rank": r, "n_citations_entry": nc,
                                  "n_cit_gene": n_g, "availability": avail,
                                  "cit_gene_match": int(bool(cit.get("gene_match"))),
                                  "cit_gene_in_text": int(g in gset),
                                  "pmid": cit.get("pmid", ""), "title": cit.get("title", ""),
                                  "journal": cit.get("journal", ""), "year": cit.get("year", ""),
                                  "tissues_cit": cit.get("tissues", ""), "relevance": cit.get("relevance", ""),
                                  "evidence_locator": cit.get("evidence_locator", "") or "",
                                  "evidence_source": cit.get("evidence_source", "") or "",
                                  "snippet": (cit.get("snippet") or "").replace("\t", " ").replace("\n", " ")})
                if nc == 0:
                    units.append({**base_attr,
                                  "unit_id": f"{cidstr}@r0", "rank": 0, "n_citations_entry": 0,
                                  "n_cit_gene": 0, "availability": "none", "cit_gene_match": 0,
                                  "cit_gene_in_text": 0, "pmid": "", "title": "", "journal": "",
                                  "year": "", "tissues_cit": "", "relevance": "",
                                  "evidence_locator": "", "evidence_source": "", "snippet": ""})
            print(f"[{lib}] {ct}: T={T} S={S} panel={panel} found={resp.get('found')} cites={len(cites)} "
                  f"elapsed {time.time()-t0:.0f}s", flush=True)

    def write_tsv(path, rows):
        cols = list(rows[0].keys())
        with open(path, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=cols, delimiter="\t", quoting=csv.QUOTE_MINIMAL,
                               lineterminator="\n")
            w.writeheader()
            for r in rows:
                w.writerow({k: str(r.get(k, "")).replace("\t", " ").replace("\n", " ") for k in cols})

    write_tsv(HP / "frame_claims_v2.tsv", claims_rows)
    write_tsv(HP / "units_frame_v2.tsv", units)
    (HP / "evidence_explain_new.json").write_text(json.dumps(ev, ensure_ascii=False, indent=1) + "\n")
    print("entries:", len(ev), "claims:", len(claims_rows), "units:", len(units),
          "elapsed", round(time.time() - t0, 1), flush=True)


if __name__ == "__main__":
    main()
