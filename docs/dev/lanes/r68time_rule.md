# r68time: the rule for R-68's limit (a), the hop's shortest window, written before any data

STATUS: FROZEN rev 3.1 (frozen by the kit manager, 2026-12-30 ~16:30, at the commit that writes this line; was: DRAFT rev 3.1, FROZEN-READY (lane r68rev3, 2026-12-30, after review r428 and its re-check, rulings R-1 to R-7; rev 3.1: lane r68freeze, the text fixes of r428's second re-check, ruling R-10; the population did not move).
Every choice is settled in this text; it FREEZES when the kit manager writes `FROZEN <date>` on this line with the commit
that freezes it. The freeze commit is pinned in the job (`tests/memfn/timing/r68a_job.sh`, built in unit U1a of
`docs/design/memfn/hop_limits.md` rev 3), whose `--dry-run` refuses a rule that is not FROZEN. `r68a_ana.py` carries the
rule out; if the two differ, this file holds. Where it and hop_limits.md (section 2) differ, this file holds after the
freeze. The limit is R-68's, given go by D251 (the owner: "two-byte-hop: go ahead"); the fact is R-7's (the kit
manager, with main's agreement): **the hop is declined at k <= 2**.

Limit (b), the compare floor, is a SEPARATE unit after this one, with its own rule (`docs/dev/lanes/r68floor_rule.md`,
DRAFT); nothing here reads it, and it can neither hold nor move this verdict (R-7: "(a) goes ALONE, first").

**Seen before it was written.** The population is unseen BY PATTERN (below), not by question:
- times: job 588 (`s3_evidence/esh_588.tsv`, s3_report.md 6.5), D-hors against the row below at 12 sites, among them
  one k = 2 corpus site (`\b\w*?\B\w`, the hop faster, 0.899); losswhy cause 7 and main's reading of `\b(\w\w)\b` (R-3:
  today 5,506 cycles, the jump 20,517, today's table loop 4,130, R-67's loop with the table 4,134); capnight's cure;
  loopmend's x86 verdict;
- counts: hop_limits.md rev 3's census of every corpus D-hors site at R-67's built code (`r68rev3_evidence/census/`,
  machine-code counts and the driver-semantics replay), rev 2's and rev 1's counts, and r428's critics' replays.
The fact (k <= 2) was ruled with all of that in view.

## The question

Does a window search at a site whose window has k = 2 positions, which takes D-hors (the hop by a shift table) today,
run no slower anywhere and faster where the hop cannot pay, when D-hors is declined there (the row below renders it)?
One answer per compiler: LAND (the fact ships: D-hors needs three positions) or DROP (today's: two positions).
No value is chosen by this run: the fact has one number, and E_fail (hop_limits.md section 2.4) is REPORTED beside every
row, never deciding.

## Population (`r68rev3_evidence/r68a_pop.tsv`, sha256 a4c30fca19c9be406ead27bdff659b9b62d57f7319825d0b007d3d6b82c33cb2)

Written by `r68rev3_evidence/gen_pop3.py` at R-67 U1's built code (lane/memfn-r67 fefe435e8 as of r68rebase, R-8, which re-derived the rows at it: byte-identical, the rows' sha256 7b4178bb69accbc48e09ffd7aba5780e4734bdfd5787b1b7b054f4dddc7e6738 over the lines without the header; at the freeze (rev 3.1, COORD-1) `gen_pop3.py` is re-run and still gives exactly those rows: its self-exclusion takes every committed COPY of its output as its own (`earlier3.py` `is_self`; the re-run command and refs are in `r68freeze_evidence/commands.txt`); first generated at WIP 7bc3ad695; the WT/WL writers
committed; COORD-R2), all `--no-captures`, ordered by sha256 of the pattern inside each stratum, nothing chosen by hand.
- **M, the movers:** 64 generated windows with k = 2 that take D-hors at the baseline (one `<H>sh[256]` site), taken in
  turn from four strata: (W, tab), (R, tab), (W, cmp), (R, cmp). W: the window's match mass M >= 0.5 (it fails by its own
  common tests); R: M < 0.5 (it fails by a rare test: an assertion's context byte, a rare position). tab: the declined
  walk reads a table (B-walk-table); cmp: it writes compares (B-walk, R-67's WL where it writes 1 to 4). The JUDGED rows
  are, IN EACH STRATUM, the first 12 by `rank` left after the drops (R-10, FREEZE-1/-2). "The drops" are BOTH kinds: the
  census's (a row that is not a single D-hors mover, or whose texts differ from the build rule below) and the dry run's
  (a bench or search-text match). A dropped row is REFILLED from THAT STRATUM's own spares, in rank order, until the
  stratum has 12 or no spare is left; a stratum is never refilled from another one. The rest are never timed.
  As frozen: 16 rows a stratum; E_fail (default) 1.028 to 1.823, median 1.333, 37 of 64 below 1.4; 36 of 64 read a
  context byte; the declined walks of the first 48: table 24, B2 11, B4 10, B5 3 (at five compares R-67 writes no WL:
  today's loop).
- **N, the nulls:** 32 generated windows with k >= 3 that take D-hors; the fact does not move them, so their two arms
  are ONE program. Two strata in turn: k 3 to 8 (R-68's "windows of 2 to 8 bytes") and k 9 and over. The judged rows are
  the first 24 by `rank` left after the drops, refilled from the spares in rank order (as frozen: 16 a stratum, k 3 to 28). They are timed as the run's second null, in no mark and no verdict clause.
- Per row the file holds k, the largest shift, E_fail under default, log and weblog, E_rate, m(STOP), M, whether a test
  reads a context byte, the stratum and the declined walk's kind (`w_walk`).
- **Excluded, by a checked census (COORD-R1):** `r68rev3_evidence/earlier3.py` takes as SEEN every string rev 2's census
  took (every lane's evidence under docs/dev/lanes/ and tests/memfn/timing/, u2time's list, R-67's frozen list at
  c36d60faf, review r428's files and its re-check), and, widened: every TAB field, backtick span, `.py` string literal and
  pattern-like token of EVERY text file under docs/ (reviews, spec, design and measurements included), memfn/docs/ and
  tests/memfn/, of every extension; every file R-67's build branch adds or changes; and rev 2's own population (its
  critics compiled it). A candidate equal to a seen string is dropped; each row TAKEN is also searched as a SUBSTRING of
  the whole text of all those files (as written, with every backslash doubled, and unicode-escaped) and dropped if found;
  a candidate whose search text (the kit's file-scope tables and macro lines and the scan statement) equals a seen
  pattern-like string's is dropped. The census's check fails unless every source it names contributes and `[0-9a-f]{7}`,
  `[a-z]{6}`, `[0-9a-f]{8}`, `[a-z]{4}`, `\b(\w\w)\b`, `([^a-z ])`, `[^\n]{24}`, `[a-z0-9]{18}` and `[0-9a-f]{12}` are
  seen by both matches. The generator then CHECKS the frozen rows against fresh3.tsv, job 588's three tables and rev 2's
  population, by pattern: zero.
- **At the dry run:** the job drops every row whose pattern OR SEARCH TEXT equals a bench pattern's on the box, and
  every row of R-67's frozen list (none by construction), and prints them; it never adds a row beyond the spares.
- **The judged rows are read from the census, not assumed:** before any timing the job compiles each row at the job's
  commit and keeps an M row only if H's text holds `<H>sh[256]`, W's does not, W's text equals the same build's
  `--memfn=no-window-skip` text byte for byte, and the two arms' machine code differs in the leg. An N row is kept only if
  H's and W's TEXTS are EQUAL byte for byte and hold `<H>sh[256]`; **an N row whose texts differ is a census FAILURE**:
  the fact moved a k >= 3 site, the run stops before timing (no leg is read) and goes to main with the row. The census
  file lists every dropped row with its reason. **Floors:** 40 judged M rows and 20 judged N rows per leg; under either,
  that leg is INCOMPLETE.

## Programs (each one shared object, `CC -O<l> -w -shared -fPIC`, loopmend's driver)

- **H** the hop: the U1a build with `--memfn=no-skip-floor` (D-hors from two positions: today's text, R-67 landed's).
- **W** the decline: the U1a build's own text (D-hors from three positions; at a k = 2 site the row below renders,
  checked equal to `--memfn=no-window-skip` above).
- **H2** H built again: the null.
- Four code placements a program (16-byte steps, loopwhy's), so a loss that follows placement is seen as one.
- No floor deny is in either arm: the U1a build holds no limit (b) (it is a later unit), so W is R-67's text at every
  declined walk. ESH-R4's direction, stated: if limit (b) lands later, the SHIPPED decline at a 3-to-5-compare walk reads
  the table where W here runs the compares, and (b) ships only where its own rule shows the table no slower; so the W
  judged here is at most as fast as the W that ships, and the error can only favour the hop (toward DROP), never a
  LAND that ships slower. The report prints the M marks once more over the rows whose `w_walk` is not B3 to B5 beside
  the verdict (printed, not judged).

## The fixed point (printed, and a check of the rig)

`\b(\w\w)\b` (seen: it is in no band and in no mark) is timed in every leg with groups on the DFA
(the harness build, `build/pcrec-harness --harness=vm-free-search`, main's reading) and without groups, H against W, on every text. Main's reading on the x86
box, gcc 15.2 -O2, 4 KB without a match: today 5,506 cycles, the jump (H) 20,517, today's table loop (W) 4,130 (R-3), a
W/H of 0.20. **In the x86 gcc -O2 leg, a fixed point W/H on `none` (groups on) over 0.40 makes that leg VOID**: the rig
does not reproduce main's reading, and no line is read from it. Every other leg prints it beside its verdict.

## Texts, the units and the figure

loopmend's text kinds, made by u2time's bundle code (`u2time_bundle.py`): natural (prose, log, source, records; 256 KB
each, NEW stretches: none used by loopmend, loopwhy, u2time, capnight, r67list or R-67's job, chosen by offset from the
same sources and listed by sha256 in the bundle), and made: `none`, `late`, `dense`, `near`, `freq`, `short` (256
subjects of 8 to 40 bytes, a call each). **`near`** for (a) is failing windows packed: one window byte, then a breaker.
On it the hop advances k = 2 every probe and verifies nothing: it is the text the hop is built to win on, and at k = 2
its best advance is 2. It is judged like every made text (marks B and D): a decline that loses there by more than mark D
allows is a measured loss of the plain rule, and the rule must see it. A text a pattern cannot have is missing and
counted.

**The units:** a **leg** is (box, compiler, -O level); a **cell** is (row, text, leg); the **band-leg** is (M's judged
rows, leg). **The figure:** cycles a byte (a call for `short`) from the x86 perf counters, and ns a byte (a call) on the Mac (loopmend's: "cycles (this box) or ns (the Mac)"); for each placement the median over 35
rounds (each a new process and the median of 5 samples of at least 1 ms, the first program rotating), then the mean of
the four placements. A cell's ratio is W over H. **The null,** per leg and text: the 95th percentile (nearest rank: the ceil(0.95 n)-th smallest of n rows, no interpolation) over M's judged rows
of |log(H2 / H)|, as a ratio, exp(q) - 1; for `short` the 95th percentile (the same nearest rank) of |H2 - H| a call, as a fraction of the median H a call.
**The second null,** per leg and text: the same (nearest rank, exp(q) - 1) over N's judged rows of |log(W / H)| (one program built twice); printed
beside the first, never in a mark.

**What is reported (R-68: "cycles for each text before and after with the noise beside, not percentages alone"):**
One line beside each compiler's verdict (R-7 condition 1; FREEZE-10): `hop wins (W/H > 1 + null on any text): n of 48 M rows, n of 13 corpus sites` (the static count is 10/8/2 of 13, hop_limits.md section 2.3). `result.tsv` holds per cell EACH ARM'S CYCLES (H, W, H2) a byte or a call, each with its spread over the four placements
(min..max), the ratio, and the leg-text null both in cycles and in percent; the report prints cycles first, then the
ratio (`H 20,517 (20,516..20,518) W 4,130 (4,129..4,131) 0.20; null 0.9 %, 49 cycles`). Per M row it prints k, the
largest shift, E_fail (three analyses), E_rate, m(STOP), M, context, stratum and w_walk beside its cells, and the marks
once over M's rows split at E_fail 1.4 (printed, not judged: E_fail is reported, not deciding); the four strata are
judged by mark E, their other marks printed.

**The corpus report (R-9; a report, not a mark, and in no verdict clause).** Beside each compiler's verdict the report
prints the 13 corpus sites that move (7 patterns, `r68rev3_evidence/census/moved.tsv`) timed like an M row: per pattern the
hop (H, today) and the decline (W) cycles a byte on every text, each with its spread and the null beside, then the ratio,
and the site count and the pattern's `w_walk`. The three assertion-bounded patterns (`\b(\w\w)\b` the fixed point, `\b\w*?\B\w`, `\w\B\w`) print
with the rest. The 13 sites are timed as the 7 patterns, each built `--no-captures` like an M row. They carry the plain rule's cost on real windows, for the owner; no row of them is added to M or N.

## VOID and INCOMPLETE

- **VOID (a leg and text):** its null over 5 %; for `short` over 5 % of the median call. In that leg no mark reading
  that text is read, and none is loosened. A VOID leg is run ONCE more, whole; the first run's file is not pooled with
  it, and there is no third run: VOID again goes to main. A leg the fixed point voids (above) is VOID. **One order
  (FREEZE-7):** first, a mark that fails in a cell whose null holds is a measured loss, which another cell's noise
  cannot clear, and the line is a DROP naming it, whatever else is VOID; otherwise a band-leg with a VOID text is VOID.
- **INCOMPLETE (that leg VOID, no line from it):** M or N under its floor after the drops and the refill; a stratum of M under 8 judged rows (mark E; FREEZE-3: the leg is INCOMPLETE and that compiler's line VOID); any (row, text, arm,
  placement) of a judged cell without its 35 rounds, read against the census's row list and the bundle's `texts.tsv`,
  never against what the result holds; on the x86 box, a counter shared with another process during the leg (perf reports multiplexing
  below 100 % for any program; the Mac's ns figure has no counter to share); a result line `r68a_ana.py` cannot parse.
- **RED (the whole run, every leg, no verdict):** two programs of a pattern that disagree on any answer (match count and
  hash of every pass, across every arm, compiler and level), the fixed point included.
- **Which stops what:** a deciding leg (x86 gcc 15.2 -O2 or clang 21 -O2) VOID or INCOMPLETE leaves that compiler's line
  VOID; a veto leg (the Mac, x86 -O3) VOID or INCOMPLETE leaves that veto unread, and (a) cannot land until it is read.

## The marks (loopmend's, applied to M's judged rows per leg)

Definitions: a **mean** is the geometric mean over M's judged rows of the cell ratios (W / H) on that text;
**`natural`** for a row is the geometric mean of its four natural cells, and "mean `natural`" the geometric mean of
those; "natural cells" are the four a row times the rows (192 for 48 rows); an allowance "p % (one always allowed)" is
max(1, floor(p x cells)) cells.

| | mark |
|---|---|
| A | gain where promised: mean `none` at most 0.85 AND mean `natural` at most 0.95 |
| B | no kind of text loses: the mean of each of none, late, dense, near, freq, short, prose, log, source, records at most 1.03 (a text with under 4 rows: printed, not judged) |
| C | worst natural cell: at most max(1, floor(0.02 x natural cells)) over 1.10, none over 1.20 |
| D | worst made cell: at most max(1, floor(0.05 x the cells of dense, near, freq, short)) over 1.25, none over 1.50; this mark reads those four texts only, and `none` and `late` are read by mark B alone (FREEZE-9) |
| E | no stratum loses (R-9, review r434 F13's hole: a mean over all of M can hide a losing stratum): each of the four strata (W/tab, R/tab, W/cmp, R/cmp), judged BY ITSELF over its own judged rows (12 as frozen, 48 natural cells), has mean `natural` at most 1.03 on this compiler. A stratum with under 8 judged rows after the drops and the refill makes the leg INCOMPLETE (that compiler's line is VOID, see VOID and INCOMPLETE), never a silent pass |
| F | size: printed (median and worst bytes the decline adds or removes a row), not judged (loopmend's amendment 1) |

The band-leg PASSES when every mark holds. Every cell over 1.10 is listed with its cause read from the machine code and
checked by one change (D233), and whether the same loss exists on another route today; every cell over 1 + its null
goes to main in `slower.tsv`, for the owner, whatever the verdict.

## Verdict (one line per compiler; gcc 15.2 -O2 and clang 21 -O2 on the x86 box decide)

- **Per compiler:** M passes: **LAND** (D-hors needs a window of three positions). M fails: **DROP** (today's two), with
  each failing mark and its cells; a failing mark E names the stratum (`DROP E[W/tab]`). `VERDICT a <compiler> LAND | DROP <marks> | VOID <why>`, where `<why>` is `RED`, `census <row>` (the N census failure) or the leg's cause. Beside it the job prints one `VETO <leg> <cause>` line per standing veto and one `UNREAD <leg>` line per veto leg that is VOID or INCOMPLETE (FREEZE-6). The run closes with ONE line, `VERDICT a FACT LAND | STOP <why>`, which reads LAND only when both compilers' lines are LAND and no `VETO` or `UNREAD` line stands: a compiler's LAND beside a standing veto is not the fact's LAND.
  **`DROP A`** (R-10, FREEZE-8 option ii) means a gain under 5 %, no loss measured: mark A fails and no other mark does. It goes to main as exactly that, never as a measured loss, and it is NOT a "new rule on new rows" event (that clause is mark E's losing stratum only).
  A DROP by a stratum does not bring a second reading of these rows: the narrower fact (the stop test's mass) is a NEW rule on NEW rows (R-9).
- **(a) lands only as one fact:** it is a site fact in compiler-agnostic C (D252: no compiler in a table), so it lands
  only if gcc's and clang's lines are both LAND and no veto stands on either compiler. Lines that differ, a DROP or VOID
  on either, or a veto on either stop (a)'s landing and go to main (`r68-hop-split`; R-68: "do not split by compiler
  without asking"). No other number is tried in this run: a DROP brings the fact back to main with the cells (R-7: the
  plain rule's cost is seen).
- **Vetoes, which can only say no:** the Mac (gcc-16, Apple clang; the same programs, judged by the veto's own tests below) and **-O3 on the x86
  box, both compilers**, each read by itself over M's judged rows. A veto: mean `none` over 1.03 (mark B's number; FREEZE-5: at 1.00 a leg with no gain would veto about half the time on noise), or any text's mean over
  1.05, or more than 5 % of natural cells over 1.15, or a wrong answer. A veto stops (a)'s landing and goes to main with
  its cause. (A compiler that already makes a good loop of the hop gives no gain: no gain is no veto.)
- **After a LAND:** the twelve `cover` cells of the fixed-place switch, timed by main (R-68's done-when: "the switch's
  `cover` cells pass with all twelve patterns, which main times"), are the SWITCH's gate, run after (a) and R-67 have
  landed (R-67 after r425, LOOP-10). They are not a cell of this rule; a cover cell that fails comes back to the kit as
  a finding against (a), with its cycles.

**Not said by this run.** Patterns with groups (the fixed point only); SIMD levels; other CPUs (Zen 1); any value of the
fact other than 3 positions; any limit by E_fail (reported only; hop_limits.md section 2.4 lists every k >= 3 corpus site
it would have declined); texts passed over many times are kinder to the predictor than life.

## The job (U1a builds it; its shape only)

`tests/memfn/timing/r68a_job.sh` (`--dry-run`: rule FROZEN, sha pinned, the population sha256, the drops, the judged
rows, the fixed point's texts), `r68a_census.py` (the judged rows per leg, the N rows' equality, the floors),
`r68a_ana.py` (this rule, one `result.tsv`, `slower.tsv`, the verdict lines), loopmend's driver. Key `3xx-kit-r68a`
queued by main, x86 after 01:00 in a window main clears; the Mac's run takes the Mac suite lock. About 72 judged rows
plus the fixed point's two x 3 arms x 4 placements x 10 texts x 35 rounds a leg, four deciding and veto legs on x86 (gcc,
clang at -O2 and -O3): the wall is the job's first estimate, printed by `--dry-run`. The ESTIMATE before the job exists
(r68freeze_report.md, "Dry-run estimate"): about 52 minutes of timing a leg, 3.7 hours for the four x86 legs with the corpus
report, twice that if a leg runs again; a run, not a promise.

## Settled (no open choice is left for the freeze)

1. The fact and its number: k <= 2 declined (R-7). Not open.
2. -O3: a no-only veto (r428 RULE-7). Not open.
3. Bench rows: dropped by pattern and by search text, never added beyond the spares (rev 2's open choice 5, as
   recommended; r428 RULE-9).
4. The null's limit: 5 % (loopmend's 35 rounds held under 1.6 % on this box); a null over 2 % is printed as a caveat
   beside mark B (rev 2's open choice 6, as recommended).
5. `near` is judged (above), by the brief's "Mark D is judged on the k <= 2 sites that move".
6. Mark E's 1.03 (R-9): kept, not re-chosen; R-9's invitation to propose another number is declined, with these reasons (FREEZE-4, re-derived at the freeze). At 12 rows a stratum, two rows at 1.15 among 12 give a stratum mean of 1.0236 (passes) and three give 1.0356: the mark reads THREE such rows, or two at the 8-row floor. Marks E and B both average 48 cells (B: one cell a row over the 48 judged rows; E: 12 rows x 4 correlated natural texts), so E is the noisier of the two, not B. The null limit is a 95th percentile, so a cell's sigma is about 5 %/1.96 = 2.55 % at the limit, and the effective n is the 12 rows (a row's four texts move together): 2.55 %/sqrt(12) = 0.74 % (0.90 % at 8 rows). 1.03 is then 4.1 sigma at 12 rows and 3.3 sigma at the floor at the worst admissible null, and about 13 sigma at loopmend's measured under 1.6 %. What the mean does not see, by R-9's own choice: 4 of 12 rows at 1.09 pass every mark; mark C covers rows over 1.10. 8 rows is the floor under which a stratum is INCOMPLETE.
7. The fixed point's VOID limit, 0.40: twice main's 0.20, below every reading of the hop on that pattern.

## Rulings in force (quoted verbatim from the lane's rulings file at the freeze)

The rulings file is gitignored by design, so the frozen rule carries its own record (r428 re-check 2, freeze note).

> R-7 (kit manager, with main's agreement, ~13:00): the r428 re-check is ruled REVISE to rev 3. Read its addendum and RULINGS at `git -C /Users/claude/pcrec show lane/memfn-r64:docs/dev/reviews/2026-12-30-r428-memfn-hoplimits-design.md`.
> - (a) = the SHORTEST-WINDOW fact: the hop is declined at k <= 2. E_fail is REPORTED, not deciding.
> - Main's two conditions: (1) count the k <= 2 sites where the hop WINS today, and show their cycles (or static counts) before and after; the plain rule's cost is seen, not assumed zero. (2) The rule is frozen before timing, with mark D judged on the k <= 2 sites that move; the k >= 3 sites keep today's text and are a NULL.
> - COORD-R2: the baseline is R-67 AS AMENDED, built from R-67 U1's real code (lane/memfn-r67, lane r67u1, in progress), not the design prototype.
> - SPLIT: (a) goes ALONE, first, as its own unit and landing, since only (a) holds the fixed-place switch. (b), the one-row floor, follows as a second unit with its own rule.
> - ESH-R1, ESH-R4 and COORD-R1 are FIX-NOW.
> R-8 (kit manager, ~15:05): rev 3 was measured on R-67 WIP 7bc3ad695. R-67's final timed code is fefe435e8, which changed memfn/src/window_find.c and window_ren.c after it (R-9 candidacy and more). Lane r68rebase re-runs every rev 3 evidence script at fefe435e8 and diffs every count and the population sha before the kit freezes (a)'s rule.
> R-9 (main, relayed by the kit manager, ~15:00):
> - (b): 3-5 compares is ACCEPTED (R-6's 3-8 rested on the prototype base). The rest of (b) stays DRAFT, for a later night.
> - (a) freezes only after ONE ADDED MARK: each of the four strata is judged BY ITSELF, with mean `natural` at most 1.03 on each deciding compiler. A stratum over it is a DROP that names the stratum (the mean alone can hide a losing stratum W; review r434 F13 found the same hole). If 1.03 is unsound at ~12 rows a stratum, propose another number, with reasons, before any timing.
> - Also PRINT the 13 corpus sites' cycles, hop and decline, beside the verdict (a report, not a mark).
> - If a stratum loses, the narrower fact (the stop test's mass) is a NEW rule on NEW rows, never a second reading of these.
> R-10 (kit manager, ~15:45, on r428 re-check 2; read its addendum 2 and RULINGS at `git -C /Users/claude/pcrec show origin/lane/memfn-r64:docs/dev/reviews/2026-12-30-r428-memfn-hoplimits-design.md`, its dir recheck2/ too):
> - Verdict: FREEZE (a) after text fixes; the population must not move (sha256 a4c30fca..., rows 7b4178bb...).
> - FREEZE-8, option (ii): mark A stays. `DROP A` means "a gain under 5 %, no loss measured"; it goes to main as that, and it is NOT a "new rule on new rows" event (that is mark E's losing stratum only).
> - FREEZE-5: the veto fires at mean `none` over 1.03.
> - FREEZE-1: refill is PER STRATUM, from that stratum's own spares (rule text and r68a_census.py).
> - COORD-1: gen_pop3 must reproduce at the freeze (its SELF includes r68rebase's copy of the rows) and give 7b4178bb exactly; prove it.
> - FREEZE-2, 3, 4, 6, 7, 9, 10, 11 and COORD-2, 3: FIX-NOW as proposed.
> - Then add the job's own wall estimate from `--dry-run` (main needs it for the 12-31/01-01 night).

## Note at the freeze (r428 re-check 2, COORD-4, information only)

The judged W/cmp stratum walks mostly 4 or 5 compares (7 B4, 3 B5, 2 B2), while the 8 common-test corpus movers walk 2
(B2). A `DROP E[W/cmp]` therefore reads mostly 4-5-compare walks, which unit (b) addresses. It still DROPs; main reads the
cells.
