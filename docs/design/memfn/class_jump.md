# class_jump: the class-run JUMP as the cover site's scan form (R-52 [KIT-CLASSJUMP]), design note

**PROPOSED rev 1** (lane classjump, opus, 2026-12-10, at 4ecad482a). Design only. It builds no kit form, adds no
`options.def` row, and touches no `memfn/src/`, `src/`, `cli/`, `lib/` or `tests/`. Ready for a critic round
(`pcrec-critic design`). Inputs: the owner's go R-1 ("class-jump-design: yes with the fourth arm"), main's R-52
summary R-2, the kit manager's R-3, and main's R-52 amendments R-4 (arm 4's forward verify IS V; the one new SIMD
piece is the backward lane, §2.4) and R-5 (the backward cut-over DERIVED, §2.5); the owner's R-6 (three compositions
of arm 4, §2.6) with main's R-7 (the run-END question noted with a trigger); and the owner's R-8 (the table-vs-range
spelling is MAC DIRECTIONAL, a per-target measured choice, §3.2) (`docs/dev/lanes/classjump_rulings.md`, gitignored); the study `classscan.md` and
`classscan/`. Evidence added here, all DIRECTIONAL (Mac M1 Max, gcc-16 16.2; D144 add. 1: verdicts are Linux's):
`class_jump/` (its CLAUDE.md lists every source and output). Rulings applied: D147 (layers; SIMD must beat the CURRENT
best scalar), D149 (every constant labelled), D155 (no `#if` in a work function), D174 (deny names are main's),
D176 Q2 (HORS_MIN is to be deleted for a priced Horspool method), D204 add. 1 (a table and its searchers in one file),
D207 (abi marks the interface), D77 (measured triggers).

**Read §0, then §3 and §8.3 first.** The study timed B only where windows mostly FAIL. Here B was also timed where
windows mostly PASS (§8.3), and there the owner's B as specified LOSES to today's text. That reproduces Linux job 711's
LOSS (memfn/docs/journal.md 2026-11-20 20:35). The design is shaped around that fact. The admission is scoped
(§2.3, §3.3), the verify spelling is a declared table (§2.3), and a Linux reading comes before any build (§4.2 L0).
Arm 4 composes V (R-4) and its backward step's cut-over is derived (R-5, §2.5). The derived JUMP_V_K_MIN (about 40 on
the Mac) exceeds the cover's width limit 32, so **arm 4 reaches no cover site at today's width** (Q-4, Q-7). Of R-6's
three compositions, jump-back-full-width (4c) wins the pass regimes and back-first (4a) the long-K ones; a derived
K-rule picks between them, and forward-first (4b) is filed (§2.6). Every table-vs-range statement is MAC DIRECTIONAL
and the spelling is a per-target measured column (R-8, §3.2); the admission of arm 3 depends on it (§3.1).

## 0. Goals (ranked; a conflict goes to the higher one) and non-goals

1. **No regime loses against today at the sites B takes** (benefits every caller of a cover site; measurable: the
   card's "no standing LOSS" at FLOOR_MIN 0.15 (c6_rule.md), per regime, SIMD-off layer, Zen 4 first). K-1 (memfn
   CLAUDE.md): a choice must hold in every regime its site can be in.
2. **The miss-path gain classscan measured, kept** (callers searching text where class runs are rare; measurable:
   B / today at most 0.1 in `random` and `miss-heavy` at K >= 16, Linux).
3. **Arm 4 accepted only where it beats the best scalar** (D147; measurable: card CJV, SIMD-on, no standing LOSS
   against B@on and at least one standing WIN).
4. **Every decision a ROW** (architecture.md: decisions are declared tables; measurable: zero new `if` ladders
   outside a table's searcher; the critic's grep).
5. **D-hors's hit-dense loss explained, and its sites served** (R-2 (a); measurable: §3.1's counts, then a card cell
   at every regime where D-hors fires today).

