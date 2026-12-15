# rulings lens findings (r240 tdfau3)

## Findings

### RULINGS-1 — sabotage rows (9) and (10) of the U3 row are missing; the plan text reads as if they exist (CONFIRMED by grep; severity design/maintenance; effort S; blast radius: the delivering arm, U4)
- §9 U3 row: "sabotage rows (1)-(4), (8)-(11)". At SUBJECT `ls tests/mech/sabotages | grep S45` = S4546 (1), S4547 (2), S4548 (3), S4549 (4), S4550 (8), S4551 (11). No row for (9) "the delivered arm dropped from `dead`" or (10) "the delivered row keyed on the callee's `deliver_from` groups, or collected outside the pruning walk". `grep -l 'delivers\|deliver_to\|deliver_n' tests/mech/sabotages/*` finds no row on the delivering arm at all (S1358/S212 are unrelated), so the arm atomic.c itself calls "LOAD-BEARING ... WITHOUT THIS LINE THE FEATURE FAILS SILENTLY AND COMPLETELY" has had no plant before U3 or after it.
- The record: the subject's own plan.md hunk (R-2) says "the delivered/zerocall witnesses and rows (9)/(10) assert on routes until a listing surface exists". That reads as delivered rows that assert on routes. No such row exists. So this is MISSING, and the only record misdescribes it.
- Reach at SUBJECT (from reading groups.c:273-280, 391, 405, and run_facts_checks.sh (c)): (9) is detectable TODAY. The kind bit is derived from the record (groups.c:444), so dropping `go_t_delivered` makes selfcall's g4/g5 `dead`, every group dead, live_capture clear, and selfcall goes vm -> dfa. The route check's `selfcall vm 6` row goes red. (10b), collecting D with `live` ignored, makes zerocall dfa -> vm, and the route check's `zerocall dfa 6` goes red. (10a), keying on `deliver_from`, is NOT detectable at SUBJECT. The tracked set moves g4,g5 -> the callee's slots, but some group stays non-dead, so the route does not move. Only a listing of the composition can see it, which is exactly the R-2 gap. So R-2's "assert on routes" covers 3 of the 4 plant shapes, not (10a).
- Cost to U4: U4 must add (9), (10a) and (10b), plus the listing surface (10a) needs. Three of the plants could land now at size S against the existing (c) route rows.

### RULINGS-2 — the one-time U3 gate results are in no reviewable artifact (SUSPECTED; severity doc; effort S; blast radius: U4's mover naming)
- §9's U3 gate column names four one-time results: (i) the derived kind bit equals today's whole-tree predicate on every corpus and census pattern AND every `deliver_*.rxtin` target; (ii) the GROWTH CHECK numbers; (iii) the C-fact count of the capture-plus-other-reason WHY movers (§4.1, r230 F8: "U3 counts the movers with the C fact ... and U4 re-pins them BY NAME"); (iv) §4.5's ASSERTED floor, "236 at this tree ... U3 re-measures it at U3's tree and pins that number".
- None of the four is in the subject diff (no file and no plan text; `grep -nE 'capture-plus|WHY mover|914|growth' R/subject.diff` shows no hit in a + line). R-1 and R-2 do not defer them. They may be in the lane report, which this lens is denied. The coordinator should confirm from that report.
- (iii) matters most. U4's gate says movers are "named by U3's C-fact count". If that list lives only in a lane report, U4 has no committed population to pin against (K35: a count nobody committed).
- What I reproduced: (i) for the 12 deliver targets and 60 edge shapes; (ii) on BASE and SUBJECT (see PROBED-AND-HELD). Both held. I did not attempt (iii) (914 compiles is over budget) or (iv) (it needs a std1 sweep of the gate arm).

