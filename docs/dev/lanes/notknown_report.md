# Lane notknown: a failed file call is not an absent file, for every error (K234)

## Summary

K234 is fixed as ruled. ENOENT, ENOTDIR and ENAMETOOLONG mean "not there"; every other error refuses, and the message
names the path and the cause (`PATH: cannot be read: Too many open files`), "out of memory" only for ENOMEM. Before, a
process with no free descriptor compiled the built-in analysis in place of the caller's file, exit 0. The branch is cut
from lane/oom2 at a32d8ad15, which must land first. K234's entry is not in this branch (it was written on main), so main
marks it.

## What was built

- **The answer carries its cause.** `pcrec_ks_there` (src/core/ksrc.c) reads `errno` first and returns `{is, why}`. The
  closed list is the three "not there" errors.
- **One way out, the memory one.** `pcrec_arena_lose(arena, why, text)` takes `pcrec_arena_nomem`'s jump with the cause
  and the text beside it. The `lost` side channels that oom2fix added for the file's name are deleted: the text now
  travels with the jump.
- **No internal retry absorbs it.** A compile's file failure has its own fit label (`FIT_L_UNREAD`, with the "broken"
  ones). As an ordinary refusal it read "this unroll factor does not fit", and another factor shipped.
- **`errno` at each caller**: it is read before any fclose, free or stdio call; the read loops take it before the close.
- **Long paths**: a path longer than 128 bytes is named by its end, so the reason fits the 256-byte message.
- **Spec**: cli.md 1.1.2 (new 1a), 1.1.2's diagnostic form, match_api.md 8.1 and 8.2, findings.md's failure table,
  rxt_format.md's `include` row.

### What changes for a caller

Measured with the old and new command line, the first `-I` directory being the bad one and a good one after it.

| case | analysis: before -> now | `lib` file: before -> now |
|---|---|---|
| directory missing, a plain file, name too long, `/dev/stdin` | skipped -> skipped | skipped -> skipped |
| directory is a loop of links | **skipped -> refused** | **skipped -> refused** |
| directory mode 000 | **skipped -> refused** | **skipped -> refused** |
| directory searchable, not listable (111) | **skipped -> refused** | found -> found (looked up by path) |
| directory listable, not searchable (444) | refused -> refused, cause named | **skipped -> refused** |
| the file is a loop of links | refused -> refused, cause named | **skipped -> refused** |
| the file is a dangling link | refused -> refused | skipped -> skipped |
| the file is unreadable, or its read fails | refused -> refused, cause named | refused -> refused, cause named |

- **Also skipped -> refused**: an `include`d fragment that cannot be read. The entry was compiled and listed as if the
  fragment held nothing, exit 0. `--list-analysis` with a looping `-I` refuses too.
- **Only the wording changes**: an operand that is unreadable or a loop (it was "not an existing file"), a measurement
  set file, `--include-block`. `--measures` of a file whose read fails said "no 'header' section"; it now says why.
- **stdin**: a file on stdin still works as the operand and a pipe is still refused as not a regular file. By reading,
  not run: `/dev/stdin` redirected from a file under a directory the user may not search now refuses if it has an
  `include`, because the path cannot be resolved.

### Tests

- `tests/core/alloc_check.c`: every file call of the W10 rows also fails with EACCES, ELOOP, EIO and EMFILE. New W11
  lowers `RLIMIT_NOFILE` for real, from 3 up until the entry answers: four rows, a shadowing analysis and a library two
  directories hold among them. Each is refused by name at 3 and gives the right text from 4.
- `tests/core/cli_alloc_check.py`: the same errors through the command line, 255 failed calls.
- `tests/cli/run_cli_tests.sh`: 28 cases on real files (the table above). The permission cases need a user who is not root.
- Red before, on a32d8ad15 with these tests: alloc_check 139 findings, 32 of them listings that answered whole and 8 with
  short or other text; W11 red on all four rows; 15 of the CLI cases red. Green after.

### Sabotage rows

- S5277 (every error but ENOMEM is "absent"), S5278 (an unopened fragment is passed over), S5279 (the unroll ladder
  absorbs it), S5280 (every cause reads "out of memory").
- Re-aimed because their lines moved: S5214, S5215, S5218, S5219, S5253, S5254, S5255, S5261, S5262, S5263.
- Planted by hand in scratch copies, running the injector script alone: S5277 to S5280 and S5215 are red. The other
  re-aimed rows were not planted here; the cloud mechrows run asks all fourteen.

## Checks run

On the branch, all green unless said:

| check | result |
|---|---|
| make strict | clean |
| test-core | 55 passed, 0 failed |
| test-alloc | 58 witnesses and the command line, 0 failed (2m06s) |
| test-resource | 165 passed, 0 failed |
| test-cli | 0 failed |
| test-rxtsource, test-findings, test-knowledge, test-registry | 0 failed |
| test-memfn-arch, test-doc-lint, test-plan-lint, test-spec-history, test-claudemd-size, test-cloud-population | 0 failed |
| test-codegen | 22 of 23 scripts; the red one was my first S5278 (its text named `EACCES`, which no source had). Re-aimed, and that script alone is green (365 passed). The whole section was not run again. |

Cloud test, asan, ubsan and mechrows are dispatched as the last act; their verdicts are not known here.

## STATE AT HANDOFF

- Branch lane/notknown, on lane/oom2 a32d8ad15. Nothing uncommitted but the manager's two files.
- Rulings applied: none; notknown_rulings.md is empty.
- After landing: mark K234 fixed on main. If the shard table conflicts, regenerate it (`make cloud-reweight KIND=mech`).
- Scratch: `scratch/notknown/` holds the base build and plant copies, and can go.