Non-goals: a C (NEON stride) or C2 row (classscan F-4/F-5: C loses real-site cells to B); a priced Table A method
(D176 Q2, its own row); widening the C15 width (main's, cover_cap.md; §3.4); a window whose positions hold DIFFERENT
sets (classscan Q-2; §7 Q-5).

## 1. Site map (found by grep at 4ecad482a; every row's command is runnable from the worktree root)

### 1.1 Premise (STOP RULE not met)

| check | command | result |
|---|---|---|
| base | `git rev-parse HEAD` | `4ecad482a3c4eb1e4cbb9925405746cee4d623ae` |
| `\d{32}` is the cover site | `make CC=gcc-16 -j8; build/pcrec -p rx --pattern '\d{32}' \| grep -o 'RX_DFA_SCAN[^;]*'` | `RX_DFA_SCAN "cover"` (edge `range`) |
| `[0-9a-f]{32}` takes D-hors | the same, `grep -c 'rx_mf1_sh\['` | `cover`, 2 reads of `rx_mf1_sh[` |
| `\d{64}`, `\w{40}` at width 32 | the same | `unanchored` (C15 `width-limit`) |
| classscan's oracle | `python3 -I docs/design/memfn/classscan/oracle_gen.py $S/cases.bin 1; gcc-16 -O2 -march=armv8-a -Idocs/design/memfn/classscan -o $S/ot docs/design/memfn/classscan/oracle_test.c && $S/ot $S/cases.bin` | 390,195 cases, 3,901,950 runs, **0 mismatches** |

### 1.2 Where today's COVER text is written

| # | what | where (command) | role for R-52 |
|---|---|---|---|
| S1 | E-find's skeleton: `for (;;) { HEAD if TEST { F = 1; break; } NEXT; }` | `grep -n "RK_FIND\]" memfn/src/window_ren.c`; writer `grep -n "^int wf_find_expr" memfn/src/window_find.c` | the frame every arm renders into |
| S2 | THE SEARCH RENDERER TABLE `ren_search[]`: B-pair, B-memchr, B-walk, **B-hors** | `grep -n "RB_HORS\]" memfn/src/window_ren.c` | **B is a new row here (B-jump)** |
| S3 | THE STREAM RENDERER TABLE `ren_stream[]`: S-restart, **S-shift** (D-hors's `C += SH[B]`), S-caller | `grep -n "RS_SHIFT\]" memfn/src/window_ren.c` | B reuses S-restart (§2.3) |
| S4 | THE CHECK RENDERER ROWS `ren_check[]` C-find: "wf_test_to less the position the search proved" | `grep -n "RC_FIND\]" memfn/src/window_ren.c` | reads `skip` (S7) |
| S5 | THE FUSED ROWS `ren_fused[]` (B-fn) | `grep -n "RF_FN\]" memfn/src/window_ren.c` | not needed by B (§2.3 says why) |
| S6 | THE SUPPORT TABLE `wf_support[]` (HORS -> SHIFT) and TABLE S (`table_s`) | `grep -n '"HORS",' memfn/src/window_ren.c` | B adds a row `JUMP -> RESTART` |
| S7 | the candidate test `wf_test_to`: every plan entry "but the lone index `w->skip`" | `grep -n "i == w->skip" memfn/src/window_test.c`; field `grep -n "int      skip;" memfn/src/window.h` | **REMODEL R0** (§6): a range, not one index |
| S8 | D-hors's pieces: head `d_hors_head`, `hors_skip`, resume `d_hors_next`, table `d_hors_define` | `grep -n "^int d_hors_head\|^int hors_skip\|^void d_hors_next\|^int d_hors_define" memfn/src/window_find.c` | arm 2 as built |
| S9 | D-hors's window and table: `hors_window` (the core of the first verify-YES span holding the stop), `hors_table` (shift capped at 255), `b_hors_prepare`, `s_shift_prepare` | `grep -n "^int hors_window\|^static void hors_table\|^void b_hors_prepare\|^void s_shift_prepare" memfn/src/window_efind.c` | B reads the same window |
| S10 | E-find's setup: `wf_find_decide` (T-FIND with the stop's facts and `hors_window`'s window, then `ren_find`) | `grep -n "^int wf_find_decide" memfn/src/window_ren.c` | B's uniform-window fact is computed here (§2.3) |
| S11 | the SPAN FORM TABLE wfS: T-vwin (finder row D-hors, 16 <= k <= 1000) and T-vscan (R7w, 24 <= k <= 64) -> V | `grep -n "s_vwin_holds\|s_vscan_holds" memfn/src/window_span.c` | under B the window is no longer a stretch of the test; T-vwin keeps only D-hors's non-uniform windows |
| S12 | V's level block (x86 w32: nibble tables, `movemask(cmpeq)`) | `grep -n "^static int vs_w32_block" memfn/src/window_vform.c`; NEON: neon_v.md §3.1, §4.2 | arm 4's block, its MASK kept |
| S13 | a position's membership spelling: `wf_member_of` (C-table: pcrec's offered table; else C-own: `kit_set_test`, the range predicate) | `grep -n "^int wf_member_of" memfn/src/window_text.c`; `grep -n "^int kit_set_test" memfn/src/generic.c` | scope item (b): a new row table here |

### 1.3 What selects D-hors against today, and the width limit

| # | what | where (command) |
|---|---|---|
| D1 | T-FIND's ONE walk, `fd_rows[]`, **D-hors FIRST**, then D1, D1c, D1w, PAIR, R7w | `grep -n '"D-hors", FD_FIND' memfn/src/finder.c` |
| D2 | D-hors's facts `hors_facts`: a stated window of >= 2 positions with `whi >= 0` (SF_HORS_WINDOW) AND the stop set's mass >= `KIT_COST_HORS_MIN` (SF_HORS_DENSE) | `grep -n "^static void hors_facts" memfn/src/finder.c` |
| D3 | `HORS_MIN` 145,822 ppm, PROVISIONAL (job 581's single winning cell, hex8; the geometric middle of the gap) | `grep -n "MF_COST(HORS_MIN" memfn/src/plan_cost.def` |
| D4 | D-hors's contract `ct_d_hors` (`core` CORED) and its deny `window-skip` | `grep -n "ct_d_hors\|\"window-skip\"" memfn/src/finder.c memfn/src/options.def` |
| D5 | C15 `width-limit`: the cover takes a site only up to the window search width | `grep -n '"C15", "width-limit"' src/gen/known.c` |
| D6 | `PCREC_DEFAULT_WINDOW_SEARCH_WIDTH` 32 ("UNMEASURED: stage 1's seam reach"); `--window-search-width=N` | `grep -n "PCREC_DEFAULT_WINDOW_SEARCH_WIDTH, 32" src/core/limits.def` |
| D7 | the stop writer, TABLE A (`wf_a_choose`) | `grep -n "TABLE A" memfn/src/window_stop.c` |
| D8 | the verify writer, TABLE C | `grep -n "Table C\|TABLE C" memfn/src/window_verify.c` |

### 1.4 Where B is a ROW, never a branch beside a chain

B is three rows, each in a table that already exists. No new `if` outside a searcher.
- **The decision**: a FIND row `D-jump` (name a placeholder) in `fd_rows[]` (D1), **first**, ahead of D-hors. Its
  facts are D-hors's window fact plus one new fact, SF_UNIFORM_WINDOW: every plan position in [wlo, whi] tests the
  SAME set. It is computed once in `wf_find_decide` (S10), as `hors_window` is, and handed in `fd_stop`. Its pick is a
  new form `FF_JUMP`. A uniform window that `D-jump` declines (denied, or out of its K range) walks on to D-hors,
  exactly as today.
- **The rendering**: a search renderer row `B-jump` in `ren_search[]` (S2), keyed (E_FIND, FF_JUMP). Its columns
  exist already: LOOP STATE (the remembered bound `g`), HEAD (bound, probe, back walk), `skip` (the proved window, R0).
- **The stream**: a support row `JUMP -> RESTART` in `wf_support[]` (S6). Table S answers ST-one, so no new stream
  bit and no fused row are needed (§2.3).
- **The membership spelling** (scope (b)): a row table `wf_memrows[]` beside its one searcher `wf_member_of` (S13;
  D204 add. 1).
- **The verify spelling** (§2.3, §7 Q-1): a row table `wf_jumprows[]` beside B-jump's head writer.
- **Arm 4**: a SIMD row of the same B-jump: its walks call a level helper through the kit-wide selector
  (`kit_selector`, as V does: S12), one call per level, no `#if` in a work function (D155).

**No contradiction of classscan's premise**: `\d{32}` IS the cover site (§1.1), and every arm is a row (above). The
STOP RULE is not met.

### 1.5 Checks and sabotage rows binding the code these rows touch (found by grep)

| binder | what it pins | command |
|---|---|---|
| `tests/memfn/renderer_rows.tsv` | the row `D-hors B-hors E-find` | `grep -n "B-hors" tests/memfn/renderer_rows.tsv` |
| `tests/memfn/rows.tsv` | `fd D-hors` witness `[0-9a-f]{8}`, control `--memfn=no-window-skip` | `grep -n "^fd\tD-hors" tests/memfn/rows.tsv` |
| `tests/memfn/purity_rows.tsv` | RB_HORS, RS_SHIFT, `support:HORS` (UNREACHED rows) | `grep -n "HORS" tests/memfn/purity_rows.tsv` |
| `tests/memfn/decider_census.tsv` | `hors_facts` `EXC:HORS_MIN` | `grep -n "hors_facts" tests/memfn/decider_census.tsv` |
| `tests/ci/measured_axes.tsv` | the `no-window-skip` axis arms (both layers) | `grep -n "no-window-skip" tests/ci/measured_axes.tsv` |
| `scripts/emit_sweep.py` IDENT_MEMFN | the identity gate's kit deny arms (`window-skip`, `window-search`) | `grep -n "IDENT_MEMFN = " scripts/emit_sweep.py` |
| G2 window family | `memfn/tests/run_g2_win.sh`, `g2/g2_win_gen.c` (D-hors's deny control), `g2/g2_win_ref.c` (the reference decision) | `grep -n "no-window-skip" memfn/tests/g2/g2_win_gen.c` |
| G2 V span | `memfn/tests/g2_vspan.py` | `grep -ln "T-vwin\|span-vector" memfn/tests/g2_vspan.py` |
| skip pins (mech arm `skippins`) | the probed/stopped position's spellings in the test | `tests/codegen/run_skip_pins.sh` |
| sabotage rows by file | window_find.c: **S3500** (hors_skip -1), **S3501** (stop_skip -1); window_efind.c: **S2992**; window_ren.c: **S2982**, **S2993**; window_span.c: 9 rows (S3530, S3531, S3532, S3518, ...); window_vform.c: 6; window_text.c: 4; finder.c: 21 (S1020, ...) | `for f in window_find.c window_efind.c window_ren.c window_span.c window_vform.c window_text.c finder.c; do echo "$f $(grep -l "memfn/src/$f" tests/mech/sabotages/*.sh \| wc -l)"; done` |
| C6 card | `memfn/tests/span_forms/cards.py` C6 patterns `c6_hex32`, `c6_dig32`, ... (V under D-hors / R7w) | `grep -n "^C6_SITE" memfn/tests/span_forms/cards.py` |

R0 moves the anchors of S3500/S3501 (`hors_skip`/`stop_skip` return lines) and the `skippins` reader. B-jump moves
the C6 card's `c6_hex32`/`c6_hexb32` cells off V (their window becomes B's). Both are listed per unit in §6.

## 2. The four arms as kit forms

Notation: the window is the plan's offsets [wlo, whi] relative to the candidate C, K = whi - wlo + 1, all positions
testing one set X. The site's other positions (outside the window) are "the rest". The rest's test is C-find's, less
the proved positions (R0). N is the subject length; the hoisted bound is `C + chi < N` (chi >= whi); wf_raise put
C + every core offset at or past max(F, 0) before the loop.

### 2.1 Arm 1: today's emitted COVER

- **Text** (rendered, `\d{32}`): `for (;;) { while (C < N && !IN(S[C])) C++; if (!(C + 31 < N)) break; if (vs0(S, C))
  { F = 1; break; } C++; }`. The stop's find is B-walk (row R7w): a byte loop to the next member. The verify is the
  window's V stretch (T-vscan) or inline. On failure C + 1.
- **Admission**: every cover site no earlier T-FIND row takes. **Deny**: none of its own; it is what arms 2-4's
  denies fall back to. **D149**: its constants are the span forms' (WF_SPAN_HEAD; T-vwin/T-vscan bounds, block_span.md).
- **Proofs**: classscan.md §3.1 "A".

### 2.2 Arm 2: D-hors (built)

- **Text** (`[0-9a-f]{32}`): `for (;;) { if (!(C + 31 < N)) break; B = S[C + 31]; if (!IN(B)) { C += SH[B]; continue;
  } if (vs0(S, C)) { F = 1; break; } C += SH[B]; }` plus `static const unsigned char SH[256]`.
- **Admission**: D2 (a stated window of >= 2 positions, whi >= 0, mass >= HORS_MIN). **Deny**: `window-skip`.
  **D149**: HORS_MIN PROVISIONAL (D3); the shift cap 255 DERIVED (uint8_t).
- **Proofs**: the shift table's invariant (`hors_table`'s comment); reads `S[C + whi]` inside the hoisted bound.
- **Hit-dense loss**: §3.1.

### 2.3 Arm 3: B, the scalar jump (classscan.md's B; the SIMD-OFF layer)

**The algorithm** (classscan.md §2, unchanged). Probe `S[C + whi]`. On a miss, C += K (the window cannot hold any
candidate covering that byte). On a hit, walk BACK from C + whi - 1 to the last miss q in the window, never below
lo = max(C + wlo, g), REMEMBERING that [q+1, C + whi] are members (`g` = old C + whi + 1). If the walk reaches lo,
the window is proved; test the rest. Otherwise set C = q + 1 - wlo (resume past the RIGHTMOST failure).

**How B differs from D-hors** (classscan §2, §5, re-read here with counts, §3.1):
1. the miss shift is the constant K, not the load `SH[B]`. The next probe's address `C + K` is known before the
   probe's load returns, so probes overlap under prediction. D-hors's next address depends on a load fed by a load
   (the dependent `sh[]` load): classscan measured about 11 cycles a probe against B's about 2;
2. the verify runs back to front, not front to back;
3. after a failed verify B resumes past the rightmost failure (a jump of up to K-1), where D-hors steps `SH[member]`
   = 1;
4. B remembers the verified suffix; D-hors re-reads it.

**Text shape** (the B-jump row's columns; E-find's skeleton S1 unchanged):
- LOOP STATE: `size_t G = C;` (remembered bound, absolute).
- HEAD: `if (!(BOUND)) break; if (!IN(S[C + whi])) { C += K; G = C + wlo; continue; }` then the BACK WALK. It is
  spelled by the verify-spelling row `wf_jumprows[]` (below). Its failure exit is `{ G = C + whi + 1; C = q + 1 - wlo;
  continue; }`.
- TEST: C-find's `wf_test_to`, less the proved window (R0); `1` where the window is the whole site.
- NEXT: S-restart, `C + 1`. Sound with G kept: [C+1, old C + whi] were proved members.

**Why not a fused row**: a fused row renders the whole triple (B-fn's case: another function's text). B's three
pieces are the frame's own pieces with new column values; the only interface gap is `skip` (R0). Table S answers
ST-one with the support row `JUMP -> RESTART`, so no new stream bit exists to refuse.

**The verify spelling** (a declared table `wf_jumprows[]`, D149: its default is a MEASURED row, §4.2 L0). Rows
measured directionally (§8.3):
- `J-loop`: the owner's B exactly, a `while (q > lo && IN(S[q - 1])) q--;` loop with remember;
- `J-rev`: an unrolled reverse chain `if (!IN(S[C + whi - 1])) {...} if (!IN(S[C + whi - 2])) {...}`, no remember (a
  constant text; job 711's REVMEM = REV in counts);
- `J-front`: an unrolled FRONT chain from C + wlo, resuming past the FIRST failure (`C += i + 1`). This is job 711's
  FJUMP: sound by the exclusion lemma, since every candidate in [C, C + i] covers the failing byte.
The two unrolled rows use the span forms' head rule: at most H positions inline (WF_SPAN_HEAD), then `J-loop`. The
first row is the deny (forces `J-loop`, the owner's spelling). **Recommendation** (directional, §8.3): `J-front` as
the default. It is the minimax spelling: its worst cell is 1.24x A, against 2.3x for `J-loop`. Final pick: L0 (§7 Q-1).

**Admission** (the `D-jump` row's facts, first match in `fd_rows[]`):
- SF_HORS_WINDOW (D2's window fact: >= 2 positions, whi >= 0) AND SF_UNIFORM_WINDOW (S10) AND the set is neither
  empty nor full;
- K >= JUMP_K_MIN = 16: `UNMEASURED DEFAULT:` classscan's smallest cell (K 16); below it nothing is measured;
- **scope by the regime question (§3.3, §7 Q-2)**: rev 1 admits B where D-hors fires today (SF_HORS_DENSE, mass >=
  HORS_MIN). There it wins every measured regime directionally (§8.3, `[0-9a-f]{32}`). At rare classes (`\d`) the
  directional data shows a pass-regime LOSS (§3.3), so they stay arm 1 until L0 and the owner's K-1 ruling;
- no upper bound on K: B reads no table, so D-hors's 255 cap does not apply. `JUMP_K_MAX` none, DERIVED.

**Deny**: `--memfn=no-<TBD-jump>` (placeholder; main names it by behaviour, D174), DENY, MF_B_ANY, SCALAR layer.
Denied, a uniform window walks on to D-hors, so today's bytes are the deny arm.

**Leftmost and no-over-read proof** (classscan.md §3.1 "B", with the window at offsets):
- (I) no candidate in [C0, C) has all of its window and rest good;
- (G) [C + wlo, G) are members.
- A miss at m = C + whi excludes every candidate C' with C' + wlo <= m <= C' + whi, which is every C' in [C, C + K - 1]:
  C += K keeps (I).
- A back-walk failure at q (S[q] a miss, C + wlo <= q < C + whi) excludes every C' in [C, q - wlo]: each such C' has
  C' + wlo <= q and C' + whi >= C + whi > q. So C = q + 1 - wlo keeps (I), and G = old C + whi + 1 <= new C + whi
  keeps (G) inside the new window.
- A rest-test failure excludes C only (C + 1, as today).
- Reads: S[C + whi] under the hoisted bound (C + chi < N, chi >= whi). The back walk reads S[q] for q >= lo >=
  C + wlo, which wf_raise placed at or past max(F, 0). So no read lies outside [max(F, 0), N).
- Termination: C strictly grows on every `continue`.

**D149 labels**: the miss shift K DERIVED (the lemma); the failure resume DERIVED; JUMP_K_MIN `UNMEASURED DEFAULT:`;
the verify-spelling default MEASURED at L0 (directional now); the inline head H inherited from WF_SPAN_HEAD (its own
label); the membership spelling's range-count rule MEASURED directionally (§3.2), Linux at L0.

### 2.4 Arm 4: B + SIMD verify in BOTH directions (the SIMD layer, off by default, D147)

**R-4 (the owner: "The last verify part is just that test").** Arm 4 COMPOSES B's jump with the EXISTING V form: x86 V
(block_span.md) and NEON V (neon_v.md rev 2.2). It builds no second SIMD class-span test. The forward confirm IS V's
stretch test over [e + 1, r + K). The ONLY new SIMD piece is the backward step's reduction to the LAST failing lane.

**The algorithm** (`class_jump/cj.h` `cs_B4h`, NEON; `cj_avx2.h`, AVX2). B's probe and miss jump are unchanged. On a
probe hit:
1. **scalar head**: B's own back walk for at most JUMP_HEAD bytes (§2.5 derives it). A miss there resumes as B;
2. **BACK step by blocks** (the one new piece): the rest of [lo, e) by blocks of W ending at the walk's position, the
   last block clamped to start at the window's first byte. Each block is V's block test, reduced to its LAST failing
   lane x instead of V's all-lanes answer. No miss means the window is proved;
3. **FORWARD confirm = V** (on a back failure at x): r = x + 1 is the next candidate start, and [r, e] are known members.
   If r > last, the search returns no-match. Otherwise V's stretch test runs over [e + 1, r + K), its last block clamped
   to END at r + K (V's own clamp, block_span.md). A pass proves r. On a failure, the resume has two rows:
   - `F-v`, V unchanged (bool): resume at r + 1 with G = e + 1. This is sound because B's resume is past a failure the
     window covers;
   - `F-lane`, the same block reduced by the back step's lane output (the HIGHEST failing lane m of the first failing
     block): resume at m + 1 - wlo. Any miss m in [e + 1, r + K) excludes every start in [r, m], and the oracle mutant
     "lowest lane" is sound too (§5.2). The study timed `F-lane` (cj.h). `F-v` is UNMEASURED: card CJV times both, and
     `F-v` is the default until it loses (it is V unchanged).

**Does V's interface already yield the lane? No. It needs ONE added output, and it lives with V's level table (D204).**
V's block reduction is all-lanes: NEON `vminvq_u8(ok) == 255` (neon_v §3.2, `LC_MINV`), x86 `movemask(cmpeq(bm & bit,
0)) == 0` (window_vform.c `vs_w32_block`). Neither keeps a lane index. The added output is the block's FAIL MASK, with
the lane by count-leading-zeros:
- **x86 (W 32 and 16): no new spelling cell.** V already computes the mask `movemask(cmpeq(..))` and compares it with 0.
  The lane output is the same expression kept as an `unsigned`, then the writer's plain C `31 - __builtin_clz(m)` (a
  16-lane mask is the same form). Cells read: `LC_MOVEMASK`, `LC_CMPEQ`, `LC_AND`, `LC_SETZERO`, all in neon_v §4.3's
  x86 rows.
- **arm64: four new cells in the NEON row of levels_c.def** (neon_v §4.3, N1's table; not yet built). They spell the
  narrowing `shrn` reduction (neon_v §3.2 measured it EQUAL to `vminvq_u8` for the all-lanes test):
  - `LC_RE16` `vreinterpretq_u16_u8`;
  - `LC_SHRN` `vshrn_n_u16` (shift 4: one nibble per lane);
  - `LC_RE64` `vreinterpret_u64_u8`;
  - `LC_GET64` `vget_lane_u64`.
  The lane is the writer's plain C `(63 - __builtin_clzll(~w)) >> 2` over the narrowed OK word w. The study spells the
  complement on the vector (classscan.h `cs_failmask`: `vmvnq_u8`, a fifth cell `LC_NOT`). The scalar `~w` needs no
  cell: the build picks one form and its G2-JV cell checks it.
- **Where it lives**: the V level table's writer in window_vform.c (`vs_tbl_b` after N1, `vs_w32_block` today) gains ONE
  output kind. This is a declared column of the V level table, `reduce` ∈ {ALL, LAST}: V's rows read ALL, B-jump's back
  step reads LAST, and the writer renders the reduction by that column, never by a branch on the caller. levels_c.def
  gains the four arm64 cells. No other file spells a vector op (neon_v §4.3's G-4 (b) grep stays 0).
- **Dependency**: the NEON half of U3 lands after R-48's N1 (levels_c.def exists). The x86 half needs only today's
  `vs_w32_block`.

**Text shape**: B-jump's HEAD with its two walks as CALLS through the kit-wide selector (`kit_selector`):
- `<p>_mf<h>_jb<j>` is the back step; its `__body` is arm 3's scalar walk, so SIMD-off bytes are arm 3's;
- the forward confirm is V's own `<p>_mf<h>_vs<j>` selector for the stretch [e + 1, r + K), not a new function.
The level comes from the art's target facts (U2; no CPU `#if`, D155): x86 `w32` (block 32; the 16-byte SSSE3 block for
16 <= K < 32, as V), arm64 the R-48 NEON level (block 16). `MEMFN_FORMS` gains `<jump-vector>@<level>` (placeholder).

**Admission**: arm 3's row admitted AND a target admitting a level AND K >= JUMP_V_K_MIN. JUMP_V_K_MIN is DERIVED
(§2.5): the owner's "half L at least N", with N = F / c_s. It never falls below the level's block (16 or 32; a SAFETY
precondition, as `vs_w32_block`'s refusal). **Consequence**: the Mac's derived value is 40, and C15 caps the cover at
K <= 32 (§1.3 D5, D6). So at today's width arm 4 admits NO cover site, and U3 waits on main's width (Q-4, Q-7).
**Deny**: `--memfn=no-<TBD-jump-vector>` (placeholder; DENY, SIMD layer, inert at `-fno-memfn-simd`).

**Proof** (`cj.h`'s header, exercised by the oracle and arm 4's 14 mutants, §5.2):
- BACK reads [bs, bs + W) with p <= bs and bs + W <= hi <= e + 1 = p + K (K >= W): inside the window. Lanes >= hi - bs
  were read good, and lanes below lo - bs lie in [p, lo), members by (G). So the highest failing lane is the rightmost
  miss in [lo, e).
- FORWARD: `r <= last` is checked first, so end = r + K <= n. Every block lies inside [e + 1, end), or is the clamped
  [end - W, end) with end - W >= r (K >= W). So every read is in [r, n).
- Lanes of the clamped block below f lie in [r, f): known members. So a failing lane is a miss in [f, end), and any
  miss m there excludes [r, m]. `F-v`'s r + 1 is the m = r case.
- The mutant without the `r > last` guard FAULTS on the guard page (§5.2).

**D149 labels**: the block width W DERIVED (the level's); JUMP_HEAD and JUMP_V_K_MIN DERIVED from measured per-box
constants (§2.5); the lane choices DERIVED (the proof); the forward-resume row default `F-v` CHOSEN (V unchanged;
`F-lane` measured, `F-v` UNMEASURED).

**The owner's question** (R-1: "is there simd value in either scanning back or the subsequent verification of the
span?"), answered directionally (§8.4): **yes, in the BACK step, where windows PASS**.
- At `solid`, a SIMD back step alone is 0.23-0.52x B (K 20-64); adding the forward confirm reaches 0.21-0.35x.
- The forward confirm ALONE never pays: 1.0-1.5x B, except failure-dense hit-dense (0.52-0.83x).
- **Not where windows FAIL**: on miss text a block costs more than the 1-2 byte scalar walk it replaces, so arm 4
  needs the scalar head (§2.5).

### 2.5 The backward step's SIMD-vs-scalar cut-over, DERIVED (R-5)

The owner (R-5, verbatim): "there is probably a length for which the reverse is worth simd. For a length L, it will jump
forward and probably hit no more on average than half way through the L. Therefore, if half L isn't at least some N, it
isn't worth it." Main's ruling: the cut-over is DERIVED from the per-byte scalar cost, the block cost and the expected
backward distance, never a hand-picked N. Main's reading to test: about L/2 where hits come from real runs; about
geometric in the class density where a lone class byte is hit.

**The backward distance, measured** (`class_jump/count.c`, B's walk per probe hit; d = the bytes the walk reads, the
miss included; box-independent; `count_run.txt`):

| regime (cell) | mean d | P(d <= 1) | P(d <= 2) | P(d <= 4) | P(d > 16) | shape |
|---|---|---|---|---|---|---|
| rand `\d{32}` / `\d{64}` | 1.05 / 1.03 | 0.954 / 0.973 | 1.000 | 1.000 | 0 | geometric, 1/(1 - p), p = 10/256 |
| eng `\d{32}` | 1.05 | 0.949 | 0.999 | 1.000 | 0 | geometric |
| rand `\w{40}` | 1.32 | 0.756 | 0.945 | 0.998 | 0 | geometric, 1/(1 - 0.25) = 1.33 |
| eng `\w{40}` | 4.22 | 0.239 | 0.420 | 0.661 | 0.014 | words: short real runs |
| dlog `\d{32}` / `\w{40}` | 2.00 / 3.55 | 0.401 / 0.177 | 0.699 / 0.364 | 1.000 / 0.690 | 0 | short real runs (1-4 digits) |
| hitdense `\d{32}` / `\d{64}` / `\d{1000}` | 16.0 / 31.95 / 500.2 | 0.063 / 0.029 / 0.001 | | | 0.486 / 0.741 / 0.984 | **L/2** (runs K..2K) |
| exactk `\d{32}` | 15.5 | 0.500 | 0.500 | 0.500 | 0.500 | bimodal: d = 1 or a proved K - 1 |
| solid `\d{32}` | 31.0 | 0 | 0 | 0 | 1.000 | every walk proved, d = K - 1 |

**Main's reading holds on both counts.** With runs, d is about L/2 (16.0 at K 32, 31.95 at K 64, 500 at K 1000). With
lone class bytes, d is geometric with mean 1/(1 - p): 1.03-1.07 for `\d`, 1.32 for `\w`.

**The cost constants, measured** (Mac, directional; exact hit counts from `count_run.txt`'s histograms; L0 re-derives
every one on Zen 4 from the same arms, `b` and `b4`, which the Linux job builds):
- c_s, the scalar walk per byte: **0.455 ns**. Source: `solid` `\d{1000}`, B at 0.4546 ns/B, 1,048 walks of 999 bytes;
- c_b, one SIMD block in a predictable walk: **0.79 ns**. Source: B4 at 0.0492 ns/B in the same cell, 62.4 blocks per
  walk; so c_b / c_s = 1.7;
- F, the fixed cost of ENTERING the SIMD step on an unpredictable short walk: **6.6-8.9 ns** (B4 - B per hit, head 0)
  and 9.3-10.8 ns (B4b - B), in rand and eng at `\d{32}` and `\d{64}`. It is a mispredicted exit plus the next probe's
  address waiting on the lane reduction (load -> table -> narrow -> clz). In `solid` it does not appear: 2 blocks per
  hit cost 4.7 ns against B's 12.8.

**The derived cut-over.** For a walk of d bytes, the SIMD step pays iff c_s · d > c_b · ceil(d / W) + F_r. F_r is about
0 where the walk's outcome is predictable (long passing runs) and about F where it is not. Its compile-time projection:
- **N = ceil(F / c_s) = 15-20 bytes** (B4's fit; 21-24 by B4b's): a walk must be about this long before the SIMD step
  pays in a variable regime. With the owner's "hit no more than half way", **JUMP_V_K_MIN = 2N = 40** (Mac, from B4's
  largest F; the fits span 30-48). L0 replaces the constants with Zen 4's.
- **JUMP_HEAD**: the derived break-even for predictable walks is ceil(c_b / c_s) = 2. For variable walks it is N.
  These differ, so the head is a regime trade.

**The test of the derivation** (`class_jump/out/heads_g16_{1,2}.txt`, heads 2, 4, 8 and 22 (N by B4b's fit), ratio to B or BT, round
2; spread median 0.12 %, max 8 %):

| cell | head | rand | eng | dlog | hitdense | exactk | solid |
|---|---|---|---|---|---|---|---|
| `\d{32}` | 2 / 4 / 22 | 0.99 / 0.99 / 1.00 | 1.00 / 1.00 / 1.00 | 1.08 / 1.01 / 1.00 | 0.76 / 0.82 / 0.94 | 0.83 / 0.90 / **1.33** | 0.49 / 0.54 / 0.83 |
| `\d{64}` | 2 / 4 / 22 | 1.01 / 1.02 / 1.02 | 0.99 / 0.99 / 0.99 | **1.16** / 1.01 / 1.02 | 0.52 / 0.56 / 0.72 | 0.50 / 0.51 / 0.79 | 0.29 / 0.31 / 0.51 |
| `\d{1000}` | 2 / 4 / 22 | 1.00 / 1.00 / 1.00 | 1.00 / 1.00 / 1.00 | **1.36** / 1.07 / 1.07 | 0.14 / 0.15 / 0.16 | 0.14 / 0.13 / 0.16 | 0.11 / 0.11 / 0.12 |
| `[0-9a-f]{32}` | 2 / 4 / 22 | 0.93 / 0.92 / 0.93 | 1.08 / 1.07 / 1.09 | 1.05 / 1.06 / 1.07 | 0.77 / 0.81 / 0.93 | 0.93 / 1.04 / **1.28** | 0.49 / 0.54 / 0.83 |
| `\w{40}` | 2 / 4 / 22 | **1.40 / 1.31 / 1.34** | 0.90 / 0.92 / 1.03 | 0.90 / 0.95 / 1.03 | 0.79 / 0.79 / 0.89 | 0.81 / 0.86 / 1.12 | 0.45 / 0.49 / 0.82 |

Reading:
1. **A head of about N (22) does what the derivation says.** It ties B on every miss cell (0.99-1.07), but at K <= 40 it gives
   up the pass gains (exactk 1.12-1.33, a LOSS). At K 64 it keeps them (0.51-0.79), and at K 1000 all of them. That is
   the owner's rule: the gain needs L/2 well past N.
2. **No single compile-time head holds every regime (K-1).** A short head wins the pass regimes but loses `dlog` at
   large K (head 2: 1.16, 1.36): real short runs of 3-4 bytes enter the SIMD step below N. A long head reverses that.
3. **The regime split**:
   - miss-dominated (rand, eng at `\d`, nearmiss): any head >= 2 ties B;
   - short real runs (dlog, eng at `\w`): head >= 4, since dlog's `\d` walks are at most 4 (P(d <= 4) = 1.000);
   - pass-dominated and failure-dense (solid, exactk, hitdense): the shortest head, and K >= 2N.
   The minimax over the sweep is **head 4**. Its worst cells are 1.07 (`\d{1000}` dlog, `[0-9a-f]{32}` eng) and
   exactk 1.04 at `[0-9a-f]{32}`, plus `\w{40}` rand.
4. **`\w{40}` rand loses 1.30-1.40 at EVERY head, 22 included**, so the back step is not the cause: with head 22 almost
   no walk reaches it. It is a code-shape cost of the arm-4 function on the probe path (open: Q-7; L0 reads Zen 4).
5. **Rev 1's admission therefore reads**: JUMP_V_K_MIN = 2 · ceil(F / c_s) (Mac: 40; DERIVED per box at L0 from B4's
   fit) and JUMP_HEAD = 4 (MEASURED minimax; the derived bounds are 2 for predictable walks and N for variable ones,
   and the card CJV reads the trade per regime). Under K-1, arm 4 at K >= 40 carries the stated residual: dlog 1.01-1.07
   at head 4, inside the card's FLOOR_MIN 0.15, so not a LOSS. Rev 1 does not admit `\w{40}` rand's 1.31, and it does
   not arise at a rev-1 site (§3.4: K 40 is past width 32). That is the bar CJV must clear on Zen 4.

### 2.6 Arm 4's three compositions: back-first, forward-first, jump-back-full-width (R-6, R-7)

The owner (R-6, verbatim): "There are different approaches to the B plus simd. One could also scan forward (simd?) looking
for the end then jump back the fixed width and block test. If the block was variable min/max then scanning backwards to
the front might be better. Or, you could jump back full width and scan forwards for the start which also allows constant
forward scans but involves more bookkeeping as you might jump a gap." The kit manager: design and MEASURE all three on
the same cells; a rule chooses only if no single one wins every regime (K-1). Main (R-7): each composes V and states its
cut-over; the run-END question is NOTED with a trigger, not designed here.

**The three, as built for measurement** (`class_jump/cj_comp.h`, width-generic, NEON W 16 and AVX2 W 32). All three
share B's probe and the scalar head (§2.5); they differ after a probe hit at e = p + K - 1 whose head passed (q = e -
head):
- **4a BACK-FIRST** (`cs_C4a`, §2.4's arm 4): the rightmost miss x in [lo, q) by blocks DOWN (the LAST-lane output,
  R-4). None: p matches. Else r = x + 1 and V's forward confirm of [e + 1, r + K).
- **4b FORWARD-FIRST** (`cs_C4b`): the run's END z = the FIRST miss in [e + 1, fend) by blocks UP (a FIRST-lane
  reduction: x86 `ctz` of V's mask; arm64 the same four `shrn` cells, `ctzll >> 2`).
  - Found: block-test the K window ending at z, [z - K, z), below the known [q, z). A miss x there fails EVERY start in
    [p, z]: t <= z - K <= x and t + K - 1 >= e > x, or t covers s[z]. So p = z + 1. A pass still needs the leftmost
    start: the rightmost miss in [lo, z - K), a bounded back walk; the match is past it (p if none).
  - Not found (the run reaches past the cap): 4a's back step, and then r matches with NO forward confirm, because [e +
    1, fend) is already known.
  - **The cap**, DERIVED: fend = q + K bytes is the minimum (the no-end branch needs r + K <= fend with r <= q). Built
    at e + 1 + K. Oracle mutants: a cap of K - 1 and K - 2 past the probe SURVIVE at head 2 (EQUIVALENT: q <= e - 2),
    and K - 2 is KILLED at head 0 (3,604 mismatches). On `solid` text the run end is unbounded, so the cap is always
    reached.
- **4c JUMP-BACK-FULL-WIDTH** (`cs_C4c`): [lo, q) by blocks UP, every block read. The gap bookkeeping keeps the LAST
  miss: a later block's miss replaces an earlier one, and the tail block is clamped to end at q. Loads are ascending
  only, and no block's exit depends on its mask. None: p matches. Else r = x + 1 and V's forward confirm, as 4a.

**Correctness**: classscan's python3-`re` oracle, both guard layouts.
- NEON, at heads 0, 1, 2, 4, 7: 8 versions, 6,243,120 runs, 0 mismatches (`oracle_run.txt`).
- AVX2 under Rosetta, at heads 0, 2, 4: 3 more, 5,462,730 runs, 0 mismatches (`oracle_x86_run.txt`).
- 11 new mutants (each read in `oracle_run.txt`):
  - 8 killed: the resume z + 2, the window from z - K + 1, the below-window miss read as a fail, the uncleared
    tail lanes (a FAULT), the first lane read high, the keep-first bookkeeping, the missing tail, the tail below p;
  - the cap mutants as stated above.
- Every timed binary against its cases: `artcheck_comp.txt` (42) and `artcheck_dtab.txt` (16), all 0.

**The work each does** (`class_jump/cjcount.c`, box-independent, W 16; blocks per KiB of subject; `cjcount_run.txt`):

| cell | head | rand | eng | dlog | hitdense | exactk | solid |
|---|---|---|---|---|---|---|---|
| `\d{32}` 4a / 4b / 4c | 0 | 2.4 / 2.4 / 3.6 | 3.3 / 3.6 / 4.9 | 20.9 / 24.2 / 31.3 | 62.7 / 75.4 / 72.7 | 93.1 (all) | 64 / **128** / 64 |
| `\d{1000}` | 0 | 0.1 / 0.1 / **2.8** | 0.1 / 0.1 / **3.5** | 0.7 / 0.8 / **23.7** | 43.7 / 58.6 / 64.7 | 65.4 (all) | 64.5 / **128.9** / 64.5 |
| `\d{32}`, `\d{64}`, `\d{1000}` | 4 | 0 (all) | 0 (all) | 0 (all) | as head 0 | as head 0 | as head 0 |
| `\w{40}` | 4 | 0 / 0 / 0.1 | 12.8 / 13.6 / **24.3** | 12.9 / 13.6 / **24.1** | 54.8 / 75.1 / 74.4 | 99.9 (all) | 76.8 / **153.6** / 76.8 |
| `\w{1000}` (count only) | 4 | - | 0.5 / 0.5 / **16.4** | 0.5 / 0.5 / **16.6** | - | - | - |

**Timed** (Mac, MAC DIRECTIONAL; `out/comp_g16_{1,2}.txt`, round 2, spread median 0.12 %; ratio to B, or to BT at
`[0-9a-f]{32}` and `\w{40}`; head 4, the rev-1 head):

| cell | 4a / 4b / 4c: rand | eng | dlog | hitdense | nearmiss | exactk | solid |
|---|---|---|---|---|---|---|---|
| `\d{32}` | 0.95 / 0.94 / 0.96 | 0.92 / 0.89 / 0.95 | 0.99 / 0.95 / 0.95 | 0.81 / 1.04 / **0.79** | 1.04 / 1.00 / 1.04 | 0.91 / 0.86 / **0.74** | 0.54 / 0.79 / **0.46** |
| `\d{64}` | 0.97 / 0.95 / 1.00 | 0.76 / 0.73 / 0.78 | 0.89 / **0.79** / 0.82 | 0.55 / 0.71 / **0.52** | 1.00 (all) | 0.51 / 0.49 / **0.37** | 0.31 / 0.50 / **0.30** |
| `\d{1000}` | 1.00 (all) | 1.00 / 0.83 / 1.00 | 1.07 (all) | **0.14** / 0.19 / 0.18 | 1.20 / 1.00 / 1.20 | 0.13 / 0.14 / **0.11** | **0.11** / 0.22 / **0.11** |
| `[0-9a-f]{32}` | 0.82 / 0.86 / 0.86 | 1.08 / 1.07 / 1.09 | 1.03 / 1.03 / 1.02 | 0.81 / 1.05 / **0.79** | 1.00 (all) | 0.94 / 0.98 / **0.82** | 0.54 / 0.77 / **0.46** |
| `\w{40}` | 1.16 / **1.04** / 1.19 | 0.92 / 0.90 / 0.96 | 0.97 / 0.99 / 1.01 | 0.77 / 1.00 / **0.75** | 0.92 / 1.07 / 0.92 | 0.87 / 0.87 / **0.70** | 0.49 / 0.71 / **0.47** |

At head 0 (`out/comp_g16_2.txt`), 4c pays its full-width read on every lone hit: 6.2x / 7.3x / 18.3x B at `\d{1000}`
rand / eng / dlog.

**Which wins where, and why:**
1. **4c wins the pass-dominated and failure-dense regimes** (exactk 0.37-0.82, solid 0.30-0.47, hitdense 0.52-0.79
   at head 4). It reads the same blocks as 4a in exactk (93.1 / KiB, `\d{32}`), yet is 13-27 % faster. Its blocks are
   ascending and independent: no block's exit branches on its mask, so the loads pipeline and no exit mispredicts. 4a's
   down walk exits on the first failing block, a data-dependent branch per walk.
2. **4c loses wherever a hit passes the head but the run is far shorter than K**. It reads [lo, q) in full: K / W blocks
   per such hit, where 4a reads one. The counts show it at `\w{40}` eng and dlog (24 vs 13 blocks / KiB) and at
   `\w{1000}` English text (16.4 vs 0.5: 33x; that cell is not timed, and its card cell is owed, §4.3).
3. **4b never wins a regime by a margin** (its best, `\d{64}` dlog 0.79 against 4a's 0.89, is an 11 % margin; the batch's largest round-to-round spread was 22 %)
   and loses every pass regime (solid 0.50-0.79 vs 4c's 0.30-0.47). It reaches its cap on every passing run, so it
   reads twice the blocks of the others (128 vs 64 / KiB at `solid`). **Its "resume past the end" is not a gain over
   4a.** When the window ending at z fails, 4a's forward confirm with the lane output (`F-lane`, §2.4) also fails at z or
   beyond and resumes at least as far. 4b's distinctive value is only knowing z itself (below).
4. **The derived composition rule** (am. 2's form, K-1 holds by regime split): with the scalar head in place, 4c costs
   (K / W) · c_b per hit that passes the head, against the fixed F that 4a's exit spends. So **4c iff K < W · F / c_b**:
   Mac 16 · 8.9 / 0.79 ≈ 180, and on AVX2 W 32 doubles it, with L0's constants. Otherwise 4a. 4b is not selected, so it is
   FILED, not built (D77). Trigger: a site with a {min, max} run whose contract can carry the END (below). The rule reads only K and the
   level, so it is a compile-time row in B-jump's SIMD table (`wf_jumprows[]`'s SIMD column), never a branch.

**When knowing the run END pays (the owner's {min, max} case), and whose question it is.** For R-52's fixed-K window,
the match is [r, r + K); the run's end changes no answer and saves no work, as measured. For a VARIABLE run X{min, max}
(greedy), the match END is the run's end capped at max. A forward-first scan that found z could hand the matcher its
end, so the matcher would not re-scan the run. Whether a cover site's contract can carry an END (a match end beside the
start) is a **pcrec question**, not the kit's: the site contract, `match_api.md`'s search entry, and the engine that
re-scans. **Trigger** (R-7): the matcher's re-scan of a run measured as a cost on a REAL cell. Not designed here; it is
the follow-up hand-off value.

## 3. Scope items (R-2)

### 3.1 (a) D-hors's 1.05-1.24x loss at every hit-dense cell: EXPLAINED, and the fix is arm 3

**Counts** (`class_jump/count.c`, box-independent; classscan's `hitdense`: runs of K..2K members, one space after
each, find-all; per KiB of subject; output `class_jump/count_run.txt`):

| cell | version | byte loads | probes | verify bytes | failed verifies | advance per failure | dependent `sh[]` loads |
|---|---|---|---|---|---|---|---|
| `\d{16}` | A | 2,653.5 | 331.5 | 2,281.0 | 288.1 | 1.00 | 0 |
| | B0 (D-hors) | 2,629.2 | 337.4 | 2,291.8 | 291.6 | 1.00 | 293.9 |
| | B | 735.9 | 84.4 | 651.5 | 38.6 | 7.55 | 0 |
| `\d{32}` | A | 4,486.7 | 335.4 | 4,130.4 | 313.8 | 1.00 | 0 |
| | B0 | 4,421.9 | 334.1 | 4,087.8 | 311.9 | 1.00 | 312.6 |
| | B | 710.1 | 42.5 | 667.7 | 20.2 | 15.44 | 0 |
| `\d{64}` | A | 8,143.7 | 339.7 | 7,793.5 | 329.0 | 1.00 | 0 |
| | B0 | 8,156.7 | 340.6 | 7,816.1 | 329.8 | 1.00 | 329.9 |
| | B | 695.0 | 21.2 | 673.7 | 10.4 | 31.73 | 0 |
| `\w{40}` | A | 5,377.4 | 335.9 | 5,024.7 | 318.7 | 1.00 | 0 |
| | B0 | 5,363.0 | 336.8 | 5,026.2 | 319.2 | 1.00 | 319.6 |

**The explanation.** At hit-dense, D-hors's probe almost always lands on a member. It then does A's work exactly
(byte loads within 1.5 %, verify bytes within 1 %, failed verifies within 1.3 %, the same one-byte advance) PLUS one
dependent `sh[member]` load per failed verify. The probe saves nothing, because a member probe shifts 1. The asm
(`classscan/out/b0t_d32.rx__search.s`) shows the cost. Every failed-verify exit branches to one block, `L5: ldrb w4,
[x6, w5, sxtw]; add x2, x2, x4; add x4, x2, 31; cmp; bcc L3`. The next probe's address waits on that table load,
which waits on the probe's byte. A's next candidate is `c + 1`, no load. The loss tracks 1 / (verify length): the
measured B0/A is 1.24 at K 16 (7.9 verify bytes per failure), 1.15 at K 32 (13.2) and 1.06 at K 64 (23.7). That is a
fixed per-failure overhead over a verify that grows with K.

**The fix: arm 3 takes D-hors's uniform windows.** B's resume past the rightmost failure cuts failed verifies 8-32x
and byte loads 4-12x. Measured directionally (§8.3) at `[0-9a-f]{32}`, where D-hors IS today's default, B with the
table spelling beats D-hors in every regime: `hitdense` BT 0.12x, BFT 0.09x; `exactk` BFT 0.45x; `solid` BFT 0.56x;
`random` BUT 0.17x. **That claim depends on the TABLE spelling, and both are MAC DIRECTIONAL (R-8).** With pcrec's
range predicate, B LOSES `solid` (1.37x D-hors) and `exactk` (1.10x), and `J-front` loses `solid` (1.10x;
`out/unroll_g16_2.txt`). So D-jump's admission at a target needs that target's membership column (§3.2) to read table
at the site's range count, or a card CJ reading with the range spelling (U2's gate, §6). A narrowing of D-hors itself to its non-uniform windows follows by construction (D-jump is first).
No fix is proposed for D-hors at non-uniform windows. There "past the failure" is not sound in general (another
offset's set may hold the failing byte), and no measured non-uniform cell exists. That residual is left, with the
trigger "a measured non-uniform cover cell where D-hors fires" (§7 Q-5). D176 Q2's priced Horspool method is the
place it would be re-priced.

### 3.2 (b) the `\w{40}` hit-dense loss of B to the DFA run counter: the class-table fix, as a per-TARGET row (R-8)

**R-8 (the owner, verbatim): "For the table lookups vs range: make sure you note that's Mac measurements because that
kind of detail might not hold on i86".** Every number in this section is **MAC DIRECTIONAL (M1 Max, gcc-16 16.2; Apple
clang where named)**. The spelling stays an OPEN choice until Zen 4 measures it (L0 carries the cells, §4.2). The design
treats it as a measured choice that MAY differ per ISA or per box, never as a fact carried across architectures.

**Measured, MAC DIRECTIONAL** (§8.3; `\w{40}` at width 4095; DFLT the run counter, `rx_forward_scan1[]`):
- `hitdense`: B with pcrec's range predicate 2.30 ns/B vs DFLT 0.62, 3.7x SLOWER (classscan F-2 reproduced);
- B with a 256-byte table (BT) 0.41; BFT 0.33; BUT 0.33: all faster than DFLT;
- `exactk` and `solid` (pass-dominated): B-range 3.26 / 3.38 vs DFLT 0.51 / 0.52, 6.5x SLOWER; BT 0.41 / 0.38,
  BFT 0.24 / 0.24.
- On the Mac, then, the table is required at a 4-range class.

**At one range (`\d`), MAC DIRECTIONAL** (`out/dtab_g16_{1,2}.txt`; table / range, the same arm; round 2, spread
median 0.16 %):

| cell | arm | rand | eng | dlog | hitdense | nearmiss | exactk | solid |
|---|---|---|---|---|---|---|---|---|
| `\d{32}` | B / BF | 0.98 / 0.99 | 1.01 / 0.99 | 1.03 / 0.98 | 0.99 / 0.95 | 0.77 / 1.00 | 0.86 / 0.88 | 1.00 / 0.91 |
| | arm 4 head 4 / 4a / 4c | 0.94 / 0.92 / 0.94 | 0.93 / 0.92 / 0.96 | **1.10 / 1.10 / 1.17** | 0.99 / 0.96 / 1.00 | 0.71 / 0.68 / 0.68 | 0.97 / 0.90 / 0.95 | 1.00 (all) |
| `\d{64}` | B / BF | 1.03 / 0.97 | 1.02 / 0.96 | 0.96 / **1.12** | 0.96 / 0.89 | 1.00 / 1.00 | 0.77 / 0.89 | 0.88 / 0.91 |
| | arm 4 head 4 / 4a / 4c | 0.97 / 0.99 / 0.98 | 0.94 / 0.96 / 1.00 | **1.14 / 1.06 / 1.43** | 0.98 / 0.98 / 1.01 | 1.00 (all) | 0.98 / 0.96 / 1.01 | 1.00 (all) |

At one range, then, the table spelling ties or wins the scalar layer (exactk 0.77-0.89) and LOSES `dlog` inside arm 4
(1.06-1.43). Even on one box the spelling is a per-(class, layer) choice; R-8 adds the box.

**Why** (a Mac reading, R-8): `(x>=48&&x<=57)||(x>=65&&x<=90)||x==95||(x>=97&&x<=122)` compiles to data-dependent
branches per byte on gcc-16/arm64, and on member runs mixing digits and letters they mispredict; a table load has no
branch. On x86 gcc may compile the same predicate to a branch-free `setcc`/`cmov` chain or a bit-test. Then the gap
closes or reverses, which is exactly why R-8 forbids carrying it over.

**The fix as a ROW, decided by data per target.** The membership spelling becomes a declared table `wf_memrows[]`,
owned by `window_text.c` beside its one searcher `wf_member_of` (D204 add. 1). First match, each row keyed by (the
set's range count, the LAYER, the art's TARGET family):
- `M-table`: the site's offered table (C-table, today's first case);
- `M-own-table` (NEW): a kit-emitted `static const unsigned char <p>_mf<h>_in[256]` read as `IN[x]`, admitted where
  that (ranges, layer, target) cell's MEASURED column says table;
