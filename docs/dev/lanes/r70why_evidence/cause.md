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

PENDING main's compile-only run (`linux_cmd.sh` at 271acb399).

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
