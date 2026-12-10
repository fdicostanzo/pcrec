# Review r175b: u2e2b6c (closure check on the r175 fixes, lane u2e2b6fix) — CODE round, DRAFT

- SUBJECT: `lane/u2e2b6fix` = `03f749aaf38ac062180e60098e950d57a192b5e6` (9 commits). BASE: `lane/u2e2b6` `56f0cfb82`
  (reviewed by r175). PRE-STEP tree: `lane/u2e2b5pin` `a98c2cb8c`. Rulings frozen at main `3932fa5d1` (decisions.md /
  plan.md last moved `87d8eeb66`).
- FREEZE DRIFT: main moved to `1af2de485` during the round (plan.md +1 line: the U3 NOTE carrying r175 GENERAL-4 items
  1-7, i.e. ruling 3 executed on main). Settles nothing the subject owns; read as ruling 3's GENERAL-4 half CLOSED.
- Coordinator: crit-u2e2b6c (opus). Round dir `/var/tmp/pcrec-pcrec/scratch/crit-u2e2b6c/` (COMMON.md, kit/, plants/,
  critic files, `review/` copies). Dispositions are PROPOSED; the manager rules.

## Verdict in one paragraph

Every r175 ruling-2 item is CLOSED except one header count (CHECKS-4 PARTLY: S4251's "8 distinct FAIL lines" is 14,
and one RESOLVE line is missing from its list). The one-population fix is real: `edge_read` is marked by the SAME walk
as `dist_accepts` (only the early stop dropped), on the final numbering, remapped by scan-edge, read by the guard, the
fold and the table; the guard runs ahead of the fold. No user pattern reached either `edge_guard` refusal in ~1,500
lever compiles (the 72-shape grid + 110 own shapes, both engines, utf8/ucp, scan-edge on/off), 0 SUBJECT refusals PRE
compiled, and 0 answer diffs vs libpcre2 (22.9M cells grid; r172 population identical per row BASE vs SUBJECT).
ANSWERS-1 was decided from the machine: the zeroed edge cells sit behind dead branches (`\z\w`, `$[ab]`), not
reachable states. The population is LOAD-BEARING and netted: three coordinator plants narrowing it (stale scan-edge
numbering, empty after scan-edge, empty everywhere) are each RED on prodemit with answer cells. Gate 3 is GREEN with
and without the lever; DEFAULT is byte-identical vs BASE and vs PRE over 8,252 rows; ASan+UBSan clean over 62 lever
compiles with an exact-size heap copy proved by a one-byte under-read plant; 180 ASan compiles of the compiler through
both new `pcrec_ctx_fail` sites leak-free. Ready to land after the one-line header fix (or with it carried).

## Lenses as run

| lens | model | question | why chosen | time |
|---|---|---|---|---|
| answers | opus | is the one-population fix (ANSWERS-2/-1/STRUCTURE-2) closed with a real net: edge_read == the fact's population on every machine; can a user pattern reach a guard or a wrong answer under the lever; setjmp memory | emitted C + machine facts + owner directions | ~11 min |
| checks | sonnet | is every ruled check item (CHECKS-1..4, GENERAL-1/-2, STRUCTURE-1, S4300-S4303, gate-3 §4/§7 by reading, ruling 3 rows) closed with a net that can fail | 15 sabotage rows moved; launcher's sizing | ~10 min |

Coordinator jobs: default identity sweeps (SUBJECT vs BASE, SUBJECT vs PRE), lever emitted-C sweep (BASE vs SUBJECT),
r172 population under the lever (both trees, auto + dfa), compile cost, gate 3 (both forms), `make strict`, r161 rep 10,
the ASan exact-size sweep + under-read plant, and plants VSS / VSN / VWN (population narrowing).

## Items (r175 ruling 2 and 3)