- `M-range` (today's C-own): `kit_set_test`, everywhere else.
Its deny is `--memfn=no-<TBD-own-table>` (placeholder), forcing `M-range`.

**D149**: the column's values are MEASURED per target. On the Mac they read table at >= 2 ranges for the scalar layer
(`[0-9a-f]`, `\w`), mixed at 1 range, and range for `dlog`-prone arm 4. The x86 column is UNMEASURED until L0, and its
rev-1 default is `M-range`: today's bytes, no move without a Linux reading (D144 add. 1). **Scope of the row**: it moves
bytes of D-hors's sites too (their probe and V body read the predicate), so it rides B-jump's unit (U2) and its card,
never alone. Card CJm reads it per box.

### 3.3 (c) HORS_MIN (PROVISIONAL): what B's admission replaces, and what stays

- **What B would replace**: classscan F-6 shows B needs no mass gate on MISS-dominated text. A rare set is B's best
  case. So for uniform windows HORS_MIN was the wrong gate: it kept D-hors off `\d` for D-hors's own cost (the
  dependent load), which B does not have.
- **But the PASS-dominated regime reverses it** (new here, §8.3). At `\d{16..64}` (rare under the default rates)
  B-loop is 1.7-2.3x A and the best spelling `J-front` 1.16-1.24x A in `exactk`/`solid`. Those are back-to-back
  matches, cards.py's own `hit-dense` shape. This is job 711's LOSS (Zen 4) at the class-run site. Under K-1 and the
  card's FLOOR_MIN 0.15, `J-front` would read LOSS at `exactk`.
