# The window search's two untested limits: where the hop stops paying, and where the byte walk reads a table (R-68)

**Status: PROPOSED rev 1** (lane r68design, 2026-12-30, off main 129b49c1d). Design only; no kit code. Go: D251 (the
owner's go, "the two-byte hop"). Request: R-68 (`memfn/docs/requests.md`; not yet on main when this was written, so main's
words in the lane brief stood for it; R-68's text binds over this page once pushed). Evidence:
`docs/dev/lanes/r68design_evidence/` (Mac, gcc-16 16.2 arm64 and Apple clang 21 arm64 and x86-64: COUNTS from emitted
machine code and from pcrec's own text, never times). Reads with: `window_site.md` §2.5 (D-hors), `walk_table.md` and
tuning.md §2.65 (R-62's table, floor 6), `walk_loop.md` rev 1 (R-67, on lane/memfn-r67), losswhy_report.md cause 7,
loopmend_rule.md and its x86 verdict, capnight's `cure_2026-12-30/README.md`, ideas.md of 2026-10-23 (E[sh]).
The rule: `docs/dev/lanes/r68time_rule.md` (DRAFT, written before any data).

## 0. The design in one page

- **Limit (a), the hop's shortest window, takes the form of the EXPECTED SHIFT, not a length.** D-hors gains one more
  fact: E[sh] = the sum over bytes b of rate(b) x sh[b], over the shift table D-hors already builds and the byte-rate its
  mass test already reads, at least `HORS_ESH_MIN`. PROVISIONAL value **2.0**; the rule lands it at 2, 3, 4 or 6, or
  drops it. At 2 every two-position window declines (E[sh] < 2 always there: the rate gives every byte at least 2 ppm),
  and so does every window whose set is nearly every byte (`[^\n]{32}`, 32 positions, E[sh] 1.31). Long hex-class windows
  keep the jump: `\b[0-9a-f]{8}\b` reads 6.01, `[0-9a-f]{16}` 11.7. Corpus movers: 21 of 59 D-hors sites (§2.2).
- **Limit (b), the compare floor, wants two answers by forecast: 4 for gcc on R-67's one loop, 6 (unchanged) for clang on
  today's loop.** That is the case R-68 says to bring back: question `r68-floor-split` (§3.4). Proposed: the floor becomes a
  pair, chosen by R-67's own `#if`: at 4 and 5 compares, the gcc arm of R-67's loop reads the table, the `#else` arm keeps
  the compares byte for byte. Clang's tokens are today's by construction. The rule judges each compiler alone at 3, 4, 5.
- **[TABLE-FLOOR]: its byte-loop half is folded in** (the 3/4/5-compare study, the dense and near texts, the cold table,
  several placements for its "is five's loss placement" question). Its other half, the compare chains outside the byte
  loop (four writers, §4), stays the row's.
- **ONE landing, two rows,** each with its own caller-facing deny and its own verdict line; a row whose verdict fails is
  taken out of the landing with its spec hunk, and the other lands alone. Order: after R-67, ahead of U3 (main's order).
- **Pins:** no abi (D207: program text only); (B) re-pinned; spec: a new tuning.md section for (a) (the next number after R-67's, 2.67 if R-67 lands as designed), a §2.65 hunk for (b),
  registry.md §6 (two rows, the floor 12 -> 14 counted by grep at the build). Sabotage S6001-S6009 (§6).
- **Units:** U1 the kit build with PROVISIONAL values and the job script; U2 the verdict on main's box (§8).

## 1. Goals, priority order, non-goals

1. **Answers unchanged** in every arm (both rows only choose between exact searches that exist today).
2. **(a): no window search waits on a hop that skips less than it costs**: `\b(\w\w)\b` (losswhy cause 7: 20,518 cycles for
   4 KB with the hop, 4,949 with a table and a loop that only skips, x86 gcc). **Long windows keep the jump** (the owner).
3. **(b): the floor measured on the loop each compiler runs** (R-67's for gcc, today's for clang), not on the old loop.
4. **No compiler pays for another's answer:** clang's machine code at a (b) site is today's unless clang's own verdict moves.
Conflicts: 1 over all; then 4 over 3 (a gcc gain never buys a clang loss); then 2's "keep the jump" over a lower (a) value.
**Non-goals:** any SIMD level (U3's, T-vwin's); the probe choice of D-hors (ideas.md 2026-10-23, its own entry); the
window's widening (same date); R-67's spelling; the compare chains outside the byte loop (§4); a new public flag.

## 2. Limit (a): the hop

### 2.1 Why the expected shift, not a shortest length

The hop's cost is a chain: load the probe byte, load its shift, add, and only then the next load (losswhy cause 7: about
10 cycles a hop on Zen 4, a one-byte step does not wait). It pays where the skip it buys, on average, is long enough to
cover that chain and the step's own stops. The skip a window buys is sh[b] for the probe byte b, so the average skip
over text is E[sh], read under the byte-rate the D-hors gate already holds. A length k bounds it (E[sh] <= k) but does
not measure it:

| window (census, `--no-captures`, `hors_sites.tsv`) | k | E[sh], default rate | flat | a length floor of 8 says | E[sh] >= 2 says |
|---|---|---|---|---|---|
| `\b(\w\w)\b` (cause 7) | 2 | 1.19 | 1.75 | decline | decline |
| `[^\n]{32}` | 32 | 1.31 | 1.12 | keep | decline |
| `\W{2}(?=a\|)\W` | 3 | 2.61 | 1.49 | decline | keep |
| `\w{17}` | 17 | 4.09 | 13.06 | keep | keep |
| `\b[0-9a-f]{8}\b` (581's hex8) | 8 | 6.01 | 7.56 | keep | keep |
| `[0-9a-f]{32}` | 32 | 23.18 | 30.06 | keep | keep |

`[^\n]{32}` is the case a length gets wrong: 32 positions, and still a one-byte skip at 99 % of bytes. The form is the one
the owner already pointed at (ideas.md 2026-10-23, "D-hors admission priced on E[sh] ... as ONE declared row replacing or
joining HORS_MIN"); this design JOINS it: HORS_MIN stays (the stop must be common, else D-one's jump to the stop wins), and
E[sh] is a second fact of the same row.

### 2.2 The census (every byte pattern of the corpus, `hors_census.py`, `hors_sites.tsv`)

59 D-hors sites over 30 distinct patterns (6,523 patterns compiled with and without groups). By E[sh] (default rate):
below 2: 21 sites (11 without groups, 10 with); 2 to 4: 2; 4 to 8: 14; 8 and over: 22. **The corpus has a gap from 1.31
to 2.61**, so any value in it moves the same 21 sites, and the four analyses agree on every side of 2 (`esh_by_analysis.txt`:
default, log, weblog and the flat NONE row; at 4 the `log` analysis would flip `\w{17}`, 3.43). That gap is why 2 is the
PROVISIONAL value and why the rule's population is GENERATED to fill it (§2.4 and the rule's bands).

What the declined sites run instead (`hop.txt`; `--memfn=no-window-skip`, the row below): B-walk at 2 compares for
`..`/`[^\n]{17..32}`, B-walk-table for the `\w` windows, so on gcc after R-67 a one-step loop, by compares or by the table
(the cure's "one loop, table test", 4,038 to 4,133 cycles for 4 KB). Static hot loops (instructions, gcc-16 arm64): the hop
at `\b(\w\w)\b` 13 for an expected 1.19 bytes against the declined walk's 6 to 7 for one byte, and the hop's 13 hold the
two dependent loads, which a count cannot price; that is the rule's job.

### 2.3 Where it lives (the general form)

- `hors_facts` (finder.c) states a third fact `SF_HORS_SHIFT` when E[sh] >= `HORS_ESH_MIN`; D-hors's row requires it beside
  `SF_HORS_WINDOW` and `SF_HORS_DENSE`. Not a special case for two positions: one number, read off the table the row's own
  stream renders.
- **One writer of the table.** E[sh] reads `hors_table`'s output (window_efind.c), the same function S-shift's prepare
  calls, so the fact and the text cannot disagree. `fd_stop` gains the window's shift table (or the plan's tested sets
  that `hors_table` reads), filled by the asker before `fd_find`; a stop with `hw` 0 has none and states no fact (as now).
- **The sum** is a new kit primitive beside `kit_mass` in kit_pos.c (`kit_shift_mean(rate, sh)`, x1000 fixed point, the
  NONE row the uniform rate: kit_mass's own convention), so every density reader keeps one home.
- **The constant** `HORS_ESH_MIN` is a `plan_cost.def` row (2000, "expected shift x1000"), basis PROVISIONAL until the
  verdict, MEASURED after it with the rule's commit (D149).
- **Trace:** the row's existing reach counter; the decline is visible as D-hors not reached (`REACH table=fd row=D-hors`).

### 2.4 What the rule must see (frozen in r68time_rule.md)

Seven E[sh] bands (below 1.5, 1.5-2, 2-3, 3-4, 4-6, 6-10, 10 and over), 12 generated windows each, every one taking D-hors
today; arms H (the hop: the new row denied) against W (declined: the row below, R-67's loop on gcc). The value lands at
the lower edge of the first band, from below, in which the decline FAILS the marks, capped at 6 so that hex8's band keeps
the jump; a decline that wins at 6 and above goes to main, never a higher number.

### 2.5 gcc and clang

The hop's loss is latency, the same machine code shape on both compilers (two dependent loads), so one value is expected.
The decline differs: gcc runs R-67's one loop, clang today's two-step loop (losswhy: on gcc's old loop a table "gains
nothing until the loop only skips"; clang was not tried). The rule judges each compiler alone. If clang wants the hop
where gcc does not, a per-compiler value would need both the hop and the walk in the text under R-67's `#if`; that is
not designed here and goes to main (question `r68-hop-split`).

## 3. Limit (b): the compare floor

### 3.1 What is known

- **gcc, R-67's loop** (cure README, x86 gcc -O2, 4 KB without a match): `([^a-z ])`, 4 compares: one loop 8,031 cycles,
  one loop with the table 4,038; `([aeiou])[bcdfg][hjklm]...`, 5: 8,215 against 4,127; `([.!?])\s`, 3: 4,129 against 4,133;
  `\b(\d{4})\b`, 2: 4,032 against 4,034. So on the one loop three compares already run at one cycle a byte and four do not.
- **gcc, the old loop** (loopmend, x86): groups 4 and 6 and 7+ passed every mark; 5 failed C (4 of 120 natural cells at
  1.12-1.16), 3 failed C (6 of 120). Rule shape "every group from n up" kept 4 out.
- **clang, today's loop** (loopmend's clang cells, x86, `x86_verdict.txt`): means pass at 3-5 (`none` 0.49-0.67), but single
  cells lose by up to 1.99: `[A-Za-z]\b` 4 compares on `none` (table 8.01 instructions a byte against 6.01), `[a-f_]\b` 3
  on `none` 1.99, `([aeiou])[bcdfg][hjklm]...` 4 on records 1.94. Clang already makes a short loop of a few compares.
- **Mac counts** (`kern.txt`, hot loop instructions, compares / table): gcc-16 on R-67's loop at 2: 9/7, 3: 6/6, 4: 6/6 and
  10/7, 5: 9/7, 6+: 13/7; clang x86-64 on today's loop at 2: 7/6, 3: 6/6, 4: 11/6 and 8/6, 5: 8/6. Static counts do not see
  clang's 1.99 above (the table's loop is SHORTER there and still lost), so the cause of clang's cells is owed (D233) and the
  rule lists them; this design does not claim one.

### 3.2 The unit stays written compares

The floor counts what tuning.md §2.65¶1 counts (kit_set_cmps: a range of one byte or at either end is one, any other two).
`\w` is FOUR RANGES but SEVEN compares (`[0-9]`, `[A-Z]`, `_`, `[a-z]`), so it reads the table at today's floor already; R-68's
"`\w` takes four" is read as four ranges (question `r68-w-unit`, recommend: keep compares, the unit the text is written in).

### 3.3 The form at a site of 4 or 5 compares (if the split is ruled)

Under R-67 the statement names `<UP>_MF<h>_WL(..)`; its two arms are chosen by `#if defined(__GNUC__) && !defined(__clang__)`.
At a site whose compares are at or above the gcc floor and below the other floor:
- the **gcc arm** is R-67's one loop with `<H>st[*<H>p]` as its stop test (R-67's B-walk-table spelling), and the table
  `static const unsigned char <H>st[256]` is defined INSIDE that arm (an unused file-scope constant would warn under
  clang's `-Wall`, the harness's GENCFLAGS);
- the **`#else` arm** is today's loop over today's compares, byte for byte;
- the WV macro line (B-walk's, U2') is unchanged: the `#else` arm names it.
- R-67 keeps five compares out of its one loop because gcc folds five compares into a bit test and drops the hint; with
  the table there is no compare to fold, so at 5 the site takes WL with the table (R-67's predicate widens by exactly the
  band the gcc floor covers).
- At 6 and up nothing changes (both arms read the table, as R-62 and R-67 already write).

### 3.4 The question it raises: `r68-floor-split`

gcc and clang want different floors by everything known before the rule. Options: (S) the split above, one row, two
values; (G) one floor of 4 for every compiler (clang's cells up to 1.99 by loopmend); (K) keep 6 for both (gcc keeps a
two-cycle byte at 4 and 5 compares). **Recommend S**, decided by the rule per compiler: if clang's own verdict also lands
at 4, the pair collapses to one value and no `#if` arm differs.

## 4. [TABLE-FLOOR]: folded in, its byte-loop half

The row's study asks for "the places that write a compare chain, then one frozen rule on fresh patterns at 3, 4 and 5
compares (dense and near texts, cold table, size)" and whether five's loss is the table or placement. R-68's rule does the
byte-loop part exactly: bands 3, 4, 5 (and 6 as the floor's own control, 2 as a null), the texts `dense`, `near`, `freq`,
`cold`, the object's size, and four code placements per program, so a loss that moves with placement is named as such.
**The other places** that write a compare chain (`grep -n 'kit_set_test(' memfn/src/*.c`: formhash.c, generic.c's
member test, ofsskip.c, window_text.c's window test) are NOT moved by R-68 and stay [TABLE-FLOOR]'s remainder, which
the row's next field already names; its "beyond the byte loop" half is reworded there by main, not here.

## 5. Deny rows (caller-facing, D195; as main ruled for R-67)

| row (`memfn/src/options.def`) | holds | denied | class |
|---|---|---|---|
| `skip-floor` | D-hors's E[sh] fact (§2.3) | D-hors as today: every dense window of two or more positions hops | caller-facing, DENY, scalar, any budget |
| `byte-table-low` | the gcc arm's floor below 6 (§3.3) | the floor is 6 for every compiler: the artifact is the build before, byte for byte | caller-facing, DENY, scalar, any budget |

Both mechanisms can be slower on some text (the rule lists every slower cell), which is D195's case for a public deny.
Names describe behaviour (the 2026-10-23 naming ruling). Each is its change's OFF arm (D144 item 4); `test-axes` sweeps
them through `--list-axes` (`memfn_arm.py` classifies them in the same change: DIFFER, with measured pins as r62ident did
for `byte-table`). `window-skip` keeps its meaning (no D-hors at all). If the split is not ruled (§3.4 G or K), the second
row is either one floor's deny or not built.

## 6. Pins, spec hunks, sabotage

- **abi: none** (D207). Both rows choose between program texts that exist; no entry, symbol, `rx_info` member or stamp moves.
  (B) re-pinned at the landing's last `src`/`memfn` commit at the same abi.
- **Re-pinned in the same change** (readers by grep at the build): emit_sweep's mover manifests for the D-hors movers (the
  21 corpus sites, both arms); the `REACH table=fd row=D-hors` floors and every span witness whose site declines
  (`REACH_ONLY=1 bash tests/mech/run_sabotage_matrix.sh` re-aims; block_span.md's T-vwin population loses the `[^\n]{17..32}`
  class, its named witnesses `[0-9a-f]{17}` and the width-4095 HORS row keep E[sh] far above 2); the identity sweep's memfn
  arms (two DIFFER pins); registry.md §6's memfn floor; R-67's `r67_census.py` (its clang token proof extends to the 4-5
  compare sites: the gcc arm is the only new text); size rungs where a (b) site grows (about 300 to 400 bytes: loopmend's F).
- **Spec (D80), in the build's change:** tuning.md, a new section (the number after R-67's) "The window search skips only where the skip pays (the kit
  deny `--memfn=no-skip-floor`, no bit)": the rule, the census, where it can be slower, answer-identical, no stamp, no abi;
  tuning.md **§2.65¶1** reworded: "six compares or more; when compiled by gcc, four or more", and ¶3 names the deny
  `--memfn=no-byte-table-low`; registry.md §6, both rows and the `window-skip` row's sentence (E[sh] beside the mass);
  §2.43¶3c's list of scalar rows. No match_api.md or limits.md change.
- **Sabotage, ids S6001-S6009 only** (each run once at the lane's sha; more than three go to one cloud `mechrows` run):

| id | plant | net |
|---|---|---|
| S6001 | `hors_facts` never states `SF_HORS_SHIFT` (the row requires it): every D-hors site declines | the named keep-witness `\b[0-9a-f]{8}\b`'s reach (D-hors reached) and emit_sweep's movers |
| S6002 | the fact read as true always (the floor not read) | the shape check's (a): `\b(\w\w)\b` still renders `<H>sh` |
| S6003 | E[sh] summed with a second shift writer (window length + 1) | the census check: fact computed equal to `hors_table`'s over the corpus D-hors sites |
| S6004 | the `skip-floor` deny not read | the shape check: a deny that moves no artifact holding the decline |
| S6005 | the gcc arm's table built one member short | gcc answers (`make test`, CC=gcc) |
| S6006 | the arms swapped (the table under `#else`) | the clang census (tokens and machine code move) |
| S6007 | the table defined outside the gcc arm | the harness compile under clang, `-Wall -Wextra -Werror` (unused constant) |
| S6008 | the `byte-table-low` deny not read | the shape check |
| S6009 | a five-compare site with the table kept out of WL (R-67's exclusion not lifted) | the shape check's band clause |

## 7. The standing questions (docs/design/CLAUDE.md)

1. **Measurement regime: RELEVANT.** Every figure here is a Mac count or an earlier x86 night's; the verdict's regime is
   r68time_rule.md's: x86 Zen 4, gcc 15.2 and clang 21 at -O2 (-O3 read beside), four placements, 35 rounds, the null.
   Another CPU could move either value (a load latency is the hop's whole cost); each is its own event.
2. **Independent control: RELEVANT.** (a): H is the new deny, W the existing `--memfn=no-window-skip`; U1's shape check
   proves W equals the row's own declined text at every site (no shared writer between the two routes); the E[sh] fact
   is checked against an independent sum from the emitted table (`hors_census.py`'s reader). (b): T below the
   provisional floor is made by text, and its maker is checked equal to the kit's own table text at every 6+ row first
   (`kern.py` does it today); the null is H or C built again.
3. **What moves when data is regenerated: RELEVANT for (a) only.** E[sh] reads the byte-rate; a new default analysis, or a
   caller's `--analysis`, can move a site across the value. The census reads all four (default, log, weblog, NONE) and
   none flips at 2 today; the build's census re-reads them. (b) reads no data (the stop set only).

## 8. The units

- **U1 (kit, Mac; S to M): both rows, the job, the checks.** `SF_HORS_SHIFT`, `kit_shift_mean`, `fd_stop`'s table, the
  `HORS_ESH_MIN` row; the floor pair in `walk_table_holds` and R-67's WL writer (its gcc arm with the table, the 5-compare
  band admitted where it holds); the two denies; the shape check forms `skip-floor` and `byte-table-low`
  (`tests/memfn/wrap_shape_check.py`); the census (`tests/memfn/timing/r68_census.py`: movers of (a) by analysis, the (b)
  clang token proof); the job `tests/memfn/timing/r68_job.sh` + `r68_ana.py` carrying r68time_rule.md (shape only here:
  the frozen population, the arms by deny and by text, the bundle's texts, one result.tsv, the verdict lines); spec hunks;
  S6001-S6009. **Done when (Mac):** `make test` (CC=gcc-16) green; the census lists (a)'s movers (expected: the 21 corpus
  sites) and shows clang's tokens equal at every (b) site; four answer arms equal (each row on and denied, each compiler);
  the sabotage rows red; one code critic (r429).
- **U2 (main's box): the verdict.** The census at x86, `make test-axes`, then the rule (after 01:00). Each limit gets its
  VERDICT line per compiler; a value that differs from the provisional one is a one-constant change re-pinned on the
  branch; a DROP removes that row and its hunk. **Done when:** both verdict lines (or a DROP) are in the response, the
  slower cells are listed for the owner, and main rules `r68-floor-split`. Then the landing, after R-67, before U3.

## 9. Open questions (each with a slug and a recommendation)

1. `r68-floor-split`: two floors chosen by R-67's `#if` (gcc 4 forecast, clang 6), one floor for all, or none. Recommend
   the split, decided per compiler by the rule; it collapses to one floor if clang lands at 4 too.
2. `r68-hop-split`: if clang's (a) verdict differs from gcc's. Recommend: none designed; bring back with the cells.
3. `r68-w-unit`: R-68's "`\w` takes four" is four ranges; `\w` is seven compares and already reads the table. Recommend the
   floor's unit stays written compares (tuning.md §2.65¶1).
4. `r68-one-landing`: one landing with two separable rows. Recommend yes (one critic round r429, one night, the same
   files: finder.c and window_ren.c); a failed row drops alone.
5. `r68-pop-r67`: R-67's timing list (main's, not frozen yet) must not share patterns with `r68_pop.tsv`. Recommend main
   builds R-67's list after excluding this one (its sha256 is in the rule).

## 10. Evidence (`docs/dev/lanes/r68design_evidence/`)

`hors_census.py` + `hors_sites.tsv` (every D-hors site of the byte corpus, k, compares, mass, E[sh] default and flat);
`esh_by_analysis.py` + `.txt` (E[sh] under default, log, weblog, flat); `hop.py` + `hop.txt` (the hop's and the declined
walk's hot loops, three compilers); `kern.py` + `kern.txt` (limit (b): compares against table on both loops, three
compilers; the table maker checked equal to the kit's text at 6+); `gen_pop.py` + `r68_pop.tsv` (the rule's frozen
population); `rate.txt` (the default byte-rate as pcrec lists it). Run at 129b49c1d, `make -j4 CC=gcc-16`.
