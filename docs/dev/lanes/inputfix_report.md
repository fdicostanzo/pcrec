# inputfix: K246, K247, K239, K240, four faults in how pcrec reads its input files (2026-12-24, lane inputfix, opus)

## Summary

All four repeated on the starting build (6cbedcd2e) and are fixed, one commit each, each at its class.

- **K246.** `closure_walk` (src/parse/rxt_source.c) refuses every `lib` line it cannot resolve, a missing file and
  `<store>` alike, naming the file and line that holds it. The entry file's own pre-check is deleted. Sites: the two
  `continue`s of that walk, no sibling.
- **K247.** The closure and the fragment reader share one identity, `file_key`: the real path. One library is read once
  and gives its names once. A refusal spells it as the first line that reached it. Of the three file identities in the
  reader (fragments, reach graph, closure) only the closure's asked the spelling.
- **K239.** Seven functions of src/, cli/ and analyze/ read a file (9 calls). Five asked `ferror`; the analyzer's
  `read_whole_file` and the harness lever's loop did not. `pcrec-analyze` now refuses in all six forms and on stdin, exit
  2, nothing written, with the system's reason; `--check` gives the reason for a file it may not read.
- **K240.** `pcrec_ctx_fail` renders the prefix placeholder in an internal error alone.

Emitted bytes: 0 movers. A caller sees: a new refusal (K246), builds that were refused (K247), analyzer exit codes (K239).

## Decisions

- **A link from another directory is read a second time (K247), beyond the ruled shape.** Its own `lib` lines resolve
  beside the link, so with the real path alone the second reading's lines would be passed over without a word, K246's
  class again. Its definitions are entered once. It is the rule fragments already had.
- **K240 is not the ruled shape.** The brief asked for the placeholder to be rendered in the format string. No format
  holds it. Counted: 462 calls of `pcrec_ctx_fail`, 132 insert a string or a character; 79 are internal errors, whose
  arguments are the compiler's own text and the only ones that name an emitted identifier; 53 are refusals and none names
  one (by reading each). So a refusal is left as written. The comment there says what a refusal that comes to name
  one must do. The change reads `failed_internal` and does not touch the failure causes (K235's lane).
- **Order of refusals (K246).** `lib` lines are refused in the order they are read. A file with a bad library on line 1
  and a missing one on line 2 used to report line 2 and now reports line 1.
- S5078 is re-anchored: the record of a library's digest moved into `closure_enter`. Same plant, same witness.

## Neighbours not done

- From K239's entry, wording only, none one line: the refusal of an unreadable `include`d file or library does not say
  which line asks for it (three askers); an operand the command line's `path_stat` refuses has no `[value-shape]` tag
  (`path_stat` also serves `-o`, where the tag would be wrong). Both stay in the entry.
- Seen, not filed: `analyze/` does not check `malloc`/`realloc` (`read_whole_file` and others), so a huge input that does
  not fit ends in a crash, not a refusal.

## Checks run

Local, on the dev box, at most 3 processes. "Final" is the last source commit, 8f4fbe6b3; "before" is the commit ahead of
it, which differs in one condition of `file_key`.

| check | result |
|---|---|
| repros of the four on the starting build | all repeat; the K246 and K247 rows run on that build: 8 of 13 red, the other 5 are controls or build there too |
| `make strict` | clean, final |
| test-rxtsource, test-core, test-cli, test-code, test-resource | green, final |
| test-alloc | green, final. It was red on the commit before: a fragment's `lstat` had gone, and with it a trial; the last source commit puts it back |
| test-findings, test-registry, test-knowledge | green, before |
| tests/compound/run_part_measures.sh | 17 of 17, final |
| test-cloud-population, doc-lint, plan-lint, spec-history, claudemd-size | green |
| scripts/emit_sweep.py, whole corpus against 6cbedcd2e | 0 movers in every stream, 8,341 patterns, 504 files (before); the composition stream again: 0 movers (final) |
| sabotage rows S5310, S5311, S5312, S5313, S5314, S5315, and S5078 | each DETECTED, final (S5310 first read UNREACHED: its reach text named a label I had changed) |
| scripts/m6read_check_sab_anchors.py | rc 0 |

S5314 is caught by the text check (`file_calls_check.py`); the run that shows the wrong bundle is
tests/findings/run_analyzer_tests.py, in `make test`, which no matrix arm runs. A failing read is a directory (any user,
root too) and /proc/self/mem where it exists. The render of an internal error (K240) has no test of its own, as before:
nothing on the command line raises one that names an identifier.

## State at handoff

STATE: done. Branch lane/inputfix, cut from lane/train1. Owed: the full suite, main's, in the cloud. Rulings file: empty
at the last reading. Merge note: tests/ci/cloud_mech_shards.tsv was regenerated here (S5310 to S5315) and will conflict
with any lane that adds a row; regenerate it (`make cloud-reweight KIND=mech`).