- **Rev 1's admission**: `D-jump` keeps D-hors's SF_HORS_DENSE fact for now. It takes exactly the uniform windows
  D-hors takes today, where every regime wins directionally. **HORS_MIN stays** as the admission floor of both
  D-hors and D-jump, labelled PROVISIONAL, until either (1) L0 on Zen 4 shows `J-front`'s pass-regime ratio inside
  the card floor at `\d`, or (2) the owner rules the K-1 trade (§7 Q-2). Then D-jump drops SF_HORS_DENSE and HORS_MIN
  binds D-hors alone, until D176 Q2's priced method deletes it.
- **Why not price it now**: the regime is a SUBJECT property. P(window passes) = rate^K under the stated byte-rates,
  so a pricing rule is possible, but it would read a measured rate table this design does not build (D77: name the
  trigger). Trigger: L0's `\d` cells read the pass-regime loss on Zen 4 AND the owner asks for the rare-class gain.

### 3.4 Past the C15 width-limit 32 (K 64, K 1000): OUT of R-52

- **Fact**: `\d{64}`, `\d{1000}`, `\w{40}` render `unanchored` at width 32 (D5, D6). The cover never reaches them, so
  a kit row there reaches nothing.
- **Directional evidence for main**: at width 4095, the B family beats the DFA run counter at every regime measured,
  with the table spelling at multi-range classes (MAC DIRECTIONAL, R-8). `\d{64}`: BF / DFLT 0.022-0.56 (`exactk` 0.53, `solid` 0.50).
  `\w{40}` BUT / DFLT 0.020-0.85. `\d{1000}` B/DFLT 0.001-1.04 (`exactk` 1.04, a tie), arm 4 0.13.
