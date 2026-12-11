# class_jump: the class-run JUMP as the cover site's scan form (R-52 [KIT-CLASSJUMP]), design note

**PROPOSED rev 2** (lane classjump2, opus, 2026-12-11, at 7eb9ec929; answers review r216 BY ID: **read §R2 first**).
Rev 1: lane classjump, opus, 2026-12-10, at 4ecad482a. Design only. It builds no kit form, adds no
`options.def` row, and touches no `memfn/src/`, `src/`, `cli/`, `lib/` or `tests/`. Ready for a critic round
(`pcrec-critic design`; r216's RULING asks a RE-CHECK round with the soundness lens's real-artifact splice and the
measurement lens on the re-derived constants). Inputs: the owner's go R-1 ("class-jump-design: yes with the fourth arm"), main's R-52
summary R-2, the kit manager's R-3, and main's R-52 amendments R-4 (arm 4's forward verify IS V; the one new SIMD
piece is the backward lane, §2.4) and R-5 (the backward cut-over DERIVED, §2.5); the owner's R-6 (three compositions
of arm 4, §2.6) with main's R-7 (the run-END question noted with a trigger); and the owner's R-8 (the table-vs-range
spelling is MAC DIRECTIONAL, a per-target measured choice, §3.2) (`docs/dev/lanes/classjump_rulings.md`, gitignored); the study `classscan.md` and
`classscan/`. Evidence added here, all DIRECTIONAL (Mac M1 Max, gcc-16 16.2; D144 add. 1: verdicts are Linux's):
`class_jump/` (its CLAUDE.md lists every source and output). Rulings applied: D147 (layers; SIMD must beat the CURRENT
best scalar), D149 (every constant labelled), D155 (no `#if` in a work function), D174 (deny names are main's),
D176 Q2 (HORS_MIN is to be deleted for a priced Horspool method), D204 (3) (a table and its searchers in one file;
add. 1 is the representations / on-touch reading, §1.4) [r216 F41], D202 + add. 1, 2 (the cover width is the KIT's,
per layer, per content kind: [COVER-WIDTH-KIT], [COVER-WIDTH-SIMD]) [r216 F19], D207 (abi marks the interface), D77
(measured triggers). Rev 2 adds the kit manager's R-9 (r216 is ruled) and main's R-10 (answers to F22, F20, F17; L0 not
queued) (`docs/dev/lanes/classjump2_rulings.md`, gitignored).

**Read §0, then §3 and §8.3 first.** The study timed B only where windows mostly FAIL. Here B was also timed where
windows mostly PASS (§8.3), and there the owner's B as specified LOSES to today's text. That reproduces Linux job 711's
LOSS (memfn/docs/journal.md 2026-11-20 20:35). The design is shaped around that fact. The admission is scoped
(§2.3, §3.3), the verify spelling is a declared table (§2.3), and a Linux reading comes before any build (§4.2 L0).
Arm 4 composes V (R-4) and its backward step's cut-over is derived (R-5, §2.5). The derived JUMP_V_K_MIN (about 40 on
the Mac) exceeds the cover's width limit 32, so **arm 4 reaches no cover site at today's width** (Q-4, Q-7). Of R-6's
three compositions, jump-back-full-width (4c) wins the pass regimes and back-first (4a) the long-K ones; a derived
K-rule picks between them, and forward-first (4b) is filed (§2.6). Every table-vs-range statement is MAC DIRECTIONAL
and the spelling is a per-target measured column (R-8, §3.2); the admission of arm 3 depends on it (§3.1).

## §R2 — what rev 2 changes, by review id (review r216, ruled 2026-12-11 by the kit manager; R-9, R-10)

Every finding id of r216 is answered here and, where it changes text, in place with the tag `[r216 F<n>]`. Rev 2's
emitted-text claims were checked by SPLICING THIS FILE'S OWN TEXT (the block between the `splice-text` markers in
§2.3) into W's real artifact (`build/pcrec -p ro|rj` output) and comparing find-all answers at every resume with guard
pages (`class_jump/jsplice.sh`, §5.6). That is r216's process lesson, adopted. Numbers marked MAC are directional (D144
add. 1); the decisions they feed are Zen 4's (L0).

