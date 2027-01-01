# k287 report: every temporary file of the test scripts goes under the temp root (K287)

## Summary

Every `mktemp` without a template now has one under the temp root, the scripts
that could leave the root through a caller's or the OS's `TMPDIR` are rooted,
and the temp-root census of `test-gentimeout` refuses the bare spelling.
No `src/` change. K287 is marked FIXED. Not run on a Mac.

## Census

Taken with the extended scanner on the tree at c51bc6c0a.

| kind | count |
|---|---|
| `mktemp` / `mktemp -d` with no template (100 files) | 104: tests/ 99, scripts/ 5 |
| of which in tests/codegen/ | 40 |
| sites that could fall back off the root, in unrooted files (all memfn/tests) | 11 |
| the same shape behind `${TMPDIR:-...}` (three d27 scripts, d27_region/run.sh, partlayout) and in python (`parpool.py`, `m6read_check_sab_anchors.py`, `run_growth.py`) | found by hand, mended |
| Makefile, .github/, tools/, examples/ bare calls | 0 |

No script called a bare `mktemp` before sourcing `scripts/tmpdir.sh`.

## The spelling

- `mktemp [-d] "$TMPDIR/tmp.XXXXXXXXXX"`: GNU's own default name, so on Linux the
  result is the same path shape as before (`scripts/tests/wipe.py` and friends
  match names).
- A script that a wrapper hands a scratch `TMPDIR` (the mech matrix, a
  `SAB_REACH`, `run_g2.sh`) cannot source `scripts/tmpdir.sh`, which overrides
  it. It sources `tests/lib/keep_tmpdir.sh` instead: the shell twin of
  `pcrec_tmproot.py` (a caller `TMPDIR` under the root is kept, else the root).
- Python: `import pcrec_tmproot`.

One behaviour that does differ, on purpose: a caller `TMPDIR` OUTSIDE the root
(or unset) now becomes the root in the memfn runners, the d27 scripts and
partlayout (partlayout used `build/` when unset). Older kit reports show
`TMPDIR=$PWD/.scratch/tmp run_g2.sh`; that override is now `PCREC_TMPDIR`.

Left as it is: `tests/spec_history/run_hook_selftest.sh` builds its scratch git
repo under the tree's `build/` on purpose, with `-p` (not the K287 shape).

## The check

`tests/lib/scan_bare_tmp.py`: a call with no template (or with `-t`) and no
`-p DIR` is a hit even in a rooted file; the scope now includes memfn/, tools/,
examples/, and, for that rule only, Makefiles and .github workflows. An indented
rooting line now counts. `run_gen_timeout_tests.sh` section 8 plants each kind
(spelled `@MK@` so the file holds no bare call of its own) and tests
`keep_tmpdir.sh`'s floor. Sabotage rows S6125 (a bare call back in the harness)
and S6126 (the rule off): both DETECTED at 140e21f1e (`gentmo:1fail/27pass`).
Mech shard table reweighed for the two rows.

## Proof

A stand-in `mktemp` first in `PATH`, behaving as the Mac's does (no template or
`-t`: ignores `TMPDIR`, writes into a marked directory) and logging every call.

- Full `make -k -j6 test` at 140e21f1e: 3,256 calls logged, 0 bare, the marked
  directory empty. Red only in `test-codegen`, one check ([K37] read
  `keep_tmpdir.sh`'s `"$PCREC_TMPDIR"|...` case line as an unbounded compiler
  call); mended in f2e678f93 and 31aa9ec13 (the first mend still matched).
- `test-codegen` and `test-gentimeout` again at 31aa9ec13, stand-in still first in
  `PATH`: rc 0.
- By hand, with `TMPDIR` and `PCREC_TMPDIR` unset: the three hook tests,
  check_pcre2_note.sh.test, monitor_preflight.test, gate_check.sh,
  g2_parts_selftest.sh: all green, 0 bare.
