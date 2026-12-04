# process.md -- crit-u2c2code (r160), coordinator notes
- Setup start 2026-12-03T22:06:21-05:00; critics launched 2026-12-03T22:10:15-05:00; draft 2026-12-03T22:37:00-05:00.
- Builds (all nice -n 19, unlocked; the queue was running u2c2's own make test): SUBJECT review tree + BASE archive in parallel (-j2 each) ~5 min; 9 plants + 2 old plants (seeded incremental) + ASan + ctrace + injected lib: ~15 min.
- Coordinator sweep: 8,204 rows x 2 compiles in 2 shards, 2.6 min: 7,713 SAME, 491 ERR-BOTH, 0 DIFF (same tally as r158 on the same populations).
- Agents (all returned in the launch turn; every final reply undeliverable as expected; every findings file complete with CRITIC COMPLETE and a lanecheck .done): memory opus ~6.6 min, 1 finding; mechanism opus ~7 min, 8 items, 0 compiles; identity sonnet ~15 min, 0 findings, ~150 compiles; checks opus ~17 min, 8 findings, 6 variants + ~75 runs; verifier sonnet ~3.8 min, all HOLDS except MECH-4's run-time effect (NOT VERIFIED). Coordinator plant V8 (frame.c kind check deleted) settled CHECKS-8: HOLDS.
- Overlaps: F-1 found by MECHANISM (caller-side save/restore) and CHECKS (laundered internal error) from opposite sides. No other duplicates.
- Blinding: no leaks noticed; denied lane files deleted from the review tree, BASE and every plant tree before briefing.
- Kit defects: (1) prebuilt build-asan/product_check lacked run_core_tests.sh's -DGROWTH_HEAPCAP (died in ASan mmap under RLIMIT_DATA); MEMORY relinked its own. (2) `make BUILD_DIR=build-alloc ... all` fails (pcrec-analyze needs injector symbols); build the library target only, as the Makefile's alloc recipe does. (3) kit/sc.sh used `timeout 300`; CHECKS ran plant:S3836's fork chain under it for 300 s. (4) bare `tail -2` fails on this box (uutils): `tail -n 2`.
- Coordinator incident: an UNQUOTED heredoc writing this file executed its backticked text (a `make` that stopped at once on target `...`, two `tail`s waiting on stdin, two bare `timeout`s); stopped by TaskStop; verified no change to the main tree (git status clean; build-alloc/ predates the round). Lesson: quoted heredocs ('EOF') for every note file.

## Process observations
- Owner-requirement lenses worked as staffed: MEMORY answered (1) with static + dynamic evidence; MECHANISM's census answered (2) with file:line counts.
- IDENTITY found nothing in ~15 min; with the coordinator sweep done before launch and the moved boundary unreachable from the CLI, it could have been folded into CHECKS (it did confirm cost).
- The verifier was cheap because nearly every item was a quote or a one-call repro.

## Proposed changes
- Skill 3.2 (kit): sanitizer copies of unit checks are built with the RUNNER's own defines and SANFLAGS (read tests/core/run_core_tests.sh), not bare -fsanitize.
- Skill 3.2 / COMMON: every kit wrapper running a planted unit check runs under scripts/watchdog (tree RSS + wall), never `timeout`: a red drill of a jump mechanism can fork-chain (CHECKS-1).
- Lens table (premise/soundness, D and C): for a subject adding a non-local exit, ask "what has the exit already WRITTEN when it chooses its target, and does every landing want it?" (F-1: two lenses, two sides). TOP proposal.
- Lens table, check adequacy: a refusal drill whose 'refused' signal is the landing itself gets a coordinator plant with the guard deleted (F-3/V8).
- Lens table, mechanism/slot tracing: a 'complete registry table' claim gets a grep census of save/restore pairs around code that can fail, trace build included, and "is this landing ever a resume?" (F-10).
- Coordinator notes are written with quoted heredocs only (incident above).

## Framework notes
- ~45 min wall from launch to draft with four critics and a verifier returning synchronously; files-as-delivery made the undeliverable replies irrelevant. Owner requirements stated as REQUIRED lenses in the launch prompt mapped one-to-one onto lenses and gave the draft its verdict structure.