### RULINGS-3 — groups.c hand-spells two columns of the per-kind attribute row instead of reading them (SUSPECTED latent; severity maintenance/design; effort S; blast radius: groups.c only)
- `src/core/kindrow.def` / `pcrec_ast_row` (internal.h:2920-2990) exists so that "the text/width readers read `text` ... the marked set `reads`" rather than deciding arm by arm. groups.c decides both arm by arm:
  - `go_width` (groups.c:219-233) hard-codes the zero-width kinds, including `A_CALLOUT` as 0 unconditionally. But `pcrec_ast_row` makes a `consume` callout's TEXT `ANY` (internal.h:2986). The width is wrong for a consuming callout.
  - `go_visit`'s `A_BREF` arm (groups.c:343-346) reads `u.bref.refs` directly and handles `A_CALLOUT` with a separate flag, where `bref_mark_reads` (atomic.c:655) and callgraph.c:549 switch on `.reads` (REFS / TARGET / ALL).
- No wrong value today: any callout makes every group `tracked(callout)` (row 9 of go_rows, groups.c:413), which masks the width. It becomes a wrong FIXED offset the day the `callout` reason is narrowed (for example, to observing callouts only), or if a new kind gains READS=REFS, such as conditionals `(?(1)...)`, which today refuse with "not implemented yet".
- Fix shape: the leaf arms of go_width read `pcrec_ast_row(a).text` (ZERO -> 0, ANY -> var, OWN -> compound or class). The read marks read `.reads` (REFS -> read[], ALL -> the callout flag, TARGET -> nothing, because a call does not read a value).
- Sibling count by grep: the readers of `.reads`/`pcrec_ast_row` are atomic.c and callgraph.c. groups.c is the one new walk that bypasses the row. facts/CLAUDE.md names this class: "What no check catches: a HAND RE-SPELLING".

### RULINGS-4 — the design of record still assigns the deferred items to U3, and two of its U3 premises are wrong (CONFIRMED; severity doc; effort S)
- fixcap_design.md is byte-identical at SUBJECT (rev 3), and its text disagrees with what landed:
  - §9 U3 still lists "the lever row (read by nobody yet)".
  - §4.5 and §9 still list "the delivered witnesses list `tracked (read: delivered)`" and the selfcall listing reach for row (10).
  - The R-1/R-2 records exist only in the lane's own plan.md hunk (the subject diff, plan.md [ENG-TDFA] row). From non-denied files I cannot verify that the manager RULED them rather than merely carrying them.
- Premise 1 is wrong, and it confirms R-1. "The lever row (read by nobody yet)" contradicts the tree's standing dead-lever check: tests/core/harness_levers_check.py arm (2) says "every BIT row's `LEVER_<ID>` ... a row whose last reader goes is red", and sabotage S3994 covers a dead lever. A reader-less BIT row would fail `make test`, so R-1 was forced rather than a lane preference. Its cost to U4 is nil: U4 wires row 1 to the lever anyway.
- Premise 2 is wrong. §4.5 says "A new `.rxtin` moves the rxtsource census, so U3 runs `regen_pins.py`". The census counts `.rxt` files only (run_rxtsource_tests.sh:661 "found $nfiles .rxt files"), and fixtures are `.rxtin`, copied to `.rxt` only into a scratch dir at run time. No pin moved and the diff re-pins none, so "regen_pins.py" is vacuous here.
- R-2's real cost to U4 is a NEW surface. `--emit-facts` refuses a file operand ("a file operand COMPILES a .rxt file; it does not compose with a query surface"). U4 therefore needs a listing path for compositions, which is a facts_listing.md spec hunk (D80) and possibly a CLI change. §9's U4 sizing (M-L) does not include it.
- Recommendation: a dated design note (rev 3 addendum) at landing that names R-1, R-2, the regen_pins premise and RULINGS-1's rows, so U4's brief reads one record.

### RULINGS-5 — stale comment: the LIVE_CAPTURE kind row still names `pcrec_has_live_capture` as its source (CONFIRMED; severity doc; effort XS)
- src/facts/facts.h:447 `X(LIVE_CAPTURE, "live_capture") /* pcrec_has_live_capture */`. Every other row's comment names its derivation; this bit is now `pcrec_group_offsets_live` over the record (facts.c:343-345, kinds.c:43). A reader following the comment lands on the subtree form, whose only reader is now callout.c:309.

