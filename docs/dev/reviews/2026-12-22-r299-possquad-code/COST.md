# COST

## Findings

Units: G = 1e9 user instructions of the whole compile (`perf stat`); "pass" = CPU ms inside `pcrec_possessify`, from a timed SUBJECT build (variant COSTT, two clock reads). "DEFINE(X)" = `(?(DEFINE)(X))z`: X is compiled by the pass and not emitted, so nothing refuses it at the DEFAULT size limits (rc 0). All runs `--features all --engine=vm`; generators in R/COST/w/f1.py .. f5.py, limit runs in lim.py and lim2.py, driver m.py. The clock figures come from a shared, busy box and move by up to about 25% between runs; read the growth from the instruction counts.

### COST-1 CONFIRMED: the new limit binds at the DEFAULT size limits, and there it turns an accepted pattern into a refusal (severity: size, a new refusal; the limits.def row and two comments are false; effort small; blast radius: patterns with over 4,096 different gates in an unemitted group; limits.def:174, possessify.c:1445 and 1525, 1626-1629)
The row says "only raised size limits can reach it", the gate-list comment "no artifact within the default size limits holds that many". Both count EMITTED gates. `ps_node`'s A_REP arm unions the body of a `{0}` group into the continuation, and a DEFINE body behaves the same, so gates that emit no code count. G(n) = n different `(?<=[xy])`, no `a` in any set.
- `(z)a+(?:G(n)){0}b` and `(z)a+(?(DEFINE)(?:G(n)))b`, no size option, rc 0 on both sides: n = 4,096 same C; n = 4,097 (65,564 characters) different C: BASE frameless (POSS_ARMS 0x2, STRATS 0x1), SUBJECT keeps the frames.
- `(z)(?:(a+)|(a+)|... x380)(?:G(4097)){0}b`: BASE rc 0, 509,850 bytes of C. SUBJECT rc 1, `pattern too large: 579086 bytes of emitted code (limit 500000)`. Same flip at 420 and 440 quantifiers; at 4,096 gates both accept.
So giving up CAN cost the compile more than going on. The cost of one lost A1 verdict is about 300 bytes of C per quantifier (600 quantifiers: 2,807,097 to 2,988,187 bytes, raised limits; `lowgate` 450 quantifiers and 3 gates: SUBJECT accepts, lowgate refuses).
The numbers do not call for a cut at 4,096 on a single quantifier: the pass costs 32-35 ms at 4,090 gates, 30-37 ms at 4,200 and 5,500.
Smallest fix: return a nullable empty PSum for a repeat with rmax == 0 in `ps_node` (the same for DEFINE), which removes both witnesses found, and correct the row. This makes the summary narrower than FOLLOW, so `cont_check` (possessify.c:2017) needs the same rule in `pss_cat_step`; SOUND should look at it. Without the code fix: correct the row and state the refusal. Siblings: 1 limit test site (possessify.c:1525).

