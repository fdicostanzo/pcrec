# r324 notknown: code review of K234's fix 

STATUS: RULED (main, 2026-12-23); rulings at the end.

**Subject.** lane/notknown at 5ea3e294f, BASE a32d8ad15 (the lane's parent, lane/oom2). Frozen against main 8da0ecf2a. K234: only ENOENT, ENOTDIR and ENAMETOOLONG mean "not there"; every other failed file call refuses, naming path and reason.

**Verdict.** The mechanism is one, and it does what K234 asks: in 922 single injected failures plus 208 descriptor-limit runs no failed call was answered by a later directory, a built-in analysis or a retry. One healthy set-up is now refused (F1). Two checks cannot see the "names the path" half of the promise (F2). Lands after F1 to F3.

## Lenses as run
| lens | model | question | why |
|---|---|---|---|
| contract + adversary | opus | is any failed call still an answer, any healthy set-up refused, any path or reason wrong? | caller-facing contract; a trust question at every file call |
| general form + check adequacy (also: sibling of a family, unlocks) | opus | one mechanism or two; can each check fail for the reason it states? | bug fix; 14 sabotage rows new or moved |
| plants, base/subject identity, trial merge | coordinator | | 35 plants built and run here |

Caught by contract: F1, F4, F6, F7, F8. By checks: F2, F3, F5, F9, F10. No overlap.

## Findings

**F1 (CONTRACT-1, CONFIRMED, answer: a working build is refused). Proposed FIX-NOW.**
Run in a directory whose parent may not be searched (a shell started by su/sudo below another user's 0700 home), all files readable, relative operand: `pcrec -o - g.rxt` gives rc 0 on BASE and `g.rxt: cannot be read: Permission denied`, rc 1, on SUBJECT. Same for a file with a `lib` line and for `--list-callouts`; `--list-source` still works. This breaks "no compile that succeeds today with readable files changes", and the message is false: the file was read.
Cause: `reach_real` (src/parse/rxt_source.c:4613) asks `realpath` only for a KEY for a file already read, and its comment says the path itself is the key when it does not resolve; `rxt_realpath` now refuses first. The ruling's list answers "is it there?", and this call does not ask that.
Tried here (R/fix): `reach_real` falls back to the path for every error but ENOMEM. The four command lines above are byte-equal to BASE again (the `include` one is refused on BASE too), and the K234 block stays 27/27. BUT W10 and `cli_alloc_check.py` go red (36 trials in 4 W10 rows, 8 findings in the CLI check): both demand that EVERY failed file call refuses, and these answer whole with the right text. So the fix also needs a declared exemption for this one call, with its reason (as NEED_NOT has), and a witness for the 0700 parent. Two spellings of one library under the fallback: same duplicate refusal as BASE (one case).
This needs main's ruling, since K234's text read literally ("every other error") covers this call. The alternative is to keep the refusal, say "cannot be resolved", and drop the no-change promise for this set-up.

**F2 (CHECKS-1, CONFIRMED by plants C1 and C2). Proposed FIX-NOW (tests).** No check compares the PATH a refusal names, except for want of memory. Plant C1 (the resolver names the bare entry instead of the directory or file) and C2 (a long path is dropped, leaving `...: cannot be read`) both pass all three nets: alloc_check, cli_alloc_check, the K234 block. Fix: `nk_case` and `nk_ask` compare the path too; the case already knows it.

**F3 (CHECKS-4, CONFIRMED by plant P6). Proposed FIX-NOW (one case).** A measurement set whose READ fails after a good open: the code is right (`--measures=/proc/self/mem` gives `Input/output error`; BASE said "no 'header' section"), and nothing tests it. The injectors reach no read. The source reader's `ferror` has one witness, the `/proc/self/mem` case (P4 is caught there alone), which vanishes without a SKIP line where /proc is missing, as the permission cases do for root. Fix: one `--measures` case, and a SKIP line on both guards. (P8, the same plant in `pcrec_ks_derived_section`, also survives; the parse that follows meets the same error, so it matters only for an error that goes away. NOTED.)

**F4 (CONTRACT-2, CONFIRMED). Proposed FIX-NOW (small) or DOC.** For ENOMEM a compile drops the path it has in hand: `pcrec_arena_lose` guards with `why != ENOMEM`, so the user reads "out of memory compiling this pattern (... shrink the pattern ...)". cli.md 1.1.2p1a promises path and reason and lists memory among the causes; match_api.md 8.1p1 excepts it. The two spec sentences disagree. Preferred: use `said` when there is one, keeping the memory label; else carry the exception into cli.md.

**F5 (CHECKS-2 and CHECKS-3, CONFIRMED from the clean log). Proposed FIX-NOW (tests, small).** (a) W10's file-call floor is a SUM (347, floor 150) and one row makes 189 of them, so every other row could fall to 0 unseen; `cli_alloc_check.py` has the same shape, and its comment "measured below" points at no figure. Use a per-row expectation. (b) W11's row "a library that two directories hold" is refused at the ENTRY file's open (`s.rxt`), never in the library search, which uses `stat` and needs no descriptor. Every W11 row meets one refusing limit (3). Parse first and then lower the limit, or drop the row.

**F6 (CONTRACT-5, CONFIRMED). Proposed PLAN (or FIX-NOW if cheap).** The refusal of an unreadable `include` lost where it was asked: BASE `inc.rxt:1: 'include "no/l.rxt"' names no readable file`, SUBJECT `no/l.rxt: cannot be read: Permission denied`. In a nested set nothing says which file asks. Also, the operand is refused without the `[value-shape]` tag by `path_stat` and with it by the reader.

**F7 (CONTRACT-4, CONFIRMED). Proposed DOC.** cli.md 1.1.2p1a's "only when" omits a case the code has, on both trees: a library name that is a DIRECTORY is passed over and the next `-I` answers. Add "or names something that is not a regular file".

**F8 (CONTRACT-3, CONFIRMED, older than the change). Proposed NOTED.** `pcrec_ctx_fail` rewrites the prefix placeholder (byte 0x01 then q or Q) inside a path in the message: directory `no\x01q` reads `nomyfn`. BASE does the same in its own refusals. Only such paths.

**F9 (CHECKS-5, latent, by reading). Proposed PLAN, with K228/K235's compound.c work.** `failed_unread` is a third boolean beside `failed_nomem` and `failed_internal`; `broke_say` (compile.c:3331) turns it into INTERNAL, and compound.c re-raises that as an ordinary refusal. No part opens a file today, so nothing reaches it. General form: one per-arrival cause enum that `PcrecBroke` shares, so the compiler names a reader that forgot a value. Trigger: the fourth cause, or the first file read inside a part. Stale comments to mend now: `PcrecBroke` (internal.h:386, two causes) and "Both are read at one place" (internal.h:5575).

**F10 (CHECKS-6, CONFIRMED, older than the change). Proposed: file as a bug (D203).** `pcrec-analyze` takes a failed read for the end of the file: a directory or `/proc/self/mem` as input gives rc 0 and a whole bundle, `bytes 0`, the empty string's sha256 (analyze/count.c:973, no `ferror`). Same class as K234. `--check` says "not found" for a file it may not read (analyze/main.c:303). `file_calls_check.py` scans neither analyze/ nor read calls. A sibling by reading only: the harness lever `harness_measures_load` in cli/main.c.

**F11 (CHECKS-7). Proposed NOTED, or taken with F4.** Three copies turn a lost run into `err` (find_list_run, pcrec_meas_list, source_lost); one helper would serve. rxt_find.c:238 answers a lost run as memory; right today, since its body opens no file. A doubled blank line in rxt_source.c.

## PROBED-AND-HELD
- Identity: 376 `.rxt` files x (`--list-source`, build) on BASE and SUBJECT: 752 comparisons, 0 differ, exit codes included.
- Contract: 14 command lines, 922 injected failures (EACCES, ELOOP, EIO, ENOMEM, ENOENT; reads failing at byte 0 and 20), 208 EMFILE runs, 6 retry runs, about 120 real-cause command lines per tree. Apart from F1 and F4, every not-known failure refused with the right path and reason. ENOENT runs were checked only for no crash.
- `a->why` and `a->said` are not stale across nested runs; `said` outlives the jump; `errno` is read straight after each of the 16 asks.
- Readers of the failure flags and all 11 `pcrec_arena_run` sites: table in checks_findings.md.
- Clean SUBJECT: alloc_check rc 0, cli_alloc_check rc 0, K234 block 27/27; the block on BASE: 15 of 27 fail.
- Rows: S5277 to S5280 and the ten re-aimed rows, each planted and run through the scripts of the `resource` arm (W5, W10, W11 and the CLI check): 14 of 14 caught.
- One plant per reader or exit (P1 to P19): 17 caught; P6 and P8 not (F3). P4, P14, P15 and P16 are caught by the K234 block alone.
- The sabotage anchor check, file_calls_check, the cloud population check and test-spec-history pass in a clean export. Not run: `make test`, the sabotage matrix itself, test-codegen.
- FREEZE DRIFT: main went 8da0ecf2a -> 43ea58531 during the round. It touched src/core/ksrc.{c,h} and rxt_source.c (the name rule moved to shared/ks_name.h; the wording "an ... directive") and added D227 addendum 1; nothing there bears on K234 or on a finding.
- For the landing: a trial merge with that main conflicts only in documents and tables: known_issues.md, the lanes history list, and tests/ci/cloud_mech_shards.tsv (regenerate it). The merged sources build; the K234 block, file_calls_check and ksrc_deps_check pass on them; F10 is still there. No suite was run on the merge. lane/oom2 is not in main, so this branch brings it along.

## By id
CONTRACT-1 F1, -2 F4, -3 F8, -4 F7, -5 F6. CHECKS-1 F2, -2 F5, -3 F5, -4 F3, -5 F9, -6 F10, -7 F11. All 12 placed.

## Lessons proposed
- A closed list that answers one question ("is it there?") must not be applied to a call that asks another. Review drill: for each converted call, what does its failure mean, and did the caller have a correct fallback?
- A check that holds "every failed call refuses" makes a call with a right fallback look like a defect; such a check needs a declared exemption list from the start.
- A refusal that promises two facts (path, reason) needs both compared.

## Rulings (main, 2026-12-23)
- **F1 FIX-NOW: the fallback.** `reach_real` asks for a KEY for a file already read, not "is it there?", so K234's list does not apply. It falls back to the path for every error but want of memory. K234's ruling text is read so from now on: it governs the calls whose failure decides WHICH file answers. The checks get ONE declared exemption, named by call site with its reason, counted, and red when it matches nothing. A witness: a 0700 parent, all files readable.
- **F2, F3, F5 FIX-NOW** as proposed. F5: a figure per row, not one sum; the library row reaches the library search or goes.
- **F4 FIX-NOW:** name the path when there is one, keep the memory label; match_api.md 8.1 and cli.md 1.1.2 then say the same.
- **F6 FIX-NOW if it is one function** (the asking file and line kept in the message, and the tag alike on both paths); else a line in K239's neighbour list, and say so.
- **F7 FIX-NOW** (one spec sentence). **F8** filed as K240. **F9** joins K235, with the two stale comments mended now. **F10** filed as K239. **F11** the doubled blank line now; the helper with F4 if F4 touches those lines.
- Landing: after lane/oom2; merge main, regenerate the shard table, run test, ubsan, asan and mechrows in the cloud. A short re-check of F1, F2 and the exemption by one critic, not a full round.
- Process: accepted as SC-58 (price one plant run first), CHECK-37 (one plant per promised fact), GEN-5 (a list ruled for one question).
