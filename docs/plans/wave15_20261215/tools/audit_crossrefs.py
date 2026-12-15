#!/usr/bin/env python3
"""Cross-reference audit of the v3.10 preregistration text against itself and against the tools.

Checks, in order:
  1. every `§a.b(.c)` reference resolves to a heading that exists in this file;
  2. every bare `fact N` / `facts {N, M}` number is a registered fact id;
  3. every synthetic-case label in the §9.3 table appears in the decision suite, and every T3x-yy label in the suite appears in the table (neither may exist only on one side);
  4. the test counts quoted in the text match an actual run of the suites.

Read-only: it opens files for reading and runs the suites, nothing else.
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "PREREG_WAVE15A_v3_13.md"
text = DOC.read_text()
lines = text.splitlines()
problems = []

# -- 1. section references ------------------------------------------------------------------
heads = set()
for ln in lines:
    m = re.match(r"^#{2,4}\s+(\d+(?:\.\d+){0,2})[.\s]", ln.strip())
    if m:
        heads.add(m.group(1))
    m = re.match(r"^#{2,4}\s+§?(\d+(?:\.\d+){0,2})\b", ln.strip())
    if m:
        heads.add(m.group(1))

refs = set(re.findall(r"§(\d+(?:\.\d+){0,2})", text))
missing = sorted(r for r in refs if r not in heads)
# A reference to a section number that also legitimately names something else (an annex item, a
# measured line in a cited file) is allowed only if it is listed here with a reason.
ALLOWED_MISSING = {
    "11.1": "§11.1 of the v3.6 review — the text says so at the citation site",
    "14.3": "§14.3 of the v3 review — the text says so at the citation site",
    "8.1": "§8.1 of the v3.12 review — the text says so at the citation site",
}
for r in missing:
    if r not in ALLOWED_MISSING:
        problems.append(f"§{r}: referenced but no heading with that number")

# -- 2. fact ids ----------------------------------------------------------------------------
sys.path.insert(0, str(ROOT / "dist" / "observer"))
import decide as D  # noqa: E402

ids = set(D.FACT_IDS.values())
bad = set()
for m in re.finditer(r"\bfacts?\s*\{([0-9,\s]+)\}", text):
    for n in re.split(r"[,\s]+", m.group(1).strip()):
        if n and int(n) not in ids:
            bad.add(int(n))
for m in re.finditer(r"\bfact\s+(\d+)", text):
    if int(m.group(1)) not in ids:
        bad.add(int(m.group(1)))
for n in sorted(bad):
    problems.append(f"fact {n}: cited but not a registered fact id")

# -- 3. case labels on both sides -----------------------------------------------------------
# A label in the first cell of any row, including rows that carry a leading ordinal (`| 6 / T36-10 |`).
table = set()
for ln in lines:
    cells = [c.strip() for c in ln.split("|")]
    if len(cells) < 3:
        continue
    for m in re.findall(r"(T3\d+-(?:\d+[a-z]?|[A-Z]+))", " ".join(cells[1:2])):
        table.add(m)
suite = (ROOT / "dist" / "observer" / "test_decide_synthetic.py").read_text()
in_suite = set(re.findall(r'"(T3\d+-(?:\d+[a-z]?|[A-Z]+))', suite))

# Documented exceptions, each with the place in the text that says so.
NOT_PER_RUN = {"T36-15", "T36-16", "T36-17", "T37-10", "T37-11"}   # §9.3 "deliberately not per-run"
# Property-invariance assertions, registered by the §9.3 prose ("the naming metadata must be inert",
# "the layer distinction ..."), not as per-run rows. They test one property over several states, so a
# row each would be misleading; listed here so the label-coverage check stays exact.
PROPERTY_ASSERTIONS = {"T38-LAYER", "T38-VALID", "T39-NAME", "T310-SUBORDER"}
for lab in sorted(table - in_suite):
    if lab not in NOT_PER_RUN:
        problems.append(f"{lab}: registered in the table but not asserted in the suite")
for lab in sorted(in_suite - table):
    # §9.3 states that the suite carries extra sub-assertions labelled with a b/c suffix and that the
    # table does not enumerate them. That licence covers the suffix, not a bare new case number.
    if re.search(r"[bc]$", lab):
        continue
    if lab in PROPERTY_ASSERTIONS:
        continue
    problems.append(f"{lab}: asserted in the suite but not registered in the table")

# -- 4. quoted counts -----------------------------------------------------------------------
runs = {}
for name, cmd in (("decide", ["python3", "dist/observer/test_decide_synthetic.py"]),
                  ("observer", ["python3", "dist/observer/test_observer_synthetic.py"]),
                  ("canonicalise", ["python3", "dist/observer/test_canonicalise_synthetic.py"]),
                  ("extract", ["python3", "tools/test_extract_synthetic.py"])):
    p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    if p.returncode != 0:
        problems.append(f"{name} suite exits {p.returncode}")
    runs[name] = p.stdout

n_decide = runs["decide"].count("\nPASS ")
for m in re.finditer(r"\b(\d{2,3})\s+(?:decision-table\s+)?assertions", text):
    if m.group(1) not in (str(n_decide),):
        problems.append(f"text quotes {m.group(1)} assertions; the suite has {n_decide}")

print(f"sections referenced: {len(refs)}   headings: {len(heads)}")
print(f"case labels: table {len(table)}  suite {len(in_suite)}")
print(f"decide assertions: {n_decide}")
print()
if problems:
    print(f"{len(problems)} PROBLEM(S)")
    for p in problems:
        print("  " + p)
    sys.exit(1)
print("CROSS-REFERENCE AUDIT CLEAN")