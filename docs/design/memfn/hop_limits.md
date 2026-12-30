# The window search's two untested limits: where the hop stops paying, and where the byte walk reads a table (R-68)

**Status: PROPOSED rev 2** (lane r68rev2, 2026-12-30, off main 129b49c1d; no `src`, `memfn/src` or `tests` byte has moved
since). Design only; no kit code. Rev 1 (lane r68design) was reviewed by r428 (REVISE; every PROPOSED disposition
accepted, with the kit manager's settlements); this revision applies them, re-runs the evidence in full, and answers each
finding by id in `docs/dev/lanes/r68rev2_report.md`. Go: D251 (the owner's words: "two-byte-hop: go ahead"). Request:
R-68 (`memfn/docs/requests.md`, binding) and "R-68: main's answers to hop_limits.md rev 1's questions". Rulings applied:
`docs/dev/lanes/r68design_rulings.md` R-1 to R-4 and R-D252, R-D252b, R-D252c (D252, the owner's). Evidence: `docs/dev/lanes/r68rev2_evidence/` (Mac, gcc-16 16.2 arm64:
COUNTS from pcrec's emitted text and replays of its loop semantics in Python, never times), and rev 1's
`docs/dev/lanes/r68design_evidence/` for the machine-code counts it alone holds (`hop.txt`, `kern.txt`). Reads with:
`window_site.md` §2.5 (D-hors), `walk_table.md` and tuning.md §2.65 (R-62's table, floor 6), `walk_loop.md` rev 1 (R-67,
on lane/memfn-r67), losswhy_report.md cause 7, loopmend_rule.md and its x86 verdict, capnight's `cure_2026-12-30/README.md`,
main's `r67list_evidence/hop_check/` (c36d60faf), ideas.md of 2026-10-23 (E[sh]). The rule: `docs/dev/lanes/r68time_rule.md`
(DRAFT rev 2, written before any data).

## 0. The design in one page

- **Limit (a), the hop's shortest window, is the EXPECTED SHIFT ON A FAILING PROBE.** **The form changed in rev 2**
  (r428 ESH-2): rev 1 averaged the shift table under the byte-rate, which describes text on which a window made of common
  tests MATCHES; a search spends its time where no window matches. Rev 2 averages the same table under the byte-rate
  CONDITIONED ON THE WINDOW AT THAT PROBE NOT MATCHING (§2.1): E_fail = sum_b r_f(b) sh[b], with r_f(b) = r(b)(1 -
  [b in STOP] M_rest)/(1 - M), M the window's match mass over every byte it tests (its assertions' context bytes
  included), M_rest the same without the probe's own test. D-hors gains one fact, E_fail >= `HORS_ESH_MIN`.
  PROVISIONAL value **1.4**; the rule lands it at 1.4, 2 or 3, or drops it; **the cap is 3** (§2.4).
- **Its showcase pair, now:** `\b(\w\w)\b` (cause 7) reads 1.20 (log 1.15, weblog 1.30): below every candidate under every
  shipped analysis. `[^\n]{32}`, rev 1's showcase decline at 1.31, reads 2.13: it keeps the jump at the provisional value.
  hex8-class windows (hex digits, 8 positions or more) read 4.25 at the least over every shipped analysis
  (`[0-9A-Fa-f]{8}` under `log`), 1.42 times the cap (§2.4, ESH-1).
- **Corpus movers at 1.4:** 3 of 59 D-hors sites (`\b(\w\w)\b` with and without groups, `\b\w*?\B\w` without), the SAME 3
  under default, log and weblog; the corpus has a gap from 1.335 to 1.501 under all three (§2.2). At 2: 15 to 17; at 3: 23.
- **Limit (b), the compare floor, takes the owner's D252 shape** (R-D252 to R-D252c; **the shape changed in rev 2**):
  ONE row, picked from site facts alone (an R-67 WL site whose walk writes 3 to 8 compares), whose text holds BOTH stop
  tests and the compare count as a number; the macro's own preprocessor lines hold each compiler's limit (gcc 4
  PROVISIONAL by forecast, every other compiler 6, today's) and pick the test; the table is defined only inside the arms
  that read it. No row, condition or limit of the kit's tables names a compiler (§3.3, §3.6). Measured against the 4-5
  form: 197 bytes more at 4 and 5, 1,598 at 3, about 500 at 6 to 8; warning-clean under gcc-16 and clang; clang's tokens
  today's at every sampled site. SHIPPING two different numbers waits for the owner (`table-by-compiler`). The floor row
  is droppable without touching the jump's (§3.5): the jump's verdict is timed with the floor denied (FLOOR-4), and the
  fixed-place switch needs only R-67 and the jump's limit.
- **Its home is a mode of R-67's WL writer**, not a second value of `walk_table_holds` (which stays 6 and has no
  compiler input; FLOOR-5).
- **[TABLE-FLOOR]: its byte-loop half is folded in** (§4); the compare chains outside the byte loop stay the row's.
- **ONE landing, two rows,** each with its own caller-facing deny and its own verdict line (R-1); a row whose verdict
  fails is taken out with its spec hunk and the other lands alone. Order: after R-67, ahead of U3.
- **Pins:** no abi (D207); (B) re-pinned; spec: a new tuning.md section for (a) (the next number after R-67's), a §2.65
  hunk for (b) (¶1, ¶3, ¶4), registry.md §6 (two rows), options.def's `byte-table` line. Sabotage S6001-S6009 (§6).
- **Units:** U1 the kit build with PROVISIONAL values and the job script; U2 the verdict on main's box, gated also on
  the switch's `cover` cells (R-68's done-when; §8).

## 1. Goals, priority order, non-goals

1. **Answers unchanged** in every arm (both rows only choose between exact searches that exist today).
2. **(a): no window search waits on a hop that skips less than it costs where the search spends its time** (text without
   a match): `\b(\w\w)\b` (main's reading, gcc 15.2 -O2, 4 KB, no match: today 5,506 cycles, the jump 20,517, today's
   table loop by `--memfn=no-window-skip` 4,130; R-3). **Long windows keep the jump, hex8-class under EVERY shipped
   analysis** (the owner; ESH-1).
3. **(b): the floor measured on the loop each compiler runs** (R-67's for gcc, today's for clang), not on the old loop.
4. **No compiler pays for another's answer, in BOTH limits** (ESH-6): at a (b) site clang's machine code is today's
   unless clang's own verdict moves its number; for (a), one compiler-agnostic constant, a value lands only where both compilers'
   lines admit it (§2.5, the verdict).

Conflicts: 1 over all; then 4 over 3 and 4 over 2 (a gcc gain never buys a clang loss, in either limit); then 2's
"keep the jump" over a lower (a) value. **Non-goals:** any SIMD level (U3's, T-vwin's); the probe choice of D-hors
(ideas.md 2026-10-23); the window's widening (same date); R-67's spelling; the compare chains outside the byte loop (§4);
a new public flag; a price model of the hop ([MEMFN-HOPPRICE], §2.3).

## 2. Limit (a): the hop

### 2.1 The measure: the expected shift on a failing probe

The hop's cost is a chain: load the probe byte, load its shift, add, and only then the next load (losswhy cause 7: about
10 cycles a hop on Zen 4; a one-byte step does not wait). It pays where the skip it buys covers that chain. The skip is
sh[b] for the probe byte b, so the figure is the mean of sh[b] over the probes the search makes. Rev 1 drew b from the
byte-rate. **That is the wrong population** (r428 ESH-2, held by the verifier): the time is spent between matches, and on
a stretch with no match a window whose tests are all common (`[^\n]{32}`, every test 99 % of bytes) must hold a breaker in
every window, so its probes hit the breaker (shift k) far more often than the rate says.

**Rev 2's figure.** Each byte position the window tests, the probe's included, is drawn from the rate independently; the
probe's byte is then conditioned on the window at that probe NOT matching:

    r_f(b) = r(b) (1 - [b in STOP] * M_rest) / (1 - M)        E_fail = sum_b r_f(b) sh[b]
    M_rest = product over the window's other tested offsets of their sets' rate mass;  M = m(STOP) * M_rest

The offsets are every test the window's verify makes, the assertions' context bytes included (`\b`'s byte before and
after, `(?<![0-9])`'s byte before, a lookahead's byte): they are the plan's tested sets that `hors_table` already reads, so
the fact needs nothing the row does not hold. Two cases fall out without a clause for either:
- a window that FAILS BY ITS OWN COMMON TESTS (M near 1: `[^\n]{32}` M 0.73, `..` 0.98): its breaker's mass on a failing
  probe rises to about 1/k or more, so E_fail is about 2 - 1/k or more (`..` 1.50, `[^\n]{17}` 2.02, `[^\n]{32}` 2.13);
- a window that fails by a RARE test elsewhere (an assertion's context, a rare lookahead byte, a rare position: M near 0):
  the condition changes little and E_fail keeps the rate's figure (`\b(\w\w)\b` M 0.024, E_fail 1.20 against 1.19;
  `\b[0-9a-f]{8}\b` 6.01 both). This is the case cause 7 is: its breaker is an assertion, not a byte.

**What a count shows of it** (`replay.py` -> `replay.tsv`, the 84 rev 1 (a) rows and the 30 corpus windows, the emitted
loop replayed on six 64 KB texts, counting only probes whose window fails): the realized mean advance a failing probe
ranks with E_fail better than with the rate on every text (Spearman, E_rate / E_fail: prose 0.872 / 0.918, source 0.854 /
0.904, log 0.798 / 0.853, records 0.796 / 0.847, iid 0.875 / 0.924, prose re-wrapped at 8..31 bytes 0.929 / 0.964), and
the median |log(advance / figure)| falls on every text (prose 0.119 -> 0.084, wrap 0.110 -> 0.077, iid 0.040 -> 0.020).
**Its known bias, stated:** E_fail conditions ONE probe's window; real text without a match has runs, so for windows
that fail by their own common tests it still reads LOW: rev 1's E0 rows `[^\n\r]{20}` 2.05 (realized 3.5 to 9.5),
`[ -~]{12}` 1.99 (4.5 to 7.8), `(?<![0-9])[^\n]{14}` 1.66 (3.2 to 7.5). It is exact enough for the windows that fail by a
rare test (`\b(\w\w)\b` 1.20, realized 1.20 to 1.33). So a value above 2 would decline common-test windows where the hop
still wins; the rule guards it (§2.4: those rows are a stratum of every band, and a decline that loses them fails the
band), and the cap keeps hex8-class clear.

The new values of rev 1's LOWEST band (E0, E_rate under 1.5; `rev1_e0.txt`, default / log / weblog): 
`[^aeiou][0-9A-Fa-f]` 1.19/1.12/1.11, `\w[0-9A-Fa-f]` 1.26/1.28/1.39, `[^\n\r]{20}` 2.05/2.02/1.99, `[a-z][^aeiou]`
1.22/1.57/1.56, `[^\s][0-9a-f]` 1.18/1.17/1.12, `(?<![0-9])[^A-Z]{6}` 1.86/1.57/1.77, `(?<![0-9])[^\n\r]{3}` 1.21/1.04/1.03,
`[[:alnum:]][0-9a-f]` 1.25/1.29/1.38, `[ -~]{12}` 1.99/1.96/1.94, `\b[[:alnum:]][a-m]\b` 1.20/1.16/1.29,
`(?<![0-9])[^\n]{14}` 1.66/1.23/1.20, `[^A-Z]{6}` 1.98/1.99/2.03. Five of the twelve leave the band (the common-test
windows); the two-class pairs and the assertion-bounded windows stay.

| window (census, `--no-captures`, `hors_sites.tsv`) | k | M | E_rate (rev 1) | E_fail default / log / weblog | at 1.4 |
|---|---|---|---|---|---|
| `\b(\w\w)\b` (cause 7) | 2 | 0.024 | 1.19 | 1.20 / 1.15 / 1.30 | decline |
| `..` | 2 | 0.980 | 1.01 | 1.50 / 1.50 / 1.50 | keep |
| `[^\n]{32}` | 32 | 0.726 | 1.31 | 2.13 / 2.09 / 2.04 | keep |
| `\W{2}(?=a\|)\W` | 3 | 0.007 | 2.61 | 2.63 / 2.70 / 2.46 | keep |
| `\w{17}` | 17 | 0.026 | 4.09 | 4.17 / 3.59 / 5.59 | keep |
| `\b[0-9a-f]{8}\b` (581's hex8) | 8 | 0.000 | 6.01 | 6.01 / 4.37 / 5.58 | keep |
| `[0-9a-f]{32}` | 32 | 0.000 | 23.18 | 23.18 / 15.93 / 21.29 | keep |

The form joins the owner's pointer (ideas.md 2026-10-23, "D-hors admission priced on E[sh] ... as ONE declared row
replacing or joining HORS_MIN"): HORS_MIN stays (the stop must be common, else D-one's jump to the stop wins) and E_fail is
a second fact of the same row.

### 2.2 The census (every byte pattern of the corpus, `make_pats.py`, `hors_census.py`, `hors_sites.tsv`)

The corpus list is `python3 -I make_pats.py build/pcrec . PATS.tsv` (every `pattern` row of tests/**/*.rxt whose encoding
is empty or `byte`, by `--list-source`; 6,522 distinct (pattern, flags) by that command, where r428's coordinator read
6,523 by its own; the census's sites are the same 59). 59 D-hors sites over 30 distinct patterns, every one parsed by
`esh.py`'s reader (none unparsed). Movers (`hors_movers.txt`), sites (patterns without groups):

| v | default | log | weblog | flat (NONE) |
|---|---|---|---|---|
| 1.4 | 3 (2) | 3 (2) | 3 (2) | 0 |
| 2 | 15 (8) | 15 (8) | 17 (9) | 19 (10) |
| 3 | 23 (12) | 23 (12) | 23 (12) | 23 (12) |

At 1.4 the movers are `\b(\w\w)\b` (both arms) and `\b\w*?\B\w`, under all three shipped analyses: **the gap runs from
1.335 (`\b\w*?\B\w`, weblog) to 1.501 (`..`, weblog)** under every shipped analysis, and 1.4 sits inside it. At 2 the
two- and three-position common windows move (`..`, `...`, `\N{2}`, `[^a]{2}(?=a|)`, `[^abc]{2,4}?`, `\w\B\w`; weblog adds
`[^\n]{17}`, 1.97); at 3 `[^\n]{17,25,32}` and `\W{2}(?=a|)\W` move too. Under the flat NONE row (a caller's
`--analysis` of no data) `\b(\w\w)\b` reads 1.78 and keeps the jump at 1.4: the measure follows the analysis (§7.3).

What the declined sites run instead (rev 1's `hop.txt`; `--memfn=no-window-skip`): B-walk-table for the `\w` windows
(`\w` is seven written compares), so `\b(\w\w)\b` declined is today's table loop, which main read at 4,130 cycles against
the jump's 20,517 and R-67's one loop with the table 4,134 (R-3): **the jump's limit alone mends it, with no new loop
text.**

### 2.3 Where it lives (the general form)

- `hors_facts` (finder.c) states a third fact `SF_HORS_SHIFT` when E_fail >= `HORS_ESH_MIN`; D-hors's row requires it
  beside `SF_HORS_WINDOW` and `SF_HORS_DENSE`. One number, read off the table the row's own stream renders.
- **One writer of the table.** E_fail reads `hors_table`'s output (window_efind.c), the function S-shift's prepare calls,
  and the plan's tested sets that `hors_table` reads; `fd_stop` gains them, filled by the asker before `fd_find`; a stop
  with `hw` 0 has none and states no fact (as now).
- **The sum is a DENSITY primitive, the decision is not a price yet** (ESH-5). The sum is a rate-weighted mean of a
  per-byte table, kit_mass's shape: it goes beside `kit_mass` in kit_pos.c as `kit_shift_mean(rate, sh, stop, rest_mass)`
  (x1000 fixed point, the NONE row the uniform rate, kit_mass's convention), so every density reader keeps one home.
  kit.h draws the line: a density stays kit_mass's; a PRICE is `mf_search_cost`'s (PRICE_WALK, "the one formula and the
  one home of its numbers"). The hop's decision IS a price comparison (its chain and stops' verify over its advance,
  against the walk's step and verify), and `HORS_ESH_MIN` stands for its break-even. It is NOT homed there now because a
  price needs a MEASURED chain cost a compiler, which no night has timed, and R-68 asks for a limit, not a model: the
  general form is plan row **[MEMFN-HOPPRICE]** (filed with this revision), triggered by the per-compiler difference of
  §2.5 or by the probe-choice row of ideas.md (whose objective is the same price).
- **The constant** `HORS_ESH_MIN` is a `plan_cost.def` row (1400, "expected shift on a failing probe x1000"), basis
  PROVISIONAL until the verdict, MEASURED after it with the rule's commit (D149).
- **Trace:** the row's existing reach counter; the decline is visible as D-hors not reached (`REACH table=fd row=D-hors`).

### 2.4 What the rule must see (frozen in r68time_rule.md), the cap

Seven E_fail bands (E0 [1, 1.4), E1 [1.4, 2), E2 [2, 3), E3 [3, 4), E4 [4, 6), E5 [6, 10), E6 10 and over), 16
generated windows each, the first 12 left after the dry run's drops judged; every row takes D-hors today; inside a band
the rows alternate the two strata (W: M >= 0.5, the window fails by its own common tests; R: M < 0.5). Arms H (the hop:
the new row denied) against W (declined), both built with `--memfn=no-byte-table-low` so the jump's verdict stands
alone (§3.5). The value lands at the lower edge of the first band, from below, that does not pass, **capped at 3**.

**The cap (ESH-1).** hex8-class windows must keep the jump under every shipped analysis with margin. Their least E_fail
over default, log and weblog is 4.25 (`[0-9A-Fa-f]{8}` under `log`; `[0-9a-f]{8}` 4.39, `\b[0-9a-f]{8}\b` 4.37; default
5.86 to 6.01, weblog 5.48 to 5.58); the cap is the largest candidate at most 0.8 times it, **3**: margin 1.25 in shift, a
factor 1.42. The candidate set is therefore {1.4, 2, 3} (rev 1's 4 and 6 are gone: 4 left hex8 under `log` 0.25 above
it, 6 declined it under log and weblog). A decline that wins in E3 or above goes to main, never a higher number.

### 2.5 gcc and clang (ESH-3, ESH-6)

The hop's loss is latency: the same machine-code shape on both compilers (two dependent loads). The DECLINE is not: its
worth is the loop beside it, and break-even E_fail is the chain over the decline's cost a byte. Forecast by compiler,
from cited figures only:
- **gcc.** At `\b(\w\w)\b` the decline is today's table loop, about 1 cycle a byte (4,130 / 4 KB), and the hop costs
  about 5 a byte (20,517 / 4 KB at E_fail 1.20): the decline wins by 5 there with no R-67 text (R-3 answers losswhy cause
  7's "either change alone does not cure it": the table, which `\w` already reads, plus the decline is the cure). Where
  the declined walk is a compare chain at 4-5 compares, gcc's W is R-67's one loop over compares (the floor denied, §3.5),
  8,031 to 8,215 cycles for 4 KB at the cure's 4-compare cells, about 2 a byte. Break-even from the chain alone would be
  5 to 10; job 588 (seen, RULE-2) has the hop winning from E_rate 3.15 up and mixed at 2.68, which says the walk's stops
  cost more than the chain-alone figure. So gcc's line is forecast to land at 2 or at the cap; **the cap, not the corpus
  gap, is gcc's likely decider** if E2 passes.
- **clang.** Clang keeps today's two-step loop (R-67: "NOT ASKED: anything for clang"); its decline at `\b(\w\w)\b` is a
  five-instruction table loop that leaves at every `\w` byte for the verify (r428's x86-64 objdump), i.e. cause 7's
  "one byte at a time" state (12,338-class on gcc's figures), not the cure. **Clang gets one of the two changes**; its
  line is forecast at or below gcc's and may DROP.
- **The two lines are expected to differ.** (a) is one constant in compiler-agnostic C, so a split cannot land without
  both texts under R-67's `#if`, which R-68 says not to do without asking ("do not split by compiler without asking"):
  **lines that differ, or a veto on either compiler, stop (a)'s landing and go to main** (`r68-hop-split`, the kit's
  ruling: brought back with the cells, not designed). Goal 4 over 2 is that rule.

## 3. Limit (b): the compare floor

### 3.1 What is known

- **gcc, R-67's loop** (cure README, x86 gcc -O2, 4 KB without a match): `([^a-z ])`, 4 compares: one loop 8,031 cycles,
  one loop with the table 4,038; `([aeiou])[bcdfg][hjklm]...[TVWXZ]`, whose walk is `[TVWXZ]`, **4** compares (rev 1 said
  5; FLOOR-3): 8,215 against 4,127; `([.!?])\s`, 3: 4,129 against 4,133; `\b(\d{4})\b`, 2: 4,032 against 4,034. So on
  the one loop three compares already run at one cycle a byte and four do not. **gcc at 5 has no x86 datum**; the forecast
  there is the Mac count only (r428's floor critic: hot loop 13 -> 7 at `[aeiou]\b`, 7 -> 6 at `[!#%&*]\b`).
- **gcc, the old loop** (loopmend, x86): groups 4 and 6 and 7+ passed every mark; 5 failed C (4 of 120 natural cells at
  1.12-1.16), 3 failed C (6 of 120).
- **clang, today's loop** (loopmend's clang cells, x86, `x86_verdict.txt`): means pass at 3-5 (`none` 0.49-0.67), but single
  cells lose by up to 1.99: `[A-Za-z]\b` 4 compares on `none` (the compares 8.01 instructions a byte, the table 6.01;
  FLOOR-3: rev 1 had them swapped), `[a-f_]\b` 3 on `none` 1.99, `([aeiou])[bcdfg][hjklm]...` 4 on records 1.94.
- **Mac counts** (rev 1's `kern.txt`, hot loop instructions, compares / table): gcc-16 on R-67's loop at 2: 9/7, 3: 6/6,
  4: 6/6 and 10/7, 5: 9/7, 6+: 13/7; clang x86-64 on today's loop at 2: 7/6, 3: 6/6, 4: 11/6 and 8/6, 5: 8/6. Static
  counts do not see clang's 1.99 (the table's loop is SHORTER there and still lost), so that cause is owed (D233) and the
  rule lists such cells.

### 3.2 The unit stays written compares

The floor counts what tuning.md §2.65¶1 counts (kit_set_cmps). `\w` is four ranges but SEVEN compares, so it reads the
table at today's floor already (R-1, R-2: main agrees; D251's correction).

### 3.3 The shape: ONE row, both stop tests and the count in the text, each compiler's limit in the macro (R-D252c)

**Rev 2 changes the shape of limit (b)** (main's rulings R-D252 to R-D252c, the owner's D252: "the output shouldn't depend
on the compiler"; "I just don't want kit using a compiler in its decision tables"). Rev 1's floor PAIR (a gcc value and a
clang value in the kit's decision) does not ship in that shape. As the kit ruled, rev 2 takes the owner's suggestion as its
default, measured against the 4-5 form (below): at an R-67 WL site whose walk writes n compares, 3 <= n <= 8, the kit
writes ONE text that holds BOTH stop tests and the count, and the macro's own preprocessor lines pick:

    #define <UP>_MF<k>_WN 4                                          the count: a site fact, a number in the text
    #if defined(__GNUC__) && !defined(__clang__)
    #define <UP>_MF<k>_WTAB (<UP>_MF<k>_WN >= 4)                     gcc's limit, in the macro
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
    #elif defined(__GNUC__) && !defined(__clang__)                   (written only where n <= 4: R-67's own band)
    #define <UP>_MF<k>_WL(S, N, C, F) <R-67's one loop, stop the compares on *<h>p>
    #else
    #define <UP>_MF<k>_WL(S, N, C, F) <today's loop, naming WV>
    #endif

- **The row picks the FORM from site facts alone:** an R-67 WL site, its walk's written compares n, 3 <= n <= 8. Below 3
  no candidate of the rule lies (its least is 3), so a table there could never be read; above 8 the table alone is written,
  as R-62 and R-67 write it today. Neither bound names a compiler.
- **The bound 8** is chosen for SIZE and sits two compares above the rule's highest candidate (6), so a limit the rule
  lands anywhere from 3 to 6, or a later re-timing up to 8, is one number in the macro's lines, and no site's form moves.
  Its cost is the compares text at 6 to 8, 466 to 528 bytes a site (below).
- **Each compiler compiles only its arm:** the table is defined under `#if <UP>_MF<k>_WTAB`, the condition of the only arms
  that read it, so no compiler sees an unused constant.
- **The two limits live in the macro's text**, written by the WL writer's template (window_ren.c, beside R-67's `#if`): no
  row, condition, cost or limit of the kit's tables names a compiler or carries a value a compiler (R-D252b). gcc's
  number is PROVISIONAL 4 until U2's verdict (D149, FLOOR-7: its doc line says so where the template writes it); the
  other is 6, MEASURED (loopmend, `WF_WALK_TABLE_CMPS`'s doc). A verdict that lands gcc at 3 or 5, or clang at 3 to 5,
  changes one number; SHIPPING two different numbers waits for the owner (`table-by-compiler`).
- **Its home is R-67's WL writer**, as a mode of it, NOT `walk_table_holds` (FLOOR-5: that predicate has no compiler input
  and selects the whole row; it stays at 6 for the sites above 8 and for non-WL walks). The site's search row stays B-walk
  (`kit_find_cost`, G2's counts and d27_frame's `MF_WTEST_*` see B-walk as today); WL's reach counter gains a mode word,
  `REACH table=walk row=walk-loop mode=both` against `mode=cmps`, so the census and the shape check count the sites by
  trace.
- **Denies:** `--memfn=no-byte-table-low` removes the mode (R-67's text: compares to 5, the table from 6, for every
  compiler); `--memfn=no-walk-loop` removes WL and the mode with it; `--memfn=no-byte-table` (R-62's) also turns it off
  (its caller line says the walk tests the compares).

**What it costs, and that it holds** (`bothform.py`, made BY TEXT from pcrec's own artifacts: D today, R = R-67's text by
r67design's `census.py` at lane/memfn-r67 8790619974, B the shape, F the 4-5 form; `bothform_out.txt`, `bothform.tsv`):
- The byte corpus has 191 artifacts the R-67 maker builds with a WL site, one site each: n = 1: 6, 2: 65, 3: 20, 4: 20,
  5: 12, 6: 20, 7: 19, 8: 3, above 8: 26.
- **Bytes added over R, a site** (median / worst): B at n = 3: 1,598 / 1,598; 4: 1,598 / 1,625; 5: 1,108 / 1,112; 6:
  466 / 468; 7: 493 / 497; 8: 526 / 528; elsewhere 0. F (the 4-5 form): 4: 1,401 / 1,428; 5: 911 / 915; elsewhere 0. Of
  the added bytes about 815 are the table (a table initialiser, outside the code cap's measure); B's code bytes added are
  at most 809. Per artifact B adds at most 12.9 % of R (a 12.4 KB artifact); over the whole corpus the median is 0.
  At 5 the R-67 prototype writes a WL block that R-67 itself does not (five keeps today's text), so against R-67 as built
  B and F each add about 900 bytes more at 5.
- **The owner's "always", measured first** (LOW 1, `bothform_low1_out.txt`): B also at n = 1, 2 adds 1,598 to 1,643 bytes
  at 71 artifacts (median artifact +11.1 %), and 833 code bytes at the D240 add. 2 cap witness
  `(?:[aeiou0-9_][A-Z]){1356}\s` (`--window-search-width=4095`, a 2-compare walk), for a table no limit can read. **That
  is why the row starts at 3: worse than the 4-5 form by 1,598 bytes at every 1- and 2-compare site, with no use.** From 3
  up B costs 197 bytes more than F at 4 and 5, 1,598 at 3 and about 500 at 6 to 8, and buys every limit the rule can land
  (3 to 6, for each compiler) as one number without a new form; F can land only gcc at 4 or 5. Rev 2 takes B.
- **Near the caps (D240 add. 2):** the largest corpus artifact with a site in the row is 19,905 bytes (`[+.0-9]{32}`),
  against limits of 1,000,000 bytes and 500,000 code bytes; no default-option pattern is near either. The cap witnesses
  walk 2 compares, outside the row: B adds them nothing.
- **Each compiler compiles only its arm, warning-clean:** a sample of 86 artifacts (every one with a site at 3 to 6, and
  every 10th of the rest), B and F, at `-O2 -std=gnu11 -Wall -Wextra -Werror -c`: clean under gcc-16, Apple clang arm64 and
  clang x86-64, 86 of 86 each.
- **Clang's code is today's:** clang `-E -P` tokens of B equal R's at 86 of 86 (arm64 and x86-64). gcc's tokens equal R's at
  the 54 sample artifacts whose site is outside 4-5, and differ at the 32 inside (the movers). At n = 6 to 8, R holds the
  kit's OWN table text, so the equal gcc and clang token lists at the sampled 6-to-8 sites are this maker's control: the table, the table
  walk and the gcc table arm made by text equal the kit's.
- **R-67's frozen rule still judges R-67's own text** (`r67time_rule.md` at c36d60faf, "Arms": "O and N differ only by
  R-67's commits (R-68's limits are not in N)"). This shape lands with R-68, after R-67, so it holds as long as R-67's
  job builds N at R-67's own commit; if R-68 merged first, that rule's premise would break, and its `table` and `five`
  nulls (rows whose text "should not move") would move at 6 to 8. The landing order is R-67, then R-68 (§0).

### 3.4 The 4-5 form, for the record (R-D252b's example)

Compares up to 3; at 4 and 5 a form of its own whose macro reads the table under gcc and writes the compares elsewhere;
the table from 6. It is the 4-5 band of B without the `#else` table choice, and costs less (above), but its two values
still sit in the kit's choice of WHICH sites get the form (4 and 5 are gcc's forecast), and a clang or gcc verdict
outside 4-5 needs a new form. Not taken.

### 3.5 The two rows meet; each stays droppable (FLOOR-4)

A window D-hors declines falls to B-walk; where that walk has 3 to 8 compares, R-67's WL covers it and (b)'s shape would
read the table there on gcc. Of the 84 rev 1 (a) rows, 20 had a declined walk at 4 or 5 compares; of rev 2's population,
37 of 112 (E0 6, E1 6, E2 3, E3 8, E4 4, E5 5, E6 5; 30 of them among the first 12 of their band). So:
- **(a)'s arms are built with `--memfn=no-byte-table-low`** (H and W both): W is R-67's text there, never (b)'s, and the
  jump's verdict stands alone whatever (b)'s verdict or the owner's answer;
- **the build before is R-67 LANDED** (not 129b49c1d: at 4 compares 129b49c1d has no WL). Each deny restores R-67's build
  byte for byte at the sites only its own row moves; at a crossing site only BOTH denies together do
  (`--memfn=no-skip-floor --memfn=no-byte-table-low` gives R-67's build at every site and setting).

### 3.6 D252: compliance, point by point

1. **No option, probe or environment read names a compiler.** Neither row reads one: (a) is one constant over site facts;
   (b) picks its form from the site's facts (WL site, n). The compiler appears only in the emitted macro's preprocessor
   lines, which the compiler reads, not the kit.
2. **Sizes, stamps, listings and refusals read the WHOLE text, all arms.** The size caps measure the emitted bytes, both
   arms and both stop tests included (B's 1,598 bytes count wherever they are written); no stamp or listing names an arm;
   `--list-axes` lists the two denies as rows, not per compiler.
3. **Matches are equal under every arm.** Both stop tests are the same set (the table is made from the compares' own
   truth); U1's answer arms run each row on and denied under gcc and clang, and with each `#if` arm forced
   (`-U__clang__` under clang, `-U__GNUC__` under gcc, R-67's forced-arm method).
4. **The check of (1) and (2)** is R-67's (it lands with R-67, D252 (4)); R-68 reuses it and adds nothing to it but its
   rows: no compiler's name in any table of the kit (R-D252b), the macro's compiler lines in the macro only.

## 4. [TABLE-FLOOR]: folded in, its byte-loop half

The row asks for "the places that write a compare chain, then one frozen rule on fresh patterns at 3, 4 and 5 compares
(dense and near texts, cold table, size)" and whether five's loss is the table or placement. R-68's rule does the
byte-loop part: bands 3, 4, 5, band 6 a NULL (C and T are one program there; FLOOR-1), 2 the controls; the texts `dense`,
`near`, `freq`, `cold`; the object's size; four code placements a program, so a loss that moves with placement is named
as such. At 5 on gcc the pair moves two things (R-67's one loop is admitted only with the table, today's two-step loop
without it): band 5 judges the loop with the table as the row ships it, not the table alone (RULE-4). **The other places**
that write a compare chain (`grep -n 'kit_set_test(' memfn/src/*.c`: formhash.c, generic.c's member test, ofsskip.c,
window_text.c's window test) are not moved by R-68 and stay [TABLE-FLOOR]'s remainder.

## 5. Deny rows (caller-facing, D195; as main ruled for R-67)

| row (`memfn/src/options.def`) | holds | denied | class |
|---|---|---|---|
| `skip-floor` | D-hors's E_fail fact (§2.3) | D-hors as before the row: every dense window of two or more positions hops; with `byte-table-low` also denied, the artifact is R-67 landed's, byte for byte | caller-facing, DENY, scalar, any budget |
| `byte-table-low` | the shape of §3.3 (both stop tests and the count at 3 to 8 compares) | R-67's text: the compares to 5, the table from 6, for every compiler; with `skip-floor` also denied, the artifact is R-67 landed's, byte for byte (alone, at every site no window declines) | caller-facing, DENY, scalar, any budget |

Both mechanisms can be slower on some text (the rule lists every slower cell), which is D195's case for a public deny.
Names describe behaviour. Each is its change's OFF arm (D144 item 4); `test-axes` sweeps them through `--list-axes`
(`memfn_arm.py` classifies them in the same change: DIFFER, with measured pins as r62ident did for `byte-table`).
`window-skip` keeps its meaning (no D-hors at all). If the owner does not rule the pair, the second row is not built.

## 6. Pins, spec hunks, sabotage

- **abi: none** (D207). Both rows choose between program texts that exist; no entry, symbol, `rx_info` member or stamp
  moves. (B) re-pinned at the landing's last `src`/`memfn` commit at the same abi.
- **Re-pinned in the same change** (readers by grep at the build): emit_sweep's mover manifests for the D-hors movers (the
  3 corpus sites at 1.4); the `REACH table=fd row=D-hors` floors and every span witness whose site declines
  (`REACH_ONLY=1 bash tests/mech/run_sabotage_matrix.sh` re-aims); the identity sweep's memfn arms (two DIFFER pins);
  registry.md §6's memfn floor; R-67's `r67_census.py` (its clang token proof extends to the 4-5 compare sites);
  **R-67's `walk-loop` shape form re-worded** (FLOOR-5): where the mode holds, the diff against `--memfn=no-byte-table-low`
  is exactly the WN line, the WTAB block, the `#if <UP>_MF<k>_WTAB` choice of table-and-WV, and the WL block's table
  arm (the stop `<H>st[*<H>p]`) in front of R-67's own arms; undoing it gives the deny's text byte for byte; "a WL use at
  a five-compare walk is red" becomes "red unless the mode holds"; **S5995 re-aimed** to "the predicate admits five
  compares under `--memfn=no-byte-table-low`"; size rungs where a (b) site grows (1,598 bytes at most, §3.3).
- **Spec (D80), in the build's change:** tuning.md, a new section (the number after R-67's) "The window search skips only
  where the skip pays (the kit deny `--memfn=no-skip-floor`, no bit)": the measure (§2.1), the census, where it can be
  slower, answer-identical, no stamp, no abi; tuning.md **§2.65¶1** "six compares or more; at three to eight, in R-67's
  loop, the text holds both tests and the count, and the macro reads the table from four under gcc" (the numbers as
  the verdict lands them), ¶3 names the deny `--memfn=no-byte-table-low`, **¶4** ("Denied, ... the
  build before the row") says what each deny alone and both together restore (§3.5); **options.def's `byte-table` caller
  line** ("where their test would take six compares or more"; printed by `--list-axes`) and the B-walk-table row doc gain
  "or, at three to eight in R-67's loop, as the macro's own limit picks" (FLOOR-7); registry.md §6, both rows and the `window-skip` row's
  sentence (E_fail beside the mass); §2.43¶3c's list of scalar rows. No match_api.md or limits.md change.
- **Sabotage, ids S6001-S6009 only** (each run once at the lane's sha; more than three go to one cloud `mechrows` run):

| id | plant | net |
|---|---|---|
| S6001 | `hors_facts` never states `SF_HORS_SHIFT`: every D-hors site declines | the keep-witnesses' reach (D-hors reached), ONE A SHIPPED ANALYSIS: `\b[0-9a-f]{8}\b` under default, `log` and `weblog` (ESH-1), and emit_sweep's movers |
| S6002 | the fact read as true always (the floor not read) | the shape check's (a): `\b(\w\w)\b` still renders `<H>sh` |
| S6003 | E_fail summed with a second shift writer (window length + 1) | the census check: the fact equal to `esh.py`'s independent sum from the emitted table over the corpus D-hors sites |
| S6004 | the `skip-floor` deny not read | the shape check: a deny that moves no artifact holding the decline |
| S6005 | the shape's table built one member short (the set's highest byte) | gcc answers: `tests/base/class_brackets.rxt` `[[.b\]]` (a 4-compare walk, stops 46, 91, 93, 98), its `m "b" 0 1` row |
| S6006 | the two limits swapped (4 written under `#else`, 6 under gcc) | the clang census (clang's tokens move at 4-5) and the shape check's `byte-table-low` form (the `#else` limit is 6) |
| S6007 | the table defined outside `#if <UP>_MF<k>_WTAB` | the shape check's placement clause (the `st[256]` line inside that `#if`), a text check the matrix runs with GNU gcc (FLOOR-2: gcc is silent on the plant, since gcc's arm reads the table at 4+, so no gcc compile can be the net) |
| S6008 | the `byte-table-low` deny not read | the shape check |
| S6009 | the row admits 2 compares (LOW 2) | the shape check's band clause (no `_WN` below 3) |

## 7. The standing questions (docs/design/CLAUDE.md)

1. **Measurement regime: RELEVANT.** Every figure here is a Mac count, a replay of the emitted loop, or an earlier x86
   night's; the verdict's regime is r68time_rule.md's: x86 Zen 4, gcc 15.2 and clang 21 at -O2 deciding, -O3 a no-only
   veto, four placements, 35 rounds, the null. Another CPU could move either value (a load latency is the hop's cost).
2. **Independent control: RELEVANT.** (a): H is the new deny, W the existing `--memfn=no-window-skip`, both with the floor
   denied; U1's shape check proves W equals the row's own declined text at every site; the fact is checked against
   `esh.py`'s independent sum from the emitted table and the emitted verify's own tests. (b): T at 3 to 5 is the U1 text itself
   with the deciding compiler's limit number set to the band's count (one number in the macro's line, both tests already
   written by the kit), so no maker builds the table there; only the C2 controls (outside the row) need the maker, checked
   equal to the kit's own table text at every row the kit writes it (RULE-8: r429 also runs it at 3); `bothform.py`'s
   made text equals the kit's at the 6-to-8 sites (§3.3); band 6 is a null by construction.
3. **What moves when data is regenerated: RELEVANT for (a) only.** E_fail reads the byte-rate twice (the table's mean and
   the window's match mass), so a new default analysis, or a caller's `--analysis`, can move a site across the value. At
   1.4 the three shipped analyses move the same three corpus sites (§2.2); the flat NONE row keeps `\b(\w\w)\b` (1.78). The
   build's census re-reads all four, and the keep-witnesses are pinned per shipped analysis (S6001). (b) reads no data.

## 8. The units

- **U1 (kit, Mac; S to M): both rows, the job, the checks.** `SF_HORS_SHIFT`, `kit_shift_mean`, `fd_stop`'s table and
  tested sets, the `HORS_ESH_MIN` row (1400); the (b) shape in R-67's WL writer (the row's facts 3 to 8, the template's two
  limit numbers, gcc's PROVISIONAL 4, the other 6, labelled where the template writes them), the 5-compare sites admitted
  where the mode holds; the two denies; the shape check forms `skip-floor` and `byte-table-low`
  and R-67's re-worded `walk-loop` form; the census (`tests/memfn/timing/r68_census.py`: movers of (a) by analysis, the (b)
  clang token proof); the job `tests/memfn/timing/r68_job.sh` + `r68_ana.py` carrying r68time_rule.md (shape only here);
  spec hunks; S6001-S6009. **Done when (Mac):** `make test` (CC=gcc-16) green; the census lists (a)'s movers (expected:
  the 3 corpus sites at 1.4) and shows clang's tokens equal at every (b) site; four answer arms equal (each row on and
  denied, each compiler); the sabotage rows red; one code critic (r429).
- **U2 (main's box): the verdict.** The census at x86, `make test-axes`, then the rule (after 01:00). Each limit gets its
  VERDICT line per compiler; a value that differs from the provisional one is a one-constant change re-pinned on the
  branch; a DROP removes that row and its hunk. **Done when:** both verdict lines (or a DROP) are in the response, the
  slower cells are listed for the owner, **the switch's `cover` cells pass with all twelve patterns, timed by main, as
  R-68's done-when says: that is the landing's gate for (a)** (COORD-1; D251's correction: the switch waits for R-67 and
  the jump's limit), and the owner has answered `table-by-compiler` before (b) ships. Then the landing, after R-67,
  before U3.

## 9. Open questions

Settled since rev 1: `r68-one-landing` yes, `r68-w-unit` written compares, `r68-hop-split` none designed (R-1);
`r68-floor-split` designed and timed, shipping the owner's (`table-by-compiler`), `r68-pop-r67` accepted (R-2); the
pair's SHAPE replaced by D252's one row with both tests (R-D252 to R-D252c, §3.3).
Still open:
1. `table-by-compiler` (the OWNER's, through main): may the macro ship two different limit numbers for gcc and the other
   compilers? Recommend yes if the rule's two (b) lines say so (the shape already holds them as text); until then (b)
   does not ship.
2. R-D252c's "always outputs both": rev 2 starts the row at 3 compares, by the number in §3.3 (1,598 bytes at every 1- and
   2-compare site, for a table no limit can read). Main's word on that cut.
3. `r68-hop-split`: if (a)'s lines differ by compiler, (a) does not land and comes back (§2.5); no default designed.

## 10. Evidence (`docs/dev/lanes/r68rev2_evidence/`)

`bothform.py` + `bothform_out.txt` + `bothform.tsv` (limit (b)'s shape made by text, bytes, caps, compiles, tokens),
`bothform_low1_out.txt` + `bothform_low1.tsv` (the same with the row from 1 compare); `esh.py` (the reader: D-hors sites, their tests, E_rate and E_fail by analysis); `replay.py` + `val_pats.txt` +
`replay.tsv` (the emitted loop replayed on six texts, advance and verify reads a failing probe); `rev1_e0.txt` (rev 1's
lowest band under the new measure); `make_pats.py` (the corpus list, COORD-2), `hors_census.py` + `hors_sites.tsv` +
`hors_movers.txt` (every corpus D-hors site, movers by value and analysis); `earlier.py` (the census of every earlier
list, with its check); `gen_pop.py` + `r68_pop.tsv` (the rule's frozen population). Run at 129b49c1d's source (the lane
merged origin/main 2026-12-30; no `src`, `memfn/src` or `tests` byte differs), `build/pcrec` from `make -j4 CC=gcc-16`.
Rev 1's `hop.txt` and `kern.txt` (machine code counts) are still cited from `r68design_evidence/`.
