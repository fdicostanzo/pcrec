# checks findings (r324 notknown)

## Findings

Summary: the answer to "is it there?" is one mechanism (`pcrec_ks_there`, asked at 16 places). The reason's way out is one exit with two entry names (`pcrec_arena_lose`, `pcrec_arena_nomem`), and it ends in three parallel booleans that one onward reader squeezes into two values (CHECKS-5). No reader gives a wrong answer today. The checks prove "refused, with the system's reason"; they do not prove "names the path" (CHECKS-1), and two of their guards are weaker than they read (CHECKS-2, CHECKS-3).

**CHECKS-1. No check compares the PATH that a non-memory refusal names (promise b, second half).** CONFIRMED by reading; the plants below would show it. Severity: maintenance (a wrong path would ship unseen). Effort: small. Blast radius: tests only.
- `tests/core/alloc_check.c` W10_FILE (child, `strstr(w10_err.msg, why)`) and W11 (`strstr(.., strerror(EMFILE))`) look for the reason only. `cli_alloc_check.py` `file_errors` asks `os.strerror(e) not in err` only. `run_cli_tests.sh:2907` `nk_ask` cuts everything before `cannot be read: ` away with `sed`.
- The only path comparisons are the ENOMEM texts of `cli_alloc_check.py` `rows()` (`u0.rxt`, `outdir`, and the `.rxt:0:` source texts). They reach `path_stat` and the source reader, never a resolver stop.
- So `ks_probe_dir`'s choice of directory or file (`src/core/ksrc.c`, `ks_unread(w, k->entry_match == KS_ENTRY_EXACT ? dir : path, there.why)`) and the shortened long path have no witness.
- Fix: `nk_case` takes the expected path too; the case already knows it (`$2`, or `$2/log.rxt`).
WANT PLANT: src/core/ksrc.c, exact before `return ks_unread(w, k->entry_match == KS_ENTRY_EXACT ? dir : path, there.why);`, exact after `return ks_unread(w, entry, there.why);`, should be caught by ac / cli / k234 block; I expect none of them to.
WANT PLANT: src/core/ksrc.c, exact before `n > room ? path + (n - room) : path, pcrec_ks_why(why));`, exact after `n > room ? "" : path, pcrec_ks_why(why));`, should be caught by the k234 block's "after a long path" case; I expect it to survive.

**CHECKS-2. W10's file-call floor can be met by one row, so it hides the loss of all the others (K35).** CONFIRMED from R/plants/CLEAN/ac.out. Severity: maintenance. Effort: small. Blast radius: tests only.
- `MIN_FILE_CALLS = 150`, measured 347 as a SUM over rows. "an analysis file in the unroll ladder" alone makes 189. If the library, shadow, operand, reach and measurement rows (11, 12, 21, 9, 2, 14, 2) all fell to 0 file calls, the floor would still pass.
- A row with 0 file calls prints PASS with "0 file calls by 4 errors", the same line as a row that never had any.
- `cli_alloc_check.py` has the same shape: `MIN_FILE_TRIALS = 100` over all rows (255 measured in CLEAN/cli.out). Its comment says "measured below" and no figure is there. Its inner loop also lacks the `else` ("raise LIMIT") that the allocation loop has.
- Fix: a per-row expectation (a `W10Row` field "makes file calls", checked nonzero) in place of the sum.

**CHECKS-3. W11's row "a library that two directories hold" never reaches the library search at the limit.** CONFIRMED from R/plants/CLEAN/ac.out. Severity: maintenance (a check that does not test what its name and comment say). Effort: small. Blast radius: tests only.
- Observed: `TEXT W11 a library that two directories hold, limit 3: [value-shape] .../s.rxt: cannot be read: Too many open files`. That is the ENTRY file. At limit 4 the row answers. Expected from the comment above `w11_run`: "the search that a later directory ... could answer is where another file's text would show".
- Every row meets exactly 1 refusing limit (3), because each file is closed before the next is opened. So W11 tests the FIRST descriptor each row takes and nothing after it. The library row and the operand row therefore test one site, the entry's `fopen`; only the shadow row meets a search.
- A library is looked up by `stat`, which takes no descriptor, so EMFILE cannot send that search on at all. What could fail is the read of `dd.rxt` after it.
- Fix: parse the entry first, then lower the limit before `pcrec_rxt_source_resolve`; or drop the row and say why.

