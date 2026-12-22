# quadwalkfix: review r282's fixes to the two compile walks, and the landing

Lane quadwalkfix (sonnet), 2026-12-22, branch lane/quadwalkfix cut from lane/quadwalk 9e665bdb5.
Review: docs/dev/reviews/2026-12-22-r282-quadwalk-code.md, its Rulings section.

## Summary

The review's fixes F1 (text), F3 to F9 are in; F2, F10 and F11 were not this lane's. No emitted
byte moves. [COVER-WALK-QUAD], [KSET-QUAD] and [WIDTH-PATH-BOUND] are moved to plan_completed.md.

## Dispositions of r282

| finding | what was done |
|---|---|
| F1 | text: the one-byte-loop condition is stated in known.c's KnWalk comment, Section 1f's title and cover_cap.md; the general form is [COVER-WALK-DEPTHS] (main's row) |
| F2 | not this lane: PLAN, [COVER-WALK-DEPTHS] |
| F3 | Section 1f also requires `steps >= n`. The review's witness `(?:a\|bc)` + `.*a` x 512 (3 steps over 515 states) passes the old assertion and fails the new one |
| F4 | facts-sl1 row `(?:a\B\B)+` (land_char `decline:assert-after`, width `[1,inf)`); sabotage row S4825 on src/ir/scc.c |
| F5 | kitproof facts rows `[ab\n]*a$\n` = `no-eol-view\|2` and `.*a$\|.*b.*c` = `no-eol-view\|1`; sabotage row S4826 |
| F6 | kitproof facts row `ac[de]x\|bc[de]y` = `exact/machine-inexact\|-\|3\|[2],99,[2]`; with `kept = nnext > nrow` planted the value is `2\|[2],99`, so the row is red. Facts floor 24 to 27 |
| F7 | one writer, `pcrec_walk_trace` (src/core/compile.c); `PCREC_WALK_TRACE=0` writes nothing; named in tests/resource/CLAUDE.md's Env |
| F8 | run_facts_checks.sh comments and FAIL text, an amendment under K159, cover_cap.md's two stale sentences; [WIDTH-PATH-BOUND] closed |
| F9 | one sentence in Section 1f's comment |
| F10 | NOTED, nothing to do |
| F11 | not this lane: PLAN, [CPSET-ADD-QUAD] |

Every new facts row was read on the base compiler (7308e92ac, source-identical to main's) and on
this tree: both agree.

Not done: the sabotage files S3505 and S3541 keep their names (`no_repeat_stop`, `subset_stop`);
the ids are read by the shard table and the review's ruling was text only.

## The merge

`git merge --no-ff main` (966242d7a). One conflict, in docs/dev/plan.md: main still carried the old
[KSET-QUAD] row beside its two new rows, while this branch had moved it. Kept the two new rows and
the branch's row. No generated pin was made stale (main's side moved docs and a skill only).
Main was merged once more before the cloud dispatch (5dda845f5, docs only, no conflict, nothing to regenerate).

## Checks run

All through the box queue (owner quadwalkfix) on this tree, against a compiler built from 7308e92ac.

**Identity** (scripts/emit_sweep.py, 8,140 corpus patterns):

| arm | result |
|---|---|
| default streams (default, VM, emit-ir, facts, composition, dumps and the rest) | 0 movers, 0 asymmetric |
| `-e utf8`, default and VM | 0 movers, 0 asymmetric |
| `--engine=dfa` | 0 movers, 0 asymmetric; 4,818 compiled and 3,322 refused on both sides |

The `--engine=dfa` run exits red on `REACH FLOOR VIOLATION: 4818 < floor 4920`. That floor is
the default engine's; under `--engine=dfa` the reach is the same on both sides and nothing moved
(review r282's ruling: it counts as green).

**Suites**, all green with no `*** [test-X] Error` line: `make strict`, test-codegen, test-core,
test-registry, test-rxtsource, test-startset, test-resource (53 checks; Section 1f's five
witnesses pass), test-kitproof (261), test-doc-lint, test-plan-lint, test-spec-history,
test-claudemd-size, test-ci-shards, test-cloud-population.

**Sabotage rows** (9 run, 0 unexpected, 0 undetected, 0 unreached): S4821, S4822, S4823, S4824,
S4825, S4826, S3505, S3541, S1136, each DETECTED.

**One red on the way.** The first test-codegen run failed: src/ir/scc.c, added by lane quadwalk,
was not in eight file-population pins of tests/lib/populations.tsv (each one short). Fixed
(825f05b56); the rerun is green.

## Cloud runs

Kinds `test` and `recidentity`, name quadwalkfix, dispatched on the final sha after this report was committed; verdicts not awaited.

## STATE AT HANDOFF

- STATE: done (cloud verdicts reach main as CLOUD-DONE).
OWED: none
- Rulings file: empty at every read; last entry applied: none.
- ARCHITECTURE NOTE: none: fixes to a reviewed change.