- `bash -n` on all 116 changed shell files: clean.

NOT REACHED by the proof (changed scripts with no logged call and not run by
hand; python and library files that never call `mktemp` are listed too):
memfn/tests/{parpool.py, run_g2_any.py, run_g2_gate.sh, run_g2_mfind.py,
run_g2_simd.py} (the three `run_g2_*.py` import cleanly under `--help`),
scripts/m6read_check_sab_anchors.py (run: anchors green, selftest 75 cases 0
failed), tests/axes/run_ksweep.sh, tests/bench/{compare/compare.sh,
compare/gate.sh, run_bench.sh, tier_escalation.sh},
tests/codegen/run_{atomic_identity, backref_identity, lookaround_identity,
object_neutrality, recursion_identity, scan_edge_dispatch}.sh,
tests/core/{kindrow_check, ksrc_deps_check}.sh, tests/families/module_diff.sh,
tests/findings/ksrc_zero_mover.sh, tests/growth/run_growth.py,
tests/lib/{resolve_pcre2.sh (a fallback branch), run_san_group.sh},
tests/memfn/d27_frame/run.sh, tests/recursion/run_{frame_buffer,
specimen_identity}.sh.

Other local runs: `make strict` rc 0; doc-lint inside the full test, green.
`summary_lint.py --drift`: testing.md and intersection.md re-read (no claim
moves) and their `verified:` lines bumped.

## For the landing

- lane/walkerc edits tests too: whoever lands second merges. Here only temp
  paths moved in tests/partlayout, tests/mech and tests/codegen. The mech shard
  table (`tests/ci/cloud_mech_shards.tsv`) was regenerated: on a conflict,
  rerun `make cloud-reweight KIND=mech`.
- `docs/dev/lanes/k287_brief.md` was untracked; committed here so the tree is
  clean (drop it at the merge if briefs are not kept).

## Review r455

Code 3a6322906. F1: `tests/core/alloc_check.c` and `tests/possessify/possdiff_driver.c`
make their nameless file with `mkstemp` under `$TMPDIR`, unlinked at once; both
now fail loudly when it cannot be made (the driver exits 2 where it silently
wrote "giveup"). The grep over tests/ memfn/ tools/ cli/ src/ lib/ found no
third call (the other mentions are strings and deny lists). The census reads
their *.c / *.h for `tmpfile`, `tmpfile64`, `tmpnam`, `tmpnam_r`, `tempnam`
(433 C files, floor 300), comments and strings aside. F2: a relative template
with no `-p` is a hit; `--suffix .x` is not a template. F3: a comment word ends
the operands. F5: a wrong depth to `keep_tmpdir.sh` is a hit. F4: blind-spot
list. F7: `keep_tmpdir.sh` says one stderr line when it replaces a caller's
directory (no test compares that stderr); the dead `${TMPDIR:?}` guard is gone
from `run_g2.sh` and from its two siblings, `run_g2_gate.sh` and
`g2_parts_selftest.sh`. F8: the sentence. Planted controls in section 8.

## STATE AT HANDOFF

STATE: done. Review r455's fixes at 3a6322906, report and summary stamp at
874444b5a. Rulings file: empty (no entry applied).

OWED: none

Local at 3a6322906, rc 0 each: `make strict`, `test-core`, `test-possessify`,
`test-gentimeout`, `test-codegen`, `test-doc-lint`, `alloc`. Cloud dispatched
from 874444b5a, owner k287, verdicts not waited for (`git ls-remote origin`):

    874444b5a33ead7680f38ae4491552c9bab1a656 refs/heads/cloud/k287/test/874444b5a33ead7680f38ae4491552c9bab1a656-874444b
    874444b5a33ead7680f38ae4491552c9bab1a656 refs/heads/cloud/k287/mechrows/874444b5a33ead7680f38ae4491552c9bab1a656-874444b.rows.S6125_S6126