- **Why out**: the width is main's (cover_cap.md §11.4 timing sets it; R-52 is the kit's form). R-52's rows serve any
  width the cover hands them (no K cap). The card (§4.3) times K 64 and K 1000 at `--window-search-width=4095` as
  BOUND cells, so main's widening has its kit numbers in hand. Recommendation to main: §7 Q-4.

## 4. Measurement plan (Linux FIRST, then the Mac)

### 4.1 The three standing questions

1. **Measurement regime: RELEVANT.** Every number is whole-search throughput (ns/B, find-all, 1 MiB, in cache) on
   Zen 4, taskset-pinned (CPU 15, sibling 7), gcc -O2, calibrated loops (>= 50 ms per repetition, median of 7;
   C6's launches and pools at the card). The decision FLIPS with the regime: miss-dominated (random, miss-heavy,
   near-miss), failure-dense (near-miss-in, classscan's hitdense) and pass-dominated (cards.py hit-dense, exactk,
   solid) are named per K-1, and §8.3 shows B winning the first two and losing the third. Both layers are read (D147):
   SIMD-off for arm 3, SIMD-on for arm 4. The Mac reruns after Linux (gcc-16 and Apple clang), directional only.
2. **Independent control: RELEVANT.** Answers: python3 `re` (no shared source; classscan's oracle with its mutants)
   and G2 against the scalar byte loop over GENERATED sets (§5). Timing: the card's A/A arm (H.b) and its CPU-quiet
   control. The population is counted by the card's cell list (every cell named, N/A counted). Witnesses reach their
   sites (`REACH_ONLY=1`, §5.4).
3. **What moves on regeneration: RELEVANT.** Emitted bytes move at default SIMD-off at every site `D-jump` admits.
   This is a program-only change under D207 unless main rules the removed `sh[]` comment block scaffolding (§5.5).
   The card's recorded data (rule sha, binary sha) moves only with a re-run. JUMP_HEAD/JUMP_K_MIN/the spelling
   default are constants in source, labelled.

### 4.2 Order of readings

- **L0 (Linux, NOW, before any build; a study job, moves nothing)**: `300-classjump-dirtime`
  (`class_jump/linux_job.sh`). It runs every arm of §8 on Zen 4: A, DFLT, B0, B, BT, `J-front` (BF, BFT), `J-rev`
  (BU, BUT), arm 4 at AVX2 (B4, B4T, and heads 2, 4, 22: B4H2, B4H4, B4H22 with their T forms), R-6's compositions
  4a / 4b / 4c at heads 0 and 4 (C4AH0 .. C4CH4, with T forms), and R-8's table-vs-range cell: every `T` arm beside its
  range arm at `\d{32}`, `\d{64}` (bt_d* from splice.py), `[0-9a-f]{32}` and `\w{40}`, at the scalar layer (B, BF, BU)
  and inside arm 4. Cells `\d{32}`, `\d{64}`, `\d{1000}`, `[0-9a-f]{32}`, `\w{40}`;
  regimes rand, eng, dlog, hitdense, nearmiss, exactk, solid; two rounds; every timed arm first checked against the
  oracle's cases. **It decides**: Q-1 (the spelling default) and Q-2 (the rare-class LOSS on Zen 4). It re-derives
  §2.5's c_s, c_b and F on Zen 4 from B and B4 (`solid` `\d{1000}`; rand and eng at K 32, 64, with count_run.txt's
  hit counts, which are box-independent), hence JUMP_V_K_MIN = 2 ceil(F / c_s), JUMP_HEAD's minimax, and the composition
  rule's W F / c_b at W 32 (§2.6). It also reads the x86 membership column (§3.2, Q-10).
