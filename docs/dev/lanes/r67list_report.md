# r67list: the frozen pattern list and reading rule for R-67's loop

Lane r67list (sonnet), 2026-12-30. Nothing was timed or counted (no cycles, no instructions, on any arm). No file under
`src/`, `cli/`, `lib/`, `memfn/` or `tests/` changed.

## Answer
- **List:** `r67list_evidence/fresh3.tsv`, 190 patterns: 30 each at 1, 2, 3 and 4 written compares (120), 60 whose walk reads
  the table, 10 at five compares (reported only). 95 built with default flags, 95 with `--no-captures`. Stop set rare 75,
  middling 71, common 44. All made; no corpus pattern survived the exclusions.
- **Rule:** `r67time_rule.md`, frozen. Verdict program `r67list_evidence/verdict3.py` (selftest 9 of 9).
- sha256 `fresh3.tsv`: `55bfaab902cab0f95e6ba2d3843081f02abbe6f44b2234ef417f168ce2228a67`
- sha256 `r67time_rule.md`: `0b73a8aa616d0c497fbc67a641cb47ef8b1d01ba4ee8a6a418ccb87f2d652673`
- sha256 `verdict3.py`: `ec33ebdc533aa55024f4188a32a3a674edff71c7777a3ece9ea939c53e762e9a`

## How the list was made (`fresh3.py list`)
- 17,534 candidates: random classes and every one-compare class, in 20 group-free and 12 grouped shapes not used by
  `loopwhy_evidence/fresh.py`; corpus patterns too.
- Kept only where today's pcrec (commit `dec1063a3`) writes the walk macro in the default artifact AND the
  `--memfn=no-walk-vector` text has exactly one byte walk; the compare count is read from that text (a table site's from
  `no-byte-table`, 6 or more). 10,409 had one; 7,209 also had a loop text and a stop set never seen.
- Picked by sha256 of the pattern, a stop set at most twice a stratum, each loop text once.
- **What the model did about captures:** loopwhy built EVERY pattern with `--no-captures`, whether it had a group or not.
  Here a pattern with a capture group is built with `--no-captures` and one without with default flags: half and half.

## Exclusions (`fresh3.py check`, output in `r67list_evidence/check.txt`, CHECK PASS)
Zero pattern overlaps and zero loop-text overlaps against each of: fresh, fresh2, r68_pop, findwhy, loopmend, u2time, bench,
capnight, the patterns the design and requests name, and every string of every evidence and kit file on nine pinned refs; zero
against the loop texts of the .c files already timed; zero stop sets seen before. Control: 9 of 9 planted known patterns caught.
The catch-all's loop texts are rebuilt only for declared patterns (pattern columns, `pattern` lines, python literals: 63,611
strings); the other strings (1.6 million in all) are compared as patterns only.

## `dense` and `late` stay judged (main's ruling, 2026-12-30)
The brief had them report-only; loopwhy's part 2 already counted both (`verdict.py`'s made texts). Main agreed: every loopwhy
text stays judged, word for word. The rule says so; `verdict3.py` needed no change.

## Night estimate
loopwhy's job ran 16,896 programs (264 patterns x 4 arms x 16 rounds) in about 16 minutes: 57 ms a program. Here 190 x 3 x 16 =
9,120 programs: **about 9 minutes** of window (building the objects and texts is outside it). Two hours would hold 126,000
programs, **55 placements** of 4 rounds each. The rule fixes four placements, as loopwhy's; only four 16-byte offsets differ
within a 64-byte line.

## For the kit, writing the job
- Arms `O N O2`; ids as `x:g0000` in `ptime.py`'s lines; each row's flags are column 5 of `fresh3.tsv`.
- `u2time_bundle.py` is on `lane/u2time-x86`, not on main; its `sets()` needs a `-DPCREC_CAND_TRACE` build. loopwhy used one
  in scratch, which a prune may take: build a fresh one.
- The checks before timing are in the rule ("Before the timing").

## Not covered
- No one-compare `==` stop is in `c1`: all 30 are ranges open at one end. The single bytes left either did not give a byte walk
  or were already seen; which, I did not separate.
- Many high-byte stops never occur in the natural texts, so those cells are no-match walks there.
- Premise test: `\b(\d{4})\b --no-captures --features all` gives the byte walk (`RX_MF1_WV`).

## STATE AT HANDOFF
OWED: none. Summary drift seen, not this lane's: `docs/summary/search_kit.md` (requests.md, D251). No rulings file entry (file absent or empty at handoff). Box: two list runs and one check, about 5 minutes each.
