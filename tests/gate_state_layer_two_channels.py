#!/usr/bin/env python
"""Gate: the two-layer state surface and its cross-species symbol bridge.

Two capabilities are checked here, both of which are easy to break silently.

  A. TWO INPUT CHANNELS
     annotate_two_layer accepts `genes` (identity ranking) and `state_genes` (panel
     detection) as separate inputs. With one shared list the state layer is starved,
     because identity markers are a poor detection set. Three properties are pinned:
       A1  state_genes=None is exactly the old behaviour (falls back to genes)
       A2  supplying state_genes changes the state layer but never the identity call
       A3  input_channels reports which list each layer actually saw

  B. HUMAN-MOUSE SYMBOL BRIDGE
     Panel genes are human HGNC symbols. A bare case-insensitive comparison is right
     for one-to-one orthologs and silently reaches a DIFFERENT gene for camel-case
     collisions. Pinned:
       B1  mouse Gbp4 -> human GBP6, never GBP4
       B2  mouse Gbp3 -> both GBP4 and GBP7 (one-to-many is kept, not truncated)
       B3  human / rat / unspecified species carry no ortholog_bridge key at all,
           which is the machine-readable form of "that path is unchanged"
       B4  unresolvable symbols pass through instead of disappearing

Run:  python tests/gate_state_layer_two_channels.py
Exit 0 only when every assertion holds.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'mcp_server'))

import eyekb_states as st  # noqa: E402

fails = []


def ok(cond, label, detail=''):
    print(('  PASS  ' if cond else '  FAIL  ') + label + (('  ' + detail) if detail else ''))
    if not cond:
        fails.append(label)


IDENTITY_GENES = ['RPE65', 'BEST1', 'TYR', 'PMEL', 'DCT', 'MLANA', 'SILV', 'GPNMB']
STATE_GENES = ['CFH', 'C3', 'CFI', 'CFB', 'CFD', 'C5', 'VEGFA', 'HIF1A', 'DDIT3', 'ATF4']
BASE = dict(tissue='retina', identity='RPE', disease='AMD')

print('== A. two input channels ==')
shared = st.annotate_two_layer(genes=IDENTITY_GENES, species='human', **BASE)
separate = st.annotate_two_layer(genes=IDENTITY_GENES, state_genes=STATE_GENES,
                                 species='human', **BASE)

ok(shared['input_channels']['mode'] == 'shared', 'no state_genes -> mode=shared')
ok(separate['input_channels']['mode'] == 'separate', 'state_genes given -> mode=separate')
ok(shared['input_channels']['state_channel_genes'] == len(IDENTITY_GENES),
   'A1 fallback: state channel saw exactly the identity list',
   str(shared['input_channels']['state_channel_genes']))
ok(separate['input_channels']['state_channel_genes'] == len(STATE_GENES),
   'A3 state channel saw the dedicated list',
   str(separate['input_channels']['state_channel_genes']))
ok(shared['cell_type'] == separate['cell_type'],
   'A2 identity call identical across the two modes',
   '%r vs %r' % (shared['cell_type'], separate['cell_type']))
ok(json.dumps(shared['identity'], sort_keys=True) == json.dumps(separate['identity'], sort_keys=True),
   'A2 identity block byte-identical across the two modes')

print('== B. human-mouse symbol bridge ==')
need = ('_ortholog_mouse_to_human', '_is_mouse_input', '_expand_mouse_state_genes')
missing = [n for n in need if not hasattr(st, n)]
if missing:
    ok(False, 'bridge API present in the module', 'missing ' + ', '.join(missing))
else:
    ok(True, 'bridge API present in the module')
    ok(st._is_mouse_input('mouse') and st._is_mouse_input('Mus musculus') and st._is_mouse_input('mm'),
       'mouse species spellings recognised')
    ok(not st._is_mouse_input('rat') and not st._is_mouse_input('human') and not st._is_mouse_input(''),
       'non-mouse species are not treated as mouse')
    g4, _ = st._expand_mouse_state_genes(['Gbp4'])
    ok(g4 == ['GBP6'], 'B1 mouse Gbp4 -> GBP6', str(g4))
    ok('GBP4' not in g4, 'B1 mouse Gbp4 never reaches GBP4')
    g3, _ = st._expand_mouse_state_genes(['Gbp3'])
    ok(set(g3) == {'GBP4', 'GBP7'}, 'B2 mouse Gbp3 -> GBP4 + GBP7', str(g3))
    unk, _ = st._expand_mouse_state_genes(['ARMS2', 'NotARealGeneXYZ'])
    ok(unk == ['ARMS2', 'NotARealGeneXYZ'], 'B4 unresolvable symbols pass through', str(unk))

    for species in ('human', 'rat', ''):
        r = st.annotate_two_layer(genes=IDENTITY_GENES, state_genes=STATE_GENES,
                                  species=species, **BASE)
        ic = r.get('input_channels') or {}
        ok('ortholog_bridge' not in ic,
           'B3 species=%r carries no ortholog_bridge key' % species)
    mouse = st.annotate_two_layer(genes=['Rpe65', 'Best1'], state_genes=['Cfh', 'C3', 'Gbp4'],
                                  species='mouse', **BASE)
    bridge = (mouse.get('input_channels') or {}).get('ortholog_bridge')
    ok(isinstance(bridge, dict), 'mouse call emits its ortholog_bridge audit block')
    if isinstance(bridge, dict):
        ok('MGI' in str(bridge.get('bridge', '')), 'bridge names its source (MGI)')
        ok(bridge.get('genes_in') == 3, 'bridge reports how many symbols it took in',
           json.dumps(bridge, ensure_ascii=False))

print('== C. layer separation invariants ==')
abstained = st.annotate_two_layer(genes=['NOTAGENE1', 'NOTAGENE2'], species='human',
                                  disease='AMD', identity='')
ok(abstained['disease_state']['status'] in ('NO_IDENTITY', 'IDENTITY_ABSTAINED'),
   'no identity -> no state layer', abstained['disease_state']['status'])
ok(abstained['cell_type'] is None or abstained['disease_state']['status'] == 'NO_IDENTITY',
   'state layer never invents an identity')
unknown = st.annotate_two_layer(genes=IDENTITY_GENES, species='human', tissue='retina',
                                identity='RPE', disease='NOT_A_DISEASE')
ok(unknown['disease_state']['status'] == 'UNKNOWN_DISEASE',
   'unresolved disease fails closed', unknown['disease_state']['status'])

print()
if fails:
    print('VERDICT: FAIL — %d assertion(s): %s' % (len(fails), '; '.join(fails)))
    sys.exit(1)
print('VERDICT: PASS — two channels independent, bridge wired, layer separation holds')
sys.exit(0)