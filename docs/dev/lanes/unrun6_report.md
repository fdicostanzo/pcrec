# unrun6: the six opt-in targets nothing ran

STATE: done

Run once each on 2026-12-30 at acf-line main 8e623c622, dev box, under watchdog (20 min cap), box loaded by other lanes.
All six targets exist. One was red (stale check, mended). No compiler defect. Nothing wired into `make test`.

| target | verdict | time | proposed home |
|---|---|---|---|
| test-spec | green (14/0); ALREADY in make test since a4e0729bd (census row was wrong) | 42 s | none needed |
| test-specimen | RED 6/9, stale; mended: 13/0 | 40 s | make test with SKIP_THROUGHPUT=1 (see below) |
| test-recursion-lbsweep | green (30932 cells, 0 disagree) | 103 s | join make test (just under 2 min, single process) |
| test-uprops-utf8 | green (57/0) | 203 s | a cloud kind (make test keeps the byte arm) |
| test-memfn-g2-full | no whole verdict: stopped at 20 min in the witness stage; gcc-15, clang, asan+ubsan, K1: 0 failed | >20 min | a cloud kind, kit's call (make test runs only --quick) |
| test-ksweep | no verdict: stopped at 20 min (baseline 123090 cases done at ~12 min; 7 passes, so ~80 min loaded) | >20 min | a cloud kind, or an --unroll ladder inside `axes` (run_axes.sh has no --unroll axis, so nothing else does its job) |

## test-specimen: two stale needles (tests/recursion/run_specimen_identity.sh)
| red from | what moved | needle |
|---|---|---|
| c26b52165 (2026-09-21, version stamp); parent 12/0, commit 6/6 | header is `pcrec <version> (abi N)` | the pattern-comment exclusion |
| 6bf2c3955 (2026-09-30, K78); parent 6/6, commit 5/9 | the unset fill moved to each success site, indented 8 | the fill range delete and its two greps |

Each culprit and parent run with `scripts/borrowtree`, that tree's own check, SKIP_THROUGHPUT=1.
The check had been edited since (53abeefdc, 12-05) without anyone seeing it red.

Planted mistakes, each red with the mended check (borrowtree, src patch in the copy only):
- the fill emitter returns early: 11/3, `[nocaps] the fill needle is not live` for the three spellings.
- the fill emits one extra line: 9/3, `[identity]` differs in 1 line for the three spellings.

No sabotage rows taken (S5972, S5973 unused): the target has no mech arm and a new arm is new machinery.

## Why specimen is not wired
Its third part times three 1 MB subjects at about 20 ms each and fails past 1.5x: that would flake under a loaded
`make test`. Wiring needs the timing turned off inside make test, and the Makefile marks the gate opt-in ([DD-14 wave G],
ASK-4). Both are a choice for the manager; with a go it is TEST_SECTIONS, a trailer line, one shard row, and the
`TODO-WIRE` line in tests/lib/san_excluded.txt stays.

## Validation
`bash tests/recursion/run_specimen_identity.sh` 13/0 with throughput. No full `make test` (no section it runs changed).
Logs: /var/tmp/pcrec-pcrec/scratch/unrun6/ (test-*.log, culprits.log, watchdog.log).

## Patterns for the suite
None new: no pattern answered wrongly; the specimen's four spellings are already committed under docs/design/.
