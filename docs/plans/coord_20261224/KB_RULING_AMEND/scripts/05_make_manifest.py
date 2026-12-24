#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""KB-RULING-AMEND · 生成 MANIFEST.sha256（排除 MANIFEST.sha256 自身）.

Run LAST (after every other deliverable is final). Two-space canonical format so
`sha256sum -c MANIFEST.sha256` works from the KB_RULING_AMEND directory.
"""
import hashlib, os

ROOT = '/mnt/D/EyeKB/plans/coord_20261224/KB_RULING_AMEND'
EXCLUDE = {'MANIFEST.sha256'}

rows = []
for dp, dn, fn in os.walk(ROOT):
    dn[:] = [d for d in dn if d != '__pycache__']
    for f in sorted(fn):
        p = os.path.join(dp, f)
        rel = os.path.relpath(p, ROOT)
        if rel in EXCLUDE:
            continue
        h = hashlib.sha256()
        with open(p, 'rb') as fh:
            for blk in iter(lambda: fh.read(1 << 20), b''):
                h.update(blk)
        rows.append((h.hexdigest(), rel, os.path.getsize(p)))

rows.sort(key=lambda x: x[1])
out = os.path.join(ROOT, 'MANIFEST.sha256')
with open(out, 'w', encoding='utf-8') as fh:
    for sha, rel, sz in rows:
        fh.write('%s  %s\n' % (sha, rel))
print('manifest entries:', len(rows))
for sha, rel, sz in rows:
    print(sha[:12], sz, rel)