| id | ruling | where | what rev 2 does |
|---|---|---|---|
| F1 | FIX-NOW | §1.4, §2.3, §5.1, §5.3, §5.6 | SF_UNIFORM_WINDOW is over OFFSETS: every offset of [wlo, whi] holds a plan entry (count == K), each in the core, each testing X, the probe offset whi among them. Splice of the real artifact: <F1-RESULT>. G2-J draws holes; S<TBD-14> plants rev 1's fact with the F1 witness. Rev 2 also found three hole shapes r216 did not name (§5.6) |
| F2 | FIX-NOW | §2.3 | one convention: q is one ABOVE the miss; the miss is named `x = q - 1`, as §2.4; S<TBD-2> re-spelled on x |
| F3 | FIX-NOW | §2.3 | LOOP STATE `G = C + wlo`, written AFTER RAISE; splice-checked at wlo < 0 (§5.6 part C) and its mutant M2 bites |
| F4 | FIX-NOW | §2.4 | arm 4's exits re-enter the skeleton: the forward bound is `r + chi < N` (last = N - 1 - chi); a pass sets C = r and falls to PROVED and TEST; never a return |
| F5 | FIX-NOW | §2.3 (admission), §4.3, §5.5 | the D-jump row's admission at a SIMD-on art waits on card CJ's `on` arm (J@on vs today's D-hors + V@on); until it reads NO LOSS, SIMD-on arts keep today's bytes. SIMD-on movers: none at U2 |
| F6 | FIX-NOW | §2.5, §2.6, §8.6 | arm 4 re-measured against J-front (Q-1's provisional default), in ONE batch with heads 2 and 4, both forward resumes, K 32..1000; every §2.5/§2.6 reading restated on that reference |
| F7 | FIX-NOW | §2.5 | the inequality SOLVED (`decide.py`), from the back-step arm (B4b) at the admitted classes; the regime split stated where the measured K_MIN and the derived one disagree |
| F8 | FIX-NOW | §2.6, §5.3 | the K rule is withdrawn: the composition is a MEASURED REGIME TRADE; default stated with its residual; S<TBD-13> re-aimed at a census; d128/d256 cells added |
| F9 | FIX-NOW | §2.3 | PROVED `G = C + whi + 1` on the proved path, before TEST; each spelling's bound stated |
| F10 | FIX-NOW | §2.4 | the forward confirm is a runtime-bounded loop of V's BLOCK writer (V's test, R-4), not V's `vs<j>` stretch selector; F-v built (`cs_C4av`, `cs_C4cv`), oracle-run with mutants, splice-run, timed |
| F11 | FIX-NOW | §2.4 | the block writer returns its FAIL MASK; each caller reduces it (ALL `m == 0`, LAST `clz`, FIRST `ctz`); no `reduce` column; U3 after N1, both halves |
| F12 | FIX-NOW | §1.4 | the real count: 2 facts, 1 form, 4 rows in existing tables, 3 new tables (one question each), 1 `fd_stop` field, R0, 3 MF_COST rows |
| F13 | FIX-NOW | §3.2 | `wf_memrows[]`: ONE portable `generic` column at SIMD-off with its deciding rule; per-target columns only for SIMD-on arts |
| F14 | FIX-NOW (OWNER, deferred) | §3.2, §7 Q-10 | the arm64 column stays `M-range` until the owner admits a Mac reading for it (asked at U1's go, lean per R-9); "or per box" dropped |
| F15 | PLAN | §6 | the row table beside `kit_set_test` (D204 add. 1 (3), on touch at U2); trigger for other families: a measured multi-range ofsskip cell |
| F16 | FIX-NOW | §2.5 | c_s, c_b, F are MF_COST rows per target in `plan_cost.def`; cut-overs derived at the searcher; re-measuring them is a byte-moving kit event |
| F17 | FIX-NOW (main: R-10) | §2.5 | JUMP_HEAD ships with its recomputing script (`decide.py` HEAD rule) and card inputs; the derived quantity it stands for is stated |
| F18 | FIX-NOW | §2.3, §3.3 | D-jump is an INTERIM row; D176 Q2's build folds it into Table A; its HORS_MIN read is in Q2's deletion scope; why first-match order is a constant preference |
| F19 | FIX-NOW | §3.4, §6, §7 Q-4/Q-7 | re-homed on D202 / [COVER-WIDTH-KIT]: the width is the kit's per layer; arm 4's K_MIN > 32 reported as that row's trigger reading |
| F20 | main (R-10) | §4.3, §7 Q-4 | CJ names its K 64 / 1000 cells (`[0-9a-f]{64}`, `[0-9a-f]{1000}`, `\w{1000}` at width 4095: D-hors sites today) and the comparison (J vs H, SIMD-off); U3 dropped from Q-4's consequence; main re-asks |
| F21 | OWNER, deferred | §4.2, §6 U3 | NEON arm 4 built and G2-checked, NOT accepted; a V-identity gate at U3; the add. 8.1 question asked when U3's trigger fires (R-9) |
| F22 | main (R-10) | §5.5, §7 Q-3' | applied: `sh[256]` / `IN[256]` are static, on-demand file-scope declarations = PROGRAM TEXT, no abi step; readers checked (no reader keys on a SHARED helper's presence; the `_sh[256]` readers are form-text checks that move with U2) |
| F23 | FIX-NOW | §3.2, §6 | picked: the membership row RIDES U2 (one landing; U1 dissolved); CJm reads D-hors + table vs D-hors + range at the non-uniform sites the row also moves |
| F24 | FIX-NOW | §6 | L0 first; R0's trigger "L0 reads an x86 admission for D-jump" |
| F25 | FIX-NOW | §0 | Goal 2 restated against the admitted sites; the 0.1 bar is U4's |
| F26 | FIX-NOW | §6 R0, §5.3 | R0's readers: five (`wf_stretches`, `wf_loop_len` added); S<TBD-15> |
| F27 | FIX-NOW | §4.2, `class_jump/decide.py` | a committed decide script with rules written before the data (reference, cells, regimes, FLOOR = max(0.15, A/A), both rounds, an A/A arm) |
| F28 | FIX-NOW | `time.sh`, `build.sh`, `tables.py`, `linux_job.sh` | arm manifest; MISSING / FAILED lines and rc 1; `c4*` built |
| F29 | FIX-NOW | `cjdrv.c` | `%.6f`; the one-ULP ratios of rev 1 (1.07, 1.36, 1.20) dropped and re-measured (§8.6) |
| F30 | FIX-NOW | `linux_job.sh` | `count.c` / `cjcount.c` run IN the job on the box's libc; "box-independent" relabelled "per libc" |
| F31 | FIX-NOW | `linux_job.sh` | `-mavx2 -mbmi -mbmi2` only for `b4*` / `c4*` |
| F32 | FIX-NOW | §4.3 | populations fixed: A/A cells out, the K 15/16 boundary pair in, CJV's bound cells named, CJm folded into U2 |
| F33 | FIX-NOW | §4.3 | `exactk` and `solid` in every card |
| F34 | FIX-NOW | §3.1, §5.4 | witnesses: D-jump `[0-9a-f]{16}`; D-hors `\w[0-9a-f]{20}` (non-uniform); `[0-9a-f]{8}` stays D-hors (K < 16); §3.1's "narrowed" corrected |
| F35 | FIX-NOW | §1.5 | binder list completed (11 more, incl. the `_sh[256]` text-class readers) |
| F36 | FIX-NOW | §5.1, §5.3, §5.2 | S<TBD-13> a census, S<TBD-4> a HANG detector, S<TBD-5> on holes, G2-JV and G2-M force levers, G2-J's K range split at G2W_MAXPOS; x86 mutants added |
| F37 | FIX-NOW | §5.2 | mutant counts restated from the re-run |
| F38 | FIX-NOW | §2.4, §2.5, §3.1, §7 Q-1, Q-2 | the five sentences replaced by the outputs' own numbers |
| F39 | FIX-NOW | §2.3, §7 Q-1 | MAC DIRECTIONAL label and the spelling condition on every "beats today" |
| F40 | DOC | §2.6 | attributions cited to the rulings file's R-6/R-7 text; the {min, max} sentence read as the owner wrote it (BACK-to-the-front); the run-END reading labelled the kit's |
| F41 | FIX-NOW | header, §1.4 | D204 (3) cited for one-table-one-file; add. 1 for representations / on touch (R0's `struct wf_plan`) |
| F42 | FIX-NOW | §2.4 | F-v labelled MEASURED (Mac) / UNMEASURED DEFAULT (Zen 4); JUMP_V_K_MIN's floor a `_Static_assert` on WF_VBLK_MIN |
| F43 | FIX-NOW | §2.6 | 4c's tail clamp: start max(q - W, p) |
| F44 | FIX-NOW | `class_jump/cjcount_run.txt` | the `\w{1000}` cells committed |

**Open at rev 2** (§7): Q-3' answered by main (R-10, applied); F20 for main to re-ask with the named cells; F17
answered (R-10, applied); F21 and F14 the owner's, deferred as R-9 rules; Q-2 asked with L0.

## 0. Goals (ranked; a conflict goes to the higher one) and non-goals

1. **No regime loses against today at the sites B takes** (benefits every caller of a cover site; measurable: the
   card's "no standing LOSS" at FLOOR_MIN 0.15 (c6_rule.md), per regime, SIMD-off layer, Zen 4 first). K-1 (memfn
   CLAUDE.md): a choice must hold in every regime its site can be in.
2. **The miss-path gain classscan measured, kept** (callers searching text where class runs are rare; measurable, at
   the sites rev 2 ADMITS (D-hors's uniform windows, K >= 16): J / today at most 0.5 in `random` and `miss-heavy`,
   Linux. The 0.1 bar classscan measured lives at the rare classes, so it is U4's bar, not U2's) [r216 F25].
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

**The real count** [r216 F12]. B is not "three rows in tables that exist". It is, in full:
- **2 new facts**, computed once in `wf_find_decide` (S10) as `hors_window` is, handed in `fd_stop` (1 new field,
  `uniform`):
  - **SF_UNIFORM_WINDOW, over OFFSETS** [r216 F1]: for EVERY offset o in [wlo, whi] the plan holds an entry at o (the
    entry count is exactly K), each entry is a core entry, each tests the same set X, and the probe offset whi is one
    of them. Rev 1 said "every plan POSITION in [wlo, whi]": the plan drops a full-set offset (`[\s\S]`, `(?s:.)`,
    `[\d\D]`, `[\w\W]`, `[\x00-\xff]`, `(?:a|[^a])`), so rev 1's fact held over a window with an UNTESTED offset and
    B, which jumps past a byte it assumes was tested, lost real matches (§5.6: the F1 sites, at offset 0, inside, and
    AT the probe offset);
  - **SF_JUMP_K**: K >= JUMP_K_MIN. `fd_rows[]` has no K column (only FL_KEY is live), so the bound is a fact, not a
    column.
- **1 new form** `FF_JUMP`.
- **4 rows in existing tables**: `D-jump` in `fd_rows[]` (D1), first; `B-jump` in `ren_search[]` (S2), keyed (E_FIND,
  FF_JUMP); `JUMP -> RESTART` in `wf_support[]` (S6); and, at U3, a wfS row (S11) keyed on the `D-jump` finder row
  with JUMP_V_K_MIN as its k bound (arm 4's ADMISSION: a third member beside T-vwin and T-vscan, so wfS stays the one
  span-form table).
- **3 new tables, one question each** (D204 (3): a table and its searchers in one file) [r216 F41]:
  - `wf_jumprows[]` (the scalar verify spelling: `J-front`, `J-rev`, `J-loop`), beside B-jump's head writer;
  - `wf_jumpcomp[]` (U3; arm 4's composition 4a / 4c, and its forward resume `F-v` / `F-lane`), beside the same writer;
  - `wf_memrows[]` (the membership spelling, §3.2) beside its searcher `wf_member_of` (S13).
- **1 remodel**, R0 (`skip` becomes a proved range; §6). D204 add. 1 (2026-12-10: a representation is remodelled on
  touch) bears on its owner: `struct wf_plan` is window.h's, and R0 changes it on touch.
- **3 MF_COST rows per target** (C_S, C_B, F_ENTER; §2.5) [r216 F16].
- **1 constant** JUMP_HEAD with its recomputing script (§2.5) [r216 F17].
A uniform window that `D-jump` declines (denied, out of its K range, a hole, two sets) walks on to D-hors, exactly
as today. Arm 4 calls a level helper through the kit-wide selector (`kit_selector`, as V does: S12), one call per
level, no `#if` in a work function (D155).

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

| more binders U2 de-reaches [r216 F35] | `tests/memfn/simd_floor_check.py` (its two HORS V witnesses, the only B = 32 one among them); `tests/memfn/span_pins.py`, `tests/memfn/span_ksource.py` (V at D-hors windows); `tests/memfn/finder_check.py` FIND_ROWS (a new FIND row); `tests/memfn/row_floors.tsv`, `tests/memfn/row_map.tsv`, `tests/memfn/stream_support.tsv` (`support:JUMP`); the d27_frame floors and `tests/memfn/d27_frame/d27_frame.c` `obs_search` (a SHIFT stream iff `_sh[256]` in the text); `memfn/tests/g2/g2_win_gen.c`'s text class ("stream SHIFT is not exactly `_sh[256]`", and its D-hors control); `tests/axes/memfn_arm.py` (the new deny arm); S3285 (`tests/mech/sabotages/S3285_shipped_head_63.sh`, WF_SPAN_HEAD, which `J-front`/`J-rev` now read) | `git grep -n '_sh\[256\]\|HORS\|D-hors' -- tests memfn/tests` |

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
candidate covering that byte). On a hit, walk BACK from C + whi - 1 toward lo = max(C + wlo, G), REMEMBERING that
the bytes walked are members (`G` = old C + whi + 1). If the walk reaches lo, the window is proved; test the rest.
Otherwise, at the miss x (the walk's q is one ABOVE it: x = q - 1) [r216 F2], set C = x + 1 - wlo (resume past the
RIGHTMOST failure).

**How B differs from D-hors** (classscan §2, §5, re-read here with counts, §3.1):
1. the miss shift is the constant K, not the load `SH[B]`. The next probe's address `C + K` is known before the
   probe's load returns, so probes overlap under prediction. D-hors's next address depends on a load fed by a load
   (the dependent `sh[]` load): classscan measured about 11 cycles a probe against B's about 2;
2. the verify runs back to front, not front to back;
3. after a failed verify B resumes past the rightmost failure (a jump of up to K-1), where D-hors steps `SH[member]`
   = 1;
4. B remembers the verified suffix; D-hors re-reads it.

**Text shape** (the B-jump row's columns; E-find's skeleton S1 unchanged). Rev 2 states the text ONCE, as the
block below, and that block is what the splice battery (§5.6) renders into W's real artifacts: `jsplice.py` reads
the lines between the markers from THIS file, substitutes the site's WLO, WHI, CHI, K, IN (the artifact's own
predicate) and, for arm 4, W, JUMP_HEAD, FAILMASK and LASTLANE, unrolls the `J-front` / `J-rev` lines, and replaces
the artifact's scan statement. Reading the block:
- LOOP STATE `@STATE`: `G = C + WLO`, written AFTER wf_raise [r216 F3]. Rev 1 wrote `G = C` before RAISE, which
  asserts [C + wlo, C) are members when wlo < 0 (latent: every cover window today has wlo = 0; the splice's re-based
  shapes reach wlo < 0, §5.6 part C, and the mutant `G = C` bites there).
- HEAD `@HEAD`: the bound, the probe, the miss jump; then ONE verify row (`wf_jumprows[]`: `@J-front`, `@J-rev`,
  `@J-loop`; at U3 the arm-4 rows `@4a` / `@4c` with a forward row `@F-v` / `@F-lane`).
- One convention [r216 F2]: in `J-loop` q is one ABOVE the miss and the miss is `x = q - 1`; every failure exit is
  `C = x + 1 - WLO`. Rev 1 mixed the two (its exit `C = q + 1 - wlo` read q as the miss), 76,335 / 159,051
  mismatches on a literal splice (r216 V2).
- `@PROVED`: `G = C + WHI + 1` on the proved path, before TEST [r216 F9].
- TEST: C-find's `wf_test_to`, less the proved offsets [wlo, whi] (R0); `1` where the window is the whole site.
- NEXT: S-restart, `C + 1`. Sound with G kept: [C + 1 + wlo, old C + whi] were proved members.

<!-- splice-text:begin (rev 2's B-jump text; class_jump/jsplice.py splices exactly these lines) -->
```c
/* @STATE  written AFTER RAISE [r216 F3] */
size_t G = C + WLO;
/* @HEAD  every row */
if (!(C + CHI < N)) break;
if (!IN(S[C + WHI])) { C += K; G = C + WLO; continue; }
/* @J-loop */
{ size_t lo = C + WLO > G ? C + WLO : G; size_t q = C + WHI;
  while (q > lo && IN(S[q - 1])) q--;            /* on exit S[q - 1] is the miss */
  if (q > lo) { size_t x = q - 1; G = C + WHI + 1; C = x + 1 - WLO; continue; } }
/* @J-front  one line per i = WLO .. WHI - 1, ascending */
if (!IN(S[C + i])) { size_t x = C + i; C = x + 1 - WLO; continue; }
/* @J-rev  one line per i = WHI - 1 .. WLO, descending */
if (!IN(S[C + i])) { size_t x = C + i; C = x + 1 - WLO; continue; }
/* @4a  arm 4 back-first: JUMP_HEAD scalar bytes, then blocks DOWN (LAST lane) */
{ size_t lo = C + WLO > G ? C + WLO : G; size_t e = C + WHI; size_t q = e; size_t h = 0;
  while (q > lo && h < JUMP_HEAD && IN(S[q - 1])) { q--; h++; }
  if (q > lo && h < JUMP_HEAD) { size_t x = q - 1; G = e + 1; C = x + 1 - WLO; continue; }
  int miss = 0; size_t x = 0;
  while (q > lo) { size_t bs = q - (C + WLO) >= W ? q - W : C + WLO; FMASK m = FAILMASK(S + bs);
                   if (m) { x = bs + LASTLANE(m); miss = 1; break; } q = bs; }
  if (miss) { FORWARD } }
/* @4c  arm 4 jump-back-full-width: JUMP_HEAD scalar bytes, then [lo, q) by blocks UP, the LAST miss kept */
{ size_t lo = C + WLO > G ? C + WLO : G; size_t e = C + WHI; size_t q = e; size_t h = 0;
  while (q > lo && h < JUMP_HEAD && IN(S[q - 1])) { q--; h++; }
  if (q > lo && h < JUMP_HEAD) { size_t x = q - 1; G = e + 1; C = x + 1 - WLO; continue; }
  int miss = 0; size_t x = 0;
  for (size_t b = lo; b < q; b += W) {
      size_t bs = b + W <= q ? b : (q - (C + WLO) >= W ? q - W : C + WLO); FMASK m = FAILMASK(S + bs);
      if (m) { x = bs + LASTLANE(m); miss = 1; } }
  if (miss) { FORWARD } }
/* @F-v  FORWARD: V's block test over [e + 1, r + WHI + 1), the last block clamped to END there; exits re-enter the skeleton [r216 F4] */
size_t r = x + 1 - WLO; if (!(r + CHI < N)) break;
int ok = 1; for (size_t f = e + 1; f < r + WHI + 1; f += W) {
    size_t bs = f + W <= r + WHI + 1 ? f : r + WHI + 1 - W; if (FAILMASK(S + bs)) { ok = 0; break; } }
if (!ok) { G = e + 1; C = r + 1; continue; }
C = r;
/* @F-lane  FORWARD: as F-v, a failure resumes past the LAST failing lane of the first failing block */
size_t r = x + 1 - WLO; if (!(r + CHI < N)) break;
size_t y = 0; int ok = 1; for (size_t f = e + 1; f < r + WHI + 1; f += W) {
    size_t bs = f + W <= r + WHI + 1 ? f : r + WHI + 1 - W; FMASK m = FAILMASK(S + bs);
    if (m) { y = bs + LASTLANE(m); ok = 0; break; } }
if (!ok) { G = e + 1; C = y + 1 - WLO; continue; }
C = r;
/* @PROVED  every row, before TEST [r216 F9] */
G = C + WHI + 1;
/* @TEST  wf_test_to less the proved offsets [WLO, WHI] (R0); `1` when nothing is left */
/* @NEXT */
C += 1;
```
<!-- splice-text:end -->


**Bytes-read bound per spelling** [r216 F9] (R = the rest's position count; no cover site has a REST today: one needs
the assertions module):
- `J-loop`: every byte is read by at most one probe-or-walk ABOVE G, and G only grows (`@PROVED` makes a proved
  window's bytes the floor of the next walk). So probes and walks read each byte at most twice in all (the probe and
  the walk of one candidate), and the rest adds R per candidate that reaches TEST: O(N (2 + R)). Without `@PROVED`
  (rev 1) a failing REST made it O(N K) (r216 SOUND-4's counts: 2.0 reads/byte with the line, at N, 2N, 4N).
- `J-front`, `J-rev`: unrolled, no remember, so a failing REST re-tests the whole window at every C + 1: O(N K), the
  same bound as today's A and D-hors (not a regression). Without a REST, the window's failure resume is past the
  failing byte, so every byte is read at most K times by J-front's chain and r216 measured 1.40 (J-front) / 1.97 (J-rev)
  reads per byte at its worst cells.
- Arm 4 (`@4a` / `@4c`): the scalar head and the blocks read [lo, e] once per probe hit; the forward loop reads
  [e + 1, r + whi], each byte at most once per hit; `@PROVED` as J-loop.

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
The two unrolled rows use the span forms' head rule: at most H positions inline (WF_SPAN_HEAD 64), then `J-loop`
over the rest (rev 2's timed `bf`/`bu` arms at K 128..1000 are spelled so: `class_jump/splice.py`). The first row is
the deny (forces `J-loop`, the owner's spelling). **Default, PROVISIONAL (R-9, Q-1)**: `J-front`, the minimax spelling
of the MAC DIRECTIONAL reading (R-8) [r216 F39]: at `\d` (range spelling) its worst cell is 1.24x A, against 2.3x for
`J-loop` (§8.3). L0 decides it by `decide.py`'s Q-1 rule on Zen 4 (§4.2).

**Admission** (the `D-jump` row's facts, first match in `fd_rows[]`):
- SF_HORS_WINDOW (D2's window fact: >= 2 positions, whi >= 0) AND SF_UNIFORM_WINDOW (S10) AND the set is neither
  empty nor full;
- K >= JUMP_K_MIN = 16: `UNMEASURED DEFAULT:` classscan's smallest cell (K 16); below it nothing is measured;
- **scope by the regime question (§3.3, §7 Q-2)**: rev 2 admits B where D-hors fires today (SF_HORS_DENSE, mass >=
  HORS_MIN). There, WITH THE TABLE SPELLING, it wins every measured regime (MAC DIRECTIONAL, R-8; with the range
  spelling it loses `solid` and `exactk`: §3.1, §8.3) [r216 F39]. At rare classes (`\d`) the directional data shows a
  pass-regime LOSS (§3.3), so they stay arm 1 until L0 and the owner's K-1 ruling;
- **the layer** [r216 F5]: today a SIMD-on art renders D-hors + V (`span-vector@w32`, T-vwin) at these windows, an
  ACCEPTED SIMD form. D147 requires an acceptance reading at BOTH layers. So the `D-jump` row admits at a SIMD-on art
  only once card CJ's `on` arm (J@on against H@on = today's D-hors + V) reads NO standing LOSS on the verdict box
  (§4.3); until then a SIMD-on art keeps today's bytes, and U2 moves no SIMD-on byte (§5.5). This is one more fact of
  the row (the art's layer), not a branch;
- **an INTERIM row** [r216 F18]: D176 Q2 rules HORS_MIN deleted in favour of ONE priced Table A method choice. `D-jump`
  is a second skip method added as a first-match T-FIND row, so it is interim: Q2's build folds it into Table A as a
  priced method, and its HORS_MIN read is inside Q2's deletion scope. First-match order is a constant preference here
  because `D-jump`'s admission is a strict subset of `D-hors`'s (the same window and mass facts, plus SF_UNIFORM_WINDOW
  and SF_JUMP_K), and on that subset it is measured to dominate at the admitted classes (§8.3, §8.6);
- no upper bound on K: B reads no table, so D-hors's 255 cap does not apply. `JUMP_K_MAX` none, DERIVED.

**Deny**: `--memfn=no-<TBD-jump>` (placeholder; main names it by behaviour, D174), DENY, MF_B_ANY, SCALAR layer.
Denied, a uniform window walks on to D-hors, so today's bytes are the deny arm.

**Leftmost and no-over-read proof** (classscan.md §3.1 "B", with the window at offsets):
- (I) no candidate in [C0, C) has all of its window and rest good;
- (G) [C + wlo, G) are members.
- A miss at m = C + whi excludes every candidate C' with C' + wlo <= m <= C' + whi, which is every C' in [C, C + K - 1]:
  C += K keeps (I).
- A back-walk failure at x (S[x] a miss, C + wlo <= x < C + whi; the walk's q = x + 1) [r216 F2] excludes every C' in
  [C, x - wlo]: each such C' has C' + wlo <= x and C' + whi >= C + whi > x. So C = x + 1 - wlo keeps (I), and G = old
  C + whi + 1 <= new C + whi keeps (G) inside the new window.
- A proved window sets G = C + whi + 1 (`@PROVED`), so after NEXT (C + 1) (G) still holds: [C + 1 + wlo, C + whi + 1)
  are proved members [r216 F9].
- (G) holds at entry because G = C + wlo is written AFTER RAISE [r216 F3]: the interval is empty.
- **The fact the lemma needs, stated** [r216 F1]: "excludes every C' ..." holds only if EVERY offset of the window
  TESTS X. A candidate C' whose offset over x is untested (a full-set offset the plan dropped) is NOT excluded by a
  miss at x. Hence SF_UNIFORM_WINDOW over OFFSETS (§1.4); rev 1's plan-position fact admitted such windows.
- A rest-test failure excludes C only (C + 1, as today).
- Reads: S[C + whi] under the hoisted bound (C + chi < N, chi >= whi). The back walk reads S[q - 1] for q > lo >=
  C + wlo, which wf_raise placed at or past max(F, 0). So no read lies outside [max(F, 0), N).
- Termination: C strictly grows on every `continue`.

**D149 labels**: the miss shift K DERIVED (the lemma); the failure resume DERIVED; JUMP_K_MIN `UNMEASURED DEFAULT:`;
the verify-spelling default `J-front` PROVISIONAL (R-9), MEASURED at L0 by `decide.py` (directional now); the inline
head H inherited from WF_SPAN_HEAD (its own label); the membership spelling's rule MEASURED directionally (§3.2), Linux
at L0.

### 2.4 Arm 4: B + SIMD verify in BOTH directions (the SIMD layer, off by default, D147)

**R-4 (the owner: "The last verify part is just that test").** Arm 4 COMPOSES B's jump with the EXISTING V form: x86 V
(block_span.md) and NEON V (neon_v.md rev 2.2). It builds no second SIMD class-span test. The forward confirm IS V's
BLOCK test, run over [e + 1, r + whi + 1) [r216 F10]. The ONLY new SIMD piece is the backward step's reduction to the
LAST failing lane, and it is not a new block writer: V's block writer returns its FAIL MASK and each caller reduces it
[r216 F11].

**The algorithm** (`class_jump/cj.h` `cs_B4h`, NEON; `cj_avx2.h`, AVX2). B's probe and miss jump are unchanged. On a
probe hit:
1. **scalar head**: B's own back walk for at most JUMP_HEAD bytes (§2.5 derives it). A miss there resumes as B;
2. **BACK step by blocks** (the one new piece): the rest of [lo, e) by blocks of W ending at the walk's position, the
   last block clamped to start at the window's first byte. Each block is V's block test, reduced to its LAST failing
   lane x instead of V's all-lanes answer. No miss means the window is proved;
3. **FORWARD confirm = V's block test** (on a back failure at x): r = x + 1 - wlo is the next candidate, and
   [r + wlo, e] are known members. The bound is the skeleton's own, `r + chi < N` (rev 1's `last` is N - 1 - chi;
   rev 1 wrote the study's whole-site `r > last`) [r216 F4]; a failing bound is the skeleton's `break`. Otherwise V's
   block test runs over [e + 1, r + whi + 1), its last block clamped to END there (V's own clamp, block_span.md). A
   pass sets C = r and FALLS THROUGH to `@PROVED` and TEST, the skeleton's own exits: rev 1's "a pass proves r" returned
   r and skipped TEST and the bound at a site with a REST [r216 F4]. On a failure, the resume has two rows:
   - `F-v`, V unchanged (bool): resume at r + 1 with G = e + 1. This is sound because B's resume is past a failure the
     window covers;
   - `F-lane`, the same block reduced by the back step's lane output (the HIGHEST failing lane m of the first failing
     block): resume at m + 1 - wlo. Any miss m in [e + 1, r + K) excludes every start in [r, m], and the oracle mutant
     "lowest lane" is sound too (§5.2). Rev 2 built `F-v` (`cj_comp.h` `cs_C4av`, `cs_C4cv`), ran it through the oracle
     with three mutants (§5.2), the splice battery (§5.6) and the timing batch (§8.6) [r216 F10]. `F-v` is the default
     until CJV reads `F-lane` a standing WIN: it is V's test read as a bool, no added output on the forward path.

**Does V's interface already yield the lane? No. It needs ONE added output: the block writer's FAIL MASK, returned
to the caller, which reduces it** [r216 F11]. V's block reduction is all-lanes: NEON `vminvq_u8(ok) == 255` (neon_v
§3.2, `LC_MINV`), x86 `movemask(cmpeq(bm & bit, 0)) == 0` (window_vform.c `vs_w32_block`). Neither keeps a lane index.
Rev 1 put a `reduce` ∈ {ALL, LAST} column on the V level table; r216 F11 showed that table's rows are LEVELS (one cell
per row), and r209 SLOT-10 narrowed it to one question. Rev 2 has NO column: the block writer renders one output, the
fail mask `m` (a lane bit per failing byte), and every CALLER renders its own reduction in plain C:
- V's stretch (ALL): `m == 0`; arm 4's back step (LAST): the highest set lane; 4b's forward scan (FIRST, filed): the
  lowest; `F-lane` (LAST of the first failing block).
- **x86 (W 32 and 16)**: the mask is today's `movemask(cmpeq(..))` kept as an `unsigned` instead of compared with 0;
  LAST is `31 - __builtin_clz(m)` (`63 - clzll` on a widened mask; the splice text's LASTLANE). Cells read:
  `LC_MOVEMASK`, `LC_CMPEQ`, `LC_AND`, `LC_SETZERO`, which are N1's cells too (neon_v §4.3's x86 rows).
- **arm64**: the narrowing `shrn` mask (neon_v §3.2 measured it EQUAL to `vminvq_u8` for the all-lanes test), four new
  cells in levels_c.def (N1's table, not yet built): `LC_RE16` `vreinterpretq_u16_u8`, `LC_SHRN` `vshrn_n_u16` (shift
  4: a nibble per lane), `LC_RE64` `vreinterpret_u64_u8`, `LC_GET64` `vget_lane_u64`. LAST is `(63 -
  __builtin_clzll(m)) >> 2` over the narrowed FAIL word (the complement of the OK word: the study spells it on the
  vector, classscan.h `cs_failmask`, `vmvnq_u8`, a fifth cell `LC_NOT`; the scalar `~w` needs no cell; the build picks
  one and its G2-JV cell checks it).
- **Where it lives**: the block writer in window_vform.c (`vs_tbl_b` after N1, `vs_w32_block` today) gains the mask
  output; its callers (V's stretch writer, B-jump's arm-4 writer) reduce. No other file spells a vector op (neon_v
  §4.3's G-4 (b) grep stays 0).
- **Dependency** [r216 F11]: BOTH halves of U3 land after R-48's N1, since the x86 cells it reads are N1's table too.

**Text shape** (the `@4a` / `@4c` and `@F-v` / `@F-lane` rows of §2.3's block, with FAILMASK a CALL through the
kit-wide selector `kit_selector`):
- `<p>_mf<h>_jb<j>` is the back step; its `__body` is arm 3's scalar walk, so SIMD-off bytes are arm 3's;
- the forward confirm is a loop of V's BLOCK writer over the runtime bounds [e + 1, r + whi + 1) [r216 F10]. Rev 1
  named V's `<p>_mf<h>_vs<j>` stretch selector; that function (a) is not written at a D-jump window (wfS's V rows key
  on the D-hors / R7w finder rows) and (b) tests a COMPILE-TIME stretch, not [e + 1, r + K). The alternative, V's
  fixed stretch over the whole window at r, re-reads the known [r + wlo, e]: up to ceil(K / W) blocks per confirm
  against ceil((r + whi - e) / W); rev 2 takes the runtime loop (what every arm-4 number measured) and keeps the
  fixed stretch as the deny-free fallback if a level cannot clamp a runtime tail.
The level comes from the art's target facts (U2; no CPU `#if`, D155): x86 `w32` (block 32; the 16-byte SSSE3 block for
16 <= K < 32, as V), arm64 the R-48 NEON level (block 16). `MEMFN_FORMS` gains `<jump-vector>@<level>` (placeholder).

**Admission** (a wfS row keyed on the `D-jump` finder row, JUMP_V_K_MIN its k bound; §1.4) [r216 F12]: arm 3's row
admitted AND a target admitting a level AND K >= JUMP_V_K_MIN. JUMP_V_K_MIN is the solved cut-over or the measured
boundary (§2.5, whichever the regime split names). Its floor is a SAFETY precondition, spelled
`_Static_assert(JUMP_V_K_MIN >= WF_VBLK_MIN, ...)` beside the constant, not restated [r216 F42]. **Consequence**:
every value §2.5 gives exceeds 32, and the cover's width today is 32 (§1.3 D5, D6). So at today's width arm 4 admits
NO cover site; U3 waits on [COVER-WIDTH-KIT] (D202: the kit's own per-layer width table), §3.4, Q-7 [r216 F19].
**Deny**: `--memfn=no-<TBD-jump-vector>` (placeholder; DENY, SIMD layer, inert at `-fno-memfn-simd`).

**Proof** (`cj.h`'s header, exercised by the oracle and arm 4's 14 mutants, §5.2):
- BACK reads [bs, bs + W) with p <= bs and bs + W <= hi <= e + 1 = p + K (K >= W): inside the window. Lanes >= hi - bs
  were read good, and lanes below lo - bs lie in [p, lo), members by (G). So the highest failing lane is the rightmost
  miss in [lo, e).
- FORWARD: `r + chi < N` is checked first [r216 F4], so end = r + whi + 1 <= N. Every block lies inside [e + 1, end),
  or is the clamped [end - W, end) with end - W >= r + wlo (K >= W). So every read is in [r + wlo, N).
- Lanes of the clamped block below f lie in [r, f): known members. So a failing lane is a miss in [f, end), and any
  miss m there excludes [r, m]. `F-v`'s r + 1 is the m = r case.
- The mutant without the `r > last` guard FAULTS on the guard page (§5.2); the splice's M5 (no `r + chi < N`) mismatches
  or faults on the real artifact (§5.6).

**D149 labels**: the block width W DERIVED (the level's); JUMP_HEAD and JUMP_V_K_MIN DERIVED by `decide.py` from
the MF_COST rows and the card's cells (§2.5; R-10); the lane choices DERIVED (the proof); the forward-resume default
`F-v`: MEASURED on the Mac (§8.6, directional), an `UNMEASURED DEFAULT:` on Zen 4 until CJV [r216 F42].

**The owner's question** (R-1: "is there simd value in either scanning back or the subsequent verification of the
span?"), answered directionally (§8.4): **yes, in the BACK step, where windows PASS**.
- At `solid`, a SIMD back step alone (B4b) is 0.37x / 0.23x B at `\d{32}` / `\d{64}` (§8.4), 0.11x at `\d{1000}`.
- The forward confirm alone (B4f) pays only at hitdense (0.73x / 0.63x / 0.58x at K 32 / 64 / 1000) and is 1.00-1.47x
  B elsewhere in §8.4's rows [r216 F38].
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

### 3.1 (a) D-hors's hit-dense loss (1.06-1.24x A at the three `\d` cells counted) [r216 F38]: EXPLAINED, and the fix is arm 3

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
at the site's range count, or a card CJ reading with the range spelling (U2's gate, §6). What D-hors KEEPS [r216 F34]:
its windows with K < JUMP_K_MIN (`[0-9a-f]{8}`, K 8), the windows `D-jump` declines (a hole, two sets, denied), and its
non-uniform windows (`\w[0-9a-f]{20}`); rev 1's "narrowed to its non-uniform windows" was false.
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

**The fix as a ROW, decided by data.** The membership spelling becomes a declared table `wf_memrows[]`, owned by
`window_text.c` beside its one searcher `wf_member_of` (D204 (3)). First match:
- `M-table`: the site's offered table (C-table, today's first case);
- `M-own-table` (NEW): a kit-emitted `static const unsigned char <p>_mf<h>_in[256]` read as `IN[x]`, admitted where
  the row's column for the art says table at the set's range count;
- `M-range` (today's C-own): `kit_set_test`, everywhere else.
Its deny is `--memfn=no-<TBD-own-table>` (placeholder), forcing `M-range`.

**The columns** [r216 F13]. Every SIMD-off art is `none:generic` (r216 V16): a SIMD-off art carries no target, and
D147 add. 6 makes the scalar layer portable. So rev 1's per-target "x86 column" and "arm64 column" were never read at
the layer arms 3 and CJm live in. Rev 2:
- **ONE portable `generic` column** for SIMD-off arts. Its deciding rule: a range count reads `table` only if EVERY
  verdict box's reading (Zen 4 first; then every bench box, D144 add. 4) shows table NO standing LOSS against range at
  that count, in every regime, at both the scalar rows and (for the arms that read it) the D-hors sites; else `range`.
  Rev 2's value: `range` at every count (today's bytes) until L0 reads it.
- **Per-target columns only for SIMD-on arts** (arm 4 reads the predicate inside its head and walk), keyed by the
  art's target family, decided per target by CJV's cells. "Or per box" is dropped: a compile cannot see the box [r216
  F14].
- **The arm64 SIMD-on column stays `M-range`** until the owner admits a Mac reading for it (R-3, D144 add. 1 forbid a
  byte move on a Mac reading; add. 8.1 covers NEON V's own cells only). That is the OWNER's question, asked at U2's
  build go with R-9's lean ("yes for the arm64 column only, since no Linux arm64 box exists; scope it as add. 8.1 is
  scoped") [r216 F14].

**D149**: the columns' values are MEASURED; on the Mac they would read table at >= 2 ranges for the scalar rows
(`[0-9a-f]`, `\w`), mixed at 1 range, and range for `dlog`-prone arm 4 (MAC DIRECTIONAL, R-8). **Where it lands**
[r216 F23]: rev 1 said both "rides U2, never alone" (§3.2) and "U1 lands first" (§6). Rev 2 picks ONE: the row RIDES
U2, one landing, U1 dissolved. It moves bytes of D-hors's own sites too (their probe and V body read the predicate),
so card CJm reads D-hors + table vs D-hors + range at the non-uniform D-hors sites, beside CJ (§4.3). With the generic
column `range` until L0, the landing moves no predicate byte on any box until a reading says table.

### 3.3 (c) HORS_MIN (PROVISIONAL): what B's admission replaces, and what stays

- **What B would replace**: classscan F-6 shows B needs no mass gate on MISS-dominated text. A rare set is B's best
  case. So for uniform windows HORS_MIN was the wrong gate: it kept D-hors off `\d` for D-hors's own cost (the
  dependent load), which B does not have.
- **But the PASS-dominated regime reverses it** (new here, §8.3). At `\d{16..64}` (rare under the default rates)
  B-loop is 1.7-2.3x A and the best spelling `J-front` 1.16-1.24x A in `exactk`/`solid`. Those are back-to-back
  matches, cards.py's own `hit-dense` shape. This is job 711's LOSS (Zen 4) at the class-run site. Under K-1 and the
  card's FLOOR_MIN 0.15, `J-front` would read LOSS at `exactk`.
- **Rev 2's admission** (rev 1's, unchanged): `D-jump` keeps D-hors's SF_HORS_DENSE fact for now, as an INTERIM row
  read inside D176 Q2's deletion scope (§2.3) [r216 F18]. It takes exactly the uniform windows
  D-hors takes today, where every regime wins directionally. **HORS_MIN stays** as the admission floor of both
  D-hors and D-jump, labelled PROVISIONAL, until either (1) L0 on Zen 4 shows `J-front`'s pass-regime ratio inside
  the card floor at `\d`, or (2) the owner rules the K-1 trade (§7 Q-2). Then D-jump drops SF_HORS_DENSE and HORS_MIN
  binds D-hors alone, until D176 Q2's priced method deletes it.
- **Why not price it now**: the regime is a SUBJECT property. P(window passes) = rate^K under the stated byte-rates,
  so a pricing rule is possible, but it would read a measured rate table this design does not build (D77: name the
  trigger). Trigger: L0's `\d` cells read the pass-regime loss on Zen 4 AND the owner asks for the rare-class gain.

### 3.4 Past the cover width 32 (K 64, K 1000): the kit's width row, [COVER-WIDTH-KIT] [r216 F19]

- **Fact**: `\d{64}`, `\d{1000}`, `\w{40}` render `unanchored` at width 32 (D5, D6). The cover never reaches them, so
  a kit row there reaches nothing.
- **Whose width** [r216 F19]: rev 1 said "the width is main's". D202 (+ add. 1, 2) rules the cover width the KIT's
  decision, per layer, a table per content kind: plan row [COVER-WIDTH-KIT] (not started), with [COVER-WIDTH-SIMD] for
  the SIMD layer; cover_cap.md §11.4's numbers are recorded, not acted on, until [COVER-WIDTH-SIMD] (D202 (3)). So U3's
  blocker is [COVER-WIDTH-KIT], not main.
- **The trigger reading, reported**: [COVER-WIDTH-KIT]'s trigger is "the owner's build go, or [COVER-WIDTH-SIMD]'s
  measurement (a second layer's row makes one pcrec number wrong for one of them)". Arm 4's K_MIN exceeds 32 at every
  reading (§2.5): a SIMD-layer form whose gain starts past the one width both layers share. That is the parenthesis's
  shape, read for a SIMD-on form. Rev 2 reports it to the kit manager as a candidate trigger reading for that row, with
  the cells that carry it (§8.6: `\d{64}`, `\d{128}`, `\d{256}`, `\d{1000}` at width 4095); it is directional (Mac),
  so the row's own measurement on Zen 4 is what would fire it. The engine comparison it implies also names
  [ENGINE-COST-UNIT]'s trigger ("the next kit decision that compares against the engine").
- **Directional evidence for the width row**: at width 4095, the B family beats the DFA run counter at every regime
  measured, with the table spelling at multi-range classes (MAC DIRECTIONAL, R-8). `\d{64}`: BF / DFLT 0.022-0.56
  (`exactk` 0.53, `solid` 0.50). `\w{40}` BUT / DFLT 0.020-0.85. `\d{1000}` B / DFLT 0.001-1.04 (`exactk` 1.04, a
  tie), arm 4 0.13.
- R-52's rows serve any width the cover hands them (no K cap). Card CJ times K 64 and K 1000 at
  `--window-search-width=4095` as BOUND cells (§4.3), so the width row has its kit numbers in hand.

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
   The card's recorded data (rule sha, binary sha) moves only with a re-run. c_s, c_b and F are MF_COST rows per
   target in `plan_cost.def` (D176 Q1: the target selects the set; one compile-time constant cannot serve W 16 and W
   32 boxes) [r216 F16]; JUMP_V_K_MIN and the head are DERIVED from them at the searcher, so RE-MEASURING a row (L0,
   CJV) moves emitted bytes at the arm-4 sites: a byte-moving kit event with its pins in the same commit (program
   text, no abi step, D207). JUMP_HEAD ships with `decide.py`'s HEAD rule and the card inputs it read (R-10) [r216
   F17]. JUMP_K_MIN and the spelling default are labelled constants.

### 4.2 Order of readings

- **L0 FIRST (Linux, before any build, R0 included; a study job, moves nothing)** [r216 F24]: `300-classjump-dirtime`
  (`class_jump/linux_job.sh`, rev 2). NOT queued (R-9, R-10): it waits for rev 2's job fixes, which this revision
  lands, and for the window main is clearing with the owner. It runs time.sh's `rev2` batch on Zen 4 (taskset-pinned):
  - arms: A (today at `\d`), DFLT (today), HORS / B0 (D-hors), `J-loop` (B), `J-front` (BF) and its A/A duplicate
    BFAA, `J-rev` (BU), the table forms BT / BFT / BUT, arm 4 at AVX2 (B4, B4b, heads 2 and 4: B4H2, B4H4), R-6's 4a /
    4c at heads 2 and 4 with `F-lane` (C4AH2 .. C4CH4) and `F-v` (C4AVH4, C4CVH4), each with its T form at the
    multi-range cells (R-8's table-vs-range cell at the scalar layer and inside arm 4); 4b stays filed (§2.6);
  - cells `\d{32}`, `\d{64}`, `\d{128}`, `\d{256}` (rev 2 [r216 F8]: K between 64 and 1000), `\d{1000}`,
    `[0-9a-f]{32}`, `\w{40}`; regimes rand, eng, dlog, hitdense, nearmiss, exactk, solid; two rounds;
  - fidelity [r216 F28-F31]: every arm in a manifest (time.sh prints MISSING / FAILED and the round fails), every
    timed arm first checked against the oracle's cases, `%.6f` ns/B, AVX2 flags only on the arm-4 arms, the counts
    (`count.c`, `cjcount.c`) run on the box's own libc in the job.
  **It decides, by `class_jump/decide.py`, whose rules are written BEFORE the data** [r216 F27] (its header; FLOOR =
  max(0.15, the A/A arm's deviation, the largest round spread the decision reads); a value is the mean of the two
  rounds' medians):
  - Q-1: the scalar spelling, by minimax of the worst ratio to today over every regime at the admitted cells;
  - Q-2: `J*` vs A in exactk and solid at `\d` (LOSS / tie / WIN at FLOOR), the reading Q-2 is asked with;
  - arm 4 against Q-1's winner in the SAME spelling [r216 F6], per regime; JUMP_V_K_MIN MEASURED (the smallest `\d` K
    from which a row reads no LOSS and a WIN) beside the DERIVED one (the inequality solved with c_s, c_b from `solid`
    `\d{1000}` and F from B4b - B per hit at the admitted K; [r216 F7]); AGREE, or the regime split printed;
  - JUMP_HEAD: derived from dlog's walk distribution (the least h with P(d <= h) >= 0.99), measured head 2 vs 4;
  - the composition 4a vs 4c per (cell, regime): a default only if one reads no LOSS everywhere, else REGIME TRADE;
  - `F-v` vs `F-lane`.
  It also reads the x86 membership cells (§3.2, Q-10).
- **L1 (Linux, at U2)**: cards CJ and CJm (§4.3), SIMD-off and CJ's `on` arm. **L2 (Linux, at U3)**: card CJV,
  SIMD-on. **M1/M2 (Mac)**: the same cards' C6c-style compiler arms (gcc-16, clang), information only. NEON arm 4 is
  BUILT and G2-checked on the Mac but NOT accepted [r216 F21]: it is a new aarch64 form, D147 add. 8 governs, and add.
  8.1 admits NEON V's own cells only. Extending add. 8.1 to NEON arm 4 is the OWNER's question, asked when U3's trigger
  fires (R-9); U3 carries a V-identity gate so add. 8.1's cells are not re-opened (§6).

### 4.3 The cards (C6-shaped; rule files written BEFORE any timing, `memfn/tests/span_forms/` beside c6_rule.md)

Each card adapts c6_rule.md clause by clause (UNIT, FLOOR, RE-TIME, N/A, CPU-QUIET, A/A, VERDICT, RECORD), its own
sha, `cards.py` gaining the card id beside C6/C6c.

| card | arms | claim (VERDICT per (card, layer, box)) | patterns (real: corpus; bound: width 4095) | regimes |
|---|---|---|---|---|
| **CJ** (`C<TBD-j>`) arm 3 | J (shipped default), H (`--memfn=no-<TBD-jump>`: today's bytes = arm 2 at D-hors sites), H.b (A/A); AND an `on` arm pair J@on vs H@on (today's D-hors + V) [r216 F5] | NO standing LOSS of J vs H in any readable cell (D147: the scalar layer accepted on SIMD-off); the `on` pair gates D-jump at SIMD-on arts | real: `[0-9a-f]{32}`, `\w{32}`, `[A-Za-z0-9_-]{32}`, `[aeiou]{32}`, `[^\n]{32}` (each a D-hors site at width 32, checked) (tests/memfn/span_seed.rxt, tests/litscan/d27/partd_required.rxt); the boundary pair `[0-9a-f]{16}` (K 16, admitted) / `[0-9a-f]{15}` (K 15, the control: J == H bytes) [r216 F32]; bound (width 4095): `[0-9a-f]{64}`, `[0-9a-f]{256}`, `[0-9a-f]{1000}`, `\w{1000}` (each a D-hors site today: `grep -c rx_mf1_sh\[` = 2) [r216 F20]; IF Q-2 admits rare classes, `\d{32}`, `[0-9]{26}` | cards.py REGIMES (hit-dense, near-miss, miss-heavy, random; not-warm and short-subject VOID BY METHOD as C6) + near-miss-in + **`exactk` and `solid`** [r216 F33] |
| **CJm** (`C<TBD-m>`) the membership row, at U2 | M (default), R (`--memfn=no-<TBD-own-table>`) | NO standing LOSS of M vs R; a cell reads only where the generic column says table (else J == H bytes, counted N/A) [r216 F32] | the multi-range real sites above, AND D-hors's non-uniform multi-range sites (`\w[0-9a-f]{20}`) | as CJ |
| **CJV** (`C<TBD-v>`) arm 4 | V (`-fmemfn-simd=<target>`), J@on (`--memfn=no-<TBD-jump-vector>`), J@on.b | NO standing LOSS of V vs J@on AND at least one standing WIN (D147: SIMD must beat the CURRENT best scalar; neon_v §6.3's clause shape) | at today's width NONE (no admitted site has K >= JUMP_V_K_MIN: rev 1's `[0-9a-f]{256}` is a bound cell, not real) [r216 F32]; bound: `[0-9a-f]{64}`, `[0-9a-f]{256}`, `[0-9a-f]{1000}`, `\w{1000}` (the 4c residual cell, §2.6) | as CJ |

Removed from rev 1's populations [r216 F32]: `[0-7]{32}` and `[ab]{1000}` are not D-hors sites (no `sh[]`: mass
below HORS_MIN), so J == H bytes there: A/A cells, not readings. `[0-9a-f]{17}` was K 17, not
16. **Main's Q-4 cells** [r216 F20]: the K 64 / K 1000 cells are CJ's bound cells above (`[0-9a-f]{64}`,
`[0-9a-f]{1000}`, `\w{1000}` at width 4095); they enter J (arm 3) vs H (today's D-hors) at SIMD-off, and V vs J@on in
CJV. Q-4's consequence no longer names U3 (U3 waits on [COVER-WIDTH-KIT], §3.4). Main re-asks (R-10).

**Acceptance per arm**: arm 3 against today (arm 1/arm 2 per site) at SIMD-off, card CJ NO LOSS on Zen 4 (and every
bench box that runs it, D144 add. 4). Arm 4 against arm 3 at SIMD-on, card CJV, D147's bar. Each card's rule file
and `cards.py` entry ship IN THE SAME CHANGE as its form (R-2).

### 4.4 Exact Linux commands (owed to the manager; none queued by this lane)

L0, when the kit manager queues it (NOT queued: R-10; the box needs a checkout of the branch rev 2 lands on, named
here as `lane/classjump2`; nothing builds into the main tree):

    git -C /home/pcrec/projects/pcrec fetch && git -C /home/pcrec/projects/pcrec worktree add worktrees/classjump lane/classjump2
    cp /home/pcrec/projects/pcrec/worktrees/classjump/docs/design/memfn/class_jump/linux_job.sh <queue jobs dir>/300-classjump-dirtime
    scripts/boxqueue add --name 300-classjump-dirtime <queue jobs dir>/300-classjump-dirtime

- dry run prints `boxqueue: cap 9000`, `est 5400`, `idle-ok`, `expect done=1 lines=^classjump-dirtime: DONE rc=0$`;
- **completion line**: `classjump-dirtime: DONE rc=0`;
- outputs: `$PCREC_TMPDIR/scratch/classjump/lin/out/decide_lin.txt` (the decisions), `lin_{1,2}.txt` (raw lines),
  `count_lin.txt`, `cjcount_lin.txt` (the box's own counts), `artcheck_lin.txt`;
- a red is `DONE rc=1` with the failing step named (`classjump-dirtime: <step> failed (<log>)`).

**Dry-run on the Mac**:
- `CLASSJUMP_TREE=<worktree> CLASSJUMP_REHEARSE=1 bash linux_job.sh --dry-run`: rc 0, the declarations above;
- the WORK in rehearsal (`CLASSJUMP_REHEARSE=1 CLASSJUMP_CC="clang -arch x86_64"`, one round, one regime, under
  Rosetta 2, no timing value), re-run for rev 2 [r216 F27-F31]: <REHEARSE-RESULT> (`class_jump/rehearse_run.txt`). Not
  rehearsable on the Mac: `taskset`, gcc's x86 codegen, the timings.

L1/L2 are the card jobs of U2/U3, written by those units on `cards.py time`'s pattern (job 710's
`docs/dev/lanes/u6time_evidence/jobs/kit-u6time.job`: PREPARE, QUIET, TIME, the decide read-back; completion
`^cards: time: DONE rc=0$`). They cannot be written runnable before the forms exist; each unit's report owes its job.

## 5. Checks

### 5.1 G2 (against the scalar byte loop and a GENERATED predicate space; never another kit output)

- **G2-J** (`memfn/tests/g2/g2_win_gen.c`, a new stream `G2W_CJ_SITES`, default 400): window sites whose window is
  UNIFORM over a generated set. Every class shape is drawn: 1 member, 2-4 ranges, 255 members, high bytes, the empty
  set refused. K is drawn over 2..G2W_MAXPOS (128, the generator's own bound) [r216 F36]; K 129..1000 is a separate
  draw at `--window-search-width=4095` (default 40 sites). Offsets with wlo < 0 and rest positions on both sides are
  drawn. **The HOLE draw** [r216 F1]: a quarter of the sites replace one window offset by a full-set item drawn from
  the six spellings the plan drops (`[\s\S]`, `(?s:.)`, `[\d\D]`, `[\w\W]`, `[\x00-\xff]`, `(?:a|[^a])`), at offset 0,
  at the probe offset whi, or inside; each such site must DECLINE `D-jump` (DECIDE) and answer as the scalar loop. The
  driver (`g2_win_run.c`) answers each site against its own scalar byte loop over the facts as generated (DECIDE, BIND,
  COMPL, READS with guard pages at s + n and s + F, ASan+UBSan builds, and a per-site step budget so a HANG is a
  failure, not a timeout of the run [r216 F36]). The reference decision (`g2_win_ref.c`, written from this design)
  gains `D-jump` ahead of D-hors, with the OFFSET fact. A CONTROL: `--memfn=no-<TBD-jump>` sends every uniform site to
  D-hors or the floor.
- **The D27 G2-J author** (R-9, ACCEPTED as its own unit before U2's build): a spec-first author denied `memfn/src`
  writes uniform-window sites from §1.4/§2.3's promise (F1 was invisible to every check derived from the study's
  whole-site model). Its sites join G2-J's stream as a committed seed file.
- **G2-JV** (arm 4): the same stream at `-fmemfn-simd=<target>` on each target the kit admits (x86-64-v3 on Linux;
  armv8-a on the Mac). G2-JV's K list (15, 16, 17, 31, 32, 33, 64) sits below JUMP_V_K_MIN except 64, so it runs with a
  TEST-ONLY force lever (`--memfn=jump-vector-kmin=W` and `jump-head=0`, placeholders; the r45 test-only head lever's
  shape, with its identity check) that admits arm 4 at the level's block floor and head 0 [r216 F36].
- **G2-M** (the membership row): every generated set rendered under `M-own-table` and `M-range`, the same answers. On
  a box whose column reads range (every box at rev 2), `M-own-table` is reached only through a TEST-ONLY force lever
  (`--memfn=own-table-force`, placeholder) [r216 F36].

### 5.2 The oracle (classscan's harness, REUSED by path, not copied)

`classscan/oracle_gen.py` (390,195 cases, python3 `re` only) and `oracle_test.c` with its version table swapped:
- `class_jump/oracle.sh` (NEON: B, B4, B4b, B4f, B4h, R-6's C4a, C4b, C4c and rev 2's `F-v` rows C4av, C4cv at heads
  0, 1, 2, 4, 7): <ORACLE-RESULT>. Rev 1 said "26 mutants: 22 killed"; its record holds 25 lines, 21 killed, 4
  survived (c4b_cap_K2 equivalent only at head 2) [r216 F37]. Rev 2 adds 3 `F-v` mutants (§2.4). Of arm 4's 14, 12 are
  killed and 2 EQUIVALENT: the forward confirm's lowest failing lane, and `p = m` after a forward
  failure, both sound and slower. The tightenings that ARE killed: the lane + 1 (1,395), the resume m + 2 (4,501),
  the forward start e + 2 (5,783), the missing `r > last` guard (a guard-page FAULT), the tail block past its end
  (FAULT), the back lane lowest (37,215), the clamp below p (15,870);
- `class_jump/oracle_x86.sh` (AVX2 B4, B4h, C4a, C4b, C4c, C4av, C4cv at heads 0, 2, 4; `clang -arch x86_64 -mavx2`
  under Rosetta 2): <ORACLE-X86-RESULT>; rev 2 adds the x86 MUTANTS rev 1 lacked [r216 F36]: the 32-lane mask's lane
  reads (back lane lowest, forward lane + 1, the HI macro read as LO), 4c's keep-first, `F-v`'s G past e;
- every TIMED binary against its class's cases, both guard layouts: `artcheck_b4.txt` (27 arms), `artcheck_unroll.txt`
  (34), `artcheck_heads.txt` (18, heads 8 and 22), `artcheck_comp.txt` (42), `artcheck_dtab.txt` (16), the rehearsal (135 x86 arms): all 0.
The kit's own oracle for the built forms is G2-J (it renders the kit's text). The study's harness stays the
design-time check.

### 5.3 Sabotage rows (placeholder ids S<TBD-1>..S<TBD-13>; the manager gives the range)

| id | plant | detector |
|---|---|---|
| S<TBD-1> | B-jump's miss shift K+1 | G2-J (answers), the `.rxt` corpus rows of SPAN-SEED; splice M3 bites (§5.6) |
| S<TBD-2> | the back walk's failure resume one past (`C = x + 2 - WLO`, on the miss x) [r216 F2] | G2-J; splice M1 |
| S<TBD-3> | the remembered bound one too far (`G = C + WHI + 2`) | G2-J; splice M4 |
| S<TBD-4> | the back walk's floor `lo` taken as `C + wlo - 1` (a read below the raise) | G2-J READS (guard page at s + F) AND the step budget: with lo one low the walk can re-enter a proved byte forever, a HANG [r216 F36] |
| S<TBD-5> | SF_UNIFORM_WINDOW holds on a window with a HOLE (the full-set offset counted as X) | G2-J's hole draw (answers); rev 1's detector drew only "two sets", which excluded its own trigger [r216 F36] |
| S<TBD-6> | R0: the proved range drops one entry too many (`skip_hi + 1`) | G2-J, `skippins` |
| S<TBD-7> | arm 4: the forward confirm without its bound `r + chi < N` | G2-JV READS (guard page at s + n); splice M5 |
| S<TBD-8> | arm 4: the back block clamp below the window start | G2-JV READS; splice M6 |
| S<TBD-9> | `M-own-table` built from the complement set | G2-M (with its force lever) |
| S<TBD-10> | arm 4: the back step reduces the fail mask as ALL (the lane read as 0) [r216 F11] | G2-JV (a missed member run: answers) |
| S<TBD-11> | arm 4 NEON: the lane's nibble shift `>> 2` written `>> 3` | G2-JV (answers; the Mac's armv8-a cell) |
| S<TBD-12> | 4c: the gap bookkeeping keeps the FIRST miss, not the last | G2-JV (answers); the oracle's `lastup_keep_first` (NEON and x86) and splice M7 kill it |
| S<TBD-13> | the composition row picks the other composition (4a <-> 4c) | NOT an answer check: 4a and 4c are answer-identical (r216 V15), so G2 cannot fail on it. Its detector is a CENSUS: `wf_jumpcomp[]`'s rows against the default `decide.py` printed for the verdict box, committed beside the card (a mismatch fails) [r216 F8, F36] |
| S<TBD-14> | **rev 1's fact**: SF_UNIFORM_WINDOW over plan POSITIONS (a dropped full-set offset not counted) [r216 F1] | G2-J's hole draw; the witness `[0-9a-f]{8}[\s\S][0-9a-f]{7}` (r216's, 6,421 / 36,994 mismatches) and §5.6's A part (every hole site bites under rev 1's fact) |
| S<TBD-15> | R0: `wf_stretches` / `wf_loop_len` read `skip` as ONE index while `wf_test_to` drops the range [r216 F26] | G2 window family (every later stretch desynchronised: answers), `skippins` |

Each row's witness is re-aimed after `REACH_ONLY=1 bash tests/mech/run_sabotage_matrix.sh` (a new row fires in new
places); each add runs `bash tests/ci/cloud_population.sh` and `python3 scripts/check_sab_reach_arms.py --selftest`.

### 5.4 Existing binders that move (each unit's list, §6)

S3500/S3501's anchors (R0 rewrites `hors_skip`/`stop_skip`'s return lines); `run_skip_pins.sh` (a range); renderer_rows
/ purity_rows / support (new rows B-jump, `support:JUMP`); rows.tsv (a `fd D-jump` witness `[0-9a-f]{8}` with its
deny control: `[0-9a-f]{16}` [r216 F34]; the D-hors witness `[0-9a-f]{8}` STAYS (K 8 < JUMP_K_MIN: D-hors keeps it, no
re-aim), and a second D-hors witness at a NON-uniform window, `\w[0-9a-f]{20}`, which is also T-vwin's re-aim; rev 1's
`[0-9a-f][0-9][0-9a-f]{6}` renders B-walk, not D-hors);
decider_census.tsv (`D-jump`'s facts, EXC:HORS_MIN carried, §3.3); the §1.5 row "more binders U2 de-reaches" [r216
F35]; measured_axes.tsv and emit_sweep IDENT_MEMFN (the
new denies); C6's `c6_hex32`/`c6_hexb32` cells (V no longer reached at D-hors uniform windows: the C6 card's
re-aim, a C6-owner decision, §7 Q-6); `python3 scripts/m6read_check_sab_anchors.py` after every unit.

### 5.5 emit_sweep's expected movers and the D207 package

- **Movers**: arm 3 moves bytes at DEFAULT SIMD-off at every site `D-jump` admits. In rev 1 these are the cover sites
  D-hors takes today with a uniform window: `[0-9a-f]{K}`, `\w{K}` at width >= K, and SPAN-SEED's multi-range rows.
  The census is `scripts/emit_sweep.py` with `--expect-movers` from the deny pair (`--memfn=no-<TBD-jump>` vs
  default), never the kit's own `moved`. The membership row moves its sites' predicate text (the same population
  plus D-hors's non-uniform multi-range sites), only where its generic column reads table (none at rev 2's value).
  **SIMD-on movers at U2: none** [r216 F5]: a SIMD-on art keeps today's D-hors + V until CJ's `on` pair reads NO
  LOSS; that reading's landing is its own mover list (every `-fmemfn-simd` art at a D-jump window: T-vwin's V text
  out, B-jump in). Arm 4 moves bytes only at `-fmemfn-simd` targets.
- **D207 reading**: the change alters "what program text a pattern gets", so it is PROGRAM-ONLY. No `abi` step,
  no abi_changelog entry. It DOES re-pin what the bytes move: the identity gate's (B) to the landing's last src commit
  at the same abi, the `.rxt` pins via `scripts/regen_pins.py`, the size rungs and the start-set manifests.
- **The declarations, ANSWERED by main (R-10, Q-3')** [r216 F22]. r216 F22: the default-bytes mover is the
  DECLARATION (`sh[256]` out, `IN[256]` in; the comment block is MF_CMT_NONESSENTIAL, absent by default), and `IN[256]`
  is shared by several forms. Main's reading of D207: the test is caller-visible, or present in every file = interface
  / scaffolding. A STATIC file-scope declaration emitted only on demand of the chosen program(s) is PROGRAM TEXT,
  whether one form's own or shared by several; an extern symbol, or a declaration every file carries, is scaffolding.
  `<p>_mf<h>_sh[256]` and `<p>_mf<h>_in[256]` are static and on demand, so U2 is **program-only: no abi step**.
  **The reader check main asked for**: `git grep '_sh\[256\]\|_sh\['` over `tests`, `scripts`, `memfn/tests` finds
  four readers, all keyed on D-hors's OWN table (`g2_win_gen.c`'s text class and control, `d27_frame.c`'s
  `obs_search`, `g1_span_vector.py`, `stream_support.tsv`): they move with U2 as binders (§1.5), not as abi readers;
  none keys on a SHARED helper's presence, and pcrec-bench (read-only, the Mac checkout) has no reader of either name.
  So the split stays as main ruled. Should a reader keyed on a shared helper appear, main's clause applies: the split
  reverts to one-form-only and that helper is scaffolding, whose bump's readers of the CURRENT number are found by
  `git grep -n -w <abi>` at landing (D94; the rev-1 starting list: `src/gen/emit_dfa.c`, `docs/spec/match_api.md` §6,
  `tests/codegen/run_codegen_tests.sh`, `docs/dev/history/abi_changelog.md`, the identity gate's (B) pin; then the
  suites that count).
- **Arm 4 IS an interface event** when it lands: `MEMFN_FORMS` gains a value (`<jump-vector>@<level>`), a stamp's
  value set. A real bump, with the neon_v §7 package's spec hunks for the new token.
- **Spec hunks (D80)**: `registry.md` §6 (the new deny rows and the floor +1 each), `tuning.md` (the cover search's
  form sentence), `match_api.md` §6.3.10¶4 (the FORMS token, arm 4).

### 5.6 The real-artifact splice battery (rev 2's process; r216 F1-F4, F9, F10)

`class_jump/jsplice.sh DOC OUT` (with `jsplice.py`, `jsplice_one.sh`, `jdrv.c`). For every case: render the pattern
with W's `build/pcrec` twice (`-p ro`, the reference; `-p rj`), splice DOC's own text block (§2.3, between the
`splice-text` markers) into `rj`'s scan statement, build both into one driver, and compare FIND-ALL answers at every
resume (each match's start and end; a resume at every match end) over generated subjects: xorshift, every 8th trial
run-structured, guard pages (odd trials end at a guard page, even trials start after one). The splice READS its facts
from the artifact (the probe offset and its predicate, the candidate test's conjuncts, the vs helper bodies) and
applies rev 2's admission (§1.4): a hole, two sets or K < 16 prints `decline` and leaves the artifact unchanged. A
splice or build failure is a FAILURE of the case, never a silent fallback. Parts:
- **A, hole sites** [r216 F1]: every hole pattern r216 names (`[0-9a-f]{8}[\s\S][0-9a-f]{7}`,
  `[0-9a-f]{12}(?s:.)[0-9a-f]{12}`), the hole at offset 0, at the probe offset, at 1, K/2, K-2 and two holes, over four
  classes and K 16/24/32, the five other full-set spellings, `(?s)` and multi-byte gaps, and four wide sites at width
  4095. Under rev 2's fact each must decline (0 mismatches required); under rev 1's fact (`--fact rev1`, the plant of
  S<TBD-14>) each must MISMATCH.
- **B, admitted uniform sites (the control)**: `[0-9a-f]` and `\w` at K 16, 17, 20, 24, 31, 32, `[a-z]` and
  `[A-Za-z0-9_-]` at K 16, 32 (width 32), and K 33..100 at width 4095; every row (`J-loop`, `J-front`, `J-rev`; `4a`, `4c`
  x `F-v`, `F-lane` x head 0, 4 x W 16, 32). 0 mismatches required.
- **C, re-based shapes** [r216 F3, F4, F9]: no cover site has wlo != 0 or a REST today, so the battery re-bases a real
  artifact: `--win A B --base R` takes the artifact's own uniform offsets [A, B] as the window and R as the candidate
  base, leaving the rest of the site's test as a REST (`[0-9a-f]{24}` 2..17 at bases 0, 4, 6, 10; `\w{32}` at three
  shapes). 0 mismatches required.
- **D, mutants of the doc text**: each a sabotage plant of §5.3 (M1 resume one past, M2 `G = C` before raise, M3 shift
  K + 1, M4 G one far, M5 no forward bound, M6 back clamp below the window, M7 4c keep-first, M8 PROVED G one far, M9
  `F-lane` plus one, M10 `F-v` G past e); each must MISMATCH or fault.

**Result** (DOC = this file at its commit; `class_jump/jsplice_run.txt`): <SPLICE-TABLE>

## 6. Build units, in order (no build go; each unit its own go)

| unit | what | gates |
|---|---|---|
| **L0** FIRST (Linux study, §4.2) [r216 F24] | the directional Zen 4 reading, rev 2's job; NOT queued until the kit manager clears it (R-10) | `classjump-dirtime: DONE rc=0`; `decide_lin.txt` decides Q-1, reads Q-2, the constants, the composition |
| **R0 remodel** (zero-mover; through **pcrec-architect** first: it widens a row interface). TRIGGER: L0 reads an x86 admission for D-jump [r216 F24] | `skip` becomes a proved RANGE of plan entries (`skip_lo`, `skip_hi`; -1: none). ALL FIVE `w->skip` readers move together [r216 F26]: `wf_test_to` drops the range; `hors_skip` / `stop_skip` return a range of one; `wf_stretches` and `wf_loop_len` (window_span.c) enumerate past the range. `struct wf_plan` is remodelled on touch (D204 add. 1) | byte identity over the corpus (`emit_sweep` 0 movers, both layers); G2 window family; `skippins`; S3500/S3501 re-anchored; S<TBD-15>; `m6read_check_sab_anchors.py` |
| **G2-J author** (D27, R-9) | a spec-first author denied `memfn/src` writes uniform-window sites (holes included) from §1.4/§2.3 | its seed file reaches `D-jump` and its declines under REACH_ONLY |
| **U2** arm 3 + the membership row (scalar; moves bytes) [r216 F23] | `D-jump` in `fd_rows[]` (interim, §2.3), SF_UNIFORM_WINDOW over offsets and SF_JUMP_K in `wf_find_decide`, the `uniform` `fd_stop` field, `FF_JUMP`, B-jump in `ren_search[]`, `support:JUMP`, `wf_jumprows[]` (default `J-front` or L0's Q-1 row), deny; `wf_memrows[]` with its generic column (`range` until a reading says table), `M-own-table`, deny; the SIMD-on admission held on CJ's `on` pair (§2.3) | cards CJ and CJm NO LOSS (Linux, then every bench box); G2-J (with holes), G2-M; S<TBD-1..6>, S<TBD-9>, S<TBD-14>; REACH_ONLY; the D207 package (§5.5: program-only); the C6 re-aim (Q-6); the §1.5 binders |
| **U3** arm 4 (SIMD layer). TRIGGER: [COVER-WIDTH-KIT] hands the cover a site with K >= JUMP_V_K_MIN (D202, §3.4) [r216 F19]; AFTER N1, BOTH halves [r216 F11] | the back step through `kit_selector`; V's block writer returns its FAIL MASK, each caller reduces (no column; arm64: the four `shrn` cells in levels_c.def); the forward confirm a loop of V's block writer [r216 F10]; `wf_jumpcomp[]` (composition and forward resume, the measured defaults of §2.6); the wfS admission row (§1.4); MF_COST rows C_S, C_B, F_ENTER per target; JUMP_HEAD and JUMP_V_K_MIN derived with `decide.py` and their card inputs (R-10); deny, FORMS token | card CJV (D147) Linux AVX2; NEON arm 4 built and G2-JV-checked, NOT accepted (owner's add. 8.1 question, asked at this trigger, R-9) [r216 F21]; a **V-identity gate** (V's own bytes at every T-vwin / T-vscan site unchanged by the mask output) so add. 8.1's NEON V cells are not re-opened; G2-JV with its force levers; S<TBD-7..8>, S<TBD-10..13>; neon_v's G-4 (b) grep stays 0; the abi bump (FORMS) |
| **U4** (conditional) rare-class admission | drop SF_HORS_DENSE from `D-jump` | trigger: Q-2 ruled AND L0/CJ show no standing LOSS at `\d`; Goal 2's 0.1 bar is this unit's (§0) |

**PLAN** [r216 F15]: the membership row's measured fact is `kit_set_test`'s (ofsskip.c and generic.c call it too), so
its row table belongs beside `kit_set_test` (D204 add. 1 (3), on touch at U2), not in the window family. Rev 2 keeps
the window family's `wf_member_of` as its one reader for now; the trigger for the other families is "a measured
multi-range ofsskip cell" (D77).

Order: L0, then R0 (on its trigger), the G2-J author, U2, U3 (on its trigger, after N1), U4 (conditional). Rev 1's
U1 is dissolved into U2 [r216 F23]: one landing, so the two sub-floor regressions r216 F32 compounded (U1 then U2:
1.32 against pre-U1 today) cannot land separately. On a target whose generic column reads range, U2 admits D-jump only
where card CJ with the range spelling reads NO LOSS. U3 after U2: D147 compares against the CURRENT best scalar, which
U2 makes `J-front` (or L0's Q-1 row).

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
- **Q-3 (main)**: RULED no (R-9). **Q-3' (main; r216 F22)**: are a form's own file-scope helper DECLARATIONS, and a
  helper several forms share, program text under D207? **ANSWERED (R-10)**: a static, on-demand file-scope
  declaration is program text, one form's or shared; rev 2 applies it (§5.5: no abi step at U2) with main's reverting
  clause, and reports the reader check (no reader keys on a shared helper).
- **Q-4 (main; r216 F20, F19)**: main's YES is WITHDRAWN (R-10) pending the named cells. **The cells**: CJ's bound
  cells `[0-9a-f]{64}`, `[0-9a-f]{1000}`, `\w{1000}` at width 4095 (each a D-hors site today), entering J (arm 3) vs H
  (today's D-hors) at SIMD-off, and V vs J@on in CJV. **Recommend**: the width row that reads them is
  [COVER-WIDTH-KIT] (D202: the kit's, per layer), not cover_cap.md §11.4, whose numbers D202 (3) records without acting.
  U3 is no longer Q-4's consequence (§3.4). Main re-asks.
- **Q-5 (kit)**: D-hors at non-uniform windows keeps its hit-dense loss. **Recommend: leave it**, trigger "a measured
  non-uniform cover cell where D-hors fires"; D176 Q2's priced method re-prices it.
- **Q-6 (kit, C6's owner)**: U2 takes C6's `c6_hex32`/`c6_hexb32` windows from V. **Recommend**: CJ supersedes C6 at
  uniform D-hors windows (V's T-vwin keeps non-uniform ones); C6 re-aims its window cells at non-uniform patterns in
  U2's change.
- **Q-7 (kit; the width is the kit's, D202) [r216 F19]**: arm 4's K_MIN (§2.5) exceeds 32, so U3 reaches nothing
  until [COVER-WIDTH-KIT] moves the width. **Recommend**: build U3 only on that row's take of a cover site with K >=
  JUMP_V_K_MIN on Zen 4's constants (D77); the reading is reported as a candidate trigger for the row (§3.4). Also filed: `\w{40}` rand's 1.31-1.40 at every head, a probe-path code-shape
  cost of the arm-4 function, not the back step (§2.5 item 4). L0 reads whether Zen 4 has it.
- **Q-9 (kit; L0 confirms)**: the composition rule. **Recommend**: 4c where K < W · F / c_b (Mac about 180 at W 16;
  L0's constants at W 32), else 4a; 4b FILED (§2.6). Its residual: 4c reads the full width on runs that pass the head,
  so a `\w{1000}`-on-English cell must be in CJV (counts: 33x 4a's blocks).
- **Q-10 (main RULED yes, R-9; re-mapped by r216 F13)**: the membership spelling is a measured choice. Rev 2's
  shape: ONE portable `generic` column for SIMD-off (`range` until every verdict box reads table at a count) and
  per-target columns only for SIMD-on arts (§3.2). Arm 3's admission at a box follows the generic column (§3.1).
- **F14 (OWNER, deferred to U2's build go, R-9)**: may a Mac reading fill the arm64 SIMD-on membership column (a byte
  move), or does it stay `M-range`? **Lean (R-9)**: yes for the arm64 column only, since no Linux arm64 box exists;
  scoped as add. 8.1 is scoped.
- **F21 (OWNER, deferred to U3's trigger, R-9)**: extend D147 add. 8.1 to NEON arm 4's cells, or leave NEON arm 4
  unaccepted? **Recommend**: ask it with CJV's x86 numbers in hand, and only once [COVER-WIDTH-KIT] admits an arm-4
  site; U3's V-identity gate keeps add. 8.1's NEON V cells closed meanwhile.
- **F17 (main; ANSWERED, R-10)**: a measured minimax is DERIVED iff a script recomputes it from stated cells and a
  stated rule and the card records the inputs. Rev 2 applies it: JUMP_HEAD and JUMP_V_K_MIN ship with `decide.py`'s
  rules (§2.5).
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
