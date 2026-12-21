# KB library identity (`library_id`) — rules, resolution order, deprecation window

Card **t_fa9e461c** (KB-Q2-LIBID) · branch `q2-libid-20261221` · design `plans/coord_20261220/Q2_DESIGN.md`
Extended by W5e-1 (card t_706d8f99, branch `w5e1-libreg-20261221`): five repo-side registrations
(lensiris_v11 / holefill_v12 / onfibro_v13 / subtype_v14 / cl56_v15) enter the identity layer
(registry rows 13-17).
Machine-readable list of issued IDs: `docs/KB_LIBRARY_ID_REGISTRY.tsv`.

## Why

Before this wave the eyeKB core used the marker library **file basename** as the library identity in
several lookups (scope registry, scope membership, concept-kind sidecar, ORG gene demote, increment
presence). Renaming one library file therefore silently changed — or erased — a whole guard layer
without any error (measured on the frozen tree, content untouched: `membrane` 143→142,
`antseg_v10` 143→139, `choroid_v16` 143→110 on the 153-group gate). A stable identity must travel
with the library content, not with its path.

## Identity model

1. **Identity = the top-level `library_id` string declared INSIDE the library JSON file**
   (first line after the opening `{`, key order of everything else untouched).
2. **Format**: `eyekb.markers.<semantic_slug>` — lowercase, underscore-separated, **no path,
   no filename, no version number**. (Version belongs to the `version` field; a filename would
   re-encode the very defect this wave removes.)
3. **sha256 is provenance/integrity only — never an identity.** Any legal marker edit changes the
   file sha; making sha the identity would churn identity on every data edit and institutionalise
   the G5 drift problem. Same-sense different-byte files (reformatting, BOM, re-serialisation) must
   not become different libraries.
4. **config key** (`MARKER_LIBS` key such as `membrane`) is a **routing name**, not an identity: a
   library can be routed under another name, and the B-arm tie-break key already uses the config
   key. It keeps its current meaning and is untouched by this wave.

## Immutability rules

- Renaming a file, moving it between directories, or migrating the delivery tree **does not change
  the `library_id`**.
- A legal content edit (adding/removing markers, fixing a panel) **does not change the
  `library_id`** — bump `version` instead.
- A new `library_id` is issued **only when a new lineage starts** (a semantically different library,
  or two generations of the same named lineage must coexist). Retired IDs go to the registry with a
  retirement note and are **never reused**.
- Once published, an ID is immutable. Changing it is a new identity, not a rename.
- A newly registered library **must** declare `library_id` in its own file. "Will add it later" is
  not acceptable: the compat map is a deprecation window, not an identity source.

## Resolution order (`_lib_id_of(path, db)` in `mcp_server/eyekb_core.py`)

1. in-file `library_id` (preferred — travels with the content);
2. compat map `kb/markers/_library_id_compat_map_v1.json` keyed by **basename** — only for the
   deprecation window; each hit writes one `[LIBID-DEPRECATED] ...` line to stderr per basename;
3. `LibraryIdentityError` — fail-loud, never a silent fallback.

## Sidecar v2 (concept-kind) and fail-loud

- `kb/markers/_concept_kind_sidecar_v2.json` is keyed by **`library_id`** (v1 keyed by basename and
  is kept read-only during the compat window). v2 covers **17/17** registered libraries (12 from
  Q2 + the five repo-side registrations lensiris_v11 / holefill_v12 / onfibro_v13 / subtype_v14 /
  cl56_v15 added by W5e-1 card t_706d8f99 — each with an empty block + recorded basis, no
  state_program entry); v1 covered
  9/12 (antseg_v10 / optic_nerve_v12 / choroid_v16 had no block; the v1-only orphan
  `markers_v8_dev_retina.json` is not a `MARKER_LIBS` path and is not in v2).
- With the state guard ON (default), a missing / unreadable sidecar file, or a loaded library with
  no v2 block, raises **`LibraryIdentityError`** listing the missing ids. The old fail-soft
  ("degrade to no filtering") behaviour is gone.
- With `EYEKB_STATE_GUARD=0` the sidecar is not read and nothing is enforced — the OFF branch is
  unchanged.
- Pre-flight before any fail-loud release: `python3 scripts/preflight_lib_check.py` (exit 0 only if
  17/17 identity resolvable, 17/17 v2 blocks, default-`all` missing = 0).

## Deprecation window (compat map)

- `kb/markers/_library_id_compat_map_v1.json` maps basename → `library_id` for files that declare
  no `library_id` yet.
- **Cutoff wave W5f**: delete the compat map file. At that point a library without `library_id`
  fails loudly; no extra switch is needed — removing the map *is* the cutoff mechanism.
- New libraries registered from this wave on must ship `library_id` (no new compat entries).

## Adding a new marker library (checklist)

1. choose the ID (semantic slug; check `docs/KB_LIBRARY_ID_REGISTRY.tsv` for collisions);
2. insert ` "library_id": "eyekb.markers.<slug>",` as the first line after `{` in the library JSON;
3. add a block keyed by that ID in `kb/markers/_concept_kind_sidecar_v2.json`;
4. add a row to `docs/KB_LIBRARY_ID_REGISTRY.tsv` and to `docs/W3_PIPELINE_REGISTRY.tsv`;
5. run `python3 scripts/preflight_lib_check.py` — must print `"verdict": "PASS"`;
6. do **not** add a compat-map entry for a new library.

## Scope note

The response display fields that historically printed a library basename
(`antseg_guard.library`, `gene_evidence_out_of_scope[].library`, provenance `library` paths) keep
their existing strings on purpose (byte compatibility). Unifying those to `library_id` would be a
response-schema change and needs its own pre-registration.
