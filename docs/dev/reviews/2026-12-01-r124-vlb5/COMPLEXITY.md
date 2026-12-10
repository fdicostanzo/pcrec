# CRITIC complexity: vlb5 (r124)

## Findings

### COMPLEXITY-1: the judging walk re-enters a group at every reference, so it is EXPONENTIAL in the reference DAG (no memo, no cap binds)

- **Status:** CONFIRMED from the design's text (§6.2.2 "The judging walk", step 2), with libpcre2's cost measured on the same family; pcrec's cost cannot be run until V3 is built. **Severity:** speed (a compile that does not end), design. **Effort:** small (one memo bit per group, plus its argument). **Blast radius:** every pattern whose deferred lookbehind reaches a group shared by two or more references; V1 (edges) and V3 (the walk).
- **The text.** Step 2: "a reference or call to any other group: the walk enters that group's body ..., adds the group to the path, and meets what lies there". The only memo stated is for LOOKBEHINDS ("A lookbehind already judged is skipped", step 1; step 3's last bullet). The path is a DFS stack (groups "in the walks now open"), so it bounds DEPTH, not the number of entries: a DFS with no visited set enumerates every path of the reference DAG.
- **Witness family:** `()(\1\1)(\2\2)...(\k\k)(?<=\k)x` (each group references the previous one twice, every width 0). From `(?<=\k)` the walk enters group j 2^(k-1-j) times: 2^(k-1) body entries in all. The 65535 running-sum check (step 2, DC-2) never fires, because every sum is 0; nothing else stops it (every width finite, no duplicate name, no enclosing or on-path target). Zero-width stand-ins work the same way: `(\b)`, `(a{0})`, `(?=a)`. With width 1 (`(a)(\1\1)...`), the ceiling stops the walk after about 2^17 entries, which is harmless. So the hazard is exactly the zero- and small-width class.
- **libpcre2 on the same family** (kit/ora.py, wall from /usr/bin/time, all COMPILE OK): k=4, 8, 12, 16, 20, 24: 0.01 s each; k=50, 100, 400: 0.01 s; k=2000 (21,787 bytes): 0.03 s. libpcre2 is linear here: it does not re-walk a measured group. Rev 5.2's claim "libpcre2 measures it again" is about a LOOKBEHIND met again, not about groups. At HEAD pcrec refuses the family (a reference in a lookbehind), so after stage 2 it is a newly compiling pattern that hangs the compiler where libpcre2 answers in 30 ms.
- **No cap binds first.** limits.def has no walk budget, no group-count cap and no reference-depth cap for this walk. `PCREC_MAX_POSS_REF_DEPTH` (64) is possessify's own and is not on this path. `PCREC_MAX_GROUP_DEPTH` (250) bounds nesting, and the family nests nothing. libpcre2 does have one: err 135 "lookbehind is too complicated". A single-reference chain `(a)(\1)(\2)...(\{k-1})(?<=\k)x` compiles at k=2000 and is 135 at k=2001 (bisected). It is not a depth-only count either: G=1500 with L=1000 lookbehinds is 135 at the FIRST lookbehind's offset, 14900, while L=100 compiles. The design names neither the budget nor a stated divergence for it.
- **Fix shape (class: an unmemoised DFS over a DAG).** Mark a group CLEAN when its walk returns without a stop, and skip a clean group on any later entry, from any lookbehind. The argument is the one step 3 already gives for judged lookbehinds, applied to groups. A clean group's walk could stop later only on (a) an item-local fault (enclosure, duplicate name, unbounded `hs`, latent `(?|`), which is path-independent and would have stopped it the first time, or (b) a target on the current path, which needs a cycle through the clean group that its first walk would have met. Lookbehinds met inside are judged once anyway. With the mark, the walks over all lookbehinds cost O(n + R + C) group entries in total. The design should also STATE whether pcrec adopts a 135-style budget (a D26 tier question: pcrec-only accepts past libpcre2's budget are answers-correct). Sibling sites, by grep: one walk (DC-9, "the walk's one home"), so one site.

