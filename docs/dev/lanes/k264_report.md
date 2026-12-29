# Lane k264: the size figure with a vector form taken

## Summary

The length pcrec quotes and decides on is now the SIMD-off length for every piece of text pcrec can see. One piece is left, it is the
kit's, and it needs a kit change: K264 stays OPEN for it (up to 2,075 bytes seen, K264). Default output does not move.

Every piece that differs between SIMD off and on, from a comparison of all 6,879 corpus patterns at two engines and the three targets
with a level (each cell's figure difference was accounted for to the byte; the bases ran again with `--trace` and `--emit-main`):

| piece | where written (grep) | kind | before | now |
|---|---|---|---|---|
| a level's helper block | `fn_level_block`, `vany_level`, `wf_span_v_define` (memfn/src), bracketed | inserted | subtracted | same |
| family guard, region open and close | `put_target_text`, src/gen/memfn_targets.c | inserted | subtracted | same |
| a level's `#include` (`<arm_neon.h>`) | `target_headers_render`, src/gen/memfn_stamps.c | inserted | subtracted | same |
| the selector's one call line | `kit_selector`, memfn/src/ofsskip.c, bracketed | replaced | 45 to 50 bytes short | counted as the `__body` call |
| `<PREFIX>_TARGETS` value | src/gen/emit_dfa.c | replaced | armv8-a 1 long, x86-64-v3 3 long, x86-64 0 (same length) | counted as `none:generic` |
| `<PREFIX>_MEMFN_FORMS` value | `sink_stamp`, src/gen/memfn_stamps.c | replaced | 4 to 11 long | counted as `none` |
| a header line moved ahead of the region | `pcrec_emit_include_line`, `target_headers_render` | replaced (moved) | 19 or 20 short per line: 38 corpus compounds, 8,792 of 12,594 cells with `--trace` | counted where it was held |
| the digits of a quoted figure in a stamp | "size cap retry, exact N", "emitted-size cap: N bytes" | follows the figure | off by the above | equal |
| `<PREFIX>_SIMD_GUARDED_BYTES` value | src/gen/memfn_stamps.c | fixed width | 0 | 0 |
| the run landmark's context clause, dropped from the scalar body (rule P4) | memfn/src/presence.c, outside every bracket | replaced | 69 and 99 short (2 patterns) | **LEFT** |

The three figures of `\d{30}` repeated on this tree (18967; 18930 = 18967 - 49 + 11 + 1; 18932 = 18967 - 49 + 11 + 3). The syslog
figures, 1 and 3 too long, are the `TARGETS` value alone.

## Decisions

- One record, `StrBuf.simd_instead` (signed bytes), with three writers (the third, `pcrec_sb_count_moved`, for a moved header line): `pcrec_sb_simd_close_as` (a bracketed piece) and
  `pcrec_sb_count_as` (any other). Both decision views read it; splices and a compound part's facts carry it. The stamped guarded
  count does not read it, so no emitted byte moves but a figure that was wrong. No abi step, and no (B) re-pin: default bytes are the same.
- The call line needs no kit change. The kit's header documents exactly two bracketed things, a level's block and the selector's one
  call line in place of `<fn>__body`. pcrec's sink reads the second from the bracket and that level's stamp; any other one-line
  one-line bracket is an internal error. A bracket of two or more lines is read as a level's block, so a call broken over two lines
  would be lost without an error (r398 F6, accepted: the kit op R-65 asks for removes the reading of the text).
- THE KIT'S NEED: where rule P4 drops the context clause from the scalar body, the sink must be told how many bytes of SIMD-off text
  the written text stands for. pcrec then calls `pcrec_sb_count_as`. If the kit adds such an op, its selector should use it too, and
  the reading of the bracket's text goes.
- The check: `fig_issues` demands equal stamped figures, the `SIMD_GUARDED_BYTES` allowance is gone, and every cell now also compares
  the `--warn-emit-bytes` notes (parts included) and a refusal's text. The one exception is held to exactly the P4 clause's bytes, so
  the check goes red when the kit reports them and the exception is then deleted.
- limits.md 8.3 paragraph 1 names the replaced pieces and the known exception.
- A compound's PART can take a vector form and the P4 clause: `--no-captures --pattern '(?i)(?:^|[^\w])foo(?:[^\w]|$)'` quotes one part
  211 bytes short at x86-64 and x86-64-v3 (review r398 F2); the compound is declined and the shipped figure is equal. The check holds that
  cell (`PART_P4`). Not witnessed: a SHIPPED compound whose part takes a vector form, so the line that carries a part's record into its
  shell has no test and no sabotage row (r398 plant M4).

## Checks run

- Corpus count of the note's figure, before and after (`k264_evidence/census.py`, `census_before_after.txt`): before, every armv8-a and
  x86-64-v3 cell and 111 x86-64 cells moved; after, equal on all 37,782 cells but the 4 of the 2 patterns left (2 at each amd64
  target), each short by exactly its clause. The same with `--trace`, `--emit-main`, `-fno-comments` and `--encoding=utf8`.
- `make test-memfn-simdfloor` with the new check: 41,539 passed, 0 failed; 12,606 cells compared at each target.
- The same check on the compiler before the fix: 25,352 failed. It is red without the fix.
- The long `(?<timestamp>..` pattern stamps `exact 1458487` at SIMD off, armv8-a and x86-64-v3 (before: 1458487, 1458488, 1458490).
- Default output: `scripts/emit_sweep.py`, base a6be0a10f against this tree, 8,924 patterns, two engines, the program listing, facts,
  messages, 523 `.rxt` sources and the `--list` dumps: 0 movers.
- `make strict` clean. `test-memfn-guarded`, `test-memfn-targets`, `test-core`, `test-codegen`, `test-registry`: rc 0. The document
  lints (`test-spec-history`, `test-plan-lint`, `test-doc-lint`, `test-claudemd-size`): rc 0.
- `m6read_check_sab_anchors.py`: all anchors resolve; `cloud_population.sh` green after the mech table was reweighted.
- Sabotage S5760 to S5764 (TARGETS value, FORMS value, call line, moved header, splice): written, NOT yet run; in the owed cloud run.

- REVIEW r398's repairs (lane k264fix, on `main` merged in): premise repeated, plant M1 passes the check before them (41,539, 0 failed).
  With them `make test-memfn-simdfloor` reads 41,542 passed, 0 failed (3 new part cells). Mech: S5765 (plant M1) DETECTED, 2 fail (the
  `--emit-main` cell at both amd64 targets); S5763, re-anchored on the new primitive, DETECTED, 84 fail. `emit_sweep.py --ref main`:
  0 movers on every stream (8,924 patterns). `make strict` and the four document lints: rc 0; anchors, `cloud_population.sh` and the
  reach-arm lint green. The mech shard table is regenerated.

## State at handoff

- Branch lane/k264, committed. Rulings files (k264, k264fix): empty at launch and at the end; no entry applied.
- Left on K264: the P4 clause, the kit's request R-65 (up to 2,075 bytes seen).
- r398: F1-F5 and F7 done; F6 accepted as ruled.
- OWED, not waited for: cloud test `k264b`, and cloud mechrows over S5760-S5765 and the twelve older rows on the same code
  (S700, S702, S703, S1293, S1871, S1872, S1895-S1899, S3572), at the branch tip; this report's commit is that tip.
