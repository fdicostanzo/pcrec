# simulate findings (r132 l2ready2)

## Findings

### SIMULATE-1 — CONFIRMED — the EXTENT-3 plant's run_pin cell can never go red (maintenance/test; effort: one sentence; blast radius: one plant's detector list) — §14.4 L2 Tests, "THE EXTENT (EXTENT-3)" bullet
Text: the plant keeping `*hi = r.n` on BACK's `++ rg` clause is "red on them" — `req_byte` 98 under `--engine=vm` AND
`run_pin` `0:3+3` under `-fno-req-handoff` ("the extent `[3,9)` lets the pick and the pin reach `baz`").
Repro (prototype, simulate/l2proto.diff, `-DPLANT_BACK_HI_RN`, build-BACK_HI_RN): `(?<=foo)bar(?=baz)`
`--engine=vm`: `req_byte` 98 -> **122** (`z`, outside `req_set` 97,98,114): RED as claimed. `-fno-req-handoff`:
`req_byte` 98 -> 122 RED, but `run_pin` stays **`0:3+3`** (unplanted prototype: `0:3+3`): NOT red. Answers 0 diff
(194,879 cells per route). Cause: `pcrec_run_pin` (kset.c:363-381) takes as candidates only the positions `pin_around`
proves on the k-set walk ("THE PIN CLAIMS ONLY WHAT THE WALK PROVES", kset.c header above :363), and the walk ends at
the match end, so positions 6..8 (`baz`) are never candidates whatever `hi` says. The pin half of the detector is
structurally unreachable (a check whose witness cannot fail). Fix: the plant's detector is `req_byte` (vm and noh);
keep the `run_pin` row as an unchanged-value row, not as this plant's red.

