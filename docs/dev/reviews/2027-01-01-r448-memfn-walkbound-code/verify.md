# VERIFY

## Findings
### 1. ROWS-3 (S5892 REACH) -- HOLDS
Own run: SAB_REACH sourced from tests/mech/sabotages/S5892_*.sh, PCREC=<tree>/build/pcrec, cwd fresh dir VERIFY/r1_<tree> (4 compiles).
- subject: `EXTRA-PAIR`; a.c has 2 `^#undef` (396 `#undef RX_MF1_WV`, 404 `#undef RX_MF1_WL`) -> count != 1 -> UNREACHED (expect ONE-PAIR).
- unitA, b0, base: `ONE-PAIR`; 1 `^#undef` (396 RX_MF1_WV).
Other REACH probes at the subject counting `#undef`/`#define RX_MF*_WL` lines: only S1720 (`grep -c "^#undef RX_CUT"`, unrelated name) and S440 (`#define RX_ENGINE`, unrelated). S5892 is the only one on the WL pair.

### 2. ROWS-2 (READERS clause) -- HOLDS
Copied ROWS/bin/readers_probe.py, run on the subject: baseline green; `#define EMIT(o) kit_compiler_block(...)` used from decide(): green; writer stored in `static const struct row rows[]` and called through `rows[0].w(...)`: green; controls red: non-static array call, helper in window_find.c, src/gen call. Reading check_readers (compiler_agnostic_check.py:204-229): only `\bkit_compiler_block\s*\(` matches are counted, and any such line starting `#define` or `int kit_compiler_block(` is skipped, so a wrapper's define line and a bare-name pointer (no `(`) are never seen, and EMIT(...) does not name the writer.

### 3. ROWS-4 (simd_floor_check WL admission (3)) -- HOLDS
Copied lintone.py; pattern `\d{8}` --no-captures, levels x86-64, x86-64-v3, armv8-a (6 compiles). Original: `wl_admitted=['RX_MF1_WL'] issues=0`, control `RED (rejected)` at all three. MUT `if name[:-2] + 'WV' not in walks:`->`if False:`: identical output (issues=0, control RED (rejected)) at all three: nothing notices (3) deleted. Contrast MUT (2) `if not tcut[:at1].endswith(block):`->`if False:`: control `NOT rejected []` at all three (so (2) is guarded). Note "RED" there means the control plant was rejected, i.e. the check passes.

