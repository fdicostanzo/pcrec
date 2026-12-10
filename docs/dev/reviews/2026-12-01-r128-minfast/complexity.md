# CRITIC complexity: r128 minfast

## Findings

### COMPLEXITY-1 (CONFIRMED, doc; effort trivial; blast radius: goal 2's wording and fact 2 of the choice) The stated bound is the core loop's, not the minimizer's: the design text's minimizer is O(n*ncls + m log m), and goal 2 and the algorithm section state two different bounds
- R/subject/min_fast.md:12 says "O(m log n) in the machine's defined transitions m and states n"; :59 says "O(n + m log m) in m defined transitions". Two different bounds for one claim.
- Neither is the cost of the minimizer the text specifies. Three kept/added steps are Theta(n*ncls) regardless of m: (a) B2's "build the transition list" (:170) from `tr[ncls]` must read every cell (the prototype does it twice: count pass R/evidence/vl_prototype_block.c:6-7 and label-major fill :13-24, both n x ncls); (b) the kept rebuild (src/opt/minimize.c:209-213) copies ncls ints per final class, Theta(final*ncls), and allocates two arena blocks per class (:202, :209); (c) Valmari's incoming-adjacency build is O(n+m) (prototype :57-63). So the honest statement is O(n*ncls + n*natoms + m log m), m >= 2n because the EOL and END labels define a transition on EVERY state (:73 "END always").
- This is NOT a speed problem on pcrec's machines, because the cell term is capped: PCREC_MAX_DFA_STATES_TABLE = 32000 (not raisable) and PCREC_MAX_TABLE_ENTRIES = 2,000,000 states*classes (`build/pcrec --list-limits`), so the scan is at most 2M cell reads (~ms). It matters for the TEXT: fact 2 (:59, "Cost scales with defined transitions, not cells ... against Hopcroft's O(k n log n) over all k columns") is not a discriminator, because the input is a dense `tr[ncls]` table and both algorithms pay Theta(n*ncls) to read it; the discriminator is fact 1 (partiality) alone. Measured witness of the gap: `(?:abcdefghijklmnopqrstuvwxyz0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ){1,50} --engine=dfa` under $K/probe/pcrec_probe: `n=3101 ncls=63 defined=3100 cells=195363` (63x more cells than defined transitions).
- Fix shape: state goal 2 as "O(n*ncls + m log m), the first term the cost of reading the dense table (<= PCREC_MAX_TABLE_ENTRIES), the second Valmari's"; drop fact 2 or reword it as "the refinement work scales with defined transitions".

### COMPLEXITY-2 (CONFIRMED, speed/design; effort small; blast radius: unit B3 and its gate) B3 as written is a constant-factor change of the WRONG SIGN on wide byte sets; the "41-42%" share is real, the inference "a call costs O(set members)" is not a saving
- Claim (R/subject/min_fast.md:119, :172): after B1+B2 `refine_by` is 41-42% of the compile; "through the primitive a call costs O(set members) marks, and an identical set splits nothing".
- The SHARE holds. perf record -F 20000, --no-children, on $K/probe/pcrec_vl (B1+B2 prototype), --engine=dfa: `refine_by` self 39.2% `(?:a|b){1,16384}`, 40.5% `[a-z]{0,16384}`, 42.2% `(?:a|b){1,31000}`, 44.5% `[a-z]{0,31000}`, 36.9% `[^a]{0,16384}`.
- The COST MODEL does not. The input to each call is the NFA state's inline 32-byte bitmap (`uint8_t cls[32]`, src/core/internal.h:2562; dfa.c:352), so a member list costs 32 bytes + |S| to enumerate, and a mark is a swap with four stores (vs one load/store per byte today). Today's step is Theta(256 * N) over the N N_CLASS/N_WCHAR NFA states; B3's is Theta(sum_i (32 + |S_i|)) = Theta(N) too. Linear before and after: a constant factor, which goes the wrong way when |S| approaches 256. "An identical set splits nothing" still pays all |S| marks plus the touched-block walk.
- MEASURED (I built the design TEXT of B3: one 256-element refinable partition, mark-all + split giving the smaller part the new index, canon by lowest element at the end; scratch `complexity/dfa_b3.c`, linked with $K/probe/minimize_vl.o as `complexity/pcrec_vlb3`; emitted C IDENTICAL to pcrec_vl on 21 patterns incl. 6 `-e utf8` island patterns, `complexity/idpats.txt`). perf stat task-clock, median of 3, --engine=dfa:

