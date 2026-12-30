# r67rev2: walk_loop.md rev 2 (review r425 applied as ruled, evidence re-run in full)

Lane r67rev2 (opus), 2026-12-30, branch lane/memfn-r67 (merged origin/main a8c7020f0 first: docs only moved). Design
only: no kit, src or test code changed. Deliverable: `docs/design/memfn/walk_loop.md` rev 2. Evidence:
`r67rev2_evidence/` (rev 1's `r67design_evidence/` kept).

## Summary

Rev 2 applies every r425 finding as the kit manager ruled (R-3) and main answered (R-2, R-4):
- **Where:** the one loop at the 1-4 compare walks with d >= 0 only: 365 of 605 population sites (274 with the compare
  chain, 91 with a kit-spelled bit test). The 207 table walks and the 33 five-compare walks keep today's text byte for
  byte (LOOP-7).
- **LOOP-12 decided: a form that keeps one taken jump a byte.** At a bit-test CANDIDATE (3 or more written compares,
  constants within one 64-value span: 91 sites, decided from the set) the gcc arm writes the stop as ONE branch-free bit
  test, `(MASK >> ((unsigned)(B - LO) & 63u)) & ((unsigned)(B - LO) <= SPAN)`. With the chain, gcc-16 lays 8 of those
  sites out with a forward jump (-O2 and -O3); with the bit test 0 of 91. The set cannot name the 8 (`n0529` has
  `n0569`'s set and is fine), and keeping today's text at all 91 would put 26 of main's 120 judged rows at 1.00.
  Price: about two instructions a byte at those sites. x86 gcc is unmeasured here; the x86 census must run the same scan.
- **LOOP-3:** P runs over the candidate (`P = S + C`), the stop is read at `P[d]`, the limit is today's bound; no pointer
  outside [S, S+N]; d < 0 not covered (0 sites). Static cost at the d != 0 rows: none (8 = 8 instructions).
- **LOOP-4/9:** the place clause in a general form (every macro whose `#else` arm alone names the site's WV is restated
  by a byte copy directly after the WV pair), working both ways, plus leg (d)'s general form; prototyped on U3's real
  text with 9 in-script controls: 51 of 51 red, 30 of 30 clean cells clean.
- **LOOP-1/8:** the answer leg runs on the two-sided guard-page driver with planted matches and near misses and a
  match floor; S5992/S5993/S5994 are shown to be caught by it.
- **LOOP-5:** U1b withdrawn; the guard class is 14 covered sites (rev 1's 22 held 8 table sites), 34 of main's 120.
- **LOOP-6/10:** §8 is main's amended rule, one verdict on stratum `c`; the cover cells hold no walk (0 of 12) and leave
  R-67's done-when (R-4).
- **D252 (R-D252, R-D252b):** compliance stated item by item (§10a): the row reads facts only, the `#if` stands only in
  WL's macro; the check `compiler_agnostic_check.py`, its four in-script controls and S5999 are in U1's done-when.
- **Full census** (the r425 round's job, copied and pointed here): 606 rows; 241 not rewritten, byte-identical 241 of 241; 365 compared: clang tokens equal 365/365 (arm64, x86), clang machine code equal 365/365 in all four cells (arm64/x86 x -O2/-O3); gcc-16 moved 365/365 at -O2 and -O3; five answer arms equal 365/365 at six guard-page modes, match floor held (least 4 a row); 0 warnings; fold scan 0 flagged at gcc-16 -O2/-O3 and the x86 proxy.

## Findings applied

| r425 id | disposition (as ruled) | rev 2 section |
|---|---|---|
| LOOP-1 | FIX-NOW: guard-page answer leg named S5992's net; plant caught (S5992's plant caught 365 of 365, `end` mode) | §6, §9 |
| LOOP-2 | DOC: 614..724 (median 655), handle written 41-45 times, h >= 2 unreached | §0, §7 |
| LOOP-3 | FIX-NOW: `P = S + C`, `P[d]`, today's limit; d < 0 not covered; S5993 re-aimed (`P[0]` for `P[d]`) | §2.2, §3, §9 |
| LOOP-4 | FIX-NOW: place clause, both directions, U3's sabotage rows (after the use, missing, byte off, no-WL site) | §4 |
| LOOP-5 | FIX-NOW: U1b goes away; the right count (22 = 14 covered + 8 table); the class reported apart | §2.3, §8.1, §11 |
| LOOP-6 | FIX-NOW: main's one verdict procedure; mark 3 "N against O"; the nulls' consequence (a moved null row is a finding to main before the run); 01:15 throughout | §8.1 |
| LOOP-7 | FIX-NOW (re-rule REVERSED): table walks keep today's text, with the static count (9 of 9) and main's 4,130 / 4,134 | §3 |
| LOOP-8 | FIX-NOW: planted matches and near misses, offset 0 / mid / flush at N; floor >= 1 match a row | §6 |
| LOOP-9 | FIX-NOW: leg (d) takes the general form (no `#define`/`#undef` in any body) | §4 |
| LOOP-10 | FIX-NOW: §8.2 and §12 Q1 rewritten; 0 of 12 cover cells hold a walk; done-when = part 2 on main's list alone (R-4) | §8.2, §11, §12 |
| LOOP-11 | FIX-NOW: forced arms by the text edit of R-67's own condition line | §6 |
| LOOP-12 | FIX-NOW: the kit's bit-test spelling at the 91 candidates (one taken jump a byte, 0 of 91 flagged) | §2.5, §3, §9 (S5994, S5998) |
| (R-D252, R-D252b; not r425) | compliance section, the check, its controls, S5999 (rev 1's S5994-inline plant became a shape-check control) | §10a, §9, §11 |

## Evidence re-run

All with the worktree's `build/pcrec` (src identical between 129b49c1d and a8c7020f0; `make CC=gcc-16` build of
09:44), gcc-16 16.2 and Apple clang 21 on the Mac, scripts in `r67rev2_evidence/`.
- `stage1_rev2.out` (`python3 -I census2.py POP`): 606 rows, 605 with a walk, 365 rewritten; 207 table, 33 five
  skipped; bands 1/2/3/4 = 30/186/78/71 (91 bit-test candidates: 43 at 3, 48 at 4); d: 356 at 0, 7 at 1, 2 at 2;
  guard sites 14 (10 left, 7 right, 3 both); bytes added median 655, min 614, max 724.
- `fold0.out` (the chain at every 3-5 compare walk, R67_GATE=0): 3-4 compares flagged 8 at gcc-16 -O2 and -O3 (`n0569`,
  `c0011`, `c0017`, `c0032`, `c0180`, `c0234`, `c0254`, `c0368`), 11 on the clang x86 proxy. `fold0bit.out` (the kit's
  bit test): 0 of 91 at gcc-16 -O2 and -O3, 0 of the candidates on the proxy.
- `fold_d.out`: rev 1 against rev 2 at the d != 0 rows: equal hot loops (8 = 8).
- `u3place.out`: 10 patterns x 3 targets on U3's real ON text (the r425 round's U3 tree, f3584b24e): 30 clean cells
  clean, 51 of 51 controls red, answers equal under gcc-16 and clang (guard-page `end` mode).
- `cover.out`: 0 walks in the 12 cover patterns at main.
- The full job (`fulljob.sh`, the r425 round's `.coord/fulljob.sh` with stage 2 replaced by `stage2b.py` and the fold
  scan added, outputs in this lane's scratch; under the Mac suite FILE lock): run twice, whole, under the lock
  (`owner r67rev2 2026-12-30 11:46 ..`, then 11:54; the lock had been held by r64u3fix from 09:13 to about 11:46, and by
  r68rev2 at 11:50). Run 1 (`stage2b_all_run1.out`): every leg as run 2 except 6 `-e utf8` rows with 0 matches
  (`\p{Block=Cyrillic}` and kin, `[\400-\777]`: the sre generator cannot read them) and S5994's plant missing 4 wide
  rows (it cleared the least member's bit, which no planted match started with). Fixed (UTF-8 plants; the plant aimed at
  the first planted match's stop byte) and re-run whole. Run 2 (`stage2b_all.out`, `fold_all.out`, `movers.tsv`):
  as the summary; S5993 9/9; S5994 90/91, the miss `c0312` aimed at a non-member's bit (`[\xce\xb1\xce\xb2]`), the aim
  restricted to members and that row re-run: caught (`p94_c0312.out`). About 4 minutes each..

## Open questions

- `walk-loop-bittest` (new, §12 Q6): the bit-test spelling at the 91 candidates. Recommended yes; the alternative is
  today's text there. For the kit manager, then main.
- For main: rev 2 under `r67time_rule.md` changes no row's class (all 120 `c` rows hold `_WL(`; table and five rows
  keep O's text), so the list and the rule stand as amended. Main's rule sha256 was not in the rulings file; §8.1 cites
  the file's own hash at c36d60faf (`f6b062c1..`).

## Checks run

- `make -s test-plan-lint`: PASS (2 checks passed, 0 failed), run in the worktree.
- `make -s test-spec-history`: PASS (11 checks passed, 0 failed).
- `python3 -I scripts/summary_lint.py --drift`: 1 drift, not this lane's (`docs/summary/search_kit.md` cites
  `memfn/docs/requests.md` D251, moved by main's own commits); 0 red.
- No `make test`: design only, no code, `.rxt`, pin or sabotage row changed. Sabotage ids S5990-S5999 are a design's
  table, not landed rows.

## OWED

none (the deliver file's `owed: none`). Owed to later units, by design: the x86 census and its fold scan (U2, main's box); the night run (U2).

## STATE AT HANDOFF

OWED: none

Rev 2 complete and committed on lane/memfn-r67. Rulings applied through R-D252b (the rulings file's last entry:
R-1..R-5, R-D252, R-D252b). Open for the kit manager / main: `walk-loop-bittest` (§12 Q6, recommended yes) and
`d252-desc` (§12 Q7). Next: the one-critic re-check of §2.2, §2.5, §3, §4, §8 and §10a, then U1's build (code review
r426). Scratch: /var/tmp/pcrec-claude/scratch/r67rev2/ (populations popv/, pop0/, fold dirs; regenerable from the
committed scripts).
