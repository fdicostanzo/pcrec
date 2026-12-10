# CRITIC bit (opus): u3confirm (r194)

## Findings

### BIT-1 (EDIT; CONFIRMED by code reading; maintenance/design-text; effort S; blast radius: site A only) THE HOOK's cited mechanism does not hold at e6fe3332e [r193 F27; R/subject 1205 THE HOOK, 1284 site A]
(a) The text calls `decline_arrival(cx, false, false, DK_LOOKAROUND_CELLS, (DeclineArg){ limit, lb, "lower bound" })` "in `pcrec_build_min_dfa`" (src/opt/dfamemo.c). `decline_arrival` is `static` in src/ir/dfa.c:369 and `DeclineArg` is a dfa.c-local typedef (dfa.c:270-275), so dfamemo.c cannot make that call. The house precedent for a non-dfa.c arrival is an exported wrapper, `pcrec_nfa_cap_decline` (dfa.c:397-401).
(b) The reason given for choosing this hook over compile.c, "Inside that function `cx->build_site` is the host build's, so `decline_arrival`'s `pcrec_build_trace_refused` names the site", is FALSE at the stated position ("AHEAD of its checker loop (:437-439)"). `cx->build_site = site->name` is written only at dfamemo.c:451-452, after the checker loop and after `prime_build`. Ahead of the loop it is still the caller's `outer`. For the attempt's first host build (search/attempt, called from compile.c:3364/3422) that is NULL from the Ctx memset (compile.c:2486). `pcrec_build_trace_refused` returns silently when `!cx->build_site` (dfamemo.c:226). The only other writers are dfamemo.c:373 (prime_build) and the frame.c:152-162 unwind. So as written, a site-A decline prints no `DFABUILD site=... refused` line.
TEXT FIX: "site A arrives through ONE exported wrapper beside `pcrec_nfa_cap_decline` (e.g. `pcrec_look_lb_decline(cx, limit, lb)` in src/ir/dfa.c, the DeclineArg built inside), and the pass runs with `cx->build_site` saved, set to `site->name` and restored (prime_build's shape, dfamemo.c:372-377), so the refused line names the host site." Or drop the build_site sentence and rely on the new `decline=product site=lb` line. No new decision is needed.

### BIT-2 (EDIT; CONFIRMED; doc; effort S; blast radius none today) `fit.chosen` is NOT written only by selection: the bit's DFA conjunct can flip after the machines are built [r193 F2; R/subject 1203, 1300]
The text says `job->fit.chosen == ENGM_DFA` "is set by selection before any NFA is lowered". It IS set there (select_engine.c:1740-1761), but compile.c:3452 ([NEVER-MATCH]) reassigns `cx.job->fit.chosen = ENGM_DFA` after `machines_final`, on a VM hybrid whose prefilter machines are empty.
Repro (kit, `bit/never1`): `(a)(?<=bc)[^\s\S]`. Under the lever, row 2 records a product node, selection picks the VM (captures), and the trace builds search and reverse with NO checker. The artifact ships `RX_ENGINE "dfa"`, `RX_DFA_SCAN "empty"`, D==L byte-identical. As defined, the bit (record AND live `fit.chosen`) is false through every build and TRUE after :3452, on an attempt the product never moved. That is the very case the text excludes ("a `decline-product` there would stamp a pattern the product never moved").
The only arrival after :3452 is the emit caps (FIT_L_SIZE). It is unreachable today because they are raise-only (`--max-emit-bytes=3000` -> "RAISE-ONLY ... below the built-in limit", `bit/never2`) and the empty artifact is 7,221 bytes. So nothing moves, but the stated fact is wrong and a later lowering of a cap would expose it.
TEXT FIX: "the DFA conjunct is LATCHED when selection writes `cx->job->fit` (select_engine.c:1761) and read from the latch; the [NEVER-MATCH] reassignment (compile.c:3452) never makes an attempt product-bearing." Or name :3452 and state why no arrival follows it.

