# CRITIC firstunit: engcomp2 (r211)

## Findings

### FIRSTUNIT-1 (PR-D, S23): the two counts do NOT have "the same shape"; a one-record exempt scope or replay would be a mover under a no-mover label
CONFIRMED. Severity: design (answer-identity risk in the row's own gate). Effort: S (state per-count policies in PR-D/S23). Blast radius: PR-D, S23, A2 disposition.
- The note: S23 "`Ctx.look_cells` ... same shape as S9"; PR-D "ONE per-attempt work-budget record ... with charge, test, reset, and an EXEMPT SCOPE (save/restore) operation", "Both counts move or neither", "S, no-mover with byte identity".
- At T the two counts have different scope policies:
  - look_cells counts MANDATORY machines only: dfa.c:475-478 `static void look_cells_charge(Ctx *cx, bool optional, long long n) { if (optional) return; cx->look_cells += n;` (anchor S4440 "site_b_counts_optional").
  - N1 is charged on optional machines too. The optional match-here (anchored) machine is the concrete split: dfamemo.c:72-74 `pcrec_bs_match_here = { "match-here", LIM_ANCH, LIM_CELLS, true, false, true, ...}` (optional = true). N1 is charged there and not restored (S9's "deliberately NOT restored"), but its cells are never counted.
  - The memo REPLAY charges N1 (dfamemo.c:494 `cx->subset_elems += e->subset_charge;`) and charges no cells (dfa.c:473: "a memo restore interns nothing").
  - The memo KEY reads N1 only (dfamemo.c:167 `e->subset_before != cx->subset_elems`).
  - frame.c:85-86's writers claim ("The only Ctx fields a body writes are scalars: `subset_elems` and the read counter `chk_reads`") omits look_cells. Yet look_cells is written inside framed bodies: `intern` (dfa.c:2917) and `prime_walk_body` (dfa.c:1880, 1893). PR-D cites "frame.c (its writers claim)" as a reader to update, but it does not say that the claim is already false at T.
- Consequence: PR-D is a no-mover only if every policy stays per-count. That means three things:
  - N1's exemption stays by save/restore and cells' exemption stays by the `optional` argument.
  - The replay charges N1 only.
  - The key reads N1 only.
  A record-wide EXEMPT SCOPE or replay, which is how the row reads, would move the answer. The restore windows themselves are safe today, because revend and landmark builds are optional and charge no cells. But the row does not state this per-count condition.
- Binders the row lacks BY LOCATION: S4439 (`site_b_skips_priming`, anchored on both `look_cells_charge` calls in `prime_walk_body`, dfa.c:1880/1893). The `intern` call site (dfa.c:2917) is unplanted and not in the UNPLANTED list. The trace readers are unlisted: dfamemo.c:228 `pcrec_build_trace_refused`, :270 `build_trace`, :397/:413-414 `prime_build`, and :524-566 in `pcrec_build_min_dfa` (anchor_map over 150-300 and 380-420: no rows).
- Row 20 sub-point: PR-D says "Init in each of row 20's four wrappers checked" but names none. At T, `pcrec_compile`/`_in`/`_defs` are thin calls into `compile_driver` (one `Ctx`, memset compile.c:2562). The other `Ctx` inits are syntax_dump.c:839/1198/1697, which is three, not "the dump tier's two". Register drift for the register lens. PR-D's init list should name compile.c:2562 plus those three.
- Commands: `anchor_map.py --tree $R/tree src/ir/dfa.c:look_cells_charge` (S4438, S4440), `src/opt/dfamemo.c:150-300`, `:380-420` (none), and a grep of sabotages whose SAB_BEFORE names subset_charge/look_cells* (adds S4439).

### FIRSTUNIT-2 (PR-C): binding list misses the rows on the two columns PR-C joins; four cited rows are not in PR-C's code
CONFIRMED. Severity: maintenance/doc (an unwitnessed column change). Effort: S. Blast radius: PR-C, S22, A1 disposition.
- PR-C joins `PcrecBuildSite.next` (S22) with a decline-kind -> fit-row key. Its binders are S259, S421, S623, S624, S651, S649, S3838, S4410, S3861. Its UNPLANTED list is the four sel1/product/trial predicates.
- MISSING by location. The rows planted on the code PR-C changes:
  - S3792 `build_site_next_iff_optional` (dfamemo.c:76, the `pcrec_bs_retry` row's optional/`next` cells). It is the ONLY row planted on the `next` column, which PR-C turns from prose into a target row. Its reader is the entry check at dfamemo.c:464-467 (`if ((site->next != NULL) != optional)`), which is itself unplanted (anchor_map `pcrec_build_min_dfa`: only S4480 at 546/563), and that is not in the UNPLANTED list.
  - S3855 `production_landing_dropped` (dfa.c:4106) and S3926 `declined_view_not_emptied` (dfa.c:4114), both in `decline_framed`. That is the DECLINE frame that S22 and PR-C call the "in place" outcome value.
  - S647 `t1_trial_on_drops_other` (compile.c:1382), S4441 and S4442 (compile.c:1398, `decline-product`'s `.on`). These are the rows planted on the `.on` label column, which is the label half of the route PR-C keys.
  - S4411 `nfa_cap_overflow_text_wrong` (dfa.c:439, `pcrec_nfa_cap_decline`). This is a `decline_kinds[]` arrival inside the same window as the cited S3838/S4410.
- CITED but not in PR-C's code:
  - S651: `fit_record`, the fired-record append.
  - S649: compile.c:2902, the sets routine's latch.
  - S623: `fit_trace_labels`, a trace-only copy of the label set that does not feed the walk.
  - S624: compile.c:2941, the trace's `FIT_TRACE(... "fb-size")` record.
  These are downstream witnesses of the route, not plants in it. Keep them as behavioural witnesses, but they are not binders "by location".
- `fit_sel1_eligible` (compile.c:1317) gates the sel1 rows and `decline-dfa-size`. It is unplanted (anchor_map: no rows) and absent from the UNPLANTED list, which names only its callers.
- PR-C's mover analysis HOLDS at T (see PROBED-AND-HELD).

### FIRSTUNIT-3 (register row 19 `fit_walk` sentence; A4 disposition): S623/S624 are not binders "BY LOCATION"; the label column's own rows are omitted
CONFIRMED. Severity: doc. Effort: XS. Blast radius: row 19 line and the A4 disposition. This argues against r210 A4's list, which the revision copied faithfully. The disposition is REAL as r210 framed it, but the label is false.
- The row says "`fit_walk`'s binders BY LOCATION: S421 (`fit_rung_denied`), S259 (`fit_labels`), S623 (`fit_trace_labels`), S624 (the driver's size record)".
- anchor_map `src/core/compile.c:fit_walk` returns no rows.
  - S421 lies in the callee `fit_rung_denied` (compile.c:1581) and S259 in the argument producer `fit_labels` (compile.c:1596). Neither function changes in the port, but both are on its path.
  - S623 (compile.c:2102) is in `fit_trace_labels`. Its own text is "trace build only", and it is a separate label printer the walk never reads.
  - S624 (compile.c:2941) deletes `FIT_TRACE(&cx, rung->name, restart_term, "fb-size")`, about 150 lines after the walk's one call (compile.c:2785).
  Both trace rows witness the trace sequence, not the walk.
- The rows actually planted on the data the "UNPLANTED" label filter `!(r->on & labels)` reads are S647 (compile.c:1382), S4441 and S4442 (compile.c:1398). The row omits them.
- One more unplanted path the row does not list: the walk's total fallback `return fit_rung_of(FIT_REFUSE)` (compile.c:1614; anchor_map `fit_rung_of`: no rows). The port maps it onto `PCREC_FIRST_ROW`'s untested last row.
- The byte-identity claim HOLDS (see PROBED-AND-HELD).

### FIRSTUNIT-4 (PR-G; S12): no UNPLANTED list; 6 of `vm_isl_build`'s 7 returns and 10 of `vm_isl_words`' 12 are unplanted; two named helpers carry no decline return
CONFIRMED. Severity: doc/maintenance. Effort: S. Blast radius: PR-G, S12, standing question 2.
- PR-G: "M, no-mover. Binding checks: S1991, S366, S1990, S1882; tests/island/run_island_tests.sh". It gives NO unplanted list. Standing question 2 enumerates the unplanted lists as "PR-C, PR-D, PR-H, PR-I and row 19", so PR-G is silently absent.
- anchor_map over explicit ranges (the FUNC form hits the prototype at emit_vm.c:2341):
  - 4433-4638 `vm_isl_build`: S1991 only (4579). Its 7 `return false` sites are at 4436 (the deny), 4440, 4441, 4502, 4580, 4625 and 4634 (the `isl_over_cap` artifact guard). Only 4580's row (via S1991's anchor at 4579) is planted.
  - 4172-4309 `vm_isl_words`: S366 (4188) and S1990 (4215), against 12 returns.
  - 4156-4163 `vm_isl_set_split`: S1882 (1 return).
  - 4336-4362 `vm_isl_subtree_nodes`, 4369-4387 `vm_isl_node`, 4391-4422 `vm_isl_insert`, `vm_cost_alt_island`, `vm_alt_island`: no rows.
- S12 says "its helpers (`vm_isl_set_split`, `vm_isl_words`, `vm_isl_node`, `vm_isl_insert`: 13 more decline returns)". Per-function count of `return (false|NULL|-1);`: set_split 1, words 12, node 0, insert 0, subtree_nodes 0. So `vm_isl_node` and `vm_isl_insert` are not decline sites. C-31's range-wide count (13) is right, but the attribution is wrong.
- Gate: PR-G's 20 returns include 4634, the guard where the pre-pass and the emission disagree. The pre-pass `vm_count_slots` calls `vm_isl_build` before `vm_plan` writes `isl_over_cap` (emit_vm.c:10855 vs 10910). PR-G is a no-mover only if that row keeps its evaluation timing. The one check that witnesses the guard, the capwit ladder (run_island_tests.sh:507/535), is cited under PR-H but not under PR-G. Add it, and state the timing condition.

### FIRSTUNIT-5 (PR-I): writer A's predicate inputs are unplanted and unlisted
CONFIRMED. Severity: doc. Effort: XS. Blast radius: PR-I.
- PR-I's predicate is "(writer A: FIRST's whole-run row AND the kit site's `MF_H_ASSIGN`) OR (writer B ...)". UNPLANTED lists only writer B.
- Writer A's two inputs have no anchor:
  - the kit gate `if (s->handoff == MF_H_ASSIGN) emit_req_handoff_rest(...)` in `pcrec_emit_req_byte_check` (emit_dfa.c:1858; anchor_map 1830-1866: no rows);
  - `whole = req_use_whole(cx)` (emit_dfa.c:1189; `req_use_whole` 10110-10113: no rows).
  S1711 (emit_dfa.c:1196) plants only the write itself.
- `emit_req_handoff_rest` is the function PR-I changes. It also carries S463 (1185), S471 (1209), S1955 (1206) and S3406 (1215), which are not listed. They are emitted-text rows that byte identity already covers, so this is a completeness point, not a gate gap.
- Writer B (`pf_emit_handoff`, emit_dfa.c:8836-8840): unplanted, as claimed. HELD.

### FIRSTUNIT-6 (PR-H): the SIZE/GATE cell states neither a no-mover claim nor a declared mover for the feasible form
CONFIRMED (text). Severity: doc. Effort: XS. Blast radius: PR-H.
- The brief's form requires a SIZE/GATE that is "a no-mover claim or a declared mover". PR-H's cell says "L if the verdict leaves the emitter", followed by binders. The mover language sits in the trigger cell and covers only the pre-pass reading.
- The row should state that the feasible form (the verdict computed by the pre-pass plus the artifact guard, ahead of emission) is answer-identical, with byte identity as its gate, or else declare it a mover.
- Its unplanted claims HOLD:
  - S164 sits at emit_vm.c:10896, in the region pre-pass, and is not on the verdict lines 10904-10912.
  - The write at emit_vm.c:11883 in `vm_emit_stamps` has no row (its window's S224-S226 at 11866 are frameless-stamp rows).
  - S1894 is at compile.c:1160 in `fit_islands_applies`.

## PROBED-AND-HELD
- Row 19 `fit_walk` port: BYTE-IDENTICAL, HELD. The last row `refuse` (compile.c:1567) has `.applies = fit_always`, `.deny = 0`, `.degrading = false` and `.on = FIT_L_ALL`. So `PCREC_FIRST_ROW`'s untested last row (internal.h:461) equals `fit_walk`'s `return fit_rung_of(FIT_REFUSE)`. The unplanted label filter and NULL-`applies` row (`unroll-rescue`, compile.c:1451) HELD: anchor_map on `fit_walk` gives 0 rows. S4390 lies in `fit_decline_dfa_applies` (1336), HELD. `pflw_walk` exists at compile.c:1693, HELD. `dfa_select` (emit_dfa.c:6388), `pcrec_revend_form` (emit_dfa.c:15577) and `iter_retry_rows` (emit_iter.c:48) exist and ride their file's edit, HELD. 6 claims.
- PR-C mover analysis HOLDS at T, 5/5 claims checked. `fit_rungs[]` has 17 rows and 13 of them retry: 10 SIZE-only, 2 OVERFLOW-only (sel1-collapse, sel1-drop) and 1 both (decline-product). `size-term-trial` comes second, on OVERFLOW|SIZE|OTHER. `fit_decline_product_applies` is `pcrec_look_product_bearing(cx)`, whatever the kind. The sel1 rows are gated by `fit_sel1_eligible`. So keyed re-routing of today's arrivals is a mover, as declared. PR-C's four named UNPLANTED predicates have 0 rows, HELD (4/4). The cited S3838/S4410 (`decline_arrival`) and S3861 (`decline_kinds[]`) are located in PR-C's code, HELD (3/3).
- PR-D's 9 cited binders are located in the charge/test code, HELD 9/9: S3797/S3834 at `subset_charge` 1258, S3797 pair 2 at `intern` 2942, S3798 at 1292, S3911 at `build_dfa_body`, S3912 at `near_table`, S4438/S4440 at `look_cells_charge`, S4436/S4437 at `look_lb_pass`. The restore windows (compile.c:484/540, 555/566), the memo key (dfamemo.c:156-170) and the replay (494) are UNPLANTED, HELD: anchor_map gives 0 rows on those lines. `product_check.c`'s 3 reads (1804, 1815, 1859) HELD. The base-tier placement and the `ctx-owner` citation are present, HELD.
- PR-H: its pre-pass-reading mover HOLDS. `vm_count_slots` runs (emit_vm.c:10855) before `isl_over_cap` is written (10910), and the guard is at 4634. The unplanted verdict and write HELD (see FIRSTUNIT-6). S1894 and S164 are located, HELD 2/2. The capwit ladder exists (run_island_tests.sh:507), HELD.
- PR-I: the 12 cited rows are located in the hand-off code, HELD 12/12. S1711 and S739 are in `emit_req_handoff_rest`. S739 pair 0 is in `cand_finish_of` (4051). S1705/S1713/S3077 are in `req_handoff_vm_run`. S1706, S1704 and S1956 are in the entry/attempts/unbounded predicates. S1707/S1712/S3405 are in `pf_handoff_applies`. S1708 is in `fit_handoff_applies`. Writer B is unplanted, HELD. The three trace suites (codegen, prechecks, registry) read `req-use`/`req-admit`, HELD 3/3.
- PR-G: the 4 cited binders lie inside the admission helpers, HELD 4/4. The 20-return total holds (7 + 13); its attribution does not (FIRSTUNIT-4).
- A1 disposition REAL. PR-C is a register row with u8's trigger, joined with `next` (AGG-11 u-c). Its binders equal r210 A1's "Missing" list plus S3861. The four overflow predicates are named unplanted. The H-LADDER sentence is TRUE: the roadmap's H-LADDER section has "Owner. The planner owner (P2)" and "Declared extension shape, interim", and its area-table line 104 still says "name the owner". The binder list is incomplete only for the new `next` join (FIRSTUNIT-2).
- A2 disposition REAL in structure: PR-D lists the charge, both windows, the memo key/replay, frame.c, the 3 test reads, look_cells, the base tier and `ctx-owner`. But S23's "same shape as S9" is FALSE at T, and some readers are missing (FIRSTUNIT-1).
- A3 disposition REAL. PR-H and PR-I each have a feasibility condition. The capwit ladder and the three trace suites are named. Row 30 is NOT CARRIED, and its own event cell is "the A-POSDOM table's landing". H-FLAGS is design question 6. PR-I's unplanted list is incomplete (FIRSTUNIT-5).
- A4 disposition REAL as r210 A4 framed it: the binder list, the unplanted filter and NULL `applies`, the other row-19 walkers and the drift sentence. Its "BY LOCATION" label is contested in FIRSTUNIT-3.
- Smuggled movers: PR-C, none (its mover is declared). Row 19, none. PR-H/PR-I are declared conditional. PR-D: a SUSPECTED mover (FIRSTUNIT-1). PR-G: conditional on the guard's timing (FIRSTUNIT-4).
- Counts: functions anchor-mapped 41; dispositions checked 4 (all real, 3 with completeness gaps); proposed rows checked 6 (row 19, PR-C, PR-D, PR-G, PR-H, PR-I).

## End
CRITIC COMPLETE
