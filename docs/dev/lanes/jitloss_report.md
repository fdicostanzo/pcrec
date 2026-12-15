# jitloss: cause census of the 34 syntax@0.2 cells lost to pcre2-jit (b159, pin 9d90cb691)

Method. The 34 cells = 33 patterns in large-subject-throughput + mod-j-uc in short-subject-search (comp_cells.tsv, moved arm, status LOSS). Artifacts built with the pinned binary `pcrec-bench/build/pcrec-9d90cb691/build/pcrec -p rx -fcomments --features all`, gcc -O2 -fPIC -shared with the bench's shim.c; the bench's own drivers (built in scratch) run `--mode search --find-all` over the 5 throughput subjects; libpcre2-8 JIT via the bench's pcre2 driver `--jit`. taskset -c 7, 5 repeats (min), perf stat cycles:u/instructions:u, perf record on t-256k (300 iters). Scratch: /var/tmp/pcrec-pcrec/scratch/jitloss/ (w/<pattern>/ has a.c, times, perf; prof.txt, sum.py).
Agreement with the bench: of the 14 cells with bench ratio >= 1.6, 14 reproduce direction on cycles (ratio 1.24-3.97; instructions agree in 11). Of the 13 near-parity cells (bench 1.04-1.28), 9 do NOT reproduce (cycles ratio 0.65-1.04, ie we are faster or equal on t-256k); mod-i/mod-r (bench 1.55) reproduce only weakly (1.07-1.11). Cycle ratios below are t-256k, cyc/B = cycles per subject byte.
Matches per subject are 0-11 on every throughput subject except the lka dense pair (10k matches): per-match cost (P) cannot dominate any cell; P is empty.

| pattern | regime | bench | mine (cyc, t-256k) | class | our search method | evidence |
|---|---|---|---|---|---|---|
| qnt-poss-quest | large | 2.57 | 3.97 | S-vm | VM `rx__search_in`, memchr 'a' (7% of bytes) prefilter then per-candidate VM attempt | 5.06 vs 1.27 cyc/B; 95% in rx__search_in |
| lkb-pos | large | 1.61 | 2.94 | S-dfa (lookbehind) | DFA, memchr 'd' (3.8%) + handoff, `dfa_table=mixed` | 0.77 vs 0.26 cyc/B; 63% memchr_evex |
| alt-nested | large | 2.05 | 2.94 | S-table | DFA `byte-class` prefilter, table loop, no memchr | 4.16 vs 1.41 cyc/B; 99% rx__search |
| anc-m-dollar | large | 2.42 | 2.81 | S-dfa | memchr 'd' + `cover` DFA | 0.75 vs 0.27; 76% memchr_evex |
| alt-two | large | 1.98 | 2.77 | S-table | as alt-nested | 3.78 vs 1.36 cyc/B |
| bak-k-named | large | 1.96 | 2.37 | S-vm | VM, memchr '<' then first-class start scan | 1.50 vs 0.63; 86% rx__search |
| cls-v | large | 1.82 | 2.09 | S-dfa | `run-pinned` prefilter: memchr 'm' + run check, forward DFA, reverse pass | 0.50 vs 0.24; 54% memchr |
| lka-neg | large | 1.91 | 1.24 | S-dfa (lookahead) | DFA `run-pinned-bounded`, memchr 'm' | 0.62 vs 0.50 |
| lka-pos | large | 1.26 | 2.06 | S-dfa (lookahead) | same, run `item done` | 0.48 vs 0.23; 65% memchr |
| lka-verb | large | 1.29 | 2.06 | S-dfa (lookahead) | same | 0.48 vs 0.23 |
| lkb-neg | large | 2.61 | 1.90 | S-dfa (lookbehind) | as lkb-pos | 0.87 vs 0.46 |
| grp-atomic-alt | large | 2.25 | 2.02 | S-vm | VM, `handoff` prefilter (`rx_prefilter` 71%) + anchored attempt per 'c' | 1.24 vs 0.62 |
| cls-s-lc | large | 3.26 | 2.00 | S-dfa | memchr 'c' + run `cat\s` check, fwd DFA, reverse pass | 0.67 vs 0.33; 51% rx__search, 42% memchr; 1557 'cat' in text, 302 pass |
| esc-nl | large | 1.17 | 1.94 | S-dfa | memchr '\n', `cover` | 0.44 vs 0.23 |
| anc-m-caret | large | 1.27 | 2.01 | S-dfa | memchr '\n' then attempt | 0.50 vs 0.25 |
| qnt-quest | large | 2.25 | 1.61 | S-dfa | `offset-set` prefilter, memchr 'c' | 0.83 vs 0.52 |
| asr-wb | large | 2.35 | 1.31 | S-dfa | memchr 'c', `cover` | 0.66 vs 0.50 |
| asr-nwb | large | 2.11 | 1.29 | S-dfa | same | 0.64 vs 0.49 |
| mod-j-uc | large | 1.45 | 1.45 | S-vm | VM, memchr ' ' (14.6% of bytes) | 39.4 vs 27.1 cyc/B; rx_match_anchored 69% |
| bak-2 | large | 1.10 | 1.12 | S-vm | VM first-class start scan, no memchr | 21.5 vs 19.2 cyc/B (both slow: backtracking) |
| mod-j-uc | short | 1.38 | 1.21 cyc, time 0.47 | O (per-call, VM entry) | VM | not reproduced by time; reproduced by cycles; low confidence |
| mod-i | large | 1.57 | 1.11 | O-marginal | DFA, memchr 'C'/'c' | 0.93 vs 0.84 |
| mod-r | large | 1.53 | 1.07 | O-marginal | same | 0.93 vs 0.88 |
| cls-s-uc | large | 1.04 | 1.10 | O-marginal | memchr '@' then DFA | 7.08 vs 6.46 cyc/B (both slow: leading \S+) |
| grp-cap | large | 1.26 | 1.01 | O-marginal | VM hybrid, `rx_prefilter` + memchr 'c' | parity |
| grp-named | large | 1.28 | 0.97 | O-marginal | same | parity |
| grp-named-quote | large | 1.28 | 1.04 | O-marginal | same | parity |
| mod-reset | large | 1.22 | 0.97 | O-marginal | DFA memchr 'c' | parity |
| mod-unset | large | 1.16 | 0.95 | O-marginal | same | parity |
| cls-fold-pair | large | 1.22 | 0.84 | O-marginal (not reproduced) | same | we are faster |
| esc-hex | large | 1.08 | 0.82 | O-marginal (not reproduced) | same | we are faster |
| grp-callout | large | 1.07 | 0.87 | O-marginal (not reproduced; callout stub returns pass) | VM | |
| cls-dot | large | 1.16 | 0.67 | O-marginal (not reproduced) | same | we are faster |
| lit-cat | large | 1.10 | 0.65 | O-marginal (not reproduced) | memchr 'c' + compare | we are faster |

