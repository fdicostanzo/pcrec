# VERIFIER (opus): r216 memfn-classjump
Read RD/COMMON.md first (RD = /var/tmp/pcrec-claude/scratch/crit-memfn-classjump): its scope mandate, trees, run kit,
denylist and method rules bind you. You are NOT a critic: you re-run claims, you do not look for new findings.
You MAY read every lens's findings file and scratch dir (RD/premise, RD/sound, RD/sim, RD/meas, RD/slot) and re-run
their scripts (copy a script into RD/verify/ before running it; point every output into RD/verify/). NEVER time
anything (clocks): use committed outputs, counts, answers, emissions, greps. Compile budget: 80 pcrec compiles.

For EACH item below: re-run the cited repro (or an independent one) and write ONE section `### V<n> <ids>` with a
verdict HOLDS / REFUTED / PARTLY (say which part) / not verified (why), the exact command(s) you ran and what they
printed. A REFUTED verdict quotes the exact call. Append to RD/verify/verify.md (pre-created) one item at a time
(never overwrite it with Write). End the file with a line `VERIFY COMPLETE`, then run
`/Users/claude/pcrec/scripts/lanecheck --dir RD --deliver RD/verify/DELIVER verify` (absolute paths) until
`lanecheck: DONE rc=0`.

Items (subject = RD/R/subject/docs/design/memfn/class_jump.md):
- V1 (SOUND-1, PREMISE-2, SIM-5; ANSWER-level): §1.4's SF_UNIFORM_WINDOW "every plan position in [wlo, whi] tests the
  SAME set" admits a D-hors window with an UNTESTED offset, and B's miss shift / back walk then misses a real match.
  Confirm at W: `[0-9a-f]{8}[\s\S][0-9a-f]{7}` and `[0-9a-f]{12}(?s:.)[0-9a-f]{12}` take D-hors (sh table present),
  the window (hors_window) spans the untested offset, the test omits it; then confirm the miss independently: a
  minimal hand-execution of §2.3's text on the PREMISE-2 subject `0123456789ab-0123456789ab` (python `re` answer
  vs the text's), and re-run SOUND's splice harness (RD/sound/w/) on a copy, quoting its mismatch totals and its
  `[0-9a-f]{16}` control.
- V2 (SOUND-2): the two `q` conventions in §2.3 (the quoted J-loop `while (q > lo && IN(S[q - 1])) q--;` vs the exit
  `C = q + 1 - wlo`); re-run bj_lit's literal splice and its control.
- V3 (SOUND-3, SOUND-4): (a) LOOP STATE `G = C` is written before RAISE (window_find.c wf_find_expr); every cover
  window today has wlo = 0 (known.c cover_window); hors_facts admits wlo < 0 (only `whi >= 0`). (b) §2.3's text has
  no `G` update on the proved path; no cover site today has a REST position (the claim that `\b[0-9a-f]{16}\b`
  needs module 'assertions'); check SOUND's count table at one row with RD/sound/w/model.c.
- V4 (SOUND-5, SLOT-3): V's emitted selector at `-fmemfn-simd=x86-64-v3 '[0-9a-f]{32}'` tests a compile-time stretch
  (offset/length constants), and wfS's V rows hold only under the D-hors / R7w finder rows (window_span.c
  s_vwin_holds/s_vscan_holds). And: no F-v version exists in oracle.sh / cj.h / cj_comp.h.
- V5 (PREMISE-4, SLOT-4): today at `-fmemfn-simd=x86-64-v3`, `[0-9a-f]{32}` and `[0-9a-f]{20}` emit D-hors + V
  (`RX_MEMFN_FORMS "span-vector@w32"`); T-FIND decides at the OFF variant and every layer inherits it (finder.c);
  card CJ is SIMD-off only (§4.3).
- V6 (PREMISE-1): `w->skip` readers in window_span.c (wf_stretches, wf_loop_len) not named by R0 (§6, §1.2 S7).
- V7 (PREMISE-6, PREMISE-11, MEAS-5, SIM-4, SLOT-6): at W, `[0-9a-f]{8}` takes D-hors with window K 8 (< JUMP_K_MIN
  16); `[0-9a-f][0-9][0-9a-f]{6}` is NOT a D-hors site; `[0-7]{32}` (width 32) and `[ab]{1000}` (width 4095) are not
  D-hors sites; `[0-9a-f]{17}`'s window is K 17; `\w[0-9a-f]{20}` IS a non-uniform D-hors window.
- V8 (PREMISE-7): fd_rows' comparator columns: only FL_KEY live (finder.c ~:118), so "K >= JUMP_K_MIN" has no column.
- V9 (SIM-1, MEAS-1): from the COMMITTED outputs only (class_jump/out/*_g16_2.txt), arm 4 at head 4 vs BF/BFT in
  exactk: `\d{32}` (dtab or comp + unroll), `[0-9a-f]{32}`, `\w{40}`; state which ratios are within-file and which
  cross-file. Re-run RD/sim/vsbf.py and RD/meas/best.py on copies.
- V10 (SIM-2): solve §2.5's inequality c_s*d > c_b*ceil(d/W) + F for the smallest d at F 8.93, 6.59, 10.81 (W 16 and
  32), c_s 0.4553, c_b 0.7889; compare with the subject's N = ceil(F/c_s) and 2N = 40; and the F at `[0-9a-f]{32}` rand
  and `\w{40}` rand (b4t - bt per hit, with count_run.txt hit counts).
- V11 (SIM-3, MEAS-3 (iii)): §2.6's rule "4c iff K < W·F/c_b" (~180, so 4a at K 1000): in committed comp_g16_{1,2}.txt,
  `\d{1000}` exactk 4c < 4a and hitdense 4a < 4c; and SIM-3's per-hit overhead net of counted blocks.
- V12 (SIM-6, MEAS-2): the printed `%.4f` ns/B format (cjdrv.c, csdrv.c) and the `\d{1000}` miss-cell values behind
  the subject's 1.07 / 1.36 / 1.20 ratios.
- V13 (MEAS-3 (i), MEAS-4): tables.py over a `lin_unroll_N.txt` built from the Mac's unroll+comp+heads round 2 prints
  no c4*/b4h22 column; tables.py rc 0 with a deleted arm; linux_job.sh asserts no arm count; time.sh's silent skip.
- V14 (MEAS-6): cards.py REGIMES has no exactk-shaped regime (K members + one non-member); hit-dense's construction.
- V15 (MEAS-7, first two bullets): 4a and 4c answer-identical (so S<TBD-13> has no answer witness); §5.1 G2-JV's K
  list vs JUMP_V_K_MIN 40.
- V16 (SLOT-1): a default (SIMD-off) compile stamps `RX_TARGETS "none:generic"` (memfn_targets.c simd_rows[]).
- V17 (SLOT-13): a default compile of `[0-9a-f]{32}` emits `rx_mf1_sh[256]` with NO comment block
  (MF_CMT_NONESSENTIAL in d_hors_define).
