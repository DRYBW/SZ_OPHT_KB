import csv, collections
d=list(csv.DictReader(open('/mnt/D/EyeKB/plans/coord_20261223/PARA_RETEST/part2_dpanel/scored_d.tsv'),delimiter='\t'))
u={r['unit_id']:r for r in csv.DictReader(open('/mnt/D/EyeKB/plans/coord_20261223/PARA_RETEST/part2_dpanel/dpanel_units_new.tsv'),delimiter='\t')}
e=[r for r in d if r['rank_old']!='0' and not (u[r['unit_id']]['v1_snippet'] or '').strip()]
print("22 empty now:", len(e), collections.Counter(r['final_verdict'] for r in e))
r0=[r for r in d if r['rank_old']=='0']
print("8 r0 now:", collections.Counter(r['final_verdict'] for r in r0))
has70=[r for r in d if r['rank_old']!='0' and (u[r['unit_id']]['v1_snippet'] or '').strip()]
print("70 previously-text:", collections.Counter(r['final_verdict'] for r in has70))
print("changed pmid:", sum(1 for r in d if r['rank_old']!='0' and r['pmid_same_as_v1']=='0'))
h=list(csv.DictReader(open('/mnt/D/EyeKB/plans/coord_20261223/PARA_RETEST/part3_hpanel/scored_h.tsv'),delimiter='\t'))
old=[r for r in h if r['arm']=='old']; new=[r for r in h if r['arm']=='new']
print("old has_para", sum(1 for r in old if r['has_paragraph']=='1'))
print("old verdicts among text:", collections.Counter(r['final_verdict'] for r in old if r['has_paragraph']=='1'))
oldmap={r['unit_id']:r for r in old}
notold=[r for r in new if oldmap[r['unit_id']]['has_paragraph']=='0']
print("units old had no text:", len(notold), collections.Counter(r['final_verdict'] for r in notold))
someold=[r for r in new if oldmap[r['unit_id']]['has_paragraph']=='1']
print("units old had text:", len(someold), collections.Counter(r['final_verdict'] for r in someold))
# H new units Partial details
for r in new:
    if r['final_verdict'] in ('Partial','Direct'):
        print('NEW', r['anon_id'], r['unit_id'], r['gene'], r['cell_type'], r['final_verdict'], r['final_scope'])
    o=oldmap[r['unit_id']]
    if o['final_verdict'] in ('Partial','Direct'):
        print('OLD', o['anon_id'], o['unit_id'], o['gene'], o['cell_type'], o['final_verdict'], o['final_scope'])
# D direct candidates none; D partial units
for r in d:
    if r['final_verdict']=='Partial': print('D Partial', r['unit_id'], r['gene'], r['cell_type'], r['final_scope'], r['v1_final_verdict'])
