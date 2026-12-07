# nodumpsan report (2026-12-06, sonnet)

## Summary
e395fadd3's `tests/lib/nodump.h` (prctl PR_SET_DUMPABLE 0) changes a sanitizer's
death path: under UBSan with `abort_on_error=1` a non-dumpable process exits 1
instead of dying by SIGABRT (premise reproduced: rc 134 dumpable, rc 1 with
nodump.h). The header's claim "same wait status" was false under sanitizer
builds. Fixed at the class level: the header is a no-op in a sanitizer build.
ASan was NOT affected in the repro (rc 134 either way); it steps aside anyway
for one uniform rule. Commit c602168a6 (plus this report commit).

## Mechanism
ONE define, `-DPCREC_SANITIZED`, added in ONE place: the Makefile's
`UBSAN_CFLAGS`, `ASAN_CFLAGS`, `SAN_CFLAGS` (they feed both GENCFLAGS and
SANFLAGS, so every sanitizer compile of a test binary and of the compiler
carries it; cloud shards run these same make targets). GCC defines
`__SANITIZE_ADDRESS__`/`__SANITIZE_THREAD__` itself but nothing for UBSan, hence
the define. nodump.h's body is now
`#if defined(__linux__) && !defined(PCREC_SANITIZED) && !defined(__SANITIZE_ADDRESS__) && !defined(__SANITIZE_THREAD__)`.
Header comment and tests/lib/CLAUDE.md corrected (plain: status unchanged;
sanitizer: no-op; a new sanitizer flag set must carry the define). Rejected:
runtime env sniffing (trap_row sets UBSAN_OPTIONS itself in plain builds too).

## Sites
- tests/code/run_code_tests.sh:564 trap_row (-include, $GENCFLAGS): runs under ubsan/asan, checks death status; covered by GENCFLAGS carrying the define. This is the failing site.
- tests/code/d27/run.sh:112 (-include): GCCF has no sanitizer flags and no GENCFLAGS; never sanitized; covered trivially (nodump stays active).
- tests/callouts/checks.c:13 (compiled with $GENCFLAGS in run_callouts_tests.sh:116, in the san manifest): runs under sanitizers, `checks trap` expects __builtin_trap's signal; covered (no-op there).
- tests/growth/growth_driver.c:58: run_growth.sh is OWN-TIER (opt-in, not in the san manifest) but builds with its own copy of the ASan flags: `__SANITIZE_ADDRESS__` covers it with no edit.
- tests/core/alloc_check.c:163: built by run_alloc_tests.sh with plain CC (DEFER-PLAIN in san_excluded.txt); never sanitized; if wired later, GENCFLAGS carries the define.
- tests/thread/ts4_driver.c:45: run_stackdepth_tests.sh uses $GENCFLAGS (TODO-WIRE, not in the manifest today); covered when wired; the default arm dies of SIGSEGV, no sanitizer status expectation today.
- tests/core/start_readers_check.py: NOT a nodump.h user; e395fadd3 only turned an uncaught exception into a message+exit 1 there. Nothing to cover.
- memfn/tests/g2/g2_mfind_driver.c:49 and g2_any_driver.c:36: carry the prctl guard INLINE (own copy, kit tree), so the mechanism does NOT cover them. Not in the pcrec san manifest, and read-only for this lane. If the kit ever runs them under a sanitizer expecting a death status, the exact edit is `#if defined(__linux__) && !defined(PCREC_SANITIZED) && !defined(__SANITIZE_ADDRESS__)` replacing `#ifdef __linux__` at g2_mfind_driver.c:44 (and the matching line near g2_any_driver.c:36), and its comment's "wait status unchanged" qualified. Manager's call; not needed for the current red.

## Plants
(i) 6-line repro `return *(volatile int*)0;`, -O1, abort_on_error=1: ubsan flags: rc 134 plain, rc 1 with `-include nodump.h` (before), rc 134 with `-include nodump.h -DPCREC_SANITIZED` (after); asan flags (`-fsanitize=address,leak`): rc 134 in all three (unaffected before; stays 134).
(ii) prctl(PR_GET_DUMPABLE) driver with `-include nodump.h`: plain build 0 (still non-dumpable); `-DPCREC_SANITIZED` 1; `-fsanitize=address` 1.

## Runs
OWED. The box lock was held (queue job 700-u2fwire-maketest); my chain waits in
`boxlock run --label nodumpsan-code` (plain build + plain run_code_tests, then
`make ubsan-locked` and `make asan-locked` with SAN_SCRIPTS=tests/code/run_code_tests.sh).
Logs in /var/tmp/pcrec-pcrec/scratch/nodumpsan/: plain.log (ends `PLAIN_RC=`),
ubsan.log (`UBSAN_RC=`), asan.log (`ASAN_RC=`), `done` file when finished.
Completion = those files; the ubsan log must show the "other-signal" row ok, not
"exit 1, wanted a non-trap signal". Cloud ubsan/asan runs dispatched on the final sha (see done message).

## STATE AT HANDOFF
Last ruling applied: R-1 (start_readers_check.py and g2_mfind_driver.c covered in Sites; memfn untouched). Commits on lane/nodumpsan; runs owed as above.
