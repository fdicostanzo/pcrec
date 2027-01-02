# Known issues — confirmed pcrec bugs (deferred fixes)

Confirmed correctness bugs in pcrec itself (distinct from docs/dev/upstream_issues.md,
which tracks OTHER engines). Each has a minimal repro and a scheduled fix. Repros
live in tests/known_fail/ (NOT run by `make test`, so the suite stays honest about
what it certifies) and become passing regressions when fixed. That directory is
EMPTY as of 2026-08-15: no confirmed bug is currently deferred with a repro on
file.

Status: `deferred` (scheduled) | `fixing` | `fixed` (moved to a passing corpus).

Entry field **Fix shape (class level):** (D203, 2026-11-24). A bug is often the tip of a class, so the field
names the defect CLASS, the house rule or mechanism it breaks (the owning dir's CLAUDE.md, or "none"), the
sibling-site count with the grep that produced it, and a fix that works at the class. A one-instance shape
("free this buffer") is checked against the mechanism it relies on before it is written (K155: errors
longjmp to one setjmp, so there is no local error path).

---

## K294 — FIXED (found by review r457; lanes walkutf and walkfix, 2027-01-01; no plan row: a bug, D203) — COMPILE TIME: gcc 14 to 16 at -O2 do not finish on some walks written with `switch`

`^.*?(?:error|warning|fatal|panic|timeout|refused)\z|^(?:failed)` with `-e utf8`, written by 5f2d750ff: gcc is killed at 30 s, where main (786e8782c, the walk by tables) takes 0.1 s. No answer is wrong; the artifact cannot be built. Unit C of the one writer (97c4f6dde) brought it, at the default too; it was never on main.

- **Cause:** gcc's value-range pass (docs/dev/lanes/gcchang_report.md; a regression of gcc 14, cured for 17; U35). Many states that each jump by a `switch` to many of the others, and a variable carried through all of them with a few values gcc knows: `last`, which began as -1. Each state more takes up to three times the time. clang and gcc 13 are fine.
- **Class:** a text whose compile time has no bound that the writer knows; every user of row `switch` may have it.
- **Also at the default encoding** (lane walkfix): `^.*?(?:GET|POST|PUT|DELETE|HEAD|PATCH|TRACE|OPTIONS)\z|^(?:failed)` took gcc 15.2 17 s and 14.3 22 s, and so did 7 Russian words and more.
- **Fixed, the class:** from 12 such states on (`PCREC_WALK_MANY_SWITCHES`) `last` begins as `subject_length + 1`, a value gcc does not know, and "there is one" is `last <= subject_length` (emit_attempt, src/gen/emit_dfa.c); the two patterns above take 0.1 s. Sweep: docs/dev/lanes/walkfix_report.md, "R-4". Sabotages S6157, S6158.
- **Before that,** for walks that are lists of words, with byte rates (walkmend) and without (walkutf): they jump by a table. Two patterns stand in `tests/core/state_code_check.py` with and without rates, at -O2 under D45's limit; sabotage S6140 sends them back to `switch`.
- **Left:** nothing known. The sweep of all walks on row `switch` is job 130-walkutf-k294sweep-gcc, not before 2027-01-02 02:30 (`walkutf_evidence/sweep.py`), made before this fix; what it names is to be asked again of this tree.

## K293 — FIXED (lanes walkmend and walkfix, 2027-01-01; older than both; no plan row: a bug, D203) — MEMORY: an allocation that fails while the facts of a dropped artifact are listed is not reported

A compile that runs twice (`compile_fitted`) lists the facts of both artifacts and ships one; an allocation that failed in the other listing was thrown away with it, and the call answered whole, with the right listing. No answer was wrong; the promise that every failed allocation is reported (K60) was. Both directions:
- the SECOND artifact is dropped: `pcrec_emit_facts('(?:^|\s)\p{L}+\d')` under `-e utf8`, 22 of 16,530 allocations. `make test` did not see it because W10 took every 83rd allocation of that compile; lane walkmend's rows moved the count by 61, and one trial then fell there.
- the FIRST is dropped: `pcrec_emit_facts('(?:^|x)[ab]*a[ab]{12}c')`, 13 of the allocations 6540 to 6600 of 13,328 (review r457 F4). walkmend's first fix, to list nothing of an artifact that gives way, did not reach it: while the first is listed nobody knows yet whether it ships.

- **Class:** work done for an artifact that does not ship, whose failures go with it.
- **Fix:** where a listing is dropped, its failure goes to the listing that ships (`listing_drop`, src/core/compile.c). W10 (tests/core/alloc_check.c) has a row for each direction, and every allocation made for a listing is a trial there, found by the run that makes it and not by its place. Sabotage S6136.
- **Not a loss:** a fact that ONLY the listing asks and whose derivation runs out of memory is a row of the listing (`decline:force-failed`, facts_listing.md §5¶1), never a refusal. Where its artifact is dropped, the row goes with it, and the listing that ships is whole and right. W10 holds both cases to exactly that.

## K292 — FIXED (lane mechblind, 2027-01-01; no plan row: a bug, D203) — TESTS: four time limits fired on green code on slow cloud runners and read as failures

Cloud runners ran about three times slower than usual. `tests/vm/run_subject_ceiling.sh` (1200 s; green at 515 to 763 s under ubsan, 31 s on the dev box) read `FAIL: [K236]`; `tests/memfn/run_simd_floor.sh`'s checker (2400 s; 2310 to 2557 s in the mech matrix) left S3533 and S5763 anomalies (`clean-tree-red`); the mech matrix's arm limit (3600 s) cut the clean full-corpus run (S3822 `no-count`); an axes shard hit its 150 min step limit.

- **Class:** a limit sized close to a measured time, and a suite's own limit reported in the words of a check failure.
- **Fix:** a limit that fires says `TIMEOUT after N s (not a verdict on the code)`; `tests/ci/cloud_gather.sh` names such a shard TIMEOUT, not a failure (the run stays red: nothing was measured); the mech matrix scores such a log unmeasured and never as a detection. Limits: subject ceiling and need checks 3600 s, simd floor checker 10800 s, mech arm 14400 s (`MECH_ARM_WALL`), cloud step limits for `axes`, `mech`, `mechrows` 340 min (GitHub's job limit is 360).
- **Review r456 (lane mechblindfix):** the matrix reads a limit's status (124/123/122) with no failing line as a timeout whatever the runner printed, and the window twin prints the phrase; the gather says TIMEOUT only for a limit's lines and one red section, and a cut shard lists its FAIL lines; cloud step limits `test` 240 min, `ubsan`/`asan` 150 min, above the suites' own (`cloud_kinds.test`).
- **Open (r456 F7):** only some suites print the phrase at their own limit; one shared helper in `tests/lib` (run bounded, print the phrase) is still to be written.
- **Open (not fixed):** the axes shard limit is 2.3 times the slowest shard measured (8802 s), not 4: four times does not fit in a job. More shards and this limit give about 3.5; 4 needs the indivisible unit `--engine -fno-start-set` (2758 s predicted) split, and shard 1 also runs the oracle cross-check, the form census and the floors, which the shard plan does not weigh.
- **Not changed:** `wrap_shape_check.py`'s 1800 s (no firing seen, no measurement); the D45 generated-code compile limit.

## K291 — FIXED (lane mechblind, 2027-01-01; no plan row: a bug, D203) (found by main in the cloud planted-bug run at c51bc6c0a) — TESTS: a planted bug in the VM hybrid's search went blind when fixed-place groups moved the search to the DFA

Since `-fvm-free-search` became the default (D257) the search of a pattern whose groups stand at fixed places is finished by the DFA (`<PREFIX>_VM_SEARCH "dfa"`). The artifact still stamps engine `vm` and prefilter `hybrid`, so a witness and a REACH probe that read only those kept passing while the code the plant sits in was no longer emitted.

- **Rows:** S4481 (lowering from the product), S3077 (the attempt-loop handoff conjunct), S780 (the inlined walk's dead-seed skip). Each was UNDETECTED; each confirmed by its own plant in a borrowed tree.
- **Beside them:** the window twin's E-VR check (`tests/revend/window_twin.py`) was empty on 79 of its 108 hybrids: no VM search ran to be counted. Not red, not blind to a row, but not the check it claims.
- **Class:** K289's, for planted bugs: a witness names no engine for the SEARCH, so a default that moves who finishes takes the test away without a red. A stamp for the engine and the prefilter does not prove the path.
- **Fix:** each witness gets a `-fno-vm-free-search` cell beside the default one, the cell requires `VM_SEARCH "vm"`, and each row's REACH proves that cell, so a later default move reads UNREACHED. The twin re-runs each DFA-finished hybrid under the deny, with a floor.
- **Red now:** S3077 the pin's `vm` cells; S4481 an internal error from `src/core/compile.c`'s product guard (it stands in front of the emitter's "primed" assertion, which no plant now reaches alone); S780 the K176 guard refuses the compile, in `run_rev_end.sh` §4 and the twin.
- **Census:** `docs/dev/lanes/mechblind_report.md`.
- **Review r456 (lane mechblindfix):** the twin's E-VR counter must go in exactly once wherever the VM searches; a floor on hybrids whose search the VM finishes in the form census and in `tests/utfcheck` (new config KWV); S3077's REACH also shows an admitted handoff.

## K290 — FIXED (lanes k290 and k290fix, 2026-12-31 and 2027-01-01; no plan row: a bug, D203) — WRONG ANSWER AND OUT-OF-BOUNDS READ: a DFA search from beyond the end of the subject

`match_api.md` §3.1¶6: `startpos > n` returns 0. The DFA attempt walker (`emit_attempt`) bounds its loop by row: `0` (`^`), the subject's end, or `search_from` (every branch needs `\G`). Only the last lets a start past `n` into the loop, and no test stood before it: `\G`, `\Ga*`, `(?:\G|^)a*` and `\G(a)*` under `--no-captures` returned an empty match beyond the end; `\G(?!b)`, `(?<=b)\G` and `\G$` read past the buffer; from `SIZE_MAX` the loop never ended (`start <= SIZE_MAX`, `\Gb`, `\G\z`). `_match`/`_match_caps` and their `_in` forms, filtered from that search, answered 0 for -1; `_next` was guarded. 77 of the 198 compiles of `docs/dev/lanes/k290_repro.py` on the base (every one of them has this bound; main's first 150-case form: 27). The VM and every other search body answered right.

- **The wider class (review r452 F1), also fixed here, and old:** where the pattern has a necessary text, both default search bodies ran its pre-check BEFORE the range test. For a start close to `SIZE_MAX` the pre-check's `pos + K < n` wraps: `(?m)^foobar` on "foobar" returned 1 from `SIZE_MAX`, and `foo\d+`, `\w+foo\w*` and `^foo|bar` read before the buffer. No `\G` is needed.
- **Class:** the FIRST READER of the caller's position, not the loop it feeds, is what the range test must stand before. Two instances: an attempt loop bounded by the start itself (no test at all), and a pre-check written ahead of the test.
- **Rule broken:** the entry contract (§3.1¶6) is each body's own to keep; a bound that the subject's end does not cap needs the range test.
- **Fix:** the DFA direction's own `range_guard` text stands at the front of the caller-facing entry in both default bodies (`emit_unanchored`, `attempt_entry`), so one spelling of the test; the scan body's seed writers then leave theirs out. abi 122 -> 123.
- **Sibling sites** (of the missing test; the pre-check order was found by review r452 and held on the VM, `^`, cover, rev-end and landmark-walk bodies): `grep -nE 'if \((search_from|ctx->pos|lo|lower) > (subject_length|ctx->len|n)\)|range_guard\)' src/gen/*.c`: 20 lines on the fixed tree, every other start-from-caller body carries the test (the attempt loop's `subject_length` and `0` rows need none); 1 unguarded site. A grep of guards does not see a guard that stands too late.
- **Why no suite saw it:** the `startpos > n` rows (`tests/base/startpos.rxt`) held no `\G` pattern, S1321's floors and the startbnd drivers hold none either, and the match-here sweep, which does ask `\G` patterns at `n + 1`, compares the entry with the artifact's own search (the same bug) and gets no libpcre2 answer past the end. Rows added there; sabotage S6120, S6121; the order before the pre-check, which no answer shows, is a `test-codegen` check ([K290]; S6122 attempt body, S6123 scan body).

## K289 — FIXED (lane vmtwin, 2026-12-31) (found by main in the cloud planted-bug run at 1438b4f50; no plan row: a bug, D203) — TESTS: a pattern whose search moved to the DFA stopped testing the VM, and nothing said so

`make test` answers each corpus pattern with the engine the compiler picks. Since a338a8632 (`-fvm-free-search`, D257) the search of a pattern whose groups stand at fixed places runs on the DFA; its artifact still says `RX_ENGINE "vm"`, and `RX_VM_SEARCH` moved from `"vm"` to `"dfa"`. 611 of 9,634 corpus blocks, in 113 files, moved so; a planted bug in the VM was not seen on them any more. No answer of pcrec's was wrong: all 611 answer right on the VM.

ROWS that lost their corpus detection: S75, S140, S157, S228, S304, S680, S742, S746, S778, S4979, S5036, S5060, S5061 (each red on its own target before the landing and green after it; `docs/dev/lanes/vmtwin_report.md`). S1175 is not of this kind: `tests/assertions` never saw it.

CLASS: a test that names no engine tests whichever engine the default picks, so every default that moves patterns takes tests away without a red. Fix at the class: `RXTVM=1` in `tests/harness/run.sh` (`make test-corpus` and the matrix's corpus arm): a block with groups whose search the DFA runs is answered again under `--engine=vm`, and once more with `-fprefilter` (687 blocks, each a third time), read from the artifact; no list is kept (docs/testing.md, "The VM re-run"). Two counts, the blocks the VM answers and those it answers with no prefilter in front, each held in a band from a floor to 150 above it (`tests/size/run_size_log.sh`), turn red when a default takes patterns away in another way. Held by `tests/harness/vm_rerun_check.sh` and S6060 to S6067, S6086 to S6089 (review r450). NOT covered: suites other than the corpus that compile a pattern with no engine word (the report's "What was lost").

## K288 — OPEN in part (lanes k286, k286b, 2026-12-30; review r437; the rest is [PROBE-RUN]) (found by review r435, GENERAL-3, 2026-12-30) — ADVICE LOST: a pattern within about 1.5 KB of a size limit is refused, or ships without its prefilter, and no unroll factor is named although one fits

`(?:^|x)`, then `(?:[a-f]+(z)){8}(a|bb)` 200 times, then `(x)$`, with `--max-emit-bytes=9000000 --max-emit-code-bytes=675718 --size-cap=refuse`: refused; `--unroll=1` compiles at 675,118 bytes. Older than K285. Cause: what the first run's ladder measured is lost when a one-pass run ends, and the second run's text is 1.2 to 1.5 KB larger. CLASS: a figure of one run used, or missing, in the next. Next: with K286; keep the ladder's record in `CompileRun`; whether the factor is also CHOSEN there is a ruling.

IN PART: NAMED now: a factor that the ladder of the first, one-pass run saw fit (`CompileRun.unroll_seen`), in a size refusal of the second run; named, never chosen. Held by run_fallback_table.sh (i). NOT named: where the first run ends before any ladder, as this entry's own pattern does (`--unroll=1` compiles, the refusal is silent); where the second run is refused by a DFA limit (r437 ADVICE-1); under `-fno-size-term` or `--unroll=N`, a factor that fits only after a fallback row (r435 GENERAL-5). A second probe that closed the first of these was built and taken out: it refused a pattern that compiles, with an empty message (r437 GENERAL-1). Next: [PROBE-RUN].

## K287 — FIXED (lane k287, 2027-01-01) (reported by the kit, 2026-12-30; no plan row: a bug, D203) — TEST SCRIPTS, Mac only: temporary directories land outside the temp root

`tests/harness/run.sh` sources `scripts/tmpdir.sh`, which exports `TMPDIR`, then calls a bare `mktemp -d`; on the Mac the directory appears under `/var/folders`, outside `PCREC_TMPDIR` (the scope mandate's one place). Cause CONFIRMED on the Mac by the kit (2026-12-30): its `mktemp` without a template ignores `TMPDIR`; with the template `"$PCREC_TMPDIR/x.XXXXXX"` it obeys. No answer is affected. CLASS: every bare `mktemp` / `mktemp -d` in tests/, scripts/ and the Makefile (about 145 lines in 104 files), not this one script. Next, after lane/k285b and lane/capu4d4 have landed (they edit the same scripts): one fix for the class (a template under the root, or one helper in `tmpdir.sh`), and a lint that refuses a bare call.

**2026-12-31, second sighting (kit):** `tests/codegen/run_codegen_tests.sh` line 30, run on the Mac by the kit's review r444, wrote its work directory under `/var/folders` and deleted it itself: a breach of the scope mandate, recorded here. A grep finds 158 lines with a bare `mktemp`, 40 files of `tests/codegen` among them. To mend as a class: a template at every site, and the temp-root census (`test-gentimeout`) refuses a bare one. One lane, after the branches in flight on 2026-12-31 have landed.

FIXED: all 104 bare calls (100 files) spell `mktemp [-d] "$TMPDIR/tmp.XXXXXXXXXX"`, GNU's own default name, so nothing moves on Linux. The 11 sites that could fall back off the root (memfn's runners and python, and through `${TMPDIR:-...}` the d27 and partlayout scripts) source `tests/lib/keep_tmpdir.sh` or import `pcrec_tmproot`. The census now refuses a call without a template and reads memfn/, tools/, examples/, the Makefiles and the workflows (S6125, S6126). Not verified on a Mac: proven on Linux with a `mktemp` standing in for the Mac's.

## K286 — FIXED (lanes k286, k286b, 2026-12-30; review r437) (found by lane k285c, 2026-12-30; no plan row: a bug, D203) — SLOWER SEARCH: a pattern past the size limits ships without its prefilter although a smaller unroll factor would keep it

`(a){5,}((a)|ab){4}[ab][ab][^a]{4,20}` 72 times, then `$`, `--features all`: no prefilter, 317,016 bytes; with `--unroll=1` a hybrid, 803,764 bytes, after `drop-end-mark` (confirmed by main on main). Answers are right and the stamp is true. Cause, by reading: the size ladder measured every factor with the match-end machines and none fitted; `drop-end-mark` on the final attempt keeps the factor and no smaller one is tried without those machines, so the next rows drop the prefilter. 22 of the 1,320 inputs of review r432 are of this kind. CLASS: a choice measured under one set of rows and kept across a row that does not restart the size term. Next, after K285 lands: a restart of the size term at such a row (untried), its cost in compile time, and a census of the other rows that do not restart.

**2026-12-30, review r435 (GENERAL-1): the same cause REFUSES a pattern.** The same 72 units with `--features all -fprefilter` are refused for size, no factor named, although `--unroll=1` and `--unroll=2` compile with the default's own capacity. Tried there, no suite run: `drop-end-mark` restarts the size term (docs/dev/reviews/2026-12-30-r435-k285b-code/general1_fix.diff): both faults go (a hybrid at `K` = 2). With it move the formula of `COMPILE_MAX_ATTEMPTS`, the 79 in docs/spec/limits.md §8.4, and perhaps `st_fired`, S6010 and S6015, which may have no input left. The refusal also advises `--engine=vm`, which does not help (GENERAL-2).

FIXED: Every row that retries starts the size term over, in the driver (`size_term_restart`) and not by a cell of the row; `drop-end-mark` was the one row that kept the factor. Its pattern ships as a hybrid at `K` = 2, also under `-fprefilter`, which had refused it. This holds for a program whose unroll ladder ran: where none ran before the prefilter's row, the prefilter still goes first (`limits.md` 8.4¶1d). r435's GENERAL-2 went with it: under `-fprefilter` a machine over its limit is answered `drop -fprefilter`. Held by run_fallback_table.sh (i) and S6019; `st_fired`, S6010 and S6015 are gone.

## K285 — FIXED (lanes k285 to k285d, 2026-12-30: what a run learns about its rows is saved and restored whole, `RowState` in `CompileRun`; review r435) (found by review r431, 2026-12-30; no plan row: a bug, D203) — INTERNAL ERROR on a build with lowered limits: "re-emitting at --unroll=8 gave ... state leaked across attempts"

**2026-12-30, later the same day: SHIPPED limits reach it, by two causes.** (1) A row that fires on the final attempt without restarting the size term leaves the check comparing two different artifacts: `(?:a(b)c){3}` 550 times, then `(\s+){2}$` (fixed on lane/k285 4fd68b4a4, not landed). (2) A true leak (review r432, F1): the late unroll ladder restores the fit record but not `dfa_disabled` and five more cells the rows write: `((a)|ab){4}[^a]{4,20}` 150 times, then `c$`, with `--features all` (confirmed by main). Never a wrong match; some of these patterns compile with `--unroll=1`, and the refusal is still RIGHT: that factor declares a subject ceiling where the default has none (docs/spec/limits.md §8a¶5). The leak also shipped 169 of 1,320 extreme inputs without their prefilter or with an untrue stamp. Fixed as a class (`RowState`) on lane/k285b (r435), landed 2026-12-30.

`(\s+){2}$` on a compiler BUILT with `-DPCREC_ANCHORED_MAX_STATES=12 -DPCREC_DEFAULT_WINDOW_SEARCH_WIDTH=3 -DPCREC_MAX_VM_EMIT_CODE_BYTES=12000 -DPCREC_MAX_EMIT_BYTES=30000 -DPCREC_MAX_AUTO_DFA_ELEMS=1500` (docs/dev/reviews/2026-12-30-r431-k284-code.md, F3). The self-check in src/core/compile.c ("state leaked across attempts") fires: the chosen size, written again, comes out different. NOT KNOWN: the cause; whether the shipped limits can reach it with a larger pattern. It refuses, it does not miscompile. Older than K283's fix (same at 116e080d0). Next: which of the five limits is needed, then a pattern scaled up to the shipped ones.

## K284 — FIXED (lane k283, 2026-12-30) (found by lane k283b, 2026-12-30, under AddressSanitizer; no plan row: a bug, D203) — MEMORY: the build trace reads a declined machine's released arrays

`PCREC_DFA_BUILD_TRACE=1` (a developer's trace, in the shipped compiler) with `--engine=dfa` on `((a)|ab){0,3000}c`: heap-use-after-free, `build_trace` (src/opt/dfamemo.c) reads `d->org` after the decline gave the arena back. Without the sanitizer main refuses the pattern rightly with the trace on (run by main, rc 1, right text). No effect without the variable. K283's class: a declined build's `Dfa` still names released arrays. In work: lane k283b, R-1.

## K283 — FIXED (lane k283, 2026-12-30) (found by lane finisher, 2026-12-30; run by main; no plan row: a bug, D203) — MEMORY: the listing of who finishes reads freed memory when the group step is over its state limit

`build/pcrec-harness --harness=finish-listing --engine=dfa --features all`, on main 011691780: `((a)|ab){0,3000}c` and `(a|b)*a(?:a|b){13}` crash the compiler (signal 11); `((a)|ab){0,4000}c` compiles (rc 0) where it must be refused. Without the listing all three are refused rightly ("the machine that finds them is over a limit (4096 states)"). Only the internal test build has the switch; no shipped option reaches it.
CAUSE, not yet shown: the listing goes on past a decline whose machine is already given back. In work: lane k283.

## K282 — OPEN (review r422 F2, 2026-12-30; older than K278's fix; no plan row: a bug, D203) — FALSE REFUSAL in a narrow window: `-fno-req-handoff` compiles a pattern the default refuses for size
**Repro**: `build/pcrec -p rx --features all --unroll=8 -i --no-captures --max-emit-bytes=9000000 --max-emit-code-bytes=693391 -o x.c --pattern '(?:(?:(?:.{2,}(?!\w)\p{Lu}{2,}(\1xx){1,3}){7}){7}){2}(?=ab)'`: refused at 694,256 bytes of code after its own `drop-handoff`; with `-fno-req-handoff` it compiles at 692,991. The window is about 1.3 KB, whatever the pattern's size. No wrong answer.
**Cause**: the row `drop-handoff` drops less than the flag: it keeps the needed-run pre-check (its search function and `rx__gave_up`), and `-fno-req-handoff` has `RX_REQ_RUN "none"`. So limits.md 8.4 para 2b ("its retry is the caller's own `-fno-req-handoff` artifact") is false. Second shape, lowered limits only: a lookaround DFA that would fit without the handoff is declined before any handoff drop is asked, and that row is the VM's only.
**Class**: a fallback row that is not the flag it claims to be (K278's family: compare every row with its flag, lane waycmp's test). **Shape**: the row drops what the flag drops, or the spec sentence says what stays; the comparison test gets this pattern.

## K281 — FIXED 2026-12-30 (lane k278b, 794ef4192, merged 23adf6783; the table and hand-off drops ask whether the DFA is left; S5966) (review r421, 2026-12-30; older than K278's fix; no plan row: a bug, D203) — INTERNAL ERROR instead of a size refusal, on a very long pattern that can never match
**Repro**: `\p{Lu}\p{L}{1,80}, \p{Lu}\p{L}{1,80}(?!a)a[xxx..]` with a class of 490,000 characters, `-e utf8 --features all`: "internal error: a size drop of a DFA artifact and a DFA overflow fired on the same compile". With 485,000 it compiles. docs/dev/reviews/r421_k278/mk.py writes such a file. No wrong answer.
**Cause**: a pattern proved never to match is given the DFA (its empty machine) even after a DFA overflow, so `drop-premul` applies where `esel_of` (src/opt/select_engine.c) takes for granted that it cannot. The same cause gives a small artifact a stamp that does not fit it: `RX_ENGINE "dfa"` with `RX_ENGINE_SEL "collapsed-prefilter"`.
**Class**: a premise nobody proved (K177, K278). **Shape**: the two drops of a DFA artifact's parts ask `!dfa_disabled`, or the premise names the never-matching pattern; the stamp gets its own value of the closed set. Lane k278b.

## K280 — OPEN (lane gccwork, 2026-12-29; goes with [ENG-TDFA] step T3) — A LIMIT WITHOUT AN OPTION: `--engine=dfa` refuses a pattern whose group walk is small
**Repro**: `build/pcrec --engine=dfa -p rx -o x.c --pattern '(a+)x*b{5000}c'`: "the machine that finds them is over a limit (4096 states)". By default (the VM) and with `--no-captures` it compiles. Behind `^` the same walk is 4 states: the count is taken before runs of single steps are joined.
**THE CAUSE TO MEND (owner, 2026-12-29: "If it's the captures, doesn't that stop after a+"): it does, but too late.** The emitted walk returns right after the `a+` (read in the artifact of `^(a+)x*b{50}c`). The group machine is first built for the whole pattern, some 5,000 states for the `b`s, and only then finds that no group can change after the `a+`. The limit counts states that are thrown away. **Fix shape: stop BUILDING where the groups are decided.** First item of step T3's design; a raisable limit comes second and does not replace it.
**Class**: the walk of a pattern with its own match-here machine is held to 4,096 states, which no option raises (`--max-dfa-states-goto` does not reach it); `docs/spec/limits.md` [3.3.3¶2b] says "the same ceilings" and does not name this one. Three patterns of 5,766 meet it, all counts of 4,000. **Shape**: one limit of the group step's own, raisable, counted after the join; the spec sentence with it.

## K279 — OPEN (seen by lane tieback, 2026-12-29; no plan row: a bug, D203) — SPEED: a prefilter that costs 700 times the search it is there to save

RUN by main 2026-12-29 (1e38d3a86, `--features all -e utf8 --emit-main`, gcc -O2, `perf stat -e instructions:u`, whole process), `(?:\p{L}{1,50} ){3}` on n letters `a` and one space at the end:

| | 7,500 | 15,000 | 30,000 | 60,000 |
|---|---|---|---|---|
| default | 930 M | 3,661 M | 14,521 M | 57,842 M |
| `-fno-prefilter` | 27 M | 53 M | 107 M | 213 M |

So it grows with the SQUARE of the text. (tieback counted 2,475 M against 3.5 M in 60,000 bytes for all matches, on another text.) Workaround: `-fno-prefilter`.
CAUSE: K195's, by an everyday road. The exact machine is over the NFA limit, so the filter is built with its counts collapsed (`RX_VM_PREFILTER_LANG "count-collapsed"`: `{1,50}` becomes one or more). It then accepts where the pattern cannot match, reads to the end of the letters each time, and is asked again one position on. K195's general cures (counters) are closed after three versions; do not start a fourth here.
MEASURED (lane k279, docs/dev/lanes/k279_report.md; instructions a byte): 23 of 7,668 patterns get such a filter; it makes 15 quadratic on a long run of the repeated set, and 5 of those also on text with many matches (find-all: each call reads far past its match). The same filter saves 3 to 23 times on texts without a match: `(?:\p{L}{1,80} ){2}\p{Lu}` costs 16 with and 273 without where nothing matches, 120,110 with and 127 without where much does. No compile-time fact separates patterns, since one pattern is both. Approved for an optimization cycle, study first (D250, plan row [LOOSE-PRECHECK]).

## K278 — FIXED 2026-12-30 (lane k278b, 794ef4192, merged 23adf6783; a size refusal goes through the sizes again with the prefilter given up; tests/codegen/run_fallback_table.sh, tune_refusals.py; S5960 to S5965, S5967, S5968; still open beside it: K282) (found by lane tieback, the tie work, 2026-12-29; run by main; no plan row: a bug, D203) — FALSE REFUSAL: a pattern is refused as too large although it compiles without its prefilter

`\p{Lu}\p{L}{1,80}, \p{Lu}\p{L}{1,80}` with `-e utf8 --features all`: "pattern too large: 1275810 bytes of emitted C source (limit 1000000 ...)". With `-fno-prefilter` it compiles, 56,972 bytes; with `--engine=vm`, 56,878. No answer is wrong.
Workaround: `-fno-prefilter`.
Cause (tieback, checked by a trial): after too many DFA states a smaller filter machine is kept; when its text is over the limit, the retry list does not offer to drop it, because `fit_prefilter_applies` (src/core/compile.c) requires that no DFA overflowed before (`!dfa_disabled`: "a drop rung and a DFA overflow never share a compile"). The premise is written in three places and is false. Reach at lowered limits: 71 of 7,647 patterns, 0 with the trial.
**Fix shape (class level):** a way back that rests on a premise nobody proved (K177's class). Of the retry conditions four read `dfa_disabled`; the other three are right (tieback). Offer the drop only after every size of the dial was refused, so that no pattern that compiles today moves: the plain change moves four, three of them 4 to 35 times more instructions on some texts. BUILT in that form (lane k278, 439bb36b2; 0 of 7,647 patterns move), not landed: review r421 found a second road to the same refusal (`drop-islands` is taken while the prefilter row waits, then too many VM nodes). Lane k278b closes it.

## K277 — FIXED 2026-12-28 (lane k277, 8caddd1df, merged fa4b90774, on main 2026-12-29 with lane/stack5; tests/lookaround/lookbehind_run_start.rxt, tests/lookaround/k277_run_sweep.py, S5848) (found by lane hunt3, the rule hunt, 2026-12-28; no plan row: a bug, D203) — WRONG ANSWER: a counted run at the end after an optional long lookbehind starts too late on the DFA

`(?:(?<=aaa)|)a{1,4}$` on `aaaaa`: pcrec 2..5 by default; libpcre2 10.46 (hunt2's three ways, on the twin with `@`), Python and pcrec's `--engine=vm` 1..5. `(?:(?<=aaa)|)a{1,5}$` on `aaaaaaa`: 3..7, right 2..7. Run by main.
In NO release: v0.1.0-beta and v0.2.0-beta answer both right (run by main, the pattern read back beside each answer). A regression on main.
Workaround: `-fno-scan-edge` (run by main) or `-fno-long-lookaround-dfa`; `--engine=vm` and `-fprefilter` are right too, 23 of 27 sets wrong (hunt3, corrected); `-fno-rev-end` gives another wrong start (3..5). Two characters are enough: `(?:(?<=aa)|)a{1,4}\z` on `aaaaa` 2..5, right 1..5; and `$` is not needed: `(?:|(?<=aa))a{2,7}\b` on `aaaaaaaa` 2..8, right 1..8 (hunt3).
Cause as hunt3 shows it (one condition changed in a scratch copy: 83 of 6,460 aimed patterns wrong before, 0 after): `emit_scan_edge`, src/gen/emit_dfa.c, `if (acc && !facc)`: a full run's own accept is not recorded when the state after it accepts too; on a reverse walk an accept is a distance, and the run's own can be the smaller start. No reviewed fix when filed.
The first lead, now set aside: the counted-run edge (src/opt/scanedge.c, its preconditions 1 to 8) on a machine that carries a counting lookbehind, or its reverse twin. Class: a chain of states collapsed although a member differs in something the scan passes over. Lane k277.
Fixed (docs/dev/lanes/k277_report.md): `acc_next_covers` beside the three record rules answers whether the landing's record leaves nothing for the run's own to add, and `emit_scan_edge` asks it. 968 cases in the new corpus file (272 fail on the old build); the sweep, 87 patterns wrong before, 0 after; 111 artifacts move, none of a pattern committed before; no abi step (D207).

## K276 — FIXED 2026-12-28 (lane k276, on main with lane/shown6; tests/rungselect/k276_lazy_trail.rxt, tests/vm/need_check.py, S5847) (found by lane hunt2, the rule hunt, 2026-12-28; no plan row: a bug, D203) — FALSE GIVE-UP: a lazy counted loop on the backward walk is stamped one trail entry short

`(?:(?:((b)(b)a)|(c)){1}){1,3}?[a-c]d` on `bbabbaccd`: pcrec -3 (`PCREC_ERR_FRAMES`) by default and with `--engine=vm`; libpcre2 10.46 (three ways) and Python 0..9. `(?:(?:((b)(b)a)|([aA]b[aA]b)){1}){1,3}?a` on `bbabbaAbAba`: the same, right is 0..11.
Cured by `--harness=no-revdet`, `--unroll=1`, `--no-captures`; the greedy loop and the loop without `{1}` answer right. In BOTH releases (v0.1.0-beta, v0.2.0-beta: stamp 15, -3; lane k276, re-run by main). Not a regression: main's first run had put a simpler pattern to the releases.
`RX_TRAIL_FRAMES` is 15; with 16 in the emitted C of the second witness it matches. As hunt2 reads it, not tested in src/: `vm_cost_rep`'s backward arm prices the forward scan's passes, but a LAZY loop runs its body again for each further pass, and those passes' own slot writes (the cut mark of the `{1}`) are not priced. Trail compaction hides it on most texts.
Class: a stamped capacity below what the artifact needs (every arm of the cost model against what its emitter pushes). Lane k276.

## K275 — FIXED 2026-12-28 (lane k275, on main with lane/stack3; tests/lookaround/lookaround_count.rxt, S5846) (found by lane hunt1, the rule hunt, 2026-12-27; no plan row: a bug, D203) — WRONG ANSWER: an unlimited count on a lookaround is run once too few

`^(?=(b\1*))+\1$` on `bbbb`: pcrec no match; libpcre2 10.46 0..4, group 1 0..4 (interpreter with and without optimizations, JIT). `{1,}` the same; `*`, `{1,2}`, `{2}`, `{2,}`, `{2,3}` agree. `--harness=no-possessify` does not cure it: no optimization rule is at fault.
PCRE2's manual (pcre2pattern, "Assertions"): from 10.35 "an unlimited maximum repetition is changed to be one more than the minimum. For example, {3,} is treated as {3,4}". So `+` is `{1,2}`, and the second pass sees what the first captured. pcrec's loop stops after an empty pass, and every pass of a lookaround is empty.
In NO release: v0.1.0-beta and v0.2.0-beta answer 0..4 (run by main); it came in on main since.
Shows only where a lookaround captures and reads its own capture (or a later pass can capture otherwise). Perl answers as pcrec does; PCRE2 is the reference (D26). Our contract, pattern_language.md 7.4¶6, says "required once otherwise", which is wrong too for `{2}`.
Fix shape (class level): the parser gives an unlimited count on a lookaround the maximum min + 1, as PCRE2 does, for every spelling (`(?=`, `(?<=`, `(*pla:`, the non-atomic ones, the negative ones); no engine rule moves. Lane k275.

## K274 — OPEN (found by lane k271, 2026-12-27; no plan row: a bug, D203) — COMPILE COST: a one-pass `^` search ended by the emitted-size limit costs up to 5.3 times what ships

`(?:^|x)\p{Lu}{1,34}\p{N}*,` (utf8): 29.8 G instructions against 7.6 G with `-fno-one-pass-caret`, same bytes shipped. Its machines fit every cap, and are built and written before the size is known to be too large. 32 of 400 random patterns, two encodings; none in the corpus above 1.54.
No bound on work tells them apart: compiles that ship the search cost the same 4 to 5 times. FIX SHAPE, not tried: a forecast of the emitted size from the finished machine, before the text is written (the class: work done up to a cap before giving up, K151, K154, K271). Under it lies every DFA build's own cost: a closure over a wide class under a count visits hundreds of NFA states for each one it stores.

## K273 — FIXED 2026-12-27 (found by the kit on cloud run 52151200318, shard 13; no plan row: a bug, D203) — TEST FLAKE: a clean-up run's name was made from two clock readings

`scripts/scratchprune` (a run's folder) and `scripts/saferemove.py` (a list's file) read the seconds and the fraction separately. When the second turned between the two, the later name sorted before the earlier one: test-remover's `runs_by_name` then took the wrong run (`got zqd2cf2888b, want zqd2cf2888c`). Inferred from the code, not reproduced. Nothing was ever removed by it: `--undo` and `--purge` take a run by the name they are given.
Fix: one `time_ns()` reading feeds both fields (`saferemove.stamp`); case `one_clock`, two planted faults. The class, by grep over `scripts/` and `tests/`: these two sites; `scripts/borrowtree` reads once.

## K272 — OPEN (found by r405 F8 and lane caretua4, 2026-12-27; no plan row: a bug, D203) — COSMETIC: a split artifact can hold `#include <string.h>` twice

`^a+|a+$` and `^ab|ab$` write the line twice, on main too: a part's prologue writes the include although the whole artifact has it (`need_string_h`, `pcrec_emit_prologue`). Harmless to compile and run. It makes 55 of the 249 patterns that `-fno-one-pass-caret` moves differ by that line only, against tuning.md 2.64's letter.
Fix after the caret flip lands; it moves artifacts that have no `^`. No answer changes.

## K271 — FIXED 2026-12-27 (lane k271, lands with caretua5; found by r405 F3; no plan row: a bug, D203) — COMPILE COST: a one-pass attempt that gives up can cost up to 42 times the compile that ships

With the one-pass `^` search on by default (lane caretua4, not on main yet), a pattern whose one-pass machine passes a cap is compiled a second time the old way, and the first attempt can be the dear one. utf8, instructions, default against `-fno-one-pass-caret`, same bytes shipped:
`^(?:\p{L}{1,17} ){2}|(?:\p{L}{1,8} ){2}` 36,634 M against 864 M; `(?:^|\s)\p{L}+.*x.{0,33}` 24,286 M against 591 M; `(?:\p{L}+|^a)(?:\p{L}{1,26} ){2}` 83,370 M (about 5 s, 103 MB) against 3,617 M (23 MB).
All three end at `sel1-collapse`. In the corpus the worst that ends on the old artifact is 1.54 times, the movers' median 1.38. A like pattern without `^` pays a third to a half of it today, so the class is K151's and K154's: work done up to a cap before giving up. Way round: `-fno-one-pass-caret`.
Fix: `PCREC_MAX_ONE_PASS_WORK`, 8,000,000 closure steps for one machine of a one-pass search under `--engine=auto`: the caps count what is stored, and 70 to 78 % of the cost was what the closures visit. The three now cost 1.79, 1.55 and 1.20 times; 0 of 82,716 corpus compiles move. The kind the emitted-size limit ends is K274.

## K270 — FIXED 2026-12-27 (lane mactools; met by the kit on the Mac; no plan row: a bug, D203) — TOOLING DEFECT: `sed -i` without a backup suffix fails on BSD sed, so test-doc-lint was red on the Mac

REPRO: `bash scripts/tests/pred_doc_lint.py.test` with a `sed` that reads the argument after a bare `-i` as the suffix (BSD): `FAIL: planted fault gave rc 0, want 1`.

CLASS: a test or tool script uses a GNU-only spelling of a host tool. Sites in scripts/ tests/ memfn/tests/: 12 files, all converted (tests/lib/sedi.sh, or inline where the script is copied or generated); with them the GNU-only dialect in the same lines (`0,/re/`, `\n` in a replacement, BRE `\|`, `{..d}` without `;`). Held by `tests/lib/run_gen_timeout_tests.sh` §9 (census and drill). NOT fixed (same kind): `date -d` and `stat -c` in scripts/tests/boxqueue.test (Linux-only: scripts/boxqueue needs flock and /proc), `sed '0,/re/'` in tests/uprops/run_uprops_tests.sh, `\s` in a sed script in tests/bench/compare/compare.sh.

## K269 — FIXED 2026-12-27 (lane mactools; found by the kit's lane r64u1 and journal, 2026-12-27; no plan row: a bug, D203) — TOOLING DEFECT: the spec cite scanner reads `measures S<n>` in prose as a section of measures.md

FIX: the `S<n>` form needs `<doc>.md`; the 6 sites the bare form matched in the tree were all prose.

REPRO (read in the code): `cite_re` (tests/spec_history/spec_cites.py) accepts a doc's bare stem, up to 8 separator characters including a space, then `S<digits>`. So a sentence where the stem is an English word (measures) directly followed by a sabotage id reads as a section of measures.md with that number, and `make test-spec-history` goes red as a dangling cite. It bit r64u1's report and the kit's journal (both reworded).

CLASS: a citation pattern whose short form cannot be told from ordinary words. One regex (`grep -n 'S{1,2}' tests/spec_history/spec_cites.py`: the two lines of `cite_re` and `cites_in`), applied to every stem under docs/spec/, several of them English words (measures, limits, findings, registry, tuning, vars). **Fix shape (class level):** the scanner's bare-`S` form needs a written mark of a cite (the `.md`, or `§`), checked first for how many real cites use the short form.

## K268 — FIXED 2026-12-27 (lane mactools; found by the kit on the arm64 Mac, 2026-12-27; on a clean tree; no plan row: a bug, D203) — TOOLING DEFECT: compile_class_selftest.py's core-limit call fails on the Mac, so simdfloor does not run there

FIX: the limit is set only where the host accepts it, else a NOTE line (tests/memfn/compile_class_selftest.py); Mac run OWED to the kit.

REPRO (the kit's report, not re-run on Linux): `run_sweep` in tests/memfn/compile_class_selftest.py calls `resource.setrlimit(resource.RLIMIT_CORE, (1, 1))`, which fails on the arm64 Mac. The 1 is deliberate (a piped dump handler ignores 0).

CLASS: a test script makes a host-specific resource call unguarded, so one host's refusal stops the whole check (cross-platform: Linux first-class, the Mac must run or say SKIP). 1 live site (`git grep -n 'setrlimit(resource.RLIMIT_CORE' -- tests memfn/tests scripts`). **Fix shape (class level):** set the limit only where the host accepts it (never above the current hard limit), and say on the check's own output when it did not.

## K267 — FIXED 2026-12-27 (lane mactools; found by the kit on the arm64 Mac, 2026-12-27; on a clean tree; no plan row: a bug, D203) — TOOLING DEFECT: run_g2_simd.py's host probe builds with `-march=x86-64` on any host, so g2simd does not run on arm64

FIX: the host probe and every x86 build are skipped by name on a non-x86 host (memfn/tests/run_g2_simd.py); Mac run OWED to the kit.

REPRO (the kit's report; the code read here): `host_skips` (memfn/tests/run_g2_simd.py) compiles its probe with `gcc -march=x86-64` and exits on a failed build, and `main` calls it with no architecture test.

CLASS: an x86-only step run on every host. 3 probe sites (`grep -n 'def host_skips' memfn/tests/run_g2_*.py`): run_g2_any.py and run_g2_mfind.py call theirs only when `platform.machine()` is x86-64, run_g2_simd.py does not. **Fix shape (class level):** the same guard as the two siblings, the x86 levels then listed as SKIPPED by name.

## K266 — FIXED 2026-12-27 (lane k266; found by lane k265; IN ALL THREE RELEASES; no plan row: a bug, D203) — WRONG ANSWER: a loop whose body can pass a place empty in two ways, one of them setting a group, is made possessive though something after it can tell the ways apart

REPRO (RUN by main, 2026-12-27, on main and on v0.1.0-beta, v0.1.1-beta and v0.2.0-beta alike): `(?:b(?:|())k){2}\1` on `bkbk` answered no match; Python and libpcre2 answer 0..4. Also `(?:b()??k){2}\1` there, and `(?:b(?:|())k)+c\1` on `bkbkc` (0..5). A match that is not one, from the removal of a harmless cut (seen with possessify off): `(?:b(?:|())k){2}+\1` on `bkbk` answered 0..4, right is no match. The way tried first can be the one that SETS the group too: `(?:(c?)?b){2}\1k` on `cbbck` (0..5), `(?:b(?:()|)k){2}(?!\1)` on `bkbk` (0..4). A callout sees the groups as a reference does: `(?:b(?:|())k){2}(?C"g1set")`. With nothing that reads the group, the span and the groups were right.

CAUSE: possessify's "one way to run an iteration" (`body_admits_unique_iteration`, src/opt/possessify.c) is decided on the letters the body reads. Two ways to pass an item taking nothing read the same letters and were counted as one.

CLASS: a proof that counts ways by the text they take, where the ways differ in what they capture. One place makes the fact; its readers: the marking walk (all three rows), the removal of a harmless cut and the callout advice (both through `pcrec_poss_survey`), and `pcrec_uniq_iteration` (2 calls, src/opt/revdet.c), which was not wrong: its shape scan refuses every body that can pass an item empty.

**Fixed (lane k266).** (U3): the body declines when an alternation has two branches that can be empty, or a quantifier other than `{1}` stands over a body that can be empty, one of those ways sets a group, and a reference or a callout anywhere in the pattern reads that group. A loop with groups nothing reads keeps its possessive form. No corpus pattern lost one. Tests: tests/possessify/twoways.rxt, tests/callouts/shapes.rxt, the K266 half of the sweep run_refempty.sh, tests/shown/k266_empty_ways.rxt; sabotage S5820 to S5827, S5835, S5836. docs/dev/lanes/k266_report.md has the counts. Review r404 (lane k266c): who reads a group is asked of `pcrec_bref_mark`, the one marked set; it holds called groups too, so a loop whose groups only a call names declines without need (`(?:b(?:|(c?))k){2}(?1)`; accepted).

## K265 — FIXED 2026-12-27 (lane k265; found by lane caretua4's answer sweep; no plan row: a bug, D203) — WRONG ANSWER: a loop never gives back before a group and its reference that can only be empty together

REPRO (main a75ea4387): `b+(k*+)\1` on `bbk` answers no match; libpcre2 10.46 (with and without its own auto-possessification) and Python answer 0..1: `b+` gives one `b` back, the group takes nothing there, and so does `\1`. Also `b+(?>(k*))\1`, `b+(k?+)\1`, `b*(k*+)\1` on `bk` (answered 2..2, right is 0..0). Without a cut too, where the loop itself sets the group: `(?:b(c?)k)+\1` on `bkbck` answered no match, right is 0..2. `b+(k*)\1` and `b+(k*+)\1c` were right. It could also give a match that is not one: `(?>b+(k*+)\1|bbk)c` on `bbkc` answered 0..4, right is no match.

CAUSE: possessify's ARM B, a reference's first character. A greedy loop may keep all it took when what follows cannot begin with a character of the loop's: where it could give back, the rest can only match by taking nothing. The proof needs the rest to be able to take nothing at the loop's end too. ARM B said "may be empty" of the reference by itself, but a reference is empty only while its group's text is, and a cut (around the group or inside it) or a loop around the group can have set that text to something else at the loop's end.

CLASS: a proof that reads "may be empty" of each piece on its own, for pieces whose emptiness goes together. In the tree one place makes that fact for a reference (`first_eval`'s A_BREF arm) and three questions read it: the marking walk, the removal of a harmless cut (`pcrec_discharge_atomic`) and the callout refusal (`co_seal`). Every other item that depends on the captures or the place already widened: a lookaround, a call, a variable, a callout, a context gate. docs/dev/lanes/k265_report.md has the counts.

**Fixed (lane k265).** A reference that can be empty, to a group under a cut, holding one, or under a loop that can give back, has no first-character set: it widens, as it does with the arm denied (`PossCap.varies`, src/opt/possessify.c). Accepted loss: such a group set before the loop starts, `(k*+)b+\1`, where the loop could keep its characters. Tests: tests/possessify/refempty.rxt and the sweep run_refempty.sh (both encodings, libpcre2 and Python); sabotage S5810 to S5814. **Narrowed (lane refloop, review r403 F3):** a loop whose body holds a reference is not counted: it has no position automaton, so it is never the loop that keeps all it took. `(?:\s+(\w+)=(["']?)\w+\2)*` has its three possessive loops again; S5840 to S5843. Why run_possdiff.sh missed it: in every reference pattern it had, the group stood before the loop or could not be empty, so its text never changed where the loop gave back.

REACH: in no release (`PCREC_XAXIS(9, POSS_BREF_FIRST` is in none of v0.1.0-beta, v0.1.1-beta, v0.2.0-beta); on main from 2026-10-07 (8d29e510f).

## K205 — FIXED 2026-12-22 (lane smallfix; found by review r292 cpset, F5; no plan row: a bug, D203) — the callout refusal's witness search scans a class's intervals pairwise

REPRO (lane landfix, `pcrec -p rx --features all -e utf8`, instructions:u of the whole refusal): `(?:[S]|[T]x)(?C"x,once")c`, S and T of n single code points each, disjoint and interleaved: n = 2000 / 4000 / 8000: 46 M / 180 M / 712 M (x3.9 to x4.0 a doubling; `co_char_min` is 99% of the samples at 8000). S = T gives the same figures. Control, `(?:a|ab)(?C"x,once")[S]`: 1.4 M / 2.3 M / 4.2 M. Refusal path only; no artifact and no answer.

CLASS: a sorted interval list scanned from its start per lookup, where the shared search exists (`cpset_first`, src/core/cpset.c). 2 sites, both src/opt/callout.c: `co_char_min` (quadratic, measured) and `co_char_has` (linear per lookup, not measured separately), 0 in memfn/src. **Fix shape (class level):** export the search and use it at both sites, with a work count on the refusal path so a test can see the cost; more than a few lines, so not taken with r292's fixes.

**Fixed (lane smallfix).** `pcrec_cpset_first` (src/core/cpset.c) is the one search, now over any sorted interval list; `co_char_min` searches both lists with it and `co_char_has` asks it. Instructions of the whole refusal at n = 2,000 / 4,000 / 8,000: 46 / 180 / 712 M before, 2.7 / 5.1 / 9.8 M after; the messages are the same. Work witness: tests/resource section 1f, `comin` (11,012 to 23,991 compared intervals at N = 1,000 / 2,000, ceiling 16 per lookup) and `cohas` (24 to 26); sabotage S5030, S5031.

**Review r301** (the manager's changes on the same branch): a class of one interval, a literal, goes through neither call nor search, since the search made keyword lists up to 2.1x slower to refuse. And a subject the last try of the same way failed on is not judged again: the search judged one per PAIR of ways, each against every way, so the refusal was CUBIC in the ways before this change too. Instructions, before K205 / now: 400 keywords 213 / 52 M, 1,000 ways of one CJK letter and `q` 14,961 / 330 M (0.9 s to under 0.1 s), peak memory 26 / 4 MB. Witness `cotry`, sabotage S5055. The search stays quadratic in the ways.

SIBLINGS. `cls_polarity` (src/opt/possessify.c) walks the context set from its start per class: at most about 128 intervals on every input found, left as it is (r301 SMALL-6; lane possquadfix edits it). Left, each a whole-list read or bounded: `nonascii_part` (src/ir/dfa.c, at most 64 intervals below U+0080), `nonascii_all`/`nonascii_same` (src/ir/dfa.c, need the whole set), the "any member above X" loops (src/parse/definitions.c, src/opt/lower_enc.c, src/enc/enc.c), and `cp_in` (src/ir/dfa.c), which is already a binary search but a second copy of it. None in memfn/src.

## K191 — FIXED (2026-12-21, branch lane/adm1221; found by lane flipref3x, 2026-12-18, r250 F6; seen twice) — TOOLING DEFECT: `regen_pins.py` d3 re-pin overwrote every `d3_floor.tsv` row's provenance, dropping hand-written notes

REPRO (twice observed on main's pins; the mechanism read in the code, not re-run here): edit a `d3_floor.tsv` data row's last column to carry a note (the `[CHECKERS] U3 flip: 101 -> 89 ...` text on `byte/c-default`), then `scripts/boxlock run -- python3 -I scripts/regen_pins.py --only d3` after any corpus change that moves a count. The row comes back as `repin pinregen <describe> <date>` alone: the note is gone (first seen at the [CHECKERS] U3 flip's pin, again at unit 2d's, r250 F6; both needed a hand restore).

MECHANISM: `tests/memfn/d3_floor.py` `floor_text` rebuilds each data row from the sweep with `provenance="repin %s" % a_note` and never reads the old row's provenance; `regen_pins.py`'s `d3_norm` (which ignores the last column when deciding "no change") then hides the loss from its per-pin report.

CLASS: a regenerator that rewrites a hand-annotated file wholesale (house rule: learnings §3, a generated pin keeps what a human wrote). Fix shape: `floor_text` keeps the old provenance and appends or replaces only its own `repin ...` prefix; a unit test on a row with a note. Not fixed at the time (r250 ruling).

FIX: `d3_floor.py` `provenance_after`: an unmoved row's provenance is kept byte for byte; a moved row gets the new stamp and then its hand note, marked `[RE-READ: written at <old counts>]` (a marked note keeps its first mark); `regen_pins.py` names each marked row in its report. A free stamp text (`--note`, `D3FLOOR_NOTE`) is closed by `[/repin]`, so it is never read back as a hand note. Check: `scripts/tests/regen_pins.py.test` (planted note, free stamp text, the report lines). It runs ONLY under `make testscripts`: neither `make test`, scripts/battery.sh nor CI names it, so a regression here is seen only when someone runs that target. As of 2026-12-21 `make testscripts` also stops before reaching it, on `scripts/tests/docs_subdir.test` (no script of that name, so the pattern rule has no prerequisite); run `make -C scripts tests/regen_pins.py.testreport`, or `-k`.

SIBLINGS (same class, no shared writer, so reported and not fixed): four other regenerators of hand-annotated pins exist, `grep -nE 'def apply_rxtsource|def apply_manifests' scripts/regen_pins.py; grep -nE 'r\[3\] = ' tests/ci/*.py`. `tests/ci/cloud_plan.py --write`, the PRIMARY writer of `tests/ci/cloud_test_shards.tsv`, rewrites every row's `weight_source` with a generic string (`ci-measured <label>`, or `ESTIMATE (no measurement; previous table weight)`), dropping the hand reasons on unmeasured rows: the defect, at its largest site. `tests/ci/shard_rebalance.py` replaces a measured row's `weight_source`, hand `ESTIMATE ...` notes included (the same table): a second site with the defect. `apply_rxtsource` keeps earlier text behind `; before that:` but replaces the previous `# pinregen` lead-in, so words typed into a lead-in are lost: narrow. `apply_manifests` appends only: not affected.

## K199 — OPEN, narrowed 2026-12-27 (lane caretua4: FIXED where the one-pass `^` search applies) (found by review r277 looklocdes2, F1, 2026-12-22; no plan row: a bug, D203) — a lookbehind before a pattern with a reachable `^` can search quadratically

STUDY (2026-12-23): docs/design/search_reread.md gives this and its three relatives one cause (a scan repeats a scan that stood in the same state at the same place) and one cure tried by hand; D228: `^` on the ordinary scan is built and on by default ([ENG-ABS-CARET], cures K199 and K238 where it applies); the memory is parked ([SCAN-MEMORY]).

NARROWED (2026-12-27, lane caretua4, [ENG-ABS-CARET] U-A4, on by default). A pattern with `^` on some branches is searched in one pass (docs/spec/tuning.md §2.64), so the REPRO's pattern is linear with a match's byte at the END of the text too: 33 / 67 / 133 / 266 thousand instructions at 4, 8, 16, 32 KiB, where `-fno-one-pass-caret` counts 48 / 192 / 767 / 3,068 million; the pattern with a second needed byte missing 33 to 262 thousand, was 42 to 2,684 million. STILL OPEN, the attempt scan where that search does not apply: a `\G` that can be reached beside another way in (`(?:^|\Gz|(?<=y))[a-z]+[^#]*\d` on `ay` repeated and `#1`: 34, 135, 537, 2,149 million), a line start (`(?m)^a[^q]*q$`, K202: 22 to 1,432 million), a pattern whose one-pass machines pass a limit, and the switch itself. Counts: docs/dev/lanes/caretua4_evidence/kcount.py.

REPRO (re-run by the manager on main 400d989d6's compiler): `(?<=key=)[a-z]+[^#]*d(?:$|^)`, default options, on `key=ab ` repeated (no `d`, so no match): 48.0, 191.8, 767.0, 3,067.8 million instructions at 4, 8, 16, 32 KiB, x4.0 per doubling. Linear controls: `--engine=vm`; the same pattern without the lookbehind, or with `(?:key=)`; with `(?m)...$` for the `(?:$|^)`. No answer moves.

CLASS: the attempt scan (used when `^`, `\A` or `\G` can be reached inside the pattern) starts again at every position, so it stays linear only while a test ends the search early. The search-code kit drops the test for a needed byte (`d`) when the lookbehind's byte is rated rarer, because the site states the needed bytes as facts, not as required. The rule is only sound for the ordinary scan, which reads the text once. **Fix shape (class level):** `req_pres_spans` (src/gen/emit_dfa.c) states the needed bytes as REQUIRED on the attempt scan; its comment "a DFA scan proves absence itself" is false there. Then ask the same of every other site that leaves absence to the scan: grep `req_pres_spans`' callers and every reader of `PCREC_ENG_ATTEMPT`. Siblings: K192 (quadratic search, another cause). SAME CLASS (review r278 F1, F2, F10): the kit's "dominated" rule drops the pre-check on the ordinary scan too, linear but up to x36 to x211; the general cure is prototyped in look_locate.md rev 4. RESULT (lane looklocdes4, 2026-12-22, unit KEEP): keeping the test makes this text linear, but with one `d` at the END of the text the search is quadratic again (47.8, 766.6, 12,270 million instructions at 4, 16, 64 KiB), and the fix shape above has the same hole. The real cause is the attempt scan starting again at every position; a cure must bound that, not only test for the byte first. A second needed byte that is missing (`(?<=key=)[a-z]+[^#]*d[^#]*;(?:$|^)` on `key=ab ;`) stays quadratic under KEEP and is cured by the fix shape. The lookbehind change of docs/design/memfn/look_locate.md avoids the class by its own condition, and does not cure this.

WITH KEEP (R-58, docs/spec/tuning.md §2.59; lane keepbyte) THIS STAYS OPEN: the needed byte nothing implies is tested before the search, so the REPRO text is linear now (2,044 / 4,095 / 8,190 loads at 2, 4, 8 KiB; 1.5 / 6.0 / 23.9 million before). The attempt scan itself is unchanged: with one `d` at the end of the text the test passes and it is quadratic again (47.9, 766.8, 12,271 million instructions at 4, 16, 64 KiB, look_locate.md); and only the rarest needed byte is tested, so `(?<=key=)[a-z]+[^#]*d[^#]*;(?:$|^)` on `key=ab ;` repeated, which has its `;` and lacks its `d`, is quadratic too.

## K198 — FIXED 2026-12-22 (lanes altbound, altboundfix; found by review r274 earlyref, F12, 2026-12-21; no plan row: a bug, D203) — the alternation merge's passes are outside its own work limit

REPRO (re-run by the lane; default options, CPU seconds): four-letter words beside runs of `z` of 400 widths, 5,000 / 10,000 / 20,000 words: 7.9 / 8.7 / 11.8 s; 48,000 words and 680 widths (474,939 bytes, the critic's 100 s): 66 s and 1,726 MB.

CLASS: a pass with a declared work limit that charges only part of its work. Siblings by grep: `PCREC_MAX_[A-Z_]*WORK` in src/core/limits.def is one row, this one, so no second pass has the shape by name; inside this pass the class is still open in one place, K160 (the union a fold builds); the comparison that confirms a fold was the other (K203, fixed). K194 and K200 are the same reading of a limit elsewhere.

**Fixed (src/opt/altnf.c).** (1) A pass for one width read every branch of the list twice; it now reads the branches of its own width, in one step each (the hash of "all but one position" comes from the branch's sum), a width with one branch gets no pass, and a width in which a whole sweep met no two branches with one key leaves the later sweeps. The whole list is still counted once per width in which two keys meet. Default options, instructions of the whole compile: 20,000 words and 400 widths 216 G before, 69 G after, the merge 11.5 and 0.02 s of CPU; 48,000 words and 680 widths 240 G and 247 MB after, the merge 0.12 s. With the VM forced, 30,000 words and 700 widths (399 KB, refused by the node limit): 26 s before, 0.13 s after. (2) Folds that enable folds ask for a sweep per two folds, so what the passes read is charged too, at one unit per 512 reads (`ANF_READS_PER_UNIT`); a count over the list costs an eighth of a read per branch, and two branches whose keys are equal by accident cost the positions their comparison read.

THE PRICE (review r287, ruled 2026-12-22: 512, and this is its last change). It weighs what a give-up costs, most often a refusal, not what a read costs. At one unit per read a cascade of 2,000 rectangles `[a-b][c-d]` that compiles in 0.03 s was refused; at 64 reads a unit the same cascade with two letters in front was; at 256 one with 60 letters in front. At 512, with the DEFAULT limits, no pattern main compiles was found refused: 45 configurations were each walked to the largest size that compiles (0 to 500 letters in front or behind, 1 to 300 widths, 1 to 40 alternations, 2 to 30 dimensions, up to 15,000 filler words and 20,000 duplicates). The dearest, 60 letters before each of 4,288 rectangles, spends two thirds of the limit.

STILL REFUSED, only with the emitted-size limits lifted (`--engine=vm --max-emit-code-bytes=4000000 --max-emit-bytes=8000000`): the plain cascade from 29,500 rectangles (main: 60 G, 8 s), with 7 letters in front from 14,250 (93 G, 18 s), with 30 from 8,125 (217 G, 35 s), five widths beside 20,000 duplicates from 7,875 (160 G, 21 s). If the price ever has to move again, the cure to build instead is structural: skip a pass at a position where no two branches share a key, as a width is skipped today (r287 F8f).

THE LIMIT IS PER CALL, not per compile: one call per alternation and attempt, and their times add up. Three alternations of 110 KB each: 12 calls, 4.2 s of merging in all (main 12.8 s), below the 10 s at which the calls of one attempt would have had to share it. One call that spends the limit takes 2.5 to 3.4 s when it goes on hashed reads, and 7.5 s when it goes on counting a list of 316,000 branches (1.2 MB, size limits lifted; main's default limits refuse a pattern over 500,000 bytes before the merge). What is not charged comes on top (the unions, K160).

GIVES UP EARLIER: a list whose adjacency work plus a 512th of its reads goes over 1,000,000. Its matcher is then larger, and slower than the one main emits: a trade, on built patterns only. None in the corpus or pcrec-bench.

Checks: tests/resource section 1g; sabotage S4816, S4817, S4852 to S4855, S4897 to S4899.

## K197 — FIXED 2026-12-22 (lanes altbound, altboundfix; found by review r274 earlyref, F11, 2026-12-21; no plan row: a bug, D203) — prefix factoring rebuilds every branch tail at every level: 2.5 GB before a refusal

REPRO (re-run by the lane): `a`*i `xy` `b`*(L-i-2), i = 0..L-2, L = 150 / 300 / 600 (22 / 90 / 360 KB): 132 / 648 / 2,506 MB; the last is refused after 27 s, 0.7 s and 125 MB with factoring denied. The suffix rule had the same shape (2,677 MB, 27 s).

CLASS: arena-backed builders that copy what they could share (coding guide), the family of K150 (the closest: a spine built per step, fixed), K154 and K194. Siblings by grep: `pcrec_spine_build` has seven calls (two here, two in altcls.c, one each in lower_enc.c, emit_vm.c and lmwalk.c); r287 read them and named no other with this shape. An arena byte budget per attempt (K196's ledger) would bound the whole class.

**Fixed (src/opt/altnf.c).** A branch is a sequence of elements through the whole procedure; what P leaves of it and what S leaves of it are windows on the same arrays, and a tree is built only for the finished list. The trees are the same. 34 / 142 / 216 MB, the last refused in about 1 s. K194's shape gains too (400 alternatives: 544 to 62 MB).

Review r283 found the two tables by width taken again for every list and round (200 rounds beside a branch of 200,000 letters: 724 MB, 97 MB with one pair kept).

Checks: tests/resource section 1g (360 KB, both rules, and the 200 rounds, under 320 MB and 4 s), tests/thread/run_compile_stack.sh (K194's shape under 64 MB); sabotage S4813, S4814, S4815, S4856, and S4793 re-aimed here.

## K196 — FIXED (lane ledgerbuild, 2026-12-22; found by review r274 earlyref, F10 and F13, 2026-12-21; no plan row: a bug, D203) — a compile rescued by a retry, and one refused after it, still builds whole over-limit artifacts

REPRO (the critic's, re-run by its coordinator): six nested `{41}` are refused at 2,975 MB although `--unroll=1` compiles in 17 MB; a 242-byte ring of calls is refused at 597 MB. The same before and after K151's fix: the second, complete run is not stopped early (docs/dev/reviews/2026-12-21-r274-earlyref.md, GROWTH-1, RETRY-2).

**Measured (lane attemptledger, 2026-12-22, at 8179f33e4; docs/dev/lanes/attemptledger_report.md):** both witnesses hold. The memory is the arena's per-node records, not the program text (2,893 of 2,976 MB on the nested `{41}`), so counting and discarding the text still takes 1,387 MB there. There is a SECOND cause, in the first run too: `vm_count_slots` walks every copy of a repeated body before the program is written. `(?:(?:(?:(?:[^x]y|y){20}|y){1,20}|y){20}){0,9}needle` compiles at 1,605 MB, a 2,740-byte pattern passes 4 GB, and twelve nested `{41}` pass 120 s.

CLASS: work done before a size refusal (K151, K154).

**Fixed (lane ledgerbuild, 2026-12-22; design review r290).** One run, in which every VM attempt stops at three times a size limit or at the VM-node limit, which is now a size refusal too, so the unroll ladder answers it (limits.md §8.1¶5, ¶6, §8.4¶1c). The slot count walks a repeated body once and multiplies (`vm_count_copies`), and an attempt's declared capacity is published before it can stop. Resident memory, before and after: six nested `{41}` 2,975 and 39 MB, the ring 597 and 15, the optional nest 1,605 and 127, the 2,740-byte pattern over 4 GB and 26, twelve nested `{41}` over 120 s and 0.1 s; each compiles at K=1. With the byte limits raised to 4e9 the node limit alone bounds an attempt, at several GB (twelve nested `{41}`; a ring of twelve calls over nested `{41}` 2.7 GB); `docs/dev/reviews/2026-12-22-r290-attemptledger-design.md` says 102 MB there, because the prototype reset its own peak counter at each attempt. Checks: tests/thread/run_compile_stack.sh MEMORY arm, tests/codegen/run_size_term.sh section 3c; rows S4907 to S4913. The passes before emission (K197, K198) stay outside it.

## K195 — OPEN (found by lane k192fix's sibling survey, 2026-12-21; no plan row: a bug, D203) — PERFORMANCE CLIFF: a VM artifact with a DFA pre-scan runs that scan again after every failed attempt, quadratic in the subject

STUDY (2026-12-23): docs/design/search_reread.md gives this and its three relatives one cause (a scan repeats a scan that stood in the same state at the same place) and one cure tried by hand; D228: `^` on the ordinary scan is built and on by default ([ENG-ABS-CARET], cures K199 and K238 where it applies); the memory is parked ([SCAN-MEMORY]).

REPRO (RUN on main 78630e9f0, `--features all --emit-main`, gcc -O2, `perf stat -e instructions:u`, whole process). Answers are the same with and without the pre-scan.

| pattern | subject | default, 16 / 32 / 64 KiB | `-fno-prefilter` |
|---|---|---|---|
| `(?>a\|ab)*c` | `abab..abc` | 884 / 3,524 / 14,075 M | 4.3 / 6.4 / 10.6 M |
| `(?>a*?)b` | `aa..ab` | 14.7 / 48.1 / 178.2 M | 3.8 / 5.4 / 8.5 M |

MECHANISM (read in the emitted `rx_search_run`): after a failed attempt the loop steps one position and calls `rx_prefilter` from there. The pre-scan answers for the pattern WITHOUT its cut or lookaround, so it accepts again at once, but only after reading to that wider match's end (here the end of the text), forward and then in reverse. Cost: failed attempts x distance to that end.

CLASS: a check that is only a filter is asked again with no memory of what it has already read. K192 is the same class at the scan's own re-entry (a kept hit bounds it); that memory does not help here, because the machine itself runs again. Reach: any VM pattern whose pre-scan accepts what the VM rejects (cuts, lookarounds, backreferences). The lane's survey flagged 12 corpus patterns; in some (`[^b]*+c`, `a+(?=(?<!a))`) the VM is quadratic by itself with or without the pre-scan, which is ordinary backtracking cost and not this bug.

**Fix shape (class level):** the pre-scan is a filter, so skipping a call never moves an answer: bound the total it may read by the progress made (an accept already in hand stays valid as "a wider match may start here"; or stop asking after its re-runs have read more than the subject once, and go on attempt by attempt). Which one is a design choice to be measured on patterns where the re-run pays. With the fix: cells in the counted-loads growth check (tests/litscan/gate_growth.py). Until then `-fno-prefilter` avoids it.

**TRIED AND CLOSED (2026-12-22, reviews r284 and r286, lanes k195fix, k195fix2, k195fix3; nothing landed).** The second shape above, "stop asking once the re-runs have read too much, then attempt the starts one by one", was built three times and missed the frozen cost line (no cell over x1.10 of today) each time. What any new design has to answer:
- Attempts cannot be priced by the step and work counters. A repeat that stops short of its minimum reads forward and charges nothing (x23 on `x[^q]{30000,}z`), and exempting wide repeats one at a time misses an attempt that holds many small ones (sixteen `[^q]{60}x`, utf8: x1.83).
- Leaving the pre-scan disturbs the `adaptive` rows' jump measurement, and a call that answered can then give up (r286 F1). Forbidding new step blocks cures that and makes `(?>a*?)b` x1.49 dearer at 2 KB.
- Not tried: the first shape, keeping the accept already in hand as "a wider match may start here", which prices nothing.
- The owner (2026-12-22) on `(?>a*?)b`: the group can simply be removed. RUN: equal to `b` on libpcre2 over all texts of a, b, c up to 8 bytes (19,681 questions, 0 differ), and so are `(?>a+?)b` = `ab`, `(?>a{2,5}?)b` = `aab`, `(?>(?:ab|a)*?)b` = `b`. General rule: a lazy repeat that ENDS an atomic group runs its minimum count only. That cures this witness for good (it becomes a plain DFA), not the class: `(?>a|ab)*c` and `(?>[^q]{60}x)` have no lazy tail. pcrec has no such rewrite today. Filed as [LAZY-TAIL-TRIM], unscheduled.
The code is on lane/k195fix2 (0832f402b; its own K195 entry says FIXED: never merge it). Report and trial: docs/dev/lanes/k195fix3_report.md.

## K194 — FIXED 2026-12-21 (lane earlyrefuse, merged fc26015de; marked by lane earlyrefuse2) (found by review r269 lmspine, GENFORM-1, 2026-12-21; no plan row: a bug, D203) — alternatives sharing ever longer prefixes cost gigabytes in `pcrec_altnf`, and the pattern is ACCEPTED

REPRO (RUN, main): `ab|aab|aaab|...`, n alternatives. n = 50 / 100 / 200 peaks at 31 / 312 / 3,515 MB (x10 per doubling) on a pattern of 20 KB; rc 0.

MECHANISM (the critic's heap profile; the code read, the attribution not re-run): `anf_heads_init` (src/opt/altnf.c) takes a new bucket table from the COMPILE arena on every merge pass, and factoring runs a pass per shared letter per list. The arena frees nothing before the compile ends.

CLASS: scratch memory of a repeated pass taken from an arena that lives for the whole compile (coding guide: arena-backed builders). Sibling in the same file: K160 (time, not memory). Fix shape: one head map per compile that grows and is reused, or a scratch mark released after each pass; then grep the other passes under src/opt for a per-round `pcrec_arena_alloc(&cx->arena, ..)`. A growth-section cell with the fix.

**Fixed (lane earlyrefuse, 2026-12-21).** One head map per merge, cleared per pass (`anf_heads_init`, `anf_heads_clear`, src/opt/altnf.c). n = 50 / 100 / 200: 31 / 312 / 3,515 MB to 9 / 27 / 121 MB. No emitted byte moves. Cell: tests/thread/run_compile_stack.sh MEMORY arm, n = 200 under a 64 MB cap (192 MiB until K197); sabotage S4793, which since K197 is seen in tests/resource section 1g. It is not a tests/growth/cells.tsv row: that table holds pairs just before and past a named limit, and this shape meets its first limit only near n = 800, at 2.5 GB and over a minute. What is left (about 4.5x per doubling of n, the pattern's own text being 4x) is K197 (fixed 2026-12-22).

## K264 — OPEN, one piece left, the kit's (found by the kit's critic round r390, 2026-12-26; repeated by main; the rest fixed by lane k264, 2026-12-27; no plan row: a bug, D203) — WRONG SIZE FIGURE WITH SIMD ON: a length pcrec quotes or decides on is not the SIMD-off length

REPRO OF WHAT IS LEFT: `build/pcrec -p rx --features all --warn-emit-bytes=1 -o x.c --pattern '(?<=ab)(?i:cdef)'` quotes a figure 69 bytes longer with SIMD off than with `-fmemfn-simd=x86-64` or `x86-64-v3`; `(?<=foo)(?i)bar` 99. SIZE: the clause checks the context stated before the run (at most `MF_MAX_BACK`, 8, bytes back), so its length is set by how many positions that is and each one's byte set. LARGEST SEEN 2,075 bytes, `-e utf8`, `(?<=[^x][aeiou](?i:q)\d[ab]\s[aeiou][^\w])(?i:abcdefgh)`; of 1,500 generated lookbehind-before-caseless-word patterns at x86-64-v3, 568 took a vector form and 495 of those read short (review r398). HOW OFTEN IN THE CORPUS: of 6,879 patterns (two engines, three targets) only the two above move, at default options and under `--trace`, `--emit-main`, `-fno-comments`, `--encoding=utf8`; under `-i` (one pattern in three swept) 8 move, by 127 to 211 bytes. A COMPOUND'S PART can have it: `--no-captures --pattern '(?i)(?:^|[^\w])foo(?:[^\w]|$)'` quotes one part 211 bytes short at x86-64 and x86-64-v3; the compound is then declined and the shipped figure is equal. That cell is pinned at 211 (`PART_P4`, tests/memfn/simd_floor_check.py). No shipped compound with the clause was found.
WHY: the kit's rule P4 (memfn/src/presence.c) drops the run landmark's context check from the scalar body where the function has a vector rung. That body is outside every bracket and the host is told nothing, so pcrec cannot count the dropped clause. NEEDS (kit): the sink told, at the body, the bytes of the SIMD-off text the written text stands for; pcrec's side is ready (`pcrec_sb_count_as`). The check (`note_issues`, tests/memfn/simd_floor_check.py) holds the shortfall to exactly the clause, so it goes red the day the kit reports it, and the allowance is then deleted.
BREAKS: docs/spec/limits.md 8.3 paragraph 1. A pattern within those bytes of a limit can be refused with SIMD off and accepted with it on. No answer is wrong.
CLASS: a replaced piece of text whose own length is not given back.
**Fixed for the four pieces pcrec can see:** the selector's replaced call line (45 to 50 bytes short), the `TARGETS` stamp's value (every artifact: 1 long at armv8-a, 3 at x86-64-v3), the `MEMFN_FORMS` stamp's value (4 to 11 long), and a header line moved ahead of the target's region (19 or 20 short for each line: 38 corpus compounds, most `--trace` artifacts). One record, `StrBuf.simd_instead`, with two writers (`pcrec_sb_simd_close_as`, `pcrec_sb_count_as`), read by both decision views. The check had allowed the stamped figure to move by up to `SIMD_GUARDED_BYTES`, which hid it, and read no note; it now demands equal figures in the notes, the two stamp wordings and refusals. Sabotage S5760-S5764.

## K263 — FIXED 2026-12-25 (lane k263; found by critic round r372, 2026-12-25; repeated by main; no plan row: a bug, D203) — REFUSED WITH AN INTERNAL ERROR: a possessive or atomic item whose body can never match past the search start

REPRO: `build/pcrec -p rx --features all -o x.c --pattern '(?:c\G)?+'` (default options): "internal error: compound part 'q' was refused where its whole pattern was not: possessive quantifier requires the VM engine, which --engine=dfa excludes". Also `(?:c^)?+`, `(?:c\G)*+`, `a(?:c^)?+`, `(?>(?:c\G)?)`, and not only optional items: `(?:c^|\Gb)++`. libpcre2 matches the first (empty at 0).
CLASS: a rewrite that prunes leaves behind a construct whose need its pattern had already lost, so two builds of one language disagree on the engine. TRACED: the whole pattern loses its cut to the free discharge (`pcrec_discharge_atomic`), which drops a cut only over an `A_REP`. The split derivation (src/opt/derive.c) runs before that pass, kills the floor anchor and prunes the `A_REP` under the cut to EMPTY (`?`, `*`) or to the never node (`+`), so in `q` the discharge no longer recognises the cut and keeps it. K235's check spoke, rightly; it is unchanged.
SITES: one. Of the two parts any compound row has, only `q` is compiled from a derived tree (`grep -n 'pcrec_derive_' src/core/compound.c`).
**Fixed.** The derivation finishes its own pruning: an atomic group over the never node or EMPTY is that body, since a body with no second way to match leaves a cut nothing to delete. Not taken: deriving `q` after the whole pattern's discharge; it fixes the same patterns and moves artifacts main emits (`^a|(?:b|c)*+$`), because the merge pass then walks a body the cut used to wall off.
MEASURED: of 3,136 generated patterns the compiler before the fix refused 491, in each encoding; now none. Rows: tests/assertions/never_item.rxt. Generator: tests/compound/check_cut_parts.py. Sabotage S5472, S5473.

## K262 — FIXED 2026-12-25 (lane k262late; found by critic round r370, repeated by main; no plan row: a bug, D203) — GIVES UP INSTEAD OF NO MATCH: the needed-byte test is dropped behind a scan that finds too much

REPRO: `^(?=([a-z]+)+@)a(?=(@))`, `--features all`, default options, `rx_search` on 30 `a`s: -2 (steps exhausted); on 12: no match. Without the `^`: no match at both. (CORRECTED 2026-12-25: main first filed the shorter `^(?=([a-z]+)+@)a`. That one gives up with AND without `^`; its needed byte is `a`, as a lookahead's byte never joins the needed set, so it is not this bug: plan row [REQ-LOOKAHEAD-BYTE].) The right answer is no match (libpcre2 at its default limit stops too, from 22 `a`s; with a raised limit it is the reference). A sibling of K64, whose own witness `^([a-z]+)+@` is still right.
WHERE: `req_route_one_attempt`, src/gen/emit_dfa.c: the VM arm drops the test where the DFA in front "is itself the no-match proof", and asks for that `!fit.prefilter_collapsed`. A scan is also too wide where a lookaround was ERASED from it; then it proves nothing about the byte the lookaround needs. CLASS: a reader asks HOW THE SCAN WAS MADE instead of whether it is EXACT (`pcrec_cand_lang_exact`); the ties note counts four such readers; this artifact stamps `RX_VM_PREFILTER_LANG "exact"`. The owner's rule (D234 addendum 1): depend on the data, not the method.
**Fixed:** at the give-up, not in front of the search (reviews r377, r379 and r381: every repair in front made searches pay that end normally). Where the search loop would return a give-up it asks `<prefix>__gave_up` whether the text from that attempt on lacks a needed byte, or the needed run (whole, from inside a lookbehind if it begins there); if so the answer is no match (`vm_asks_absence`, `vm_emit_gave_up`, `vm_emit_gave_up_exit`, src/gen/emit_vm.c; limits.md 2¶2). The admission in front keeps its text and is a speed choice only. A search that ends normally runs no new test, but code generation moves it (review r384 B, 43 asking shapes, 2,236 cells, gcc -O2): mean -0.7 % instructions (64 K cells -0.3 %), 189 cells of 18 shapes over +0.5 %, worst 64 K cell +2.5 % (+5.0 % on one other text), worst short call `(\w+?);` `--engine=vm` on empty text 46 -> 62 (the frame and stack check now come before the early returns). Emitted only where an attempt can give up and something is needed. Tests: tests/lookaround/k262_needed_proof.rxt, run_prechecks.sh 5.13, the opt-in tests/lookaround/k262_giveup_sweep.py; S5505-S5514.
LEFT, each a give-up as before and none of them this bug: a byte only a lookahead needs ([REQ-LOOKAHEAD-BYTE]); a needed run past its 32nd position, or a second run beside the stored one (src/facts/req.c keeps one); the anchored entries, which never had the test; an `_in` caller whose two capacities are exactly the fast tier's, on FRAMES.

## K261 — FIXED 2026-12-25 (lane k261; found by critic round r368, repeated by main; no plan row: a bug, D203) — LEGAL PATTERN REFUSED: an end-pinned alternation whose tie no text can produce ends in an internal error

REPRO (before the fix): `build/pcrec -p rx --features all --pattern '\w$|x\s\b$|\s$'` and `'\n\s\b$|\s(?<!b)$'`: "internal error: mark_prio found no tie on a machine the tie fact says ties (endmark.md R.1.4)", rc 1. `--engine=vm` compiles both; libpcre2 accepts them. No wrong match. 167 of 50,000 generated end-pinned alternations (`tests/endmark/tie_sweep.py`, seed 1), and 2 more by the second cause below.
CAUSE: a match can end at `n` or before a final newline; a TIE is both ends from one start. The tie fact was an OR over the whole state table of the tagged reverse machine. The table also holds the machine's interior starts and their END views, closed for "a word byte stands at the subject's end". There the `\b` before the tail holds and `x\s\b$` matches. No text has a byte at `n`: the walk starts at `s0` only, and from `s0` no state of either witness holds two distances. The forward probe (`mark_prio`) was right, the tie fact was the over-count.
CLASS: a fact about a machine's RUNS read off its whole state table (K174, K178 were the first two); it breaks the rule those two set, that such a fact is asked of the run walk.
**Fixed:** the tie fact is `PcrecDfaFacts.ties`, a third row of that walk (`dr_tie_read`, src/ir/dfa.c), written where the machine is built. The comparison with the forward probe is unchanged and still a hard error (S884 plants a real contradiction; S5458 the old reading; S5460 a missed tie). Such a pattern now takes the `two-seed` form.
**Second cause, found by the sweep, same function:** `(\B(?<=ab)\s+?$)` ended in "state 6 carries a scan edge and is named by seed family seed[1]". The scan-edge pass asks whether a prefilter writes a start state mid-scan, and the answer (`pcrec_dfa_scan_state_written`) knows the forward machine by its place in the Job. The marked machines were asked before they were put there, so the answer was always no. Now the pass runs after the swap (S5459). Critic r371 met the same cause on main by itself, in another shape: an atomic group after a counted run and `\b`, under `(?s)`, with an end pin. `(?s)\b_{0,2}(?>__).*\Z`, `(?s)(?:X|)\b_{0,2}(?>__).*$` and `(?s)(?:-|)\ba{0,2}(?>aa).*\Z` were refused in byte and utf8 (the `offset-set-bounded` prefilter reseeds there); all three compile now and are in `tests/endmark/b3_rows.rxt`.
SIBLINGS of the class (376 internal-error raises read by message; the comparisons of two derivations where one side can over-count): five, read, not reached by an over-count: the "live interior start state" check, `seed_write_live`, the DFA hat's reseed check and `seed_cell_not_edge_head` (src/gen/emit_dfa.c; the last was reached by the second cause), and `cstart_check_omission` (src/ir/nfa.c, with src/facts/kset.c).

## K260 — OPEN, narrowed 2026-12-25: equal classes FIXED (lane rangemem), different classes and lookarounds left (found by critic r366, 2026-12-25; measured by main; no plan row: a bug, D203) — MEMORY BEFORE A REFUSAL: a wide Unicode class written many times costs about 1 MB a copy

REPRO: `[\p{L}]` written n times, `--features=all -e utf8`, default limits, main 5047a0e00: n = 500 / 1,000 / 2,000: 502 MB 2.8 s / 1,000 MB 5.1 s / 2,009 MB 26.7 s; the first two compile, the third is refused as too large. n = 10,000 (a 70 KB pattern): 10 GB and still running at 60 s (the critic's run). `[a-z]` 2,000 times: 27 MB, 0.1 s.
Linear in n, so no term is quadratic. CLASS: work done before a size refusal (siblings K151, K197 and [REFUSE-EARLY]); each copy is lowered to its own byte states (about 298 for `\p{L}`). Which pass holds the memory is NOT traced. Fix shape, to be checked against it: refuse from a count (copies times the class's states) before the machines are built, or share one lowered class among its copies; the character-kind step (docs/dev/lanes/charspan_report.md) would need 3 states in place of 298.

**Cause traced (lane rangemem, 2026-12-25, main 8e2904663; heap profile, `docs/dev/lanes/rangemem_evidence/`).** Not the machines: at 500 copies (502 MB) 76% is `pcrec_lower_enc`, which split, sorted, merged and built the byte tree of every copy (772 KB spent for a tree of 234 KB, in an arena that frees nothing), and 19% is the necessary-run walk (`src/facts/req.c`), which folded each tree again. CLASS: a value of the SET computed once per WRITTEN class.

**Fixed for equal sets.** The lowering keeps one byte tree per set (`WideMade`, src/opt/lower_enc.c; the key's hash is confirmed by comparing the intervals) and the walk keeps one value per tree (`rb_wide_val`). 500 / 1,000 copies: 502 / 999 MB to 54 / 81 MB; 10,000: 574 MB, 5.4 s, refused. The same holds for `(*UCP)\w`, `\P{L}`, `(?i)` sets, captures, `\p{L}+`, alternations and compound parts. No emitted byte or refusal text moves. `pcrec_lower_shared_check` refuses the compile if a pass writes to a shared tree. Cells: tests/resource [K260], tests/utf8/wide_share.rxt; S5450, S5451 (a wrong share), S5452.

**Left, at 1,000 copies (main / now):** n DIFFERENT wide sets, 1,098 / 1,100 MB (nothing to share; 70% of each class's cost is dead scratch, so releasing it would save about 3x); `(?<=\p{L})a` 1,463 / 233 MB and `(?=\p{L}).` 1,158 / 243 MB (about 234 KB a lookaround, not traced; both refused as too large). Smaller: the parse's own 35 KB a copy (`pcrec_ast_class_from_iv` adds range by range) and 10 to 20 KB in groups.c. `\p{Han}` 500 times, 11 s in the DFA attempt, is another cause. A refusal from a count was NOT taken: 1,000 copies compile, and `pcrec_size_floor` refuses only past three times a limit, so a tighter count would refuse patterns that compile today (D158).

**Also left (review r369, PLAN).** (1) `tests/resource/heap_peak.c` is a second copy of the wrapped allocator counter in `tests/lib/heapcap.h`: give heapcap.h a peak figure that both read. (2) SUSPECTED, no Mac to try it: the [K260] heap cell links with `-Wl,--wrap`, a GNU ld option that Apple's linker may lack, so the cell would report a failure there; the older F6(b) cell of the same suite has the same need. Settle both at the next Mac run.

## K259 — FIXED 2026-12-24 (lane cutsuite; found by main on cloud run 51712866515, S3908; no plan row: a bug, D203) — FALSE VERDICT: a sabotage arm whose runner stops early is scored "0 failed"

S3908 read `core:0fail/8pass`, UNDETECTED. Its log has three FAIL lines from product_check; then decline_refusal_check.c does not build (the plant leaves `maxrows` unused under -Werror), the runner exits 1 before its total, and the arm's `tail -1` reads a sub-binary's `checks failed: 0`. Repro (before the fix): `bash tests/mech/run_sabotage_matrix.sh S3908`.

CLASS: a count read from a log as a measurement while the runner's exit status is read nowhere; the matrix's rule that an unmeasured arm is never detected and never undetected (tests/mech/CLAUDE.md, `score_arm`). Siblings: every arm; about 113 scrape a count the same way (109 the first match, 4 the last).

**Fixed.** One place, `ARMT` (`arm_bounded`), records each non-zero end of a suite an arm runs, and `score_arm` reads a count of 0 with such an end as unmeasured, plant tree and clean tree alike. `scripts/check_matrix_arm_bounds.py` already requires `"${ARMT[@]}"` of every arm's suite, so a new arm is covered. Excused by design: `pc4` status 1, `framebuffer` status 3. A count above 0 stands. Self-test: `_clean_arm_selftest` (mutants: docs/dev/lanes/armbasefix_evidence/scoring_mutants.py). Six core-suite rows left a symbol unused in src/ir/dfa.c, which decline_refusal_check.c includes (S3786 S3827 S3839 S3869 and, by an indentation warning, S3904 S3968); S3908 and those six now build. The fix lands on main in one branch with [SABCOMPILE] and review r362's repairs (lane mechtrust, merged by lane landmt), which also make the `spechistory` arm sum its runner's two totals and `memfnd27frame` count only a broken floor.

## K258 — FIXED 2026-12-24 (lane lazystar; found by review r350 F2, 2026-12-24; no plan row: a bug, D203) — WRONG ANSWER: a lazy open loop with a minimum of 8 or more matches too little

REPRO (RUN, main e9732fa00 and v0.2.0-beta): `(?>a){8,}?c` on 30 `a` then `c` answers 22..31, libpcre2 10.46 0..31; `^(?>aa){8,}?c` answers no match. No atomic group is needed: `(a|ba){16,}?(?=c)` too. Of 500 generated patterns 40 differed, on both routes to the VM.
CAUSE: possessify proves that the loop can never usefully give back, so its choice points may be cut at its exit. That licence is "run to the top, then cut". On the counter rung (minimum at least the unroll count, no maximum) `vm_counter_rep` handed the tail to `vm_star`, which read `greedy` alone: the loop left at its minimum and the cut dropped the frame that would have gone on. In the code since the possessify rung (v0.1.0-beta has the same call).
CLASS: a cut placed by a proof about the top of a loop, on a loop not run to the top. Siblings (grep `u.rep.greedy || a->u.rep.possessive`): `vm_poss_chain` twice and `vm_poss_star` once pass the licence; `vm_counter_poss_opt` and the cursor's scan never read the preference; this was the one caller that did not.
**Fixed:** `vm_star` takes the preference from its caller. 500 of 500 generated patterns equal libpcre2. tests/atomic_groups/lazy_open_tail.rxt; S5399.

## K257 — FIXED 2026-12-24 (lane bugset3; review r340 F5, 2026-12-24; no plan row: a bug, D203) — corpus readers drop a file that `--list-source` refuses, without a word

SITES: scripts/cls_identity.py, tests/startset/startset_lib.py, tests/endmark/mover_census.py (`corpus()`), tests/codegen/reqcube_check.py: `rc != 0` on `--list-source` and the file is passed over. scripts/emit_sweep.py had the same: with a binary older than the corpus its 95 blocks of one file left the population, and a floor read 577 for 672 (fixed on lane/smallchecks: the run ends, naming the file).
CLASS: a population read that treats "cannot read" as "holds nothing"; K239's and K246's, in the checks.
**Fixed (lane bugset3).** One walk of the corpus, `corpus_rows` (scripts/emit_sweep.py), which every reader takes its rows from; a file that cannot be listed ends the run by name. A grep of scripts/ and tests/ for the shape found a FIFTH reader, tests/vm/trail_checkpoints.py, which never looked at the exit status; it is on the same walk. Left as they are: tests/harness/verify_rxt.py (a file whose includes cannot be read is KEPT, so its population cannot shrink), tests/lookaround/run_product_emit.sh and tests/vm/run_trail_compact.sh (named files; no block is a failure). The one-off probes under docs/ are records and were not changed.
Found with it: emit_sweep, cls_identity and mover_census cut a row at U+0085 and U+2028 (Python's `splitlines`), which ten corpus patterns hold: cls_identity lost those ten blocks (8,331 of 8,341), the other two compiled ten patterns cut short. A row now ends at a newline alone, and one that does not fit the header ends the run. Tests: scripts/tests/emit_sweep.py.test (each reader on a tree with an unlistable file, and a closed list of the scripts that run `--list-source` themselves); reqcube_check.py, which reads its own tree, was shown red by hand. Sabotage S5353, S5354.

## K256 — FIXED 2026-12-24 (lane readfix; K239's open part, given its own entry by review r338 F8, 2026-12-24; no plan row: a bug, D203) — a refusal of an unreadable file does not name the line that asks for it

REPRO: `lib "locked.rxt"` with the file at mode 000: `locked.rxt: cannot be read: Permission denied`, with no file and line of the `lib` or `include` line. A missing file is refused with both. Three such refusals.
CLASS: a refusal about a file raised where the asking line is not known.
**Fixed (lane readfix).** The asking line (`RxtAsk`, src/parse/rxt_source.c) goes with the file to every place that looks one up or reads one for a `lib` or `include` line, and the one composer of the refusal (`lib_unread`) puts it first: `entry.rxt:1: locked.rxt: cannot be read: Permission denied`, the innermost line at any depth. The refusal stays a failure of the read and not the line's own (`rxt_fail`, the entry's first fix shape): a reader of fragments passes over a line's own refusal, and K234 rests on this one never being passed over. Tests: tests/cli, the K256 rows, and the K234 rows for libraries and fragments; sabotage S5339.

## K255 — FIXED 2026-12-24 (lane bugset3; review r338 F5, F6, F19, 2026-12-24; no plan row: a bug, D203) — a library's path grows with each `lib` line, and a linked library is parsed twice

REPRO: 800 libraries, each `lib "../d<i+1>/x.rxt"`: refused as "names no readable file" past about 525 though every file exists (the spelling passes the system's path limit; before lane inputfix the rest was dropped silently). At 40 levels a missing file is refused without its name, the message being full. 100 links that name each other take 2.4 s, between square and cube.
CLASS: a path kept as the sum of its spellings.
**Fixed (lane bugset3).** (1) `line_dir` (src/parse/rxt_source.c) is the one answer to "which directory does this line resolve in": the one the file is spelled in, until the result would be 256 bytes, what a message holds; then that directory's real path. It serves `lib` and `include` lines alike: `include` had the same growth. A real path that does not lead to the directory (one above may not be searched) is not used (`usable_real`): the spelling stays. (2) A message that quotes text of any length is composed by one cutter, shared/message_fit.h (`limits.md` §3.5¶5): the advice goes first, then the middle of the longest quoted texts, and what is wrong, the line numbers and a digest stay whole. Every refusal of the `.rxt` reader, the knowledge module, the measurement sets and the pattern parser goes through it. (3) A link from another directory takes its lines from the first read of the file (`relink_lines`); its `include` lines, which the parse resolves, are resolved again beside the link. M instructions, before and after: 800 libraries, refused at 73, now built at 41 (400: 55 and 27); 40 levels to a missing file 1.7 and 1.7; 25 / 50 / 100 mutual links 26 / 89 / 487 and 24 / 64 / 228 (2.2 s and 0.8 s; what is left is the square of the links, each naming every other). Tests: tests/rxtsource, the K255 rows and the long values after them; tests/cli, the K255 rows; tests/code, a definition's paths in the code gate; tests/core/message_fit_check.c; sabotages S5356 to S5358, S5372, S5373, S5376, S5377.

## K254 — FIXED 2026-12-24 (lane readfix; found by review r338 F4, 2026-12-24; no plan row: a bug, D203) — a library's own text reaches the terminal raw

REPRO: a library whose `lib` line holds a carriage return and an escape sequence: the refusal prints them, and the location on the screen is overwritten. A library's parse error does the same.
CLASS: caller text printed without the escaping that code headers get.
**Fixed (lane readfix).** One printer (`pcrec_message_line` and `pcrec_message_text`, shared/message.c) escapes control characters and bytes that are not UTF-8 as a message is printed. Every message that can quote such text goes through it: `cli_err`, the messages about an output or input path, the two that name targets and files piece by piece, the library's one note about a file, and every message of `pcrec-analyze`, which had the same defect. A caller of the library gets `pcrec_error.msg` as it was: escaping is the printer's. Test: tests/cli/message_check.py; sabotage S5338. The two K240 rows of tests/cli now expect the placeholder's byte escaped.

## K253 — FIXED 2026-12-24 (lane readfix; found by review r338 F3, 2026-12-24; no plan row: a bug, D203) — a listing that could not be written exits 0

REPRO: `pcrec --help > /dev/full`, `--version`, `--list-limits`, `--list-source FILE`: exit 0 and nothing said. (`-o /dev/full` was refused rightly.)
CLASS: K239's on the write side: a cut output taken as a success.
**Fixed (lane readfix).** `main` asks once, after every form (`output_done`, cli/main.c); the five forms that asked for themselves no longer do. `pcrec-analyze` asked already in every form (K250). Test: tests/cli/stdout_full_check.py runs every option `--help` lists in twelve contexts, and each run that prints again on `/dev/full`; sabotage S5337.

## K252 — FIXED 2026-12-24 (lane readfix; found by review r338 F2, 2026-12-24; no plan row: a bug, D203) — an output name holding the prefix placeholder's bytes gives an artifact that does not compile

REPRO: `pcrec -p myfn -o $'\x01qx.c' --pattern 'a+b'`: exit 0, writes `\x01qx.h`, and the `.c` says `#include "myfnx.h"`. With another byte after the 0x01: refused as an internal error.
CLASS: K240's: caller text put through the prefix rendering. K240 fixed it for messages; the artifact holds caller text in the header's name.
**Fixed (lane readfix).** `pcrec_sb_verbatim` (src/core/sb.c) writes such text so that the rendering gives back its bytes. The places where caller bytes enter an artifact, counted by reading and by a run of each with the placeholder in it: (1) the header's name in `#include "..."`: the one that was unsafe, since C has no escape there, and the one user of the new function; (2) the pattern in the provenance comment, `rx_info` and the listings, (3) the template text, (4) `#line` file names and the segment comments, (5) `rx_info.name`, a library caller's: all escaped (`pcrec_sb_ctext`, the string-literal writer), so no 0x01 is left; (6) embedded code: a control character is refused; (7) a `code-header`: printable ASCII only; (8) the prefix, group, definition, variable, callout, analysis and measurement-set names: identifiers or lowercase names, checked where read. The substitution artifact is not rendered at all.
In the same place: a header name holding a `"` or a line break gave a `.c` that does not compile either; it is refused (`cli.md` §1.2¶1). Tests: tests/cli, the K252 rows; sabotage S5336.

## K251 — FIXED 2026-12-24 (lane readfix; found by review r338 F1, 2026-12-24; no plan row: a bug, D203) — a wrong pin on an `include` line is accepted when the included file does not parse

REPRO: `include "frag.rxt" sha256 000...0` with a good `frag.rxt`: refused, pin mismatch. With one malformed line added to it: exit 0. The same for the entry's own `include` and a library's. No code gets in this way: a file that does not parse gives none.
CLASS: K246's: a failure left to a reader that never looks. `reach_includes` gave the failed file's edge no digest, and `reach_verify` passed an edge without one (src/parse/rxt_source.c).
**Fixed (lane readfix).** The digest was already taken before the parse; the edge now keeps it when the file's lines refuse, and `reach_verify` refuses a pinned edge that has none. The ways an edge had no digest, or was no edge: (1) the file's lines refuse: verified now; (2) the lines of such a file, which were read and never became edges: they are edges now, up to the refusal; (3) a file that vanished, changed its length or states a false one (`/proc/version`) between the line and the read: refused when pinned; (4) a `lib` file that does not parse refuses the build itself; (5) a file already read has its first read's digest (S5078). A chain through a file that does not parse now counts for the every-chain rule too. Tests: tests/code, the K251 rows; sabotage S5334, S5335.

## K250 — FIXED 2026-12-24 (lane analyzemem; seen by lane inputfix, repeated by main; no plan row: a bug, D203) — CRASH: `pcrec-analyze` had no answer for a failed allocation

REPRO: a 60 MB text of one letter, `ulimit -v 60000`, `--digest-only` or the scan form: signal 11 (at 90,000 KB both pass). `--check` with a 57 MB bundle: signal 11 at 200,000 KB. Exit 139, nothing said, and what stdout holds by then is not a bundle. After lane inputfix's read check the two read forms said "Bad address" instead; `--check` and `--dump-doc` still died by signal.
CLASS: an allocation whose failure nobody asks about: every `malloc`, `calloc`, `realloc` and `strdup` call in analyze/, none tested. libpcrec has its rule for this (src/core/NOTES.md); this binary links none of it and had none of its own.
**Fixed.** One allocator (`xmalloc` and its siblings, analyze/count.c): "pcrec-analyze: out of memory", exit 2, sizes that would overflow included; a file that cannot be opened for want of memory is said with its path and the system's reason. Every command allocates before its first byte of output, so stdout stays empty (`render_bundle` and `dump_doc` sort their rows first). tests/core/alloc_calls_check.py holds that no allocation is made beside it (analyze/, shared/); tests/findings/analyzer_alloc.py fails each in turn in every form. shared/ allocates nothing. Sabotage S5326-S5328.

## K249 — OPEN, narrowed (lane needbyte, landed 2026-12-25 by lane landnb, abi 120) to the start scans, the attempt scan, `cover` and `rev-end`; FIXED for the landmark walk and the character walk (found by review r336 F2, 2026-12-24; no plan row: a bug, D203) — SLOW SEARCH: a search drops the test "is the needed byte still ahead?"

CLASS: the row `dominated` said "another scan proves the needed byte is there" of a scan that looks for another byte, or that a call can run on without. No wrong answer in any form; every open form is linear.
FIXED: the landmark walk (`(?<=x)q[^;]*;`, byte, on `x` followed by `q` repeated, no `;`: 69 instructions a byte, now 7.1) and the character walk (`(*UCP)\bx`, utf8, on `a` repeated: 16, now 0.13). One reader, `req_proving_scan` (src/gen/emit_dfa.c), says what the body's search proves; the kit's row P2 decides from that. The walk's test is one `memchr`, asked at most once a call: when the landmarks that failed have cost more walked bytes than a 32nd of the text, or else ahead of the forward scan the walk continues as (reviews r344 F1, r348 F1 and F3). KNOWN PRICE, linear: that second place costs up to 2 times where the forward scan is a `memchr` that finds little (`e[a-z]*@[a-z@]*;`, byte, on `e@e@` followed by `-` repeated and `;`); the character walk starts at the word its test found where that word stands at a bounded distance from a match's start (D232), and, on one letter repeated, the worst found so far is 3.53 times there (`(*UCP)\beee\W`), 4.31 where it does not (`(*UCP)\b\d*eee\W`): the test's own pass at up to 53 instructions a byte, the worst found so far (`(*UCP)\bfoo\b`, utf8, on `o` repeated and ` foo`: 2.31, was 3.31). On a text that is not one word or letter repeated the worst found so far is 1.58 (`(*UCP)\b\w+oo\b` on `off of fo ofoo ` repeated; review r357 F1; the owner accepted these worst cases, D232 addendum 2). Prices, gains and losses: docs/dev/lanes/needbyte3_report.md (the landmark walk), needbyte4_report.md (the character walk). Checks: tests/litscan/needed_level.py; sabotages S5304, S5307-S5309, S5360-S5365, S5378-S5380, S5393, S5394, S5396, S471; tests/utf8/start_moves.py.
OPEN on the landmark walk (review r344 F6, and lane needbyte2):
- the needed byte stands ahead of the first landmark and nowhere after it: `(?<=x)q[^;]*;`, byte, on `;x` followed by `q` repeated, 79 instructions a byte. The test finds the `;` that no match can use. General form: after a failed landmark at `j` the test may begin at `j` + 1 less the reach of what stands before the landmark.
- no single byte is necessary, so there is nothing to test (`untestable`): `(?i)sel(?:ab)*ect`, both encodings, 25 to 42 instructions a byte where the run is absent. The run's own search costs up to 41 a byte on a text dense in its scan byte, which no amount of walking pays for.
- the needed byte is there and the needed run is not: `a+xyz`, byte, 76 (69 without the test). One pass of one call, as before the test. WAITS FOR THE KIT (main, 2026-12-25, after lane walkrun; its two facts go to the kit with the loop mend of lane findwhy: a presence search that may stop and answer "not known", and the run search out of line). Found again by r368 F4: the `^` design would bring it to patterns whose attempt scan tests the run today, `(?:^|,)a.*zz` 783 times. Fix in ONE place, what the walk is said to prove (`req_proving_scan`): that claim weakens its own test to one byte and also lets `dominated` drop the test (`(?:^|x)[^#]*##(?=;)`, utf8, 655 times). Witnesses: `a+xyz` today, those two with the feature; a sabotage row. MEASURED, NOT BUILT (lane walkrun, 2026-12-25): the place is `req_walk_set`'s use in `req_pres_spans`, which leaves the run out on purpose (S5360). With the run stated 97 corpus compiles move and dense matches cost up to 1.11 times; the byte asked first, a run search that stops when it has spent what the walk paid, and that search out of line bring this to a median of 0.98 (worst 1.07), and the worst text to 1.80 (71 without the stop). The stop and the out-of-line form are the kit's. Waits for a ruling: docs/dev/lanes/walkrun_report.md.
OPEN on the other scans, ruled 2026-12-24 (R-2, R-3), numbers in docs/dev/lanes/needbyte_report.md:
- the start scans with several start states (26 corpus compiles): a call whose left context starts it in a state that does not scan. `\bab(?:cab)*d`, byte, called from position 1 on `a` repeated: 19 instructions a byte; `(?>(?<=x)y|z)w` from 1: 20. One pass of one call. A pre-check there cost dense matches 1.15 times (worst 1.26, 1.80 on another text) and gained nothing on prose.
- the attempt scan, on the patterns that keep it (since 2026-12-27 those with `^` on some branches are searched in one pass with the test in front, tuning.md §2.64): the first attempt runs ahead of the search for the newline. `(?m)^a[^\n]*\n`, byte, on `a` repeated: 8. One pass of one call. A pre-check cost 1.33 times on dense matches and 1.9 on a far newline.
- `cover` (27 of 754 byte patterns pass 2 a byte): `(?:cat|bat)(?<=[cb]at|a{1,3}t)s`, 52. A pre-check costs up to 2.4 times on dense matches.
- `rev-end` (7 of 141 byte patterns pass 2 a byte): `(?<=ab)c*\z`, 20; `[a-z]+@[a-z]+$` on `a` repeated, 14. A pre-check would read the whole text where the walk reads a tail.
  CANDIDATE CURE, tried on the emitted C only (review r385, 2026-12-26; not built, byte encoding only): walk 64 bytes back; if the walk is still alive, ask today's whole test once. Absent: no match. Found at `q`: the walk may stop at `q` less K, K = the needed byte's greatest distance from a match's start where that is bounded (else the floor stays the call's start). It must be the WHOLE test: with the run alone `(?:^|x|yy)("([^,]*+)\.\.)$` on `..` repeated costs 73 times, with its `"` 1.09. The probe must not split a counted run of the scan (`scan_run_length`). Figures against today's search, on patterns with `^` on some branches: a pattern's own tail repeated 1.05 to 1.22 (at 4 KiB up to 2.5: about 800 instructions a call), ordinary text 0.00 as without the probe, `(?s)(?:^|\n)BEGIN(.*)$` 1.05, `(^|\s)ERR(?:\w+\s)*=\z` 0.59; 251 patterns and 226,448 questions with a 1-byte probe, 0 wrong. UNMEASURED: the 64 (16 and 256 give 1.02 and 1.25 on the text for `"`), utf8, and patterns without `^`, which it also serves (`(\s)#(\w+)$`, 13 a byte today). It moves default bytes, so it is its own unit. It would LIFT the decline of `rev-end` for patterns on the one-pass `^` search (`rev_end_drops_test`, src/gen/emit_dfa.c; caret_scan_design.md, "U-A3 as built"). WHAT THAT DECLINE COSTS IN UTF-8 (review r386 F4, planned here): not a part of the gain but all of it, where the forward machines do not fit. `(?:^|\s)#(\p{L}+)$`, `(?:^|,)(\p{L}+)=(.*)$` and `(?:^|\W)@(\p{L}+)(?!\w)$` on ordinary text: 0.00 of today's instructions when read from the end, 1.00 now; today's compile ships after two compiles (the first ends `drop-handoff` or `drop-prefilter`). No loss against today.
**Fix shape for the rest (class level):** a test asked only after the search has paid for some text (as the walk's is). For `cover` that is inside the memfn kit's find; for `rev-end` a bound on how far it reads back; for the start scans a test on the calls that begin outside the scanning state.

## K248 — FIXED 2026-12-24 (lane bugset3; found by review r334 SL-1, 2026-12-24; repeated by main; no plan row: a bug, D203) — many code blocks on one line of a pattern: the emitted C grows with the square of their number

REPRO: the text ``a(?C`c: return RX_PASS;`)`` n times on one line, `--features all --allow-code=c`, both size limits raised to 400,000,000: n = 250 / 500 / 1,000 / 2,000 cost 325 / 938 / 3,128 / 11,393 M instructions and wrote 1.2 / 3.9 / 14.0 / 53.1 MB of C, at 1,000 91 % of it spaces. `--list-callouts` paid the same. At the default limits such a pattern is refused for its size, after the same work.
CAUSE: `code_segment` (src/gen/emit_code.c) puts each block under a `#line` and pads it with spaces to its column in the pattern, so that a compiler's message names the right column. The padding is the column, and the columns add up.
CLASS: text whose length is a position. A grep for the shape (a loop that writes `col` spaces) finds this one site in src/.
**Fixed (lane bugset3).** Code past column 1,000 is not padded (`PCREC_MAX_CODE_PAD_COLUMN`, src/core/limits.def, with its reason; `limits.md` §3.13, `match_api.md` §11.9¶4 and ¶4a): it keeps its line, and the compiler's column counts from the code. The segment's comment still gives the column in the pattern. In the same place two smaller squares: each segment's position was counted from the pattern's first byte, and each segment was searched for among all callouts; `pcrec_code_segments` now lists the segments once and places them in segment order, reading each source once, for the emitted C and for `--list-callouts` alike. n as above: 169 / 299 / 559 / 1,082 M instructions, 0.4 / 0.8 / 1.6 / 3.1 MB; `--list-callouts` 176 / 312 / 584 / 1,129 M. Up to column 1,000 no byte moves. The listing alone, for n blocks of a pattern alternating with calls of n definitions that hold one, above the compile's own cost: 214 / 797 / 3,084 M at n = 1,000 / 2,000 / 4,000 when it placed them in site order, 34 / 68 / 137 M now. Tests: tests/resource Section 1f (`codepos`, `codepad`, the size of the C, and the alternating blocks, compiled and listed), tests/code (columns 1,000 and 1,001, a tab on an earlier line, a definition's second `code-header`); sabotages S5355, S5374, S5375.

## K247 — FIXED 2026-12-24 (lane inputfix; found by review r331 K7, 2026-12-23; no plan row: a bug, D203) — one library named by two spellings is read twice, and refused as defining its names twice

REPRO (the critic's, the same on main's build): `lib "dd.rxt"` and `lib "./dd.rxt"`, or the second through a symlink: refused, "'dd' dup". A library that names itself as `"sub/../selfd.rxt"` is read again under a longer path each time, until the path is too long to exist; exit 0 after about 0.35 s.
CLASS: a file's identity asked of its spelling. `closure_seen` (src/parse/rxt_source.c) keys on the path as spelled; the embedded-code gate and `read_fragments` key on the real path.
**Fixed (lane inputfix).** The closure and the fragment reader share one identity (`file_key`, src/parse/rxt_source.c): the real path. A symbolic link from ANOTHER directory is read once more, for its own `lib` lines alone, which resolve beside the link; its names are entered once. A refusal spells a library as the first line that reached it. Siblings: 3 visited sets in that file, this one alone asked the spelling. docs/spec/rxt_format.md's `lib` row. Tests: tests/rxtsource, the K247 rows; sabotages S5311 to S5313.

## K246 — FIXED 2026-12-24 (lane inputfix; found by review r331 K8, 2026-12-23; repeated by main; no plan row: a bug, D203) — a library's own `lib` line that names no file is passed over without a word

REPRO: `hroot.rxt` has `lib "hole.rxt"`, `hole.rxt` has `lib "nowhere.rxt"`, which does not exist: exit 0. A name it should have defined is refused only where it is called. docs/spec/rxt_format.md's `lib` row says such a line is refused by name.
CLASS: a failure left to "the caller" that no caller sees. `closure_walk` (src/parse/rxt_source.c) skips a line that resolves to nothing, twice (`<store>` and `"path"`), with the comment "refused by the caller"; the caller checks only the entry file's own lines.
**Fixed (lane inputfix).** `closure_walk` refuses each line it cannot resolve, missing file and `<store>` alike, naming the file and line that holds it; the entry's own check is gone. Lines are now refused in the order they are read, so a bad library named before a missing one is the one reported. Tests: tests/rxtsource, the K246 rows; sabotage S5310.

## K245 — FIXED 2026-12-23 (lane charstart; found by review r330 F2; repeated by main; no plan row: a bug, D203) — WRONG ANSWER with `-fno-startpos-guard`: the character-stepped form can report a match that begins before the caller's start

REPRO: `-e utf8 --ucp -fno-startpos-guard`, `\b\w*\b`, `rx_search` from 1 over `c3 a9 61`: (0,3). Also `\bfoo|\w+`. The byte-stepped form answers (2,3). The default guard refuses that start (-7), so default builds are not affected.
CLASS: a reverse walk that steps a whole CHARACTER back tests its bound before the step and not after it, so it can pass `search_from` when that lies inside a character. Ask it of every walk that moves by characters. docs/spec/match_api.md section 9.2 paragraph 7 lets the caller name any position; no match may begin before it. Goes with K242 (lane charstart): both are a start position no test looked at.

**Fixed (lane charstart).** The stepped reverse walk reads the character that holds `search_from` as the forward walk read it, one stray byte at a time (`isl_back_floor`, src/gen/emit_dfa.c); written only under the flag, whose artifacts alone can start inside a character. The bug also LOST matches (`\b`, `--ucp`, from 1 over `c3 a9 7a`: nothing, where (2,2) is right). Siblings: none; every other reverse walk steps one byte and tests its bound at each. Check and survey: K242's. Sabotages S5295, S5296.

## K244 — FIXED 2026-12-24 (lanes sizereturn, sizereturn2; found by lane wclassdesign, 2026-12-23; repeated by main; no plan row: a bug, D203); its root, the class-form rows, is OPEN (below) — the `--tune` position changes which patterns compile

REPRO: `-e utf8 --features=all`, `(?:\p{L}{1,50} ){3}`: compiles at `--tune=min-size` (521 KB of C); refused at the other four ("pattern too large", about 1,088 KB against the 1,000,000 limit). The lane's run found 52 such cells in 6,120 compiles, 51 of them with a flag beside the dial. docs/spec/tuning.md section 5.5 paragraph 1 says no position may move the refusal set.
CLASS: K59's (fixed 2026-09-17 by one more rung of the retry ladder): a position's cell makes the artifact smaller, and no retry tries that cell before the compile is refused. A rung per cell is the wrong grain; ask it of every cell of the dial's table.
**Fix shape (class level):** a compile about to be refused for size is tried once more with the smallest position's cells, for every cell at once. docs/design/wide_class_design.md section 8 proposes such a return for its own form; the general one is to be weighed first. `make test-axes` did not see it: its corpus holds no such pattern (say so when the check is widened).

**Fixed (lanes sizereturn, sizereturn2; reviews r341 and its rulings).** A compile that a limit on emitted bytes alone kept from shipping is run again, whole, with only the position replaced: at `min-size`, then `balanced`, then `max-speed`, the one asked for left out, until one fits (`TUNE_RETURN` and `compile_fitted`, src/core/compile.c; docs/spec/tuning.md §5.5¶2). What ships is that position's artifact with `<PREFIX>_TUNE` as asked for and `<PREFIX>_ENGINE_SEL "size-cap-retry"`, and one stderr line names both; if none fits, the first refusal stands. No option, no abi step.
The first half asked `min-size` alone, taken for the smallest from its name. It is not: 72 classes like `[\p{L}\x{2190}]` fit at `balanced` and `speed` only (847,587 bytes against 1,003,923), 47 classes of every third character from U+0100 fit at `max-speed` only (988,799 against 995,486). `size` and `speed` need no run: tests/core/tune_return_check.py holds that cell by cell against the dial's tables, and tests/codegen/tune_refusals.py measures it in source bytes. A refusal by the VM-node limit, the replication product or the save slots is not asked again: no cell changes what they count.
Left: a pattern whose smallest artifact is within about 21 bytes of a limit (three stamps differ in length: r347 F1 has the witness), and `--size-cap=refuse`, which asks for the refusal; the spec states both.
Check: tests/codegen/run_tune_dial.sh §7 (`TUNE_EVERY=1`: the whole corpus). Answers: tests/size/tune_return.rxt. Sabotage S5320 to S5325, S5345 to S5349, S5381.

**OPEN: the root.** Rows `size-page3` and `mid-page3` of `ROWS` (src/gen/clskit.c) choose a wide class's form by the bytes of the compiled table; the limits count the bytes of C source. So `min-size` can pick the larger text (about 2.4 KB more for each `\p{L}`-like class than `balanced` picks), and a pattern that fits either way pays for further runs. Pricing the choice in source text moves emitted bytes; it belongs to the wide-class design (lane wclassdesign), whose revision sets those cells.

## K243 — FIXED 2026-12-23 (lane compmatch; found by review r329 F1, 2026-12-23; repeated by main; no plan row: a bug, D203) — WRONG ANSWER: `<prefix>_match` on some split artifacts reports a match that starts further on

REPRO: `(?:^|b)a$`, default options, subject `xxxxxba\n`: `rx_match` at positions 0 to 4 returns 2; only position 5 matches (libpcre2 anchored there: no match). Also `^a$|ba$`, `(?:^|b)a\z`. `rx_search` is right. The published 0.1.0, 0.1.1 and 0.2.0 betas answer right.
CLASS: an entry pinned to a position calls a search whose prologue MOVES the start (here to the end window, when every arm ends at the end of the text and has a bounded length) and does not test where the match began: `pcrec_emit_compound_match` (src/gen/emit_compound.c). docs/spec/match_api.md section 3.2 forbids it. Ask it of every entry that answers "here" through a part or a search.
No test saw it: 0 of the 36 corpus splits have the shape, and nothing asks match-here at every position.

**Fixed (lane compmatch).** The part whose answer is `_match` is one attempt at the position it is given, and the end-window clamp moved that position. On a one-attempt request `pcrec_emit_end_window_clamp` (src/gen/emit_dfa.c) now writes a verdict, `return 0`, where it wrote a move. No start test is emitted; `\K` takes the VM, which has no split. 292 of 2,252 generated artifacts move (35 bytes smaller each), 0 of 11,826 corpus artifacts, and `rx_search` answers the same. Witness: `tests/anchored/run_match_here.sh` (match-here at every position against libpcre2: generated splits whole, one corpus pattern in ten in `make test`), sabotage S5290 to S5293. No second entry with the fault was found: the entry-by-entry list is in lane compmatch's report.
**The general form (review r333 F2):** a bound that says "no match begins before here" MOVES a search's start and ANSWERS a pinned question; the answer is also the cheapest form (`(?:^|b)q{1,200}$`, `rx_search`: 114 instructions before the fix, 73 now, where declining the window cost up to 2,505).
**Unlock, not built (D77):** a verdict lands on no position, so the declines for utf8 (an offset inside a character) and `\G` (its truth reads the moved parameter) need not apply to it. Under utf8 the width counts characters, so the bound would have to be in bytes. Trigger: a measured one-attempt body under utf8 or `\G` that pays for reading its width.

## K242 — FIXED 2026-12-23 (lane charstart; found by lane caretarch; repeated by main; no plan row: a bug, D203) — WRONG ANSWER on ill-formed UTF-8: `(?m)^` can report a match that begins inside a character

REPRO: `-e utf8`, `(?m)^`, `rx_search` from 1 over the bytes `61 0a a9`: (2,2), a stray continuation byte. docs/spec/match_api.md section 9.5 says no reported span ever begins there. `(?<=\n)`, `(?m)^|x` and `(?m)$` answer right. Well-formed text is not affected.
CLASS: a scan that JUMPS to its next start (here from newline to newline, NEXT row `pred-memchr`) skips the character-start test the stepping scans make. Ask it of every row that moves the start by a search.
**Fix shape (class level):** the start test belongs to the act that moves the start, not to one stepping loop. The feature of docs/design/caret_scan_arch.md removes this jump later; the bug does not wait for it. Test: every NEXT row over ill-formed text from every position, against section 9.5.

**Fixed (lane charstart).** `emit_attempt` asks the character-start test after every act that moves `start`, the step and the jump alike; it stood ahead of the jump. No other row had it (the list of acts and the test each relies on: docs/dev/lanes/charstart_report.md). Check: `make test-startbnd` section 7 (tests/utf8/start_moves.py), one witness per row; a new row that `--list-axes` lists is red without one. This bug's row and K245's are not listed and stand in the check's hand list (r335 CS-1). Rows: tests/utf8/k73_startskip.rxt. Sabotage S5294.

## K241 — FIXED (found by main, 2026-12-23; no plan row: a bug, D203) — a commit check has never run: `scripts/check_docs_subdir.sh` is not executable, and the hook reads that as "missing"

D205 (new documents go into a family subdirectory). The script was committed with mode 644 on 2026-12-06; `scripts/hooks/pre-commit` asks `[ ! -x ... ]`, prints "is missing in this tree; D205 check skipped" and lets the commit through. Its own self-test runs it through `bash`, so it stayed green.
CLASS: a gate whose "cannot run" is a pass, and a self-test that does not go through the hook. Look at every other skip in the hooks for the same shape.
**Fix shape (class level):** the hook runs the script with `bash`, asks only whether the file exists, and a file that exists but cannot run REFUSES; one test commits through the real hook. Before it is switched on: move or list the documents that slipped past, and give the architecture notes' ruled home (`docs/design/<topic>_arch.md`) a family directory or an allowed form, else every note is refused.
**FIXED** on lane/smallchecks. The hook runs its three shell checks with `bash` and skips one only when the file does not exist (7 skip sites in pre-commit, 3 had this shape; pre-push-light's 2 skip a missing file without a word, but a present one that cannot run still fails it). `docs/design/<topic>_arch.md`, and `<topic>_design.md` beside it, are admitted forms. Test: scripts/tests/pre_commit_gates.test; rows S5330-S5332. Takes effect after `make hooks HOOKS=pre-commit`.
Added while the check was off and left where they are (additions only are judged): `docs/design/checkers_d27_extract.md`, `docs/design/search_reread.md`, `docs/dev/u3_fallback_compile_measurement.md`.

## K240 — FIXED 2026-12-24 (lane inputfix; found by review r324 F8, 2026-12-23; no plan row: a bug, D203) — a path in a compile message is rewritten when it holds the prefix placeholder

A directory named byte 0x01 then `q` reads `nomyfn` in the refusal. CLASS: caller text passes through the pass that puts the prefix into OUR text (`pcrec_ctx_fail`). Only the message is wrong here, and only for such names; the artifact's own case is K252.
**Fixed (lane inputfix).** `pcrec_ctx_fail` renders the placeholder in an internal error alone. Counted: 462 calls, 132 that insert a string; 79 are internal errors, whose arguments are the compiler's own text, and the only ones that name an emitted identifier; 53 are refusals, and none does, so there was nothing of ours to render in a format string. Tests: tests/cli, the K240 rows; sabotage S5315.

## K239 — FIXED 2026-12-24 (lane inputfix; found by review r324 F10, 2026-12-23; no plan row: a bug, D203) — `pcrec-analyze` takes a failed read for the end of the file

REPRO: a directory, or `/proc/self/mem`, as input: exit 0 and a whole bundle with `bytes 0`. A real file whose read fails half way gives a frequency table of the first half, with no word said.
CLASS: K234's, one step on: a failed READ is an answer (analyze/count.c reads to the end with no `ferror`). Siblings: `--check` says "not found" for a file it may not read (analyze/main.c); by reading only, the harness lever `harness_measures_load` in cli/main.c. `file_calls_check.py` scans neither analyze/ nor read calls.

**Fixed (lane inputfix).** Seven functions of src/, cli/ and analyze/ read a file; five asked already, the analyzer's and the harness lever's did not. `pcrec-analyze` refuses with the system's reason in all six forms and on stdin; `--check` gives the reason for a file it may not read. `file_calls_check.py` scans analyze/ and shared/ too, and holds each function that reads to a `ferror` after its last read. Tests: tests/findings/run_analyzer_tests.py, tests/compound/run_part_measures.sh; sabotage S5314.
The refusal that does not name the asking line is K256. Left as it is: an operand the command line's `path_stat` refuses has no `[value-shape]` tag, one the reader refuses has it.
**Fix shape (class level):** every read loop ends in one question, end or error, and an error refuses with path and reason; the check scans analyze/ and read calls too. After lane/notknown lands.

## K238 — OPEN, narrowed 2026-12-27 (lane caretua4: FIXED where the one-pass `^` search applies) (found by lane reread, 2026-12-23; repeated by main; no plan row: a bug, D203) — SPEED: `<prefix>_match` on an attempt-scan artifact reads the whole subject to say "not here"

NARROWED (2026-12-27, lane caretua4, [ENG-ABS-CARET] U-A4, on by default): the REPRO's question costs 57 instructions at every length (655,417 at 32 KiB under `-fno-one-pass-caret`), since the pattern has a match-here machine now. STILL OPEN: the patterns that keep the attempt scan, `(?m)^abc` at 1 of `x` repeated (3,197 at 32 KiB, 0.1 a byte), and the character-stepped machine. THE PRICE, accepted by the owner (D237, D243): that machine asks for no needed byte first, so `(?:^|x)[a-z]*;` on `x` repeated costs 13 instructions a byte, was 0.1.

REPRO: `(?:^|b)[a-c]+\d`, one `rx_match` at position 1 of a subject of `x`: about 328,000 instructions at 16 KiB, 1,311,000 at 64 KiB (20 a byte). The same pattern without the `^` arm: about 100, flat.
CLASS: match-here answered by a search (`RX_DFA_MATCH "search-filter"`, stated in match_api.md §3.2¶6, so no answer and no promise is wrong). A caller who asks at many positions reads the subject once per question. 83 corpus patterns, 1 of 79 realistic ones. The same form serves the character-stepped machine, whose anchored entry is part of [WIDE-CLASS-STEP] (r327 X4).
**Fix shape (class level):** an anchored entry on every search machine that has none, or `^` on the ordinary scan ([ENG-ABS-CARET]), after which these patterns build an unwrapped match-here like any other. docs/design/search_reread.md §3.1, §7.

## K237 — FIXED (found by lane k50fix, 2026-12-23, answering review r319 F5; no plan row: a bug, D203) — SPEED: under utf8 `$|a` and `$|\n` lose their memchr for no reason

REPRO: `-e utf8`, `$|a`: the search steps byte by byte; the byte compile of the same pattern uses memchr. With memchr put back by hand, 937,924 calls of each pattern give the same answers; about 3.4 ms against 0.4 ms on 16 MB (one rough run on a busy box).
CLASS: a utf8 rule applied where every searched byte is ASCII and every start it finds is a character boundary. The two patterns are exempt BY NAME in the encoding check (tests/, lane k50harvest); the exemptions go with the fix.
**Fix shape (class level):** the admission asks whether the set can start inside a character, not whether the encoding is utf8. Count the corpus patterns it would move before building.
**FIXED 2026-12-23** on lane/utfmemchr (review r328): the machine's start gate node is built only where an empty match can lie before a non-ASCII byte (fact `nullable_before_high`), and a start state no prefilter owns may carry a stay skip (it takes a skip slot only when no other state wants it, and not where every step has one target). The exemptions by name are gone.
MEASURED (instructions, find-all over 20,000 bytes of English, the 114 corpus movers: 23 byte, 91 utf8): 40 faster by over 2 percent, 68 within 2 percent, 6 slower, ACCEPTED (main, 2026-12-23: slower only where runs are under about 3 bytes or candidates dense, up to x1.35 on ordinary text): `(?m)\bx*$` byte x1.341, utf8 x1.124; `\w*(?<=\w\w)\b` byte x1.039, utf8 x1.033; `(?m)$` utf8 x1.074; `(?:$|[^abc]){2,}` utf8 x1.112 (x1.50 on `xa` repeated). Outside the corpus, on dense text: `(?<=[a-z])(?=[A-Z])` utf8 x1.19, `(?<=a)` byte x1.26, `$|a` utf8 on `a` repeated x1.29.

## K236 — FIXED, landed 2026-12-25 by lane landstack8 (lanes ceiling to ceiling4; reviews r350, r358, r363; no abi step: a figure's value moves, D207) (found by review r322 F2, 2026-12-23; older than the change it reviewed; no plan row: a bug, D203) — STAMP: `subject_ceiling` promises bytes, but iterations that match empty cost frames and no bytes

REPRO: `(?:(a)?){4000}x` stamped 768 and gave up on a one-byte subject; `((?=a|b)(?1)?(a)|b)` stamped 307 and gave up on `aa`. No wrong answer: a give-up below the stamped length.
CLASS: a capacity divided by a cost per BYTE, over work that no byte pays for. Seven sources, all in `src/gen/emit_vm.c`: empty iterations under a count (nested counts MULTIPLY), captures and `\K`, a cut's mark, a lookaround's body (its trail stays, and a loop in it reads the whole rest of the subject), a call's saved slots, a call that comes back with no byte consumed, and the bytes behind a cut or a call, which no loop reserves. 32 of 680 stamped corpus patterns gave up at or below their stamp.
**Fix:** `vm_cost` prices what each array holds as a constant part and a part per byte (`Hold`); `vm_plan_ceiling` lowers the per-byte figure to what fits and never raises it; a recursion that needs no byte stamps 1. The `K` ladder's floor reads the per-byte figure beside the stamp, else two factors that both stamp 1 would look equally deep.
Test: `tests/vm/run_subject_ceiling.sh` (generated patterns at every length up to the stamp, against libpcre2), rows S5366 to S5371 and S5400 to S5411.
LEFT: the bound is an upper one. 12 corpus patterns whose repeats cannot match empty lose 1 to 3 bytes though their old figure was not shown wrong (`(?:a{1,3}[^a])*`): an iteration's cost is charged to its first byte, not spread over its least width.
**Second round (r350):** the first fix still broke the promise for LAZY loops: the frame that would run another iteration outlives the loop and no byte pays for it (`(?:(?:(a)|bc)*?){2100}x` stamped 682, gave up on `aax`). The price is now read from a table of the ways out of a loop (`vm_hold_rep`). A body that can never consume has no price per byte (eight corpus stamps of 1 to 7 are back at 15 to 204). The price is taken after the size stops, but for the first walk where the `K` ladder needs it. Rows S5400 to S5411, one a term.
**Third round (r358):** four more sources of the CLASS: a counted loop's short trip (its length test is only on some copies) and a cut loop's iteration under way were priced as if a length test stood in front of them (one rule now, `untested` in `vm_hold_rep`, read from the rung that emits the test); a bounded repeat of one capture inside a lookaround was too low a figure, 1 where 1021 fits, because no search ran. Beside them: `Cost` is written through a pointer (its growth broke the 128 KB stack budget), the lever `--harness=no-length-prune` moves no artifact without a test, and a wide class has its own arm. Rows S5419 to S5430; nine of them hold the cycle price, a term each.
**r363:** `shut`, what an open activation has not written yet, is LIVE (37 to 20 without it). Like the fixed-byte credit (64 to 63) its loss only lowers a stamp, so a may-not-fall cell holds each; rows S5434 (`shut`) and S5435 (a finished activation's rounding). The rung table the price and the emitter would both ask is [VM-RUNG-TABLE].
NOTED (r358 F11): the walk that prices a recursion is a constant factor on refused patterns that have both a counted loop and deep recursion.

## K235 — FIXED 2026-12-24 (lane onecause; found by lane stampabi 2026-12-23; no plan row: a bug, D203) — an internal error inside a compound part is silent: the pattern compiles as the plain form

CLASS: the compound build reads EVERY failure of a part as "this part declines". K228 was the same for want of memory (fixed on lane/oom2); an internal error, the compiler's own broken invariant, is the second kind. Site: src/core/compound.c.
Effect: a compiler fault is hidden behind a slower artifact, and a guard placed in the emitters does not go red on a part. No wrong answer is known.
**Fix (ruled by main, 2026-12-23):** the list the other way round, as K234's: only a refusal the part raises as a DECLINE falls back to the plain form; every other failure is the compile's own. After lane/oom2 and lane/stampabi land. With it (r324 F9): the three booleans `failed_nomem`, `failed_internal`, `failed_unread` become one cause that `PcrecBroke` shares, so the compiler names a reader that forgot a value. Test: an internal error raised by a test lever in each kind of part refuses the compile.

**Fixed.** K228's fix had already closed the case in the title: a part's internal error refused the compile. Still hidden was every other failure of a part, since the walk took whatever was not memory or an internal error for a decline (K175's lost definitions read so). Now `PcrecCause` (src/core/internal.h) is the one value a failed compile carries, written by the raise itself: declined, refused, out of memory, internal, unread. Only DECLINED ends a compound's row, and it is raised only by `pcrec_ctx_decline`: the emitted-size limits, the DFA build's limits, the one-attempt bound, the derivation. A part that is refused where its whole pattern was not is reported as an internal error that names the part. Every reader switches over the cause with no `default:`; the syntax listing's probe, one of them, now calls a row that raises an internal error a defect and not "unbuilt" (no row does).
MEASURED: over the corpus (6,463 distinct patterns, 125 whose walk compiles a part) under six option sets at the default limits and four on a build with low limits, and those 125 under 36 axis options in both encodings, every part that failed had declined. The corpus does not show what review r343 F1 found: a DFA-bound part whose lookahead's machine crossed a limit went through the retry without that machine, which ended in a plain refusal, so `^#|(?!https?:)[\w:/.]{1,200}$` was refused; the retry is no longer offered to such a part. The DFA build's limits share one raise, `decline_raise` (src/ir/dfa.c). Witness: tests/compound/compound_drive.c `walk-faults`; tests/core/alloc_check.c W9 internal, the compound row. Sabotage S5340 to S5344, S5359.

## K234 — FIXED 2026-12-23 (lanes notknown and notknownfix, review r324; found by lane oom2fix 2026-12-23; no plan row: a bug, D203) — with no free file descriptor a compile silently uses another file than the one the caller has

CLASS: a file call that FAILED is read as "the file is not there". Lane oom2fix closed it for want of memory only; every other error but a few has the same fault. SITES: the 13 calls that ask `pcrec_ks_there` (src/core/ksrc.c), so one place; the 7 that need not are listed in tests/core/file_calls_check.py.
**Repro** (lane oom2 tree, a32d8ad15): `pcrec_compile` with `analysis` "log" and a directory holding a `log.rxt`, first normally, then with RLIMIT_NOFILE at 3. Both return 0; the stamp goes from `byte-rate=log:fc6077083f9f9cbd` (the file) to `byte-rate=log:13f250046ebde555` (the built-in table). A library search can take a file of the same name from a later directory in the same way.
Effect: another frequency table changes speed only; another library file can change what is matched.
**Fix (ruled by main, 2026-12-23):** a closed list the other way round. ENOENT, ENOTDIR and ENAMETOOLONG mean "not there". Every other error, EACCES on a search directory included, is "not known": the compile is refused and the message names the path and the cause (`strerror`), "out of memory" only for ENOMEM.
The list governs the calls whose failure decides WHICH file answers (r324 F1). A call that asks another question of a file already read may have a right answer of its own; the one there is, a key for the reach graph, is declared in tests/core/file_call_fallbacks.tsv.
LEFT, checks only (review r331 K3, K6): no test holds that a file's key is asked for once a path (a second ask that fails could let a wrong pin pass); three refusals could name a wrong path unseen (the measurement set's stat, `frag_key`, `rxt_realpath`): the injector should keep the failed call's path and W10 ask for its end.

## K233 — FIXED 2026-12-23 (lane stampabi) (found by critic round r314, F10, 2026-12-23; no plan row: a bug, D203) — A STAMP DENIES TABLES THAT ARE THERE: `RX_DFA_TABLE "none"` on the UTF-8 char-step scan

Repro: `pcrec -p rx --features all -e utf8 --pattern '(*UCP)x\B'`: `RX_DFA_SCAN "char-step"`, `RX_DFA_TABLE "none"`, and the text holds `rx_search_f_nxt[8]` and `rx_search_r_nxt[12]`, both read as `nxt[v * 4 + k]`. docs/spec/tuning.md section 2.13p3 allows `"none"` only where there is no numeric table (an `attempt` or `empty` scan). No answer is affected; a caller or a check that reads the stamp is misled. Class: a stamp derived from a list of loop shapes that a later shape did not join (K123, K171's neighbours in the check code are not the same rule). **Fix shape:** the stamp is read off the table that was written, so the char-step tables read `"indexed"`; the stamp check of lane/armbase gets a `-e utf8` cell. The number K232 is on lane/landstack7.

**Fixed (src/gen/emit_dfa.c).** The stamp folds over the machines whose tables the scan reads, the character walk's two included, and `dfa_table_stamp_check` refuses an artifact whose stamp differs from the tables the writers recorded. Siblings fixed: `_DFA_UNIFORM_FOLDS` counted folds the character walk never makes; a compound's part was stamped for an anchored machine it does not hold (`^x|a$(?=\n)`: "mixed" over one indexed table). Check: tests/codegen/table_stamp_check.py. Rows S5259, S5260.

## K232 — FIXED (found by the cloud ubsan run of lane anafix2, 2026-12-23; no plan row: a bug, D203) — A RECURSIVE GROUP WITH NOTHING TO SAVE SORTS A NULL POINTER (undefined behaviour in the compiler, no wrong answer)

`vm_build_region_saves` (src/gen/emit_vm.c) called `qsort(NULL, 0, ...)` when a linked group's save list is empty. Repro: a compiler built with `-fsanitize=undefined`, `--features all --engine=vm --pattern 'a(?R)?b'`: "null pointer passed as argument 1, which is declared to never be null". SINCE 9555ab6ff (2026-12-21, K151/K154), so neither published beta has it; no `ubsan` run had been made on main after that landing. Reach: 17 of the corpus's 6,436 patterns, and only in a sanitizer build; a plain build sorts zero elements and emits the right code. Class: a library call whose pointer may be null when its count is zero. The sibling call in the same file (a spliced group's list) had the test; of the 19 `qsort` calls no other fired. **FIXED 2026-12-23** on lane/anafix2: the same `if (w.n)` test. Checked: every corpus pattern under a `-fsanitize=undefined` compiler in three settings (default, `--engine=vm`, `-e utf8 --engine=vm`; 19,308 compiles), 51 findings before, 0 after. Detector: `test-codegen` under `make ubsan`.

## K231 — FIXED (found by critic round r317 F2, 2026-12-23; older than the change it reviewed) — `pcrec-analyze --merge` READS A DEAD STACK OBJECT: the merged file's encoding class depends on the order of the parts, or is empty

`cmd_merge` (analyze/main.c) keeps `acc[k].encoding_acc` as a pointer into `Bundle part`, which lives inside the loop over the parts (AddressSanitizer: stack-use-after-scope). Repro: a file of four 0xFF bytes and `abcd`, cut by `--shard 1/2` and `2/2`: merged in one order it reads `encoding ascii` and `serves byte-rate when byte,utf8` for data that is not UTF-8, in the other order `bytes`. A union of a `freq` part and a `cpfreq` part gives an empty `encoding`, which the compiler refuses. Reach: only people who count a file in parts; nothing in the build merges parts. A wrong class costs search speed, never an answer. Class: a pointer kept past the life of what it names. **Fix shape:** the class is kept by value and combined as the larger of ascii, utf8, bytes, whatever the order; a fixture with a mixed file in both orders and a per-scan union. Lane anafix2.

**FIXED 2026-12-23 (lane anafix2; S5247, S5250).** The class is held by value and the largest wins, in any order. Witness: the merge rows of tests/findings/analyzer_forms.py, each also run under ASan and UBSan.

## K230 — FIXED (found by main, 2026-12-23; no plan row: a bug, D203) — THE ANALYZER'S DEFAULT OUTPUT IS REFUSED BY THE COMPILER: `pcrec-analyze` without `--scan` writes a `bigram` block that no pcrec accepts

Repro: `pcrec-analyze --name x --retrieved 2026-12-23 TEXT > d/x.rxt`, then `pcrec -p rx -I d --analysis x --pattern ab`: "'bigram' is not a analysis-bundle directive". With `--scan freq` it works. docs/spec/findings.md section 2 and rxt_format.md section 1.10 say that the block is refused; nothing tells the person who runs the analyzer, and docs/guide/ does not describe the analyzer at all. It matters more since the owner's lean in D221 addendum 2: a search that the built-in table prices badly is repaired by an analysis. Class: a producer whose default output its only consumer refuses; no test joins the two at their defaults. **Fix shape (class level):** the default scan writes exactly what the compiler reads, and one test runs the analyzer's default output through the compiler; a guide section shows the three commands; the message says "a", not "a analysis" ("an analysis-bundle directive"). Sibling: the plan's note that the golden bundles carry `bigram` and are skipped by path.

**FIXED 2026-12-23 (lanes anafix, anafix2; S5241, S5248, S5249).** The default scan is `freq`. Every form that ends rc 0 and writes a bundle writes one that `pcrec --analysis` loads, or `--help` names the case (a `bigram` block, nothing counted, over the size limits). Parts carry the file's size and digest; names and values the compiler refuses are refused by the analyzer. Witness: tests/findings/analyzer_forms.py (section 16).

## K229 — FIXED 2026-12-26 (the kit, R-63, lane r63fix; finished by lane kitbugs, review r392; S5730 to S5734; found by lane armbase, 2026-12-23; no plan row: a bug, D203) — RED CHECK UNSEEN: the matrix arm `n2sample` fails on the clean tree, so S668 and S689 have no working detector

`tests/memfn/run_n2_sample.sh` in a clean checkout: census rc 5, would_decline 132: rows E-func and A-parked are asked and then declined by their own contract. Since the merge c4164f15b (R-29, the window family's arrival; not 813f43ec8, as first written). The script is an arm of the sabotage matrix only and has no make target, so nothing showed it. Whether the two rows or the census is wrong is the kit's to rule. Until then S668 and S689 (their only arm) read ANOMALY under the clean-tree scoring of K225's fix, and a mech run that holds them is red: a true red. Class: a check that only a sabotage row runs is never seen on the clean tree (K225's second half; the encoding sweep at ENC_MAX_BLOCKS=0 is an opt-in relative). **Fix shape (class level):** the kit rules the 132, and every script that is an arm runs clean somewhere standing. Related: [N2-FLOOR-DRIFT], the same census at full size.

**Fixed.** The kit ruled the rows wrong and the census right: a row's predicate must imply every field its contract keys, and the window family's rows E-func, E-stmt, A-parked, A-model and A-mass did not. They state those facts now, and so do E-find (its frame) and, for a stated `moved` hook, E-find and E-generic, the same defect found by review r392. The contract gate is asked before the predicate, so no choice and no emitted byte moved. STANDING: `make test-memfn-n2sample`, a `make test` section, and in `make test-memfn-finder` the traced purity run may hold no such row, with two sites of its own for E-find and E-generic. E-stmt has no witness: no sample and no purity site reaches it (r392 F8).

## K228 — FIXED 2026-12-23 (lane oom2; found by review r312, F6, 2026-12-23; no plan row: a bug, D203) — SILENT DEGRADE: a compile that runs out of memory inside a compound part returns success with the plain artifact

`^\w+|\w+$`: 1,107 of 1,195 single allocation failures return success with the plain form instead of the split form. Answers are the same. docs/spec/match_api.md section 8.1 says a compile under memory pressure never returns success with a degraded artifact. Cause: src/core/compound.c reads the part's "out of memory" as "this part does not compile" and goes on with the whole pattern. Witness W6 of tests/core/alloc_check.c accepts it. Class: out of memory read as an answer about the pattern (K99, K226, K227 are the same rule). **Fix shape (class level):** a part's refusal carries whether it was an allocation, and that one leaves the whole compile; then W6 requires it.

**Fixed.** A failed compile says why where the pattern is not the reason (`PcrecBroke`, since K235 `PcrecCause`; written where `compile_driver` takes its `FIT_L_BROKEN` landing, src/core/compile.c), and `walk_part` refuses the whole compile with it: out of memory, or an internal error, which is how the search-code kit's own failed allocation reads (K222). A limit's refusal is neither and still ends the row. W6 absorbs 0 of 1,226, alone and with every later one failing. Over the corpus no part is refused that way without a failed allocation, so no artifact moves. Sabotage S5212, S5213.

## K227 — FIXED 2026-12-23 (lane oldcrashfix; found by lane oldcrash, 2026-12-23; no plan row: a bug, D203) — WRONG DIAGNOSTIC: a compile that runs out of memory while it opens a source can return -1 with an empty message

`parse_src`'s first `calloc` (src/parse/rxt_source.c) fails before there is a source to report through, and its callers read NULL without filling `err`. The findings listings were given a message for it (`parse_answer`, src/dump/findings_dump.c); `pcrec_compile` with an analysis file was not. Class: a failure path that returns "failed" and says nothing. **Fix shape (class level):** the parse entry fills `err` itself, so no caller needs `parse_answer`; then every library entry that returns -1 or NULL is driven through failing allocations and its message required to be non-empty (tests/core/alloc_check.c).

**Fixed** (review r312 F1): `parse_src` fills `err` where its own allocation fails, so no caller words it and `parse_answer` is gone. Witness: tests/core/alloc_check.c W10, the rows `pcrec_compile with an analysis file` and `pcrec_find_list_file`, which hold every NULL to a non-empty message.

## K226 — FIXED 2026-12-23 (lane oom2; found by lane oldcrash, 2026-12-23; no plan row: a bug, D203) — ABORT IN A LIBRARY: an Arena that belongs to no compile ends the caller's process when it runs out of memory

Reached from `pcrec_compile` with a file in `analysis_dirs`: 1 of 2,768 failed allocations. The substitution-template compiler has the same arena. Class: K7's rule (never `abort()` on the caller's process) on the half K99 did not cover: the text buffer has a sticky failed state now, the arena has none, and an arena's caller cannot go on with a NULL. **Fix shape (class level):** an error channel for a detached arena (a landing of its own, or a small compile context for these two paths); needs a design.

**Fixed.** `pcrec_arena_run` (src/core/arena.c): the owner of an arena no compile owns allocates from it only inside a landing, and turns a failure into its own refusal. Every such arena has one: the `.rxt` parse, its fragments, the resolver and the reach graph, the template compile, the findings and measurement listings, and the command line's own two. Found in the same class and fixed with it: a parsed source stranded when the copy out of it ran out of memory (two places in src/parse/rxt_find.c); an analysis file whose read ran out of memory inside an unroll-ladder trial, read as "this factor does not fit"; a directory, file or real path not read for want of memory, read as absent or unresolved; a trust-graph search that ran out of memory, read as "unpinned". Witness: tests/core/alloc_check.c W10, which also fails on an allocation from an arena with no landing and on a function of lib/pcrec.h that no row drives. Sabotage S5211, S5214 to S5220.

**The rest of the class (lane oom2fix, review r318).** The calls that look a path up or read a directory's next entry (`stat`, `lstat`, `readdir`) were not asked: with one of them failing for want of memory, a library or analysis search went on and compiled another file of the same name, exit 0. `--include-block` read the same failure as "not included". Every file call in src/ and cli/ is now asked through one probe, `pcrec_ks_there` (src/core/ksrc.h), or is listed with its reason (tests/core/file_calls_check.py); the injector fails these calls too; and W10 counts a failure that was swallowed on the way to a right answer as a failure. An out-of-memory message names the file that was being read, a fragment or a library included. Sabotage S5253 to S5255, S5261 to S5263.

## K225 — FIXED 2026-12-23 (lane armbase, S5181; found by lane oldchecks, 2026-12-23; confirmed by main; no plan row: a bug, D203) — FALSE DETECTION: the sabotage matrix's `codegen` arm is red on every plant tree, so 96 rows read DETECTED whatever they plant

Repro: `git archive main | tar -x -C D`, then `python3 -I scripts/m6read_check_sab_anchors.py` in D: exit 1 on a clean tree; exit 0 in the checkout. A plant tree is such an archive, `test-codegen` runs this script, and the arm counts its FAIL. SINCE 6d804513b (2026-11-24): `tree_files` calls `git ls-files` itself. A `make test` from a release archive has the same red.

Rows: 96 name `codegen`; those that also name another arm may still be caught there. Every DETECTED verdict that rests on this arm alone since that date proves nothing until it is run again.

**CORRECTION (lane armbase, 2026-12-23; the code read by main): older and wider.** SINCE 961277e98 (2026-08-26), not 6d804513b: `test-codegen`'s [SABANCHOR] check asks whether every sabotage row's anchor text is in the tree, and a plant removes its own row's anchor, so the arm went red for EVERY plant, whatever the lister did. A clean-tree control passes and cannot see it; only an INERT plant (one comment word) can, and it must read UNDETECTED (S5181). Verdicts resting on this arm alone prove nothing since 2026-08-26, rows added since then included. At the fix's acceptance: is the inert plant run through every arm, or `codegen` alone?

**Class (two halves).** (1) A check that lists the tree with its own `git ls-files`: the house rule is one lister, tests/lib/list_files.sh and list_files.py, and the grep in its header names the sites. (2) An arm scored on an absolute failure count, with no control that the clean tree passes it: K171, fixed for the `harness` arm only; every other arm but `encoding` is still scored so.

**Fix shape (class level).** The script takes the shared lister. The matrix scores no arm as a detection unless the clean tree, unpacked the same way, passes that arm (`clean_baseline`, lane oldchecks, is the one home). Then all 96 rows run again and each row found blind gets a witness or a true verdict.

**FIXED 2026-12-23 (lane armbase, S5181).** SINCE 961277e98 (2026-08-26): [SABANCHOR] asks whether each row's anchor is in the tree, and a plant removes its own row's anchor, so the codegen arm was red for every plant. The missing `.git` (6d804513b, 2026-11-24) was a second cause. FIX, both halves of the class: the script and its siblings list through the shared lister; the matrix counts an arm's red only where the clean tree passes that arm; and the codegen suite's checks of the sabotage table itself do not run in a plant tree. The inert plant ran once on every arm: codegen was the only one red because of a plant; `simdguarded` and `n2sample` were red on the clean tree. S5181 keeps it standing for `codegen`.

## K224 — FIXED 2026-12-23 (lane revend, S5151, S5152, S5153; review r311; found by the spec-first author andd27, 2026-12-23; no plan row: a bug, D203) — CRASH in generated code, default options: a counted run that ends dead steps from the dead state

`[^a]aa?$` on `aaaa` reads outside its tables (SIGSEGV; expected no match); `\D\d{0,2}$` on `1111`, `[^a]a{0,2}\z` and `[^a]a{1,3}$` too. 37 of 2,206 random patterns ending in `$` or `\z` crash. The oldest build at hand (2026-10-21) crashes the same way.

Cause: `emit_scan_edge` (src/gen/emit_dfa.c) writes the dead state when a BOUNDED run is full and its fall-through is dead (`scan_next < 0`), and `emit_scan_loop` then jumps to its view label, BEHIND the loop's dead test, so the next step indexes the table with the dead sentinel. Class: the dead sentinel used as an index (K176 at the walk's entry, K185 at the seeded entry); this is the third writer of it. The loop is shared by the forward, reverse, anchored, retry and landmark walks. The FORWARD walk is hit too: the corpus pattern `(?:\W{0,2}\b\w)+` under `--engine=dfa` on three spaces and an `a` reads out of bounds (ASan and UBSan). The corpus holds six compiles with such an edge, none of them a `rev-end` scan and none with a subject that fills the run.

**Fixed (lane revend).** The edge block leaves the walk (`break`, the loop's own exit for a step that lands dead) where the fall-through is dead, after recording the run's accept; the dead value is never stored. No artifact without such an edge moves: over 6,434 corpus patterns, two older than this fix move (`(?:\W{0,2}\b\w)+` and `[^a]{1,3}?(?:(?<!\w)|)\w`, both tests/possessify/composition_d27.rxt), one line per edge. Not an abi event (D207).

SINCE: 72dc378c3 (2026-08-31, [OPT-5] step 1), which wrote the store and put the block behind the dead test: forward, reverse and match-at-a-position walks since then; the rev-end scan, the find-all retry and the landmark walk since each was added (a2d3f8619, 38a439e25, 6a86bb830). HIT, not only possible, on the compiler before the fix: every one of them; witnesses per walk in tests/assertions/dead_edge.rxt and tests/anchored/run_anchored_dead_entry.sh (the `_match` entry, which no .rxt cell calls). No utf8 artifact was found holding such an edge (0 of 8,205 generated).

**Fix shape (class level).** The dead sentinel stored where the next read indexes with it; rule: a write of a walk's state inside its loop is a live constant, or meets a dead test before the state is read. Writers, `grep -n statev src/gen/emit_dfa.c`: seven kinds, this one wrong. The entry write is K176's (tested or refused); the two table steps and the phase switch's twin test `is_dead` next; the view copies take a live state only; the offset reseed and the skip's moved reseed read a seed table and have no test, so both now refuse a dead seed cell with an internal error (`seed_write_live`; the second had no guard). The rule is checked on the text of every corpus artifact (tests/codegen/scan_set_check.py, 10,444 writes), so a new writer is held to it unnamed.

IN THE RELEASES, by running them (main, 2026-12-23): built from their tags, 0.1.0-beta steps from the dead state on 17 of tests/assertions/dead_edge.rxt's 90 patterns and 0.2.0-beta on 18, the compiler just before the fix on 35, main on 0 (ASan and UBSan). In a plain gcc build of either beta `a{0,3}[^a]?` on `aaaaa` crashes, as do `(?:\W{0,2}\b\w)+` on three spaces and an `a`, `(?:a{1,3}[^a])*` and `(?:.\n{1,2}){1,2}`; no wrong answer was seen. The patterns that led here, `[^a]aa?$` and its like, do NOT crash there: their walk came later.

WHY MISSED: tests/fuzz/fuzz.py draws the shape rarely and its subjects almost never fill the run (3,000 patterns on the broken compiler: 0 found); one template in its extended set now finds it within 600. The generated check is tests/fuzz/edge_sweep.py: 23,687 patterns compared with libpcre2 under both sanitizers, 330 hold such an edge, 223 were filled, 0 findings.

## K223 — FIXED: pcrec's list searches 2026-12-23 (lane slowlist, S5121, S5298 to S5303), the search-code kit's one site 2026-12-26 (R-61, lane r61art; S5720 to S5723) (r392; found by review r308 and lanes slowwalks and slowfix; no plan row: a bug, D203) — slow compiles of the class of K216 and K220

Each site read a whole list once per name, reference or line. M instructions of one whole invocation, the size doubling from left to right; x4 at a doubling is the square. None gave a wrong answer.

| site | family | sizes | before | after |
|---|---|---|---|---|
| `lc_chain`, src/dump/callouts_dump.c | `--list-callouts`, n files that all include each other (the input is n x n) | 40 / 80 / 160 | 87 / 329 / 1,797 | 80 / 193 / 529 |
| one file with n code blocks in one pattern, `--list-callouts` (not `lc_chain`; the emitted C's own padding, fixed as K248) | n code blocks | 250 / 500 / 1,000 / 2,000 | 293 / 830 / 2,660 / 9,353 | 292 / 828 / 2,656 / 9,345 |
| the lookbehind width table | n groups that each refer to one shared name of n groups, reached from a lookbehind; refused | 500 / 1,000 / 2,000 | 52 / 172 / 621 | 17 / 32 / 60 |
| `wm_bref`, src/opt/mrl.c | K216's repro with `(?<=(?&w)y)` around the references; refused | 2,000 / 4,000 / 8,000 | 401 / 1,503 / 5,819 | 49 / 96 / 190 |
| `bref_mark`, src/opt/atomic.c | two names of n groups, referenced in turn | 2,000 / 4,000 / 8,000 | 531 / 1,308 / 3,632 | 451 / 988 / 2,352 (below) |
| `st_ref`, src/parse/subst_template.c | n distinct `${name}` in a substitution template | 2,000 to 8,000 | 95 / 370 / 1,532 | 20 / 37 / 73 |
| `st_intern`, the same file | n distinct `${!name}` | 1,000 to 4,000 | 32 / 86 / 331 | 11 / 20 / 39 |
| `check_cells`, src/core/ks_measures.c | `--measures` file with n cells | 2,000 to 8,000 | 72 / 266 / 1,029 | 10 / 18 / 35 |
| `card_of`, the same file | n cards and a row for each | 2,000 to 8,000 | 318 / 1,279 / 5,265 | 30 / 58 / 116 |
| `is_cell_id`, the same file | n rows derived from n cells | 2,000 to 8,000 | 275 / 1,050 / 4,101 | 27 / 53 / 105 |
| `vm_cls`, `vm_wcls`, `vm_cls_note_read`, src/gen/emit_vm.c | n distinct classes (narrow; wide) | 2,000 to 8,000; 1,000 to 4,000 | 441 / 921 / 1,882; 337 / 728 / 1,567 | 417 / 814 / 1,513; 323 / 669 / 1,330 |
| the `${...}` name of a resolve step, the same file | n distinct variables | 1,000 to 4,000 | 224 / 473 / 1,063 | 209 / 413 / 822 |
| `code_undef_live`, src/gen/emit_code.c | n named groups and a code block | 1,000 to 4,000 | 371 / 790 / 2,063 | 315 / 615 / 1,269 |
| `pcrec_mf_art_begin`, memfn/src/compose.c (the kit's) | n measured rows | 1,000 to 8,000 | 46 / 98 / 294 / 1,053 | a sorted index; not re-measured in instructions (below) |

FIX: the two existing mechanisms, `PcrecNames` (a name, or any bytes) and `PcrecKeyMap` (an address or a number); the measurement reader, which links without an arena, sorts an index with its own allocator, as it already sorts its rows. In the width table a shared member list is one NODE of the followed column (n + m edges, not n x m) and what a reference reads from it is kept once the members are final. Where main's view was to refuse before that table is built: it was not done, because which refusal comes first in written order needs the table's widths.

LEFT: the two-names family is still x2.4 at 8,000 and is `vm_slot_name` (32% of it, K219 LEFT (2)). Bounded, so not changed: `tblpool`'s tables (a fixed number per artifact's machines) and the claims of one `analysis` block (one per query and encoding; a second is refused). The kit's site was a request to the kit (R-61): its keys are compared through one sorted index, whose string compares at 2,000 and 4,000 rows tests/resource Section 1f counts, with which refusal comes first.

Measured and not slow: n `analysis` bundles none of which the target names, 178 / 343 / 673 at 2,000 / 4,000 / 8,000; `qf_walk` (src/opt/derive.c), which would read all members per reference but runs only for a pattern on the DFA, and a reference puts a pattern on the VM.

WHAT HOLDS IT: tests/resource Section 1f (`brmark`, `lbreads`, `lbedges`, `vmcls`, `vmwcls`, `vmtabrd`, `varsel`, `macros`, `substnames`, `substnums`, `substvars`, the listing's search count, and a CPU ceiling on the measurement reader). `lc_chain`'s include-clique has no count of its own.

## K222 — FIXED 2026-12-26 (the kit, R-59, lane r59oom; pcrec's side and the last kit path by lane kitbugs, review r392; S5700 to S5709; found by lane stackfix with review r304's alloc_check witnesses, 2026-12-23; no plan row: a bug, D203) — WRONG DIAGNOSTIC: an allocation that fails inside the search-code kit is reported as an internal error

REPRO: `make alloc`, the NOTE lines of tests/core/alloc_check.c: 2,432 of the forced allocation failures in witness W1 and as many in W3 give "internal error: the memfn kit refused ..." where every other site gives "out of memory". The compile returns -1 and leaks nothing: only the text is wrong, but a caller who reads it sees a pcrec bug where the machine was out of memory.

MECHANISM: `wd_alloc` (memfn, window_ask.c) takes its blocks from `calloc`; when that fails the kit answers as if no form applied, and `window_reply_ask` (src/gen/emit_dfa.c) calls every such answer an internal error.

Since K226 and K228 were fixed (2026-12-23) the wrong text is all that is left: inside a compound part the same failure used to end the row and ship the plain artifact, and it refuses the compile now. The message is still the wrong one.

CLASS: a reply that cannot say "out of memory", so its reader guesses. The kit's other allocations go through the caller's arena, which reports them itself. **Fix shape (class level):** the kit's reply says that it ran out of memory (or the kit takes this heap from the caller's arena hook), and pcrec answers `pcrec_ctx_nomem`. The kit owns the file, so this is a request to the kit. With the fix, alloc_check's exit 8 and its NOTE go away, and so does the witness of sabotage row S5213 (a part's internal error read as a refusal): the kit's failure is the only internal error the check can raise in a part, so that row needs another one then.

**Fixed.** Every kit entry that takes memory outside the caller's arena answers `MF_NOMEM` (memfn.h) when it is refused, never the -1 that means "no form applies", and pcrec turns that into "out of memory" at its four readers (`window_reply_ask`, `ofs_site_define` and `req_run_at` in src/gen/emit_dfa.c, `kit_check` in src/gen/memfn_sites.c). HELD BY: tests/memfn/run_nomem.sh (each heap call of the kit refused in turn), and alloc_check, whose exception for the kit's text is gone, so its trials demand "out of memory" there too. S5213 is seen by alloc_check's W9, an internal error planted inside a compound's parts.

## K221 — FIXED 2026-12-23 (lane undefcrash, S5085; found by lane defchainfix's sanitizer run, no plan row: a bug, D203) — CRASH: a large pattern with a code callout

REPRO, before the fix: `(\w)\1` + `|aaaNNN(b)` for n numbers + ``(?C`c: return RX_PASS;`)``, `-p rx --allow-code=c --features all`: SIGSEGV of the released compiler at n = 95 and 229 to 251 with `-o -`, at n = 113 to 124 and 248 to 270 with `-o FILE` (its text is shorter); under AddressSanitizer a use after free at 31 to 35 of the lengths 1 to 259, by output form (review r307).

MECHANISM: `code_undef_live` (src/gen/emit_code.c) kept each macro's name as a pointer into the artifact's text and then appended the `#undef` lines to that text; an append that makes the buffer grow moves it. CLASS: a pointer into a growing `StrBuf` held across an append. The house form copies the piece into the arena first (`vm_fr_guarded_copy`). SIBLINGS: every read of a builder's text under src/ and cli/ was looked at (src/gen/part_layout.c, memfn_stamps.c, vm_stmt.c, emit_vm.c, entries.c, src/facts, src/parse): none holds one across an append to the same builder. FIX: the names are copied. CHECK: a sanitizer build moves a heap builder's text on every append while it is short and at every 1/128 of growth after (`sb_grow`), so the class is a report on any small pattern there; review r307 ran 2,347 patterns and 369 .rxt files that way, 0 reports.

## K220 — FIXED 2026-12-23 (lane slowwalks, S5111 to S5115; found by review r306, DCH-8, no plan row: a bug, D203) — SLOW COMPILE: name lists searched from the start for each name

Whole compile, M instructions, before and after:

| family | before | after |
|---|---|---|
| one target listing 8,000 / 16,000 / 32,000 configs | 240 / 787 / 2,843 | 82 / 152 / 292 |
| 2,000 / 4,000 named groups | 186 / 521 | 120 / 226 |
| the same, each referenced once | 525 / 1,694 | 218 / 433 |
| 2,000 / 4,000 named groups, each called once | 338 / 1,069 | 152 / 291 |
| a chain of 1,000 / 2,000 `lib` files, one unpinned with code | 99 / 306 | 42 / 75 |
| 250 / 500 / 1,000 pinned `lib` files with code, all called | 1,178 / 7,472 / 116,079 | 269 / 562 / 645 (refused at 500 and 1,000, before and after) |
| 1,000 files with a target each | 12,129 | 12,095 (the pair compare was small beside the files) |

FIX: `PcrecNames` answers whether a config is in the set, whether a group name is declared and which groups have it, and which target has a prefix. The reach graph links the lines of each file, and one walk judges every file (`reach_search`); a site of embedded code reads that verdict. The last family is what the entry had not seen: the trust search ran once per SITE.

The `unique-by` check, the vocabulary lookup, the headers of `code-header` and the variables of a pattern (`${name}`, with and without a default) were linear lists too, found by review r308; lane slowfix keyed them (2,000 / 4,000 lines: `under` 93 / 298, now 32 / 52; `code-header` 122 / 363, now 61 / 114; a tag per vocabulary line 171 / 656, now 36 / 68; variables 544 / 1,448, now 424 / 967). The rest: K223.

## K219 — FIXED 2026-12-23 for chains, with or without helpers (lanes slowwalks, vmreach and vmreachfix, S5126 to S5133 and S5171 to S5180; found by review r306, DCH-8, 2026-12-23, and review r310; no plan row: a bug, D203); OPEN for the graphs under LEFT — SLOW COMPILE: a long chain of groups that call each other, in one pattern

REPRO: a chain of named groups in one `(?(DEFINE)...)`, each calling the next, `--features all`: 217 / 657 / 2,251 / 8,302 M instructions at 1,000 / 2,000 / 4,000 / 8,000 groups. SIBLING, the same chain as .rxt definitions: 8.5 / 32.3 / 125.8 G at 8,000 / 16,000 / 32,000. (The `first_eval` and `fst_leaf` half, 83 G at 4,000, went with K206 and K210; the name index with K220.)

MECHANISM: `vm_reach` (src/gen/emit_vm.c) walked everything a called group reaches, from nothing, for every group, and its slots were summed over the whole walk again.

FIX: a walk goes on from the longest part of the last one that is exactly what a callee reaches (`Vm.reach_end`); the sums are kept as targets go in and out; a cycle is asked through all its targets. THE ORDER of the asking is the call graph's (`cg_order`, src/opt/callgraph.c): callees first, and among a target's callees the one with the longest call chain below it last, so that the next walk goes on from it. Before that order (review r310) a chain whose links each call a small helper written after it cost up to x2.1 of the old compiler. THREE CALLERS walk: the inlined calls' save blocks (only what an inlined group reaches), the save lists (every group), and the inlined call's list as its first site is emitted, in site order.

AFTER, whole compile, M instructions, unfixed / now: the chain 8,302 / 735 at 8,000; the definitions 957 / 1,902 / 3,797 now at 8,000 / 16,000 / 32,000; a helper for each link 1,362 / 453 and 4,586 / 892 at 4,000 / 8,000; helpers that call helpers 1,057 / 444, 2,064 / 654 and 3,378 / 867 at 4,000 / 6,000 / 8,000, wherever the helpers are written. Memory x0.99 to x1.03. Checks: tests/resource Section 1f (`regions`, ten shapes), tests/recursion (k219.rxt).

SIBLING, found by grep and fixed (S5133): the `--emit-ir` listing read every event of the program for each capture group. `(a|bc)` x 4,000 / 8,000, size limits lifted: 3,678 / 10,878 M, now 1,918 / 3,837 M.

LEFT, all measured, M instructions unfixed / now. (1) These still grow with the square, because no order puts the large callee's walk just before every caller of it:

| groups | 4,000 | 8,000 |
|---|---|---|
| callers of one large group (it calls a quarter of all groups), each with a helper that calls a helper: the only shape found DEARER than unfixed | 584 / 707 (x1.21) | 1,640 / 1,773 (x1.08) |
| callers of one chain, each with a helper that calls a helper | 723 / 638 | 2,157 / 1,794 |
| callers of two chains in turn | 1,221 / 855 | 4,127 / 2,643 |
| callers that each call both of two chains | 1,688 / 897 | 5,913 / 2,726 |
| each calls three of the next ones (the gap exponential, mean 10) | 2,466 / 1,731 | 8,692 / 5,695 |
| each calls three of any later ones | 793 / 773 | 1,762 / 1,676 |

Counting what each node of a general graph reaches has no known linear method; a cheaper one is to do 64 targets at a time as bits. Trigger: a real grammar where `vm_reach` is over 10% of a compile. (2) The name of a PENDING slot is searched for over the groups at each write (`vm_slot_name`): under 5% at 4,000 groups, size limits lifted.

## K216 — FIXED 2026-12-23 (lane slowwalks, S5116 to S5119, S5121; found by review r302, F9, no plan row: a bug, D203) — SLOW COMPILE: many references to a name that many groups share

REPRO: `(?J)(z)(?:q` + `(?<a>x)` x n + `(?:\k<a>c)` x n + `){0}b`, `--features all`. Before: 651 / 4,432 / 33,438 M instructions at n = 500 / 1,000 / 2,000 and 526 G at 4,000, 96% of it `pcrec_bref_resolve`, which sorted a descending list by insertion for every reference. After: 136 / 261 M at 1,000 / 2,000 and, with the size limits lifted, 530 / 981 M at 4,000 / 7,000. Memory at 2,000: 27.1 MB, now 11.2.

FIX: a name's groups are kept once, ascending as they are declared (`Ctx.group_names`), and every reference holds that ONE list. A reader that has read a list knows it by its address: the possessify FIRST fold, the group facts, the internal-reference marks, the composer's re-basing and the lookbehind width table. The last one was unseen: with `(?<=(?&w)y)` around the references 33,699 M at 2,000, now 398 (4,000: 1,497, still x3.8, `wm_bref` reading n members for each of n references in a pattern that is then refused).

A group that holds a reference to its own name reads the list half way and starts again for each such group. The FIRST fold now keeps what it has added up so far and how far it read (review r308 F1, lane slowfix, S5136, S5143): `(?<a>x\k<a>)` x n, 1,000 / 2,000 / 4,000 / 8,000: 196 / 578 / 1,941 / 7,070, now 100 / 191 / 391 / 865.

`bref_mark` (src/opt/atomic.c) skips a reference whose list is the one it read last. No check holds that skip: without it the marks are the same, so no answer can move, and this entry's repro costs 15% more. What it did not skip went with K223.

## K215 — FIXED 2026-12-23 (lane slowwalks, S5120; found by review r302, F8, no plan row: a bug, D203) — SLOW COMPILE: n atomic groups, one search of the discharge list each

REPRO: `(z)(?:q` + `(a++c)` x n + `){0}b`, `--features all`: `ds_has` (src/opt/atomic.c) searched the list from its start for every atomic group, 1.93 G instructions at 16,000. The set is now the possessify pass's keyed table, moved to src/core/keymap.c (`PcrecKeyMap`). Whole compile, size limits lifted: 365 / 693 / 1,351 M at 4,000 / 8,000 / 16,000 (x1.9 and x1.95); 404 M at 4,000 before.

## K218 — FIXED 2026-12-23 (lane defchainfix; found by review r306, DCH-7, 2026-12-23; no plan row: a bug, D203) — CRASH: a very long chain of `lib` or `include` files overflows the C stack

REPRO: with an 8 MB stack a chain of 14,000 `lib` files, or of 16,000 `include` files, is a SIGSEGV; 12,000 and 4,000 build. With a 1 MB stack, 2,000 `lib` files crash.

CLASS: K146's (K147, K148), recursion on a size the user controls with no declared limit: `closure_walk` and the include reader recurse once per file; `config ... from` has its limit (64) and a refusal.

FIX: no limit; each walk over the files is a loop, its stack two fields in the file's own record (`up`, `cur`), so there is nothing to size. Three walks recursed: the `lib` closure (`closure_walk`), the include reader and the reach graph's edges (with K217), and the trust search for an unpinned line (`reach_search`; behind the reader, so never reached at a depth that crashes). 20,000 files now build in 0.7 s and 263 MB under an 8 MB and a 1 MB stack, `lib` and `include` alike. Next on the path: 32,000 definitions each naming the next compose and are refused as too large to emit, at both stacks; `config ... from` keeps its limit of 64. The trust search still reads every edge at every file (1.9 s at 20,000; K220). Checks: tests/resource Section 1f (`[K218]`, 4,000 files at 1 MB), S5084.

## K217 — FIXED 2026-12-23 (lane defchainfix; found by review r306, DCH-2, 2026-12-23; no plan row: a bug, D203) — SLOW COMPILE and MEMORY: an included file is read once per way of reaching it

REPRO: levels of two fragments, each including both of the next level's: 10 / 12 / 14 / 16 levels (20 to 32 files) take 29 / 105 / 405 / 1,607 MB and 68 / 237 / 915 / 3,635 M instructions.

CLASS: K213's (a walk per chain, not per file). `lib` has a visited set; `include` has only the test for cycles.

FIX: a file's own lines are parsed first, then the files its `include` lines name, each once per real path (`read_fragments`, src/parse/rxt_source.c); the set is shared with the `lib` files of the closure, which read a common fragment again each. A file on the current chain is in that set, so it needs no test of its own; the entry file keeps one. The reach graph (`reach_includes`) had the same shape and has a mark. 10 / 12 / 14 / 16 levels: 28 / 100 / 387 / 1,537 MB and 57 / 193 / 738 / 2,925 M instructions before, 4.6 MB and 13 M at each after (200 levels: 9 MB, 24 M). WHAT MOVED: a wrong `sha256` on an `include` line that closes a cycle was passed over and is now refused, as on a `lib` line (`rxt_format.md` §1.1.1¶2). A fragment reached through a symlink in another directory is read once per directory, because its own `include` lines resolve there. Checks: tests/resource Section 1f (files read and edges counted), S5082, S5083; the pin, tests/code.

## K214 — FIXED 2026-12-22 (lane unrollfit, S5041: the exact-count exit cuts; 602 of 4,112 generated patterns were wrong before, 0 after, against libpcre2; found by the same lane, no plan row: a bug, D203) — WRONG ANSWER: an atomic or possessive exact count gives characters back

REPRO, with module `atomic-groups` enabled (`--features all`; without it the pattern is refused), default options otherwise: `(?>(a|ab){9})c` on `abababababababababc` matches (0,19); libpcre2 has no match. The same for `(a|ab){9}+c`, and for `(?>(?:a|ab){9})c` with `--engine=vm`. `{9,}` and `{9,12}` are right. With `--unroll=1` the counts start at 2: `(?>(a|ab){2}){2}` on `ababaa`.

MECHANISM: `vm_counter_rep` (src/gen/emit_vm.c) records the cut mark at the loop's entry and leaves through its `nopt == 0` exit without cutting, so the frames of the mandatory phase stay live and a later failure re-enters the group. CLASS: K29's (an exit of the counter rung that owns a mark and does not cut), fixed there for `X{m,}` only. FIX: one cut at that exit, by lane unrollfit as its own commit; it lands ahead of K207.

## K213 — FIXED 2026-12-22 (lane defchain; found by review r299, F12, 2026-12-22; no plan row: a bug, D203) — SLOW COMPILE, MEMORY: a chain of n definitions in a .rxt file

REPRO: a `.rxt` source with n definitions, each naming the one before. `--features all`, default limits (the chain is refused as too large to emit, after composing). Before, main 9975e90a7: n = 400 / 800 took 0.56 s 179 MB / 3.5 s 1,366 MB; 1,600 and 3,200 were killed at 4 GB (the critic read 28 s and 10.8 GB at 1,600). After: 0.01 / 0.02 / 0.06 / 0.18 s and 6 / 7 / 11 / 18 MB at 400 / 800 / 1,600 / 3,200.

CLASS: K206's and K210's (work repeated for what was already known). Every lookup derived every definition's identifier into the compile's arena, and the fixpoint rescanned every bound list after each binding. Siblings fixed with it, each the same shape: the site pass walked a list by index; delivered rows searched exports and names by scan; duplicate block, `config`, target and `include` names, target-to-block, the `lib` closure's duplicate, visited and digest lookups (2,000 lib files: 13 s to 0.08 s), `include` fragments by real path (2,000: 14 s to 0.09 s), and `config ... from`, which doubled per level when each level named its predecessor twice (28 levels did not finish in 15 s).

FIX: one string index (`PcrecNames`, src/parse/rxt_source.c); identifiers derived once, with the closure; one pass over the worklist. No artifact byte, status or message moves. Checks: tests/resource/run_resource_tests.sh Section 1f (`compose`, `cfgfrom`, the name rules); S5056, S5057, S5058; since review r306 also the nesting limit, the binding order and the two later walks (S5077, S5079 to S5081) and the `lib` pin map (tests/code, S5078).

WHAT WAS LEFT was not in the resolution but in the VM planner (`vm_reach`, src/gen/emit_vm.c): 126.4 G instructions at 32,000 definitions, 3.8 G since K219.

## K212 — FIXED 2026-12-22 on lanes classfold and posmass (found by review r297, F10; no plan row: a bug, D203) — SLOW COMPILE: several hundred different large classes

REPRO: 500 alternatives of the form `[\p{L}<c>]`, `--features all -e utf8 --engine=vm`, size limits lifted: 18.3 s; 1,000 take 48 s. With one tail those alternatives fold to one class (0.3 s today); a tail of its own for each alternative, or a concatenation, keeps the classes apart.

MECHANISM, profiled (40 classes, instructions): 53% in `pcrec_clskit_partition` (src/gen/clskit.c), 44% in the ranking of the necessary run (src/facts/req.c, src/core/findings.c). Both are linear in the number of classes, with a large constant for each. The kit tries every section of at most 64 consecutive intervals; to price one as a page table it read all its intervals and compared every pair of page masks.

CLASS: K198's (work no limit sees), and work repeated for what the step before already knew.

**Fixed.** The kit prices a section from the one before it: one interval added, the page masks in a small hash table (`PageWalk`). Partition: 10.39 G to 0.90 G instructions. The ranking half is lane posmass's ([FACTS-POSMASS]). 500 / 1,000 alternatives with both and main's linear class builder: 3.6 / 7.4 s, x2.0 per doubling (17.3 s at 500 before). No emitted byte moves.

WHAT BOUNDS IT NOW: 64 sections an interval in each distinct class, each one step of the page walk, a fixed number of leaf offers, and a cube test only for a section that spans at most 256. Nothing compares a class with every other here. What is left is about 67 M instructions a class for 11 KB of emitted text a class.

Checks: tests/resource section 1j (`clskit`, a count of steps against the interval count, no clock); sabotage S5026, S5027.

SIBLINGS, a reader that goes through every class for every class. Fixed: `vm_cls_tables` (src/gen/emit_vm.c) searched the whole body text once per class; one search now counts them all (8,000 / 16,000 one-byte classes: 1.4 / 5.3 s to 0.5 / 1.8 s). Not fixed: `pcrec_vm_stmt_respell` reads every recorded class read for every class, the quadratic term left in those figures; `vm_cls` and `vm_wcls` find an equal class by a linear search (16,000 wide classes: 2.9 s in all, the search a tenth of it at 4,000).

## K211 — FIXED 2026-12-22 (lane classfold; found by main while landing K160's fix; no plan row: a bug, D203) — MEMORY: folding n single-character alternatives keeps n copies of the growing class

REPRO: n alternatives of distinct 4-byte characters two code points apart, `-e utf8`: 108 / 384 / 1,443 MB peak at n = 4,000 / 8,000 / 16,000, x3.8 per doubling.

MECHANISM: rule M's fold (src/opt/altnf.c) made a new class node each time and copied the whole interval list into the compile's arena; only the last was kept.

CLASS: K197's (every step builds what only the end needs).

**Fixed.** A folded position keeps one growing set (`AnfGrow`) and its node gets the list once, when the merge ends. The class is hashed, and gets its K203 record back, once at the end of each pass; a record whose list grows on is retired first, and a list that another position's record took over is copied. n = 4,000 / 8,000 / 16,000 with main's class builder: 13 / 19 / 30 MB. No emitted byte moves, but for a list that ends within a fraction of a percent of the work limit: comparing a branch with a class that was widened in the same pass reads its list and is charged (`anf_same_at`; before, two records were compared for nothing), so such a list can reach `PCREC_MAX_ALTNF_WORK` a little earlier and keep less of the merge (review r303 FOLD-1: 1,002,861 units where 1,002,278 were spent, two different artifacts). The union work is still not charged to `PCREC_MAX_ALTNF_WORK`: a fold is a search and a move of the list's tail, not a copy.

Checks: tests/resource section 1g (`letters`: hash work and copied intervals counted, and 16,000 under 128 MB); tests/altcls/altnf_rules.rxt, the K211 blocks and the five-branch head; sabotage S5022-S5025, S5068, S5069.

SIBLING, fixed: the head of an alternation (`anf_alt_head`) was united branch by branch and kept every partial union; it is now united in halves, n log n (4,000 branches: 547 to 373 MB, most of the rest emitted text; section 1g `heads`, S5028).

## K210 — FIXED 2026-12-22 (lane possquad) (found by review r294, F15, 2026-12-22; no plan row: a bug, D203) — SLOW COMPILE: a chain of n subroutine calls costs n squared in the first-set fold

REPRO: `(?(DEFINE)(b(?2))(b(?3))...(zz|y))(?1)` with n groups: 0.28 / 1.14 / 4.62 s at n = 1,000 / 2,000 / 4,000 on main 522dc893d, 95 s at 16,000. Memory stays linear; no limit stops it earlier.

MECHANISM: the first-set fold of src/opt/possessify.c (`first_eval`, `fst_leaf`), by profile. CLASS: K198's (work no limit sees). SIBLING: K206, the same pass.

**Fixed (src/opt/possessify.c, lane possquad).** The mechanism above names where the time was spent, not why. The fold itself is linear. `pss_run` walked the whole pattern again until no call site's context grew, and a context moves one link of the chain per walk: n walks of n nodes. One walk now records what each site sees by itself and which contexts that depends on (`CcDep`, `cc_edge`); `cc_solve` settles them over the strongly connected components (`pcrec_scc`). Each rule is a union, so this is the same least solution, for mutual and self recursion too: a component's contexts all read each other and get one value.

Instructions, n = 500 / 1,000 / 2,000 / 4,000: 162 / 314 / 628 / 1,281 M, x1.94 to x2.04 per doubling (base 62eb9066f: 1,181 / 4,388 / 16,926 M at the first three). The pass is 4% of that.

Checks: tests/resource section 1i (steps, no clock), tests/recursion/k210.rxt, tests/possessify section 12; sabotage S4973-S4977, S4980, and S587 re-aimed.

## K209 — FIXED 2026-12-23 (lane stampabi) (found by review r294, F14, 2026-12-22; no plan row: a bug, D203) — STAMP: `subject_ceiling` 0 means both "no limit" and "less than one byte"

REPRO: three nested `{1,1000}`: the artifact stamps 0; 1,000 `a` match and 5,000 give up. The size term reads the 0 as unlimited.

FIX SHAPE: a floor of 1, or a separate value for "no limit". It moves stamps, so it needs an abi event.

**Fixed (src/gen/emit_vm.c `vm_ceiling`, `vm_plan_capacities`).** A floor of 1: every reader takes 0 as "no limit" and a positive value as bytes. A third meaning went with it: a fixed need over the capacity (`--backtrack-frames=2`) stamped 0 too. Contract: match_api.md §6 field 11. Cells: `[K209]` in run_vm_tests.sh. Rows S5257, S5258.

**What moved besides the stamp (review r322 F1).** The size term's ladder reads the ceiling: a rung that rounded to 0 (ignored) now declares 1, below the default factor's, and is dropped. No corpus pattern moves. `(?:(?:a{1,3}+b?c?[d-f]?[g-j]{0,2}[k-m]{0,3}n?o?p?[qrs]?){4000}x?){1,500}z` is now refused ("try --unroll=4", which compiles; libpcre2 refuses the pattern too); `(?:(?:a{1,3}+b?){4000}x?){1,500}z` ships the default factor's larger artifact. Cells: `[K209]` in run_size_term.sh.

## K208 — FIXED 2026-12-22 (lane ledgerfix: a declined island analysis gives its memory back, S4966; the 45-character witness 3,082 to 24 MB; found by review r294, F6, 2026-12-22; no plan row: a bug, D203) — MEMORY: the island analysis keeps about 4 MB per emitted copy until the attempt ends

REPRO: `(?:(?:(?:(?:[a-t][a-t][a-t]|z)){41}){41}){41}` (45 characters), default limits: 3,009 MB on lane/attemptledger, over 4 GB on main. Without a repeat: a 60-character alternation of class sequences written 320 times, 1,323 MB in both.

MECHANISM: `vm_isl_build` (src/gen/emit_vm.c) leaves up to 8,192 words and a trie in the attempt's arena at every call, declined islands included. CLASS: K196's (scratch of a per-node analysis lives as long as the attempt). FIX: ruled onto lane/attemptledger's fix lane, a scope per call or one cached verdict per node.

## K207 — FIXED 2026-12-22 (lane unrollfit) (found by review r294, F5, 2026-12-22; no plan row: a bug, D203) — REFUSED, although a smaller unroll factor fits: counts 2 to 7, and the replication-product limit, never reach the size ladder

REPRO: `ab|c` in five nested `{7}` is refused by default ("at least 1500032 bytes"); the larger `{8}` compiles, and `--unroll=1` compiles both. Seven nested `{7}`: "would replicate a body 823543 times", and `--unroll=1` compiles it.

MECHANISM: `size_term_applies` (src/core/compile.c) asks whether a counter loop is live at the default K = 8, which needs a count of 8 or more. `PCREC_MAX_VM_REPLICATION_PRODUCT`, an alias of the VM node limit, ends in a plain refusal with no size label.

FIX SHAPE, to be checked: ask "would some ladder K make a counter live", only after a refusal, and give the product refusal the size label. The capacities are not published at that point. After lane/attemptledger lands (same code).

**Fixed (src/core/compile.c).** After every other rung has failed, a VM size refusal that a smaller unroll factor can change is answered by the unroll ladder, whatever the counts; the replication product and the save-slot count are size refusals too. limits.md §8.4¶1d. Cells: `run_size_term.sh` 3d, `tests/size/small_counts.rxt`, `run_compile_stack.sh` (n6). Rows S5013 to S5018. Left: a factor that declares less capacity than the default is still not chosen (§8a¶5), and the refusal names it.

## K206 — FIXED 2026-12-22 (lane possquad) (found by review r295, L4, 2026-12-22; no plan row: a bug, D203) — SLOW COMPILE: the possessify pass wires the same follow pairs once per enclosing loop

REPRO: `'(z)' + '(?:a*'*n + 'b' + 'c?)*'*n + '\1'` with `--features all`, main 45f3ce76c: n = 30 / 60 / 120 (276 / 546 / 1,086 characters) costs 0.20 / 2.52 / 38.3 G instructions, x12 and x15 per doubling; the review measured 342 G, 20 s, at n = 240. No DFA is built and no limit sees the walk.

MECHANISM: `gk_link` (src/opt/possessify.c) visits every (last, first) pair of a loop's body, and each enclosing nullable loop visits the pairs of the loops inside it again: depth times positions squared.

CLASS: K198's, K200's and K204's (work a limit does not see). FIX SHAPE, to be checked: wire a pair once (what a second visit adds is only the conflict mark, which is monotone; read `fconflict`'s readers before relying on that), or keep each node's first set as one union and test against the union; charge what is left. SIBLINGS: `gk_link` has two callers, sequence and repeat; the sequence arm repeats the work through nullable parts.

**Fixed (src/opt/possessify.c, lane possquad).** Three repeats, not one:
- `gk_link` tested the successors pair by pair. It reads them once, as one union, with one flag for "two of them overlap". The only reader asks whether there is any conflict, so `fconflict[]` became one bool.
- The automaton was built again for the body of every enclosing loop. A nest is now settled from the inside out: a body no build can settle (two ends, over 256 positions, a kind it cannot model) makes every body around it one too, because positions and pairs are only ever added (`P->hard`).
- The continuation summary folded each inner loop again at every level. An item with no zero-width gate in it is its FIRST, which the walk already has.

Same class, found on the way: `a+` before n DIFFERENT gates that can all be skipped (`(?:(?<=[xy])|)`...) cost n cubed, because every link copied the next one's gate list. The links share it now, and `PCREC_MAX_POSS_GATES` (4,096) bounds it. Past the bound the quantifier keeps its backtracking, an atomic group its cut. The DEFAULT size limits do not keep a pattern under it (corrected by r299 F4): gates in a `{0}` or DEFINE body are listed and never emitted, and 4,097 of them fit in 65,000 characters. There 380 loops kept their frames and the artifact was refused for size, and an atomic group sent the pattern to the VM. No answer moves. n = 200 / 400 / 800, the pass alone: 178 / 1,557 / 12,698 M before.

Instructions, n = 30 / 60 / 120 / 240: 38 / 70 / 138 / 296 M, x1.84, x1.97, x2.14 per doubling (base 62eb9066f: 202 / 2,516 / 38,329 M at the first three). What is left in the pass is nodes times nesting depth, and PCREC_MAX_GROUP_DEPTH (250) bounds the depth.

**Review r299, fixed by lane possquadfix.** The first fix made one shape 7 times slower and left the same defect (work done again for every loop around it) at three more sites of the file:
- `gk_link` read the successors before asking whether there is a predecessor, so `\b` paid for the 240 positions behind it at every level. It returns first now.
- A group's gate summary and a node's FIRST were folded once per loop around them; the fold of a caseless reference was the dear part of the second. Both are kept on the node now (`NodeRec`).
- Joining two gate lists compared every pair, at every level between them. Equal gates are one cell now (`pg_intern`) and a join reads each list once.

Whole-compile instructions, G, in a DEFINE under 240 levels:

| body | n | 62eb9066f | 7de1957d7 | now |
|---|---|---|---|---|
| n `\b` and 120 two-byte branches | 4,000 / 8,000 / 16,000 | 4.15 / 7.96 / 15.6 | 31.0 / 61.9 / 123.6 | 1.23 / 2.34 / 4.56 |
| n different lookbehinds | 1,000 / 2,000 / 4,000 | 7.63 / 19.3 / 64.7 | 5.46 / 20.3 / 78.7 | 0.12 / 0.15 / 0.21 |
| n lookbehinds inside, n others after the nest | 500 / 1,000 / 2,000 | 119 / over 4.5 GB / - | 5.18 / 19.8 / 77.8 | 0.08 / 0.12 / 0.19 |
| n caseless `\1`, utf8 with ucp | 1,000 / 2,000 / 4,000 | 54.0 / 107.9 / 215.8 | 27.0 / 54.1 / 108.1 | 0.14 / 0.27 / 0.52 |

Checks: section 1i (seven growth cells, the limit's two sides), k206.rxt, tests/possessify sections 11 and 12; sabotage S5033-S5036, S5039, S5040.

Checks: tests/resource section 1i, tests/possessify/k206.rxt, tests/possessify section 12; sabotage S4971, S4972, S4978, S4979.

## K204 — OPEN for what is left; the open-loop search is FIXED (lane/loopctx + loopctx2, review r295) (found by review r289, F6, 2026-12-22; no plan row: a bug, D203) — SLOW COMPILE: a DFA build scans every open loop at each loop state

REPRO: a 2,801-character pattern of nested nullable loops: 44 to 52 s of compile inside both element budgets on lane/subsetwide, more on main 3a55181cf (the generator is in docs/dev/reviews/2026-12-22-r289-subsetwide-code/complexity.md, COMPLEXITY-1).

MECHANISM (as filed): `lctx_find` (src/ir/dfa.c) walked the whole chain of open loops for each loop state of a closure, and no budget counted that walk.

CLASS: K198's and K200's (work a limit does not see). FIX SHAPE: the invariant written beside the call says a hit is always the top of the chain, so asking only the top is enough; tried in the review: 134.8 to 43.4 G instructions, the same bytes over the corpus in two encodings. After lane/subsetwide lands (same file).

**FIXED: the search (lanes loopctx and loopctx2).** `clo_walk` reads the top of the open loops once when it arrives at a loop: equal is the redirect, and otherwise the arrival's `DFA_INVARIANT` asserts that the top is the smaller state index. The search (`lctx_find`) is gone. Why no other open loop can be arrived at, and which passes number the states so that the order holds, is `lctx_top`'s comment. Instructions of one `--engine=dfa` compile, the same bytes before and after:

| 50 loops inside D nested ones, or as named | before | after |
|---|---:|---:|
| D = 50 | 0.70 G | 0.43 G |
| D = 100 | 2.77 G | 1.53 G |
| D = 200 | 14.73 G | 8.30 G |
| 200 loops inside 200 | 110.7 G | 43.4 G |

Check: tests/resource Section 1g (`links` in `PCREC_DFA_BUILD_TRACE`: 595,317 cells read for 519,301 states walked at D = 25; 4,317,566 with the search put back); sabotages S262, S4930, S4931.

**LEFT, the reason this entry is OPEN: the walk itself is still superlinear.** D loops inside D nested ones (review r295, L3, measured on the first fix; the second moves these by less than 1%):

| D | characters | instructions | (state, open loops) steps of the search machine |
|---:|---:|---:|---:|
| 25 | 301 | 0.088 G | 0.18 M |
| 50 | 601 | 0.438 G (x5.0) | 1.94 M (x10.8) |
| 100 | 1,201 | 3.93 G (x9.0) | 23.7 M (x12.3) |
| 200 | 2,401 | 43.7 G (x11.1) | 323 M (x13.6) |

240 inside 240 (2,881 characters) takes 84.2 G, 20.7 s of CPU (223 G and 71.8 s before the fix). A thread can start at any depth, so there are about D*D/2 stacks of open loops, and the memo walks a state once per stack. No limit sees it: the search machines above are charged 675 to 40,400 elements. This is K200's class (work the budgets do not count). FIX SHAPE: open.

## K203 — FIXED 2026-12-22 (lane eqclass; found by review r287, F5, 2026-12-22; no plan row: a bug, D203) — SLOW COMPILE: comparing two large equal classes while merging alternatives was not charged to any limit

REPRO: 32 branches of 120 `\p{L}` whose last five letters are `a` or `c` in every combination, `[a-z]*` between every two, beside a cascade of 3,000 (67 KB of pattern), `-e utf8`: 25.6 s of compile on main 080fdb9b5; 14.8 s in one merge call on lane/altboundfix with half its limit charged (docs/dev/reviews/2026-12-22-r287-altboundfix-code.md, F5). The last five letters matter: 32 equal branches are dropped as duplicates.

REPRO 2, one-interval classes (lane altboundfix2): a cascade of 3,000 beside 300 branches of 1,500 letters that differ in the last one, a blocker between every two (500 KB, size limits lifted): 9.4 s in one merge call that ends at the limit; main does not finish it in 120 s.

MECHANISM: the merge confirms that two branches are equal at every position but one, in every sweep, and walked each class interval by interval to do it.

CLASS: K198's (work the limit does not see). What still reads intervals without a charge in src/opt/altnf.c (`grep -nE 'u\.cls\.(n|iv)|anf_(cls|iv)_'`): `anf_cls_of`, two reads per interval when a class enters the call or a fold makes it; `anf_cls_union` in a fold, and `anf_pd_join`/`anf_pd_same` in a head over an alternation, both K160's.

REPRO 3 (review r297 F2): a fold can MAKE two branches equal. In `qx|qy|q*|q[xy]` the first two fold to the fourth and `q*` keeps it apart, and equal branches meet at every position, not at a few. Two such pairs of 15,000 letters beside a cascade of 100 (62 KB, default limits): 118 s of compile, 2.2 s now.

**Fixed (src/opt/altnf.c), lanes eqclass and eqclassfix.** Each distinct set has one record per call (`AnfCls`), and two elements are equal when they point at the same one. The records are a tree on the bits of the class hash, so a lookup passes at most 32 of them and then only those with the same 64-bit hash, which are charged. (In the table of buckets first built, 8,190 classes chosen to share a bucket spent the merge's limit before a branch was compared, and a pattern that compiled was refused: r297 F1, never on main.) A branch equal to the head it meets is dropped there, whatever lies between. The records and the arrays that point at them live in a scope's arena and die with the call. A branch keeps its own node, so the trees are the same and nothing depends on nodes staying unwritten after the call, only on a published interval list, which nothing writes (cpset.c). The merge's other charges did not move.

WHAT BOUNDS THE COMPARISON NOW (altnf.c's header has the argument; checked on 4,000 random lists, 2,082 sweeps, 0 over it). It is still not charged beyond the unit of the reach test after it. In a sweep that folds nothing, `m` branches of width `w` make at most `m log2 m` comparisons of `w` positions for `m w` reads charged: `log2 m` positions a read on average. The premises: a branch that stays makes at most one comparison a pass, and the branch it meets is a different one. A fold adds at most `3 min(m, w)` comparisons. A branch that folds makes one for each head it passes, once in the call, each paid by a reach test.

Seconds in the first merge call, before / after: 60, 120, 240 `\p{L}` beside 3,000: 2.5 / 0.04, 11.9 / 0.06, 29.1 / 0.10; doubling both sizes (60 and 1,500; 120 and 3,000; 240 and 6,000): 3.4 / 0.02, 20.5 / 0.08, 82.0 / 0.42. REPRO 2: 9.9 / 4.0, and it ends at the limit. There the length of the branches is what is left, one pointer a position.

Cost elsewhere: the emitted C of the corpus (6,269 patterns; byte and utf8, default and VM) does not move by a byte and its compile costs x1.0000 to x1.0003 in instructions. A call takes a 64 KB block for its records and returns it, which adds half to the peak heap (120 KB) of nine corpus patterns that are refused right after the merge; no pattern that compiles goes over x1.05.

Checks: tests/resource section 1g (`cube`, `dup`, `bucket`, `clash`: counts against numbers computed from the pattern, no clock), tests/altcls/altnf_rules.rxt (two different classes built to share one 64-bit hash; four lists with a branch a fold makes equal to another), docs/dev/lanes/altbuild_evidence/fold_dup_diff.py (generated lists of that shape against libpcre2); sabotage S4934 to S4937, S4981 to S4984.

## K202 — OPEN (found by review r286, FORM-2, 2026-12-22; no plan row: a bug, D203) — PERFORMANCE CLIFF: a line-anchored pattern whose body crosses lines reads the rest of the subject once per line, in one call

STUDY (2026-12-23): docs/design/search_reread.md gives this and its three relatives one cause (a scan repeats a scan that stood in the same state at the same place) and one cure tried by hand; D228: `^` on the ordinary scan is built and on by default ([ENG-ABS-CARET], cures K199 and K238 where it applies); the memory is parked ([SCAN-MEMORY]).

REPRO: `(?m)^a[^q]*q$` on `a\n` * k + `qx`: the instructions of one search grow x3.99 and x4.00 a doubling, on main 5dda845f5 and on lane/k195fix2 alike (docs/dev/reviews/2026-12-22-r286-k195fix2-code/FORM.md).

MECHANISM: every line start is an attempt, and each attempt reads `[^q]*` to the end of the subject before it fails; nothing carries that read to the next line.

CLASS: K195's class (the same text read again with no memory of it), inside one call and with no pre-scan in the loop. K199 and K201 are its neighbours; neither covers this shape. FIX SHAPE: open.

## K201 — OPEN (found by review r284, GROWTH-5 and GROWTH-6, 2026-12-22; no plan row: a bug, D203) — PERFORMANCE CLIFF: a find-all loop repeats the pre-scan with no memory between calls, quadratic in the subject

STUDY (2026-12-23): docs/design/search_reread.md gives this and its three relatives one cause (a scan repeats a scan that stood in the same state at the same place) and one cure tried by hand; D228: `^` on the ordinary scan is built and on by default ([ENG-ABS-CARET], cures K199 and K238 where it applies); the memory is parked ([SCAN-MEMORY]).

REPRO: `a(?:(?>b|bc)d[^q]*)?` on `abcd` * N, find-all, instructions of the whole run: 12.4 / 48.8 / 193.5 M at N = 1,000 / 2,000 / 4,000, on 7c51a1388 and on lane/k195fix alike, with no failed attempt at all (docs/dev/reviews/2026-12-22-r284-k195-code/GROWTH.md).

MECHANISM: each call of the search starts the pre-scan (or the DFA's own scan) again at the end of the last match, and that scan reads past the match it finds, to the end of the wider one. Nothing carries what was read to the next call.

CLASS: K195's class (a check asked again with no memory of what it read), one level up: between calls, where the caller's loop is the repeat. Review r284 also measured it on DFA find-all, on the DFA line-start walk and on `--fno-step-budget` artifacts. Not examined: compound artifacts, checker products, the kit's loops. FIX SHAPE: open; the search functions keep no state between calls, so a fix needs either a place for that state or a bound on how far a scan reads past its answer.

## K200 — OPEN (found by lane altbound, 2026-12-22; no plan row: a bug, D203) — the DFA element budgets charge the states kept, not the work of computing them, so they do not bound a compile's time

REPRO, as filed: n alternatives `[subset of a-j, z]` + the decimal i, inside `(?:..){2}z`, `--engine=dfa`, 12.4 s of CPU at n = 4,000. The dearest found since that stays inside the budgets: `[^\n]{900}~|(?:B|D|[^\n~])*~~`, where B is 8 alternatives `[bytes whose number has bit j set](?m:^)j` and D is 3,600 alternatives `(?m:^)Xi` (46,231 characters; `loop 900 3600` of docs/dev/lanes/subsetwide2_report.md). It is charged 79,965 elements of 30 M. The table is one compile each, dev box, with K193's memo:

| pattern | elements charged | before the memo | now |
|---|---:|---:|---:|
| `loop 900 3600` (then refused by emitted size) | 0.08 M | over 120 s (stopped) | 57 s, 881 G instructions |
| `loop 1000 2600` `--engine=dfa` (then refused by emitted size) | 0.06 M | 111 s | 26 s |
| `fan 4000` `--engine=dfa` (refused by the state cap) | under 48 M | 85 to 103 s | 3.8 s |
| the repro as filed, 4,000 alternatives, size caps raised | 39.2 M | 17 s | 2.3 s |
| 200 nullable loops in 260 nested ones (K204's shape; compiles) | 0.45 M | over 120 s (stopped; run at 200 nested) | 74 s |

MECHANISM: `PCREC_MAX_SUBSET_ELEMS` and `PCREC_MAX_AUTO_DFA_ELEMS` share `subset_charge` (src/ir/dfa.c), which counts a state's elements when the state is stored. Computing a transition costs a step over the source state's threads, once per byte class, and a closure over the pattern's width, and neither is stored. In `loop` the 8 alternatives of B die at once but make each class's pre-set a different one, so the memo answers few of the 2 M transitions and each of the others walks all of D. What bounds the time is the cell cap (2,000,000 states times classes) times the pattern's width. Lookarounds under a counted repeat have it too: `(?:` + `(?!aab)` 100 times + `a){800}` took over 100 s and still takes 3.8 s (42.3 G instructions, r300 F2) now that a payload edit already made is looked up, since each of the 801 states crosses up to 80,000 checker nodes.

CLASS: a budget on what is stored, read as a budget on work (K198 was the same class in altnf.c; K166 is the known memory leak of this same charge; review r283 F16 suspected it here too).

TRIED AND REMOVED (lane subsetwide, review r289, main's ruling `drop-the-charge` on 2026-12-22): charging one element per 32, then per 64, units of work (threads stepped plus states visited). It refused `fan 4000` in 1.1 to 3 s instead of 4 to 5 s, and took the DFA from patterns that compile in 2 to 4 s, or refused them: at 64, `a{0,3900}b` beside 8 alternatives that make 256 byte classes (2.3 s) became a VM artifact, and `a{0,5600}b` beside them was refused under `--engine=dfa` (4.4 s). Stepping one thread costs far less than visiting one closure state, so one weight cannot price both. These patterns are the `subset_keeps` rows of tests/resource Section 1g (sabotage S4903). A new design has to keep them.

**Short witnesses (2026-12-22, main 07cdf2ec7, `--features all -e utf8`, default options):** `(?:(?:a|(?:(?<=b)(?:^)*|(?<=b)\p{L}*(?:[ab]{0,3}\p{L}{0,2}|a*?(?:b)){0,3})*?a$){0,2})*` (86 characters) compiles after 142 G instructions (about 9 s of CPU), half of them in `make_state_plain` and a third in `memo_add`, and most of them for the reverse machine, which is refused in the end; `(?:\p{L}*(?:[ab]{0,3}\p{L}{0,2}|a*?b){0,3})*a` (42 characters) takes 16 G. Found by a generator of nested loops: 6 of its 700 patterns took over 100 G.

## K193 — FIXED (2026-12-22, lane/subsetwide: `step_target`, src/ir/dfa.c; docs/dev/lanes/subsetwide_report.md and subsetwide2_report.md; review r289. Found by lane lmspine's whole-compiler probe, 2026-12-21; no plan row: a bug, D203) — alternatives that nothing factors compile quadratically, 15 s of CPU at 4,000

REPRO: n alternatives opening with distinct overlapping classes (`[qa]0|[qb]1|[qab]2|...`) inside `(?:..){2}z`: 0.82 / 3.1 / 15.1 s at n = 1,000 / 2,000 / 4,000 and 31 / 76 / 283 MB (docs/dev/lanes/lmspine_evidence/sib.py on lane/lmspine).

MECHANISM (profiled on the `(?:..)*z` form): the DFA subset construction (`make_state_plain`, `cont_push`), each state holding up to n positions. Bounded by the automatic DFA work budget, so it is slow, never unbounded.

CLASS: the same cost as [SUBSET-WIDE] (wide literal alternations, about n^1.7); fix the two together, by cost, with a growth-section cell. `a?+` and `a{1,2}` repeated n times (3.0 s at 4,000) are not profiled and may be the same.

**Fix:** most byte classes of most states step to the same few pre-sets, and each was closed again, over the pattern's whole width, twice (once for a `$` the pattern does not have). A transition's pre-set is now closed once per build, and the `$` view only where the machine has a `$`. 4,000 alternatives: 223 to 36 G instructions; the closures walk 2.2 NFA states per stored element where they walked about 85. The memo costs up to 11% more memory (`a{0,8250}b`: 156 to 173 MB). The machines built are the same; one kind of charge is lower: a checker product with no `$` no longer pays for the growth of the `$` view's buffers, so near a budget it can now be built where it was declined (eight optional lookaheads in a loop: a VM artifact of 70,376 bytes before, a DFA of 40,304 now). What is left is quadratic because the ANSWER is: n states of up to n positions each, bounded by the element budget. `a{1,2}` repeated is that case (2.5 states walked per element; 1.4 times fewer instructions); `a?+` repeated was slow through the VM hybrid's prefilter, the same closures (2 to 4 times fewer).
**Witness rows:** tests/resource Section 1h (counts, not a clock); sabotages S4827, S4828, S4830-S4834, S4901, S4902.

## K192 — FIXED (2026-12-21, lane/k192fix, merged 01ced3599: `req_gates_kept` / `emit_req_gates`, src/gen/emit_dfa.c; docs/dev/lanes/k192fix_report.md; review r273's corrections, lane k192fix2. Found by review r268 looklocate, COORD-1, 2026-12-21; no plan row: a bug, D203) — PERFORMANCE CLIFF: the engine loop's re-entry repeats an unbounded `memchr` for a necessary byte on every run hit, a LIVE QUADRATIC inside one search, default flags

Where the pre-check is a required run PLUS a necessary byte outside the run, the re-entry (`-freq-handoff`) asks both again at each re-entry, and the byte's `memchr` runs to wherever that byte next occurs, often the end of the text: O(run hits x n). Answers are unaffected; this is time only.

**Witnesses** (instructions:u, one `rx_search`, byte mode, gcc -O2, process start included):

| pattern, subject | 256 KiB | 512 KiB | 1 MiB | 1 MiB, `-fno-req-handoff` |
|---|---:|---:|---:|---:|
| `(?<=ab)ab[a-z]*q` (corpus), `abab ` repeated, last byte `q` (manager, main build of 2026-12-20) | 658 M | 2,605 M | 10,363 M | 32.3 M |
| the same on r268's subject | 177 M | 693 M | 2,743 M | 23.6 M |
| `(?<=te)\d*(?:z.|.z)` (r268) | 145 M | 565 M | 2,235 M | 23.5 M |

`ab[a-z]*q`, `foo\d*bar.*q` and `user=[a-z]+;` stayed linear on the texts tried. r268 counts five corpus patterns that emit the shape in byte mode and three in utf8 (a count of the emitted text, not of slow cases). [FLIP-LOSSES] unit 4 neither causes nor moves it (same counts on its build). [LOOK-LOCATE] would widen it, so this is fixed first.
**Class:** a gate asked again per hit with no memory of its last answer; sibling K101 (the folded-run gate per find-all call). House rule: superlinear work in a size the user controls (guide/critics.md, complexity). A fix remembers the byte's last found position and asks again only once the scan has passed it; count every re-asked gate by grep, K101's included, before choosing the shape.
**Fix:** the re-entry states its landmark alone and keeps every other byte part as a gate with its own last found position (`gate_<byte>_position`), asked again only where the scan has passed it: at most one read of the subject per byte per forward scan (the hybrid's repeated pre-scan is K195).
**Witness rows:** `tests/litscan/gate_growth.py` (counted loads at n, 2n, 4n; red on the code before the fix; run by `make test-memfn-reach`), `tests/litscan/gates.rxt` (libpcre2 answers); sabotages S4765-S4768, S4770, S4771.

## K182 — FIXED (2026-12-09, branch lane/k182fix: `pf_emit_ofs_land`, src/gen/emit_dfa.c, the offset-set and run-pinned rows re-seed only where the skip moved; docs/dev/lanes/k182fix_report.md. Found by review r199 u3fixd, ANS-1 (soundB SOUNDB-1/1a/1b, slots SLOTS-10), 2026-12-09; reproduced by the manager on main; a bug, D203) — DEFAULT WRONG ANSWER: a scan restart drops an in-flight match on a seeded DFA machine

REPRO (RUN, main b5b86c4de, plain `build/pcrec -p rx --features all --emit-main`, no lever; libpcre2 10.46 and python3 `re` agree): `(?<!b)XYZ(?:bXYZ)*c` on `XYZbXYZc` -> nomatch (want 0..8); `\bab(?:cab)*d` on `abcabd` -> nomatch (0..6); `(?<![a-z])abc(?:dabc)*e` on `abcdabce` -> nomatch (0..8); `\bAB(?:_AB)*c` on `AB_ABc` -> nomatch (0..6); `\bitem(?:xitem)* done` on `itemxitem done` -> nomatch (0..14). The first, second, fourth and fifth stamp `RX_DFA_PREFILTER "offset-set-bounded"`, the third `"run-pinned-bounded"`.

MECHANISM (verified on the emitted artifact): a construct a longer past turns false (`(?<!b)`, `\b`, `(?<![a-z])`) plus a loop makes an in-flight state's future equal to `s0`'s (after `XYZb` the loop's thread wants `XYZ(?:bXYZ)*c`, exactly what a match from the subject's start wants), so minimization merges them. The scan reaches `s0` by a transition with no accept pending, the row's block fires, `<p>_ofsskip` returns the scan position itself (`XYZ` is there), and the landing wrote `seed[cls(s[cand-1])]` UNCONDITIONALLY, i.e. the fresh start after `b`, where `(?<!b)` is false: the thread begun at 0 is dropped and the search answers NOMATCH. With `-fno-offset-skip` (NEXT takes `handoff`) the same subjects answer right.

CLASS: a restart that writes a fresh start assumes "state `s0` with no accept = nothing in flight"; after a minimization merge `s0` there IS the scan's own state and carries the thread. Mechanism broken: `pf_emit_ofs_reseed`'s premise that the landing state is "what the search's own initializer computes" (true only where the scan MOVED); the conditional-reseed rule the hat's `moved` hook and the handoff's `> K` move already followed. Entered with the reseed itself: f5a3a3a53 ([OPT-K], 2026-08-28, abi 8 -> 9; minimization since b2de62f5f, 2026-08-09); the run-pinned pair inherited it at 6d92764d5 (2026-09-25).

SIBLING SITES (grep: `CAND_DECLINE_RESEED` rows in src/gen/emit_dfa.c = 7; emitted reseed texts = `pf_emit_ofs_reseed`'s 3 calls, `pf_moved_reseed_of`, the entry initializers `seed_init_line` (2), `emit_attempt`, `revend_seed_state`), each with a witness probe (6,000 token-fuzz subjects vs libpcre2 unless stated):
- `offset-set-bounded`, `run-pinned-bounded`, candidate landing: SAME DEFECT, fixed. 55 + 7 of the 62 wrong census patterns below.
- `offset-set`, `run-pinned` (unbounded), candidate landing: same text, fixed by the same helper; not reached on a seeded machine today (a seed comes from a class context, which sets `views`, so the bounded twin is taken: 0 of 280 census artifacts, 8 `(?m)^` probes take `memchr`).
- the `-bounded` rows' fall-back landing at n-1: always moves (`scan_position + 1 < n`), NOT a hole: no candidate in [scan_position, n-W] (a W-byte window can start nowhere later), and every match word reads its W window bytes inside the subject, so no word starts in (n-W, n-1) and every accept the dropped state could reach starts at q >= n-1 with its true context, which the fresh start at n-1 reaches too (r200 SOUNDB-1: the interval is [sp, n-W], not [sp, n-1)). 346,889 moved reseeds from a stale `s0` in the fixed census, 0 wrong.
- `handoff-reentry` (`pf_emit_handoff`/`emit_req_landmark_move`): GUARDED (reseeds only inside its `> K` move); its only witness is `make test-axes`' `-fno-offset-skip` arm (the new §9 rows take `handoff` there; a plant moving the reseed outside the move is wrong on 2 of 6 subjects per row), `make test` has none (r200 CHECK-1). `\b(?:foo|bar)(?:_(?:foo|bar))*;` 717 stale reseeds, `(?i)(?<!b)xyz(?:bxyz)*c` 2,604: 0 wrong.
- the DFA hat (`first-memchr-bounded`, `first-class-bounded`; the kit's `moved` hook, memfn/src/pffind.c): GUARDED (the kit pastes it as an `if` on a move). `\bab(?:cab)*d` and `(?<!b)[XQ]YZ(?:b[XQ]YZ)*c` under `-fno-offset-skip -fno-req-handoff`: 0 wrong, BUT those probes never reached the hat (`\bab(?:cab)*d` stamps `landmark-walk` under those flags; the hat needs `-fno-landmark-walk` too); the hat is GUARDED by reading only, plus S485 `(?:\b|xy)a` as the guard's witness (r200 CHECK-2). The kit's window RESEED alternative (`MF_ENTRY_RESEED`) only selects the offset-set rows; its reseed text is pcrec's, fixed here: no kit site has the defect.
- `rev-end`, reverse walks: NOT APPLICABLE (one fresh entry at the subject end / match end, no in-scan restart). `\bab(?:cab)*d\z`, `(?<!b)XYZ(?:bXYZ)*c$`: 0 wrong.
- entry initializers, `emit_attempt`, find-all's next start: NOT APPLICABLE (a new search or attempt: nothing is in flight by contract). Find-all over 1 MB subjects equals python `re.finditer` with the fix (3,453 / 4,287 / 95,401 matches); before it 2,879 / 3,585 (the in-search defect, not a find-all one).
- primed machines: declined from every RESEED row (`decline_rows[PCREC_DSITE_RESEED]`, DFACT_PRIMED); [CHECKERS] U3 step 3d-B is where this rule must hold for them.

POPULATION: generated `CTX L(?:S L)<rep> T` family (200 shapes, scratch gen.py seed 182) + r199's 60 + its 20 hand rows, 6,000 subjects each: 62 of 280 patterns wrong before (3,867 wrong answers), 0 after. Corpus: 10 of 6,144 distinct `.rxt` patterns change emitted text on the default axis (all seeded offset-set-bounded/run-pinned-bounded); none of them had the `CTX L(?:S L)* T` shape, which is why no corpus row caught it.

Fix shape (class level, BUILT): one helper `pf_emit_ofs_land` writes both rows' candidate landing: `if (cand != scan_position) { scan_position = cand; <reseed> }` on a seeded machine, the plain assignment otherwise. Chosen over declining the rows where the `s0-fresh` fact is false (a new fact reader, not on main): answers equal, and on the affected rows the conditional is cheaper (instructions:u, 1 MB subjects: decline +1.2..4.8% over the fix; the fix's cost over the old text is within layout noise: -4.6..+1.1% on 4 seeded witnesses, r200 EMITTED-1, the delta being gcc register allocation in the per-byte loop, the guard being one `cmpq; je` per candidate; the decline figure sits in the same band, so the choice rests on simplicity and on needing no new fact reader). Program-only (D207): abi 114 unchanged, (B) re-pinned. Witnesses: tests/offsetskip/ K182 blocks, run_offset_skip.sh §2b K182 rows; sabotage S4443/S4444.

## K183 — OPEN (found by review r204 CONTRACT-1, 2026-12-09; PRE-EXISTING, F-1 origin; a bug, D203) — two artifacts with prefixes `P` and `P_` cannot share a translation unit

REPRO (RUN on this build, lane/u3bc after u3bcfix, and on main 487f4903b; compiler `build/pcrec`, no lever): `build/pcrec -p x -o a.c --pattern 'a(b|c)+d'` and `build/pcrec -p x_ -o b.c --pattern 'a(b|c)+d'`, then `cat a.c b.c > tu.c; gcc -c tu.c`. MAIN: 2 redefinitions (`x__next_pos`, `x__valid_upto`, the residual twins F-1 introduced). 3d-C BRANCH: 6 (those two plus `x__search`, `x__match`, `x__match_caps`, `x__next`, the matcher twins the one twin rule adds). Separate translation units and `-shared` libraries are unaffected (the twins are `static`).

CAUSE: the twin spelling `<prefix>__<name>` (and the compound's `<prefix>__<role>`) is a name another prefix can also produce: `-p x_` makes `x__search` its OWN exported `<prefix>_search`, which is `x`'s static twin. cli.md's reservation table refuses a prefix CONTAINING `__` but admits one ENDING in a single `_`.

CLASS: a namespace reservation that does not close over the spellings the emitter derives from a prefix; match_api.md section 1 paragraph 6 promises differently-prefixed matchers compose in one translation unit (the house rule it breaks; tests/codegen/run_prefix_invariance.sh checks one prefix at a time, never a pair). Sibling sites (grep of the derived-name spellings, `git grep -c '"%s__' -- src/gen src/enc`): 11 sites in 6 emitters (emit_code.c 1, emit_comb.c 1, emit_compound.c 3, emit_dfa.c 2, emit_iter.c 3, emit_vm.c 1) plus the src/enc twin mark; every one inherits the collision.

Fix shape (class level; NOT built, a bug lane's, D203): the choice is caller-visible and needs its own spec hunk (cli.md reservation row, D80): refuse a `-p` prefix ending in `_` (one rule closes the class for every derived spelling), or move the twin marker to a spelling no prefix can produce. Check the chosen rule against `-p log_base` (single interior underscores stay legal) and add a pair-in-one-TU witness to the prefix suite.

## K184 — FIXED (2026-12-23, branch lane/oldcrash: `ENTRY_DECL` opens the scaffold bracket before the storage word; `reqs[]` rows `keep-next`, `export-next_n`; tests/compound/check_entry_answers.py; sabotage S5159; docs/dev/lanes/oldcrash_report.md) (found by review r204 EMITTED-2 (a), 2026-12-09; PRE-EXISTING (both trees); a bug, D203) — every entry request that keeps `next`/`next_n`, or exports `next_n` alone, is refused with `internal error: SIMD bracket: a scaffold bracket opened mid-line`

REPRO (RUN on this build and on main 487f4903b; driver tier only, `tests/compound/compound_drive.c` entries mode with two extra request rows, since no CLI flag or `pcrec_options` field carries an entry request): requests `{exported 0, kept SEARCH|NEXT}` and `{exported NEXT_N, kept 0}` on pattern `abc` print `refused: internal error: SIMD bracket: a scaffold bracket opened mid-line` on BOTH trees; `export-search`, `keep-search` and `keep-f` (search, next_pos, valid_upto) compile. Loud refusal, no miscompile.

CAUSE: src/gen/emit_dfa.c `emit_entry_decls`'s `ENTRY_DECL` writes `static ` (outside any scaffold bracket) and THEN calls `pcrec_emit_next_decl`, whose `own = !sb->scaf_open` opens its own scaffold bracket mid-line (src/core/sb.c:273). The twin arms for a kept `next` (`info_entry_ref`'s kept arm, `pcrec_emit_next_decl`'s twin branch) therefore ship with no reachable witness.

CLASS: an emitter that brackets its own scaffold, called from a caller that has already written non-scaffold bytes on the line: the house rule is the bracket discipline of src/core/sb.c (a bracket opens and closes at a line start). Sibling sites: `git grep -n "own = !sb->scaf_open" -- src` finds 1 (`pcrec_emit_next_decl`); callers of it: 2 (both `ENTRY_DECL` lines in emit_dfa.c). The other entry decl emitters take the caller's bracket or write plain text.

Fix shape (class level; NOT built, a bug lane's, D203): have `ENTRY_DECL` write the storage inside the declaration emitter's own bracket (or have `pcrec_emit_next_decl` take the storage), as `pcrec_entry_def_storage` already does for the definition heads, so the call opens its bracket at a line start; then add the two request rows to compound_drive's `reqs[]` so the kept `next`/`next_n` arms get a witness, and read the NEXT_N twin question again (ENTRY_TWINNABLE_MASK excludes it today, r204 EMITTED-2 (b)).

FIXED as shaped. The second request row is `{exported NEXT_N, kept SEARCH}`, not the repro's `{NEXT_N, 0}`: with `search` out of the closure the wrapped DFA and the VM shapes are refused by entries.c's `ENTRY_MATCHER_MASK` guard on purpose (the search entry's emitter is the one writer of `<p>__find` and of the helpers), while `abc` itself now compiles under the repro request. THE TWIN QUESTION: `next_n` stays out of `ENTRY_TWINNABLE_MASK`; no entry calls it, so a kept one is static under its own name, and `next`, which `next_n` calls, is the twinned one (`rx__next`). ANSWERS: 77 patterns, 1,170 subjects per request, equal to libpcre2's global iteration; the unfixed sources refuse all 154 artifacts.

## K190 — FIXED (2026-12-13, branch lane/u3fix: `dfa_excludes_node`, src/opt/select_engine.c, the ONE predicate the WHY walk reads; tests/core/run_core_tests.sh K190 rows; sabotage S4530; docs/dev/lanes/u3fix_report.md. Found by lane u3cmp, the U3 step 0(a) K35 comparison, 2026-12-13; pre-existing under the `product` lever, made the DEFAULT by the U3 flip (lane/u3flip); a bug, D203) — CONTRACT: under `--engine=dfa` a refusal (and `RX_ENGINE_WHY`) names a lookaround the DFA now hosts instead of the construct that really needs the VM

- Repro (flip build, lane/u3flip): `pcrec -p rx --features all --engine=dfa -o /dev/null --pattern '(?<=foo)\Kbar'` prints `(?<=...) requires the VM engine, which --engine=dfa excludes (pattern offset 0)`; bare `\Kbar` names `\K`. 8 byte / 9 utf8 corpus patterns (u3cmp report, docs/dev/lanes/u3cmp_report.md V7).
- Contract: docs/spec/cli.md §1.13¶1 (the refusal names the earliest DFA-excluding node); the checkers D27 extract's P5.
- Defect class: the excluding-node scan runs before (or without) row 2's admission, so a node the lowering table now hosts still counts as excluding. Sibling sites (grep `earliest_dfa_excluding(\|node_why_text(\|pcrec_look_product_first(` in src/): ONE walk feeds every name (`RX_ENGINE_WHY`, `--engine=dfa`'s refusal, `island_refuse`'s two VM-excluding refusals); the defect was the walk's product-record merge (`pcrec_look_product_first` beside the excluding nodes). `forces_registry`'s own call names nothing that survives (its text is replaced by the walk's). The island's product exclusion (`ix_product`) is correct as it stands: the island hosts no product lookaround.
- Fix (class level): one predicate `dfa_excludes_node`: a node's own engine answer lacks the DFA, or, in the attempt form, it is a product LOOKBEHIND (the node `attempt-look` narrows); the product record merge is deleted. Text only: no engine moves (S4530's plant leaves every RX_ENGINE). Moved texts beyond the 9 witnesses: the attempt form names the product lookbehind after a hosted lookahead (`^(?=ab)a(?<=ab)`: `(?<=...)` at 8, was `(?=...)` at 1, r135's example), and a hosted lookbehind before an unbounded lookahead names the lookahead (`(?<=ab)c(?=d+)`).

## K189 — OPEN (found by bench O-127 / triage lane u3untri, 2026-12-13; pre-existing on the lever since 6a59f8296, ships with the U3 flip by owner ruling `u3-flip-five-cells`; a bug, D203) — PERFORMANCE: under `-e utf8` a lookbehind product scans a UTF-8 LEAD byte (`(?<=é)x` scans 0xC3) where today's default scans `x`

- Repro: `(?<=é)x` with `-e utf8`. Under `--harness=product` the restart loop is `memchr(0xC3)`; the default (VM, erased prefilter) scans 'x'. Bench O-127: x4.116 throughput (28.1 -> 115.6 us/set; 1 MB subject 18.2 -> 73.4 us; `t-64k-lat` x18.28; Cyrillic subject x0.99). Cachegrind instruction counts match (x4.34 / x17.1). docs/dev/lanes/u3untri_report.md cell 4.
- Cause: the hand-off admission (`req_landmark_admits`, src/gen/emit_dfa.c) ties at margin 0 because the default analysis serves NO byte-rate under `-e utf8` (`RX_FINDINGS "byte-rate=none"`), so the tie falls to the start-byte row; the ASCII-trained `log`/`weblog` priors rate 0xC3 rare and pick it outright.
- Defect class: a UTF-8 lead byte is rated as one byte while it carries a whole block's mass; the kit's choices (`kit_byte_rate`, memfn/src/presence.c) read the same absent table and fall to uniform. K105's family.
- Fix shape (class level): a FACT, not a route rule: pcrec fills the analysis `byte-rate` table for `-e utf8` from a code-point distribution encoded through UTF-8 (lead bytes summed over their block), read by pcrec's own admission and by the kit unchanged (D157). Plan [UTF8-RATE] (census first).

## K188 — FIXED (2026-12-12, branch lane/fixu1: `EngineFit.caps_verdict`, the `captures` row's one recorded verdict, src/opt/select_engine.c; the `--emit-ir` refusal, src/core/compile.c, reads it; docs/dev/lanes/fixu1_report.md. Found by lane tdfaarch2, 2026-12-12; reproduced by the manager at main 25a77da65; diagnostic text, a bug, D203) — `--emit-ir` on a DFA-routed pattern always explains the route as "every capture slot it promises is permanently UNSET", also for a pattern with no captures

- **Repro:** `build/pcrec --emit-ir --pattern abc` prints "this pattern compiles to the DFA engine because every capture slot it promises is permanently UNSET (a zero-count repeat, reached only through a call)". `abc` has no capture slots; the DFA route is the ordinary one.
- **Defect:** the refusal (compile.c, the `--emit-ir` refusal keyed on `fit.chosen != ENGM_VM`) states one fixed cause instead of reading why the pattern went to the DFA. Answers are unaffected; the text misleads.
- **Fix shape (class level, not yet checked against the mechanism):** a diagnostic that names a cause reads the recorded verdict for that cause, never assumes it. The accepted [ENG-TDFA] note's RF-2 (one recorded captures verdict read by the `--engine=dfa` refusal, `island_refuse` and this refusal; docs/design/dfa_engine/tdfa_arch.md) is the natural home; sibling count: the note's RF-2 spellings (at least three), a triage lane to count by shape.
- **Fixed:** the refusal names matches-nothing, no capture slots, or every slot dead, read off the recorded verdict (review r231 F1, lane fixu1fix: the `captures` row now writes that verdict at its own exits, `Ctx.caps_verdict`; F3: the island route is a fourth recorded cause, named first with `(?aW)` as the way out); sibling sites by grep: 3 readers of the one verdict (the `--engine=dfa` captures branch, `island_refuse`, this refusal), where there were 3 spellings. Rows: tests/core/run_core_tests.sh "RF-2".
- **Owner:** main. Rides RF-2 or a small fix lane, whichever comes first.

## K187 — OPEN (found by the kit's review r224 MEASURE-4, 2026-12-11; tooling, kit side; a bug, D203) — a killed or timed-out pcrec compile reads as "the compiler refused" in the kit's C6-N card tooling

- **Defect:** the card tooling classes any non-zero pcrec compile exit as a refusal, so a compile killed by a timeout or a signal drops out of the measured population as "refused" instead of reading as a failure. A population can shrink silently.
- **Fix shape (class level):** "refused" requires pcrec's own refusal text (its diagnostic tier), never an exit code alone; a timeout, signal or crash is reported as a failure that reds the card. Sibling sites by grep: 4 (the kit's count in r224, in the kit's tooling). The class is the general one in docs/dev/learnings.md §3 (populations nobody counts).
- **Owner:** the kit (memfn/ tooling); main tracks it here. Fix after N2 lands.

## K186 — FIXED (2026-12-10, branch lane/u3bb, lane u3bbfix: `window_reseed_admitted`, src/gen/emit_dfa.c, read by both RE-SEED-setting alternatives of `pf_window_of`; docs/dev/lanes/u3bbfix_report.md. Found by review r208 ANSWERS-2 = CONTRACT-4, 2026-12-10; PRE-EXISTING on main under the lever since the parked+pin path; a bug, D203) — LEVER INTERNAL ERROR: "the window family's reply sets RE-SEED (path parked+pin) and NEXT took `memchr`, which does not re-seed"

Under `--harness=product` a primed machine whose re-seeding NEXT rows are declined (on main: every primed machine; on lane/u3bb's 3d-B: every primed machine whose `s0-fresh` fact FAILS) was still offered PARKED's C-pin run alternative (`parked_r` in `pf_window_of`), gated on the run pin alone. The kit's reply then set RE-SEED, every row that re-seeds was declined (RESEED, `CAND_DECLINE_RESEED`), NEXT fell to `memchr`/`memchr-bounded`, and `dfa_form_derive`'s agreement check refused the compile. Loud, never a wrong answer; a lever-only refusal today and a DEFAULT refusal at U3 step 4's flip.

Repro (main a0014fae3): `build/pcrec-harness --harness=product -p rx -o X.c --features lookaround --pattern '(?<=xy)x(?!ab)ac'` -> the internal error. On lane/u3bb before the fix (c935b3e90, fact HOLDS there) that pattern compiles, and the fact-FAILS cousins refuse instead: `(?<!xc)xac(?:xcxac)*w`, `(?<!xb)x(?!ab)ac(?:xbx(?!ab)ac)*w`, `(?<!xbc)xac(?:xbcxac)*d`, `(?<!xc)x(?!ab)a[bc](?:xcx(?!ab)a[bc])*w` (the last `memchr-bounded`).

Fix shape (class level, BUILT): the class is "a window reply offered on a fact its consumers no longer share": an alternative whose plan sets RE-SEED is offered on a machine where every row that reply keys (`next_keys`: the offset rows, `PF_SCAN_OFS`) is declined by its own `.decline` column. The mechanism broken is the decline table's rule that every reader of a hazard reads its row (src/ir/dfa.c `decline_rows[]`; checkers.md §3.10). Sibling sites: `grep -n 'MF_ENTRY_RESEED\|1 + parked_r' src/gen/emit_dfa.c` = the two RE-SEED-setting alternatives in `pf_window_of` (the RESEED alternative, which read only the `cost` row WINDOW_RESEED, and PARKED's C-pin run), reached by its two callers (the offset-0 prefilter and the DFA hat's window). Fix: one admission, `window_reseed_admitted`, derived from the keyed rows' own `.decline` columns, read by both alternatives; where it is false the reply is PARKED alone (a clean decline). WINDOW_RESEED is then a pure price row (emptying it moves stamps, never a refusal). Census: `tests/lookaround/lever_ierr_census.py` (every `.rxt` pattern, byte and utf8, plus `lever_ierr_cousins.txt`, r208's pools) reads 0 internal errors on the fix and 4 on c935b3e90 (its control). Witness rows: the cousins' blocks in tests/lookaround/product_reseed.rxt (must compile; answers libpcre2 10.46's). **U3 step 4 does not flip with any lever internal error open** (docs/design/checkers/checkers.md, step 4's preconditions).

## K185 — FIXED (2026-12-10, lane k185, commit 91493dfd6 on lane/k185 (rebased onto main 2026-12-11; last src-touching commit): the seeded scan-edge entry drops its fall-through `&& !is_dead` conjunct; check `tests/codegen/run_opt_werror.sh` in `make test-codegen`; docs/dev/lanes/k185_report.md. Found by review r205 R-14, 2026-12-10; pre-existing, BOTH arms of the lever; a bug, D203) — `gcc -O2 -Wall -Wextra -Werror` fails on 15 of 225 `--harness=product` artifacts: `array subscript 65535 is outside array bounds of rx_forward_is_accepting`

Found by review r205's emitted lens (lane/u3ba and its BASE alike): 15 of the 225 lever-mover artifacts do not compile clean under `-O2 -Wall -Wextra -Werror`; the harness compiles at -O1, where all are clean, and the default arm (no lever) is unaffected. The warning is `-Warray-bounds` on `rx_forward_accepts` (`return accepting[s]`, the state used as an index) inlined into `rx_search`: gcc sees a path where `s` is the dead sentinel 65535 (`PREMUL_DEAD`, emit_dfa.c) reaching the accepting-table read, because the primed seed state (`rx_forward_primed_seed_state[...]`, a table whose cells may hold the sentinel) is tested only against `is_stop && !is_dead` before the loop's first `rx_forward_accepts(rx_forward_is_accepting, forward_state)`. Whether that path is run-reachable is NOT established (answers over 303,077 subjects match libpcre2); the finding is that the emitted text does not prove it unreachable to the compiler, so a consumer building at -O2 -Werror would fail. It matters at U3 step 4, where these artifacts become DEFAULT.

Repro: `build/pcrec-harness --harness=product --engine=dfa -p rx --features lookaround -o k.c --pattern '(?<=ab)c+' && gcc -O2 -Wall -Wextra -Werror -c k.c -o k.o` fails; the same compile at `-O1` is clean. Reproduced 2026-12-10 on lane/u3bafix for `(?<=ab)c+`, `(?<=(?s).{3})x` and `(?<![a-z]{2})cat`.

Fix shape (class level): the class is "an emitted state read that may hold the dead sentinel is not guarded where the compiler can see it": the discipline broken is the dead-sentinel rule (emit_dfa.c's PREMUL_DEAD comment: a consumer of a state tests `is_dead` before indexing). Sibling sites: `grep -c '_accepts(' src/gen/emit_dfa.c` = 11 lines; only the seeded-entry read is flagged today, so the audit is whether each seeded entry (primed, seeded, constant) guards the sentinel before its first accept read; then one fix at the seed emitter (test `is_dead` once after the seed read, as the scan-edge goto already does) rather than per pattern. Check against the mechanism it relies on: the guard must not move default bytes (D207: an abi event if it does) and must keep K182's first-iteration accept order. **Gate: U3 step 4 does not flip while this is open** (docs/design/checkers/checkers.md, "Step 4 PRECONDITION").

FIX (lane k185; docs/dev/lanes/k185_report.md). DIAGNOSIS: the state is NOT run-reachable as the sentinel there: a form that can be entered dead already leaves through its dead statement (`f->dead`, K176) above the test, and a primed or premultiplied seed table holds no dead cell. The sentinel path is MANUFACTURED by the emitted entry test itself, `if (is_stop(s) && !is_dead(s)) goto edge;`: its fall-through arm includes `s == 65535` (dead is above the stop floor, so `is_stop` holds), and that arm runs straight into the loop-top `accepting[s]` read, which gcc -O2/-O3 value ranges follow. CLASS: an emitted dead test whose true arm does not leave the walk (the house rule: a dead test LEAVES, `break`/the direction's dead statement; the sentinel never reaches a table read). SIBLINGS: emitted dead tests in src/gen are 5 `is_dead` statement sites plus 1 sentinel compare (`view_live`); 4 leave (`emit_resolve_switch`'s twin switch, the K176 entry statement, the two loop `break`s), `view_live` guards a view cell and writes a live state, and the entry conjunct was the only non-leaving one. FIX: the conjunct is dropped (`is_stop(s)` alone, which is exact because the state cannot be dead at that line); program text only, `abi` unchanged (D207); identity gate (B) self-pinned. Re-anchored: S227 and `run_scan_edge_census.sh` (2), both on the entry's text. CHECK: `run_opt_werror.sh` compiles the population's red witnesses x {byte, utf8, product-byte, product-utf8} at gcc -O2/-O3 -Wall -Wextra -Werror with a per-witness reach on the seeded entry; red on the unfixed binary (all product witnesses), green on the fix. Population numbers (whole corpus, both arms, byte and utf8, -O2/-O3): the report.
## K181 — OPEN (found by lane tailcomp, 2026-12-09; owner ruling "tail-fixes: yes", 2026-12-09: fix after U3; a bug, D203) — PERFORMANCE: a start-anchored one-attempt artifact whose pattern begins with an unbounded repeat reads the whole subject

REPRO (RUN, docs/dev/lanes/tailcomp_report.md "Class C" and the per-cell sections; evidence docs/dev/lanes/tailcomp_evidence/): the artifact stamps `RX_REQ_WHY "one-attempt"` (the required-byte or run pre-check was declined) and its single attempt at position 0 feeds on the subject. Witnesses: `wild-datetime-moment-iso8601` (`^\s*...$`) on t-trim-match-60k reads 9.00 instr/B, 1.40 cyc/B (caps) / 1.37 (nocaps), pcrec caps 34,670 ns / nocaps 68,363 ns against RE2 56 ns and pcre2-jit 1,462 ns, so x64 (caps) / x136 (nocaps) behind RE2; `wild-validator-email-owasp` (`^[a-zA-Z0-9_+&*-]+...@...$`) on t-evil-match-60k reads 8.00 instr/B, 1.24 cyc/B, 14,787 ns against pcre2-jit 1,462 ns (the `@` memchr), x16; `trim-nested-star` (`^(\s+)*$`, no required byte) 22.0 instr/B caps / 10.0 nocaps on t-trim-match-60k, x8.8 behind pcre2-jit and x44 behind RE2 on the near-miss (RE2 489 ns against pcrec caps 21,497 ns). Sibling: `email-nested-plus` (`^([...]+)+`; its throughput cell was dropped for give-ups, so no number).

CAUSE: three rules share one premise, "a single attempt at position 0 is cheap", which is false when the pattern starts with an unbounded repeat the subject can feed: docs/spec/tuning.md section 2.29 paragraph 2 (req-admit row `one-attempt`: "not in front of an exit that is already cheaper"), docs/design/revend.md section 2.3 R2 and the [OPT-REVEND] row's "WHERE IT DOES NOT HELP: start-anchored `^...$` (class S)", and the scan-edge axis's `none` row ("ENG_ATTEMPT, no table walk to shorten"; the goto self-loop costs 9.0 instr/B against the table scan edge's 6.0).

CLASS: a decline rule whose cost premise is not checked against the pattern's own leading loop. Relation to K64 (the earlier one-attempt finding; its fix is [OPT-PRECHECK-ADMIT] fix A, docs/design/literal_scan/compare_stack.md): the same decline row, now the opposite error (declined where the attempt is linear). Sibling sites (RUN, tailcomp stamp_sweep.sh): 20 of 142 capability artifacts stamp `one-attempt`, 10 patterns; 3 of the 10 start with an unbounded repeat (moment-iso8601, email-owasp, email-nested-plus), 7 start with a bounded prefix; trim-nested-star belongs through the end-reject half only.

THE MEASURED TRADE (RUN, hand twins): the unconditional required-byte check is not the fix. moment-iso8601 t-trim-match-60k 16,161 -> 452 ns (x0.028), but t-evil-match-60k 2.2 -> 356 ns (x160 worse, the attempt dies at byte 0); email-owasp t-evil-match-60k 14,787 -> 375 ns, but t-trim-match-60k 1.9 -> 360 ns and t-1m 5.5 -> 7,573 ns. A reverse reject does not help email-owasp (both directions are O(n)).

Fix shape (class level; HAND-WORKED, nothing built, no build go): (1) lazy check: keep the attempt, and once it has consumed K bytes and is still live run the declined required-byte or run check over the unread rest; a miss returns NOMATCH (tuning.md 2.29 paragraph 9's answer-identity argument covers it; cost at most attempt(K) plus memchr; K is a cut-over constant, so by the suspect-tuning-constants rule it is derived or measured, not picked). (2) end reject for start-anchored end-pinned patterns: the reverse machine walked from n proves NOMATCH when it dies before position 0 (revend.md 3.1 with the start set narrowed to {0}; covers trim-nested-star, which has no required byte; the attempt route builds no reverse machine today). The two are complementary. Third, secondary: a scan edge on attempt-route self-loops (9.0 -> 6.0 instr/B). A design round on the `one-attempt` row and R2 comes first, with the three cells and email-nested-plus as witnesses. Fix after U3 (owner, 2026-12-09).

## K178 — OPEN (found by the D27 spec-first author of [CHECKERS] U2f, finding F2, 2026-12-06; triaged by lane u2ftri; no plan row: a bug, D203) — `never_matches` reads `no` (no proof) on machines whose only accepts are unreachable, so a never-matching DFA artifact is not recognized empty

Repro (lever, pcrec-harness): `build/pcrec-harness -p rx --features all --harness=product --emit-facts --pattern '(?<=ab)(?<!b)c'` prints `never_matches ... derived no no` and `RX_DFA_SCAN "unanchored"`, while `(?<=a)(?<!a)b`, `ab(?<=cb)`, `(?=ab)ac` print `empty-machine` / `"empty"`. The pattern never matches (libpcre2 agrees) and the artifact answers nomatch at run time; only the fact and the LOCATE row are affected, never an answer (the miss is conservative: `no` means no proof). Default repro of the SAME class, no lever, dfa engine: `a$b`, `$a`, `\Aa\zb`, `a\Zb`, `(?m)a$b` all print `never_matches ... no` and `RX_DFA_SCAN "unanchored"`; `a\b\Bb` and `(?<=a)\b(?<=b)` print `empty-machine`.

CAUSE (two instances, one class). (1) Product: src/ir/dfa.c:3654-3680 builds the start-index column `Dfa.seedcol` as the full cross product (priming row r) x (previous-byte context atom u), a seed state for every cell. A cell whose row says "the last byte was b" (row after `ab`) and whose atom says "the last byte is not b" is infeasible: no subject reaches it. Its seed is the state with `(?<=ab)` true and `(?<!b)` true, from which `c` accepts. In the emitted table (`rx_forward_primed_seed_state`) that is entries `[8],[9],[11]` = state 4, whose `c` step lands on the accepting state; only `[10]` (the feasible cell) is state 0. (2) Default: `a$b` emits `rx_forward_next_state[5] = 9` (accepting), a step on `b` from state 3, which is the EOL-view variant of the state after `a`; a variant is entered only when the next byte is `\n`, so its `b` transition is unreachable. In both, `pcrec_dfa_accepts_nowhere` (src/ir/dfa.c:3864) scans EVERY state and view, reachable or not, and finds the accept.

CLASS: a proof that reads the machine's whole state table where the table is not reachability-closed. The mechanism it breaks is the design's own premise: docs/design/checkers/checkers.md section 3.8, "construction-built machines are reachable by construction, so it is exact on them (READING)", and src/ir/CLAUDE.md's description of the two machine-level empty tests as the shared derivation for the empty LOCATE row and the fact. The READING is false in two ways: the seed column's cross product, and the variant states' off-guard byte transitions.

SIBLING SITES: callers of `pcrec_dfa_accepts_nowhere`: 5 (`git grep -n "pcrec_dfa_accepts_nowhere(" -- src` minus comments: src/facts/kset.c:638, src/gen/emit_dfa.c:4812, :5131, :5133, src/ir/dfa.c:3919); all inherit the miss, the emit_dfa.c ones as a missed static-NOMATCH LOCATE row / a missed "empty" stamp. Readers of `seedcol`: `git grep -l "seedcol\|pcrec_dfa_seed_of" -- src` = 6 files (internal.h, emit_dfa.c, ir/CLAUDE.md, dfa.c, opt/minimize.c, opt/scanedge.c); the infeasible cells also cost states and cap charge (`subset_charge` at dfa.c:3672) on every primed machine, which is F1-adjacent (K177). Default probe: 6 of 8 never-matching default dfa patterns missed (`a$b`, `^a$b`, `$a`, `\Aa\zb`, `a\Zb`, `(?m)a$b`); 2 proved.

Fix shape (class level): make "reachable by construction" TRUE rather than reading the whole table. Cheapest at the class: `pcrec_dfa_accepts_nowhere` becomes `accepts-nowhere-reachable`: a worklist from the live starts (`s0`, `s1u[]`, `s1g[]`, every `seedcol` cell, EOL/end variants entered only on their guard byte) over `tr[]`, the same traversal `pcrec_dfa_reachable` style code at dfa.c:3314 already does for another reader (check it for a reusable walker before writing a second one: house rule against parallel mechanisms). That fixes instance (2) and (1) at once without touching construction, and keeps seeds in the table (the emitted `rx_*_primed_seed_state` bytes do not move, no abi bump). The construction-side alternative for (1) (mark infeasible `(row, atom)` cells dead using `PcrecPrime.tr` + `clsmap` + the atom of each byte class) also shrinks states, but moves emitted tables (abi event) and needs the cell-feasibility test proved; it is the second step, tied to K177's state accounting. Check against the mechanism: the walker needs the variant's guard (an EOL variant is entered only through `d->st[s].eolvar` on `\n`), which dfa.c's own reachability code at 3314 (`DR_BASE` kinds) already encodes; the minimize filter (internal.h:3142) must keep agreeing, since it shares the accept predicate.

FIX (lane k178fix, branch lane/k178fix; docs/dev/lanes/k178fix_report.md): the class-level shape above, at the build. `pcrec_dfa_accepts_nowhere` reads a RUN fact, `Dfa.facts.accepts_nowhere`, which `build_dfa_body` writes on every machine (before any pass rewrites `tr`) from the SAME walk `dist_accepts` uses (`dist_accept_walk`, now parameterized by its read: `dr_dist_read` / `dr_accept_read`, the latter the shared `pcrec_dview_accepts`). The walk's starts are the runs' own: `s0`, `s1g[]`, and only the start-index cells a priming run can select (`seed_cells_live`: row 0 whole, a later row only with the atom of a byte that steps into it). Island machines keep the whole-table form (`table_accepts_nowhere`; the walk steps byte classes only). Minimization is untouched (it shares `pcrec_dview_accepts`, no state count moves). Both instances fixed: the 6 default probes and `(?<=ab)(?<!b)c` under the lever now read `empty-machine`. The live-cell rule also narrows `dist_accepts` and the edge-read population (`pcrec_dfa_edge_views` takes the priming table). Construction-side pruning of infeasible cells (the second step) stays open.

WITNESS (2026-12-13, lane lossread; bench window 12-13, pcrec pin 8ebbb8813, capability@0.4, ratio = pcrec / engine; docs/dev/lanes/lossread_report.md, class C3, suggestion 2): the two worst single ratios in the whole bench sit on this row. `wild-datetime-moment-iso8601` large: re2 x35.692, pcre2-jit x3.725 (all of it on t-trim-match-60k 34,716 ns and t-trim-nearmiss-16k 6,241 ns against re2 56 and 57 ns; 79% of 698,390 instr in the hybrid prefilter's `\s*` self-loop, 11.4 instr/B; the other 17 subjects pcrec is fastest). `wild-validator-email-owasp` large: vectorscan block-som x16.104, jit x6.626 (t-evil-match-60k 23,234 ns against jit 1,475; 10.3 instr/B; `req_byte 64` `@` declined `one-attempt`). Loss mass 9.17 of 58.2, rank 2 by mass/size (score 6.1, size S-M). Unmeasured siblings: trim-nested-star and email-nested-plus have no ratio because the engines erred or gave up. Class-level facts: 10 of 70 capability artifacts stamp `one-attempt`, 3 start with an unbounded repeat. The cut-over K stays a derive-or-measure constant (memory pcrec-suspect-tuning-constants); the end-reject half needs a reverse machine on the attempt route ([OPT-REVEND] R2 declines it today). Not scheduled by lossread: owner ruling stands (fix after U3).

## K180 — FIXED (2026-12-23, branch lane/oldcrash: the refusal is asked of the attempt that ships, `ir_refusals[]` in src/core/compile.c; run_core_tests.sh K180 rows; sabotage S5160; the fixed-string half was K188; docs/dev/lanes/oldcrash_report.md) (review r183 CON-4/PRED-2, 2026-12-06; pre-existing; a bug, D203) — `--emit-ir`'s refusal gives a false reason for any DFA-chosen pattern

REPRO: `build/pcrec --emit-ir --pattern 'abc'` refuses saying the pattern "compiles to the DFA engine because every capture slot it promises is permanently UNSET", which is not why `abc` is a DFA; after K177 a declined pattern is also told it compiles to an engine the real compile no longer ships. One site (compile.c's want_ir refusal). CLASS: a fixed reason string on a branch whose population grew. FIX SHAPE: the refusal reads the compile's own engine and ENGINE_WHY (the reason the real compile states) instead of a fixed string.

FIXED. What was left after K188: the refusal ran BEFORE emission, so a pattern whose DFA is declined for its size (K177's `decline-dfa-size`, which acts after emission) was told it "compiles to the DFA engine" while the compile ships the VM. The refusal now runs on the attempt that ships, and a captures verdict no DFA artifact can have is an internal error instead of the "no capture slots" text. MEASURED over the corpus: `--emit-ir` lists exactly when `RX_ENGINE` is "vm" (6,322 patterns under each of byte and utf8, 0 disagreements; the 22 patterns with embedded code are listed without the grant their compile needs, by design); one witness per `RX_ENGINE_WHY` family in the K180 rows.

## K179 — FIXED (2026-12-06, branch lane/k179fix: src/ir/nfa.c labels the NFA-cap crossing an OVERFLOW arrival, so the existing `sel1-collapse`/`sel1-drop` rows decline it under auto; limits.md §3.3.3¶1; docs/dev/lanes/k179fix_report.md. Found by lane k177fix as a K177 sibling, 2026-12-06; reproduced by the manager; a bug, D203) — the NFA state cap refuses under `--engine=auto` a pattern the VM compiles

REPRO (main 381e8e34c): `build/pcrec -p rx --pattern '(?:(?:(?:(?:(?:(?:a|b){41}){41}){41}){41}){41}){41}'` exits 1 "pattern too large (NFA exceeds 131072 states; raise with --max-nfa-states)"; the same with `--engine=vm` compiles (27,259 B of C).
CLASS: K177's (an auto-route size refusal where the VM would answer). The spec premise is false: limits.md §3.3.3¶1 says `PCREC_MAX_NFA_STATES` and `PCREC_MAX_VM_NODES` "have no fallback engine", but the VM path does not build the capped NFA for this pattern. Rule broken: D158 ("Optimizations never reduce any pattern's ability to complete").
FIX SHAPE (to verify against the mechanism): the NFA-cap crossing under auto becomes a decline to the VM, a row of the same fit_rungs[] table as K177's `decline-dfa-size` (or the OVERFLOW rows' path), with limits.md §3.3.3¶1 corrected; check first which consumers need the NFA on the VM path (prefilter, facts) and whether they decline with it.

## K177 — FIXED (2026-12-06, branch lane/k177fix: the size-cap ladder's `decline-dfa-size` row, limits.md §8.4 rung 4b; docs/dev/lanes/k177fix_report.md. Found by the D27 spec-first author of [CHECKERS] U2f, finding F1, 2026-12-06; triaged by lane u2ftri; no plan row: a bug, D203) — a DFA artifact over the emitted-size caps is REFUSED under `--engine=auto` instead of declining to the VM, for default patterns as well as products

Repro, default build, no lever, no lookaround: `build/pcrec -p rx --engine=auto -o out.c --pattern '[ab]*a[ab]{13}c?d?e?f?'` exits 1, `pattern too large: 1071145 bytes of emitted C source (limit 1000000, ~177 KB .o)`. The same pattern compiles under `--engine=vm` (24,128 B) and under `--engine=auto --max-emit-bytes=2000000` (1,066,843 B DFA). Fewer trailing optionals: `c?d?` 812 KB (ships, with drop-anchored and drop-premul fired), `c?d?e?f?g?h?` 1.33 MB refused. The lever case (pcrec-harness `--harness=product --engine=auto --features all`): `(?<=[^a]{N})a|(?<=[^b]{N})b|(?<=[^c]{N})c|d` is refused for N=22..31 (N=24: 1,452,061 B; N=31: 3,209,831 B), ships at N<=21 (N=20 807 KB, N=21 930 KB, both with drop-anchored/drop-premul), and declines to the VM at N>=32 via "dfa overflowed".

CAUSE: the size-cap ladder has no row that takes an over-cap DFA ARTIFACT to the VM. `fit_rungs[]` (src/core/compile.c:1339-) carries three DFA rows on the SIZE label (drop-landmark-walk, drop-anchored, drop-premul); the only rows that set `dfa_disabled` (`sel1-collapse`, `sel1-drop`, compile.c:1352/1366) are on the OVERFLOW label (a state/element cap), so an artifact under the 32,000-state cap but over the 1,000,000-byte emitted cap falls through to `refuse` (compile.c:3643-3676 labels `size_cap_refused`, `fit_walk` finds no row). docs/spec/limits.md section 3.3.4 paragraph 2 says the prefilter retry "never applies where the DFA is the engine" and section 8.4 lists no DFA-to-VM rung; section 3.3.4 paragraph 2 also says "No pattern that compiles stops compiling because of it", which the DFA artifact case contradicts only if one counts `--engine=vm` as "compiles". So this is a PRE-EXISTING hole, not a lever bug: the lever only reaches it more often (a product multiplies states, checkers.md section 3.7 charges it "to the emitted-size caps" and says an overflow declines under auto, true for the state caps, false for the emitted caps).

CLASS: an auto-route selection outcome that exists for one cap family (state/element: [SEL-1], "Overflow is a RESULT", src/ir/CLAUDE.md) and not for its sibling cap family (emitted bytes), so a pattern one VM can host is refused on the DFA's size. House rule: D158, "Optimizations never reduce any pattern's ability to complete"; the DFA chosen by auto is a selection, not a request (`--engine=dfa` stays do-or-die).

SIBLING SITES: SIZE-label rows in `fit_rungs[]`: `git grep -c "\.on = FIT_L_SIZE" -- src/core/compile.c` = 10, of which 3 are DFA-scoped and none decline the engine. Rows that set `dfa_disabled`: `git grep -n "FIT_DD_SET" -- src/core/compile.c` = 2 rows (both OVERFLOW). Default-reachable witnesses: 3 of the 3 widened `[ab]*a[ab]{13}` shapes probed over 1,000,000 B (`c?d?e?f?`, `c?d?e?f?g?h?`, and the product family under the lever); `[ab]*a[ab]{13}c?d?` (812 KB) is the nearest shipping neighbour. Spec readers of the hole: limits.md sections 3.3.4, 3.12 paragraph 4 and 8.4; checkers.md section 3.7.

Fix shape (class level): one new ladder row `decline-dfa-size`, on `FIT_L_SIZE`, AFTER drop-premul (the DFA's own cheaper rows first), applying when `fit_sel1_eligible(s)` (engine auto, no forced prefilter, no island route) and `!s->dfa_disabled` and the failed attempt's engine was the DFA (the `dfa_was_engine` latch, compile.c:2745), with `.sets = { FIT_DD_SET, FIT_CR_TO_NONE, ... }`, the same cells as `sel1-drop`. Checked against the mechanism it relies on: (a) the emitted size is known exactly where the decline is needed: compile.c:3637-3650 raises the refusal with `size_cap_refused` set, on the default attempt or the size term's final attempt, and the retry loop's one `setjmp` receives it (the [K53-SELRETRY] shape); (b) the decline path exists and works at that point: `dfa_disabled` is exactly what the OVERFLOW rows set and the N>=32 lever case already takes it, the product lowering to its VM column; (c) the attempt bound: the row adds one retry, so `COMPILE_MAX_ATTEMPTS` (compile.c:716) and `fit_tables_selfcheck` move by one; (d) the VM artifact may itself exceed the cap, then the ordinary VM rungs apply and `refuse` stands. Not a new cap, not a new limit row (checkers.md section 3.7's "no new rung (H-LADDER not fired)" wording needs the one rung named; the H-LADDER trigger must be re-read before the row lands). Spec: limits.md sections 3.3.4 and 8.4 gain the row and its stamp (`ENGINE_SEL`) in the same change (D80). Because it adds a rung it needs the REACH_ONLY sabotage-matrix run (BOILERPLATE) and an abi/stamp decision.

## K176 — FIXED (2026-12-04, branch lane/u2e2b2fix; found by review 2026-12-04 r171 u2e2b2, ANSWERS-1, under ASan+UBSan; filed by lane u2e2b2fix per the manager's ruling 2; no plan row: a bug, D203) — a reverse walk entered on a DEAD start state steps from the dead sentinel (an out-of-bounds read in emitted code)

Repro (lever-only; `--harness=product --harness=product-emit --engine=dfa --features all`, pcrec-harness): `x*(?!ab)` on `xab`, `_search` from 0, SEGVs (rc 139; UBSan "load of address ... insufficient space for an object of type 'const short'" at `rx_reverse_step`) on lane/u2e2b2 881a817fa: its primed reverse column `rx_reverse_primed_seed_state[12] = {0,0,0,0, 0,0,0,0, -1,-1,-1,-1}` has a dead row (the refuting `ab` ahead), nothing after the initializer tests it, and the loop reads `view[row(-1)]` / steps `transitions[-4 + cl]`. The BASE sibling, pre-existing on 8ba158a7a: `x*(?=ab)` on `ab` reads `rx_reverse_end_view[(unsigned)-1]` through the `e == n` arm, `... : -1` (the reverse `s0` is dead: no byte right of the end, and the lookahead needs two). Population (r171's, re-run by this lane under ASan+UBSan, every subject of length 0..7 over each pattern's alphabet, `_search` and `_match` from every start and find-all): 26 lookahead hosts (16 reverse-primed + 10 negative/bounded); BASE 8ba158a7a 7 crashing (`x*(?=ab)`, `[ab]*(?=ab)`, `[ab]+(?=ab)`, `x+(?=ab)`, `[ax]+(?=ab)`, `x*(?=a{3}b)`, `\w+(?=\d{3})`), the subject adding six negative hosts (`x*(?!ab)`, `x*(?!a{3}b)`, `[ab]*(?!ab)`, `x+(?!ab)`, `[ax]*(?!ab)`, `x*(?!a|bc)`, r171's pass); the fixed tree 0 of 26.

Default reachability: ASKED PER ARTIFACT since lane u2e2b2abi2. Closure r171b found the first fix's test on default DFA lookahead artifacts (`a*(?=b)`, `\w+(?=\W)`: 14 patterns in the lookaround set, 14 in the unique set), where `dfa_entry_can_be_dead` holds (the reverse seed table has dead cells) though no default subject took the entry (0 in the exhaustive length-6 ASan run); it cost +65,499 instructions:u (+2.8%, one per reverse byte, a gcc register-allocation effect of the early return) on `\b(?<![aeiou])\w+(?=[aeiou])` over 65.5 KB (u2e2b2abi_report.md "Cost spot"). RECOVER now asks `dfa_seeded_entry_can_be_dead(forward, reverse)`: a dead seed cell is an entry only where some forward state accepts in a context that reads that cell (`accw_cell` at the byte's class; `acc_cell` for the `e == n` arm's `s0`; every row of a primed column). On those 28 rows the forward accept already reads the lookahead, so no dead cell is reachable and the line is gone: the artifacts are the pre-K176 text again (default artifacts byte-identical to the base 5fba6db1c; abi unchanged at 113, the 114 bump withdrawn by lane u2e2b2abi3) and the cost row is back to base (2,350,875 vs 2,350,874). Where the forward accept does not read the lookahead (the product levers, K176's hosts) the test stays; the refusal of a dead-capable form with no statement is unchanged. Checks: run_product_emit.sh's DEADCOST rows (four default artifacts must not carry the line) beside its DEADSTART cells; sabotages S4080 (only row 0 of a primed column asked: 6 DEADSTART cells red) and S4081 (RECOVER names no seeder: 4 DEADCOST rows red); lane u2e2b2abi2's report.

CLASS: a walk entered on a state its loop cannot read. The house mechanism is `DfaDir.dead_entry`, "the statement a walk ENTERED AT THE DEAD STATE takes", emitted after the initializer wherever `dfa_entry_can_be_dead` says the initializer can write the dead state. The two BACKWARD directions (`dfa_dir_reverse`, `dfa_dir_landmark`) carried NULL on the premise "the forward pass's accept read the same right-hand context, so the reverse entry is live", and `emit_scan_loop` silently skipped the test on a NULL statement. The premise is false whenever the forward accept is not the reverse seed's own fact: under a lookahead before (c) the forward accept ignores the lookahead (the subject's primed column, and BASE's dead `s0` at `e == n`). Sibling count (`grep -n "^static const DfaDir dfa_dir_" src/gen/emit_dfa.c`: 5 directions; NULL `dead_entry`: 2, reverse and landmark; their walks by `grep -n "emit_reverse_block(c\|rev->dead = " src/gen/emit_dfa.c`: 5 sites): RECOVER (`unanch_scan`, all four callers: the composite, rev-end's relocate, the landmark walk's relocate, the RECOVER-reverse search) passed NULL, the K176 site; rev-end's seeds walk (`continue;`), the landmark walk (`{ landmark_position++; continue; }`), rev-end's one-seed and tagged walks (`rev->dead = "break;"`) already named one. The forward, anchored and verify directions have their own (`return 0;`, `return -1;`, `break;`).

THE CONTRACT (derived): the reverse pass finds the START of a match whose END is known. A dead start is the machine saying no match ends there: no start for this end, which is exactly the answer of a walk that records no start. So a dead entry takes the caller's NO-START exit, and RECOVER's is `return 0;`, the same statement as its `match_start_position == -1` line (one string, both readers). Measured on the fixed tree with a marked copy (the dead-entry statement also writes a marker): 49 dead-entry cells over five hosts, every one a libpcre2 MATCH; the walk's nomatch is wrong there and memory-safe. That is (c)'s (r171 ANSWERS-N1): the forward accept value is what makes the end real, and once it is built RECOVER's dead entry should be unreachable on these hosts; (c)'s commit owes that check (checkers.md gate item 7, r171 CHECKS-4).

FIXED 2026-12-04 (lane u2e2b2fix, src/gen/emit_dfa.c; abi unchanged at 113: closure r171b's first form put the RECOVER dead-start line on 28 default DFA lookahead rows (a provisional 113 -> 114 bump, lane u2e2b2abi, withdrawn by lane u2e2b2abi3); lane u2e2b2abi2 emits the line only where the precise fact `dfa_seeded_entry_can_be_dead` holds, so default artifacts are byte-identical to the pre-K176 base): `emit_reverse_block`'s `dead_skip` is REQUIRED (RECOVER passes its no-start exit); `emit_scan_loop` refuses, as an internal error, any form that can be entered dead and names no statement (every direction, so a new backward walk cannot reopen the class silently); the `DfaDir.dead_entry` comment states the backward rule. Checks: tests/lookaround/run_product_emit.sh's DEADSTART cells (nine hosts, `_search` under ASan+UBSan and a marked copy that must take the dead entry); sabotage S4063 (the dead test skipped on the reverse direction: red, 9 cells). checkers.md "(a) PRIME" carries the corrected sentence.

SINCE (c) (2026-12-04, lane u2e2b3c; review r171c NOTE-1): RECOVER's walk is seeded at the DECODED end (`1 + adist` in the accept cell, the forward scan's decode), where the exact forward machine proved a match ends, so the exact reverse machine has a live start there: the dead entry is UNREACHABLE on every route (c) opens, and the test stays as conservative memory safety wherever the fact keeps it. The fact gained a `dist` row (a cell above 1 seeds on a byte no view of the accept read: every reverse class is asked). Its `e == n` clause (`end && rd->s0 < 0`) and constant-seed clause (`rd->s0 < 0 && any`) have NO WITNESS and are unreachable by the same argument: each needs a forward accept with no match ending at its decoded end (`end` counts only `adist == 0` cells since (c)). Measured: plants turning each clause off (u2e2b3c V4, V5) emit byte-identical artifacts and facts over 1,719 lever compiles (the lookaround population plus the 26 DEADSTART hosts, scratch lookplus.q.tsv; 57 refused by both). They are kept as the fact's never-narrower bound, not as checked behaviour. DEADSTART's nine cells now assert the test is CARRIED, NEVER TAKEN (a marked copy must not print), and answer libpcre2's span under ASan+UBSan; S4063/S4080 are caught by the carried-test check, S4081 by DEADCOST.

## K175 — FIXED (2026-12-04, branch lane/rxtcomp; found by review 2026-12-04 r166 k172fix, CORRECT-1; owner ruling rxt-compound-same "go"; no plan row: a bug, D203) — an .rxt compile never makes the compound split `--pattern` makes for the same pattern and options

Repro: `printf 'target rx = t\npattern ^ab|c$\nname t\n' > t.rxt; build/pcrec-harness --features all -o x.c t.rxt` stamps `RX_COMPOUND "none"` (and `RX_DFA_SCAN "attempt"`); `build/pcrec -p rx --features all --pattern '^ab|c$'` stamps `"split"` (`RX_DFA_SCAN "compound"`). Likewise `^\s+|\s+$`. Owner, 2026-12-04: "why would the source of the pattern affect the choices used to build it? ... I'd expect the compound breakdown, if any, to be based on the pattern itself, not where it was written."

CLASS: a compile decision keyed on the ENTRY POINT (which argument the caller passed) rather than on the fact it exists to guard (the tree is composed). `compile_driver` initialised the compound state `COMP_OFF` when `defs || compose` was non-NULL, and `pcrec_compile_defs` (every `.rxt` target) always passes both. The guard's real fact is "the composer bound a definition into this tree, so a part compile of the pattern text cannot reproduce it" (`Ctx.ndefwraps`). Siblings: the other conditions in that initialiser (`part_role`/`req`, `ir_out`) key on what the compile is FOR, not where the pattern came from; by survey (400 corpus patterns, then 300 compound/assertions patterns, each compiled as `--pattern` and as a one-target `.rxt` under `--features all`) the ONLY stamp or byte class that differed was the compound's family (`RX_COMPOUND`, `RX_END_WINDOW`, `RX_DFA_SCAN`, and the text behind them). No other compile decision differs between the two entries.

FIXED 2026-12-04 (lanes rxtcomp and rxtcomp2, abi 112 -> 113): the initialiser no longer reads `defs`/`compose`, and nothing replaces it. Review r169 (F1) corrected the first fix's reason: a composed target stayed `"none"` NOT because call-bearing trees are declined (a call over a spliceable definition routes the DFA and the inline DEFINE spelling splits), but because each part compile re-parsed the target's bare text with no definition set, failed, and the row declined silently. Now `part_compile` hands each part the parent's definition set and composer (`walk_part` passes `cx->defs`/`cx->compose`, one record, no copy), so `^(?&d)|c$` with `define d = ab` decides the split as the inline spelling does, and a part compile that fails is the named decline A1b (conjunct of `split_conj[]`), never read as A2. No intended difference remains; a file with definitions the pattern never names does not decline. Spec: `match_api.md` §3.7¶4. Witness: tests/compound/run_shell_checks.sh section (6). Plant S3984 (the old gate; S3985/S3986, a replacement-gate pair, were dropped as the gate was found redundant).

## K174 — FIXED (2026-12-04, branch lane/u2e2b1; found by lane u2e2design 2026-12-04, E-5 of checkers.md's U2e-2 section; both causes by review 2026-12-04 r167 u2e2, CHECKS-4b/CHECKS-5; filed by lane u2e2rev per the manager's ruling dist-fact-fail; no plan row: a bug, D203) — product_check's facts line FAILs `dist_accepts` outside the pinned population, for two different reasons (dist-fact-fail)

CLASS: a machine FACT and its behavioural control disagree, and the two disagreements have different owners. The fact `dist_accepts` (src/ir/dfa.c, the U2c-3 machine-fact record after the build) is "some state, some atom view, `adist != 0`", with no accept conjunct and no reachability; its control (tests/core/product_check.c, the facts block: `dist_accepts <=> a reached accept read a nonzero adist`, `hits`) reads only accepts that its generated subjects reach. **Cause (1), the FACT over-approximates (graph-reachable, run-unreachable):** `ab(?=cd)$|abcd`: the only nonzero-adist view is search state 8 (accept, adist 2), reached only as 2 -c-> 6 -d-> 8, and state 2 is reached only as state 4's EOL VIEW; an EOL view is taken only at position n-1 when `subject[n-1] == '\n'` and is then stepped by that `\n`, so 2's `c` edge is dead in every run (r167 CHECKS-5, by machine dump). A plain reachability over `tr` plus the `eolvar`/`endvar` edges still reaches 8, so only a VIEW-AWARE reachability (an EOL view steps only on `\n`; an END view never steps) makes the fact false here. **Cause (2), the CONTROL under-samples (the fact is true):** `x(?=y{300})`: state 301 accepts, is reachable, adist 300, but product_check's subjects never reach 301 bytes, so `hits` is 0 (r167 CHECKS-4b; the emitted artifact, spliced, answers `x`+y^300 -> `0 1` only through that cell). House rule broken: docs/dev/learnings.md §3 (a control must be able to observe what it controls: here the control's population is bounded by its subject length and nobody states the bound). Siblings: the facts block compares three facts the same way (`primed <=> differ`, `resolves <=> AST`, `dist_accepts <=> hits`; `git grep -n 'pcrec_dfa_dist_accepts\|DFACT_DIST_ACCEPTS' -- src` = 4 lines: the accessor, its declaration, `decline_rows[]`' fact switch, and the definition's loop); `primed` has the same sampling bound (`differ` reads the pool to maxlen and says so in its comment), `resolves` is compared to the AST and cannot under-sample. Answer-free today: no emitter reads `dist_accepts` (U2e-2's (c) is the first, design only), and `cover-accept` (the one decline reading it) only declines more on an over-approximation.
**Repro:** product_check built from tests/core/product_check.c against libpcrec.a at 300be5e28 (`gcc -O1 -g -std=gnu11 -Wall -Wextra -Werror -Ilib -Isrc -o product_check tests/core/product_check.c -ldl build/libpcrec.a`): `product_check 'ab(?=cd)$|abcd' abcd` -> `FAIL: ab(?=cd)$|abcd: facts: search: primed 0 (answers moved by the column: 0), resolves 1 (AST 1), dist_accepts 1 (nonzero adist reads 0)`, `12 passed, 1 failed`; `product_check 'x(?=y{300})' xy` -> the same FAIL line for `x(?=y{300})`, `1 passed, 1 failed`. Also seen (lane u2e2design): `product_check 'x(?=ab)$|x(?=a)' xab`. Reproduced by lane u2e2rev, 2026-12-04.
Fix shape (class level): the two causes take different halves, and both are needed. (1) The fact reads only ACCEPTING views that a RUN can reach: one view-aware reachability pass (an EOL view is entered only at n-1 on `\n` and steps only on `\n`; an END view never steps), computed once where the fact record is (dfa.c), so `dist_accepts` means "some run-reachable accepting view has `adist != 0`"; answer-free (it only selects a value kind / declines less). (2) The control states its bound: the facts line compares `dist_accepts` only where the pool reaches the accept it would read (e.g. require `hits > 0` OR every nonzero-adist accepting state's shortest witness longer than the pool's maxlen, reported as a NOTE with the length), and `x(?=y{300})` joins the case list with a subject of 301 bytes. Both shapes join product_check's case list as pins. checkers.md's U2e-2 section makes this the build lane's FIRST binding check (dist-fact-fail, RULED r167). Not fixed here.

FIXED 2026-12-04 (lane u2e2b1, branch lane/u2e2b1), both halves. (1) src/ir/dfa.c `dist_accept_reachable`: `dist_accepts` is "some RUN-reachable accepting VIEW has `adist != 0`", one view-aware reachability at the fact record (forward: an EOL view steps only on the newline into the END position, an END view never steps; reverse: the walk starts in the END view, steps from each position's view and may take the RESOLVE twin; every column seed is a start); `ab(?=cd)$|abcd` reads 0 on every machine. Answer-free (only `cover-accept` reads it, and only declines less), default byte-identical (product builds only). (2) tests/core/product_check.c states its sampling bound for BOTH sampled facts (r168b F4: `primed` had the same class, `(?<=a{300})c+`): the unsafe direction (evidence without the fact) stays a FAIL; a fact with no evidence is a counted NOTE naming its shortest witness against the pool's longest subject (`dist_accepts` only when the witness is longer than the pool; `primed` also where the pool reaches the row, because the column fact over-approximates the answers: `ab(?=cd)$|abcd`'s reverse column differs only where no answer can tell, a NOTE); and a case may carry one EXTRA subject (`extras[]`): `x(?=y{300})` runs x y^300 and observes `dist_accepts` 1. Both shapes are pinned cases (product_check 746/71, collide 726/71).

## K173 — FIXED (2026-12-04, branch lane/k172fix; found by the manager running `scripts/cloudrun --suite`; no plan row: a bug, D203) — `tests/ci/cloud_kinds.sh suite-kinds` printed the kinds and exited 1

CLASS: a shell loop whose LAST statement is a bare `[ ... ] && echo` test, so the subcommand's exit status is the test's on the last row (growth, suite=0), and `scripts/cloudrun --suite` died "cannot read the kinds table". Siblings: `grep -n 'done *;;\|done$' tests/ci/cloud_kinds.sh` finds 2 loops (`cmd_shards`' counting loop is followed by an echo; `suite-kinds`): 1 defective, now `if ... fi; done; exit 0`; every other subcommand ends in an explicit status (`exit 0/2`, `die`, or an echo). Witness: tests/ci/cloud_kinds.test (rc 0 on the real table, and on a planted table whose last row is not a suite kind); both red on the old script.

## K172 — FIXED (2026-12-04, branch lane/k172fix; was OPEN: found by review 2026-12-04 r164 u2ecode, CONTRACT-3 (R-10), by measurement; filed by lane u2efix per the manager's ruling; no plan row: a bug, D203) — .rxt compiles silently drop 7 of the 8 harness levers

CLASS: a test-only lever that is silently INERT on one input form: `build/pcrec-harness --harness=X FILE.rxt` compiles the file WITHOUT the lever, exit 0, no diagnostic, while the same lever on `--pattern` takes effect. The `.rxt` compile in cli/main.c (`pcrec_compile_defs`, beside the comment "the lever reaches a file's compile as it reaches `--pattern`'s (span_arms §3.7)") passes `&tin`, which carries `.harness`, only when `ndecl || nh || topt.allow_code || cli->harness.walk_arms`; otherwise it passes NULL, so `cx->emit_in` is NULL and every lever read through `emit_in->harness` reads nothing. House rule broken: one gate per fact (the gate names ONE lever by hand; the other members of `PcrecHarnessOptions` are dropped by omission). Siblings, recounted here: `PcrecHarnessOptions` (src/core/internal.h) has 10 members (`compound_off`, `arm_reach`, `kit_proof`, `run_tie_left`, `no_min_width`, `mfind`, `product`, `span_head`, `walk_arms`, `measures`); the gate names 1 (`walk_arms`), so 9 are dropped the same way (the review counted 7 of 8 at its freeze; `grep -oE 'harness(\.|->)[a-z_]+' src` lists the readers). No shipped check drives a lever through a `.rxt` today (run_axes' INTERNAL_ARMS and run_lookaround_diff.sh's LOOK_FLAGS compile with `--pattern`), so no check is vacuous by this yet; the defect is the silent inertness and the false comment.
**Repro:** `printf 'target rx = lb\npattern (?<=ab)x\nname lb\n' > a.rxt; build/pcrec-harness --harness=product --features all -o on.c a.rxt` writes `#define RX_ENGINE_WHY "(\?<=...) at pattern offset 0"` (the lever-off reason); `build/pcrec-harness --harness=product --features all -p rx -o p.c --pattern '(?<=ab)x'` writes `"a lookaround hosted as a checker product (its emitter is not built) at pattern offset 0"`. Reproduced by lane u2efix on lane/u2efix, 2026-12-04.
Fix shape (class level): pass `&tin` whenever ANY harness member is set (one predicate over `PcrecHarnessOptions`, e.g. a `pcrec_harness_any(&cli->harness)` beside the struct, so a new lever joins by existing), or always under `PCREC_HARNESS`; delete the hand list; a `.rxt`-driven lever row in a harness check (one lever per field, or a table walk) as the control. A separate small lane after the U2 stack lands (the manager's ruling on r164 R-10); not fixed here.

FIXED 2026-12-04 (lane k172fix, branch lane/k172fix; review r166 fixes: lane k172fix2). CLASS: a record handed on by a hand-named field list where the fact is "the caller's whole record". TWO sites, counted by `git grep -n '\.harness = ' -- src cli` plus the hand-copied field (`PcrecMeasInherit.walk_arms`): (1) the `.rxt` gate in cli/main.c, now `harness_any` (beside `CliState`: the whole `PcrecHarnessOptions` compared with a zero record, so a member added later joins by existing; the `--pattern` path already hands the whole record on, `pcrec_harness_compile(.., hopt, ..)`); (2) src/core/compound.c's part compiles (`part_compile` built the emit input with `.harness = NULL` and the walk forwarded `walk_arms` alone through `PcrecMeasInherit`), now handed the caller's whole record (`walk_part` passes `emit_in->harness`; the `walk_arms` field of `PcrecMeasInherit` is deleted, `pf_derive_req_walk` reads the one record; no lever = byte-identical). Siblings after the fix: 0 hand lists (the other `.harness =` sites hand the record on whole). Witness: tests/compound/run_shell_checks.sh (5), 9 rows, each with a control that the lever moves the `--pattern` artifact and a cmp of the `.rxt` artifact to `--pattern`'s (`.name` normalised), every output deleted before its compile, rc 0 required. K172 WITNESSES: 6 of the 9 rows (arm-reach, no-min-width, mfind, product, run-tie-left, span-head=8 with `[0-9a-f]{32}` and `--features assertions,classes`) go red on the pre-fix gate shape; the three `restore=` rows are walk_arms guards (the one lever the old gate honoured). (5b): `--harness=arm-reach` on the split compound `^\s+|\s+$` must stamp a reach counter for each part (`__f`, `__q`); red with the part compile's harness NULL again. Plants S3974 (gate reads walk_arms only: the old drop), S3975 (a two-lever hand list), S3976 (part compile handed NULL). NOT byte-witnessed: kit-proof (changes no byte by design), measures= (a trace-build channel only), no-compound (a `.rxt` compile never admits a compound, `RX_COMPOUND "none"` where `--pattern` stamps `"split"`, before and after: not observable on that path; a `.rxt` compound is out of K172's scope, manager 2026-12-04).

## K171 — FIXED (2026-12-23, lane oldchecks; found by lane vlbfix4 2026-12-02, cloud mech run 46935469692 shards 2, 13, 19; filed by lane vlbtidy per the manager) — the mech matrix's HARNESS arm had no clean-tree baseline, so on a red base tree an expected-UNDETECTED row read NOW DETECTED

CLASS: a check that scores on an ABSOLUTE failure count where its control (the clean tree) is not run, so a red base is indistinguishable from detection (docs/dev/learnings.md §3: a control must be measured, not assumed). The `encoding` arm already has its baseline (`ENCODING_BASELINE_FAIL`, tests/mech/run_sabotage_matrix.sh:1189-1199, chkgaps 2026-09-25); the harness arm does not. Siblings: 410 rows carry `SAB_SUITES` naming `harness` (`grep -l 'SAB_SUITES=.*harness' tests/mech/sabotages/*.sh | wc -l`), 10 of them expected UNDETECTED (the ones a red base mislabels as NOW DETECTED; the others merely over-report an already-detected row). Observed: S151, S152, S219 read NOW DETECTED on a base tree carrying one stale perr case (`inlookaround_self.rxt:50`; `corpus:1fail/2128pass` over tests/recursion, `1fail/117924pass` for S219); planted by hand on a green tree they fail 0 (docs/dev/lanes/vlbfix4_report.md item 4).
**Repro:** run the matrix on any tree whose `test-corpus` has one failing case: `bash tests/mech/run_sabotage_matrix.sh S151` prints `NOW DETECTED ... ***UNEXPECTED***` although the plant changes nothing.
Fix shape (class level): give the harness arm the encoding arm's mechanism, once per matrix run: run the harness target on the clean tree, record the failing CASE KEYS, and score a plant DETECTED only when it fails a key the clean tree does not (a count subtraction would let a plant mask a base failure and add another). One home for the baseline (shared with the encoding arm's cache) so a third arm does not grow a third copy. Not fixed here (R-3).

**Fixed:** tests/mech/run_sabotage_matrix.sh. A plant is detected on the `harness` arm only by a failing case key (`file:line`, or `file:lost`) the clean tree does not fail, on one clean run of the row's whole target, cached by target and flags through the one `clean_baseline` (review r314 F1: a per-file clean run called an included file's new failure an old one). A comparison self-test runs at every matrix start. Evidence: docs/dev/lanes/oldchecks_report.md. Every other arm got the same control on the same day (K225, docs/dev/lanes/armbase_report.md).

## K170 — FIXED (lane toolrows, 2026-12-22: fix shape (a), one note in studies/, docs/design/endmark/ and docs/design/startset/ CLAUDE.md; no probe re-ported; the grep below finds a 14th file today, docs/design/checkers/checkers_model/span/r266/proto_span.c, which is NOT stale: it compiles with `-DSPAN_FLAGS=0` and `-I` of the tree root) (found by review 2026-12-03 r156 vlbmerge's follow-up, lane vlbtidy, by compile attempt; filed by lane vlbtidy per the manager; no plan row: a bug, D203) — the study and design probes that include `core/internal.h` no longer compile against the tree

CLASS: out-of-tree measurement programs linked to compiler INTERNALS (`#include "core/internal.h"`, `pcrec_build_nfa`, `pcrec_build_min_dfa`, `Ctx` fields) that no gate builds, so every internal signature change breaks them silently; studies/CLAUDE.md says studies are "never built or tested by pcrec's make" (by design), so the house rule is not broken, the loss is that their READMEs and recorded figures read as re-runnable. Named instances (compile attempt `gcc -std=gnu11 -Ilib -Isrc -c FILE` in scratch, 2026-12-03, at c221eec49): studies/lim2_census/lim2_census.c, studies/n1budget/n1_measure.c, studies/lim2_m1/lim2_m1.c, studies/lim2_m2/lim2_m2.c and docs/design/endmark/b3cost_probe.c fail on `Ctx.first_vmonly_pos` (gone), `pcrec_build_nfa` (5 args, takes 6), `nfa_has_bot`/`nfa_wrap_unanchored` (now `pcrec_`-prefixed), `pcrec_build_min_dfa` (5 args) and `UPC_N`. Siblings: `git grep -ln '#include "core/internal.h"' -- studies docs/design tools` finds 13 `.c` probes; ALL 13 fail to compile today (the five above plus docs/design/endmark/{b3meas/probe.c, b3rev/b3rev_probe.c, tail_probe.c}, docs/design/startset/{fs_probe.c, edge/fsp.c, rev2/fs_probe_plant.c}, studies/linktest_probe/pcre2_check_linked.c, studies/pf_know/segprobe.c).
**Repro:** `gcc -std=gnu11 -w -Ilib -Isrc -c studies/lim2_m1/lim2_m1.c -o /dev/null`.
Fix shape (class level): a probe is a RECORD of a measurement at a revision, and the tree gives its reader no signal of which. Either (a) each such directory's CLAUDE.md/README names "built against REV; re-port to re-run" (the measurement figures stay valid for that rev), or (b) the probes the plan still re-runs move to an opt-in compile-only target (the `make strict`/`lint` shape: separate output tree, writes nothing under build/) and the rest are marked frozen. (a) first: the harness-minimal rule says build the least; (b) only for a probe a plan row names as re-run. Not fixed here.

## K168 — CLOSED as a STATED DIVERGENCE (ruled 2026-12-23, main; lane lbtrim; no code change; found by review 2026-12-02 r146 vlbcode, CONTRACT-5, by measurement; filed by lane vlbfix per the manager's ruling; no plan row: a bug, D203; [VLOOKBEHIND] closed 2026-12-21) — `rx_VALID_LB` counts a lookbehind held in a `(?(DEFINE)...)` body inside another lookbehind; libpcre2's MAXLOOKBEHIND does not

CLASS: the LB fold does not apply libpcre2's DEFINE-in-lookbehind skip (the same skip pattern_language.md §9¶2 describes for refusals, U26). PRE-EXISTING at stage 1 for reference-free patterns; stage 2 extends it to reference lookbehinds, which stage 1 refused. Siblings: every LB reader (the `-futf-check` validity window, the startpos back-reads). Gate 3 compares VALID_LB with MAXLOOKBEHIND but holds no cell of this shape.
**Repro** (lane vlbfix tree, 2026-12-02; libpcre2 10.46 via docs/design/eng_brep_measurements/probes/pcre2_ctypes.py `max_lookbehind()`):
- `build/pcrec --features all -p rx -o o.c --pattern '(?<=a(?(DEFINE)(?<=bcd)))x'` then `grep rx_VALID_LB o.c`: 3; libpcre2: 1.
- `(ab|b)(?<=\1a(?(DEFINE)(?<=\g{1}bc)))x`: pcrec 4, libpcre2 3 (new with stage 2).
- Observable (critic-measured): under `-e utf8 -futf-check`, `rx_search("\xff\xffax", 4, 3, caps)` on the first pattern gives PCREC_ERR_UTF; libpcre2 (PCRE2_UTF) from 3 matches (3,4). A top-level `(?(DEFINE)(?<=bcd))x` agrees (3 vs 3).
Fix shape: skip a DEFINE-held lookbehind inside a lookbehind in the LB fold (or state the divergence); add a gate-3 EXTRA cell. match_api.md §9.4¶2 ("dead code (a `(?(DEFINE)…)` body) counts") is corrected WITH this fix, not before (manager, r146).
**Closed (2026-12-23): pcrec keeps its count.** libpcre2's skip is U26, a bug we reported and upstream labelled one, and the rule is to be compatible unless PCRE2 is wrong (D26 addendum): every lookbehind as written counts, dead code included (match_api.md §9.4¶2; the "Fix shape" above was not taken). Measured on 10.46 over 47,180 generated patterns (tests/lookaround/lb_count_check.py, opt-in): 4,117 differ, pcrec the larger by 1 to 3 characters on each, every one a lookbehind in a DEFINE body in another lookbehind's text; pcrec's LB is never the smaller.

## K169 — OPEN (leg B FIXED, lane toolrows, 2026-12-22: tests/rxtsource/esc_decode.py writes the byte; C1 asks the decoder directly. tests/harness/verify_rxt.py is OPEN: see the addendum) (found by lane vlbbuild 2026-12-01, test-rxtsource C1; filed by lane vlbfix per review r146's rulings; no plan row: a bug, D203; [VLOOKBEHIND] closed 2026-12-21) — the harness's own `pattern-esc` decoders read a `\xHH` byte >= 0x80 as a latin-1 CHARACTER and re-encode it in UTF-8

CLASS: a test-side decoder of the `.rxt` escape table that works in characters where the format means bytes (docs/spec/rxt_format.md §1.5¶3, `\xHH` is one byte). Two sites, both `chr(int(HH, 16))` into a str: tests/rxtsource/esc_decode.py `decode_quoted` (C1's leg-B projection) and tests/harness/verify_rxt.py `parse_quoted` (the python-oracle leg). pcrec's own decoder (`--list-source`, rxt_source.c) is right. LATENT: no corpus file carries a `pattern-esc` high byte today (lane vlbbuild rewrote its 7 as raw UTF-8 `pattern` lines with the same bytes).
**Repro** (lane vlbfix tree, 2026-12-02): a file `k169.rxt` holding `pattern-esc "\xc3\xa9a"` and `m "\xc3\xa9a" 0 3`; `printf '%s\t1\n' k169.rxt > keys; bash tests/harness/run.sh --dump k169.rxt | grep '^block' | python3 -I tests/rxtsource/esc_decode.py keys | cut -f6 | od -An -tx1` prints `c3 83 c2 a9 61` (Ã©a); `build/pcrec --list-source k169.rxt | grep '^pattern' | cut -f5 | od -An -tx1` prints `c3 a9 61` (éa). verify_rxt.py's `parse_quoted('"\\xc3\\xa9a"')` returns `'Ã©a'`.
Fix shape: decode `\xHH` to a byte (bytes/surrogateescape end to end) in both decoders; then a `pattern-esc` high-byte cell can return to the corpus.
**Addendum (review r285 TOOL-8, 2026-12-22): verify_rxt.py still mixes characters and bytes.** Its pattern and subject agree only when BOTH are escaped or both are ASCII: the file is read as UTF-8 with surrogateescape, while `\xHH` becomes a latin-1 character. Three byte-mode cells that FAIL (loudly) in `python3 tests/harness/verify_rxt.py`: `pattern éa` with `m "\xc3\xa9a" 0 3`; `pattern éa` with a raw `éa` subject and span 0 3 (it finds (0,2)); `pattern-esc "\xc3\xa9a"` with a raw `éa` subject. Siblings, not drilled: nine more test-side `chr(int(.., 16))` decoders under tests/ (callouts, findall, lookaround x2, partlayout, quoting, recursion x2, vars).

## K167 — OPEN (found by lane vlbbuild 2026-12-01, by measurement; filed by the manager; no plan row: a bug, D203; [VLOOKBEHIND] closed 2026-12-21; class and times re-cut by lane vlbfix 2026-12-02 per review r146 COMPLEXITY-1) — the long zero-width doubling chains stage 2 accepts emit 2.3-9.3 MB of C, refused by the default emit-size cap

CLASS (re-cut, measured by review r146's complexity critic): the PRE-EXISTING LINEAR size of VM emission per capture group (about 440 B) and per backreference (about 715 B), not a lookbehind cost. BASE (stage 1) emits the same bytes for the lookbehind-free twin (`x` in place of `(?<=\k)x`: S(2000) 2,304,630 B against 2,306,550 B with the lookbehind); the lookbehind adds about 1.9 KB. `()(\1\1)(\2\2)...(?<=\k)x` at k = 2000 passes the lookbehind check (lb-budget side A, owner 2026-12-01) and the default emit-size cap refuses it cleanly ("pattern too large"), as pattern_language.md §7.4¶5 states. With the caps raised, gcc -O1 builds S(2000) in 19.86 s and D(2000) in 51 s (the earlier "300 s" figure was wrong); only D(5000) plausibly passes 300 s. Built, the matcher gives up with PCREC_ERR_FRAMES on every subject, with or without the lookbehind (r146 CONTRACT-1; §7.4¶5). The held cells stay held (D45's 10 s budget; R-3): tests/known_fail/vlb2_chain_emit_size.rxt. Whether a K entry is owed at all for a linear size the cap refuses cleanly is the manager's call (r146). Fix shape: an emitted form for a chain of groups and references whose size is not linear in the unrolled chain (a loop over the doubling, or a shared per-reference routine), measured against the emit cap; with it (r146 PINS-1) split the known_fail file per cell, so one failing block does not hide the others, and add a live mid-size answer cell (D(200) or S(300) agree with libpcre2). Evidence: docs/dev/lanes/vlbbuild_report.md; docs/dev/reviews/2026-12-02-r146-vlbcode.md (COMPLEXITY-1, CONTRACT-1, PINS-1).

## K166 — FIXED (2026-12-21, lane lmspine, by K150's fix; measured by lane slowuni, 2026-12-24; found by review 2026-12-01 r129 graphform2, P1 / COMPLEXITY-5, by measurement; filed by the manager; no plan row: a bug, D203) — today's DFA attempt spends quadratic, uncharged memory on many multi-character lookarounds before the emit-size refusal

CLASS: an uncharged per-state store (a sibling of K7's budget and of K165 / [REFUSE-EARLY]: work done before a size refusal). Fix shape: charge the store to an existing cap, or bound it before the attempt. Seen by [CHECKERS] U2's RSS pin. Repro and numbers: docs/dev/reviews/2026-12-01-r129-graphform2/COMPLEXITY.md; docs/design/checkers/checkers.md §3.11.

**The cause was not the DFA attempt (lane slowuni, 2026-12-24).** It was K150's: the landmark walk copied the pattern's prefix once per candidate. `(?:ab(?<=ab))` written K times, default engine, peak memory at K = 500 / 1,000 / 2,000: 242 / 843 / 3,259 MB on the commit before K150's fix landed, 16 / 39 / 68 MB now; `(?:ab(?=ab))`: 238 / 835 / 3,244 MB, now 13 / 30 / 59 MB. A search for another store that no budget sees, 20 families (lookarounds repeated, nested, of growing width, and spines without them), found none: the most memory of any was 293 MB, on `(?:a(?=a{0,N}b))*`, and it stops growing there because the element budget ends the attempt. K150's own checks hold this (S4756, S4757).

## K164 — OPEN, NARROWED 2026-12-24 (lane slowuni: only a group whose width falls many times is left; found by review 2026-12-01 r124 vlb5, COMPLEXITY-3, by measurement; filed by the manager; no plan row: a bug, D203) — `pcrec_callgraph_build` is cubic in call targets

The Warshall closure and `cg_eligibility`'s rounds cost O(T^3): 5.7 s at T=2000 call targets. The header's "SCC-condensed" fixpoint claim and the "the parser bounds" premise (callgraph.c, postresolve.c) are false. CLASS: a whole-graph fixpoint over a call graph without its SCC condensation; fix shape: reverse topological order over the condensation, iterating only inside a nontrivial SCC (the same shape r124 rules for [VLOOKBEHIND] stage 2's followed column). Rides the growth sweep. Repro and numbers: docs/dev/reviews/2026-12-01-r124-vlb5/COMPLEXITY.md. Also (r127 PLAN): callgraph.c's opaque `minw` term, whose comment states the wrong safe direction (r127 COST-5).
**Addendum (lane earlyrefuse, 2026-12-21): the cubic terms are gone.** The Warshall closure is deleted (the condensation answers cycle and order), and splice eligibility is one callees-first pass with its budget decided by one sort. 8,000 targets in one ring no longer build a matrix. Left OPEN for the fixpoint rounds inside one nontrivial component (`cg_loop`), quadratic at worst.
**Addendum (lane slowuni, 2026-12-24): a round evaluates only the groups that read a value the last one changed** (`cg_iterate`). A cycle whose groups settle one a round, from the last evaluated to the first (`width_ring` in tests/resource Section 1f), instructions of the whole compile at 1,000 / 2,000 / 4,000 groups: 763 / 2,608 / 9,552 M before, 222 / 444 / 887 M now (S5386). LEFT: a group whose value falls many times is evaluated each time, and so is every group behind it. `waves` of docs/dev/lanes/slowuni_evidence/prem.py makes a head group fall once a round in front of a chain of 1,000: 505,002 evaluations for 2,002 groups, 4.1 G instructions at 4,000 (7.2 G before). Fix shape for the rest: Knuth's generalisation of Dijkstra, but over the NODES of the bodies; over whole groups, one long group that reads every other would be evaluated once per group it reads, where today's rounds evaluate it a few times. That is a new mechanism, not built.
**Correction (review r351 F1, same day):** the first form of `cg_iterate` took the waiting groups in the order they were reached and made one ladder of groups quadratic that was linear before (evaluations at 4,000 groups: 4,008,003). A round now takes them in the component's order (1,004 -> 2,004 at 500 -> 1,000; S5397). The same ladder declared in the other order (`lad2` in the review) was quadratic before too and belongs to what is LEFT.

## K165 — FIXED 2026-12-22 (memory: lane earlyrefuse; time: lane possquad, with K210) (found by review 2026-12-01 r124 vlb5, COMPLEXITY-4, by measurement; filed by the manager; no plan row: a bug, D203) — possessify's K93 call-site fixpoint is O(T*N) in time and arena memory

1.78 GB of arena on a refused 60 KB pattern, all spent before the refusal. CLASS: work done before a size refusal (sibling of K151 and of [REFUSE-EARLY]); fix shape: a size bound checked before the fixpoint, or a fixpoint whose memory does not scale with T*N. For [GROWTH-SWEEP]. Repro and numbers: docs/dev/reviews/2026-12-01-r124-vlb5/COMPLEXITY.md.
**Addendum (lane earlyrefuse, 2026-12-21): the MEMORY half is fixed.** The context-only walks built a continuation chain nothing reads; they build none now: a ring of 2,000 calls 382 MB to 7 MB (row in tests/thread/run_compile_stack.sh's MEMORY arm). Left OPEN for the TIME, still O(T*N): a ring of 4,000 calls (92 KB) takes 6 s and one of 8,000 28 s before its refusal. Fix shape: re-walk only the groups whose context grew, callers first.
**Fixed: this is K210's defect under an older number.** One context walk and `cc_solve` replace the fixpoint (K210's entry). The ring `(a(?2)?)(a(?3)?)...(a(?1)?)`, whole compile: 1.24 / 4.65 / 17.98 G instructions at 500 / 1,000 / 2,000 calls before (62eb9066f), 0.16 / 0.32 / 0.63 G now; review r299 measured 70.7 G against 1.26 G at 4,000. Checks: K210's.

## K163 — FIXED at [ARENA-SCOPES] F4 (lane f4, 2026-11-27; CONFIRMED by the census C0(d), lane arenabuild: 54 lent uses over tests/compound/split.rxt, all at the copy, each stranding; found by review 2026-11-24 r100 arenaarch, finding C4, by reading; filed by lane arenaarch2 per r100's RULED section; no plan row: a bug, D203) — an out-of-memory inside a nested part compile's facts copy longjmps to the OUTER compile and strands the inner compile's Job, arena and memo

**Where:** `walk_part` (src/core/compound.c) points `w->facts[i].into` at the OUTER attempt's arena (`&w->cx->arena`) and runs `part_compile`, which is a whole inner `pcrec_compile_driver` on its own `Ctx` with its own `setjmp`, Job, arena and `DfaMemo`. On the inner compile's success path, `compile_driver` (src/core/compile.c, the `[COMPOUND] A PART's FACTS` block) copies into that handle, `pf->memfn_forms = pcrec_sb_fragf(pf->into, "%s", cx.job->memfn_forms)`. That happens BEFORE its own `job_cleanup(&cx)` and `pcrec_dfa_memo_free(&dmemo)`. `pcrec_sb_fragf` allocates with `pcrec_arena_alloc(pf->into, ...)`. If that call needs a new block and `malloc` fails, `pcrec_arena_alloc` calls `pcrec_ctx_nomem(a->cx)`, and `a->cx` is the OUTER Ctx. The longjmp lands at the outer `compile_driver`'s `setjmp`. The inner frame is abandoned, and nothing frees the inner Job (its machines, its `csb`/`hsb`/`vmsb`/`irsb`, the `out_*` strings), the inner arena or the inner memo. The outer compile is diagnosed ("out of memory") correctly; only the inner compile's heap is lost.
**Status of the evidence:** the structure is confirmed by reading at lane/arenaarch 4b8f6a719 (`git grep -n -E '(->|\.)into\b' -- src`: compound.c `walk_part`, compile.c the NULL check and the `pcrec_sb_fragf` copy). It is not yet shown to happen at run time; see the repro attempt.
**Reachability:** an arena allocation calls `malloc` only when the arena's head block has less room than the request (`pcrec_arena_alloc`, 64 KB minimum block). The copied string is small (the part's `memfn_forms` stamp). So the failure needs the outer arena's head block to be nearly full at exactly that moment. `tests/core/alloc_check.c` fails the Nth `malloc`/`calloc`/`realloc`/`strdup`, so it can steer a failure to this site only on a pattern where that copy happens to open a block.
**Repro attempt (lane arenaarch2, one bounded attempt):** NOT REPRODUCED. It ran 2026-11-24 19:12-19:17 on the dev box under the box lock, on lane/arenaarch 41b49e149 (docs-only changes on top of 4b8f6a719). Build: `make -j8 BUILD_DIR=build-alloc CFLAGS="-O1 -g -include $PWD/tests/core/alloc_inject.h" build-alloc/libpcrec.a`. Run: `scripts/watchdog -s 300 -m 4g -S arenaarch2-k163 -- env LIBPCREC=$PWD/build-alloc/libpcrec.a ALLOC_ARGS="--both --sites" bash tests/core/run_alloc_tests.sh` (rc 0, 13 checks passed). W6 (`^abc|x+$`, the one witness that runs the compound walk) failed each of its 1,008 allocations, single-shot and sustained. Every trial was diagnosed. The only stranding was the FILED `target_headers_render` one (N=1004, sb.c:64), and no trial stranded the inner compile's heap. WHY IT DID NOT REACH THE SITE: the 984 W6 failure-site lines put 8 failures in arena.c (new arena blocks), and none is the `pcrec_sb_fragf(pf->into, ...)` copy. On this witness the outer arena's head block always had room for the small `memfn_forms` string, so the copy never called `malloc` and fail-at-N had nothing to fail there. Reaching it needs a pattern whose outer arena fills its head block at that moment, or a witness that fails an arena allocation that takes no new block. Writing either is new test infrastructure, outside this lane. Side observation, same run: 896 of W6's failure sites are the kit's `wd_alloc` (memfn/src/window.c), each diagnosed with no stranded heap. That bears on the architecture note's SUSPECTED S27 hazard for this witness only.
**Fix shape (class level):** (D203) CLASS: work running under one recovery point allocates through a handle whose error channel is ANOTHER recovery point (an `Arena` whose `.cx` is not the running `Ctx`), so a failure skips the running Ctx's teardown. It is K155's class ("a resource live across a refusal that nothing frees on the longjmp"); here the resource is a whole inner compile. HOUSE RULE BROKEN: src/core/CLAUDE.md "error paths longjmp to `cx.jb`", and arena.c's own premise ("the longjmp lands in compile_driver, which frees this arena wholesale along with the Job's heap arrays"), which assume the arena's Ctx is the one running. D32 §8 refused a trial-mode `Ctx` copy for the same shape (an arena "unreachable from the real Ctx"). SIBLINGS: `git grep -n -E '(->|\.)into\b' -- src cli lib memfn/src` = 3 lines, 1 writer (compound.c) and 1 allocating reader (compile.c); `git grep -n 'pcrec_compile_driver(' -- src` shows one call made from INSIDE a compile (compound.c `part_compile`; the compile_defs.c, facts_dump.c and callouts_dump.c calls are top-level entries). So there is 1 site of the shape today. Wider shape: `git grep -n -E 'Arena\s*\*\s*[a-z_]+\s*;' -- src cli lib memfn/src` = 11 struct fields that hold an arena handle past the call that gave it; none other is handed across a nested compile today. FIX (at the class, not here): an inner compile never allocates through an outer handle while its own resources are live. Either the copy into `into` is made safe against the inner teardown (a direction, not a recipe: the string's source lives in the inner arena, `memfn_stamps.c`, which `job_cleanup` frees, so the copy needs a holder the OUTER level owns before the copy, the own-slot pattern of S3; the design step words it), or the enclosing attempt owns the inner compile's teardown, so its recovery point frees both. The second is unlock U8 of the [ARENA-SCOPES] architecture note (`docs/design/arena_scopes_arch.md`, site S21), and the scopes design decides between them (its D-2/D-4). No answer moves; the witness is an `alloc_check.c`-style forced failure at that copy (a witness that fails an arena allocation which takes no new block, the note's D-9).
**Fixed (lane f4, 2026-11-27, design docs/design/arena_scopes.md D-4 and D-7):** at the class, not the site. THE CLASS IS COUNTED: every allocating entry that holds an error channel (`pcrec_arena_alloc`, the registry's `rec_take`, `sb_grow` past its capacity return, `pcrec_sb_take`, `pcrec_sb_render_prefix`) and every refusal through an Arena's or a StrBuf's `.cx` in arena.c and sb.c reads the channel through `pcrec_err_chan`, which counts a use while the Ctx is LENT (the count is read after the part returns, so it covers the ALLOCATING half; a refusal-only use longjmps to the outer point first and is covered by the static seam rule, r110 C); `walk_part` lends its Ctx around each part compile (`pcrec_ctx_lend`/`pcrec_ctx_unlend`) and refuses with an internal error at the OUTER point on a nonzero count, after its stores, so the refusal strands nothing (a future member that ALLOCATES through a `.cx` across the nested compile is caught, and one that only refuses is caught by the seam rule; a bare `malloc` is outside the class). THE ONE MEMBER IS REMOVED: `PcrecPartFacts.into` is deleted and replaced by `PcrecPartFacts.hold`, the address of an outer arena hold `walk_part` takes before the part compiles (beside the part text's); the part's compile_driver copies the forms string to the HEAP through ITS OWN channel (`part_forms_copy`, compile.c) and stores it into the hold the moment it exists. An OOM in the copy now refuses the PART (its own teardown runs) and the compound row declines by design (`a4_parts_dfa`), so the compile succeeds with the plain artifact: W6's absorption pin moved 1014 of 1057 to 1016 of 1061 (`make alloc`). Lent uses over the compound corpus: 0 (no compile of tests/compound refuses with the K163 internal error; `make test-compound` PASS). Controls: sabotage S3653 restores the outer-arena copy (the CLI compile of `^abc|x+$` exits 1 with the K163 internal error; clean exits 0); W7's lent window (`W7/W6 lent window`, tests/core/alloc_check.c) is empty by construction after the fix (an INFO line, never a PASS) and is proven a control by sabotage S3654 (the member back AND the refusal neutered); the seam rule "seam types carry no outer channel" (tests/core/scratch_builder_check.py) holds the structural fact. Emitted C byte-identical over tests/compound/split.rxt (102 compiled + 3 refused identically, `--features all`, BASE main 557fa3d2b). The count is now monotonic (lane f4flag: `chan_uses` - `lent_base`), its cost recorded in tests/core/memgate/CLAUDE.md.

## K158 — FIXED 2026-12-24 (lane slowuni; found by cloud growth run 44935813132 shard 27, 2026-11-21; filed by lane grow7; plan row [K158-UNI-ASAN-SLOW]; not scheduled) — compiling `[\p{L}\p{N}]` at the NFA-state edge (131069) takes about 2 s plain and over 300 s under AddressSanitizer

**Witness:** growth cell `spine/uni@131069` (`python3 -I tests/growth/run_growth.py --pattern 'spine/uni@131069'`; the NFA-state edge cell, emit caps lifted). Library stage, ASan+LSan build (`make BUILD_DIR=build-asan CFLAGS='-O1 -g -fsanitize=address,leak'`, the build `tests/growth/run_growth.sh` uses), first series line (the uncapped compile): TIMEOUT at the 300 s floor, `library process exit 124`. Reproduced here on an idle box (load about 5): `lib asan wall 301.79 s`, the series stops on cell 0. The same cell on the same box, plain build: CLI stage 4.0 s (cell 2.25 s), library stage (plain build, same series) 4.3 s, uncapped compile 2.11 s. ASan/plain is therefore over 140x on this cell, against the roughly 3x the 20x bound expects. In the cloud run the same cell timed out the same way (shard 27, series line 135).
**Not a load effect:** at box load 55 the plain library compile was 7.3 s; the idle-box ASan run is the one that timed out.
**Scope:** only this cell was seen. `spine/lit@131069` (a literal) and `spine/z_cls@131069` (`[ab]`) finish in the cloud's ASan pass (35 s and 50 s per cell, CLI + both library passes, in `tests/ci/measured_growth.tsv`), so the cost comes from the Unicode class (`\p{L}`, `\p{N}`) at 131,069 NFA states, not from the state count alone.
**Cause (not investigated; no src/ edit in the lane):** unknown. ASan makes the compile over 140x slower, so one pass runs a very large number of small instrumented operations (candidates: a per-state set or table rebuild, a per-codepoint class walk, a freed-and-reallocated buffer in a loop). A profile of the ASan build on the cell is the first step; it may also be quadratic in plain and merely cheap enough there (2 s).
**Fix shape (class level):** superseded by the profiled shape below (the pass is `vm_cls_reads`). Until then the cloud `growth` run reports it as the one non-K155 red in its library stage.
**Second witness (lane growtri, 2026-11-23):** cloud run 45292970734 shard 45, `matrix/lookbehind.plus.second.lit@15` (raise 1): plain library 2.9 s, ASan library 222 s (229 s CPU; TIMEOUT at the 300 s floor on the runner), `lookbehind.plus.first.lit@15` 6 s, `ncgroup.plus.second.lit@15` 50 s.
**Cause (profiled):** ASan `strstr` interceptor strlen()s the whole haystack per call; `vm_cls_reads` (src/gen/emit_vm.c:1836) loops `strstr(q, needle)` once per occurrence of a class's bitmap read in the program body, so ASan cost is occurrences x body bytes while plain stays linear. 97.9 % (lookbehind cell) and 96.6 % (`spine/uni@131069`) of ASan CPU in `internal_strlen` < `___interceptor_strstr` < `vm_cls_reads` < `vm_cls_tables`.
**Fix shape (class level):** (re-checked 2026-11-24, lane bugclass) CLASS: a rescan of the whole emitted body once per item (`strstr(body, needle)` in a per-needle loop), cost items x body bytes, quadratic where plain libc hides it and ASan's interceptor exposes it. House rule: none stated for this scan; the growth sweep's 20x ASan bound is the check that caught it. SIBLINGS: `git grep -n 'strstr(' -- src cli lib` = 13 sites; the two that loop over a growing body are `vm_cls_reads` (emit_vm.c:1841, this entry) and `pcrec_vm_stmt_respell` (vm_stmt.c:1095, two passes over the same body per call); the `memfn_stamps.c` mark scans (239-365) are checked for per-item rescans in the same change. FIX: count occurrences in ONE pass over the body (a single scan with a `memcmp` at each candidate, or one pass counting every class's needle), or count at emit time where the read is written; no answer moves; both cells pass at the floor afterwards. Other plus-edge cells with `second.lit`-shaped nests may approach 300 s under ASan (ncgroup 50 s now) until fixed.

## K157 — OPEN (found by lane growcloud, 2026-11-21, [GROWTH-SWEEP] matrix `*` limit cells; filed by lane grow6; plan row [K157-STAR-NEST-FRAMES]; not scheduled) — a legal 250-deep `*` nest compiles but its matcher gives up `PCREC_ERR_FRAMES` (exit 3) on a 3-byte subject; libpcre2 answers

**Witness:** four matrix cells at depth 250 (the group-depth LIMIT, so every one is a legal pattern): `ncgroup.star.first.bref`, `group.star.last.lit`, `named.star.last.lit`, `inline.star.first.bref` (`python3 -I tests/growth/run_growth.py --pattern 'matrix/group.star.last.lit@250'`; `build/pcrec -p rx --features all --emit-main`, `gcc -O0`, run on a subject). Each compiles, and its generated main() exits 3 with `frames` on `abcabc`. The finding is growcloud's (same on its runner's gcc); this lane reproduced it on the house box.
**Which limit gives up:** the runtime backtracking capacity, `PCREC_ERR_FRAMES` (-3, a give-up, `match_api.md` §4¶3: the resume stack or its undo trail ran out, which one is not reported). The artifact stamps the default capacity: `.frame_capacity = .resume_frames = 2048` (VM_DEFAULT_RESUME_FRAMES) and `.trail_frames = 3072` (VM_DEFAULT_TRAIL_FRAMES), `.subject_ceiling = 4` (`limits.md` §8a: the declared bound on the subject an unbounded-capture body reaches).
**How small a subject:** 3 bytes. `group.star.last.lit@250` answers `""`, `a` and `ab` (exit 0) and gives up on `abc`, `abca`, `abcab`, `abcabc`. The stamped `.subject_ceiling` is 4, so the artifact gives up one byte below its own declared ceiling.
**At what depth it starts:** bisected on `group.star.last.lit` with subject `abc` (emit caps lifted, all features): depth 44 answers (exit 0), depth 45 gives up (exit 3); depths 1-40 all answer, 60 and 100 give up. The same shape at depth 40 and below is fine, so a frame need that grows with the nest depth meets the fixed 2048/3072 capacity near depth 45 on a 3-byte subject. `ncgroup.star.first.bref` shows the same boundary (answers through 40, gives up at 60 and 100; not bisected further).
**PCRE2 CHECK (libpcre2 10.46 through tests/oracle/local_adapter.py, default limits):** it ANSWERS all four patterns on every subject tried. `group.star.last.lit@250` and `named.star.last.lit@250`: `""` match (0,0), `a` (0,1), `abc` (0,3), `abcabc` (0,6). `ncgroup.star.first.bref@250` and `inline.star.first.bref@250`: `""` no match, `a` (0,1), `abc` (0,2), `abcabc` (0,2). pcrec's answer on the same subjects: the empty and 1-byte subjects answer as libpcre2 does; every subject of 3 bytes or more gives up (exit 3), no answer. A pcrec give-up where libpcre2 answers on the SAME legal pattern at the documented depth limit is a COMPATIBILITY DEFECT (D26: what a pattern matches is the exact tier). Remedy that works today: `--backtrack-frames=100000` makes `group.star.last.lit@250` answer `match 0 6` on `abcabc`; the default capacity is what gives up.
**Cause (not investigated; no src/ edit in the growth sweep lane):** the VM backtracking-frame need of a 250-deep `*` nest outgrows the default resume/trail capacity within a few subject bytes. Candidates for the fix lane: size the default capacity from the pattern's nest depth, spend fewer frames per iteration of a nested `*`, or lower the stamped `.subject_ceiling` to what the artifact reaches (it over-claims by one byte today).
**Fix shape (class level):** (re-checked 2026-11-24, lane bugclass; was "a fix lane decides") CLASS: a fixed runtime capacity chosen without the pattern (the stamped `.subject_ceiling` over-claims what the capacity reaches), so a legal pattern gives up where libpcre2 answers (D26 exact tier). Mechanism it breaks: limits.md §8a's declared subject bound (an artifact must not claim a ceiling its capacity cannot serve) and the `PCREC_LIMIT` table (`src/core/limits.def:210-211`, VM_DEFAULT_RESUME_FRAMES 2048 / VM_DEFAULT_TRAIL_FRAMES 3072, read at emit_vm.c:8343-8344). SIBLINGS: `git grep -n 'VM_DEFAULT_RESUME_FRAMES\|VM_DEFAULT_TRAIL_FRAMES' -- src lib` = 5 lines (2 declarations, 1 comment, 2 reads), ONE site that picks the capacity; every nest shape (`*`, `+`, `{n,m}`, groups, lookbehind spines) shares that pick, so the fix is at the pick (derive the default capacity, and so the stamped ceiling, from the pattern's nest depth, or lower the stamped `.subject_ceiling` to what is reached), not a per-cell patch. Whichever it picks, the four cells flip to FIXED-RED (`K157:MATCHER`, tests/growth/run_growth.py K157_CELLS) and their `red` goes.

## K156 — CLOSED, NO DEFECT (2026-11-21, lane grow6, review r74 VERDICT-1 and its manager ruling; found by lane grow4, filed by lane grow5; plan row [K156-NO-REPEAT-LIMIT], moved to plan_completed) — a long run of empty or option-only groups reaches no named limit once the emit caps are lifted

**Closed because the SHIPPED build refuses both shapes.** `(?:)` x 1,000,000 and `(?i)(?-i)` x 1,000,000 are refused by PCREC_MAX_VM_EMIT_CODE_BYTES at the default caps ("pattern too large: ... bytes of emitted code (limit 500000)"; 5.0 MB and 11.0 MB of emitted C, `(?:)` x 400,000 already 2,014,582 bytes in 0.89 s and 120 MB), so a default user is bounded. The unbounded behaviour exists only when a caller RAISES `--max-emit-code-bytes` and `--max-emit-bytes`, whose purpose is to lift exactly that bound; raising a cap is the caller's decision, and the growth sweep's ordinary stability tests run at the shipped limits (`spine/empty`, `spine/inl`: PASS = the emitted-code cap refuses). The caps-lifted variants (raise 1, red `K156:compiled`) were dropped from the sweep.
**Original witness (kept for the record):** `(?:)` x n and `(?i)(?-i)` x n (cells `spine/empty@1000000` and `spine/inl@1000000`, kind stability, expected refusal "pattern too large", red `K156:compiled`). With `--max-emit-code-bytes` and `--max-emit-bytes` raised (the cell's `raise 1`) they compile at 1,000,000 units (7.6 times PCREC_MAX_NFA_STATES' 131,072: these units add no NFA state, so that limit never counts them): `(?:)` x 1,000,000 (a 4 MB pattern) 0.42 s wall, 292 MB peak RSS, 5.0 MB of emitted C; `(?i)(?-i)` x 1,000,000 (9 MB) 1.06 s, 596 MB, 11.0 MB of C; `(?:)` x 2,000,000 0.81 s, 590 MB. Memory and emitted size grow linearly with the pattern's length and nothing bounds either (grow4 found 400,000 units compile). At the SHIPPED caps the same patterns ARE refused (`(?:)` x 400,000: "pattern too large: 2014582 bytes of emitted code (limit 500000)", 0.89 s, 120 MB), so a default user is bounded by PCREC_MAX_VM_EMIT_CODE_BYTES; the gap is that no limit counts the units themselves, so lifting the emit caps removes every bound (a caller who raises them for a legitimate large pattern inherits unbounded work for these shapes). Repro: `python3 -c "print('(?:)'*1000000,end='')" > P`, then `growth_driver one 0 442368 1 all 0 P` (raise 1) under `scripts/watchdog -m 3g`, or `python3 -I tests/growth/run_growth.py --only spine --pattern 'spine/empty@1000000'`.

## K155 — FIXED: general form at merge d69bdc2af, the three whole-artifact rewrites at [ARENA-SCOPES] F3 (lane f3, 2026-11-27; the growth LSan verdict is that unit's cloud run) (found by lane grow1, 2026-11-21, [GROWTH-SWEEP] library mode under ASan+LSan; filed by lane grow2; plan row [K155-STAMPS-LEAK]; not scheduled) — an out-of-memory refusal in `target_headers_render` leaks its 32 KB pass-2 buffer

**Witness:** library mode (ONE process, the whole growth series), ASan+LSan build, the `depth/longwrap@250` pattern with features all and the shipped caps raised under a 32,000,000-byte live-heap cap: LeakSanitizer reports "Direct leak of 32768 byte(s)": `sb_grow` (src/core/sb.c:33) under `pcrec_sb_printf` under `target_headers_render` (src/gen/memfn_stamps.c:363) under `pcrec_memfn_stamps_render` (src/core/compile.c:3427). A caller that compiles many patterns in one process under memory pressure loses 32 KB per refused compile. Repro: `GROWTH_CFLAGS="-O1 -g -fsanitize=address,leak -DGROWTH_HEAPCAP -Wl,--wrap=malloc -Wl,--wrap=calloc -Wl,--wrap=realloc -Wl,--wrap=free" LIBPCREC=build-asan/libpcrec.a ASAN_OPTIONS=detect_leaks=1:allocator_may_return_null=1:fast_unwind_on_malloc=0 python3 -I tests/growth/run_growth.py --lib --only depth` (the same series with no ladder is clean).
**Second witness (lane growleak, 2026-11-23):** cloud growth run 45286313950 shards 45 and 46 (after grow9's refold put the cell in a sanitized shard): `matrix/lookbehind.opt.last.litalt@250` at the 32 MB rung (raise 1, features all, engine 0), the only leaker of shard 46's 190 compiles; full stack `sb_grow` sb.c:33 < `pcrec_sb_printf` < `target_headers_render` memfn_stamps.c:363 (first append to the pass-2 `StrBuf nb`) < `pcrec_memfn_stamps_render` < compile.c:3427; a later append hits the cap, `pcrec_ctx_nomem` leaves by the error path, `nb.p` is never freed. lane/grow8's tip leaks identically (unchanged source).
**Stack, full unwinding (lane grow5, 2026-11-21):** re-run with `ASAN_OPTIONS=detect_leaks=1:allocator_may_return_null=1:fast_unwind_on_malloc=0:malloc_context_size=30` on the depth family (`--lib --only depth`, a `make asan`-flags build of this tree): LeakSanitizer reports the same one 32,768-byte direct leak (SUMMARY: 32768 byte(s) leaked in 1 allocation), and the 14-frame stack REACHES `target_headers_render`: realloc (asan) < `__wrap_realloc` (growth_driver.c:144, the live-heap cap) < `sb_grow` (src/core/sb.c:33) < `pcrec_sb_vprintf` (sb.c:418) < `pcrec_sb_printf` (sb.c:432) < `target_headers_render` (src/gen/memfn_stamps.c:363) < `pcrec_memfn_stamps_render` (memfn_stamps.c:405) < `compile_driver` (src/core/compile.c:3427) < `pcrec_compile` (compile.c:3777) < `compile_job` (growth_driver.c:83) < `run_job` (growth_driver.c:172) < `main` (growth_driver.c:321) < libc start. So the allocation is the pass-2 buffer in `target_headers_render`, as the cause says; the wrapper frame is the harness's cap, not pcrec code.
**Cause:** the pass-2 `StrBuf nb` is malloc-backed (not the arena); an allocation failure on a later append leaves the render through its error path without freeing `nb.p`.
**Fix shape:** free (or arena-back) the buffer on every exit of `target_headers_render`; no answer moves. The library stage of `make test-growth` is red until this is fixed (it is the owner's library-vs-process direction: "tests if it cleans up").
**Status (lane k155fix, 2026-11-24): PARTIAL — the general rule is enforced, this site is not yet fixed.** The lane took the census of every builder live across a refusal (its report, `docs/dev/lanes/k155fix_report.md`) and fixed every small one: 23 compile-path fragment StrBufs now build on `pcrec_sb_scratch(&cx->arena)`, and compound's part texts are handed to the arena (`pcrec_arena_own`). `tests/core/scratch_builder_check.py` (in `make test`, sabotage S3570-S3572) refuses any new heap builder on the compile path, and `alloc_check.c` (`make test-alloc`) now fails a diagnosed refusal that leaves heap stranded. The manager's ruling R-3 (on the owner's [ARENA-SCOPES] direction) keeps the three WHOLE-ARTIFACT rewrites on the heap (`target_headers_render`'s `nb` = this defect, `render_buf`'s `o`, `splice_mark`'s `tail`): in the compile arena they raised peak memory 7-12 %, and their fix is a scoped arena freed at their end, plan row [ARENA-SCOPES], with `minimize.c`'s tables and `clskit.c`'s private arena as its other first clients. Until it lands, this defect's witnesses above still leak, and `alloc_check.c` names this site as a FILED stranding (narrowed by allocation stack to `target_headers_render`).
**Status ([ARENA-SCOPES] F3, lane f3, 2026-11-27): the remainder is FIXED in code.** `target_headers_render`'s `nb`, `splice_mark`'s `tail` and `render_buf`'s `o` are STRBUF entries of a scope on the attempt arena (`pcrec_scope_sb`): released at the scope's close on the normal path (after `pcrec_sb_adopt` hands `nb`'s and `o`'s storage to csb/hsb, no copy), or by compile_driver's handler-top unwind on a refusal. Their scanner `ALLOW` rows and the scanner's `shape:NAME` narrowing are deleted, and so is `alloc_check.c`'s filed-stranding table (its last row was this site) with its allocation-stack recording: every stranded block is now a FAIL. Confirmation owed: the growth library stage under LSan (the unit's cloud `growth` run) green at the client sites.

## K154 — FIXED 2026-12-21 (lane earlyrefuse, merged fc26015de) (found by lane grow1, 2026-11-21, [GROWTH-SWEEP] memory family; filed by lane grow2; plan row [K154-ALT-1M-MEM]; closed: plan_completed.md) — a 1,000,000-way literal alternation spends over 3 GB before any size refusal

**Witness:** `0x|1x|2x|...|999999x` (a 6.9 MB pattern, cell `memory/alt_1m@1000000`) at the shipped size caps: the watchdog's tree-RSS kill (3 GB) fires before any refusal (CLI stage, RUNAWAY). Memory is linear, about 5.5 KB per alternative: 150,000 alternatives 831 MB, 300,000 1.7 GB, 500,000 2.8 GB and then refused "pattern too large: 3904591 bytes of emitted code (limit 500000)" (PCREC_MAX_VM_EMIT_CODE_BYTES). So the limit that should refuse (the emitted-code limit) only fires at the END of the work, and the cost is bounded only by the pattern's size. Repro: `python3 -c "print('|'.join('%dx'%i for i in range(1000000)),end='')" > P` then `growth_driver one 0 0 0 all 0 P` under `scripts/watchdog -m 3g`, or `python3 -I tests/growth/run_growth.py --only memory --keep`.
**Not the library-stage hang:** lane grow2 found the in-process series' stuck cell is a different one (NEW-3 in docs/dev/lanes/grow2_report.md, "Which cell hung"); the library series skips this cell's uncapped run (a known runaway), its capped runs refuse cleanly.
**Fix shape (class level):** the K150/K151 family: refuse BEFORE the work (an alternative-count or pattern-size estimate against the emitted-code limit on entry), with a limits.md row; no answer moves.
**Fixed (lane earlyrefuse, 2026-12-21).** An artifact carries its pattern's text (`rx_info.pattern`), so a pattern longer than the emitted-code limit could never fit: it is refused by that EXISTING limit before it is parsed (limits.md §8.1¶5): 1,000,000 alternatives take 11 MB. Where the pattern is under the limit the work costs under half what it did: an `Ast` node is 96 bytes where it was 264, and the alternation owner keeps one hash map per merge, not one per pass (40,000 alternatives 198 MB to 67 MB).
**Fixed (lane slowuni, 2026-12-24).** The count of the class reads had become one pass (K223), but it asked `strstr` again from each hit, so AddressSanitizer still read the rest of the body per hit. Both passes, and the two smaller scans beside them (`vm_floor_add`, `mark_count`), now ask `pcrec_text_find` (src/core/sb.c), which reads no further than its answer. `[\p{L}\p{N}]` under ASan at 16,000 / 32,000 / 64,000 copies: 110 / 383 / 1,444 G instructions before, 24 / 39 / 67 G now; at 131,069: 11 s of CPU, was over 300 s. Second witness: 348 s to 7 s; `ncgroup.plus.second.lit@15`: 94 s to 5 s. Found beside it, in a plain build: the re-spelling compared every read with every recorded one in turn. n different classes over one table (VM), n = 4,000 / 8,000 / 16,000: 1.9 / 6.0 / 20.9 G before, 0.73 / 1.4 / 2.9 G now. Checks: tests/resource Section 1f counts the bytes handed to `strstr` over a whole compile (strstr_work.c), so it sees any pass that does this again, and the index steps of the re-spelling; S5383, S5384, S5385. Not touched: two `strstr` loops of the kit (memfn/src/formhash.c, mismatch.c), over texts of one form.

## K162 — CLOSED 2026-12-24 (lane slowuni: diagnosed, nothing left that is not K200; found by lane grow9's per-doubling report, 2026-11-23; filed by lane grow9fix; plan row [GROWTH-AXES] names the axes; not scheduled) — character spines compile about quadratically from n=500 up to n=4000, then the cost drops at n=8000

**Witness:** the per-doubling report (`run_growth.py --doubling`, owner ruling growth-doubling-report), dev box, gcc 15.2, 2026-11-23, compile CPU, serial run: `spine/lit` 0.063 / 0.168 / 0.533 / 1.875 s at n=500 / 1000 / 2000 / 4000 (x2.7, x3.2, x3.5 per doubling; the -j8 run read 0.098 / 0.254 / 0.740 / 2.641 s), then 0.609 s at 8000 (x0.32) and linear after (x1.6 to x1.95 to 128,000: 6.2 s). The same shape on `spine/z_cls`, `spine/cat_ncgrp`, `spine/uni` (3.30 s at 4000 under -j8, x3.4 to x3.9 per doubling), `spine/lit_ship`. The anchors, look-around and `(?:)` spines are linear throughout (0.04 s at 4000).
**Repro:** `make && python3 -I tests/growth/run_growth.py --doubling --doubling-only spine/lit,spine/uni` (serial; REPORT lines name each step over x3.0).
**Not diagnosed:** a walk quadratic in the spine length that a later size-keyed path replaces above n=4000 to 8000 (SUSPECTED, the drop at 8000 is the sign); no profile taken, no src/ read. The cost at the largest accepted n is small (a few seconds), so this is a measured superlinear step, not a limit failure.
**Owner ruling that applies:** growth-time-bound ("fix first" for superlinear compile steps); the fix waits for the owner's go.
**Addendum (lane lmspine, 2026-12-21; corrected by review r269 COMPLEX-2): most witnesses are linear after the K150 fix, `spine/uni` is not.** r269 re-ran it three times: x3.07 to x3.33 from 4000 to 8000, a REPORT line each time, and the same cost with the landmark walk switched off, so another pass owns that step. This issue stays OPEN for it. The quadratic walk was the landmark walk's per-candidate prefix copy. `spine/lit` at 500 to 128,000 reads x1.6 to x2.6 per doubling and `z_cls`, `cat_ncgrp` at most x2.96; r146's `(a)a` + `b`×n + `x` peaks at 9 / 11 / 15 / 23 / 39 MB at n = 1000 to 16000 (was 142 / 545 / 2,150 MB at 1000 to 4000).
**Addendum (review 2026-12-02 r146, COMPLEXITY-3, pre-existing; filed by lane vlbfix):** the "not a limit failure" sentence is false for MEMORY. With a leading capture group the AUTO route's DFA attempt is quadratic in memory: `(a)a` + `b`×n + `x`, features all, default engine: n = 1000 / 2000 / 4000 → maxrss 142 / 545 / 2,150 MB (x3.8-3.9 per doubling); n = 8000 (an 8,005-byte pattern) and 16000 are killed by a 6 GB watchdog (peak 6.63 GB) at stage 1 and stage 2 alike; n = 32000 and 64000 compile (36, 65 MB: a budget declines the attempt). A limit failure, D203 class: an uncharged per-state store (sibling of K166). Repro and numbers: docs/dev/reviews/2026-12-02-r146-vlbcode.md (COMPLEXITY-3).
**Closed (lane slowuni, 2026-12-24): the step is the DFA attempt itself, and the budget ends it.** The unanchored search machine of n equal items has n states, and state k holds k threads: n²/2 elements (8,006,000 at n = 4,000, `PCREC_DFA_BUILD_TRACE`). The automatic route's 30 M elements end the attempt at n = 7,746, after which the cost is a constant 3 G instructions, 0.3 s: that is the peak at 4,000 to 8,000 and the drop after it. In the profile at 8,000 copies `make_state_plain` and `step_plain` (src/ir/dfa.c) are 53 %. With `--engine=vm` `spine/uni` is x1.98 to x2.00 a doubling from 2,000 to 16,000. The report now reads x2.89 at most, no REPORT line. What an element may cost, and how many there may be, is K200's question. Not one cause with K158, which was a scan of the finished VM text.

## K161 — FIXED 2026-12-22 (lanes possquad and possquadfix, with K206) (found by lane grow9's per-doubling report, 2026-11-23; filed by lane grow9fix; plan row [GROWTH-AXES] names the axes; not scheduled) — possessive and star depth nests cost x12 to x15 per doubling of depth, 27 to 45 s CPU at the shipped depth limit

**Witness:** the per-doubling report, dev box, gcc 15.2, 2026-11-23, K159 applied: `matrix/group.poss.last.lit` compile CPU, serial run, 0.004 / 0.017 / 0.178 / 2.554 / 26.1 s at depth 16 / 32 / 64 / 128 / 250 (x4.3, x10.5, x14.4 per doubling, x11.1 per doubling normalised for the x1.95 step to 250; the -j8 run read 0.007 / 0.029 / 0.328 / 5.18 / 45.2 s); `ncgroup`, `named`, `inline`, `atomic` `poss.last.lit` the same shape, and the `star` rows (`atomic.star.last.lit@250` 33.7 s at -j8). Alone at -j2 `group.poss.last.lit@250` costs 27.5 s CPU, 45 s at -j8 where the cores share caches. 31 of the serial report's 42 REPORT lines are `poss` and `star` axes.
**Repro:** `make && python3 -I tests/growth/run_growth.py --doubling --doubling-only matrix/group.poss.last.lit` (serial; the 250 point alone takes 27 to 45 s CPU).
**Not diagnosed:** the growth is about x2^3.7 per doubling of depth, a power far above the quadratic K159 walk; the cause is not profiled (SUSPECTED: a per-level pass that revisits the whole nest below it). The cell passes under the default CPU bound (300 s), so it is a measured superlinear step, not a red.
**Owner ruling that applies:** growth-time-bound ("fix first" for superlinear compile steps); the fix waits for the owner's go.

**Fixed (src/opt/possessify.c).** The cause was K206's: the pass folded the nest below a level again at every level around it. CPU seconds at depth 16 / 32 / 64 / 128 / 250 on the landing branch: `group.poss.last.lit` 0.004 / 0.005 / 0.008 / 0.011 / 0.023, `atomic.poss.last.lit` 0.027, `group.star.last.lit` 0.020 and `atomic.star.last.lit` 0.024 at 250; at most x2.2 per doubling. Checks: K206's.

## K160 — FIXED 2026-12-22 (lane cpset, reviews r292 and its fixes; found by review 2026-11-22 r81 k159fix, COMPLEXITY-2; plan row [K160-ALTNF-CUBIC]; what is left is memory, K211) — `pcrec_altnf`'s class fold is about cubic in the number of single-character alternatives and its work budget does not bind

**Witness:** N alternatives of distinct 4-byte characters, `-e utf8`: 0.61 / 3.38 / 24.2 s CPU at N=2000 / 4000 / 8000 (coordinator re-run 0.64 s to 3.65 s at 2000 to 4000, x5.7). `PCREC_MAX_ALTNF_WORK` does not bind at 24 s: the budget misses its own dominant term, the K35 shape (a population nobody counts).
**Cause (r287 F6):** the union over a growing interval list, alone. The per-fold hash re-read first suspected beside it went with K198's fix and the growth is the same without it: `a|c|e|...` over 5,000 code points takes 177 G instructions before and after, x7.9 per doubling. When this is fixed, keep a branch's adjacency head on its sequence, so that a round does not compute it again (r287 F8d).
**Owner ruling that applies:** growth-time-bound ("fix first" for superlinear compile steps); the fix waits for the owner's go. [GROWTH-SWEEP] gains a char-list alternation cell.
**Second door (r283 F10, 2026-12-22):** the head of an alternation joining a growing class is uncharged and about cubic too (x7.8 per doubling in the owner alone, the critic's figure; whole compiles forced to the VM at 500 / 1,000 / 2,000 branches: 0.70 / 2.4 / 12.9 G instructions, the same before and after lane altbound). Named cause: `pcrec_cpset_add_set` scans from the start for each interval ([CPSET-ADD-QUAD]). A fix placed only in the fold misses it.
**Fixed (src/core/cpset.c): the cause was one function.** Whole compile at N = 8,000: 24.2 s to 0.22 s. Profiled: 98% in `pcrec_cpset_add` (2,000 letters), which compared the whole set from its start on every add; the hash re-read is not a visible share. With the search ([CPSET-ADD-QUAD]) the first door costs 0.40 / 0.78 / 1.56 G instructions at N = 2000 / 4000 / 8000 (was 11.2 / 86.7 / 687 G), the second 1.3 / 2.7 / 11.0 G at 500 / 1,000 / 2,000 branches (was 1.6 / 5.3 / 53.4 G; the rest is the required-byte facts). The budget still does not count the unions. Each fold still copies the set: memory is quadratic, 104 MB at 4,000 letters (was 184 MB).

## K159 — FIXED (fix 1ffad2f2c on lane/k159fix, landed on main d912756d1 from lane/k159r81, 2026-11-22; found by the manager's growth sweep 2026-11-21, profiled by lane plusprof 2026-11-22; plan row [K159-PLUS-SUPERLINEAR]) — the width fact's frontier walk runs n+1 steps over an unbounded pattern: compile time is about quadratic in NFA states, so nested `+` compiles about x4.5 slower per level

**Witness:** `p='c|b'; for i in range(d): p='(?:'+p+')+'+('|b' if i<d-1 else '')` then `build/pcrec -p rx -o OUT.c --pattern P`. CPU seconds on a quiet box (load1 1.5), main 715b90b5f: d=9 0.01, d=10 0.05, d=11 0.22, d=12 1.04, d=13 4.74, d=14 20.16 (x4.5 per level; RSS 8 to 51 MB). The NFA doubles per level (`+` copies its body): 2,046 / 4,094 / 8,190 / 16,382 / 32,766 states at d=9..13, so time goes as states^2.2. The emitted C does NOT grow (15.9 KB at every d; gcc -O2 compiles d=12 and d=13 in 0.03 s), so the cost is all inside pcrec.
**Cause (perf record -g, d=13, 19,008 samples):** `wdrain` 83%, `wclose` 10%, `pcrec_width_walk` 7%, everything else under 0.5%. All are the `width` fact's frontier walk (src/facts/kset.c): `pcrec_width_walk` (kset.c:385) steps the closed frontier one byte at a time (`wadvance`, kset.c:187) and each step re-closes the whole frontier over epsilon (`wclose` kset.c:166, `wdrain` kset.c:112). For an unbounded pattern (every `+` nest is) the frontier never empties, and the loop only stops at the bound `if (j > nfa->n)` (kset.c:408): n+1 steps, each costing the size of the frontier closure, which itself grows with the copied body. There is no fixpoint test: once the frontier set stops changing, bmin is settled and bmax is unbounded, but the walk goes on to n. Called from src/facts/facts.c:404 (`PF_WIDTH`).
**Fix shape (class level; not built):** stop the walk when the closed frontier repeats a set already seen (or when it reaches the first revisited generation), or prove a state-count-free bound; a named CPU-time test in the growth sweep keeps it. Not the reducible-nest fold, which belongs to [SPELLING-INV].
**Premise note:** the manager's 41 MB of emitted C at d=15 was not reproduced with this pattern in the shipped default (16 KB at d=9..14); it comes from the sweep's own cell configuration (limits lifted), not measured here.
**Fixed (lane/k159fix, 2026-11-22, not landed):** `pcrec_width_walk` stops when the closed frontier's consuming SET repeats one seen earlier. That set is all the walk carries (`wadvance` reads nothing else, and each step's `accept` comes from the same closure), so from a repeat the sequence cycles: the frontier never empties (bmax `PCREC_W_UNBOUNDED`, what the walk returned past n) and no new first accept appears (bmin as found). The repeat is found by Brent's checkpoint (the set at depths 0, 1, 2, 4, …, compared exactly, membership stamps, memory one set); the `j > nfa->n` exit stays as the backstop. Same answers, by construction and by measurement (the `width` fact over the corpus and 400 bench patterns, and emit_sweep's zero movers: docs/dev/lanes/k159fix_report.md). Witness CPU: d=13 4.74 to 0.02-0.03 s, d=14 20.2 to 0.07 s, d=15 0.2 s. Guard: run_facts_checks.sh `[facts-width-cpu]` (d=14 under a 5 CPU-second watchdog bound), sabotage S3505. The k-set walk is bounded by `PCREC_PREFIX_K_MAX` and `pcrec_land_char` already memoizes its mid-character frontiers, so neither shares the defect.
**Still quadratic (review r81 COMPLEXITY-1, 2026-11-22):** the stop cannot fire on ACYCLIC or LATE-cycle families (e.g. `q(?:a|bc){N}`: walk 0.089 / 0.333 / 1.338 s at N=2000 / 4000 / 8000, x4 per doubling, identical on BASE): the walk is linear only where the frontier cycles early. Plan row [WIDTH-PATH-BOUND].
**Amended (2026-12-22, lanes quadwalk and quadwalkfix):** the repeated-frontier stop and the quadratic above are gone. The width is now a shortest path and a longest path over components, each state once ([KSET-QUAD], [WIDTH-PATH-BOUND] closed; src/facts/kset.c `width_max`).

## K153 — OPEN (found 2026-11-21 by lane specfix, the repaired spec-first suite tests/spec_mod0 check10; plan row [K153-QUANT-REGISTRY]) — 13 registry rows say a construct cannot be quantified where libpcre2 quantifies it

**Witness:** registry `quantifiable=no` on `\1`..`\9`, `\k<name>`, `\g{-1}`, `(?P=n)` and `(?(1)..)`; with a target group in the probe, libpcre2 accepts each quantified form, and pcrec itself accepts `(a)\1*`. So the registry DATA is wrong (what the compiler does is not): a reader of `--list-syntax` is told something false. Carried as a ratchet in tests/spec_mod0/known_findings.inc (fails when stale). Fix: the registry rows' data under src/parse, with the spec suite's ratchet emptied in the same change. Tier: D26 "whether a construct is REAL" is exact, so this is a real defect, small.

## K152 — FIXED (landed on main f9b1b21eb, 2026-11-21, from lane/k152r67; found by review 2026-11-20 r64 k147fix DEPTH-2, pre-existing; plan row [K152-NFA-DEPTH]; the next lane of the K146/K147 family) — a legal 250-deep non-capturing multi-atom-branch nest kills pcrec_compile on the budget thread

**Witness:** `^(?i:` + `(?:abc|abd` x249 + `abe` + `)*` x249 + `)|b$` (nesting 250; 251 is refused by name): `pcrec_compile` DIED, rc 139, on the 442,368-byte budget thread (tests/thread/run_compile_stack.sh's driver), at lane/k147f2's base ceae6bcab and at the review's SUBJECT and BASE alike; 452,080 B on an 8 MB thread. Reproduced 2026-11-20 by lane k147f2 on the 442,368-byte thread (rc 139). Without the `^(?i:...)|b$` wrapper the plain nest compiles at 440,176 B (440,560 B with a trailing element): 0.5% under the budget.
**Cause (review r64, unverified by gdb):** limits.md §3.10¶3 attributes the peak of this shape to the NFA construction (about 1.7 KB per level, against 0.95-1.3 KB for the other families); the compound route adds about 13 KB over the plain compile (the compound route's own cost, ¶3), which takes the 440 KB shape past 442,368. The trigger is at least two atoms per branch (`(?:ab|ac…ad)*` costs the same), capturing or not.
**Trailing-element witness (lane k147tri, 2026-11-20):** `litpost`, `(abc|abd…abe)*d` nested 250 deep (the nest with one trailing literal), measured 440,560 B on this box (gcc 15.2.0, 99.6% of the 442,368-byte budget) and DIED, exit 139, on the budget thread in cloud run 44839634768 (shard 9, test-stackdepth, branch cloud/main/test/k147f2-test @ ee54fdcd5): CI's compiler needs more than this box's. It is OUT of tests/thread/run_compile_stack.sh's DEPTH_FAMILIES (it has no headroom, so it cannot be expected to pass) and comes back with the fix; the trailing position stays covered by `optaltpost`, `(?:a|b…c)?d`, 312,560 B (29% under the budget).
**Fix shape (class level):** rides the K146/K147 general depth mechanism (`PCREC_OWN_FRAME` on the recursive arms of the NFA builder, docs/dev/guide/coding.md), with DEPTH_FAMILIES rows for the plain and the compound-route shape (tests/thread/run_compile_stack.sh has no expected-fail form today, so the row waits for the fix); until then the headroom promise of limits.md §3.10¶2/¶5 excludes this family and K148, and says so.

**Fixed (lane/k152fix, 2026-11-21, not landed):** cause confirmed by gdb at base 2b4e56eab (the plain nest, crashed on a 420,000-byte thread): 976 `compile_ast` frames of 384 B (89.7% of the stack) and 244 `frag_star` frames of 128 B (7.5%), i.e. four dispatcher frames per level, about 1.66 KB; the dispatcher (src/ir/nfa.c) inlined every arm and `trie_key`, so each level paid the union of their locals. Fix: the family's mechanism, `PCREC_OWN_FRAME` on every arm (`nfa_cat`, `nfa_alt`, `nfa_rep`, the leaves `nfa_class`/`nfa_ctx`/`nfa_wclass`, the recursing `nfa_eol`/`nfa_splice`, the atomic arm's row read `nfa_erase_by_row`, and `trie_key`), and ONE recursion site in `nfa_cat` instead of one per loop (frames: dispatcher 384 to 32 B, `nfa_cat` 176 B). At depth 250 on the budget thread: the witness 306,032 B (base: dies; 452,080 B on 8 MB), the plain nest 293,744 B (base 440,176), `litpost` 317,744 B (base 440,560); `(?:a|b…c)*` fell from 344,176 to 229,904 B too (the same builder). Zero emitted-byte movers (emit_sweep vs 2b4e56eab). DEPTH_FAMILIES rows `nclitrep`, `litpost`, `nclitpost`, `litcompound`; sabotage S3470; limits.md §3.10 restated. (Review r67, 2026-11-21: 317,744 B is the worst of the K152 families, not of all; the measured worst is the pre-existing wrapper shape `^(abcdefghijklmnopqrstuvwxyz|abcdefghijklmnopqrstuvwxy_(...abe)*)*|b$`, 319,504 B, limits.md section 3.10 paragraph 3; the stale sabotage anchors S1100, S14 and S1176 were re-anchored.)

## K151 — FIXED 2026-12-21 (lane earlyrefuse, merged fc26015de) (found by lane growsurv, 2026-11-20, KR-E; filed by lane growfile; plan row [K151-CALLCHAIN-MEM]; closed: plan_completed.md) — a chain of mutually linked call targets spends gigabytes in vm_build_region_saves before any refusal

**Witness:** `(?<g0>a(?&g1)?)(?<g1>a(?&g2)?)` ... `(?<g{N-1}>b)` (N groups, each calling the next; growsurv gen.py kind `calls_chain`): N=160 refuses (rc 1, size) in about 2 s; N=200, 250, 320 and 1,000 are killed by `scripts/watchdog -m 2g` (rc 122, more than 2 GB; the survey saw more than 2.9 GB in 2 s at N=1,000). Re-checked 2026-11-20 on main 6134c8e8a and on lane/k146land: identical (not touched by the K146 fix). `--engine=vm` the same; `--engine=dfa` refuses by name.
**Cause (survey):** `vm_build_region_saves` (src/gen/emit_vm.c about :8172) loops `for k < nstate` inside `for j < nt` inside `for i < nt`, with `pcrec_callgraph_reaches` per (i,j): O(targets^2 x slots) time and arena. The splice budgets (`PCREC_MAX_SPLICE_NODES` 512, `PCREC_MAX_SPLICE_TOTAL` 8,192) count splices, not this table, and the emit-size refusal fires only below N of about 200 (limits.md §3.3.1 promises "never exhaust memory").
**Fix shape (class level):** the fix joins the general depth/size mechanism: a refusal ceiling checked BEFORE the table is built (targets x slots against a named limit, with a limits.md row), and a growth-sweep row for it ([GROWTH-SWEEP]). Compile MEMORY, not stack; no answer moves.
**Fixed (lane earlyrefuse, 2026-12-21).** The tables are gone: what a call target reaches is walked when asked (`vm_reach`, src/gen/emit_vm.c) over the call graph's edges, targets in one cycle share one save list, and the call graph itself keeps edges and its condensation where it kept a targets-by-targets matrix (src/opt/callgraph.c). What is left is the size of the artifact, targets times saves restore lines, and that is refused by the EXISTING emitted-code limit from a lower bound (`pcrec_size_floor`; limits.md §8.1¶5): no new limit. The bound also stops an attempt whose program TEXT passes three times the limit: `a*b` × 160,000, the longest text that is still compiled, 1.5 GB to 238 MB. It does not cover every refusal by size (corrected 2026-12-21, review r274 F3): work done before the program is written, and the complete second run of a compile that a retry rescues, are K196, K197 and K198. N = 1,000 calls: over 3 GB to 6 MB. No answer and no emitted byte moves. Rows: tests/growth `calls_past`, `calls_ring`, the MEMORY arm of tests/thread/run_compile_stack.sh.

## K150 — FIXED (2026-12-21, branch lane/lmspine: `lm_prefix_facts`, src/gen/lmwalk.c, folds each element once and the prefix spine is built once, for the chosen candidate; tests/thread/run_compile_stack.sh MEMORY arm; tests/growth `memory/lm_*` are limit pairs at the emitted-code limit; sabotages S4756, S4757; docs/dev/lanes/lmspine_report.md. Found by lane growsurv, 2026-11-20, KR-D; filed by lane growfile; plan row [K150-LMCAT-QUADRATIC]) — the landmark walk rebuilds a fresh CAT spine per candidate: quadratic compile memory with no refusal

**Fixed:** `(?:a|b)` x 1,000 / 2,000 / 4,000 peaks at 16 / 32 / 90 MB (was 168 / 644 / 2,540) and x 5,000 at 129 MB (was 3.46 GB). The copied spine was one of two quadratic terms: every candidate also lowered its whole prefix to an NFA again. No new limit; no emitted byte moved; the emitted-code limit refuses from 7,744 elements, as before.

**Witness:** `(?:a|b)` repeated N times (kind `cat_ncgrp`; also `[ab]` x N, `(?:a|b)(?:c|d)` x N): peak RSS 11 MB at N=1,000, 766 MB at 2,500, 3.46 GB at 5,000, over 4 GB at 4,000 for the other two shapes (growsurv probe log; not re-measured to a peak here: N=3,000 and N=5,000 compile under a 6 GB cap on main 6134c8e8a and on lane/k146land, no refusal). The emit-size cap fires only from about N=8,000, after the memory is spent.
**Cause (survey):** `lm_cat` (src/gen/lmwalk.c:70), called per candidate from `lm_walk_pre` (lmwalk.c:309) through `pcrec_lmwalk_admits` (src/core/compile.c:556), builds a new left-nested CAT spine of the candidate's prefix: N^2/2 AST nodes.
**Fix shape (class level):** the fix joins the general depth/size mechanism: build the prefix once and share it (or walk the original spine with an index), and/or bound the work with a named ceiling and a refusal; add a memory family to [GROWTH-SWEEP]. Same file as K148.

## K149 — FIXED (landed on main 0016d430f, 2026-11-20, from lane/k147tri; filed as K147's second shape, see K147; found by lane growsurv, 2026-11-20, KR-B; filed by lane growfile; plan row [K147-POSSESSIFY-DEPTH] gains this shape) — SECOND SHAPE OF K147: `(abc|abd(…abe))*` kills pcrec_compile in first_of with NO backreference

**Witness:** `(abc|abd` repeated N times, `abe`, `)*` repeated N times (kind `e_lit3`): SIGSEGV (rc 139) at N=200, 225 and 250 on the budget stack; N=150 and N=100 compile. Re-checked 2026-11-20 on main 6134c8e8a AND on lane/k146land (K146 fix): identical, so the K146 branch does NOT fix it. growsurv saw about 936 `first_of` frames in gdb.
**Cause:** the K147 function family (src/opt/possessify.c `first_of`/`text_first`, literal-alternation text of nested groups), reached without the backreference K147's witness needs. K147's text names `\1` as the trigger; a fix tested only on K147's two shapes would leave this one.
**Fix:** rides K147 (the same general depth mechanism, `PCREC_OWN_FRAME`); add a DEPTH_FAMILIES row for this shape with K147's two. Filed as its own entry only because K147's text lives on lane/k146land and not yet on main: the landing should append this witness to K147 as its third shape.

**Fixed (lane/k147fix):** with K147 (see its Fix). Measured at that lane's base e8a3d72b4 with the harness's driver: N=237 compiles at 442,216 B and N=238 dies, so growsurv's N=200 death (taken before K146 landed) no longer reproduced; after the fix 317,504 B at depth 250, DEPTH_FAMILIES row `litrep`. Its peak at base also ran through `ss_walk` (src/facts/startset.c) and `gk_build`/`pss_walk`, which the fix shrinks too.

## K148 — FIXED (2026-12-21, branch lane/lmspine: `lm_flatten` and `lm_maxw`, src/gen/lmwalk.c, walk both spines with `PCREC_SPINE_EACH`; tests/thread/run_compile_stack.sh WIDTH rows w8-w10; tests/growth `spine/z_*` lost their `red`, `spine/z_mid` added; sabotages S4753-S4755; docs/dev/lanes/lmspine_report.md. Found by lane growsurv, 2026-11-20, KR-A; filed by lane growfile; plan row [LM-SPINE-DEPTH]) — a long run of zero-width assertions overflows the compile thread's stack in lm_maxw/lm_flatten, and limits.md says it cannot

**Fixed:** the recursion is now only into an element that is itself a concatenation, so its depth is the group nesting. `lm_maxw` recursed on the alternation spine too (145 KB at 4,000 unfactorable alternatives, 40 KB now). The five families compile to the NFA-state limit (131,067 elements) on the budget thread at a constant 38 to 40 KB of stack. No emitted byte moved.

**Witness:** `x` + `\b` x 30,000 + `y` (kind `z_b`), and `(?=a)` x 14,000 + `a` (kind `cat_look`): `pcrec_compile` dies with SIGSEGV (rc 139) on the budget stack; `(?=a)` x 9,000 compiles, x 12,000 dies (the survey's threshold: about 13,000). Re-checked 2026-11-20 on main 6134c8e8a AND on lane/k146land: both die, so the K146 fix does not touch it. gdb (survey): about 13,000 `lm_maxw` frames at 33 B each. On an 8 MB stack it passes to 100,000 `\b`. Also under `-e utf8`, `--no-captures`, `-i`, `--engine=dfa`.
**Cause:** `lm_flatten` (src/gen/lmwalk.c:57) recurses on both children of the CAT spine and `lm_maxw` (lmwalk.c:80) on `l` along it; the frame is small but the depth is the spine LENGTH, which no cap bounds. `docs/spec/limits.md` §3.10¶1 ("a run of assertions of any length costs no stack per element") is therefore FALSE; the fix lane owns the spec hunk (not edited here). The plan row [LM-SPINE-DEPTH] said "unreachable today"; it is reachable on main.
**Fix shape (class level):** the fix joins the general depth/size mechanism: descend the spine iteratively (`PCREC_SPINE_EACH`, docs/dev/guide/coding.md) and recurse only into items hanging off it; add the length family to [GROWTH-SWEEP] (and a WIDTH row that puts the run BETWEEN two class items, which the existing `\b`/`\A` rows do not).

## K147 — FIXED (landed on main 0016d430f, 2026-11-20, from lane/k147tri; found by review 2026-11-20 r62 k146fix DEPTH-3/DEPTH-4, pre-existing; plan row [K147-POSSESSIFY-DEPTH]; the next lane of K146's family) — possessify's first_of/text_first recursion kills pcrec_compile on `(a|b(a|b…\1)*)*`

**Witness:** a quantified capture nesting in its alternation's second branch with a BACKREFERENCE at the core, `(a|b` repeated N times, `\1`, `)*` repeated N times: `pcrec_compile` dies with SIGSEGV (rc 139) at N=174..250 on the 442,368-byte compile thread; N=173 compiles (hw 441,096 B). With one backreference per group, `(a|b` x N, `\1\2…\N`, `)*` x N, it dies from N=26 (N=25 hw 420,744 B, N=24 391,352 B), and from N=14 on musl's 128 KB thread: the stack grows about quadratically, not linearly, in the nesting (about 2,450 B per level for one backreference). Re-run at lane/k146f2 and lane/k146fix; BASE is identical (pre-existing, outside the K146 diff). libpcre2 10.46 compiles both (`OK 250`; `M 0 4 …` on `bbaa`), so this is a compile crash on an accepted pattern. Variants that also die at 250: `(a|b(…\1)?)?`, named groups with `\k<x0>`, `*+`, `*?`; unquantified `(a|b(…\1))` fits at 381,928 B.

**Cause (per r62's gdb, not re-run here):** the frames are `first_of` / `text_first` in src/opt/possessify.c: the capture fact re-walks the nest from the innermost level at every level (its self-recursive walks hold 232-392 B frames: first_of 392, text_first 328, item_first 312, gk_build 312, ps_node 232). docs/spec/limits.md §3.10¶1 names this as the one exception to "nesting and nothing else".

**Fix shape (class level):** the SAME general depth mechanism as K146 (`PCREC_OWN_FRAME`, [DD-10]; internal.h's two uses): keep each recursive walk's descent frame small and move per-level scratch into marked off-path leaves, then make the capture fact's re-walk not quadratic if the frame split alone does not bring the quadratic case under the budget; add DEPTH_FAMILIES rows for both shapes (`\1` core and `\1…\N` core) and take [LINT-FRAME] first or in the same lane, since this fix needs the same guard (K146's r62 UNLOCK-1).

**Family survey (r62 UNLOCK-2; direct self-recursion only, frame >= 160 B, a floor; which are on a depth-250 path is not measured):** parse_src 1768 / closure_walk 600 / config_walk 568 (parse/rxt_source.c, .rxt sources, not pattern nesting); first_of 392, text_first 328, item_first 312, gk_build 312, ps_node 232 (opt/possessify.c); compile_ast 328 (ir/nfa.c); ss_walk 296 (facts/startset.c); q_rewrite 264 (opt/derive.c); emit_region_items 264 (gen/emit_subst.c); co_walk 232 (opt/callout.c); vm_emit_node 232, vm_rev_emit 200 (a fourth per-level switch in emit_vm.c with inline arms, unchanged by K146); rb_walk 200; trie_build 200; vm_isl_words 168. Members of the family so far: req.c rb_* marks, l1ttri's rb_zero_item_into split, K146. The possessify walks (5 members) are the first place to look.

**Second shape (K149, found by lane growsurv 2026-11-20):** `(abc|abd(…abe))*` kills pcrec_compile in first_of with no backreference; see K149.

**Fix (lane/k147fix):** `first_of` and `text_first` are one fold, `first_eval` in src/opt/possessify.c, run on an EXPLICIT stack of arena-owned frames on the walk's `Fq`, so neither the nesting nor arm B's capture fact re-entering the fold costs C stack; the evaluation order is the recursion's, child by child (arm B's memo is order-dependent). The quadratic RE-WALK is not removed: it is bounded by `PCREC_MAX_POSS_REF_DEPTH` (64) and now costs arena frames, not stack; computing CAP(g) once per node would change which groups a cycle sees in progress, so it is not answer-identical by construction. With the fold off the stack the next walks on the path were given small frames the K146 way: `gk_build` (an out-parameter and its class arm `gk_class` in its own frame), `pss_walk` (arms `pss_cap`, `pss_atomic`, `pss_cat`, `pss_cat_step` in their own frames), `pss_rep` (`pss_rep_ctx`), and `ss_walk` in src/facts/startset.c (an in/out accumulator, `ss_class`). At depth 250 on the budget thread: `\1` core 257,552 B (base: dies from 174), `\1…\N` core 257,552 B (base: dies from 26), K149's shape 317,504 B (base: dies from 238); `(a|b(a|b…c)*)*` fell from 353,512 to 257,552 B. Zero emitted-byte movers (emit_sweep vs a clean e8a3d72b4 build, all streams, and a 3,155-pattern generated backreference differential). DEPTH_FAMILIES rows `brefrep`, `brefsrep`, `litrep` and `ncaltrep` (the new measured worst, 344,176 B, unchanged by the fix); limits.md §3.10 restated.

## K146 — FIXED (landed on main adea38104, 2026-11-20, from lane/k146land; found by review 2026-11-19 r58 l1tail IDENT-1, pre-existing; plan row [K146-VMCOST-DEPTH]) — quantified nested lookarounds overflowed the compile thread's stack in vm_cost and the VM emitter

**Witness:** `(?=a|b` repeated N times, then `c`, then `)*+` repeated N times: `pcrec_compile` dies with SIGSEGV (rc 139) at N=180 and N=250 on the 442,368-byte compile thread; N=179 compiles. Re-run by the r58 coordinator at lane/c4scope 3a707deaa (and present before L1: not introduced by it).

**Cause (confirmed by the fix):** `vm_cost` / `vm_cost_rep` and the VM emitter's `vm_emit_node` (src/gen/emit_vm.c) inlined their recursive arms, so every nesting level paid the union of the arms' locals (about 2 KB per level).

**Fix (lane/k146fix, r62 fixes on lane/k146f2):** 21 `PCREC_OWN_FRAME` marks in src/gen/emit_vm.c (the recursive arms of `vm_emit_node` and `vm_cost`, and three off-path helpers); DEPTH_FAMILIES rows `lookrep` and `altrep` in tests/thread/run_compile_stack.sh; limits.md §3.10 restated from the measured worst (`(a|b(a|b…c)*)*`, 353,512 B at depth 250); zero emitted-byte movers. The same crash class in possessify's walk is K147.

## K145 — FIXED (2026-12-23, lane oldchecks; found by lane s2d27land 2026-11-14) — `tests/harness/verify_rxt.py` ran the pattern of an `oracle none` block and hung

**Witness:** `tests/litscan/d27/partd_required.rxt` block F4 (`(x?)([a-z]+)+eeeeeeee~#~#~#~#.[0-7]{32}\1`, subject with no byte 0-7) carried `oracle none python re backtracks exponentially ...`; verify_rxt.py hung on it (python `re` backtracks 2^37 partitions). The landing lane worked around it with a `# pcre2-only` annotation line and kept the `oracle none` line; the keyword census then refused the line (`oracle` is a word the grown grammar wants as a keyword, a COLLISION), so the line was removed and the reason moved into the comment. **Not fixed:** verify_rxt.py should honour a not-python-judgeable marker without ever evaluating the pattern in `re`. Tooling only; no answer moves.

**Fixed:** a block carrying `oracle none` is a counted skip (`oracle-none`) and its pattern is never compiled or run (rxt_format.md §3.1¶2). The path this entry names, `tests/litscan/verify_rxt.py`, does not exist; the script is the harness one run over litscan's files. Checks: rxtsource K145 rows, sabotage S5166.

## K144 — OPEN (found by lane ucpu3fix, 2026-11-10; no fix lane) — an empty `\B` match between two ill-formed UTF-8 units: pcrec finds (2,2) from startpos 0 and 1, libpcre2 finds none from there

**Witness:** `\B` (UCP or not) over `61 c3 c3 61` under `-e utf8`: pcrec gives (2,2) from startpos 0, 1 or 2; libpcre2 10.46 under MATCH_INVALID_UTF gives no match from 0 or 1, and (2,2) from 2. Every engine and the char-step DFA alike; pre-existing (the BASE non-UCP `\B` is identical). Arguably a PCRE2 inconsistency: a search from 0 misses what a search from 2 finds. Spec: match_api.md §9.5¶2a. Repro cells: the header of tests/utf8/island_illformed.rxt. **Owner:** a pcre2-reader note on whether it is a PCRE2 bug (D26 addendum: compatible unless a PCRE2 bug); then follow the standard and file upstream if so.

## K143 — FIXED (f6b360cfe, 2026-12-01, lane vlbbuild, on main with the merge of [VLOOKBEHIND] stage 2; triaged by lane lbcount, 2026-12-23; found by review 2026-11-10 r6 vlb4 RDY-3; drafted by lane vlbrev52; fix rides [VLOOKBEHIND] stage 2 V1) — a call cycle through a lookbehind nested in a LOOKAHEAD compiles; libpcre2 refuses it, and the matcher gives up

**Witness:** `((?=(?<=(?2))))(a(?=(?<=(?1))))`: libpcre2 10.46 REJECT 125 @4. pcrec at main d600e06fc COMPILES it (K127's length walk, `cg_length_calls`, returns at every lookaround, so it never meets the lookbehind inside the lookahead). The `--emit-main` matcher (gcc -O1) answers no match on `a` and `ba`, and GIVES UP (`frames`, rc 3) on `aa` and `aaa`: the call cycle at match time stops at the frame budget. Offset twin: `((?<=(?2)))(a(?=(?<=(?1))))` is libpcre2 @1, pcrec @16. docs/dev/lanes/vlbrev52_evidence/k_calltwin_run.out, cells52_rdy3.out. Accept-set tier (G1). **Fix:** [VLOOKBEHIND] stage 2's judging walk meets lookbehinds nested in lookaheads (vlookbehind.md §6.2.1, §6.2.2); gate 7 pins both cells, SV17 plants the descent.
Note 2026-12-21 (lane rowclose): the witness and its offset twin are now refused at libpcre2's offsets (@4, @1) by the main tree's build of 2026-12-20; the fixing commit was not identified and the title is unchanged, so this needs a triage look. [VLOOKBEHIND] is closed.
**Triage (lane lbcount, 2026-12-23): fixed by f6b360cfe** (the judging walk): built at that commit both cells refuse at @4 and @1; at its parent 8ff7e28c9 the witness compiles and the twin refuses at @16. A family of 10,128 two- and three-group call cycles through lookbehinds in lookaheads (tests/lookaround/lb_cycle_check.py, opt-in) agrees with libpcre2 10.46 on every verdict and every offset; 8ff7e28c9 is wrong on 3,006 of them. Pinned by tests/reject (both cells, with their offsets) and `perr 4` in tests/lookaround/d27/vlb2_refuse.rxt.

## K142 — OPEN (found by review 2026-11-10 r5 vlb3 G17 and r6 vlb4 DC-3; drafted by lanes vlbrev51, vlbrev52; not scheduled) — a lookbehind's refusal reason follows pcrec's rule-table order, not libpcre2's first-written branch

**Witness (D26 tier 2: which sentence; no answer moves):** `(?<=(?:b{60000}){2}|c+)x`: libpcre2 10.46 REJECT 187 @0 (the first branch's ceiling); pcrec at 3a190b8d7 prints the unbounded sentence (the last branch, via the last-written-first loop). After [VLOOKBEHIND] stage 2: `(?<=(?:a{40000}){2}(?:a+){0})y` (libpcre2 187 @0; pcrec "unbounded", order 4 before order 6) -- that witness AGREES since lane vlbfix2 (2026-12-02: a `{0}` section is width 0, so the branch is 80000 and pcrec prints the ceiling sentence @0); the first witness stands. Both sentences are true. Evidence: docs/dev/lanes/vlbrev51_evidence/cells51.out, vlbrev52_evidence/cells52_order.out. **Fix:** (a) flip `la_widths`' loop to first-written-first; (b) print the judging walk's stop kind instead of the rule table's first row (stage 2's walk carries it). Each is a reject-table byte move (the manager's call). WHICH lookbehind is reported among deferred lookbehinds is not on this row: stage 2's judging walk follows libpcre2's order (review r6 vlb4 RDY-1, ruled).

## K141 — OPEN (found by review 2026-11-10 r5 vlb3 G5 and r6 vlb4 RDY-5; drafted by lanes vlbrev51, vlbrev52; not scheduled) — a deferred lookbehind width refusal loses to diagnostics raised before postresolve; libpcre2 reports the first lookbehind's fault

**Witness (D26 tier 2: which error, which offset; no answer moves):** at main 3a190b8d7, call-bearing lookbehinds: `(a)(?<=(?1)|b+)(?<=c+)x` refuses @15 (libpcre2 125 @3); `(a)(?<=(?1)|b+)x\2` gives the `\2` resolution error @16 (libpcre2 125 @3); `(a)(?<=(?1)|b+(?C1))x` gives the callout sentence @14 (libpcre2 125 @3); under `--engine=dfa`, `(a)(?<=(?1)|b+)x` gives the VM-only refusal. [VLOOKBEHIND] stage 2 widens the class to every reference-bearing lookbehind (vlookbehind.md §6.2.4; gate 7 pins the post-stage-2 answers), so also `(?<=b+\1)(c(?<=d+))x` (libpcre2 @0, pcrec @11) and, through stage 2's hold of a nested refusal (vlookbehind.md §6.2.2 step 6), cells that agree at HEAD: `(a)(?<=\1(?<=c+))x\2`, `(a)(?<=(?1)(?<=c+))x\2` (libpcre2 125 @9, @11), `(a)(?<=\1(?<=c+)(?C1))x`, `(a)(?<=\1|(?<=c+))x\3`. Evidence: docs/dev/lanes/vlbrev51_evidence/pcrec_head51_misc.out, cells51b.out; vlbrev52_evidence/. **Fix (not scheduled):** record the first parse-time fault's offset and let postresolve's refusal win when its lookbehind comes first in written order; a reject-table byte move.

## K140 — WITHDRAWN (owner ruling 2026-12-02, "zero-count-accept: width": not a defect; found by review 2026-11-10 r3 vlb2 F5, widened by lanes vlbrev5 and vlbrev51, 2026-11-10) — a lookbehind whose length reaches an unbounded construct under `{0}` compiles; libpcre2 refuses it (err 125)

**Withdrawn:** the owner ruled that a `{0}` section is width 0 inside a lookbehind (pcrec accepts more, D26 floor addendum; pattern_language.md §7.4¶5). [VLOOKBEHIND] stage 2's lexical bound, the fix below, is reverted by lane vlbfix2 (docs/dev/lanes/vlbfix2_report.md); every witness below compiles again, with the answers of the pattern with its `{0}` sections deleted, and the reference and call forms stage 2 added compile too (`(a(?1){0})(?<=\1)x`). The text below is the record.

**Witness:** at main eb83f0902, pcrec compiles `(a(?1){0})(?<=(?1))x` (matches `aax` at 1..3), `(?(DEFINE)(?<g>a(?&g){0}))(?<=(?&g))x`, `(a(?1)?)(?<=(?1){0}x)y`, and with no call `(?<=(?:a+){0}x)y`, `(?<=(a+){0}x)y`, `(?<=(?:a|b+){0}x)y`, `(?<=(?:(?:)*){0}x)y`, `((?<=x(?:\1){0})a)`, `(?J)(?<n>a)(?<n>b)?(?<=x(?:\k<n>){0})y`, `(?<=(?:\1+){0}x)(b)y`; libpcre2 10.46 refuses every one (err 125). docs/dev/lanes/vlbrev5_evidence/ (pcrec_head.out, cells*.out), vlbrev51_evidence/. An ACCEPT-SET divergence (pcrec accepts more), not a wrong answer: each artifact's answers are those of the pattern with the `{0}` item deleted. Cause: pcrec's lookbehind boundedness is arithmetic (`pcrec_sat_mul(0, UNBOUNDED) == 0` in src/opt/mrl.c's `A_REP` arm, and the published callee width of a recursive group under `{0}`), while PCRE2's is lexical. **Fix:** rides [VLOOKBEHIND] stage 2 (docs/design/vlookbehind.md §6.2.1, the lexical bound `hb`: a repeat maximum of 0 counted as 1 for the unbounded refusal only; lengths keep 0); `hb` must NOT reach a `(?(DEFINE)...)` body (libpcre2 skips it: `(?<=a(?(DEFINE)(?<g>b+)))x` ACCEPT; §6.2.1's definition-only mark). It refuses patterns that compile today (a G1-over-G2 exception, §0 G1); the stage-2 build counts them in the corpus (0 expected). Sabotage SV3. The stated `{0}` CEILING divergence (`(?<=(?:a{30000}b{35536}){0}x)y` compiles, libpcre2 187) is the G4 ruling, a spec line, not this row.

## K139 — FIXED on lane/altbuild (2026-11-06, lane altbuild2, pending merge; found by lane altbuild, 2026-11-06; manager ruling R4 in docs/dev/lanes/altbuild_rulings.md) — the VM island refused wide alternations the chain accepts (the cap guard's own failure)

**Witness:** at main 80341284e with `-fno-altcls-factor`, the cap-guard ladder's rungs N=300 and N=340 were REFUSED with the island and ACCEPTED under `-fno-alt-island`; after the alternation owner (stage 2b) the same holds under the owner deny pair, and at the DEFAULT flags for 1,000 random eight-letter words under `--engine=vm` (518,578 code bytes with the island, 444,706 without) and six concatenated 200-word alternations (576,059 / 399,981). Pre-existing on main. Refusal, not a wrong answer. **Not fixable in the guard:** both of its inputs are estimates measured to be off by up to ~6x in either direction (docs/dev/lanes/altbuild_evidence/k139_probe.tsv), and the ruled guard tightening regressed dense sets whose island fits where the chain is refused. **Fix:** one declared row, `drop-islands`, in the size-cap retry table (`fit_rungs[]`, src/core/compile.c; docs/spec/limits.md §8.4 rung 6, §8.5¶1b): a VM attempt with an island that is refused on a size cap retries with `PCREC_NO_ALT_ISLAND`, the caller's own `-fno-alt-island` artifact (byte-identical, measured, when no earlier rung fired). It is the LAST VM rung, after the handoff and prefilter drops (lane altfix, review r5 altcode EMIT-2: placed first, it dropped the islands of a 400-word set whose prefilter drop alone fits, 259K -> 20.9M instructions). The in-emitter guard is unchanged as a speed shortcut (a candidate for deletion under [ISL-PRICE]). Retry cost on the witnesses: ~1.6-2x the direct `-fno-alt-island` compile (55.7 vs 35.5 ms ladder N=300; 111.9 vs 56.7 ms the six-alternation set). A pattern the retry does not fit either pays the same: 3,000 random words under `--engine=vm` measured 2.30x the direct `-fno-alt-island` compile's instructions and 1.84x the base's, and is refused quoting the island-free artifact's figure (950,970 code bytes) rather than the island's (1,473,456) (review r5 altcode TRD-4; a cheap hopeless-case skip is a plan row, held until a caller measures the cost). Tests: tests/island/run_island_tests.sh section 11 (ladder under the deny pair, the 1,000-word retry cell, the dense keep-the-island cell); tests/codegen/run_fallback_table.sh seq-isldrop/seq-islref/seq-islnone/note-isl; sabotage S1894.

---

## K138 — FIXED on lane/memfn-s2a (2026-11-06, lane s2ak138, commit 535a2e78d, pending merge; found by the kit's span_cards review, 2026-11-06, CONTRACT-5) — a measurement set with value_e6 > MF_MEASURE_MAX loads, then every compile against it is an "internal error"

**Witness:** a committed-shape set row with `value_e6` = 2e15 (digest fixed up) passes the set loader; compiling 3 patterns against that set gives rc 1 `internal error: the memfn kit refused ...`; control (in-range value) rc 0. Re-run by the review's verifier (docs/dev/reviews/2026-11-06-r4-memfn-span-cards.md on lane/memfn-k1102 @ 568ce6721, row CONTRACT-5). The bound exists only kit-side; pcrec's loader (docs/spec/measures.md, measure_sets §7 refusal rows) has no refusal row for an out-of-range value, so a bad set surfaces as an internal error at compile instead of a clean load-time refusal. Fix (pcrec side): a §7 refusal row for value_e6 above MF_MEASURE_MAX (read from the seam, not copied), spec hunk in the same change. The kit adds the same for the new noise field in its S2a.

**Fix:** the row loader (src/core/ks_measures.c) refuses |`value_e6`| past `KS_MEAS_MAX` (10^15, both signs: the kit's accept range, memfn/src/compose.c) at load, with measures.md §2.2¶3's sentence and a §7 row; `_Static_assert(KS_MEAS_MAX == MF_MEASURE_MAX)` in src/gen/memfn_sites.c (the product TU that sees both headers); bad fixtures `value-bound` and `value-bound-neg`; sabotage S2912.

---

## K137 — FIXED (lane vlbbuild, 2026-11-06, abi 95 -> 96; found by lane vlbrev4, 2026-11-06) — the retry advance's [K49] comment is emitted under `-e utf8 -fno-comments`

**Witness:** any pattern whose VM retry advance takes the utf8 path, compiled with `-e utf8 -fno-comments`: the emitted C still carries the advance's [K49] comment text, contradicting enc.h's D112 note (comments are a doc pair dropped by -fno-comments). Measured by lane vlbrev4 (docs/dev/lanes/vlbrev4_report.md, observations). Pre-existing; no answer effect. Fixing it changes emitted bytes under that flag pair, so it is an abi event (D76/D94): ride the variable-lookbehind stage-1 build, whose new step's prose is a D112 doc pair at the same site.

**Fix**: the advance's prose is now the backend's own D112 doc half (`advance_doc` in `PcrecEnc`, src/enc/enc.h; `advance_utf8_doc` in src/enc/enc_utf8.c), rendered by `pcrec_enc_advance_doc` and emitted through `PCREC_CMT_NONESSENTIAL` (src/gen/emit_vm.c). Comments are off by default, so the movers are every default `-e utf8` VM artifact with a retry loop (five comment lines gone); byte artifacts and `-fcomments` artifacts are byte-identical (measured on `a*`, both encodings, all three comment settings). Commit: the vlbbuild landing (see docs/dev/lanes/vlbbuild_report.md).

---

## K136 — OPEN (filed 2026-11-02, lane kdoc136, from bench outbox O-117 and O-119; no fix lane yet) — THE DEFAULT (VM) ARTIFACT FOR `\b(\w+)=[^&]*&(?:[^&]*&)*\1=` GIVES UP WITH `PCREC_ERR_FRAMES` WHERE THE LIBPCRE2 INTERPRETER ANSWERS

The bench pattern dup-param-detect, compiled by default (VM route), gives up with `PCREC_ERR_FRAMES` (2,048 resume frames) on the bench's I-172 query-string subjects `t-qs-1m` and `t-qs-nearmiss-256k`, on every trial, at both pins and both configs (bench outbox O-117; the exact cells are there). A capability gap relative to the PCRE2 interpreter: an honest give-up, never a wrong answer.

**Reference** (bench O-119): the libpcre2 10.46 INTERPRETER answers both at default limits: `t-qs-1m` 119 non-overlapping matches, `t-qs-nearmiss-256k` nomatch, both matching the oracle; about 11.4 s and 2.1 s (one indicative niced pass, not a timing). The libpcre2 JIT gives up on both with -46 (JIT stack limit, default 32 KiB).
**Mechanism** (as understood, UNVERIFIED): one resume frame per `&` iteration of `(?:[^&]*&)*` within one attempt; up to 386 params per line, 52,936 in all. The P1 landmark walk ([LANDWALK-VM]) is a speed mechanism and would not lift the cap.
**Related**: K135 (sibling: the default gives up where an option answers), [LANDWALK-VM], [GIVEUP-DIFF].
**Scheduled**: open, no fix scheduled.

---

## K135 — OPEN (filed 2026-10-31, lane land1031, from review 2026-10-31 r1 pricing-split finding PREMISE-1; no fix lane yet) — THE NULLABLE PREFILTER DECLINE TURNS AN ANSWER INTO A GIVE-UP: `((a*)*b)?` ON 20,000 `a` GIVES UP BY DEFAULT WHILE `-fprefilter` ANSWERS (D158)

The default build declines the VM's DFA prefilter on a nullable pattern (stamp `RX_ENGINE_SEL "declined-nullable-default"`, `RX_VM_PREFILTER "none"`); the decline also drops the exact window the hybrid hands the VM (select_engine.c:842-850), which is what keeps the VM inside its step budget. The decline was classed a dominance (it can never dismiss a position), but it can cross the give-up contract. D158: if the build with an optimization DENIED answers, the default build must answer too; here the denied form (`-fprefilter`, the decline's own override, stamp `"selected"` / `"hybrid"`) answers and the default gives up. libpcre2 also gives up on this pattern (MATCHLIMIT), so it is not a compatibility regression, but it breaks D158. Blast radius: nullable VM-route patterns with backtracking-heavy bodies. Re-confirmed on main a3cc4de82's build by lane land1031.

**Repro**: `build/pcrec -p rx --emit-main -o n.c --pattern '((a*)*b)?'`, `gcc -O2 -o n n.c`, `./n "$(head -c 20000 /dev/zero | tr '\0' a)"` prints `steps`, exit 3 (budget give-up). The same with `build/pcrec -fprefilter ...` prints `match 0 0`, exit 0.
**Fix direction**: keep the hybrid where the VM is not provably linear (the G2 `one-attempt` population), or price the decline as a speed trade that cannot cross the give-up contract (the decline's own note cites O-10's 1.2-9.9x).
**Scheduled**: open, no fix lane yet; a fix needs Frank's build go.

---

## K134 — FIXED on lane/trailgc (2026-10-29, lane trailgc2, pending merge; filed 2026-10-29, manager, from lane l9look's report docs/dev/lanes/l9look_report.md; bench O-112) — the VM TRAIL is never compacted at RX_CUT, so a possessive loop over a subroutine call gives up (`PCREC_ERR_FRAMES`) on FLAT input where libpcre2 answers

On tests/recursion/cscan.rxt (the bench's cscan-onig), each pass of a `(?:...)*+` loop that calls `(?&sp)` leaves its trailed writes (save/set/restore, 9 per byte) on the trail: RX_CUT pops frames but never compacts the trail, so storage grows with SUBJECT LENGTH (idents-1m: trail 9.1M entries, 145.5 B/byte; resume stack peaks at 4 frames). The default stack-resident arm gives up on idents/comment/splice/nest-paren/nest-brace-128, all answered by libpcre2 10.46 at default limits (interp and JIT). CUT-INV (no trail REWIND at a cut) is correct; the growth was never priced. Correctness-adjacent: a give-up where the reference answers.

**Repro**: compile tests/recursion/cscan.rxt's pattern, run the default arm on a ~1 MB identifier-only subject: PCREC_ERR_FRAMES.
**Fix direction**: l9look candidate A, TRAIL-SEG compaction (within a segment between live frames only the oldest entry per slot is read back; compaction-on-full with hysteresis; keep the positional call-snapshot read of K36's site). Hand twin answer-identical (85 subjects x 4 caps, 0 diffs), 0 hot-path instructions.
**Scheduled**: primed list P2 (docs/dev/optloop/primed_2026-10-29.md); build needs Frank's go.
**Fixed**: TRAIL-SEG compaction run at checkpoints on the VM program's backward gotos and region returns, never at the trail write (option 4, docs/dev/lanes/trailgc2_report.md): it runs once the trail passes a floor (capacity less the artifact's trail-write site count, at most half), and stops for the attempt when it cannot leave a quarter free below that floor; a compaction visits at most `cap` live frames, so its work is at most 12 visits per trail write, and the page-sized fast tier never compacts (lane trailgc3, review 2026-10-29-r2 F1/F5). All five flat cscan subjects (idents, comment, splice, nest-paren 32k/100k) answer on the default arm; `^(a(?1)?b)$` reaches n = 763 (was 342). Never-full cost, both the tiered default entry and `_in` (lane trailgc3): cscan +0.7-2.1 % instructions; the recursion specimen, a recursive parentheses matcher and a short capture loop +1.6-4.3 % (D183; above the ~3 % bar, Frank's open ruling). Spec: docs/spec/limits.md §4, §5. Checks: tests/vm/run_trail_compact.sh (make test-vm, mech arm trailcompact), the K134 cells in tests/recursion/cscan.rxt, S1790-S1799.

## K132 — OPEN (filed 2026-10-29, lane ic3, [INLINE-C] stage 3) — THE RXTSOURCE C1 LEGS COMPARE BLOCK ORDER, AND TWO OF THEM ORDER A CLOSURE DIFFERENTLY; ITS HEAD-ROW COUNT ASSUMES ONE DECLARATION PER FILE

`tests/rxtsource/run_rxtsource_tests.sh` C1 diffs three projections of the corpus line by line. Leg A (`pcrec --list-source` per file) and leg C (`verify_rxt.py --dump`) list blocks in FILE-NAME order; leg B (`run.sh --dump`) lists an entry's fragments in CLOSURE order (the entry, then each `include` as it is spliced). The two agree only while every closure happens to be in file-name order, which held with one fragment. Separately, C1's head-declaration count expects exactly one main-table row per head-bearing file (`a_head_rows == head_files - HEAD_PARSE_FAIL_FILES`), so a file with two `include` lines reads as a mismatch. Lane ic3 hit both with a four-file stage-3 chain and worked around them in the FIXTURES (one `include` per file; files named `pin1_..pin4_` in closure order), not in the check.

**Repro**: give `tests/code/frag/pin1_entry.rxt` a second `include` line naming an existing fragment whose name sorts before `pin2_ok.rxt`; `bash tests/rxtsource/run_rxtsource_tests.sh` fails "C1 leg A != leg B" (order) and "leg A emitted N head-declaration row(s)".
**Scheduled**: unscheduled; the fix is to compare the legs as sorted multisets (order is not part of the format's meaning) and to count head-bearing FILES from leg A rather than rows. D77: until a fixture needs it.

---

## K131 — FIXED (by fe04f2465, 2026-11-21, lane specfix; closed 2026-12-23, lane oldchecks; filed 2026-10-29) — `make test-spec` LINK-FAILED: `pcre2_compile_8` undefined, 10 checks RED

The `test-spec` section (the spec-first D27 checks) fails to link on this Linux box: `pcre2_compile_8` undefined at link in check06_cursor, 10 checks red. PRE-EXISTING: lane reqvm1 reproduced the identical red on a clean copy of its merge base, so it is not from [REQRUN-VM]. It is not part of `make test` (the section is run by hand), so no gate reads it. Cause not investigated (likely the check's link line lacks libpcre2-8 on this box, where the 10.46 library is the installed oracle).

**Repro**: `make test-spec` on main; read the link errors for check06_cursor.
**Scheduled**: unscheduled; triage the link line first (D77: no fix until someone needs the section's verdict).

**Closed 2026-12-23:** fe04f2465 added `$PCRE2_LIBS` to the C checks' link line (the report's "check06_cursor" is a shell check; the ten red ones were the C checks). `make test-spec` on c2da7b47c: 14 passed, 0 failed, 0 awaiting a surface, and `test-spec` is in `make test`.

---

## K129 — FIXED on lane/corefix (2026-10-22, pending merge; filed 2026-10-22 from lane iterd27's finding F3 (worktrees/.mgr/iterd27/iterd27_report.md, the manager's scratch); reproduced by lane corefix on main a53296894) — VARS: `_search` answers 0 where every entry must refuse an UNSET variable

`a${v}` with `v` unset: `rx_search` returned `0` (no match) on `"bbb"` and `""`
while `rx_match` refused with `PCREC_ERR_UNSET_VAR` (-8). The VM search body
resolved the variables after its proof-based exits (the end-anchor window, the
necessary-byte memchr, the root minimum width, the prefilter, the start-set
seek), each of which can `return 0`; the anchored bodies resolved them after
the K73 offset-0 NOMATCH rule (`${v}` under utf8 on a subject beginning 0x80:
`rx_match` -1). vars.md §5 and match_api.md §3.2¶2 promise one refusal from
the same checks in the same order. Fails safe (no widening), but a caller
cannot tell "unset" from "no match".

**Fixed:** the three `_run` bodies resolve right after the range test and the
K50/UTF guard (`vm_emit_search_body`, `vm_emit_match_run`,
`vm_emit_match_caps_run`), so all six entries refuse first. Var-free artifacts
are byte-identical; every var-bearing artifact moves (the resolve line moves).
Check: `tests/vars/run_vars_tests.sh` arm 3, `entries_driver.c` over eight
artifacts x all six entries (red on the pre-fix tree, 6 of 8 rows). Spec:
vars.md §5 "Every entry refuses before it answers". Sabotage S1474 (search),
S1475 (match).

## K128 — FIXED on lane/corefix (2026-10-22, pending merge; filed 2026-10-22 from lane iterd27's finding F4; reproduced by lane corefix on main a53296894) — CAPTURES: an unbounded repeat iterates after an EMPTY last mandatory iteration

`(?:()|a)+?b` over `"ab"`: pcrec reported group 1 = (0,0), libpcre2 10.46
leaves it UNSET (default and `--engine=vm` alike). PCRE2 compiles `X{m,}`
(m >= 1) as m-1 plain copies and ONE repeating bracket, so its empty-iteration
rule ("an iteration that matched empty does not repeat") already covers
iteration m: after an empty iteration m the continuation follows and a failure
backtracks INTO iteration m. pcrec emitted m mandatory copies and then the
guarded star, so the star still iterated after an empty copy m and the group
the empty iteration set survived the later one. Lazy loops show it routinely;
spans agree (an extra path "empty, then X" reaches what "X" reaches), captures
and anything reading them do not. python `re` keeps pcrec's old model (U21).

**Fixed:** the last mandatory iteration records where it began in the star's
own guard slot (`vm_star_lastg`/`vm_lastg_entry`: the frames rung's last copy,
the counter rung's last trip copy or last residue copy), and `vm_star` tests it
at its entry: `pos == guard` takes the exit with no iteration. Same guard count
per loop; one trail entry costed per loop entry (per trip on the counter
rung). Also fixed, found on the way: the counter rung's pre-pass never counted
its unbounded nullable tail's guard, so that guard aliased the iteration
counter's slot (harmless only while the guard was written after the counter
was done). Bytes move for every VM `X{m,}` with m >= 1 and a nullable body;
bounded, `rmin == 0`, non-nullable and possessified (`vm_poss_star`, which
admits no nullable body) loops are byte-identical. Checks:
`tests/captures/empty_iteration.rxt` (generated by `gen_empty_iteration.py`
from libpcre2: 22 patterns x 2 routes, 12 `# pcre2-only`, 1070 cases; the
pre-fix tree fails 76, all in the 12) and the libpcre2 differential in
`docs/dev/lanes/corefix_report.md`. Spec: match_api.md §5.1¶3a. Sabotage
S1470-S1473.
## K127 — FIXED on branch lane/langfix2 (2026-10-22, lane langfix2; adversary langmisc F6) — A LOOKBEHIND THAT RE-ENTERS ITSELF THROUGH A CALL WAS ACCEPTED: `(?<=(?R))x`, `((?<=(?1))a)`, `((?<=(?2))a)(b|(?1))`, `(a(?=(?<=(?1))))`, a DEFINE'd group calling itself from its own lookbehind. libpcre2 10.46 refuses all of them (err 125 "length of lookbehind assertion is not limited"); pcrec compiled them (a lookbehind contributes 0 to its group's width, so the callee looked fixed-width) and the artifacts answered no-match or `PCREC_ERR_FRAMES`. Fix: `pcrec_callgraph_lookbehind_recurses` (callgraph.c) follows the lookbehind body's calls and each callee's calls, skipping calls inside a nested lookahead, and answers true when a reached group's region contains the lookbehind; `pcrec_postresolve` passes it to `pcrec_lookaround_fix_widths`, which refuses as UNBOUNDED at the recorded offset. Review (langrev, applied by lane langfix3): the first fix skipped calls inside EVERY nested lookaround, but libpcre2 follows a nested LOOKBEHIND's calls, so `((?<=(?2)))(a(?<=(?1)))`, its `(?<!` and `b(?1)` variants and `(?<=(?1)|(?2))(a)(b(?<=(?3)))(c(?<=(?2)))` compiled; a nested lookbehind is now followed. Offsets agree with libpcre2 on every single-lookbehind cell; where a cycle runs through SEVERAL lookbehinds the two may blame different ones (`(?<=(?1)|(?2))(a)(b(?<=(?3)))(c(?<=(?2)))`: libpcre2 31, pcrec 19; `(?<=a(?<=(?R)))x`: 5 vs 0; `((?<=(?2)))(a(?=b(?<=(?1))))`: 1 vs 17; pcrec always blames a lookbehind its rule finds re-entering; refused/accepted agree on every probe). Tests: tests/recursion/inlookaround_self.rxt; sabotage S1454/S1455 (re-anchored)/S1490.

## K126 — CLOSED, NO DEFECT (2026-10-22, lane langfix2; adversary langmisc F5; manager ruling R1) — `-i --features none` folds while `(?i)` is refused. Ruled a doc fix: `-i`/`PCREC_CASELESS` is a compile option (case folding is base machinery), not a gated construct; `(?i)` is the modifiers module's spelling of it. pattern_language.md §2.3¶5a and §6.2¶4 now say so, with `--ucp`'s difference (it changes what `\d \s \w \b` mean). A gate was built and measured first: it would have refused every library caller passing `PCREC_CASELESS` with `features` NULL and 26 corpus blocks.

## K125 — FIXED on branch lane/langfix2 (2026-10-22, lane langfix2; adversary langmisc F4) — `\400`..`\777` REFUSED UNDER utf8: the octal port's ceiling was a literal `0xff`, so `-e utf8 '\400'` gave the byte-mode err 151 text; libpcre2 10.46 PCRE2_UTF accepts U+0100..U+01FF (in a class, outside one, as the digit rule's octal reading). Fix: `pcrec_clsport_octal` (parse.c) tests the encoding's universe, `\x{...}`'s own range check. Tests: tests/utf8/octal_wide.rxt; sabotage S1453.

## K124 — FIXED on branch lane/langfix2 (2026-10-22, lane langfix2; adversary langmisc F3) — A GROUP WHOSE BODY IS ONLY AN OPTION SETTING COULD NOT BE QUANTIFIED: `(?:(?i))*a`, `((?s))?a`, `(?=(?m))+a`, `(?>(?i))*a`, `(?i:(?s))*a` were err 109; libpcre2 10.46 accepts them all. The bare run's `not_repeatable` flag reached the quantifier because a non-capturing group returns its body node and four wrappers copied the flag. Fix: `pcrec_wrap_bare_anchor`, called at every body-carrying group's `)`, also clears a body's `not_repeatable` flag; the A_CAP/named/atomic/lookaround copies are deleted. `a(?i)*` stays err 109. Review (langrev, applied by lane langfix3): the first fix wrapped the flagged body in `A_CAT(body, A_EMPTY)` under EVERY group, which moved the emitted bytes of patterns that were already right (`((?i))a`, `x(?>(?i))y`, `(?<n>(?i))a\k<n>`: RX_VM_PROGRAM_BYTES 542 -> 599); the flag is now cleared in place (only the quantifier check reads it), and an old-vs-new emitted-C diff over the corpus pins that no previously-compiling pattern moves. Tests: tests/modifiers/optrun_group.rxt; sabotage S1452 (re-anchored).

## K123 — FIXED on branch lane/langfix2 (2026-10-22, lane langfix2; adversary langmisc F2) — INTERNAL ERROR ON A LOOKBEHIND ALTERNATIVE THAT IS A GROUP OF ALTERNATIVES: `(?<=(?:ab|cd))x`, `(?<=(?i:a|bc))x`, `(*plb:(?:a|bc))x`, `(?<=(?:a|bc)|d)x` failed with "a lookbehind body's alternation spine is longer than its reported branch count" on every engine. A non-capturing/scoped group parses to a bare A_ALT, the spine's own kind, and both spine walks (`la_widths`, `vm_look_behind`) read it as spine. Fix: one split, `pcrec_lookbehind_branches` (mod_lookaround.c), peels exactly `nbr - 1` spine nodes (the parse's count is authoritative); both readers call it. Same-length groups now compile; different-length groups get §7.4's capability refusal like `(?<=(a|bc))x`. lower_enc.c's `A_CAT(A_EMPTY, alt)` seal (written for this same misreading in a UTF-8 class) is now redundant, left in place (removing it moves emitted bytes); a simplification candidate. Tests: tests/lookaround/lookbehind_group_alt.rxt; sabotage S1451; S136 re-aimed (SAB_COUNT 2 -> 1).

## K122 — FIXED on branch lane/langfix2 (2026-10-22, lane langfix2; adversary langmisc F1) — WRONG ANSWER: A POSSESSIVE QUANTIFIER UNDER `(?U)` WAS LAZY. `(?U)a*+` on "aaa" gave (0,0), `(?U)a{2,3}+` (0,2), `(?U)(a|b)*+` on "ab" (0,0); libpcre2 10.46 answers (0,3), (0,3), (0,2). Both engines agreed with each other, so the engine cross-check could not see it. The possessive desugar `A_ATOMIC(A_REP)` kept the `(?U)`-inverted greed. Fix: `p_rep` forces the REP greedy on the possessive arm. Only `(?U)` + possessive patterns change emitted text. Tests: tests/atomic_groups/possessive_ungreedy.rxt (both engines); sabotage S1450.

## K118 — OPEN, NOT A WRONG ANSWER (filed 2026-10-22, lane langfix, from lane speclang's finding 2, docs/dev/lanes/speclang_report.md) — `(?J)`'s OWNER IS TWO FACTS AND THE REGISTRY DECLARES ONE: `--list-syntax` gives `(?J)` module `modifiers` (`built`), while the letter's own gate (mod_modifiers.c, `case 'J'`) refuses "inline option 'J' (dupnames) requires module 'backrefs'" and the construct needs BOTH modules. The records agree with each other: the option-run ROW is `modifiers`' (it dispatches), the LETTER is `backrefs`' (docs/pcre2_compliance.md, ASK-1), and `(?m)` has the same shape with `assertions` (D65's built-status comment, syntax_dump.c's attribution clause). So no text is wrong. What is missing is a DECLARED home for the letter's module: it lives only in mod_modifiers.c's code, `--list-syntax` cannot show it, and `--explain`'s attribution clause deliberately reads only the closed-gate answer (R20/MOD07-2), so a letter re-attributed to the wrong module would be caught only by tests/reject/'s hand pins. The speclang report's "`agree` compares a name to itself" is not what the clause does (it compares the closed-gate refusal's module to the row's module, which is `modifiers` on both sides by design). **Fix needs a design decision** (lane langfix's STOP RULE): a per-letter module column on the option-letter rows, read by mod_modifiers.c's gate instead of its hard-coded `FEAT_BACKREFS`/`FEAT_ASSERTIONS`, shown by `--list-syntax`, and compared by a new `--explain` clause at the open gate. A `--list-syntax` schema change; see langfix_report.md §K118.

## K117 — FIXED on branch lane/langfix (2026-10-22, lane langfix; from lane speclang's finding 4) — `\x{...}` REFUSED SPACES AND TABS AROUND ITS DIGITS: `\x{ 41}` and `\x{41 }` were "non-hex character"; libpcre2 10.46 accepts both (spaces and tabs before and after the digits, never among them, never a newline). Fix: the braced decoder in parse.c's `esc_char_value` skips the brace-interior padding with the quantifier's own `skip_quant_space`. Tests: tests/base/xbrace_space.rxt; sabotage S1390/S1391. `\o{ }` and `\N{U+ }` accept the same padding in PCRE2 but are not built in pcrec (they refuse as unimplemented either way); `\p{ }` and `\g{ }`/`\k{ }` already accepted it.

## K116 — FIXED on branch lane/langfix (2026-10-22, lane langfix; from lane speclang's finding 3) — NON-ASCII GROUP NAMES REFUSED UNDER `-e utf8`: `(?<é>a)` was "subpattern name expected"; libpcre2 10.46 with PCRE2_UTF accepts it. Measured rule (census over every code point, both positions): first character \p{L} or `_`, later characters \p{L}, \p{Nd} or `_`; the length wall stays 128 bytes. Fix: `pcrec_group_name_scan` (mod_named_groups.c) decodes a byte >= 0x80 through the encoding's own reader when the encoding is wider than a byte and asks the unicode-props tables; all five readers (declaration, `\k`, `(?P=`, `\g{`, `(?&`) share it. The emitted name table writes the name through the C string-literal escaper (ASCII names byte-identical, so no abi event). Tests: tests/named_groups/utf8_names.rxt; sabotage S1388/S1389.

## K115 — FIXED on branch lane/langfix (2026-10-22, lane langfix; from lane speclang's finding 1) — WRONG ANSWER: `(?x)` UNDER `-e utf8` DID NOT SKIP UNICODE PATTERN WHITE SPACE. `pcrec -e utf8 --pattern $'(?x)a\u2028b'` did not match "ab"; libpcre2 10.46 PCRE2_UTF answers [0,2). PCRE2 skips U+0085 U+200E U+200F U+2028 U+2029 under UTF (census over every code point); the comment terminator (0x0A only) and `(?xx)`'s class deletion ({09,20}) are unchanged. Fix: parse.c's x-mode skip reads one pattern CHARACTER in the encoding (`xskip_len`) against the character set `xskip_char`; under `byte` the four members above 0xFF are inert, so byte answers are unchanged. Tests: tests/modifiers/xmode_utf8.rxt; sabotage S1386/S1387.

## K110 — FIXED (2026-10-12, lane k110fix; filed 2026-10-12, manager, session 109, from lane endmark's finding F4, docs/dev/lanes/endmark_report.md; reproduced by the manager on main) — STAMP: `RX_ENGINE_WHY`'s pattern offset goes stale after the free atomic/possessive discharge

**Witness:** `pcrec --features all -p rx --pattern 'a++b(?<=ab)'` stamps `RX_ENGINE_WHY "(\?<=...) at pattern offset 2"` (and `rx_info.engine_why` the same), but the lookbehind starts at offset 4. The discharge rewrites `a++` to `a+` before the forcing construct's offset is read, so the reported offset is in the rewritten text, not the user's pattern. Caller-observable (a diagnostic stamp the spec describes); answers unaffected. Fix: carry the source offset on the node from the parse, rather than recomputing it after a rewrite.

**Fixed:** `Ast.reg_at` carries the stamp's source offset on the node (written by `pcrec_ast_stamp` beside `reg`); `forces_registry` reads the offset off the first surviving DFA-excluding node, `Ctx.first_vmonly_pos` (a first-wins counter, the stale source) is deleted. Same cause on the spliced-call discharge (`(a)(?1)b(?<=ab)`) and the nested atomic discharge; regression `tests/vm/run_vm_tests.sh` §3a (seven rows, oracle = shell byte index of the construct in the pattern text; six red on the pre-fix compiler). Spec: `docs/spec/match_api.md` §6.3.3¶2. Lane report: `docs/dev/lanes/k110fix_report.md`.

## K109 — OPEN (filed 2026-10-12, manager, session 109, from the [MATCH-SPLIT] 4a panel's semantics critic, docs/dev/reviews/2026-10-12-r1-match-split-pinonly.md sem S1; owned by [MATCH-SPLIT] 4b.2 beside K106's LS+LE shapes) — PERFORMANCE: S+LS / G+LS patterns whose line-start arm can cross a newline are QUADRATIC on the attempt route

**Witness (wall clock, 7700X, one core, today's binaries, `--features all`):** `\Ax|(?m)^\s+y`, `\Gx|(?m)^\s+y`, `^x|(?m)^\s+y` on `"\n"*k + Q` take 1.3 / 18 / 283 ms at k = 2,000 / 8,000 / 32,000 (x15.6 per 4x of k). RX_DFA_SCAN "attempt", RX_DFA_PREFILTER "memchr": the MLINE skip enumerates line-start candidates, but each attempt's `\s+` reads across the following newlines. The census's three S+LS / G+LS witnesses are single-byte arms, so they are linear only by accident; the 4a note's "already linear today" claim is withdrawn. Answers are correct.

## K108 — OPEN (filed 2026-10-12, manager, session 109, from lane mssurvey's work counts, docs/dev/lanes/mssurvey_report.md §(d), `docs/dev/optloop/matchsplit/qwork.txt`; owner UNASSIGNED, PARKED — not [MATCH-SPLIT]'s: single-class) — PERFORMANCE: QUADRATIC END-ONLY patterns on the VM-only route

**Witness (subject loads, no clock; main abi 75):** `(\s*)$`, `(a*)$`, `(\w\d)*$`, `((a)|(b))*$` (10 of 16 VM-only END-pinned shapes measured) grow 15.99x per 4x of the internal run on `Q . c*k . Q` (`(\s*)$`: 256,064,005 loads at k = 16,000); `(a*)(a*)$` reaches the step budget. A capture (or similar) puts them on the VM, where `rev-end` does not apply; the same shapes without the VM hat (`\s+$`, `a*\z`, `\d+$` on `rev-end`) are constant or linear, and `(.*)$` is linear. Answers are correct; the cost is the per-start retry of an end-pinned arm. Upper-case probe (run byte chosen to maximise loads), not a typical subject. TRIGGER to schedule: a bench or wild cell with this shape (bench reach not counted yet).

## K107 — OPEN (filed 2026-10-11, manager, session 108, from lane pcurev's finding F-8, docs/design/prior_cost_unify.md rev 2; reproduced by the manager on main 4a9748bb+; owned by [EFFORT-BUDGET]) — BUDGET COMPLETION: the alternation island makes a `PCREC_ERR_WORK` give-up APPEAR where the island-denied build answers (D158's second violator, K102's class)

**Witness:** `(foo|bar|baz)q` on `fooq`, `--work-budget=2`, auto (VM) and `--engine=vm`: the default build returns the `work` give-up; `-fno-alt-island` answers (0,4). Reproduce: `bash docs/design/prior_cost_unify/island_work.sh build/pcrec OUTDIR`.
**Cause:** the [ENG-ISL] trie island charges WORK per trie byte where the denied alternation spends STEPS on resumes (`docs/design/prior_cost_unify/meter_sites.tsv`: work +6, push -2) — a re-categorization of effort, like K102's possessify charge. Under a caller budget on the work counter alone, the island loses an answer.
**Rule:** D158 (an optimization may never turn an answer into a give-up under any caller budget setting); D158 addendum 1 accepts K102 only, so this is a defect unless Frank extends the allowance.
**Fix shapes (class level):** (a) a single effort budget ([EFFORT-BUDGET]) dissolves the class; (b) charge the island's bytes to the counter the denied form would have charged; (c) an exact-key allowance beside K102 (Frank's call). Checked by [PRIOR-COST-UNIFY]'s per-counter D158 vector check once built (rev 2, meter column on axes.def).

## K106 — OPEN (filed 2026-10-11, manager, session 108, from lane msthink's finding F1 (docs/design/match_split_requirements.md), CONFIRMED by lane trimq by step counts; owned by [MATCH-SPLIT]) — PERFORMANCE: QUADRATIC TRIM on the attempt route

**Witness (counts, not clock; abi 74 main):** `^\s+|\s+$` compiles to `RX_DFA_SCAN "attempt"`, `RX_DFA_PREFILTER "none"`, `start_max = subject_length`. On `"a" + " "*k + "b"` one `rx_search` costs k²/2 + 1.5k + 2 DFA steps (k = 1000: 501,502; k = 16000: 128,024,002; ratio 4.00 per doubling): every start inside the run walks to the run's end and dies on `b`. On `" "*k + "a" + " "*k + "b" + " "*k` the FIRST search is cheap (the `^` arm matches at once) and find-all pays the quadratic on its next call. Answers agree with libpcre2 10.46 on every cell.
**Controls (linear):** `\s+` (unanchored, byte-class prefilter), `\s+$` alone (rev-end), `^\s+` alone (start_max 0), and Frank's wrapper strip `^\s*\{|\}\s*$` (2k+3: whitespace starts die in one step because the end arm needs `}`).
**Shape:** an unanchored arm that can START on a long internal run and only fails at the run's end, OR'd with a `^` arm that forces the attempt scan. PCRE2 shares the shape (the 2016 Stack Overflow outage); RE2/rust do not. pcrec's DFA routes are otherwise linear, so this is a complexity defect, not a constant.
**Fix:** [MATCH-SPLIT] (the START class at 0, the END class by a reverse walk from n, no free class: linear). Interim: none at default; a caller can split the pattern into `^\s+` and `\s+$`.
**Repro:** `build/pcrec -p rx --pattern '^\s+|\s+$' -o rx.c`; count steps with a counter at every `subject[scan_position++]` in the emitted `.c` (instrument and driver: lane trimq, not committed) over subject `"a" + " "*k + "b"`, k = 1000..16000.

## K105 — OPEN (filed 2026-10-11, manager, session 107, from lane lrmisc ([LOSS-REVIEW] phase 1, docs/dev/optloop/lossreview/misc.md §5.5); owned by [REQ-HANDOFF-L1]) — PERFORMANCE: the hand-off re-entry's admission reads the byte-rate PRIOR only

Witness (scratch tier, Zen 4, lane/rlhbuild): `[a-y]\d{0,100}:` over ':'-dense digit text costs x1.537 against main (3,871 -> 5,949 µs, flat in n, linear); counted work +200,451 memchr calls and +430,172 DFA steps on 1.12 MB. Cause: `req_landmark_admits` admits on `1/h - K > 1/m` with h from the default prior; the prior gives ':' a mean gap longer than K while the text has one every ~3 bytes. Same family as hcolon (K=151), whose ENTRY-only form still costs +13% with counted work identical to main — a data dependency created by `scan_position = handoff_position` (the DFA's first load waits on memchr; lrmisc twin T3 cuts it, identity 0/167,342, timing owed). Fix shapes (not built): an adaptive-dense arm like `pcrec_reseed_rows`' (`exact / adaptive-dense / adaptive / fixed`) for entry and re-entry, or price the entry form's dependency into the admission; folds into [PRIOR-COST-UNIFY]. Trigger (D77): a bench cell with a landmark denser than its prior.

## K104 — OPEN (filed 2026-10-11, manager, session 106, from lane rewtwin's side finding; owned by [OPT-REVEND]'s remainder) — PERFORMANCE: rev-end walks a long class TAIL before reaching a selective HEAD

**Witness (scratch tier, dev box, rewtwin_report.md):** `wild-secrets-github-pat` (head `github_pat_`, then an 82-byte `[0-9a-zA-Z_]` tail, end-pinned). The reverse walk reads the whole class tail before it can test the selective head: short subjects x1.24 vs `-fno-rev-end` (bench O-96 (c)2 read x1.022); subjects that are long class runs 32.9 ns vs 3.3 ns (x10). It also holds on AUTO (VM hybrid 34.2 vs 3.4 ns).
**Cause:** rev-end's admission does not weigh WHERE the pattern's selective part sits. A forward route that dismisses on the head is cheaper when the tail is a dense class.
**Fix shapes (class level; not built):** rev-end-width (fixed W = 93 here: one verify at n-W, measured -72% nocaps); or an admission term on head selectivity vs tail density.
**Interim:** `-fno-rev-end`.

## K103 — OPEN, ACCEPTED/UNSCHEDULED (filed 2026-10-10, manager, session 106, from bench O-96 (c)1+(c)2; owned by [OPT-REVEND]'s remainder) — PERFORMANCE: REV-END ENTRY FLOOR: a rev-end search call costs ~9 ns where the forward route it replaced cost 3.8 ns (a memchr dismissal) or a clamped window

**Witness:** O-96 (c)1: `.*\.txt$` x short-subject-search, 66 of 75 subjects +5.5 ns each (3.8 -> 9.3 ns). O-96 (c)2: litrun whole-subject forms (`alt-foo-tails` x1.077, `lit-l4` x1.034, `lit-l2` x1.032), where `end_window 2..16 -> none`; longer literals (`lit-l31`, `lit-l40`) win 2%.
**Cause (read from main's artifact, not instrumented; lane o96ans):** rev-end replaces the memchr prefilter (`RX_REQ_WHY "dominated"`, match_api.md §6.3) and the clamped window with a fixed per-call entry: the two-seed loop (the `$` tie seed at n-1), the eol-view check and the tie bookkeeping, all before a walk that usually dies on the first byte. The 1 MiB no-match cells show the same floor (7.97-9.54 ns).
**Disposition (D144):** an issue row, not a revert; the tail family's wins (O-96 (a): x2,898..x337,939) buy it.
**Interim:** `-fno-rev-end` (bit 52, tuning.md §2.46).
**Fix shapes (class level; not built):** (a) a single-seed fast path when `s[n-1] != '\n'`; (b) the filed `rev-end-width` sibling in [OPT-REVEND] (AT(n-W), no walk), whose chosen 10% trigger these cells are the first evidence for; (c) a last-byte or required-byte test ahead of the walk, only if it beats ~9 ns.
**Trigger to build (D77):** a short-subject cell where the entry floor is the cost at rank.
**2026-10-11 (lane rewtwin, scratch tier, Zen 4 / gcc 15.2):** the floor does NOT reproduce on the dev box: today's rev-end is 1.7-2.6x FASTER than `-fno-rev-end` on every O-96 (c)2 cell except github-pat (K104). Fix (b) rev-end-width, measured as a twin with the verify inlined: abc$ -21% (the `$` two-seed loop), lit-l31 -24%, lit-l40 -31%, aws nocaps -44%, github-pat nocaps -72%; W <= 4 literals +1..6%; a CALLED verify loses 27-35% (a build must inline). Its shape: a guard relaxation plus a hand on RECOVER `end-minus-width` (WINDOW -> FINISH AT); under utf8, n-W may be mid-character (a boundary test or a decline). Relay: is the +2..8% the Zen 1 box or the a15fb77b pin?

## K102 — ACCEPTED (filed 2026-10-09, manager, session 103, from D158; owned by [EFFORT-BUDGET]) — BUDGET COMPLETION: possessification can make a `PCREC_ERR_WORK` give-up APPEAR where the denied build answers

D158 (Frank): an optimization never reduces any pattern's ability to complete. Possessification violates that today under a caller-tuned `--work-budget`, and the spec documents the violation as a trade rather than a defect: `docs/spec/tuning.md` §2.1 ("the give-up surface moves in TWO directions") and `docs/spec/limits.md` §7 ("Possessification trades one counter for another").

**Mechanism (as the spec states it):** a possessive span loop charges its forward scan to the WORK budget per iteration, where the backtracking form spent STEPS on retreats. So the denied build's STEPS/FRAMES give-ups can only become answers (allowed), but a WORK give-up can appear (forbidden by D158).

**Witness:** `--engine=vm`, subject `docs/design/poss_arms_measurements/rev2/wb_subject.py 200` (809 bytes). `\b(\w+)\b\s+\1\b` with both §2.44/§2.45 arms denied completes at a minimum `--work-budget` of 394. With them on, it needs 1,199 (`rev2/minwb2.sh`). Any budget in 394..1,198 answers with the optimization OFF and gives up with it ON.

**Fix direction (unmeasured):** the fix is in the budget ACCOUNTING, not in turning possessify off. A possessive scan must charge no more work than the backtracking form would on the same input. The fix lane derives the charge and proves the bound against the denied build over the possdiff population and a budget ladder.

**Also stale:** limits.md §7 quotes 581/1,586, while tuning.md §2.1 has the re-measured 394/1,199 (possbuild, 2026-10-07). Both sentences go when this is fixed.

**Check:** [GIVEUP-DIFF] (GIVEUP1 direction-checked, `locate_finish.md` LR-G5) must reach this. Its budget-ladder arm with `--work-budget` on the possessify axes is the arm that sees it. An allowance entry for it would be a blanket excuse of a D158 violation.

**Scheduled:** ACCEPTED for now (D158 addendum 1, Frank, 2026-10-09). Measured session 103, the effort is CONSERVED: possessify off needs 800 steps + 394 work = 1,194, and on needs 0 + 1,199. This is a COST-CATEGORIZATION defect of the two-counter model, not possessify's. Owned by [EFFORT-BUDGET] (unscheduled, study first). Until then [GIVEUP-DIFF] may carry it as an exact-key allowance citing K102.

---

## K130 — FIXED 2026-10-22 (lane dd10fix, pending merge; filed 2026-10-22, lane dd10fix, from dd10_report.md §5 item 5 and the dd10rev review) — A LONG CONCATENATION'S START-ANCHOR WALK IS QUADRATIC: `sa_walk` (src/facts/startanch.c) asked `pcrec_cwmax(a->l)` at every step down an `A_CAT` spine whose left part can consume, and `pcrec_cwmax` walks that whole left part, so a literal of n bytes cost O(n²) (pre-existing; time, not stack, so no limits.md §3.3.5 promise was broken and answers never moved). Repro: `build/pcrec -p rx -o out.c --pattern "$(python3 -c "print('a'*40000, end='')")"` took 4.05 s (10,000 bytes 0.54 s, 20,000 1.20 s), and `tests/thread/compile_stack_driver.c` with `features=all` 8.67 s at 40,000 bytes.

**Fixed:** the arm finds the leftmost factor that can consume in one pass over the spine (`PCREC_SPINE_EACH`), asking `pcrec_cwmax` of each factor once: a prefix is zero-width exactly when each of its factors is, because no factor's width is negative. The same 40,000-byte literal compiles in 0.36 s (driver 0.37 s), and `make test-stackdepth`'s compiler script fell from ~45 s to ~5 s. The zero-movers proof is the corpus-wide emit_sweep of dd10fix_report.md (queue job 686-dd10fix-sweep).

## K114 — FIXED 2026-10-22 (lane dd10, pending merge; filed 2026-10-22, lane dd10, from [DD-10]'s STEP 0 measurement) — A FLAT ALTERNATION RECURSES PER BRANCH: `pcrec_minw` (src/opt/mrl.c) walked the `A_ALT` spine with one C frame per alternative (48 bytes each), against the spine discipline coding_guide.md §2.4 states. 200,000 capture alternatives `(0x)|(1x)|...` with `--max-nfa-states` raised killed `pcrec_compile` with SIGSEGV on an 8 MB stack (gdb: 174,410 `pcrec_minw` frames, reached from `vm_init`); under the default NFA ceiling the same shape cost ~1 MB of stack at 20,000 branches, which kills any thread below that. Answers were never affected. The same survey found the shape in `pcrec_cwmax`/`pcrec_cwmin`, `sa_walk`'s and `ew_walk_marked`'s spines (a run of zero-width assertions recursed per element: 20,000 `\b` or 40,000 `\A`), `rc_find_root_call` and `vm_det_seq` (a quantified long literal).

**Fixed:** every one of those walks iterates its spine; `vm_det_seq` declines a spine longer than its cap before recursing. `docs/spec/limits.md` §3.10 now states the compiler's stack budget and `tests/thread/run_compile_stack.sh` (`make test-stackdepth`) holds it with a width arm of seven long-chain shapes; sabotage S1336-S1338 put three of the recursions back (docs/dev/lanes/dd10_report.md).

## K113 — FIXED 2026-10-21 (lane k113, merged to main; filed 2026-10-21, manager, from lane partmeas, partmeas_report.md §6.1) — A COMPOUND PART RE-RESOLVES THE ANALYSIS CHAIN: each part's compile resolves the `--analysis` chain (and builds its `mf_analysis`) again from the parent's copied options instead of inheriting the parent attempt's resolved object. Normally the result is identical; it can differ if a file in the chain changes between resolutions, and it repeats the resolution work per part. The measure set had the same shape and was fixed by inheritance (lane partmeas: `PcrecEmitIn.meas`). Fix: the same channel for the analysis object (parent's resolved chain + `Job.analysis` handed to each part), with the union stamp unchanged. Not a B4 gate (the kit reads the measure set at B4); schedule with the next compound or knowledge-source change.

**Fixed:** `PcrecMeasInherit` (the `PcrecEmitIn.meas` channel) now also carries the walking attempt's `Job.find.chain` and `Job.analysis`; `pcrec_find_resolve` and `pcrec_memfn_analysis_build` take them on a part's compile and resolve/build nothing. The checked `tests/compound/run_part_analysis.sh` (KSTRACE resolve and KSRCTRACE object counts equal a non-compound control's); sabotage S1331, S1332 (docs/dev/lanes/k113_report.md).

## K112 — FIXED 2026-10-21 (lane m0build, with the [MEASURE-SET] M0 abi event 81 -> 82, pending merge; filed 2026-10-20, manager, from lane ctxp2d's finding F-6, ctxp2d_report.md §6) — STALE VM ROLE TEXT: the VM's `^`/`\A` role string reads "^ attempt_position of subject (absolute offset 0)" and the `(?m)^` row reads "(?m)^ attempt_position of subject or ...", apparently a `start`->`attempt_position` rename that reached a string. Kept verbatim because changing them moves `--emit-ir` bytes (an abi event). Fix with the next abi event or in [IFACE-PUSH]-style doc work.

**Fixed:** both rows of `src/core/ctxfn.def` now read "^ start of subject (absolute offset 0)" and "(?m)^ start of subject or after a non-final newline"; the three `tests/codegen/manifests/ir_listing_baseline/` listings that carry them were re-recorded (only those lines move), and sabotage S1243 plants the old string back (suite irlisting). The mover census `docs/dev/lanes/m0build/census.py` maps the two strings back; its full-corpus run is queued (docs/dev/lanes/m0build_report.md).

## K111 — OPEN (filed 2026-10-16, manager, from lane msrev3's finding F12 — docs/design/measure_sets.md §9.5, §11) — CASE-EXACTNESS DRIFT: the `lib` reference resolver probes with `path_is_file`, the analysis resolver with `dir_has_exact`

`rxt_source.c`'s `lib` search (`src/parse/rxt_source.c:4283-4340`) probes the source's directory and each `-I` directory with `path_is_file(join_path(...))`. The analysis resolver (`rxt_find.c:9-12`, [r2 M-S6]) deliberately replaced that probe with `dir_has_exact`, an exact directory-entry match, so a case-insensitive filesystem cannot answer `log` with `Log.rxt`. On a case-insensitive filesystem (the Mac) `lib "Foo.rxt"` can therefore resolve `foo.rxt`, where a bundle name cannot. Linux is unaffected. Answers of the resolved file are unaffected; the defect is WHICH file a name finds.

**Repro (Mac, case-insensitive volume; not run on Linux):** a `-I` directory holding only `foo.rxt`, and a source that says `lib "Foo.rxt"`: the `lib` resolver finds `foo.rxt`; the analysis resolver on the same directory and name `Foo` finds nothing. The report gives no mechanical repro beyond this.

**Fix shape (class level; not built):** (re-checked 2026-11-24, lane bugclass) CLASS: two resolvers answering "which file does this name find" by two different probes. SIBLINGS: `git grep -n 'path_is_file(' -- src` = 6 sites, `git grep -n dir_has_exact -- src` = 3; every `path_is_file` that resolves a NAME (not a known path) is the same drift, and the fix lists them. FIX: one resolver (`ks_resolve`) with the exact-entry probe: flip the `lib` row's `entry_match` from `probe-exists` to `exact` once [KNOW-SRC] K1 moves it onto `ks_resolve` (K1 keeps `probe-exists` so it stays zero-mover). It is caller-observable on case-insensitive filesystems only, so it lands as its own change with its `rxt_format.md` hunk (D80). Owner: [KNOW-SRC]. Scheduled: unscheduled; Frank's call.

## K101 — FIXED (confirmed 2026-12-21, lane k192fix; fixed earlier by lane s3fix's bounded two-stream look-ahead, e7b54ae53, D172 S3 review EMIT-1. Filed 2026-10-09, manager, from lane walksurvey's class "K5" — docs/dev/walk_survey.md §K5, not to be confused with this file's own K5) — PERFORMANCE CLIFF: the caseless folded-run gate restarts every find-all call, a LATENT QUADRATIC

`[OPT-LITSCAN]` S4's two-stream folded required-run arm (`litscan_s4.md` §2.3.4; e.g. `RX_REQ_RUN "434154@0/dfdfdf"` for `(?i)cat`) keeps one pending hit per case variant but sets `fresh = 1` on every call, so both streams are searched from `search_from`. When one variant is ABSENT from the text (the uppercase variant in lowercase prose or logs), its `memchr` runs to `n` on EVERY call, making a find-all `O(n × matches)`. Answers are unaffected; this is time only.

**Witnesses** (`studies/walk_survey/run_twins.sh`, answer-identical arms, 7700X, scratch tier):

| pattern, subject | fold (today) | with `-fno-req-run-fold` | ratio |
|---|---|---|---|
| `(?i)cat`, 1 MiB lowercase text (47,663 matches) | 190-210 ms | 0.95-1.02 ms | ~200x |
| `(?i)error`, 1 MiB lowercase log (3,038 matches) | 12.5-13.5 ms | 0.48-0.60 ms | 23-26x |

**Population:** every folded required run on the pair arm: 11 of 343 bench patterns (3 trigger on the bench's own subjects, where both variants occur, so the fold still wins: `(?i)cat` on syntax t-1m is 552 µs against 741 µs with the deny), and 61 of 4,171 corpus patterns (32 trigger on synthesized subjects).

**Fix shape (class level; not built):** bound each stream's `memchr` by the other stream's pending hit, so a stream is never searched past a position the gate has already accepted. That makes the find-all linear. It is a mover (abi event); the regression cell is the 1 MiB lowercase `(?i)cat` find-all against its `-fno-req-run-fold` arm. Owner: [OPT-LITSCAN] S4. Scheduled: unscheduled; Frank's call.

**Confirmation:** each stream now looks ahead at most a doubling window past the other's hit. Counted loads of a find-all over lowercase text at 64/128/256 KiB: `(?i)cat[0-9]*` 834,970 / 1,670,503 / 3,341,722; `(?i)error[0-9]+` 382,992 / 766,290 / 1,532,886. The first is a `linear` cell of `tests/litscan/gate_growth.py`. The bare `(?i)cat` no longer emits the gate (`RX_REQ_WHY "dominated"`).

## K100 — FIXED 2026-10-09 (lane k100, commit 7e85d79f on lane/k100, pending merge; filed 2026-10-08, manager, from lane decfbB1's finding F1) — REFUSAL: the size term's restart leaks the ladder's K, so a restarted attempt never re-runs the ladder

`restart_term` (`src/core/compile.c`; the `prefilter-collapse` and `drop-prefilter` restarts) resets `st_phase` to `ST_DEFAULT` but NOT `defo.unroll_k`, which the ladder trials and the final attempt wrote (`defo.unroll_k = SIZE_TERM_LADDER[st_idx]` / `= st_final_k`). The "restarted" default attempt therefore runs at the leaked K: its size term reads `option` (`defo.unroll_k > 0 && st_phase == ST_DEFAULT`) and the ladder cannot run again (`run` needs `defo.unroll_k == 0`). The restart the code comments promise does not happen.

**Witnesses** (lowered caps; B1's `row_reach` records, `docs/dev/lanes/decfbB1_report.md` Findings F1): `(?:aa|a){8,12}+ab` (the `lowsize` variant's base arm and five more) and `(a{1,3}){65}` (`lowsize --tune=min-size`) are REFUSED. A scratch compiler that resets `defo.unroll_k` to the caller's value on restart COMPILES both (rc 0, `prefilter-collapse > drop-prefilter`).

**Population at shipped limits: 0** in the corpus (no plain-variant intermediate `stwhy option` record); no artifact byte moves. Refactor B ([DEC-FALLBACK]) preserves it as a no-mover, so T4's `option` row fires there too, and `dec_fallback.md` §1.8's attempt bound overstates the restarted ladder's real cost.

**Fix**: reset `defo.unroll_k` to the caller's value in `restart_term`; a MOVER (refusals become compiles), so its own row after B, with the lowered-cap witnesses above as its regression. Scheduled: not before B7.

**FIXED** (lane k100, `docs/dev/lanes/k100_report.md`): the restart is a row's `sets.restart` cell, and its routine in `compile_driver` now also puts back `user_unroll_k` (the caller's `--unroll=K`, 0 for none, captured once before the first `setjmp`). Regression: `tests/codegen/run_size_term.sh` §10, a reference compiler at emit_sweep's `lowsize` limits: `(?:aa|a){8,12}+ab` refused before the fix (34 passed / 1 failed at 9b1f78df) and compiles after it at K=4 (`cap-rescue`, through `drop-prefilter`), answering what python `re` answers on 14 subjects (38/0). **The second witness was wrong**: `(a{1,3}){65}` under `lowsize --tune=min-size` still refuses after the fix, correctly. The fix removes its leaked `option` (the restarted attempt now reads `default`), but its restarted artifact is 39,445 code bytes, under `--tune=min-size`'s own size-term threshold (40,000, `src/core/tune.c`), so the ladder does not run. The refusal comes from the variant's code cap (30,000) sitting below that threshold, not from K100. Artifact movers at the shipped limits: none predicted (B1's row_reach found no plain-variant intermediate `option` record); the emit_sweep confirmation is in the lane's heavy chain (report §4). Witness replaced 2026-12-25 (lane stalewit3): K207's late ladder rescued the first one under the leak; §10 now judges `(?>a){8,30}?c`'s `_UNROLL_K_WHY`, which the leak makes `option`.

## K99 — FIXED (2026-12-23, branch lane/oldcrash: a detached `StrBuf` fails STICKY, `StrBuf.oom`, and every listing returns NULL; sabotages S5156-S5158; docs/dev/lanes/oldcrash_report.md) (filed 2026-10-08, lane decfbB1, from lane decfbB0a's `alloc_check` W5 finding) — LIBRARY ABORT: `pcrec_emit_facts` calls `abort()` on an allocation failure in its listing renderer

`pcrec_emit_facts` (`src/dump/facts_dump.c`) renders the `--emit-facts` listing into the `FactsRows` buffers (`r.facts`, `r.dec`) and the result buffer `s`, all detached `StrBuf`s with no `cx` (`StrBuf s = { 0 }`; `memset(&r, 0, sizeof r)`). `sb_grow` (`src/core/sb.c:32`) aborts when a detached buffer cannot grow (`/* a detached buffer (syntax_dump.c) has no error channel */`), so an allocation failure while the rows are written kills the CALLER's process instead of returning NULL with a diagnostic: K7's class one surface over, and coding_guide §1.1's rule (every allocation failure routes through `pcrec_ctx_nomem`) broken on the `--emit-facts` path. MEASURED by `tests/core/alloc_check.c`'s W5 (decfbB0a, `docs/dev/lanes/decfbB0a_report.md`): of the 11 single-shot injection points after the force loop (allocation calls 210-220 of 220), 2 are diagnosed (the prefix render, call 210, among them) and **9 die by SIGABRT**. The compile itself and the force loop are clean; only the listing's renderer aborts. W5 reports the 9 as a `NOTE:` and does not assert them, so `make alloc` stays green on the defect. Fix (not scheduled): give the listing's buffers an error channel (a `cx`, or a renderer that checks and returns NULL), then promote W5's NOTE population to an asserted "diagnosed" class. Library-only impact: the CLI exits either way.

FIXED, class level (D203). CLASS: an allocation failure with no channel ends the caller's process. HOUSE RULE: src/core/NOTES.md, "pcrec is a LIBRARY: never `abort()`" (K7). SIBLINGS: 42 lines declaring a detached `StrBuf` by grep at c2da7b47c (src/dump 29, src/parse 8, src/gen/emit_subst.c 2, cli/main.c 3), all covered by the one mechanism (two became arena scratch builders); the public `pcrec_limits_tsv` and `pcrec_cpu_targets_tsv` were among them (lib/pcrec.h promises NULL for the first). `sb_grow` puts a failed detached buffer into `oom`, appends after it write nothing, `pcrec_sb_take` returns NULL; a text built from another buffer's carries the failure. The sweep also found listings SHORT as if whole: `--list-syntax`/`--list-families` read a built-status probe that ran out of memory as `defect`/`unbuilt` (now `PCREC_BUILT_NOMEM`, the listing is refused), and `--list-analyses` dropped an unread source's columns. MEASURED (alloc_check.c W5, and W10: 19 listings, 729 failed allocations): before, 13 of W5's 14 post-loop trials aborted and all 19 listings had trials that aborted or shipped short; after, 0 aborts at a buffer. NOT closed: a detached `Arena` (no `cx`) still aborts (11 of the 729 trials, in 5 listings), a separate class described in the report.

## K98 — FIXED 2026-10-09 (lane k100, commit 53cfea22 on lane/k100, pending merge; filed 2026-10-08, manager, from lane decfbrev2's finding F-B5) — CLI: `--pattern-esc` is silently ignored by `--emit-ir` and `--emit-facts`

`cli/main.c` returns for `--emit-ir` (:1988) and `--emit-facts` (:2021) BEFORE the `--pattern-esc` decode (:2359). The listing then describes the RAW escaped text with rc 0. Example: `--pattern-esc '\x28a\x29b' --emit-ir` lists `RX_ENGINE "dfa"` (the literal text `\x28a\x29b`), while the .c compile of the decoded `(a)b` is a VM artifact. A caller-observable wrong answer on a listing surface, with no artifact affected. Tooling impact: emit_sweep already passes decoded bytes; refactor B's B0 streams must too. Fix: decode before the listing early-returns (one move), with a CLI test in both directions. Not scheduled. **FIXED** (lane k100): `main` decodes `--pattern-esc` once, after the conflicts every mode shares, into an arena it frees after `cli_dispatch` (the modes) returns; the late decode above the compile is gone. `--count-groups` had the same defect and is fixed by the same move (`"\x28a\x29b"` counted 0 groups). Spec: `docs/spec/cli.md` `--pattern-esc` (the "inert" sentence no longer covers `--emit-ir`). Tests: `tests/cli/run_cli_tests.sh` `K98`, nine checks (each mode identical to the decoded pattern and different from the raw text, the group count oracle-read from python `re`, the decoder's refusal in every mode); six fail against a pre-fix binary.

## K97 — OPEN (filed 2026-10-08, lane nullanch1; deferred under D77 until a measured bench loss — TRIGGER MET 2026-10-10 by bench O-91 (b) (auto-caps x3.06 evil / x2.18 trim vs forced VM; pcrec I-144); scheduling is Frank's call) — PERFORMANCE: the [NULLABLE-ANCH] admission taxes a LONG all-MATCHING subject ~2-3x

Since abi 68 a nullable pattern whose every empty path crosses a non-multiline start AND end anchor keeps its exact hybrid prefilter (`tuning.md` §2.17). On a near-miss that is the point (`^(([a-z]+)*)+$` on 17 letters + `!`: a ~2.3 s `PCREC_ERR_STEPS` give-up becomes a 24 ns `nomatch`). On a subject the pattern MATCHES end to end, the forward DFA pass walks the whole subject and then the VM walks it again, so the hybrid pays both. Repro (scratch tier, one core, `taskset -c 3`, median of 5; `docs/dev/optloop/nullanch/timing1.sh` -> `timing1_results.tsv`, main e6b6c25f vs lane/nullanch1):

| pattern, subject (matches) | before (VM only) | after (hybrid) | ratio |
|---|---|---|---|
| `^(\s+)*$`, 4,000 blanks | 1,587 ns | 3,098 ns | x1.95 |
| `^(\s+)*$`, 60,000 blanks | 23,485 ns | 45,790 ns | x1.95 |
| `^(([a-z]+)*)+$`, 60,000 `a` | 11,426 ns | 33,951 ns | x2.97 |
| `^(\s+)*$`, 4 blanks | 23.0 ns | 25.2 ns | +2.2 ns |
| `^(([a-z]+)*)+$`, `aaaa` | 28.0 ns | 29.7 ns | +1.7 ns |

The DFA walk is the latency-bound ~0.37 ns/B chain of [OPT-5]. Population: the five artifacts of `docs/dev/optloop/nullanch/movers_result.txt`; the bench's subjects for the two bench cells are 4-24 B hits and short near-misses, so no bench cell sees the tax (nullanch0_report.md §9 question 1). Not a wrong answer. The place a subject-length-dependent answer would live is an admission term in [SEL-COST] §4; trigger: a measured bench or consumer loss on a long matching subject.

## K96 — FIXED 2026-10-07 (by [MEMFN] M1b, merged 1c037dce; found by the kit's lane m1bfix triaging M1b's G2 red) — LATENT KIT DEFECT: R4c's ofsskip arm (`memfn/src/ofsskip.c`) accepted search sites it cannot serve

The arm returns its own `n` on a miss and reads only within [pos, n), but it accepted any FIND/FUNC/RETURN site. A site that states a miss other than `n`, or a floor above `lo`, got `n` on every miss and could read below its floor. Witnesses are two synthetic G2 sites: site 1682 (batch 014; SET@2 + RUN@7 len 25, memcmp row, miss `n + 5`, floor stated) and site 2587 (batch 021; SET@1 + RUN@4 len 2, miss `((size_t)-1)`, floor lo+2). Together they gave 5,096 wrong answers + 11 under-read faults on both gcc-15 and gcc-16. **Unreachable from pcrec:** pcrec states neither a floor nor a non-n miss at OFS/PRE, so no pcrec artifact was ever affected (M1b's gates: 0 movers). It sat latent on main since 81bc13de and became reachable by G2 only when M1b retired the run_cmp hook. **Fix:** the arm DECLINES (to the generic row) on a floor or a non-n miss, and the use side refuses loudly on either; 3 arm fixtures pinned (ARMS_ROW_FLOOR 28→34). Report: `docs/dev/lanes/m1bfix_report.md` (§1 ORIGIN). Owed (kit): a blinded G2 extension for the K35 reach gap (words row, precheck/on_miss_leaves).

## K95 — FIXED 2026-10-07 (merged with K93; lane k93tri; found by k93tri's triage of the Linux `test-memfn-stamps` red; present on main 9b8a4062 and earlier) — `--trace` on a pattern whose calls are all spliced emitted C that does not compile

`src/gen/emit_vm.c`'s TRACED `RX_PUSH` wrote `run->resume_stack[...].call_top` when `v->has_calls`, while the frame's `call_top` member (and the untraced `RX_PUSH` line) are gated on `v->has_linked_calls`. A call-bearing pattern whose every call is spliced has no linked call, so a traced artifact that emits a push failed with `'rx_frame' has no member named 'call_top'`. Repro on main: `build/pcrec -p rx --features recursion --trace -o a.c --pattern '(a+)a(?1)'` then compile `a.c`. Latent because possessify's K93 hole possessified most such loops (no push); the K93 fix leaves `(a+)` non-possessive against `{a}` and the corpus (tests/recursion/k93.rxt, via C11's `--trace` stream) reached it. Fix: the traced line is gated on `has_linked_calls`. Bytes move only for traced artifacts of spliced-only call patterns: those that emitted a push did not compile; those that did not lose one dead macro-body line. No default artifact moves, no abi bump (ruled by the manager). Check: `tests/codegen/run_codegen_tests.sh` `[K95]`.

## K94 — FIXED 2026-10-07 (merged; no abi bump, manager ruling: a fix to buggy artifacts only) 2026-10-07 (lane k94fix, branch lane/k94fix; report `docs/dev/lanes/k94fix_report.md`; found 2026-10-07, found by lane possarms as a side finding, confirmed by lane possside on PCRE2 10.46; present on main 225a0feb) — WRONG ANSWER, BYTE ENCODING ONLY: a caseless backreference under `--ucp` folds ASCII only, while pcrec's own `--ucp` classes and libpcre2 fold Latin-1

**Witnesses** (`-i --ucp`, `--features all`; libpcre2 is 10.46 `pcre2test` on ubuntubudu, `/i,ucp`):

| pattern | subject | encoding | pcrec default | pcrec `--engine=vm` | PCRE2 10.46 |
|---|---|---|---|---|---|
| `(\xe9)\1` | `\xe9\xc9` | byte | NOMATCH | NOMATCH | (0,2) |
| `(\xe9)\1` | `\xe9\xe9` | byte | (0,2) | — | — |
| `(a)\1` | `Aa` | byte | (0,2) | — | (0,2) |
| `(é)\1` | `é` `É` (U+00E9, U+00C9) | utf8, with or without `--ucp` | (0,4) | — | (0,2 code points; `/i,ucp,utf`) |

Scope: byte encoding only. The utf8 row matches correctly, so utf8's `$_span_match_caseless` is not affected. Without `--ucp`, byte `(\xe9)\1` with `/i` is NOMATCH on 10.46 too (ASCII-only fold), so pcrec agrees there.
**Cause:** the byte backend's `$_span_match_caseless` (`src/enc/enc_byte.c`) folds ASCII only, regardless of `--ucp`; classes fold Latin-1 under `--ucp`.
**Repro:** `build/pcrec -p rx --features all --pattern-esc --pattern '"(\xe9)\\1"' -i --ucp --emit-main -o x.c && gcc -O1 -Ilib -o x x.c && ./x "$(printf '\xe9\xc9')"` -> `nomatch`.
**Blocks:** nothing. **Related:** none known; not part of the K93 family. Filed by lane possside (`docs/dev/lanes/possside_report.md`).
**Fix (lane k94fix):** a second byte caseless seam row, `PCREC_ENCE_SPAN_CASELESS_UCP`, chosen by `vm_caseless_entry` (emit_vm.c) when UCP is in force at the reference (`Ast.u.bref.ucp`/`u.var.ucp`) and the encoding's table carries the row (utf8 does not). Its Latin-1 fold table is generated at emit time from `pcrec_fold_latin1_rep` (core/fold.c), over the same links the `--ucp` classes fold by. Without `--ucp` the artifact is unchanged. Tests: `tests/backrefs/caseless_ucp.rxt`, `fold_agreement_ucp_check.c` (brefdiff §9c); sabotage S590, S591.

## K93 — FIXED 2026-10-07 (merged; design ruled AS BUILT by Frank, D154; the (?R) answer follows the SOUND result, PCRE2-default divergence = U18, Frank 2026-10-07; lane k93fix; found 2026-10-07 by lane possarms while designing [ART-POSS-ARMS]; present on main bcb7b128 and earlier) — WRONG ANSWER: possessify gives a quantifier inside a SUBROUTINE-CALL TARGET a verdict from the group's LEXICAL follow, but a call site re-runs the group under a different follow

**Witnesses** (`--features recursion`; default vs `-fno-possessify` vs libpcre2 10.46 on ubuntubudu; the default route is the VM because of the captures; `-fno-splice-calls` doesn't change it):

| pattern | subject | pcrec default | `-fno-possessify` | PCRE2 10.46 |
|---|---|---|---|---|
| `(a+)b(?1)a` | `abaa` | NOMATCH | (0,4) | (0,4) |
| `(a+)b(?1)a` | `aabaaa` | NOMATCH | (0,6) | (0,6) |
| `(?<n>a{1,3})b(?&n)a` | `abaa` | NOMATCH | — | (0,4) |
| `(?:(a+)b\|x)(?1)a` | `xaa` | NOMATCH | — | (0,3) |

The first two were reproduced by the manager on the Mac at 6d0177f8. **Cause:** the A_CALL arm of `src/opt/possessify.c` rests on a false premise. Its comment says the callee "still gets its verdict at its own lexical position, where the enclosing follow is the real one". But the callee's body is executed again at every call site, where the follow is whatever comes after the call. In `(a+)b(?1)a`, `a+` is followed lexically by `b`, so it is possessified. At `(?1)` it is followed by `a`, and the possessive form eats the `a` that must remain.

**Related, same family:**
1. `src/opt/atomic.c`'s free discharge has the same hole one flag over. On `((?>a+))b(?1)a` / `abaa`, PCRE2 10.46 gives NOMATCH, while `-fno-possessify` pcrec gives (0,4). The default build is right by accident, because possessify marks the loop again.
2. For `(?R)`, PCRE2's own auto-possess is not call-aware: `(?:b(?R)a|a+)` on `baa` gives (1,3) by default and (0,3) under `PCRE2_NO_AUTO_POSSESS`. pcrec default gives (1,3) and `-fno-possessify` gives (0,3). So `run_possdiff.sh`'s premise, that the denied build is the shipped semantics, doesn't hold against 10.46 here. Whether pcrec follows PCRE2's default answer or the no-auto-possess answer is a SEMANTICS question for Frank (D26: what a pattern matches is exact; PCRE2's default is the source of truth, but this looks like an upstream defect, to be recorded in upstream_issues.md).

**Blocks:** [ART-POSS-ARMS]. Both arms widen the same follow-based verdict and must not ship before this fix.
**Repro:** `build/pcrec -p rx --features recursion --emit-main -o x.c --pattern '(a+)b(?1)a' && gcc -O1 -o x x.c && ./x abaa` → `nomatch`.
**Fix (lane k93fix, `docs/dev/lanes/k93fix_report.md`):** one mechanism for every call kind. `pss_walk` (`src/opt/possessify.c`) carries a per-group JOINED call-site context (`CallCtx`: follow, enclosing-loop firsts, may-end), recorded at every `A_CALL` on context-only walks iterated to a fixpoint (nested calls, recursion; a call inside a lookaround joins the TOP context), and applied at the group's `A_CAP` (the root for `(?R)`). The verdict is a conjunction over contexts, so one walk under the join decides it. The free discharge's survey is the same walk, so related item 1 is fixed by the same change. **Related item 2 is UNRULED**: the fix gives the SOUND answer, `(?:b(?R)a|a+)` on `baa` = (0,3), which is 10.46's `PCRE2_NO_AUTO_POSSESS` answer; 10.46's default is (1,3) (recorded as `under pcre2-auto-possess` lines in `tests/recursion/k93.rxt`, and as U18 in upstream_issues.md). Tests: `tests/recursion/k93.rxt`, `tests/possessify/calls.txt` + section 8 of `run_possessify_tests.sh`; sabotage S586-S588.

## K92 — FIXED 2026-10-06 (lane flagbits, abi 64 -> 65) — `rx_info.flags` kept deny bits 18 (`-fno-size-term`) and 21 (`-fno-scan-edge`) set (found by lane decsurvey, `docs/design/decision_families_survey.md` §4.3; the fourth incident of one shape after bit 19 and K68)

**Status: FIXED** on `lane/flagbits`. Repro: on `abc`, `-fno-scan-edge` moved
`.flags = 0ULL` to `2097152ULL` and `-fno-size-term` to `262144ULL`, on every
artifact, though neither axis can act on a pattern with no counted run (no
counter rung, no collapsible class run). Cause: `emit_info_def`'s
`strategy_denials` was a hand-kept OR, written at [ENG-BREP] with each later
axis appended; bits 18 (`[ART-SIZE]`) and 21 (`[OPT-5]`) were never added, and
nothing read `.flags` as a number for them (`run_prechecks.sh` section 6 held
only bits 28-30). Population over 200 sampled corpus patterns: bits 18 and 21
each moved `.flags` on 200 of 200; on 137 / 133 of those the denial changed no
other byte of the artifact. Every other axis bit already read masked; the
only bits that still move `.flags` are the four named `kept` members (the two
engine-selecting denials, bits 12/13, and under non-`byte` encodings the two
contract bits) and the semantic flags (`--trace`, `-i`, `--ucp`, ...).
**Fix (the general form, not a two-bit add):** the mask is DERIVED from
`src/core/axes.def` with polarity "masked unless named kept"
(`src/gen/emit_dfa.c`), so a new axis joins it on arrival and forgetting a
`kept` row is the recoverable direction. This is an abi event (65): the
emitted `.flags` literal moves under those two denials. Spec: `tuning.md` §2
"THE `rx_info.flags` RULE" and §2.16/§2.18, `match_api.md` §6 change log (now `docs/dev/history/abi_changelog.md`).
Check: `tests/codegen/run_prechecks.sh` section 6b sweeps every `-f` spelling
`--list-axes` carries (red on exactly bits 18/21 against the pre-fix
compiler). Sabotage S65/S67/S295 re-aimed (a bit joins `kept`). Not done
here: the `class` column in `axes.def` ([AXES-DENY-MASK]'s fuller form). Report:
`docs/dev/lanes/flagbits_report.md`.

---

## K91 — OPEN, deferred (2026-10-06, found by lane alphas3's Linux alpha of START-SET stage 3, the DFA hat, abi 64, bit 47) — the DFA hat loses on some mid-density subjects (start-set density about 12-31%)

D144 item 3: issue rows, not reverts. Correctness clean (no wrong answer; `-fno-start-set` restores base on every cell). Reproduced by a second time-only pass (docs/dev/lanes/alphas3_report.md; raw docs/dev/optloop/startset/alpha_s3_results/):

- **I1 — the four `ctx-*` hybrids** (ctx-lazy-64/256/1024, ctx-greedy-256) on the bench's `bnd:t-letters-064k` subject: +0.067..+0.110 ns/B (+4.0..+5.9%). T = {a,f,p}, d_T 11.9%: the seek fires about every 8 bytes. Their design evidence is the bench's short-call subjects, which this alpha did not time (bench question relayed).
- **I2 — `wild-logparse-syslogbase-expanded`** (T16 / E63): t-64k +0.12/+0.09, t-1m +0.17/+0.17 ns/B (+3..6%).
- **I3 — corpus `\b[0-9a-f]{8}\b`** (tests/offsetskip/offset_skip.rxt:255) on capability prose: +0.215..+0.235 ns/B (+7.1..+7.7%). The bench's `hex32-id` (`{32}`) WINS 12.8%, so this is subject- or length-specific.
- I6 (sub-1.5%, reproduced): `(?i)\bcat\b`, dfahat.rxt:1074 — noted, not counted.
- **Bench answer (O-85, pcrec-bench 37b33e3):** the `ctx-*` short-call subjects are NOT sparse — the eight l-* log lines (50-254 B) carry {a,f,p} every 5.6-43 B (six of them every 8.6-12 B), t-letters-064k every 8.42 B; calls are one first-match search per iteration (2.48-3.24M iterations x 5 trials), the lines ~70% of the set-grain short-search sum. So the design's short-call evidence is the SAME density on short subjects: whether the hat wins there (the design's claim) while losing on letters throughput is the open measurement; per-subject ns in O-85. Litrun `aws` (I5's miss case) has no own subject; its throughput 'A's all follow 'z' (\\b never holds), cap t-1m 0.167%.

The same dense regime as K90 (a skip whose expected skip length is short still pays its seek); at d_T >= 40% the hat wins or ties. Candidate fix: the density-adaptive disarm K90 names — on the unified start table (docs/design/start_table.md) that is the retry slot's adaptive rule extended to the DFA hat's route, so K90 and K91 are probably ONE row. Interim lever `-fno-start-set`.

## K90 — OPEN, deferred (2026-10-06, found by lane alphas2's Linux alpha of START-SET stage 2, the VM hat, abi 62, bit 47) — the VM hat costs past the floor on match-DENSE text and on short calls whose subject begins with a hit

D144 item 3: regressions without a wrong answer become issue rows, not reverts. The alpha's correctness half is clean (base/new/deny answers identical on every subject; deny == base on every mover). Three losses past the floor, each reproduced by a second `time` pass (docs/dev/lanes/alphas2_report.md; raw docs/dev/optloop/startset/alpha_s2_results/):

- **L1 — the IMPROVE cell regresses on its own dense subject.** `quoted-delim` on the match-dense JSON subject: 10.08 -> 10.92 ns/B (+0.84; run 2 +0.91). The same cell improves 5.61 -> 0.70 ns/B on throughput.
- **L2 — the cost-F1 regime the design predicted.** `a(\w)\1` at density 33: 4.33 -> 4.86 ns/B (+0.53); at d80: 4.84 -> 5.22 (+0.37). Expected sign 0 or -; got +.
- **L3 — per-call seek on a hit at offset 0 (K88's shape).** `quoted-delim` short-call: +14..+17 ns/call on the four subjects that BEGIN with a quote (br-quoted-delim, cg-key-colon, lp-quoted, lp-quoted-escaped), against a ~0.3 ns/call control band; the other 71 of 75 short-call subjects are 11-474 ns/call FASTER.

Mechanism (hypothesis, not measured here): the hat's seek (`memchr`/table walk to the next start-set byte) is pure overhead when the next start byte is the current position or a few bytes away, i.e. when starts are dense; L3 is the extreme where the very first position is a start. Same family as K88 (the K82 handoff on match-dense literals) — both are "a skip whose expected skip length is ~0 still pays its call". Interim lever: `-fno-start-set` (bit 47). Candidate fix shapes (NOT designed): a first-position check before the first seek (L3), and a density-adaptive disarm like [OPT-HYB-RESEED]'s block rule (L1/L2) — both D77: needs a design pass with the cost model startset.md §7 F1 already names. L4 (union-select-vm / ci-ascii-ctl-vm, <=1.3%, mixed sign) is judged NULL-in-substance and not filed.

**Addendum (2026-10-06, stage 3 alpha, lane alphas3): the DFA hat has the same per-call entry term, about 4x smaller.** I4: on BYTE-ABSENT subjects at the memchr floor, a one-byte-T hat costs +3..+9 ns per call (the 9 Q3 cells and reseed.rxt:176); I5 (synthetic, scratch tier): hit-at-0 +0.4..+3.9 ns/call (VM hat's L3: +14..+17), and aws with no start byte +4.3 ns on an 8.6 ns call. A first-position peel and a cheap hat entry would serve both hats; on the unified start table it is one handoff edge, not two fixes.

## K89 — OPEN, latent (2026-10-05, found by lane ssbuild01 while fixing K84) — axis C picks the view tables by `strcmp` on a row NAME, K84's shape

**Where:** `emit_machine_tables` selects the view tables by `strcmp(f->view->c.name, "end")` / `"eol"` (src/gen/, axis C).
**Hazard:** as in K84, a new view row silently escapes the selection because the reader tests a name, not a row property. There is no wrong answer today, because no such row exists.
**Fix shape (class level):** (re-checked 2026-11-24, lane bugclass) CLASS: a reader that tests a row's NAME where the row should carry the property (K84's shape); it breaks the declared-table rule (emit_dfa.c:180-194: no `strcmp(name, ...)` grows as a second reading). SIBLINGS: `git grep -nE 'strcmp\([a-z_>.-]*\bname\b' -- src/gen src/opt` = 9 hits; the two on view rows are emit_dfa.c:13606 (`"end"`) and :13610 (`"eol"`); the rest are sort/lookup compares (emit_code.c:262, emit_dfa.c:11915, memfn_stamps.c:223, memfn_targets.c:51, stamp_kinds.c:143) to be classified by the same widened check. FIX: the view row carries the property as a field, the reader tests the field, and `run_cand_rows.sh`'s no-name-strcmp check widens from the view table to every table in `src/gen`. It lands with the first new view row at the latest, or earlier as a no-mover refactor (general mechanism, not a special case).

## K88 — OPEN (2026-10-05, found by lane k82halpha's read of the K82 (B) handoff Linux alpha, abi 61, bit 46) — the handoff costs a few ns per search call on a match-dense literal where it cannot skip: `lit-l31` `mat-l31` +0.149 ns/B (~+3.3%, ~+4.6 ns per match)

**Witness:** docs/dev/lanes/k82halpha_report.md §2 (BASE cdc50d5b abi 60, NEW 3481682b, DENY = NEW `-fno-req-handoff`, DENY == BASE; floor 0.011, control spread <= 0.004). Matches are 31 B apart so `handoff_position == search_from` on every call and the rewrite is pure added work; the same pattern's no-match subject (`fbf-l31`) moves +0.0005. **Second witness (per-call, one subject):** `modi-srch` `v-us-zip-plus4` +0.877 ns (11.547 -> 12.424, floor 0.009, DENY back at 11.538): the pre-check passes and the handoff adds its compare, ~3 cycles; the other 16 `modi-srch` REG labels are <= +0.092, inside the control's 0.45 ns spread, so they are not witnesses.
**Interim:** `-fno-req-handoff` (bit 46). **Disposition (D144):** an issue row, not a revert (the same row cures cause (B) by 0.35..0.86 ns/B, halves `stack-frame`'s dense hit, and takes `kv-quoted`'s hit by -3.4 ns/B). The mechanism is not measured (candidates: the extra live `size_t` across the `rx_reqrun` call, the dependent subtract-compare-select on its return path); re-measure with a `cnt_pre.h`-style twin before designing anything; cross-ref [MEMFN]'s fused kernel. Plan row [K88-HANDOFF-DENSE].

## K87 — CLOSED, NOT A DEFECT (layout; 2026-10-05, lane k87twin, docs/dev/optloop/k87twin_report.md) — originally: OPEN (2026-10-05, found by lane o83read's read of bench O-83 /

**CLOSED 2026-10-05 (lane k87twin, the pcrec-side Linux twin this entry asked for).** The split is code layout, not the spelling.
- **Method:** gcc 15.2 + clang 21.1, an 8-offset code-layout alignment control, a base-vs-base floor, taskset, an idle box.
- **Same loop:** both spellings give the same hot loop; only the compare width differs (`cmpl` vs `cmpb`, the latter 1 B shorter on `%al`, which shifts the loop 1 B inside the function). clang emits byte-identical code.
- **cls-upto-1024 (gcc):** swings 0.607..0.893 ns/B with offset alone, and NEW == OLD within 0.002 at every offset.
- **nest2-letters-6 (gcc):** swings 1.41..2.19 ns/B, 5x the bench's delta. NEW lands in the slow layout at 6/8 offsets against OLD's 4/8. With `-falign-loops` pinned, the residual is +0.005..0.03 ns/B.
- **Short search:** no effect attributable to the spelling.
- **Disposition:** keep D139 item 2's spelling; no revert, no flag.
- **Side observation (FILED, NOT PLANNED, D77):** default gcc -O2 scan loops sit on a 0.29-0.76 ns/B loop-alignment cliff. Loop alignment is the lever if a measured need ever appears.
its b122sweep) — [CLS-TREE] S2's unified scan-edge RANGE spelling
(D139 item 2, abi 53) moves default DFA timing with a consistent regime
split: plain throughput slower on every bounded/loglines row, plain
short-search faster on every row.

Witness: bench ledger `2026-10-05-b122-round1-wide-c4c70f2c.md` §7.3,
65 real rows (30 improve / 35 regress) against the identical-program D119
bar:
- `nest2-letters-6` throughput 1.249 → 1.497 ns/B;
- `cls-upto-1024` 1.290 → 1.343 ns/B;
- the `cls-upto-*`/`dig-*` ladder +0.2..+8%;
- short search −0.5..−2 ns per subject.

The census attributes it to the respelling `(unsigned char)(b - lo) <=
span` → `(unsigned)(b - lo) <= spanu`: −4 B per range test site, 56 DFA
artifacts. `clss2_report.md` committed the change on its TEXT movers (79
default artifacts), asserting that the two spellings "compile the same".

No flag exists, by design: one emitter, one spelling (D139).

Disposition (D144): an issue row, not a revert. The first step is a
pcrec-side Linux twin of the two spellings with an alignment control, on
`cls-upto-1024` and `nest2-letters-6` throughput and one short-search
cell. That decides which spelling the shared emitter keeps, or whether
the regime split is layout. Rides the next scratch_lx batch.

## K86 — FIXED (2026-10-05, 9fedfb6d on lane/k86fix; found by lane optsrev's cross-source measurement, docs/design/option_sets_measurements/out/cross_source.txt) — cross-source precedence and its report depended on the SPELLING of an option, not on the option

**Witnesses:** (D3) a `.rxt` config's raw `pcrec --engine=vm` line silently beat a CLI `--engine=dfa`, while the typed `engine` line followed the CLI-wins-with-report exception. (E3) the tune file-wins report labelled a config's raw `--tune=` as "CLI". cli.md §1.1 also misstated how `flags` letters and raw `-f` bits compose: they UNION across sources.
**Fix (Frank's ruling R2, option_sets.md rev 2, 2026-10-05):** `cli/main.c` `apply_target` restores the CLI's explicit engine after the raw reparse and reports; the tune report names its source. cli.md §1.1 corrected (D80). Pinned both directions, both spellings, in `tests/rxtsource/run_rxtsource_tests.sh` (`[K86]` block). Not an abi event (no emitted scaffolding change). Left as they were, same family but not the same defect: raw `--tune=`/`--unroll=`/`--step-budget=`/`-e` in a config beating an explicit CLI value WITHOUT a report (E2, H1, H4, G2) — option_sets.md R4's generalized report, not built here. Report: docs/dev/lanes/k86fix_report.md.

## K85 — OPEN, deferred (2026-10-05, found by lane lxread's read of the K82 (A)+(C) Linux alpha, abi 60, bit 45) — the set-leads pre-check costs a fresh `memchr` per search call on match-dense text where its lead byte is never absent: `cls-n-uc` +0.025..+0.031 ns/B (~5%)

**Witness:** docs/dev/lanes/k82alpha_report.md §2 (BASE c4c70f2c abi 59, NEW eb6fe6139, DENY = NEW `-fno-req-set-lead`, DENY == BASE; floors ≤ 0.0009, control spread ≤ 0.004).
**Suspected cause:** `req_admits[]`'s `set-leads` row admits on "set pick strictly rarer than the run's scan member" (2.2% `m` vs 3.0% `i`), which says nothing about whether the one-shot check can REJECT. Cost is ~11.5 ns/call at one match per ~380 B, of which a fresh glibc `memchr` (3.5-5 ns on this box) is ~40%.
**Interim:** `-fno-req-set-lead` (bit 45). **Disposition (D144):** an issue row, not a revert; the same row cures `userpass` by 0.93 ns/B. Same family as K82 cause (B) and the short-call term: a gate that never rejects on dense text. Its general answers are the handoff (litscan_k82h.md; a passing gate's work is reused, not discarded), [REQ-HANDOFF-L1] (the one-byte gate's hit handed off), and [MEMFN]'s fused scan+verify (twins.md T-B). Re-measure after the handoff lands before designing anything specific.
**RE-MEASURED after the handoff (2026-10-05, lane k82halpha, abi 61, `docs/dev/lanes/k82halpha_report.md` §3; then re-run with a proper pair by lane k82close, `docs/dev/optloop/s4/k85alpha2_lx.txt`, `alpha_k85.sh`):** PERSISTS. The set-leads pre-check still costs +0.023..+0.036 ns/B on `cls-n-uc` against `-fno-req-set-lead` (NEW - NSL: +0.0226 / +0.0340 / +0.0360 at 64k / 256k / 1m; the arms differ by exactly the three `memchr('m')` lines), the same magnitude as before; the handoff does not remove it. The fixed script's own floor (DENY = NEW with both denies == BASE, `check` rc=0) is 0.00002 / 0.0015 / 0.0004, so the delta is >= 15x its floor. But `cls-n-uc` is now 0.127..0.164 ns/B FASTER than abi 59 (K = 0 handoff), so it is no longer a regression against abi 59. Still OPEN, deferred; next levers are [REQ-HANDOFF-L1] (the one-byte gate's hit handed off) and [MEMFN]'s fused scan+verify.

## K84 — FIXED 2026-10-05 (lane ssbuild01, START-SET stage 0; was OPEN, latent since 2026-10-04, found by lane memfnmap's [MEMFN] R1d table inventory, docs/design/memfn/integration.md §1) — two readers classify the DFA prefilter by `strcmp` on dfa_pfs[] ROW NAMES

**Where:** `src/gen/emit_dfa.c:6417` (`dfa_cand_scan`: `!strcmp(pf->c.name, "memchr") || !strcmp(pf->c.name, "memchr-bounded")`) and `:6450` (`pcrec_dfa_cand_ppm`: `strcmp(pf->c.name, "byte-class") && strcmp(pf->c.name, "byte-class-bounded")`).
**Hazard:** a new dfa_pfs[] row (any future form, SIMD included) silently escapes the G1 dominance elision and the reseed price, because the readers test names rather than a row property. No wrong answer today (no such row exists); a performance/selection defect on the first new row.
**Fix shape (class level):** the row carries the property the readers need (its scan-byte kind) as a field; the readers test the field. Lands with the first new dfa_pfs[] row at the latest ([MEMFN] R4, integration.md §2), or earlier as a no-mover refactor.
**FIXED (lane ssbuild01, 2026-10-05, D148 stage 0, docs/design/startset.md §8; zero movers, no abi event):** `DfaPf` gained `scan` (`PfScan`: `PF_SCAN_NONE`/`_OFS`/`_BYTE`/`_SET`), every `dfa_pfs[]` row names it (the table took designated initializers), and both readers test the field (`dfa_cand_scan`: `pf->scan == PF_SCAN_BYTE`; `pcrec_dfa_cand_ppm`: `pf->scan != PF_SCAN_SET`). Regression net: `tests/codegen/run_cand_rows.sh` [cand-no-name-strcmp] (in `make test-codegen`), red on the branch point's four `strcmp` sites; sabotage S495 (mech arm `candrows`). Gate: `scripts/emit_sweep.py --ref 35c8ed45`, all five streams byte-identical (docs/dev/lanes/ssbuild01_report.md §1). **Not fixed, out of the ruled scope (dfa_pfs[] only):** the same shape on axis C, `emit_machine_tables` choosing the view tables by `strcmp(f->view->c.name, "end"/"eol")` (src/gen/emit_dfa.c); latent the same way (a new `dfa_views` row with another name would emit the wrong tables), recorded for the manager.

## K83 — OPEN, deferred (2026-10-04, found by lane a2build's round-1 bake-off, read by lane r1alpha) — [OPT-HYB-RESEED-FORM] A1's `anchored` reseed row LOSES on clang by about 24 ns per pass, past the 2.5% floor

**Witness:** the bake-off's `lpatom` cell (`s:br-doubled-word+74`, A1's own cell, the one pattern of the 19 with a capture group; a = main, d = the A1 branch, ns per set pass): gcc a/d = 1.089 (775 vs 712 ns, floor 0.1%), so A1 WINS about 63 ns/pass on gcc; clang a/d = 0.965 (a is 24 ns faster, floor 2.5%), so A1 LOSES beyond the floor on clang. Evidence: docs/dev/lanes/r1read_report.md §4, docs/dev/lanes/a2build_report.md; raw rows under studies/hyb_reseed_cal/bakeoff/results/.

**Status:** not diagnosed (no emitted-text reading of the clang loss). A1 is the UNDENIABLE `anchored` row of `pcrec_reseed_rows` (an anchored hybrid's C equals its `-fno-hyb-reseed` C byte for byte), so it has NO deny flag of its own: the only way to restore the pre-A1 text on an anchored hybrid is `-fno-hyb-reseed`, which also denies every other row. A side finding of the A2 decision, not part of it. One cell is one pattern: the size of the clang population is unmeasured.

**Disposition:** filed per D144 (a regression is an issue row unless it is a wrong answer or a tripwire blowup). Round-2 candidate; the first step is the clang disassembly of `lpatom` at a and d, then one more anchored hybrid on clang to size the population.

---

## K82 — OPEN, deferred (2026-10-04, found by lane r1alpha's Linux alpha of [OPT-LITSCAN] S4 C3, abi 59, bit 44) — the caseless necessary run REGRESSES seven mover witnesses by up to ~57x, and about 35 short per-call cells by a fixed entry term

**Witness:** docs/dev/lanes/r1read_report.md §3 (Linux, gcc 15.2, `taskset -c 2`, BASE a588c668, NEW 8562ff3a, DENY = NEW + `-fno-req-run-fold`; DENY == BASE on all 19 cells, so the deny restores the pre-C3 program). ns/B:

| cell | base | new | delta |
|---|---|---|---|
| `userpass` (cap x3) | 0.0168 | 0.94-0.97 | +0.92..+0.95 (~57x; floor 0.0000) |
| `mod-i` / `mod-r` (syn x3) | 0.94-0.99 | 1.57-1.67 | +0.59..+0.70 |
| `cls-fold-pair` / `cls-pair-ctl` (syn x3) | 0.57-0.61 | 0.89-1.03 | +0.32..+0.41 |
| `ci-strasse` (u8 x3) | 0.666-0.694 | 0.757-0.797 | +0.080..+0.103 |
| `alt-shared` (u8 x3) | 0.066-0.115 | 0.145-0.226 | +0.079..+0.112 |

and, on union-srch's 75 short subjects, regressions past the floor on about 35 cells (mostly +2.4..+4.4 ns on 6-10 ns calls, base 6.5-7.7 -> 10.06 ns; worst +11.0 waf-dbnames, +8.7 waf-union, +7.9 rec-tag-depth3, +7.6 waf-comment-obfuscation) against about 40 wins. The predicted customers WIN (union-select -0.40..-0.52 ns/B against the ~0.43 prediction; ci-ascii-ctl -0.45..-0.50).

**Suspected cause (the lane's emitted-text reading of the `userpass` artifact; NOT measured as a mechanism, and the other six movers are not diagnosed):** BASE rejects with `memchr('=')` (`REQ_BYTE 61`, absent from the text); NEW's `REQ_RUN` `55534552@0/dfdfdfdf` (`USER`, caseless) replaces that rare-byte guard with a two-stream `memchr(U,u)` plus a masked compare, and `u`/`U` are common in the text, so the guard now costs a hit per `u`. If so this is a SELECTION defect, not an emission one: the single information ranking (`PCREC_MIN_REQ_RUN_BITS` 16, litscan_s4.md §2.3) prefers a four-byte caseless run over a rare exact byte without pricing the scan byte's own frequency (compare [OPT-REQPOS] tier 2b's per-occurrence `memchr` call cost, b2ledger_report.md). The short-call entry term is the per-call-constant risk the design named.

**Interim:** `-fno-req-run-fold` (bit 44) restores the pre-C3 program.

**RULED (Frank, 2026-10-04, ninetieth session):** C3 STAYS DEFAULT-ON; the fix is [OPTLOOP] round 2's FIRST item (D144: a regression without a wrong answer is an issue row, not a revert). Diagnosis lane k82diag (docs/dev/lanes/k82diag_report.md) feeds the fix design. **DIAGNOSED + PLAN RULED (Frank, 2026-10-04, after docs/dev/lanes/k82diag_report.md):** three causes — (A) the run gate REPLACED a rarer single-byte guard (userpass); (B) low-information runs on match-dense text pass ~100% (mod-i/mod-r/cls-fold-pair/cls-pair-ctl/ci-strasse); (C) the utf8 NONE pick chose lead bytes over a rarer exact byte (alt-shared). The fix is BUILT IN TWO STEPS: (1) (A)+(C) only, no threshold — rarer guard leads; PICK's NONE answer = argmin mass (abi event); (2) (B) is NOT a compile-time cutoff (the report's 16-bit `run-common` row is DECLINED as a knob): [FINDINGS.B4]'s bigram/markov1 run-rarity (lane/findb4, parked) is unparked with C3's admission as its first reader, the admission an EXPECTED-COST comparison of the candidate guards under the exemplar (or shipped-bundle) rates, design pass first. **REVISED 2026-10-04 (Frank, on docs/design/literal_scan/litscan_k82b.md):** Q1-Q6 agreed — the T3 HANDOFF (the gate's candidate becomes the DFA's scan start, valid for a run at a bounded offset) is built FIRST as its own row after k82fix, light panel first; it fixes cause (B) with no rates and no threshold. The expected-cost model + [FINDINGS.B4] reader is DEPRIORITIZED (Frank: if the handoff does ~90%, simplicity and consistency say the stats model is not worth it) — parked with a measured trigger: a census of C3 runs at UNBOUNDED offset (handoff-unreachable) still losing after the handoff lands. Q7 (the ~10 ns pair-arm floor = two libc memchr calls, ~3.5 ns fixed each) stays an open note; its general answer is [MEMFN]'s binding-form criterion. **(A)+(C) MERGED 2026-10-04 (c13a1a2c, abi 60, `-fno-req-set-lead` bit 45; Mac make test green modulo darwin nm, test-axes green); Linux alpha (docs/dev/optloop/s4/alpha_k82.sh) owed 2026-10-05. (B): handoff design revision 2, docs/design/literal_scan/litscan_k82h.md (panel docs/dev/reviews/2026-10-04-r1-k82-handoff.md), Q1-Q10 to Frank.** **(B) HANDOFF MERGED 2026-10-05 (f116cff5, abi 61, `-fno-req-handoff` bit 46; lane k82hbuild: movers = census exactly, 0 answer defects over 4.41M every-startpos cells plain + sanitizers, invariant-F oracle 0 violations, Mac make test green modulo darwin nm and one path-length artifact fixed in 1fc69edf). Linux alpha (docs/dev/optloop/s4/alpha_k82h.sh) and K85's re-measure owed.**

**(A)+(C) BUILT (lane k82fix, 2026-10-04, abi 60; `docs/dev/lanes/k82fix_report.md`):** the pre-check admission is a first-match row table (`req_admits[]`, `--list-axes` axis `req-admit`) whose `set-leads` row emits the set pick's one-byte check before the run search where it is strictly rarer than the run's scan member (`-fno-req-set-lead`, bit 45, `tuning.md` §2.40); PICK's NONE answer is the uniform-mass argmin, ties to the rightmost. Movers exactly k82diag §4.3's row-4 list plus `alt-shared` (0 off-diagonal). Cause (B) — `mod-i`, `mod-r`, `cls-fold-pair`, `cls-pair-ctl`, `ci-strasse` — is UNCHANGED by design and stays open here for [FINDINGS.B4]'s cost-model reader; the short per-call term (§2 of the diagnosis) is untouched too.
**(B) BUILT (lane k82hbuild, 2026-10-05, abi 60 -> 61, pending merge; `docs/dev/lanes/k82hbuild_report.md`):** the HANDOFF per litscan_k82h.md revision 2 and Frank's Q1-Q10 rulings — the `req-use` table's `handoff` row (`-fno-req-handoff`, bit 46) keeps the run gate's first window hit `c` and starts the body's scan at `max(search_from, c − K)`, K the new core fact `req_run_maxoff` (bytes, on req.c's walk); `<PREFIX>_REQ_HANDOFF` on every artifact. All five cause-(B) cells are movers (K = 0, 0, 0, 0, 2); `union-select` (unbounded) is not. Timing is the Linux alpha's (`docs/dev/optloop/s4/alpha_k82h.sh`).
**(B) HANDOFF LINUX ALPHA READ AND ACCEPTED (2026-10-05, lane k82halpha, abi 61, `-fno-req-handoff` bit 46, BASE cdc50d5b, NEW 3481682b, `docs/dev/lanes/k82halpha_report.md`; accepted by the manager 2026-10-05, lane k82close):** cause (B) CURED — `mod-i`/`mod-r` -0.85/-0.82, `cls-fold-pair`/`-ctl` -0.35/-0.42, `ci-strasse` -0.075/-0.18 ns/B (floors <= 0.012), at or below the pre-C3 levels; C3's customers kept (`union-select` <= 0.0007, `ci-ascii-ctl` -0.004), `userpass` cured, `alt-shared` -0.022/-0.042, six outside movers: five win (`kv-quoted` hit -3.38, `sfx-64` -1.40, `stack-frame` hit -0.39), one loss (K88: `lit-l31` mat +0.149); short calls: wins up to -30 ns, one cell +0.88 (`modi-srch` `v-us-zip-plus4`, a second K88 witness), the rest inside the control spread. The `ciascii-srch` quantized +0.2..+0.3 ns steps (36 cells, mixed sign, one cycle) are read as layout-scale and NOT filed. DENY == BASE on every cell, 0 answer defects. **K82 CLOSED as fixed**; the residual is K88 and the pair arm's ~10 ns fixed entry term (Q7, [MEMFN]'s binding-form criterion).

**Disposition:** filed per D144. ROUND-2 FIRST candidate. PENDING FRANK'S RULING: keep C3 default-on until the pick is fixed (D144's rule; a measured win on the target customers) or flip the default off until then (seven movers lose by 0.08-0.95 ns/B, one of them ~57x). Not ruled.

---

## K81 — OPEN, deferred (2026-10-04, found by lane r1alpha's Linux alpha of [OPT-VEDGE], abi 57, bit 42) — the view-tolerant scan edge REGRESSES mixed-run subjects at real scale and adds a short-call entry term past the floor

**Witness:** docs/dev/lanes/r1read_report.md §1 (Linux, gcc 15.2, BASE 74017b71, NEW 8562ff3a, DENY = NEW + the three deny flags; DENY == BASE on all 14 cells). Not predicted at this size (ns/call):

| cell / subject | base -> new | delta | floor |
|---|---|---|---|
| `base10num-grok` mix4k | 6031 -> 10233 | +4202 | 40 |
| `base10num-grok` hex4k | 7702 -> 14265 | +6563 | 1.3 |
| `upto-1024` mix4k / hex4k | 1507 -> 2044 / 1591 -> 1790 | +537 / +199 | 2.1 / 0.5 |
| `upto-256` mix4k | 332 -> 410 | +78 | 0.9 |

The Mac scratch read had `base10num-grok` mix4k at +27% and did not list hex4k. Also the predicted fixed entry term on short non-matching subjects, confirmed past the floor (0.00-0.25 ns) and above the Mac's +0.7..+4 ns at its worst: `floor` +1.75, `year4` +3.6, `dig-exact-16` +3.4, `hex32` short +8.7 / l4k +3.1 / prose +7.0 (the +8.7 is above the predicted band). The predicted win holds beside it (`cls-upto-4096\z` l4k 15110 -> 4865 ns/call).

**Hypothesis only (not diagnosed):** the mix/hex subjects interleave short runs with breaks, so the edge path is re-entered per run and pays its entry term each time.

**Interim:** `-fno-view-edge` (bit 42).

**Disposition:** filed per D144; [OPT-VEDGE] is completed with these as its issue rows. Round-2 candidate. The size half's second mechanism, [OPT-ENDTERM], is a separate filed row.

---

## K78 — FIXED 2026-09-30 (lane k78, abi 55) (found by lane uvbuild) — a DFA artifact with DEAD groups writes `caps[1]` on a NO-MATCH, against match_api.md §3.1¶2

**Witness:** `(?(DEFINE)(?<x>\b))b(?&x)` under `-e byte` (reproduces on base d8d40397, before [UTF-VALID]). The [DD-14 wave G] entry fill writes the dead group's slot even when the call returns no match. Reproducer and trace: docs/dev/lanes/uvbuild_report.md §5. Pre-existing; independent of UTF-VALID.

**Cause, confirmed:** `emit_search_head` (src/gen/emit_dfa.c) wrote the PCREC_UNSET fill for slots 1..NCAPS-1 at the top of `<prefix>_search`, before the `startpos > n` return and before any answer, so every non-success return of a DFA artifact with `<PREFIX>_NCAPS >= 2` wrote `caps` (measured on the pre-fix compiler: 2,094 of 4,284 non-success calls over the eight witnesses on the auto route, and 1,041 corpus-slice calls). **Fix:** the fill is `emit_dead_group_fill`, called on each SUCCESS path after the `caps[0]` write and before `return 1` (the reverse-pass and pinned unanchored forms, and the per-start attempt form); the empty-engine exit has no success path and writes nothing. Only DFA artifacts with `NCAPS >= 2` move. **Other sites checked, all clean before and after:** the VM, the VM hybrid, `_match_caps` (unwrapped and search-filter), and the `_in` spellings with a NULL and a one-frame descriptor (FRAMES give-ups included). Spec: match_api.md §3.1 (a sentence; `§3.1¶2`) and §6 (the abi 55 entry, now in `docs/dev/history/abi_changelog.md`). Check: tests/codegen/run_nomatch_caps.sh (test-codegen; mech arm `nomatchcaps`, sabotage S439). Report: docs/dev/lanes/k78_report.md.

---

## K80 — FIXED 2026-09-30 (lane k7980, abi 54) (found by lane pfx0) — the shared ABI block's include guard is the literal `PCREC_RX_ABI_H`, so a translation unit including two artifacts of DIFFERENT abi silently gets the first one's block

**Witness:** docs/dev/lanes/pfx0_report.md (simulated with a mutated header: no diagnostic). The same-abi two-header case is checked and clean (run_codegen_tests.sh:437-520, :905+). No check covers the mixed-abi case. The fix shape is probably an abi-keyed guard or a static assert on the block's abi. Changing it is emitted scaffolding, so it is an abi event (D76/D94).

**Fix:** the guard carries the abi as its VALUE (`#define PCREC_RX_ABI_H 54`) and the block opens with `#if defined(PCREC_RX_ABI_H) && (PCREC_RX_ABI_H + 0) != 54` / `#error`, so a mixed-abi TU fails to compile naming the cause; same-abi is unchanged (first block wins). One valued guard rather than an abi-keyed guard NAME, which would let both blocks through and fail, if at all, on a `struct` redefinition that does not name the cause. `+ 0` also refuses a pre-54 artifact included first; a pre-54 artifact included AFTER a 54 one stays silent (its `#ifndef` predates the rule). Spec: match_api.md §2 and §6 (the guard example is now `§1¶7`; the abi log is `docs/dev/history/abi_changelog.md`). Check: run_codegen_tests.sh K80-a/-b/-c; sabotage S438. Report: docs/dev/lanes/k7980_report.md.

---

## K79 — FIXED 2026-09-30 (lane k7980, abi 54) (found by lane pfx0) — the prefix LENGTH is an input to the VM entry-shape decision, so the same pattern gets a different artifact depending on its name

**Witness:** `(foo|bar)[0-9]{2,5}(x)` at `-p rx` / a 23-char prefix / a 60-char prefix stamps VM_PROGRAM_BYTES 2517 / 3714 / 5823 and ENTRY_SHAPE inline / inline / plain (docs/dev/lanes/pfx0_report.md). The cause is not chased (a size budget read off emitted text that includes the prefix, presumably). It is a determinism defect independent of [PFX-1]'s byte saving: selection must not depend on the caller's name for the matcher.

**Cause, confirmed:** `vm_plan_entry` compared `pcrec_sb_len_uncut(&job->vmsb)` — the emitted program TEXT, 57 prefix occurrences in the witness — against the 4,096-byte knee; the size term's trigger, ladder and both caps (`compile.c`) likewise measured prefixed text. **Fix (the general form, not a per-decision correction):** the emitters never see the caller's prefix. `compile_driver` gives them a two-byte placeholder (`\x01q`, upper `\x01Q`) as `opt->prefix`, and `pcrec_sb_render_prefix` (sb.c) writes the real spelling onto the finished `.c`/`.h`/listing after every decision; diagnostics render in `pcrec_ctx_fail`. Every size decision, present or future, is then measured at a canonical length by construction. `-p rx` artifacts are byte-identical to before (300-pattern sweep); `<PREFIX>_VM_PROGRAM_BYTES` now reports the canonical length. Measured on the pre-fix compiler: of 500 sampled corpus patterns, 16 (default route) and 19 (`--engine=vm`) took a different VM entry shape at a 60-character prefix than at `-p rx`; no other selection stamp flipped in that sample. Spec: limits.md §8 "Size limits and the prefix", match_api.md §6.3, tuning.md §2.21. Check: tests/codegen/run_prefix_invariance.sh (test-codegen; mech arm `prefixinv`, sabotage S437). **Same class, not fixed here:** `header_name` (the `#include "…"` line) and `rx_info.name` when set are caller-chosen text that still enters the measured length once each; the placeholder mechanism takes them with one more tag byte if a measured case appears (D77). Report: docs/dev/lanes/k7980_report.md.

---

## K77 — INFRASTRUCTURE, watch (2026-09-30, lane k73tri, filed by lane admin86) — the harness's pcrec compile budget is a WALL budget, so it is load-sensitive
`tests/lib/gen_timeout.sh`'s `pcrec_timeout_secs()` (D45) budgets a pcrec compile at 20 s of WALL clock (`PCRECTIMEOUT`; 60 s under a sanitizer axis). Lane k73tri measured `((a)|ab){4000}c` at ~3 s of CPU that hit the 20 s wall at load 13.8, scored as a HARNESS FAILURE though nothing about the compiler had changed. The old "0.38 s corpus worst case" the budget was calibrated against is stale (now ~3 s CPU for that pattern), so the margin is thinner than the comment claimed. **Status:** not fixed, no measured recurrence beyond that one. **If it recurs:** move the pcrec compile to a CPU-primary budget (watchdog `-c`, wall as a generous backstop) as D45 already does for the generated-code compile, rather than raising the wall number. Pattern: same class as K58 (a budget calibrated on a quiet box).

## K76 — FIXED 2026-09-30 (lane k76fix) — a `.rxt` file whose FIRST block is `pattern-esc` was read as head-bearing (found by lane k73utf, 2026-09-29)

**Witness:** tests/harness/run.sh, tests/harness/verify_rxt.py's entry-set walk and the rxtsource head census each compared the file's first token against the literal `pattern`; the format's head ends at the first BLOCK OPENER, and `pattern-esc` is one (`rxt_schema.def` `opens_group`). Effect: a spurious `--list-source` call, and a refusal in ANY later block became a whole-file HARNESS FAILURE that lost the passing cases of the earlier blocks (measured: 1 pass + 1 bad later block read `0 passed / 2 failed`); the census counted the file head-bearing.

**Fix:** `rxt_is_opener` in run.sh (the one home of the bash rule, four call sites), `_RXT_BLOCK_OPENERS` in verify_rxt.py (two sites), the census awk widened; regression `K76` in tests/rxtsource/run_rxtsource_tests.sh (wrapper-counted `--list-source` calls on `opener_pattern_esc_pair` from legs B and C, the census, and a pre-fix-rule control that must read the witness head-bearing); S203 re-aimed; spec sentence in rxt_format.md. tests/utf8/k73_startskip.rxt keeps `(?:)`: `pattern-esc ""` there turns C1 red on the separate R-A dump-value seam (leg A decoded, legs B/C as written); its comment is corrected. Report: docs/dev/lanes/k76fix_report.md.

---

## K75 — FIXED 2026-09-30 (D132 ruling M1; lane k75fix, commits 4d3a5681..lane tip; protocol only, no abi event) (found by lane k73utf, 2026-09-29) — the spec find-all loop stops at a stray continuation byte after a non-empty match under `-e utf8`

**Witness:** `a` on `a\x80a` under `-e utf8`: pcrec's find-all (the match_api.md protocol: next startpos = previous end) finds 1 match; libpcre2 10.46 with PCRE2_MATCH_INVALID_UTF finds 2. After the first match the next startpos is the stray `\x80`, and K73 ruling (a) keeps K50's refusal of an EXPLICIT startpos on a continuation byte. Pre-existing. **The question:** a STRAY continuation byte (ill-formed, not inside any character) is not "mid-character"; skipping forward there, while refusing only a true mid-character position inside a well-formed sequence, may be the principled line. Measure PCRE2 on both kinds first. Frank's ruling; ruling (a) itself stands.

**FIXED (M1, Frank's D132 ruling 2026-09-30; measurement docs/dev/k75_measurement.md).** PCRE2 draws no line between a stray and a mid-character continuation byte, so the fix is not a new engine line: after a NON-EMPTY match the find-all loop of match_api.md §3.1 resumes at `<prefix>_next_pos(s, n, end - 1)` (from `end`, past continuation bytes) instead of `end`. No emitted byte changes, no abi event; a no-op on a well-formed subject. K50's refusal of a CALLER-passed non-boundary startpos is untouched, and §3.1 now states the rule outright (caller startpos must be a boundary; now §9.2; loop-computed positions always are; a continuation byte is never a match start). Sites: match_api.md §3.1.3 (+ the startpos bullet, now §9.2), rxt_format.md `mc`, docs/guide/using-the-matcher-from-c.md, the find-all drivers (tests/harness/driver.c, verify_rxt.py's `_findall_protocol`, tests/encseam/findall_driver.c, tests/assertions/gstart_findall.c, tests/codegen/entry_shape_driver.c, the backrefs §6 driver). Witnesses: six new `mc` cells in tests/rxtsource/fixtures/mc_illformed_utf8.rxtin (`a`, `.`, `a|` over `a\x80a` et al., counts from libpcre2 10.48 with MATCH_INVALID_UTF); sabotage S407 (C leg) and S408 (python leg). Report: docs/dev/lanes/k75fix_report.md. The opt-in START ALIGNMENT (D132 item 2) is chartered into [UTF-VALID], not this fix. K74 (empty-match family at an ill-formed subject end) is unchanged.

**2026-10-03 bench note (O-80, answering I-123):** no bench cell carries an ill-formed subject under `-e utf8` — only `bench/utf8@0.1` declares utf8 and its 98 subjects verified well-formed three ways (invalid-UTF parked for `@0.3`) — so no bench alignment is needed and its find-all keeps `pos = end`. A cross-pairing hazard (a `-e utf8` artifact run on a byte-mode set's non-UTF-8 subjects) exists structurally, has never been run in any window, and is noted, not pursued.

---

## K74 — OPEN, deferred (found by lane k73utf, 2026-09-29) — `$` and `\B` at an ill-formed subject END diverge from libpcre2 10.46 under `-e utf8`

**Witness:** transcripts in docs/dev/lanes/k73utf_evidence/ (lane/k73utf). Pre-existing, independent of K73. Status: deferred; the ill-formed-position semantics family (with K75) should own it. Plan row [UTF-END-ASSERT] (2026-11-06, unscheduled); documented as a known divergence at the first default move (D37 addendum).

**Widened 2026-10-22 (D27 lane iterd27 + lane iterdoc):** the same divergence reproduces for `\z`, `\Z`, `(?m)$` and `(?<!.)` at an ill-formed end, not only `$` and `\B`. Repros: worktrees/.mgr/iterd27/ (manager scratch, uncommitted) and docs/dev/lanes/iterdoc_report.md on lane/iterdoc.

**Widened 2026-12-29 (review r418 F17, critic finding ANSWERS-1; lane tagt2fix):** `(?m)^` before an ill-formed end diverges too. Under `-e utf8`, `(?m)^` on the bytes `0a c3` from startpos 1: pcrec (DFA and forced VM) reports (1,1), libpcre2 10.46 with PCRE2_MATCH_INVALID_UTF nothing: its text ends before the cut character, and `(?m)^` does not hold at a text's end.

---

## K73 — FIXED 2026-09-29 (lane k73utf, ruling (a); abi 46 -> 47) — empty pattern on a lone ill-formed byte under `-e utf8` (found by lane ucpu2, 2026-09-29, side finding)

**Witness:** the empty pattern on the subject `\x80` (one stray continuation byte) under `-e utf8`: pcrec reports a match at (0,0), and libpcre2 10.46 with PCRE2_MATCH_INVALID_UTF reports (1,1). Pre-existing, independent of UCP.

**Measured (lane k7273, 2026-09-29; libpcre2 10.48 locally, 10.46 for the
final cells — see `docs/dev/lanes/k7273_report.md`).** The oracle rule is not
about the empty pattern: under PCRE2_MATCH_INVALID_UTF a `start_offset` (the
implicit 0 included) that lands on a CONTINUATION byte (0x80-0xBF) is
advanced to the next non-continuation byte before any attempt, whatever
pattern follows (`\B`, `(?=)`, `x*`, `^` all answer as if started there:
`\x80` -> (1,1), `\x80\x80` -> (2,2), `\x80\xc3\xa9` -> (1,1); `^` on `\x80`
finds NOTHING). It is the same rule as `docs/spec/match_api.md` §3.1.1's
normative `next_pos` advance. Every OTHER ill-formed lead (0xFF, 0xE3
truncated, ...) is a valid start position and answers (0,0) exactly as pcrec
does. pcrec's guard (`enc_utf8`'s `search_from == 0 || ...`) exempts 0, so
the first candidate on a subject that begins with continuation bytes is not a
boundary, contradicting §3.1's (now §9.5) "every position the ENGINE generates is a
character boundary". **Status: OPEN, held for a ruling** — the fix changes the
emitted guard text of every `-e utf8` artifact (an `abi` event, D76/D94) and
rounds a `startpos` where §3.1 (now §9.2) says "neither arm ROUNDS the caller's
startpos"; recommended shape and the two alternatives are in the lane report.

**Fix (2026-09-29, Frank's ruling (a)).** Offset 0 is still never REFUSED,
but on a subject that begins with continuation bytes it is no longer where a
match is attempted: ONE emitter primitive, `pcrec_emit_start_zero`
(`src/gen/emit_dfa.c`), renders the rule from the backend's start predicate at
every caller-facing body, in the spelling each body's return convention needs
— SEEK in the unanchored DFA scan (both its customers) and on the VM's first
`attempt_position` (never on `search_from` there, which `\G` reads), SKIP in
ENG_ATTEMPT's start loop, NOMATCH (`-1`) in the anchored match-here bodies. The
backend text (`enc_utf8.c`'s `start_guard`) became the plain character-start
predicate; the caller's offset-0 exemption from the REFUSAL moved into the
emitter's guard composition, rendering the guard line byte-identical. Gated on
`pcrec_startgate_needed` ([K50-NULLGATE]'s proof: non-nullable patterns cannot
match at a continuation byte). No flag: identical under `-fno-startpos-guard`.
An explicit mid-character `startpos > 0` keeps K50's refusal. **Found on the
way and fixed with it**: the DFA's `"unwrapped"` `<prefix>_match` carried no
K50 guard at all (`x*` at `ctx->pos == 1` of `C3 A9` answered 0, not
PCREC_ERR_STARTPOS) — `tests/utf8/run_startbnd_diff.sh` swept `_search` only;
its driver now sweeps `_match` too, with its own floor. Witnesses:
`tests/utf8/k73_startskip.rxt` (86 cells, libpcre2 10.46 transcript
`docs/dev/lanes/k73utf_evidence/k73_witness_10.46.txt`; 45 fail on the pre-fix
compiler) and seven new §5 engine rows in `run_startbnd_diff.sh`. Spec:
`docs/spec/match_api.md` §3.1 (two bullets; now §9.3 and §9.2) and §6 (the abi entry, now `docs/dev/history/abi_changelog.md`; `§6.3.6¶2`), `docs/spec/tuning.md`
§2.23. Report: `docs/dev/lanes/k73utf_report.md`.

---

## K72 — FIXED 2026-09-29 (lane k7273, NOT an abi event: it moves the parsed class, not emitted scaffolding) — `\h`/`\v` under `-e utf8` were the BYTE sets, not PCRE2_UTF's (found by lane ucpu1, [UCP] U1, 2026-09-28/29)

**Witness** (libpcre2 10.46, `PCRE2_UTF` only, no UCP — transcript
`docs/dev/lanes/ucpu1_evidence/probe_hv_10.46.txt`, `probe_hv.py`): under
PCRE2_UTF, `^\h$` matches U+3000 IDEOGRAPHIC SPACE (`E3 80 80`) as well as
U+00A0 NO-BREAK SPACE, ASCII space and tab. pcrec's own `\h` under
`-e utf8` matches U+00A0/space/tab but answers `nomatch` on U+3000
(verified live: `build/pcrec -e utf8 --emit-main --pattern '^\h$'`, run
against the four subjects).

**Mechanism.** `\h`/`\v` are `DEF_ALWAYS` string-literal entries —
`h_def`/`v_def` in `src/parse/registry.c` (`[\t \xa0]` and
`[\n\x0b\f\r\x85]` respectively, DEFK_STR, fixed at every encoding) —
never widened when the encoding lowering (`src/opt/lower_enc.c`) or [UCP]
gave `\d`/`\s`/`\w` their Unicode-aware DEFK_SET route. Independent of
UCP: `--ucp`/`(*UCP)` do not touch `\h`/`\v` at all (neither is one of
`DEF_UCP_{D,S,W,P,T}`), so this divergence is a pre-existing
byte-set-vs-PCRE2_UTF gap, not a UCP defect. UCP's own POSIX `[:blank:]`
(module `ucp`, `mod_ucp.c`'s `t_blank`/`pcrec_ucp_set_blank`) is built
from the Unicode "`\h` under UTF" LIST directly, comment-cited as "19
code points, `[[:blank:]]` = `\h`" — not from this `\h` ESCAPE's own
`h_def` row — so it is unaffected and correctly carries U+3000; this
entry is scoped to the bare `\h`/`\v` escapes only.

**Fix (2026-09-29).** `h_def`/`H_def`/`v_def`/`V_def` (`src/parse/registry.c`)
each gain a leading `DEFK_SET` entry under the `DEF_ENCODING_UTF8` tag — the
tag's first producer (`pcrec_def_tag_applies`: the compile's encoding has
Unicode's universe, `max_cp >= 0x10FFFF`, asked of the encoding and never of
its identity, DD-12 (7) — the `(*UTF)` port's own question). The sets are
`pcrec_ucp_set_hspace`/`_vspace` (`src/parse/mod_ucp.c`, built by the one set
producer; `t_blank` is shared with UCP's `[:blank:]`, `\h`'s list being the
same 19 code points). Lists (libpcre2 10.46, PCRE2_UTF, no UCP): `\h` U+0009
U+0020 U+00A0 U+1680 U+180E U+2000-U+200A U+202F U+205F U+3000; `\v`
U+000A-U+000D U+0085 U+2028 U+2029 — the FULL lists were checked, and the
only members the byte sets lacked were the wide ones (U+1680, U+180E,
U+2000-U+200A, U+202F, U+205F, U+3000; U+2028, U+2029). Witness:
`tests/utf8/hv_space.rxt` (420 cells: every member, 24 edge non-members, all
nine bracketed/negated spellings, run-lengths, plus the `byte` control), each
cell oracle-read; 361/420 on the pre-fix binary, 420/420 fixed. Spec hunk:
`docs/spec/cli.md` (the `--ucp` section's bullet on `\h \H \v \V`). The
entry text below is the ORIGINAL diagnosis, kept as found.

**Status (original).** Deferred, no fix scheduled: found while confirming [UCP] U1's
identity gate (nothing under U0/U1 changed `\h`/`\v`'s definition), out of
that lane's charter. No repro filed under `tests/known_fail/` (module
`unicode-props`/a widened `\h`/`\v` table would need to change the base
`DEF_ALWAYS` entry, which is base-tier and reaches every encoding — a
design question for whichever milestone widens `\h`/`\v`, not a one-line
fix).

---

## K71 — FIXED (66f7e35ff, under K110, 2026-10-12: kind and offset now come from one record, select_engine.c why_pos; regression tests/vm/run_vm_tests.sh §3a k110a-j; stale entry found 2026-11-24 by lane bugclass, confirmed by a read-only check), diagnostic-text-only (not an answer-correctness defect) (found by lane ucpthink, `docs/dev/ucp_study.md` §G item 2, 2026-09-28) — `RX_ENGINE_WHY` names one construct's KIND at ANOTHER construct's OFFSET

**Witness**: `x(?<=a)(?!b)` stamps `"(?!...) at pattern offset 1"`, but
offset 1 is where the `(?<=` sits, not the `(?!`. The `\b` spelling shows
the same shape the other way: it stamps `(?=...)` at the `(?<=`'s offset.
A lone lookbehind, with no companion construct, is labelled correctly.

**Mechanism.** `forces_registry` (`src/opt/select_engine.c:327`) builds
the stamp from TWO INDEPENDENT SOURCES for one sentence: the kind comes
from `first_dfa_excluding(a)`, the offset from `cx->first_vmonly_pos` —
different accessors, walking the pattern in ways that need not agree on
which construct they are each naming when more than one VM-forcing
construct is present.

**Status.** Deferred, no fix scheduled: this is a debug/diagnostic
attribution defect (`RX_ENGINE_WHY`'s own text is wrong), not a match
answer ever being wrong — no repro is filed under `tests/known_fail/`.
Fix shape (class level; not built): (re-checked 2026-11-24, lane bugclass) CLASS:
one sentence built from two independent sources (kind from one accessor,
offset from another). Make both halves of the stamp read from ONE record
(a kind-and-offset pair the walk returns together), so they are never
independently derived; `forces_registry` already returns `why_pos` beside
its kind (select_engine.c:339; `git grep -c why_pos --
src/opt/select_engine.c` = 34), so the single-record form is the house
shape, and the other stamp builders are checked for the same split. NOTE:
the accessors named under Mechanism (`first_dfa_excluding`,
`cx->first_vmonly_pos`) no longer appear in `src/` (`git grep -n
first_vmonly_pos -- src` = 0), so re-run the Witness before a fix lane is
cut; the entry may already be fixed or reshaped.

---

## K70 — FIXED 2026-09-28 (lane k70fix, refusal, NOT an abi event) — `(?r)` (caseless-restrict) was a silent no-op under `-e utf8`, four oracle-divergent cells (found by lane ucpthink, `docs/dev/ucp_study.md` §G.1, 2026-09-28)

**Witness** (libpcre2 10.46, `UTF` only, no UCP — transcript
`studies/k70_probe/probe_k70_10.46.txt`):

| pattern | subject | 10.46 | pcrec (pre-fix) |
|---|---|---|---|
| `(?i)(?r)k` | U+212A (KELVIN SIGN) | nomatch | match (0,3) |
| `(?i)(?r)s` | U+017F (LONG S) | nomatch | match (0,2) |
| `(?i)(?r)[a-z]` | U+212A | nomatch | match (0,3) |
| `(?i)(?r)\x{212a}` | `k` | nomatch | match (0,1) |

**Mechanism.** `src/parse/mod_modifiers.c`'s `(?` doorway treated the `r`
option letter as "measured no-op at options=0" — true only while `byte` was
pcrec's one encoding: `pcrec_fold_ascii` never crosses the ASCII boundary
(52 letters, each folding to its own partner, no byte >= 0x80 folding to
anything — D23), so `(?r)`'s restriction has nothing to act on. Under
`-e utf8`, `pcrec_fold_ucd_simple` DOES cross the boundary (`k`/`K`/U+212A is
one fold class) and pcrec's fold machinery (`cls_casefold` at parse time,
`$_span_match_caseless` for backreferences at match time) folds PER
CONTRIBUTION with no ASCII/non-ASCII boundary test anywhere — so `(?r)`
silently kept folding across the boundary it names.

**Fix.** Per the house rule (unsupported construct fails clean, never
miscompiles): `(?r)` (the SET form, `!hyphen`) now REFUSES under any
encoding whose fold crosses the boundary, named `"inline option 'r'
(caseless-restrict) is not implemented under encoding '%s'"`. The test is a
new `PcrecEnc.restrict_ok` capability field (`src/enc/enc.h`), asked of the
ENCODING rather than branched on its identity (DD-12 (7): no
`if (enc == UTF8)` in a shared parse file) — `byte` states `true` (verified
no-op, including the whole Latin-1 range, not merely the letters), `utf8`
states `false`. `(?-r)` (UNSET) is untouched in either encoding: nothing
ever persists an `r` state, so unsetting a restriction that was never set is
harmless regardless of what the SET form refuses. See `src/enc/CLAUDE.md`'s
"[K70]" section for the full D58 seam-event record.

**The neighbouring `(?aD)`/`(?aP)`/`(?aS)`/`(?aT)`/`(?aW)` sub-letters were
checked too and STAY true no-ops under `-e utf8` WITHOUT UCP** (probe rows
in the same transcript): pcrec implements no UCP at all, so `\d`/`\w`/`\s`
are already ASCII-only regardless of encoding (`registry.c`'s shorthand
rows) — there is nothing for an ASCII-restrict sub-letter to restrict. No
code change there; the claim is recorded as a comment at the call site
(`mod_modifiers.c`'s `case 'a':`).

**Not built: implementing the restriction under `-e utf8`.** Priced for a
later row rather than built here (see the brief's own D77 gate: the box was
shared and this lane's time box is one construct's refusal, not a
cross-cutting mechanism). The shape, if built: (1) a per-scope
`ParseMods.restrict` bit set/cleared by `(?r)`/`(?-r)` exactly as
`caseless` is; (2) `cls_casefold`'s two callers (`char_node`, `p_class`)
filter each contribution's own partner set to same-side-of-128 members when
the scope's restrict bit is set — LOCAL and oracle-testable per §4.2's
per-contribution rule (`fold.c`, `utf8s4_report.md` §3.1), since the test
is one comparison per orbit member the walk already visits; (3) a THIRD
utf8 residual entry, `$_span_match_caseless_restrict` (mirroring
`$_span_match_caseless`'s decode-fold-compare shape with one extra
`(x < 128) == (y < 128)` conjunct), chosen per `A_BREF`/`A_VAR` node at
compile time when the scope at the reference is restricted — a SECOND
spelling of the fold this house's own precedent (`fold.c`'s header) flags
as a drift risk, needing its own agreement check the way
`fold_agreement_utf8_check.c` ties `cls_casefold` to the plain caseless
residual. Rough cost: one `ParseMods` field, ~15 lines across two
`cls_casefold` callers, ~40 lines of new residual text plus its own
agreement check, a `(?r)`-scoped `.rxt` corpus, and a D6 panel given the
cross-cutting shape (parse state + two independent emission sites) — a
half-to-one-day lane, not a same-session fold-in.

**Regression**: `tests/utf8/restrict.rxt` (oracle-verified against libpcre2
10.46, light probe transcript archived at `studies/k70_probe/`), a
`tests/reject/` row for the refusal, sabotage row **S332** (revert the
refusal to a bare `break`, verified DETECTED). abi: unchanged — a refusal
compiles no artifact, so no emitted byte moves; `run_encoding_checks.sh`
re-run clean. Report: `docs/dev/lanes/k70fix_report.md`.

---

## K69 — FIXED 2026-09-27 (lane k69fix, disposition (a), abi 41 -> 42; NOT yet merged at this writing) — the two node-nullability definitions DISAGREED on `A_CALL` (found by lane pf35, [PATFACTS] step 3.5's stop rule, 2026-09-27)

**FIXED ADDENDUM (lane k69fix, branch `lane/k69fix`, off main `25854c26`).**
The manager ruled disposition (a). A call is nullable iff its callee's
`minw == 0`: `src/opt/callgraph.c`'s `cg_minw_publish` writes
`u.call.nonnullable = minw != 0` beside `minw` itself, the LEAST fixpoint,
before the E1 seal (M1 and M2 both closed by the one line). The emitter's
`vm_resolve_nonnull`/`vm_publish_nonnull` (the greatest fixpoint) are
deleted. `pcrec_nullable`'s `A_CALL` arm is unchanged and now reads the exact
answer, and the E1 `nullable` fact composes `pcrec_nullable(root)`
(`src/facts/widths.c`): one owner, one definition — [PATFACTS] 3.5 closed.
- **Movers, measured** (the A/B emit gate, `s1_identity.py` over pcrec-bench's
  capability patterns × 4 configs and every corpus pattern × {auto, vm},
  `{byte, utf8}` × pf35's eight deny sets, abi digit normalized): on main's
  corpus and the bench, **ZERO**. The only movers are the six quantified
  left-recursive calls of the new `tests/recursion/k69.rxt` × {auto, vm}, each
  losing one empty-iteration guard (slot, `RX_SET`, compare) — M1's class and
  nothing else. `(a|(?1))*` by hand: 17 diff lines, guard 2 -> 0.
- **The E1 value moved on NO pattern**: `(a)?(?1)`, `(?:(a)|)(?1)`,
  `(?(DEFINE)(?<g>a))(?&g)` (both encodings) and `(a|(?1))` read `no` before
  and after. Their movers in the table above (and pf35 §5's 130-140 line
  diffs, the utf8 start gate) were the SWAP build's M2 artifact — composing
  `pcrec_nullable` while the field still read the arena zero at the seal —
  which publishing before the seal removes, so they are not movers of the fix.
- **Regression**: `tests/recursion/k69.rxt` (16 blocks, 70 cases, libpcre2
  10.46-verified: witnesses + nullable-callee controls + pf35's controls + the
  M2 E1 witnesses), 70/0 on both the base and the fixed build (answers do not
  move); `run_facts_checks.sh` [facts-e1] gains six call rows. Sabotage
  **S318** (every call nullable; `facts`) and **S319** (no call nullable;
  `harness` on k69.rxt); S206/S207 re-anchored. Report:
  `docs/dev/lanes/k69fix_report.md`.

The original entry follows, unchanged.

**Status: OPEN. Blocks [PATFACTS] 3.5's second half** (the E1 fact composing
`pcrec_nullable` at the root). Not an answer defect today: each copy is sound
for its own readers. It is a mover-in-waiting that the step's own gate
exists to catch, and design §9.1 classes it SEMANTIC. So it is filed, not
absorbed.

**The two copies.** `pcrec_nullable` (born `vm_nullable`, the emitter's;
`src/opt/mrl.c` since 3.5 c1) and `pcrec_minw(a) == 0` (the E1 fact,
`src/facts/widths.c`). They agree on every `AKind` but `A_CALL`, where each
reads its own call-graph fixpoint off the node. Those two fixpoints differ in
two independent ways:

- **(M1) greatest vs least.** `u.call.minw` is iterated from infinity DOWN
  (`callgraph.c`), which is the least fixpoint of the language and exact.
  `u.call.nonnullable` starts at `false` ("nullable") and only rises
  (`emit_vm.c` `vm_resolve_nonnull`), which is the GREATEST fixpoint of
  nullability. So a cycle whose only escape is through the call stays
  "nullable".
- **(M2) when.** `u.call.minw` is published by `pcrec_callgraph_build`,
  before the E1 seal. `u.call.nonnullable` is published inside
  `pcrec_emit_vm`, so at the seal every call reads the arena zero,
  "nullable".

**Minimal witnesses** (main `65482b45` = lane base; `--features all -p rx`):

| pattern | `pcrec_minw == 0` (E1 `nullable`) | `pcrec_nullable` | mechanism |
|---|---|---|---|
| `(a\|(?1))*` | body minw 1 | body NULLABLE: `RX_SLOT_EMPTY_GUARD0` emitted (control `(a(?1)?)*`, `(a\|b(?1))*`: none) | M1, live today in the emitter |
| `(a\|(?1))` | `no` | `yes` after the swap | M1 (+M2) |
| `(a)?(?1)`, `(?:(a)\|)(?1)` | `no` | `yes` after the swap | M2 |
| `(?(DEFINE)(?<g>a))(?&g)` | `no` | `yes` after the swap; **artifact moves** under `-e utf8` (the DFA gains the [K50] start gate: 32 diff lines) | M2 |

"After the swap" means a scratch build of 3.5 c1 with `widths.c` returning
`pcrec_nullable(root)`. On it, `(a)?(?1)` and `(?:(a)|)(?1)` also move
130-140 artifact lines on both encodings. The corpus mover count is in
`docs/dev/lanes/pf35_report.md` §5 (the chain's informational `gate_swap`
stage).

Ground truth for M1: `(a|(?1))`'s group 1 is `{a}`. PCRE2 10.48 (local,
light probe) matches `a` on `^(a|(?1))$` and fails `b` with error -52
("nested recursion at the same subject position"). It never matches empty.
So `pcrec_minw` is exact and `pcrec_nullable` over-approximates: the safe
direction for the guard (one slot and one test, never an answer), and also
safe for E1's readers (a kept start gate or a declined rescue).

**Dispositions for the ruling** (the lane recommends (a)):
- **(a)** Make the `nonnullable` fixpoint the LEAST one and move it into
  `pcrec_callgraph_build` beside `minw`'s. It is exact, it runs before the
  seal, and then `pcrec_nullable` composes at the root. The arena zero still
  reads nullable for an un-run walk, since only the published result
  changes. Emitted movers: the redundant guards on left-recursive callees
  (M1) disappear. That is a deliberate abi event and needs its own gate.
- **(b)** Replace the `A_CALL` arm with `a->u.call.minw == 0`. It has the
  same safe arena zero and deletes the `nonnullable` field and the emitter
  fixpoint. The movers are (a)'s. The design wants the arm KEPT
  (§4.3), so this needs a design amendment.
- **(c)** Keep the arm and the fixpoint as they are, and keep E1 on
  `pcrec_minw(root) == 0` permanently. R4 then stays two definitions, with
  the `A_CALL` difference documented rather than removed. No movers.

---

## K68 — FIXED 2026-09-27 (merged; lane k68fix, on top of `lane/reqrunenc2`, abi 38 -> 39, as I-112) — `rx_info.flags` keeps deny bits 28/29/30 set (found by pcrec-bench re-pinning I-111; fact-found by lane bit30)

**Status: FIXED, merged 2026-09-27** (lane `k68fix`, branch `lane/k68fix`,
2026-09-26). The three bits join `emit_info_def`'s `strategy_denials` mask
(`src/gen/emit_dfa.c`), the same shape as the bit-19 fix; `lib/pcrec.h`'s
comments on bits 28-30 each gain a "masked out of `rx_info.flags` ...
[K68] (FIXED)" paragraph matching every other masked bit. Verified against
the repro: router-prefix-order (`/user|/users`) reads `.flags = 2` under
default and under each of the three deny flags, where it read 1073741826 /
536870914 / 268435458 before the fix. `PCREC_ARTIFACT_ABI` 38 -> 39 in the
same change (D76/D94 ritual: the constant, `ABI_EXPECT` + the narrative
string, `match_api.md` §6's change-log entry (now `docs/dev/history/abi_changelog.md`), `run_recursion_identity.sh`'s
(B) pin re-derived to `b255027f`); `tuning.md` §2.27 gains the owed
cross-reference to §2.30 (litscan_s1.md §1.1 invariant 2). No pcrec-side
check pinned the old unmasked `.flags` value (confirmed by grep — none
existed), so nothing else needed re-pinning; `run_prechecks.sh` gains a new
§6 structural guard asserting `.flags` byte-identity under each of the
three deny bits on witnesses chosen so the flag cannot act on most of
them, validated in the failing direction (reproduces the exact pre-fix
values when the fix is reverted). Sabotage S295 drops one of the three
bits back out of the mask and is DETECTED by §6 alone (`harness` stays
green by design — the leak moves no answer). See
`docs/dev/lanes/k68fix_report.md`.

The original entry follows.

A reflection-surface defect, not an answer defect. `docs/spec/match_api.md`
§6.3's (`§6¶16`, in §6) rule is that `flags` records the REQUEST "with the testing/tuning
denials masked OUT, because an axis that changes no answer must not make two
identically-behaving artifacts differ in their reflection surface". Three
deny bits from [OPTLOOP.1] batch 1 are not masked: `-fno-vm-anchor-bound`
(bit 28), `-fno-end-window` (bit 29), `-fno-req-byte` (bit 30).
`strategy_denials` (src/gen/emit_dfa.c:2354) omits them, and the comment
at ~:2510 records the omission as the bit-19 defect class, deferred "to
their own delivery", which never came.

Repro at ec79d98c: router-prefix-order (`/user|/users`) has baseline
`.flags = 2`. With `-fno-req-byte` it is 1073741826, with `-fno-end-window`
536870914, and with `-fno-vm-anchor-bound` 268435458. Every other deny axis
sampled reads 2. The flags still move on floor-byte and uuid-grok, whose
pre-check is already `REQ_WHY "dominated"`, so the axis cannot act there.

Fix shape (class level): add the three bits to `strategy_denials`, the same shape as the
bit-19 fix. This is an abi event (emitted `.flags` bytes move on every
denied artifact). Re-derive the pins in these axes' own checks that assert
the current unmasked value (run_prechecks.sh, the end-window and
vm-anchor checks). Riding along: a sentence in tuning.md §2.27
cross-referencing §2.30. Denying bit 30 also removes S1's run-pin input,
by design (litscan_s1.md §1.1 invariant 2), but §2.27 alone never says so.

---

## K67 — FIXED 2026-09-29 (lane k67: [OPT-CLOSURE-CTX] + [OPT-RETRY-REUSE]) — compile TIME: `\p{L}+` under `-e utf8` took ~77 s in pcrec itself (found by pcrec-bench, utf8@0.1 rehearsal, prp-l, 2026-09-25; diagnosed by lane plplus the same night)

**Status: fixed** (2026-09-29, lane `k67`, `docs/dev/lanes/k67_report.md`).
The witness now compiles in **0.37 s of CPU** (Mac, one core; was 78.4 s on
the same box the same evening), through the same ladder, to a
BYTE-IDENTICAL artifact. Three general changes, none class-specific:

1. **The closure memo's hash was the 466 ns** ([OPT-CLOSURE-CTX]).
   `(k * FNV_PRIME) >> 20` over a key `(state << 32) | ctx` cannot carry the
   state into a small table's slot bits, so every (state, ctx) key of a
   closure landed in a handful of home slots and linear probing walked the
   cluster. `hash_slot` (the splitmix64 finalizer) replaces it at both
   tables in `src/ir/dfa.c`. Alone: the witness 78.4 -> 1.16 s, and a
   NULLABLE loop body — where the context is genuinely needed —
   `(?:\p{L}?)+ -e utf8` 26.6 -> 0.49 s.
2. **A loop no epsilon path re-enters opens no context**
   ([OPT-CLOSURE-CTX]). The redirect is the only reader of a context, and it
   needs an epsilon cycle through the loop's entry; `eps_cyclic` (an
   iterative Tarjan over the closure's own edges) finds the loops that have
   one and only those open a context. Exact, with the argument at
   `eps_edge`; one pass of the witness 0.42 -> 0.34 s on top of 1.
3. **The drop ladder no longer rebuilds the machines** ([OPT-RETRY-REUSE]).
   `src/opt/dfamemo.c` memoizes build+minimize across the driver's retry
   attempts, keyed by every input construction reads (NFA states, the build
   parameters, four option fields, the prior `subset_elems`), so the two
   drop rungs get the forward and reverse machines back instead of building
   them twice more: 0.99 -> 0.37 s. General: the VM's unroll ladder hits it
   the same way (its prefilter machines do not depend on K).

The class-specific share — the utf8 class lowered to a flat 600+-branch
alternation — is untouched and stays [CLS-TREE]'s; at 0.37 s it is no longer
a compile-time problem. Guard: `tests/resource/run_resource_tests.sh`
Section 1c (both witnesses under a 20 s CPU budget; the pre-fix binary is
killed on both).

The original entry follows.

**Status (as filed): deferred** (Frank, 2026-09-25: "hit everything class related at the same time like the class tree work... finish [the open queue] before taking this on"). Answers are correct; this is compile time only.

**Repro** (main 27a63314, Mac, one core): `build/pcrec -p rx -fcomments --features all -e utf8 -o out.c --pattern '\p{L}+'` → 77 s user, stamps `RX_ENGINE "dfa"`, `RX_ENGINE_SEL "size-cap-retry"`. Bench (ce658cb7, Linux gcc 15.2): 70.44 s plain / 106.22 s whole-subject; `\P{L}+` 41.04 / 61.89 s; gcc on the output 0.30 s. Controls: `\p{L}` (no `+`) 0.11 s; `\p{N}+` 0.07 s (`selected`).

**Two causes, measured:**
1. **The size-cap retry ladder rebuilds everything, 3×.** `compile_driver`'s retry loop (src/core/compile.c:826) re-runs parse→NFA→forward+reverse(+anchored) DFA→emit from scratch per rung (compile.c:1213 drop_eligible / K53-SELRETRY; compile.c:1269 premul_eligible / K59-PREMUL). Neither rung changes forward/reverse construction. `--max-emit-bytes` raised (no retry, `selected`) = 26.32 s; default (2 rungs) = 77.49 s. GENERAL (any pattern that takes the ladder), so filed separately as plan row **[OPT-RETRY-REUSE]**; K67 is its measured witness.
2. **The 26 s floor is subset construction** — 99.3% of samples in `make_state` (src/ir/dfa.c:1225) → `closure()`/`clo_walk()` (dfa.c:864/643). `\p{L}` is 677 UCD intervals (src/parse/uprops_tables.inc:3099); under `+` the 677-branch fan-out is re-walked at every loop-boundary DFA state (per-cell BFS calls 75,200→104,900, 1.4×; time 700×). Instrumented (lane plwhy): 92% of closure visits take the loop-context hash-memo path (~466 ns vs ~6 ns) — GENERAL, filed as plan row **[OPT-CLOSURE-CTX]**; the class-specific share (flat 600+-branch utf8 lowering) stays with [CLS-TREE].

No prior row covered it (K25 = minimization on long chains; K53/K59 = the size-refusal set, not time). Diagnosis record: session scratch /tmp/pcrec_plplus/report.md (transcribed here).

---

## K66 — FIXED 2026-09-25 — the necessary-RUN WINDOW choice decides whether a no-DFA-front VM call gives up, "C2b" (found by the `[OPT-LITSCAN]` S1 revision-3 D6 panel, critic s1crit-sound, 2026-09-25): on a backtracking VM route with no DFA prefilter, which 8-byte WINDOW of a longer necessary run the pre-check's compare scans decides which subjects get the cheap no-match proof, so the same subject flips NOMATCH ↔ steps-exhausted with the window

**Status: fixed** (2026-09-25, lane `k66fix`, candidate (a) as ruled by
Frank 2026-09-25 — K65's fix (a) extended to runs). On a VM artifact with no
DFA scan in front, a necessary run longer than the 8-byte window is now ALSO
compared WHOLE (`emit_req_run_rest`, `src/gen/emit_dfa.c`: a second scan loop
of the window check's own shape over `ReqRun.whole`, the run the window was
cut from), and K65's `rq_set[]` half skips every byte of the whole run. The
absence of ANY window of the run now proves NOMATCH, so the proof no longer
depends on the prior's window pick. `Job.req_run` is still the ONE field S1
reads: `bytes`/`len`/`idx` are the window exactly as before, and the new
`whole`/`whole_len`/`at` are published by the same call with
`bytes == whole + at` — no fork. Regression
`tests/base/k66_precheck_whole_run.rxt` (16/0; 8 failed as `steps` on the
k65fix base `bbbf58e5`), `tests/codegen/run_prechecks.sh` §5.9, sabotage
S278, `docs/spec/tuning.md` §2.29, abi 34 -> 35 (12 of 6,642 census
artifact-configs move). `docs/dev/lanes/k66fix_report.md`.

The original entry follows.

**Status (as filed): OPEN.** K65's own shipped fix (candidate (a): pre-check every
necessary-SET member on a no-DFA-front VM route) does NOT close it — C2b is
the run-length analogue, one level up: a WINDOW of a necessary run LONGER
than `REQ_RUN`'s emitted cap (`docs/design/literal_scan/reqpos_2b.md`), not a single
byte. Fix shape pending Frank's ruling: extend K65 (a) to pre-check every
necessary WINDOW on those routes (or take the window findings-blind there,
per `docs/design/findings/design.md` §6.2a's own C2b row, which found this
case by argument before this panel measured it). Not itself an
`[OPT-LITSCAN]` S1 defect — S1 does not cause it and does not fix it — but
S1's pin (`run_o`, `litscan_s1.md` §1.1) and its `OfsTest.run_bytes`/
`run_len` (§1.3) both read `Job.req_run`, the SAME field any C2b fix reads;
a fix that forked the field would silently diverge S1's pin from the
pre-check it is meant to dominate. `[OPT-LITSCAN]` S1's step 6 (the
floating-run pre-check's loop conversion, `litscan_s1.md` §7.2) is
SEQUENCED AFTER this fix, or a ruling not to take one, because step 6
rewrites exactly this loop.

**Repro** (measured on the (unmerged) `k65fix` build by the S1 revision-3
panel's `s1crit-sound`):

    build/pcrec -p rx --features all -e byte --emit-main --pattern '(x?)([a-z]+)+eeeeeeee~#~#~#~#\1'   # RX_REQ_RUN "7e237e237e237e23@0" (the window "~#~#~#~#")
    build/pcrec -p rx --features all -e utf8 --emit-main --pattern '(x?)([a-z]+)+eeeeeeee~#~#~#~#\1'   # RX_REQ_RUN "6565656565656565@0" (the window "eeeeeeee")
    subject: 'e' + 'a'x36 + '~#~#~#~#'  ->  byte artifact: steps exhausted (~1.97s);  utf8 artifact: nomatch (instant)
    (same result at 40 a's)

Both artifacts stamp `RX_VM_PREFILTER "none"` — no DFA in front, exactly
K65's route. The necessary run is longer than the 8-byte window `REQ_RUN`
emits, so which slice is picked decides which subjects the compare proves
absent linearly: a subject holding the OTHER window reaches the VM
backtracker instead.

**Why no check saw it:** the same reason as K65 — `run_axes.sh` counts a
one-sided give-up as budget-bound (GIVEUP1 closes that, unmerged on
`lane/chkgaps`) — and additionally, K65's own fix and regression corpus are
scoped to the single-byte necessary SET, not the necessary RUN's window
choice, so K65's own witnesses cannot reach this.

**Fix candidates (to rule):** (a) extend K65's fix (a) to runs — pre-check
EVERY necessary window on no-DFA-front VM routes (any window's absence
proves NOMATCH); (b) readers take a findings-blind fixed window rule there
(the shape `findings/design.md` §6.2a's C2b row already frames); (c) K64's
option C analogue (refill the step budget at the run pre-check).

## K65 — FIXED 2026-09-25 — the necessary-byte PICK decides whether a no-DFA-front VM call gives up (found by the [FINDINGS] D6 panel, critic fcrit-sound, 2026-09-25): on a backtracking VM route with no DFA prefilter, which member of the necessary set the pre-check memchr's decides which subjects get the cheap no-match proof, so the same subject flips NOMATCH ↔ `PCREC_ERR_STEPS` with the pick

**Status: fixed** (2026-09-25, lane `k65fix`, fix (a) as ruled — D123
addendum 8 item 1; `docs/dev/lanes/k65fix_report.md`; branch `lane/k65fix`,
pending merge). On a VM artifact with no DFA scan in front
(`RX_VM_PREFILTER "none"`) an emitted pre-check is now followed by a
`memchr` of every remaining member of the necessary set
(`emit_req_set_rest`, src/gen/emit_dfa.c, reading the new `Job.req_set`
that `pcrec_req_byte` publishes), so any absent member proves NOMATCH
whatever the pick. The repro answers NOMATCH under both `-e byte` and
`-e utf8`. The same hazard held for a FRAMELESS unanchored forced-VM program
(retried at every start: `[a-z]+Z.@` gave up on WORK over 200 KB of `a`s
lacking `@`), and the fix covers it by the same predicate. Regression:
`tests/base/k65_precheck_whole_set.rxt` (9 of its 24 cells give up at
5a2094e7, all pass after), `tests/codegen/run_prechecks.sh` §5.8 (renumbered
at the k66fix landing rebase — chkgaps' concurrent §5.7 landed on main
first), sabotage
S277 (DETECTED). abi 33 -> 34 (452 of 6,642 census artifact-configs gain
the 6-line block). Residue, stated in `docs/spec/tuning.md` §2.29 at the
time: a run longer than `PCREC_MAX_REQ_RUN_EMIT` is truncated to a window
the prior chooses, so a subject holding every set byte and one window of a
long run but not another was still prior-dependent — filed as K66 and
FIXED the same day (lane `k66fix`, the whole run compared). The text below is the
original filing. Pre-existing on
main; not a wrong answer (a give-up is honest under `docs/spec/limits.md`
§1), but an answer → give-up divergence driven by a SPEED decision, and it
falsifies `src/opt/reqbyte.c`'s / `src/opt/prefix_k.c`'s "can never cost a
match" at the give-up level. [FINDINGS] would make every user bundle a
switch for it.

**Repro** (main, reproduced by the critic):

    build/pcrec -p rx --features all -e byte --emit-main --pattern '(x?)([a-z]+)+Z.@\1'   # RX_REQ_BYTE "90" (Z)
    build/pcrec -p rx --features all -e utf8 --emit-main --pattern '(x?)([a-z]+)+Z.@\1'   # RX_REQ_BYTE "64" (@)
    subject: 'a' x 31 + 'Zb'  ->  byte artifact: steps (≈2.4 s);  utf8 artifact: nomatch (instant)

The backreference declines the hybrid, so no DFA scan proves absence
linearly; only the one picked byte's memchr does.

**Why no check saw it:** run_axes.sh counts a one-sided give-up as
"budget-bound" (closed on unmerged lane/chkgaps as GIVEUP1); the corpus has
no exponential-on-length-30 subject.

**Fix candidates (to rule):** (a) on no-DFA-front VM routes, pre-check EVERY
member of the necessary set (any absent member proves NOMATCH) — pick- and
findings-independent; (b) readers take a findings-blind fixed rule there;
(c) K64's option C (the pre-check refills the step budget). Manager leans (a).

## K64 — FIXED 2026-09-25 — [OPT-PRECHECK-ADMIT] G2 (found by pcrec-bench [B84]/O-52, diagnosed by lane b84read 2026-09-25): on a step-budgeted, framed, forced-VM one-attempt artifact, declining the necessary-byte pre-check turns a NOMATCH into `PCREC_ERR_STEPS`

**Status: fixed** (2026-09-25, lane `k64fix`, fix A as ruled by Frank;
`docs/dev/lanes/k64fix_report.md`). `req_route_one_attempt`'s VM arm now also
requires a linear attempt — `fit.prefilter && !fit.prefilter_collapsed` (an
exact hybrid) or `Job.vm_frameless` (published by `vm_plan_entry` from the
same `has_push` that stamps `<PREFIX>_VM_FRAMELESS`). The repro answers
NOMATCH after one `memchr` at 0 VM steps; the bench's five subjects answer
as PCRE2 does (71 no-match / 4 match over the 75, as at `b1885a83`).
Regression: `tests/base/k64_precheck_forced_vm.rxt` (4 of its 9 cells fail
on 6ef76820-behaviour, all pass after), `tests/codegen/run_prechecks.sh`
§5.6, sabotage S274 (DETECTED, `corpus:4fail/5pass`,
`prechecks:2fail/256pass`). Spec: `docs/spec/tuning.md` §2.29's G2 and
answer-identity paragraphs corrected. Emitted-C census: 176 of 6,634
artifact-configs move, every one `one-attempt` → `emitted` on a framed,
unguarded, anchored VM artifact — including 41 on the AUTO route (backref /
linked-call patterns, which decline the hybrid outright), which the brief's
prediction did not name and the rule covers; see the report.

*As filed:* the fix was `docs/dev/optloop/cycle2_admitfix_reading.md` §1.8
(A). Not a wrong answer: `docs/spec/limits.md` §1 makes a give-up honest. It
was an answer → give-up regression, and a divergence from PCRE2, and it
broke `docs/spec/tuning.md` §2.29's answer-identity sentence.

**Repro** (`docs/dev/optloop/admitfix/giveup_repro.sh`, transcripts beside it):

    pcrec -p rx --features all --engine=vm --pattern '^([a-zA-Z0-9._%+-]+)+@' -o a.c
    subject: 'a' x 30 (no '@')  ->  rx_search returns -2 (PCREC_ERR_STEPS)

- At `6ef76820`, 500,000,001 VM steps; at `b1885a83` (pre-check emitted),
  0 after one `memchr`.
- PCRE2 10.46 (reference box) and 10.48 both answer `No match` for any such
  subject under 5,000 bytes. Their last-code-unit check applies to anchored
  patterns below `REQ_CU_MAX`; the 4,999/5,000 boundary was measured.
- The bench hits it on 5 of 75 `capability` short subjects (`sd-empty-alt-hit`,
  `sd-empty-alt-miss`, `sec-github-pat`, `v-uuid-badnibble`, `v-uuid-valid`)
  on `vm-caps` and `vm-in-caps`. **The same five gave up identically at
  `25b1984f`**, before batch 1's pre-check existed. Batch 1 fixed them without
  anyone intending it, and G2 reverted that. Across the four pins' 1,992 cells
  this pair is the only one whose pass/fail ever changed.

**Mechanism.** `req_route_one_attempt` (`src/gen/emit_dfa.c`) calls a VM
artifact "one attempt" from `Job.start_anchor` alone, and `req_admit` then
declines the pre-check (`REQ_WHY "one-attempt"`). The argument in §2.29 is
that "the single attempt reads at most the same window". That holds for the
DFA, and for a VM with `RX_VM_PREFILTER_LANG "exact"` in front (the auto route
here: a linear decider). It fails for a backtracking program. This pattern's
one attempt costs `3·2^(L−2) − 2` steps over a leading class run of length L,
so the 500M default budget (D51, per call) runs out at L = 30. The pre-check
was also a NO-MATCH PROOF that bounded the call, not only an attempt skipper.

**Population at `6ef76820`, `capability@0.1`:** the 6 forced-VM one-attempt
artifacts with `RX_VM_FRAMELESS 0` (`email-nested-plus`, `ipv4-near-miss`,
`wild-datetime-moment-iso8601`, `wild-validator-email-owasp`,
`wild-validator-ipv4-owasp`, `winpath-near-miss`). Only `email-nested-plus`
reaches the budget on the bench's subjects. The others pay polynomial
search-regime cost (+24% to +79%, reading §4). Every auto-route one-attempt
artifact is a DFA or an exact hybrid, so none is affected.

**Proposed fix (A):** G2's VM arm declines only where the attempt is linear
by a fact the emitter holds: an exact-language hybrid prefilter, or a
frameless program.
- **Cost:** the forced-VM throughput wins on 6 cells go back to the ~23.1 µs
  floor, which is `b1885a83`'s state (reading §1.8).
- **The same change must also carry:**
  - a `tuning.md` §2.29 hunk that corrects both sentences (D80);
  - a sabotage row whose witness is the repro above (answer-detectable,
    `-2` vs `0`);
  - a `tests/known_fail/` → corpus regression.
- The general follow-on, the pre-check as the step budget's first refill (C),
  is D77-gated (reading §1.8).

**Why no check saw it:**
- `admitimpl_answerdiff.py` ran only auto-route arms, although its own
  subject list holds the witness (`b"a"*40`).
- `tests/axes/run_axes.sh:780` classifies a one-sided give-up as
  budget-bound, never a failure.

This is a learnings.md §3 candidate: count give-up TRANSITIONS as their own
population.

**Two check gaps CLOSED, standing (lane `chkgaps`, merged 2026-09-25
alongside fix A above — this paragraph is UPDATED from chkgaps' own
"the bug itself still open" wording, written before the two lanes'
work was reconciled; chkgaps' OTHER two closures, the mech `encoding`
arm's clean-tree baseline and the VM class-fold agreement check, are
unrelated to K64 and are not repeated here — see `tests/mech/CLAUDE.md`
and `docs/dev/lanes/chkgapsmerge_report.md`).** `dump_diff.awk` now
classifies a one-sided give-up as its own `GIVEUP1` bucket, and
`run_axes.sh` promotes every such case to a failure unless the axis
names it in `GIVEUP1_ALLOWANCE` (empty today — see
`tests/axes/CLAUDE.md`) — exactly K64's own shape (an axis turning a
NOMATCH into a step give-up) would previously have read as ordinary
budget-bound, never investigated. Neither this nor the change below is
the fix itself, and neither needed the fix to be worth landing: they
close a REACH gap the admission differential
(`admitimpl_answerdiff.py`) had by running AUTO-route arms only.
`tests/codegen/run_prechecks.sh` §5.7 (sabotage S276) is the second —
an UNANCHORED positive control for G2's admission rule, a population
K64's own witness (anchored, §5.6, sabotage S274) never reaches, and
one this construct had NO check on before this lane. chkgaps also
briefly added `tests/known_fail/k64_precheck_forced_vm.rxt`; it was
RETIRED at merge (never shipped in a `make test` run) because lane
`k64fix`'s own regression, `tests/base/k64_precheck_forced_vm.rxt`,
landed the same day covering a superset of the same witnesses — see
`docs/dev/lanes/chkgapsmerge_report.md`.

---

## K63 — [VAR] panel (varfix, 2026-09-23), pre-existing, documentation/tree fact (not a compiler bug): `src/core/internal.h:877`'s own census of `default:`-carrying `AKind` switches names four sites; there are five

**Status: FIXED 2026-09-23 ([VAR] M5, lane varmvp)** — the census comment
now states five, names `vm_isl_words` and gives its verdict (UNREACHABLE for
either anchor spelling, since it runs only over an island's own `A_CLASS`
literal branches), and records the general lesson the miscount demonstrates:
a census written into a comment is a number with no reader, and nothing
failed when a fifth site appeared. Left as prose rather than promoted to a
check, because the population it counts is exactly the population that raises
no compiler alarm, so a check over it would share a source with its subject
(learnings.md §3). Original entry below, unchanged.

`src/core/internal.h:877-879` records D62 control 3's discharge: "§8.3 names
four sites as the residual the flag spelling cannot cover — the `Ast.k`
switches carrying a `default:` arm, `src/gen/emit_vm.c` x3 and
`src/opt/revdet.c` x1." Measured (D6 panel, `[VAR]` design review,
mech.md F10): there are **five** — `src/gen/emit_vm.c:1723`/`default:1747`
(`vm_det_seq`), `:1792`/`:1817` (`vm_cap_offsets`), **`:3711`/`:3785`
(`vm_isl_words`)**, `:5006`/`:5128` (`vm_rev_emit`), and
`src/opt/revdet.c:475`/`:526` (`pcrec_revdet_first`). `vm_isl_words`
postdates the census — it landed with `[ENG-ISL]` STEP 1 on 2026-09-03 — and
appears in neither the wave-C nor the `[M6.6.2]` nor the `[DD-14]`
re-inspection records at that field.

**All five happen to be safe** for every kind added since, including
`[VAR]`'s own `A_VAR` (decline / decline / decline / hard compile error /
widen-to-all-bytes), so this is not a soundness bug — it is a finding about
the AUDIT RECORD: a lane following `internal.h:877`'s "forced audit site"
framing reads the comment, inspects four sites, and never opens the fifth.
Fix: update `internal.h:877-879`'s prose to name all five sites when a lane
next touches that comment (D80 does not require an immediate edit for a
count correction with no behavioral consequence, but the next lane adding an
`AKind` should not inherit the miscount). — [TOUR-3] review (lane tour3rev, 2026-09-20), pre-existing, module `quoting`: `[0-\E]` is REFUSED where PCRE2 compiles the two-member class {'0','-'}

**Status: FIXED 2026-09-21 (lane adm0921, ADMIN-0921 item 4).** Repro (CONFIRMED by the manager against local libpcre2
10.48 with pcre2test — `/[0-\E]/` matches "0" and "-"; the repo's own 10.46
record agrees: extension_design.md §16.1's order/dissolution line, the
probe_qe.c F-x4 pin, check08_endpoints.c's step-1 comment):

    build/pcrec --features quoting -p rx -- '[0-\E]'
    pcrec: missing terminating ] for character class (pattern offset 0)
    build/pcrec --features quoting -p rx -- '[a-\E]'
    pcrec: range out of order in character class (pattern offset 2)

MECHANISM (the reviewer's diagnosis, src/parse/parse.c): `cls_skip` is
transparent to a bare `\E` and to `\Q\E`, but `cls_peek_past_dash` (the
dash-vs-literal lookahead) is transparent only to the four-byte `\Q\E` —
so the lookahead sees the backslash, commits to a RANGE, `cls_skip` then
dissolves the `\E`, and the class's own `]` is consumed as the high
endpoint. `[0-\E9]` and `[0-\Ea]` are correct; only the bare-`\E`-then-`]`
case was wrong.

**THE FIX**: one shared helper, `cls_dissolve_len(cx, pos, in_quote)` — "how many
bytes at `pos` are a dissolving quote marker with nothing between its open
and its close" (2 for a bare `\E`, 4 for `\Q\E`, 0 for neither), called by
both `cls_skip` (which mutates `cx->pos`) and `cls_peek_past_dash` (which
only looks ahead), so the two cannot disagree about what dissolves — the
`general mechanisms, not special cases` shape rather than a second
narrower recognizer. `cls_peek_past_dash` previously recognised only the
four-byte `\Q\E` spelling; it now reads the same rule `cls_skip` always
did. Oracle-verified against local libpcre2 10.48-Homebrew (the box's own
libpcre2, per the standing NOT-the-reference caveat) and pinned in
`tests/quoting/k62_class_range_e.rxt` (outside the D27-blinded `d27/`
corpus): `[0-\E]` = {0,-}, `[a-\E]` = {a,-}, `[0-\E9]` = 0-9, `[0-\Q\E]`
= {0,-} (the pre-existing spelling, kept as the fix's own control), and
the negative control `[0-\E` (never closed) still refuses. Neither
`tests/reject/` nor any other corpus pinned the pre-fix refusal of
`[0-\E]` (grepped for it — none found), so nothing needed re-pinning in
the other direction.

## K61 — [TOUR-4], r61 F1, found 2026-09-20 (Fable's personal review of the five most complicated sections): `DFA_INVARIANT` in `src/ir/dfa.c` was `abort()`, contradicting `docs/spec/match_api.md`'s "It never `abort()`s the caller on the compile path" promise

**Status: FIXED 2026-09-20 (lane `tour4`).** `DFA_INVARIANT` was
`#define DFA_INVARIANT(cond) do { if (!(cond)) abort(); } while (0)`,
its own comment justifying the choice as "this file's existing idiom
for a condition that cannot happen (tab_grow, intern)" — STALE since K7
(2026-08-18, above) moved this file's allocation failures off that
idiom entirely and onto `pcrec_ctx_nomem`/`pcrec_ctx_fail`, precisely so a
library caller under memory pressure is never killed. The macro's
`abort()` was the one place left in this file where a "cannot happen"
condition still could kill the caller, and it was reachable from
`pcrec_compile` at THREE sites (not two — the tour item that found this
named two from memory; a grep found three): `clo_open`'s "loop not
already open" check (`dfa.c:605` at this fix), `clo_walk`'s "the open
loop is the walk's context stack top" check (`dfa.c:684`), and
`closure()`'s "the seen/emit stamp generations stayed in lockstep"
check (`dfa.c:874`).

**THE FIX**: `DFA_INVARIANT` now takes the owning `Ctx *` and a message
and refuses through `pcrec_ctx_fail(cx, 0, "internal error: %s", msg)` —
the SAME exit every other "pattern too complex"/"cannot happen" site in
this compiler uses, so detection is unchanged (still fuzzable, still
corpus-catchable) and a caller now gets an ordinary `-1`-with-diagnostic
return instead of a killed process. `cx` reaches all three sites through
a new `Ctx *cx` field on `Clo`/`CloScratch`, populated once by
`pcrec_build_dfa` (which already owns `cx`) — `closure()` reads
`sc->cx` for its own site and builds `Clo cl` carrying it forward for
`clo_open`/`clo_walk`'s. Each site names its own invariant's text
rather than sharing one generic message. The macro's stale comment is
rewritten to say so.

**`docs/spec/match_api.md`'s promise is UNCHANGED — the fix makes the
headline sentence true rather than requiring new wording** (D26/D80):
"It never `abort()`s the caller on the compile path" was already the
contract; these three sites were the gap between the sentence and the
tree. **One caveat for a future reader of that section**: the very next
sentence there still enumerates "Two `abort()`s remain in the code
deliberately... a 'cannot happen' DFA structural invariant, and the
syntax-dump path's detached string buffers" — that count is now stale
(only the syntax-dump one remains, and it is legitimately out of scope:
it runs outside a compile with no `Ctx`/`pcrec_error` to report through).
This lane left that sentence untouched per its brief; a follow-up
edit to correct "two" to "one" there is owed.

**Since K204 (2026-12-22)** the first two sites are one: `clo_open` and
`lctx_find` are gone, and `clo_walk` asserts at each arrival at a loop
that the top of the open loops has the smaller state index. `closure()`'s
lockstep check is unchanged; later work added other `DFA_INVARIANT`
sites, which a grep lists.

**Regression guard**: `tests/mech/sabotages/S262_dfa_invariant_loop_open_
inverted.sh` inverts that arrival check (`top < s` to `top >= s`), which
fires the invariant on the first loop a DFA build arrives at inside an
open one rather than only on a real open-loop-context conflict —
`tests/harness/run.sh` over the full corpus is the detector (a large,
ordinary, non-crashing wave of compile failures where the pre-fix
`abort()` shape would instead have killed the harness process on the
first reached pattern). See `docs/dev/lanes/tour4_report.md` for the
mech run's own DETECTED confirmation.

---

## K60 — [REVW.U], found 2026-09-17 by the allocation-failure injector's own first real run (lane waveu): an allocation failure ANYWHERE BUT THE LAST INTERNAL ATTEMPT of a compile is frequently SWALLOWED — `pcrec_compile` returns 0, no diagnostic, an artifact from a later fallback attempt nobody asked for

**Status: FIXED 2026-09-18 — BOTH CLASSES, by two separate changes on the
same day.** The LADDER class (mechanism (B), 108/148, disposition (2)) is
fixed by lane `k60fix` (`e6e4aa72`, D109): a genuine `pcrec_ctx_nomem` arrival is
exempt from the ladder's blanket catch, carried per-arrival in `Ctx`.
The LEGEND class (mechanism (A), 40/148) is fixed by lane `d105`
(`6e14d210`, D105): `emit_state_legend`'s raw allocations are deleted
outright rather than rerouted, so there is no silent-degradation path left
to diagnose. **The two fixes are disjoint and neither could have reached
the other's class** — the legend never called `pcrec_ctx_nomem` and so never
arrived at the recovery point D109 repairs, which `k60_measurement.md` §4.3
measured in advance (108/108 and 0/40). `make alloc` is green on all four
witnesses: W1 15 → 0, W3 25 → 0, W4 108 → 0, in the single-shot sweep and
the sustained one. See the LANE K60FIX note at the end of this entry, D109
and D105 in `decisions.md`, and `docs/dev/lanes/d105_report.md` §2. The rest of this entry, unless marked otherwise, is the
ORIGINAL FILED TEXT plus the 2026-09-18 measurement's own corrections
(k60meas) — a design question about the retry ladder's own state
discipline (`docs/dev/reviews/lens_reports/lens5_unit_seams.md` R1's own
residual: build the injector, do not fix everything it finds), not a
one-line patch a check-writing lane should narrow blind (K49fix's own
precedent for filing rather than narrowing a defect found while building
something else).

**FOUND BY**: `tests/core/alloc_check.c` (`make alloc`), sweeping every
allocation over three witnesses. `W2` (`[a-z]{2,10}`, `--engine=vm`) is
the CLEAN, CONFIRMED reproduction of a DIFFERENT, already-fixed defect
(F1 — see below); `W1` (`[a-z]+`, DFA, `--engine=auto`) and `W3`
(`\p{L}` under `-e utf8 --features unicode-props`, which needs
`[K53-SELRETRY]`'s drop rung to compile at all) both show THIS one: on
the CURRENT (F1-fixed) tree, 15 of 72 (W1) and 25 of 328 (W3) forced
allocation failures make `pcrec_compile` return 0 — a SUCCESSFUL
compile — despite the Nth allocation call genuinely having returned
NULL.

**ONE CONFIRMED MECHANISM (by reading `src/core/compile.c`), likely one
of several sharing the same shape.** `cx.size_cap_refused` is set
`true` at exactly one site (`:1687`, the post-emission size check) and
is **never reset to `false`** anywhere in the retry loop — not by
`job_cleanup`, not at the top of any rung's `continue`. `cx.dfa_overflowed`
has the same shape. Both are read by LATER rungs' eligibility tests
(`size_eligible`, `drop_eligible`, the K59-PREMUL rung) as "did THIS
attempt just get refused by the cap" — they actually mean "has ANY
attempt in this compile's whole retry history ever been refused." So an
attempt that legitimately overflows sets the flag, triggers a real
retry rung, and if THAT retry attempt then hits a genuine, unrelated
`pcrec_ctx_nomem` (allocation failure), the STALE flag makes a FURTHER rung
look eligible for a reason that has nothing to do with why this attempt
actually failed — and if that further rung succeeds (which it usually
does, since the injector's own fail-at-N counter never repeats a hit),
the OOM is silently absorbed.

**A SIBLING MECHANISM, DOCUMENTED IN THE CODE'S OWN COMMENT, explains
W1 (a tiny DFA pattern that never approaches any size cap and cannot be
explained by the mechanism above).** `[ART-SIZE]`'s size-term LADDER —
which tries several `--unroll=K` candidates as part of ORDINARY VM
compilation, not as error recovery — states its own catch-all rule at
the top of `compile_driver`'s `setjmp` handler: *"A LADDER attempt's
failure — for ANY reason: the node cap, the replication product, a
repeat-copies refusal, the scratch abort, ANYTHING — means 'this K is
out', never the compile's answer."* That rule is written correctly for
the ladder's own job (a K that cannot fit does not doom the compile) and,
by construction, applies identically to a K whose OWN allocation happened
to fail — the two are indistinguishable at the one shared `setjmp`. W1's
`[a-z]+` is capture-free and tiny, so this is the more likely explanation
there than the size-cap flags above; neither W1's own ladder engagement
nor whether a THIRD, distinct mechanism is also contributing has been
traced past this level.

**WHY NO EXISTING CHECK COULD SEE IT.** The final artifact is a real,
correct compile of a real pattern — no wrong answer, no crash, `rc ==
0`. The only externally observable costs are an extra internal attempt
(cheap) and a masked diagnostic. The one population that can reach it
at all is "a pattern whose compile takes more than one internal
attempt" crossed with "an allocation happens to fail on a NON-FINAL
attempt" — exactly what `tests/resource/`'s `ulimit -v` approach
cannot steer to (an address-space limit fails whichever allocation
crosses the line first, almost always on the LARGEST, usually final,
attempt) and exactly what a chosen-Nth-call injector can.

**F1 IS A SEPARATE, NARROWER DEFECT AND IS CONFIRMED FIXED, CLEANLY, BY
THE SAME INJECTOR — this is the useful negative result inside this
entry.** `W2` (`[a-z]{2,10}`, `--engine=vm`) is a single-attempt compile
(no retry, no ladder — too small to reach either) that writes to
`vm_cursor_rep`'s `scr_test`/`scr_desc` `StrBuf`s, F1's own reaching
sequence. Run against a `git archive` of `23eb3d34`'s PARENT (F1
unrepaired): **`FAIL: W2 (VM cursor rung): 1 of 11 forced allocations
KILLED THE PROCESS BY SIGNAL (K7's abort() class) -- first at N=3,
signal 6`** (SIGABRT — `sb_grow`'s unattached-buffer `abort()`
verbatim). Run against the current, F1-fixed tree: **`PASS: W2 (VM
cursor rung): every one of 11 forced allocation failures was diagnosed
(rc == -1, non-empty message), never abort/signal/success`.** K60's own
mechanism is entirely absent from W2 (11 total allocations, no retry
ladder ever engages for a pattern this small), which is what makes it
the clean witness for F1 specifically and not for K60.

**FRANK'S RULINGS 2026-09-18, both classes now decided:**
- **LADDER class (108/148): TAKE THE FIX.** Carry the OOM in the `longjmp`
  VALUE — no stored state, per-arrival by construction — per
  `k60_measurement.md` §4.4's standards-clean spelling (`v = setjmp(env)`
  is outside C11 7.13.1.1p2, so the memo's spelling is the one to build).
  Measured 108/108. Disposition (1) is STRUCK as refuted.
- **LEGEND class (40/148): D105 BUILDS AS ORIGINALLY RULED**, via its own
  algorithm rider's restructuring (`path` becomes a fixed 40-int local and
  its unbounded allocation is DELETED; the four BFS arrays move to the
  Job's arena with the Ctx attached so refusal rides the existing general
  mechanism; brief mode halves the scratch on large machines). See the
  D105 re-ruling in `decisions.md`. This eliminates the silent-degradation
  path rather than announcing it, so K60's disposition (3) does not apply
  to this class either.
  **LEGEND CLASS FIXED `6e14d210` (lane d105, 2026-09-18), exactly as
  ruled.** All 40 absorptions are gone: `tests/core/alloc_check.c` reads W1
  15 -> 0 and W3 25 -> 0, in the single-shot sweep and the sustained one,
  and those two witnesses' total swept POPULATION falls 72 -> 57 and 328 ->
  303 — the five deleted raw allocations per emitted machine, which is the
  direct evidence the site is gone rather than merely quiet. Emitted bytes
  unchanged corpus-wide; not an `abi` event. The check now PINS both
  numbers per witness, so a legend-class absorption is red and a future fix
  must re-pin rather than silently turn a red line green.
  **K60's LADDER class (108/148) is not closed by this one and never could
  have been**, by construction: `emit_state_legend` never called
  `pcrec_ctx_nomem` and never reached the recovery point, and the ladder fix
  never reaches the legend — the two halves are disjoint, which
  `k60_measurement.md` §4.3 measured in advance (108/108 and 0/40). It is
  closed by its OWN change, lane `k60fix`'s `e6e4aa72` (D109), landed the
  same day; with both merged, W4 reads 0 and the entry's four witnesses are
  green.

**MANAGER AMENDMENT 2026-09-18 (lane k60meas's measurement, Frank-chartered
after he rejected the manager's flag-shaped first proposal). THIS ENTRY'S
DIAGNOSIS IS WRONG IN THREE PLACES; READ THE MEMO
(`docs/dev/k60_measurement.md`) BEFORE ACTING ON ANY SENTENCE ABOVE.**

1. **The "ONE CONFIRMED MECHANISM" above DOES NOT EXIST.** `Ctx cx` is
   declared INSIDE the attempt loop and `memset` at the top of every
   iteration (`src/core/compile.c:704-706`), so `size_cap_refused` and
   `dfa_overflowed` are per-attempt BY CONSTRUCTION — there is nothing to
   reset and no staleness to carry. `build_anchored_dfa` additionally
   saves/restores `dfa_overflowed` around the optional build (`:285`/`:298`)
   for exactly the reason this entry imagined was unhandled. **Disposition
   (1) below is a fix for a defect that is not there.** Zero of 148 measured
   absorptions are attributable to a stale eligibility flag. One narrow
   intra-attempt window survives (a `pcrec_ctx_nomem` escaping `build_anchored_dfa`
   between the flag write and the restore) — named, no witness, not measured.
2. **The real attribution, 148 absorptions each cited by `file:line`:**
   **108 (73%)** the `[ART-SIZE]` ladder's blanket catch discarding genuine
   `pcrec_ctx_nomem`-routed OOMs as "this K is out"; **40 (27%)**
   `emit_state_legend`'s raw mallocs returning silently on NULL
   (`src/gen/emit_dfa.c:3615-3618`, `:3660`) — a path that never calls
   `pcrec_ctx_nomem`, never longjmps, and never reaches the recovery point, which
   is why no property of the recovery point can fix it. **That 27% IS D105'S
   OWN UNBUILT RULING** (see the D105 status note in `decisions.md`), not a
   new finding. (It was built later the same day — `6e14d210` — which is
   what this amendment's own discovery set in motion; the sentence stands
   as the measurement found it.)
3. **The defect is far narrower than the filed rates suggest.** Under
   SUSTAINED failure (fail allocation N and every one after it — the
   experiment that separates graceful degradation from luck) absorption
   collapses: 0.0% on `\p{L}` and on the new size-term-ladder witness, and
   W1's five survivors are its LAST FIVE allocations, where nothing needs
   memory afterwards. Against a genuinely failing allocator **564 of 569
   forced failures still produce a correct refusal** (0.9% residual). The
   reachable population is **2 of 3,159 corpus patterns (0.06%)** at default
   axes, 17 (0.54%) under `-e utf8`.
4. **Candidate fix, measured not argued** (prototyped behind `PCREC_K60_FIX`,
   NOT landed): carrying the OOM in the `longjmp` VALUE rather than in
   stored state eliminates **108 of 108** ladder absorptions and **0 of 40**
   legend ones — sound and complete for the `pcrec_ctx_nomem`-routed class,
   structurally unable to reach the legend class. `v = setjmp(env)` is
   outside C11 7.13.1.1p2, so a landed version uses the memo §4.4 spelling.

**Three dispositions, left to Frank** (K59's own precedent for a filed
retry-ladder finding): (1) reset `cx.size_cap_refused`/`cx.dfa_overflowed`
(and any sibling per-attempt flag the ladder shares) to their entry
state at the top of every retry iteration, so each attempt's
eligibility tests see only what THAT attempt did — the narrow fix, but
touches the one recovery point every rung shares, worth a measured pass
over every rung's reachability before landing; (2) have `pcrec_ctx_nomem` set
a flag checked BEFORE any rung's own eligibility test and BEFORE the
ladder's blanket "this K is out" catch, so a genuine allocation failure
always propagates regardless of what a prior attempt left set (cheaper,
additive); (3) rule the masking ACCEPTABLE as documented behaviour (a
caller who sees `rc == 0` got a correct artifact, and "try harder before
giving up" is the ladder's whole point) — the position this entry does
NOT take, since K7's own rule ("pcrec is a library, and aborting kills
the caller's process") is about SILENT failure paths, and a masked
diagnostic on a genuinely-failing allocator is silent in exactly K7's
sense, one layer up from `abort()`.

Population: not measured beyond the three witnesses above — filed as
found, per the injector's own residual (a full-corpus sweep of "does
this pattern need more than one internal attempt" crossed with "at
which allocation index" is D77-gated on a measured need, not built
speculatively here). The exact mechanism for W1 and the question of
whether a THIRD distinct absorption path exists are both open.

**LANE K60FIX 2026-09-18 — THE LADDER CLASS (MECHANISM (B)) IS BUILT.**
Disposition (2) landed exactly as k60_measurement.md §4.4 spelled it:
`pcrec_ctx_nomem` sets a new per-attempt `Ctx` field, `failed_nomem`
(`src/core/internal.h`), before its `longjmp`; `compile_driver`'s
`setjmp` handler (`src/core/compile.c:838`) tests it FIRST, ahead of
every rung's own eligibility test and ahead of the `[ART-SIZE]` ladder's
blanket "this K is out" catch, and propagates immediately with
`job_cleanup`+`return -1` — no stored state, per-arrival by construction
(`Ctx` is `memset` at the top of every attempt, `compile.c:704-706`),
which is the property the rejected cross-attempt-flag proposal
(disposition (1)) lacked. Keeps the bare `if (setjmp(cx.jb))` (C11
7.13.1.1p2). **Disposition (1) is STRUCK**, per Frank's ruling above and
§2.4's refutation — it was never a defect this tree had.

Measured with `make alloc --both` (`tests/core/alloc_check.c`), same
build shape and witnesses as the measurement memo: W4 (size-term
ladder) **108 → 0** absorptions eliminated (single-shot and sustained
both read `PASS: every one of 158 forced allocation failures was
diagnosed`, was `FAIL: 108 of 158 ... SUCCEEDED THROUGH anyway`); W2
unchanged (0/11, PASS before and after); **W1 (15/72) and W3 (25/328)
were UNCHANGED BY THIS FIX, on purpose** — both are entirely mechanism
(A), the `emit_state_legend` silent-degradation path
(`src/gen/emit_dfa.c:3615-3618,3660`), which never calls `pcrec_ctx_nomem` and
never reaches this recovery point, so no property of it could fix them.
That class was D105's, and it landed the same day (lane `d105`,
`6e14d210`, W1 15 → 0 and W3 25 → 0); the sentence above is preserved as
this lane measured it, not as the tree reads now. Control: reverting this
lane's `src/core/compile.c`/`internal.h` commit and rebuilding
`build-alloc/` reproduces W4's original `108 of 158` FAIL exactly (the
`make alloc` shape's own before/after is the sabotage-equivalent this
fix was validated against — see `docs/dev/lanes/k60fix_report.md` for
the transcripts). The other four `setjmp` sites (`pcrec_count_groups`
here at `:1890`; `src/dump/syntax_dump.c` at `:778`, `:1056`, `:1565`)
were each read and confirmed to take ONE unconditional action on any
nonzero `setjmp` return, testing no per-attempt `Ctx` field — none of
them absorbs anything today and none needed the same test.

Byte-identical in the no-OOM case (`make test-codegen` clean; the fix
touches only the arrival of a `pcrec_ctx_nomem`-routed `longjmp`, which no
successful compile reaches).

**[D110] (2026-09-18, lane allocpins):** with both classes closed,
`tests/core/alloc_check.c`'s population expectations became FLOORS and
`tests/resource/run_resource_tests.sh` section 2b now asserts `absorbed =
0` inside `make test` itself, so a plant reopening either class is
detectable without `make alloc` — see D110 and sabotage rows S259/S260.

---

## K59 — [OPT-DIAL], FIXED 2026-09-17 (lane k59rung, disposition 2, ratified): `--tune=min-size` MOVES THE REFUSAL SET — it compiles a pattern the other four positions refuse

**FIXED. Disposition 2 landed**: `[K53-SELRETRY]`'s optional-contributor
drop ladder gained a second rung, `SDR_NO_PREMUL`
(`src/core/internal.h`/`src/core/compile.c`) — on an emitted-size cap
refusal a DFA-engine artifact may now ALSO have `-fno-premul-table` denied
for its own retry, APPENDED after rung 1 (the anchored-machine drop):
rung 1 is tried first and stays undisturbed for its own population; rung 2
is tried only when rung 1 declined (fired and still insufficient, or never
applicable to this artifact); both may fire on one artifact. The minimal
repro below now compiles at every position, verified live
(`tests/codegen/run_tune_dial.sh` §6, `tests/size/tune_dial_fixtures.rxtin`
F3, both re-aimed from asserting the violation to asserting the fix).
`docs/dev/lanes/k59rung_report.md` carries the measured rescue population,
the note wording and the inverted-pin list.

**The text below is the ORIGINAL FILED ENTRY, preserved verbatim.**

---

Original entry (2026-09-17, lane dialimpl, found by the fixture family the design's own §6.2a chartered, on its first run): `--tune=min-size` MOVES THE REFUSAL SET — it compiles a pattern the other four positions refuse

**This is a refutation of the RATIFIED policy table, not of the
implementation**, and it is filed rather than fixed because the `−2`
cell is Frank's own ruling (`opt_dial_design.md` §9 item 2, ratified
2026-09-16) and narrowing it is a ruling, not a patch.

**MINIMAL REPRO**, reproduced independently of the lane's own fixture:

```
$ build/pcrec -e utf8 --features unicode-props -o /dev/null '[^\p{C}\p{M}\p{P}]'
pcrec: pattern too large: 1027195 bytes of emitted C source (limit 1000000, ...)

$ build/pcrec --tune=min-size -e utf8 --features unicode-props -o OUT.c '[^\p{C}\p{M}\p{P}]'
$                                      # compiles, 616,523 bytes
```

`balanced`, `size`, `speed` and `max-speed` all refuse (1,027,191-1,027,195
bytes against `PCREC_MAX_EMIT_BYTES` = 1,000,000); `min-size` compiles.

**THE CAUSE IS `-fno-premul-table`'s UNCONDITIONAL DENIAL AT `−2`, AND IT
IS INDEPENDENT OF THE DIAL** — the bare flag alone does the same thing
(`-fno-premul-table` on the same pattern compiles, at the identical
616,523 bytes). The dial did not create the lever; it made a position
pull it, which is what turned a flag nobody had pointed at this
population into a refusal-set move.

**WHY THE RATIFIED TABLE DID NOT CATCH IT.** `opt_dial_design.md` §3.1
gate 2 says an axis reaches a moving cell only if its deny arm does not
move the refusal set, in either direction. The design ASKED that question
of three rows and answered it: `-fno-altcls-merge` fails it (K45) and is
flat; `--engine` fails it (D44.6) and is flat; `-fno-anchored-dfa`
passes it ONLY because `[K53-SELRETRY]`'s drop ladder already drops the
optional machine on a size-cap refusal, which §3.3 records as a
DEPENDENCY rather than a property. **It never asked gate 2 of
`-fno-premul-table` at all** — that row's citation argues `y`, `x₂` and
`φ_scan`, which are the SIZE and TIME gates, and the refusal gate is
simply absent from it. The premultiplied transition table is a `.rodata`
cost that counts toward `PCREC_MAX_EMIT_BYTES` exactly as the anchored
machine's bytes do, so the two rows had the same hazard and only one was
examined.

**THE GENERAL SHAPE, which is worth more than this cell**: *any* size
lever large enough to matter can rescue a pattern the caps refuse, so
GATE 2 is a question every size-side cell must be asked, not one that a
few rows happen to raise. The design's own §6.2 states the rule and its
§3.3 applies it three times out of a possible five.

**WHY IT IS DEFERRED AND NOT FIXED HERE.** Three dispositions are
available and all three are Frank's, not a lane's:

1. **Narrow the cell** — drop `-fno-premul-table` from `−2`, which
   leaves `min-size` with the two `[ART-SIZE]` ladder parameters alone
   and costs the column its largest measured saving (`σ` = 22-25%).
2. **Give it `-fno-anchored-dfa`'s treatment** — admit the cell as a
   DEPENDENCY on a drop-ladder rung that does not exist yet.
   `[K53-SELRETRY]`'s ladder has ONE rung and it drops the anchored
   machine; the general form ("drop an optional contributor and
   re-emit") covers a premultiplied table exactly, and this would be its
   second customer and therefore its second sample — which is what
   `utf8k53_report.md` §1.2 says a second rung has been waiting for.
3. **Amend §6.2's rule** to permit the GAINING direction only, on the
   argument that a pattern that gains an answer has lost nothing. The
   design considered and rejected this (a dial whose positions accept
   different LANGUAGES is not a tuning knob), so re-opening it is a
   ruling against a stated position rather than a gap.

**POPULATION.** ZERO on the shipped corpus — `tests/axes`' own
DIAL-S3 arm measures 0 gained / 0 lost across all five positions on
every slice run so far. The witness is a constructed one, which is
exactly why the design bought the synthetic near-cap family (§6.2a, the
r53 precedent that *synthetic ladders are corpus members*): with no
synthetic F3 this hazard had no witness anywhere in the tree and would
have shipped unobserved.

**DETECTOR (historical description of the pre-fix state).**
`tests/size/tune_dial_fixtures.rxtin`'s F3 and
`tests/codegen/run_tune_dial.sh`'s §6 asserted the MEASURED CURRENT
BEHAVIOUR and named this entry, so they would go red the day the
disposition changed. The disposition landed 2026-09-17 (lane k59rung) and
both were RE-AIMED in the same change to assert the FIXED shape instead
(all five positions compile; the artifact's own stamps distinguish which
drop-ladder rung(s) fired; the verbose stderr note fires exactly there) —
see the FIXED marker above.

---

## K58 — CLOSED with K25 (lane minbuild, 2026-12-01: the cells it names now cost under 0.2 s of CPU against a 10 s K7_CPU) — INFRASTRUCTURE, deferred (2026-09-16, sixty-sixth session, filed from the sixty-fifth session's Linux merge-battery verdict): the resource/codegen size-cap checks' 45s CPU budget has ~11s of headroom on a QUIET box and NONE under battery load

Filed 2026-09-16 from `dev_journal.md`'s 2026-09-15 evening "sixty-fifth
session CLOSE" entry: `battery_20260915_152035` (ubuntubudu,
worktrees/validate @ `30b1f7f2`, 7h35m) came back `test` rc=2 with
THREE reds, all the same shape — a 30,000-count compile cell landing at
31-34s CPU against its 45s budget.

**The mechanism.** `tests/resource/run_resource_tests.sh`'s `K7_CPU`
(default 45; see the script's own header) is the per-compile CPU budget
`scripts/watchdog` enforces over section 1's 30,000-count family
(`(ab){0,30000}`, `[a-z]{0,30000}`, `(a|b){0,30000}`, and their
`{5,30000}`/`{1,30000}` siblings a few lines down; the same shape of
witness recurs in `tests/codegen/run_anchored_match.sh`'s own
`[a-z]{0,30000}` cell at its :306 comment). The budget's own header is
explicit that its cost is **K25** — Moore partition refinement needing
O(n) rounds on an n-state chain, measured there at 15.3 of 15.4s total
for `a{0,25000}` — NOT anything charged to this session's work, sized
at "~3x the measured 15.4s" with D45's own stated ~2x-inflation-under-
load headroom reasoning already folded in.

**Measured, both directions, same box.** A direct A/B at the battery's
own pin (`30b1f7f2`) against the pre-W23 baseline (`aa983157`) put both
trees at 31-34s CPU on the same three cells — within noise, one cell
measurably FASTER post-W23 — which is why the sixty-fifth session
dispositioned the reds as box-margin, not a regression: quiet-box
headroom over the 45s budget is only ~11-14s, and this run carried
concurrent battery load (san/lint/axes stages sharing the box).

**The counter-datum, cited to keep the diagnosis honest.** The very
next merge battery, `battery_20260916_131617` (ubuntubudu,
worktrees/validate @ `a770139e`, o29fix's landing validation, 6h16m),
ran the identical `test` stage rc=0 in 23m on a QUIET box — none of
these cells came near the budget. The variable is LOAD, not the tree:
the same 31-34s-baseline cells pass cleanly whenever nothing else is
contending for CPU, and the margin the budget assumes is exactly what a
concurrent battery stage consumes.

**Disposition: DEFERRED, not fixed here.** Two directions, neither
taken, both requiring a stated reason rather than a silent bump (this
file's own convention, matching D45's budget-revisit rule):
1. Raise `K7_CPU`. The header's "~3x measured cost" sizing already
   assumes SOME load headroom; the failure observed here is that the
   underlying K25 cost (31-34s) leaves only ~25-30% margin on a box
   already running at the busy end of D45's assumed range under battery
   conditions specifically — a raise widens the SAME formula for a
   busier box, it does not correct a wrong one.
2. Reduce this section's own concurrency, or the battery's scheduling,
   so these cells are not competing with san/lint/axes/mech for CPU at
   the moment they run.
Neither is built here. **K25 (DFA minimization time) remains the
underlying cost this entry rides**; fixing K25 would restore the
budget's own stated ~10s target and close this margin as a side effect,
which is why this entry is filed as riding K25 rather than as its own
independent repair target.

**Minimal repro pointer.** No new fixture — the population is
`tests/resource/run_resource_tests.sh`'s own existing section-1
30,000-count size-cap cells, reproducible by running that section under
CPU contention on ubuntubudu (e.g. concurrently with another battery
stage); a quiet-box run of the same file and cells does not reproduce
it (`battery_20260916_131617`, above).

---

## K57 — FIXED 2026-09-15 (lane k57fix) — a `|` block scalar's dedent strip was a BYTE COUNT, so a continuation line indented LESS than the block's first line silently lost content

Filed 2026-09-12 (sixty-first session), lane w23fix, found by the r57
panel's grammar critic (G-B2 N2) and reproduced here on `build/pcrec`
at `04ec3942`. Was **deferred** — it was a `docs/spec/rxt_format.md`
production's decoding bug, and [DD-13b.W23]'s H12/SW16 work was the wave
that touched this code; the hold expired when W23 delivered and merged
(30b1f7f2).

**The repro** (three lines, no build required beyond `build/pcrec`):

```
$ printf 'description |\n    line one\n  dedented-line-two\n\npattern a\n' > d.rxt
$ build/pcrec --list-source d.rxt | grep '^description'
description	1		line one\ndented-line-two
```

The value's second line reads `dented-line-two`. The author wrote
`dedented-line-two`; **two bytes of CONTENT were deleted**, with no
diagnostic and exit 0.

**The mechanism**, `src/parse/rxt_source.c`'s `parse_prose`: the block's
indent is taken from the FIRST continuation line
(`while (L->v[start][indent] == ' ' || L->v[start][indent] == '\t')
indent++;` — here 4), and every line is then stripped by
`size_t skip = len < indent ? len : indent;` — a BYTE COUNT, applied
without checking that the bytes being removed are whitespace. On a line
indented 2, the 4 bytes removed are two spaces plus `de`.

**Why it is worth an entry rather than a fix in place.** It is a silent
wrong VALUE, not a refusal — the class this project treats as the worst
outcome — and it is invisible to every existing check, because no
fixture carries a dedented prose line (the 20 head bodies in
`tests/rxtsource/fixtures/` are uniformly indented at width 2 without
exception, MEASURED). It is also independent of [DD-13b]'s revision
history: the line is wrong under revision 3's rules, revision 3.1's and
revision 3.2's alike, so no design decision fixes it by arriving.

**The fix chosen** is the first of the two the entry left open: REFUSE
a continuation line indented less than the block's own dedent depth,
class `value-shape`, naming the shallower line's own indent and the
depth the first continuation line set — a narrowing (population 0 at
the fix's own pin, matching this entry's own measurement) rather than
the silent-widening alternative, because a byte count cannot strip a
line shorter than itself without deleting content and this format never
loses bytes silently (the standing house rule the entry itself invokes:
"a silent wrong VALUE... the class this project treats as the worst
outcome"). Built the same way in all three legs — `src/parse/
rxt_source.c`'s `read_prose_region` (leg A), `tests/harness/run.sh`'s
`prose_take` (leg B, which carried the identical byte-count dedent and
now LATCHES the refusal for the rest of the region rather than letting
the remaining lines cascade into an unrelated `structure-attachment`
error under the top-level per-line dispatch), and `tests/harness/
verify_rxt.py`'s prose-region arm (leg C, which raises immediately and
needed no latch). `tests/rxtsource/fixtures/prose_dedent.rxtin` is the
original repro, unchanged, now asserting the refusal (leg A only — it
is head-scoped, and the head has one parser); `prose_dedent_body.rxtin`
is its three-leg sibling, the identical shape at BLOCK scope, confirming
legs B and C reach and agree on the same class. `docs/spec/rxt_format.md`
§3's S3 section states the decode rule normatively.

**Population at the fix's own pin: still 0** in the shipped corpus (no
`description` at all), which is exactly why the entry was worth keeping
open rather than silently narrowing — the wave that grows prose fields
now inherits a REFUSAL, not a silent loss, the day one exercises this
shape.

---

## K54 — gcc libasan on arm64-darwin makes every instrumented pcrec invocation pathologically slow; `make san` is UNUSABLE on the Mac pending investigation (INFRASTRUCTURE)

Filed 2026-09-09 (fifty-seventh session). The stage-4 merge's `make san
CC=gcc-16` on the Mac — THE FIRST san suite attempt ever on darwin
(santriage: battery.sh's CC hole hid the stage since the Mac move) —
built clean but ran pathologically: EVERY sanitized `build-san/pcrec`
invocation burned ~99% CPU for minutes on trivial inputs (`-- a`
featprobes at 103s+, `[\n\t]` and `[[:alpha:]]` at 33s+, a `\H`
--probe-ask at 143s+; normal cost is milliseconds), zero of
run_san_group's 35 scripts completed in 3.4 hours, and the projected
completion was DAYS. Killed by safekill (audit in the session log).
NOT a stage-4 finding per se — two variables changed at once (platform
AND stage 4) — but Linux san at 2786497c (pre-stage-4) was 35/35 in
~68 min, so the per-invocation slowness is darwin-shaped: suspect
gcc-16's libasan runtime quality on arm64-darwin (interceptor
performance), with the stage-3/4 tables (8,437 uprops intervals +
fold tables) as a possible multiplier under instrumented startup.
INVESTIGATION OWED (MACPORT family): (a) time ONE sanitized
`pcrec -- a` under ASan-only, UBSan-only, LSan-only to isolate the
axis; (b) compare a clang -fsanitize=address,undefined build (Apple
clang supports asan+ubsan, not leak — a two-axis darwin arm may be
viable); (c) if gcc libasan is unfixable here, the ruling is
"san is a LINUX stage" recorded in battery.sh's own comments. Until
then: stage-level sanitizer validation runs on ubuntubudu via the
executor channel (working baseline; the stage-4 arm requested I-61).

**ROOT-CAUSED 2026-09-14 (lane santriage2, docs/dev/lanes/
santriage2_report.md; found at the W23.1 merge battery's san stage,
which RECURRED this entry — killed at 5h with 1/35 scripts complete,
the 2026-09-09 shape exactly).** Owed item (a)'s answer: the axis is
LSAN — `ASAN_OPTIONS="detect_leaks=1"` makes every gcc-16-sanitized
process on arm64-darwin HANG AT EXIT burning ~100% CPU (240s+ observed,
never returns; user+sys≈wall, so watchdog CPU budgets trip "reliably"),
and the IDENTICAL call returns in 0.07s at `detect_leaks=0`. Verified
independent of pattern content and on BOTH axes (compiler and a
GENCFLAGS-built generated matcher; manager re-measured both at the
merge review: 0.075s / 0.379s). It is NOT interceptor slowness and NOT
the stage-3/4 tables. Every downstream red in both killed batteries is
this one mechanism: the reject stage's 614× exit-124 → rows missing →
"irreplaceable checks are gone" (a budget-kill artifact, NOT a
regression — the same suites are green in the battery's un-sanitized
`test` stage), and the cli watchdog CPU kills. FIX LANDED (Makefile,
same change): `SAN_DETECT_LEAKS` — 0 on Darwin, 1 elsewhere — one
derivation consumed by ASAN_ENV and SAN_ENV both; Linux behavior
unchanged. NOTE the two-box irony this entry now records: the leak
tier is a measured no-op on the Linux box (K26) and a hang on the Mac,
so no box has ever run a WORKING LSan tier; K26's canary obligation is
unchanged and now covers both. RESIDUE: (1) the ~39% vs 100% hit-rate
discrepancy in the cli log's visible slice is unexplained (mechanism
confirmed, nondeterminism driver not); (2) 3.out (registry) printed a
complete-looking 225/0 summary but no rc file — most likely killed
between its summary and its trailing sub-checks; NOT trusted as green,
re-runs with the fixed env; (3) whether darwin `make san` is now
FEASIBLE end-to-end is being measured (first fixed-env battery run,
2026-09-14) — if still infeasible, option (c)'s "san is a LINUX stage"
ruling returns to Frank. **Fix RATIFIED by Frank 2026-09-14 morning.**
The two-box oddity (LSan no-op on Linux, exit-hang on darwin — no
working leak tier anywhere, two unrelated-looking defects) drew Frank's
curiosity, and he DELIBERATELY DECLINED to plan a follow-up item ("so
off focus that I don't even want to plan it") — this sentence exists so
no future session invents one; K26's canary obligation remains the only
standing leak-tier work.

## K55 — INFRASTRUCTURE (2026-09-09, fifty-seventh session, found by lane axtriage triaging the stage-5 merge battery's `axes` stage, rc=2): `make test-axes` was RED on the just-merged tree — `--engine=vm` reported 3 UNDOCUMENTED refusals with zero answer mismatches

**FIXED in the same lane.** `tests/utf8/axis12_scripts.rxt:295-297`'s
`\P{Unknown}` block ([M5.0] stage 5's script-properties corpus) compiles
fine under DEFAULT axes — the hybrid engine selector never builds a VM
artifact for it — but `run_axes.sh`'s `--engine=vm` job forces exactly
that, and the VM emission for this set (the derived complement of every
named script, K53's own "one script property with `\p{C}`'s shape" —
729 intervals) is 689,367 bytes against `PCREC_MAX_VM_EMIT_CODE_BYTES`'s
500,000-byte cap (`src/core/limits.def:158`). This axis's own header
comment in `run_axes.sh` already named this as possible ("`--engine=vm`
in principle, though no corpus member is expected to exercise it") —
stage 5 is simply the first corpus addition that does. **NOT K53**: K53
is the DFA's OPTIONAL anchored machine breaking its own no-refusal
promise; this is `--engine=vm` hitting its own MANDATORY, documented,
no-fallback size cap, exactly as tuning.md §2.11 allows.

FIX: one `REFUSAL_PATTERN["--engine=vm"]` entry added in `run_axes.sh`
(substring `"bytes of emitted code (limit"`, shared verbatim with the
existing `-fno-size-term` entry — same cap family, K45's precedent
shape), documented in `tests/axes/CLAUDE.md`'s own "K55" section. No
`REFUSAL_FLOOR` raised (K35: the only measurement is this one file's 3
cells, not a corpus-wide sweep). Verified live (single-file, single-axis
`AXES="--engine=vm" SKIP_ORACLE=1 bash tests/axes/run_axes.sh
tests/utf8/axis12_scripts.rxt`): `--engine=vm` now reads
`refused_doc=3 refused_undoc=0`, verdict OK. Full-corpus re-run is the
manager's at the next battery (this lane's box was under a concurrent
`mech` hold for its whole working period).

## K56 — INFRASTRUCTURE (2026-09-10, lane rpkg): Homebrew GCC 16.2.0/ARM64-darwin SEGFAULTS in its own SIGXCPU reporting path, so a `gen_cc` CPU-budget kill exits 139 instead of the clean 152 Linux reports

Filed 2026-09-10, found while scoping [K33/TS-4]'s darwin arm and confirmed
red in `tests/lib/run_gen_timeout_tests.sh`'s CPU-fire positive control.
**Reproduced STANDALONE, no pcrec involved**:

    (ulimit -S -t 1; gcc-16 -O2 -c -o /dev/null <any .c file needing >1s
     of cc1 CPU>)

exits 139 (SIGSEGV) rather than a clean SIGXCPU status, printing:

    gcc-16: internal compiler error: Cputime limit exceeded: 24 signal
    terminated program cc1
    bash: line 1: NNNNN Segmentation fault: 11    gcc-16 ...

**Cause.** The underlying SIGXCPU delivery at the RLIMIT_CPU soft limit is
identical on both platforms — this is not a wrong limit or a missed
signal. The difference is `strsignal(SIGXCPU)`'s own TEXT: Linux glibc
says "CPU time limit exceeded" (with a space), darwin's libc says
"Cputime limit exceeded" (no space) — and Homebrew GCC 16.2.0's driver,
while formatting that string into its own "internal compiler error: ...
signal terminated program cc1" report, segfaults on ARM64-darwin before
exiting cleanly, turning what would be a documented rc=152 into rc=139.
16.2.0 is the latest Homebrew gcc available on this box at filing time; a
Homebrew report draft exists (manager holds it — not filed upstream from
this lane, per the scope mandate: bug reports to third parties are
outside the two mandated repositories).

**Product impact: NONE.** This is `gcc` misbehaving under a
deliberately-tight `ulimit -t` this project's own test harness sets to
provoke exactly this signal (`tests/lib/gen_timeout.sh`'s `gen_cc`,
D45's CPU-primary budget) — no emitted matcher, no pcrec compile path,
and no shipped artifact is affected. It is filed here rather than in
`upstream_issues.md` because the affected component is the LOCAL
toolchain (gcc-16 on this box), not another ENGINE pcrec compares itself
against (K54's own precedent for that boundary).

**Fix, scoped to the detector, not the platform.** `gen_cc`'s CPU-kill
verdict (`tests/lib/gen_timeout.sh`) accepted `rc == 152` OR the Linux
wording; it now accepts `rc == 152` OR EITHER wording ("CPU time limit
exceeded" / "Cputime limit exceeded"), independent of `rc` — so a
darwin-shaped rc=139-with-the-marker is claimed as a CPU-budget kill and
gets the normal D45 diagnostic, exactly like Linux's clean rc=152 case,
while a bare rc=139 crash with NEITHER wording present (an unrelated gcc
crash) still falls through unclaimed and is reported as a crash, on
every platform including Linux — the strict clean-exit shape there is
unchanged, since gcc on Linux never emits this text for anything but a
genuine SIGXCPU delivery. Verified: `bash tests/lib/run_gen_timeout_tests.sh`
went from 17/18 (the CPU-fire control's own diagnostic-wording assertion
red, "CPU control fired (rc=139) but the diagnostic is wrong") to 18/18
on this box after the fix, with no change on the Linux side of the
condition.

**Milestone.** Infrastructure-only; no scheduled fix beyond the detector
widening above (already landed). Re-open if a future Homebrew gcc release
stops crashing here (K33's own "a check that quietly goes green on a
closed defect" caution applies equally to an infrastructure workaround
that outlives its cause) or if the Homebrew report is ever filed and
tracked.

## K1 — FIXED 2026-08-09 (R2)

Zero-width `$` lost priority to a consuming alternative in a repeated group.
Root cause turned out to be general, not `$`-specific: `clo_visit` cut the
ε-path re-entering a loop-entry split, so an empty iteration never reached the
loop exit and never took its rightful priority. Same defect as R2-S1.
**Fix:** loop-entry states are marked in the NFA; on ε re-entry the closure
follows the loop EXIT once (PCRE's empty-iteration rule). Regressions moved to
tests/base/review_r2.rxt (passing). Note the original entry's scoping claim
("ENG_ATTEMPT only") was WRONG — the bug was live in both engines.

---

## K2 — FIXED 2026-08-22 by module 'backrefs' ([M6.5.2]); confirmed [SPEC-1.10], 2026-08-30 (found 2026-08-09, R4 critic pass)

pcrec's diagnostic for `\1`..`\9` describes a PCRE2 behaviour that does not
exist. It reads:

    $ build/pcrec -p rx -o /dev/null '\1'
    pcrec: \1 (backreference/octal) requires module 'backrefs' (pattern offset 0)

"backreference/octal" implies PCRE2 falls back to an octal escape when the
referenced group is absent. It does not — that is Perl/PCRE1 behaviour. Measured
against libpcre2 10.46 via pcre2_compile_8:

    \1  \7  \8  \9   -> error 115 "reference to non-existent subpattern"
    (a)\1  (a)(b)(c)\3 -> accepted
    (a)\2             -> error 115
    \0  \012  \o{101}  -> accepted (the genuine octal forms)

So a SINGLE digit `\1`..`\9` is unconditionally a backreference, and `\0` —
which shares the same diagnostic — can never be one at all, since there is no
group 0.

**R6 CORRECTION, 2026-08-10 — the paragraph above generalised from single digits
and is wrong about the rest.** For a MULTI-digit sequence the reading depends on
the running capture count. Re-measured independently:

    (a)\12                           vs "a\n"           -> match   (octal 012)
    (a)\12                           vs "aa2"           -> nomatch
    (a)(b)...(l)\12  (twelve groups)  vs "abcdefghijkll" -> match   (backref 12)

Same three bytes, opposite constructs, decided by how many capture groups the
parser has seen SO FAR — a forward declaration does not count. So
"(backreference/octal)" is not simply wrong: it is RIGHT for `\ddd` and for
`\0`, and wrong only for a bare single digit.

That makes the fix subtler than this entry first implied. **The correct message
is not a constant** — it depends on parser state the doorway cannot see (D24's
"THE LIMIT OF THE TABLE"). Module 'backrefs' must carry a running capture count
and choose the diagnostic after consulting it.

**Severity: cosmetic today.** pcrec rejects all ten either way, so nothing
miscompiles; the message merely misdescribes PCRE2. It is recorded because the
message becomes wrong ADVICE once module 'backrefs' exists, and because
src/parse/registry.c's notes now state the correct semantics while parse.c still
prints the old text — a divergence that must be resolved rather than forgotten.

**Not fixed then on purpose:** SR-2's acceptance bar was byte-identical output
across the corpus, and changing this string earlier would have broken that
proof for no correctness gain. **Fix with:** module 'backrefs' (or SR-6),
splitting `\0` from `\1`..`\9`. No tests/known_fail/ repro: the behaviour was
always a rejection, not a wrong match, so there was no failing regression to
ratchet.

**FIXED, confirmed [SPEC-1.10] 2026-08-30.** Module 'backrefs' shipped
2026-08-22 ([M6.5.2]) with no FIXED marker on this entry — the drift
`docs/dev/spec_survey.md`'s STALE-OR-WRONG #2 flagged. Re-measured against a
live `build/pcrec`: the GATE-CLOSED default (no `--features`) is UNCHANGED —
`build/pcrec -p rx -o /dev/null '\1'` still prints the identical
`"\1 (backreference/octal) requires module 'backrefs' (pattern offset 0)"`
text, which is correct and expected on its own terms (D26: "requires module
'X' discharges the obligation in full", independent of what the message
says once the module exists) and was never this entry's complaint. What the
entry actually needed checked is the ENABLED case ("the message becomes
wrong ADVICE once module 'backrefs' exists"), and it now reads correctly:

    $ build/pcrec -p rx --features backrefs -o /dev/null '\1'
    pcrec: \1 refers to capture group 1, but this pattern has 0 (pattern offset 0)

No trace of the old "(backreference/octal)" wording; the message states the
real PCRE2-115-class fact (a reference to a capture group that does not
exist) rather than the Perl/PCRE1 octal-fallback behaviour that never
applied. The `\0`/`\1..\9` split this entry called for is live too: under
the same `--features backrefs`, `\1` refuses as above while `\0` proceeds
PAST the parser entirely (not a backreference at all — the same compile
attempt fails only later, at the output-write step, on an unrelated
artifact of the `/dev/null` probe target, not on parsing or diagnosis).
`src/parse/mod_backrefs.c`'s "THE OCTAL RULE IS FOUR ORDERED QUESTIONS"
(`src/parse/CLAUDE.md`) is where that split lives structurally. No
`tests/known_fail/` regression existed to flip.

---

## K3 — FIXED 2026-08-10 (FIX-2)

**Fixed by giving the `:` row `RF_CLASS_DELIM`**, the flag its two neighbours
already had, plus a new `open_msg` field for the one thing that genuinely
differs by position. Both halves went at once, as this entry said they must:
the over-ACCEPTANCE (`[:alpha:]` compiled a matcher for `{: a l p h}`) and the
over-REJECTION (`[a[:b]`, `[[:alpha]`, `[[:]` refused although PCRE2 compiles
them). All five known-wrong pins in tests/reject/ fired on the way past and have
graduated into the normal tables.

**The schema question this entry left for Frank was answered by D26, and the
answer was smaller than the question.** A fifth doorway kind (`RK_CLASSOPEN`)
was proposed because PCRE2 uses different WORDING at a class's own bracket. D26
makes wording tier 3, so that reason evaporated — but a real tier-2 distinction
survived it: inside a class the construct is one PCRE2 SUPPORTS (name the
module), and at the class's own bracket it is one PCRE2 will never accept (name
no module, because none can make it legal). One field, `open_msg`, encodes that.
No new kind, no `RK_COUNT` change, no sweep change.

**And FIX-2 closed the doorway's own over-promise while it was there**
(R8/C4-7): the 14 POSIX class names — 16, once the differential found
`[[:<:]]` and `[[:>:]]` — are now a measured table, so `[[:foo:]]` is "unknown
POSIX class name" rather than a promise that module `classes` will implement it.

Historical record follows.

## K3 — as recorded when OPEN, found 2026-08-10 (SR-2 sabotage validation)

pcrec ACCEPTS `[:alpha:]` as an ordinary five-character class. PCRE2 rejects it.

    $ build/pcrec -p rx -o /dev/null '[:alpha:]'     # accepted
    pcre2:  compile error at offset 0: POSIX named classes are supported
            only within a class

**This is the third find of one shape**, after `\v` and the POSIX collating
elements: pcrec assigns a meaning to a pattern PCRE2 refuses, and python `re` —
the base-tier oracle — accepts it too, so the corpus is structurally unable to
notice. Measured against libpcre2 10.46, not inferred:

    [:alpha:]  [::]  [:ab:]c  [:^alpha:]  [:a:]  [:foo:]  -> ERROR at offset 0
    [:alpha]   [:alpha:x]  [:a.]  [=a:]  [:]              -> accepted
    [^:alpha:]                                            -> accepted
    [x[:alpha:]]  [[:alpha:]]                             -> accepted (POSIX class)

The rule is one pcrec already implements for the two other delimiters: at a
class's OWN opening bracket, `:` behaves exactly like `.` and `=` — it opens a
delimiter-pair construct when the matching `:]` appears later, and a negated
class suppresses it because `^` sits between the bracket and the delimiter.
pcrec has `RF_CLASS_DELIM` rows for `.` and `=` and none for `:`. The 2026-08-09
survey that found the collating bug read `[[.` and `[[=` and did not read `[:`
at class open.

**How it surfaced is the part worth keeping.** Nothing found this by reading the
spec. SR-2 introduced an `at_class_open` guard to preserve existing behaviour,
and the sabotage battery reported that DELETING that guard changes 0 of 4173
hashed emission cases and breaks no test in the suite. A branch no test can see
was the signal; the divergence was what sat behind it. "Which of my new branches
is invisible?" is a question worth asking of every change.

**Severity: over-acceptance**, which D24 rates as seriously as under-acceptance —
pcrec compiles a matcher for a pattern PCRE2 would refuse, so a caller migrating
from PCRE2 gets silent behaviour where they expected a compile error. It cannot
miscompile a pattern PCRE2 accepts.

**The open question in this entry is now measured, and it is a SECOND bug with
the same root cause.** `[a[:b]` was recorded above as unmeasured. Two R5 critics
measured it independently:

    [a[:b]  [[:b]  [[:alpha]  [[:]  [[:a]  [[:^a]  [x[:a]y]   -> PCRE2 ACCEPTS
                                                               -> pcrec REJECTS
                  "POSIX class [:...:] requires module 'classes'"

So the `:` row is missing BOTH halves of `RF_CLASS_DELIM`, and each half is a
bug in the opposite direction: without the class-open half pcrec over-ACCEPTS
`[:alpha:]`, and without the terminator half it over-REJECTS `[a[:b]`. The
second is the one that costs users today — `[a[:b]` is a pattern a person
plausibly writes, and pcrec answers it by naming a module that has nothing to do
with it. It also does NOT go away when module 'classes' lands: the recognition
rule is wrong, not the implementation status.

**Fix (both halves, one change):** give the `:` row the delimiter-pair rule the
`.` and `=` rows already have. Note the diagnostic differs by position — PCRE2
says "POSIX named classes are supported only within a class" at a class's own
bracket and treats `[[:alpha:]]` as a real POSIX class — so one row cannot carry
both messages, and the natural shape is a fifth doorway kind for the class-open
position. That is a D24 schema decision and wants Frank's steer.

**Not fixed in SR-2 on purpose:** SR-2's acceptance bar is byte-identical output,
and this is a behaviour change. Fix it with K4, which lives in the same loop.

---

## K4 — FIXED 2026-08-10 (FIX-2)

**All three scan rules landed together, as this entry insisted.** The scan now
stops at the end of the CLASS rather than the end of the pattern.

**Rule 3 is the one worth reading this entry's wording for.** It says "skip `\]`
and `\\` as a unit", and that is exact. I implemented it twice as something
looser — first "skip any `\X`", then "suppress only a class-ending `]`" — and
PC-3's generated sweep refuted both within minutes. Four measured patterns
separate the three candidate rules, and no weaker rule gets all four:

    [[.\.]]      REJECT   `\.` is NOT a unit, so `.]` closes the pair
    [[.a\\]x.]   accept   `\\` IS a unit, so the `]` is unescaped and ends
                          the class before `.]` is reached
    [a[.b\].]    REJECT   `\]` IS a unit, so that `]` does not end the class
    [[.b].]      accept   a bare `]` ends the class

All four are pinned in tests/reject/, two of them in the MANIFEST as the only
rows ruling out each wrong rule.

**Rule 2 was nearly shipped as an invisible branch.** Deleting it changes no
VERDICT — pcrec rejects the same patterns either way — so a 1680-pattern
generated differential stayed at zero failures without it. What it changes is
the error OFFSET: with it, `[[.a[.b.].]` blames offset 4, the inner opener PCRE2
actually recognises; without it, offset 1, the outer bracket PCRE2 abandoned.
Now pinned. See D26's note on why "don't chase PCRE2's offsets" does not mean
"offsets don't matter".

Historical record follows.

## K4 — as recorded when OPEN, found 2026-08-10 (R5 critics, two independently)

`RF_CLASS_DELIM`'s terminator scan runs to the end of the PATTERN, not the end
of the character class, so a `.]` or `=]` anywhere later — including well
outside the class — makes an ordinary `[.` look like a collating element.
pcrec rejects patterns PCRE2 compiles:

    [.a]x.]   [.a]$.]   x[.a]y.]   [=a]x=]   [a[.b]c.]   [a[.b]xy.]
    [[.a].]   [.a].]    [a[.b]c]d.]           -> PCRE2 ACCEPTS, pcrec REJECTS

`[a[.b]c]d.]` is the sharpest: the `.]` pcrec matched sits at offset 9, outside
the class, which closed at offset 7. The scan reads past the construct's own
boundary.

Measured against PCRE2 10.46, whose rule has three parts the current loop has
none of. Abort the scan when you meet: an unescaped `]` (the class ended); a `[`
followed by the same delimiter (a NESTED opener wins — `[[:a[:alpha:]]` compiles
in PCRE2 because it abandons the outer opener and recognises the inner one); and
skip `\]` and `\\` as a unit. **The three must land together** — adding the `]`
rule without the escape rule flips `[a[.b\].]` from correct rejection to
over-acceptance.

**Pre-existing, not an SR-2 regression:** SR-2 moved `reject_collating`'s loop
verbatim, so the byte-identity proof correctly reported no change. That is worth
stating plainly, because it is the honest limit of an identity proof — **it
cannot see a bug that both sides share.**

**Why the defence missed it:** all seven collating accept-controls in
tests/reject/ put the class at the END of the pattern. Not one appends anything
after the closing `]`, which is exactly the shape that fails. The comment above
them says over-rejection "is the opposite failure and just as wrong" — and that
is the failure they do not cover. Add accept-controls with trailing text in the
same change.

---

## K5 — FIXED 2026-08-10 (FIX-1) — was a MISCOMPILE

A `{m,n}` count above 65535 is silently reinterpreted as literal text.
`try_quant` treats the overflow as "not a quantifier", restores the cursor, and
`{` becomes a literal. PCRE2 raises error 105, "number too big in {} quantifier".

    a{65536}   a{0,65536}   a{100000}   -> PCRE2 error 105; pcrec ACCEPTS

And it does not merely accept — it compiles a matcher for a DIFFERENT LANGUAGE.
The emitted code matches the eight literal characters `a{65536}` and does not
match a run of `a`s. This is the one class the project charter rules out:
"unsupported constructs must fail with a clean error, never miscompile". A user
who writes `a{70000}` gets working, wrong code and no diagnostic.

The boundary is correctly placed on the other side — `a{65535}` is a quantifier
to both engines. Base-tier defect: no registry row and no "requires module"
diagnostic stands between the user and it.

**Fix (FIX-1).** `try_quant` now REMEMBERS the overflow instead of declining on
it, and raises "number too big in {m,n} quantifier" only where it would have
returned true. That two-phase shape is not a nicety — it is what PCRE2 does, and
skipping it over-reaches. Measured against libpcre2 10.46:

    a{65536}  a{100000}  a{0,65536}  a{65536,}  a{,65536}
    a{65535,65536}  a{65536,1}  a{99999999999999999999}   -> error 105
    a{65536   a{65536x}  a{65536,x}                       -> COMPILE, literal

Two orderings that had to be measured rather than guessed: **too-big beats
out-of-order** (`a{65536,1}` is 105, not 104 — and the clamped accumulator makes
it look out-of-order internally, so getting this backwards is a live mistake),
and the reported offset is where the offending number's digits ran out, which
is why each number's end position is kept separately. pcrec's offsets now match
PCRE2's exactly on all eight.

**One inconsistency this introduces, deliberately left alone:** the neighbouring
"numbers out of order" error still reports the `{`, where PCRE2 reports the
closing `}` (`a{3,1}` → pcrec offset 1, PCRE2 offset 5). Aligning it is a
behaviour change to a message that predates this work and wants its own
decision, not a silent ride-along.

**Coverage:** 8 rows in `tests/reject/` pinning the DIAGNOSTIC, 8 corpus `perr`
blocks (7 marked `# pcre2-only` — see U5), 3 over-reach accept-controls, and
`(?:){65535}` pinning the boundary itself. Sabotage-validated: reverting the fix
costs 9 reject + 9 corpus checks; raising the overflow where it is DETECTED
rather than CONFIRMED costs 3 + 5; moving the ceiling to 65534 costs exactly
1 — the boundary pin, and nothing else in the repo.

---

## K6 — FIXED 2026-08-10 (FIX-1) — was a MISCOMPILE

A well-formed `{m,n}` with nothing to quantify is silently literal text.
`try_quant` is only ever called from `p_rep`, AFTER an atom has been parsed, so
a `{` reached by `p_atom` is never tested for quantifier-hood at all.

    {1}   {2,3}   {,5}   {1,}   {1}a   a|{1}   ({1})   (?:{1})
        -> PCRE2 error 109 "quantifier does not follow a repeatable item"
        -> pcrec ACCEPTS, and matches the literal characters

pcrec already has the correct behaviour for `*`, `+` and `?` in that position
(`*a` is rejected at offset 0, agreeing with PCRE2) and is missing it only for
`{`. The discriminator is exactly "did it parse as a quantifier", which
`try_quant` already computes and nobody asks in atom position.

**The fix must not over-reach.** The MALFORMED brace forms are literal in both
engines and must keep compiling: `a{`, `a{}`, `a{,}`, `a{1`, `}`.

**Fix (FIX-1).** `p_atom` gained a `case '{'` beside the existing `* + ?` case.
It rewinds to the `{`, asks `try_quant`, and fails with error 109 only if the
answer is yes; otherwise the `{` is consumed as a literal exactly as before. The
over-reach guard is structural rather than a second list: "malformed" IS
"`try_quant` declined", so the two rules cannot drift apart.

`try_quant` may also fail from inside, and that turns out to be the order PCRE2
uses — measured, `{65536}` is 105 and `{3,1}` is 104, neither is 109. A fix that
asked "is anything repeatable" first would answer all twelve plain cases
correctly and both of these wrongly. Offsets match PCRE2 throughout, because
PCRE2 reports the closing `}` and that is where `try_quant` leaves the cursor.

**Coverage:** 12 rows in `tests/reject/` (10 plain + the two precedence cases),
12 corpus `perr` blocks — python `re` calls these "nothing to repeat", so no
oracle exclusion was needed — and 11 malformed-brace accept-controls with
literal-match corpus cases behind them. Sabotage-validated: reverting the fix
costs 12 reject + 12 corpus checks; the over-reach ("any `{` in atom position is
an error") costs 13 + 18.

---

## K8 — FIXED 2026-08-10 (R7, same checkpoint it was found in) — was a MISCOMPILE

pcrec did not accept SPACE or TAB inside a `{m,n}` quantifier. PCRE2 10.46 does,
following Perl 5.34, so every such pattern was silently demoted to literal text.

    a{ 1}   a{1 }   a{ 1 }   a{1, 2}   a{1 ,2}   a{<TAB>1}
        -> PCRE2: a quantifier; matches ONE 'a'
        -> pcrec: five or more literal characters

**Found by R7's spec critic, and how it was found is the point.** The session's
own 49 hand-picked probes missed it completely, because in QUANTIFIER position
both engines exit 0 — a verdict-only comparison sees nothing, and only the
compiled language differs. The critic generated the brace space combinatorially
instead of listing it, and got 90 verdict disagreements in ATOM position (`{ 1}`
is PCRE2 error 109, pcrec accepted it) plus the silent pair above. It is the
same class as K5 and K6, undetected by the same instrument that had just been
used to certify them.

**The rule, measured gap by gap against libpcre2 10.46 rather than inferred:**

    tolerated bytes:  0x20 space, 0x09 tab — and NO others. 0x0a 0x0b 0x0c 0x0d
                      and 0xa0 all leave the brace literal in both engines.
    positions:        all four gaps, `{` _ m _ `,` _ n _ `}`, any run, mixed.
    never:            inside a number (`a{1 2}` is literal, not `a{12}`), and
                      never in place of one (`a{ }`, `a{ , }`, `a{ ,}` stay
                      literal exactly as `a{}` and `a{,}` do).

**Fix:** a four-line `skip_quant_space` called at exactly those four gaps. Both
"never" clauses fall out of skipping only at the gaps, so there is no second
rule to keep in step. The calls sit AFTER each `end_m`/`end_n` assignment
because PCRE2 reports the offset where the DIGITS ran out — `a{65536 }` is
error 105 at offset 7, the space itself, not at the `}`.

**The oracle situation is the `\v` shape again**: python `re` reads every one of
these as literal, agreeing with the bug, so the tolerated forms cannot be
python-verified (U6) and carry `# pcre2-only`. The bytes that must NOT be
skipped agree with python and are verified normally.

**One test-design trap, recorded because it cost a sabotage to find.** The
obvious corpus guard — `pattern a{\n1}` — does not guard anything. A `.rxt`
pattern line cannot carry a raw control byte, and `\n` written in a pattern is
an escape pcrec decodes in ATOM position, long after `try_quant` has looked at
the brace and seen a backslash. Substituting `isspace()` for the real test left
every such case passing. The working guard needs a raw byte and a discriminating
shape (`a{<LF>65536}` compiles iff the byte is not skipped) and lives in
`tests/reject/`, where bash can supply the byte.

Sabotage-validated: reverting all four gaps costs 5 reject + 12 corpus checks;
`isspace()` costs 4; dropping one gap costs 1 + 4; skipping digits at the gaps
costs 25 + 57; moving the skip before `end_m` costs 1.

---

## K7 — FIXED 2026-08-18 ([M4.7b])

**Resolution — and the headline is that this entry's own diagnosis was wrong
about where the memory went.** Every measurement below is reproduced, but the
sentence "`{0,n}` builds an optional chain that blows past the memory the cap
was meant to bound" located the cost in the wrong stage. The chain is fine; the
NFA BUILDER's bookkeeping about it was not.

**1. The bounded-OPTIONAL blowup was one line in `src/ir/nfa.c`.** The `X{m,n}`
tail loop (the nested `(X(X(X)?)?)?` lowering) rebuilt its out-patch set from
scratch on every iteration: `patch_join(b, &w.out, &cat.out)` copied a list that
grows by one element per copy into a freshly allocated array, so building the
tail cost Theta((n-m)^2) in arena traffic while the STATE count — the only thing
`PCREC_MAX_NFA_STATES` watches — stayed linear. That gap is the whole of K7's
"the cap cannot be reached by the shape that needs it": there was nothing for
any cap to object to. `frag_cat2` two functions up already inherited its right
operand's array instead of copying it; the fix applies that same idiom here
(`Frag w = { s, cat.out };`). A Patch is an unordered SET of dangling edges —
`patch_to` writes one target into every entry and reads nothing about order —
and `nst` is called in exactly the same places, so the NFA is bit-identical.
MEASURED, before -> after:

    a{0,8000}     664 MB          ->  7.6 MB
    a{0,16000}    2.71 GB         ->  10.4 MB
    a{0,20000}    4.68 GB, 14.2 s ->  13.2 MB, 10.8 s
    a{0,40000}    SIGKILL/SIGABRT ->  refused 0.1 s / 16.8 MB (32000-state cap)
    a{0,65535}    SIGKILL         ->  refused 0.1 s / 10.6 MB (NFA 131072 cap)

Both caps this entry said were unreachable are now reached, in a tenth of a
second, by the shapes that need them.

**2. The EXACT-count form had a SECOND, unrelated quadratic**, which this entry
never saw because it degraded "cleanly" — at 2.1 GB. Unanchored `a{n}` has n+1
DFA states whose state-SETS average n/2 (the start self-loop keeps every chain
position live), so the subset construction's memory is Theta(n^2) while its
state count is linear: `a{20000}` interned 200,050,000 list elements for 845 MB
and 63 s and COMPILED. `PCREC_MAX_SUBSET_ELEMS` (src/core/limits.h, 48,000,000
= the test corpus's measured maximum doubled) charges elements in `intern()` as
they are interned, so the refusal happens DURING construction. `a{65535}`:
2.1 GB / 12.3 s -> 216 MB / 0.9 s. This one NARROWS what compiles — bisected,
`a{9795}` compiles and `a{9796}` refuses — and limits.h says so in full.

The two families' boundaries are now both measured and both land on the cap
that describes them: `a{0,31999}` compiles and `a{0,32000}` refuses on the
DFA STATE cap; `a{9795}` compiles and `a{9796}` refuses on the SUBSET-ELEMENT
bound; and at 65535 the bounded-optional form is caught earlier still, by the
NFA state cap during construction. Note `a{0,65535}` misses the NFA cap by only
a couple of states (2n+1 for the tail, plus the unanchored wrap and accept), so
raising PCREC_MAX_NFA_STATES slightly would let PCRE2's largest legal bounded
repeat through — deliberately NOT done here, because that cap governs every
pattern and its blast radius is a separate decision.

**3. The caller-abort, which was the worst item on this list.** Seven
malloc-failure sites called `abort()`, so a caller who set a memory limit had
their process killed with no diagnostic. All seven now report through
`pcrec_ctx_nomem()` (src/core/compile.c) — "out of memory compiling this pattern" —
by giving `Arena` and `StrBuf` a back-pointer to the owning `Ctx`. The error
path already freed everything wholesale (`job_cleanup`), so the blast radius was
small: the only allocations the Job does not own are `pcrec_minimize_dfa`'s five
local tables, which now free by hand before failing. `src/dump/syntax_dump.c`'s
detached `StrBuf`s keep the abort deliberately — they belong to no compile and
have no `pcrec_error` to report through. `DFA_INVARIANT` keeps its abort too: it
is a "cannot happen" check, not an allocation failure.

**Tests.** `tests/resource/run_resource_tests.sh` (new suite, `make
test-resource`), 19 checks in three sections — bounded outcome under a
peak-tree-RSS ceiling and CPU/wall budgets via `scripts/watchdog`; a positive
control for the allocator paths under a binding `ulimit -v`; and one check per
BOUND that each shape reaches the cap describing it. Sabotage-validated three
ways, each catching only its own section: reverting `pcrec_ctx_nomem` to `abort()`
fails 4 checks, reverting the nfa.c line fails 10, neutralizing
`PCREC_MAX_SUBSET_ELEMS` fails 4. Byte-identity verified across all 572
compiling corpus patterns plus 20 bounded-repeat shapes: 572/572 identical
artifacts, 35/35 refusals with identical diagnostics, zero verdict changes.

**Not fixed, and separately filed as K25:** `a{0,25000}` still takes ~15 s, and
a MEASURED 15.3 s of that is `pcrec_minimize_dfa`, against 0.03 s for parse, NFA
build and both subset constructions combined. That is Moore partition refinement
needing O(n) rounds on an n-state chain — an optimization pass this lane did not
touch, with bounded memory and guaranteed termination. It is a compile-TIME
cost, not the resource exhaustion K7 is about.

**docs/pcre2_compliance.md reconciled** — the two wrong claims this entry
recorded are identified and corrected in the `a{0,65535}` row itself.

---

_Original entry, kept for the history:_

A large BOUNDED repeat exhausts memory and the process is SIGKILLed, instead of
reaching the DFA state cap that exists to prevent exactly this.

    $ build/pcrec -p rx -o /tmp/o.c 'a{0,65535}'
    Killed                                          # rc 137, empty stderr

**Re-measured 2026-08-10 by a spec-first writer (D27), with two consequences
this entry did not previously record.** `a{65535}` does reach its clean "too
complex" diagnostic — but only after 23.9 s and 2.1 GB RSS, and under a 2 GB
address-space limit `pcrec_compile` ABORTS THE CALLER'S PROCESS with no
diagnostic at all. pcrec is a library; killing the caller is a worse failure
than the SIGKILL recorded below, because a caller that set a limit did so
precisely to avoid this. `a{0,20000}` compiles at 4.7 GB / 49.5 s. The writer
also found TWO CLAIMS IN docs/pcre2_compliance.md that are wrong as written
about this boundary — reconcile them when K7 is fixed.

Measured on a pinned build of `c38934c`, so it PREDATES FIX-1 and is not a
regression from it:

    a{0,65535}   a{,65535}   a{1,65535}   a{0,40000}   -> SIGKILL (rc 137)
    a{0,20000}                                         -> compiles, rc 0
    a{65535}                                           -> clean rc 1,
        "pattern too complex for the DFA engine (>32000 states)"

So the EXACT-count form degrades cleanly and the bounded-optional form does not:
`{0,n}` builds an optional chain that blows past the memory the cap was meant to
bound, before the cap is ever consulted.

**Threshold narrowed by R7's spec critic under `ulimit -v 6000000`**, and the
numbers are worse than "it dies above 40000":

    a{0,20000}              4.68 GB peak RSS, 15.2 s   -> ACCEPTED
    a{0,25000}                                         -> SIGABRT (cap hit)
    a{0,30000}                                         -> SIGKILL
    a{0,32001} .. a{0,65535}                           -> SIGABRT (cap hit)

The `>32000 states` guard is therefore UNREACHABLE for this shape — the process
dies of memory before the state count is consulted — and the last form that
succeeds already costs 4.7 GB. That is the sharper statement of the bug: not
"large repeats crash" but "the cap that exists to prevent this cannot be
reached by the shape that needs it".

No crash of a different shape was found: nested small counts
(`((((a{16}){16}){16}){16})`, `(a{200}){200}`) and exponential subset blowups
reject cleanly with the DFA-guard message once given enough memory.

**Severity: not a miscompile.** No wrong code is emitted and nothing is silently
accepted; the failure is loud, just not clean. It still violates the softer half
of the mandate — a caller gets no diagnostic, no exit code they can interpret,
and on a memory-constrained machine the OOM killer may pick a different victim
entirely.

**Not fixed now on purpose:** FIX-1's scope is the two miscompiles, and the fix
here is a size estimate BEFORE construction (or the M4 VM engine), which is a
design decision about where the cap lives rather than a parser bug. No
`tests/known_fail/` repro: a SIGKILL is not a `perr` (the harness correctly
treats rc >= 124 as a crash, not a rejection), so pinning it needs a
purpose-built check. **Fix with:** M4, or a bounded-repeat pre-estimate.

---

_Four open issues: K2 (cosmetic), K3 and K4 (over-rejection / over-acceptance in
the class-bracket doorway, one fix — FIX-2), and K25 (compile TIME in DFA
minimization, filed 2026-08-18 out of K7's fix). K7 itself is FIXED as of
2026-08-18 ([M4.7b]). **No open MISCOMPILE remains** — K5 and K6 were fixed on 2026-08-10 by FIX-1, and K8 by R7's critic
panel the same day. Note that K8 was found in the checkpoint review OF the K5/K6
fix, in the same function, by an instrument the fix itself had not used: worth
remembering before treating a construct as finished. Performance and
architecture debt lives in docs/dev/plan.md; other engines' bugs in
docs/dev/upstream_issues.md._

## K9 — OPEN, found 2026-08-10 (D27 spec-first writer, contract lens)

`pcrec_compile()` takes a NUL-TERMINATED pattern and no length, so a pattern
containing a NUL byte is silently TRUNCATED and the compile reports SUCCESS for
a different pattern than the caller passed.

    pattern "a\0b" (3 bytes)  ->  pcrec compiles `a`, returns 0
    libpcre2 (given the length) ->  compiles the real 3-byte pattern

This is not reachable through argv or through a line-based corpus, which is why
no existing test could express it — `tests/registry/pcre2_check.c`'s
`check_embedded_nul` probes the VERB doorway and says so explicitly, noting that
"pcrec's public entry point takes a NUL-terminated pattern". That comment
recorded the limitation; nothing recorded that it produces a WRONG SUCCESS
rather than a clean refusal, which is the part that matters under the mandate.

Two honest options, and the choice is a public-API decision rather than a bug
fix: take a length in the public API (a breaking change, and DD-3 territory), or
document that patterns are NUL-terminated AND refuse a pattern whose declared
extent the compiler cannot verify. Doing neither leaves a silent wrong compile
in the library's front door.

**Scheduled:** with DD-3 (generated-API versioning/compat policy), because both
are changes to the public contract and should be decided together.

**API HALF LANDED 2026-08-17 ([M4.7c], lane/m47c):** `rx_info` already carried
`pattern_len` (D44.5, landed 2026-08-14 at the [M4.4] match-API freeze,
`src/gen/emit_dfa.c`'s `emit_info_def` — `.pattern_len = %zu` off `cx->patlen`,
the same `strlen()` at the `pcrec_compile()` entry that decides what gets
compiled) — the field this entry asked for existed in the shipped emitter
before this row was ever opened as a plan step; what M4.7c added is the
TESTING this entry's own repro needed and never got: `tests/cli/run_cli_tests.sh`
case16 is the direct library-API probe (an embedded-NUL buffer built byte by
byte, since argv cannot carry one through to `pcrec_compile()`) that PINS the
truncation this entry describes AND asserts it is now detectable — the exact
"a\0b" (3 bytes) compiles as "a" (1 byte) repro above, with the artifact's own
`rx_info.pattern_len` reading `1`, honestly reporting what was actually
compiled rather than what the caller intended. `tests/codegen/run_codegen_tests.sh`
adds the general structural coverage: `pattern_len` is the pattern's ordinary
byte count, and — the cell that would have caught a field that quietly
reported the MATCHED-byte count instead of the SOURCE-byte count — `'a\nb'`
(4 source bytes: `a`, `\`, `n`, `b`) stamps `pattern_len = 4`, not 3 (the
bytes the matcher itself walks). Contract text: docs/design/backtracking_vm/match_api_m4.md
§5's `rx_info` layout table already carries `pattern_len` at D44.5's own
ruling; no further contract-text change was needed here, and [M4.7f]'s spec
graduation inherits it as-is. **STILL OPEN**: the compile-ENTRY half (a length
parameter on `pcrec_compile()` itself, so the compiler can refuse a pattern
whose declared extent it cannot verify, rather than silently truncating and
succeeding) stays with DD-3, unchanged by this landing — a caller must still
know to check `pattern_len` against its own intended length; nothing in
`pcrec_compile()`'s signature enforces that yet.

## K10 — FIXED 2026-08-12 (MOD-0.6 phase 2, the K10 slice)

**Resolution.** `RF_CLASS_INVALID` removed from the `{U+` row
(`src/parse/registry.c`, the `\N{U+0041}` row) — the one-flag fix this entry
always said it was. `[\N{U+41}]` now falls through to the ordinary `RS_MODULE`
in-class branch in `ext.c` and reads `\N in a class requires module
'unicode-props'` at the same offset as before (measured: offset unchanged,
1/2/3 for the three repro cells below — `ext.c`'s in-class branches share one
`at`). Bare `\N` in a class is UNCHANGED (`registry.c:310`'s row correctly
keeps the flag; err 171 stays permanent). **The TEST is what this entry always
said was the real work**: the in-class sweep's one-byte-of-tail blindness
(the fourth net below) is closed in the SAME commit by extending
`registry_check.c`'s sweep to probe every tailed/body-carrying row through its
own `syntax` field wrapped in `[...]` — see `docs/design/design_notes_mod06.md` §4
for the design and `tests/registry/CLAUDE.md` for what landed. Reject-pins for
the new message + offset are in `tests/reject/run_reject_tests.sh`; mech
sabotage `S31` re-flags the row and is caught by the extended sweep.

**Original finding, kept for the history** (R10 panel, C1, found 2026-08-11 —
while probing the ambiguity guard). `\N{U+hhhh}` inside a character class was
refused as permanently-invalid, when PCRE2 recognises it. A tier-2 error,
EXACT under D26: pcrec answered REFUSE where the correct answer is "requires
module 'unicode-props'".

**Repro** (measured 2026-08-11, `build/pcrec` at 2aca7dd):

    $ build/pcrec -o /dev/null -- '[\N{U+41}]'
    pcrec: \N is not valid inside a character class (pattern offset 1)
    $ build/pcrec -o /dev/null -- '[x\N{U+41}]'
    pcrec: \N is not valid inside a character class (pattern offset 2)
    $ build/pcrec -o /dev/null -- '[a-\N{U+41}]'
    pcrec: \N is not valid inside a character class (pattern offset 3)

libpcre2 10.46, every class position including range endpoint and after `^`:

    [\N]           err 171  \N is not supported in a class      <- genuinely not a construct
    [\N{U+41}]     err 193  \N{U+dddd} is supported only in Unicode (UTF) mode
    [x\N{U+41}]    err 193
    [\N{U+41}x]    err 193
    [a-\N{U+41}]   err 193
    [^\N{U+41}]    err 193

Error 171 for bare `\N` is a real refusal. Error 193 for `\N{U+...}` is PCRE2
parsing it as an ordinary class member and then refusing the MODE — a code point
is a perfectly good class member.

**The defect.** `src/parse/registry.c:257-259`, the `{U+` row, carries
`RF_CLASS_INVALID`. It should not. The flag's definition is "PCRE2 forbids this
construct INSIDE a character class, permanently — no option, no version, no
future in which it means anything", and **the row's own `note` says the
opposite**: *"PCRE2 error 193 outside UTF mode, which is recognition, not
rejection"*. The row states 193 is recognition and then wears the flag meaning
permanent refusal.

Provenance: R9/SPEC-classes-F1 added `RF_CLASS_INVALID` to ten escapes —
`A B G K Z z C R X N` — and it landed on an eleventh row that is not one of the
ten. The bare `\N` row correctly has it; the `{U+` row inherited it.

**Fix.** Remove `RF_CLASS_INVALID` from that row. `ext.c:104-105` then answers
`\N in a class requires module 'unicode-props'`, which is the CLAIM PCRE2's 193
warrants. **The fix is one flag; the TEST is the work**, which is why this is
recorded rather than patched in the same commit as a design review.

**Why four independent nets all miss it, which is the part worth keeping**
(updated at MOD-0.2, 2026-08-11, when the first net was retired — its
successors miss it the same way, so the count of blind nets did not shrink):

- `check_tail_precedence` asked which ROW is selected; the right row IS
  selected. RETIRED at MOD-0.2, and its successors inherit the blindness for
  the same reason: `check_row_ranks` asks whether a tailed row can WIN and
  `check_arbitration_liveness` asks how often more than one recogniser
  ANSWERS — K10 is a wrong FLAG on a correctly-selected row, invisible to
  every question about selection.
- The MOD-0.2 ambiguity defect (née the R10/D29 guard) asks how many
  recognisers answer at the winning rank. One answers.
- `registry_check.c:875-876` **EXEMPTS `RF_CLASS_INVALID` rows from the in-class
  sweep by design** (`skip_flag` — RF_CLASS_INVALID since MOD-0.3d, when the
RF_CLASS_BASE half became the separate `excuse_base_cport` boolean) — so the
  flag exempts the row from the one check that would have contradicted it. A
  control that takes its scope from the field it is controlling.
- The in-class sweep's template is `"[\\%c]"`, one byte of tail context, so it
  can only ever probe `[\N]` and never `[\N{U+41}]`.
- PC-3 probes this row once, in the ATOM position only.

`tests/registry/CLAUDE.md`'s claim "`\N{U+hhhh}` versus `\N` are no longer
unswept" was true only in the atom position until this fix; the class-position
half is what MOD-0.6's tail-sweep extension (§4 of the design note) closes.

## K11 — FIXED 2026-08-11 (MOD-0.1's returned-claims epilogue, D33 §5)

**Resolution.** The four doorways now RETURN their terminal answer as an
`ExtResult` (a tagged value: `EXT_NOT_MINE`, or `EXT_REFUSAL` carrying the
diagnostic formatted at claim time), and every call site consumes the value —
`pcrec_ext_finish` is the one epilogue that renders a refusal, and each site
ends in a loud internal-error wall for any outcome it does not handle. The
`noreturn` declarations and the fall-off-the-end call sites are gone, so the
UB this entry records is structurally unrepresentable: there is no discarded
register value to relaunch and no unreachable end to fall off. Re-ran this
entry's own repro shape against the new contract (scratch tree, stub selector
`q` made to return an unhandled outcome, no other change): `a\qb` and
`[a\qb]` both exit 1 with "internal error: escape doorway returned an
unhandled outcome" at the escape's offset, deterministically, no output file
— where the old shape silently miscompiled the first and crashed the
compiler on the second. Diagnostics byte-identical across the change: a
952-pattern differential over every registry probe, every corpus pattern and
per-doorway byte sweeps compared (exit, stdout, stderr, out.c, out.h)
against the pre-epilogue build with zero differences (instrument
sabotage-validated: one reworded message → 10 caught).

**Still owed elsewhere, on purpose:** the flagged-not-reproduced hazard below
(`esc_class_value`'s value feeding `cls_set`'s 32-byte bitmap with no range
check) is NOT discharged by this fix — nothing returns a scalar yet. The
call-site wall's comment assigns the range check to the first module whose
class port returns one, with a probe that is false today (D33 §9.3).

The original entry follows, unedited, as the record of what the defect was.

## K11 (original entry) — OPEN, found 2026-08-11 (R11 panel, M4 — while probing the returning-doorway contract)

**`pcrec_ext_escape`'s two call sites are UNDEFINED BEHAVIOUR the moment that
doorway starts returning a value**, and the two behave differently in the same
binary. Recorded now rather than at MOD-0.1 because it is a CONFIRMED,
reproduced defect that the design work deliberately scoped OUT, and prose in a
design document is not where a live defect belongs.

**Latent today, and that is the only reason it is not a bug report.** Every path
in `pcrec_ext_escape` ends in `pcrec_ctx_fail`, and the function is declared
`noreturn`, so no input can reach it. It becomes reachable the moment the first
semantic port lands — `unicode-props` (`\p{...}`), `classes` (`\v`) and any
assertion module all eventually need that doorway to return.

**The defect is in the CALL-SITE SHAPE**, not in any one row, so it applies to
all 41 `RK_ESC` rows and every future one. Both call sites invoke the doorway as
the LAST STATEMENT of a value-returning function with **no `return` in front of
it** — legal only because `noreturn` makes falling off the end unreachable:

    src/parse/parse.c:132-140   esc_atom          returns Ast *
    src/parse/parse.c:145-155   esc_class_value   returns int

**Repro** (scratch copy of the tree; declaration changed from `void ... noreturn`
to a value-returning form, one sentinel selector byte `q` made to return a stub
node; no other change):

    a\qb      exit 0, COMPILES, and the stub node reaches the emitted matcher —
              the discarded pointer is relaunched as esc_atom's own return value
              out of %rax by calling-convention coincidence.  5/5 runs.
    [a\qb]    *** SIGSEGV, exit 139 — build/pcrec, the COMPILER ITSELF, crashes
              before emitting anything.  3/3 runs. ***

gcc emits `-Wreturn-type: control reaches end of non-void function` at BOTH
sites — and the build still exits 0, because there is no `-Werror` by default
(`make strict` would catch it). This is the only doorway where the compiler says
anything at all: `pcrec_ext_group` and `pcrec_ext_verb` produce ZERO warnings
for the identical change, because discarding a return value is silent in C.

**Why this is worse than the group doorway's discard** (which MOD-0.1 fixes):
that one is well-defined C — deterministically the same wrong answer on every
platform. This is UB, and it is not even self-consistent across its own two call
sites in one binary. A different compiler, optimisation level or register
allocation could flip which site crashes and which silently corrupts.

**A related hazard, FLAGGED AND NOT REPRODUCED:** `esc_class_value`'s return
feeds `cls_set(a->cls, (unsigned)lo)` in `p_class` with **no range check between
them**, and `cls_set` indexes `b[c >> 3]` into a 32-byte array. A UB-tainted
`int` arriving there is a memory-safety question, not merely a correctness one.
This run happened to segfault before reaching that path. Worth its own probe
independent of this entry.

**Scheduled:** with the first module that needs doorway 1 to return — currently
MOD-0.6 (`unicode-props`), whichever lands first. **MOD-0.1 deliberately does
NOT fix it** (R11 disposition 6 / M4's ruling): MOD-0.1 owns `p_group_body`'s
discard, which is inseparable from building the interface, and bundling a
second, differently-shaped doorway fix into a large refactor is how a regression
hides. **But note `pcrec_ext_verb` shares `p_group_body` with the group doorway
and IS in MOD-0.1's scope** — see R11 disposition 12; a fix touching only the
`?` branch ships incomplete.

## K12 — FIXED 2026-08-11 (MOD-0.1's endpoint-rule slice, design §16 as R14-corrected)

**Resolution.** p_class implements the five-step evaluation order PCRE2's
5,041-pair sweep established — low's own error → high pair-open short-circuit
→ high's own error → either endpoint certifiably SET-shaped → "invalid range
in character class" → scalar ordering — using the two mechanisms the earlier
slices built for it: the returned-claims epilogue lets the range logic SEE a
doorway refusal before it fires (a claim carries `ep_set_certain`, §16.3(e)'s
verdict-shape payload), and the measured `class_expect` column is what
certifies SET-shape. Certification is deliberately scoped to rows whose
measured value covers EVERY form that reaches them: the ten char-type escapes
(the construct is its selector byte) and the bracket doorway's known POSIX
names (both sides, so `[[:alpha:]-z]` and mid-class `[x[:alpha:]-z]` are 150's
analogue too). Body-dependent rows keep the module promise — `[0-\p{Foo}]` is
PCRE2 147, not 150, so certifying `\p` would trade an over-promise for a
wrong verdict; the boundary is pinned in tests/reject/ and owned by
unicode-props' first WIDE producer (MOD-0.6 landed recogniser-only, 2026-08-12,
and deliberately kept this boundary — design_notes_mod06.md §8.2). Every cell measured first (tests/probes/probe_endpoint_k12.c,
42 cells), ten failing-then-passing pins plus seven boundary pins and two
accept-controls (counts 265/99/65, three MANIFEST entries); the 952-pattern
differential vs the pre-slice build shows exactly the one changed cell it
contains. `pcrec_ext_class_pair_opens` survives as the (bracket, high)
deviating cell's predicate, exactly as R14 ruled.

The original entry follows, unedited.

## K12 (original entry) — OPEN, found 2026-08-11 (D33 design conversation, while probing the range-endpoint rule)

**A class-type escape at a range endpoint is answered with a module promise
where PCRE2 says the range is permanently invalid.** SPEC-FA implemented the
endpoint rule for the BRACKET shape and not for the ESCAPE shape.

**Repro** (measured 2026-08-11 against libpcre2 10.46 via `tests/fuzz/pcre2_abi.h`;
`build/pcrec` at 5173a82):

                    PCRE2                       pcrec
    [0-\d]      err 150 invalid range     "\d in a class requires module 'classes'"
    [0-\p{L}]   err 150 invalid range     "\p in a class requires module 'unicode-props'"
    [a-\d] [\d-x] [a-\v] [\w-z] [\d-\w]   all err 150 in PCRE2

Controls, where pcrec is already correct and must stay so:

    [\d]        COMPILES in PCRE2 (a class member, not an endpoint)
    [\x41-z]    COMPILES — a SCALAR escape is a legal endpoint
    [a-\x41]    err 108 range out of order — i.e. accepted AS a range
    [0-\N{U+41}] err 193, the construct's own mode error, NOT 150 — scalar-shaped
    [0-\q]      err 103, the escape's own error — no construct claimed

**Severity: not a miscompile, and the wording is not the point.** Both engines
reject all of these, so nothing is compiled wrongly and no user gets a wrong
matcher. Two things make it worth recording:

1. pcrec names a module for a pattern that will NEVER compile. `[0-\d]` must
   still be rejected after module `classes` lands. That is the over-promise
   FIX-2 removed for `[[:foo:]]`, in a place SPEC-FA did not reach.
2. **The guard is the unimplemented-ness.** pcrec is right today only because
   `\d` is refused before `parse.c:213`'s range code can look at it. That code
   is `int hi = esc_class_value(cx)` with `lo > hi` and
   `for (i = lo; i <= hi; i++)` behind it. **MOD-0.2 (`classes`) removes the
   guard**, and at that moment a set-shaped value arrives in an `int`.

This is the exact shape `docs/dev/plan_completed.md [MOD-0]` already records for `(?xx)[a- ]`, one
construct over: *"pcrec is safe today only because `(?x)` is rejected outright
as 'requires module modifiers' — the guard IS the unimplemented-ness, and this
step removes it."*

**Fix:** D33 §6 — the endpoint rule becomes "did a port claim, and is the ROW'S
SHAPE set-valued", a static column covering the bracket and escape shapes with
one rule. Do not fix it as an escape-specific special case: that is the
"fixing the narrowest instance and calling it the class" error, and it would
leave a third shape (a future set-valued construct at some other doorway)
unguarded again.

**Scheduled:** with MOD-0.1 if D33 is adopted (the rule falls out of the shape
column), otherwise with MOD-0.2 (`classes`), which is the step that makes it
live. No `tests/known_fail/` repro: the current behaviour is a rejection with a
misleading message, not a wrong match, so there is no failing regression to
ratchet — the pins belong in `tests/reject/`.

## K13 — FIXED 2026-08-11 ([FIX-3], the first src/ change of the module era)

**Resolution.** `esc_class_value` now implements the class position's real
semantics, measured cell-by-cell against libpcre2 10.46 first
(tests/probes/probe_fix3.c — 41 cells, predictor stated before the run, zero
disagreements): `\0`..`\7` open an octal escape (up to three octal digits;
above `\377` it is PCRE2 error 151 with wording and offset reproduced), and
`\8` `\9` `\g` `\k` are the LITERAL characters — the complete fallback set
over all 62 `[\c]` probes. Tails re-enter the class as ordinary members
(`[\k<n>]` matches k `<` n `>`) and decoded escapes are ordinary range
endpoints (`[0-\k]`, `[\1-\7]`), with no extra code. The twelve registry rows
carried `RF_CLASS_BASE` (retired at MOD-0.3d, 2026-08-12: the same
semantics are the rows' own BASE class ports now, and the doorway IS
entered at class position, the port answering whatever the enabled set
says) — originally the doorway was never entered at class position —
exactly the `\b` shape — and registry_check's derived in-class expectation
flipped from "requires module" to "compiles" with the flag. Pins:
tests/base/class_escape_fallbacks.rxt (127 cases, written first and watched
fail — 122 failing pre-fix, the 5 `perr` blocks already failing for the wrong
reason) plus the `[\400]`/`[\777]`/`[\377]` boundary rows in tests/reject/
(the only home of the new diagnostic's text). The ATOM position is untouched.
One planned-divergence note: the fix landed BEFORE MOD-0.1's byte-identity
bar, per Frank's §18.4 ruling, so the bar measures true identity with no K13
exception entry. Original entry below, kept for the analysis.

**Historical entry (found 2026-08-11, R13 panel, C4/F21 and C3/F6; independently reproduced by the author):**

**Twelve escape rows answer the CLASS position with the wrong module.** pcrec
promises module `backrefs` for constructs that module can never implement,
because at class position they are not backreferences at all. Tier 2 under D26,
where the standard is exact.

**Repro** (measured 2026-08-11; `build/pcrec` at `5173a82`, libpcre2 10.46 via
`tests/fuzz/pcre2_abi.h`; every libpcre2 line below was re-run by the author,
not taken from the panel):

                    libpcre2                      pcrec
    [\8]        matches "8" — LITERAL     "\8 in a class requires module 'backrefs'"
    [\1]        matches "\001" — OCTAL    "\1 in a class requires module 'backrefs'"
    [\12]       octal 012                 "\1 in a class requires module 'backrefs'"
    [\k]        matches "k", not "\"      "\k in a class requires module 'backrefs'"
    [\g]        matches "g"               "\g in a class requires module 'backrefs'"
    [0-\k]      a RANGE 0x30..0x6b        "\k in a class requires module 'backrefs'"

The rows: the ten `ESC_DIGIT` rows (`\0`..`\9`) plus `\g` and `\k`.

**Three distinct wrongnesses behind one message:**

1. `[\8]` — `8` is not an octal digit, so libpcre2 falls back to the LITERAL
   character `8`. pcrec's base grammar already implements literals.
2. `[\1]`, `[\12]` — octal, which is not module `backrefs` under any reading.
   A backreference is not a class member and never can be.
3. `[\k]`, `[\g]` — libpcre2's `check_escape` treats these inside a class as a
   bad escape falling through to **the literal letter**. There is no construct
   to attribute at all.

**Severity: over-promise, not a miscompile — today.** All twelve are refused, so
nothing wrong is emitted. Two things make it worth recording:

- It is the over-promise FIX-2 removed for `[[:foo:]]`, surviving at the escape
  doorway. Module `backrefs` landing does not make `[\k]` legal; it is two
  literals.
- **It becomes a tier-1 MISCOMPILE the day `backrefs` lands**, if the class
  position is not fixed first: a real `\k` handler would be handed `[\k<n>]` and
  emit a backreference matcher for a pattern that means `[k<n>]` — a wrong
  matcher arriving *because* the module was implemented.

**Why every net misses it, which is K10's list again:**

- `check_table_to_parser` derives the expected in-class string from the row's
  own `module` (`registry_check.c:544`) — the control shares its source with
  what it controls.
- the in-class sweep's template is `"[\\%c]"`, one byte of tail, so `[\12]` is
  unreachable (`registry_check.c:875`) — the same one-byte template that hid K10.
- PC-3 probes each row's `syntax` — `\1` — at the ATOM position only.

**Related and smaller, same family:** `\0` carries module `backrefs` at the ATOM
position too, and `\0` can never be a backreference — there is no group 0. K2
records the diagnostic half of this.

**Fix:** with module `backrefs` / the octal-vs-backref row split (K2, and the
extension design's §10.7). **Do not re-attribute the rows without an in-class
sweep that carries a TAIL** — that is K10's warning, and this entry is what
happens when it is not heeded. No `tests/known_fail/` repro: the current
behaviour is a rejection with a wrong module name, not a wrong match, so the
pins belong in `tests/reject/`.

## K14 — FIXED 2026-08-11 (MOD-0.1's first slice, the D34 item-1 ruling)

**Resolution.** The missing axis is now a COLUMN: `Roadmap` — ROADMAP_PLANNED
/ ROADMAP_NEVER, with ROADMAP_NONE meaning "unset" so registry_check can
require the §17.2 pairings (RS_MODULE rows must declare one; RS_REJECTED must
pair with NEVER; RS_BASE must carry none). It lives on `RegRow` AND on
`VerbName` (per-name with the row's value as default — `(*COMMIT)` is NEVER
while `(*pla:...)` is a planned lookaround in verb spelling). A NEVER
construct in a form PCRE2 would accept now answers
"... is outside pcrec's scope and no module will implement it (see
docs/pcre2_compliance.md)" — real, refused, names no module; malformed forms
keep PCRE2's own form errors. 17 verb names (the five backtracking verbs +
MARK's synonym, the four LIMIT_*, the four NO_* knobs, the two casing
options, scs/scan_substring) and the `(?C` row carry it. The one-source
direction is CHECKED, not generated (R14/C2-F8): `compliance_section.py
--names` asserts prose-OUT-OF-SCOPE ⇔ ROADMAP_NEVER in both directions — and
its first run caught `LIMIT_RECURSION` in the tables but missing from the
survey's row. Pins: 14 rows in tests/reject/ (failing first), two manifest
entries; both dumps carry the column (15-field --list-syntax — 13 at K14
landing, MOD-0.1's later slices appended quantifiable and class_expect the
same day — 5-field --list-verbs, consumers updated). Original entry below, kept for the
analysis.

**Historical entry (found 2026-08-11, R13 panel, C5/F13; verified independently by the author):**

**pcrec names a module for constructs its own compliance survey says will never
be implemented.** D26's tier-2 row says this in as many words
(`docs/dev/decisions.md:1457`):

> **exact.** Naming a module that will never implement a construct is a defect;
> so is rejecting syntax PCRE2 accepts

**Repro** (measured 2026-08-11, `build/pcrec` at `5173a82`):

    (*COMMIT)         -> (*...) requires module 'verbs'
    (*PRUNE)          -> (*...) requires module 'verbs'
    (*SKIP)           -> (*...) requires module 'verbs'
    (*MARK:x)         -> (*...) requires module 'verbs'
    (*LIMIT_MATCH=3)  -> (*...) requires module 'verbs'
    \d                -> \d requires module 'classes'      <- ACTIVELY PLANNED (MOD-0.2)

The first five and the last are **indistinguishable to a caller**, and they are
opposite promises.

`docs/pcre2_compliance.md:301` says of the backtracking verbs, in its own words:

> `OUT-OF-SCOPE` — these are DEFINED in terms of a backtracking engine's search
> order [...] A simulation engine explores all alternatives at once, so there is
> no backtracking tree to prune. PCRE2's own DFA matcher supports none of them.

and `:221` of the `LIMIT_*` family:

> `OUT-OF-SCOPE` — these bound a BACKTRACKING search. pcrec is O(n) by
> construction, so there is nothing to limit.

These are **architectural exclusions under D22, not backlog.** Module `verbs`
will exist — it is MOD-0.4 — but it will never implement these constructs, so
naming it is precisely the defect D26 defines.

**Weaker, same family, recorded for completeness:** `(?C1)` answers "requires
module 'callouts'", and `pcre2_compliance.md:307` marks callouts `OUT-OF-SCOPE`
*"for now [...] Revisit only with a concrete customer"*. That is a genuine
"not yet" rather than a "never", so it is a lesser instance — but a caller
cannot tell it from either of the other two.

**The missing distinction is an AXIS, not a status** (C5/F13). Three axes are
needed and the table has two:

    1. what PCRE2 does        RS_BASE / RS_MODULE / RS_REJECTED
    2. what this compile does  enabled / disabled     (proposed, not built)
    3. what pcrec will EVER do  will implement / never will   <-- ABSENT

Axis 3 is a fact about pcrec's roadmap: it is not a fact about PCRE2, so axis 1
cannot hold it, and it is not a fact about one compile, so axis 2 cannot hold
it. `docs/design/extension_design.md` §7.2 proposes `RS_NOT_OFFERED` on axis 1 and
considers a permanently-disabled name on axis 2; **both are category errors and
neither supplies the missing axis.**

**Severity: over-promise, not a miscompile.** Every one of these is refused, so
nothing wrong is emitted. It is recorded because it is tier 2 and EXACT under
D26, because the fact is already written down correctly in
`docs/pcre2_compliance.md` and contradicted by the diagnostic — two homes for
one fact, one of them wrong — and because it is the SAME over-promise shape as
K12, K13 and FIX-2's `[[:foo:]]`, now at a third doorway.

**Fix:** with the status/axis question in `docs/design/extension_design.md` §7.2 and
§10.1, which is Frank's to answer. The verb rows need an answer that names no
module; `REJECTED`'s existing "agreement IS compliance" wording is close, but
these are constructs PCRE2 DOES support and pcrec will not — a combination the
vocabulary has no slot for. No `tests/known_fail/` repro: the behaviour is a
rejection with a misleading module name, so the pins belong in `tests/reject/`.

## K15 — RULED ACCEPTABLE 2026-08-12 (Frank; D26 tier 2), found 2026-08-12 (R18 panel, engine critic — the sweep-template-misses-the-boundary lesson, third recurrence)

**A verb "name" longer than 128 bytes made of NON-identifier bytes gets the
name-too-long diagnostic where libpcre2 answers "not recognized".** Tier 2
under D26 (the message CATEGORY for a refused construct, no accept/reject
divergence — the engine critic verified a non-identifier run can never match
a table entry, so pcrec always refuses either way). Pre-existing: the move to
mod_verbs.c was byte-identical; this was measured against the migrated tree
and re-confirmed against the pre-move logic.

**Root shape:** `pcrec_verb_name_extent_scan` (scans.c) terminates only on
`)`, `:`, `=`, EOF — every other byte, including space, `*`, `(`, 0x80+, is
"name". libpcre2's own name scan stops at the first non-alnum/`_` byte.
The two agree on every message for runs UNDER the cap; they part company
exactly when a non-identifier run crosses the 128-byte boundary.

**Repro** (measured 2026-08-12, `build/pcrec` at 8e7597d, libpcre2 10.46):

    (* + 130 spaces + )   pcrec: subpattern name is too long (maximum 128 code units)
                          libpcre2: err 160 "(*VERB) not recognized or malformed" at offset 2
    (* + 127 spaces + )   BOTH: not recognized / unknown-name (control: under the cap, they agree)
    (* + 129 x 'A' + )    BOTH: subpattern name is too long — exact text match
                          (control: the 128-byte rule itself is right for identifier names)

**Why every net misses it:** PC-3's only length-boundary generator
(`pool_from_lengths`, pcre2_check.c source 4) builds its 126-130-length
candidates from repeated `A`/`a` — pure identifiers; the mutation pool edits
short names only. The generators structurally cannot express "long AND
non-identifier", the same class as R16's `\N` empty-row lesson and R17's
`(?%c`-always-emits-a-byte lesson.

**RULED, 2026-08-12 (Frank): acceptable, tier 2 per D26.** The linked pair
above landed in the same session, in order: `pool_from_lengths`
(`tests/registry/pcre2_check.c`) now generates non-identifier fillers
(space, `*`, 0x80) across the 126-130 boundary; PC-3 was run with the
generator live and NO guard, and confirmed to FAIL on exactly this cell (78
mismatches, all of them the too-long/not-recognized category split
measured above, zero elsewhere) — the failing-direction measurement the
ruling needed before an exclusion could be trusted; THEN `k15_excluded()`
was added, scoped as narrowly as the ruling allows — only the category
comparison for over-cap non-identifier runs. The two controls this entry
already names stay routed through the ordinary comparison and both still
agree: under-cap non-identifier runs (both "not recognized"), and over-cap
IDENTIFIER runs (both "too long", exact text). Documented at
docs/pcre2_compliance.md's Backtracking control verbs section.

**The extent-vs-cap interaction in `pcrec_verb_name_extent_scan` is left
AS-IS, deliberately** — this ruling accepts the message-CATEGORY
difference; it does not fix the scan. Remeasure when SR-6's real verb
handler lands (module `verbs` first produces, and the extent scan's
semantics get remeasured anyway regardless of this entry) — the original
schedule note stands.

## K16 — RULED ACCEPTABLE-UNTIL-PRODUCER 2026-08-12 (Frank; D26 tier 2), found 2026-08-12 (R19 panel, engine critic — the sweep-template lesson's FOURTH recurrence, one level deeper than K15's)

**pcrec's `\p{...}`/`\P{...}` body scanner never detects libpcre2's
"malformed body byte" class: 164 of 256 possible body bytes are ERR 146
("malformed \P or \p sequence") to libpcre2 the instant they appear —
blamed at the bad byte, ignoring even the 48-char cap — where pcrec scans
past them, folds them into the name buffer, and answers its own
unknown-name/generic category at the scan-completion offset.** Tier 2 under
D26: no producer exists, both engines refuse every such pattern, and module
attribution (`unicode-props`) is correct either way; only the refusal
CATEGORY and OFFSET diverge.

**The malformed set (measured 2026-08-12, libpcre2 10.46, full 256-byte
census of the sole body byte in `\p{X}`):** 0x00-0x08, 0x0E-0x1F (C0
controls other than the whitespace five), `!` `"` `#` `$` `%` (0x21-0x25),
`{` `|` `~` DEL (0x7B/7C/7E/7F), and ALL of 0x80-0xFF. The other 92 bytes
are ERR 147 (dispatched, unknown name) — pcrec's own bucket, agreement.

**Repro** (HEAD a42d604):

    \p{!}       libpcre2: err 146 at 4      pcrec: not-recognised text at 5
    \p{L!}      libpcre2: err 146 at 5      pcrec: generic module text at 6
    47A + '!'   libpcre2: err 146 at 51     pcrec: its own 48-cap fires at 52
                (libpcre2 stops at the byte;  (same "malformed" WORD, wrong
                 the cap never engages)        reason, wrong offset)

**Why every net missed it:** three instruments independently stop at the
brace boundary — the design note's insignificant-byte census tested four
candidate bytes; `probe_uprops.c` swept all 256 TAIL bytes but never the
BODY byte; `check_uprops_differential` generates well-formed-by-construction
cells and says so in its own comment. K15 was the length axis; this is the
content axis of the same lesson.

**RULED (Frank, 2026-08-12, R19 close): acceptable tier 2, fix DEFERRED to
the first unicode-props producer** — when the scanner's buffer gains a real
consumer, the whole algorithm gets remeasured anyway, and the fix (a
measured malformed-byte class table mirroring PCRE2's accepted-name-byte
set, body-byte census like the tail already got) lands with it. Until then:
`tests/reject/`'s `\p{!}`/`\p{9}`/`\p{=}`/`\p{Script=Latin}` pins claim
PCREC'S OWN current behavior (stability, not oracle agreement), and the
divergence is documented in docs/pcre2_compliance.md. **LINKED PAIR, K15's
shape: `check_uprops_differential` must NOT gain malformed-body generation
until this is fixed** — it would fail on the divergence it newly sees; its
well-formed-only scope is deliberate and its comment says so. Forward risk
recorded: a producer built directly on the accumulated buffer without the
malformed-byte check would treat `\p{Sc!ript}` as a lookup miss rather than
a shape PCRE2 never dispatches past — the K12/K13 "guard is the
unimplemented-ness" pattern.

## K17 — FIXED 2026-08-14, found 2026-08-14 (R21 panel, engine critic — the P-1 probe the M4 engine design itself requested)

**A live tier-1 MISCOMPILE in the shipped DFA: leftmost-first priority is
lost for a lazy nullable prefix followed by a nested nullable star inside
an outer star.** K1's 2026-08-09 fix (empty iteration must reach the loop
exit with its rightful priority) did not generalise to this shape.

**Repro** (HEAD ee4a244):

    pattern (?:b*?(?:a*)*)*   subject "ab"
      pcrec  : MATCH span [0,2)
      pcre2  : MATCH span [0,1)
      python : MATCH span [0,1)

Both oracles agree; pcrec's lazy `b*?` wrongly consumes the `b` after the
empty outer iteration should have terminated the loop at pos 1.
Capture-INDEPENDENT (the `(b*?(a*)*)*` capturing form is identical), so
this is the priority subset construction, not erasure.

**Shrunk family (R21 engine critic):** diverges — `(b*?(a*)*)*`,
`(b*?(a*)+)*`, `(b??(a*)*)*`, `(b*?([a]*)*)*`, `(b*?(a*|b*)*)*`.
Does NOT diverge — `(b*?(a*)*)+` (outer +), `(b*?(a+)*)*` (inner
non-nullable), `(b*?(a*)*)` (no outer star), `(b*a*)*` (greedy prefix).
Requires all three: lazy nullable prefix, nullable inner star, outer `*`.
Absent from the corpus (no .rxt pairs a lazy quantifier with a nested
star). Random-sweep context: 910/910 span agreements with libpcre2 on
seed-5 generated capture patterns; only this family diverged.

**Why it matters beyond itself:** it refutes the STRUCTURAL form of
engine_m4.md §6.1's exactness claim (the capture-erased DFA hands the VM
an EXACT span) — the erasure half held under attack; the semantic half
(D3's priority construction computes leftmost-first exactly) is where
this lives. M4.6's DFA-prefilter hybrid would publish the wrong span with
matching-wrong capture offsets, so the FIX IS A PRECONDITION for the
hybrid, and M4.5's internal differential (span(VM) == span(DFA) over the
corpus with a three-way oracle) is the regression net.

**Scheduled:** fix in the DFA priority construction before [M4.6]
(tracked in the R21 review's disposition table); the failing repro joins
tests/known_fail/ with the fix round.

**FIXED 2026-08-14 (k17-fix lane, one commit on branch `k17-fix` carrying the
fix and its guard tests together).** `src/ir/dfa.c` `clo_visit`: the
empty-iteration redirect is no longer a ONE-SHOT. K1's fix followed a loop
entry's exit edge only on the FIRST ε re-arrival per closure (`cl->reent`, a
second generation-stamped mark array); that extra condition has no semantic
reading. The rule is a property of the ARRIVAL, not of the loop — a second
ε-arrival at the same loop entry is a second iteration that consumed nothing,
and it must end the loop exactly like the first.

**Mechanism, measured on the repro's own NFA** (states as pcrec numbers them
for `(?:b*?(?:a*)*)*`: 0 = outer `*` entry, 1 = `b*?` entry, 3 = `(?:a*)*`
entry, 4 = `a*` entry, 6 = ACCEPT). Closing the pre-set `{4}` — the position
after "a" — walks 4 → exit → 3, and 3's own empty iteration spends the
one-shot on the way to 0. The outer star then opens iteration 2, whose lazy
`b*?` PREFERS to skip, which re-arrives at 3 — and with the one-shot spent
that ε-path died. So the `b`-consuming thread (NFA state 2) was appended to
the DFA state's priority list AHEAD of the ACCEPT that the empty outer
iteration should have reached, giving the accepting two-state machine that
matches [0,2). With the redirect firing again, 3 → exit → 0 → (0 is seen,
so it redirects too) → ACCEPT lands first, accept-pruning cuts the `b`
thread, and the span is [0,1).

**Termination did not need the one-shot**, which is why removing it is safe
rather than merely lucky: a state is EXPANDED at most once per closure
(`seen`), so an unbounded walk would need an infinite suffix of redirects
alone — and the redirect graph (loop entry → its continuation) only ever
points outward past the loop, so it is acyclic and every redirect chain is
bounded by loop-nesting depth. `reent` is deleted outright; the marks array
is half the size it was. Compile time measured unchanged on twelve
nested-star/nullable-alternation shapes (worst ratio 1.06, noise).

**Why every net missed it** (house tradition; this one is the R2-M1 lesson
one level deeper, and the answer is NOT that anything excluded the shape):

1. **The corpus never had it — the code author's alphabet, D27's lesson.**
   Measured over the 612 `pattern` lines in `tests/` before this fix: 44 use
   a lazy quantifier, and only 3 of those 44 also contain a quantified group
   with a quantifier inside it. All 3 are in review_r2.rxt and all 3 are
   R2-M1's own shape — a lazy quantifier over an alternation of LITERALS
   (`(?:ab|a){0,2}?b`). Not one paired a lazy NULLABLE prefix with a nested
   NULLABLE star, and not one put that under an outer star. Tests written
   from the fix that was just made inherit the shape of that fix.

2. **The fuzzer could produce it and never did — probability, not
   exclusion.** This is worth stating precisely because the tempting
   conclusion is that a filter hid it, and no filter did: the fuzzer
   compares EXACT SPANS against libpcre2, its grammar can generate every
   piece, and nothing in `EXCLUDED FROM GENERATION` touches this class. It
   needs four independent draws to land together — a quantified group, whose
   body STARTS with a lazy nullable quantifier, followed by a nested nullable
   quantified group, with an outer star over the whole thing — and then a
   subject short enough to expose it. Joint probability ~1e-4..1e-5 per
   pattern. The existing R2 trap templates did not help, because they encode
   R2-M1's overlapping-prefix ALTERNATION, which is the level above this one.

3. **What did find it was a probe aimed at a named blind spot.** The R21
   engine critic ran the refutation that engine_m4.md §6.1's own P-1 asked
   for — "the capture-erased DFA hands the VM an exact span" — instead of
   sampling more of the same space. Seed 5 gave 910/910 agreement and said
   nothing; the family fell out of seed 99. A claim the design marked
   BELIEVED is a better place to point an instrument than a bigger random
   sample, and this file's own history says so repeatedly (K15, K16).

**Countermeasure, landed with this fix:** K17-family TRAP TEMPLATES in
`tests/fuzz/fuzz.py` (six rows beside the R2 ones), which move the class from
~1e-4 of generated patterns to a measured **4%** — 50% of trap draws, traps
being 8% of patterns. They are sabotage-validated in the direction that
matters: exhaustively expanded, the six rows give 111 distinct patterns, and
against the PRE-fix compiler those produce 28 divergences over 1887
pattern/subject cells, against the post-fix compiler 0. The second half of
the countermeasure is the three-way differential gate ruled at D44 (any 2-1
split with pcrec in the minority is a bug, never an oracle exclusion) — the
mechanism that stops the next one being explained away.

**Guard tests:** `tests/base/review_r21.rxt`, 120 cases — the six diverging
family members, one nesting level deeper (`(?:b*?(?:(?:a*)*)*)*`, which
needs the redirect a THIRD time), a witness the post-fix random sweep found
independently, and the four non-diverging neighbours as over-reach controls.
Every expectation generated from python3 `re` and re-measured against
libpcre2 10.46: 120/120 pairs, both oracles, zero disagreements.

**Validation:** the ten-pattern family check — this entry's six diverging
shapes and four neighbours, on ten subjects each — went 18 divergences → 0
with all four neighbours still correct. Random
differential sweep vs python3 `re`, 2400 generated base-tier patterns × 16
subjects over 8 seeds = 38,400 comparisons: **0 cells of K17's shape
remaining, and 14 cells across 4 patterns that are K18 (below)** — every one
of those 14 measured identical on the pre-fix binary, so the fix moved
nothing away from the oracle.

The load-bearing check is the old-binary-vs-new-binary isolation, which asks
the right question directly — not "is pcrec correct" but "did this diff move
any span, and in which direction". 7 seeds × 408 patterns × 18 subjects =
**50,400 cells: 294 changed, 294 of those 294 old-wrong → new-right, 0
regressed, 0 both-wrong.** (The 294 is inflated by the eight positive-control
patterns being re-injected on every seed; the point of the count is the
direction, which is unanimous.)

**Blast radius by EMITTED SOURCE** — the stronger net, and the one
run_trie_identity.sh's comment argues for over subject sampling, because it
cannot miss a difference that the sampled subjects happen not to reach.
Emitting C with the pre-fix and post-fix compilers over 4500 generated
patterns: **4477 byte-identical, 23 differing** — of which 18 are the six
injected controls re-emitted on each of three seeds, so only FIVE generated
patterns changed at all:

    ((?:([^a]{0,2})|(?:[a-c])??)+)*      (?:((?:[ab]{1,2}|[^a]*?){1,2}){2,})*
    c?(?:(?:a?)+|[ab]{2,})*              ((?:(?:[a-c]*|.*)+?)+)*
    ((?:(a*){1,2}|[a-c]{1,2}){2,})*

Across all 23, 76 span cells moved, 76 of 76 toward the oracle, 0 regressed,
0 both-wrong. So the fix's reach is precisely the shape it was aimed at, and
for 99.5% of the sampled language the compiler emits the same bytes it did
before. Full `make test` green, `make strict` clean.

The first isolation attempt reported "0 changed" over 36,000 cells and was
DISCARDED rather than reported: its generator used a broader quantifier
alphabet and never produced a K17 shape at all, so it was a control that
could not have failed — the recurring lesson in this file about checks that
share a blind spot with the thing they check.

**IT DID NOT CLOSE THE CLASS — see K18.** The sweep that validated this fix
also found a structurally distinct sibling that this fix does not reach and
never did: `(?:(?:a|b*?)?)*` on "ab", still [0,2) against both oracles'
[0,1). K17's "requires all three: lazy nullable prefix, nullable inner
star, outer `*`" was a description of the shrunk family, not of the defect
class. Do not read this entry as evidence that the priority construction is
now exact.

---

## K18 — FIXED 2026-08-15, found 2026-08-14 (the K17 fix's own validation sweep)

**A second live tier-1 MISCOMPILE in the shipped DFA, the same root design
fact as K1/K17 and NOT fixed by either: the empty-iteration redirect cannot
be reached through an ALREADY-SEEN NON-LOOP epsilon state.** K17 widened
when the redirect fires AT a loop entry; this shape dies one state short of
ever arriving at one.

**Repro** (k17-fix HEAD, i.e. WITH the K17 fix applied):

    pattern (?:(?:a|b*?)?)*   subject "ab"
      pcrec  : MATCH span [0,2)
      pcre2  : MATCH span [0,1)
      python : MATCH span [0,1)

**Mechanism.** For `(?:(?:a|b*?)?)*` pcrec builds 0 = outer `*` entry
(exit → ACCEPT), 6 = the `?` split, 5 = the alternation split, 2 = `a`,
3 = `b*?` entry, 4 = `b`, and **1 = an N_EPS, the outer star's loop-back
edge**. Closing the pre-set `{1}` — the position after "a" — marks state 1
seen immediately, since it IS the entry point. The walk then reaches the
alternation, emits thread 2, and tries `b*?`, whose lazy PREFERRED branch is
its exit — and that exit edge points at state 1. (**The load-bearing word is
PREFERRED, not lazy** — R23 S8, see the correction below the control list: a
greedy nullable arm written FIRST reaches the same state the same way.)
State 1 is seen and is not
a loop entry, so `clo_visit` returns dead, one hop short of state 0, whose
redirect would have produced the ACCEPT. Thread 4 (`b`) is emitted instead,
ahead of the ACCEPT reached afterwards, and the DFA over-consumes.

**Diverging family (measured):** `(?:(?:a|b*?)?)*`, `((?:a|b*?)?)*`,
`(?:(a|b*?)?)*`, `(?:(?:a+|b*?)?)*`, `(?:(?:a|b??)?)*`, `(?:(?:a?|b*?)?)*`,
`(?:(?:a|b*?)?)+` (on "aab"/"aabb"), `(?:(?:[a]|[b]*?)?)*`,
`(?:(?:a|c|b*?)?)*`. **BOTH ENGINES** — `^(?:(?:a|b*?)?)*` diverges
identically on ENG_ATTEMPT, which is K1's R2-S1a lesson repeating: do not
scope this to one engine without measuring.
**Does NOT diverge** (each removes one ingredient; these are EMPIRICAL
controls — the mechanism above was traced only on the minimal repro, so do
not read a cause into any single row): `(?:(?:a|b*)?)*` and `(?:(?:a|b?)?)*`
(greedy inner), `(?:(?:b*?|a)?)*` (lazy branch preferred),
`(?:(?:a|b*?)*)*` (inner `*` not `?`), `(?:(?:a|b*?))*` (no `?` wrapper),
`(?:(?:a|b*?)?)` (no outer quantifier), `(?:a(?:b*?)?)*` (concatenation, not
alternation), `(?:(?:a|)?)*` (an empty alternative instead of a lazy
quantifier). Note that unlike K17, an outer `+` does NOT save the shape.

> **CORRECTION 2026-08-15 [R23 S8]: two of those parenthesised causes are
> wrong, and their mirror images are LIVE MISCOMPILES.** The rows above still
> measure as stated — each of those patterns really does answer correctly —
> but the reason given for three of them is ARM ORDER, not the ingredient
> named. The defect does not need laziness. It needs the arm whose exit edge
> lands on the already-seen ε state to be the PREFERRED one, and a GREEDY
> nullable arm achieves that simply by being written FIRST:
>
>     (?:(?:b*|a)?)*        "ba"   pcrec [0,2)  both oracles [0,1)   <- "greedy inner", swapped
>     (?:(?:b?|a)?)*        "ba"   pcrec [0,2)  both oracles [0,1)   <- ditto
>     (?:(?:(?:b|)|a)?)*    "ba"   pcrec [0,2)  both oracles [0,1)   <- an EMPTY arm, no quantifier
>     (?:(?:b?|a)(?:b?|d))* "ba"   pcrec [0,2)  both oracles [0,1)   <- CONCATENATION of two
>                                                                       nullable alternations
>
> So "greedy inner" does not save the shape (arm order did), "an empty
> alternative instead of a lazy quantifier" does not save it (arm order did),
> and "concatenation, not alternation" does not save it either. Both oracles
> agree on all four; the divergence is pcrec's. All four are fixed by the
> design note's recommended repair, which covers this sub-case already — the
> defect here is in this entry's CHARACTERISATION and in the acceptance
> corpus, not in the repair.
>
> **Consequence for the corpus below.** All 15 patterns in the .rxt file are
> the lazy shape and its only two non-lazy entries are CONTROLS, so none of
> the four witnesses above is on file. The rewrite lane's guard corpus owes an
> ARM-ORDER axis: every diverging shape in both orders, greedy and lazy
> nullable arms (`k18_memo_design.md` §1.5 and §5 item 1). They are NOT added
> to `tests/known_fail/` here — the ratchet counts that file, and the rewrite
> lane re-scopes the corpus when it moves it live.
>
> This entry's own warning — "do not read a cause into any single row" — was
> right, and was not enough: the causes were written into the parentheses
> anyway, and a reader building a corpus from them built a lazy-only one.

One of these controls is worth reading before trusting the others: for
`(?:(?:b*?|a)?)*` the closure at the position after "a" fails in EXACTLY the
way traced above — thread `b` ahead of the ACCEPT — and the pattern is
correct anyway, because the preferred lazy branch makes the START state
accept an empty match, so both pcrec and both oracles answer [0,0) and the
broken closure is never consulted. A control passing does not mean the
mechanism is absent there; it means the mechanism is not observable there.

**It is reachable by accident, not just by construction.** The four witnesses
below are what a 38,400-comparison random sweep threw up on its own, before
any shrinking; they are recorded because the shrunk repro above makes the
shape look more contrived than it is. All four measured IDENTICAL on the
pre-K17-fix binary, so they are this defect and not fallout from that fix.
The first three are visibly the `(...?)*` shape; the fourth is listed as
same-SIGNATURE (over-consumes by exactly the trailing byte) rather than
same-mechanism, because only the minimal repro's NFA was traced.

    (?:(?:(?:a+|[a-c]*?)?|(?:a+){2,})?)*   "ab"   [0,2) vs [0,1)
    ((?:(?:a?){1,3}?|.+?)*)+?              "ab"   [0,2) vs [0,1)
    ((?:(?:c{1,3}?|.*?)|(b{1,3}?)+?)?)*    "cba"  [0,2) vs [0,1)
    (?:(?:b+|[^a]??)+?(?:a?|[^a]+)+|b{3})+ "abc"  [0,3) vs [0,2)

**Why the K17 fix cannot reach it, and what a real fix costs.** Both bugs are
the same underlying fact: **`clo_visit`'s `seen` set is a GLOBAL per-closure
memo, but the empty-iteration rule makes a closure's result depend on which
loop iterations are currently OPEN on the walk's own path.** Dedup by NFA
state alone conflates two arrivals that the backtracker would treat
differently. K17 was the sub-case where the conflated state is itself a loop
entry, and there the redirect is a complete repair; K18 is the sub-case where
it is an ordinary ε state on the way to one, and no rule stated at loop
entries can see it. The principled fix is to key the closure memo on
(state, open-loop-set) rather than on state alone — a path-sensitive closure,
with the open set maintained as a properly-nested stack. That is a real
rewrite of `clo_visit` with a real compile-time-blowup risk (the memo must
distinguish contexts without losing the dedup that R2-A4's quadratic fix
bought), which is why it is NOT bundled with K17's one-line change.

**Severity: tier 1, same as K17** — a wrong span from the shipped compiler,
both oracles agreeing against pcrec, capture-independent. It carries the same
consequence K17's entry records for M4: it is a precondition for [M4.6]'s
DFA-prefilter hybrid, which would publish this wrong span with matching-wrong
capture offsets, and M4.5's span(VM) == span(DFA) internal differential is
the net that must catch it.

**Repro on file:** `tests/known_fail/k18_empty_exit_through_seen_eps.rxt`
(165 cases: the eight diverging shapes plus seven over-reach controls that
pass today and must still pass after a fix). Every expectation generated
from python3 `re` and re-measured against libpcre2 10.46 — 165/165 pairs,
both oracles, zero disagreements.

**Scheduled:** ASSIGNED by the manager at R21 close (2026-08-14):
DESIGN-FIRST, before [M4.6] opens — a short design note measuring the
compile-time cost of the (state, open-loop-set) memo (the lane's sketch
of the naive path-local version was exponential on `(?:a*|b*){20}`-class
shapes, so the design must find the bounded formulation or a narrower
sound rule), panel-eyed with whatever review gates M4.6's start, then the
rewrite as its own lane with K17's validation methodology (blast-radius
emitted-source diff + isolation sweep with an injected positive control).
Until then: the known_fail ratchet holds it visible; [M4.5]'s three-way
span differential is the net; [M4.6] does NOT open with K18 unfixed
(same precondition status as K17, R21 review E-1 disposition).

**DESIGN NOTE DELIVERED 2026-08-15: `docs/design/backtracking_vm/k18_memo_design.md`**
(PROPOSED, **AMENDED PER R23** — `docs/dev/reviews/2026-08-15-r23-k18-memo.md`;
the rewrite lane has NOT opened and this entry stays OPEN). It recommends the
(state, open-loop-context) memo this entry sketched, plus an empty-context
fast path, and it settles three things this entry left as expectations:

* **The cost is polynomial, and smaller than the note first reported.** The
  note's original Θ(d⁴) cost law and its 39 s worst case were a PROTOTYPE BUG
  (R23 S16: `clo_visit` restored the open-loop stack's depth but not its
  entries), not a property of the design. Re-measured on the fixed prototype:
  the deepest pattern the parser accepts — 250 nested nullable stars —
  compiles in **0.35 s** against the shipped compiler's 0.004 s, contexts fit
  d²/2 and redirects d³/3, the corpus maximum depth is 4, and aggregate
  inflation is **x1.004 expansions / x0.996 visits**. This entry's "real
  compile-time-blowup risk" is real but small, and **no threshold is proposed
  or needed** — the note's §6 ruling request is WITHDRAWN.
* **The exponential the entry attributes to the naive path-local version is
  CONFIRMED, and it is the absence of the memo, not the path-sensitivity.**
  MEASURED Θ(2ⁿ) on `(?:a*|b*){n}`, out of budget at n=22.
* **This file's 165 cases are NOT a sufficient acceptance criterion.** A
  two-line alternative (an already-seen ordinary ε walked through rather than
  killing the walk) passes all 165 and is still wrong: over a dense
  18,858-pattern sweep it differs from the recommended design on 83 patterns /
  98 cells, and the oracle agrees with the recommended design on 98 of 98.
  Every one is a `{0,2}`-bodied shape — the same conflation happening at a
  SPLIT instead of at an ε, which is a THIRD sub-case of the root fact and is
  not covered by the family recorded above. The rewrite lane owes those 83 a
  guard corpus.
* **A FOURTH sub-case, added by R23 S8: the ingredient is the PREFERRED
  alternation arm, not laziness** — see the correction under this entry's own
  control list. The guard corpus therefore also owes an ARM-ORDER axis, and
  the note's §5 item 1 specifies it.

**FIXED 2026-08-15 (k18-rewrite lane, branch `k18-rewrite`).** `src/ir/dfa.c`:
the epsilon closure is now PATH-SENSITIVE. The memo is keyed on (state,
OPEN-LOOP CONTEXT) and the empty-iteration redirect fires on "this loop is
OPEN on my path" rather than on "this state has been seen somewhere in this
closure" — the design note's prototype A2, unchanged in semantics.

**Mechanism.** A context is an interned chain: ctx 0 is the empty open-loop
stack, every other ctx is (parent ctx, loop-entry state). Taking a loop's BODY
edge opens the loop (interning a child context); a redirect pops the
re-arrived loop AND everything above it by moving to that context's parent.
The memo suppresses a re-arrival only at the same (state, ctx), so the second
arrival at K18's already-seen ε state — which is now in a DIFFERENT context —
survives, reaches the outer loop entry one hop later, and redirects to the
ACCEPT at the priority position the empty iteration earns.

Three properties of the implementation are worth reading before editing it:

* **The empty-context fast path is not optional.** With the stack empty,
  (state, 0) and `state` are the same key, so ctx 0 keeps the pre-K18
  per-state stamp array. Without it a fuzz-found pattern did byte-identical
  work 7x slower, all of it one hash probe replacing one array access 15.7
  million times (note §2a).
* **`clo_walk` has NO recursion.** The design as prototyped descends once per
  CONTEXT rather than once per state, which measures 31,377 C frames at the
  parser's 250-paren nesting cap against the old closure's 253 — ~7 MB of the
  default 8 MB stack, and an outright stack overflow under AddressSanitizer at
  nesting depth 210 (§5 item 12, the one defect R23's own re-measurement
  found). The split's preferred branch now pushes its deferred branch onto an
  explicit LIFO instead, so C-stack depth no longer depends on the pattern.
  `tests/base/k18_deep_nesting.rxt` is the guard, since the rest of the corpus
  tops out at loop-nesting depth 4.
* **The chain is immutable, and that is load-bearing.** The design's hardest
  prototype bug (R23 S3) was a frame restoring the open-loop stack's depth but
  not its ENTRIES, which silently lost redirects — the very defect being
  repaired, reintroduced by the repair. A deferred branch here carries its
  context as one interned int that nothing can rewrite, so the bug is not
  expressible. Both of §3's invariants ship as live `DFA_INVARIANT` aborts:
  the redirect's open loop is the chain top, and no already-open loop is ever
  pushed.

**Guard corpus** (`tests/base/`, moved and grown in the same commit as the fix
— the known-fail ratchet enforces that pairing):

* `k18_empty_exit_through_seen_eps.rxt` — the original 165 acceptance cases,
  moved out of `tests/known_fail/` (26 of which failed before this fix);
* `k18_arm_order.rxt` — 54 patterns / 667 cases, the R23 S8 axis: every
  diverging shape in BOTH alternation orders, greedy as well as lazy nullable
  arms, the empty-alternative and concatenation forms that contain no lazy
  quantifier at all, and nine over-reach controls including K17's own repro;
* `k18_split_shapes.rxt` — 83 patterns / 609 cases, the `{0,2}`-bodied family
  where the conflation happens at a SPLIT rather than an ε. This is the file
  that matters most: the cheap two-line candidate repair passes all 165 of the
  acceptance cases and gets all 98 of these cells wrong;
* `k18_deep_nesting.rxt` — 8 patterns / 24 cases, the resource guard above;
  also the deliberate GROW-PATH test for the three tables the repair adds
  (31,627 contexts against initial capacities of 64 and 256), which neither
  the corpus nor the fuzzer would otherwise drive past their first
  allocation;
* `k18_cost_gates.rxt` — 6 patterns / 29 cases whose point is COMPILE TIME
  rather than spans, riding the harness's own per-invocation pcrec budget:
  the fuzz-found witness that caught the design prototype's 7x
  constant-factor regression on byte-identical work (a `perr` block — every
  binary refuses it on the DFA state cap AFTER building 32,000 states), and
  bounded-repeat × nullable-loop swept in k, the family that runs at
  open-loop depth 1 and would therefore be invisible to any depth-based gate.

1,329 new cases, every expectation generated from python3 `re` AND libpcre2
10.46 with **zero disagreements** (D44's three-way rule). The full `.rxt`
corpus goes **1,704 → 3,198 cases**.

**Non-vacuity, per file, measured by running the PRE-FIX compiler against the
new corpus** — a guard corpus its own bug passes is a control that could not
have failed:

| file | cases | pre-fix failures | post-fix |
|---|---|---|---|
| `k18_empty_exit_through_seen_eps.rxt` | 165 | 26 | 0 |
| `k18_arm_order.rxt` | 667 | **62** | 0 |
| `k18_split_shapes.rxt` | 609 | **63** | 0 |
| `k18_deep_nesting.rxt` | 24 | 0 | 0 |
| `k18_cost_gates.rxt` | 29 | 0 | 0 |

The last two files are the deliberate exceptions and are marked as such: they
guard RESOURCE classes, so their failure modes are a stack overflow under
`make asan` and a blown compile budget, not a wrong span. They are
sabotage-validated in those directions instead — the design's own prototype,
built with the identical asan flags, dies with `stack-overflow` at nesting
depth 210 and 250 where the shipped repair compiles both (0.84 s at 250 under
asan), and the same prototype takes 13.5 s on the cost file's `perr` witness
against the shipped 0.62 s.

The K18 fuzz TRAP TEMPLATES (`tests/fuzz/fuzz.py`, nine rows beside K17's
six) are validated the same way and in the direction that matters:
exhaustively expanded they give 64 distinct patterns / 543 cells, **56
divergences against the pre-fix compiler and 0 against the fixed one**. Both
fuzzer seeds run to completion on the fixed compiler with 0 content
divergences, 0 accept/reject divergences and **0 pcrec compile timeouts of
400 patterns each** — a compile that never finishes is invisible to a
differential that compares answers, so the budget is reported as a count.

**Validation.** Emitted-source blast radius against the pre-fix compiler:
**622 corpus patterns, 555 accepted by both, 547 byte-identical, 8 differing,
0 accepted by only one — and the 8 are exactly the eight K18 shapes**, which
is the design note's §4.2 prediction reproduced pattern for pattern. Over the
lane's dense 18,858-pattern shape space: 18,609 identical, **249 differing**.
Changed-cell direction against python3 `re`, both sweeps: **251 changed cells,
251 old-wrong → new-right, 0 regressed, 0 both-wrong** (226 on the shape
space, reproducing §4.3 digit for digit; 25 on the eight corpus patterns).
Full `make test` green with the corpus grown by 1,494 cases (the 1,329 new
plus the 165 activated); `make strict`,
`make ubsan`, `make asan` (the deep-nesting case included), `make lint`,
`make bench`, `make mech` green; the trie-identity gate run explicitly, since
a path-sensitive closure over an epsilon graph the M2.8 trie CHANGES is
exactly what that gate's erasure argument was not written for.

**What this does NOT close.** The class is K1/K17/K18's shared root fact, and
this repair addresses that fact rather than a shape — but the same sentence
was written about K17. The honest statement is narrower: the closure now
computes the empty-iteration rule as stated, the three known sub-cases (arrival
AT a loop entry, arrival THROUGH a seen ε state, conflation at a SPLIT) are
one mechanism, and the corpus above covers all three in both arm orders.

---

## K19 — FIXED 2026-08-15, found 2026-08-15 (D45's own ruling; the battery that pegged cc1 for 100+ minutes)

**A shipped compiler defect in [M4.5b]'s VM emitter: a bounded repeat over a
choice-bearing body emits megabytes of C that no cap stopped, and gcc's
compile time on that shape is superlinear.**

Not a miscompile — the emitted matcher is CORRECT. The defect is
DISPROPORTION between what the author writes and what the compiler emits, and
its consequence is a build that never finishes.

**Repro** (before the fix):

    $ build/pcrec -p rx -o /tmp/o.c '((a)|b){0,4000}c'   # 16 characters
    $ wc -l /tmp/o.c
    113545 /tmp/o.c                                       # 3.5 MB
    $ gcc -O2 -c /tmp/o.c                                 # minutes
    $ gcc -O1 -fsanitize=undefined -c /tmp/o.c            # 100+ minutes

`PCREC_MAX_VM_NODES` did not stop it: it refused `(a|b){0,65535}` and let this
through, which is what D45's consequence 1 records as the gap.

**Why the emitted size is linear in a number written in three characters:**
engine_m4.md §3.3's ruled reading is that a bounded repeat REPLICATES its body
(PCRE2's own semantics — each copy is an independent opportunity to match), so
`{0,N}` over a body containing an alternation costs N copies of that body's
code.

**Why gcc goes superlinear on it**, measured (project box, 2026-08-15; the full
curves are in docs/testing.md's battery section): the cost tracks the number of
ADDRESS-TAKEN LABELS, not the label count. At the same size, `(a×2000)b` emits
2004 labels with ZERO address-taken labels and compiles in 2.70 s at -O2, while
`((a)|b){0,200}c`'s 2003 labels with 400 address-taken labels take 11.21 s.
Each `&&label` becomes a potential successor of the VM's single `goto *`, so the
indirect edge's fan-out is what gcc's dataflow goes superlinear in. It is R1
A-3's computed-goto cliff, reached from the VM side — which REFUTES
engine_m4.md §2.1 and §13's P-6 ("the VM should therefore never approach" it)
and answers §12's ASK-7 unbidden.

**Fixed** by `PCREC_MAX_VM_REPEAT_COPIES = 64` (src/core/limits.h), checked in
the pre-pass BEFORE emission, with a diagnostic that names the replication
count, the limit, and the two ways out. The number is measured: at 64 copies
the worst allowed artifact costs 1.40 s at -O2 (28% of D45's 5 s plain budget)
and 2.30 s under UBSan; 128 copies would sit at 92% of the plain budget.

The cap is on REPLICATION rather than total size on purpose. A first draft
capped total resume points and refused a 200-branch capture-bearing keyword
alternation, which is entirely healthy — its size is proportionate to the
pattern. Sabotage S44.

**Residual, open and recorded**: a very long capture-bearing LITERAL still
emits a large artifact with zero resume points (20,000 characters → 2.3 MB,
>180 s at both -O1 and -O2), bounded only by `PCREC_MAX_VM_NODES` at 131,072 —
far above what the compile budget absorbs. That shape is proportionate to the
pattern, so the replication cap correctly does not see it, and D45's harness
wrapper now catches it loudly instead of hanging. Lowering the node cap would
refuse patterns that work today and is a ruling, not a fix.

---

## K20 — FIXED 2026-08-15, found 2026-08-15 (while probing K19's boundary)

**A shipped CRASH in [M4.5b]'s VM emitter: unbounded C recursion on the AST
spine, SIGSEGV on the default path with no special flag.**

    $ build/pcrec -p rx -o /tmp/o.c "($(python3 -c "print('a'*20000)"))"
    Segmentation fault (core dumped)          # rc 139, empty stderr

The threshold tracks `ulimit -s` — 8 MB crashes at ~20,000 characters, 2 MB at
~6,000, 64 MB survives — which is what identifies it as stack exhaustion
rather than anything subtler. Capture-bearing patterns only (the VM path);
larger sizes were masked on the default path because the DFA state cap fires
first, but `--engine=vm` crashed at every size above the threshold.

**Root cause**: three pre-pass functions added at [M4.5b] — `vm_nullable`,
`vm_count_slots` and `vm_cost` — recursed on `A_CAT`/`A_ALT` children, so a
left-leaning spine of N elements recursed N deep.

**This is DD-10 / D10 / R1 R-2's bug class for the THIRD time.** `src/ir/nfa.c`
flattens its `A_CAT`/`A_ALT` spines iteratively for exactly this reason and
says so in a comment; `vm_emit` (the emitter proper) was written to match; the
three helper functions beside it were not, and nothing in the tree could see
the difference because no test compiles a 20,000-character pattern.

**Fixed** by flattening all three iteratively, matching nfa.c. Verified at a
1 MB stack: a 100,000-character capture-bearing literal now compiles, where
8 MB previously failed at 20,000 — the recursion is gone, not merely deeper.

**The lesson worth keeping** is not "flatten spines" — the tree already knew
that — it is that the rule was recorded against ONE function rather than
against the AST shape, so the next three functions to walk the same shape
inherited nothing. Any new walk over `A_CAT`/`A_ALT` needs the same treatment,
and `vm_nullable` now carries the comment that says so.

## K21 — FIXED 2026-08-15 (found same day, R23 semantics critic S15; triaged by a follow-up read-only probe)

**The `--emit-main` convenience `main()` treats `<prefix>_search`'s
three-valued return as a boolean, so VM step/frame-budget exhaustion
(RX_ERR_STEPS/RX_ERR_FRAMES, both negative and both C-truthy) is reported
as a successful match with UNINITIALIZED capture-span output.**

**Repro:**

    pattern: (?:(?:(?:(c??){0,4}?(?:d{0,2}?a{0,2}){1,2}){0,3})+.(?:(d{0,2}){2,3}((?:[a-c]{1,2}?|b*?){1,2})?){0,2})*
    subject: "" (this pattern exhausts the step budget on every subject tried,
                 up to length 3)
    the --emit-main binary prints: match 32768 140721206985752  (varies run to run)
    correct behaviour: rx_search returns RX_ERR_STEPS (-2); there is no match
                       to report

Minimal ingredient: any pattern whose VM-emitted `rx_search` exhausts
`RX_STEP_BUDGET`/`RX_BT_FRAMES` on the tested subject. Two more witnesses
(R23 appendix, S15; probe findings) show the same mechanism producing
small plausible-looking wrong numbers instead of obvious garbage — zeroed
stack bytes printed as `match 0 0` — which makes this bug easy to mistake
for a semantic miscompile. Do not triage a "plausible but wrong span from
an emit-main binary" as a priority/closure bug without first ruling out
RX_ERR_STEPS/FRAMES by checking the raw `rx_search` return code (the probe
itself chased that false lead partway).

**Mechanism.** `pcrec_emit_main` (src/gen/emit_dfa.c:993, shared by both
emitters): `if (%s(...caps)) { printf("match ...", caps[0][0], caps[0][1]);`.
The search's give-up path returns the negative sentinel BEFORE calling
`rx_caps_out`, so `main()`'s stack `caps` array is never written; C
truthiness makes -2/-3 take the match branch and print uninitialized
memory. `tests/fuzz/fuzz_driver.c:130-133` already discriminates the
sentinels correctly (the fuzzfix arc's fix) — `pcrec_emit_main` is a
separate call site that arc did not touch. DFA-only artifacts never return
the sentinels, so the bug is VM-artifact-only.

**Severity.** Not a wrong match from the engine — `rx_search` itself
returns the correct sentinel — but the CLI-facing convenience `main()`
fabricates match data when the honest answer is "budget exhausted", which
is worse than silence (D26 tier-1-adjacent).

**Fix direction.** Branch three ways in `pcrec_emit_main` (rc==1 match,
rc==0 nomatch, rc<0 a distinct give-up line + distinct exit code),
matching fuzz_driver.c; plus a test that forces a budget exhaustion under
--emit-main and pins the three-way stdout. Scheduled: immediate small
lane (2026-08-15, R23 close), not deferred.

**Fix landed 2026-08-15.** `pcrec_emit_main` (src/gen/emit_dfa.c) now
captures `rc = %s(...)` and branches on the VALUE: `rc == 1` prints
`match START END` and exits 0 (unchanged), `rc == 0` prints `nomatch` and
exits 1 (unchanged), and `rc < 0` prints a one-word honest give-up line —
`steps` or `frames`, distinguishing which sentinel fired, via the
`%s_ERR_STEPS`/`%s_ERR_FRAMES` macros the same emitted file already
defines — and exits 3, a code that collides with neither match/nomatch
(0/1) nor this same `main()`'s own usage-error exit (2). The wording
mirrors `tests/fuzz/fuzz_driver.c`'s existing `"steps"`/`"frames"` tone
(D26: the exact word is ours to choose; kept short, stable, and
consistent with the driver that already got this right).

Pinned by `tests/cli/run_cli_tests.sh` case15: two small, reliable
witnesses driven to their own limit exactly the way
`tests/vm/run_vm_tests.sh` §4/§4.5 already do — `(a*)*b` under
`--engine=vm --step-budget=50` (step budget) and `((a)|b)*c` under
`--engine=vm --backtrack-frames=4` (frame capacity) — each asserting the
exact stdout line and exit code 3, PLUS the non-firing controls (the same
two patterns under an ample budget/capacity still print an honest
`match START END`), so a give-up path that fired unconditionally could
not pass silently. Verified FAILING against the pre-fix emitter first
(4 of case15's 10 assertions fail — exactly the give-up-path ones; the
match/nomatch and control assertions stay green either way), then
verified green again after restoring the fix. No consumer of the old
two-line `match `/`nomatch` --emit-main contract was found scanning
tests/, scripts/, docs/ for a parser that would choke on the new third
line — the existing green tests never reached the give-up path before
this fix.

**Class closure (2026-08-15, same lane, on review request; 4 of 4
fixed).** K21 is one instance of a recorded SHAPE — `if (rx_search(...))`,
testing a three-valued return as a boolean, so a negative give-up
sentinel takes the match branch under C truthiness — not a one-off in
`pcrec_emit_main` alone. Per the K20 lesson (record against the shape,
not the site), the other known readers of `rx_search`'s return were
surveyed:

- `tests/fuzz/fuzz_driver.c` — already correct (the fuzzfix arc,
  `c225a9f`/`7e27c19`): discriminates `found == 1`/`== 0`/
  `RX_ERR_STEPS`/`RX_ERR_FRAMES` explicitly.
- `tests/harness/driver.c` — HAD the bug (`if (found) { ...caps... }`),
  now FIXED in this same lane: discriminates explicitly, prints
  `steps`/`frames` and exits 3 on a give-up (matching
  `pcrec_emit_main`'s exit-code choice for cross-site consistency), and
  `tests/harness/run.sh`'s per-case loop gained an explicit `trc -eq 3`
  branch treating it as a HARD harness-level failure, the same shape as
  its existing timeout/crash branches — never compared against a
  `match`/`nomatch` expectation. Verified live: the pre-fix driver
  against a `--engine=vm --step-budget=50` artifact printed a fabricated
  `match` line with garbage capture spans; the fixed driver correctly
  prints `steps` and exits 3 on the identical artifact/subject.
  Dormant over the base .rxt corpus (no `flags`/`features` directive can
  select `--engine=vm` or a tiny budget), so no .rxt test was added — see
  the driver's own comment and docs/testing.md's driver-protocol section.
- `tests/registry/pc4_driver.c` — HAD the bug too
  (`if (rx_search(s, len, 0, caps))`), independently of the `89ccd89`
  "sibling" fix in the fuzzfix arc, which fixed a DIFFERENT bug in this
  same file (the `caps[RX_NCAPS][2]` stack-array sizing hazard, since this
  driver is compiled once against a throwaway pattern and reused across
  the PC-4 sweep) — `89ccd89` never touched the truthiness check, so this
  file was genuinely still open when it was first flagged here 2026-08-15.
  **NOW FIXED, same day, same lane.** pc4_driver.c is a DIFFERENTIAL
  driver, not a match/nomatch-only one, so the fix follows a different
  shape from the other three: `pc4_check.c` (the libpcre2 side) already
  had a bucket for a NON-comparable outcome — `mlimits`, libpcre2's own
  match-time give-up, counted separately, excluded from `cells`, never
  compared as a verdict, asserted zero. pc4_driver.c now discriminates
  `found == 1`/`== 0`/otherwise explicitly and prints `giveup steps`/
  `giveup frames` for that subject instead of a fabricated verdict;
  `pc4_check.c` gained the symmetric `pcrec_giveups` bucket, checked
  BEFORE the match/nomatch comparison so a give-up can never enter it as
  a fabricated match, and asserted zero alongside `mlimits`. Verified two
  ways: (1) directly — PC-4's real 271-subject set has nothing long
  enough to burn a tiny step/frame budget, so a scratch driver using the
  identical discrimination logic against a `--engine=vm --step-budget=50`/
  `--backtrack-frames=4` artifact was run standalone, correctly printing
  `giveup steps`/`giveup frames`; (2) `pc4_check.c`'s new branch verified
  in the FAILING direction by splicing one synthetic `giveup steps` line
  into a real `\d` sweep's results file — `cells` dropped by exactly 1,
  `pcrec_giveups` fired naming the count, and no spurious match/nomatch
  disagreement appeared for that cell. The real `run_pc4.sh` sweep is
  unaffected (still dormant: DFA-only pattern space) — unchanged
  273/232/41/62,872/0 populations. See tests/registry/CLAUDE.md for the
  full account.

## K22 — OPEN, found 2026-08-16 (possessify lane, while probing pass compile-time on large bodies)

Nested bounded repeats HANG THE COMPILER with no diagnostic — but ONLY
under `--engine=vm`. `vm_count_slots` (src/gen/emit_vm.c) walks the
replicated copy tree, so nesting depth d costs Θ(2^d) work BEFORE
`PCREC_MAX_VM_NODES` can fire; on the DEFAULT path the NFA 131072-state
cap refuses every such pattern instantly (0.11 s) and is an ACCIDENTAL
guard — `--engine=vm` skips building the NFA/DFA pair entirely (R21
E-6's prefilter-off behavior), so nothing bounds the walk.

Minimal repro (exact patterns + timing sweep + reproduce-loop:
docs/design/possessify_impl/k22_repro.txt; verified on main 949f867
with zero possessify symbols AND by the manager's own run at merge):
a `(?:...){0,2}` tower at depth 15 (140 chars) compiles in 0.32 s;
depth 20–30 refuses cleanly but increasingly slowly (11.82 s at depth
30 — the REFUSAL itself is already exponential); depth ≥35 hangs >30 s
with no diagnostic. Not adversary-tier only in theory: a 365-character
pattern is user-writable.

Tier: robustness (D22) — a pathological pattern must fail honestly,
never hang. The harness is protected (D45 bounds pcrec's own invocation
at 20 s in-suite); an end user on `--engine=vm` is not.

Fix direction, two halves: (1) the REAL fix is [ENG-BREP]'s counter-K
step, which eliminates replication for exactly these shapes (the copy
tree stops existing); (2) the interim guard is a cheap PRODUCT check —
multiply the nesting-path copy counts BEFORE walking (the exact
known-risk interaction eng_brep_design.md §7 names: "replication
factors MULTIPLY and v.maxcopies records only the max") and refuse
above a bound with a D26-tier diagnostic. Scheduled: with [ENG-BREP]'s
counter-K step, or as a small standalone guard lane if that step is
far. Related: the step-budget blind spot recorded in the [ENG-BREP]
plan row (same lane, same session) is the RUNTIME sibling of this
COMPILE-TIME gap — both are "possessification/replication moved work
where an existing budget cannot see it". (That sibling's fix of record
has since MOVED, 2026-08-17: the E-5-shaped entry charge was refuted by
the counter-K lane's measurement — R25 §7.2 — and the ruled fix is the
counter-K design note §7.4's forward-work meter under F-2 settlement 4,
its own bound/field/error code; decisions.md D47 SECOND ADDENDUM.)

**INTERIM GUARD LANDED 2026-08-16 (rung-select lane); the entry stays
OPEN because half (1) is still owed.** `vm_count_slots` now carries a
running PRODUCT of the replication factors down the nesting path and
refuses above `PCREC_MAX_VM_REPLICATION_PRODUCT` (src/core/limits.h)
BEFORE it recurses. The bound is `PCREC_MAX_VM_NODES`'s own value, and
that identity is the guard's whole safety argument rather than a number
to tune: every replicated copy costs at least one `vm_charge`, so the
product is a LOWER BOUND on the emitted node count and the guard can only
move a refusal EARLIER, never widen one. MEASURED (committed and
re-runnable: `docs/design/rungselect_impl/k22_sweep.sh`, outputs
`k22_sweep_{before,after}.txt`) — depth 15 compiles before and after;
depth 30 goes 11.82 s → 0.12 s; depth 35 and 40 go from HANG >30 s to
0.12 s. Depth 18 did not move and refuses through the NODE cap in 0.72 s
both times, because the tower's innermost `(?:a){0,2}` takes the cursor
rung and replicates nothing, so a depth-*d* tower's product is 2^(d−1)
and 18's sits exactly at the limit rather than over it. Pinned by
`tests/vm/run_vm_tests.sh`, where `timeout 5` IS the assertion (a plain
exit-code check would have passed on the defect, since depth 30 already
"refused" before the guard) and a depth-15 positive control leads,
because a guard that refuses everything also makes the hang go away.
The REAL fix, half (1), is unchanged and still owed: [ENG-BREP]'s
counter-K step, which stops the copy tree from existing for these shapes.
The reverse-deterministic rung landed the same day does NOT discharge it —
it declines nested quantifiers by scope bound (single-level only), so a
`{0,2}` tower still replicates.

## K23 — FIXED 2026-08-17, found 2026-08-16 (D27 blinded quantifier corpus): exact-minimum ambiguous-decomposition boundary exhausts the step budget on a 100-byte ordinary input

`(a{10,20}){10,50}` against `'a' * 100` — exactly the minimum total, the
ONLY valid decomposition (10 outer x inner minimum 10; 11 outer would need
110 bytes) — makes the compiled VM matcher return `RX_ERR_STEPS` against
the default 1,000,000-step budget instead of the match. python `re` (the
oracle) answers instantly: span (0,100), group 1 (90,100). Reproduced by
the manager at merge on HEAD's build (exit 3, "steps"). The boundary is
NARROW: 99 bytes reports nomatch in <1 ms (min-total check fails fast);
150+ bytes matches instantly (greedy satisfies an unambiguous
decomposition). The give-up itself is DESIGNED behavior (DD-2/D22:
honest RX_ERR_STEPS, not a hang or wrong answer) — the issue is the
search-space explosion that makes a 100-byte non-adversarial input hit it.

D27 author's characterization (probed black-box, recorded so the fix lane
does not re-derive it): inner-range WIDTH and total interact — `(a{10,12}){10,50}`
(width 2) at 100 matches instantly; `(a{10,15}){10,40}` (width 5) at 100
exhausts; reducing the outer max alone (`{10,30}` vs `{10,50}`) does NOT
avoid it, so it is not simply proportional to the outer ceiling.

NOT fixed by counter-K (choice points are identical across all K by
design — the emission strategy changes size, not the decomposition
space). Candidate mechanisms live with the OPT waves (memoization /
decomposition pruning) or [M4.6]'s engine-selection work; owning
milestone [M4.6] until a better owner exists. Regression:
`tests/known_fail/d27_nested_min_boundary.rxt` (ratchet-watched); the
99/500/1000-byte siblings stay live in `tests/base/d27_nesting.rxt`.

**K23 CLOSED 2026-08-17 ([M4.6d], the mrl lane).** THE FIX IS
MINIMUM-REMAINING-LENGTH (MRL) PRUNING, adopted by D51 ruling 1 on the
twice-panel-verified design note (`docs/design/backtracking_vm/k23_impl/k23_design.md`; the
build outcome is that note's §14). At every point where the emitted VM commits
to a subject position it now knows a compile-time lower bound on the bytes any
accepting continuation must still consume, and a position with fewer bytes
left is cut before a choice point is pushed for it. On the exemplar the search
goes from **10.6 M steps (`RX_ERR_STEPS`) to ≤1**, with the capture vector
identical to python's and to the unpruned build's; `((a{2,4}){5,10}){5,20}` at
50 bytes goes from 11,906,349,370 steps to ≤1. The bound is the same variable
the explosion is: it BITES at slack 0, where the tree is worst, and is vacuous
where slack is large.

Soundness is PREFERENCE-BLIND and that is why it is a fix rather than a
heuristic: `minrest` bounds whether an accepting continuation EXISTS, which is
a property of the LANGUAGE and therefore order-invariant, so a subtree it
deletes contained no leaf any preference order could have selected. Validated
as a pcrec-vs-pcrec differential against `-fno-length-prune`
(`tests/mrl/run_mrldiff.sh`): **202,458 cells, 0 divergences**, across strides
1-3, subject lengths on and off the iteration lattice, all four greedy/lazy
combinations, and BOTH ceiling forms.

**Three things in this entry's own text are corrected rather than rewritten,
because the design note measured them:**

- "python `re` answers instantly" is true of the exemplar and false of its
  mechanism. Python explores the SAME tree — its measured times track the
  closed form's node counts within 5% over four size steps — and takes 2.8 s
  one size up, 31 s two up and 370 s three up. pcrec's honest refusal was the
  better behaviour by D22's own bar; K23's justification is "answer a question
  we can answer cheaply", not "catch up to python".
- "The boundary is NARROW" is right about the number and wrong about the
  variable: it is narrow in SLACK (`n − p·m`), not in `n`, and the decay from
  the peak is geometric over ~50 bytes rather than a cliff (8.0 M steps still
  at 5 bytes of slack).
- The stated class is WIDER than the live one. An exact-count inner
  (`(a{6,6}){3,17}`) is possessified today, the outer takes the fixed-stride
  cursor rung, and the shape costs 0 steps at every length — so K23's live
  population was inner width ≥ 1, and the [ENG-BREP] ladder had already
  disposed of the width-0 edge before this fix existed.

The ratchet's resident moved to `tests/base/d27_nested_min_boundary.rxt` in
the same change, which is what the ratchet exists to force. The **D27 corpus of
record** for the ambiguous-decomposition region is
`tests/base/d27_k23_ambiguous_decomposition.rxt`, authored blinded in the
`d27k23` cell; `tests/mrl/` is the implementation lane's own test directory
and deliberately does not duplicate that region. The episode worth keeping:
the owed `(a{1,3}){65}` family FAILED the build lane's first implementation
and located a real gap on the counter rung (one body copy serves every trip,
so the compile-time follow-min tops out at `K + residue`, 9 where the truth is
65). The differential agreed, the structural checks agreed and the
step-collapse acceptance cell agreed, because all three were derived from the
same model the bug was in — which is why the mechanism now has an acceptance
cell of its own (`tests/mrl/run_mrl_tests.sh` §1b) rather than resting on a
corpus this lane does not own.
D51 ruling 3's step-budget move (10^6 → 5×10^8) lands with this change and
NOT before, so the test that flips says what it means: the defect is fixed,
not outspent.

**K22 CLOSED 2026-08-16 (F-1 ruling, decisions.md D47 ADDENDUM,
twenty-seventh session).** The two halves resolve separately: the HANG
half was fixed by the interim product guard above (landed with
rung-select, pinned in tests/vm/run_vm_tests.sh — refusal in 0.12 s at
every depth). The "these shapes should COMPILE" half is NOT a bug under
the ruling: Frank ruled strict eng_brep_design.md §4.5 (K is one
per-artifact constant in v1, no per-quantifier variation), so the
small-count tower family's ruled behavior IS the guard's fast honest
refusal (D22's bar), and compiling them is re-homed as the charter of
plan row [ENG-CLAMP] (deferred; carries the counterk lane's respecified
bottom-up-product algorithm and clamp_arith.py probe as its seed). The
prior sentence in this entry claiming counter-K "stops the copy tree
from existing for these shapes" was REFUTED by the counter-K lane's own
analysis regardless of the ruling (R25 E1: at K=8 every tower count
sits below K and replicates; only a per-quantifier downshift reaches
them) — the record is corrected here rather than rewritten above.

## K24 — pattern-specific DFA throughput regression on the alternation-trie shape, ~1.3x below its D12 floor (found 2026-08-17, [M4.6b] bench lane, during the case (c)/(i) engine-drift investigation)

`(alpha|beta|gamma|delta|epsilon)` compiled `--no-captures` (ENGM_DFA,
verified by the new per-case engine assertion) measures 294.381/304.309
MB/s on two independent quiet-box confirms against its 388.615 MB/s
floors.tsv reference (captured 2026-08-09, reconfirmed ~385-390 on
2026-08-11 runs) — reproducibly ~1.3x slow, with a 1.13-1.16x spread
where this case's history is 1.02-1.06x. NOT the engine-selection drift
(that was cases (c)/(i) silently routing to the VM hybrid under D42.1's
captures-default, fixed 2026-08-17 by pinning + per-case engine
assertions — see tests/bench/compare/CLAUDE.md's finding writeup): this
residual reproduces WITH the pin confirmed stamping ENGM_DFA. Every
other DFA case in the same full-grid run matched or beat its floor, so
it is pattern-specific — the multi-branch keyword-alternation shape is
the M2.8 trie's home turf, and the landing window (2026-08-11 →
2026-08-17: K18's path-sensitive closure rewrite of src/ir/dfa.c is the
prime suspect by file; possessify/revdet/counter-K touch only the VM
emitter) brackets the bisect. REPRODUCER: `CASES=c` via
tests/bench/compare/compare.sh on a quiet box (load-check per its
conventions); the floor row is DELIBERATELY LEFT at 388.615 so gate.sh
reports (c) RED as the live flag until this closes.

**ROOT CAUSE FOUND 2026-08-17 (k24bisect lane, merged cb6c708 —
full evidence docs/design/backtracking_vm/k24bisect_impl/k24_bisect_note.md):** first
bad = 1dbb6ce, the [M4.4] API break — NOT K18 (exonerated: the emitted
DFA for this pattern is byte-identical from 1dbb6ce to HEAD). The
mechanism is COMPILER LAYOUT, not our algorithm: adding
rx_match/rx_match_caps as same-TU callers of rx_search triggers gcc
-O2's PARTIAL-INLINING pass to split rx_search into a trampoline +
rx_search.part.0 carrying the scan loop; the loop's instructions are
identical before/after, but the split placement is layout-sensitive.
CAUSALLY PROVEN: same gen.c, same driver, -fno-partial-inlining alone
recovers 389.6-391.8 from 288.6-293.8 (pinned, 10 trials, <1% spread);
nm confirms the .part symbol vanishes. Corollary symptom: once split,
the SAME binary measures 287-397 UNPINNED — bench floors must pin
(probe + compare conventions carry this). FIX IS A DESIGN CALL, open:
keep rx_search monolithic (attribute lever on the wrappers or the
entry, e.g. noipa on the cold wrappers), control hot/cold layout, or
accept + re-floor; AND the same-TU-wrapper shape exists in EVERY VM
artifact too (match/match_caps call search), so the fix lane must
audit whether the VM hot path is also being split. Owner: [M4.6]
close-out (a RED D12 floor is M4.6's business). Correctness is
unaffected (the .rxt corpus and the trie's output-preserving
differential are green) — this is a D12/D18 throughput regression, not
a miscompile. Owner: manager triage; bisect queued. Found because
[M4.6b] added a NEW floor-gated case and re-ran the whole matrix —
compare/'s floors are in no battery leg (now marked ages-freely, with
the engine assertions as the cheap in-run tripwire).

**K24 CLOSED 2026-08-17 (k24fix lane).** THE FIX IS ONE ATTRIBUTE IN THE
EMITTED TEXT: `__attribute__((noclone))` on `<prefix>_search`, emitted by
`emit_search_head` in src/gen/emit_dfa.c — the ONE site that serves both the
DFA artifact's exported entry and the VM hybrid's `static` prefilter, so both
engines' DFA scan code is covered by a single emission point. It has to live
in the emitted artifact rather than in pcrec's own build: pcrec cannot dictate
its users' CFLAGS, and `-fno-partial-inlining` (the bisect's causal control)
is a flag only the artifact's compiler-invoker can pass. `noclone` forbids
exactly the one thing gcc's partial-inlining pass needs — duplicating the
function body — and the resulting assembly is **byte-identical** to the same
source built `-O2 -fno-partial-inlining`, which is the strongest available
statement that the lever reproduces the control and changes nothing else.

VERIFICATION (the number recovered; the floor was NOT touched). `floors.tsv`
case (c) stays at 388.615/0.900, and a full 10-case `gate.sh` run measures
**391.063 MB/s at spread 1.02x** — back above the floor, and back to this
case's *historical* 1.02x-1.06x tightness rather than the 1.13x-1.16x the
split produced. Head-to-head selection evidence, all on compare.sh's own
build line (`gcc -O2 -std=gnu11 -Wall -Wextra -Werror` + `eng_pcrec.c`),
`taskset -c 2`, 10 trials, medians, quiet box (load5 0.19-0.26):

| lever | median MB/s | `.part` clone still in `nm`? |
|---|---|---|
| none (the K24 state) | 293.500 | SPLIT |
| `-fno-partial-inlining` (bisect's control) | 391.646 | mono |
| `noipa` on the two cold WRAPPERS | 292.721 | SPLIT — **no effect** |
| `noinline` on the two cold WRAPPERS | 295.315 | SPLIT — **no effect** |
| `cold` on the wrappers | 397.076 | SPLIT — recovers by luck |
| `hot` on `<prefix>_search` | 397.589 | SPLIT — recovers by luck |
| `hot` on search + `cold` on wrappers | 288.745 | SPLIT — **WORSE than nothing** |
| **`noclone` on `<prefix>_search` (CHOSEN)** | **391.061** | **mono** |
| `optimize("no-partial-inlining")` on search | 390.873 | mono |
| `noipa` on `<prefix>_search` | 390.786 | mono |

Three findings in that table are worth more than the choice it settles:

1. **THE OBVIOUS FIX DOES NOT WORK, and the reason corrects this entry's own
   root-cause wording.** Marking the two cold wrappers `noipa`/`noinline`
   leaves the split standing and the throughput at ~293. The entry above says
   the wrappers "trigger" the split, which reads as though the split were a
   decision about those callers; it is not. gcc's `pass_split_functions` runs
   on the CALLEE and does not consult its callers' attributes, so severing IPA
   at the call site cannot un-split the callee. The wrappers' ARRIVAL is still
   what dated the regression to 1dbb6ce (the bisect stands), but the denial
   has to be spelled at `<prefix>_search` itself.
2. **LAYOUT STEERING IS NOT A FIX.** `hot` on the search entry, or `cold` on
   the wrappers, each recover the number (397) while leaving the split in
   place — and the two TOGETHER measure 288.745, worse than doing nothing.
   That is the mechanism refusing to be steered: the cost is placement in one
   particular link, and a stranger's link is not this one. Any future reader
   tempted to swap the attribute for a hot/cold pair should read that row
   first.
3. `optimize("no-partial-inlining")` and `noipa` on the entry both work.
   `noclone` was chosen over them as the smallest denial that is about the
   mechanism: the `optimize` attribute replaces the function's whole
   optimization environment to fix one pass, and `noipa` would additionally
   forbid the VM hybrid's inlining of this same emitter's `static` prefilter
   into `<prefix>_search` — an inline gcc performs today (verified: `nm` shows
   no `<prefix>_prefilter` symbol in a VM artifact, before or after this fix,
   because it is fully inlined; `noclone` does not disturb that).

Portability, with measured and read kept apart: gcc 15.2.0 (the box's
compiler) ACCEPTS `noclone` under `-Wattributes -Werror` with no
ignored-attribute diagnostic — checked rather than assumed, because an
attribute gcc merely ignored would make this fix a no-op that still looked
landed. GCC's manual has documented it since 4.5 (read, not measured), and it
sits inside the gcc-dialect mandate the emitter already lives under (computed
goto, `__builtin_expect`). There is no clang on the box, so clang's treatment
is UNMEASURED and recorded as such rather than assumed either way.

**THE VM-ARTIFACT AUDIT (the charter's second half): the VM hot path is NOT
being split, and the brief's premise for why it might be is wrong.** VM
artifacts do NOT have the match/match_caps → search wrapper shape: emit_vm.c's
`<prefix>_match` and `<prefix>_match_caps` call the `static`
`<prefix>_match_impl` DIRECTLY, and `<prefix>_search` calls it too — so the VM's
`search` has zero in-TU callers and is not a wrapper target at all. Measured
across a 25-pattern sweep (14 DFA, 11 VM), compiled with the bench build line
and audited with `nm` for every `.part`/`.constprop`/`.isra` clone:

- BEFORE the fix: **13 of 14 DFA artifacts carried `rx_search.part.0`** — the
  split was never specific to case (c)'s pattern; only its measured COST was.
  **0 of 11 VM artifacts carried any clone.**
- AFTER the fix: **zero clones anywhere**, both engines.
- The one DFA artifact that was never split is `^abc`, and the reason is the
  same structural one that protects the VM: it is the ENG_ATTEMPT
  computed-goto engine (5 `goto *` sites). gcc cannot outline a function whose
  labels are address-taken — they bind to one function — so a computed-goto
  matcher is unsplittable by construction. The VM's hot loop is exactly that
  shape (engine_m4.md §2.7: one function per pattern, one indirect jump at the
  fail label), which is WHY the VM was never at risk. That is a property of
  the VM's design, not luck, but it is also not a property anything checks, so
  it is recorded here rather than relied on silently.
- The attribute nonetheless rides the VM's `static` prefilter, since that is
  the same `emit_search_head` output and the same split-eligible table-driven
  shape. Measured neutral on the capture-bearing hybrid case (j): 150.237 MB/s
  before, 150.433 after (floor 150.369, spread ≤1.01x either way).

Measurement archive: docs/design/backtracking_vm/k24bisect_impl/k24_fix_note.md (this lane's
head-to-head, the sweep tables and the reproduction recipe), alongside the
bisect lane's k24_bisect_note.md that the fix answers.

## K25 — FIXED at [DFA-MIN-FAST] B2 (lane minbuild, 2026-12-01), found 2026-08-18 ([M4.7b], while pinning K7's resource bounds)

**FIXED.** `pcrec_minimize_dfa` now runs on the n log n partition-refinement
primitive (`src/ir/partition.c`, [VL08]/[Val12]; docs/design/dfa_engine/min_fast.md),
byte-identical output (emit_sweep movers 0). `[a-z]{0,30000}` and
`(?:a|b){1,31000}` under `--engine=dfa` went from 20.8 s / ~14 s of CPU to
about 0.05 s; tests/resource Section 1d now asserts them under 1 s of CPU
(sabotage S3664, the larger-half plant, is its reach proof), and K7_CPU came
back down from 45 s to 10 s as its comment asked. Numbers:
docs/dev/lanes/minbuild_report.md. The text below is the original record.

DFA MINIMIZATION, not construction, is what a long-chain pattern spends its
compile time on, and its cost is quadratic in the state count with nothing
watching it.

Measured on `a{0,25000}`, per pipeline stage, after K7's fix:

    parse           +0.00 s
    NFA build       +0.01 s
    subset fwd      +0.01 s
    subset rev      +0.01 s
    minimize fwd    +7.50 s        <-
    minimize rev    +7.76 s        <-
    emit            +0.02 s

15.3 s of 15.4 s, against 0.03 s for everything K7's accounting bounds. The
cause is `src/opt/minimize.c`'s Moore partition refinement: each round is
O(n * ncls) and the number of ROUNDS is O(n) on a chain, because a chain
distinguishes exactly one more level per round. `a{0,n}` after the unanchored
wrap is precisely that shape, so the pass is Theta(n^2 * ncls).

**Why K7's fix does not cover it, and why no budget added there would have.**
K7's two bounds count what the SUBSET CONSTRUCTION stores and the NFA builder
allocates. This pass runs after both, on a machine they have already sized and
approved: `a{0,25000}` interns 50,000 state-set elements (linear — there is
nothing for `PCREC_MAX_SUBSET_ELEMS` to object to) and its NFA is 50,002 states
against a 131,072 cap. A closure-WORK budget was built and measured during
[M4.7b] specifically to see whether it would catch this, and it does not:
`a{0,25000}` spends 300,024 closure steps against a corpus maximum of
240,508,032. The budget was reverted rather than shipped, because a bound with
no shape that trips it is unpopulated machinery (D18/OS-0/D53).

**Severity: low, and it is a COST not a failure.** Memory is bounded (13 MB),
termination is guaranteed, the answer is correct, and the pass is
behaviour-preserving by construction — worst case it is slow. It is filed
because it is now the binding constraint on `tests/resource/`'s CPU budget,
which sits at 45 s purely to accommodate it and carries a note to come back
down to ~10 s when this is fixed.

**Second case, consistent but NOT attributed:** `(?:abcdefghij){3000}` compiles
in 216 s at 203 MB (measured both before and after [M4.7b] — 153 s on the
pre-lane binary on a quieter box, so this is pre-existing and unchanged). Its
state count and chain shape fit this cause, but no per-stage timing was taken
for it. Run the same stage-timing instrument on it before assuming it is the
same bug; if it is not, it is a third growth law and deserves its own entry.

**Fix candidates, unranked:** Hopcroft's algorithm (O(n log n), a drop-in
replacement for the same interface); or a cheap pre-pass that collapses chains
before refinement, which is narrower but targets exactly the shape that hurts.
Neither is urgent.

## K26 — CLOSED (2026-12-23, lane oldchecks: LeakSanitizer is live; found 2026-08-18, [M4.7b] lane)

**LeakSanitizer is silently a NO-OP on this box, so `make asan`'s
documented leak coverage has never actually run.** Under the battery's
exact options (`ASAN_OPTIONS=detect_leaks=1 LSAN_OPTIONS=""`), a
control program that deliberately leaks 12,345 bytes exits 0 and
reports nothing. `/proc/sys/kernel/yama/ptrace_scope` is 1, the likely
cause (LSan's stop-the-world tracer). ASan proper is unaffected and
works (measured: forced-allocation-failure runs report real errors).

This is a TEST-INFRASTRUCTURE gap, not a pcrec bug — filed here so the
"asan+lsan both axes" claim in docs/testing.md cannot be read as
evidence about leaks. Every "no leaks" claim to date that rested on a
green `make asan` was resting on nothing; reasoned claims (e.g.
[M4.7b]'s job_cleanup-frees-wholesale argument) stand on their own
reasoning only.

**ADDENDUM 2026-09-18 (manager, at the santriage3 landing — THIS ENTRY'S
HEADLINE IS NOW FALSE ON THE LINUX BOX, AND ITS DIAGNOSIS IS REFUTED).**
LeakSanitizer is LIVE on ubuntubudu. Measured, not inferred: battery
`battery_20260918_051433`'s san stage (pin 272bf970) carries a real,
non-vacuous report — `san.log:2261`, `==270989==ERROR: LeakSanitizer:
detected memory leaks` — against `tests/codegen/cpset_model_check.c`,
whose arena was genuinely never freed. It was the stage's ONLY failure
(37/38 scripts passed) and it is a TRUE POSITIVE: the leak was real, had
been there since the file was written, and became visible only because
wave U's `unit_build` ([REVW.U L5-R0.1]) threads `$SANFLAGS` through that
compile for the first time. So the leak tier has now caught its first
defect, which is precisely what the canary obligation below existed to
guarantee it could.

**AND THE ENTRY'S OWN CAUSAL HYPOTHESIS IS REFUTED BY THE SAME
MEASUREMENT**: `/proc/sys/kernel/yama/ptrace_scope` on ubuntubudu is
STILL `1` — checked at the same moment the report fired — so the
stop-the-world-tracer explanation above cannot be what was suppressing
LSan in 2026-08. What the 2026-08-18 no-op actually was is UNEXPLAINED
and is now unreproducible on that box; the honest reading is that the
original control measured something narrower than "LSan does not work
here" (the two candidates nobody has separated: the control program's
own shape, and the invocation path it was run through). NOT investigated
further — Frank deliberately declined a follow-up on this territory
(recorded at K54 below), and the tier working is the outcome that
obligation wanted.

**What this does NOT change**: darwin. K54's exit-hang stands and
`SAN_DETECT_LEAKS=0` on Darwin stands with it, so the leak tier remains
a LINUX-ONLY capability and a local `make san` still proves nothing
about leaks. The canary obligation below is NARROWED, not discharged:
a true positive proves the tier fires on one shape, where the canary
proves it fires on a shape chosen to be caught — keep it.

**Fix direction, and the obligation either way:** the battery gains a
POSITIVE LEAK CANARY — a deliberately-leaking control that must be
REPORTED for the leak tier to count as running, so a no-op LSan turns
into a loud failure instead of silent green (the exact check-design
lesson: the lane found this only because it ran a positive control on
its own check). Enabling LSan itself may need ptrace_scope=0 or an
attach-permitting environment — SYSTEM CONFIG, outside the repo
mandate: Frank rules on any host change. Until then the canary keeps
the gap visible and the testing.md text carries the caveat.

Repro: compile any program that mallocs and exits without freeing;
run under the battery's ASAN_OPTIONS; observe exit 0, no report.

**Closed 2026-12-23:** a deliberate 12,345-byte leak, built with `ASAN_CFLAGS` and with `SAN_CFLAGS` and run under `ASAN_OPTIONS=detect_leaks=1 LSAN_OPTIONS=""`, is reported and exits 1 on the Linux dev box (gcc 15.2.0, ptrace_scope 1). The canary this entry asked for is not built.

## K27 — FIXED 2026-08-18 ([M5-SEAM], the emitter-touching wave this was scheduled for; found 2026-08-18 by the [M4.7g]/R29 fix lane's UBSan probe)

Found 2026-08-18 by the [M4.7g]/R29 fix lane's UBSan probe (the C7
subject-contract verification). docs/spec/match_api.md §3.1 states —
correctly, and now with measurement — that `s` may be NULL when
`n == 0`. On that input the emitted unanchored search body executes
`memchr(s + pos, c, n - pos)` with `s == NULL, pos == 0, n == 0`
(src/gen/emit_dfa.c's memchr prefilter line), and UBSan reports "null
pointer passed as argument 1, which is declared to never be null".
Behavior is CORRECT on every tested toolchain (both engines return 0;
ASan clean; the artifact never dereferences), but it is technical UB in
EMITTED code on a documented-legal input — a user compiling a generated
matcher under their own -fsanitize=undefined sees pcrec's name on the
report.

Invisible to the suite because the harness never passes s == NULL; the
`make ubsan` battery is green for exactly that reason (its
generated-code axis runs the corpus, and the corpus has no NULL-subject
case). Sibling in shape to the R29 C17 filing (extern "C" guards):
first-hour integration friction in emitted text, emitter-owned.

Fix shape (class level): one guard in the emitted prefilter (`n - pos` zero-check
before the memchr call, or `s ? memchr(...) : NULL`), plus a
NULL-subject case in the ubsan battery's generated-code axis so the fix
is pinned. Scheduled: next emitter-touching wave (the [OPT-A] byte-test
spelling menu touches the same emission site, or M4-CALLOUTS/M6,
whichever lands first). Repro: compile any pattern, gcc
-fsanitize=undefined the artifact with a driver calling
<prefix>_search(NULL, 0, 0, NULL).

**Fix landed 2026-08-18 ([M5-SEAM]).** `emit_unanchored`
(src/gen/emit_dfa.c) emits `if (pos >= n) return 0;` immediately above the
single-escape-byte `memchr` line, on the NON-EOL arm only. Two things about
that shape are worth stating rather than inferring:

- **It changes no answer.** `memchr` over a zero-length range returns NULL,
  and the very next emitted line is `if (!q) return 0;` — so the guard is
  exactly the branch the unguarded form reached one line later. This is a
  UB removal, not a behaviour change, and the whole-corpus output diff is
  one added line per affected artifact.
- **The EOL arm needed no guard and did not get one.** Its own
  `if (pos + 1 < n)` bound already implies `n > 0`, hence (by the §3.1
  subject contract) `s != NULL`. Adding a redundant guard there would have
  made the two arms look like they rest on the same argument when only one
  of them does.

**Pinned by** `tests/codegen/run_codegen_tests.sh`'s `[K27]` check, which
compiles a memchr-prefilter artifact, links a driver calling
`<prefix>_search(NULL, 0, 0, NULL)` and `<prefix>_next_pos(NULL, 0, 0)`,
RUNS it, and requires `0 1`. Placement is the point: that script is already
in both the `make ubsan` and `make asan` suite lists, so under the
sanitizer battery the run is instrumented and the UB is a hard failure,
while under plain `make test` the same check pins the answers. That is
precisely the gap this entry recorded — the battery was green because the
corpus never passes `s == NULL`, so the instrumented axis had nothing to
see. The check also fails loudly if its fixture stops carrying a memchr
prefilter at all, rather than passing vacuously.

**Both directions measured at landing.** Guarded artifact under
`gcc -fsanitize=undefined -fno-sanitize-recover=all`: clean, `search` 0 and
`next_pos` 1. The SAME artifact with the guard line stripped back out:
`runtime error: null pointer passed as argument 1, which is declared to
never be null` at the memchr line — so the probe is watching, not merely
silent.

## K28 — FIXED 2026-08-19 ([M6.2] REPAIR SLICE, the own-slice fix it was scheduled for; found 2026-08-19 by the [M6.2] wave B lane, first REACHED by its corpus; defect pre-existing, confirmed on merge base c23662e)

**An anchored pattern whose DFA is one dead state emits C that fails the
harness's own default GENCFLAGS** (`-O1 -std=gnu11 -Wall -Wextra -Werror`):
gcc inlines the always-returns-0 `<prefix>_search` into the
`<prefix>_match` wrapper and then reports the wrapper's local `caps` array
as maybe-uninitialized — even though the wrapper's `found != 1` test makes
the read unreachable. The artifact's ANSWERS are correct (always nomatch);
this is a warnings-cleanliness defect in emitted code, which D26/`make
strict`'s own bar treats as real because a downstream consumer compiling
with `-Werror` sees a build failure.

**Minimal repro** (manager re-verified 2026-08-19 on main):

    build/pcrec -p rxd -o dead.c -- '^a^b'
    gcc -c -O1 -Wall -Wextra -Werror dead.c    # maybe-uninitialized, FAILS

**Opt-level-dependent, and -O1 is the one that matters:** fires at `-O1`
ONLY (`-O0`/`-O2`/`-O3`/`-Os` all clean — measured all five), and `-O1` is
exactly `tests/harness/run.sh`'s default GENCFLAGS, so any corpus pattern
of this shape is a suite build failure. That is also why it survived
undetected: no pre-wave-B corpus pattern compiles to a single dead state.
`^a^b` is a base-tier reproducer; wave B's corpus is the first to REACH
the shape naturally (`^\Bfoo`, `^\Bo`, `^a\bb`), and those three cells
are named and excluded in tests/assertions/wordb_engattempt.rxt's own
header (~line 33; wordb.rxt's ENG_ATTEMPT-half shard, split 2026-08-21)
with live equivalents in their place.

**[M6.2 wave C] adds a FOURTH spelling and it is a different construct**:
`a(?m)^b` — a multiline `^` after a consumed byte, which cannot match for
the same reason `^a^b` cannot, so the shape is reached by `(?m)` as well as
by `\b`. Named and excluded in tests/assertions/multiline.rxt's own header,
with the live equivalents `a(?m)$` and `a(?m)^b|c` in its place. Worth noting
for the fix's scheduling: each wave that lands a new BOT-family or
context assertion adds spellings that reach this shape, so the exclusion
list grows monotonically until the wrapper is fixed.

**[M6.2 wave D] adds a FIFTH and SIXTH, and they are the prediction above
coming true a third time**: `a\Gb` and `x\G` — a `\G` after a consumed byte,
which cannot match because one transition means `pos > startpos`. Named and
excluded in tests/assertions/gpos.rxt's own header, with `ab|a\Gb`,
`a\Gb|c`, `a\Gb|\Gz` and `x\G|y` in their place (the same impossibility
carried on a live sibling branch, so the automaton survives and the artifact
is warnings-clean). **They are ASSERTED, not merely excluded**:
tests/assertions/run_gstart_diff.sh §4 sweeps them against libpcre2 over
every subject at every startpos, compiling at `-O2` where K28 does not fire —
so the shape is pinned even though the corpus cannot hold it. That is the
pattern later waves should follow rather than dropping the cells.

**[M6.2 wave E] ADDS NOTHING, AND THE PREDICTION ABOVE IS THEREFORE
BOUNDED RATHER THAN MONOTONIC.** Wave C's note says "each wave that lands a
new BOT-family or context assertion adds spellings that reach this shape, so
the exclusion list grows monotonically until the wrapper is fixed", and waves
C and D both confirmed it. `\K` does not, and the reason sharpens the rule
rather than refuting it: this shape needs a pattern that CANNOT MATCH, and
every previous spelling got there by asserting something impossible after a
byte was consumed (`^`/`(?m)^`/`\G` after a transition). `\K` asserts
nothing — it cannot fail — so no placement of it makes a pattern
unsatisfiable, and no `\K` shape reaches a single dead state. The list
stands at SIX spellings and the repair slice's scope is unchanged.
The corrected rule for whoever schedules the fix: it is not "one per wave",
it is **one per construct that can make a pattern impossible**, which is
exactly the BOT-family and context assertions, and module `assertions` has
now landed all of them.

**Fix sketch and why it is deferred:** initialize the wrapper's `caps`
(or restructure the wrapper so gcc sees the dominance) — a one-line
emitter change whose blast radius is EVERY artifact in the tree, so it
wants its own slice with the byte-identity churn accounted, not a rider
on a feature wave. **Scheduled:** its own small row before the [M6.2]
module close, so the excluded wordb.rxt cells can be reinstated with the
module's D27 corpus.

---

**FIXED 2026-08-19, [M6.2] repair slice.** The sketch's FIRST option is
what shipped and the second was MEASURED UNAVAILABLE, which is the part
worth keeping: `src/gen/emit_dfa.c` now emits
`ptrdiff_t caps[<PREFIX>_NCAPS][2] = {{0}};` under a one-line artifact
comment naming this entry. Restructuring was tried first and does not
work — splitting `if (found != 1 || (size_t)caps[0][0] != ctx->pos)`
into two `if`s leaves the `-O1` report exactly where it was, so the
dominance gcc cannot see is not the short-circuit and the initializer is
the smallest thing that silences it.

**THE ENTRY ABOVE NAMED ONE SITE AND THERE ARE THREE**, which the
`-Werror` build had hidden by stopping at the first: with `-Wall -Wextra`
and no `-Werror`, the dead artifact reports the same defect in
`<prefix>_match` (2 reports), `<prefix>_match_caps` (3) and the
standalone `main()` (2). `<prefix>_match_caps` and `main()` were never
mentioned in this entry or in any corpus header. All three are the same
declaration emitted from `emit_match_def`, `emit_match_caps_def` and
`pcrec_emit_main`, and all three carry the initializer now. The VM's own
wrappers need nothing — they call `<prefix>_match_impl` directly and
declare no local `caps` array.

**Verification.** The entry's own repro (`^a^b`, `-p rxd`) compiles clean
at `-O0`, `-O1`, `-O2`, `-O3` AND `-Os` under `-Wall -Wextra -Werror` —
all five, so the fix did not trade the report to another level — and so
does the `--emit-main` form, which is what reaches the third site. Also
clean under the sanitizer GENCFLAGS path
(`-fsanitize=undefined -fno-sanitize-recover=all` and
`-fsanitize=address`, at `-O1` and `-O2`). Answers are unchanged: the
initializer is only ever read on a path `found != 1` already excludes.
A `RX_NCAPS > 1` artifact (a VM build with four capture slots) is clean
too, so `{{0}}` raises no `-Wmissing-braces` at any width.

**THE SIX EXCLUDED CORPUS SPELLINGS ARE BACK**, in the same change and
oracle-verified against libpcre2 through `tests/assertions/verify_pcre2.py`:
`^\Bfoo`, `^\Bo`, `^a\bb` (wordb.rxt, +216 cells — now tests/assertions/
wordb_engattempt.rxt's shard, split 2026-08-21), `a(?m)^b`
(multiline.rxt, +45), `a\Gb` and `x\G` (gpos.rxt, +30). Each file's own
header is rewritten from "absent, and here is why" to "back, and here is
what fixed it". The LIVE equivalents stay in place — they carry the same
impossibility on a sibling branch that keeps the automaton alive, which
is a different emitted shape and its own coverage — and
`run_gstart_diff.sh` §4 keeps asserting the class at `-O2` over its own
generated sweep.

**The list closed at SIX and wave E's correction was right.** Wave C
predicted one spelling per wave; wave E corrected it to one per construct
that can make a pattern IMPOSSIBLE, and module `assertions` had landed
all of them by then. Nothing was added after wave D.

## K29 — FIXED 2026-08-22 in [M6.4.2] (found the same day by R31 panel critic r31eng, read-only, on the shipped binary at 4c5f508/036acd6 lineage; defect pre-existing since [ENG-BREP]'s counter rung)

**What.** The VM emitter's counter rung has an UNBOUNDED arm that tails
into the plain frames star: `vm_counter_fits` accepts `rmax < 0` when
`rmin >= K` (`src/gen/emit_vm.c:695`), `vm_counter_rep` allocates and
writes the cut mark (`:3310`, `:3334-3336`), then at `:3355-3358`
(`if (unbounded) { vm_star(v, cur, a, next); return; }`) hands the tail
to `vm_star`, which never reads `a->possessive`. So when possessify's
§2.2 verdict marks such a repeat, the artifact stamps `RX_VM_STRATS 0x1`
(POSSESSIVE) and allocates `RX_SLOT_CUT_MARK0`, writes it once, and
READS IT NOWHERE — no `RX_CUT(` is emitted. Reproduced:
`build/pcrec -p rx --engine=vm --no-captures '(?:ab|b){8,}c'` (also
`{9,}`, and `(?:abc|bc){8,}d`); the bounded twin `(?:ab|b){8,12}c`
emits 5 cut calls.

**Severity today: MEDIUM, observability only.** Answers are unaffected
because possessification is proof-gated (the cut it fails to emit would
delete only provably-dead frames). But it is a D46 stamp that lies
(STRATS says POSSESSIVE on an artifact with no cut), a dead slot in
`RX_NSLOTS`, and the frame/trail budget `vm_cost_rep` computes for the
possessive path is not the path emitted.

**Why it mattered NOW.** [M6.4]'s design (RULE 3) lifts user-written
possessives `X{n,}+` onto the same rungs; through this arm a SEMANTIC
possessive would emit an ordinary backtracking star and answer the
UNCUT language — a miscompile. The fix therefore travelled with [M6.4.2]
(R31 E2 disposition), and its ORDERING was ruled: the K29 fix lands
BEFORE the lift, because landing the lift first turns an observability
defect into a wrong answer. Until it landed the free-discharge
measurement in atomic_groups_design.md §5.3 was NOT contaminated — it
reads the stamp as a proxy for the VERDICT, which the stamp faithfully
reports; it was the emitted code the stamp was unfaithful to.

**THE FIX (2026-08-22, [M6.4.2] slice 2).** `vm_counter_rep`'s unbounded
arm now emits the exit cut in the tail rather than handing it to
`vm_star` bare: the star is emitted with its `next` pointing at a new
label that cuts back to the mark and then takes the continuation. The
star's exits ALL land there — its MRL test, its empty-iteration guard,
and the pop of any frame it pushed — so one cut at that label discards
the whole loop's frames AND the mandatory phase's, back to the mark
recorded before any of them. `resume_depth >= mark` holds because the
mark is set before the first push.

**MEASURED, `--engine=vm --no-captures`, RX_CUT call sites before -> after:**

    (?:ab|b){8,}c        0 -> 1
    (?:ab|b){9,}c        0 -> 1
    (?:abc|bc){8,}d      0 -> 1
    (?:ab|b){8,12}c      5 -> 5     (the bounded twin, unmoved)
    a{8,}b               0 -> 0     (the CURSOR rung: frameless, owes no cut)

and every ANSWER identical to the pre-fix compiler's and to libpcre2's
over 35 cells. `[M6.4-ATOMIC rule 5]` in tests/codegen/ is the
per-dispatch-path structural check E2 asked for: six paths x both
preferences, each naming which cut-equivalence answer its path gives, so
a future rung change cannot silently drop a path the way this one was
dropped.

**IT CHANGES EMITTED BYTES, and the identity gate says how much.** The
fix moves the artifact for every `X{n,}` with `n >= K` and a positive
§2.2 verdict — patterns with no atomic construct in them. `[M6.4.2]`'s
byte-identity gate (tests/codegen/run_atomic_identity.sh) measured the
corpus overlap at ZERO: no `.rxt` pattern anywhere under tests/ is in
that family, so the gate asserts a flat zero difference and needed no
exception bucket.

## K30 — CLOSED 2026-08-24 ([M6.6.2] wave F) — `run_reject_tests.sh`'s `--list-syntax` section runs UNSHARDED in every shard, so a sabotage row's reject figure depends on the inner shard width

**Symptom.** Sabotage S18-tsv-empty (pcrec_syntax_tsv returns "" early)
measured `reject:5fail` in every matrix through 2026-08-22, `reject:4fail`
in the 2026-08-23 PROCS=4 full matrix and `reject:3fail` at PROCS=6 — i.e.
shards + 1. Those earlier matrices ran the inner reject suite at 4 shards
by the [TT-8] PROCS leak; the fixed matrix derives INNER_PROCS = ncpu/PROCS
(3 at PROCS=4, 2 at PROCS=6), so the figure now moves with PROCS.

**Cause.** tests/reject/run_reject_tests.sh:1752-1754 — the `--list-syntax`
dump and its "produced no dump … every check below would pass vacuously"
guard sit OUTSIDE the `callidx % SHARD_TOTAL` gate that `reject()`/
`accept()` use, so every shard child runs the dump and, under S18, every
shard reports that guard's failure once. [TT-2]'s "same Summary counts at
any PROCS" claim is therefore false for this section under this sabotage
(true for the healthy tree: the guard passes in every shard and the per-row
probes below it ARE gated).

**Consequence.** The matrix's documented "byte-identical to a PROCS=1 run"
property holds only for rows whose suites are shard-independent; S18 is the
one known exception. Not a detection defect — S18 is DETECTED at every
width.

**Fix (small).** Run the dump once and shard its row loop like the rest, or
confine the guard to shard 0 (a `[ "$SHARD_INDEX" -eq 0 ]` around the `bad`).
Then re-measure S18 at PROCS=1/4/6 — the figure should be constant — and
drop this entry. Lands with the next reject-table change or [TT-8]'s close.

**CLOSED 2026-08-24, [M6.6.2] wave F** — the next reject-table change, as
predicted. **The SECOND remedy is the one that was available and the first
one is not**, which is worth recording because the entry offered them as
alternatives: every shard child runs its OWN slice of the `row_reject` loop
and needs its own `probe.tsv` to do it, so a shard that skipped the dump
would skip its rows and the section's global coverage assertion would then
correctly report that the table was not covered. The dump therefore stays
per-shard (it is one `--list-syntax` call) and only the vacuity `bad` moved
inside a gate — `[ -z "${REJECT_SHARD_TOTAL:-}" ]`, the idiom the BADROW
report and the coverage-count assertion in the same section already use,
which is a plain PROCS=1 run or the top-level dispatcher after aggregation
and never a child.

**MEASURED, at the two widths the entry asked for**, single-row mech runs on
the fixed tree (`run_sabotage_matrix.sh S18`):

| | S18-tsv-empty's reject figure | verdict |
|---|---|---|
| before (PROCS=4, INNER_PROCS=3) | `reject:4fail` | DETECTED |
| before (PROCS=6, INNER_PROCS=2) | `reject:3fail` | DETECTED |
| **after (PROCS=4)** | **`reject:1fail/454pass`** | DETECTED |
| **after (PROCS=6)** | **`reject:1fail/454pass`** | DETECTED |

The figure is now CONSTANT across the widths and the pass count is identical
too, so [TT-2]'s "same Summary counts at any PROCS" claim is true for this
section again. Detection never changed — S18 was DETECTED at every width
before and after; what changed is that the number a reader compares between
matrices no longer moves with the harness's own parallelism.

## K31 — OPEN (watch item, 2026-08-24, thirty-eighth session) — two unreproducible one-off suite failures under concurrent load

**Symptom.** Twice in one night, a suite failed once under heavy concurrent
load and was clean on immediate re-run with nothing changed:
(1) `run_vm_identity.sh` reported `REFUSAL MISMATCH: default refused,
--no-captures accepted: (ab|cd)(ef|gh)` during waveE's `make test` while a
full mech matrix and the identity gate ran concurrently — the pattern
compiles clean under every axis on re-run and under the pinned reference;
(2) the post-D+E battery's `make san` stage exited Error 1 immediately
after the harness stage (`parallel: 134 of 134 file workers reported`)
while other suites ran concurrently — the full clean re-run on the same
sha (6cf861c-era main) is green end to end (`san rc=0`, zero reports,
both axes; log scratchpad archived in the journal's part-14 addendum).

**Suspects, none confirmed.** /tmp is a 7.6G tmpfs shared by every
concurrent suite's scratch (waveE's hypothesis); a transient under
memory/pid pressure; or a real load-dependent race in a suite driver
(worst case). Neither failure was caught in the act.

**Watch instruction.** A THIRD instance gets an investigation lane, not a
re-run: capture the failing tree's /tmp usage, dmesg tail, and the
failing suite's whole log before anything is re-run. Until then, a
single-suite failure during concurrent batteries is re-run once before
being treated as real — and a re-run pass does NOT close the incident,
it lands here.

**Milestone.** None scheduled; watch item. Revisit if a third instance
appears or when [TT-5]'s chain work next touches suite concurrency.
**ADDENDUM 2026-08-24 (thirty-ninth session).** Two more load-shaped
one-offs, this time EXPLAINED and not counted as a third K31 instance:
with three lanes' suites plus two mech sweeps on 12 cores (load average
31), `tests/resource`'s 45 s compile-CPU-cap check failed on
`[a-z]{0,30000}` / `(a|b){0,30000}` in two lanes' `make test`, and one
lane lost `((a)|ab){4000}c` to the harness compile timeout (exit 124, 29
cascaded cases). Both were clean solo; the A/B control (main's reference
binary ALSO blows the cap under that load, 53 s vs 49 s) pins it on the
box. Both patterns are the K32 shape. Manager rule adopted: ONE heavy
suite (make test / san / mech) on the box at a time; lanes run targeted
rows, the manager runs the battery on the merged tree.

## K32 — OPEN (2026-08-24, thirty-ninth session) — the DFA PREFILTER's NFA replicates bounded repeats, so `X{n}` compiles in O(n²) time and O(n) artifact even when the VM lowers it as a constant-size counter rung

**Symptom.** `((a)|ab){4000}c` compiles in 4.8 s / 112 MB RSS / 404 KB
artifact by default and in 0.00 s / 2 MB / 25 KB under `--no-prefilter`
or `--engine=vm`. MEASURED n = 500/1000/2000/4000 → 0.05/0.21/0.90/4.02 s
(~4× per doubling: quadratic); the artifact grows linearly and every
growing line is a DFA table row. The VM body is constant: `// counter
rung, {4000,4000}, K=8` — counter-K already made the MATCHER
replication-free. The cost is entirely the prefilter's construction.

**Cause.** `src/ir/nfa.c:655-675` Thompson-replicates a bounded repeat
(`for (i = rmin; i < rmax; i++)` copies of the body) for the DFA side;
subset construction over an O(n)-state NFA whose DFA states are O(n)
position sets is O(n²), and the resulting O(n)-state DFA is emitted as
tables. For this shape the prefilter buys nothing — every candidate is
re-scanned by the VM anyway.

**Fix shape (class level; unruled).** (Re-checked 2026-11-24, lane bugclass: CLASS = bounded-repeat replication where a counter form exists; `git grep -n rmax -- src/ir/nfa.c` = 7 lines, the one replication loop is nfa.c:783, so the clamp or the routing lives at that one builder, not per pattern shape.) A count CLAMP in the prefilter ONLY: `X{n}` ⊆
`X{k}X*` for any k ≤ n is a SUPERSET, so thinning the prefilter's count
to a small k (or dropping the prefilter above a threshold, as `backrefs`
and the coming `recursion` module already do by predicate) is sound and
bounds construction to O(k²). Match semantics untouched; the identity
gate's byte-identity control applies below the threshold. Candidate
home: [ENG-THIN]/[ENG-CLAMP]'s neighbourhood; ruling needed on the
threshold and on whether the clamp is a stamp the artifact reports.

**Fix shape (class level), second half (Frank's question 2026-08-24 ~11:0x, "can we
add a loop to the DFA prefilter?").** A DFA cannot count without states;
a "loop" is a counter register, i.e. a counting automaton — which pcrec
already has in the VM's counter rung (the reason the VM-only compile is
0.00 s). Two roles, two answers: (a) as a PREFILTER the clamp above is
the whole fix (superset, no semantic change, a compile/selectivity trade
stamped on the artifact); (b) as the MATCHER (capture-free
`--engine=dfa`, `a{4000}b`) exactness forbids a clamp, so engine
selection should ROUTE counts above a threshold to the VM's counter rung
— the same routing closes K25's Moore-minimization chain. Counting-set
automata (Turoňová/Holík et al., PLDI 2020) noted as the parked
[ENG-*]-class alternative, not proposed. Rulings needed: the two
thresholds; whether the clamp is stamped.

**Guards today.** `tests/resource`'s compile-CPU cap (45 s) and D45's
harness compile bound catch the runaway; `tests/counterk/counterk.rxt:1807`
is the endgame cell (libpcre2 refuses it outright, error 120).

**Milestone.** None scheduled; parked for Frank's ruling. Found while
explaining a load-induced compile timeout on exactly this cell.

## K33 — OPEN, NARROWED (2026-08-24, thirty-ninth session; found by the [DD-14.FB] spec lane. NARROWED 2026-08-25 by [OPT-1], fortieth session) — a call-bearing VM artifact's default entries SIGSEGV on a musl-default 128 KB thread stack for a subject deep enough to escalate to the deep tier

**NARROWED 2026-08-25 BY [OPT-1], AND THE OLD SYMPTOM SENTENCE IS NOW
FALSE.** This entry used to say the default entries "segfault on a 2-byte
subject" — on ANY subject. `[OPT-1]`'s two-tier entry
(`docs/design/two_tier_entry.md`) moved the stamped default storage off
`<prefix>_search`'s own frame and onto a `noinline` `<prefix>_search_deep`
that only a `PCREC_ERR_FRAMES` give-up reaches. Re-MEASURED, `gcc
-fstack-usage`, same artifact: `rx_search` **3,184 B**, `rx_search_deep`
**131,216 B**. So on a musl-default 128 KB thread that artifact now
**matches every subject the fast tier holds** and faults only on one deep
enough to escalate. `tests/thread/run_stackdepth_tests.sh` arm D pins the
narrowing behaviourally (the same entry that dies in arm A matches "ab" on
the same thread); arm A still pins the death.

**It is NARROWED, not closed, and the remedy is unchanged.** Which subjects
escalate is a property of the pattern and the subject, so a caller cannot
bound it in advance; `_in` is still the only way to get a guarantee. The
DEEP path is still 131,216 + 3,184 B and still does not fit.

**Symptom (as narrowed).** MEASURED: `rx_search`/`rx_match`/`rx_match_caps`
of a call-bearing VM artifact, called from a thread with musl's default
128 KB stack, segfault on a subject that exhausts the fast tier (the
684-byte `a^342 b^342`). `docs/spec/match_api.md` §5.3's concurrency
contract ("any number of threads may call the same artifact's entry points
concurrently") is FALSE today for that artifact class on that platform for
such subjects; §5.3 carries the measured shipped-behaviour paragraph and
its [OPT-1] re-measurement.

**Cause.** `gcc -fstack-usage`: the DEEP PATH is 131,216 B for a
call-bearing artifact (CORRECTED 2026-08-25 by [SPEC-1.1]'s re-measurement via `make test-stackdepth`; the 131,296 B figure first recorded here was the spec lane's pre-code-half number. [OPT-1], same date: this number is now `rx_search_deep`'s frame, not `rx_search`'s — the entry's own is 3,184 B, and the quantity that decides whether a deep call fits is entry + deep) (the run struct: 2048 resume frames × 40 B + 3072
trail entries + slots = 131,144 B), 98,512 B for the unbounded call-free
one (just UNDER 128 KB). The two per-frame call fields wave B+C added
(`call_top`, `call_ret`) took a resume frame 24 → 40 B; 2048 × 16 =
32,768 B is exactly what crosses the ceiling. Arrived with [DD-14] wave
B+C (67e40b9). glibc's 8 MB default thread stack is unaffected.

**Remedy — HALF SHIPPED (2026-08-25, [DD-14.FB] code half).** The `_in`
entries exist: `<prefix>_search_in`/`_match_in`/`_match_caps_in` take a
`<prefix>_buffers` descriptor and put the two arrays wherever the caller
says (`docs/spec/match_api.md` §10). MEASURED on the shipped emitter:
`rx_search_in`'s own frame is **144 B** (312 B for the whole call chain)
against `rx_search`'s **131,216 B**, and the same 684-byte subject that
kills the default entry on a 128 KB thread MATCHES through `_search_in`
on that same thread.

**The DEFAULT path's DEEP TIER is NOT fixed and will not be**, which is why
this entry stays OPEN rather than closing. Its storage stays on the C stack
because every other home is closed (a static fails TS-1/§5.3; a
thread-local fails reentrancy; allocation is forbidden by construction), so
the only things that would fix it are a smaller stamped default — **D73
ruled KEEP 2048/3072** — or the caller compiling with
`--backtrack-frames`. [OPT-1] changed WHEN that storage is reached, not how
big it is or where it lives. So the standing advice is unchanged and now has
a supported spelling: a caller on a musl-default thread stack, or any
small-stack thread, must call an `_in` entry with its own storage, or
compile the pattern with a smaller capacity.

**Pinned, in both directions.** `tests/thread/run_stackdepth_tests.sh`
(target `make test-stackdepth`, in `make test`) reproduces the crash as a
`KNOWN:` line every run, asserts the remedy matches on the same thread,
and carries a CAUSAL control — the unbounded but call-FREE `(a|aa)+b`,
whose 98,432 B deep path fits, on the same driver and subject — so the
difference between crashing and not is the frame size and nothing else.
**The script FAILS if the default entry ever stops dying** on the DEEP
subject, because this entry would then be describing something that is no
longer true. [OPT-1] added arm D, which pins the NARROWING in the same run:
the same entry matching a 2-byte subject on the same thread.

**Milestone.** Remedy: [DD-14.FB] code half, done. Narrowing: [OPT-1],
done. Deep path: closed only by a future ruling that revisits D73.

**K33 DARWIN ADDENDUM (2026-09-10, lane rpkg).** K33 DOES NOT REPRODUCE on
this box (Apple M1, darwin, gcc-16, ARM64) — arm A's driver runs to a MATCH
on the same 131,072 B thread stack that SIGSEGVs on Linux, measured live
(`callbearing/ts4 default` exits 0, `rc=1 n=342 stack=131072`). Two numbers
distinguish the two competing explanations ("the ARM64 frame is smaller"
vs. "macOS grants more than requested"):

  (a) `gcc-16 -fstack-usage` on the K33 witness (`^(a(?1)?b)$ --features
      recursion --engine=vm`), same artifact Linux measures: `rx_search`
      **3,184 B** (byte-identical to the Linux number above), `rx_search_deep`
      **131,200 B** — 16 B SMALLER than Linux's 131,216 B. Deep-path headroom
      needed: entry + deep = **134,384 B** on this box vs. Linux's
      **134,400 B**. A 16 B difference cannot explain a 131,072 B thread
      not overflowing by over 3 KB.

  (b) A standalone `pthread_attr_setstacksize(&attr, 131072)` probe, reading
      back the GRANTED size inside the created thread via
      `pthread_get_stacksize_np`: `attr` reports 131,072 B was set, but the
      thread that actually runs is handed **143,360 B** — 12,288 B (3 x 4096)
      MORE than requested. 143,360 B comfortably covers this box's
      134,384 B deep-path headroom (8,976 B to spare), which is why arm A
      does not fault here.

  **Conclusion: (b) is the cause, not (a).** The ARM64 frame is measured
  negligibly smaller than the x86_64/Linux one (16 B out of ~131 KB); macOS's
  pthread implementation silently over-provisions a requested stack size by
  three pages, and that over-provision alone is what carries this artifact's
  684-byte subject past the point Linux's musl-sized 131,072 B thread faults
  on. K33 is therefore a LINUX-SPECIFIC reproduction of the underlying defect
  (the deep path's storage still does not fit inside a musl-default 128 KB
  thread — that arithmetic is unchanged and platform-independent), not a
  claim about every small-stack thread everywhere; a darwin thread built with
  `pthread_attr_setstacksize` to exactly 131,072 B happens not to fault only
  because the platform does not honor that exact request.
  `tests/thread/run_stackdepth_tests.sh` arm A is scoped to this: it asserts
  the crash on Linux only, and on darwin it runs the same driver and RECORDS
  the observed outcome without scoring it either way — see that script's own
  header for why record-not-skip is the right shape (the pthread toolchain
  IS present and working on darwin; what's absent is the platform's stack
  under-grant, not a missing capability).

## K34 — CLOSED 2026-09-23 (lane b2fix, `[OPTLOOP.1.impl]` batch 2 known-fail triage; was RULED: DOCUMENTED DIVERGENCE, D74, Frank 2026-08-25; was OPEN 2026-08-24, found by the [DD-14.D27] blinded author) — pcrec used to GIVE UP (`frames`) on a runaway left recursion where libpcre2 10.46 CONCLUDES (a clean nomatch); PCRE2's recursion-loop rule is subtler than "same position = error"

**CLOSED, and not by the route D74 declined.** Lane `optimpl2`'s
`[OPT-REQPOS]` tier 2b (the necessary CONTIGUOUS-LITERAL-RUN precheck,
2026-09-22/23) makes `tests/known_fail/k34_leftrec_giveup.rxt`'s known-fail
ratchet fire "NOW PASSING" on all 11 parked cells as a SIDE EFFECT: every
match of `(a|(?1)a)` (and its `b`/`c`-tailed siblings) provably ends in the
fixed literal 'a' (branch 1 IS "a"; branch 2 always appends a trailing
literal 'a' after its recursive call), so the run analysis proves the
necessary contiguous substring "a"/"ab"/"ac" REGARDLESS OF RECURSION DEPTH —
a subject lacking it answers NOMATCH in O(1), before the engine ever pushes a
frame trying to explore the (provably futile) recursion. Verified: all 11
cells pass (`bash tests/harness/run.sh tests/known_fail/k34_leftrec_giveup.rxt`
before the move, `cases passed: 11 / cases failed: 0`). This is NOT a
`[MECH-REACH]` short-circuit artifact of a CHECK's witness deliberately
omitting a pattern's required byte (batch 1's own seven such sites, and the
new hazard grain batch 2's report names as unconfirmed-by-inspection): this
FILE is not a check exercising some OTHER mechanism whose witness happens to
omit the required byte — it IS the correctness question (does pcrec answer
these 11 cells right), and its subjects genuinely lack the pattern's proven
necessary run, so the precheck's nomatch answer is the CORRECT answer, not
an accidental bypass of an unrelated assertion.

D74's ruling — do not adopt PCRE2's own `−52` loop-detection rule as a
general mechanism, since a faithful copy needs a stored subject pointer and
a `last_used_ptr` high-water mark threaded through the emitted artifact —
STANDS, unmoved: the necessary-run precheck characterises NOTHING about
PCRE2's loop rule and was not built with K34 in mind at all. It resolves
these 11 cells because they happen to have a required trailing literal, a
property ORDINARY required-byte/required-run analysis can prove for any
pattern shaped this way, recursion or no. The "what was needed"/"RULING"
paragraphs below are kept verbatim as the record of the declined route;
K34's own population (this file's 11 cells, the whole of the D27 corpus's
"class 1" as measured 2026-08-24) is now covered by a DIFFERENT mechanism.
`class 2` (the inverse: `((?1)?a)`/`((?1)*a)` on "a", pcrec matches where
libpcre2 −52s, "arguably better; no expectation writable") is UNCHANGED and
UNRELATED — it has no required-byte precheck to trigger and stays exactly as
D74 left it, a reported-not-encoded observation.

The 11 cells moved from `tests/known_fail/k34_leftrec_giveup.rxt` back to
their originally-parked position in `tests/recursion/d27/sr_depth.rxt` (the
"Removing one" convention, `tests/known_fail/CLAUDE.md`); `tests/recursion/
d27/sr_gen.py`'s spec had its `parked=`/`parked_ref="K34"` keywords removed
from both `B()` calls so a future regeneration reproduces the live cells
rather than re-parking them. The live `.rxt` lines were placed BY HAND
(copied verbatim from the already-oracle-verified known_fail cells) rather
than by running `python3 sr_gen.py`: this box's dlopen shim resolves
libpcre2 10.42, not the pinned 10.46 reference (`sr_oracle.version()`), so a
live regeneration here would have silently re-derived the WHOLE ten-file D27
corpus against the wrong oracle — see `sr_depth.rxt`'s own header note.
`tests/known_fail/` is empty again (`run_known_fail.sh`'s own legitimate
good state).

THE ORIGINAL ENTRY FOLLOWS, UNCHANGED, AS THE RECORD OF THE DECLINED ROUTE.

**Symptom.** `(a|(?1)a)b` on "a" / "aaa" / "": libpcre2 returns a clean
NOMATCH (rc PCRE2_ERROR_NOMATCH, not −52); on "ab" both match (0,2) g1
(0,1). pcrec answers "ab" correctly and returns `PCREC_ERR_FRAMES` on
every non-matching subject. Same for `(a|(?1)a)c`. Plain `(a|(?1)a)` is
fine. MEASURED by the blinded author and re-measured by the manager
through sr_oracle.py: `(a|(?1)a)b`/"a" → None; `^(a|(?1)a)$`/"aaaaa" →
(0,5); `^(a|(?1)a)$`/"aaaaab" → −52 "nested recursion at the same subject
position"; `^((?1)a)$`/"a" → −52; `^(a?(?1)b)$`/"ab" → −52. So 10.46
returns −52 for SOME same-position runaways and a clean nomatch for
OTHERS, and matches a 199-deep same-position recursion when a base case
exists (design §3.3). The rule that separates the three is NOT the one
subroutines_design.md §3.3 refuted (the naive "refuse any same-position
re-entry") and is not documented in this project.

**Class.** A give-up where the oracle concludes: not a false answer (D26
tier: what a pattern MATCHES is exact; a give-up says nothing), but a
DD-2/D22 robustness gap — and a corpus cell that cannot be written
except as the finding (the D27 corpus's sr_depth.rxt carries 12 `n`/`m`
cells for this shape that FAIL by design until it is resolved). The
inverse also exists: `((?1)?a)` and `((?1)*a)` on "a" — pcrec matches
(0,1) where libpcre2 returns −52 (pcrec arguably better; no expectation
writable).

**RULE PINNED (2026-08-24, lane srK34; docs/design/subroutines_measurements/
out/recurse_loop.txt, 65/65 cells; §3.3 amended).** pcre2_match.c's
OP_RECURSE returns −52 iff ALL of: inside some active recursion; a
NEAREST ancestor recursion of the SAME group exists; the subject pointer
equals that ancestor's caller's pointer (zero cursor progress); PCRE2's
`last_used_ptr` high-water mark (the furthest byte ANY opcode has
examined, bumped on backtrack-returns and assertion completions) is ALSO
unchanged; and PCRE2_DISABLE_RECURSELOOP_CHECK is off. A failed base-case
alternative that peeks one byte further defers the guard indefinitely —
which is why 199 same-position recursions can match and why the
UNANCHORED runaways get a clean nomatch. MEASURED on the built module:
class 1 (pcrec `frames` where PCRE2 concludes): `(a|(?1)a)b` on
'a'/'aa'/'b'/'' and `^(a|(?1)a)$` on 'aaaaab' — the D27 corpus's 11
parked cells; the empty-language roots (`^((?1)a)$`, `^((?R)a)$`) answer
NOMATCH since wave E's root-minw guard; class 2 (pcrec matches where
PCRE2 −52s): `((?1)?a)`, `((?1)*a)` on 'a'. RECOMMENDATION (lane, not yet
ruled): do NOT adopt PCRE2's guard — a faithful copy needs a stored
subject pointer AND a `last_used_ptr` equivalent threaded through every
fail-and-return site of the emitted artifact, not an O(1) per-callee
slot; keep the give-up as pcrec's documented answer (OK-LIMITED's second
limit kind) and the 11 cells parked under the ratchet.

**What was needed.** MEASURE PCRE2's actual loop rule (pcre2_match.c's
recursion-loop check: when does a same-position re-entry fail the path,
when does it return −52, when is it allowed) on a probe matrix, then
decide whether pcrec adopts the same rule as a general mechanism (it
would have to preserve §3.3's 199-deep match and [DD-14.EMPTY]'s
nomatch for empty-language callees). Until then the twelve cells stay
red in the D27 corpus's triage as pcrec-wrong-by-capability.

**Milestone.** [DD-14] close triage decides its home (a follow-on row
under the module, chartered from the measurement).

**RULING (D74, Frank, 2026-08-25).** Not adopted; the give-up stays as
the documented answer, the 11 cells stay parked under the ratchet. The
runaway is a property of the PATTERN (zero-progress left recursion;
`(a(?1)?)b` is the same language and concludes) — the remedy is an
OPTIONAL ahead-of-time analysis that names it, parked as plan row
[PAT-LINT]. This entry stays as the record of the divergence; it is not
an open bug.

## K35 — FIXED (2026-12-23, lane oldchecks; found 2026-08-24 by the [DD-14] wave G lane) — a pattern-population pipeline that sorts in the AMBIENT LOCALE drops punctuation-distinct patterns

**Symptom.** `tests/codegen/run_vm_identity.sh` builds its population with
`find tests -name '*.rxt' | grep '^pattern ' | sed … | sort -u`. Under
`en_US.UTF-8`, `sort` collates at a level that IGNORES PUNCTUATION, so
`a{0,0}b` and `(a){0,0}b` compare EQUAL and `-u` drops one. MEASURED:
the same extraction yields 1,660 patterns in the ambient locale and
2,610 under `LC_ALL=C`. The check's capture-free / capture-bearing
populations, its byte-identity claim and its `RX_NCAPS => VM` claim were
stated over 64% of the corpus with nothing saying so. On the full
population the check is GREEN (675/675 capture-free identical, 325
capture-bearing, 1,610 refused by both) — nothing hid a failure; what
hid was a third of the corpus.

**How it surfaced (the reusable part).** Not as a failure: wave G's
dead-group exception produced a list of FOUR patterns enumerable
independently of the check, and the check only ever saw three. A check
whose population comes from a pipeline nobody counts cannot report that
the pipeline lost a third of it — the controls-sharing-a-source lesson,
arriving through the shell rather than the compiler.
`run_lookaround_identity.sh` already carried `LC_ALL=C` with a comment
saying it is not a formatting preference; the older script predates it.

**Survey (manager, 2026-08-24 ~23:3x; `grep -c sort` vs `grep -c
LC_ALL=C` over tests/**/run_*.sh):** unguarded — `run_vm_identity.sh`
(fixed by wave G), `run_object_neutrality.sh` (5 sorts, 0 guarded),
`run_backref_diff.sh` (3, 0), `run_codegen_tests.sh` (11, 0),
`run_recursion_identity.sh` (2, 1); and every script reading "sort×3 /
LC_ALL=C×2" (altdiff, endvar/backref/atomic/gstart/wordctx/mlinectx
identity, mrldiff, possdiff, rungdiff) has ONE sort to inspect. Not
every sort is a `-u` over pattern text — the audit decides per site.

**Follow-up (srG, ~23:3x) — WRONG ABOUT ALL FOUR SUITES; CORRECTED AT THE
[DD-14] CLOSE, 2026-08-25 (srClose), BY MEASUREMENT.** It read: "The
IDENTICAL idiom … sits in FOUR DIFFERENTIAL SUITES:
tests/mrl/run_mrl_tests.sh:394, tests/possessify/run_possdiff.sh:241,
tests/counterk/run_counterkdiff.sh:293,
tests/rungselect/run_rungselect_tests.sh:241 — 950 of 2,610 patterns (36%)
silently dropped from each." **Each of those four scripts carries a
top-level `export LC_ALL=C`** — at lines 36, 35, 66 and 34 respectively,
unshadowed, above every sort site — and `git log -S 'export LC_ALL=C'` puts
each export in the commit that CREATED its script (6a2f875, 23684e1,
3b0bf91, b14f369), years of lane-time before this issue was filed. Four
more scripts are in the same already-guarded state (altdiff, mrldiff,
rungdiff, possessify_tests), plus altcls_tests, counterk_tests,
prefilter_tests. So there was no ~57% population growth to harvest in any
of them and no restored differential to triage. **The follow-up was
derived by grepping for the IDIOM and not for the GUARD, which is the
same shape as the defect it was describing: a conclusion drawn from a
pipeline nobody counted.** The read on the DROPPED SIDE below is still
right, and the defect is still real and still current — MEASURED on this
tree 2026-08-25, the corpus extraction gives 1,784 patterns ambient
against 2,758 under `LC_ALL=C` — it simply did not live where the
follow-up said. WHERE IT DID LIVE, found by the close's own per-site
audit: `tests/codegen/run_object_neutrality.sh:75`, the identical idiom
fully unguarded, measured 1,798 ambient against 2,772 under `LC_ALL=C`,
so every object-code-neutrality verdict that script had ever printed was
stated over 65% of the corpus. Fixed at the close, with the measurement in
the site's comment and a stated, floored population (2,772; floor 2,630)
in its summary. AND THE DROPPED SIDE IS THE STRUCTURED
HALF: collation ignores punctuation, so each collision's survivor is the
spelling WITHOUT it and the parenthesised / quantified / assertion-
bearing spelling is the one lost (`(((a)|b){0,4})c`, `((?!(a))z)`, …) —
exactly the shapes the possessify / revdet / counter-K / MRL rungs
exist to exercise. The hazard was ALREADY WRITTEN DOWN ONCE, at
tests/cli/run_cli_tests.sh:786 (`a?+` and `a++` compare equal), and
recurred five times: the "a lesson recorded in one file does not reach
the next author" shape, not a discovery. Each of the four is a one-word
fix that grows a differential's population by ~57% and may surface real
cells — each gets ITS OWN commit and its own triage.

**Remedy — DONE at the [DD-14] close, 2026-08-25 (srClose).** Three
layers, because two of them were already there when the defect recurred
and neither caught it:
1. **Per site.** 51 `sort` sites across 24 scripts gained an `LC_ALL=C`
   prefix (tests/backrefs, tests/bench + bench/compare, tests/codegen ×11,
   tests/harness, tests/known_fail, tests/recursion, tests/spec_mod0 ×3,
   tests/thread). Populations re-measured per site: only
   `run_object_neutrality.sh` LOSES ROWS (1,798 → 2,772); the `find … |
   sort` file lists (177 `.rxt`, 35 `.c`) keep every row but change ORDER
   between locales, which matters wherever a reference build's file order
   has to reproduce.
2. **The general fix (Frank's ruling).** `export LC_ALL=C` at the top of
   `tests/lib/run_group.sh` and `tests/harness/run.sh`, so nothing
   underneath them inherits the ambient locale.
3. **A CHECK, which is the layer that was missing.** `run_codegen_tests.sh`
   sweeps every `tests/**/run_*.sh` for a `sort` used as a command word and
   fails naming any site not guarded at its own site or by an export ABOVE
   it — the position is load-bearing, and the check tests it. Measured
   2026-08-25: 62 sites across 53 scripts, all guarded; floors of 50/40
   make a collapsed sweep a FAILURE rather than a pass. Validated in all
   three directions before landing: green on the tree, RED on an unguarded
   site, RED on a script whose export was moved BELOW its sorts, and RED on
   an empty population.

**Milestone.** [DD-14.CLOSE] item 7 — CLOSED.

(The wrong 2026-08-24 follow-up survey — and the unqualified Survey paragraph above it — was the MANAGER's work, not srG's (srG found the defect; the manager surveyed the exposure and got it wrong); the correction above is the close lane's measurement. Method lesson kept in docs/dev/dev_journal.md and the check-design memory: a grep for the hazard is not a survey of the exposure — check the enclosing scope.)

**Closed 2026-12-23 (lane oldchecks).** The [DD-14.CLOSE] remedy guarded `sort` in `tests/**/run_*.sh` only. Still unguarded: 47 `sort`/`uniq`/`comm` sites in other shell scripts under tests/ and scripts/, all now prefixed `LC_ALL=C`, and the [K35] check reads the shell scripts there for all three commands. Three more, each right behind a `{`, were fixed the same day with the check's list of command positions (review r314 F7; S5252); it does not see a command behind `env`, `timeout` or a full path, nor a script that is neither `.sh`, `.test` nor under scripts/. On the Linux dev box today (glibc 2.43) no population differs between en_US.UTF-8 and C; the live defect was `comm` reading `LC_ALL=C`-sorted files under another collation (GNU comm: 6,227 lines for a 3,161-line difference).

## K36 — FIXED 2026-12-23 (lane stampabi) (2026-08-25, found by r36's engine critic; pre-existing) — `rx_L3` restores read the trail before the call-frame bounds guard

In VM artifacts with subroutine calls, the region-exit restore at `rx_L3`
reads `run->trail[run->resume_stack[run->call_top].trail_mark + 0..2]`
three lines BEFORE `if (rx_call_frame >= run->resume_cap) return
RX_R_INTERNAL;`. If `call_top` were ever `RX_CALL_TOP_NONE` ((size_t)-1)
the guard would report the inconsistency after three wild reads. The
ordering is IDENTICAL at 08ddcbd (pre-[DD-14.FB]); wave FB only changed
the guard's operand. Not reachable by any known pattern (the guard is an
internal-consistency tripwire, never observed firing). Fix: hoist the
guard above the three reads — costs nothing. Owner: the next emit_vm.c
change in that region; not a release blocker.

**Fixed (src/gen/emit_vm.c `vm_region`).** One test, ahead of the restores; the return block's copy is gone. Sibling sites by grep: every other emitted read of the trail, frame and resume stacks tests its index first. Check: `[K36]` in run_codegen_tests.sh. Row S5256.

## K37 — FIXED 2026-08-25 (srRun2, [CHK-1]; found by the manager's battery on 17469b6) — `run_recursion_diff.sh` runs the COMPILER unbounded, and sabotage row S159 makes it loop forever

In the full matrix (PROCS=6) row S159 (`mark-follows-body`, src/opt/atomic.c — pcrec_bref_mark's A_CALL arm descending into u.call.body)
compiled `((?1)*a)` for 49 min 58 s of CPU at 100% before the manager
killed the process by PID: the sabotaged emitter never terminates on that
pattern, and `tests/recursion/run_recursion_diff.sh` invokes `pcrec` with
NO timeout (the D45 wrapper bounds gcc and generated matchers; the
compiler call itself is bare). Two consequences: (a) a non-terminating
sabotaged COMPILER is invisible to the row — no verdict, only a hang
until `make mech`'s own 7200 s gnutimeout would have killed all 180 rows'
evidence; (b) the same hole exists for a real compiler bug reached by any
differential script that calls `pcrec` bare. Fix: wrap every harness
invocation of the compiler in `"$TIMEOUT_BIN"` with a stated budget
(D45's compile budget is the obvious one), and audit every tests/**/*.sh
for bare `build/pcrec` calls (the K35 survey's five pipelines are the
place to start). S159's verdict on this run is whatever the matrix
recorded after the kill (probably DETECTED via the failed arm) — re-run
the row solo after the fix to pin its real signature.
**UPDATE 2026-08-25 ~07:16 (srMech, merged ae9c98c):** the 14 bare
`pcrec` calls in tests/recursion/ are now under `"$TIMEOUT_BIN"
"$(pcrec_timeout_secs)"` (run_recursion_diff.sh 8, run_frame_buffer.sh 3,
run_specimen_identity.sh 3); S159 solo afterwards: DETECTED, corpus 451
fail / 1,239 pass, recdiff 8 / 7 — the hangs are 20 s bounded timeouts,
most failures the back-edge walk overflowing the stack. STILL OPEN, two
halves: (a) run_recursion_diff.sh's generated-code compiles (`$CC
$GENCFLAGS`) and matcher runs (`"$d/t" < cells`) carry NO bound at all
where tests/harness/run.sh bounds both; (b) the survey: 45 files / 347
bare `pcrec` call sites outside tests/recursion/ (tests/cli 124,
codegen 50, ir_listing 16, …; full line-numbered list was kept at the
session scratchpad — regenerate with a grep over tests/**/*.sh). Owner:
the close lane records; a mech/harness lane fixes (one `pcrec_run`
helper sourced everywhere, not 347 edits).

**CLOSED 2026-08-25 (srRun2, continuing srRun's died-mid-task WIP; [CHK-1]
item (a)/(c)).** Both STILL OPEN halves above are done, plus the sweep
tool's own gap the population regeneration found.

`pcrec_run` (`tests/lib/gen_timeout.sh`) is the ONE helper every script
now routes a compiler invocation through — cheap `"$TIMEOUT_BIN"
"$(pcrec_timeout_secs)"` by default (~2.5ms/call, MEASURED), routed
through `scripts/watchdog` instead (~171ms/call, MEASURED — the wall +
tree-RSS + CPU + `build/watchdog.log`-line mechanism `gen_run` already
uses) only when the invocation's own pattern is CALL-BEARING or the
caller passes `--hostile` — that ~68x multiplier is why watchdog is not
the unconditional default, exactly the tradeoff `gen_run`'s own header
already documents for its high-count inner loops.

**The sweep**, regenerated per the ruling's own instruction
(`grep -nE '(^|[^a-zA-Z_/])(build/pcrec|\$PCREC|"\$PCREC")' tests/**/*.sh`,
filtered for comments/assignments/existence-tests/already-guarded lines):
41 remaining bare sites after the manager's 38-file WIP commit landed
(the mechanical sweep tool, `sweep.py`'s `TOKEN_RE`, required command
position after `^ | ; & (` or an if/elif/while/`!` keyword — a set that
does not include `{ `, so every ONE-LINER FUNCTION DEFINITION of the
shape `gen_a() { "$PCREC" ... }` was invisible to it; that shape recurred
9 times, 6 of the 8 `tests/codegen/*_identity.sh` scripts having never
sourced `gen_timeout.sh` at all before this fix). Plus one
`bash -c "... exec \"$PCREC\" ..."` in `tests/cli/run_cli_tests.sh`
case8, bounded with the outer-`"$TIMEOUT_BIN"` shape `gen_cc` already
uses for an arbitrary `bash -c` compile (`pcrec_run`'s function form
cannot reach across that fork). Final population, all 44 touched files
`bash -n` clean: **55 scripts / 427 compiler-token sites, 372 guarded
directly, 31 in a reasoned allowlist (env-var prefixes onto self-
recursive or python-worker invocations, diagnostic messages, argument
passes, a grep pattern string), 0 unaccounted for** — asserted going
forward by `tests/codegen/run_codegen_tests.sh`'s "[K37] THE
BARE-COMPILER-CALL GUARD IS STRUCTURAL" check (floors 40 scripts / 380
sites), validated red (a planted bare call named exactly) then green.

`tests/recursion/run_recursion_diff.sh`'s OTHER half — the `$CC
$GENCFLAGS` compiles and `"$d/t"` matcher runs, 4 and 3 sites — now route
through `gen_cc`/`gen_run` the same way `tests/harness/run.sh` already
does; `make test-recursion` afterward: **10 passed / 0 failed**, wall
4m42s (`§3: 1836 cells`, `§5: 28458 cells`, 0 disagreements either way —
unchanged from before this fix, confirming the bound changed nothing
about the answers). S159 solo (`bash tests/mech/run_sabotage_matrix.sh
S159`) re-run after this fix: see the manager's own re-run for the
current signature — the compiler invocation itself was already bounded
by srMech's earlier fix (merged ae9c98c), so this fix's own contribution
to that row is the downstream compile/run bound, not the hang itself.

**NOT FIXED, a genuinely separate finding this sweep surfaced and did NOT
silently absorb**: `tests/registry/compliance_section.py` and
`tests/vm/vm_oracle.py` both call the compiler via python's
`subprocess.run()` with NO `timeout=` at all
(`tests/recursion/run_lookbehind_call_sweep.py`'s `pcrec_compile()`
likewise) — the identical S159-class hazard, one level down, outside a
textual sweep over bash source and outside this ruling's own stated scope
(a grep over `tests/**/*.sh`). `tests/fuzz/fuzz.py`'s own compiler calls,
by contrast, already carry `PCREC_TIMEOUT` throughout. A K37b candidate,
not created here.

## K38 — FIXED 2026-08-26 (srK38) — the VM emitter's fixed-size NAME BUFFERS truncate identifiers at long prefixes: an artifact with a 60-character prefix (the documented maximum) does not compile

**Symptom.** `build/pcrec -p p1234…(60 chars) --engine=vm --features all
-o x.c 'a(b)+c'` emits C in which several `<prefix>_…` identifiers are
cut short (`…_sp` → `…234`, a class-guard expression loses its `]`), so
`gcc` fails with "undeclared" / "expected ']'". `cli/main.c`'s
`valid_prefix` and `src/core/limits.h`'s `PCREC_MAX_PREFIX_LEN = 60`
accept the prefix; docs/spec/cli.md §1 promises it. The DFA path was not
checked; a short prefix (`rx`) is byte-identical to before.

**Cause.** src/gen/emit_vm.c builds emitted names into fixed buffers —
`char nm[48]` (~:864, ~:2695), `entrypos[32]` (~:3085), and until
2026-08-26 `frames_sentinel[64]` (srTier's, fixed at the same time:
`PCREC_MAX_PREFIX_LEN + 32`) — via `snprintf`, which truncates silently.
gcc's `-Wformat-truncation` flagged only the sentinel because the
others are built through helpers it cannot see through.

**Class.** A miscompile (not a give-up) reachable only through a
prefix longer than any test uses — every corpus artifact is `rx`. The
spec's promise is exact (cli.md §1) and false at the boundary.

**Fix (general).** Size every emitted-name buffer from
`PCREC_MAX_PREFIX_LEN` (one macro for "a prefixed name": limit + the
longest suffix + NUL), sweep `emit_vm.c`/`emit_dfa.c` for `char
[a-z_]+\[[0-9]+\]` buffers that receive a prefix, and add a tests/cli
case that emits AND COMPILES a 60-character-prefix artifact on both
engines (a spec-first witness: the promise is the test). Sonnet-sized;
not started.

**FIXED 2026-08-26 (srK38).** `src/core/limits.h` gains
`PCREC_MAX_EMIT_NAME_LEN = PCREC_MAX_PREFIX_LEN + 96` (one macro for
every buffer that builds an emitted name/sub-expression from the prefix,
sized generously over the worst OBSERVED content — a slot expression,
`<prefix>_<slot-name>`, at up to 108 bytes at the 60-char maximum).
Reproduced FIRST with a real 60-char prefix run through `gcc -Wall
-Wextra` (case3's own pattern `'a'` was too small to reach any of it),
which found the family the symptom above only guessed at: `nm[48]` and
`entrypos[32]` (named in the original report) turned out NOT to carry
the prefix and needed no change; the real offenders were `vm_slot_expr`'s
caller-supplied `sl[64]` (×2, the lookaround/lookbehind restore sites —
this is the `…_sp` → `…234` truncation the symptom described, though the
manager's diagnosis of WHICH buffer misattributed it), the possessive/lazy
span-cursor family (`byte[64]`, `cx[64]` ×2, `cur[64]`, `val[96]` ×2), the
reverse-deterministic rung's `rv[80]`/`cur[96]`, `byte[80]`
(`subject[<rv-cursor> - 1]`), and — the sharpest finding — `ga[64]`/
`gs[64]` (`%s_revdet_group_span`/`%s_revdet_group_seen`) truncating to the
IDENTICAL wrong string (both share their first 18 suffix bytes), which is
why the group-span WRITE and the group-seen FLAG collapsed onto one name
in the emitted C, and why `val[64]` in the separate recovery loop (same
formula) never showed as a DISTINCT gcc error — its truncated text was
byte-for-byte `ga`'s, and gcc reports an undeclared identifier once per
function. `emit_dfa.c`'s one prefix-carrying buffer (`residual[96]`,
`<prefix>_next_pos`) was never observed truncating (a DFA-engine sweep
with a 60-char prefix compiled clean) but was widened to the same macro
for consistency rather than left on its own hand-picked size. Widening
`rv`/`cur` also moved gcc's OWN `-Wformat-truncation` worst-case estimate
for two downstream buffers that embed them (`pv[112]`, `cnt[192]` ×2,
both revdet frame-mark/prev-position sites) past their old sizes — a
second-order effect of generous sizing, fixed by widening those two
alongside. Output is BYTE-IDENTICAL for every in-range prefix: swept
1,784 corpus patterns × {`"rx"`, a 1-char prefix} × {auto, vm} = 7,136
compiles, reference binary vs fixed binary, 0 differences (stdout/
stderr/exit code all compared). Witness: tests/cli/run_cli_tests.sh
case17 (two rich patterns — one exercising every confirmed VM buffer in
one compile via a lookbehind+lookahead+backreference+possessive+captured-
span+captured-alternation pattern, one DFA-only — at both the 60-char
and 1-char prefix boundaries, both engines); verified DETECTING by
running the harness against a pre-fix binary: the VM/60-char cell goes
red with exactly this issue's symptom (undeclared `_SL`, `expected ']'`,
undeclared `_re`/`_rv`) while the DFA and 1-char cells correctly stay
green. `make test-codegen` and `make test-cli` green afterward
(287/287 CLI cases, `make strict` clean).

## K39 — RE-SCOPED, NOT CLOSED (2026-08-29, Frank's ruling B) — count-BOUNDED at the default, count-INDEPENDENT under `-fprefilter-collapse`; the VM HYBRID's inlined DFA prefilter SCALES WITH A BOUNDED-REPEAT COUNT: `((a)|b){0,4000}c` emits 1,994 lines at the default vs 869 for `{0,400}`, while the VM body itself is count-independent (573 lines at any count with the prefilter off)

**Symptom.** MEASURED at 32890e2 (before the day's scaffolding): default
engine (auto = VM + hybrid prefilter) `{0,400}` 869 lines, `{0,4000}`
1,994 lines, `{0,40000}` refused (NFA state cap 131,072 — the pattern's
own NFA, a different limit); `--engine=vm` (prefilter none) 573 lines
for every count; `-fno-prefilter` likewise. The 1,125-line difference is
the inlined DFA scan of the prefilter, which is built from a language
that carries the repeat count.

**Why it matters.** [ENG-BREP]'s claim — the counter rung makes the
count irrelevant to the emitted size — is true of the VM body and FALSE
of the default artifact; the two size checks (tests/vm, tests/codegen/
run_ir_listing.sh) asserted `lines < 2000` and passed by 6 lines of
slack until [OPT-1]/[DD-13c]'s six scaffolding lines consumed it
(2026-08-26 battery). Both checks now compare `{0,4000}` against
`{0,400}` with the prefilter denied (the claim) and PRINT the auto sizes
(this issue). Cost: compile time + artifact size proportional to the
count for every hybrid VM artifact with a bounded repeat.

**Fix candidate ([OPT-4], not started).** A candidate-start prefilter
only needs "can a match BEGIN here" — a count-INDEPENDENT language (the
pattern's first-byte class / a count-collapsed pattern, e.g. the repeat
lowered to `{0,1}` or `*` for prefilter purposes). Building the hybrid's
DFA from that instead of the full pattern would make the artifact
count-independent again and shrink compile time; the identity gates
(answers unchanged; a prefilter is answer-identity-preserving by D46's
rule) are the control. A loop item: charter from a bench row that shows
the cost, per D77.

---

**CLOSED 2026-08-29 by [OPT-4], and this is what closed it.** The fix candidate
above is what was built, in the second of its two forms: above a measured
budget the hybrid's forward AND reverse machines are built from the
count-collapsed lowering — every `A_REP` with `rmin > 1 || rmax > 1` as
`X{min(rmin,1),}` — a superset whose soundness proof never mentions the count
(`docs/design/prefilter_count_independence.md` §3). It acts on the LOWERING,
upstream of both directions, because this issue's own one-line diagnosis
undercounted the population: for `((a)|b){0,400}c` the `Sigma*` wrap absorbs
the bound and only the REVERSE machine carries the count, while
`foo((a)|b){0,1000}bar` carries it in both, so a fix confined to one direction
would have missed half the corpus.

**THE SYMPTOM, RE-MEASURED at the close.** This issue was filed on `{0,400}`
against `{0,4000}` at 869 and 1,994 lines. At the default today both artifacts
are **1,026 lines — delta 0** — and in bytes 22,728 against 22,731 code bytes,
the three-byte difference being the literal `400` against `4000` in the emitted
prose. With `-fno-prefilter-collapse` the same pair is 1,225 against 3,025
lines, which is this issue's defect intact and is the control proving the
equality above is the collapse rather than an artefact.

**Held by a check, not by this entry.** `tests/codegen/run_prefilter_collapse.sh`
asserts the count-independence on the DEFAULT artifact (the one a user gets)
with its failing-direction control, the stamp against BYTES over seven
witnesses, the H3 ceiling consequence on every collapsed corpus artifact, the
macro's IFF over 2,772 patterns, and a form census that bands the population on
both sides. 36 assertions, all green at d4d439e.

**Costs, measured rather than waived** (`docs/spec/tuning.md` §2.17's table and
the design note §7): the collapse buys size and compile time and it PAYS in
candidate starts — the named worst case, `((a)|b){0,400}c` on 100,000 `a` then
`c`, runs 9.24 s / 99,601 VM attempts collapsed against 0.000011 s / 1 attempt
exact, same answer. `-fno-prefilter-collapse` recovers today's artifact byte
for byte, and `-fprefilter-collapse` forces the collapse below the knee.

**RE-OPENED AS RE-SCOPED, 2026-08-29, BY FRANK'S RULING B — read this instead
of the paragraph above it.** The close above was measured against the KNEE
default (collapse whenever the exact NFA exceeded 128 states). The merge
battery then found what that default cost, on a corpus cell rather than on a
benchmark: `(a{1,3}){65}` in `tests/base/d27_k23_ambiguous_decomposition.rxt`
collapsed at 392 exact NFA states, lost its `prefilter-window` ceiling, and
went from answering `0,100 90,100` in 0.00 s to returning `PCREC_ERR_STEPS`
after **13.34 s** on its broken-run subjects. Answer identity was not violated
(D46 is about an unbounded step budget) but a documented caller-visible bound
was, on a pattern that compiled fine.

Frank re-ruled the default to **B, fallback-only**, and K39's status follows:

- **At the DEFAULT the artifact is count-BOUNDED, by the emitted-size CAPS
  and nothing else.** The prefilter is the pattern's own language; when the
  caps refuse the resulting artifact, `compile_driver` retries once with the
  count-collapsed prefilter and ships that instead. So the size still moves
  with the count — `((a)|b){0,4000}c` is larger than `{0,400}` — but it cannot
  run away, because the cap is what triggers the retry.
- **Count-INDEPENDENCE is reachable, under `-fprefilter-collapse`**, which
  collapses wherever a collapsible repeat exists. That is the flag's whole
  purpose now.
- So K39's symptom is BOUNDED rather than removed, and the issue is re-scoped
  rather than closed. `tests/codegen/run_prefilter_collapse.sh` §1 asserts both
  halves separately, which is the shape of the ruling: the force cell proves
  count-independence, the default cell proves a capped artifact still ships.

The knee is deleted — there is no `PCREC_PREFILTER_EXACT_NFA_STATES` any more
and deliberately nothing in its place, because under ruling B the caps are the
only quantity that decides. The bar sweep that chose 128 is kept in
`docs/design/prefilter_count_independence.md` §4 as the record of a decision
that was REVERSED, and §10 carries the ruling chain (A, the corpus regression,
B).

## K40 — CLOSED 2026-08-28 (lane sel1) — under `--engine=auto`, a DFA build that overflows a cap REFUSES the whole compile instead of falling back to the VM, even when the pattern's own DFA-erasure is only being built as the VM's auto-selected PREFILTER MERGE-REVIEW LANDING FIX (manager, 2026-08-28, on f75a33f): the retry left the refused build's diagnostic in `err->msg`, so a successful fallback returned 0 beside "pattern too complex…" (library probe: rc=0, msg set); `compile_driver` now clears `err` on the retry path — probe rc=0, msg empty.

**Symptom.** `build/pcrec -p rx --features all --engine=auto -o out.c
'\b(?:ERROR|FATAL|CRIT)\b.{0,200}?\b(?:timeout|timed out|refused|denied|
unreachable)\b'` refused "pattern too complex for the DFA engine (>32000
states; try --engine=vm)" in 0.52 s; `--engine=vm` (no prefilter) compiled
the same pattern in 0.00 s. Reproduced on main c60679b, filed as plan row
[SEL-1] (bench O-7 item 6, ask iii; Frank ruled 2026-08-28).

**Cause.** `src/opt/select_engine.c` chooses an engine (and, for a VM
choice under `auto`, derives whether to attach a capture-erased DFA
prefilter) from the AST ALONE, before any automaton exists — it has no way
to know a cap will overflow. `src/core/compile.c` then built the DFA pair
unconditionally whenever `fit.chosen == ENGM_DFA || fit.prefilter`, and
`src/ir/dfa.c`'s two "pattern too complex" `pcrec_ctx_fail` sites `longjmp`
straight to the ONE recovery point in the compiler (`compile_driver`'s
`setjmp`), aborting the whole compile — including a case where the DFA
being built was never the chosen ENGINE at all, only an auto-selected
optimisation (the prefilter) that D46/§4.7 already documents as safe to
drop (a backreference or a subroutine call already drop it the same way,
for a different reason).

**Class.** A resource refusal reached through the WRONG mechanism (D22's
kind of refusal, delivered as if it were a construct the engine cannot
honour) rather than a miscompile — every answer pcrec DID produce for this
pattern family was correct; the defect is a compile that should have
succeeded and did not.

**Fix.** `Ctx` gains `dfa_disabled`/`dfa_overflowed`/`dfa_overflow_why`
(`src/core/internal.h`; the last two set by the two `dfa.c` sites,
unconditionally and cheaply, immediately before their existing `pcrec_ctx_fail`
— the diagnostic text for `--engine=dfa`/`-fprefilter` is UNCHANGED).
`compile_driver` (`src/core/compile.c`) becomes a bounded ONE-SHOT RETRY
loop (`COMPILE_MAX_ATTEMPTS = 2`) around the existing single `setjmp`: on
an eligible overflow (`cx.dfa_overflowed`, `--engine=auto`, no
`-fprefilter`) it reruns the whole pipeline once with `dfa_disabled` set.
`src/opt/select_engine.c` gains one more row in its existing
`forces_captures`/`forces_registry` fixpoint, `forces_dfa_overflow`
(excludes `ENGM_DFA` and supplies `RX_ENGINE_WHY`'s text when
`dfa_disabled`), and the SAME flag folds into the prefilter derivation
(`has_bref || has_call || cx->dfa_disabled` all silently drop it) — one
mechanism, not a try/catch at the `pcrec_ctx_fail` site and not a second
selector. `src/gen/emit_vm.c`'s `--emit-ir` listing gets its own arm for
the same reason the backreference/call routes needed one ([M6.5.2]/[DD-14
wave E]'s precedent): without it, a dropped auto-selected-prefilter's `;
prefilter` line falsely named `--engine=vm`. Verified: the witness now
compiles under `auto` (`RX_ENGINE "vm"`, `RX_ENGINE_WHY "dfa overflowed:
>32000 states..."`, `RX_VM_PREFILTER "none"`
— **`"none"` was true when this was written and is not any more: [OPT-4] STEP 3
(2026-08-29) put a rung BEFORE the drop, so this same witness now stamps
`RX_VM_PREFILTER "hybrid"` / `LANG "count-collapsed"` /
`LANG_WHY "dfa overflow retry, exact nfa 462"` and runs 2.4-3.4x faster on the
bench's throughput subjects. The rest of this entry is unaffected: the ENGINE
fallback K40 describes is exactly what still happens, and the drop remains the
outcome when the collapsed machine overflows too or when
`-fno-prefilter-collapse` is passed. See docs/spec/tuning.md §2.5**); `--engine=dfa` and
`--engine=vm -fprefilter` still refuse with the unchanged diagnostic;
`tests/base/k18_cost_gates.rxt`'s fuzz-found witness (a DIFFERENT pattern
that hits the same cap, with a live capture so the VM was already chosen
and only its auto-prefilter overflowed) moved from a `perr` block to two
oracle-verified match cases for the identical reason. `make strict` clean;
targeted `tests/vm`, `tests/prefilter`, `tests/cli`, `tests/codegen/
run_dfa_stamps.sh`, and the full `tests/base/` corpus (3,603/3,603) all
green; a targeted `-fsanitize=address,undefined` build of the compiler
showed no leak/UB on the retry path. The full `make test` battery was not
run by this lane (box rule: one heavy suite at a time; flagged for the
manager to run at merge).

## K41 — CLOSED 2026-08-29 ([OPT-4] STEP 3, lane opt4b) — both witnesses now compile under the DEFAULT caps; the entry below is the [ART-SIZE] disposition it was closed from

**[ART-SIZE]'S DISPOSITION, read this before the original entry below.** The
emitted-size caps and the unroll ladder (D84; `docs/design/
artifact_size_term.md`) change what both witnesses do, by DIFFERENT
mechanisms, and the distinction is the point:

- **Witness 1 is FIXED.** Its size IS counter-rung body replication, which is
  exactly what the size term's ladder acts on: the term selects `K=1` and the
  artifact goes from **2,004,449 bytes to 116,511** (comment-excluded
  1,719,349 → 87,118), with gcc's own cost following it from 55.13 s to about
  1 s. It compiles, it is no longer oversize, and it re-enters the fuzz gate's
  ordinary accept/compare population.
- **Witness 2 is REFUSED, not fixed.** Its size is its PREFILTER — 3,108
  computed-goto states and 34,188 jump-table entries against only 552 VM nodes
  — which `K` cannot touch (K=1 saves 8.7 %). Both caps refuse it: 670,650
  code bytes against a 500,000 limit and 1,220,606 total against 1,000,000.
  That is the correct outcome (it costs gcc **66.92 s at -O2**, 6.7× D45's
  budget) but it is a REFUSAL, and the pattern that produced it is still a
  pattern pcrec cannot compile.

**RE-CHECKED AND CLOSED 2026-08-29 per this row's own revisit clause, from a
gate RUN.** [OPT-4] shrank witness 2's prefilter, which is exactly the trigger
the clause named, and the outcome is measured rather than predicted:

- **Witness 2 is ACCEPTED under the DEFAULT caps.** Its exact forward NFA is
  3,423 states against a budget of 128, so the prefilter is built from the
  count-collapsed language and the artifact goes from **671,039 code bytes
  (REFUSED)** to **152,302 ACCEPTED** — 189,701 total against the 1,000,000
  limit — stamping `RX_ENGINE "vm"`,
  `RX_VM_PREFILTER_LANG "count-collapsed"`,
  `RX_VM_PREFILTER_LANG_WHY "exact nfa 3423 > 128"`. gcc `-O2 -c` falls from
  **66.92 s to 2.04 s** (99 MB), comfortably inside D45's budget. The design
  note predicted ~158,601 code bytes before the code existed; the actual is
  within 4 %.
- **The mechanism is confirmed, not merely correlated.** Compiling the same
  witness with `-fno-prefilter-collapse` still REFUSES, with the identical
  671,039-byte message. The prefilter was the cost, the collapse is what
  removed it, and the deny flag reproduces the defect on demand.
- **It is not just smaller, it is RIGHT.** With witness 2 back in the fuzz
  gate's accept/compare population, `content divergences` and `accept/reject
  divergences` are both still **0** across all 15 of its subjects. A superset
  prefilter that had broken H1 (sound rejection) or H2 (start is a lower
  bound) would surface there and essentially nowhere else in the suite.

**THE GATE PINS MOVED, RE-DERIVED FROM A RUN** (not from the arithmetic that
predicted them), and witness 2 leaves the oversize/refusal accounting by a
THIRD route — not fixed by a smaller body like witness 1, not refused like its
own previous state, but compiled: `both accept` 182 -> **183**,
`emitted-size cap` 1 -> **0**, `subject pairs compared` 2730 -> **2745**,
`oracle inconclusive` 3 -> **3** (unchanged). The `emitted-size cap` bucket is
pinned at 0 rather than deleted: it and its diversion still exist and still
matter, and a pin of 0 is the statement that at this fixed seed nothing
currently refuses — a fact that can regress.

**What remains true and is NOT closed by this.** Witness 1's shape (counter-rung
body replication) is fixed by [ART-SIZE]'s ladder, not by this row, and the
underlying VM lowering still replicates for nested bounded repeats — the caps
are what stand between that and a gcc the user waits on. K41 is closed because
both of its witnesses compile within the documented budgets, not because the
lowering became cheap.

**STILL CLOSED AFTER FRANK'S RULING B (2026-08-29), BY A DIFFERENT MECHANISM,
AND THAT IS THE INTERESTING PART.** The close above was measured under the knee
default, where witness 2 collapsed because its exact NFA was 3,423 states.
Ruling B deleted the knee, so nothing about this pattern's SHAPE makes it
collapse any more — instead the exact artifact is built, the code cap REFUSES
it at 670,952 bytes, and `compile_driver`'s size rung retries with the
collapsed prefilter and ships it. The artifact stamps
`RX_VM_PREFILTER_LANG_WHY "size cap retry, exact 670952 > 500000"`, which is
the rung naming the comparison that triggered it.

So the outcome is unchanged and the reason is better: witness 2 is rescued
because its artifact was too big, which is what K41 was always about, rather
than because a state count crossed a threshold that had nothing to do with the
cap. `-fno-prefilter-collapse` still refuses it — that flag now denies the
rungs, and observing this refusal is the main thing it buys a caller.

**PROVED FROM A GATE RUN, not from arithmetic** (the manager's standing rule
for this row): `tests/fuzz/run_capturediff_gate.sh` PASSES with every pinned
count unchanged — `both accept` 183, `emitted-size cap` 0, `subject pairs
compared` 2745, `oracle inconclusive` 3 — and `content divergences` and
`accept/reject divergences` are both still **0**. Witness 2 is in the compare
population and answers identically to PCRE2 on all 15 of its subjects under the
new mechanism, which is the evidence the size rung produces a correct artifact
and not merely a small one.

---

**The [ART-SIZE] disposition, kept because it is what the close was measured
from.** K41 was re-scoped rather than closed at that point: Its original fix direction — "a
VM-side emitted-PROGRAM-SIZE cap in `src/core/limits.h`, refusing before
emission" — is built, and the caps refuse just before the file is written
rather than before emission (there is no pre-emission node count; see the
design note's §2.2a). What remains open is witness 2's MECHANISM: the VM
hybrid's inlined prefilter scaling with a bounded-repeat count, which is
**[OPT-4]/K39's** to shrink. D84's own revisit clause says witness 2 should
pass under the default caps once [OPT-4] lands, and that is the trigger to
re-check this row and the gate pin below.

**THE FUZZ-GATE PIN MOVES 2 → 0, AND NOT BECAUSE THE SHAPES DISAPPEARED.**
`tests/fuzz/fuzz.py` classifies the oversize bucket by emitted `.c` size
alone, so witness 1 leaves it by SHRINKING (116,511 bytes, an order of
magnitude under the 1,000,000 classifier) and witness 2 leaves it by being
REFUSED (there is no artifact to classify). Re-derive the coupled counts from
a gate RUN rather than by arithmetic — witness 1 re-enters the accept/compare
population and witness 2 does not — and note that a refusal needs its own
bucket: `fuzz.py` gained `size_cap` on `state_cap`'s precedent, because a
documented ceiling doing its job is not an accept/reject divergence and would
otherwise be counted as one.

**CROSS-REFERENCE (2026-09-22, lane closefold, [BACKLOG-TRIAGE]'s close/fold
pass):** the rung-scoped `ESEL_DECLINED_NULLABLE` value this row's
`compile_driver` size-cap retry produces has its own documented, unwitnessed
retry-path gap — Frank ruled "WAIT FOR A WITNESS — no row, no hunt" on it
(2026-09-03), impact bounded to performance only. The closed plan row is
archived at `docs/dev/plan_completed.md` under `[OPT-4.2]`; nothing here
changed by that ruling.

---

## K41 — the ORIGINAL entry (2026-08-28, found by the manager's [SEL-1] landing battery, tests/fuzz/run_capturediff_gate.sh) — a VM artifact for a deeply-nested, wide bounded-repeat pattern can exceed D45's gcc compile-time budget, and [SEL-1] is what UNHID it rather than caused it

**Symptom, identified by the deterministic property (manager correction,
2026-08-28): SIZE, not gcc's CPU-time outcome on a given box.** The VM
artifact for a deeply-nested, wide bounded-repeat pattern can emit a `.c`
file well past 1,000,000 bytes — `tests/fuzz/fuzz.py`'s own
`K41_OVERSIZE_BYTES` threshold, checked BEFORE and INDEPENDENTLY of
whether gcc happens to compile it in time on a given box (a fixed
CPU-second `ulimit` against box speed is timing-sensitive; the emitted
artifact's byte count is not — deterministic per `--seed`, the property
this bucket is now classified by, verified byte-identical across three
consecutive runs of the gate). At the fuzz gate's fixed `--seed 1
--patterns 300` slice, exactly TWO patterns cross the threshold:

    1{1,}b1{0}1{2,3}?|(c0{1}.)|((\n.*|.{2}|(?:a{2,3}|0{0,30}cc|c{0,3}bc{2,3}){1,}){5,10}.{2,}|[a-c-e]{1,}?|a$b){28,30}[a-z0-9]{28,30}(\n[^abc]{28,30}?){1,}

(2,004,449 bytes at this measurement — close to, not identical to, an
earlier 2,004,778-byte reading; harmless drift from unrelated emitter
changes between measurements, not a second finding) and

    (?:(0{28,30}|[\n\t]?(?:c{1}?c{28,30}?a|1{1,}a{0,30}0|c){5,10}?\n){0,3}?b[\x6]|[^abc]b(0{2,}[\]]|(b{0,30}a??|a{0,3}?\n)[-a]|^))a?|a(\n{1,2}b{1,2}|0)??a{0,30}$

(1,250,766 bytes) — the second pattern was invisible to the gate's
earlier, gcc-error-text-based classification because it happens to
compile within this box's gcc budget today, so it never produced a
`GCC-FAIL` line at all; it would have gone on being silently compared
like any ordinary pattern despite being every bit as oversize as the
first. This is the concrete case for classifying by size: **gcc's own
compile outcome is a CONSEQUENCE on a given box, not the defining
symptom** — the first witness has been observed both ways (see below),
and the second compiles fine on the landing box but is not thereby "not
K41". `--engine=auto` compiles the first witness (`RX_ENGINE "vm"`,
`RX_ENGINE_WHY "capture group at pattern offset 18"`, `RX_VM_PREFILTER
"none"`); `--engine=vm` produces the byte-identical artifact. Manually
forcing `gcc -O2 -c` on that artifact (a higher optimization level than
the fuzz harness's own `-O0` default) reports `gcc: internal compiler
error: CPU time limit exceeded`, MEASURED: 52.9 s / 540 MB — the
consequence, on that box at that optimization level, of the artifact's
size, not an independent fact about the pattern.

**Cause.** The pattern's `{28,30}`-repeated alternation over a nested
`{5,10}`-repeated body replicates enormously under the VM's bounded-repeat
lowering (`docs/design/backtracking_vm/engine_m4.md` §3.3: no counter, no suppression test
— [ENG-BREP]'s counter rung does not reach every nested shape), and
nothing in `src/gen/emit_vm.c` bounds the emitted PROGRAM SIZE the way
`src/core/limits.h`'s DFA-side caps bound state counts. Before [SEL-1] this
specific pattern's auto-selected PREFILTER's capture-erased DFA overflowed
`PCREC_MAX_DFA_STATES_TABLE` first and the compile REFUSED — so the VM body
that gcc chokes on was never emitted at all. [SEL-1] (K40) makes that
overflow a fallback rather than a refusal, so the VM artifact now ships,
and IT is what exceeds D45's gcc budget. This is not a defect in [SEL-1]'s
own mechanism (every answer the VM artifact WOULD produce, if gcc could
finish, is correct) — it is a pre-existing VM-emission gap the DFA
refusal happened to mask for this one shape, discovered because the mask
came off.

**Class.** A TEST-HARNESS-VISIBLE resource limit (D45's gcc compile-time
budget), not a pcrec correctness defect and not a caller-visible refusal —
`build/pcrec` itself compiles the pattern in well under a second; the cost
is entirely in gcc's own back end compiling the emitted C.

**Fix direction, chartered separately (not built here).** A VM-side
emitted-PROGRAM-SIZE cap in `src/core/limits.h`, refusing before emission
the way the DFA-side caps already refuse before emission — `PCREC_MAX_VM_
NODES`/`PCREC_MAX_VM_REPEAT_COPIES`/`PCREC_MAX_VM_REPLICATION_PRODUCT`
bound the same family already but did not catch this shape; the new
budget needs its own measurement of where a legitimate pattern's emitted
size tops out, the same way K7/[M4.7b]'s subset-element budget was sized
from a measured corpus maximum rather than guessed.

**Interim handling (this lane, `tests/fuzz/run_capturediff_gate.sh`),
REVISED 2026-08-28 (manager correction).** An earlier version of this
handling classified the gate's K41 bucket by grepping gcc's own error
text ("CPU time limit exceeded" / "internal compiler error") — rejected
as a flaky gate design: a bucket pinned at exactly 1 that reads 0 or 1
depending on whether gcc crosses its fixed CPU-second `ulimit` by a
couple of seconds is red on one box and green on another, and trains
reviewers to ignore it. `tests/fuzz/fuzz.py` now classifies "K41 oversize
artifact" by the emitted `.c`'s byte SIZE alone (`K41_OVERSIZE_BYTES`,
checked before and independently of gcc), which is fully deterministic
per `--seed` — verified byte-identical across three consecutive solo
runs of the gate. That bucket is pinned to EXACTLY 2 (both witnesses
above), asserted separately from the ordinary "gcc compile fails" bucket
(pinned at 0 — a gcc failure OUTSIDE the size-classified bucket stays a
real FAILURE, never absorbed by this row's allowance). gcc's own outcome
on each oversize witness (compiled / over-budget) is read from fuzz.py's
summary as INFORMATION ONLY, printed with the witness pattern named
(`K41-WITNESS pattern=... size=... gcc=...`) but never a pass/fail
signal — this design has no bucket left whose correctness depends on
gcc's CPU-time luck. Pulling both witnesses fully out of the ordinary
accept/compare pipeline also moved three other pinned counts
arithmetically (both accept 183->181, subject pairs compared 2745->2715,
oracle inconclusive 3->0 — see `run_capturediff_gate.sh`'s own EXPECT
comment for the derivation). A movement of the K41 bucket to 0 means
neither witness reaches its shape any more (K41 closed, or the
generator/seed changed — re-derive, do not silently widen); a movement
above 2 means a NEW pattern is oversize and the gate stays RED naming
it, with the count, the witness pattern, and this K-row cited in the
failure message — never a silent allowlist.

## K42 — STRUCTURAL RESIDUAL (acknowledged by Frank 2026-08-30, D89 item 5): composition's absolute references and colliding names have NO EXTERNAL ORACLE

[DD-13b.W1]'s composer re-bases a library's group numbers into the
caller's space (w1_impl.md §2.5) and resolves name collisions by lexical
scope (D87). libpcre2 can check the COMPOSED TEXT's capture count and
ovector (check W-8), but only over the population W-1 generates — and a
D27-blinded test author shares exactly those oracles, so blinding buys
no independence here. The controls that exist: the composed text is
itself an independent re-derivation the composer is compared against
(F10), and the identity gate. This is a limit of the test surface, not
a known miscompile; it is recorded so that a future "W-8 is green"
claim is read at its true scope (W-1's population) and not as proof
over absolute references or collisions in general. Not [DD-13b.W1.3]'s
to discharge. Closes when an oracle independent of pcrec's own
composer exists (a second composer, or PCRE2 gaining library
composition — neither planned).

## K43 — INFRASTRUCTURE (2026-09-01, forty-ninth session, found by battery 8's `make test LINTGEN=1` stage): the LINTGEN axis is RED on this box's gcc 15 — `-fanalyzer` false positives (CWE-457) on VM artifacts whose driver calls the anchored entry, plus the traced-artifact and rung-boundary build cases **DIRECTION (b) REFUTED BY MEASUREMENT (2026-09-03 22:0x EDT, lane edge1, gcc 15.2.0 -O1 -Wall -Wextra -Werror -fanalyzer, 30 patterns, two arms): the designated-range initializer fixes K43's own site (7 artifacts error → clean) and CREATES a second, distinct CWE-457 at the TRAIL REWIND (`slot_values[run->trail[run->trail_depth].slot_index] = …`; 2 artifacts clean → error: `((a)|b)*`, `(?:(a)|(b))*c`) — making the slot array provably initialized lets the analyzer push into the rewind loop, where nothing proves entries below trail_depth were written; the same trick would be the O(cap) per-call page-touch [OPT-1] removed. main and the branch are exact inverses on `(a*)*` vs `((a)|b)*`; LINTGEN is red either way, and (b) costs 578 B on every VM artifact (moving [ART-SIZE]'s bar). RULED (manager, pending Frank): (b) DROPPED from lane/edge1 (the branch is [OPT-EDGE] STEP 1 alone); K43 returns to Frank with the live options (a) per-site suppressions / a documented exclusion list, (c) a newer gcc.** **RULED (a) 2026-09-04 08:4x (Frank; D95): a documented exclusion list in the LINTGEN runner naming the false-positive shapes with the diagnosis beside each; the accepted risk recorded in D95; re-measured whenever gcc moves; K48 lands in the same pass.**

`make test LINTGEN=1` fails in five sections (encseam, vm, registry's
definitions-oracle, codegen's [DD-14.FB] --trace check, cli before its
witness moved) with `-Werror=analyzer-use-of-uninitialized-value` at
`RX_SET`'s trail-save line (`run->trail[...].saved_value =
slot_values[(slot_)]`) inside `<prefix>_match_anchored`.

**MEASURED FALSE POSITIVE, and PRE-EXISTING**: `<prefix>_run_state_init`
initializes every slot (`for (i = 0; i < NSLOTS; i++) slot_values[i] =
PCREC_UNSET;`) before any program byte runs, so the flagged read is
covered; gcc 15's analyzer cannot prove the loop covers the index through
these drivers' call shapes. Reproduced IDENTICALLY on the pre-merge tree
(e8ef9c8 archive build: `pcrec -p fa -o fa.c '(a*)*'` + the encseam
find-all driver + `-fanalyzer -Werror` = the same CWE-457 at the same
macro), so the cc/o42 merges did not cause it — battery 8's stage was
simply the first in some time to actually exercise LINTGEN over these
sections (the ruling in docs/testing.md "Battery integration" says
battery-grade `make test` adopts LINTGEN=1; recent green batteries
evidently ran it plain, or gcc's analyzer has moved since SAN-1's
2026-08-13 measurement — R5-Q1's "a newer gcc's new opinion" applied to
the analyzer axis).

**Interim disposition (manager, 2026-09-01): the battery's test stage
runs PLAIN `make test`; LINTGEN=1 stays opt-in and is expected red on
gcc 15 until this entry is fixed.** **RULED (Frank, 2026-09-03): direction (b) — make the init PROVABLE in the emitted code (a designated-range initializer for the slot array in place of the loop, same runtime cost, an emitted-bytes change riding the next abi event — lane B of the 2026-09-03 evening wave), acceptance = `make test LINTGEN=1` green on gcc 15; then LINTGEN returns to the battery's test stage.** Fix directions, unruled: (a) per-site
`-fanalyzer` suppressions or a documented exclusion list for the known
driver shapes; (b) an emitted-code change making the init provable
(e.g. `= {0}`-style aggregate init — an abi-relevant emitted-bytes
change, D76); (c) revisit on a newer gcc. Repro:
`build/pcrec -p fa -o fa.c '(a*)*' && gcc -O1 -std=gnu11 -Wall -Wextra
-Werror -fanalyzer -Itests/encseam -o drv tests/encseam/findall_driver.c
fa.c`.

## K44 — INFRASTRUCTURE (2026-09-01, forty-ninth session, batteries 8b/8c/w12): ONE load-marginal compile cell reds full-parallelism batteries, green solo every time — counterk.rxt:1807's `((a)|ab){4000}c`

Three consecutive full `make -k -j12 test` runs (batteries 8b, 8c, and
w12's) each failed EXACTLY ONE corpus cell on a compile-time wall/CPU
budget, and in three of three diagnoses the cell was GREEN SOLO with its
compile cost UNCHANGED against the pre-merge tree: counterk.rxt:1807
(`((a)|ab){4000}c`, pcrec-compile exit 124; 3.06 s solo vs 3.31 s
pre-merge) twice, and tests/resource's `(a|b){0,30000}` 45 s-CPU
watchdog once (30/30 solo). Mechanism: the battery's -j12 × PROCS
oversubscription inflates wall AND CPU accounting ([TT-10]'s finding)
past budgets sized for a quiet box; the cli `--warn-emit-bytes`
comment's "3-5x under -j12" is the same class.

STANDING DISPOSITION (manager): a battery test stage red on EXACTLY one
of these cells, green solo, is GREEN-BY-DIAGNOSIS — record the solo
number, cite this entry, do not re-pin anything (lesson 3 checked each
time: the bytes did not move). FIX DIRECTIONS, unruled: (a) route the
harness's per-pattern pcrec compiles through tests/lib/load_guard.sh's
third outcome (INCONCLUSIVE-under-load, the [TT-10] shape) so a loaded
box says "inconclusive" instead of "failed"; (b) run battery test
stages at reduced PROCS (measured: PROCS=6 still red once); (c) accept
and document. Whoever takes (a) should re-read learnings §3 first — an
inconclusive that absorbs real regressions is worse than this noise.

**DIRECTION (b) MEASURED THREE WAYS, 2026-09-03, [TT-12] STEP 1 item 4
(lane tt12b):** the battery's own `make -k -j12 test` stacks TWO
parallelism layers — the outer `-j` and every PROCS-aware section's own
internal `PROCS=nproc` fan-out — to a load the K44/[TT-10] cells were
never sized for. Three shapes, each capping the PRODUCT of the two
layers at ~nproc rather than letting them multiply, full `make test`,
one at a time (box NOT quiet throughout — a concurrent pcrec-bench
`make check`/`check-harness` ran through the middle of shapes (a) and
(b); relative comparison still holds, absolute wall times are inflated):

| shape | wall | rc | counterk.rxt:1807 | resource CPU cap (`[a-z]{0,30000}`) |
|---|---|---|---|---|
| `-j12 PROCS=1` | 1674s (27:54) | 2 (FAIL) | green | **RED** — exceeded 45s CPU |
| `-j4 PROCS=3` | 1115s (18:35) | 0 (PASS) | green | green |
| `-j2 PROCS=6` | 1792s (29:52) | 0 (PASS) | green | green |

All three ran the full 31/31 sections (no section silently skipped).
`-j4 PROCS=3` is BOTH the fastest of the three AND the only one with
zero failures — not a coin flip between speed and cleanliness. RULING:
`scripts/battery.sh` ([TT-12] STEP 1 item 5) defaults the battery's test
stage to `-j4 PROCS=3`. This still does not discharge direction (a) or
(c) — (b) alone does not GUARANTEE the cell can never red again on a
sufficiently loaded box (this run's own contamination is a reminder of
that), only that it is measurably less marginal at this shape than at
the union battery's previous `-j12` default.

## K45 — INFRASTRUCTURE (2026-09-02, fiftieth session, found by lane opt5i's `make test-axes`): `make test-axes` is RED ON MAIN for [ART-SIZE.2]'s nested-repeat tower — five axes report `refused_undoc=2` on tests/size/size_term.rxt:34-35, pre-existing since fa9b6d4 (2026-08-29)

The block `(?:(?:(?:(?:(?:(?:a|b){41}){41}){41}){41}){41}){41}` carries
`engine vm` precisely so the NFA is never built (its own comment: found
by writing the cell without it and watching it fail for the wrong
reason). run_axes.sh layers each axis's RXTFLAGS on top of the block's
own flags, and for FIVE axes that defeats the `engine vm` shortcut or
moves the refusal onto a limit the axis does not list: `-fno-counter`
(bit 6: the nested-replication limit, 2,825,761 > 131,072),
`-fprefilter` (9) and `--engine=dfa` (§2.11) (the NFA state cap,
131,072), `-fno-altcls-merge` (10) (the VM emitted-node cap), and
`-fno-size-term` (18) (the emitted-code cap). Zero MISMATCHES on any
axis; every failure is an UNDOCUMENTED-REFUSAL line, i.e. a
documentation/exclusion gap, not an answer defect. MEASURED by opt5i:
main's own compiler (5496ca6, built from `git archive`) produces the
identical refusal message under all five flags; `git diff` on tests/size
between the branch point and the lane is empty.

WHY IT WENT UNNOTICED: `make test-axes` is OPT-IN and NOT a stage of
battery_v4 (test → strict → san → lint → mech); the last full test-axes
sweep recorded in the journal predates fa9b6d4. A pre-existing red on an
opt-in suite stays invisible until a lane runs the suite for its own
axis — which is what happened.

DISPOSITION (manager, 2026-09-02): NOT opt5i's to fix (another row's
witness; not folded into an abi bump). A separate landing item after the
STEP 2 merge, on [ART-SIZE.2]'s row: EITHER an axis-documented-limit
entry for the nested-replication / state-cap / node-cap family on that
block OR the harness's axis-exclusion marking for a block whose `engine`
line is load-bearing — read run_axes.sh's documented-limits mechanism
and choose the one that keeps the block's purpose intact. Until then a
`make test-axes` run reports these five AXIS FAILs and nothing else on a
clean tree; a lane's OWN axis is judged on its own line. OPEN QUESTION
for Frank: whether test-axes joins the battery (it is ~70 min at
PROCS=nproc) or stays opt-in with this entry as its standing caveat.

**FIXED 2026-09-03, [TT-12] STEP 1 item 2 (lane tt12b):** five
`REFUSAL_PATTERN` entries added/extended in `run_axes.sh` — see
`tests/axes/CLAUDE.md`'s own "K45" section for the mechanism each axis
actually hits (a second replication-cap diagnostic shape for
`-fno-counter`; the general NFA construction cap for `-fprefilter` and
`--engine=dfa`, reached because forcing either needs the NFA/DFA build the
block's own `engine vm` directive was written to skip; new entries for
`-fno-altcls-merge`'s VM node cap and `-fno-size-term`'s emitted-code-
bytes cap, neither of which had ANY entry before). Verified live against
the full corpus (paired run, docs/dev/lanes/tt12b_report.md): all five
axes now read `refused_undoc=0`, `refused_doc` matching the pre-fix
reference (opt5i's `axes2.log`, 2026-09-02) plus exactly the two new
tower cells each, every other AGREE/BUDGET/REFUSED count byte-identical.
`make test-axes` is green on a clean tree (both from this fix and from
the corpus-wide pairing run that exercised it).

## K46 — INFRASTRUCTURE (2026-09-03, fifty-first session, found by lane isl1 during r53's landing pass): the Makefile does not list src/core/limits.def as a dependency, so adding a limits row and rebuilding can ship a binary whose `--list-limits` dump disagrees with its own table. WITNESS: after adding two rows (manifest 45 → 47) the first rebuild's dump still printed 45; caught only because the lane checked the dump rather than trusting the build. **STATUS: FIXED on branch `lane/ccd2` ([CC-DIFF] STEP 2, 2026-09-04); CLOSES AT MERGE.** `src/core/limits.def` joined the `$(BUILD_DIR)/obj/%.o` pattern rule's prerequisites in `Makefile`, beside `src/core/limits.h` and `src/parse/cls_bits.inc`, with the history in the comment there. RISK, as filed: a stale build's registry dump lies silently — the registry check (tests/registry) reads the dump, so a stale build could pass a check it should fail.

**IT WAS RE-DISCOVERED INDEPENDENTLY THE NEXT DAY, BY A DIFFERENT WITNESS, AND THAT IS THE PART WORTH KEEPING.** isl1's witness is a COUNT (the manifest read 45 after two rows were added, so the dump was short). ccd2's is a VALUE: it moved `VM_INLINE_CHAIN_MAX_BYTES` from 20,000 to 4,096, the EMITTER honoured 4,096 — `src/gen/emit_vm.c` had changed in the same edit, so that object was recompiled — while `pcrec --list-limits` still printed 20,000. **One binary carrying two values of one constant**, with the artifact and the registry dump disagreeing about the number that chose the artifact's shape. The count witness needs a row to be ADDED; the value witness fires on any edit to an existing row, which is the commoner operation. Neither lane could see the other's.

**AND IT IS THE SAME DEFECT THE RULE'S OWN COMMENT ALREADY WARNED ABOUT, ONE FILE LATER.** The comment immediately above the pattern rule records `src/parse/cls_bits.inc` joining the prerequisites at MOD-0.3e, *"found the hard way: a PC-4 bitmap sabotage produced ZERO disagreements because the edited .inc never entered the binary — hand-maintained header deps must grow with every new include"*. `[LIM-1]` then introduced `limits.def` and did not add it. The general fix — automatic dependency generation (`-MMD -MP`), which retires the hand-maintained list entirely and is portable GNU make, so D2's plain-makefile rule is no objection — is NOT done here and is filed for whoever owns the build: it is the only change that stops this recurring a third time.

## K47 — CHECK DESIGN (2026-09-03, fifty-first session, found by panel r53's semantics critic): `make test-axes`' BUDGET-BOUND bucket has never been populated (every axis reads `budget=0`), so the sweep's "answer-identical" verdict is untested on exactly the cells where two arms of an axis can legitimately differ — no corpus cell approaches the shipped step budget. WITNESS: the alternation island axis (`-fno-alt-island`) diverges at DEFAULT budgets off the corpus at ~0.07% of fuzz cells (3 of 4,263: island answers, the chain reads err:steps, libpcre2 agrees with the island), the documented "identity modulo which budget binds" class (tuning.md §2.5) — invisible to the sweep. STATUS: open; fix = a synthetic budget-binding ladder in the sweep's population (patterns whose work approaches the step budget on both arms), so the bucket is non-empty and its classification is exercised; K35's shape (a population nobody counts).

## K48 — CHECK DESIGN (2026-09-04 00:1x, fifty-first session, found by lane edge1 under `make test LINTGEN=1`): the GCC-CPU tripwire on tests/base/k18_cost_gates.rxt:103 is NOT AXIS-AWARE — its 8.0 s pin is read against whatever compile the harness's axis performs, and `-fanalyzer` costs that artifact ×17 (0.30 s plain, 5.08 s under the analyzer; load added ×1.7 to 8.8 s). Any LINTGEN=1 run reds the corpus's slowest analyzer cell regardless of the change under test (the artifact was byte-identical between main and the branch). STATUS: open; fix = the tripwire reads the axis (a separate pin per compile axis, or skip under LINTGEN with the reason printed). Not a re-pin: the plain compile has a 26× margin.

## K49 — [M5.0] STAGE 2 (2026-09-05, lane utfprom, found while promoting the D27 blinded utf8 corpus against the just-merged stage-2 tree): an unanchored search for a zero-width lookbehind assertion under `-e utf8`, retried past a startpos that already failed, can land on a BYTE OFFSET INSIDE a multi-byte character — not a valid UTF-8 character boundary at all — rather than stepping to the next real character boundary.

WITNESS: `(?<!.)` (`--features lookaround`) over subject `"\xce\xb1\xce\xb2"` (two
2-byte UTF-8 characters, alpha then beta) at explicit `startpos=2` (a real
character boundary — alpha ends there, beta begins). The D27 utf8 corpus's
own extract (Sec 2.6.1.1's mid-character-`startpos` table) ARGUES the
correct answer is NO MATCH: `(?<!.)` is false at position 2 (there IS a
preceding character, alpha), and an unanchored search retrying later
positions must only ever try LATER CHARACTER BOUNDARIES — the next of
which is position 4 (end of subject), where `(?<!.)` is false again (beta
precedes it). No real PCRE2 oracle produces this cell directly (the
corpus's own comment marks it `oracle=pcrec-ARGUED (no oracle produces
this)` — `startpos` mid-loop retry is pcrec's own `next_pos`-driven
find-all protocol, not something `pcre2_match`'s own `startoffset`
argument is required to honour the same way). Measured live
(`build/pcrec` at this session's merge point): the search instead reports
a MATCH at `(3,3)` — byte offset 3 sits INSIDE beta's own two-byte
encoding (bytes 2-3 are beta), which is not a character boundary under any
reading. `(?!.)` at the same startpos (`midstart-row4`, a different block)
answers correctly (position 1 -> retries to a real boundary), so this is
not a wholesale defect in the unanchored-retry path — it is specific to
`(?<!.)` (or lookbehind assertions generally) at this startpos/subject
shape.

SUSPECTED MECHANISM (not yet traced into `src/`, filed as found rather
than diagnosed): the unanchored search loop, on failing a zero-width
assertion at the given startpos, appears to advance by ONE BYTE rather
than by one CHARACTER (via the encoding's own `next_pos` entry,
`docs/spec/match_api.md` §3.1.1) before retrying — landing on offset 3,
tries the assertion there, and (apparently) succeeds where a
character-boundary-only walk would have skipped straight to offset 4.

**STATUS: FIXED 2026-09-05, lane `k49fix`.** The suspected mechanism was
right about the SITE and wrong about nothing that mattered: the emitted
`<prefix>_search_run`'s retry loop advanced with a literal
`attempt_position++` (`src/gen/emit_vm.c`, the `pcrec_sb_printf` that writes the
search loop). The advance now comes from the ENCODING BACKEND — a new
`advance` field on `PcrecEnc` (`src/gen/enc/enc.h`), `pos++` under `byte`
and "`pos++` then skip continuation bytes" under `utf8` — so the rule is
general, there is no encoding conditional in the emitter (DD-12 (7)), and
**every byte-encoding artifact is unmoved**: the identity gate's whole-file
comparison (B) is 2423/2423 identical against pin `05b2fe8a`, so this is
NOT an `abi` event and nothing was re-pinned.

**WHY IT IS INLINE TEXT AND NOT A CALL TO `next_pos`, which computes exactly
this position.** `next_pos` carries `engine_callable = false`; DD-12 (7),
`tests/codegen/run_codegen_tests.sh`'s `[M5-SEAM]` check and sabotage row
S68 all forbid an engine body calling it. Independently, a call would have
changed the byte artifact and turned the identity gate into a re-pin. The
cost is that the boundary rule is spelled TWICE per backend, and that cost
is paid the way this tree already pays it for the ASCII fold: a new
advance-agreement section in `tests/codegen/run_encoding_checks.sh`
EXTRACTS the advance from an emitted artifact, compiles it, and compares it
against that same artifact's linked `next_pos` over an exhaustive sweep of a
role-complete byte alphabet — with non-vacuity asserted in both directions
(`byte` must answer `pos + 1` everywhere; `utf8` must NOT, somewhere).

**THE ASYMMETRY THE ENTRY ASKED ABOUT HAS A PLAIN ANSWER, and it is not
"lookbehind".** `(?!.)` at `startpos=1` (`midstart-row4`) was green
throughout because it NEVER REACHES THE RETRY: position 1 is mid-alpha, `.`
has no path from a continuation byte, so the negative lookahead succeeds on
the FIRST attempt and `(1,1)` is reported. `(?<!.)` at `startpos=2` fails its
first attempt (alpha really does precede a real boundary) and is therefore
the only cell in the block that exercises the advance at all. The defect was
never lookbehind-specific: it belongs to every pattern whose first attempt
fails and whose answer at the next BYTE differs from its answer at the next
BOUNDARY.

The corpus cell is restored to its authored position in
`tests/utf8/axis09_nextpos_findall.rxt` and
`tests/known_fail/k49_utf8_lookbehind_retry.rxt` is deleted. The ratchet
pins no counts of its own (it enumerates `tests/known_fail/*.rxt` with
`find`), so nothing there needed re-pinning; `tests/rxtsource/`'s corpus
census did, and moved -1 file / +-0 blocks / +-0 lines, with run.sh's
population moving the opposite way.

**NO SPEC HUNK TRAVELS WITH THIS FIX, and that is a positive claim rather
than an omission (D80).** `docs/spec/match_api.md` never licensed a reported
position inside a character, `<prefix>_next_pos` and the find-all protocol of
§3.1 are untouched, and the caller-supplied mid-character `startpos` whose
answer utf8_design.md §2.6.1 rules DEFINED is unchanged — verified live:
`(?<!.)` at `startpos` 1 and 3 still answer `(1,1)` and `(3,3)`. What moved
is behaviour the contract did not describe and the design position said was
wrong.

**IT HAS A SIBLING THAT IS NOT FIXED — see K50 below.** The same rule is
violated by the DFA's start-anywhere self-loop, reachable from an ordinary
`startpos=0`, and closing it is a structural change this lane did not have
the charter for.

## K52 — INFRASTRUCTURE (2026-09-05, found by the FULL §8.5 sweep's first LINUX run): DD12a(i), the byte-vs-utf8 hot-loop shape-identity check, is VACUOUS ON DARWIN and MIS-SCOPED FOR ITS CLAIM everywhere — it has never made its measurement. **STATUS: FIXED on branch `lane/encchk` ([ENCCHK-DD12A], 2026-09-06); CLOSES AT MERGE.** The instrument described below was itself replaced on 2026-12-23: `tests/codegen/enc_hot_loop.py`, whose header states today's rules.

TWO DEFECTS, one instrument. (1) VACUITY: the compare extracts `.text`/
`.rodata` via `objdump -s -j .text` — on Mach-O the section is
`__TEXT,__text`, `-j .text` matches NOTHING, both sides extract EMPTY and
2,961 empty-vs-empty diffs read "0 differing". Every green reading this
check has ever produced (the stage-2 landing's, the k49fix lane's, the
post-merge 7/7s) was taken on the Mac and is VACUOUS — K35's shape, an
instrument whose population nobody counted, in the check written to guard
the encoding seam. (2) SCOPE: on Linux, where the extraction works, the
whole-object compare can NEVER pass by design — the four encoding residual
bodies (next_pos, back_step, bref_match, bref_match_caseless) differ per
encoding BY THE SEAM'S OWN CONTRACT, and since K49 the retry advance is
the encoding's text too, always_inline-smeared across the entry chain at
any -O level. First real run: 2,961/2,961 ASCII artifacts "differing",
i.e. the check restated the seam's design as a failure.

STATE: DD12a(i) now SKIPS LOUDLY citing this entry (the section's other
checks are unaffected and real). The CLAIM it was written for — no
encoding CONDITIONAL leaks into the hot path beyond the named
encoding-owned texts — is still worth a check and currently has NO
instrument.

FIX DIRECTION (chartered, admin queue): an instrument that (a) asserts
its own extraction NON-EMPTY per artifact (vacuity impossible by
construction), (b) scopes the compare to the engine MINUS the named
encoding-owned regions — marker-delimited source regions (the emitted
residual block and the [K49] advance carry their own markers) normalized
on both sides with the normalization COUNTED and pinned, or per-symbol
object compare with the exclusion list printed — and (c) has a real
darwin story (a working Mach-O section read, or a loud SKIP naming this
entry, never an empty compare). Validated in the failing direction with a
planted encoding conditional in the hot loop before it is trusted.

**FIXED 2026-09-06, lane `encchk` / [ENCCHK-DD12A].** The rebuilt
instrument compares emitted SOURCE TEXT, never an object — no compiler, no
`.o`, no `objdump` on either platform, which is what makes (c) a real
darwin arm rather than a second attempt at a Mach-O section read: there is
no section to read. Both artifacts are re-emitted under the SAME prefix
and basename (`run_trie_identity.sh`'s own documented `#include`-line
trap, avoided by construction), and three named encoding-owned regions —
the four residual entries, the [K49] retry-advance splice, and the
`.encoding` scalar — are excised from both sides before the compare, each
anchored on text confirmed identical across backends. (a) is discharged by
a hard floor: `next_pos` (unconditional on every artifact) must be found
exactly once per side, plus an aggregate floor that all six excised
regions were reached at least once across the run (three explicit
witnesses guarantee this rather than trusting the corpus's luck).

Validation surfaced a genuine scope finding beyond the charter's own
wording: a pattern using an unescaped dot or a negated class compiles to a
STRUCTURALLY DIFFERENT automaton under utf8 even on ASCII-only subjects
(direct diff confirmed state count and table shape both moving, 7→28
states on one witness) — correct behaviour, not a leak, since the
construct means "any code point [not in the set]" and lowers to a class
spanning the whole encoded space. An independent pattern-text classifier
(`widens_under_utf8`, scoped like `lookaround_classify.py`'s own rule —
never decided by anything pcrec computes) exempts exactly that population
from the strict identity claim while still counting and flooring it: at
`ENC_MAX_BLOCKS=250` the real corpus split 243 strict-identity pairs (0
diverging) against 10 widens-under-utf8 pairs (10 diverging, as expected —
§8.5's answer differential already covers correctness for that bucket).

(d) validated in the failing direction: a scratch plant (one line of
encoding-conditional text immediately before the `_accept:` label in
`src/gen/emit_vm.c`, outside every named region) was built in a throwaway
`git archive` tree — never the live worktree — and caught on all 5
VM-selected witnesses in a 10-pattern mixed set; every DFA-selected
witness in the same set correctly stayed clean, since the plant's site is
VM-only. Full transcript: `docs/dev/lanes/encchk_report.md`.

RESIDUE, honestly stated: validated on darwin only (this lane's box). A
Linux confirmation — that the same source-text comparison reads
identically there, and that the full `ENC_MAX_BLOCKS=0` sweep stays green
— rides the merge-time battery, per the report's own open questions.

## K51 — [M5.0] STAGE 2 (2026-09-05, found by the FULL §8.5 sweep on ubuntubudu — the 250-block slice ran 0 divergences twice and could not see it): under `-e utf8` an artifact can return a TYPED GIVE-UP where the byte artifact ANSWERS, on a pattern whose byte-tier viability depends on a rung the utf8 lowering declines.

WITNESS: `((?:(?:(?:[^a]{1,2}|[^a]??|.{0,2}?)+){0,8}(){2,3}){1,2}){2,3}` (the
corpus's K23-family step-explosion shape). Byte artifact: MATCH on every §8.5
subject (empty, "a", "aa", "ab"). utf8 artifact: rc -3 = RX_ERR_FRAMES on all
of them — 8 divergence cells, the full sweep's ONLY diverging pattern out of
2,964 ASCII blocks (run log: ubuntubudu build/encsweep_full.log, 2026-09-05).

MECHANISM, measured not guessed: the artifacts' own stamps say it — byte
RX_VM_RUNGS 0x11 (the cursor span-loop rung is what tames the nested
quantifiers), utf8 RX_VM_RUNGS 0x10 (the rung DECLINED: `[^a]`/`.` bodies
stop being single-class cursor-scannable once the code-point complement
lowers to the multi-byte sequence alternation). The iteration falls to the
frames rung and the exponential shape exhausts ANY capacity —
--backtrack-frames=65536 still returns `frames` (probe, same box, same day)
— so this is RUNG LOSS, not marginal sizing, and no budget re-calibration
fixes it. RX_VM_PRUNES also differs (0x2 vs 0x3).

WHAT IT FALSIFIES, and what it does not: utf8_design.md §12 P-11 ("the ASCII
corpus is answer-identical across encodings") is FALSE as stated — the design
priced rung loss as "throughput, never correctness" (the u.rep.revbody
resolution), and this is the edge of that pricing: on a shape that only
completes BY the rung, the throughput price surfaces as a typed give-up. It
is NOT a wrong answer (the give-up is honest and typed), and no non-adversarial
pattern is known to reach it.

SECOND FACE (same day, same sweep): the witness's three lower-count
siblings ({0,2}/{0,4}/{0,6} in place of {0,8}) hit the SAME rung loss at
COMPILE time — the utf8 lowering inflates their emitted code past the
500,000-byte cap (measured: the {0,2} sibling is 781,605 B under utf8
where byte fits), so byte COMPILES and utf8 REFUSES. One mechanism, two
surfaces: match-time typed give-up where the artifact fits, compile-time
cap refusal where it does not.

HELD BY: nothing special since 2026-12-23. All four patterns compile and agree
under both encodings today, so §8.5's named give-up list and its excuses are
deleted (review r319 F15): a new divergence of this kind is an ordinary §8.5
failure over the whole corpus (the battery's `test` stage).

FIX DIRECTION (unscheduled): generalize the cursor rung to byte-sequence
bodies (a bounded scan over a lowered sequence alternation is still a scan —
the cluster-bitmap candidate in plan row [UTF-RW]'s census is the same
territory), or an MRL/possessify precondition that survives the lowering.
Revisit at stage 3's opening (whose \p corpus will multiply the lowered-class
population) or when [UTF-RW]'s harvest says whether real patterns reach the
class.

## K50 — [M5.0] STAGE 2 (2026-09-05, lane k49fix, found while fixing K49 by asking whether the OTHER engine's "try the next start" mechanism had the same hazard): under `-e utf8` the DFA's start-anywhere self-loop steps one BYTE, so an unanchored search can report a match at a byte offset INSIDE a multi-byte character — **from an ordinary `startpos=0`, with no mid-character `startpos` anywhere in the call.**

WITNESS: `\B` (`--features assertions`) over subject `"a\xce\xb1"` (`61 CE
B1` — ASCII `a` then alpha; character boundaries are 0, 1 and 3, and byte 2
is the second byte of alpha). At `startpos=0` pcrec reports a MATCH at
`(2,2)`. Two is not a position: it is inside alpha's own two-byte encoding.
The correct answer is `(3,3)` — `\B` is false at 0 (start-of-subject next to
a word character is a boundary), false at 1 (`a` then alpha crosses
word/non-word), and true at 3 (alpha precedes, end of subject follows,
neither is a word character). `\Bx?` gives the same answer, and
`--engine=vm` gave `(2,2)` too until K49's fix, which is why nothing caught
it: **both engines were wrong in agreement.** Post-K49 the VM answers
`(3,3)` and the DFA still answers `(2,2)`, so this is now also a live
cross-engine divergence.

MECHANISM (traced, not suspected). `src/ir/nfa.c:965` `pcrec_nfa_wrap_unanchored`
builds the lowest-priority start self-loop as `memset(nfa->st[any].cls,
0xff, 32)` — a class of EVERY BYTE. Under `utf8` that lets a match start be
any byte offset. The artifact for `\B` carries no retry loop at all (it is
`RX_ENGINE "dfa"`, `match_form "unwrapped"`, the forward+reverse two-pass
form), so K49's fix cannot reach it: the two engines implement "try the next
start" by two different mechanisms and K49 fixed one of them.

**THE AMPLIFIER, and it is the general fact rather than a lookbehind
detail.** What turns a mid-character start from a WASTED ATTEMPT into a
WRONG ANSWER is that a NEGATIVE assertion succeeds exactly where its body
has no path. `enc_utf8.c`'s `back_step` carries §5.2.1's declared-length
repair, so at a mid-character position it correctly answers
`BACK_STEP_NONE` on the truncated leading character — and a negative
lookbehind therefore becomes VACUOUSLY TRUE there. Nothing is wrong with
`back_step`; it is behaving exactly as specified. The same inversion reaches
the whole negative-assertion family and `\B` (true exactly where `\b` finds
no boundary), which is why K50's witness needs no lookbehind at all. This is
`utf8_design.md` §2.6.1's inversion, and it is the sentence §5.5 needed and
did not have.

### K50's SITE LIST — three mechanisms, one rule

A fix must reach all three or it will close one door and leave two:

1. **`src/ir/nfa.c:965`** — `ENG_UNANCH`'s start-anywhere self-loop. K50's
   own witness.
2. **`src/gen/emit_dfa.c:6234`** — `ENG_ATTEMPT`'s `for (start = search_from;
   start <= start_max; start++)`. This is the loop `utf8_design.md` §5.5 and
   ASK 5 are about.
3. **`src/gen/emit_vm.c:11080-11089`** — the HYBRID's retry-window recompute,
   which re-seeds `attempt_position` from `<prefix>_prefilter(...)`'s
   `window[0][0]`. That prefilter is a full DFA emitted through
   `pcrec_emit_dfa_engine`, so it carries (1) and can hand the VM a
   mid-character candidate even now that K49 has made the retry step itself
   boundary-correct.

**DOES K49's FIX CLOSE (3)? MEASURED: no wrong answer is reachable through
it today, but not because of K49's fix — because the two populations are
disjoint.** Two legs, one measured and one reasoned, stated separately
because they are not equally strong:

- **MEASURED (lane k49fix, 2026-09-05).** 11 hybrid `-e utf8` artifacts
  (`RX_VM_PREFILTER "hybrid"`) × 6 multi-byte subjects × every startpos =
  374 cells, checking every REPORTED match start against the boundary
  predicate: **0 mid-character reports.** Separately, every nullable VM
  pattern tried under `-e utf8` reads `RX_VM_PREFILTER "none"` with
  `RX_ENGINE_SEL "declined-nullable-default"` — 6 of 6, including
  `(?<!q)`, `(?<!.)`, `(?!.)` and `(?:(?<!q)a)*`.
- **REASONED, and this is the part that is an argument rather than a
  measurement.** For the VM to REPORT a mid-character start it must MATCH
  anchored at one, and under `utf8` no lowered pattern can begin by
  consuming a continuation byte — so only a pattern that matches EMPTY
  there can do it. [OPT-4.2]'s `declined-nullable-default` gives exactly
  those patterns no prefilter at all. So "hands a mid-character candidate"
  and "can answer at a mid-character position" are disjoint populations.

**THAT DISJOINTNESS IS NOT A GUARANTEE ANYONE WROTE DOWN**, which is why (3)
stays on this list: it is a coincidence of two independent decisions (the
UTF-8 lowering's alphabet and a prefilter decline chosen for a throughput
reason in [OPT-4.2]), and either could move without anyone noticing this
depended on it. A fix for (1) closes (3) for free; a fix that touches only
(2) does not.

**IT REFUTES A DESIGN ASSERTION AND THE RULING THAT RESTS ON IT, and that
is the part worth keeping.** `docs/design/utf8_design.md` §5.5 says of
`ENG_ATTEMPT`'s byte start loop: *"Under UTF-8 it would try starts
mid-character. **Those starts have no path** (§2.6) so they cannot produce a
wrong answer; they are wasted attempts... **ASSERTED**: correct but not
optimal."* That is false. "No path" is a safe answer only for a POSITIVE
pattern — and §2.6.1 of the SAME DOCUMENT, one section earlier, had already
written down the inversion (*"'No path' INVERTS for a negative assertion"*):
an assertion that succeeds exactly where its body has no path SUCCEEDS at a
mid-character position. §5.5 was written from the positive-only premise and
never reconciled with §2.6.1. Frank's **ASK 5** ruling — *"AGREED, leave
`ENG_ATTEMPT`'s start loop alone"* — is recorded against exactly that
"cannot produce a wrong answer" claim, so the ruling stands on a refuted
premise and is re-openable on that ground. A note to this effect sits at
§5.5 and in ASK 5's row.

WHAT A FIX MUST RESPECT, so whoever takes it does not start in the wrong
place. The self-loop CANNOT simply be made to consume whole characters:
§2.6(c)'s ruled semantics require a search to find matches AFTER an
ill-formed byte (`a` on `FF 63` gives `(1,2)`), so the loop must still
traverse ill-formed bytes. The condition is on the SPLIT into the pattern,
not on the loop's step — a match may START only where the byte is not a
continuation byte (`(s[p] & 0xC0) != 0x80`, with 0 and n boundaries), which
is the same local predicate `next_pos` and K49's advance already implement.
That is an IR/DFA structural change: it moves every unanchored `utf8` DFA
artifact, so it is an `abi`-adjacent event needing a design decision, and it
should be taken together with `ENG_ATTEMPT`'s `start++`
(`src/gen/emit_dfa.c:6234`) and the prefilter handoff so that all three
"try the next start" mechanisms end up spelling one rule.

**IT IS NOT `pcrec-ARGUED` — IT HAS A REAL ORACLE, and that is the sharpest
difference from K49.** K49's cell was a design position no engine produces.
This one is measured, and measured against the REFERENCE build rather than a
local one — libpcre2 10.46 (2025-08-27), ubuntubudu's system libpcre2 via
ctypes, run by the manager 2026-09-05:

| option word | `\B` on `61 CE B1`, startpos 0 |
|---|---|
| `PCRE2_UTF` | `(3,3)` |
| `options=0` (byte) | `(2,2)` |

The DISCOVERY reading (lane k49fix, libpcre2 **10.37** through
`docs/design/subroutines_measurements/probes/sr_oracle.py` on the Mac dev box)
agrees cell for cell and adds the third option word:

| option word | answer |
|---|---|
| `PCRE2_UTF` | `(3,3)` |
| `PCRE2_UTF｜PCRE2_MATCH_INVALID_UTF` | `(3,3)` |
| `options=0` (byte) | `(2,2)` |

**The 10.37 line is NOT the citation** — it is the local Miniconda build, which
is exactly the hazard U13/U14 record and memory `pcrec-cross-platform-
verification` names; the 10.46 row above is what this entry rests on. That the
two agree means the divergence is not a version artefact, which is worth
knowing separately.

Both UTF option words agree on `(3,3)`, and `(2,2)` is precisely the
`options=0` BYTE answer — so **pcrec under `-e utf8` is returning byte
semantics from a UTF-8 build**, which D26 makes an ordinary compatibility
defect rather than anything needing a ruling to call wrong. A hand
derivation agrees with the oracle independently.

**THE FILING INSTRUCTION SAID `pcrec-ARGUED` AND THAT IS RECORDED RATHER
THAN FOLLOWED**, because the difference from K49 is the useful part. K49's
expectation was ARGUED because NO ENGINE PRODUCES THAT CELL — a mid-loop
retry past a caller-supplied `startpos` is pcrec's own `next_pos`-driven
protocol, not something `pcre2_match`'s `startoffset` is required to honour
the same way. K50's witness is an ordinary unanchored search from offset 0,
which every engine answers, and the answers are in the table above. Marking
it ARGUED would put a false provenance in the corpus and would understate
the finding: an oracle-backed divergence is strictly stronger evidence than
a design position. §2.6.1.1's inversion is cited in the cell as the
SUPPORTING reasoning, which is what it is.

**STATUS: FIXED 2026-09-06, lane `k50bnd`.** All three site-list mechanisms
now spell one rule, and the rule is the one this entry proposed: an unanchored
search's candidate match STARTS are exactly the encoding's character
boundaries. `\B` over `61 CE B1` from `startpos 0` answers `(3,3)` on both
engines, which is libpcre2 10.46's answer under both UTF option words.

**K50 HAS A SECOND FACE, AND THIS ENTRY DID NOT KNOW IT.** The site
list above calls `ENG_ATTEMPT`'s `start++` loop *"the loop `utf8_design.md`
§5.5 and ASK 5 are about"* and files no witness for it, because §5.5 and the
ASK 5 ruling both say such starts merely waste attempts. Measured on the
shipped tree before the fix:

| | |
|---|---|
| pattern | `(?m)^a\|\B` (`--features assertions,modifiers`) |
| subject | `61 CE B1`, `startpos = 1` — a REAL character boundary |
| pcrec `-e utf8` | `(2,2)` — mid-character, `RX_ENGINE "dfa"`, `start_max = subject_length` |
| libpcre2 10.46 `PCRE2_UTF` | `(3,3)` |

Two branches and neither is optional: the BOT-family branch is what routes the
pattern to `ENG_ATTEMPT`, and the nullable second branch is what keeps an
interior start state live so the loop runs past its first iteration. **A pure
`(?m)^` or `\G` pattern is SELF-GATING** — `(?m)^` can hold only after a
newline and a newline is a character-start byte; `\G` gives `start_max ==
search_from`, one attempt at the caller's own position — which is why the site
survived a whole milestone unwitnessed. A fix that closed only mechanism (1)
would have left this standing — so this is not a detail of the fix, it is a
SECOND FACE of the same defect, filed here beside the first because a reader
who takes "K50 is the DFA half" from the heading would look for one witness
and there are two.

WHERE EACH FACE IS PINNED: face 1 (the self-loop) in
`tests/utf8/axis11_startpos_boundary.rxt`'s `\B` cells and
`run_startbnd_diff.sh` §5's three `dfa-selfloop` widths; face 2
(`ENG_ATTEMPT`) in that same file's `(?m)^a|\B` cells and §5's
`attempt-startloop`. Sabotage rows S234 and S235 fire very different
footprints — MEASURED through the matrix, S234 reds 8 `startbnd` checks and 4
corpus cells, S235 reds 2 and 1, S235's landing on the `ENG_ATTEMPT` cells
alone — which is the matrix telling the two faces apart rather than scoring
one of them twice.

**HOW EACH MECHANISM WAS CLOSED.** One datum, `PcrecEnc.start_cls` (the bytes
a character may start at, NULL under `byte`), plus its expression twin
`start_guard`:

1. **`pcrec_nfa_wrap_unanchored`** builds TWO split states instead of one. `nfa->start`
   stays the ungated split — the caller's own position enters the pattern
   whatever it is — and the self-loop returns to a second split whose pattern
   branch is gated by a new `N_CSTART` node. So the positions the ENGINE
   generates are gated and the caller's is not, which is the split of
   responsibility Frank's ruling draws. `N_CSTART` is `N_EOL_M`'s shape (one
   `end_ok` read, one class-axis read) and the class axis gains a fourth
   partition value, `UPC_NOSTART`, with the disjointness it needs CHECKED
   (`pcrec_enc_start_cls_ok`) rather than assumed.
2. **`ENG_ATTEMPT`'s loop** gains `if (start > search_from && !(guard)) continue;`
   — a guard rather than K49's `advance` text, because taking the step here
   means replacing a `for` header's increment with a trailing statement, which
   moves every byte artifact and is an abi event for the encoding that has no
   bug. `start > search_from` is the same caller/engine line the two split
   states draw.
3. **The hybrid handoff** needed no change and the entry's own reasoning is why:
   a fix for (1) closes (3) for free, since the prefilter IS a DFA emitted
   through `pcrec_emit_dfa_engine` and therefore carries the gate. The
   disjointness argument this entry flagged as *"not a guarantee anyone wrote
   down"* is no longer load-bearing — it is now a boundary by construction
   rather than by two independent decisions happening to agree.

**AND THE CALLER'S OWN POSITION GAINED A GUARD, which is a separate ruling
riding the same fix** (Frank, 2026-09-05). The emitted entries refuse a
mid-character `startpos` with `PCREC_ERR_STARTPOS` (−7, below
`PCREC_ERR_FLOOR`: a refusal of the call, not a give-up), default on, with
`-fno-startpos-guard` retaining `utf8_design.md` §2.6.1.1's ruled permissive
semantics verbatim. **The shape was measured before it was chosen**: under
`PCRE2_UTF` libpcre2 refuses every mid-character `startoffset` UNIFORMLY —
20 of 20 cells across ten patterns, with the same ten answering normally at
all three boundary offsets — so an O(1) entry test reproduces it exactly
(`docs/design/utf8_measurements/out/startbnd.txt` §2). One ordering detail is
recorded at the emitter: `startpos > n` still returns `0` as `match_api.md`
§3.1 has always promised (libpcre2 answers `BADOFFSET` there and pcrec does
not follow), and the guard is safe at any position ≥ n because the backend's
text opens `@P >= @N`.

**§2.6(c) SURVIVES, and it is checked rather than asserted.** The self-loop's
class is still every byte, so an ill-formed byte remains a position a search
may START at — `a` on `FF 61` still answers `(1,2)` — because the gate is on
"is not a CONTINUATION byte" and not on "is a valid LEAD byte". A cell for
exactly that sits in the new corpus file, and a fix spelled the other way
would pass every other cell and fail it.

**`abi` 23 → 24.** Every artifact of both engines gains two lines (the
`PCREC_ERR_STARTPOS` define and a `<PREFIX>_STARTPOS_GUARD` selection stamp);
no `byte` artifact's PROGRAM moves, which the identity gate's comparison (A)
proves against the unchanged `ac4917d` pin.

**WHERE IT IS PINNED NOW.** `tests/utf8/axis11_startpos_boundary.rxt` (this
witness plus the site-2 one, the 3- and 4-byte subjects, and the ill-formed
row), and `tests/utf8/run_startbnd_diff.sh` (the two-arm differential and the
cross-engine §5).

**[K50-NULLGATE], 2026-09-06 — THE FIX IS NARROWED TO THE PATTERNS THAT CAN
NEED IT, AND THE NARROWING IS A PROOF RATHER THAN A HEURISTIC.** A reported
match that CONSUMES a byte already begins on a byte the backend's `start_cls`
admits, so the pattern's own first-byte test refuses every mid-character start
on its own and the gate can matter only for a match consuming NOTHING. The gate
is therefore built iff the pattern is nullable (`pcrec_startgate_needed`,
src/core/internal.h, reading `pcrec_minw(root) == 0`); for a non-nullable
pattern it was REDUNDANT, not merely unnecessary.

Sound direction is inherited and correct: `pcrec_minw` under-estimates, so the
predicate over-reports nullable and OVER-builds the gate — uncertainty keeps
K50's behaviour exactly. It is NOT the empty-subject probe, which is unsound
here: `pcrec_minw` answers 0 for `A_LOOK` unconditionally, so `(?<=x)` reads
nullable and keeps its gate.

**NO `abi` BUMP, MEASURED.** `run_recursion_identity.sh` is 16/0 with
comparison (B) whole-file byte identity at `same=2424/2425 differing=0` against
the current pin — under `byte` the backend's `start_cls` is NULL, so the
predicate is never consulted. No entry, macro, `rx_info` field or stamp moves
on the utf8 side either; `<PREFIX>_STARTPOS_GUARD` still reads `"guarded"`,
because the CALLER-entry guard is deliberately left unconditional (narrowing
§3.1's contract per pattern would diagnose one caller error and silently accept
another). What moves is which patterns receive an internal,
answer-identity-preserving optimization.

**THE OMISSION IS CHECKED AT ITS OWN SITE.** `cstart_check_omission`
(src/ir/nfa.c) walks the epsilon+assertion closure of the pattern's own start
wherever the gate is declined and refuses, by `pcrec_ctx_fail`, if any class reachable
without consuming admits a non-start byte or if an accept is reachable without
consuming at all. That second arm is the AST-level predicate checked against the
MACHINE — two independent derivations meeting — and it is what sabotage **S236**
plants against. Both arms were demonstrated red: with the predicate forced
false, `\B`, `a*` and `(?:a||b)` are refused under `-e utf8` while `b|c`
compiles unchanged; with `start_cls` missing the bit for `b`, `b|c` is refused
and `c` is not.

Measured: `b|c` and `a(b|c)+d` utf8 tables are now byte-identical to their byte
twins, `(?:a||b)` keeps its refinement, `(?m)^a|\B` keeps its ENG_ATTEMPT guard
and `(?m)^a` no longer pays for one. The differential was validated in six failing directions,
and validating it found a defect in the instrument worth recording: with a
zero byte at `s[n]` the sweep could not see a guard that reads past the end of
the subject, and read 4/4 green on a compiler whose guard had lost its
end-of-subject arm. The driver parks `0x80` there now.

THE ORIGINAL FILING FOLLOWS. Filed as
`tests/known_fail/k50_utf8_dfa_midchar_start.rxt`
per this file's own convention — a confirmed answer pcrec disagrees with,
held loud, with the ratchet firing red-to-green the moment the DFA half is
fixed. **THE RATCHET PINS NO COUNTS TO RE-PIN**:
`tests/known_fail/run_known_fail.sh` enumerates `tests/known_fail/*.rxt`
with `find` and inverts each file's verdict, so the arithmetic (K49's file
out, K50's file in, `still failing: 2` = K34 + K50) needs no edit there.
What DID need re-pinning is `tests/rxtsource/run_rxtsource_tests.sh`'s
corpus census, and the two movements are in opposite directions — see the
comments at its `CENSUS_*`/`RUNSH_*` pins. **NOTE FOR WHOEVER READS THE
RATCHET COUNT NEXT:** the known-fail population is 2 files, not the 1 that
K49's retirement alone would have left. That is a new bug filed, not K49's
fix failing to land — K49's own cell is live and green in
`tests/utf8/axis09_nextpos_findall.rxt`.

## K53 — FIXED 2026-09-10 by [K53-SELRETRY] (lane utf8k53) — an OPTIONAL DFA machine's bytes can refuse a pattern that compiles without it (`\p{C}`, `\p{Cn}`, `\p{L}`, and from stage 5 `\p{Unknown}`, under `-e utf8`; found [M5.0] stage 3, 2026-09-06)

**THE FIX IS THE CURE THIS ENTRY NAMED, BUILT AS A LADDER RATHER THAN AS A
CLAUSE.** `compile_driver`'s retry loop gains a rung
(`Ctx.size_drop_rung`/`SDR_*`, `src/core/internal.h`): on an emitted-size cap
refusal with `Job.anchored_ok` set, the driver drops the optional machine and
re-emits. `build_anchored_dfa` reads the rung on the same line it already
reads `-fno-anchored-dfa`, so the emitter needs no second decision point and
D82's single-decision-point rule is untouched. The outcome is stamped
`RX_DFA_MATCH "search-filter"` plus `RX_ENGINE_SEL "size-cap-retry"` — the
[LIM-1] value, whose meaning ("an emitted-SIZE cap forced a retry and the
retry shipped") is exactly this event and whose "reachable ONLY from
`CR_SIZECAP`" clause was a description of the one rung that existed, not part
of the meaning. No new macro; no `abi` bump (a stamp VALUE, [LIM-1]'s own
precedent under D76).

**ALL FOURTEEN SPELLINGS COMPILE**, measured at default axes under
`--features unicode-props -e utf8`: `\p{L}` 772,418 raw bytes (was refused at
1,076,638 comment-excluded), `\P{L}`, `\p{C}`, `\P{C}`, `\p{Cn}`, `\P{Cn}`,
`\p{Xan}`, `\P{Xan}`, `\p{Xwd}`, `\P{Xwd}` and the four spellings of the
`Unknown` script set. `tests/known_fail/k53_uprops_oversize.rxt` is GONE: its
16 blocks went back to their authored positions in
`tests/utf8/axis04_p_categories.rxt` (12, restoring that file's own stated
148-block count) and `tests/utf8/axis12_scripts.rxt` (4), and run **590/0**
there. **Their carried oracle answers were exercised for the first time by
that run and all agreed** — stage 4 §3.4's lesson is that a parked cell's
oracle is an unchecked claim until the construct compiles, and this is the
check it was owed.

**BYTE-IDENTITY: 3,348 of 3,348.** Every distinct (pattern, encoding,
features) triple in the corpus, compiled by a branch-point compiler and by the
fixed one, is byte-identical — 0 differing, 0 that stopped compiling. The rung
is reached only from a refusal, so it cannot move an artifact that already
existed.

**AND THE CORPUS POPULATION IS NOT THE `\p` FAMILY, WHICH IS THE FINDING THIS
ENTRY'S OWN "filed as an ENGINE issue, not a Unicode one" PREDICTED.** Eight
corpus patterns that REFUSED at default axes now compile, and every one is a
wide literal alternation from `tests/rxtsource/fixtures/bench_altwide_0_2.rxtin`
— pcrec-bench's own `altwide` witnesses. Not one is a `\p` pattern: the
codegen census compiles corpus `pattern` lines with no encoding, so the six
`\p` names are `byte`-clamped and tiny there. `tests/codegen/run_anchored_
match.sh` §5 pins that population with a FLOOR (6; 8 measured) and §6 drives
the rung directly through two `-D`-capped reference compilers. **Two
cross-lane consequences the manager owns**: the bench's altwide refusal table
moves, and `[LIM-2]`'s charter — "the refusal set moves NOT AT ALL", with the
altwide refusal table as its before/after control — must be re-based onto this
tip rather than onto its own branch point.

**THE CHECK THAT WENT RED WAS THE INTERESTING PART.** `run_anchored_match.sh`
§5 bucketed DFA artifacts by `(RX_DFA_MATCH, RX_DFA_SCAN)` and its fourth
bucket, "the anchored machine overflowed a STATE cap", was defined BY
ELIMINATION. The eight rescued patterns landed in it and the check reported
"a corpus pattern has grown past the 4,096 ceiling: re-derive the ceiling" —
the right alarm with the wrong cause, on a population that never went near
that ceiling. A fifth bucket keyed on `RX_ENGINE_SEL` fixes it. That is K35's
shape in a classification rather than in a count, and it argues for the same
rule: a bucket reached by elimination is a bucket that will one day hold
something else.

The original entry, unedited:

---

**Filed as an ENGINE issue, not a Unicode one.** `\p{L}` is where it was
found and is not where it lives.

**The symptom.** Under `--encoding=utf8` at default axes, six patterns refuse:

| pattern | emitted bytes | cap (D84 `max_emit_bytes`) |
|---|---:|---:|
| `\p{L}` / `\P{L}` | 1,076,640 / 1,056,392 | 1,000,000 |
| `\p{C}` / `\P{C}` | over | 1,000,000 |
| `\p{Cn}` / `\P{Cn}` | 1,003,035 / 1,023,690 | 1,000,000 |

`\p{Xan}` and `\p{Xwd}` are the same shape (measured; they have no corpus
blocks because the D27 axis covers general categories only). **5 of the 45
shipped property names** exceed the cap under `utf8`; all 45 compile
comfortably under `byte` (the largest is 23,350 bytes), and 40 compile under
`utf8`.

**[M5.0] STAGE 5 ADDED THE SCRIPTS AND THE POPULATION BARELY MOVED — measured,
and the number is the interesting part.** Of 684 script patterns at default
axes under `-e utf8` (171 values x the two distinct sets x both polarities),
exactly TWO refuse, and they are one set under two names: `\p{Unknown}` and
`\p{sc=Unknown}` at 1,019,008 bytes. Add the other spellings of the same set
(`\p{scx=Unknown}`, `\p{Zzzz}`) and the shipped refusal list is six names for
one set. `\P{Unknown}` COMPILES, and so does every other script — the largest
is `\P{Common}` at 358,339 bytes, a third of the cap.

**Why `Unknown` and nothing else**: it is the DERIVED complement of every
script `Scripts.txt` lists (729 intervals), so it is the one script property
with `\p{C}`'s shape rather than a script's. Script sets are interval-heavy
but not `Cn`-heavy: `Han` is 99,338 code points in 42 intervals. The
prediction that scripts would be a large K53 population — the brief's own —
is REFUTED by the census, and the reason is that the cap prices INTERVALS
through the state count, not members.

**The diagnosis, and it names a cure.** The artifact is three DFA tables —
forward, reverse and ANCHORED — of `states x byte-equivalence-classes`
entries each. For `\p{L}` that is 299 x 100 twice and 453 x 100 once, and
under the default premultiplied table the values run to five and six digits.
With the OPTIONAL anchored machine dropped (`-fno-anchored-dfa`) the same
pattern emits **772,412 bytes and compiles**; with `-fno-premul-table`,
478,719.

`docs/design/dfa_engine/anchored_match_unwrapped.md` §2/§5.2 says that third machine is
**"built OPTIONAL (an overflow is a selection outcome, never a
diagnostic)"**, and `src/core/compile.c`'s `build_anchored_dfa` keeps that
promise for the SUBSET-ELEMS budget — it saves and restores
`Ctx.dfa_overflowed` around the build precisely so the optional machine
cannot turn into a refusal. It does NOT keep it for the emit-BYTES budget,
because that cap is applied to the whole artifact after all three machines
are emitted. **So an optional machine is refusing patterns that compile
without it, which is exactly what its own design forbids.**

**The cure this points at** (NOT built by stage 3, and it wants its own row):
when the emitted artifact exceeds `max_emit_bytes` and an optional anchored
machine is present, drop it and re-emit — the `[SEL-1]` retry's shape, one
budget over. That is a strictly better outcome than a refusal (the artifact
loses `[OPT-2]`'s anchored-entry speed-up and keeps every answer), and it is
observable: `RX_DFA_MATCH` stamps `unwrapped` vs the wrapped form, so the
drop is not silent.

**What this is NOT.** It is not a case for raising D84's caps — the caps are
doing their job, and `\p{Lo}` at 809,079 bytes shows the population sits
right at the boundary rather than far past it. It is not a `\p` bug: the
membership is correct on every one of these patterns under `byte`, and
`tests/uprops/`'s differential compares them under `utf8` too by taking the
answer-identical `-fno-premul-table` axis.

**It also refutes a design claim.** `docs/design/utf8_design.md` §3.3
concludes *"the 'table-size problem' the charter names is, for the DFA route,
measured not to be a problem"* on the strength of `\p{L}` being 283 minimized
states. The state count was right and the conclusion does not follow: the
emitted size is `states x CLASSES x digits`, and under a multi-byte encoding
the byte-equivalence-class count is ~100 rather than the handful an ASCII
pattern has. The design measured one factor of a three-factor product.

**Regression**: `tests/known_fail/k53_uprops_oversize.rxt` — the twelve
D27-blinded axis-4 blocks for these patterns, carrying the oracle's own
answers, excluded from `make test` and run by the ratchet.

**Repro**: `build/pcrec --features unicode-props -e utf8 -p rx -o /tmp/x.c --
'\p{L}'`. **Scheduled**: an engine row after [M5.0] closes; Frank's call
whether it opens sooner, since it is the difference between `\p{L}` working
and not working under UTF-8 at default settings.
