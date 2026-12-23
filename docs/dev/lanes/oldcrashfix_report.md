# oldcrashfix report — the fixes of review r312 (K99, K184, K180)

## Summary
F1, F2, F3, F4, F5, F7, F8 and F9 are done as ruled. No artifact moves: 6,322 corpus patterns under byte and utf8,
each with auto, vm and dfa, against the c2da7b47c binary: 0 moved (C text, exit code and stderr). K227 can close.

## What was built

| finding | change | evidence it fails on the wrong version |
|---|---|---|
| F1 | `parse_src` (src/parse/rxt_source.c) words its own out-of-memory; `parse_answer` is gone; W10 drives `pcrec_compile` with an analysis file and `pcrec_find_list_file` | with the new `rxt_fail` removed: 4 W10 trials "NULL with no message" (the compile row at allocation 3 of 1,079) |
| F2 | match_api.md §8.1¶1, src/parse/enabled.c and alloc_check.c's W5 header say which abort is left | text |
| F3 | W10 rows: decoded view of an including bundle, `emit_facts` with parts, utf8 case region, `find_list_file` (TRACE_CAP 16384) | S5191, S5192, S5193 DETECTED; each red is "returned a SHORT text as if whole" on its own row |
| F4 | ir_listing.md §1¶3 and cli.md §2.10¶1: the compile meant writes no paired header | text |
| F5 | the four echoes go through `pcrec_sb_echo` / `pcrec_sb_echoed` (src/core/sb.c): a failed buffer reads "a value not shown: out of memory" | planted `(got '')` at the `--code-header` site: the CLI row goes red |
| F7 | request `keep-next_n` (compound_drive.c); its artifacts are the only ones naming `rx__next` (77 of 77) | S5194 DETECTED (165 fail); the request is refused on every pattern |
| F8 | entry_answers_drv.c compares every capture group; floors 70 groups / 1,100 answers / 700 multi-match, ceiling 60 skips (a run reads 77 / 1,170 / 782 / 44) | a plant that unsets group 1 in `next`: 182 failures on the two kept requests |
| F9 | tests/core/cli_alloc_shim.c + cli_alloc_check.py, run by run_alloc_tests.sh (the shim and its build are under 50 lines) | planted: no `lrows.oom` test (exit 0, short text), no NULL test (signal 11), empty echo |

S1740 was re-anchored on the new `--code-header` echo (DETECTED). The mech shard table is reweighed.

The CLI rows also pass through one detached-arena abort on three runs (K226), counted in the output.

K227's closing text (the entry is on main):

> FIXED (lane oldcrashfix, review r312 F1): `parse_src` fills `err` where its own allocation fails, so no caller words
> it and `parse_answer` is gone. Witness: tests/core/alloc_check.c W10, the rows `pcrec_compile with an analysis file`
> and `pcrec_find_list_file`, which hold every NULL to a non-empty message.

Not done: F6 (K228) and K226, not this lane's. No new bug found.

## Checks run
Each exit code read from a direct run, all 0: make, strict, alloc, test-alloc, test-core, test-registry, test-codegen,
test-cli, test-compound, test-findings, test-rxtsource, test-doc-lint, test-spec-history, test-cloud-population,
tests/resource (140 pass, 0 fail), scripts/m6read_check_sab_anchors.py (all resolve). check_sab_reach_arms.py
--selftest green. test-rxtsource has one SKIP line (its W1.3 dogfood arm wants a pcrec-bench path from another box).
Not run: `make test`.

`scripts/summary_lint.py --drift` names docs/summary/search_kit.md for memfn files; not this lane's drift.

Slip: a `cat >` with no input made one empty file, `scratch/oldcrashfix_edit.py`, under the temp root but outside my
scratch directory; removed.

## STATE AT HANDOFF
- OWED: the cloud verdicts (dispatched after this commit as `oldcrashfix`: test, and mechrows for S5191-S5194, S1740).
- Rulings: docs/dev/lanes/oldcrashfix_rulings.md is empty; r312's own Rulings section followed.
- Landing: tests/ci/cloud_mech_shards.tsv conflicts with main by construction (F10): regenerate on the merged tree.