### 4. SHAPE-1..5 -- HOLDS (each as stated, at the text/gate level; SHAPE-1's "reads past the window" consequence not run, 0 compiles)
Text sims (copies not needed, they read the cached texts): `python3 -I SHAPE/mut/{simU,simA,sim}.py`. Mutants via a copy of runner.py over a COPY of the cache (VERIFY/shape/cache; "COMPILES 0" every run), 8 mutants x 3 trees (subject --every 200, S6075 and V2 --every 100000).
- SHAPE-1 (simU): `\d{8}` bound `rx_mf1_c + 7 < rx_mf1_n` -> `rx_mf1_c < rx_mf1_n` in the WL block (2 arms portable, 3 at armv8-a). Original: 1 problem, "the default with its loop block cut and its use replaced by the #else arm is not the deny's text (li..."; undo deleted (m2_undo): `[]`. Whole-form m2_undo: subject RC 0, 51 passed 0 failed; S6075 RC 1 (45 failed, same as original); V2 RC 1 (24 failed, same as original). Holds.
- SHAPE-2 (simA): one-arm bound cut, GUARDED adjusted, at armv8-a, x86-64, x86-64-v3: orig 1 problem "RX_MF1_WL: the one-arm WL pair is not the #else line's byte copy"; o1_copy: 0 at all three. Whole-form o1_copy: subject RC 0 (51/0), S6075 and V2 unchanged from original. Holds.
- SHAPE-3 (sim B + runner): pair dropped at armv8-a and x86-64: orig 1 problem "a vector level's walk is in force and the one-arm WL pair does not stand directly after the block (the PLACE CLAUSE, R-7)"; vec_nopair 0. Whole-form vec_nopair: subject RC 0 (51/0), S6075 RC 1 as original (45 failed), V2 RC 0 (51 passed, vs orig V2 RC 1, 24 failed): only the out-of-tree V2 plant catches it. Holds (the claim that the in-tree controls run at the portable layout only was not separately re-read).
- SHAPE-4 (sim C, C'): same `#undef/#define RX_MF1_WV` between block and use in both texts, armv8-a and portable: orig 1 problem "the walk macro RX_MF1_WV is redefined between the WL block and its use"; redef_clause 0 at both. Whole-form redef_clause: subject RC 0 (51/0); ctl_redef_after_use (control plants the redefinition after the use): subject RC 0, S6075/V2 unchanged. Holds.
- SHAPE-5: folded_msg on S6075: `bound folded` lines 32 -> 0, `design's literal` 32 stays, S6075 still RC 1 (14 passed 45 failed, same as original). class_check (clause `wcls ... wl_class(wtxt) != wcls[0]` -> False): subject RC 0 (51/0), S6075/V2 unchanged. S6075's row has SAB_SUITES='simdfloor', SAB_EXPECT=DETECTED (rc only). Holds.

### 5. CONTRACT-1 (1.27) -- HOLDS (the figure), count of cells above 1.27 differs
Own computation from docs/dev/lanes/r67time_result/cells.tsv: per cell the mean of the four placement columns (the rule: lowest round per placement, then mean of four; column 4 already is the lowest of 4 rounds at each placement), N/O.
- max over natural texts (prose log source records; adding `short` changes nothing): 1.5333 (g0075 log); next 1.3433 (g0075 records), 1.3391 (g0075 prose), 1.3220 (g0088 source). Cells above 1.27 in the natural set: 14 (critic said 20: count differs, the max and the point do not).
- max over the 13 loser cells (g0018, g0023, g0034, g0038, g0059 as r69why read them): 1.2662 (g0018 prose), 1.2659 (g0023 prose), 1.2619 (g0034 log). cause.md RESULTS "N/O now (night)" column: max 1.266 (g0018 prose, g0023 prose), 1.262 (g0034 log).
So 1.27 = 1.266 rounded = the loser-cell maximum; it does NOT match the natural-text maximum (1.53). The comment's "on natural text" reading is not what cells.tsv shows.

### 6. CONTRACT-2 (649 to 718 bytes) -- HOLDS
Sentence (docs/spec/tuning.md §2.67¶3): "649 to 718 bytes a window search that walks (median 676, over the 365 such searches of R-67's census, at `-p rx`; ...); it grows with the chosen position's byte set only, never with the window's width."
rx.c bytes, subject, `-p rx --features all --no-captures`, default vs `--memfn=no-walk-loop` (kit/emit.sh; 6 compiles):
- `[a-z][QXZ][a-z][a-z]`: 13494 - 12771 = 723 (> 718)
- `[a-z][QXZ_][a-z][a-z]`: 13549 - 12805 = 744 (> 718)
- `\d{8}`: 13822 - 13147 = 675 (inside, near median 676)
Header `Pattern:` lines checked (e6d_1). The sentence is a census range; two covered shapes exceed it. (The sentence does say "over the 365 such searches of R-67's census", so it is accurate for that census; the claim holds as "not the cost of every site the rule covers".)

### 7. IDENT-2 (control-shape line) -- HOLDS
cblock_identity.py main(): the `print('control-shape: the differing pairs %s the cond-rows ...')` (line 117) is unconditional, between the `cond-rows` print (line 116) and the `cblock: COMPLETE` print; no mode flag guards it. IDENT/proof/run.log (the re-run, 3870 pairs, differ 0) ends `cond-rows 1414 ...` / `control-shape: the differing pairs are NOT the cond-rows (differ-only 0, cond-only 1414)` / `cblock: COMPLETE ... counts-equal Y floors-held Y`. docs/dev/lanes/r69build_evidence/cblock_identity.txt: `## PROOF` (lines 13-25) goes `cond-rows 1414 ...` (24) straight to `cblock: COMPLETE ...` (25): no `control-shape:` line; the only one is line 39, under `## CONTROL`, ("ARE exactly ... differ-only 0, cond-only 0"). So PROOF is not the script's verbatim output (a line was dropped, or another script version). Not re-run (7,740 compiles). The "NO normalisation" / stderr DIR rewrite and control over-determination parts of IDENT-2 were not verified.

### 8. EMIT-3 (gcc inlining flip) -- HOLDS (direction and tail-call counts; absolute asm line counts differ from the critic's)
kit/emit.sh unitA|subject, `--no-captures`, default flags (4 compiles); `gcc-16 -O2 -S -w -I D -o x.s D/rx.c` under watchdog; `grep -c "b<TAB>_rx__search$"`. Pattern headers checked (abi 124 unitA, 126 subject).
- `(?:[.!?])`: unitA tailcalls=2, 780 asm lines; subject tailcalls=0, 838 lines (+58, +7.4%).
- `[^ac]`: unitA tailcalls=2, 778 lines; subject tailcalls=0, 834 lines (+56, +7.2%).
The critic's 632->678 / 630->678 line counts are not reproduced (my artifacts carry no pun.def; the absolute numbers differ, the +7% and the 2 -> 0 tail-call flip match). Directional only: arm64 gcc-16, not Linux gcc 15.2.

## PROBED-AND-HELD

(nothing beyond the item checks above; budget: about 25 pcrec compiles, 4 C builds)

## End

VERIFY COMPLETE
