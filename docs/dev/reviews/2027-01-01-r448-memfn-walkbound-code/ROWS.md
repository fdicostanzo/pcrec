# ROWS

## Findings

### ROWS-1 — tests/memfn/timing/CLAUDE.md still names the deleted plant p94 (stale reader of the S5994 drop)
CONFIRMED. doc; effort 1 line; blast radius: orientation file only.
`tests/memfn/timing/CLAUDE.md:23` (unchanged by the subject) says r67_census.py has "the plants p92-p94". Unit B (41be30aa4,
"p94 deleted") removed p94, which was S5994's answer plant, from `tests/memfn/timing/r67_census.py`:
`git show 8d8f652e1:tests/memfn/timing/r67_census.py | grep -c p94` = 3, at the SUBJECT 0 (its PLANTS docstring, r67_census.py:32,
names p92 and p93 only). The rest of the S5994/S5998 drop is clean: grep over the SUBJECT tree for `S599[48]`,
`bit_mask_member_lost`, `candidate_as_chain`, `p94`, `wl_bits` (DENYLIST excluded) finds no reader in tests/ci/*shards.tsv,
tests/mech, scripts/, or any population; the other hits are history (walk_loop.md, r67*_report.md, r67rev2_evidence/) or the
records of the drop (walk_bound.md §3.1/§6.4, r69d_rulings.md R-2, memfn/docs/ideas.md:969ff, r69build_evidence/bittest_grep.txt).
Fix: "the plants p92-p93" in tests/memfn/timing/CLAUDE.md:23.

### ROWS-2 — compiler_agnostic_check.py's READERS clause misses a macro wrapper and a pointer to the writer; the design asks for a grep of the NAME
CONFIRMED (synthetic sources through the script's own `check_readers`); maintenance (a check gap, no live escape at the
SUBJECT); effort small (count every code mention of the name, skip only its own definition and prototype); blast radius: D252's
one-writer guarantee.
walk_bound.md §4.1 ("D252's check follows from it (F19)") says READERS lists every call "found by grep of the writer's name" and
that a call from "a row array, a decision or options file, any other function" is red. `check_readers`
(tests/memfn/compiler_agnostic_check.py, the `for m in re.finditer(r"\b%s\s*\(" % WRITER, t)` loop) counts only the name
followed by `(`, and its skip `re.match(r"\s*(#\s*define\b|int\s+%s\s*\()" ...)` drops EVERY `#define` line that names
the writer, not only the writer's own. Repro: `python3 -I ROWS/bin/readers_probe.py <SUBJECT>` (the two real form writers
plus one extra file each). Results:
- `#define EMIT(o) kit_compiler_block(o, ...)` in memfn/src/window_decide.c, used from `decide()`: GREEN (expected red).
- `static const struct row rows[] = { { "walk", kit_compiler_block } };` in window_ren.c, called through `rows[0].w(...)` from
  `decide()`: GREEN (expected red: the design's "a row array").
- controls that do go red: a non-static row array holding a call (RED, found as `?`), a helper in window_find.c (RED), a call
  from src/gen (RED); the script's two in-script READERS controls red at the SUBJECT (run: `d252 readers: 0 problem(s)`, both
  controls "red (1)", checks failed 0).
So the in-script controls are real but both use the call form; the two forms above pass the clause and no control covers them.

### ROWS-3 — the PLACE CLAUSE breaks S5892's REACH: the row is UNREACHED on the clean SUBJECT (a window_find.c row the subject did not re-run)
CONFIRMED; maintenance (a mech row red as UNREACHED, its net, C18's name rule, left unproven at the row); effort 1 line in the
row; blast radius: S5892 (shard 46 of tests/ci/cloud_mech_shards.tsv) in every mech/cloud run from the SUBJECT on.
`tests/mech/sabotages/S5892_wv_pair_names_undefined_macro.sh` (SAB_FILE memfn/src/window_find.c, unchanged by the subject)
REACHes `\d{8}` at `-fmemfn-simd=armv8-a` and prints EXTRA-PAIR when the clean text has `"$(grep -c "^#undef " a.c)" != 1`.
`\d{8}` is a WL site, so unit B's PLACE CLAUSE (wf_loop_define's `kit_out(out, "#undef %s\n", rc->WL)`) adds a second
`#undef` line to the CLEAN text: SUBJECT a.c line 396 `#undef RX_MF1_WV`, line 404 `#undef RX_MF1_WL`.
Repro (the runner's own probe shape, tests/mech/lib/reach_fake.sh `reach_probe_run`; my copy ROWS/bin/reach.sh):
`ROWS/bin/reach.sh tests/mech/sabotages/S5892_wv_pair_names_undefined_macro.sh TREE OUT` prints
SUBJECT `EXTRA-PAIR` -> UNREACHED (expect ONE-PAIR); unitA (cfb49dfdf), b0 (8d8f652e1), base (c51bc6c0a): `ONE-PAIR`, reached.
So the REACH now prints the same EXTRA-PAIR on the clean tree as on the plant: it no longer discriminates (r424 CHECKS-3's
point, re-broken). The subject re-ran the rows it added or moved (§6.4) and R-67's riders, but not the rows whose REACH reads
text the PLACE CLAUSE adds; of the 44 rows whose SAB_FILEn names pffind.c/window_find.c/kit_kb.c (36 with a REACH) and the 48
whose REACH uses `-fmemfn-simd`, S5892 is the ONLY one unreached at the SUBJECT (all other REACHes ok; all 44 anchors 1 of 1).
Fix shape: count the site's walk pair only (`grep -c "^#undef RX_MF[0-9]*_WV$"`), re-run REACH_ONLY=1 S5892 on the SUBJECT
and the plant; the defect class is "a REACH counting a line kind the change adds" (grep `grep -c "^#undef` in tests/mech: 1 site).

### ROWS-4 — simd_floor_check's WL-pair rule has three admission conditions and one control; the "site's walk pair admitted" condition can be deleted with nothing red
CONFIRMED (mutation through the script's own code); maintenance, low; effort: one more WL_PLANTS row (e.g. rename the site's
WV pair's stem in the ON text, the W_PLANTS `_wp_edit` shape); blast radius: the PLACE CLAUSE's lint only.
`wl_pairs` admits a pair when (1) two consecutive inserted lines `#undef NAME` + OFF's `#else` line byte for byte, (2) its
`#endif` directly before the `#undef`, (3) `name[:-2] + 'WV' in walks`. WL_PLANTS holds one control, for (2). Repro
(`ROWS/bin/lintone.py` execs the script's source with one edit, `MUT=...`): deleting (2)'s test
(`if not tcut[:at1].endswith(block):` -> `if False:`) turns the control `NOT rejected []` at x86-64, x86-64-v3, armv8-a, so (2)
IS guarded (R-8 (a) holds; see held). Deleting (3)'s test (`if name[:-2] + 'WV' not in walks:` -> `if False:`) leaves the
SUBJECT green and the control RED: nothing sees (3) go. (1)'s byte-equality is guarded indirectly (a non-equal pair falls to
the generic "inserted" line: my text edit "one-arm define + 1 byte" is RED at all three targets).

## PROBED-AND-HELD

(Held items, under PROBED-AND-HELD; compiles used ~260 of 800, C builds 5 of 300.)
- ANCHORS: all 44 rows whose SAB_FILE/SAB_FILEn names memfn/src/pffind.c, window_find.c or kit_kb.c (grep at the SUBJECT, not
  anchor_map.txt) anchor at exactly SAB_COUNTn, every n, at the SUBJECT (S6075's multi-line SAB_BEFORE2 1 of 1). Coordinator's
  sab_anchors.log, cloud_population.log, reach_arms_selftest.log all rc=0.
- REACH discriminates (run with the runner's own shape: cwd = REACH_TMP, TREE/PCREC set; ROWS/bin/reach.sh):
  S6075 SUBJECT `WL-STOP-LIMIT-D0 WL-STOP-BOUND WL-STOP-LIMIT-D1` / plant `wl-no-stop-limit-d0 wl-no-stop-bound
  wl-no-stop-limit-d1` (all three lines flip); S5992 `WL-LIMIT` / `no-wl-limit`; S5990 SUBJECT and unitA `WL-CONDITION
  PFWALK-CONDITION` / plant:S5990 and plant:S5990_at_A `no-wl-condition no-pfwalk-condition` (one site, both forms, both lines
  flip, at A and at the tip). R-67 riders S5991 S5993 S5995 S5996 S5997 S5999 S6017: each REACH ok at the SUBJECT. All 36
  REACH-bearing rows of the 44, and the 48 rows whose REACH uses -fmemfn-simd: reached at the SUBJECT except S5892 (ROWS-3).
  S6075's two SAB_REACH_POP lines each match 1 line of wrap_shape_check.py (:676, :689).
- DETECTORS red on the built plants (coordinator's shape runs, wrap_shape_check --form walk-loop --every 1): S6075 375 failed,
  the red line `RX_MF1_WL: bound folded: ... R-67's first form` as the row names; S5992 367 (`not the design's literal`,
  `... + rx_mf1_n + 1`); S5990 1152; subject 0.
- S5992 under the mend plants its reason at d = 0 (kit sanity) AND d > 0: ASan (gcc-16 -O2 -fsanitize=address, ans.sh) on
  plant:S5992 `[a-z][QXZ][a-z][a-z]` (d = 1) and `[a-z]{2}[A-Z]` (d = 2): heap-buffer-overflow READ of size 1 in rx__search;
  SUBJECT same patterns 163,003 cases, differ 0, clean.
- S5994/S5998 drop: no stale reader in shard tables, populations, tests/mech, scripts (only the timing CLAUDE.md line, ROWS-1).
- simd_floor_check PLACE CLAUSE (cfb49dfdf..2e68a0b40), its reader run alone (ROWS/bin/lintone.py: the script's own
  read_table/text_legs/wl_pairs over pcrec's emitted OFF/ON): SUBJECT at `\d{8}`, `[a-z][QXZ][a-z][a-z]`, `(?:[.!?])`,
  `\b[\xc7-\xff][A-Z]` (all --no-captures) x {x86-64, x86-64-v3, armv8-a}: WL pair admitted, 0 issues. plant:V1_pair_before_block
  at the same 12 cells: `guard lint: the WL pair of RX_MF1_WL does not stand directly after its block` + the two lines
  `inserted` (3 issues each). R-8 (a)'s control is a real reach: it runs text_legs on the script's own mover text with the pair
  moved ahead of the WT line; RED at every cell as built; with the clause's test deleted it reads `NOT rejected []`, so the run
  goes red. Text edits of the SUBJECT's ON text at `\d{8}`, all three targets: `#undef` dropped RED, one-arm define + 1 byte
  RED, the pair after bracket B's WV pair (R-7 option 1, i.e. before the block) RED.
- plant:V2_place_clause_dropped: C18's text legs are green at `\d{8}` (the clause admits, never demands, a pair); the nets are
  wrap_shape_check's walk-loop witnesses (24 failed = 8 witnesses x 3 vector targets, `a vector level's walk is in force and
  the one-arm WL pair does not stand directly after the block`) and, in C18, the control's host line `no clean mover with a
  WL pair to plant the WL control on` (first_wl empty at every target, by reading). Coordinator's simdfloor_V1 run had not
  landed (log empty) when I finished; my reader-alone run above stands in for it.
- UNPLANTED lines and their nets (no row, by reading + the text probes above): wf_loop_define's WT line (undo-vs-deny of the
  walk-loop form), the non-raise START and d = 0 LIM branches, the gcc arm's `F = 1; break;` tail and params `pa`
  (the design literal rebuilt in wrap_shape_check / WL_BLOCK's own params), the #else arm `o` (WL_ELSE + undo-vs-deny); the
  PLACE CLAUSE (`if (!rc->wv_on)`, simd_open/close, `#undef`, the one-arm call): no mech row (OWED, id main's, per the lint's
  comment), nets as V1/V2 above; kit_compiler_block's two-arm and one-arm format strings: WL_BLOCK regex and o1 == o, C18's
  byte-equality, compiler_agnostic (d)'s arms_of, landwalk §5 for PFWALK (Linux, OWED). Only `cond` has a row (S5990).
- compiler_agnostic_check at the SUBJECT (`--root SUBJECT --pcrec SUBJECT/build/pcrec`): 12 passed 0 failed; sites
  [MF_NEEDS, kit_compiler_block]; writer called from [pf_walk_define, wf_loop_define]; every in-script control red, (d) per form
  (_WL red 3, _PFWALK red 1). READERS catches a non-static row array, a helper function, a src/ caller (synthetic); its gaps are
  ROWS-2.

## End

CRITIC COMPLETE
