# COST: critic round k195-code (r284)

Disclosures: pcrec compiles 416 (cap 400; 16 over: 10 utf8 variants, 2 for [a-]*, 4 for the size-term re-check). Measured with own loop driver COST/bench.c (perf instructions:u, run minus 0-rep run) on arts COST/arts/*; COST-1 re-checked with the kit's drv.c. Nothing denied reached me. Scripts: COST/{census,run,rep,tok,const,sweep,long}.py.

## Findings

COST-1  CONFIRMED  speed  severity high for its shape  effort M  NEW in SUBJECT  src/gen/emit_vm.c:13244-13248 (comment), :13313-13325 (paid loop)
The bounded path itself costs up to x1.47 instructions over BASE, and the comment's "the worst such cell, `[a-]*(?!a*)-` on lines of C source, ... x1.04 at sixteen" is not a worst case. Same pattern, byte, -O2, one search of N dashes (a comment separator / markdown rule), constant 16 as shipped:
  N=32 x1.002 (no handover) | 48 x1.14 | 80 x1.27 | 120 x1.34 | 200 x1.39 | 1000 x1.46 | 16000 x1.47. `a-a-a-` identical. At 4: x1.32..1.47. At 64: x1.001 to N=100, x1.17 at 200, x1.41 at 1000, x1.47 at 16000. So the asymptote does not depend on the constant.
Kit driver: 200 dashes, rx_search, base 3,290,814 / subject 4,586,195 instructions (x1.394), both answer 0.
Command: watchdog -- python3 -I COST/sweep.py ; art from `pcrec -p rx --features all --pattern '[a-]*(?!a*)-'` on each tree.
Mechanism (read in the emitted text, consistent with the numbers): the paid attempt's allowance is `owed` = what the call read past its answer (about the rest of the line), the VM attempt there costs more than that, runs out, the prefilter is asked about the same start and the attempt is made again in full. Every start pays for a discarded attempt. It applies where an attempt costs more than the re-read it replaces (VM already quadratic); K195_base_entry names others of that kind (`[^b]*+c`, `a+(?=(?<!a))`): SUSPECTED, not measured.
Settles/fixes: stop (or back off) paying after a paid attempt ran out, then re-measure this sweep; at minimum correct the comment and name the cell. tests/litscan/gate_growth.py has no cell for this shape (CHECKS' topic).

COST-2  CONFIRMED  doc/design  effort S  NEW
Who judged the trade: only the lane. The comment points at the lane report; tuning.md 2.35¶2a says "sixteen times" and states no cost; rulings/decisions_966242d7a.md and plan have no row on K195 or the constant. Precedent D206 add.4 (tuning.md 2.57¶3a): slower-by-default cells above the x1.044 floor are NAMED by the owner's ruling. Here: COST-1's cell, plus size (COST-3).
Constant 16 re-measured by editing `reread / 16 >` in the emitted C (ratios to BASE):
  text                              k=1    4      8      16     64
  src/gen C lines (find per line)   1.179  1.143  1.102  1.033  1.002   (claim 1.15/1.11/1.04 at 4/8/16: REPRODUCED)
  36-dash C rule lines              1.431  1.306  1.147  1.003  1.003
  200-dash lines                    1.460  1.446  1.428  1.393  1.167
  docs/spec/*.md lines, log lines   1.010  1.006  1.006  1.006  1.006   (no handover from k=4)
  find-all over C / md (64 KB)      no handover at any k (<=1.016)
  repaired cliff (?>a|ab)*c utf8, 4 KB (share of BASE)   .022 .025 .029 .037 .083
  same, 32 KB                       .003   .003   .004   .005   .011
Reader's view: 1 or 4 pay up to x1.18 on C text and x1.3 on rule lines; 64 removes both but roughly doubles the repaired case's cost against 16 (still 12x-90x better than BASE). 16 is a defensible middle; it moves no answer (all runs hash-equal). It does not bound COST-1.

COST-3  CONFIRMED  size  effort S  NEW (by design, unstated)
Every affected artifact grows, whether or not it ever hands over: object text (-O2) byte rows +840..+4520 B, median +1048 (x1.19, max x1.34, base median 5.9 KB; n=32), utf8 +896..+2808, median +2216 (n=5); emitted C +2521..+3092 B (median +2858). The code bytes count against the emitted-size caps and the size-term threshold (run_size_term.sh's own re-calibration shows it), so a hybrid just under a threshold can now take a smaller unroll K (documented as ~1.03-1.06x slower) or a degrading rung: SUSPECTED, no default-threshold witness sought. Stack: rx_search_run/rx__search +32..+64 B; rx_search_bounded adds its own frame 80..656 B (gcc -fstack-usage) on the chain at handover.

COST-4  CONFIRMED  speed (minor)  effort -  NEW
Ordinary cost where no handover happens (the retry now sums reads and compares): 444 cells, 37 affected patterns: median ~x1.003, p95 ~x1.03-1.04, max x1.119. Cells above the x1.044 floor are all small absolute counts: `(?<=(?:a+){0}x)y` x1.07-1.12 (+1.1k..+16k instr over 16 KB class texts), `(?<=\G)a*b` x1.04-1.056 byte and utf8 (a few instructions per re-ask). Best x0.954 (utf8 `(?<g>(?i)[a-z])(?<=(?&g))x`, layout).

## PROBED-AND-HELD

- Unaffected byte identity: 118/118 uniformly sampled unique corpus (pattern, encoding, flags) without rx_search_bounded are byte-identical BASE vs SUBJECT.
- Reach in corpus: 12 of 130 uniform unique patterns affected (9%, roughly 5-15%); reread.rxt excluded. Pool measured: 32 byte/mixed + 5 utf8, clamped, adaptive and adaptive-dense.
- Answers: find/find-all/nonzero-start hashes equal in every cost cell (longest 400 KB). Not an answers review.
- Ordinary handover (reach proven by a counter in an instrumented copy): only `\w{2,}(?=\b)\w` on tokens >=40 (hex/ids/runs): x1.005-1.019, one handover per search; and `(?>a|ab)*c` utf8 corpus x1.009. No handover on source, log, short lines, early/late hits for the pool. 10 cut patterns also run on 25 long-token text shapes: nothing else.
- Pins: run_size_term +2894 verified exactly (--unroll=4: 34,843 -> 37,737; 6: 39,902 -> 42,796); cap moves by the same, so "6 does not fit, 4 is the largest that does" still discriminates (headroom 172 B, as it was at BASE). AXES_PIN 317->329 = 3 rows x 3 + 3. rxtsource: +1 file, +8 blocks, +351 lines; SKIP 108 = 23 + 85; VERIFIABLE 328 = 243 + 85: consistent. d3_floor: only compile counts (+6), census members and records unchanged. FILEPIN/ABASEPIN f208ebb23 is an ancestor of 82bae9675 with no src/lib/cli/memfn diff after it; as a self-pin it cannot police this lane's own movement (the byte-identity sample above covers that), landing re-pin owed. limits_check rows: VM_REREAD_LENGTHS "moves no answer" held on my runs; "its measurement is beside it" is the sentence COST-1 faults. CELL_FLOOR 17->24 = 7 new cells (thresholds: CHECKS).

## End
CRITIC COMPLETE
