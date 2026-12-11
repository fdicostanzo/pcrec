VERDICT: r161 rep 10 compile cost is 18.52x under the lever (987,780,522 -> 18,290,817,946 instructions:u, -r 5, cpu 7), emitted VM bytes 67,037 -> 66,905, answers identical on 700 subjects (245 matching); the figure r175 owed.

Premise: main HEAD e975ad7fb, `git status --short src cli lib` empty, build/pcrec and build/pcrec-harness (Dec 6 20:32) used as-is. Both premises hold (rep 10 still falls back to the VM, artifact still moves).

## (1) Pattern and artifacts
Pattern (r161 family, k=13, R=250, rep 10; generated in scratch `pat10.txt`):
`(?:n(?<=an{1,250})|o(?<=bo{1,250})|p(?<=cp{1,250})|q(?<=dq{1,250})|r(?<=er{1,250})|s(?<=fs{1,250})|t(?<=gt{1,250})|u(?<=hu{1,250})|v(?<=iv{1,250})|w(?<=jw{1,250})|x(?<=kx{1,250})|y(?<=ly{1,250})|z(?<=mz{1,250})){10}`
(built from docs/design/checkers/checkers.md E-4 / the r161 PROJECTION pin; `--features all -p rx`). Lever = `build/pcrec-harness --harness=product` (tuning.md §2.32 row 2).

| | default (build/pcrec) | lever |
|---|---|---|
| RX_ENGINE | vm | vm |
| RX_ENGINE_SEL | selected | collapsed-prefilter |
| RX_ENGINE_WHY | "(?<=...) at pattern offset 4" | "dfa overflowed: subset construction exceeds 30000000 elements (N1 auto budget) at pattern offset 0" (+ CLI note: auto route's DFA attempt exceeded the work budget) |
| RX_VM_PREFILTER_LANG | exact | count-collapsed |
| RX_DFA_PREFILTER | byte-class | byte-class |
| RX_DFA_START | end-minus-width | landing |
| RX_DFA_SCAN | unanchored | unanchored |
| emitted .c bytes | 67,037 | 66,905 |

So the moved bytes are small (-0.2%); the movement is the stamp set and the prefilter language, and the cost is in getting there.

## (2) Compile cost, rep 10
`taskset -c 7 nice -n 19 perf stat -e instructions:u -r 5` (perf available):
default 987,780,522; lever 18,290,817,946; ratio 18.52.
cpu time (`/usr/bin/time -f %U+%S`, 5 runs): default 0.05+0.01 s each; lever 1.02-1.03+0.02-0.03 s each (about x20; r175's wall figure 0.43 -> 1.71 s was x4 under load).

## (3) Context rows (same method, default vs lever, instructions:u -r 5; table in scratch `table.tsv`)
I could not recover r175's exact "8 heavy rows" list (its 1.0000 was BASE vs SUBJECT on the DEFAULT path, a different comparison), so these are the heavy rows of r175's own text and the builder's cost_pats.txt, default vs lever.

| row | default | lever | ratio | bytes def -> lever | engine/sel def -> lever |
|---|---|---|---|---|---|
| r161 rep 1 | 39,724,093 | 3,118,332,286 | 78.50 | 62,256 -> 788,948 | vm/selected -> dfa/size-cap-retry |
| rep 2 | 52,279,298 | 2,628,386,499 | 50.28 | 99,760 -> 791,224 | vm -> dfa/selected |
| rep 5 | 129,702,617 | 8,867,668,434 | 68.37 | 212,292 -> 797,790 | vm -> dfa/selected |
| rep 10 (moved row) | 987,780,522 | 18,290,817,946 | 18.52 | 67,037 -> 66,905 | vm/selected -> vm/collapsed-prefilter |
| `(?<=ab{64})b*` | 91,498,712 | 191,398,865 | 2.09 | 25,173 -> 139,586 | vm -> dfa |
| `(?<!x{300})c+` | 45,726,218 | 103,971,415 | 2.27 | 24,070 -> 124,934 | vm -> dfa |
| `(?<=a{300})c+` | 68,881,104 | 100,894,892 | 1.46 | 24,034 -> 69,621 | vm -> dfa |
| `(?<=a{300})c*\z` | 89,204,533 | 92,170,560 | 1.03 | 25,083 -> 68,694 | vm -> dfa |
| `x(?=y{300})` | 59,786,511 | 89,966,980 | 1.50 | 22,414 -> 23,841 | vm -> dfa |
| `(?<=ab)c+$` | 19,056,654 | 17,215,659 | 0.90 | 23,492 -> 16,351 | vm -> dfa |
| 2,000-word alternation (random 5-10 letters, `--max-emit-code-bytes=3000000`; refused at the default 500,000 cap by both) | 14,381,255,418 | 14,381,262,392 | 1.0000 | 985,988 = 985,988 | vm = vm (no lookaround; lever inert) |

Reading: rep 10 is the only row whose ENGINE does not move yet whose compile cost explodes; reps 1/2/5 cost more in ratio (50-78x) but they are lever-admitted DFA artifacts (x12.7-x3.7 bytes). The ordinary lookaround rows are x0.9-x2.3. Rep 10's absolute lever cost (18.3G instructions, ~1 s) is the failed DFA attempt (the N1 element budget) plus the collapsed-prefilter retry, then a VM artifact: a flip pays it on every such compile for a ~0.2% byte change.

## (4) Answers
Built both with `--emit-main`, gcc -O1, ran 700 subjects (500 random/near-miss/boundary, plus 200 targeted: 9/10/11/15/200/251/300 copies of `a n^k`, split runs, prefix/suffix noise): 245 match, 455 nomatch, 0 DIFF between default and lever artifacts. (Did not run libpcre2; this is default-vs-lever identity only.) No rep-10 .rxt cells exist in tests/ (grep for `n{1,250}` found none).

Scratch: /var/tmp/pcrec-pcrec/scratch/fbmeasure/ (pat10.txt, rows.tsv, table.tsv, def.c, lever.c, subj.txt, dm/lm binaries). Nothing written elsewhere.
