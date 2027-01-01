# r70why cause.md: why the rotated walk (R-70) loses 32 gcc cells, and clang's short-subject losses

Lane r70why (opus), R-0. Sources: the night run `lane/r70time-linux` 907d5f414 (`r70_evidence/linux/`), the frozen rule
`r70time_rule.md`, the population `r70_evidence/time/pop.tsv`. Every figure is labelled MEASURED (the night's times, or a hand
timing named here), COUNTED (the walk's own counts, `cnt.py`: the C program's behaviour, no clock), or READ (machine code).

## 1. What the night says, per cell (MEASURED + COUNTED; `cells.py`, `cnt.py`, `fit.py`, `model.py`)

The one change under test is the DELEG_LMHIT walk line, `while (C) lo++;` (B, the deny) against `if (C) do lo++; while (C);`
(N). The walk is entered once per landmark candidate (`entries`) and walks `walked` bytes in all (cnt.py wraps the ONE line
in counters; the rows' own N text, the night's flags, the night's texts from r70t.text_set).

- **The walk's own cost a byte is the `none` text** (one call, one entry, 4,096 bytes walked). gcc: N is 1.01 cycles a byte
  on every row (median 1.01); B is 1.0 (25 rows), 2.0 (210), 2.5 (45), 3.0 (187) or 4.0 (73) cycles a byte. clang: B and N
  both 1.0 on all 540 rows with a walking `none` (16 rows' fill is a landmark: every entry walks 0 bytes there).
- **The walk's share of the texts** (walked bytes / text bytes, median over rows): prose 0.990, log 0.990, source 0.989,
  records 0.982, shfox 0.977, shmix 0.981, none 1.000; **dense 0.667, shdense 0.677**. Entries a byte: natural texts
  0.010-0.018, shfox/shmix 0.054, **dense 0.250, shdense 0.290** (dense p90 0.364). Walk length an entry: natural texts tens
  to thousands of bytes; **dense 1 to 4 bytes**.
- **N - B against the counts, gcc.** With b_row = N - B on the row's own `none` (cycles a walked byte, median -1.50) and ONE
  constant a for an entry (the median over 1,825 cells with >= 0.05 entries a byte: **a = +4.3 cycles an entry**, p10 2.0,
  p90 8.2), the model `a * entries + b_row * walked` predicts 25 of the 31 judged LOSS cells (M4510456333 `none` has no
  walking `none`), with 126 false alarms over 4,608 cells; the 6 it misses are predicted over 0.10 cycles a byte but under
  5 % of a slow B (17-19 cycles a byte) or, for M341144fab5/M83343ce7be dense, at +0.00.
- So on gcc, **N saves (B_none - 1) cycles a walked byte and pays a few cycles every entry.** N loses where the walk is
  entered often and walks little: it loses when walk/entry < a / (B_none - 1). That is the dense texts (1-4 bytes a walk)
  of the rows whose B walks at 2 or 3 cycles a byte, and EVERY entry-heavy text of the 25 rows where B already walks at 1
  cycle a byte (there N has nothing to save).
- The two rows that move by 0.5 cycles a byte in all four groups (M84afe98c2a, M9d928b2e52, `(?<=[0-9a-f])x(?=[a-z_])`):
  dense is `X x X x ..`, 2,049 entries each walking exactly 1 byte (h1 = 2,048). B walks at 3.007, N at 1.016 a byte.
  Per 2-byte period B spends 10.02 cycles, N 11.02: N saves 1.99 on the walked byte and pays **+2.99 on the entry**.
- The losers by B's walk cost (gcc `none`): B at 1.0: F4084ab1910, Fa190e9e742, Fbd6dcf72ca, M5424f22326, Md05ed32ade,
  (F75de44b8e0 1.21); B at 2.0: Ff7b6ad8634, M11625008f3, M131b132db4, M17bc6e42cf, M22fe143c0f, M341144fab5, M4b37bd020a,
  M83343ce7be, Mb2d34219de, Md120851a77, Md979c74bec, Me47070469d; B at 3.0: M84afe98c2a, M9d928b2e52. No loser has
  B at 2.5 or 4.0. M4510456333 (`(\w+)\s(\w+)`) loses on `none`, where its fill is a landmark and every entry walks 0 bytes
  (+0.44 cycles an entry).
- **clang.** B already walks at 1 cycle a byte, so N saves nothing on any text. On shfox/shmix the residual N - B is
  **+2.6 to +2.9 cycles a CALL** (median; cells of 8-40-byte subjects, 165-588 calls a 4 KB text), and on dense, which has
  as many entries but ONE call, the residual an entry is -0.11. So clang's cost is per call, not per entry.

## 2. The machine code (READ; x86 gcc 15.2 and clang 21, the night's timed objects)

Source: main's run of `linux_cmd.sh` (271acb399), lane/r70why-linux 86831002c, `r70why_evidence/linux/r70why_asm.tar.xz`.
`same-gcc.txt`/`same-clang.txt`: gcc -O2 -c and clang -O2 -c of the night's .c disassemble to the night's TIMED .o on
1,112 of 1,112 (row, arm) each, so the -g -S read here IS the timed code. jumps.py (taken jumps a byte, steady loop): gcc
B 2.00 on 531 rows, 1.00 on 25; gcc N 1.00 on 556; clang B and N 1.00 on 556.

**gcc N (M84afe98c2a `tn.s`, line 280 = the walk):** the guard is the top of the outer loop (`.L4`: load, `cmpb $0,
(landmark_bytes,%rax)`, `je .L7`). The do-while is placed OUT OF LINE, after the function's `ret`:
`.L95: movzbl; cmpb; jne .L94` / `.L7: addq $1; cmpq; jb .L95; jmp .L47(return 0)` / `.L94: movq %rdx,%r13; jmp .L6`, and
`.L6` is the hit path (the rewind), which sits right after the guard. A walk of k >= 1 bytes is therefore the guard's `je .L7`
taken, `jb .L95` taken, (k - 1) times (`jne` not taken, `jb` taken), then `jne .L94` taken and `jmp .L6` taken: **k + 3
taken jumps**. An empty walk (the guard finds a landmark) is 0 taken jumps: it falls into `.L6`.

**gcc B (M84afe98c2a `ta.s`):** gcc FUSED the walk with the outer loop's resume. `.L4: movzbl; leaq landmark_bytes; movq;
addq $1; cmpb; je .L6` / `.L6: cmpq %r14,%r10; jb .L4`, and every `landmark_position++; continue` of the candidate paths jumps
to `.L6` (lines 302 and 332 land there). A walked byte is 2 taken jumps (`je .L6`, `jb .L4`). The stop (a landmark) is the
`je` not taken: it FALLS THROUGH into the hit path. **A walk of k bytes is 2k taken jumps.** This is B on 531 rows (jumps.py
2.00). On the other 25 rows (e.g. M5424f22326 `ta.s` line 311), B is a tight loop `.L29: cmpq; jnb; .L28: movzbl; movq;
addq; cmpb; je .L29` (1 taken jump a byte), whose stop also falls through. **A walk of k bytes is k taken jumps.** N there has
the same out-of-line shape as above (`je .L29`, `jne .L156`, `jne .L155`, a trampoline back): k + 3.

**So N - B in taken jumps, a walk of k >= 1 bytes: 3 - k where B walks at 2 jumps a byte, +3 where B walks at 1; 0 for an
empty walk.** On the night's texts (`jumpmodel.py`: N - B jumps a unit = 3 * (entries - empty walks) - (J_B - 1) * walked):
30 of the 32 LOSS cells have N - B > 0 jumps, with 794 false alarms of 4,752 cells. Cells over 0.10 jumps a byte: 597,
measured N - B median +0.034 cycles a byte; the rest: median -1.001. The jumps are necessary for a loss, but they are not
sufficient: a taken jump is not a fixed number of cycles once the candidate path is long. The 2 LOSS cells with N - B <= 0
jumps: M341144fab5 and M83343ce7be dense (+0.00: every walk there is 3 bytes, equal jumps), +0.22 cycles a byte measured:
NOT EXPLAINED by the jumps (the register allocation of the candidate path differs between the arms; not read further).

Why B is 3 or 4 cycles a byte on many rows with 2 jumps a byte (M84afe98c2a 3.0, Ja71d852c9 4.0), and N is 1.0 with 1 jump
and 4 instructions: B's fused loop is 8 instructions with the `leaq` of the table REMATERIALISED each byte (register
pressure: the outer loop's live values). That the extra cycle or two is this, and not the placement, is NOT READ (a hypothesis).

**clang 21 (both arms 1 jump a byte):** clang already rotates B's loop. N's text changes nothing a byte and adds a cost
per CALL (section 1: +2.6 to +2.9 cycles a call on shfox/shmix, -0.11 an entry on dense). READ in section 2b below.

## 2b. clang 21 x86 (READ; F284011fad7 `[a-f]+[0-3][0-9]{2}` -i, the worst shfox loser, x1.62; `linux/` s/clang/)
- **The walk an entry, the same in both arms.**
  - B: `.LBB1_7: movzbl; cmpb; jne .LBB1_9; incq; cmpq; jne .LBB1_7`. That is 1 taken jump a byte and 1 at the stop: a
    k-byte walk is k + 1 taken jumps, and an empty walk is 1.
  - N: the guard `cmpq; jae; movzbl; cmpb; je .LBB1_24`, then the loop `.LBB1_25: cmpq %rbx,%r14; je (end); movzbl 1(..);
    incq; cmpb; je .LBB1_25`, then `jmp .LBB1_10`. A k-byte walk is k + 1 taken jumps, and an empty walk is 0.
  - So clang's N costs no more an entry, and 1 jump less on an empty walk. This agrees with dense's -0.11 cycles an entry.
- **The call, different** (everything below is executed once a call, before the first byte is tested):
  - N's prologue (six `push`) moved ABOVE the trivial-argument tests. In B they sit after them (shrink-wrapped), although every
    timed call goes past those tests in both arms.
  - N spills the subject length (`movq %rsi,-8(%rsp)`), reloads it and rematerialises the table address (`movq -8(%rsp),%rsi;
    leaq landmark_bytes`) at every candidate resume (`.LBB1_5`).
  - N precomputes the out-of-line loop's end (`leaq -1(%rsi),%r14`), sets up two more registers, and enters through a taken
    `jmp .LBB1_6`.
  - B enters its walk by falling through.
  N's per-call path is about 5 instructions and one taken jump longer. clang rotated B's loop itself, so N's text only changes
  the register allocation around it.
- Cause, as far as the code shows it: the per-call setup and spill above (+2.6 to +2.9 cycles a call MEASURED; which of these
  instructions carries the cycles is NOT READ). Not checked by a one-change timing, which R-0 does not ask for on clang, and
  clang decides nothing. These cells are on VOID texts: the night's null (B against B2) is itself over 3 % there.

## 3. Predictions (written BEFORE any hand timing; committed before timing_cmd.sh runs)

THE TEXT CHECK (`plan_text.tsv`). The ONE change is the dense text's fill run, K bytes between words (the night's dense is
K = 1; `mktexts.py`, dense1 equals the night's dense byte for byte on all 8 rows). Everything else stays the night's: the
timed binaries x0..x3, the driver, the pin. Walk length an entry, COUNTED (`data/cnt_denseK.tsv`): M84afe98c2a walks exactly
K bytes; the others walk K + 0.5 .. K + 2. Figure: N - B in cycles a byte, the median over placements 0-3. "Linear model" =
`a * entries + b_row * walked`, where b_row is the row's night `none` N - B and a is fitted to its night dense (K = 1) cell:

| row (B_none) | a | K=0 | K=1 | K=2 | K=3 | K=5 | K=8 |
|---|---:|---:|---:|---:|---:|---:|---:|
| M84afe98c2a (3.0) | 2.99 | +2.99 | +0.50 | -0.33 | -0.75 | -1.16 | -1.44 |
| Md120851a77 (2.0) | 2.47 | +1.32 | +0.40 | +0.00 | -0.21 | -0.45 | -0.62 |
| M131b132db4 (2.0) | 5.48 | +2.71 | +1.36 | +0.74 | +0.37 | -0.03 | -0.33 |
| M11625008f3 (2.0) | 2.97 | +0.99 | +0.33 | +0.00 | -0.19 | -0.42 | -0.59 |
| M5424f22326 (1.0) | 1.79 | +0.60 | +0.45 | +0.37 | +0.31 | +0.23 | +0.17 |
| F4084ab1910 (1.0) | 0.55 | +0.14 | +0.11 | +0.09 | +0.08 | +0.06 | +0.05 |
| Ja71d852c9 (4.0, control: gains on dense) | 3.50 | +0.25 | -0.83 | -1.37 | -1.69 | -2.07 | -2.34 |
| M4149835c09 (2.0, control: holds on dense) | 2.37 | +0.50 | +0.04 | -0.21 | -0.36 | -0.53 | -0.67 |

- **P1 (the night reproduced):** dense (the night's file) and dense1 each within 0.05 cycles a byte of the night's N - B on all
  8 rows; `none` within 0.05 as well.
- **P2 (the cause is the walk length; rows whose B walks at 2-4 cycles a byte):** for M84afe98c2a, Md120851a77, M131b132db4,
  M11625008f3, Ja71d852c9 and M4149835c09, N - B falls with every step of K from 1 to 8. Its sign turns from loss to gain:
  at K = 8, N gains over 5 % on all six. M84afe98c2a turns at K = 2, and the others by K = 5 (the K=5 column's sign, with M131b132db4
  at most +0.10).
- **P3 (no saving where B already walks at 1 cycle a byte):** M5424f22326 and F4084ab1910 show no gain over 5 % at any K. The
  N - B an ENTRY ((N - B) * bytes / entries) stays within 50 % of its K = 1 value for K = 1..8.
- **P4 (the linear model):** every K >= 1 cell within 0.25 cycles a byte of the table. This is EXPECTED TO FAIL in part: the night's
  entry cost grows with B's walk cost (median 0.4 at B 1.0 up to 6.2 at B 4.0, section 1), so a one-byte walk does not cost B
  its full steady-state rate. P4 tests whether the model is the mechanism or only a summary.
- **P5 (K = 0, the empty walk; two readings):** M84afe98c2a dense0 is `XxXx..`. Every entry walks 0 bytes, so only the walk's
  GUARD runs, in both arms.
  - If N pays on EVERY entry (H-entry), N - B is near the table's +2.99.
  - If N pays only when a walk runs at least one byte (H-pass), N - B is within +-0.50. M4510456333's night `none`, with every
    entry walking 0 bytes, showed +0.44 an entry, so **H-pass is predicted**. P5 HOLDS for H-pass when dense0 is within +-0.50
    on M84afe98c2a.
- **P9 (the jump reading, written after the x86 read, before timing):** M84afe98c2a walks exactly K bytes and its B walks at
  2 jumps a byte, so N - B = 3 - K taken jumps an entry. N - B changes sign BETWEEN K = 2 and K = 5: it is > 0 at K = 2 and
  < 0 at K = 5, with K = 3 within +-0.10 cycles a byte. (P2 says the sign turns at K = 2, from the cycles model. P9 and P2
  disagree at K = 2, and the run decides between them.) For M5424f22326 and F4084ab1910 (B 1 jump a byte), N - B is +3 jumps
  an entry at every K, so N - B an entry is positive at all K (P3).

THE CODE CHECK (`plan_code.tsv`). The ONE change is to the night's tn.c at the walk line only.
- `plain`: B's line under N's prefix.
- `exp1`: N with its guard written `if (__builtin_expect(C, 1))`.

Rows: M84afe98c2a, M131b132db4, M5424f22326, F4084ab1910 and Ja71d852c9; texts dense, none, dense3, log and shfox.
- **P6 (the pipeline's control):** `plain` - B is within 0.05 cycles a byte, or within that cell's own |tb - ta| if that is
  larger, on every cell. A variant object linked in N's place times as B.
- **P7 (the cause removed):** the stop path of `exp1` is READ from its own `var/ID/exp1/tn.s` after the run, before its figures.
  P7 is JUDGED only if that code stops by FALLING THROUGH into the hit path (no taken jump at the stop) and walks at <= 1 taken
  jump a byte, as gcc-16 arm64 does for it (Mac, directional). Then on every row's dense and dense3 cell, `exp1` - B is at most
  +0.05 cycles a byte (the loss is gone), and on `none`, `exp1` is within 0.05 of N (the gain is kept). If the code has
  another shape, P7 is NOT JUDGED: the variant did not make the one change.
- **P8:** under P7's condition, the two night losses on natural or short texts among these rows go as well: `exp1` - B is at
  most +0.05 on F4084ab1910 log and on M5424f22326 shfox.

## 4. RESULTS (the hand timing; judged AS WRITTEN)
Run: main's box, lane/r70why-linux c621472fe, `r70why_timing.tar.xz` sha256 d24fb73d5fcaa921..e671 (checked), 19:58-20:10,
load 0.85 at start and 1.16 at end, gcc 15.2, `tcheck COMPLETE`. Figures: `timing/tread.txt` (medians over placements 0-3,
cycles a byte); raw: `timing/times.tsv`.

| prediction | outcome |
|---|---|
| P1 night reproduced | REFUTED as written: 6 of 8 rows within 0.05 on dense and dense1, all 8 on `none`; M131b132db4 dense +1.08 (night +1.36) and M5424f22326 dense +0.76 (night +0.46), Ja71d852c9 dense -0.886 (night -0.830, 0.056 off). Both big misses lie inside the night's own group 1 (placements 0-3: M131b132db4 N 13.826 / B 12.744, M5424f22326 N 3.788 / B 3.516): a placement subset, not a new effect |
| P2 the sign turns with the walk | REFUTED as written. N - B falls with every K on M84afe98c2a, Md120851a77, M11625008f3, Ja71d852c9 and M131b132db4, and gains over 5 % at K = 8 on four of them (M84afe98c2a -40 %, Md120851a77 -19 %, M11625008f3 -24 %, Ja71d852c9 -48 %). But M131b132db4 still LOSES at K = 8 (+0.31, and +0.46 at K = 5), and M4149835c09 is not monotone (K = 2 +0.37) and gains only 1.4 % at K = 8 |
| P3 no saving where B is at 1 jump | first clause HOLDS: M5424f22326 and F4084ab1910 gain at no K. Second clause REFUTED: F4084ab1910's N - B an entry (0.55 at K = 1) leaves the 50 % band at K = 3, 5, 8 (1.56, 0.19, 1.67; the differences are 0.02-0.22 on a B of 7.6-17 cycles a byte); M5424f22326 stays in the band (1.76-3.30 against 2.93) |
| P4 linear model within 0.25 | REFUTED, as expected: 28 of 40 cells. M131b132db4 keeps +2.7..+3.1 cycles an entry at EVERY K, where the model wanted the walk's -1 a byte: its saving on `none` (-0.99 a byte) does not appear on walks of 1.75-8.7 bytes. NOT EXPLAINED |
| P5 the empty walk, +-0.50 (H-pass) | REFUTED as written. M84afe98c2a dense0: N - B = **-1.00** (N faster: 7.016 against 8.015). H-entry (+2.99) is refuted much more strongly: an empty walk costs N nothing extra. The jump reading gives both arms 0 taken jumps there, so it does not explain B's extra cycle an entry (B's fused loop has 3 more instructions: `leaq` of the table, `movq`, `addq`) |
| P9 jump reading, the sign between K = 2 and 5, K = 3 within 0.10 | REFUTED: M84afe98c2a K = 2 -0.02 (predicted > 0), K = 3 -0.57. The sign turns at K = 2, as P2's cycles model said. A taken jump is worth well under a cycle where B's loop is slow anyway; the jump count gives the direction, not the crossover |
| P6 `plain` = B | REFUTED by one cell of 25: F4084ab1910 shfox +0.063 (that cell's own \|B2 - B\| 0.058). The other 24 are within 0.05 or their noise, the largest being 0.041. The variant pipeline times as B |
| P7 `exp1` removes the loss (judged where its code falls through at the stop) | READ first (`timing/*.exp1.s`; var/ID/exp1/tn.s): jumps.py gives `exp1` 1.00 jumps a byte on all 5 rows. The stop FALLS THROUGH into the hit path on M84afe98c2a (`.L4: movzbl; cmpb; je .L92` / `.L92: addq; cmpq; jnb .L47`, then back into `.L4`), M5424f22326, F4084ab1910 and Ja71d852c9. On M131b132db4 the stop is a TAKEN `jne .L55` (the loop is `.L22: movzbl; cmpb; jne .L55; addq; cmpq; jb .L22`), so P7 is **NOT JUDGED** there. **HOLDS on the 4 judged rows.** dense: M84afe98c2a -0.50 (N +0.50), M5424f22326 -0.01 (N +0.76), F4084ab1910 -0.33 (N +0.12), Ja71d852c9 -2.01 (N -0.89). dense3: -1.25, +0.04, -0.05, -2.40, all <= +0.05. `none` within 0.05 of N on all 4 (1.008, 1.009, 1.009, 1.021 against 1.017, 1.014, 1.018, 1.014). Not judged, M131b132db4: dense +0.37 (N +1.08), dense3 +0.13, none 1.093 |
| P8 the natural/short losses | HOLDS: F4084ab1910 log +0.016 (the night +0.336), M5424f22326 shfox -0.009 (the night +0.139) |

**The mechanism: CONFIRMED by one change.** The loss comes from the path N's out-of-line loop takes to enter and leave a walk,
not from the rotated loop itself. `exp1` changes only the guard's branch hint. gcc then places the same one-jump-a-byte loop
inline, with a stop that falls through. On the four rows where the code has that shape, every dense, dense3, log and shfox loss
is gone, and the `none` gain is kept. M131b132db4, where `exp1` still stops by a taken jump, keeps about a third of its loss.
What is NOT EXPLAINED: the size of the effect on the rows with a slow B (B's per-byte cost on `none` does not carry over to
short walks: P4, P5), and M131b132db4's constant +3 cycles an entry.

**`exp1` on clang: NOT READ on clang 21.** The timing compiled gcc only, and the Mac has no clang 21 for x86 Linux (Homebrew
clang 23 and Apple clang 21 give different shrink-wrapping: both shrink-wrap BOTH arms, unlike Linux clang 21's N).
`clang_exp1_cmd.sh` is the compile-only command that reads it on main's box (6 rows, minutes).