| item | verdict | evidence |
|---|---|---|
| ANSWERS-2 | CLOSED | `c$|\Z\w(?<=\nb)$` compiles on SUBJECT (rev-end, auto and dfa; BASE refuses, PRE compiles `unanchored`); mdrv `abc\n` to 7: 356,807 cells diff=0 (coordinator + answers). 72-shape grid: 0 refusals on SUBJECT auto, 0 internal errors either engine, 0 diff. |
| ANSWERS-1 | CLOSED | `c|\z\w+(?<=[^a]b)`, `(?m)(?<=\n[ab])$[ab]+?` compile on SUBJECT (BASE and PRE refuse), 0 diff. Decided from the machine (answers lens, a scratch `--wrap` dump of the reverse machine): the zeroed edge cells (edge > 0) are all read=0 and lie behind the dead `\z\w+` / `$[ab]` branches: unreachable cells, not dropped accepts. |
| STRUCTURE-2 | CLOSED | `edge_guard` runs in `dfa_form_derive` before `fold_edge` (src/gen/emit_dfa.c:14219-14220); guard, fold, table read `f->edge_read`. Residual latent coincidence (tagged cell 1 vs edge cell 1) unreachable today (0 of 169 rev-end artifacts carry both a twin table and the tagged decode): NOTED under FOLD-FAMILY. |
| population identity | HELD | `dist_accepts` (dfa.c:3750, unminimized) and `edge_read` (dfamemo.c:473-477, post-minimize, islands too) come from one walk (`dist_accept_walk`; `read[v]=1` beside `hit |= dr_reads`); minimize is a quotient on accept/adist/edge/twin/views; scan-edge remaps it beside `seedcol` (scanedge.c:873-877), arena copy before the heap scratch (K155); memo bypassed by checker NFAs; `facts.resolves` has one writer. Twins: the edge is read at floor 0 before the switch, never on an unstepped twin. 88 resolves reverse machines dumped, 231 states outside edge_read, every answer right. |
| guard reachability | HELD | 0 `edge_guard` refusals from user patterns (~1,500 compiles); reached only via plants SANE (22/60) and SANN (38/60). |
| setjmp memory | HELD | SAN0 / SANE / SANN (ASan+LSan+UBSan+arena poison), 180 compiles, 0 reports; LSan verified live. No goto, no setjmp added; one guard moved, one new `pcrec_ctx_fail`. Owner quotes verbatim at decisions.md 7592/7594. |
| COORD-1 / gate 3 | CLOSED | Coordinator run on SUBJECT: `LOOK_FLAGS=--harness=product` 13 passed 0 failed; without the lever 12 passed 0 failed. §4: 156 patterns / 166,764 cells, libpcre2 verdict, 0 VM NOTEs; floors resolve-twin=11 reverse-min=11 edge-table=2 primed-forward=41 primed-reverse=3 forward-decode=3 reverse-chain-on-resolves=1 by-class-dist=1; utf8 ucp refusal row PASS. §4 lists equal the design's (checks: four lookbehind/startpos files, 14 reverse-pass members, 14 extra subjects, NSUBJ4 40). §7 classes by the artifact it built (`RX_ENGINE "dfa"` -> libpcre2's nomatch); no VM-only class where the DFA answers. |
| GENERAL-1 | CLOSED | DECLINE cells `(?<!xy)a`/`xya` and `(?<!ab)c`/`abc`; S4301 prodemit RED 7 (both cells `2,3` vs `-`, product_prime.rxt 76/4, ...), header equal; docs say WITNESSED. |
| GENERAL-2 | CLOSED | five DECLINE_REACH rows; S4302 RED exactly those 5; REACH = the `reverse-pass` -> `landing` delta (prints on subject only); checkers.md premise sentence corrected. |
| CHECKS-1 | CLOSED | S4259 `SAB_SUITES="core prodemit"`; prodemit RED on product_value.rxt's anchored block (57/2), core RED 2; header equal; (j) AS BUILT corrected. |
| CHECKS-2 | CLOSED | `(?<!ab)c\b` case + two `> 0` pins (product_check.c:1431-1432, 2051-2069; adist 3, edge-only 4); S4303 RED on exactly that case (pc 832/833). |
| CHECKS-3 | CLOSED | emulated copies: deleted `cover-entry`/`landing`/`pinned` rows and an invented `bogus-site` row each RED; names read from dfa.c, count pinned 9. |
| CHECKS-4 | PARTLY | 10 of 11 headers equal their plant's reds (S3999's SAB_DESC now "compile failure", matches); S4251 does not (CHECKS-A). |
| STRUCTURE-1 | CLOSED | checkers.md:993 says COMPILE instructions, run unchanged. |
| S4300-S4303 | CLOSED | each plant == its edit, red through its own SAB_SUITES, green unplanted, REACH on subject only, header equal. |
| ruling 3 | CLOSED | LANDING-DELETE-OR-PROVE, DECLINE-KIND, FOLD-FAMILY/ONE-DECLINE-TABLE/ONE-LEVER in checkers.md 794-796 with triggers; GENERAL-4 on main `1af2de485` (U3 NOTE, items 1-7). |