### COST-2 CONFIRMED: `ps_node` re-reads the gates at every nesting level: depth x gates squared, 8 s at the cap, and more instructions than BASE (severity: speed; effort medium; blast radius: gates inside nested groups; possessify.c:1580-1644 called from 1703, 1515-1523)
Bound from the code: `pg_add` scans the whole list per gate (g squared / 2); `ps_chain` calls `ps_node(c->node)` for each non-flat item, and an item's subtree holds every deeper item, with no memo. So depth (at most 250) x min(g, 4096) squared / 2. PCREC_MAX_POSS_GATES does not bound the product.
DEFINE(`(?:b+` x240 + `(?:G(n))` + `)?` x240), rc 0 at default limits:
| n | characters | BASE | SUBJECT | pass | steps |
|---|---|---|---|---|---|
| 1,000 | 17,697 | 7.6 G | 5.5 G | 447 ms | 120 M |
| 2,000 | 33,697 | 19.3 G | 20.3 G | 1,840 ms | 480 M |
| 4,000 | 65,697 | 64.7 G | 78.7 G | 8,485 ms | 1,921 M |
| 4,090 (just below) | 67,137 | 67.4 G | 82.2 G | 9,148 ms | 2,008 M |
| 4,200 (just past) | 68,897 | 70.8 G | 82.6 G | 9,130 ms | 2,015 M |
| 7,000 (far past) | 113,697 | 188.1 G | 84.0 G | 9,692 ms | 2,016 M |
x3.7 and x3.9 per doubling. Linear in depth: 5.1 / 10.2 / 20.3 G at 60 / 120 / 240 levels (n = 2,000), where BASE is 4.1 / 8.2 / 19.3 G. SUBJECT costs 22% more than BASE at 4,000 gates. Profile at n = 2,000: memcmp (from `iv_eq`) 74%, `pg_add` 15%. Emitted form (no DEFINE, 240 levels, 4,000 gates): refused for size after 79.4 G, pass 7,287 ms; BASE 125.4 G. The promise "no longer costs n cubed" holds, but the pass is still superlinear, and the shipped witness (run_resource_tests.sh:1339) has one quantifier and no nesting.
Fix, not built: keep the PSum of an item already summed (the inner sequence's chain sums hold it) so each gate is added once per continuation, and intern equal gates once so `pg_add` compares pointers or a hash instead of intervals. Siblings: `ps_node` has 3 recursive kinds and 1 outside caller; `pg_add` 2 callers.

### COST-3 CONFIRMED: `first_eval` folds a caseless back-reference again at every nesting level; 4.4 s for a 5,221-character pattern the default limits accept, and no counter sees it (severity: speed; BASE costs twice as much, so not a regression; effort small; blast radius: caseless references under utf8 with ucp inside nested groups; possessify.c:466-479 `bref_fold`, called from `first_eval`'s `refs:` arm)
Bound: `first_of(body)` in `pss_rep` and `first_of(item)` in `pss_cat_step` read each node once or twice per level, so nodes x depth, as NOTES.md says; but the unit for a caseless A_BREF is a `partners` pass over the fold table, about 0.11 M instructions per reference and level, not a node visit. CAP(g) is memoised, its fold is not.
`(?i)(k)` + DEFINE(`(?:` x240 + `\1` x n + `)?` x240), `-e utf8 --ucp`: n = 1,000 / 2,000 / 4,000 (3,221 / 5,221 / 9,221 characters): SUBJECT 27.0 / 54.1 / 108.1 G, pass 1,856 / 4,442 / 8,438 ms, 65 / 124 / 244 MB; BASE 54.0 / 107.9 / 215.8 G, 124 / 242 / 479 MB. Depth 60 / 120 / 240 at n = 1,000: 7.0 / 13.7 / 27.0 G. Emitted without DEFINE, n = 500, 200 levels, 2,007 characters, rc 0: 11.3 G, pass 994 ms. Linear in n, linear in depth. PCREC_WALK_TRACE says 2,248 / 4,248 / 8,248 steps for it. Profile: `pcrec_cpset_has` 51%, `ucd_partners` 38%. The arena grows with it: `bref_fold` takes two new sets per call.
Shallow use is cheap: `(?i)(\w+)` + `\s+\1` x 200, 1.3 ms.
Fix: keep the folded value beside CAP(g) in PossCap (one bit for ucp), or per reference node; the fold then runs once per group. Siblings: `bref_fold` has 1 caller.

### COST-4 CONFIRMED: quantifiers x gates x class intervals in `ps_eval`: 4.7 s of pass time at 2,000 x 2,000, counted as 6 M steps (severity: speed; effort small; blast radius: wide classes under ucp; possessify.c:1720-1774)
`ps_eval` reads the whole list per quantifier and, per gate, walks every interval of each class at the body's end (`cls_polarity`); it stops early only once both polarities are seen or a gate does not narrow. With `\w` under ucp at the end and gates of non-word bytes, neither happens. DEFINE(`(?:((?:,\w)+)|... x n)(?:n gates)b`), `-e utf8 --ucp`, rc 0: n = 500 / 1,000 / 2,000: pass 427 / 1,235 / 4,667 ms (x2.9, x3.8), counter 0.38 / 1.51 / 6.03 M steps. PCREC_MAX_POSS_GATES bounds one factor only; the cell at the cap was not reached (the 3,500 row was skipped). The pass is about a tenth of this compile: 126 / 258 / 541 G in all, against BASE 128 / 272 / 648 G; most of the rest is `pcrec_find_pos_mass` and `pcrec_req_cube`, outside this pass.
Fix: compute the polarity once per (body, gate set), or stop at the first interval past the gate's last one when bit 1 is set and no later interval can meet C (`j == n`): for a gate of a few bytes that ends the walk after a few intervals. Siblings: `a1_pmask` has 3 callers.

### COST-5 CONFIRMED: `gk_link` reads up to 256 successor sets even when there is no predecessor; SUBJECT costs 1.58x BASE on bodies full of zero-width items (severity: speed, a regression in a constant; effort one line; possessify.c `gk_link`)
BASE looped over `lasts` first, so an item with no position cost nothing. SUBJECT builds the union of `firsts` before it looks at `lasts`. The stated bound (2 x PSS_MAX_POS per node) holds, per level of a nest whose body stays unambiguous. DEFINE(`(?:` x240 + `\b` x n + 120 two-byte branches + `)?` x240): n = 2,000 / 4,000 / 8,000 / 16,000: BASE 0.66 / 1.29 / 2.56 / 5.09 G, SUBJECT 1.03 / 2.03 / 4.04 / 8.07 G; `gk_link` is 41% of the SUBJECT profile at 16,000. Linear in both. Emitted (no DEFINE, 200 levels) the difference is 3%.
Fix, built and measured (variant COSTL): `if (bs_next(lasts, 0) == 256) return;` first. n = 16,000: 8.07 to 5.33 G. I compared its cost only, not its output. Siblings: 2 callers, both through this function.

### COST-6 CONFIRMED: the pass's step counter leaves out the work that costs most (severity: maintenance; effort small; run_resource_tests.sh:1316-1323, possessify.c:2636)
Counted: nodes walked, nodes built, positions linked, gates compared, list length per A1 read. Not counted: `first_eval` (the test comment says so), `bref_fold`, class intervals (`pcrec_cls_bits_widen`, `cls_polarity`), interval bytes in `iv_eq`, `cc_solve`, `cont_fold`, the shadow walks, and the survey runs (the trace is printed by `pcrec_possessify` only). COST-3 shows 8.4 s against 8,248 steps. K210's own mechanism was `first_eval`, so a return of it by another route than repeated context walks would not show. Fix: count frames in `first_eval` and intervals read, and add a nested-gates and a nested-references witness.

### COST-7 CONFIRMED: under `--emit-ir`, `cont_fold` re-folds each quantifier's whole continuation (severity: speed, listing only, also in BASE; effort small; possessify.c:1834-1854, called at 2007 and 2077)
`(z)` + `a?b*c?` x n + `\1` with `--emit-ir`: n = 250 / 500 / 1,000: pass 9.8 / 42.8 / 173 ms, x4.4 and x4.0. The same shape compiled to C: 1.3 ms at n = 1,000. No cap binds before the size limit, which refuses this shape at all three sizes under `--emit-ir`. I would accept it, with a sentence that the check is quadratic by design.

## PROBED-AND-HELD

Expected values: BASE at the same input, and the growth the code's bound predicts. "Reached" is shown by the pass time or step count of each row.

| loop | bound from the code | measured (SUBJECT) |
|---|---|---|
| walk, K206 repro | nodes x depth (depth at most 250) | n = 30 / 60 / 120 / 240: 0.040 / 0.072 / 0.141 / 0.299 G; pass 0.12 / 0.25 / 0.83 / 4.5 ms; BASE 0.20 / 2.5 / 38.3 / 342 G |
| `cc_solve`, `pcrec_scc`, K210 repro | 3 cells a context, edges linear in contexts + calls; Tarjan, explicit stack | n = 1,000 / 2,000 / 4,000: 0.316 / 0.630 / 1.284 G; pass 1.0 / 1.8 / 3.7 ms; BASE 4.4 / 16.9 / 66.5 G |
| calls inside nested loops, a chain of n groups | linear | n = 250 to 2,000: 0.218 to 1.658 G, x1.9 to x2.0 |
| `first_eval`, literals under 200 levels | nodes x depth | n = 1,000 / 2,000 / 4,000: pass 3.3 / 6.1 / 12.5 ms |
| `first_eval`, `[^a]` under 240 levels, byte | nodes x depth x 256 | n = 500 / 1,000 / 2,000: 0.44 / 0.85 / 1.65 G, pass 20 / 54 / 95 ms |
| `gk_build`, body over 256 positions | `hard` settles it once | same rows as the literals: about 3 steps a node |
| n quantifiers x n gates, two-byte sets, first gate does not narrow | n squared, cap 4,096 on one factor | n = 1,000 / 2,000: pass 2.3 / 9.0 ms; whole compile 3.6 / 3.5 G against BASE 49 / 638 G; 61 / 93 MB against 367 / 1,315 MB |
| `ps_chain`, chains `a+b?` and `a?b*c?` | each PCont summed once | n to 4,000 and 2,000: linear, 3.3 and 3.1 ms |
| references to n groups of one name, n references | n squared (n members each) | n = 1,000: pass 8.8-12.7 ms of a 9.5 G compile; same as BASE |
| survey (atomic discharge) and atomic repeats, 200 levels | one extra walk; two builds per atomic repeat, not recursive | n = 500 to 2,000: survey 2.0 to 5.6 ms, linear within noise |
| survey from sealed callouts, `(?>a*(?C1))b` x n | could be one walk per callout | n to 800: one survey per compile attempt; my shape did not reach callout.c:335 |
| `pcrec_uniq_iteration` from revdet.c | outermost repeat only (`in_rep`), two builds | read from the code, not measured alone |
| shadow walks | at most 2 more runs, not recursive | read from the code; in COSTT's total, never timed apart |
| everyday patterns (e-mail, doubled word, log line) | constant | whole compile equal to BASE at 0.012 / 0.014 / 0.023 G; pass 0.02-0.03 ms |

Memory: SUBJECT's peak is within 3 MB of BASE's or lower in every row where I have both; the largest pass-driven peak is COST-3's 244 MB.
Longest witness: 113,697 characters (7,000 gates under 240 levels). About 30 families, most at three or four sizes; a few hundred compiles in total, far under the cap.

Not covered: `cls_polarity` with wide classes on BOTH sides (a gate whose class goes past the byte range did not reach the gate list in the shapes I tried, by step count); `ps_eval` at 4,096 gates with wide classes; `iv_eq` on long equal prefixes; the shadow walks apart; `cont_fold` with gates beyond n = 1,000.

Outside this pass, seen on the way and the same in BASE: `(z)a+(?:(?<=[^\w\x{F0000}])|... x125)\1` with `-e utf8 --ucp`, 2,510 characters, costs 148 G and 8.7 s before the size refusal; profile `pcrec_clskit_partition` 52%, `pcrec_find_pos_mass` 12%, `pcrec_req_cube` 10%. The pass takes 0.03 ms of it. For FORM or the coordinator to place.

## End

CRITIC COMPLETE
