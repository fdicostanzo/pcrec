# analyzemem report: K250, pcrec-analyze and failed allocations

## Summary

Every allocation of `pcrec-analyze` now goes through one checked allocator
(`analyze/count.c`: `xmalloc`, `xcalloc`, `xrealloc`, `xstrdup`, `xdouble`).
A failure, or a size that would overflow, ends the run with
"pcrec-analyze: out of memory", exit 2 and nothing on stdout.

Premise (build of lane/inputfix): `--dump-doc` on the 60 MB text and `--check`
with a 51 MB bundle died by signal 11. `--digest-only` and the scan form no
longer did: inputfix's read check turns their unchecked `realloc` into
"Bad address" with exit 2 (a wrong message, same class). All now say out of memory.

## Decisions

- The allocator is in `count.c`, not a new file: a new file needs a Makefile
  edit, outside the brief's scope.
- No partial bundle: nothing allocates after a command's first byte of output.
  `render_bundle` and `dump_doc` sort the code-point rows before printing, and
  `dump_doc` writes a `serves` row cell by cell instead of building a string.
- A `fopen` that fails for want of memory keeps its own message (path and
  "Cannot allocate memory", exit 2, empty stdout).
- `shared/` allocates nothing (`sha256.c`, `ks_name.h`): no change there.
- The overflow arms cannot be reached by the injector; no test drives them.
- `tests/ci/cloud_mech_shards.tsv` is regenerated (`make cloud-reweight KIND=mech`)
  for the three rows. It may conflict with another lane's regeneration; rerun it.
- K250's entry is added to this branch's known_issues.md as FIXED. Main's
  uncommitted OPEN entry will conflict: keep the FIXED one.

## Checks run

- Good runs, old binary against new, over the findings fixtures and bundles:
  210 invocations, 0 differ (stdout, stderr, exit code).
- `make strict`, `test-findings` (248 pass, 0 fail), `test-core`,
  `test-cloud-population`, `test-doc-lint`, `test-plan-lint`,
  `test-spec-history`, `test-claudemd-size`: green.
- `analyzer_alloc.py`: scan 33, sharded scan 33, --merge 1676, --check 836,
  --digest-only 4, --dump-doc 837 calls failed in turn; about 3 s.
- `alloc_calls_check.py`: 4 allocations, all in the allocator, 36 uses.
- Sabotage S5326, S5327, S5328: each DETECTED (at 7dbbb9489).
- `m6read_check_sab_anchors.py` and `check_sab_reach_arms.py --selftest`: green.
- Not run: the full suite (main's, in the cloud).

## State at handoff

Branch lane/analyzemem, on lane/inputfix, committed. Nothing owed by this lane
beyond main's full suite. No rulings were filed.

Summary drift seen and not caused here: `docs/summary/search_kit.md`
(`memfn/docs/requests.md`).
