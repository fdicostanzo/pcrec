# readfix: review r338's repairs, and K251, K252, K253, K254, K256 (2026-12-24, lane readfix, opus)

## Summary

r338's findings F8 to F18 are repaired in one commit. The five bugs all repeated on the starting build (de8f99204) and are
fixed, one commit each. None needed a redesign. K255 is untouched.

- **r338.** The record and spec sentences; the `closure_real` comment; and the tests that could not fail, each now shown
  red under the fault it could not see (an absolute path from a relative entry, a count of 3, a half-read analyzer input, an
  internal error that names an emitted identifier).
- **K251.** A pinned `include` line whose file does not parse keeps its edge and digest, so the pin is compared. A pin with
  no digest to compare is refused, never passed.
- **K252.** The artifact includes its header under the name it was written to (`pcrec_sb_verbatim`). The entry counts the
  eight places where caller bytes enter an artifact; this was the one unsafe place.
- **K253.** `main` asks once, after every form, whether stdout was written (`output_done`); five separate checks are gone.
- **K254.** One printer (shared/message.c) escapes control characters and bytes that are not UTF-8, for `pcrec`, for the
  library's note about a file, and for `pcrec-analyze`, which had the same fault.
- **K256.** The refusal of an unreadable file reads `asker.rxt:3: path: cannot be read: reason`, the innermost asking line,
  for `lib` and `include`, looked up or read, at any depth.

A caller sees: new refusals (K251, K252), exit 1 on a cut output (K253), other message text (K254, K256). No abi bump.

## Decisions

- **For main to look at: K256 is not the entry's fix shape.** The entry asked for `rxt_fail` by the line's own reader. A
  line's own refusal is one a reader of fragments may pass over, and K234 rests on this one never being passed over. So the
  asking line travels with the file and the refusal stays the read's failure.
- **K251 goes further than the entry.** The `include` lines ahead of the bad line in a broken fragment are edges too, so a
  chain through a broken fragment counts for the every-chain rule, and `--include-block` can reach a file through one. The
  pins of an analysis file found through `-I` are not verified; it brings no code, and the spec says so.
- **K252 goes further.** A header name holding `"` or a line break is refused: `#include` cannot name it, and the `.c` did
  not compile before either.
- **K254 changes two existing pins.** The K240 rows of tests/cli expected the raw 0x01 of a path in the message; they now
  expect `\x01`. They still go red on K240's fault. A backslash is not escaped, so the printed form is for reading and is
  not unambiguous (spec, cli.md 3.1). `pcrec_error.msg` keeps the raw text: escaping is the printer's.
- **K254's printer allocates nothing.** The first form called `malloc` and tests/core/alloc_calls_check.py refused it,
  rightly: the message may be that memory ran out. A message over 8191 bytes is now cut and ends in ` ...`.
- **K256, long paths.** `pcrec_error.msg` holds 256 bytes. Where both paths are long, the asking file's path is cut at its
  front; its line number and the reason stay whole.

**A mistake of this lane, repaired.** The commits of K251, K252 and K253 each left old OPEN copies of entries in
known_issues.md beside the FIXED ones. ad35a2e6d removes them. The file was then compared with the base entry by entry: 257
entries in the same order, and only the ones this lane meant to change differ.

## Checks run

Local, on the dev box, at most 3 processes. "Final" is a34c03e9a, the last commit that changes code or tests.

| check | result |
|---|---|
| the five repros on the starting build | all repeat |
| `make strict` | clean, final |
| test-rxtsource, test-core, test-cli, test-code, test-findings, test-resource, test-alloc | green, final |
| scripts/emit_sweep.py against de8f99204 | 0 movers in all eleven streams, stderr included: 8,341 patterns, 504 files (40 of them compile); final |
| new rows S5334 (K251), S5335 (K251), S5336 (K252), S5337 (K253), S5338 (K254), S5339 (K256) | each DETECTED |
| rows whose anchors moved: S1760, S5218, S5278, S5286, S5311, S5312 | re-anchored with the same plants, each DETECTED |
| S5078, S5315 (their code is near these changes) | each DETECTED |
| tests/cli/message_check.py | 49 messages pass; on the starting build its first form failed 45 of its 46 |
| tests/cli/stdout_full_check.py | 60 options, 287 runs that print, pass; red on the starting build |
| test-cloud-population, check_sab_reach_arms, m6read_check_sab_anchors | green |
| test-spec, spec-history, plan-lint, doc-lint, claudemd-size | green |
| scripts/summary_lint.py --drift | 0 red; one drift, search_kit.md against memfn/docs/requests.md, not this lane's |

Limits. The permission rows (mode 000) skip as root; the K256 rows on a loop of links do not. S5335's test reads
/proc/version, so it is Linux only. The output listings (`--list-source` and the like) go to stdout and were not part of
K254. An operand that `path_stat` refuses still has no `[value-shape]` tag, as K239's entry records.

## State at handoff

STATE: done. Branch lane/readfix, cut from de8f99204. Owed: the full suite, main's, in the cloud. Rulings file: empty at the
last reading. Merge note: tests/ci/cloud_mech_shards.tsv was regenerated here and conflicts with any lane that adds a row;
regenerate it (`make cloud-reweight KIND=mech`).