### BIT-3 (EDIT; CONFIRMED from the committed TSV; test; effort S; blast radius: step 3's site check) The per-arm site check cannot pass as written: THREE committed cells differ from the designed site, while the text says "Two cells read by hand" [r193 F2/F18; R/subject 1296, 1346]
Step 3 binds "the step-3 binary's site per pin-arm ... EQUALS that column [SITE_rev11], a difference being a finding". rev11_arms.tsv holds:
- `A-two9000` auto: SITE_rev11 = `C`, designed `A`.
- `C-nfacap` dfa: SITE_rev11 = `none`, designed `C`.
- `C-nfacap-pre` dfa: SITE_rev11 = `none`, designed `C`.
So a CORRECT build reports three "findings", and the text counts the hand cells as two. The two NFA-cap witnesses are F2's own (they must decline as `declined-lookaround-dfa` in every arm that reaches the cap), so the check that is meant to prove F2 on the dfa arm compares against `none`.
TEXT FIX: commit a DESIGNED site column (SITE_rev11 with the three hand cells overridden, each with its reason) and bind the step-3 check to it, or list the three cells by tag/arm as the check's named exceptions. Correct "Two cells" to "three cells (one pin auto, two pins under `--engine=dfa`)". (This overlaps the stamp lens's F18 hunk; filed here because the cells are the F2 witnesses.)

### BIT-4 (EDIT; SUSPECTED; test/plant; effort S) Plant F14 (b)'s witness outcome is probably not a refusal [r193 F14 (b); R/subject 1306]
The plant sets `degrading` on and `fof` to `FIT_FOF_IN` on `decline-product`, with the witness "`--size-cap=refuse` refuses `(?<=\d\w{10})\s`". Under that plant, `fit_rung_denied` (compile.c:1542-1546) denies `decline-product`. The site-B arrival is `FIT_L_OVERFLOW` (no new label, r192 F10), so it falls to the next applying row, `sel1-collapse`: `.degrading = true`, `.fof = FIT_FOF_OUT`, `.on = FIT_L_OVERFLOW` (compile.c:1371-1373), auto-eligible (`fit_sel1_eligible`, :1313-1318). That row is NOT denied by `--size-cap=refuse`. Expected: the pattern ships a [SEL-1] stamp (`collapsed-prefilter` or `overflowed-dfa`), not a refusal. The plant still reddens (the stamp is not `declined-lookaround-dfa`), so it is not dead, but its stated observation is wrong, and a builder pinning "rc 1" would see a red plant for the wrong reason.
Confirm: run the plant build on the witness under `--size-cap=refuse`.
TEXT FIX: "witness `(?<=\d\w{10})\s --size-cap=refuse`: `decline-product` is denied, so the arrival reaches the [SEL-1] rows and the artifact stamps their value, never `declined-lookaround-dfa`."

### BIT-5 (EDIT; CONFIRMED by code reading; maintenance; effort S) Where the `decline=product site=<exit>` trace line is printed, and what `<exit>` is, are unstated [R/subject 1307, 1346]
Step 3's site check reads "its trace's `decline=product\tsite=` line" for every pin-arm, and site C's value is `<exit>`. Today's per-arrival trace line cannot carry it:
- The NFA-cap arrivals (both F2 witnesses) are `unframed` and print no build site (dfa.c:385-386).
- A FIT_L_SIZE arrival has no `decline_kinds[]` record.
- `cx->build_site` is NULL at site A (BIT-1).
So the line must be printed by the driver when `decline-product` fires, and the builder must choose its `<exit>` vocabulary.
TEXT FIX: "printed once by the driver where `decline-product` fires (beside its CANDTRACE record); `site=lb`/`cells` from `DeclineArg.what` on `DK_LOOKAROUND_CELLS`, otherwise the recorded `decline_kinds[]` row's `.name` (`nfa-states`, `auto-budget`, `states`, ...), or `size` for a FIT_L_SIZE arrival; the check maps lb->A, cells->B, any other->C."

## PROBED-AND-HELD
- PASS ORDER at e6fe3332e, all held:
  - Per-attempt Ctx memset (compile.c:2486), then Job calloc (:2582), then `pcrec_parse` (:2945). The port `pcrec_look_lower` (ctxnode.c:308) runs inside the parse (mod_lookaround.c:1303).
  - Then callout_sites, altcls, discharge_atomic, callgraph, then `pcrec_select_engine` (:3080), which writes `cx->job->fit` at select_engine.c:1761.
  - EVERY `pcrec_build_nfa` (compile.c:494/498/559/3224/3345/3348/3359, dfamemo.c:313, lmwalk.c:115) and every `pcrec_build_min_dfa` (compile.c:409/442/465/3364/3366/3422, dfamemo.c:333) is after selection.
  - So record -> fit.chosen -> site A -> NFA caps -> site B -> site C -> applies holds (BIT-2 aside).
