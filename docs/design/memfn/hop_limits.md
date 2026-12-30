# The window search's two untested limits: where the hop stops paying, and where the byte walk reads a table (R-68)

**Status: PROPOSED rev 3** (lane r68rev3, 2026-12-30). Design only; no kit code. **Two units now (R-7): unit (a), the
hop's shortest window, goes ALONE and FIRST, with its own rule; unit (b), the one-row floor, follows with its own.**
Rev 1 (lane r68design) and rev 2 (lane r68rev2) were reviewed by r428 and its re-check (both REVISE); this revision
applies the re-check's rulings and answers each finding by id in `docs/dev/lanes/r68rev3_report.md`. Go: D251 (the
owner's words: "two-byte-hop: go ahead"). Request: R-68 (`memfn/docs/requests.md`, binding) and main's answers below it.
Rulings: `docs/dev/lanes/r68design_rulings.md` R-1 to R-7, R-D252 to R-D252c (D252, the owner's).
**Baseline: R-67 AS AMENDED AND BUILT** (COORD-R2): lane/memfn-r67 at fefe435e8 (R-67 U1's final timed code; rev 3 was first measured on its WIP 7bc3ad695, and lane r68rebase re-ran every count there with none moved, R-8), with its WT and
WL writers (`loop_walk_holds`: a B-walk of 1 to 4 compares; five compares and table walks keep today's text), merged
over origin/main; `build/pcrec` from it by `make CC=gcc-16`. Rev 2's base was r67design's prototype; nothing here uses it.
Evidence: `docs/dev/lanes/r68rev3_evidence/` (Mac, gcc-16 16.2 arm64, Apple clang arm64 and x86-64: COUNTS from pcrec's
emitted text and its machine code, and replays of the emitted loop in Python, never times), rev 2's and rev 1's evidence
for the figures they alone hold. Rules: `docs/dev/lanes/r68time_rule.md` (limit (a), rev 3, FROZEN-READY DRAFT) and
`docs/dev/lanes/r68floor_rule.md` (limit (b), DRAFT).

## 0. The design in one page

- **Limit (a) is the SHORTEST-WINDOW fact** (R-7, the re-check's ESH-R2): **D-hors is declined where the window has
  k <= 2 positions.** The form changed in rev 3: rev 2's expected shift on a failing probe (E_fail) could not tell the
  cure (`\b(\w\w)\b`) from windows of three positions and more, because on text without a match every window realizes an
  advance of about k, and a hop's advance never exceeds k; at k = 2 it is at most 2, which a walk of one to two cycles a
  byte does not lose to (R-3: the jump 20,517 cycles against today's table loop 4,130 at `\b(\w\w)\b`). E_fail stays, as
  a REPORTED figure beside every row, never deciding (§2.4).
- **A site fact** (D252): the stop's own window (its first and last offset), which the row already reads. No compiler,
  no data, no analysis: the fact moves nothing when an analysis is regenerated.
- **The census at R-67's built code** (§2.2): **59 sites over 30 patterns** (rev 2's count at 129b49c1d; R-67 moves no D-hors site) take D-hors in the byte corpus;
  **13 of them have k = 2 and move** (7 patterns: `..`, `\N{2}`, `[^a]{2}(?=a|)`, `[^abc]{2,4}?`, `\w\B\w`, `\b\w*?\B\w` with and without groups, `\b(\w\w)\b` without); none has k = 1. Their cost before and after, from the machine code
  and the driver-semantics replay: §2.3. **By machine-code count, the hop is not ruled out at 10 of the 13 on gcc-16, 8 on clang arm64 and 2 on clang x86-64** (an upper bound: the count does not charge the hop its two dependent loads; the committed
  cycles: R-3's `\b(\w\w)\b` loses 5 to 1 with the hop, and job 588's `\b\w*?\B\w`, k = 2, won 0.899 against the row
  below as it was before R-62's table; the plain rule's cost is shown, not assumed zero).
- **`\b(\w\w)\b` is the fixed point** (R-3): k = 2, declined by the fact under every analysis and setting; the rule times
  it in every leg and VOIDs a gcc leg that does not reproduce main's reading.
- **E_fail reported, not deciding:** every k >= 3 corpus site E_fail would have declined at 1.4, 2 and 3 is listed with
  its counts (§2.4): at k >= 3 none below 1.4, 4 sites below 2, 10 below 3 (`...`, `[^\n]{17,25,32}`, `\W{2}(?=a|)\W`); by count the `[^\n]{17,25,32}` windows lose on most natural texts, brought back to main as information, unmoved.
- **One unit, one landing for (a)** (R-7 SPLIT): `SF_HORS_LONG`, a `plan_cost.def` row `HORS_WIN_MIN` 3, the
  caller-facing deny `--memfn=no-skip-floor`, its pins, spec hunk and sabotage S6001 to S6004 (§2.6, §2.7). Its rule:
  M (48 judged k = 2 movers) decides, N (24 judged k >= 3 rows) is a NULL, mark D on the movers, -O3 and the Mac no-only
  vetoes, gcc and clang both timed, the cover cells named as the switch's gate (§2.8).
- **Limit (b) follows as unit (b)** (§3), rebased on R-67's built code: the one row with both stop tests and the count,
  now at 3 to 5 compares (R-67 writes no WL at 6 and more, so the table alone stays there and band 6 is a true null);
  DRAFT, its open items listed (§3.7). It does not hold (a).

## 1. Goals, priority order, non-goals

1. **Answers unchanged** in every arm (each limit only chooses between exact searches that exist today).
2. **(a): no window search waits on a hop that cannot skip more than two bytes** where the search spends its time (text
   without a match): `\b(\w\w)\b` (main's reading, gcc 15.2 -O2, 4 KB, no match: today 5,506 cycles, the jump 20,517,
   today's table loop by `--memfn=no-window-skip` 4,130; R-3) goes to the table loop; **windows of three positions and
   more keep the jump exactly as today** (the owner: long windows keep it; hex8-class won 2 to 6 times, job 581).
3. **(b): the floor measured on the loop each compiler runs** (R-67's for gcc, today's for clang), not on the old loop.
4. **No compiler pays for another's answer, in either limit**: (a) is one site fact for every compiler, landing only if
   both compilers' lines say LAND; at a (b) site clang's machine code is today's unless clang's own verdict moves its
   number.

Conflicts: 1 over all; then 4 over 3 and 4 over 2; then 2's "keep the jump" over any decline at k >= 3. **Non-goals:**
any SIMD level (U3's, T-vwin's); the probe choice of D-hors (ideas.md 2026-10-23); the window's widening; R-67's
spelling; the compare chains outside the byte loop (§4); a new public flag; a price model of the hop ([MEMFN-HOPPRICE]);
any limit by E_fail (reported only).

## 2. Unit (a): the hop's shortest window

### 2.1 The fact, and why it is the length

The hop's cost is a chain: load the probe byte, load its shift, add, and only then the next load (losswhy cause 7: about
10 cycles a hop on Zen 4; a one-byte step does not wait). It pays where its advance covers that chain against the walk
the row below writes. Its advance is sh[b] <= k for every probe byte b (the shift table's entries are at most the
window's length), so at k = 2 a hop skips at most two bytes a probe whatever the text: 10 cycles over 2 bytes is 5 a
byte, against today's table loop at 1 a byte (4,130 cycles over 4 KB) and R-67's loop over compares at 1 to 2 a byte
(capnight's cure: 4,038 to 8,215 over 4 KB). At k >= 3 the same arithmetic does not decide (3 to 40 bytes a probe at
the window's breaker, which on text without a match comes every k bytes for a window of common tests: the re-check's
ESH-R1, V3), and job 581's hex8 and job 588's E >= 3 sites show the hop winning there. So the fact is the length D251
named, "the jump's shortest window":

    D-hors needs SF_HORS_LONG: the stop states a window of at least HORS_WIN_MIN (3) positions (whi - wlo + 1 >= 3)

**k is the window's positions, not the largest shift.** A window with a position that accepts every byte
(`(?s)[^a]..`, job 588's esh02) has three positions and largest shift 1; the fact reads the positions (the stop's
`wlo`/`whi`, which `hors_facts` already reads), never the table. The census checks the two agree with the emitted text
(k = the probe's offset + 1) at every corpus site and lists where the largest shift differs (§2.2).

### 2.2 The census at R-67's built code (`census3.py`, `census/`)

The corpus list is rev 2's `make_pats.py` at the merged tree (every `pattern` row of tests/**/*.rxt whose encoding is
empty or `byte`, by `--list-source`: 6,522 distinct (pattern, flags), `PATS.tsv`). Each compiled with groups and with
`--no-captures` by `build/pcrec` at the baseline: **59 D-hors sites over 30 distinct patterns**, every one read by
`esh.py` (none unparsed), the same sites as rev 2's census at 129b49c1d (R-67 moves no D-hors site). At every site the
largest shift equals the window's positions (0 differ), and no site has k = 1 (D-hors needs two positions today).

| k (positions) | sites | moved by (a) |
|---|---|---|
| 2 | 13 | 13 |
| 3 | 4 | 0 |
| 8 | 2 | 0 |
| 16 | 2 | 0 |
| 17 | 12 | 0 |
| 25 | 12 | 0 |
| 32 | 14 | 0 |

The moved sites (13; `census/moved.tsv`, set `moved`): `..`, `\N{2}`, `[^a]{2}(?=a|)`, `[^abc]{2,4}?` with and
without groups (their row below is B-walk, one to three compares, R-67's WL under gcc); `\b\w*?\B\w` and `\w\B\w` with
and without groups (B-walk-table, the `\w` table loop); `\b(\w\w)\b` without groups (B-walk-table; with groups the
default build takes the VM's search there, and main's reading takes it with groups on the DFA by the harness build).
The emit_sweep movers are these 13; R-68's "29 corpus patterns take the jump by default, 31 without groups" were
sites with k >= 2; the fact keeps 46 of the 59.

### 2.3 What the moved sites cost, before and after

Per moved site, H (today: the hop) and W (`--memfn=no-window-skip`, the row below D-hors: exactly what the fact renders,
since it only withholds D-hors's fact), compiled -O2 by gcc-16 (arm64; R-67's `#if` takes its gcc arm), Apple clang
(arm64) and clang -target x86_64 (the `#else` arm, today's loop). Read from the machine code (rev 1's `kern.py` `hot`):
the smallest backward conditional-branch loop holding a byte load, its instructions/branches (H: one probe; W: one byte
of the walk). Beside them the hop's advance a failing probe at the DRIVER's semantics (replay3.py, six texts, §2.5).

| pattern (both arms where moved; counts equal) | W, the row below | bytes H -> W | gcc-16 arm64 H, W | clang arm64 H, W | clang x86-64 H, W | advance a failing probe: prose, source, log, records, iid, wrap | hop not ruled out, natural texts: gcc / clang a64 / clang x86 |
|---|---|---|---|---|---|---|---|
| `..`, `\N{2}` | B-walk, WL | 15,107 -> 14,987 | 7/2, 6/2 | 6/2, 6/2 | 9/2, 5/2 | 1.57 1.54 1.50 1.63 1.52 1.52 | 4 / 4 / 0 of 4 |
| `[^a]{2}(?=a\|)` | B-walk, WL | 15,133 -> 15,014 | 7/2, 6/2 | 6/2, 6/2 | 9/2, 5/2 | 1.49 1.50 1.52 1.47 1.53 1.50 | 4 / 4 / 0 |
| `[^abc]{2,4}?` | B-walk, WL | 15,133 -> 15,015 | 8/2, 8/2 | 7/2, 7/2 | 10/2, 7/2 | 1.53 1.52 1.50 1.73 1.54 1.54 | 4 / 4 / 4 |
| `\w\B\w` | B-walk-table | 15,251 -> 15,238 | 8/2, 6/2 | 14/3, 6/2 | 14/5, 6/2 | 1.67 1.74 1.58 1.66 1.58 1.66 | 4 / 0 / 0 |
| `\b\w*?\B\w` | B-walk-table | 15,732 -> 15,719 | 9/3, 6/2 | 13/4, 6/2 | 24/9, 6/2 | 1.38 1.43 1.38 1.41 1.23 1.37 | 0 / 0 / 0 |
| `\b(\w\w)\b` (no groups) | B-walk-table | 14,051 -> 14,038 | 13/2, 6/2 | 12/2, 6/2 | 12/2, 6/2 | 1.26 1.31 1.26 1.28 1.18 1.26 | 0 / 0 / 0 |

Cells: hot-loop instructions/branches. Bytes: the fact removes 13 to 120 bytes an artifact (the `sh[256]` table out, the
walk in); no size rung or cap is near.

**Reading.** The count model a byte of failing text is H_insns / advance for the hop and W_insns for the walk. Both of
its errors favour the hop (the hop's two dependent loads, about 10 cycles a probe, are not counted; the walk's exits to
the verify are not counted against the hop's own verify reads), so "the hop wins by count" is an UPPER BOUND on where the
plain rule costs time.
- **The three assertion-bounded sites lose by count on every compiler and text** (`\b(\w\w)\b`, `\b\w*?\B\w` both arms;
  `\w\B\w` on clang): 9 to 24 instructions over an advance of 1.2 to 1.4 against the table loop's 6.
- **The count does NOT rule the hop out at the four common-test windows** (`..`, `\N{2}`, `[^a]{2}(?=a|)`,
  `[^abc]{2,4}?`, 8 sites) on gcc-16 and clang arm64, and at `\w\B\w` on gcc-16: 7 to 8 instructions over an advance of
  1.5 to 1.7 (4.4 to 5.3 a byte) against the walk's turn of 6 to 8. On clang x86-64 only `[^abc]{2,4}?` stays (10 over
  1.5 against the walk's 7). What the count does not charge decides them: their stop is almost every byte (m(STOP) 0.99
  at `..`), so the walk leaves for the verify at nearly every byte, and the hop waits for two dependent loads a probe.
  The one committed cycle for that case is losswhy cause 7: at `\b(\w\w)\b` (m(STOP) 0.81, a verify at every `\w` byte)
  one plain step a byte instead of the jump took 12,338 cycles against the jump's 20,518, gcc 15.2 x86.
- **So the plain rule's possible cost sits at 10 sites (gcc), 8 (clang arm64), 2 (clang x86-64)**, all of them windows
  of common tests, and the rule's M stratum (W, cmp) times exactly that case on fresh patterns; mark D's `near` (one
  window byte then a breaker: the hop's best text) is judged on them.

**Committed cycles** (every one there is for a k = 2 site):
- `\b(\w\w)\b`, groups on the DFA, gcc 15.2 -O2, 4 KB without a match (R-3, main, `r67list_evidence/hop_check/`): H 20,517
  cycles, W 4,130 (W/H 0.20); dense matches H 36,397, W 30,930 (0.85). The decline wins on both.
- `\b\w*?\B\w` (job 588 esh04, s3_report.md 6.5): D-hors against the row below as it was then, a 7-compare walk (R-62's
  table did not exist): alpha 0.899 [0.823, 0.974], the hop faster at 4 of 4 cells. **This is the one committed cycle where
  the hop won at k = 2**; the row below there is now B-walk-table (the table loop of R-3's reading), whose loop is 6
  instructions against the old compare walk's (rev 1's `hop.txt`: 6 against the hop's 9 on gcc-16), so the rule's M rows
  of stratum (R, tab) judge exactly this case on fresh patterns.
- job 588 esh01/esh02 (`(?s)[0-9a-f].[0-9a-f]`, `(?s)[^a]..`): k = 3 with largest shift 1, the hop 2.13 slower and 0.976;
  the fact keeps both (k = 3): E_fail's list below is where such sites are shown.

### 2.4 E_fail, reported (the kit's ruling: "every corpus site with k >= 3 that E_fail would have declined")

E_fail is rev 2's figure (the expected shift of a probe drawn from the byte-rate conditioned on the window at that probe
NOT matching; `r68rev2_evidence/esh.py`), unchanged. Under the driver's semantics (§2.5) its stated bias is restated:
on natural text it reads common-test windows about right or high; it reads them LOW only on stretches without a match,
where a window of common tests realizes up to k.

| k >= 3 site (both arms) | k | E_fail default (least of 3) | below 1.4 / 2 / 3 | W | gcc-16 H, W | clang x86-64 H, W | advance: prose, source, log, records (wrap) | hop not ruled out: gcc / clang a64 / clang x86 |
|---|---|---|---|---|---|---|---|---|
| `...` | 3 | 1.673 (1.670) | no / yes / yes | B-walk, WL | 7/2, 6/2 | 9/2, 5/2 | 1.55 1.64 1.42 1.43 (1.49) | 4 / 4 / 0 |
| `[^\n]{17}` | 17 | 2.018 (1.974) | no / weblog / yes | B-walk, WL | 8/2, 6/2 | 8/3, 5/2 | 1.18 1.23 1.05 1.14 (2.08) | 0 / 0 / 0 |
| `[^\n]{25}` | 25 | 2.080 (2.011) | no / no / yes | B-walk, WL | 8/2, 6/2 | 8/3, 5/2 | 1.44 1.42 1.11 1.21 (3.11) | 2 / 2 / 0 |
| `[^\n]{32}` | 32 | 2.127 (2.035) | no / no / yes | B-walk, WL | 8/2, 6/2 | 8/3, 5/2 | 1.26 1.41 1.05 1.05 (3.98) | 1 / 1 / 0 |
| `\W{2}(?=a\|)\W` | 3 | 2.626 (2.462) | no / no / yes | B-walk-table | 8/2, 6/2 | 26/8, 6/2 | 2.50 2.43 2.48 2.59 (2.50) | 4 / 4 / 0 |

So: 0 sites below 1.4, 4 below 2 (under some shipped analysis), 10 below 3. None of them moves: the fact keeps the jump
at every k >= 3 site. **Brought back to main, with these numbers, as information** (the kit's ruling: "any that
loses"): by count, with both errors favouring the hop, `[^\n]{17}` loses on every natural text (8 instructions over an
advance of 1.05 to 1.23 against the walk's 6), `[^\n]{25}` and `[^\n]{32}` on two and three of four; their realized
advance is low because a failing probe of a long common-test window on natural text sits near a line's end. `...` and
`\W{2}(?=a|)\W` are not ruled out on gcc and clang arm64 and lose by count on clang x86-64. These five patterns (10 sites)
are where a later limit by advance ([MEMFN-HOPPRICE]) would look first;
no rule here times them as movers (the (a) rule's N rows, k >= 3, are a null).

### 2.5 The replay at the driver's semantics (ESH-R1)

Rev 2's `replay.py` continued at `c += sh[b]` after a MATCHING window, so it counted overlapping starts that the rule's
driver never makes (loopmend's `bundle/drv.c` restarts after the match end). `replay3.py` restarts at the window's end
after a match (the nearest start the driver can make). Re-derived over rev 2's validation set (`r68rev2_evidence/
val_pats.txt`: rev 1's 84 (a) rows and the 30 corpus windows), the realized advance a failing probe against the figures
(`replay3.tsv`, `replay3_out.txt`):

| text | Spearman with the realized advance: E_rate / E_fail | median abs log(advance / figure): E_rate / E_fail |
|---|---|---|
| prose | 0.983 / 0.982 | 0.076 / 0.060 |
| source | 0.975 / 0.970 | 0.142 / 0.125 |
| log | 0.978 / 0.971 | 0.150 / 0.137 |
| records | 0.954 / 0.946 | 0.282 / 0.265 |
| iid | 0.990 / 0.992 | 0.024 / 0.011 |
| wrap | 0.972 / 0.987 | 0.072 / 0.060 |

At the driver's semantics both figures rank the realized advance almost equally (E_fail ahead only on iid and wrap),
and E_fail's median error is lower on every text by 0.01 to 0.02. Rev 2's "ranks better than the rate on every text"
does not hold at the driver's semantics: it was the overlapping replay's. Rev 2's sentences "realized 3.5 to 9.5" and the Spearman lines it cited were measured on the overlapping
probe set and are withdrawn; nothing in rev 3 decides on them.

### 2.6 Where it lives (the general form)

- `hors_facts` (finder.c) states `SF_HORS_LONG` when the stop's window has at least `HORS_WIN_MIN` positions
  (`st->whi - st->wlo + 1`); D-hors's row requires it beside `SF_HORS_WINDOW` and `SF_HORS_DENSE`. `SF_HORS_WINDOW`
  keeps its meaning (two positions or more, the last at an offset >= 0): the trace tells a window too short for the hop
  (`SF_HORS_LONG` absent) from one D-hors never reads. The deny `--memfn=no-skip-floor` states `SF_HORS_LONG` wherever
  `SF_HORS_WINDOW` holds (the build before, byte for byte).
- **The constant** `HORS_WIN_MIN` is a `plan_cost.def` row (3, "window positions"), basis PROVISIONAL until the verdict,
  MEASURED after it with the rule's commit (D149). One number; no table carries it per compiler.
- **Its row doc and caller line:** D-hors's doc "over a window of two positions or more" becomes "of three positions or
  more (HORS_WIN_MIN; R-68)"; `window-skip`'s caller line is unchanged.
- **Trace:** the row's existing reach counter; the decline is D-hors not reached at the site (`REACH table=fd
  row=D-hors`), and the fact's absence is in the define's trace.
- **No price, no density.** The fact reads no rate, so `kit_shift_mean` (rev 2) is not built; [MEMFN-HOPPRICE] stays the
  general form for any later limit by advance, triggered as it says.

### 2.7 D252: compliance, point by point (unit (a))

1. **No option, probe or environment read names a compiler.** The fact reads the stop's window offsets only.
2. **Sizes, stamps, listings and refusals read the WHOLE text.** (a) writes no `#if` and no arm: the text is one program
   for every compiler, and every size reads it whole.
3. **Matches are equal under every arm.** Both texts are exact searches that exist today (D-hors, and the row below);
   U1a's answer arms run the fact on and denied under gcc and clang.
4. **The check of (1) and (2)** is R-67's (it lands with R-67, D252 (4)); (a) adds no compiler line, no table value and
   no form for it to read, and its table row `HORS_WIN_MIN` holds one number.

### 2.8 Deny, pins, spec, sabotage, units (unit (a))

| row (`memfn/src/options.def`) | holds | denied | class |
|---|---|---|---|
| `skip-floor` | D-hors's window floor, `SF_HORS_LONG` (§2.6) | D-hors as before the row: every dense window of two positions or more hops; the artifact is the build before's (R-67 landed), byte for byte, at every site and setting | caller-facing, DENY, scalar, any budget |

The decline can be slower on some text (job 588's esh04 was, against the old walk), which is D195's case for a public
deny; the name describes behaviour; it is the change's OFF arm (D144 item 4); `test-axes` sweeps it through
`--list-axes` (`memfn_arm.py` classifies it in the same change: DIFFER, with measured pins as r62ident did).
`window-skip` keeps its meaning (no D-hors at all).

- **abi: none** (D207): the fact chooses between program texts that exist; no entry, symbol, `rx_info` member or stamp
  moves. (B) re-pinned at the landing's last `memfn` commit at the same abi.
- **Re-pinned in the same change** (readers by grep at the build): emit_sweep's mover manifests for the MOVED corpus
  sites; the `REACH table=fd row=D-hors` floors and every span witness whose site declines (`REACH_ONLY=1 bash
  tests/mech/run_sabotage_matrix.sh` re-aims); the identity sweep's memfn arm (one DIFFER pin); registry.md §6's memfn
  floor; the size rungs where an artifact moves (§2.3's bytes).
- **Spec (D80), in the build's change:** tuning.md, a new section (the next number after R-67's at landing) "The window
  search's hop needs a window of three bytes (the kit deny `--memfn=no-skip-floor`, no bit)": the fact, the sites it
  moves, where it can be slower, answer-identical, no stamp, no abi; registry.md §6 (the row and the `window-skip` row's
  sentence: three positions beside the mass); §2.43¶3c's list of scalar rows; options.def's caller line (printed by
  `--list-axes`). No match_api.md or limits.md change.
- **Sabotage, ids S6001 to S6004** (each run once at the lane's sha):

| id | plant | net |
|---|---|---|
| S6001 | `hors_facts` never states `SF_HORS_LONG`: every D-hors site declines | the keep-witnesses' reach (D-hors reached): `\b[0-9a-f]{8}\b` (k = 8) and the k = 3 corpus window `...`, and emit_sweep's movers |
| S6002 | `SF_HORS_LONG` stated always (the floor not read) | the shape check's skip-floor form: `\b(\w\w)\b` (groups on the DFA and without) still renders `<H>sh` |
| S6003 | the window's positions counted with the verify's context offsets (`\b`'s bytes before and after) | the shape check: `\b(\w\w)\b` renders `<H>sh` while `..` does not (a count by offsets keeps every assertion-bounded k = 2 window) |
| S6004 | the `skip-floor` deny not read | the shape check: the deny moves no artifact holding the decline (`\b(\w\w)\b` denied must render `<H>sh`) |

- **Units of (a).** **U1a (kit, Mac; S): the fact, the deny, the checks, the job.** `SF_HORS_LONG`, the `HORS_WIN_MIN`
  row (3), the deny; the shape check's `skip-floor` form (the fact's text at every k = 2 site equals
  `--memfn=no-window-skip`'s, and at every k >= 3 site equals the deny's); the census (`tests/memfn/timing/
  r68a_census.py`: the movers, k against the emitted probe offset at every site); the job `tests/memfn/timing/
  r68a_job.sh` + `r68a_ana.py` carrying `r68time_rule.md` (shape only here); spec hunks; S6001 to S6004. **Done when
  (Mac):** `make test` (CC=gcc-16) green; the census lists the MOVED movers and no k >= 3 site moved; two answer arms
  equal (the fact on and denied, gcc and clang); the sabotage rows red; one code critic (r429).
  **U2a (main's box): the verdict.** The census at x86, `make test-axes`, then the rule (after 01:00). One VERDICT line a
  compiler; a DROP removes the row and its hunk. **Done when:** both lines say LAND with no veto (or a DROP or VOID goes
  to main), the slower cells are listed for the owner, and the landing is made, after R-67, ahead of U3. **Then the
  switch's `cover` cells, with all twelve patterns, timed by main** (R-68's done-when; LOOP-10: the cells are the
  fixed-place switch's own run, after R-67 and the jump's limit have landed): a cover cell that fails comes back as a
  finding against (a).

### 2.9 The standing questions for (a) (docs/design/CLAUDE.md)

1. **Measurement regime: RELEVANT.** Every figure here is a Mac count, a replay of the emitted loop, or an earlier x86
   night's; the verdict's regime is r68time_rule.md's: x86 Zen 4, gcc 15.2 and clang 21 at -O2 deciding, -O3 and the Mac
   no-only vetoes, four placements, 35 rounds, two nulls. Another CPU could move the verdict (a load latency is the hop's
   cost), not the fact's number, which the rule does not search.
2. **Independent control: RELEVANT.** H is the new deny, W the fact's own text, checked by U1a's shape check equal to the
   existing `--memfn=no-window-skip` at every k = 2 site; the fact's k is checked against the emitted text's probe offset
   (an independent reader, `esh.py`, of the stream the row renders); the N rows are a null that the fact must leave
   byte-equal (a census failure otherwise). The census of earlier lists is a check with named sources and named seen
   patterns (COORD-R1), and every frozen row is searched as a substring of every census file.
3. **What moves when data is regenerated: NOT RELEVANT for (a)** now: the fact reads no rate, no analysis, no table;
   `HORS_MIN` (the stop's mass) still reads the rate, as today, and moves what it moves today.

## 3. Unit (b): the compare floor (DRAFT, after (a); rule `docs/dev/lanes/r68floor_rule.md`)

### 3.1 What is known

- **gcc, R-67's loop** (cure README, x86 gcc -O2, 4 KB without a match): `([^a-z ])`, 4 compares: one loop 8,031 cycles,
  one loop with the table 4,038; `([aeiou])[bcdfg][hjklm]...[TVWXZ]`, whose walk is `[TVWXZ]`, 4 compares (FLOOR-3):
  8,215 against 4,127; `([.!?])\s`, 3: 4,129 against 4,133; `\b(\d{4})\b`, 2: 4,032 against 4,034. So on the one loop
  three compares already run at one cycle a byte and four do not. **gcc at 5 has no x86 datum.**
- **gcc, the old loop** (loopmend, x86): groups 4 and 6 and 7+ passed every mark; 5 failed C (4 of 120 natural cells at
  1.12-1.16), 3 failed C (6 of 120).
- **clang, today's loop** (loopmend's clang cells, x86): means pass at 3-5 (`none` 0.49-0.67), but single cells lose by
  up to 1.99: `[A-Za-z]\b` 4 compares on `none` (the compares 8.01 instructions a byte, the table 6.01), `[a-f_]\b` 3 on
  `none` 1.99, `([aeiou])[bcdfg][hjklm]...` 4 on records 1.94.
- **Mac counts** (rev 1's `kern.txt`, hot loop instructions, compares / table): gcc-16 on R-67's loop at 2: 9/7, 3: 6/6,
  4: 6/6 and 10/7, 5: 9/7, 6+: 13/7; clang x86-64 on today's loop at 2: 7/6, 3: 6/6, 4: 11/6 and 8/6, 5: 8/6. Made on
  r67design's prototype; re-made at U1b on R-67's built text (§3.7 item 3).

### 3.2 The unit stays written compares

The floor counts what tuning.md §2.65¶1 counts (kit_set_cmps). `\w` is four ranges but SEVEN compares, so it reads the
table at today's floor already (R-1, R-2; D251's correction).

### 3.3 The shape: ONE row, both stop tests and the count in the text, each compiler's limit in the macro (R-D252c)

Taken in rev 2 (R-D252 to R-D252c, R-5, R-6; the owner's D252: "the output shouldn't depend on the compiler"; "I just
don't want kit using a compiler in its decision tables"), **rebased in rev 3 on R-67 as built** (COORD-R2): at a site
where R-67's loop facts hold (walk-fn over B-walk, the plain resume, a core offset >= 0, the stop at d >= 0) and the
walk writes n compares, **3 <= n <= 5**, the kit writes ONE text holding BOTH stop tests and the count:

    #define <UP>_MF<k>_WN 4                                          the count: a site fact, a number in the text
    #if defined(__GNUC__) && !defined(__clang__)
    #define <UP>_MF<k>_WTAB (<UP>_MF<k>_WN >= 4)                     gcc's limit, in the macro (PROVISIONAL)
    #else
    #define <UP>_MF<k>_WTAB (<UP>_MF<k>_WN >= 6)                     every other compiler's limit (today's 6)
    #endif
    #if <UP>_MF<k>_WTAB
    static const unsigned char <h>st[256] = { .. };                  defined only where an arm reads it
    #define <UP>_MF<k>_WV(S, N, C) <R-62's table walk, own cursor>
    #else
    #define <UP>_MF<k>_WV(S, N, C) <B-walk's compares, today's line>
    #endif
    #define <UP>_MF<k>_WT(S, N, C) <R-67's window test>
    #if defined(__GNUC__) && !defined(__clang__) && <UP>_MF<k>_WTAB
    #define <UP>_MF<k>_WL(S, N, C, F) <R-67's one loop, stop <h>st[*<h>p]>
    #elif defined(__GNUC__) && !defined(__clang__)                   (n <= 4 only: R-67's own band)
    #define <UP>_MF<k>_WL(S, N, C, F) <R-67's one loop, stop the compares on *<h>p>
    #else
    #define <UP>_MF<k>_WL(S, N, C, F) <today's loop, naming WV>
    #endif

- **The row picks the FORM from site facts alone** (R-67's loop facts and n). Below 3 no candidate of the rule lies, so
  a table there could never be read (R-5: +1,598 bytes at each of 71 artifacts otherwise). **Above 5 nothing moves**
  (rev 3; COORD-R2's first fix): R-67 as built writes no WL at a table walk, the table alone is today's text there on
  every compiler, and no outcome of the rule can set a limit above 5 (FLOOR-R1: the compares arm at 6 to 8 was dead text,
  466 to 528 bytes a site at 42 corpus sites). So C6 is a TRUE null (C and T one text) and the deny restores R-67 landed
  at every site. R-6 (main) accepted 3 to 8 on rev 2's prototype base; the lane recommends 3 to 5 on the built base and
  main rules (§3.7 item 2).
- **At n = 5** R-67 writes no WL (five compares failed loopwhy's first rule); the row writes the WL block there only
  where the mode holds, so band 5 on gcc judges R-67's loop WITH the table against today's two-step loop (RULE-4).
- **Each compiler compiles only its arm:** the table is defined under `#if <UP>_MF<k>_WTAB`, the condition of the only
  arms that read it.
- **The two limits live in the macro's text** (the WL writer's template, window_ren.c, beside R-67's `#if`): no row,
  condition, cost or limit of the kit's tables names a compiler or carries a value a compiler (R-D252b). gcc's number is
  PROVISIONAL 4 until (b)'s verdict (D149, labelled where the template writes it); the other is 6, MEASURED (loopmend,
  `WF_WALK_TABLE_CMPS`'s doc), rendered from that constant (FLOOR-R3). Per-compiler limits are allowed inside the macro,
  each shipped only as the rule confirms it for that compiler (D252, R-6).
- **Its home is R-67's loop slot**, as a mode of its row (`loop_walk_holds` gains the band 3 to 5 under the mode; the
  slot's own band stays 1 to 4 when the mode is denied), NOT `walk_table_holds` (FLOOR-5; it stays 6). The site's search
  row stays B-walk; WL's reach counter gains a mode word, `REACH table=wfl row=walk-loop mode=both` against
  `mode=cmps`.
- **Denies:** `--memfn=no-byte-table-low` removes the mode (R-67's text); `--memfn=no-walk-loop` removes WL and the mode
  with it; `--memfn=no-byte-table` (R-62's) also turns it off.

### 3.4 The 4-5 form, for the record (R-D252b's example)

Compares up to 3; at 4 and 5 a form of its own whose macro reads the table under gcc and writes the compares elsewhere;
the table from 6. Rev 2 measured it against the one-row shape (on the prototype base: 197 bytes less at 4 and 5) and did
not take it: its two values sit in the kit's choice of WHICH sites get the form, and a verdict outside 4-5 needs a new
form. Not re-opened.

### 3.5 The two units meet; each stays droppable (FLOOR-4, ESH-R4)

A window (a) declines falls to the row below; where that is a B-walk of 3 to 5 compares under R-67's facts, (b)'s shape
would read the table there on gcc. **(a)'s rule runs without (b)** (its build holds no limit (b)), so its W is R-67's
text; if (b) lands later the shipped decline at such a site can only be as fast or faster (ESH-R4's direction: the error
favours the hop). (b)'s base is R-67 landed with (a) in whatever state its verdict left; its two arms hold that state
alike. **Each deny restores its own row's text alone**, and both together give R-67 landed's build at every site and
setting.

### 3.6 D252: compliance (unit (b))

As rev 2, on the rebased band: (1) the row reads R-67's loop facts and n, never a compiler; (2) sizes read the whole
text, both arms and both stop tests; `--list-axes` lists the deny as one row; (3) both stop tests are the same set (the
table made from the compares' own truth), and U1b's answer arms force each `#if` arm (R-67's method); (4) R-67's check,
plus: no compiler's name in any table of the kit, the macro's compiler lines in the macro only.

### 3.7 Open items of unit (b) (it may stay DRAFT; none holds (a))

1. Its population, made at its base by `earlier3.py`'s widened census (rev 2's (b) rows were compiled by the re-check's
   coordinator and are an earlier list now).
2. The band: 3 to 5 (recommended, on R-67 as built) against R-6's 3 to 8 (accepted on the prototype base); main's.
3. `bothform.py` re-run against R-67's built text: bytes added a site and an artifact (rev 2's 1,598 / 1,108 at 3-4 / 5
   were against the prototype; at 5 the built R-67 writes no WL, so the row adds about 900 bytes more there), compiles
   warning-clean under gcc-16 -Werror and clang, clang tokens equal R-67's; rev 1's `kern.txt` counts re-made.
4. The near-cap sibling (FLOOR-R2): a 3-to-5-compare walk under `--window-search-width=4095` built once, its delta
   stated against D240 addendum 2's bound (rev 2: up to 809 code bytes).
5. FLOOR-R3: each number's home (template literals with D149 labels; the `#else` 6 from `WF_WALK_TABLE_CMPS`); how
   R-67's D252 check tells a template literal from a table row.
6. Its pins and sabotage, ids S6005 to S6009 (rev 2's rows, re-aimed at the band 3 to 5: S6005 the table one member
   short, net `tests/base/class_brackets.rxt` `[[.b\]]`'s `m "b" 0 1`; S6006 the two limits swapped; S6007 the table
   outside `#if <UP>_MF<k>_WTAB`, net the shape check's placement clause run under GNU gcc; S6008 the deny not read;
   S6009 the row admits 2 compares, or 6), R-67's `walk-loop` shape form re-worded, S5995 re-aimed (rev 2 §6).
7. Its spec hunk: tuning.md §2.65 ¶1, ¶3, ¶4; options.def's `byte-table` caller line; registry.md §6.
8. Its units: U1b (kit, Mac) and U2b (main's box), with (b)'s own done-when, after (a)'s landing.

## 4. [TABLE-FLOOR]: folded into unit (b), its byte-loop half

The row asks for "the places that write a compare chain, then one frozen rule on fresh patterns at 3, 4 and 5 compares
(dense and near texts, cold table, size)" and whether five's loss is the table or placement. Unit (b)'s rule does the
byte-loop part: bands 3, 4, 5, band 6 a NULL, 2 the controls; the texts `dense`, `near`, `freq`, `cold`; the object's
size; four code placements a program. **The other places** that write a compare chain (`grep -n 'kit_set_test('
memfn/src/*.c`: formhash.c, generic.c's member test, ofsskip.c, window_text.c's window test) are not moved by R-68 and
stay [TABLE-FLOOR]'s remainder.

## 5. Open questions

Settled since rev 2: limit (a)'s form (R-7: the shortest-window fact, E_fail reported); the split into two units (R-7);
the baseline (R-7 COORD-R2: R-67 as built); `table-by-compiler` (D252, R-6: per-compiler limits inside the macro); the
row starting at 3 (R-5).
Still open, (b) only: §3.7 item 2 (the band, main's). (a) has none: its rule is FROZEN-READY.

## 6. Evidence (`docs/dev/lanes/r68rev3_evidence/`)

`census3.py` + `census/` (`census.txt`, `sites.tsv`, `moved.tsv`: every corpus D-hors site at the baseline, the movers
and the E_fail list with machine-code counts, bytes and the driver-semantics advance); `replay3.py` + `replay3.tsv` +
`replay3_out.txt` (ESH-R1: rev 2's validation re-derived at the driver's semantics); `earlier3.py` (COORD-R1: the widened
census of every earlier list, with its check); `gen_pop3.py` + `r68a_pop.tsv` + `gen_pop3_out.txt` (the frozen
population of (a)'s rule); `PATS.tsv` (the corpus list, `make_pats.py`); `baseline.txt` (how `build/pcrec` was made at
fefe435e8 after r68rebase; the WIP 7bc3ad695 it was first built at is named in baseline.txt). Rev 2's `esh.py` and rev 1's `kern.py` are imported, unchanged.
