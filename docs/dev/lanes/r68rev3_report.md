# r68rev3: R-68's design and rule, rev 3 after review r428's re-check

Lane r68rev3 (opus), 2026-12-30, branch lane/memfn-r68 (worktree r68design; origin/main merged first, one conflict in
the lanes history index, both sides kept). Design and evidence only; no kit code. Deliverables:
`docs/design/memfn/hop_limits.md` rev 3, `docs/dev/lanes/r68time_rule.md` rev 3 (limit (a), FROZEN-READY DRAFT),
`docs/dev/lanes/r68floor_rule.md` (limit (b), DRAFT, new), evidence in `docs/dev/lanes/r68rev3_evidence/`.
**Baseline: R-67 U1's built code**, lane/memfn-r67 at 7bc3ad695 (r67u1's WIP commit holding the WT and WL writers,
`loop_walk_holds` at 1 to 4 compares), built as `build/pcrec` (gcc-16) in a detached scratch worktree
(`$PCREC_TMPDIR/scratch/r68rev3/base`): `scripts/borrowtree` refuses on the Mac (`/var/tmp` is a link to
`/private/var/tmp`, and it refuses either spelling of the root), so the copy was a `git worktree add --detach`, removed at
the end (- Branch lane/memfn-r68, pushed; rulings file read through R-7 (no later entry), last applied R-7.
- (a): design and rule complete; the rule is FROZEN-READY (STATUS DRAFT until the kit manager writes FROZEN with the
  commit), population pinned (sha256 above). Next: the freeze, then U1a (the build go is the kit's, quoted in its brief).
- (b): DRAFT, eight open items (hop_limits.md section 3.7, `r68floor_rule.md`), band 3 to 5 recommended against R-6's
  3 to 8 (main's).
- Baseline 7bc3ad695 was r67u1's WIP commit (local branch, not yet on origin at the time): if R-67 U1's final text
  differs at a D-hors site's row below, the census (33 s) is re-run at U1a, where `r68a_census.py` re-reads it anyway.
- The scratch worktree at `$PCREC_TMPDIR/scratch/r68rev3/base` was made by `git worktree add --detach` (borrowtree
  refuses on the Mac: `/var/tmp` is a link) and removed with `git worktree remove`; nothing of it is left. Lock taken
  14:21, released 14:47; waited for it from 12:46 (r67u1's priority). AT HANDOFF).

## Summary

- **Limit (a) is the shortest-window fact (R-7): D-hors is declined where the window has k <= 2 positions.** A site
  fact (D252): the stop's own window offsets, already read by `hors_facts`; one `plan_cost.def` row `HORS_WIN_MIN` 3;
  one new fact `SF_HORS_LONG`; the caller-facing deny `--memfn=no-skip-floor`; no rate, no analysis, no compiler.
  E_fail is reported beside every row, never deciding.
- **The corpus at R-67's built code:** 59 D-hors sites over 30 patterns (the same as rev 2 at 129b49c1d); **13 move**
  (7 patterns, all k = 2), 46 keep the jump; no site has k = 1; the largest shift equals k at all 59.
- **Their cost, by machine code and the driver-semantics replay:** the three assertion-bounded sites (`\b(\w\w)\b`,
  `\b\w*?\B\w` x2) lose by count on every compiler; at the eight common-test sites (`..`, `\N{2}`, `[^a]{2}(?=a|)`,
  `[^abc]{2,4}?`, each x2) and `\w\B\w` x2 the count does NOT rule the hop out on gcc-16 (10 of 13) and clang arm64 (8),
  on clang x86-64 only `[^abc]{2,4}?` (2). That is the plain rule's possible cost, shown; the rule's (W, cmp) stratum
  times that case on fresh patterns. Committed cycles: R-3 (`\b(\w\w)\b` jump 20,517 against the table loop 4,130),
  losswhy cause 7 (one step a byte 12,338 against the jump 20,518), job 588's `\b\w*?\B\w` (the hop 0.899 against the
  old compare walk, before R-62's table).
- **E_fail at k >= 3, reported:** 0 sites below 1.4, 4 below 2, 10 below 3 (`...`, `[^\n]{17,25,32}`,
  `\W{2}(?=a|)\W`); by count `[^\n]{17}` loses on every natural text and `[^\n]{25,32}` on most: brought back as
  information, not moved.
- **(a)'s rule, FROZEN-READY:** 96 rows (M 64 k = 2 movers in four strata, judged 48; N 32 k >= 3 nulls, judged 24),
  sha256 `a4c30fca19c9be406ead27bdff659b9b62d57f7319825d0b007d3d6b82c33cb2`, unseen by a widened checked census (every text file of docs/, memfn/docs/, tests/memfn/, every
  extension, plus a substring search of each taken row). LAND / DROP per compiler, one fact for both; mark D on the
  movers; -O3 and the Mac no-only vetoes; `\b(\w\w)\b` the fixed point (a gcc leg whose W/H on `none` is over 0.40 is
  VOID); the cover cells named as the switch's gate after landing.
- **(b) split out as unit (b)**, rebased on R-67 as built: the one row at 3 to 5 compares (R-67 writes no WL at 6+, so
  band 6 is a true null and the deny restores R-67 landed); DRAFT with eight open items; it does not hold (a).

## Findings applied (review r428 re-check, as ruled by the kit manager; R-7)

| id | disposition | where |
|---|---|---|
| ESH-R2 | FIX-NOW as ruled: limit (a) is the shortest-window fact, k <= 2 declined; E_fail reported, not deciding; every k >= 3 corpus site E_fail would have declined listed with counts; any that loses brought back with numbers | hop_limits.md section 0, section 2.1, section 2.4; rule "The question", "Not said" |
| ESH-R1 | FIX-NOW: `replay3.py` restarts at the window's end after a match (the driver's semantics); rev 2's validation re-derived (`replay3_out.txt`); rev 2's "ranks better on every text" and "realized 3.5 to 9.5" withdrawn | hop_limits.md section 2.4, section 2.5; `replay3.py`, `replay3.tsv` |
| ESH-R3 | NOTED into ESH-R2: the k = 2 windows above rev 2's gap (`..`, `\N{2}`, `[^a]{2}(?=a|)`, `[^abc]{2,4}?`, `\w\B\w`) are now movers | hop_limits.md section 2.2, section 2.3 |
| ESH-R4 | FIX-NOW (text): (a)'s arms carry no floor deny (unit (a)'s build has no (b)); the direction of the error stated (it can only favour the hop); the M marks printed again over the rows outside B3 to B5 | rule "Programs"; hop_limits.md section 3.5 |
| COORD-R1 | FIX-NOW: `earlier3.py` widens the census to every text file under docs/, memfn/docs/, tests/memfn/ (every extension: TAB fields, backtick spans, `.py` literals, pattern-like tokens), R-67's build branch files and rev 2's population, with a SUBSTRING search of every taken row; its check names the three rows the re-check found (`[^\n]{24}`, `[a-z0-9]{18}`, `[0-9a-f]{12}`); regenerated and re-pinned | rule "Population"; `earlier3.py`, `gen_pop3.py` |
| COORD-R2 | FIX-NOW as ruled: the baseline is R-67 as built (7bc3ad695); (a)'s census and population are made on it; (b)'s row rebased to 3 to 5 (no WL at 6+), C6 a true null, the deny restoring R-67 landed; `bothform.py` re-run listed as (b)'s open item 3 | hop_limits.md header, section 3.3, section 3.7; `r68floor_rule.md` |
| FLOOR-R1 | NOTED -> answered by the rebase: the bound 8 goes; the band ends at 5 (recommended; main's, against R-6's 3 to 8) | hop_limits.md section 3.3, section 3.7 item 2 |
| FLOOR-R2 | DOC -> (b)'s open item 4 | hop_limits.md section 3.7 |
| FLOOR-R3 | DOC -> (b)'s open item 5, and section 3.3 (the `#else` 6 from `WF_WALK_TABLE_CMPS`) | hop_limits.md section 3.3, section 3.7 |
| DRIFT-1 | DOC: R-6's sentence replaces every "waits for the owner (`table-by-compiler`)"; rev 2's section 9 questions 1 and 2 closed | hop_limits.md section 3.3, section 5; `r68floor_rule.md` "Verdict" |
| (R-7) SPLIT | (a) alone, first, its own unit (U1a, U2a), rule and landing; (b) a second unit with its own rule file | hop_limits.md section 0, section 2.8, section 3; the two rule files |
| (R-7) main's condition 1 | the k <= 2 sites where the hop may win today counted, with cost before and after | "The k<=2 sites and their cost" below |
| (R-7) main's condition 2 | the rule frozen-ready before timing; mark D on the movers, k >= 3 a NULL | "The rule for (a)" below |
| (brief) cover cells | named as R-68's done-when, the switch's gate after (a) and R-67 land (LOOP-10) | hop_limits.md section 2.8; rule "Verdict" |

## The k<=2 sites and their cost

`census/census.txt`, `census/moved.tsv` (made by `census3.py` at the baseline; 33 s under the Mac suite lock).
Hot-loop instructions/branches (H the hop, W the row below), bytes, and the hop's advance a failing probe at the
driver's semantics:

| pattern (sites) | W | bytes H -> W | gcc-16 arm64 H, W | clang arm64 H, W | clang x86-64 H, W | advance (prose, source, log, records) | hop not ruled out (gcc / clang a64 / x86) |
|---|---|---|---|---|---|---|---|
| `..` (2), `\N{2}` (2) | B-walk, WL | 15,107 -> 14,987 | 7/2, 6/2 | 6/2, 6/2 | 9/2, 5/2 | 1.57 1.54 1.50 1.63 | 4 / 4 / 0 of 4 |
| `[^a]{2}(?=a\|)` (2) | B-walk, WL | 15,133 -> 15,014 | 7/2, 6/2 | 6/2, 6/2 | 9/2, 5/2 | 1.49 1.50 1.52 1.47 | 4 / 4 / 0 |
| `[^abc]{2,4}?` (2) | B-walk, WL | 15,133 -> 15,015 | 8/2, 8/2 | 7/2, 7/2 | 10/2, 7/2 | 1.53 1.52 1.50 1.73 | 4 / 4 / 4 |
| `\w\B\w` (2) | B-walk-table | 15,251 -> 15,238 | 8/2, 6/2 | 14/3, 6/2 | 14/5, 6/2 | 1.67 1.74 1.58 1.66 | 4 / 0 / 0 |
| `\b\w*?\B\w` (2) | B-walk-table | 15,732 -> 15,719 | 9/3, 6/2 | 13/4, 6/2 | 24/9, 6/2 | 1.38 1.43 1.38 1.41 | 0 / 0 / 0 |
| `\b(\w\w)\b` (1) | B-walk-table | 14,051 -> 14,038 | 13/2, 6/2 | 12/2, 6/2 | 12/2, 6/2 | 1.26 1.31 1.26 1.28 | 0 / 0 / 0 |

- **Count of k <= 2 sites where the hop may win today: 10 of 13 (gcc-16), 8 (clang arm64), 2 (clang x86-64).** An
  UPPER bound: the count does not charge the hop its two dependent loads, nor the walk's exits to the verify against the
  hop's own. All are windows of common tests (m(STOP) about 0.99 at `..`).
- **Where it surely loses:** the three assertion-bounded sites, on every compiler.
- **Committed cycles:** R-3 (`\b(\w\w)\b` with groups on the DFA, gcc 15.2 -O2 x86, 4 KB no match: H 20,517, W 4,130;
  dense H 36,397, W 30,930); losswhy cause 7 (one plain step a byte 12,338 against the jump 20,518, the verify at every
  `\w` byte); job 588 esh04 (`\b\w*?\B\w`, k = 2: alpha 0.899, the hop faster against the then-row-below, a 7-compare
  walk; the row below is now the table loop, 6 instructions against the hop's 9 on gcc-16). No committed cycle exists
  for the common-test k = 2 windows: the rule's M stratum (W, cmp) is where they are first timed.

## The rule for (a)

`docs/dev/lanes/r68time_rule.md` rev 3, STATUS DRAFT, FROZEN-READY (no open choice left; the kit manager freezes it).
- Population `r68rev3_evidence/r68a_pop.tsv`, sha256 `a4c30fca19c9be406ead27bdff659b9b62d57f7319825d0b007d3d6b82c33cb2` (`gen_pop3_out.txt`): the census read 1,723,415 seen strings (2,680 rev 2 sources plus every
  text file of docs/, memfn/docs/, tests/memfn/, R-67's branch files and rev 2's population), compiled 248,831
  pattern-like ones to 77,573 search texts; of 7,110 candidates 245 were seen, 2,160 judged, 23 dropped by search text
  and 6 as a substring of a census file. M: 16 a stratum, E_fail 1.028 to 1.823 (median 1.333, 37 of 64 below 1.4),
  the first 48's declined walks table 24, B2 11, B4 10, B5 3. N: 16 a stratum, k 3 to 28. Made in 5 min under the lock
  (a first, single-core try was killed at 16 min and the pool made of processes).
- Arms: H `--memfn=no-skip-floor` (today), W the U1a build's own text, H2 the null; no floor deny (unit (a) has no
  (b)). N rows must be byte-equal across H and W at the census or the run stops (the fact moved a k >= 3 site).
- Marks A to D (F printed) on M's judged rows; `near` judged (the hop's best text at k = 2); per-stratum and
  E_fail-split marks printed only. Second null over N.
- Verdict: per compiler LAND / DROP / VOID, gcc 15.2 and clang 21 -O2 on x86 deciding; (a) lands only if both LAND and
  no veto (the Mac, -O3 on x86, no-only); a differing line goes to main.
- Fixed point `\b(\w\w)\b` in every leg; the x86 gcc -O2 leg VOID if its W/H on `none` is over 0.40 (main read 0.20).
- Cover cells: R-68's done-when, named as the switch's gate after (a) and R-67 land (LOOP-10), outside the rule.

## Unit (b) after

`docs/dev/lanes/r68floor_rule.md` (DRAFT) and hop_limits.md section 3: the one row with both stop tests and the count,
rebased on R-67 as built at 3 to 5 compares; C6 a true null; the deny restores R-67 landed; (b)'s base is R-67 landed
with (a)'s state. Open items (section 3.7): its population (rev 2's (b) rows are an earlier list now), the band (3 to 5
recommended, against R-6's 3 to 8: main's), `bothform.py` re-run against the built text, the near-cap sibling
(FLOOR-R2), the numbers' homes (FLOOR-R3), its pins and sabotage S6005 to S6009, its spec hunks, its units U1b/U2b.
None holds (a).

