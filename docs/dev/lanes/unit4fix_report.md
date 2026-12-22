# unit4fix — review r258's ruled fixes on [FLIP-LOSSES] unit 4 ((b)1)

Lane unit4fix (opus), branch `lane/unit4fix` cut from `lane/unit4` @ 4270f6a56. Review:
docs/dev/reviews/2026-12-20-r258-flipcand-unit4.md, its "Manager's rulings" (quoted, not re-decided).
Rulings file: R1 (correctness runs to the cloud) applied.

## Summary

- F1 (the answer finding) FIXED: a full line stack now ENDS the line where it stands (`LcLine.full`), never
  drops the pushed item. Premise reproduced first: the 49-level witness answered `2 52` in libpcre2 and END 0 in
  pcrec's default engine on 4270f6a56; after the fix n = 40/47/48/49/50/55/60 AGREE on both engines. The ruled
  sabotage S4715 (restores the drop) reds the new `landctx_answers.rxt` rows (49/55-level nests, both engines)
  and the fixture `+cut39`. F12 rides it (one scratch per compile: 224-byte literal max RSS 44.0 MB, deny 43.6 MB).
- F2: the three extra omissions are now listed `unplaced:in-lookaround` / `unplaced:zero-width-repeat`
  (fact + renderer + spec ¶8d/¶8e + design "STAGED IN (b)1"), fixtures pin the three design witnesses;
  PLAN row [LC-PLACE-STAGED] filed with the ruled trigger.
- F3-F11 per the rulings (design/spec text, sabotage rows named for what they plant, five F6 witnesses in
  the corpus, S3048's reach re-aimed, floors = populations, d3 provenance, registry.md §6¶2 STATEMENT deny
  kind, abi-changelog/tuning hunks).
- F13-F21: `docs/dev/lanes/unit4_evidence/timing.py` rewritten; it computes the COMPARISON VERDICT itself.
- Corpus identity sweep (6,250 patterns x {byte,utf8} x {auto,vm} = 25,000 cells, unit 4 base vs this
  branch): code movers 0, facts movers 0 (all rows but `lookbehind_descs`), `lookbehind_descs` movers 100,
  every one a staged reason (84 `in-lookaround`, 16 `zero-width-repeat`) over 25 patterns.
- R1: the five sections red on unit 4's own make test were triaged; all five are stale pins or a check
  that did not know the kit's designed P4 decline (none an answer regression); fixed here (Checks).

## Fix by finding

- F1 FIXED — `lc_push` at `LC_STACK` sets `l->full`; `lc_line_run` ends the line there (left: `map.end = dist`).
  Comment, `tests/registry/limits_check.sh` allowlist text corrected. Witnesses in `landctx_answers.rxt`
  (48/49/55 levels, a 49-level VM block, the 50-deep soundpc nest, both engines, libpcre2 expectations via
  p2gen) + two fixtures (48: `8:...+cut40`, 49: `empty`). Sabotage S4715 (facts, harness) validated.
- F2 FIXED + PLAN filed — `LbAt {neg, opt, look, zrep}`; new reasons `in-lookaround`, `zero-width-repeat`;
  fixtures pin `(?=(?<=ab)c)cd`, `(?<=(?<=a)b)cd`, `(?:(?<=ab))+cd` (fact and landmark_ctx); `{2}` stays placed.
  PLAN [LC-PLACE-STAGED] (trigger: H6 timing shows a nested-lookbehind cell UNDECIDED/LOSE, or a bench cell of that shape).
- F3 FIXED (design text) — the built value stands; flipcand_design.md "THE ZERO-VS-UNIT SPLIT" documents that a
  width-0 body under a repeat is the exact unit while a zero node is not exact (probes `(?<=\ba)c`, `(?:\b){0,2}a`).
- F4 FIXED — S4700/S4701/S4707 re-described as fact-listing rows (LC never reads them); the design's LC-side rows
  marked STRUCTURAL in the sabotage section. S4701 renamed `S4701_lbdesc_optional_placed.sh`.
- F5 FIXED — S4709 described as the label row it is; design LC IS NOT STATED (i) softened to the witness.
- F6 FIXED — five witnesses in `landctx_answers.rxt`; `lc-wall-read-through` bound at fact level by the
  `(ab)(?i:\1)dq` fixture.