### COMPLEXITY-2: the references-followed column is O(n · Σ|region|) by Jacobi rounds, and "the parser bounds" n is false

- **Status:** CONFIRMED from the text and code (no cap exists); the time at scale is UNMEASURED, because the column is not built. The design's own figure is superlinear, and per this lens's rule that is a finding unless a cap binds first AND its time is measured. Neither holds. **Severity:** speed, doc. **Effort:** small to medium (evaluation order). **Blast radius:** V1; every pattern with a deferred lookbehind and a long reference or call chain.
- **The text** (§6.2.1 "The iteration", "Termination and cost"). "Each round reads the previous round's values. The loop runs n + 1 rounds", and "Each round walks n region roots, so the new column costs O(n²·size) ... n is at most the group count, which the parser bounds."
  - Rounds: Jacobi, so a dependency chain of length n needs n rounds. `(a)(\1)(\2)...(\{n-1})(?<=\n)x` is n rows and n rounds.
  - Per round: Σ|region| over the rows. Regions nest, but no node lies in more than `PCREC_MAX_GROUP_DEPTH` (250) regions, so Σ|region| ≤ 250·N.
  - Bound: O(n·250·N) per column, three columns (`lo`, `hi`, `hs`). That is quadratic in pattern length with a constant of up to 250.
- **"The parser bounds" the group count is false.** limits.def has no group-COUNT row; the only group rows are `PCREC_MAX_GROUP_DEPTH` (nesting) and `PCREC_MAX_TEMPLATE_GROUP` (substitution templates only). src/parse/parse.c:1724 and src/parse/mod_named_groups.c:264 do `cx->ncap++` with no check. The same false premise sits in TODAY's comments: callgraph.c:724-728 (Warshall "needs no cap of its own — `PCREC_MAX_GROUP_DEPTH` and the parser's group numbering already bound it": depth does not bound count) and postresolve.c:100-104 ("bounded by a term the parser already bounds").
- **No other cap binds first.** libpcre2's err 135 stops a single chain at depth 2000 (COMPLEXITY-1), but many shallow chains stay legal. pcrec has no 135.
- **Today's analog, measured** (the call fixpoints, whose shape this column copies). Rounds × whole-tree publish visit, `filler` family: a T-target call chain, then N=30000 one-byte items, then a refusing deferred lookbehind (refused at postresolve, so nothing is emitted). With `-fno-possessify` (COMPLEXITY-4 isolates that pass), CPU at T=200, 400, 800, 1600 is 0.09, 0.21, 0.71, 3.62 s: x2.3, x3.4, x5.1 per doubling. The cubic terms of COMPLEXITY-3 take over above T=400.
- **Fix shape (class: a Kleene loop where a topological order would settle in one pass).** Evaluate the rows in reverse topological order of the edge graph (SCC condensation), iterating only inside a nontrivial SCC. A DAG of rows then settles in ONE pass, O(Σ|region|). The cycle absorption the design relies on ("a cycle saturates to UNBOUNDED, with no cycle test") still holds inside an SCC. callgraph.c's own header (line 12) already claims "a memoised fixpoint over the SCC-condensed graph", which the code is not (doc drift, same site). Alternatively name a group-count or row cap and measure the time at it. Sibling sites: the three existing fixpoint loops (callgraph.c:836, :856, :877), which the design folds into the one loop function. One fix serves all four columns.

### COMPLEXITY-3 (pre-existing, on V1's site): `pcrec_callgraph_build` is CUBIC in call targets T

