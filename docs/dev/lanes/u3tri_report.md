# u3tri — triage of the cloud red on lane/tdfau3fix (test-cpset-structure [5b])

## Summary

Lane u3tri (opus), branch lane/u3tri off lane/tdfau3fix 9db996b43. Build go: "fixcap3: go" (Frank, 2026-12-12).
The red is a STRUCTURAL violation, not a wrong answer: review r240 F4's rewrite of src/facts/groups.c put
`A_WCLASS` in the same label run as `A_CLASS` in two `AKind` switches (`go_note` and `go_body`). Both arms
only `return`, and neither switch is ever reached with an `A_WCLASS` that would read a code-point SET, so no
group offset was wrong; the census rule ([CLS-TREE] S3 [5b]) still binds because a later edit to the shared
run would silently apply a SET reader to a wide class. Fixed in code by giving `A_WCLASS` its own arm in both
switches (r240 F4's one descent switch through `pcrec_live_arm` is untouched). No allowlist row; no sabotage
row; no `.rxt` row (no pattern was wrong). Emitted bytes identical to 0895b55ed on every stream.

## Diagnosis

The failing check is tests/codegen/wclass_census.py (run by tests/codegen/run_wclass_census.sh under
`make test-cpset-structure`), rule [5b]: no label run in an `AKind` switch holds both `A_CLASS` and `A_WCLASS`.
Run locally on the tdfau3fix tip it printed:
`FAIL: [5b] A_WCLASS shares an arm with A_CLASS (...): src/facts/groups.c:318, src/facts/groups.c:342`
(the cloud log itself was not yet downloadable: run 49676954970 was still in progress; the brief's quoted line
names the same check and site). Line 318 is `go_note`'s switch, 342 is `go_body`'s; both came in with
640de4185 (tdfau3fix F4). On 0895b55ed the census reads clean (81 switches; 82 now, the extra one being F4's).

Is it a real defect? Traced through the walk:
- `pcrec_live_arm` (src/opt/atomic.c) answers `BODY` for `A_WCLASS` ("its byte child holds no group"), so
  `go_visit` never hands a wide class to `go_note` (only `NONE` arms go there): the `go_note` run with it was
  unreachable for `A_WCLASS`.
- `go_body(A_WCLASS)` returns with the offsets unchanged and the walk descends to the byte child: right, the
  byte child spans exactly the class's bytes. `A_CLASS` is never a `BODY`/`PRUNE` arm, so `go_body` never sees
  one; the shared run mixed a reachable "wrapper: same offsets" case with an unreachable leaf case.
- Width: `go_width` sends `A_WCLASS` through the memo to `go_width_node`, which takes the byte child's width
  (already the house shape: a wide class walks its byte child). `A_WCLASS` exists only on the LOWERED tree
  (`pcrec_lower_enc`, src/opt/lower_enc.c), which `group_offsets` walks with `e == NULL` (every class one byte;
  the E2 invariance `pf_check_e1` re-derives there and would refuse any moved group).
So: no wrong fixed offset under `-e utf8`; the witnesses below confirm against libpcre2.

## Class and siblings

Defect class: an `A_WCLASS` label sharing an arm with `A_CLASS` (the SET-reading kind) in an `AKind` switch —
correct today only because the arm does nothing, i.e. a wide class answered by the narrow class's arm.
House rule broken: [CLS-TREE] S3 census rule [5b] (tests/codegen/wclass_census.py header; docs/design/
cls_tree_design.md §7 a2; src/core/NOTES.md's `cpset.c` line: `A_WCLASS` readers refuse by KIND) — a wide
class walks its byte child, never the set's arm.
Sibling count, by the census itself over every `.c`/`.h` under src/ (82 `AKind` switches):
`python3 tests/codegen/wclass_census.py src` -> 2 shared runs before the fix (both src/facts/groups.c), 0 after;
no other file in the tree has the shape. groups.c's other two `A_WCLASS` switches (`go_width_node`,
`go_width`) already keep it apart from `A_CLASS`.

## Fix

src/facts/groups.c (43ed56f47), labels regrouped by what each arm IS, no statement changed:
- `go_note`: the `NONE` leaves with no reason (`A_CLASS`, `A_EMPTY`, `A_EOL`, `A_CTX`, `A_GSTART`, `A_VAR`,
  `A_CALL`) in one run; `A_WCLASS` alone ("never a `NONE` arm: its byte child is walked"); the other descended
  kinds (`A_CAP`, `A_ATOMIC`, `A_LOOK`, `A_REP`, `A_ALT`, `A_CAT`) in a third.
- `go_body`: `A_WCLASS` alone (its byte child sits at the class's offsets; width from the child); `A_ATOMIC`,
  `A_CAP` (same offsets); the never-`BODY`/`PRUNE` kinds in their own run.
Not an allowlist row: wclass_census.py has no allowlist, and none was needed.

## Identity

All on the u3tri tip 43ed56f47, local, nice, before 20:00:
- `make -j2`: clean; `make strict`: "whole tree compiles clean with -Werror -Wshadow".
- `make test-cpset-structure`: rc=0, 0 FAIL lines, no `*** [test-` line (log
  $PCREC_TMPDIR/scratch/u3tri/cpset.log); the census prints `PASS: [5b] no arm shares A_WCLASS with A_CLASS`.
- `bash tests/codegen/run_facts_checks.sh`: "checks failed: 0", rc=0; the [facts-groups] lines: manifest
  census 820, gate 43, selftest 19, witness 8, failures 0; 23 hand rows (byte and utf8); 5 composition routes
  (log $PCREC_TMPDIR/scratch/u3tri/facts.log).
- `python3 scripts/m6read_check_sab_anchors.py`: all runner plants apply (no anchor moved).
- `python3 scripts/emit_sweep.py --ref 0895b55ed --jobs 2`: rc=0, SELF-CHECK PASSED; real run movers=0,
  asymmetric=0 on every stream: c-default (reach 7418), c-vm (7418), emit-ir vm (7442), facts byte,utf8 (7436),
  emit-ir-auto x4 variants (8088 each), stderr (8088), composition (40 producing of 489), dumps (7)
  (log $PCREC_TMPDIR/scratch/u3tri/sweep.log).
- `-e utf8` witnesses, `--emit-facts` `group_offsets` vs libpcre2 10.46 capture offsets (tests/lib/p2gen.py on
  a scratch spec, $PCREC_TMPDIR/scratch/u3tri/wit.gen.py):

| pattern | group_offsets | libpcre2 (subject: match, groups) | agrees |
|---|---|---|---|
| `(\x{100})x` | g1=S+0..S+2 | `\xc4\x80x`: 0..3, g1 0..2; `q\xc4\x80x`: 1..4, g1 1..3 | yes |
| `([\x{100}-\x{200}])y` | g1=S+0..S+2 | `\xc5\x90y`: g1 0..2; `z\xc8\x80y`: 1..4, g1 1..3 | yes |
| `a(\x{100}\|\x{7ff})(b)` | g1=S+1..S+3; g2=S+3..S+4 | `a\xdf\xbfb`: g1 1..3, g2 3..4 | yes |
| `(\x{100}+)c` | g1=S+0..E-1 | `\xc4\x80\xc4\x80c`: 0..5, g1 0..4 | yes |
| `(é)(z)` | g1=S+0..S+2; g2=S+2..S+3 | `\xc3\xa9z`: g1 0..2, g2 2..3 | yes |
| `([a\x{100}])z` (mixed width) | g1=S+0..E-1 | `az`: g1 0..1; `\xc4\x80z`: 0..3, g1 0..2 | yes |

## Cloud runs

Dispatched as the last act on the report commit's tip (`scripts/cloudrun --owner main`, name u3tri):
`--kind test` (the full make test) and `--kind mechrows --rows S174,S4546-S4555` (the U3 rows). Proof is the
`git ls-remote origin 'refs/heads/cloud/main/*/u3tri*'` lines in the handback message; the verdicts are read by
the manager's watcher, not by this lane.

## STATE AT HANDOFF

STATE: done. Fix committed (43ed56f47) and validated locally as above; the two cloud runs dispatched on this
report's tip. Rulings file u3tri_rulings.md read before each commit: empty, last ruling applied: none.
OWED: none (the two cloud verdicts on aff17f544 arrive as CLOUD-DONE via queuewatch, read by the manager; this line's commit is report-only).