- **L1 (Linux, at U2)**: card CJ (§4.3), SIMD-off. **L2 (Linux, at U3)**: card CJV, SIMD-on. **M1/M2 (Mac)**: the
  same cards' C6c-style compiler arms (gcc-16, clang), information only, and CJV at the NEON level (the target
  hardware for arm64).

### 4.3 The cards (C6-shaped; rule files written BEFORE any timing, `memfn/tests/span_forms/` beside c6_rule.md)

Each card adapts c6_rule.md clause by clause (UNIT, FLOOR, RE-TIME, N/A, CPU-QUIET, A/A, VERDICT, RECORD), its own
sha, `cards.py` gaining the card id beside C6/C6c.

| card | arms | claim (VERDICT per (card, layer, box)) | patterns (real: corpus; bound: width 4095) | regimes |
|---|---|---|---|---|
| **CJ** (`C<TBD-j>`) arm 3 | J (shipped default), H (`--memfn=no-<TBD-jump>`: today's bytes = arm 2 at D-hors sites), H.b (A/A) | NO standing LOSS of J vs H in any readable cell (D147: the scalar layer accepted on SIMD-off) | real: `[0-9a-f]{32}`, `\w{32}`, `[A-Za-z0-9_-]{32}`, `[aeiou]{32}`, `[0-7]{32}`, `[^\n]{32}` (tests/memfn/span_seed.rxt, tests/litscan/d27/partd_required.rxt); bound: `[0-9a-f]{17}` (K 16), `[0-9a-f]{256}`, `[ab]{1000}` (tests/base/d27_large_counts.rxt), and, IF Q-2 admits rare classes, `\d{32}`, `[0-9]{26}` | cards.py REGIMES (hit-dense, near-miss, miss-heavy, random; not-warm and short-subject VOID BY METHOD as C6) + near-miss-in |
| **CJm** (`C<TBD-m>`) the membership row | M (default), R (`--memfn=no-<TBD-own-table>`) | NO standing LOSS of M vs R | the multi-range real sites above | as CJ |
| **CJV** (`C<TBD-v>`) arm 4 | V (`-fmemfn-simd=<target>`), J@on (`--memfn=no-<TBD-jump-vector>`), J@on.b | NO standing LOSS of V vs J@on AND at least one standing WIN (D147: SIMD must beat the CURRENT best scalar; neon_v §6.3's clause shape) | CJ's, at K >= JUMP_V_K_MIN; bound K 64, 1000 | as CJ |

**Acceptance per arm**: arm 3 against today (arm 1/arm 2 per site) at SIMD-off, card CJ NO LOSS on Zen 4 (and every
bench box that runs it, D144 add. 4). Arm 4 against arm 3 at SIMD-on, card CJV, D147's bar. Each card's rule file
and `cards.py` entry ship IN THE SAME CHANGE as its form (R-2).

### 4.4 Exact Linux commands (owed to the manager; none queued by this lane)

L0, now (the box needs a checkout of `lane/classjump`; nothing builds into the main tree):

    git -C /home/pcrec/projects/pcrec fetch && git -C /home/pcrec/projects/pcrec worktree add worktrees/classjump lane/classjump
    cp /home/pcrec/projects/pcrec/worktrees/classjump/docs/design/memfn/class_jump/linux_job.sh <queue jobs dir>/300-classjump-dirtime
    scripts/boxqueue add --name 300-classjump-dirtime <queue jobs dir>/300-classjump-dirtime

- dry run prints `boxqueue: cap 7200`, `est 3700`, `idle-ok`, `expect done=1 lines=^classjump-dirtime: DONE rc=0$`;
- **completion line**: `classjump-dirtime: DONE rc=0`;
- outputs: `$PCREC_TMPDIR/scratch/classjump/lin/out/tables_lin.txt` (plus `lin_{1,2}.txt`, `artcheck_lin.txt`);
- a red is `DONE rc=1` with the failing step named (`classjump-dirtime: <step> failed (<log>)`).

**Dry-run on the Mac**:
- `CLASSJUMP_TREE=<worktree> CLASSJUMP_REHEARSE=1 bash linux_job.sh --dry-run`: rc 0, the declarations above;
- the WORK in rehearsal (`CLASSJUMP_REHEARSE=1 CLASSJUMP_CC="clang -arch x86_64"`, one round, one regime, under
  Rosetta 2, no timing value): `classjump-dirtime: DONE rc=0`, 135 timed arms built, each 0 mismatches against the
  oracle (`class_jump/rehearse_run.txt`). Not rehearsable on the Mac: `taskset`, gcc's x86 codegen, the timings.

L1/L2 are the card jobs of U2/U3, written by those units on `cards.py time`'s pattern (job 710's
`docs/dev/lanes/u6time_evidence/jobs/kit-u6time.job`: PREPARE, QUIET, TIME, the decide read-back; completion
`^cards: time: DONE rc=0$`). They cannot be written runnable before the forms exist; each unit's report owes its job.

## 5. Checks

### 5.1 G2 (against the scalar byte loop and a GENERATED predicate space; never another kit output)

- **G2-J** (`memfn/tests/g2/g2_win_gen.c`, a new stream `G2W_CJ_SITES`, default 400): window sites whose window is
  UNIFORM over a generated set. Every class shape is drawn: 1 member, 2-4 ranges, 255 members, high bytes, the empty
  set refused. K is drawn over 2..1000, plus offsets with wlo < 0 and rest positions on both sides. The driver
  (`g2_win_run.c`) answers each site against its own scalar byte loop over the facts as generated (DECIDE, BIND,
  COMPL, READS with guard pages at s + n and s + F, ASan+UBSan builds). The reference decision (`g2_win_ref.c`, written
  from this design) gains `D-jump` ahead of D-hors. A CONTROL: `--memfn=no-<TBD-jump>` sends every uniform site to
  D-hors or the floor.
- **G2-JV** (arm 4): the same stream at `-fmemfn-simd=<target>` on each target the kit admits (x86-64-v3 on Linux;
  armv8-a on the Mac), with K straddling the block widths (15, 16, 17, 31, 32, 33, 64).
- **G2-M** (the membership row): every generated set rendered under `M-own-table` and `M-range`, the same answers.

### 5.2 The oracle (classscan's harness, REUSED by path, not copied)

`classscan/oracle_gen.py` (390,195 cases, python3 `re` only) and `oracle_test.c` with its version table swapped:
- `class_jump/oracle.sh` (NEON: B, B4, B4b, B4f, B4h and R-6's C4a, C4b, C4c at heads 0, 1, 2, 4, 7): **6,243,120
  runs per head, 0 mismatches**. **26 mutants: 22 killed, 4 EQUIVALENT.** R-6's 11 are in §2.6, including the head-0
  cap mutant appended to the record. Of arm 4's 14, 12 are killed and 2 EQUIVALENT: the forward confirm's lowest failing lane, and `p = m` after a forward
  failure, both sound and slower. The tightenings that ARE killed: the lane + 1 (1,395), the resume m + 2 (4,501),
  the forward start e + 2 (5,783), the missing `r > last` guard (a guard-page FAULT), the tail block past its end
  (FAULT), the back lane lowest (37,215), the clamp below p (15,870);
- `class_jump/oracle_x86.sh` (AVX2 B4, B4h, C4a, C4b, C4c at heads 0, 2, 4; `clang -arch x86_64 -mavx2` under
  Rosetta 2): **5,462,730 runs per head, 0 mismatches**;
- every TIMED binary against its class's cases, both guard layouts: `artcheck_b4.txt` (27 arms), `artcheck_unroll.txt`
  (34), `artcheck_heads.txt` (18, heads 8 and 22), `artcheck_comp.txt` (42), `artcheck_dtab.txt` (16), the rehearsal (135 x86 arms): all 0.
The kit's own oracle for the built forms is G2-J (it renders the kit's text). The study's harness stays the
design-time check.

### 5.3 Sabotage rows (placeholder ids S<TBD-1>..S<TBD-13>; the manager gives the range)

| id | plant | detector |
|---|---|---|
| S<TBD-1> | B-jump's miss shift K+1 | G2-J (answers), the `.rxt` corpus rows of SPAN-SEED |
| S<TBD-2> | the back walk's failure resume one past (`q + 2 - wlo`) | G2-J |
| S<TBD-3> | the remembered bound one too far (`G = C + whi + 2`) | G2-J |
| S<TBD-4> | the back walk's floor `lo` taken as `C + wlo - 1` (a read below the raise) | G2-J READS (guard page at s + F) |
| S<TBD-5> | SF_UNIFORM_WINDOW holds on a non-uniform window | G2-J (a site with two sets) |
| S<TBD-6> | R0: the proved range drops one entry too many (`skip_hi + 1`) | G2-J, `skippins` |
| S<TBD-7> | arm 4: the forward confirm without the `r > last` guard | G2-JV READS (guard page at s + n) |
| S<TBD-8> | arm 4: the back block clamp below the window start | G2-JV READS |
| S<TBD-9> | `M-own-table` built from the complement set | G2-M |
| S<TBD-10> | arm 4: the back step renders V's ALL reduction (the `reduce` column ignored; the lane read as 0) | G2-JV (a missed member run: answers) |
| S<TBD-11> | arm 4 NEON: the lane's nibble shift `>> 2` written `>> 3` | G2-JV (answers; the Mac's armv8-a cell) |
| S<TBD-12> | 4c: the gap bookkeeping keeps the FIRST miss, not the last | G2-JV (answers; the oracle's `lastup_keep_first` kills it) |
| S<TBD-13> | the composition rule's row picks 4c past W F / c_b (the K column read inverted) | the CJV card's composition cell; a `rows` census of the SIMD column |

Each row's witness is re-aimed after `REACH_ONLY=1 bash tests/mech/run_sabotage_matrix.sh` (a new row fires in new
places); each add runs `bash tests/ci/cloud_population.sh` and `python3 scripts/check_sab_reach_arms.py --selftest`.