### RULINGS-6 — standing questions: the sibling family and the general form, with an unlock (design; not a defect)
- Sibling family, per-node walks: `pcrec_live_arm` is the tree's second per-node ARM function beside desc.c's combinators ("Callers walk; the module never does", facts/CLAUDE.md) and `pcrec_ast_row`. The split is right, because it is one function and not a copy: `pcrec_has_live_capture` (atomic.c:933) and `go_visit` (groups.c:320) both dispatch on it, and S174 now plants on the shared arm.
- Sibling family, per-group records: four records in the tree answer "what about group n":
  - `pcrec_bref_mark`'s `mark[]` (read by a backreference, call or callout; atomic.c:689);
  - `br_strip_caps`'s `keep[]` (mod_backrefs.c:838);
  - `Ctx.grouptab` (character widths, calls and lookbehind only);
  - now `group_offsets`, which recomputes a narrower `read[]` beside `mark[]` (RULINGS-3).
- General form: one per-group E1 record with columns dead | delivered | read | path reason | boundaries. `group_offsets` is already most of it.
- UNLOCK: D208 (1), [GROUP-DEMAND] ("a group the caller does not read keeps its capture only where a backreference needs its text"), is a per-group decision over exactly {dead, read, delivered}. Built on this record, `--no-captures`' `br_strip_caps` becomes the all-unread row of the same table instead of a parallel walk. TRIGGER: [GROUP-DEMAND]'s build (D208's "built when the predicate front end needs labels or a measured caller does"). Also the r228 S10 trigger already filed: a second byte-width reader unifies §2.2's four width derivations, and `go_width` is (4).

## PROBED-AND-HELD
- SLOT TRACE (grep at SUBJECT over src cli lib tests scripts with the denylist excludes): `pcrec_live_arm` is defined once (atomic.c:859) and read by its two walkers only (atomic.c:936 `pcrec_has_live_capture`, groups.c:320 `go_visit`). `pcrec_has_live_capture` has ONE reader, callout.c:309 (the lookaround-body question §2.3 keeps). `PF_KIND_LIVE_CAPTURE` is written once (kinds.c:43, from the bit passed in), and that bit comes from `pcrec_group_offsets_live` at facts.c:345 (E1, through `pf_ask` along the declared DEPENDS-ON edge, facts.def:43) and facts.c:519 (E2). It is read once, at select_engine.c:156. `group_offsets` has its facts.def row (facts.def:47), one derivation (facts.c:359), one E2 re-derivation (facts.c:518, which is §2.3's design, not a duplicate), one renderer (facts.c:915), and an accessor `pcrec_fact_group_offsets` (facts.c:600) with no reader yet ("dark", as designed). No second walk, no narrowing, and no re-derivation of the live predicate beside it. (The vm_count_slots prune spelling is pre-existing and acknowledged in the arm's comment.)
- "Same arms, same prune": held. The old `pcrec_has_live_capture` switch moved verbatim into `pcrec_live_arm` (diff atomic.c): same arms, the `rmin == 0 && rmax == 0` prune, and DELIVERS keyed on `u.call.delivers`. "Same order" holds only loosely: the record walks the whole tree in pattern order while the predicate short-circuits right to left. That is unobservable for a boolean, except through the GUARD.
- GUARD: groups.c:275-277 refuses a reached delivering call with `deliver_n <= 0` as an internal error, never as `dead`. That is the one shape where the two answers differ (old: `return a->u.call.delivers` -> true). The composer refuses it before E1, and I confirmed both fixtures: deliver_deliver_noexport and deliver_export_nogroup rc=1, with the same refusal text on BASE and SUBJECT (paths normalised).
- DERIVED-BIT CENSUS on the `deliver_*.rxtin` targets (what the listing cannot show; 12 targets x BASE/SUBJECT = 24 compiles, `--features all FILE --target T`):
  - plaincall dfa/2, sitecall vm/6, selfcall vm/6, flatcall vm/6, zerocall dfa/6 (rows s.kept 4 and s.other 5 present), zerocallplain dfa/2. Each is identical on both sides.
  - The .c/.h diff is only the `#include "<outname>.h"` line, from the output name.
  - The five refusing targets (clash_caller, clash_samesite, clash_twoflat, deliver_noexport, export_nogroup) refuse identically.
- DERIVED-BIT EDGE PROBE: 60 hand shapes, 120 compiles plus 60 listing reads, BASE vs SUBJECT `kinds` row and rc:
  - Covered: `{0}`/DEFINE/`{0}+`/`{0}?`, nested `{0}`, `(?=(?:(a)){0})`, all four lookaround directions, atomic, `\K`, callouts before and after, backrefs (numbered and named), calls (in and out of `{0}`), empty groups.
  - utf8: `.`, `\N`, `\h`, `\v`, `\w`, `\p{L}`, `(?i)k`, `(?i)s`, `(?i)\x{17f}`, the surrogate-gap range, `[^a]`, `(é){2}`, `(?:é(a)){3}`.
  - Result: 0 DIFF; 12 refuse identically (conditionals, branch-reset, `\C`, `\R`, `\X` and verbs are not implemented). No E2 invariance refusal on any utf8 shape.
- GROWTH CHECK, `(a)` x N, N = 2,000/4,000/8,000/16,000, under scripts/watchdog, 3 runs each, BASE and SUBJECT (32 compiles):
  - Every N refuses on the 500,000-byte emitted-code cap, AFTER the E1/E2 walks. The time therefore includes the fact twice per compile.
  - SUBJECT medians: 0.652, 0.925, 1.447, 2.256 s. Per-doubling ratios 1.42, 1.56, 1.56: none reaches 3, so linear as §9 predicts.
  - BASE: 0.624, 0.895, 1.469, 2.235 s. SUBJECT is within 4.5% of BASE at every N.
  - The emitted-byte counts differ by exactly 3 at every N; that is the `-o` name length (subject vs base).
- OWNER QUOTES:
  - R/D208_at_freeze.md is byte-identical to D208 in decisions.md at 85e96ba59, and decisions.md is unchanged at SUBJECT. That verifies D208 adds. 1-6 word for word.
  - The design's "there are plenty of option bits now" (D206 (2)) is present verbatim in decisions.md.
  - "fixcap3: go" is consistent across plan.md [ENG-TDFA] row, the r231 review and docs/summary/captures_tdfa.md. Its primary record (owner.md / journal) is on the denylist, so I could not check it against the owner's own words.
- §2.2 HOME: the row is `PF_FACT(GROUP_OFFSETS, ..., 1, PF_CORE, 0, "src/facts/groups.c", "")`, as designed: E1, no deny, owner file listed in src/facts/CLAUDE.md. The encoding descriptor is resolved in facts.c:359-360 and passed in (carve-out (d)); groups.c never reads `cx->opt->encoding`. Only byte and utf8 exist (src/enc/), so go_cp_bytes's third-encoding refusal is unreachable.
- MANIFEST ARMS: census (fixcap_census_out.tsv) and gate (fixcap_gatearm_out.tsv) were committed by the design lane and are read by group_offsets_check.py with population counts. The today arm (4 dead-group + 9 EMPTY_MANIFEST) is read by U4 gates per §4.5, so U3 owes no reader. The 236 floor re-measure is counted under RULINGS-2.
- R-1 against D208 and §4.4: D208 and its addenda say nothing about the lever. §4.4 makes it test-only, the timing check's twin, and its first reader is U4's row 1. Deferring it costs U4 nothing (see RULINGS-4: the dead-lever check forces it).
- Minimum witness reached: `()` (2 bytes); maximum `(a)` x 16,000 (48,000 bytes). Compiles used: about 236 of the 600 budget.

## End
CRITIC COMPLETE
