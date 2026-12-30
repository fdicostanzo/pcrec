# r67design: the design of R-67 (the window search's loop as one loop for gcc)

Lane r67design (opus), 2026-12-30, branch lane/memfn-r67 off origin/main 129b49c1d. Design only: no kit, src or test
code changed. Deliverable: `docs/design/memfn/walk_loop.md` rev 1. Evidence: `r67design_evidence/`.

## Summary

R-67 is designed as one unit of kit code (U1) plus main's verdict on its box (U2). The kit writes two more file-scope
macros next to the walk macro `<UP>_MF<h>_WV`: the window test `<UP>_MF<h>_WT`, and the loop `<UP>_MF<h>_WL`, defined
by `#if defined(__GNUC__) && !defined(__clang__)` as one loop (a pointer walk with the usual way hinted) and by
`#else` as today's loop token for token. The statement names WL. Prototyped by text over main's own default
artifacts (605 population sites): clang tokens and machine code equal at -O2/-O3, arm64 and x86 (61 of 61 sampled);
gcc-16 moves 61 of 61; five answer arms equal 61 of 61; +636 bytes median, 722 worst; U3's redefinition composes with
one more pair (61 of 61). One finding changes R-67's done-when: the `cover` row's loss is the single pattern
`\b(\w\w)\b` (3.72 of today), whose hop R-67 does not touch.

## The design in one page

- The text and the `#if`: walk_loop.md §2.1 (it sits in E-find's define, at file scope, after WV; defines
  `<UP>_MF<h>_WL`; any compiler but gcc gets today's loop).
- Spelling Qs (the test kept over C in its own macro), not loopwhy's Q (the test over the pointer): Q writes the test
  twice (257,048 bytes more at a 2,000-position window, against 679) and is red under the harness's `-Werror` on 59 of
  61 (an unused end pointer); the hot loop is equal to Q's on 118 of 121 sites, +1 or +2 instructions on 3 (sites whose
  test reads C in an edge guard: gcc keeps C as a second counter). Fallback U1b if x86 part 1 shows it (§2.3).
- Where: B-walk at 1 to 4 compares and B-walk-table, 572 of 605 sites; 5 compares keep today's text (the frozen rule);
  D-hors's hop (`\b(\w\w)\b`) not covered (§3).
- U3: lands after; bracket B adds `#undef <UP>_MF<h>_WL` plus OFF's `#else` line byte for byte; C18's exclusivity,
  leg (b) and leg (d) re-worded; U3's yardstick denies the three level rows, not `walk-vector` (§4).
- Clang census: `r67_census.py` from `u2p_census.py`, OLD = `--memfn=no-walk-loop` checked byte-identical to the base
  build (no U2NOW-style drift), floor 572 on the Mac (§5). Answers: four arms, incl. `--memfn=no-walk-loop` under gcc
  (test-axes) and `-U__clang__` under clang (§6).
- Pins: no abi step (D207), (B) re-pin, the `walk-loop` row, spec hunks in tuning.md (new §2.66) and registry.md §6,
  sabotage S5990-S5997 (§9). Units §11; questions §12.

## Evidence re-run

All at main 129b49c1d, `make -s -j8 CC=gcc-16` in the worktree; prototype scripts in `r67design_evidence/`.
- `stage1.txt`: `python3 census.py OUT` (form Q) and `R67_FORM=Qs python3 census.py OUT`: 606 rows, 605 with a walk,
  605 rewritten; Qs bytes added median 636, min 614, max 722; Q median 548, max 2,526.
- `stage2_Qs.txt` / `stage2_Q.txt`: `python3 stage2.py OUT 10` (61 rows): tokens eq 61/61 (clang arm64, x86); machine
  code eq 61/61 at clang arm64 O2/O3 and x86 O2/O3; gcc-16 moved 61/61 at O2/O3; answers equal 61/61 over five arms;
  warnings under gcc-16 -Wall -Wextra -Wshadow: Qs none, Q `-Wunused-variable` on 59.
- `hot.txt`: `python3 hotcmp.py OUT 5` (121 rows): Qs - Q instructions 0 on 118, 1 on 2, 2 on 1 (c0005, c0040, n0531).
- `u3comp.txt`: `python3 u3comp.py OUT 10`: 61 rows, answers equal 61, both compilers preprocess to the `<H>wv` call.
- `cap.txt`, `cover_cells.txt` (from committed `capnight_evidence/night_2026-12-30/pass1.tsv.gz`), `d4_asm.txt`
  (`\b(\d{4})\b`: today 12 instructions and 3 taken jumps a byte on gcc-16 arm64; Q 8 and 1; Qs 9 and 1).
- Not run: the full 605-row stage 2 (about 7 minutes; the Mac suite lock was held by r64u3fix the whole session), so
  stage 2 numbers are a one-in-ten sample. The full census is U1's done-when.

## Open questions

Sent to the manager with recommendations (walk_loop.md §12):
1. `r67-cover-c15` — the cover N row fails on `\b(\w\w)\b` alone (3.722; the other 11 at 0.944-1.009; mean without it
   0.976). Recommend: R-67's cover mark reads the cells R-67's loop runs in; c15 to its own item.
2. `walk-loop-spelling` — Qs (recommended) or loopwhy's Q.
3. `walk-loop-tables` — include B-walk-table sites, judged as their own stratum (recommended yes).
4. `walk-loop-deny-class` — R-67 says test-only; D195's rule says caller-facing for a mechanism that can be slower
   (recommended caller-facing, like `byte-table`).
5. `walk-loop-u3-pair` — the second C18 pair widens D240 add. 3 by one shape (recommended accept).

## Checks run

- `make -s test-plan-lint`: 2 passed, 0 failed. `make -s test-spec-history`: 11 passed, 0 failed.
- docs/dev/lanes/CLAUDE.md is NOT given a per-lane line: it is at 4,012 of its 4,096-byte cap and lists lane files by
  pattern; the report is in the history index (`docs/dev/history/claude_md/docs__dev__lanes.md`), as for every lane.

## OWED

None for this design lane. The x86 census, part 1 and part 2 of the timing and the cover cells are U2's, main's.

## STATE AT HANDOFF

- OWED: none
- Committed and pushed on lane/memfn-r67. Rulings file `r67design_rulings.md`: empty at every checkpoint (no ruling applied).
- Checks: `make -s test-plan-lint` (2 passed, 0 failed) and `make -s test-spec-history` (11 passed, 0 failed), both green at this commit.
- Next: one design critic on walk_loop.md rev 1 (R-67 PROCESS), main's answers to the five questions, then U1.