### 5.4 Existing binders that move (each unit's list, §6)

S3500/S3501's anchors (R0 rewrites `hors_skip`/`stop_skip`'s return lines); `run_skip_pins.sh` (a range); renderer_rows
/ purity_rows / support (new rows B-jump, `support:JUMP`); rows.tsv (a `fd D-jump` witness `[0-9a-f]{8}` with its
deny control, and the D-hors witness re-aimed at a NON-uniform window, e.g. `[0-9a-f][0-9][0-9a-f]{6}`);
decider_census.tsv (`D-jump`'s facts, EXC:HORS_MIN carried, §3.3); measured_axes.tsv and emit_sweep IDENT_MEMFN (the
new denies); C6's `c6_hex32`/`c6_hexb32` cells (V no longer reached at D-hors uniform windows: the C6 card's
re-aim, a C6-owner decision, §7 Q-6); `python3 scripts/m6read_check_sab_anchors.py` after every unit.

### 5.5 emit_sweep's expected movers and the D207 package

- **Movers**: arm 3 moves bytes at DEFAULT SIMD-off at every site `D-jump` admits. In rev 1 these are the cover sites
  D-hors takes today with a uniform window: `[0-9a-f]{K}`, `\w{K}` at width >= K, and SPAN-SEED's multi-range rows.
  The census is `scripts/emit_sweep.py` with `--expect-movers` from the deny pair (`--memfn=no-<TBD-jump>` vs
  default), never the kit's own `moved`. The membership row moves its sites' predicate text (the same population
  plus D-hors's non-uniform multi-range sites). Arm 4 moves bytes only at `-fmemfn-simd` targets.
- **D207 reading**: the change alters "what program text a pattern gets", so it is PROGRAM-ONLY. No `abi` step,
  no abi_changelog entry. It DOES re-pin what the bytes move: the identity gate's (B) to the landing's last src commit
  at the same abi, the `.rxt` pins via `scripts/regen_pins.py`, the size rungs and the start-set manifests.
- **The one scaffolding question**: arm 3 REMOVES, at its sites, the file-scope `sh[256]` and its comment block ("The
  window search's skip table ..."). It ADDS a file-scope `IN[256]` with its own comment (the membership row). A
  comment block is scaffolding under D207's list ("the file's scaffolding (declarations, comment blocks, layout)").
  Recommendation: a program helper's declaration and comment belong to the program (they appear only with it), so
  no step. **Main rules it (§7 Q-3).** Should it rule scaffolding, the bump's readers of the CURRENT number 115, found
  by `git grep -n -w 115` filtered to abi contexts (the starting list, never the list; D94 re-greps at landing):
  - `src/gen/emit_dfa.c` `#define PCREC_ARTIFACT_ABI 115`;
  - `docs/spec/match_api.md` §6 (the `PCREC_RX_ABI_H` guard block's three lines and the `rx_info.abi` row);
  - `tests/codegen/run_codegen_tests.sh` `ABI_EXPECT=115`;
  - `docs/dev/history/abi_changelog.md`;
  - the identity gate's (B) pin; then the suites that count (registry, codegen, rxtsource).
- **Arm 4 IS an interface event** when it lands: `MEMFN_FORMS` gains a value (`<jump-vector>@<level>`), a stamp's
  value set. A real bump, with the neon_v §7 package's spec hunks for the new token.
- **Spec hunks (D80)**: `registry.md` §6 (the new deny rows and the floor +1 each), `tuning.md` (the cover search's
  form sentence), `match_api.md` §6.3.10¶4 (the FORMS token, arm 4).

## 6. Build units, in order (no build go; each unit its own go)

| unit | what | gates |
|---|---|---|
| **R0 remodel** (zero-mover; through **pcrec-architect** first: it widens a row interface) | `skip` becomes a proved RANGE of plan entries (`skip_lo`, `skip_hi`; -1: none). `wf_test_to` drops the range; `hors_skip`/`stop_skip` return a range of one | byte identity over the corpus (`emit_sweep` 0 movers, both layers); G2 window family; `skippins`; S3500/S3501 re-anchored; `m6read_check_sab_anchors.py` |
| **L0** (Linux study, §4.2) | the directional Zen 4 reading | `classjump-dirtime: DONE rc=0`; decides Q-1, Q-2 |
| **U1** the membership row (scalar; moves bytes only where a target's column says table) | `wf_memrows[]` in window_text.c, keyed (ranges, layer, target), its column filled from L0 (x86) and the Mac reading (arm64), x86 default `M-range` (R-8); `M-own-table`; deny | card CJm NO LOSS (Linux); G2-M; S<TBD-9>; movers by the deny pair; registry floor +1 |
| **U2** arm 3 (scalar; moves bytes) | `D-jump` in `fd_rows[]`, SF_UNIFORM_WINDOW in `wf_find_decide`, `FF_JUMP`, B-jump in `ren_search[]`, `support:JUMP`, `wf_jumprows[]`, deny; admission per §2.3 (D-hors's sites) | card CJ NO LOSS (Linux, then every bench box); G2-J; S<TBD-1..6>; REACH_ONLY; the D207 package (§5.5); the C6 re-aim (Q-6) |
| **U3** arm 4 (SIMD layer; conditional on Q-4) | the back step through `kit_selector`; V's level table gains the `reduce` column (ALL / LAST) and its writer the LAST output (x86: no new cell; arm64: the four `shrn` cells in levels_c.def); the forward confirm calls V's existing selector (R-4); `F-v` / `F-lane` rows; the composition rows 4a / 4c chosen by K < W F / c_b (§2.6; 4b filed); JUMP_HEAD, JUMP_V_K_MIN as derived (§2.5); deny, FORMS token | card CJV (D147) Linux AVX2 first, then the Mac NEON; G2-JV; S<TBD-7..8>, S<TBD-10..13>; neon_v's G-4 (b) grep stays 0; the abi bump (FORMS) |
| **U4** (conditional) rare-class admission | drop SF_HORS_DENSE from `D-jump` | trigger: Q-2 ruled AND L0/CJ show no standing LOSS at `\d` |

U1 before U2: B's multi-range cells need the table spelling (§3.2) to win on the Mac, so CJ at U2 runs over U1's text.
On a target whose membership column reads range (x86 until L0 says otherwise, R-8), U2 admits D-jump only where card CJ
with the range spelling reads NO LOSS. U3 after
U2: D147 compares against the CURRENT best scalar, which U2 makes B. U3's NEON half also waits on R-48's N1
(levels_c.def, §2.4); its x86 half reads today's `vs_w32_block`. All of U3 waits on a cover site with K >= JUMP_V_K_MIN
(Q-4).

## 7. Open questions (each with a recommendation)

- **Q-1 (kit; L0 decides)**: the verify spelling's default (`J-front`, `J-rev`, or the owner's `J-loop`).
  **Recommend `J-front`**: the minimax row on the Mac (worst cell 1.24x A, against 2.3x for `J-loop`), and the owner's
  `J-loop` stays a row reachable by the deny. Take L0's minimax on Zen 4. The cost, stated: on MISS text `J-front` is
  1.2-1.6x `J-loop` (`\d`) and up to 2.9x (`\w{40}` dlog; out/heads_g16_2.txt). At rev 1's admitted sites
  (`[0-9a-f]{32}`) both still beat today in every regime: `J-loop`'s worst ratio to today is 0.92 (`solid`),
  `J-front`'s 0.71 (`dlog`).
- **Q-2 (owner, via main)**: K-1 at rare classes. The jump wins 10-250x on miss-dominated text at `\d{16..64}` and
  loses 16-24 % (`J-front`) in back-to-back-match text. Is a bounded pass-regime loss acceptable for that gain, or does
  K-1 hold strictly? **Recommend: K-1 strictly for now** (rev 1's admission). Re-ask with L0's Zen 4 numbers in hand.
- **Q-3 (main)**: is removing `sh[256]`'s comment block (and adding `IN[256]`'s) a scaffolding change under D207?
  **Recommend: no** (program helper text; §5.5).
- **Q-4 (main)**: the C15 width. **Recommend**: let cover_cap.md §11.4's timing include CJ's bound cells (K 64, 1000
  at width 4095). Directionally (MAC, R-8), the jump beats the DFA run counter there in every regime with the table
  spelling (§3.4).
- **Q-5 (kit)**: D-hors at non-uniform windows keeps its hit-dense loss. **Recommend: leave it**, trigger "a measured
  non-uniform cover cell where D-hors fires"; D176 Q2's priced method re-prices it.
- **Q-6 (kit, C6's owner)**: U2 takes C6's `c6_hex32`/`c6_hexb32` windows from V. **Recommend**: CJ supersedes C6 at
  uniform D-hors windows (V's T-vwin keeps non-uniform ones); C6 re-aims its window cells at non-uniform patterns in
  U2's change.
- **Q-7 (kit, main for the width)**: arm 4's derived JUMP_V_K_MIN (Mac 40) exceeds C15's 32, so U3 reaches nothing
  until the width moves. **Recommend**: build U3 only on Q-4's widening (the trigger: "a cover site with K >=
  JUMP_V_K_MIN on Zen 4's constants", D77). Also filed: `\w{40}` rand's 1.31-1.40 at every head, a probe-path code-shape
  cost of the arm-4 function, not the back step (§2.5 item 4). L0 reads whether Zen 4 has it.
- **Q-9 (kit; L0 confirms)**: the composition rule. **Recommend**: 4c where K < W · F / c_b (Mac about 180 at W 16;
  L0's constants at W 32), else 4a; 4b FILED (§2.6). Its residual: 4c reads the full width on runs that pass the head,
  so a `\w{1000}`-on-English cell must be in CJV (counts: 33x 4a's blocks).
- **Q-10 (main/owner, R-8)**: the membership spelling per target. **Recommend**: an OPEN, measured column. The Mac reads
  table at >= 2 ranges (scalar), mixed at 1 range, and range inside arm 4 on `dlog`; x86 stays `M-range` until L0. Arm
  3's admission at a target follows its column (§3.1).
- **Q-8 (kit)**: the forward resume after a failed V confirm: `F-v` (V unchanged, resume r + 1) or `F-lane` (the
  LAST/first-block lane, resume past it). **Recommend `F-v`** as the default: R-4's "just that test", with no new
  output on the forward path. Only `F-lane` was timed, so CJV times both and promotes `F-lane` only on a standing WIN.

## 8. Directional evidence (Mac M1 Max, gcc-16 16.2 `-O2 -march=armv8-a`; D144 add. 1)

### 8.1 Method

- **Arms**: classscan's rendered A, DFLT, native D-hors (HORS), B0, B, BT, C2. New here:
  - arm 4 (`cj.h`): B4 (both directions), B4b (back only), B4f (forward only), B4h2/B4h4 (scalar head 2/4), each with
    the 256-byte table variant `t` at `[0-9a-f]{32}`/`\w{40}`;
  - B's unrolled spellings (`class_jump/splice.py`): BF/BFT (`J-front`) and BU/BUT (`J-rev`).
  Each arm replaces ONLY the scan statement of pcrec's rendered cover artifact (classscan's splice method).
- **Regimes**: classscan's (rand, eng, dlog, nmi_short at `\d{32}`, hitdense = failure-dense runs of K..2K,
  nearmiss = runs of K-1). New here (`cjdrv.c`, csdrv.c plus two lines):
  - `exactk`: runs of exactly K members, one space after each, every match's verify PASSING; job 711's shape;
  - `solid`: every byte a member: back-to-back matches, cards.py's `hit-dense`.
- **Driver and runs**: find-all over 1 MiB, >= 50 ms per repetition, median of 7, the match count equal across every
  arm of a (cell, regime) (tables.py checks it: 0 disagreements). Runs under the Mac suite lock (`owner classjump`),
  one at a time:
  - `class_jump/time.sh $S/r g16 1` and `2` (grid), `... 1 pass` and `2 pass`, 23:05-23:11, load 2.32 -> 2.57;
  - `... 1 unroll` and `2 unroll`, 23:14-23:20, load 2.29 -> 2.65.
  Round-to-round: median |r2/r1 - 1| 0.001 (470 and 511 arm-cells), max 0.111 and 0.302 (both single cells; the
  tables use round 2).
- **Correctness of every timed binary**: §5.2.

### 8.2 Grid outputs

`class_jump/out/tables.txt` (grid + pass) and `out/tables_unroll.txt` (unroll), from `tables.py`; raw lines in
`out/*.txt`.

### 8.3 Arm 3 and its spellings against today (ns/B, round 2; ratio to today in brackets)

`\d{32}` (today = A):

| regime | A | B (`J-loop`) | BF (`J-front`) | BU (`J-rev`) | B0 (D-hors) |
|---|---|---|---|---|---|
| rand | 0.642 | 0.0218 (0.034) | 0.0297 (0.046) | 0.0294 (0.046) | 0.109 (0.17) |
| eng | 0.735 | 0.0240 (0.033) | 0.0336 (0.046) | 0.0320 (0.044) | 0.114 (0.15) |
| dlog | 2.54 | 0.168 (0.066) | 0.204 (0.080) | 0.144 (0.057) | 0.330 (0.13) |
| hitdense | 1.64 | 0.475 (0.29) | 0.385 (0.24) | 0.404 (0.25) | 1.88 (1.15) |
| nearmiss | 3.81 | 0.0163 (0.004) | 0.0195 (0.005) | 0.0195 (0.005) | 0.097 (0.026) |
| **exactk** | 0.245 | **0.501 (2.05)** | **0.283 (1.16)** | **0.492 (2.01)** | 0.285 (1.16) |
| **solid** | 0.231 | **0.399 (1.73)** | **0.268 (1.16)** | **0.268 (1.16)** | 0.230 (1.00) |

The same shape at `\d{16}`, `\d{20}`, `\d{64}` (vs A): B `exactk` 2.06 / 2.00 / 2.28; BF `exactk` 1.24 / 1.23 / 1.21;
BF `solid` 1.15 / 1.15 / 1.18. **At `\d`, no B spelling holds K-1 against A**: the pass-dominated regimes lose. Today's
D-hors (B0) loses there too (1.16-1.56x A in `exactk`).

`[0-9a-f]{32}` (today = D-hors, the default):

| regime | DFLT (D-hors) | BT | BFT | BUT | A |
|---|---|---|---|---|---|
| rand | 0.1165 | 0.0250 (0.21) | 0.0350 (0.30) | 0.0199 (0.17) | 1.01 |
| eng | 0.389 | 0.178 (0.46) | 0.273 (0.70) | 0.168 (0.43) | 4.16 |
| dlog | 0.476 | 0.229 (0.48) | 0.339 (0.71) | 0.188 (0.39) | 4.02 |
| hitdense | 4.01 | 0.471 (0.12) | 0.357 (0.089) | 0.366 (0.091) | 3.80 |
| nearmiss | 0.0978 | 0.0116 (0.12) | 0.0195 (0.20) | 0.0116 (0.12) | 6.83 |
| exactk | 0.560 | 0.434 (0.78) | 0.250 (0.45) | 0.440 (0.79) | 0.439 |
| solid | 0.436 | 0.399 (0.92) | 0.244 (0.56) | 0.247 (0.57) | 0.435 |

**At D-hors's sites, every B spelling with the table beats today in every regime (MAC DIRECTIONAL, R-8). With the
range predicate B loses `solid` 1.37x and `exactk` 1.10x (§3.1).** This is rev 1's admission, gated per target by the
membership column (§3.2).

`\w{40}` and `\d{64}` at width 4095 (today = DFLT, the DFA run counter): §3.2 and §3.4.

### 8.4 Arm 4 against the best scalar (ratio to the best of B/BT/BF/BFT/BU/BUT in the same cell)

| cell | regime | B4 (no head) | B4h2 | B4b (back only) / B (`grid`) | B4f (fwd only) / B |
|---|---|---|---|---|---|
| `\d{32}` | rand | 1.53 | **0.99** | 1.63 | 1.40 |
| | dlog | 1.19 | 1.27 | 1.23 | 1.30 |
| | hitdense | **0.86** | 0.93 | 0.72 | 0.73 |
| | exactk | 1.29 | 1.48 | 0.76 | 1.02 |
| | solid | **0.36** | 0.73 | 0.37 | 1.33 |
| `\d{64}` | rand | 1.38 | **1.01** | 1.50 | 1.29 |
| | dlog | 1.85 | 1.82 | 1.24 | 1.47 |
| | hitdense | **0.59** | 0.64 | 0.50 | 0.63 |
| | exactk | **0.81** | 0.92 | 0.45 | 1.04 |
| | solid | **0.33** | 0.47 | 0.23 | 1.24 |
| `\d{1000}` | hitdense / exactk / solid (vs B) | **0.14 / 0.13 / 0.11** | 0.15 / 0.14 / 0.11 | 0.16 / 0.13 / 0.11 | 0.58 / 1.00 / 1.00 |
| `\w{40}` (t, vs BT/BFT/BUT) | eng / dlog / hitdense / exactk / solid | 0.84 / 1.00 / 0.98 / 1.27 / **0.49** | 0.94 / 1.13 / 1.00 / 1.41 / 0.73 | - | - |

Reading:
- (1) the SIMD value is in the BACK walk on passing windows; the forward confirm adds on top of it and never alone;
- (2) without a scalar head, arm 4 pays a block test per short hit on miss text (1.4-1.9x); a head of 2 removes that;
- (3) `dlog` (frequent short digit groups) and `exactk` at K <= 32 remain losses. §2.5 derives the cut-over, and its
  head sweep (2, 4, 8, 22) is that section's table.

All of it is the Mac's; L0 reads Zen 4.

### 8.5 D-hors's hit-dense asm and counts

§3.1 (counts: `class_jump/count_run.txt`; asm: `classscan/out/b0t_d32.rx__search.s`).
