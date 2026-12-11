# VERIFY: r216 memfn-classjump

## Verdicts


### V1 SOUND-1, PREMISE-2, SIM-5 — HOLDS
Subject §1.4 (quoted): "SF_UNIFORM_WINDOW: every plan position in [wlo, whi] tests the SAME set".
- D-hors at W (72ac356ea; `-o FILE` writes FILE as given, so I used `.c` names; `Pattern:` headers checked):
  `W/build/pcrec -p rx -o verify/e/v1_1.c --pattern '[0-9a-f]{8}[\s\S][0-9a-f]{7}'` -> `RX_DFA_SCAN "cover"`,
  `static const unsigned char rx_mf1_sh[256]` (non-members 7, hex 1), probe `rx_mf1_s[rx_mf1_c + 15]`, test offsets
  0..7, 9..14 (no `rx_mf1_c + 8`). `... -o verify/e/v1_2.c --pattern '[0-9a-f]{12}(?s:.)[0-9a-f]{12}'` -> cover,
  `rx_mf1_sh[256]` (non-members 12, hex 1), probe `+ 24`, test offsets 0..11, 13..23 (no `+ 12`).
- The window spans the untested offset: the sh values alone are ambiguous (7 = 15 - 8 = also the length of [9, 15]),
  so I read the code: known.c:630 `cover_window` states span 0 as `pcrec_memfn_wspan(cx, &sp[0], 0, e->k, ...)`
  (core [0, k)), and window_efind.c `hors_window` returns that span's core (`a = sp->start + sp->core_lo, b = a +
  core_len - 1`) when it holds the stop: window [0, 15] (K 16) and [0, 24] (K 25). `hors_table`'s loop stops at
  `!tested` (offset 8 / 12), which is the 7 / 12. So both are D-hors sites, K >= 16, every PLAN position tests hex:
  the fact as worded holds.
- Hand-execution of §2.3's text (`verify/w/v1_hand.py`, J-loop, miss named x, C = x + 1 - wlo, TEST 1) on
  `0123456789ab-0123456789ab`: printed `python re: (0, 25)`, `back-walk miss at x=12 ('-') -> C=13`, `text: None`.
  A real match is lost.
- SOUND's splice harness re-run on copies (`verify/w/bj.py`, `drv.c`; artifacts re-rendered by me with `-p ro` /
  `-p rj`; `python3 -I bj.py p_rj.c s.c rj 0 WHI WHI SPELL`; `gcc-16 -O1`; `t 0123456789abcdefZ 20000 80`):
  | site | J-loop | J-front | J-rev |
  |---|---|---|---|
  | `[0-9a-f]{8}[\s\S][0-9a-f]{7}` (whi 15) | runs 36994 mismatches 6421 | 6421 | 6421 |
  | `[0-9a-f]{12}(?s:.)[0-9a-f]{12}` (whi 24) | runs 27329 mismatches 3573 | 3573 | 3573 |
  | control `[0-9a-f]{16}` | runs 42392 mismatches 0 | 0 | 0 |
  First mismatch (site 1): `ref=1[40,56] jump=1[49,65]`. SOUND's totals (36,994 / 6,421 each) reproduce exactly;
  the control is the same driver at 20,000 subjects (SOUND's 426,900-run control used more trials; not re-run at that
  size). The check can fail (it does on the hole sites) and can pass (control).

### V2 SOUND-2 — HOLDS
- Text (subject §2.3, read in RD/R/subject): J-loop "a `while (q > lo && IN(S[q - 1])) q--;` loop with remember"
  (exits with S[q - 1] the miss) and HEAD "Its failure exit is `{ G = C + whi + 1; C = q + 1 - wlo; continue; }`"
  (treats q as the miss). Two conventions in one text shape: confirmed by reading.
- Re-run on copies: `python3 -I verify/w/bj_lit.py p3_rj.c s_lit.c rj 0 15 15 loop` (site `[0-9a-f]{16}`; the
  spliced exit reads `rj_mf1_c = q + 1 - (0)`), `gcc-16 -O1`, `t_lit 0123456789abcdefZ 20000 80` ->
  `runs 29022 mismatches 8773` (first: `ref=1[7,23] jump=1[8,24]`). Control, same site/driver with `rj_mf1_c = q - (0)`
  (bj.py): `runs 42392 mismatches 0`. SOUND's figures (159,051 / 76,335) were at a larger trial count; mine at 20,000
  subjects n < 80 give the same direction (a one-off-by-one resume, skipping a match one to the right).

### V3 SOUND-3, SOUND-4 — HOLDS (both latent today, as SOUND says)
(a) SOUND-3:
- window_find.c:254 `wf_find_expr` (W), lines in order: `if (w->srch->state) w->srch->state(rc, &b);`,
  `if (w->strm->state) ...`, `wf_raise(rc, &b);`, `kb_puts(&b, "for (;;) { ");`: LOOP STATE is written BEFORE RAISE,
  so §2.3's `size_t G = C;` is the pre-raise C.
- known.c:630 `cover_window`: span 0 is `pcrec_memfn_wspan(cx, &sp[0], 0, e->k, ...)` (start 0, core [0, k)); the
  side spans are single positions at -1 / k stated only when a context side constrains anything; so every cover
  window today (span 0's core) has wlo = 0.
- finder.c:675 `hors_facts`: `if (!st->hw || st->whi - st->wlo < 1 || st->whi < 0) return;` — no wlo >= 0 test,
  so the window fact admits wlo < 0.
- Hand reasoning matches SOUND's g_init.py (I did not re-run it): at wlo < 0, lo = max(C + wlo, G = C) = C, so
  [C + wlo, C) is never read.
(b) SOUND-4:
- §2.3 HEAD: G is assigned only in `{ C += K; G = C + wlo; continue; }` and the failure exit `{ G = C + whi + 1; ...}`;
  TEST/NEXT carry no G update ("NEXT: S-restart, `C + 1`. Sound with G kept"). Confirmed by reading.
- `W/build/pcrec -p rx -o verify/e/v3.c --pattern '\b[0-9a-f]{16}\b'` -> `pcrec: \b requires module 'assertions'
  (pattern offset 0)`, rc=1: no cover site with a context side (REST) compiles today.
- Count table, one row: copied sound/w/model.c, `gcc-16 -O1`, `model 32 65536 1 per a` -> `A 2161633`, `Dhors
  2161632`, `Jloop 2161632` (32.984/byte), `Jloop+Gprove 131039` (1.999/byte), `Jfront`/`Jrev 2161632`, all
  `matches 0`, no ANSWER-DIFF: SOUND's K 32 / 64Ki row reproduces exactly. Caveat: same program as SOUND's (shares
  its source); the `+Gprove` row differing by 16x shows the count can move.

### V4 SOUND-5, SLOT-3 — HOLDS
- Subject §2.4:268 (quoted): "the forward confirm is V's own `<p>_mf<h>_vs<j>` selector for the stretch [e + 1, r + K),
  not a new function"; :235 "`F-v`, V unchanged (bool): resume at r + 1 with G = e + 1".
- `W/build/pcrec -p rx -fmemfn-simd=x86-64-v3 -o verify/e/v4.c --pattern '[0-9a-f]{32}'` (Pattern header checked):
  `RX_TARGETS "amd64:x86-64-v3"`, `RX_MEMFN_FORMS "span-vector@w32"`, and
  `int rx_mf1_vs0__w32(const unsigned char *rx_mf1_s, size_t rx_mf1_c) { const unsigned char *p = rx_mf1_s + rx_mf1_c;
  size_t i = 0; for (; i + 16 < 31; i += 16) ...; return rx_mf1_vs0__w32_b(p + (31 - 16)); }`: the selector takes
  (S, C) only; its stretch offset (0) and length (31) are compile-time constants. A runtime stretch [e + 1, r + K) is
  not expressible through it.
- window_span.c (W) `s_vwin_holds`: `fd_brow_is(x->w->brow, FD_NAMED_DHORS) && x->k >= WF_VWIN_LO && x->k <=
  WF_VWIN_HI && s_v_ok(x)`; `s_vscan_holds`: `fd_brow_is(x->w->brow, FD_NAMED_R7W) && ...`. V rows hold only under
  the D-hors / R7w finder rows: confirmed.
- No F-v version: `grep -n 'r + 1\|p = r' oracle.sh cj.h cj_comp.h` -> no hit (rc 1). Every forward-fail resume in
  cj.h (:89-92, :136-139, :173-176), cj_comp.h (:140-143, :181-184) and cj_avx2.h (:108, :137) is `p = m + 1; g = p;`
  (F-lane) after `cj_fwd(s, e + 1, r + K, ...)` / `cjc_fwd(...)`, a runtime-range walk. oracle.sh's versions line is
  `B B4 B4b B4f B4h C4a C4b C4c`.

### V5 PREMISE-4, SLOT-4 — HOLDS
- `W/build/pcrec -p rx -fmemfn-simd=x86-64-v3 -o verify/e/v4.c --pattern '[0-9a-f]{32}'` (V4) and
  `... -o verify/e/v5.c --pattern '[0-9a-f]{20}'`: both print `#define RX_TARGETS "amd64:x86-64-v3"`,
  `#define RX_MEMFN_FORMS "span-vector@w32"`, 2 lines with `rx_mf1_sh[` (D-hors's table), and the verify call
  `rx_mf1_vs0(rx_mf1_s, rx_mf1_c)` (V). D-hors + V at the SIMD-on layer today: confirmed.
- finder.c:662-663 (W): "The decision is the OFF variant's (§1.5 rule 1: a proven fact is decided once, and every
  layer inherits it)": a D-jump row first in fd_rows[] would therefore replace D-hors at x86-64-v3 too (inference
  from the code comment + §1.4's "first, ahead of D-hors"; not executed, no D-jump exists).
