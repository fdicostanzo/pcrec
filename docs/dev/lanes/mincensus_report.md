# mincensus: compile-time census, by phase ([DFA-MIN-FAST] step 1)

Measurement only: no src/cli/lib/memfn-src/tests edit. Tree: lane/mincensus cut from main at 2930c53ba, built with `nice make -j2` (gcc -O2 -g). Box: Linux dev box (7700X); `uptime` load average 1.3 at start, 2.2-2.5 during the stress runs (other sessions' work; every number is CPU user+sys of the child, never wall). Profiler: `perf record -F 1000-2000` + `perf report --no-children` (works on this box, paranoid=2, user-space). No call graph (no frame pointers), so phases below are by SELF symbol, mapped to phases by `evidence/phase.py`.

## STATE AT HANDOFF

- Complete. Rulings file `docs/dev/lanes/mincensus_rulings.md` was empty at launch and at the last re-read: last R-n applied: none.
- PREMISE TEST passed: `/usr/bin/time -f %U+%S build/pcrec -p rx --emit-main -o out.c --pattern '(?:a|b){1,15000}'` = 3.36+0.00 s (commit 2930c53ba) (row says ~3 s). Minimization is not yet fixed.
- Nothing owed. Evidence is in `docs/dev/lanes/mincensus_evidence/` (summaries and the three small scripts; scratch perf data stayed under `$PCREC_TMPDIR/scratch/mincensus/`, uncommitted).

## POPULATION

- `python3 scripts/compile_time_census.py --bin build/pcrec --jobs 2 --timeout 120 --top 60` (run under `scripts/boxlock run`, commit 2930c53ba): 24,674 distinct triples, floor 14,000 met, 0 timeouts, 114.5 s total CPU. BUT the bench population was SKIPPED: `cls_identity.BENCH_ROOT` is hard-coded to the Mac path `/Users/fdicostanzo/pcrec-bench/bench` and the tool warns and skips on this box (root CLAUDE.md lists this box's path as `/home/pcrec/projects/pcrec-bench`).
- Second run, identical but `BENCH_ROOT` overridden to `/home/pcrec/projects/pcrec-bench/bench` by `evidence/census_bench.py` (the sibling repo read-only; tool source unedited): 25,959 triples = corpus-asw 6,719 + corpus-x 21,178 + bench 1,424 + classes 3,290 + witnesses 68; 0 timeouts; 215.9 s total CPU (bench alone 101.0 s, 47% of the total from 5.5% of the rows). 2,742 rows exit nonzero (refusals; the census counts them).
- Rows over 0.1 s CPU: 184 of 25,959 (109 distinct patterns): bench 93, classes 53, corpus-x 25, corpus-asw 11, witnesses 2. Over 0.5 s: 44. Over 1 s: 32. Full list: `evidence/census_over_0.1s.tsv` (pattern column cut at 160 chars).
- Stress families beyond the corpus (`evidence/stress.py`, raw series `evidence/stress_series_raw.tsv`): `(?:a|b){1,n}`, `[ab]{n}`, `a{n}b`, `a{n,2n}b`, `(?:(?:a{n}){2}){2}`, `(?:(?:a|b){n}c){2}`, `((a)|ab){n}c`, random-word alternations (1024-4096 words), regular literal alternations, `\p{L}{n}` and `[^\p{L}]{2,n}` under utf8, nesting depth to 240 (the parser caps at 250 and answers in 2-4 ms), long lookbehinds (`--features lookaround`), long literals, `.*a` x n, `a*b` x n.
- Caveat on engine: `--engine=auto` (the default) abandons the DFA past a work budget and falls to the VM; every counted-repeat series below shows the quadratic climb, then a drop to a flat ~0.28 s once past the cutoff (n about 8192 for `a{n}b`/`[ab]{n}`, 4096-8192 for the nested forms). The wasted-DFA-attempt plateau is itself a finding (NP-3).

## SLOW COMPILES

Top 30 distinct (pattern, features, engine, encoding) rows by CPU, with a perf phase split (`evidence/phase_top30.tsv`, `evidence/phase.py`; the percentages are self-time shares of the same compile re-run under perf). `rc=1` rows end in a REFUSAL (pattern too large) after burning that time.

| cpu s | enc | rc | shape | phase split |
|---|---|---|---|---|
| 11.41 / 10.98 | utf8 / byte | 1 | altwide s-4096: ~4096 random 3-12 letter words in one `(?:..|..)` (24 KB) | subset construction 94%, facts 3% |
| 6.74 / 6.27 | utf8 / byte | 0 | `[a-z]{0,16384}` | minimization 98% |
| 6.48 / 5.99 | byte / utf8 | 1 | altwide s-2048 (~2048 words, 17 KB) | subset construction 91% |
| 2.95 / 2.91 | utf8 / byte | 0 | altwide s-4096, `drop` ladder | subset construction 90% |
| 2.10 / 2.04 | byte / utf8 | 0 | `[a-z]{0,16384}?` | minimization 98% |
| 1.95 / 1.93 | utf8 / byte | 1 | altwide words each followed by `[0-9]` | subset construction 85% |
| 1.94 | byte (vm) | 0 | `(?:(?:(?:(?:(?:(?:a\|b){41}){41}){41}){41}){41}){41}` | emission 45%, mem* 14%, facts 8% (auto engine: NFA build `nfa_class`/`pcrec_cls_bits` 70%, to the 131072-state refusal) |
| 1.77 / 1.71 | utf8 / byte | 1 | altwide words each followed by `[a-z]` | subset construction 84% |
| 1.74 / 1.72 | utf8 / byte | 1 | altwide s-512/1024 words | subset construction 85% |
| 1.66 / 1.56 | utf8 / byte | 0 | `[a-z]{0,8192}` | minimization 98% |
| 1.47 (x4) | byte/utf8 | 0 | `((a)\|ab){4000}c` | minimization 59%, subset construction 37% |
| 1.12 (x4) | byte/utf8 | 0 | `((a)\|ab){0,4000}c` | subset construction 66%, minimization 31% |
| 1.09 (x2+) | byte/utf8 | 0 | `((a)\|bc){0,4000}d` | subset construction 66%, minimization 31% |
| 1.08 | utf8 | 0 | `(?i)` altwide words, `drop` ladder | subset construction 80%, facts 11% |

Below 1 s (all rows in the TSV): `(1{0,30}?[^]abc][^abc]){28,30}0+|a` utf8 0.64 s (subset construction 78%, `make_state`), `((a)|ab){0,2047}c` 0.31 s, `\P{L}{2,4}` 0.26 s and 53 `classes` rows `[^\p{X}]{2,3}` / `(\p{X}+)y` / `\p{Alphabetic}+?\p{Nd}` at 0.17-0.24 s (utf8 property classes: subset construction 33-49% `make_state`, class kit partition 16%, sb_vprintf/strstr emission 10-15%), `(?:\d{1,64}){1,64}` 0.46-0.51 s (minimization 55%, subset construction 22%), `[a-z]{0,4096}` 0.39 s, `\b(?:fail|abort|panic)\b.{0,1024}?\b(?:disk|...)\b` 0.14-0.29 s.
Note ratio: a CPU second per 100 KB of emitted C is NOT the issue; the 11.4 s row emits nothing (refused).

## NONLINEAR PHASES

Exponent p means time ~ n^p, from doubling ratios in `evidence/stress_series_raw.tsv` (r = ratio per doubling; p = log2 r), all `build/pcrec` at 2930c53ba, `-o -`, CPU s.

### NP-1 DFA minimization (`pcrec_minimize_dfa`, src/opt/minimize.c:75-172)
- CONFIRMS the row's line: `(?:a|b){1,n}` byte, n = 2048/4096/8192/16384: 0.103/0.258/1.010/4.035 s, r = 3.5/2.5/3.9/4.0, so p -> 2.0 (x4 per doubling at the top). Share: perf self time 97.6% in `pcrec_minimize_dfa` at n=8192 (+1.5% `memset`, which is the per-round `memset(htab,-1,..)` inside it, so 99% with its own memset) and 98.4% at `[a-z]{0,16384}`. REFINEMENT of the row's "99.9%": 97.6-98.4% self, ~99% counting its memset; the remainder is `make_state`/`refine_by`.
- Other shapes with the same cost: `[ab]{n}` and `a{n}b` (p ~ 1.5 climbing to 1.8, 0.38-0.44 s at n=4096, 78% minimize + 9-11% `make_state`), `[a-z]{0,n}` bench shapes (1024/2048/4096/8192/16384: 0.03/0.12/0.37/1.50/6.05 s, p = 2.0), `(?:(?:a|b){n}c){2}` (1.30 s at n=4096), `(?:(?:a{1024}){2}){2}` 0.39 s (75% minimize), `(?:\d{1,64}){1,64}` 0.5 s, `((a)|ab){4000}c` 1.47 s (59%), a plain 4096-letter literal `a`x4096: 1.37 s (41% minimize, rest below).
- Where in the function (perf annotate, altrep n=8192): minimize.c:47 (state signature fill, `state_sig`, 28% + its load) and :146/:160/:169 (hash/key compare loops): the Moore-style refinement re-signs EVERY state each round (loop at 140-172) until the partition stops changing; rounds grow with the chain depth so total work is states x rounds x classes. The rounds count is inferred from the code and the x4 doubling, not measured.
- The cut-off: n beyond ~8192 (`a{n}b`) or ~4096 (nested forms) stops being quadratic because `--engine=auto` abandons the DFA (see NP-2 plateau). So the quadratic is visible only just under the cap.
- Smallest witness: `(?:a|b){1,2048}` 0.10 s (over 0.1 s); `[a-z]{0,4096}` 0.37 s; `a{2048}b` 0.15 s.

### NP-2 Subset construction (`make_state` src/ir/dfa.c:1728, with `cont_push`, `dhash`, `pcrec_build_dfa`)
- Random-word alternation, `--features all`, 64..4096 distinct 3-12 letter words, auto engine: 0.022/0.048/0.186/0.662/1.681/5.981/10.53 s (rc=0 up to 512; rc=1 refused from 1024 words: "pattern too large", 1.2-2.3 MB of emitted C), r = 2.2/3.9/3.6/2.5/3.6/1.8, so p ~ 1.5-1.9 (n^1.7 over 128..2048); perf self 64-69% `make_state`, 10-11% `cont_push`, 4-5% `dhash`. Annotate lines in `make_state`: dfa.c:1333 (the deferred-branch resume loop, 34%), :1183 (loop-context lookup `lctx_find`, 16%), :1332/:1224/:1235. The shape: closure walk per DFA state costs the width of the NFA state set; with words sharing starts the sets are wide.
- A REFUSED pattern pays the whole price: the 24 KB altwide s-4096 compile costs 11.4 s and then says "too large"; the word-count bound is knowable from the pattern text.
- Counted repeat of a capture-alternation `((a)|ab){n}c` (cap_alt): 0.100/0.365/1.49 s at n=1024/2048/4096, p = 2.0 (x3.7-4.1), subset 37-66% + minimize 31-59%; plateau 0.60 s past the cap.
- Wide classes, utf8: `\p{L}{n}`, n = 2/4/8/16/32/64 with `--max-emit-bytes=100000000`: 0.107/0.226/0.597/1.28/3.32/8.32 s, r ~ 2.1-2.6 so p ~ 1.2-1.4 (about 0.13 s per repetition at n=64, 78% `make_state`); `[^\p{L}]{2,n}` 0.11/0.18/0.39/0.55/0.74 s (n=2..32). One `\p{L}` is 0.03 s; the corpus's `[^\p{X}]{2,3}` is 0.2 s. Default limits refuse n >= 8 (3 MB emitted C) after 2 ms, so the corpus never reaches this under defaults; it is the bound behind the 53 `classes` rows.
- The post-cap plateau: `a{16384}b` / `[ab]{16384}`/ nested forms past the DFA attempt budget cost a flat ~0.28 s (`make_state` 58%, `pcrec_build_dfa` 21%, `dhash` 11%) before the VM takes over; `((a)|ab){16384}c` 0.60 s. Wasted work, constant in n.
- Smallest witness: 512 random words (0.66 s); `((a)|ab){1024}c` 0.10 s; `(1{0,30}?[^]abc][^abc]){28,30}0+|a` utf8 0.64 s (corpus row, 78% `make_state`).

### NP-3 Wasted DFA attempt before the VM fallback (flat plateau)
Same functions as NP-2; ~0.28 s (`a{n}b`, `[ab]{n}`, `(?:(?:a{n}){2}){2}` for n >= 8192), 0.6 s for the capture form; the corpus's `((a)|ab){4000}c` and the bench `[a-z]{0,16384}` are the in-budget but near-cap cases. Not nonlinear in n; named because it is the floor every large counted repeat pays once auto abandons.

### NP-4 Kit/facts planning: `pcrec_find_pos_mass`, `pcrec_req_cube`, `__popcountdi2` (src/core/findings.c:655, src/facts/req.c:328/513)
- Long literal `a`x n, byte, auto: n = 512/1024/2048/4096/8192/16384: 0.066/0.177/0.559/1.37/0.64/1.00 s (r = 2.0/2.7/3.2/2.5, p ~ 1.5 up to the cap; 8192 drops to the VM). At n=16384: `pcrec_find_pos_mass` 34%, `pcrec_req_cube` 20%, `__popcountdi2` 18% (a software popcount call, not the instruction), `make_state` 14%. At n=4096: minimize 41%, `pcrec_find_pos_mass` 14%, memset 9%, popcount 7%, `pcrec_req_cube` 6%. `pcrec_find_pos_mass` loops 256 bits per call and is called per candidate (`pcrec_find_pos_pick`, findings.c:667: a scan over all candidate positions per position).
- Long lookbehind `(?<=a{16384})x`, `--features lookaround`: 512..16384: 0.029/0.052/0.098/0.193/0.380/0.755 s: LINEAR (p = 1.0, r = 1.9-2.0) but 46 us per literal character; perf 45% `pcrec_find_pos_mass`, 23% `pcrec_req_cube`, 23% popcount. Lookbehind with 1024-16384 alternatives (`ab<i>`): 0.16/0.34/0.72/1.48/3.17 s, p = 1.1, then refused ("pattern too large", rc=1), same three functions at 22%+22%+12%.
- Smallest witness: `a`x1024 0.18 s; `(?<=a{4096})x` 0.19 s.

### NP-5 `cc_width` / the cover walk (src/gen/known.c:315, inlining `kn_walk`) plus NFA build
- `.*a` repeated n times (and `a*b` x n), byte, `--engine=dfa`: n = 512/1024/2048: 0.14/0.55/2.13 s (auto), r = 3.2/3.75/3.9, p ~ 1.9-2.0 (at 4096 the compile is refused after 1.0 s, rc=1). Profile (auto): `cc_width` 33-39%, `pcrec_cls_bits` 11%, `make_state` 7-9%, `pcrec_minimize_dfa` 7-12%, `pcrec_ast_visit` 6-11%, `frag_star` 4%, `nfa_class` 4-6%: the cover walk is quadratic in the chain length. `a*b` x n (star_chain): 0.10/0.37/1.41 s at 512/1024/2048, p ~ 1.9, `cc_width` 33%.
- Smallest witness: `(?:.*a){512}` (i.e. `.*a`x512) 0.15 s.

### NP-6 NFA build to the refusal limit (`nfa_class`, `pcrec_cls_bits`, nfa.c:845/617)
- `(?:(?:(?:(?:(?:(?:a|b){41}){41}){41}){41}){41}){41}` (depth 6 x 41; corpus-asw row, the single worst non-bench corpus row, 1.88-1.94 s, rc=0 under `--engine=vm`): under the default engine it builds NFA states until the 131072-state limit, then refuses (0.00 s in my first attempt without `--engine=vm` was a different parse path). Series with k in {8,16,24,32,41} (depth 6, `--engine=vm`): 0.32/0.35/0.40/0.49/1.89 s CPU; depth d (k=41) d=5: 0.29, d=6: 1.89. Dominated by `nfa_class` 47% + `pcrec_cls_bits` 23% + kernel page-fault time 20% under the auto engine; emission 45% under vm. Linear in states built, but the build runs to the limit before the refusal: a product-of-counts check on the AST would refuse in microseconds (not measured as a fix).
- Smallest witness: depth 5 x 41: 0.29 s.

### Not a problem (measured linear or flat)
- Regular literal alternation `w<i>x` x16384: 0.063 s (p ~ 1.1); parser nesting to the 250 cap: 2-4 ms (rejected); `anf_list`/`vars_assign`/`altcls_walk` appear (21%/13%/8%) only on the 16384-alt flat shape at 0.06 s.
- Compile of tiny patterns: 0.002-0.015 s.

## PROPOSED ROWS

(not filed by this lane; each carries its witness pattern for a later `tests/resource` compile-time witness; the Frank 2026-11-13 target is microseconds, at worst under a second)
1. [DFA-MIN-FAST] (existing; premise confirmed) minimization: n^2 -> n log n or better. Witnesses `(?:a|b){1,8192}` (1.0 s today), `[a-z]{0,8192}` (1.5 s), `((a)|ab){4000}c` (1.5 s). Not 99.9% but 97.6-98.4% self (+1.5% own memset) in `pcrec_minimize_dfa`.
2. [SUBSET-WIDE] subset construction `make_state` n^1.7 on wide literal alternations: witness 512 random words `(?:w1|w2|...)` 0.66 s (1024 words 1.7 s then refuses; the 4096-word altwide s-4096 pattern costs 11.4 s to be refused). Fix shape for the owner, not mine: a closure walk costs the whole set width per state.
3. [REFUSE-EARLY] refusals that burn the work first: altwide s-4096 11.4 s then "too large"; `(?:...{41}...)` depth-6 NFA built to 131072 states (1.9 s) then refused; `.*a`x4096 refused after 1.0 s. A size estimate before the build, or a cheap bound on the emitted bytes, returns in microseconds. Witnesses: the three above.
4. [DFA-ATTEMPT-PLATEAU] the auto engine's abandoned DFA attempt costs a flat ~0.28 s (0.6 s with captures) before the VM takes over: witness `a{16384}b`, `((a)|ab){16384}c`. Bound the attempt by a predicted-size test, or make the attempt cheaper.
5. [FACTS-POSMASS] `pcrec_find_pos_mass` x `pcrec_req_cube` x software `__popcountdi2` on long literals and lookbehinds: `a`x4096 1.4 s (n^1.5), `(?<=a{16384})x` 0.75 s (linear, 46 us/char), 8192 lookbehind alternatives 1.5 s. Witnesses `a`x2048 (0.56 s), `(?<=a{8192})x` (0.38 s).
6. [COVER-WALK-QUAD] `cc_width`/`kn_walk` in known.c: `.*a`x512 0.15 s, x2048 2.1 s (p ~ 1.95), `a*b`x2048 1.4 s.
7. [CLASS-UTF8-FLOOR] utf8 property classes: `[^\p{L}]{2,3}` 0.2 s, 53 corpus `classes` rows 0.17-0.24 s, one `\p{L}` 0.03 s, `\p{L}{n}` p ~ 1.3 (0.13 s per repetition at n=64): `make_state` + class kit partition + `sb_vprintf`/`strstr` in emission. Witness `[^\p{L}]{2,3}` utf8.
8. [CENSUS-BENCH-ROOT] `scripts/cls_identity.py` BENCH_ROOT is the Mac path, so the census skips bench on this box (1,424 triples, 101 s CPU, 93 of the 184 slow rows). Make it per-box (the CLAUDE.md MANDATE gives each box's path). Without it the census undercounts the slow population by half.
