# oom2fix report — review r318's fixes: a file that could not be looked up is not an absent file

## Summary
Every FIX-NOW ruling of r318 is built. A file call that fails for want of memory now refuses the compile; before, a
library or analysis search could go on and compile another file of the same name with exit 0. A failure that is
swallowed on the way to a right answer is now a red. No emitted byte moves.

One sibling was found and left alone, because its answer is not in the rulings: **running out of file descriptors does
the same thing** (see "Found, not fixed").

## What was built

**F3, the class.** `pcrec_ks_there` (src/core/ksrc.h) answers there, not there, or not known. The census of file calls in
src/ and cli/ finds 19:

| calls | where | now |
|---|---|---|
| 13 | `pcrec_ks_is_file`, `pcrec_ks_dir_has_exact` (2), `pcrec_ks_derived_section`, `pcrec_ks_meas_read_file` (2), `analysis_probe`, `slurp_lines` (2), `rxt_realpath`, `frag_key`; cli: `path_stat`, `cli_include_block` | ask the probe |
| 6 | cli: `write_in_place`, `file_equals`, `write_file` (2), `read_whole_file` | need not: the message is `perror`'s, which names the cause, and the run ends |
| | cli: `harness_measures_load` | need not: a test build's lever, refused, no other file is tried |

tests/core/file_calls_check.py (in test-core) holds that list and fails on a new call that does not ask. The two
reviewed cases are rows of alloc_check.c. On the code before the fix, both rows show another text returned as if whole
(one failed `stat`; failed directory reads, two trials); after it, none.

**The other rulings.**

| ruling | what |
|---|---|
| F1 | `--include-block` out of memory says so |
| F2 | "answered whole although an allocation failed" is a failure. No row of the fixed tree has one, so there was nothing to excuse |
| F4 | every exit-1 trial of the command line must name memory; a row that reaches LIMIT fails; four new texts required. The sabotage arm: `resource` now runs it, one call of a shared script (tests/core/run_cli_alloc.sh) |
| F5 a, b, c | two rows (an analysis text, a measurement set file, each in the unroll ladder); c is caught by F2's change (by reading, not planted) |
| F6 | the message names the file being read: a fragment, a library, a library's fragment |
| F7 | the four comments, 8.1, NOTES.md and S5218's header |
| F8 | the message gives the stated size and the two reasons; one paragraph in rxt_format.md section 1.5 |
| F9 | one unwind row in frame.c, and one drill in scope_check.c |
| F11, first | the kit's allowance also asks for the kit's words. The note on S5213 is in K222's entry |
| test-memfn-arch | the measurement set comes from measure_store/index.tsv, its first row; no name in the check |

**Sabotage.** New: S5253 (`stat`), S5254 (`readdir`), S5255 (the fragment's name), S5261 (`--include-block`), S5262
(analysis text), S5263 (measurement set). Re-anchored: S5215, S5218, S5219.

**Found, not fixed (no numbers taken).** The same wrong file is used when the process has no free file descriptor:
`opendir` fails with EMFILE, which still reads as "not there". Run: `pcrec_compile` with `analysis` "log" and a directory
holding a `log.rxt`, first normally, then with RLIMIT_NOFILE at 3. Both return 0; the stamp goes from
`byte-rate=log:fc6077083f9f9cbd` (the file) to `byte-rate=log:13f250046ebde555` (the built-in table). It is easier to
meet than ENOMEM: a server at its descriptor limit is enough. The fix has one place, `pcrec_ks_there`, but the refusal
must not say "out of memory", so the not-known answer needs a cause beside it. Which other errors are "not known" (EIO,
EACCES) is a ruling: EACCES on a search directory is skipped today.

## Checks run
- **test-codegen**: first run red, for want of a row for the new runner in tests/lib/san_excluded.txt; row added, the full
  rerun exits 0.
- **alloc_check under AddressSanitizer**: the default list 48 passed, 0 failed; `--w5-only` 38 passed, 0 failed; no
  sanitizer report.

Exit code 0 on this tree: strict, test-core, test-alloc, test-resource, test-findings, test-knowledge, test-code,
test-subst, test-rxtsource, test-cli, test-registry, test-compound, test-memfn-arch, test-doc-lint, test-plan-lint,
test-spec-history, test-claudemd-size, test-cloud-population. Not run here: `make test` as a whole.

- **Red before.** The new checks against the code before the fix (d47d60eeb): alloc_check.c `--w5-only` 83 checks failed,
  27 passed, against 0 and 38 now; cli_alloc_check.py red on 7 of its 12 rows, against none now.
- **The seven plants at once** (S5219 and the six new) in a scratch copy: each one's named witness goes red. This was a
  hand plant; the rows themselves are the cloud run's.
- **No byte moves.** scripts/emit_sweep.py, the tree before the fix against this one, 8,315 patterns and 499 composition
  files, under byte and under utf8, all eight streams (C on both engines, IR, facts, stderr, listings, composition):
  0 movers, 0 asymmetric. It ran before the last commits, which change tests and documents only.
- **The earlier cloud run of this branch** (mechrows at 7fb941681): 17 of 18 rows DETECTED; S5219 UNDETECTED, as the
  review predicted. Its `recidentity` is green. Its `test` has one red, test-memfn-arch, fixed here. Its `asan` lost
  shard 3 of 4 ("the hosted runner lost communication with the server"), the other three green: no verdict on that
  shard, and the new run covers it.

## STATE AT HANDOFF
Branch lane/oom2, main merged in at d47d60eeb; nothing is uncommitted. oom2fix_rulings.md was empty at every read. F10's plan row was already filed by main.

Owed: the cloud verdicts of `test`, `asan`, `ubsan`, `recidentity` and `mechrows` (S5211 to S5220, S255, S1381, S3603,
S3654, S4570, S5115, S5139, S5140, S5253 to S5255, S5261 to S5263), owner main, name oom2fix. S5219 must read DETECTED.

For the reader who merges: tests/ci/cloud_mech_shards.tsv is regenerated whole, so a conflict there is settled by
`make cloud-reweight KIND=mech`. `pcrec_ks_dir_has_exact` returns `KsThere` and has lost its last argument. Four summaries
drift, none by this lane (captures_tdfa, checkers_lookaround, pred_mapping, search_kit).