**CHECKS-4. A read that fails after a good open (`fread`/`getc`, then `ferror`) has one witness, it can vanish silently, and the measurement reader has none.** CONFIRMED (coverage by reading; behaviour run). Severity: maintenance. Effort: small. Blast radius: tests only.
- `tests/core/alloc_inject.h` wraps fopen, opendir, readdir, stat, lstat and realpath, not reads, so neither injector reaches the three `ferror` sites (`ksrc.c:573`, `rxt_source.c:1101`, `ks_measures.c:813`).
- The one witness is the block's `/proc/self/mem` case (an analysis, a library). It is guarded by `[ -e /proc/self/mem ] &&` with no SKIP line, so on the Mac it disappears unseen. The permission cases (`id -u` != 0) are silent too; that repeats line 2849 of the same file.
- `ks_measures.c:813` is right today: `--measures=/proc/self/mem` gives `cannot be read: Input/output error` on the subject, where base gave `no 'header' section`. No test asks it.
- Fix: one `--measures` case in the block, and a SKIP line on both guards.
WANT PLANT: src/core/ks_measures.c, exact before `why = ferror(f) ? pcrec_ks_there(false).why : 0;`, exact after `why = 0;`, should be caught by the k234 block; I expect it to survive all three.

**CHECKS-5. The reason is carried by parallel lists, and one onward reader loses it: `PcrecBroke` has no "unread".** SUSPECTED, latent: no input reaches it today. Severity: maintenance. Effort: medium for the general form, small for the one reader. Blast radius: compile.c, compound.c, facts.c, internal.h.
- `compile.c:3331` maps every broken arrival but NOMEM to `PCREC_BROKE_INTERNAL`. `compound.c:236` re-raises that with `pcrec_ctx_fail(.., "%s", msg)`, and `fail_is_internal` reads the text: it does not begin with "internal error", so the parent gets neither `failed_internal` nor `failed_unread`. Its label is `FIT_L_OTHER`, the one a trial or a ladder may answer. That is K234's class one level up.
- Not reachable now: a part reads its walk's chain and set (`rxt_find.c` and `measures.c`, the `emit_in->meas` returns), so it opens no file. It would show with the first file read inside a part.
- The `PcrecBroke` comment (`internal.h:386`) still lists two causes, the `internal.h:5575` comment still says "Both are read at one place", and the landing's comment (`compile.c`, "an allocation that failed, a broken invariant of ours") does not name the third. The trace line for an unread file is `fb-nomem`.
- GENERAL FORM: one per-arrival field, `enum { NOT, NOMEM, INTERNAL, UNREAD }`, in place of the three booleans, and `PcrecBroke` as that same enum. `fit_labels`, the trace labels, `pf_force_one`'s three resets, `broke_say` and `walk_part` then read one value. It unlocks a new cause as one enum row, and `-Wswitch` at `compound.c:233` names the reader that forgot it. TRIGGER: the fourth cause, or the first file read inside a part; at the latest the filed K228 follow-up in compound.c, which edits the same switch.
- Small fix if the form waits: add `PCREC_BROKE_UNREAD`, and `case PCREC_BROKE_UNREAD: pcrec_ctx_unread(w->cx, w->err[i].msg);`.