## Checks run

- `make -s test-plan-lint`: checks failed 0. `make -s test-spec-history`: checks failed 0 (the first run went red
  on this report's own `hop_limits.md §2.x` cites, read as `limits.md` sections; the report now writes "section").
- `scripts/check_claudemd_size.sh --all`: 521 files within limits. `python3 -I scripts/summary_lint.py --drift`: 0 drift.
- The evidence runs, at the baseline build, under the Mac suite lock (14:21 to 14:47): `make_pats.py` 6,522 patterns;
  `census3.py` 59 sites, 0 unparsed, 13 movers; `replay3.py` 114 rows; `gen_pop3.py` rc 0, its census check passed (every
  named source contributes; the nine seen patterns seen by the field and the substring match), its final clash check
  zero (fresh3.tsv, job 588, rev 2's population, every seen string, every census file as a substring).
- Not run (design only, no code): `make test`, the sabotage matrix, anything timed.

## OWED

none.

## - Branch lane/memfn-r68, pushed; rulings file read through R-7 (no later entry), last applied R-7.
- (a): design and rule complete; the rule is FROZEN-READY (STATUS DRAFT until the kit manager writes FROZEN with the
  commit), population pinned (sha256 above). Next: the freeze, then U1a (the build go is the kit's, quoted in its brief).
- (b): DRAFT, eight open items (hop_limits.md section 3.7, `r68floor_rule.md`), band 3 to 5 recommended against R-6's
  3 to 8 (main's).
- Baseline 7bc3ad695 was r67u1's WIP commit (local branch, not yet on origin at the time): if R-67 U1's final text
  differs at a D-hors site's row below, the census (33 s) is re-run at U1a, where `r68a_census.py` re-reads it anyway.
- The scratch worktree at `$PCREC_TMPDIR/scratch/r68rev3/base` was made by `git worktree add --detach` (borrowtree
  refuses on the Mac: `/var/tmp` is a link) and removed with `git worktree remove`; nothing of it is left. Lock taken
  14:21, released 14:47; waited for it from 12:46 (r67u1's priority). AT HANDOFF

- Branch lane/memfn-r68, pushed; rulings file read through R-7 (no later entry), last applied R-7.
- (a): design and rule complete; the rule is FROZEN-READY (STATUS DRAFT until the kit manager writes FROZEN with the
  commit), population pinned (sha256 above). Next: the freeze, then U1a (the build go is the kit's, quoted in its brief).
- (b): DRAFT, eight open items (hop_limits.md section 3.7, `r68floor_rule.md`), band 3 to 5 recommended against R-6's
  3 to 8 (main's).
- Baseline 7bc3ad695 was r67u1's WIP commit (local branch, not yet on origin at the time): if R-67 U1's final text
  differs at a D-hors site's row below, the census (33 s) is re-run at U1a, where `r68a_census.py` re-reads it anyway.
- The scratch worktree at `$PCREC_TMPDIR/scratch/r68rev3/base` was made by `git worktree add --detach` (borrowtree
  refuses on the Mac: `/var/tmp` is a link) and removed with `git worktree remove`; nothing of it is left. Lock taken
  14:21, released 14:47; waited for it from 12:46 (r67u1's priority).