- **Status:** CONFIRMED (measured; stack-sampled). **Severity:** speed, pre_existing. **Effort:** small (part is in V1's own rewrite). **Blast radius:** any pattern with many call targets; V1 rebuilds this function.
- **Three cubic terms at 2930c53ba:**
  1. Warshall closure, callgraph.c:748-753: O(T³). Its comment says it "needs no cap" (see COMPLEXITY-2).
  2. `cg_eligibility`'s DAG rounds, callgraph.c:528-552: up to T rounds × T² `reaches` probes when callers precede callees.
  3. `cg_index`, a LINEAR search (callgraph.c:174-178), inside every publish callback (`cg_minw_publish` :262, `cg_cwmax_publish` :317, `cg_cwmin_publish` :348) for every `A_CALL`, every round: T rounds × C calls × T.
- **Measured** (`chain`: `(?<g1>a(?&g2))...(?<gT>b)(?<=(?&g1))y` plus a refusing tail, refused at postresolve; `-fno-possessify`; /usr/bin/time; one compile each):

  | T | CPU (s) | ratio |
  |---|---|---|
  | 250 | 0.01 | |
  | 500 | 0.10 | x10 |
  | 1000 | 0.75 | x7.5 |
  | 2000 (37,811 bytes) | 5.74 | x7.7 |

  Written callee-first (`chainrev`): 0.34 s at 1000, 2.54 s at 2000, x7.4. Three gdb stack samples at 2000 landed in (1) `pcrec_callgraph_build` (the closure), (2) `cg_eligibility` → `pcrec_callgraph_reaches` (:534), and (3) `cg_index` ← `cg_cwmin_publish` (:352). No `limits.def` row binds first: `PCREC_MAX_SPLICE_*` count splice nodes, not targets.
- **What stage 2 does to it.** V1 keeps `reach`, `site` and the eligibility evaluation ("do not move"), and says "the existing columns' cost does not change". RDY-8 moves the column arrays to group-number indexing, which would remove term 3 IF the publish step reads `tab[target]`. The design does not say the publish callbacks and the widened `cg_length_calls` (whose `A_CALL` arm also calls `cg_index`, :934) stop calling `cg_index`. The fix shape is a text line in V1: every column read and edge mark indexes by group number (O(1)), and `cg_index` stays only where the target-indexed arrays need it, through a `group → index` array built once (O(G)), not a scan. Terms 1 and 2 are pre-existing and outside stage 2's scope. They belong to a K-row (a named cap or an SCC-based closure), filed with the growth sweep.

### COMPLEXITY-4 (pre-existing, not a stage-2 path; it dominates the paths stage 2 widens): possessify's K93 call-site context fixpoint is O(T·N) in TIME AND ARENA MEMORY

- **Status:** CONFIRMED (measured; stack-sampled). **Severity:** speed and memory, pre_existing. **Effort:** medium. **Blast radius:** every call-bearing pattern with a deep call chain; it reaches the describe path through V3 (COMPLEXITY-5).
- **The loop.** src/opt/possessify.c:2313-2321, `pss_run`: `do { P->cc_grew = false; pss_root(P, root); } while (P->cc_grew);`.
  - It walks the WHOLE tree once per round, and needs about one round per level of call-chain depth.
  - Each round allocates (`pc_new` → `pcrec_arena_alloc`, possessify.c:1412), and the arena never frees.
  - It is reached from `pcrec_select_engine` → `run_possessify` (select_engine.c:571), which runs BEFORE `pcrec_postresolve` (compile.c:2988 then :3006).
- **Measured** (`filler`: a T-target call chain, then N one-byte items, then a refusing deferred lookbehind; refused at postresolve; default flags; one compile each).

  T=100, N doubling (x2.0 per doubling, linear in N):

  | N | CPU (s) | RSS |
  |---|---|---|
  | 15000 | 0.25 | 61 MB |
  | 30000 | 0.50 | |
  | 60000 | 1.05 | |
  | 120000 (121,609 bytes) | 2.18 | 456 MB |

  N=30000, T doubling (x2.0 to x2.6 per doubling, linear in T):

  | T | CPU (s) | RSS |
  |---|---|---|
  | 100 | 0.50 | 117 MB |
  | 200 | 0.99 | 214 MB |
  | 400 | 2.01 | 414 MB |
  | 800 | 4.52 | 837 MB |
  | 1600 (59,811 bytes) | 11.80 | 1.78 GB |

  - The 1.78 GB compile is of a REFUSED pattern.
  - Controls: the same T and N with independent targets (one round), at T=800, cost 0.03 s and 30 MB. With `-fno-possessify`, T=800 costs 0.71 s and 26 MB. `--engine=vm` and `-fno-splice-calls` are unchanged (2.0 s, 414 MB at T=400).
  - Two gdb samples at T=800 landed in `pss_cat` → `pc_new` → `pcrec_arena_alloc` and in `first_of` (both under `pss_root` ← `pss_run`).
- **Not stage 2's to fix.** The design keeps possessify's fold as it is (§6.2.1 F16, "It stays its own fold"). It is reported because it is the measured cost on the very families this lens was asked to build. It is quadratic in pattern length when T and N both grow, with no cap. And COMPLEXITY-5 routes it onto a path that is linear today. Fix shape (class: a per-round whole-tree walk where a worklist over changed call sites would do; per-round allocation never reclaimed): a K-row for [GROWTH-SWEEP]. A sibling of K151 (the call-chain family's memory at emission), on a different site.

### COMPLEXITY-5: V3's describe route turns `--count-groups` from a linear parse into the superlinear front half, and the planned measurement cannot see it

- **Status:** CONFIRMED (both sides measured on the same pattern files). **Severity:** speed and memory, design. **Effort:** small (the measurement plan's population, plus a manager choice). **Blast radius:** `pcrec_count_groups` (the CLI's `--count-groups`, tests/spec_mod0 check02, tests/registry/axes_registry_check.sh); V3, §6.2.4 G14/RDY-7.
- **The text.** §6.2.4: "the route is to drive `compile_driver`'s front half ..., stopping after `pcrec_postresolve`", which is `pcrec_callout_sites` .. `pcrec_postresolve` in compile.c's order. That order includes `pcrec_callgraph_build` (COMPLEXITY-3, cubic in T) and `pcrec_select_engine` → possessify (COMPLEXITY-4, O(T·N) time and memory). The cost check is "the describe path's wall time, before and after, over its callers' populations (check02, the axes_registry spelling probe)". Those populations hold only short patterns, so a before/after over them cannot show a superlinear term.
- **Measured.** Each witness pattern below refuses AT postresolve, so a full compile of it costs exactly the proposed front half.

  | pattern file (complexity/gen/) | `--count-groups` today (parse only) | the front half (the compile, refused at postresolve) |
  |---|---|---|
  | `filler_30000_1600.pat` (59,811 bytes) | 0.01 s CPU, 23 MB, prints 1601 | 11.80 s CPU, 1.78 GB RSS |
  | `chain_2000_0.pat` (37,811 bytes) | 0.01 s, 8 MB, prints 2001 | 6.67 s, 402 MB with possessify; 5.74 s with `-fno-possessify` |

- **The design's fallback does not cover these.** "Running the passes only when the parse recorded a deferred lookbehind" does not help, because every witness has one. A small text fix:
  - add a growth family (these two, at doubling sizes) to the build's describe-path measurement, with a stated acceptance bound;
  - and/or stop the describe route after `pcrec_callgraph_build` + `pcrec_postresolve` without `pcrec_select_engine`, if select_engine raises no refusal the describe contract needs. That is the manager's call, and the build must grep select_engine's refusals to decide it.

### COMPLEXITY-6: the per-lookbehind walk is L × G² today; the design keeps "K127's shape" for the closure and an L factor for the judging walk

- **Status:** CONFIRMED for today (measured). For the design, derived from the text. **Severity:** speed. **Effort:** small (a FIFO worklist; COMPLEXITY-1's mark). **Blast radius:** V1 (the row closure), V3 (the judging walk's per-lookbehind entries).
- **Today.** `pcrec_postresolve` calls `pcrec_callgraph_lookbehind_recurses` once per deferred lookbehind (postresolve.c:153-155). That function (callgraph.c:977-998) scans ALL n targets per `grew` pass, so it takes n passes when callees are indexed before callers, which is O(n²) per lookbehind. Each region adds `cg_find` (a whole-body visit) and `cg_length_calls` (with the linear `cg_index`, :934). Nothing is shared across lookbehinds.
- **Measured** (`manylbrev`: a G-target call chain written callee-first, L lookbehinds `(?<=(?&g1))y`, a refusing tail; `-fno-possessify`; one compile each).

  L doubling at G=400 (linear in L):

  | L | CPU (s) |
  |---|---|
  | 0 | 0.02 |
  | 500 | 0.13 |
  | 1000 | 0.24 |
  | 2000 | 0.47 |
  | 4000 | 0.92 |

  G doubling at L=2000:

  | G | CPU (s) | with L=0 |
  |---|---|---|
  | 200 | 0.13 | |
  | 400 | 0.47 | |
  | 800 | 1.78 | 0.18 |
  | 1600 (53,799 bytes) | 7.18 | 1.32 |

  The postresolve share is 1.60 s at G=800 and 5.86 s at G=1600: x3.7 per doubling of G, so L·G². Written caller-first (`manylb`), the same walk settles in one pass: 0.23 s at L=4000, G=400.
- **The design.**
  - §6.2.1 "Rows": "A worklist builds it, K127's shape". Built in K127's rescan shape, the closure is O(n²). It is built ONCE, so it is not L-multiplied, but it is still superlinear.
  - §6.2.2: the judging walk runs per lookbehind from its own body, and only JUDGED LOOKBEHINDS are skipped. So each lookbehind re-enters every group it reaches: at least L × |closure|, before COMPLEXITY-1's path multiplicity.
  - The design does not state either cost.
- **Fix shape.** A FIFO worklist (push a row when first marked, never rescan) makes the closure O(rows + edges). COMPLEXITY-1's CLEAN mark, shared across lookbehinds, removes the L factor: a group a previous lookbehind's walk cleared is not re-entered.

### COMPLEXITY-7 (K159 shape, text): "The loop runs n + 1 rounds" reads as a size-bound-only exit

- **Status:** CONFIRMED (text against code). **Severity:** doc (would become speed if built literally). **Effort:** one sentence. **Blast radius:** V1's one loop function, which carries all four columns.
- **The text.** §6.2.1 "The iteration": "The loop runs n + 1 rounds, and the last is asserted to change nothing." Read literally, that is a fixed n+1 rounds with the size bound as the only exit: K159's shape (a loop whose only exit is a size bound, where a fixpoint test ends sooner). Today's three loops exit at the FIRST unchanged round (callgraph.c:843, :863, :884, `if (!changed) break;`) and fail only if round n still changes something. The design folds those loops into one function, so the literal text would make every column pay n+1 full rounds, including the opaque columns whose values the design says do not move.
- **Fix (text):** "iterates until a round changes nothing; if round n still changes a value, that is an internal error (the superior-function bound)." The same fix covers the judging walk's sentence "The path bounds this" (§6.2.2 step 2). The path bounds DEPTH, not work (COMPLEXITY-1), so it should not be read as the walk's termination-and-cost argument.

## Unit verdicts

Complexity alone:

- **V1 (the table):** READY WITH LISTED TEXT FIXES. These are:
  - COMPLEXITY-2: evaluation order (reverse topological / SCC), or a named row cap with its time measured; and drop "the parser bounds" the group count;
  - COMPLEXITY-3: every column read and edge mark indexes by group number, with no `cg_index` scan;
  - COMPLEXITY-6: a FIFO closure worklist;
  - COMPLEXITY-7: exit at the first unchanged round.
- **V2 (the scoped walk):** READY. The lookbehind entries are linear in the body: `A_LOOK` does not descend (mrl.c `row_cwmax` arm), `A_BREF` and `A_CALL` read the table in O(1), and there are three values per branch.
- **V3 (the rule, the judging walk, the describe path):** NOT READY. COMPLEXITY-1 is an exponential compile on patterns stage 2 newly accepts, where libpcre2 takes 30 ms. The fix is small (a CLEAN mark per group, shared across lookbehinds, with its soundness argument written into §6.2.2) but must be specified before the build. COMPLEXITY-5 (the describe route's cost and its measurement population) is a listed text fix and a manager choice.

## PROBED-AND-HELD

- **Compile budget:** 81 pcrec compiles (cap 450) and about 40 free oracle calls. Witness lengths: from 31 bytes (`flat`, n=4) to 121,609 bytes (`filler` N=120000), the most `--pattern` allows (MAX_ARG_STRLEN). Generator and runner: `complexity/gen.py`, `complexity/run.sh`; the pattern files are in `complexity/gen/`.
- **Method.** CPU by `/usr/bin/time` (user+sys), one `nice`d compile at a time, `timeout 120`, no fan-out. Each family ends in a refusing deferred lookbehind (`(?<u>c+)(?<=(?&u))x`), so the compile stops at `pcrec_postresolve`, after the paths under test, and emission (K151's site) never runs. Attribution came from gdb stack samples of a child process (no attach). No perf record.
- **postresolve's insertion sort** (postresolve.c:97-112). `pcrec_ast_visit` is pre-order, which is ascending `u.look.at`, so the insert shifts nothing. `manylb` with L=8000 and G=50 compiles in 0.05 s, and L=8000 with G=1 in 0.02 s. Held.
- **Parse-time judging and the widened deferral predicate** (`pcrec_has_call`/`pcrec_has_bref` per lookbehind; the judgement at the outermost close). Lookbehind nesting is bounded by `PCREC_MAX_GROUP_DEPTH`: 250 nested `(?<=a` compile, and 251 is refused, "parentheses are too deeply nested" (2 compiles). So the per-lookbehind body walks cost at most 250·N, and the held nested refusals add no factor. Held.
- **The `hs`/`hi`/`lo` entries per lookbehind** (§6.2.3): linear per branch. A nested lookaround is not entered (mrl.c `A_LOOK` → `row_cwmax`, which `cwmax_walk`'s arm ~:585 reads; `pcrec_cwmin` `A_LOOK` returns acc, ~:748). Held.
- **Width-1 doubling chains.** `(a)(\1\1)(\2\2)...` stops at the 65535 running-sum check after about 2^17 entries, so COMPLEXITY-1 is confined to zero- and small-width chains. libpcre2's 187 cell `(a{65535})(\1\1)...(\25\25)(?<=\26)x` (rev 5.2's G10 cell) faults at its 2nd item. Held.
- **`PCREC_MAX_POSS_REF_DEPTH` (64)** is possessify arm B's own bound and is not on any stage-2 walk. It neither binds nor is needed there. `PCREC_MAX_SPLICE_NODES`/`_TOTAL` bound splice expansion, not targets or rows. `PCREC_MAX_GROUP_DEPTH` bounds region overlap (Σ|region| ≤ 250·N), which is used in COMPLEXITY-2's bound.
- **The `indep` control** (T independent targets, one fixpoint round, N=30000): T=400 and T=800 cost 0.03 s and 26-30 MB. So the T·N costs in COMPLEXITY-4 are round-count costs, not target-count costs.
- **libpcre2 references** (kit/ora.py, free):
  - zero-width doubling chain, k=4..2000: ≤0.03 s, all COMPILE OK;
  - single reference chain: OK at k=2000, ERR 135 at 2001;
  - G=1500 chain with L=1..100 lookbehinds: OK; with L≥1000: 135 at the first lookbehind's offset;
  - G=100/500/1000 with L=1000: OK.
- **The existing three fixpoints exit early** (callgraph.c:843/863/884) and assert at round n. There is no K159 shape in today's code. The shape is only in the design's wording (COMPLEXITY-7).

CRITIC COMPLETE
