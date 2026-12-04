# CRITIC identity: u2c2code (r160)

## Findings

None. IDENT-0 (no finding): BASE vs SUBJECT default output, rc, diagnostics and stamps identical on every pattern driven, and compile cost within +0.018% (details under PROBED-AND-HELD).

## PROBED-AND-HELD

NO FINDING: the default output, rc, diagnostics and stamps are identical BASE vs SUBJECT everywhere driven; compile cost within 0.02%. About 150 compiles used of 1,200.

(a) BOUNDARIES (all kit/pair.sh, byte-compared rx.c + stderr):
- k optional lookaheads family k=14..17 x {default, auto, dfa, vm} x {unanchored, ^}: 32 pairs, all IDENTICAL/IDENTICAL-REFUSAL (the dfa refusal is "(?=...) requires the VM engine"). Lookahead rows do not admit the product on today's tree, so the mid-closure optional decline (the one place the subject moves a boundary) is unreachable from the CLI, exactly as checkers.md 3.11 states; only product_check's in-process row (memory lens) reaches it.
- Optional match-here machine crossing K7 at intern: `(?:a?){n}b --engine=dfa`, unanchored (search charge ~n^2, reverse ~0.5n^2, optional match-here ~0.5n^2, K7 48,000,000). n in {4800,4880,4920,5200,5600,5700} x {dfa,auto,default}: 18 pairs IDENTICAL (n=5700 IDENTICAL-REFUSAL: mandatory K7 refusal text byte-equal). Boundary scan n=5630..5665 (11 values, down to the n where the optional crosses on its 3rd interned state, interned=3, charged=16,965): the DFABUILD trace lines (interned=, charged=, overflowed) are identical BASE vs SUBJECT at every n, so even the ruled trace-only difference U-7(b) (remaining start closures) does not show where the crossing is at the start closures; n=5656 is the first mandatory K7 refusal, identical text.
- Auto budget (30,000,000, mandatory only): n=4472..5700 with --engine=auto and default: fall back to VM with the identical note, identical C (18 pairs).
- State-cap growth: `[ab]*a[ab]{n}c`, `(a|b)*a(a|b){n}$`, `^(a|b)*a(a|b){n}` n=8..14, dfa and default: 24 pairs identical (refusals byte-equal).
- Island caps (-e utf8 --ucp): "more than 8 non-ASCII character sets on one machine; restrict the word set with (?aW)" byte-equal on 5 pairs (dfa and default, three shapes); 36 further word-context rows (\w+\s, \b alternations, (?i) non-ASCII, counts 2..32) all identical or identical-refusal; none DIFFER.
- Four refusal formats: state cap, K7, island sets observed byte-equal; the auto-budget refusal appears only on a non-retried path (auto falls back with a note, equal in both); context-set/atom caps not reached by any pool pattern (not driven).
- The memo key/`dfa_overflow_why`/is_budget readers: no divergence seen; match-here's K7 charge is not rolled back (compile.c build_anchored_dfa restores only the overflow record) and still equals BASE's here.

(b) COST: perf stat -e instructions:u -r 5, taskset -c 7, nice 19, 28 patterns:
- heavy.txt (12 rows, incl. utf8 --ucp \w families, dfa rows): range -0.006% .. +0.018%.
- ((a|b)*c){3,6,12}: +0.005%, +0.005%, 0.000%; a(b|c)+d +0.005%.
- Growth at the boundary (`(?:a?){2000/4472/4800/5200}b`, 4-24 G instructions): -0.001% each (equal, no cheaper: the optional decline here happens at intern in both trees).
- k lookahead family k=14,16 and ^k=16: +0.001%, +0.001%, 0.000%.
- Worst slowdown anywhere: +0.018% ([\s\w]*$), far below 1%. No cheaper-decline gain is measurable from the CLI (mid-closure path unreachable); that is the product_check/memory lenses' ground.

## End

CRITIC COMPLETE