**CHECKS-6. Siblings of the class still in the tree: `pcrec-analyze` reads a failed read as the end of the file, exit 0.** CONFIRMED; pre-existing, not made by this change. Severity: answer (a wrong analysis is written with a digest that vouches for it). Effort: small. Blast radius: analyze/.
- Input: a directory, or `/proc/self/mem`. Command: `R/subject/build/pcrec-analyze --name x --retrieved 2026-12-23 R/checks/s`. Observed: rc 0 and a complete bundle, `bytes 0`, `sha256 e3b0c442...` (the empty string's). Expected: a refusal naming the file and "Is a directory" / "Input/output error". Site: `analyze/count.c`, `read_whole_file`, `if (r == 0) break;` with no `ferror`.
- Wording sibling, same tool: `--check B FILE` with FILE mode 000 says "source ... not found", rc 2 (`analyze/main.c`; the bundle's own `fopen` at line 303 has the same text). It refuses, so only the reason is wrong.
- `cli/main.c` `harness_measures_load`: its `fgets` loop ends without `ferror`, so a read that fails part way is taken for a shorter set. SUSPECTED; it is the test build's lever. Its NEED_NOT reason ("refused, and no other file is tried") covers the open, not the read.
- Count (`grep -E` for stat, lstat, fopen, opendir, readdir, realpath, and fread/getc/fgets loops; src, cli, analyze, scripts/ksgen.c): 19 lookup calls in src and cli, all asked or listed with a reason; 3 `fopen` in analyze (2 with the wrong wording); 2 read loops with no `ferror` (analyze/count.c, cli's harness lever); ksgen.c's `slurp` refuses without a reason, which is not the class. `file_calls_check.py` scans src/ and cli/ only and counts no read calls, so it sees none of these.

**CHECKS-7. The landing's result is put into `err` by three copies.** Severity: maintenance. Effort: small. Blast radius: src/dump, rxt_source.c.
- `findings_dump.c` `find_list_run` and `measures_dump.c` `pcrec_meas_list` hold the same three lines (`rc = said ? -1 : 0; if (said) snprintf ...; else pcrec_sb_nomem`), and `source_lost` is a third spelling with its own fallback text. One `pcrec_arena_said(const Arena *, const char *nomem_text, pcrec_error *)` serves all three.
- `rxt_find.c:238` answers a false run with `pcrec_arena_nomem(w->a)`, while line 375 of the same file passes `why` and `said` on. It is right today, since `link_body` only copies, but it is the one place inside a file-reading walk that assumes "false means memory".
- One line each: `rxt_source.c` has a doubled blank line where `lib_alloc` was removed; `ks_analysis.c` tests `why` twice around `!src`, where one `if (why) {...; return KS_FILE_ERROR;}` says it.

### Readers, one by one

| reader | handles "unread"? |
|---|---|
| `compile.c` `fit_labels` + row 0 (`FIT_L_BROKEN`) | yes: propagates before any rung, probe or trial |
| `compile.c` `fit_trace_labels`, the rung table's `labels[]` | yes |
| `compile.c:3331` `broke_say` -> `compound.c:233` | NO: becomes INTERNAL, then an ordinary refusal (CHECKS-5) |
| `facts.c` `pf_force_one` | yes: resets all three; the fact is `absent`, `force-failed`. Its comment speaks of memory only. No fact reads a file |
| `syntax_dump.c:890` (`failed_nomem` only) | assumes memory; right today, a registry probe opens no file |
| `rxt_source.c` `parse_src`, `parse_entry`, `reach`, `resolve` | yes, by `why` and `source_lost` |
| `rxt_find.c:375` chain | yes |
| `rxt_find.c:238` link copy | assumes memory; the body opens no file (CHECKS-7) |
| `findings_dump.c:343`, `measures_dump.c:95` | yes, by `said` |
| `compile.c:559` subst, `cli/main.c:2439` clash, `cli/main.c:2932` escapes | assume memory; right, none opens a file |

## PROBED-AND-HELD

- `failed_nomem` / `failed_internal` / `failed_unread`: every reader in src, cli, analyze (table above); `pcrec_arena_run`: all 11 call sites; `KsAlloc`: all 8 initialisers (`ksgen.c` and `meas_store_check.c` pass NULL and take the refusal through `KsErr`).
- `a->why` / `a->said` cannot be stale: `pcrec_arena_run` resets both on entry, so an inner run that is lost and answered with `pcrec_arena_nomem` reports memory, not an older reason.
- `said` outlives the jump: it is made on the base arena (`ks_fmt`, `arena_strdup`), and each landing copies it into `err` before that arena is freed. The one stack text (`rxt_find.c:363`, `ferr.msg`) is used with no landing set and is formatted before the jump.
- `errno` is read straight after its call at all 16 `pcrec_ks_there` sites; no call sits between.
- Re-aimed rows S5214, S5215, S5218, S5219, S5253, S5254, S5255, S5261, S5262, S5263: each still makes the defect its header describes, on the same statement as before in its new spelling, and none depends on the new errors. The headers say "want of memory"; each plant now also drops the other errors, which widens the defect and does not change it. S5262's site can only see ENOMEM (a buffer opens nothing).
- S5277-S5280: each header matches its edit, and each named W10 row makes the call the edit breaks (file calls in the CLEAN log: shadow 12, reach 9, ladder 189). I have not seen built verdicts for them; that is the coordinator's run.
- Expected values: W10 and W11 take the reason from the C library's `strerror`, `cli_alloc_check.py` from Python's `os.strerror`, the K234 block from literals. None comes from `pcrec_ks_why`. The whole text compared against is the same binary's own unfailed run, which is right for "never another file's text", and the K234 fixture line proves that the second directory's analysis differs from the built-in one.
- K234 block, by reading and 3 runs: the dangling-link case expects `1:` (a refusal with no reason), which any exit 1 would satisfy; the message seen is `log.rxt:0: cannot stat .rxt source file`, so it names the file. `noread`'s library case expects `other` (exit 0, another text), which does not say whose text.
- `file_calls_check.py`: "asks at least once per call" lets one lost ask hide where a function also asks after `ferror` (3 asks for 2 calls in the source reader and the measurement reader). W10_FILE fails those opens, so the pair covers it.
- Behaviour, base against subject: 4 `--measures` / `--list-measurements` / dangling-analysis runs each; subject at descriptor limits 3 and 4, 4 runs each (3 stops in the dynamic loader, 4 answers).

## End
CRITIC COMPLETE