- F7 FIXED — S3048 SAB_REACH greps `memchr(subject + ha, 74` (present on the clean build; prints on plant only through its site).
- F8 FIXED — S4710 renamed `lc-statement-dropped`; design records `lc-core-off` as UNPLANTED.
- F9 FIXED — fixture floors = populations (30/22); d3 provenance names its build (regen_pins).
- F10 FIXED, option (a) — registry.md §6¶2 STATEMENT deny kind (cli_flag exception), spec hunk in the same commit.
- F11 (a)-(d) FIXED, (e) first half FIXED (term_set's comment back above its prototype); (e) second half NOTED.
- F12 FIXED (rides F1) — `LcScratch` allocated once per `pcrec_landmark_ctx`.
- F13 FIXED — the V-line is computed (INCOMPLETE > V1 INVALID > V2 OWNER > V3 PASS > V4 STOP); per-mover arm-A identity
  (`--harness=no-landmark-ctx`) and the V1 one-axis diff check (every changed B line reads a context byte).
- F14 FIXED — an empty judged regime and any PERF-FAIL/BUILD-FAIL/ERROR cell make the run INCOMPLETE (drilled on constructed outcomes).
- F15 FIXED — the K3 representatives + `lkb-pos` on the syntax subjects (t-256k, t-lka-dense/sparse-256k).
- F16 FIXED — ANSWER-DIFF on any cell is V1 INVALID; rep cells run five generated regimes + bench subjects with recorded match counts.
- F17 FIXED — per-key ERROR rows; a worker exception no longer kills the run.
- F18 FIXED — rule 1's first round reported (`first_round`); representative instructions:u recorded; ratios above 1 listed.
- F19 FIXED (instrument) + NOTED (whether the constant changes a verdict) — A/A'/B interleaved rounds; a per-arm
  baseline on a ONE-BYTE subject (the census driver never ends on a zero-byte file); the smoke run measured the
  constant at 0.28/0.33 of pop medians and 0.15 of rep medians.
- F20 FIXED — per-arm sha and flags in every row.
- F21 FIXED — one pinned core per worker THREAD (initializer + queue, cores 1-6).
- NOTED items: accepted as ruled; register row 57 ([DESC-NODE-FACT]) OPEN, NOT built, now names `lc_pwalk`'s width
  interval as a sibling (trigger as ruled), mirrored in the plan row's status.

## Checks

- Premise (scratch tool findall.sh, pcrec vs libpcre2 10.46, all starts): 49-level witness DIFF on 4270f6a56 default
  engine; after F1 n = 40/47/48/49/50/55/60 and the 50-deep soundpc nest AGREE on both engines. Plant S4715
  (scratch tree): DIFF again; harness red on `landctx_answers.rxt` rows (49/55 nests, run nests, both engines).
  `tests/mech/sabotages/S4715_*` VALIDATE_ONLY passed.
- `bash tests/harness/run.sh tests/lookaround/landctx_answers.rxt`: 125 passed, 0 failed.
  `tests/codegen/run_facts_checks.sh`: 22 passed (landctx fixtures 30/22). `make strict` rc=0. `make test-registry` rc=0.
- Corpus identity sweep (box lock, 25,000 cells, unit 4 base 4270f6a56 vs the F1-F11 build): code movers 0, facts
  movers 0, `lookbehind_descs` movers 100 (84 `in-lookaround`, 16 `zero-width-repeat`; 25 patterns). So (A)/(B)
  self-pinned to 617861ab6 (no corpus byte moves; abi stays 117).
- Re-pins: `scripts/regen_pins.py` (lost=0, problems=0; rxtsource, startset s2 manifests, d3 census/floor
  with provenance), `make cloud-reweight KIND=mech` (S4715), `tests/ci/cloud_population.sh` PASS,
  `scripts/m6read_check_sab_anchors.py` rc=0, `check_sab_reach_arms.py --selftest` green, `REACH_ONLY=1`
  matrix: S3048 REACHED. `summary_lint --drift` rc=0 (2 drift notes, [FLIP-LOSSES], for the manager).
  `make test-plan-lint` green.
- Axes `--engine=dfa` over `landctx_answers.rxt`: 0 mismatches, 0 UNDOCUMENTED refusals (the run's red is
  only the whole-corpus K35 refused-documented floors, which a one-file run cannot meet).
- timing.py: `--dry-run` rc=0; smoke (`--grep '\(\?<=abc\)z|item' --limit 2`) ran every phase to
  `COMPARISON VERDICT: V3 PASS` / `TIMING DONE`; verdict code drilled on constructed outcomes (a PERF-FAIL
  cell and an empty table -> INCOMPLETE, exit 3; INVALID-V1 and ANSWER-DIFF -> V1 INVALID).
- R1 local pin sections (box lock): test-codegen, test-partlayout, test-resource, test-startset,
  test-rxtsource green. Unit 4's five reds (box job 340-main-unit4-maketest, pre-fix), triaged:
  - test-lookaround: STALE PIN. The pcre2-only population guard read 119 vs 118: unit 4 added
    `landctx_answers.rxt`'s T-LC23 `(?<=q)[aé]bc` (utf8, python cannot answer) without re-deriving it.
    Re-derived from the extractor (diff vs main: exactly that row) and bumped with its note.
  - test-cpset-structure: STALE PIN. `(?<=foo)bar` EMITTED_BYTES 34269 -> 34368: +99 bytes, exactly the
    `--memfn=no-pres-ctx` difference (the PC1 check). Re-recorded with its note.
  - test-prechecks [5.12l]: STALE PIN. `(?:ab|c):`'s restart block re-asks through the kit's PC1 loop
    (`size_t rx_mf1_c = scan_position;`), a form the regex did not list; added.
  - test-compound G7: CHECK HONOURED. unit 4's spec lines named `--harness=no-landmark-ctx`/`no-ctx-node`
    without the `harness-only` marker (tuning.md §2.43¶3c, facts_listing.md §4.1.2¶8d/¶8e); marked.
  - test-memfn-simdfloor: NO ANSWER REGRESSION; THE CHECK DID NOT KNOW A DESIGNED KIT RULE. Under
    `-fmemfn-simd` the kit's `pc` table declines PC1 at a run landmark whose FUNC has a SIMD rung (rule P4,
    landctx_design.md rev 3.1), so ON's scalar floor line is OFF's minus its context clause; the floor rule
    counted that as a stray deletion. `simd_floor_check.py` now sets aside exactly such a pair (one removed
    parenthesis-balanced ` && (cand >= ...)` clause, rest of the line equal); probed: the real pair is set
    aside, a pair with any other difference is not. Witnesses `(?<=ab)(?i:cdef)`, `(?<=foo)(?i)bar`.
    Worth the manager's eye: under SIMD (off by default, D210) a run landmark checks no context at all.
  Re-run of the five (box lock, scratch sections2.log): all green, rc=0.

