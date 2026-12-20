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

(filled at handoff)

## STATE AT HANDOFF

(filled at handoff)