| pattern | VL (B1+B2) | B3 as designed | B3 + dedupe |
|---|---|---|---|
| (?:a|b){1,31000} | 53.0 ms | 39.8 (-25%) | 39.0 (-26%) |
| [a-z]{0,31000} | 67.9 | 55.8 (-18%) | 49.7 (-27%) |
| [^a]{0,15600} | 37.8 | 47.9 (**+27%**) | 29.3 (-22%) |
| [^a]{0,31000} | 75.0 | 94.7 (**+26%**) | 55.4 (-26%) |

  With B3, `p_refine_bits` (the primitive's mark+split, inlined) is 54.6% self on `[^a]{0,16384}` against old `refine_by`'s 36.9%. Wide sets are everyday shapes (`.`, `[^"]`, `\W`, `[^\n]`).
- The general form that wins everywhere: refinement by a set already applied is idempotent, so skip a set identical to one applied before (FNV of the 32 bytes, an open-addressed table of pointers; the `B3DEDUP=1` column; IDENTICAL output on the same 21 patterns, and identical by idempotence). That makes the step Theta(32 N + 256 * distinct sets), and the primitive call is then paid once per DISTINCT set. A counted repeat has a handful.
- B3's gate (:172, "perf on the witnesses showing the class step's share fall from 41-42%") would PASS on the two chain witnesses while `[^a]{0,n}` regresses 26%. Fix: add a wide-set witness (`[^a]{0,16384}`) to B3's gate, and either dedupe in `eqclasses` before calling the primitive or state B3 as a simplification-only unit with a measured no-regression bound.

### COMPLEXITY-3 (CONFIRMED, doc/design; effort trivial; blast radius: goal 2's measurable form) Goal 2's "minimization's self share under 15%" is a SHARE, and the design's own B3 breaks it without touching the minimizer
- R/subject/min_fast.md:12: "minimization's own self share falls from 98% to under 15% of the compile". On B1+B2 (pcrec_vl) it holds: `pcrec_minimize_dfa` self 8.1-11.8% at 16384 and 10.6-12.1% at 31000 (perf -F 20000, --no-children, --engine=dfa, `(?:a|b){1,n}`, `[a-z]{0,n}`, `a{0,n}`).
- After B3 (built per the text, `complexity/pcrec_vlb3`, same minimizer object), the SAME minimizer is 19.8% `(?:a|b){1,16384}`, 18.2% `[a-z]{0,16384}`, 19.1% `(?:a|b){1,31000}`, 17.2% `[a-z]{0,31000}`: over the 15% line only because the denominator shrank. The criterion measures the neighbours, not the minimizer.
- Fix shape: state goal 2's measurable form as absolute CPU of the whole compile (the witness bound already does that) plus a GROWTH check of the minimizer's own samples (see COMPLEXITY-4: 6.7x-8.9x per 8x n), not a share. If a share is kept, pin it to B2 explicitly and say B3 raises it.

### COMPLEXITY-4 (CONFIRMED, answer to the ONE question; doc for :163) Goal 2 is TRUE for the minimizer on pcrec's machines; the superlinear steps left after the fix are NOT in minimization, and one of them (kset) also fires WITHOUT merging, which :163 does not say
- Scope of "pcrec's machines": n <= PCREC_MAX_DFA_STATES_TABLE = 32000 (not raisable; `(?:a|b){1,32000} --engine=dfa` refuses ">32000 states"), n*ncls <= PCREC_MAX_TABLE_ENTRIES = 2,000,000. So log n <= 15, and the asymptotic claim is tested up to 31,000 states.
- WHOLE COMPILE, Moore (pcrec_vl with MINFAST_MOORE=1; /usr/bin/time %U+%S for the first three rows, perf stat task-clock for the rest; median of 3), ratio per doubling:
  - `(?:a|b){1,n}` --engine=dfa, n=2048/4096/8192/16384: 0.09/0.24/1.01/4.10 s, ratios 2.7, 4.2, 4.1
  - `[a-z]{0,n}`: 0.12/0.37/1.52/6.18 s, ratios 3.1, 4.1, 4.1
  - `a{0,n}` (default engine), n=3125..25000: 0.29/0.89/3.60/14.64 s, ratios 3.1, 4.0, 4.1
  - merging `(?:get|post|put|delete|patch){1,k}` --engine=dfa (emit caps raised to 1e9 so no size retry), k=250..2000: 249/540/2038/7707 ms, ratios 2.2, 3.8, 3.8
  - adversarial A1 (atoms + END column + merges, n=1202 -> 903 at k=300 per MINPROBE): `(?m)(?:\b[a-z]|^\d|\s$|\B_){1,k}` --features all --engine=dfa, k=500/1000/2000: 25.1/70.3/244.8 ms, ratios 2.8, 3.5 (k=4000 refused by both)
  - adversarial A2 (wide alphabet, sparse: ncls=63, defined/cells = 1/63): `(?:abc...XYZ){1,k}` (62 distinct bytes), k=60/120/240: 4.56/10.62/42.23 s, ratios 2.3, 4.0. At k=240 this is 42 s of Moore, the costliest witness I found, 7x the design's worst.
- WHOLE COMPILE, prototype (pcrec_vl, perf stat task-clock, median of 3), n = 3900/7800/15600/31000:
  - `(?:a|b){1,n}`: 12.4/16.9/28.9/54.8 ms, ratios 1.36, 1.71, 1.90
  - `[a-z]{0,n}`: 12.9/18.8/35.5/67.9 ms, ratios 1.46, 1.89, 1.91
  - `a{0,n}` --engine=dfa: 12.6/19.1/36.3/68.2 ms, ratios 1.52, 1.90, 1.88
  - A1 k=500/1000/2000: 13.9/25.2/49.1 ms, ratios 1.81, 1.95
  - A2 k=60/120/240/480: 239/149/272/528 ms, ratios (0.63), 1.82, 1.94. k=60 is slower than k=120; not investigated, and not in the minimizer (0.6% self)
  - merging k=250/500/1000/2000: 73/77/224/770 ms, ratios 1.05, 2.93, **3.44 (still quadratic)**
- MINIMIZER'S OWN SAMPLES (perf record -F 20000, --no-children, self of `pcrec_minimize_dfa` in pcrec_vl) for 8x the size: `(?:a|b)` 10 -> 67 (6.7x), `a{0,n}` 11 -> 98 (8.9x), merging k 250 -> 2000 16 -> 91 (5.7x), A2 60 -> 480 22 -> 148 (6.7x); A1 4x: 3 -> 16. That is linear to n log n: no superlinear step remains in the prototype minimizer. `refine_by` for 8x: 35 -> 198 (5.7x), linear (COMPLEXITY-2).
- WHAT REMAINS SUPERLINEAR (not minimization; perf self at the larger size, pcrec_vl):
  - (a) kset `wdrain`+`wclose` (src/facts/kset.c): merging k=2000, 52.9% + 20.8%; ratio 4.3x of their samples per doubling at 500 -> 1000 -> 2000. **It also fires on a NON-merging shape:** `(?:[^"]|\\"){1,n}` --engine=dfa (the quoted-string idiom) 185 -> 689 ms for 3900 -> 7800 (3.7x), with 60.3% `wdrain` + 20.4% `wclose` + 12.1% `pcrec_width_walk`. :163 ties kset-quad to "the merging shape"; the subject's "OPEN QUESTIONS, kset-quad" section is absent (COMMON gap). The [KSET-QUAD] row (plan, b97229a77 subject line) should carry this non-merging witness.
  - (b) subset construction: `(?s).{0,n}x` --engine=dfa 166 -> 612 ms for 3900 -> 7800 (3.7x), `make_state` 65.8% + `dhash` 8.2%; the minimizer is 0.5%. That is NP-2/[SUBSET-WIDE] (:164), correctly out of scope, but it is a CHAIN shape with a dot class rather than [a-z], so "the witnesses are chains" (:50) is shape-sensitive: the wide-class chain is quadratic in another phase.

### COMPLEXITY-5 (CONFIRMED, design/doc; effort small; blast radius: the "which alphabet refiners it serves" table and goal 3's count) The refiner table misses a sibling: `pcrec_clskit_atoms` (src/gen/clskit.c:497-523) is a fifth byte-partition refiner, with the SAME numbering rule as `refine_by`. The ctx_atoms and island_atoms exclusions are right, but one stated reason is wrong
- clskit.c:492-496: "THE SHARED BYTE->ATOM TABLE over `nset` byte sets: an atom is a distinct SIGNATURE (the set of classes a byte belongs to), numbered by first occurrence over bytes 0..255". That is the coarsest refinement of the 256 bytes by `nset` sets, numbered by lowest member. It is the design's canonical rule (:112). It is built by signature interning (`intern_records`, :358, also used at :413, :428, :1004), and gen/ sits above ir in the layer order (:80), so the primitive is reachable from it. Found by `grep -rn "intern_records\|first occurrence" src`.
- It is ABSENT from the table at R/subject/min_fast.md:115-122 and from goal 3's measurable "grep -c of hand-written refinement loops in src/ goes from 2 ... to 0" (:13). By the design's own definition the count is 3. Serving it is probably NO for the island_atoms reason: the per-byte signatures are needed anyway to build each class's 64-bit atom mask (clskit.c:517-521), so grouping is a by-product. But the table must say so, and goal 3's "0" must exclude it by name.
- ctx_atoms (:120): the verdict NO is right, and its cost is Theta((ncls + nchr) * (nctx + 16)) with no superlinear term (dfa.c:381-426). But "its universe is at most 16 atoms" is wrong. The ELEMENTS are the ncls byte classes (<= 256) plus the island's nchr character atoms. 16 (PCREC_MAX_CTX_ATOMS) bounds the BLOCKS. The real reasons are the key-sorted numbering and the `atomvec` values being output, and those suffice.
- island_atoms (:121): NO is right. The vectors (`chrvec`) are output, and the cost is Theta(nseg * niset) after a qsort of the cuts, bounded by PCREC_MAX_CHAR_STEP_SETS/ATOMS. Nothing superlinear in n.
- The missing general form, and its unlock: COMPLEXITY-2's dedupe (refine once per DISTINCT set) is the general form for every refiner fed a multiset of sets: eqclasses, the checker's "fourth call kind" (:122) and clskit's `nset` sets. It belongs in the primitive's caller contract ("callers pass distinct sets, or the primitive dedupes"). Trigger: B3's wide-set witness.

### COMPLEXITY-6 (CONFIRMED by reading, doc; effort trivial; blast radius: §Unlocks :176-180) Only one of the three Unlocks has a trigger that is a measurement; one has none
- Island machines (:178): the trigger is "a measured island artifact size or compile cost that matters (a census row)". That is a real trigger, but it names no measurement or threshold. Sharpen it: name the census command (mincensus's method on `-e utf8` patterns) and the cost line, e.g. the island machine's state count before and after a scratch minimization.
- [AUTOMATON-KIT] (:179): NO trigger at all. It is a statement of identity ("is this primitive"), not an unlock filed with a trigger. Either drop it from Unlocks and put it in a cross-reference line, or give a trigger ("when [AUTOMATON-KIT] starts its design step").
- Equivalence of two machines (:180): the trigger is "the tool's design". That is a schedule event, not a measured need (memory pcrec-build-under-measurement asks for a measurement). Acceptable only if the tool row itself carries one.
- Missing unlock, from this lens: the dedupe general form (COMPLEXITY-5), with the trigger "B3's wide-set witness regresses".

## PROBED-AND-HELD

- Per-loop bounds of the design text, from text or code (n states, k = ncls, m defined transitions incl. 2n EOL/END, a = natoms <= 16):
  - bit-set initial partition (:67): <= 8a refine_by calls, each Theta(n) to build the member list + O(|set|) marks + O(min side) relabel = Theta(8an) <= 128n. Today's key list (minimize.c:126-136) is Theta(n * keys * a), keys <= 256^a in principle (tagged distance sets), measured keys0 <= 3 on all my probes (MINPROBE). So both are linear. The design form is up to ~40x more passes than today's on a 16-atom machine, but it is bounded and small (n <= 32000). HELD, not measured, because the prototype keeps the key list.
  - transition list from n x k cells: Theta(nk) <= 2M (COMPLEXITY-1). The label-major fill in the prototype also gives the label sort for free. If the build instead sorts (tail,label,head) triples with qsort, it is O(m log m), still inside the bound.
  - Valmari core: O(m log m) by [Val12]. The minimizer's samples grow 5.7-8.9x per 8x (COMPLEXITY-4).
  - rebuild minimize.c:184-237: Theta(n + final*(k + a)) plus 2*final arena allocations. Linear. On non-merging calls (13,663 of 14,911 per reach.log) it is skipped (`nparts < n`).
  - memset/scope: Moore's per-round `memset(htab)` (1.2-1.5% at B) disappears. The prototype's memsets and callocs are Theta(n + m), once.
  - pcrec_partition_canon: Theta(n + nb), one pass by element index.
  - B3 eqclasses: Theta(sum (32 + |S_i|) + 256), against today's Theta(256 N) (COMPLEXITY-2).
- B3's 41-42% share, re-measured independently: 36.9-44.5% across 5 witnesses (COMPLEXITY-2). SUPPORTED as a share.
- Goal 2's witness bound (:157-158, 1 s CPU, B/new >= 50x): `(?:a|b){1,16384}` 4.10 s vs 20-29 ms; `[a-z]{0,16384}` 6.18 s vs 30-35 ms. Ratios 140-200x. HOLDS.
- Adversarial for Valmari's work: no family showed superlinear minimizer samples: A1 (3 atoms, END, merges), A2 (ncls 63, 1/63 sparse), merging get/post, plain chains. With n <= 32000 the log factor is <= 15. HELD (4 adversarial shapes, 4 sizes each).
- Initial-key/atom adversaries: `(?m)(?:\b[a-z]|^\d|\s$|\B_){1,300}` natoms=3 keys0=3; `(?:\ba|a\b|\Ba){1,200}` natoms=2 keys0=2; `\b(?:a|b|\W){1,300}\b` keys0=3. No shape grew keys with n. HELD.
- B3 identity (my build of the design text, with and without dedupe): IDENTICAL emitted C vs pcrec_vl on 21 patterns (15 byte, 6 `-e utf8` island). Witness sizes: smallest 1 pattern atom (`\w+\d`), largest 31,000 states.
- Spend: about 700 single-pattern compiles (timing medians of 3, perf records, 42 cmp.sh pairs, ~30 probes). ZERO emit_sweep runs. Scratch: complexity/{t.sh,ps.sh,pr.sh,fam*.log,b3t.log,dfa_b3.c,pcrec_b3,pcrec_vlb3,idpats.txt}.

CRITIC COMPLETE
