# CRITIC readiness-v3: vlb5 (r124)

## Findings

### READINESS-V3-1 — RDY-7's route has a second obstacle the design does not name: the describe path's FEATURE GATE (and capture setting) differ from `compile_driver`'s
- CONFIRMED (code read + 3 probes). Severity: design (small). Effort: S (a parameter or an `opt.features` hand-off). Blast radius: every `--count-groups` caller.
- §6.2.4 "What the build must settle [vlb4 RDY-7]" / §6.2.9 V3 say "the REAL obstacle is the job ... So the route is to drive `compile_driver`'s front half". At 2930c53ba that is true but not the only obstacle:
  - `pcrec_count_groups` (src/core/compile.c:3898-3940) takes NO options. It sets `cx.enabled_features = pcrec_enabled_mask()` (the PROCESS-GLOBAL gate the CLI installs from `--features`, compile.c:3915; src/parse/enabled.c:40-52 lists `--count-groups` as one of the global's customers) `| pcrec_code_describe_mask()` (3919), and `cx.want_caps = false` (3924).
  - `compile_driver` resolves its gate ONLY from `opt->features` (compile.c:2213-2225; NULL means the EMPTY mask, [REL-1.11]'s comment at 2173-2212) plus the `allow_code` grant (2226-2240), and seeds `want_caps` from `PCREC_NO_CAPTURES` (2449). It also runs option validation and pre-parse resolution a describe call never ran (tune/part-layout/window width 2085-2118, the memfn alias, prefix check 2785, encoding gate, `pcrec_memfn_opts_check`, `pcrec_find_resolve`, `pcrec_meas_resolve`, `pcrec_memfn_measures_build`, `pcrec_memfn_analysis_build`, 2830-2862), and returns "invalid arguments" on `out == NULL` (2534).
  - Probes (review tree build/pcrec): `--count-groups --pattern '(a)(?<=b)x'` with no `--features` and with `--features std1` → "(?<...) requires module 'lookaround' (pattern offset 3)"; with `--features all` → `1`. So the describe path's answer DEPENDS on the global gate today; a front-half drive with `pcrec_count_groups(pattern, err)`'s current signature (no opt) would run at the EMPTY mask and refuse every module-gated pattern (or, if it read the global, would bypass [REL-1.11]'s no-global rule).
- Fix (text): §6.2.4/V3 name the gate hand-off as part of the route (e.g. `pcrec_count_groups` gains the caller's resolved `features` spec, the CLI passes its `opt.features`; `allow_code = pcrec_code_describe_grant()` exactly as `pcrec_emit_ir` does, compile.c:3877; `want_caps` either stays the compile's default or the design says why the count is unchanged by it), and the front-half stop needs a dummy `out` or an explicit mode. Readers that move with it: src/parse/enabled.c:40-52 (customer list), src/parse/mod_code.c:55-61 ("the mask entries (`--count-groups`, ...) OR in").

### READINESS-V3-2 — the describe path's caller list and reader list are incomplete (cli/main.c IS a caller; five more test callers; seven comments say "parse only")
- CONFIRMED (grep at 2930c53ba; every site below already existed at a1488f59d, so this is a pre-existing gap in the design's K35 list, not drift). Severity: maintenance/doc (one is a cost-population gap). Effort: S. Blast radius: V3's reader column; the RDY-7 cost measurement.
- V3's caller list names only `tests/spec_mod0/check02_capture_count.c` and `tests/registry/axes_registry_check.sh` (§6.2.4 "The cost is measured ... over its callers' populations"). `git grep -- '--count-groups\|pcrec_count_groups'` adds:
  - **cli/main.c:3315** — the ONE library caller (`pcrec_count_groups(pattern, &err)`); its signature change (READINESS-V3-1) lands here.
  - **tests/codegen/run_vm_identity.sh:177** — calls `--count-groups` ONCE PER CORPUS PATTERN of the identity gate. It is the largest population the describe path runs over in `make test`, so it is the one the cost measurement most needs; it is missing.
  - tests/spec_mod0/check12_modifier_semantics.c:373 (per-pattern vs libpcre2 CAPTURECOUNT), tests/spec_mod0/check11_modifier_syntax.c:91 (a probe), tests/cli/run_cli_tests.sh:703-713 (case10), tests/code/run_code_tests.sh:228,296 (describe entries over code patterns: the describe-mask hand-off), tests/callouts/run_callouts_tests.sh:312-318, tests/codegen/run_facts_checks.sh:339, tests/altcls/run_altcls_tests.sh:240-257, tests/subst/d27/cli/cli.sh:39, tests/subst/cli_option_census.py:74.
- Readers whose TEXT becomes false once the describe path runs the passes (V3 lists only compile.c's "Parse-only entry" comment):
  - tests/altcls/run_altcls_tests.sh:242-243: "--count-groups has no -fno-altcls-* passthrough (it is parse-only and the pass never runs there — see src/core/compile.c's pcrec_count_groups)" — after V3 `pcrec_altcls` DOES run there.
  - src/core/internal.h:4210-4211 (`want_caps`: "Cleared for pcrec_count_groups and the syntax-query surfaces, which never emit"), internal.h:4581-4582 (`user_prefix`: "NULL on a compile that emits nothing (`pcrec_count_groups`)"), src/parse/parse.c:1701 ("when it is false (--no-captures, --count-groups, the syntax queries)"), src/parse/enabled.c:47-52, src/parse/mod_code.c:60-61 (READINESS-V3-1), src/dump/syntax_dump.c:843 ("opens them as `--count-groups`").
  - docs/spec/cli.md §2.13¶1 is already on V4's list (held).
- Fix (text): V3's reader column takes these; the RDY-7 cost measurement names run_vm_identity.sh's population.
  - (addendum) src/parse/mod_uprops.c:293-294: "compile_driver's handler-top unwind releases the child (teardown only on the count_groups/syntax_dump routes)" — the count_groups route moves under compile_driver's handler.

### READINESS-V3-3 — three rule-side readers that move with V3 are not on its list
- CONFIRMED (code read at 2930c53ba; all three present at a1488f59d too, so a K35 gap, not drift). Severity: maintenance/doc. Effort: S. Blast radius: comments only.
  - **src/core/internal.h:6530-6539**, `pcrec_postresolve`'s DECLARATION comment (a second copy of the contract, beside postresolve.c's header which V3 lists): "ORDER IS PART OF THE CONTRACT: it visits the recorded constructs in ASCENDING PATTERN OFFSET" (gains the in-walk judging, as postresolve.c:46 does) and "it is a NO-OP for a call-free pattern (`cx->callgraph == NULL` and nothing was ever recorded)" — false once a call-free reference-bearing lookbehind records.
  - **src/core/internal.h:6296-6301**, `pcrec_lookaround_fix_widths`' declaration: "K127: `recurses` is the call graph's answer ... true refuses as UNBOUNDED" — V3 changes both the signature ("takes the table") and the sentence (re-entry, `[vlb3 G9]`), and `pcrec_callgraph_lookbehind_recurses` retires (V1).
  - **src/core/compile.c:2997-3005**, the `[DD-14.LB]` comment at the `pcrec_postresolve` call: "Today the list is module `lookaround`'s §2.5 fixed-width rule for a lookbehind whose body carries a call ... it is a walk and an early return for every pattern that recorded nothing" — the customer becomes "a call or a backreference".
- Fix (text): add the three to V3's reader column.

### READINESS-V3-4 — `pcrec_has_bref`'s direct reader is src/facts/kinds.c, not src/opt/select_engine.c; "gains a second reader" mis-counts
- CONFIRMED (grep, both commits). Severity: doc. Effort: XS.
- V3's reader column: "`pcrec_has_bref`'s 'Read by src/opt/select_engine.c' (it gains a second reader)". At 2930c53ba (and already at a1488f59d) the only CALL of `pcrec_has_bref` outside its own recursion (atomic.c:629,635) is **src/facts/kinds.c:34** (`k |= PF_KIND_BREF`, sealed at E1 by `pcrec_facts_seal_e1`, compile.c:2961). select_engine.c reads the KIND BIT (select_engine.c:632 `pfa_bref`, :991 `has_bref`), never the function. So the internal.h:6427 comment ("Read by src/opt/select_engine.c") is already stale, and after V3 the function's direct readers are kinds.c and mod_lookaround.c's deferral predicate (with the bit's readers in select_engine.c unchanged).
- Fix (text): the reader entry says "internal.h:6427's comment is re-pointed to src/facts/kinds.c (the `PF_KIND_BREF` bit, read by select_engine.c) and gains mod_lookaround.c's deferral predicate". The facts layer's own kinds.c header (22-34) is unaffected: the deferral asks a SUBTREE, not the root, so it cannot read the sealed root bit instead — worth one sentence so the build does not try.

### READINESS-V3-5 — four "reached through a group" cells carry no "(HEAD @n)" mark, but HEAD answers them at a different offset (unlisted stage-1→2 offset moves)
- CONFIRMED (kit/pc.sh at 2930c53ba, single compiles). Severity: doc (D26 tier 2, refused patterns only). Effort: XS. Blast radius: gate 7's pins and the moving-rows list.
- §6.2.2 "Cells where the inner IS first" and §6.2.5's row "met inside a reached group" (design line 2797) mark HEAD's offset only where it differs ("`(?<=\1b+)(c(?<=\1))x` @11 (HEAD @0)"; "`(a(?<=b(?<=(?1))))x` @7 (HEAD @2)"), so an unmarked cell reads as agreeing at HEAD. Four do not:

  | cell | design (libpcre2 = stage 2) | pcrec HEAD (observed) |
  |---|---|---|
  | `(?<=\1)(c(?<=\1))x` | @9 | shape-5 sentence @0 |
  | `(?<=\1)(a(?<=\1))x` | @9 | shape-5 sentence @0 |
  | `(?J)(?<=\3)(?<n>a)(?<n>b)?(c(?<=\k<n>))x` | @28 | shape-5 sentence @4 |
  | `(?<=\1)(b(?<=\2))(c(?<=\1))x` | @19 | shape-5 sentence @0 |

  (libpcre2 10.46 confirms @9, @9, @28, @19.) Cause: at HEAD every reference-bearing lookbehind is refused AT PARSE, so the first-written one wins. These are sentence moves the §6.2.4 "Shape moves 5 → 7" list covers by class, but their OFFSET move is not stated anywhere. It matters for SV19 (§6.2.7): its mutant's predicted answer, "refused @0", is HEAD's own answer for the same cell, so a build that forgot to wire the judging walk into the deferred path at all would look like SV19 firing. (Gate 7's row pins @19 and kills it either way; the note is about reading the evidence.)
- Fix (text): add "(HEAD @0)", "(HEAD @0)", "(HEAD @4)", "(HEAD @0)" in §6.2.2 and §6.2.5 line 2797.

### READINESS-V3-6 — RDY-5's twin is not "pre-existing": HEAD AGREES with libpcre2 on `(?<=(?:a{40000}){2}(?:a+){0})y`, and stage 2 makes it diverge
- CONFIRMED (kit/pc.sh + kit/ora.py at 2930c53ba). Severity: doc (D26 tier 2, the reason sentence of a refused pattern; no answer moves). Effort: XS. Blast radius: the K-row's text, §6.2.5 line 2826's label, gate 7's pin comment.
- Observed:

  | cell | libpcre2 10.46 | pcrec HEAD | design, after stage 2 |
  |---|---|---|---|
  | `(?<=(?:a{40000}){2}(?:a+){0})y` | 187 @0 | CEILING sentence "(this one has 80000)" @0 — AGREES | "unbounded" @0 — diverges |
  | `(?<=(?:a+){0}(?:a{40000}){2})y` | 125 @0 | CEILING sentence @0 — diverges | "unbounded" @0 — agrees |
  | `(?<=(?:a+){0}x)y` | 125 @0 | COMPILES (stated stage-1 divergence, §6.2.5 line 2802) | order 4, refused |

- §6.2.5 (line 2826) labels the row "reason follows the table's order (pre-existing)" and §6.2.2's G17 bullet files RDY-5's twin under "Stated, pre-existing". For G17's own cell (`(?<=(?:b{60000}){2}|c+)x`, "unbounded" at HEAD, confirmed) that is true. For the first row above it is not: HEAD tests `hi >= UNB` first (mod_lookaround.c:322-329), `hi` is 80000 (the `{0}` arm's arithmetic 0), so HEAD reaches rule 2 and prints libpcre2's reason. Order 4 testing `hs` first (RDY-5) trades this agreement for the second row's. The trade is right (it is what closes the third row's silent accept); only the label is wrong: one of the three K-row cells is CREATED by stage 2.
- Fix (text): the RDY-5 sentence says "`(?<=(?:a{40000}){2}(?:a+){0})y` agrees at HEAD (ceiling) and moves to 'unbounded'; its twin moves the other way", and §6.2.5's label reads "(pre-existing for G17; RDY-5's pair trades one divergence for the other)".

### READINESS-V3-7 — two sabotage rows anchored INSIDE the code V3 rewrites are not on the moving-rows list (S413, S136)
- SUSPECTED (anchors read; whether they move depends on how the build restructures the hook and `la_widths`). Severity: maintenance. Effort: XS (re-run the two rows at landing). Blast radius: `make mech` reach checks.
- The design's moving existing rows (rev 5.2 block line 130-132, §6.2.7 lines 2973-2991) are S171, S-U10, S1454, S1455, S1490, S170, S1981, S172. Two more rows plant text V3 changes:
  - **S413** (tests/mech/sabotages/S413_utf_lb_lookbehind_not_raised.sh) deletes `        la_lb_raise(cx, w, info.nbr);` — the parse hook's SETTLE arm (mod_lookaround.c:681). V3 rewrites exactly that arm: the hook now judges at the OUTERMOST lookbehind's close, holds nested refusals, and a nested lookbehind inside a deferred outermost "is judged in that one's walk at postresolve, though its own widths can be settled at parse" (§6.2.2 step 5). Whether `la_lb_raise` stays on that line, and whether LB is still raised at parse for a held nested lookbehind, is the build's choice; the row's anchor and its `(?<=..)b` reach must be re-checked.
  - **S136** (S136_width_rule_accepts_variable.sh) plants on `out[i].lo = (int)lo;` / `out[i].hi = (int)hi;` inside `la_widths` (mod_lookaround.c:332-333), which V3 rewrites to read `lo`/`hi`/`hs` with order 4 tested first (RDY-5). Likely survives textually; listed so the build checks it, per memory pcrec-check-design-lessons ([MECH-REACH]).
  - (S169 plants on `pcrec_postresolve(&cx, root);` in compile.c, SAB_COUNT=1: it stays single-sited ONLY if the describe path reaches postresolve through the same `compile_driver` line, which is RDY-7's route; a separate call in `pcrec_count_groups` would break its count. Its DESC "(its body carries a call)" is a reader too.)
- Fix (text): add S413 and S136 (and S169's count condition) to §6.2.7's moving rows / the build's re-run list.
  - (correction to READINESS-V3-7's cites: the S413 anchor is mod_lookaround.c:669, the S136 anchor lines are 330-331.)

## Unit verdicts

- **V3: READY WITH LISTED TEXT FIXES.** The rule-side cites all hold at 2930c53ba (mod_lookaround.c and postresolve.c are byte-unchanged since a1488f59d) and every HEAD cell §6.2.2/§6.2.4 states for pcrec still answers as stated. No mechanism is missing. The describe-path route (RDY-7) still works but needs one more named hand-off, the feature gate (READINESS-V3-1). The rest is reader and caller lists (V3-2, V3-3, V3-4, V3-7) and two HEAD-annotation corrections (V3-5, V3-6).

## PROBED-AND-HELD

- **(a) Cites, 2930c53ba.** Every comment V3's reader column quotes exists and says what the design says: mod_lookaround.c:611 ("EVERY REFUSAL HERE BUT ONE"), :638 ("`pcrec_has_call` IS THE TEST"), :453 ("`pcrec_cwmax` IS THE SAME FUNCTION"), :626 (the deferral `else if (pcrec_has_call(body))`), `la_widths` :313 (HEAD tests `hi >= UNB` first and the static width only inside it, :322-329: RDY-5's premise holds), rule 0's `continue` leaves the entry at the arena's zero (arena alloc is zeroed, internal.h:364), `la_width_refusal` :394 and its `LBW_*` arms, `pcrec_lookaround_fix_widths` :460 with the K127 `recurses` arm printing LBW_UNBOUNDED :468; postresolve.c:46 ("ORDER IS PART OF THE CONTRACT"), :132 ("only ever recorded when its body carries an `A_CALL`"), ascending collect, :154-155 the `recurses` call; atomic.c:566 ("BOTH ARE ASKED OF THE POST-DISCHARGE TREE"); internal.h `u.look.widths` pending comment (:2006-2019, "when the body carries an `A_CALL`"); S172_postresolve_walk_order.sh exists. src/parse/NOTES.md:12 still says "deferral test is `pcrec_has_call`".
- **compile.c (changed +179) and internal.h (changed +411).** The diff since a1488f59d touches the front half only in ways that do not affect the route: the front half order is still parse → hooks → `pcrec_callout_sites` (2914) → `pcrec_altcls` (2916) → `pcrec_discharge_atomic` → `pcrec_callgraph_build` (2951) → `pcrec_facts_seal_e1` (2961) → `pcrec_select_engine` (2988) → `pcrec_postresolve` (3006). The two comments V1 cites hold word for word ("having allocated one array and walked the tree once", 2948-2949; "returns at its first scan with `cx.callgraph` NULL, having written nothing", 2977-2978). `pcrec_count_groups` (3898) is unchanged: parse only, no job, `want_caps = false`, comment "Parse-only entry" at 3888. RDY-7's stated obstacle holds: `pcrec_altcls` writes `cx->job->altcls_*` (altcls.c:83-84) and facts.c reads `cx->job->pf` (facts.c:147, 240, 324; the E1 seal at compile.c:2961 runs inside the front half). The new `[ARENA-SCOPES]` unwind in `compile_driver`'s handler (2551) is what the count_groups route would inherit (V3-2's mod_uprops.c addendum).
- **New lb_max reader since the design** (facts.c:254, `pf_derive_req_walk`'s `lb_bytes`): it is an E2 fact (facts.def:52-54, epoch 2), derived after postresolve and lowering, so the widened deferral cannot make it read a not-yet-raised LB. `u.look.widths` readers outside mod_lookaround.c are still emit_vm.c only. HELD.
- **(b) HEAD cells re-run: 93 patterns via kit/pc.sh + kit/ora.py, plus 6 direct CLI runs (4 `--count-groups`, 1 `--engine=dfa`, and 1 match-time cell on 3 subjects): 99 pcrec compiles of the 300 budget.** Pattern lengths 6..39 characters; witness subjects 1..3 characters (`a`, `aa`, `ab`, `axb`). Held exactly as the design states for pcrec at HEAD:
  - the counter-cells: `(a(?<=b+(?<=(?1))))x` @2, `(a(?<=c+|(?<=(?1))))x` @2, `(a(?<=b+(?<=\1)))x` @8, `(a)(?<=b+(?<=\1+))x` @9, the `(?J)` cell @25, `(a(?<=b+(?=(?<=\1))))x` @11;
  - the stage-1 nested offsets `(?<=b+(?<=c+))x` @6, `(?<=b+(?<=c+)d)x` @6, `(?<=b+|(?<=c+))x` @7, `(?<=b+(?=(?<=c+)))x` @9, `(?<=(?:b+|(?<=c+)))x` @10 (libpcre2 @0 for all five);
  - the ceilings met at their item: `(?<=a{60000}b{6000}(?<=c+))x` unbounded @19, `(?<=(?:a{60000}|b)c{6000}(?<=d+))x` @25 (libpcre2 187 @0 both);
  - the HEAD-differs inner-first cells (@2, @2, @2, and `(?<=\1b+)(c(?<=\1))x` @0); DC-2's `(?<=a{30000}(?:a{40000}(?<=c+)))x` @23 and `(?<=(?:a{40000}a{40000}(?<=c+)))x` @23; `(?<=${v}(?<=c+))x` reports the inner @8;
  - step 5's DEFINE cells @15 and @15, and the DEFINE call cell refused (libpcre2 compiles all three; it matches `axb` at [1-2), confirmed); step 6's `(?<=b+\1)(c(?<=d+))x` @0 and `(a)(?<=\1|b+)(?<=c+)x` @3 at HEAD (they agree today; stage 2's move to @11/@13 is G5's stated widening);
  - DC-3's four agreeing cells @9, @11, @9, @10;
  - **the ceiling cell** `(?<=(?:(?:a{65535}){65535}){65535})x`: "unbounded" @0 at HEAD (libpcre2 187), as RDY-2 says;
  - G17's `(?<=(?:b{60000}){2}|c+)x` "unbounded" (libpcre2 187); `(?<=(?:a+){0}x)y` COMPILES (the stated stage-1 divergence);
  - RDY-3's cells: `((?=(?<=(?2))))(a(?=(?<=(?1))))` COMPILES and gives up "frames" on `aa` (libpcre2 125 @4); `((?<=(?2)))(a(?=(?<=(?1))))` @16; the controls `((?<=(?2)))(a(?=(?1)))` compile; `((?<=x(?(DEFINE)\1))a)`, `((?<=x(?:\1){0})a)` and both `(?J)` DEFINE/`{0}` cells compile; `(a(?=\1)|b)x` and `(a)(?<=a(?=\1))x` compile;
  - **shape 5 at HEAD**: `(a+)(?<=\1)x`, `(a(?1)?)(?<=\1)x`, `(?<=(a\1))x`, `(a(?<=\1))x`, `((?<=\2)a)(b(?1))?x`, the duplicate-name cell, plus the G3 collapse cells (`(a|b\1)`, `(a|\2)(b|\1)`, `(a(?2)?)(b\1)`, `(a(?1){0})`) and the table's populations `(a{65535})(?<=\1b)x`, `(a{1,256})(?<=\1)x`: all the shape-5 sentence;
  - **shape 7 on the call side at HEAD**: `(${v})(?<=(?1))x` and `(?(DEFINE)(?<g>${v}))(?<=(?&g))x` print "unbounded"; `((?<=(?1))a)x` prints "unbounded" (K127's arm);
  - **rule 0**: `(?<=${v})x`, `(${v})(?<=\1)x`, `(a)(?<=\1${v})x`, `(?<=a(?C"c,consume"))x`, `(a)(?<=\1(?C"c,consume"))x` give the shape-5 sentence; `(?<=a+|${v})x` gives "unbounded";
  - the G5 precedence cells at HEAD: `(a)(?<=\1|b+)x` @3, `(a)(?<=\1|b+)x\2` @3, `(a)(?<=\1|b+(?C1))x` @3, `(a)(?<=\2|b+)x` @3, `(a)x\2` @4 (libpcre2 115 @5), and `--engine=dfa (a)(?<=\1|b+)x` gives the unbounded sentence @3;
  - `--count-groups --features all`: `(a)(?<=(?1)|b+)x` prints `1` and `(a)(?<=\1|b+)x` prints the refusal (G14's hole, as stated).
  Divergences from the design's text: only V3-5's four unannotated offsets and V3-6's label.
- **K127 sentence pins.** tests/recursion/inlookaround_self.rxt's 15 refusal rows are `perr` (no sentence), as the design says. The "unbounded" pins elsewhere (tests/reject/run_reject_tests.sh:1967-1998, inlookaround.rxt:125, S172's reach) are cycle or bound cells that stay order 4. HELD.

CRITIC COMPLETE