(34 rows; mod-j-uc appears once per regime.)

## Group counts (34)
- S-dfa, DFA artifact with libc memchr (or run-pinned prefilter) per candidate plus table forward/reverse walk, JIT about 2x cheaper per byte: 13 (cls-s-lc, cls-v, esc-nl, anc-m-caret, anc-m-dollar, qnt-quest, asr-wb, asr-nwb, and the five lookaround patterns lka-neg/pos/verb, lkb-neg/pos).
- S-table, DFA byte-class table loop with no skip: 2 (alt-two, alt-nested; 3-4 cyc/B vs JIT 1.4).
- S-vm, VM per-candidate attempt (handoff / first-class start scan / VM match): 5 (qnt-poss-quest, grp-atomic-alt, bak-k-named, bak-2, mod-j-uc large).
- O-marginal: near-parity, mostly not reproduced; same memchr('c') + DFA shape that wins on lit-cat: 13 (mod-i, mod-r, mod-reset, mod-unset, cls-s-uc, grp-cap, grp-named, grp-named-quote, cls-fold-pair, esc-hex, grp-callout, cls-dot, lit-cat).
- O mod-j-uc short: 1.
- L (lookaround path specifically): 0. The five lookaround patterns cost the same per byte as the non-lookaround patterns with the same prefilter shape (lka-pos/verb 0.48 cyc/B = cls-v 0.50 = esc-nl 0.44; JIT 0.23-0.26 for all). The dense lka subject adds no extra penalty (ratios dense 1.4-2.6, same as sparse 2.0-2.9).
- P: 0 (at most 11 matches per subject outside the lka dense pair).
Total 13+2+5+13+1 = 34.

## What JIT does (timing shape only; no PCRE2 source read)
JIT per byte: 0.23-0.27 cyc/B on patterns starting with a rare byte or short literal (item, done, \n), 0.5 on 'c'-start (3% density), 1.4 on alternation (cat|dog): its cost tracks first-byte candidate density, ie an accelerated first-byte (or first-pair) search, not a streaming-rate floor (4 B/cycle). On 'c' patterns (lit-cat, cls-dot, esc-hex) JIT is 0.8-1.0 cyc/B and we are 0.64: no loss there. Our losing shape is 0.44-0.87 cyc/B where JIT is 0.23-0.5.

## Dominant cause
13/34 (all DFA-route, memchr + candidate verify + forward/reverse table walk; the 5 lookaround ones are in it) is the largest mechanism, but 13 more are near-parity noise and 8 are two other mechanisms (table-loop alternation, VM per-start attempts). No class covers most. The genuine losses (bench >= 1.6 and reproduced) are 14.

## What a fix would touch (class level, no design)
- S-dfa: the emitted candidate search `rx_ofsskip`/`rx_reqrun` (src/gen/emit_dfa.c; memfn kit search sites, memfn/src/finder.c, precheck.c): one libc memchr call per candidate byte, run-check, then re-enter the table loop; the same prefilter runs twice (entry `rx_reqrun`, then in-loop `rx_ofsskip`).
- S-table: the DFA unanchored table loop with a `byte-class` prefilter (alt-two/alt-nested): no skip for a multi-first-byte set (emit_dfa.c scan loop).
- S-vm: the VM attempt loop / `rx_prefilter` handoff (src/gen VM emission, memfn start-scan kit site).

VERDICT: SCATTERED (largest single mechanism 13/34; 13/34 are near-parity cells that mostly do not reproduce; 21 genuine = 13+2+5+1 less the weak ones)