### SIMULATE-2 — CONFIRMED — the census model table has no `--engine=vm -fprefilter` column, and on it `(?<=foo)bar(?=baz)` follows DEFAULT, not vm (doc; effort: a column or one sentence; blast radius: the census's third stream) — §14.4 L2 "THE CENSUS AS REV 3.6 RUNS IT"
CENSUS-6 names three routes (default, `--engine=vm`, `--engine=vm -fprefilter`, each its own stream), but the model
table has two columns, "default route" and "`--engine=vm` (and `-fno-req-handoff`)". Measured on the prototype:
`(?<=foo)bar(?=baz)` under `--engine=vm -fprefilter` lists `62617262617a`, `req_landmark_maxoff` 0, `run_pin` `0:0+3`,
`RX_REQ_HANDOFF "0"`, `RX_DFA_PREFILTER "run-pinned"` — the DEFAULT column's `barbaz` at 0, not vm's `foobarbaz` at
−3, because `fwd_reentry` is true under `-fprefilter` (facts.c:259-261), so BACK's `displaces` refuses as on default.
A census author who reads "vm" as covering both vm streams predicts `foobarbaz` there and the two-sided compare goes
red. Over all 28 patterns of my pool (the 16 census/Tests patterns included) the vmpf facts equal the default facts
exactly (only `run_pin` absent-vs-`none` spelling differs). Fix: head the first column "default and `--engine=vm
-fprefilter`" (or add the column); the `(?<=foo)bar(?=baz)` row is the one where it matters.

### SIMULATE-3 — CONFIRMED — the model predicts run/K/extent only, but the model's own movers also move HANDOFF, `run_pin`'s spelling, `RX_REQ_RUN`'s `@` and WHY on the default route (doc/maintenance; effort: a few cells or one scoping sentence; blast radius: the feature gate's two-sided compare) — §14.4 L2 census model table; §14.4 L2 Tests W-L4
The census columns include `RX_REQ_HANDOFF`, `run_pin`, `RX_REQ_RUN`, `RX_REQ_WHY`, and the text says the model "must
carry EMPTY-4's and DISPLACES-1's shapes, or the two-sided compare at the feature gate goes red"; the same holds for
these columns on the ordinary movers, which the table does not predict. HEAD (main 1c27455f7 build) vs prototype,
DEFAULT route, measured:
- `bar(?=baz)` and `(?<=foo)bar(?=baz)`: `RX_REQ_HANDOFF "none"` -> `"0"` (unpredicted; W-L4's Tests row lists run and
  `req_byte` only); `RX_REQ_RUN "626172@0"` -> `"62617262617a@5"` (the kit's `@` lands on `z`, a lookahead byte no match
  consumes — allowed by D191.2, answers 0 diff, but nowhere predicted); `run_pin` `0` -> `0:0+3`; WHY `dominated` ->
  `emitted` (predicted for `bar(?=baz)` only).
- `xyz(?=abc)`, `xy(?=z(?=w))`, `a(?=bc)bcd(?=e)`: `run_pin` `0` -> `0:0+3` / `0:0+2` / `0:0+4` (the pin VALUE is
  unchanged; facts.c:923-931 prints bare `o` only when the pin spans the WHOLE run, so every AHEAD mover with a pinned
  consumed run changes spelling); the last two also HANDOFF `none` -> `"0"`, WHY `dominated` -> `emitted`.
- `[a-z]?[a-z]a(?=bc)`: HANDOFF `"2"` -> `"1"` (follows K; the text's K 1 implies it, unstated).
- EMPTY-4: `(?=abc)` / `[a-c]?(?=qz)` / `a*(?=bc)`: HANDOFF `none` -> `"0"` / `"1"` / `"unbounded"` (`--engine=vm -fprefilter`:
  `a*(?=bc)` HANDOFF `none`, `RX_DFA_PREFILTER "none"`).
- `a?b(?=bcbc)`, `b?c(?=ccc)` (outside the table, in the corpus shape): run none -> `6262636263`/`63636363`, HANDOFF
  `none` -> `"1"`, `RX_DFA_PREFILTER "memchr"` -> `"handoff"` — a prefilter FORM move on the default route.
Every one answer-identical (see PROBED-AND-HELD). Fix: either state that the two-sided compare reads only
`req_whole_run`/`req_landmark_maxoff`/extent (and the other columns are reported, not compared), or add the HANDOFF /
`run_pin` / `@` predictions (HANDOFF = K wherever FIRST's handoff row applies; `run_pin` `o:0+tail.n`).

### SIMULATE-4 — CONFIRMED — COVER-8 resolves: `abc(?=d)`'s `@` DROPS, a stamp-only move (doc; effort: replace "UNKNOWN" by the value; blast radius: one census cell) — §14.4 L2 COVER-8 bullet and census table row
Prototype, `abc(?=d)`: default route `RX_ENGINE "dfa"`, `RX_DFA_SCAN "cover"`, `RX_REQ_RUN "616263@1"` (HEAD) ->
`"61626364"` (no `@`), `RX_REQ_WHY "dominated"` and `RX_DFA_PREFILTER "none"` unchanged, `run_pin` `0` -> `0:0+3`; the same
under `-fno-req-handoff`. `--engine=vm`: `61626364@1`, WHY `emitted`, HANDOFF `"0"`; `--engine=vm -fprefilter`:
`61626364@1`, `RX_DFA_PREFILTER "run-pinned-bounded"`. Answers 0 diff on all four routes (194k cells each). The `@` on the
cover row is the resolution of WHICH run index the cover's own find reads (emit_dfa.c:16431-16444, `req_run_in_cover`
:16453-16467, `o + whole_len <= e->k` with k 3 < whole_len 4): a report, not a scan input, so no speed moves. The census
can predict the value ("drops to none") instead of UNKNOWN. (Unlock, no trigger met: placing the CONSUMED extent
`[cons_lo, cons_hi)` in the window would keep `@1`; not worth a row unless a reader starts acting on the `@`.)

### SIMULATE-5 — CONFIRMED (rationale only; answer-free) — R-1's "no route where it trades nothing" is argued from the VM attempt loop's `c − K` move, which `-fno-req-handoff` does not have (doc; effort: one clause; blast radius: none) — §14.3 D-4 "AHEAD's `displaces` cell", the `[R-1]` sentence
Ruled item R-1, argued, not contested: the ruling's VALUE holds, its stated reason does not cover one of the routes
the cell must hold on. Under `-fno-req-handoff` every pattern has `RX_REQ_HANDOFF "none"` (all 28, measured), so there is
no `c − K` move to lose. The `!fwd_reentry` plant (`-DPLANT_AHEAD_FWD`) on that route: `qz\w*x(?=yz)` `717a`, `run_pin` `0`
-> `78797a`, `run_pin` `none`; `xyz\d*(?=abcd)` `78797a` `run_pin` `0` -> `61626364` `run_pin` `none`; `RX_DFA_PREFILTER
"memchr"` both; answers 0 diff. So on noh the refusal trades +8 bits of run information for the pin at 0, an
unmeasured speed trade, not "a K-0 re-entry for a presence stop". The cell is still right to be route-free (one cell,
no route flag read); restate the reason for noh as "a bounded consumed `best` keeps its pin" (or "no measured gain").
Under `--engine=vm` the plant moves HANDOFF `"0"` -> `none` on both witnesses, exactly the text's red.

## PROBED-AND-HELD
Prototype: L2 implemented from the rev 3.6 TEXT in a copy of main HEAD (simulate/l2proto.diff, 112 lines, against
src/facts/req.c): the AHEAD row `{ rb_top_ahead_when, rb_top_ahead, rb_top_ahead_displaces, LOOK }` after BACK's in
`rb_top_rows[]`; `displaces(w, best, set, cand, lo, hi)`, `rb_top` passing `&cand`; BACK's (1)/(2) factored into one
shared predicate, BACK adding `!fwd_reentry`, AHEAD `cand->off < PCREC_W_UNBOUNDED || shared`; AHEAD extents `*lo = 0;
*hi = tail.n` (`head.n` where `all`); BACK `++ rg` where `all` with `*hi = min(lg.n + head.n, r.n)`. The text determined
every choice; the two I made are answer-free: row order (BACK first; `rn_cmp` is total through `rn_content`, so order
decides only between identical runs) and applying the K−1 plant to both AHEAD forms. 6 builds (base + 5 plants), no
warnings under -Wall -Wextra. Oracle: libpcre2 10.46 (2025-08-27), every start offset 0..len of every subject.
- (a) ANSWERS, base prototype: 28 lookahead patterns (the brief's six handoff shapes plus self-overlapping `aa?ab(?=aab)`,
  `ab?ab(?=abab)`, `b?c(?=ccc)`, `a?b(?=bcbc)`; nested `xy(?=z(?=w))`; alternation `(?:ab|cd)?ef(?=gh)`,
  `(?:ab|ac)d(?=ef|eg)`, `(?:x|xy)z(?=ab|ac)`; `(?i)ab?cd(?=EF)`; UTF-8 `é?xy(?=ü)` (`--encoding=utf8`; 42,946 mid-character
  starts skipped, where libpcre2 refuses the offset); `[ab]{0,3}ab(?=ba)`; two lookaheads `a(?=bc)bcd(?=e)`; every census
  and Tests pattern incl. DISPLACES-1's four, EMPTY-4's four, COVER-8's) x 4 routes (default, `--engine=vm`,
  `--engine=vm -fprefilter`, `-fno-req-handoff`) = 112 matchers, 21,790,276 cells, **0 differences**. Edge shapes, 28 more
  (`(?:x(?=ab)|y)`, `x(?=ab)|yy(?=ac)`, `(?:a(?=bc))+`, `(?:ab(?=cd))?`, `ab(?=cd)$`, `ab(?=cd)\b`, `ab(?=cd)(?!cx)`,
  `ab(?=c+d)`, `ab(?=c?d)`, `ab(?=cd|ce)`, `ab(?=c(?<=bc))d`, `ab\Kc(?=de)`, `(a)b(?=\1c)`, `ab(?=cd)?`, `ab(?=)`, UTF-8
  `(?i)xs(?=k)`, `(?m)^ab(?=cd)`, stacked `ab(?=cd)(?=c)` / `ab(?=c)(?=cd)`, `a(?=bcd)b`, `a(?=bcd)bc`,
  `(?<=xy)(?=ab)c?`, a 36-byte literal lookahead `\d?ab(?=cdcd...cd)` (run truncated at 32), `x[^y]?ab(?=c)` (DFA route,
  handoff K 2), `(?:ab|abc)(?=cd)`, `a{2,4}b(?=aab)`, `(?:a|ab)(?=bab)`, `ab(?=c)|ab(?=d)`) x default and `--engine=vm`
  = 56 matchers, 11,188,832 cells, 0 differences. HEAD default route over the first 28: 5,447,569 cells, 0 differences.
- (a) RED CONTROL (AHEAD's K one less than `rn_tail_off`, `-DPLANT_AHEAD_KM1`): 15 handoff patterns x default and
  `--engine=vm`: 28 of 30 matchers RED, 87,379 differences in 5,942,976 cells. The text's witness `[0-9]?xyz(?=abc)`: 171
  differences per route, EVERY one a digit-form match reported one late (shortest: `0xyzabc` from 0, libpcre2 `M 0 4`,
  plant `M 1 4`) — exactly the hand-derived "a match whose optional digit precedes `xyz` starts before `c − K`". The one
  immune pattern is `ab?ab(?=abab)` (both routes, 262,460 cells, 0 diff): its run `ababab` is periodic, so wherever the
  `abab`+`abab` form puts it at s+2 the subject also holds it at s; a K−1 plant cannot fail there (not the text's witness;
  a note for anyone choosing plant witnesses: avoid self-overlapping runs). W-L9 under this plant (K 0, NOT the text's
  extended-length K −1 plant, which I did not build): red from start 0 on `zzabc` only (`M 1 3` vs `M 0 3`).
- (a) RE-ENTRY ON THE DFA ROUTE: `x\d?abcd(?=e)` (`RX_ENGINE "dfa"`, HANDOFF `"2"`) and `x[^y]?ab(?=c)` (`"dfa"`, `"2"`):
  0 diff over every start (198,646 and 175,263 cells); the K−1 plant red on the first (6 diffs, `x5abcde` from 0: `N` vs
  `M 0 6`).
- (b) THE CELL PER ROUTE, prototype vs the text: `bar(?=baz)`, `xyz(?=abc)` `barbaz`/`xyzabc` at 0, extent [0,3) on all four
  routes ✓; W-L9 `[61-7a]616263` K 1 on all four ✓; `(?<=foo)bar(?=baz)` default `62617262617a` K 0 `run_pin 0:0+3`,
  `--engine=vm` `666f6f62617262617a` K −3, `-fno-req-handoff` the same with `run_pin 0:3+3` (extent [3,6)), `req_byte` 98
  everywhere ✓ (vmpf: SIMULATE-2); DISPLACES-1's four (`qz\w*x(?=yz)`, `xyz\d*(?=abcd)`, `foo\d+xy(?=zwvu)`,
  `foo\w*(?=bar)`): default facts and stamps IDENTICAL to HEAD; `--engine=vm` `717a`/`78797a`/`666f6f[30-39]` K 0 HANDOFF
  `"0"`, `666f6f` K 0 — the text's measured values ✓; EMPTY-4 `(?=abc)` `616263` K 0, `a*(?=bc)` `6263` unbounded, `[a-c]?(?=qz)`
  `717a` K 1, `req_byte` none, WHY `none` -> `emitted`, on all four routes ✓; `(?<=foo)(?=bar)` `666f6f626172` K −3 on all
  four ✓; COVER-8 `61626364` at 0 ✓ (SIMULATE-4).
- (b) EACH NEW PLANT ON ITS NAMED CELL: AHEAD cell always-true: `qz\w*x(?=yz)` -> `78797a` unbounded, `xyz\d*(?=abcd)` ->
  `61626364` unbounded, HANDOFF `none`, `RX_DFA_PREFILTER "handoff"` -> `"memchr"`, default AND vm: RED ✓. Bounded
  disjunct dropped: `bar(?=baz)` default stays `626172` (also `xyz(?=abc)` stays `78797a`): RED ✓. BACK's `!fwd_reentry` on
  AHEAD: `--engine=vm` HANDOFF `"0"` -> `none` on both witnesses: RED ✓. K−1: above. `*hi = r.n` on BACK's `++ rg`:
  `req_byte` RED, `run_pin` not (SIMULATE-1). Every plant answer-identical (2,294,897 cells, 0 diff): each is a
  listing/stamp detector only, as the text says.
- (b) FIX-INDUCED: the widened signature moves no BACK cell (BACK's candidates on `(?<=foo)bar(?=baz)`, `(?<=foo)(?=bar)` per
  route as above, the BACK function ignores `cand`); R-1's dropped disjunct moves nothing on default/vmpf (`fwd_reentry` true
  there) and on vm keeps the K-0 handoff rev 3.5's text (no cell = the always-true plant) would have lost; no pattern in
  either pool has AHEAD at unbounded K displacing on a no-re-entry route with an answer or HANDOFF gain (noh: SIMULATE-5).
- MINIMUM WITNESS LENGTH: every pool is exhaustive over the pattern's own alphabet plus a filler byte to length 3..7 (per
  pattern: 6 at 3, 19 at 4, 21 at 5, 5 at 6, 5 at 7), then token-built subjects to 59 bytes, 20,000 subjects per pattern,
  1,120,000 subjects in all; the shortest red witness of the K−1 plant is 4 bytes (`xyzw`, `xy(?=z(?=w))`).
- BUDGET: about 480 pcrec compiles (base 28x4x2 = 224, K−1 15x2x2 = 60, edge 28x2x2 = 112, HEAD 28x1x2 = 56, other plants
  24, smoke 4) of 500; 6 of 8 prototype builds.

CRITIC COMPLETE