## Findings (PROPOSED disposition)

- **CHECKS-A** (checks; CONFIRMED, doc; coordinator recount): `tests/mech/sabotages/S4251_edge_always_folds.sh:9`
  says "prodemit 8 distinct FAIL lines"; the plant gives 16 FAIL lines, 14 distinct, and its list omits the RESOLVE
  line `(?<!ab)c*\z ... carries no rx_reverse_is_accepting_at_edge[`. r175 CHECKS-4's rule (the header list equals
  the plant's actual reds) is not yet met for this row. — FIX-NOW (one comment line; may ride the landing lane).
- **CHECKS-B** (checks; CONFIRMED, check, pre-existing shape): S4231's SAB_REACH prints on both the plant and the
  unplanted subject (it greps the site's text, the plant moves cell values). Its net (prodemit 2 FAIL) is red, so it
  is detected; the REACH cannot discriminate by construction. — NOTED.
- **ANSWERS-note** (answers; CONFIRMED, size, lever-only, not a regression): `c|\z\w+(?<=[^a]b)` under `-e utf8
  --ucp --harness=product` now refuses "pattern too large: 1199096 bytes" (auto and dfa); BASE and PRE refused it with
  the edge internal error; default compiles (VM). The lever's auto route does not decline to the VM on the size cap.
  — NOTED (U3's size-policy prerequisite, plan NOTE `1af2de485`).
- **COORD-2** (coordinator; CONFIRMED, check, informational): no sabotage row plants the scan-edge renumbering of
  `edge_read`, but the net exists: plant VSS (scan-edge keeps the pre-renumbering array) is RED on prodemit
  (product_edge.rxt 183/2 answer cells); VSN (empty after scan-edge) RED 5; VWN (walk marks nothing) RED 16; core
  green on all three (product_check answers from the in-process machines, as designed). — NOTED (a row is optional;
  the population is load-bearing and netted).
- Nits (checks), NOTED: S4259's SAB_REACH_POP names only product_check's case, not the product_value.rxt block its
  prodemit leg relies on; §4's `-ne 156` pins a count, not membership (a swapped member is caught only via the floors).

## Gates (checkers.md "The gate a build lane must pass", re-run as far as a round can)

1. `make strict` on SUBJECT: rc 0 (clean with -Werror -Wshadow). `make test`: owed to the lane's queue jobs 430-434
   (denylisted; not read). Subject-own suites run by checks: prodemit 21/0, core 24/0, product_check 833/0.
2. IDENTITY (default): SUBJECT vs BASE and SUBJECT vs PRE: crafted 48 SAME; look 1,593 SAME + 57 ERR-BOTH; unique
   6,120 SAME + 434 ERR-BOTH; 0 DIFF. Compile `instructions:u` (-r 5, cpu 7) BASE -> SUBJECT on the 8 heavy rows:
   every delta within +-0.006%; alt2000 -0.014%. Lever cost (r161 family): rep 1 +0.24%, rep 2 +0.14%, rep 5 +0.04%
   compile instructions (the full walk), +3 bytes each. `make test-axes`: NOT run by the round.
3. GREEN with and without the lever (above). 3a: run_product_emit.sh on SUBJECT 21 pass / 0 fail.
4. The 51-row state count: inside run_product_emit.sh, green.
5. r161 rep 1/2/5 `RX_ENGINE "dfa"` under the lever; rep 10 falls back to the VM (work budget note); pins in
   product_check (833/0).
6. ATTEMPT `cmp`: not run as its own script; the lever emitted-C sweep BASE vs SUBJECT (look 1,650 + crafted 48) moves
   ONLY edge-table cells (13 DIFF rows, every hunk a 1 -> 0 edge cell on a state outside edge_read), each of the 13
   re-checked vs libpcre2 auto + dfa (283,203 cells each, x300 witness 9,716 cells), 0 diff.
7. Plants: checks lens (15 rows, all detected, anchors rc 0); coordinator VSS/VSN/VWN. `REACH_ONLY` matrix: not run.
8. ASan+UBSan, exact-size heap copy (`kit/mx.sh`): 31 witnesses x {auto, dfa} = 62 lever compiles over `abcd1\n` to
   length 5, 0 reports, 0 diff; the net proved by a planted one-byte under-read (`subject[-1]` in `rx_search`):
   heap-buffer-overflow reported, control clean.
9. COST: above (gate 2); the lane's report table is denylisted, not checked.
- r172 population under the lever, BASE vs SUBJECT, auto and dfa: 165 rows identical per row (cells 9.86M / 9.14M;
  the 37,410 residual both sides = the utf8 mid-character kit artifacts, as r175).

## PROBED-AND-HELD (consolidated)

- answers: 182-pattern grid (r175's 72 + 110 own: X/A/B/L/E incl. `\b`, `\B`, `\G`, `^`, `(?m)$`, nested lookbehinds,
  captures, 25% lookbehind on the higher-priority branch) on basepe/prepe (compile) and subjectpe (mdrv, `abc\n`
  0..6): 1,092 compiles, 0 internal errors, 22,857,468 cells 0 diff, 72 dfa refusals all shared with BASE and PRE.
  15 live-edge `(?<![\s\S]{n})` witnesses x 2: 0 diff. 10 hybrids x scan-edge on/off x 2: 0 diff. utf8/ucp 6 x 2:
  only kit mid-character lines. Lengths 0..7 (ASCII), 0..10 bytes (UTF-8).
- checks: 15 plants == their edits; 22 suite-wrapper runs; every plant detected by its own SAB_SUITES; REACH on
  subject only except S4231 (CHECKS-B).
- coordinator: as listed under Gates.

## By-id completeness

r175 items: ANSWERS-1, -2, STRUCTURE-2, COORD-1, GENERAL-1, -2, CHECKS-1, -2, -3, STRUCTURE-1 CLOSED; CHECKS-4 PARTLY
(CHECKS-A); ruling 3 CLOSED. New: CHECKS-A (FIX-NOW, doc), CHECKS-B, ANSWERS-note, COORD-2, nits (NOTED). No
answer-level or speed-level finding.

## Lessons for the guide

- A population fix gets NARROWING plants as well as the widening one the subject planted (S4300 widened to every
  state): VSS/VSN/VWN showed the narrowed population is caught by answers, which the subject's rows did not show.
- Kit gotcha: an OUTDIR whose path contains `=` (e.g. built from `--engine=dfa`) silently breaks the kit's
  `env ... "$o/mdrv"` call (env reads it as an assignment): name outdirs without `=`.