- Card CJ is SIMD-off only: §4.2:612 "L1 (Linux, at U2): card CJ (§4.3), SIMD-off"; §4.3 CJ claim "(D147: the scalar
  layer accepted on SIMD-off)"; §4.3:627 "arm 3 against today ... at SIMD-off". CJV compares arm 4 vs J@on. No arm in
  §4.3 compares B@on with today's D-hors+V@on: confirmed by reading the card table.

### V6 PREMISE-1 — HOLDS
- `grep -n 'skip' W/memfn/src/window*.c | grep -v window-skip`, readers of the FIELD `w->skip`: window_test.c:31
  (`wf_test_to`: `if ((int)i == w->skip) continue;`), window_span.c:186 (`wf_stretches`: `if ((int)i == w->skip ||
  w->grp[i] >= 0) continue;`), window_span.c:219 (`wf_loop_len`: `if ((int)j == w->skip || ...) break;`, its comment
  "Entry `w->skip` ... end a stretch"); writer window_efind.c:177 `w->skip = w->srch->skip(w);`; init window_plan.c:68
  `w->skip = -1;`; column check window_ren.c:350 (`r->skip`, the row's function pointer, not the field).
- Subject: §6:745 R0 names only "`wf_test_to` drops the range; `hors_skip`/`stop_skip` return a range of one";
  §1.2 S7 names `wf_test_to` and the field. `grep -c 'wf_stretches\|wf_loop_len' class_jump.md` -> 0.
- The consequence PREMISE-1 derives (later stretches never matched via `w->str[si].i == i`) is its reasoning about
  post-R0 code; not executed (no R0 exists). The missing-reader fact itself holds.

### V7 PREMISE-6, PREMISE-11, MEAS-5, SIM-4, SLOT-6 — HOLDS
`W/build/pcrec -p rx -o verify/e/v7_N.c [flags] --pattern P` (Pattern headers checked; D-hors = a `rx_mf1_sh[256]`
table; K read from the non-member shift with the window = span 0's core [0, k), known.c cover_window):
| pattern (flags) | RX_DFA_SCAN | `rx_mf1_sh[` lines | sh values (count x value) | probe |
|---|---|---|---|---|
| `[0-9a-f]{8}` | cover | 2 | 16x1, 240x8 | `C + 7` -> K 8 < JUMP_K_MIN 16 |
| `[0-9a-f][0-9][0-9a-f]{6}` | cover | 0 | — | head `while (C + 1 < N && !(S[C+1] in 48..57)) C++` (B-walk on `[0-9]`) |
| `[0-7]{32}` (default width 32) | cover | 0 | — | head `while (C < N && !(S[C] in 48..55)) C++` |
| `[ab]{1000}` (`--window-search-width=4095`) | cover | 0 | — | — |
| `[0-9a-f]{17}` | cover | 2 | 16x1, 240x17 | `C + 16` -> K 17 |
| `\w[0-9a-f]{20}` | cover | 2 | 16x1, 47x20, 193x21 | `C + 20` -> window [0, 20] spans `\w` and hex: non-uniform D-hors |
Every clause of V7 holds: `[0-9a-f]{8}` is D-hors at K 8 (so a D-jump witness there cannot reach D-jump under
JUMP_K_MIN 16); `[0-9a-f][0-9][0-9a-f]{6}`, `[0-7]{32}`, `[ab]{1000}` are not D-hors sites; `[0-9a-f]{17}`'s window
is K 17 (non-member shift 17 = the full window); `\w[0-9a-f]{20}` is a non-uniform D-hors window.

### V8 PREMISE-7 — HOLDS
- finder.c:117-118 (W): "/* ONE comparator (§1.2 [rev3 D2]): lhs OP key, every threshold a set key. */
  typedef enum { FL_NONE = 0, FL_KEY } fd_lhs;   /* FL_N, FL_E_G: retired (1f) */".
- `cmp_eval` (finder.c:526): only `FL_NONE` (holds) and `FL_KEY` (`fd_value(q, r->id, c->lkey, &a) && fd_value(...
  c->key, &b)`, comment "an FL_KEY compare of two set keys ... The N and E comparators went with R8, R1 and R2").
  `fd_value` = `key_expand` + `fd_lookup`; `key_expand` fills only the `<liner>` and `<kind>` tokens (any other `<..>`
  token returns 0), so no key template can carry the window length K. `fd_stop` (kit.h:809-816) carries set, off, hw,
  wlo, whi, rate, wf: wlo/whi are there, but no row column compares them; the only K-shaped gate in hors_facts is the
  inline `st->whi - st->wlo < 1` test. So "K >= JUMP_K_MIN" has no comparator column in `fd_rows[]` today; it needs
  a new fact bit (set in code beside hors_facts) or a revived comparator: confirmed.
- §1.4's "B is three rows, each in a table that already exists" vs its own bullets naming `wf_memrows[]` and
  `wf_jumprows[]` (`grep -rn 'wf_memrows\|wf_jumprows' W/memfn/src` -> none) and a new form `FF_JUMP`: confirmed by
  reading §1.4 (quoted in V1's source read).

### V9 SIM-1, MEAS-1 — HOLDS (with a within/cross-file split stated)
Raw committed lines (class_jump/out, exactk, ns/B), extracted by grep:
- dtab_g16_2 `d32`: b 0.5041, bf 0.2831, bft 0.2498, b4h4 0.4514, b4h4t 0.4364, c4ah4 0.4559, c4ah4t 0.4102, c4ch4
  0.3726, c4ch4t 0.3546. dtab_g16_1: bf 0.2830, b4h4 0.4516, c4ah4 0.4563, c4ch4 0.3718.
- heads_g16_2: h32 bft 0.2498, b4h4t 0.4492; w40 bft 0.2443, b4h4t 0.3632.
- unroll_g16_2: h32 bt 0.4340, bft 0.2496, b4h4t 0.4358; w40 bt 0.4098, bft 0.2424, b4h4t 0.3637; d32 bf 0.2832.
- comp_g16_2 (no bf/bft arm in this file): d32 c4ah4 0.4557, c4ch4 0.3717; h32 bt 0.4338, c4ah4t 0.4094, c4ch4t
  0.3548; w40 bt 0.4100, c4ah4t 0.3560, c4ch4t 0.2854.
Ratios (head 4, exactk, vs J-front):
| cell | arm | ratio | within / cross |
|---|---|---|---|
| `\d{32}` | b4h4 / bf | 1.60 (r2), 1.60 (r1) | WITHIN dtab |
| `\d{32}` | 4a c4ah4 / bf | 1.61 (r2), 1.61 (r1) | WITHIN dtab |
| `\d{32}` | 4c c4ch4 / bf | 1.32 (r2), 1.31 (r1) | WITHIN dtab |
| `\d{32}` table forms | b4h4t, c4ah4t, c4ch4t / bft | 1.75, 1.64, 1.42 | WITHIN dtab |
| `[0-9a-f]{32}` | b4h4t / bft | 1.80 (heads), 1.75 (unroll) | WITHIN |
| `[0-9a-f]{32}` | 4a / 4c c4*h4t / bft | 1.64 / 1.42 | CROSS (comp / unroll; via bt or direct: same to 0.01) |
| `\w{40}` | b4h4t / bft | 1.49 (heads), 1.50 (unroll) | WITHIN |
| `\w{40}` | 4a / 4c c4*h4t / bft | 1.47 / 1.18 | CROSS |
Script re-runs on copies (verify/s/): `python3 -I vsbf.py` (SIM's; its `*` marks cross-file via B) printed e.g.
`d32 comp c4ch4 vs bf ... 1.31*`, `h32 heads b4h4t vs bft ... 1.80`, `w40 comp c4ch4t vs bft ... 1.18*`;
`python3 -I best.py class_jump/out` (MEAS's) printed `d32 exactk best=bf c4ah4 vsB 0.91 vsBest 1.61 | c4bh4 ... 1.53 |
c4ch4 ... 1.31 | b4h4 vsB 0.90 vsBest 1.60`, `h32 exactk best=bft ... 1.64 | 1.70 | 1.42 | b4h4 ... 1.80`,
`w40 exactk ... 1.47 | 1.48 | 1.18 | b4h4 ... 1.50`, `d64 dlog best=bu ... 1.42 | 1.26 | 1.31 | b4h4 ... 1.60`.
Note: best.py's vsBest for the c4* arms divides comp_g16_2 by unroll_g16_2 (cross-file; MEAS-1 does not mark it);
its `\d{32}` comp figures (1.61/1.31) agree with the within-file dtab figures to 0.01, so the conclusion stands.

### V10 SIM-2 — HOLDS
- Subject §2.5 (quoted): "the SIMD step pays iff c_s · d > c_b · ceil(d / W) + F_r" and "**N = ceil(F / c_s) = 15-20
  bytes** ... **JUMP_V_K_MIN = 2N = 40** (Mac, from B4's largest F; the fits span 30-48)".
- `python3 -I verify/s/v10.py` (brute-force smallest d; c_s 0.4553, c_b 0.7889) printed:
  `F 8.93 W 16: d* 24 2d* 48 | N=ceil(F/cs) 20 2N 40`; `F 8.93 W 32: d* 22 2d* 44`; `F 6.59 W 16: d* 18 2d* 36 |
  N 15 2N 30`; `F 6.59 W 32: d* 17 2d* 34`; `F 10.81 W 16: d* 28 2d* 56 | N 24 2N 48`; `F 10.81 W 32: d* 26 2d* 52`.
  So the inequality's own solution gives 2d* 34-56 against the doc's N-projection 30-48 (40 at F 8.93): the c_b term
  is dropped by N = ceil(F / c_s). SIM-2 (a) holds (its "34-56" = my W 32 low end 34 .. W 16 high end 56).
- F at the dense classes, (b4[t] - b[t]) ns/B x 1 MiB / hits, from committed grid_g16_2.txt and count_run.txt's
  `B back hist` sums (the same method reproduces the doc's own F for `\d{32}` rand: `b 0.0218 b4 0.0332 hits 1339
  F 8.93`): `[0-9a-f]{32}` rand `bt 0.0251 b4t 0.0371 hits 2053 F 6.13 2N 28`; `\w{40}` rand `bt 0.0618 b4t 0.0911
  hits 6339 F 4.85 2N 22`. SIM-2 (c)'s 6.13 / 4.85 -> 28 / 22 reproduce exactly. (The F values are directional Mac
  timings; I re-derived from committed lines only, no clock.)

### V11 SIM-3, MEAS-3 (iii) — HOLDS
- Subject §2.6:449 (quoted): "So **4c iff K < W · F / c_b**" (Mac "16 · 8.9 / 0.79 ≈ 180"; §7 Q-9 "4c where K < W · F
  / c_b (Mac about 180 at W 16"), so the rule picks 4a at K 1000. 16 x 8.9 / 0.79 = 180.3: arithmetic holds.
- Committed comp lines (grep `d1000 (c4ah4|c4ch4) (exactk|hitdense)`):
  round 1: exactk 4a 0.0605, 4c 0.0519; hitdense 4a 0.0435, 4c 0.0555.
  round 2: exactk 4a 0.0604, 4c 0.0520; hitdense 4a 0.0435, 4c 0.0554. Match counts equal per pair (1047, 706).
  So at K 1000 4c < 4a in exactk (0.86x) and 4a < 4c in hitdense (0.78x), both rounds: the choice there is a regime
  trade; the K-only rule cannot pick both.
- SIM-3's per-hit overhead net of counted blocks: copied fsplit.py (+ F.py, p.py; paths re-pointed to verify/s),
  `python3 -I fsplit.py` printed `d32 rand 4a ... non-block overhead/hit 8.88 ns`, `d32 rand 4c ... 7.22 ns`,
  `d32 eng 4a ... 8.12`, `d32 eng 4c ... 6.75`, `d64 rand 4a ... 7.21`, `d64 rand 4c ... 4.94`: SIM-3's figures
  reproduce exactly (and also `d64 eng 3.04 / 1.38`, `d64 dlog 1.44 / 2.51`, `d32 dlog 0.41 / 0.69`). Caveat: these
  residuals depend on SIM's model (cjcount blocks x c_b and scalar loads x c_s subtracted from timing deltas); the
  re-run checks the arithmetic, not the model. The finding's core (the K-only rule contradicted at K 1000 by the
  doc's own committed cells) does not depend on that model.

### V12 SIM-6, MEAS-2 — HOLDS
- Format: cjdrv.c:62 `printf("%-10s %.4f ns/B (min %.4f max %.4f) matches %ld\n", ...)`; classscan/csdrv.c:52 the
  same string. Four decimals of ns/B.
- Committed `\d{1000}` miss cells (round 2): heads_g16_2 dlog b 0.0014, b4h2 0.0019, b4h4 0.0015; nearmiss b, b4h2,
  b4h4 all 0.0005. comp_g16_2 dlog b 0.0014, c4ah4/c4bh4/c4ch4 0.0015; nearmiss b 0.0005, c4ah4 0.0006, c4bh4 0.0005,
  c4ch4 0.0006. Every one has min = max = the printed value.
- The doc's ratios: §2.5 table line 349 `\d{1000}` dlog "**1.36** / 1.07 / 1.07" = 0.0019/0.0014 (1.357) and
  0.0015/0.0014 (1.071); §2.5 item 3 (line 363) "Its worst cells are 1.07 (`\d{1000}` dlog ...)"; item 5 (line 369)
  "dlog 1.01-1.07"; §2.6 table line 428 dlog "1.07 (all)", nearmiss "1.20 / 1.00 / 1.20" = 0.0006/0.0005.
  With each printed value meaning [v - 0.00005, v + 0.00005), the true ratios lie in (1.00, 1.15) for 1.07,
  (1.00, 1.44) for 1.20, and (1.28, 1.44) for 1.36: the cited ratios are within one print quantum of 1.00 (except
  1.36, whose direction survives). Holds as stated.

### V13 MEAS-3 (i), MEAS-4 — HOLDS
- Build of the Linux-shaped input (verify/t13/): `cat out/unroll_g16_2.txt out/comp_g16_2.txt out/heads_g16_2.txt >
  lin_unroll_2.txt` (210 lines carrying ` c4`); `python3 -I class_jump/tables.py lin_unroll_2.txt > tab.txt` -> rc=0,
  `c4 lines: 0 b4h22 lines: 0`. tables.py's `unroll` branch sets `order = ['a', 'dflt', 'b0t', 'b', 'bt', 'bf', 'bft',
  'bu', 'but', 'b4', 'b4t', 'b4h2', 'b4h2t', 'b4h4', 'b4h4t']` and `/bestscalar` only for b4/b4h2/b4h4 (+t): no
  hors, b4h22 or c4* column; linux_job.sh:106-107 renames every round to `lin_unroll_N.txt`, so that branch is the
  one L0 takes. No script in the evidence computes F, c_s, c_b, N, a head minimax or W·F/c_b (tables.py prints only
  ns/B and the ratios above).
- Mutation drill: `grep -v ' bf ' lin_unroll_2.txt | sed -E 's/^(2 g16 d32 b exactk).*/\1 /' > mut_unroll_2.txt`
  (0 bf lines left; 3 blanked `d32 b exactk` lines) -> `python3 -I tables.py mut_unroll_2.txt`: `mut rc=0`,
  `# match-count disagreements: 0`, no message. A deleted arm and a crashed (blank) line pass silently.
- linux_job.sh:78-110 (read): ARMS lists 30 arms; the build loop skips a missing arm (`[ -f "$f" ] || continue`), the
  timing loop skips a missing binary (`[ -x "$t" ] || continue`); the only failure gates are compile/link errors,
  artcheck disagreement (`bad`) and tables.py's rc (match-count only). No count of built/timed arms is asserted.
- time.sh:41 `[ -x "$O/${t}_${a}_$cell" ] || continue`: silent skip, confirmed.

### V14 MEAS-6 — HOLDS
- W memfn/tests/span_forms/cards.py:472 `REGIMES = ["hit-dense", "near-miss", "not-warm", "miss-heavy",
  "short-subject", "random"]` (+ NMI = "near-miss-in", :465). `subject()` (:560-600): hit-dense =
  `out += bytes(ord(rnd.choice(s)) for s in pos) + C6_SEP.get(pat, b"")` with `C6_SEP = {"c6_hexb32": b" "}` (:459), so
  for every CJ pattern hit-dense is whole matches back to back with no separator = the study's `solid`; near-miss =
  the first k - 1 positions then a non-member of the last set (no match); near-miss-in = member runs of length
  [k/2, k-1] then one non-member (no match); random / miss-heavy / short-subject are not run-shaped.
- The study's exactk (cjdrv.c:4, :46): "runs of exactly K class members, each followed by one ' ' (a match per K+1
  bytes)". No cards.py regime builds K members + one non-member: confirmed. (cards.py unchanged between 72ac356ea and
  main cc07c9479: `git diff --stat` empty.)

### V15 MEAS-7 (first two bullets) — HOLDS
- Answer identity of 4a and 4c: class_jump/oracle_run.txt lines 1, 3-6: "versions B B4 B4b B4f B4h C4a C4b C4c x 2
  guard layouts), mismatches 0" at heads default, 0, 1, 4, 7; RD/kit/artcheck_kit.txt: 52 c4a/c4c arm lines, all
  241 lines `mismatches 0`; committed comp_g16_2.txt match counts per (cell, regime, head): c4ah? = c4ch? in every
  pair (e.g. d32 exactk h4 31775 / 31775, d64 hitdense 10951 / 10951, d1000 solid 1048 / 1048; 0 = 0 in every miss
  regime). Both are correct finders, so a plant swapping 4a for 4c (S<TBD-13>, §5.3:701 "the composition rule's row
  picks 4c past W F / c_b"; detector "the CJV card's composition cell; a `rows` census of the SIMD column") changes
  no answer: no G2/oracle witness can see it; only a pinned expected-row file or a timing could. Holds.
- §5.1 G2-JV (quoted): "with K straddling the block widths (15, 16, 17, 31, 32, 33, 64)"; §2.5 JUMP_V_K_MIN = 40 (Mac)
  and arm 4's admission "K >= JUMP_V_K_MIN" (§2.4). 6 of the 7 listed K are < 40, so under the shipped admission they
  render arm 3, not arm 4: holds by arithmetic (no forcing lever is named in §5.1).

### V16 SLOT-1 — HOLDS
- `W/build/pcrec -p rx -o verify/e/v16.c --pattern '[0-9a-f]{32}'` (default flags; Pattern header checked) ->
  `#define RX_TARGETS "none:generic"`. (V4/V5's `-fmemfn-simd=x86-64-v3` compiles print `"amd64:x86-64-v3"`.)
- src/gen/memfn_targets.c:27-32 (W) `simd_rows[]`: `{ 0, 1, ACT_LIST_OFF }, /* a list while SIMD is off: refused,
  never ignored */` and `{ 0, -1, ACT_PORTABLE }, /* SIMD off (the default): the kit's portable target */`;
  memfn/src/targets.def:86 `MF_TARGET(MF_TGT_GENERIC, "generic", MF_NO_FAMILY, ...)`. File unchanged between
  72ac356ea and main cc07c9479 (`git diff --stat` empty). So at SIMD-off every artifact's target is `generic` with no
  family: a per-target (x86/arm64) key is never consulted at the SIMD-off layer.

### V17 SLOT-13 — HOLDS
- Same default compile (verify/e/v16.c, `[0-9a-f]{32}`): `static const unsigned char rx_mf1_sh[256] = { 32, 32, ...`
  at line 63 of the `.c` (SLOT cites line 354, presumably of a `-o -` stream with the header first; the line number
  differs, the fact does not); the four lines above it are the end of another function (`return n; }`), and
  `grep -ci 'skip table' v16.c` -> 0: no comment block at default.
- window_find.c (W) `d_hors_define`: `if (out->cmt_open && out->cmt_open(out->u, MF_CMT_NONESSENTIAL)) { out->puts(...
  "The window search's skip table: ..."); ... }` then the `static const unsigned char %s[256]` declaration
  unconditionally. So at default bytes the mover U2 creates at these sites is the file-scope DECLARATION; the comment
  appears only when non-essential comments are requested. Holds. (Whether RULINGS.md (B)'s Q-3 wording reaches
  declarations is SLOT's reading of the ruling; not re-judged here.)

### Summary
V1-V17: all HOLD. Qualifications: V1/V2 re-ran at 20,000 subjects (SOUND's control sizes larger; totals at the
same size reproduce exactly for V1); V3 (a)'s hand-execution not re-run (code order and hors_facts read instead);
V6's downstream consequence and V5's "D-jump would replace D-hors at SIMD-on" are code-reading inferences (no
D-jump exists); V9's 4a/4c ratios at `[0-9a-f]{32}` and `\w{40}` are cross-file (comp / unroll), the `\d{32}` ones
within-file (dtab); V11's per-hit residuals depend on SIM's cost model (arithmetic reproduced, model not
validated). pcrec compiles used: 18 of 80. No clock taken; no repo file written.

VERIFY COMPLETE
