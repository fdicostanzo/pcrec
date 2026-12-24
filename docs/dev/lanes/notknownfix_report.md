# Lane notknownfix: review r324's fixes on K234

## Summary

All FIX-NOW items of review r324 are in, except F6, which is not one function and went to K239's neighbour list, as the
ruling allows. A readable file below a directory that may not be searched builds again (F1). Main (with lane/oom2) is
merged in. K234's entry is marked fixed.

## Decisions

- **F1, the fallback.** `reach_real` (src/parse/rxt_source.c) makes its own `realpath` call and takes the path as spelled
  for every error but want of memory. Reproduced first on the merged build: `-o - g.rxt`, the same with a `lib` line and
  `--list-callouts` gave exit 1 below a directory of mode 600; all three build now.
- **Stop rule: no failed call chooses another file.** The key is asked for after the search has chosen the file, and no
  search reads it. An `include` line still refuses there, as before K234, because it needs the real path; cli.md 1.1.2
  says so.
- **One step beyond the review.** With the fallback, asking twice for one file's key could give two spellings if only one
  call failed; the digest a `sha256` pin is held to would then not be found, and the pin would pass unchecked. The library
  walk now asks once for each path it reads and keeps the answer (`closure_seen`). By reading; no run showed it.
- **The exemption** is one row in `tests/core/file_call_fallbacks.tsv` (file, function, reason), read by three checks.
  `alloc_check.c` and `cli_alloc_check.py`: a listed call must answer whole and leave nothing behind, want of memory still
  refuses, and a row that no trial meets is red. `file_calls_check.py`: a listed function makes exactly one file call, so a
  second one cannot hide.
- **F2, F3.** The K234 block of the CLI suite compares path and reason. New cases: `--measures` of a file whose read fails,
  and three builds below the shut directory. Both guards print a SKIP line.
- **F4.** A compile's failed file call names its path for want of memory too, still labelled as memory. W10 fails file
  calls with ENOMEM as well and requires `: cannot be read: <reason>`. match_api.md 8.1 and cli.md 1.1.2 agree.
- **F5.** Each W10 row and each command line row has its own figure of file calls; a row of 0 must make none. W11's library
  row reads its source before the limit is lowered, so it is refused at the library in the first directory; every W11
  refusal must name its file.
- **F7, F9, F11.** The spec sentence, the two stale comments, and the doubled blank line. The helper of F11 was not built:
  F4 did not touch those lines.
- **Also:** `tests/core/memgate/mg_drv.c` lacked three of the injector's file calls (`readdir`, `stat`, `lstat`); added with
  the new symbol. Its self-test passes, 21 of 21.

### Sabotage rows

S5286 (F1 undone), S5287 (a refusal names the bare entry), S5288 (a measurement set's failed read is not asked for),
S5289 (want of memory drops the path). The shard table is regenerated.

## Checks run

Each plant was made in a scratch export of dbd7e080c and the scripts run on it. A dash: not run.

| plant | file_calls_check | alloc_check | cli_alloc_check | K234 block |
|---|---|---|---|---|
| none | green | green | green | green |
| C1: the bare entry is named (S5287) | - | - | - | red, 5 cases |
| C2: a long path is dropped | - | - | - | red, 1 case |
| P6: the set's failed read (S5288) | - | - | - | red, 1 case |
| the exemption names a function that is not there | red | red | red | - |
| the listed function makes no file call | red | red | red | red, 3 cases |
| a second file call in the listed function | red | - | - | - |
| F1 undone (S5286) | green, as it should be | red | red | red, 3 cases |
| F4 undone (S5289) | - | red | green | - |
| S5277, every error is "absent" | - | red | red | - |

alloc_check here is its W5, W10 and W11 part (`--w5-only`).

| check | result |
|---|---|
| make, make strict | clean |
| test-core | 55 passed, 0 failed |
| test-alloc | 58 witnesses and the command line, 0 failed; 232 failed file calls of the command line, 32 of them answered whole by the fallback |
| test-resource | 165 passed, 0 failed |
| test-cli | 0 failed (427 PASS lines) |
| test-rxtsource, test-findings | 0 failed |
| sabotage anchors, field validation of the new rows, cloud population, reach arms | green |
| test-doc-lint, test-plan-lint, test-spec-history, test-claudemd-size, summary drift | green |

## State at handoff

- Branch lane/notknown. Rulings applied: R-1.
- OWED, main's at landing: cloud test, ubsan, asan and mechrows (S5286 to S5289 and the fourteen of lane notknown); the
  one-critic re-check of F1, F2 and the exemption. The four new rows were planted by hand, not run through the matrix.
- Scratch: `scratch/notknownfix/` can go.