## STATE AT HANDOFF

- Branch `lane/unit4fix`, all work committed; worktree clean. Last rulings-file item applied: R1.
- Abi stays 117 (no scaffolding moved); no flag bit; no new D/K number. Sabotage id used: S4715 (S4716-S4730 unused).
- Owed, queued on the box (owner main, prio 340): `main-unit4fix-timing` (not before 2026-12-21T01:00, the
  owner's 20:00-01:00 hold in its --ready, quiet-gated, idle-ok; writes
  /var/tmp/pcrec-pcrec/scratch/unit4fix/timing/verdict.txt, last line TIMING DONE or TIMING INCOMPLETE).
- Cloud (R1): see "Cloud runs" below.
- Manager owes: merge (re-pin (A)/(B) to the merge), the cancelled `main-unit4-*` jobs stay cancelled
  (this branch supersedes them), the two summary drift notes.
- Proposed (no number taken): a K entry is not proposed (F1 is fixed with its witness); a learnings line —
  "a population guard and a byte manifest sit in different suites from the lane's own checks: a lane that adds
  a corpus file runs test-lookaround/test-cpset-structure before delivering" — for the manager to place.

## Cloud runs

Dispatched by `scripts/cloudrun` (owner main) on 6b9d0aaef, the last code-and-report commit; the commit after it adds only this section. Verdicts arrive as CLOUD-DONE via queuewatch; not waited on.

```
$ git ls-remote origin 'refs/heads/cloud/main/*/unit4fix*'
6b9d0aaef6a4d7c29be44cec35b3dfaf723b9a3c	refs/heads/cloud/main/mech/unit4fix-mech-6b9d0aa
6b9d0aaef6a4d7c29be44cec35b3dfaf723b9a3c	refs/heads/cloud/main/test/unit4fix-test-6b9d0aa
```
