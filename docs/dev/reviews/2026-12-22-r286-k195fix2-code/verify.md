# verify (r286, coordinator, inline)
- ANSWER-1 HOLDS: `kit ask 'a(?=(x))[^b]*|g(?:[gah]*)*$' --prefix hhhhhh --unit gahhahhhhh --suffix ..ax --n 1000`: base/nobound/reviewed rc=1 1008,1010; subject rc=-2, 33,167 M against 2.76 M instructions. n=100 agrees.
- COST-1 HOLDS: n 7168..57344: base 4.19/8.36/16.7/33.4 M; subject 13.6/46.3/169/644 M; reviewed = base.
- COST-2 HOLDS (utf8, 4000): x2.55, 2.50, 2.41; reviewed 1.000. FORM-1 HOLDS: x3.42, x2.30; reviewed 0.52.
- COST-4 HOLDS (m=8, 8/16/32K): x0.83/0.72/0.56; reviewed 0.030/0.015/0.008.
- ANSWER-2 HOLDS: pass_starts frame 10,480 bytes. ANSWER-3 HOLDS by reading emit_dfa.c:16551-16584; unreachable today.
- CHECK-1, -2 HOLD on built plants (WP1: x7.0/8.5/9.2; WP2: growth 2.44, 2.92, x2.31 at 32K). WP3 and WP4 re-run on their own plants, see the last lines.
- All eight wanted plants built (make rc 0), each green in gate_growth.py and in reread.rxt + tests/atomic_groups. The codegen section and the rest of the corpus were not run on them.
- CHECK-6 HOLDS: the reach artifact is identical on plant and subject. FORM-2 HOLDS: x3.99, x4.00, same in base. FORM-3 HOLDS (both comments present).
- Trial fix (R/fix, two edits; R/fix12 adds 12 lengths for 16): ANSWER-1's text answers at 1000 and 16000; the critic's family, seed 9, 178 texts reached: 0 answers became give-ups (71 before, the critic's count); COST-1, -2, FORM-1 x1.000; 32 growth cells and 350 reread cases green. `(?>a*?)b` at 16 KB: x0.568 with 16 lengths, x0.462 with 12.
- r284 F1, F2, F3 cells re-run: x0.996 to x1.005; F6's call gives FRAMES in both.
- CHECK-9 HOLDS on plant WP4: 'a'*20 + 'x' + 'a'*100: base, subject and libpcre2 rc=1 19,20; WP4 rc=0.
- CHECK-3 REFUTED on plant WP3: kit cost '(?>a|ab)c|(?>x[^q]*z){2}' --unit abcxxxxx --suffix z, x1.000 at 2048, 4096, 8192; emit_sweep subject vs WP3: 0 movers of 7,478.
VERIFY COMPLETE