- The record equals the askers' walks, so step 1's trace-build assert can hold:
  - A_LOOK is created ONLY by the port (ctxnode.c:275, :294).
  - There is no AST deep copy (grep).
  - altcls does not enter A_LOOK (altcls.c:136).
  - Product bodies are assertion-free, so product nodes never nest, so port order == least `reg_at`.
  - The askers' walks DO visit DEFINE and `{0}` bodies: D==L WHY `(\?<=...) at pattern offset 15` on `(?(DEFINE)(?<g>(?<=ab)x))y\Kz` and `offset 3` on `(?:(?<=ab)x){0}y\Kz` (kit `bit/def1`, `bit/zero1`).
- Not DFA-hosting, so not product-bearing:
  - Captures + product node: `(a)(?<=bc)d` D==L identical, VM, trace search/reverse with no checker (`bit/capvm`).
  - `--engine=vm`: chosen VM.
  - [COMPOUND] part: `part_compile` -> driver -> its own per-attempt Ctx (compound.c:107-121, :191-200). It also inherits the parent's `cx->opt`, so a parent decline's OR'd deny keeps the parts at today's (consistent with GU1).
  - The retry after the deny: `look_row_admits` (ctxnode.c:257-262) makes row 2 transparent, so no record.
- `latch` false keeps the retry clean: `nfa_cap_arrival`/`dfa_was_engine`/`budget_fallback` are latched only by a `latch` row (compile.c:2803-2807), so the deny retry does not inherit `exact_unbuilt` (:3221) from the product attempt's NFA-cap arrival. The double exits (`(?:y{1,50000}){3}(?<=ab)c`) re-cross as today.
- Cites that hold:
  - internal.h:4204 `chknfa`; dfamemo.c:298 scratch, :437-439 checker loop, :404 memo bypass on `nchk`.
  - compile.c:1329-1333 `fit_decline_dfa_applies`; dfa.c:2726 `intern`; dfa.c:1716 priming loop.
  - internal.h:5488 `ENGM_DFA` covers ENG_UNANCH and ENG_ATTEMPT.
  - The askers `ix_product`/`product_seen`/`product_lb_seen`/`or_product`: select_engine.c:287-295, 493-531, 601-614. `forces_product_unemitted` is absent (grep).
- Evidence rows (rev11_arms.tsv):
  - B-dead auto/dfa = B (32,832 cells).
  - adm-dead40000 = admit (8 cells).
  - C-nfacap / C-nfacap-pre auto = C.
  - All three `-fprefilter` = yields.
- score11.py fidelity: `pb1` = pb0 OR the lever moved engine or bytes. That reads the record half of the bit; the DFA half follows because a lever move of a VM-chosen pattern is byte-identical (`bit/capvm`). The 3 differing rows reproduce in score11_4a887001c.txt line 1.
- Compiles used: 12 of 100.

## Verdict
- r193 F2 (the product-bearing bit decided before its first reader, the NFA-cap witnesses declining as `declined-lookaround-dfa`): IMPLEMENTABLE-WITH-EDITS (BIT-1, BIT-2, BIT-3, BIT-5).
  - The ruled decision holds in pass order at e6fe3332e: the port precedes selection, and selection precedes every NFA and every intern.
  - Both NFA-cap shapes and the dead-node movers are product-bearing as the text states.
  - No design question is left: the edits are a wrapper name and the build_site save (BIT-1), a latch sentence (BIT-2), the designed-site column (BIT-3), and the trace line's printer (BIT-5).
- Rev 11's hunks in this lane (size policy, lower bound, sites A/B/C, plants, F14, F24, F25, F27, F28):
  - Two new things: F27's hook rationale and call are wrong as written (BIT-1), and F14 (b)'s witness outcome is likely wrong (BIT-4, SUSPECTED).
  - F24, F25 and F28 held: the `decline_kinds[]` fields match dfa.c:277-285's struct, and step 3's list no longer carries PRODUCT-NODE-RECORD.

## End
CRITIC COMPLETE
