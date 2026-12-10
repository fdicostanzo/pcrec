# checks findings — critic round gfu1 (r143)

## Findings

### CHECK-1 CONFIRMED (doc/maintenance; effort trivial; blast: S3683 row text) — S3683's plant crashes EVERY compile; its stated witness never happens
tests/mech/sabotages/S3683_first_row_walker_skips_last_row.sh (SAB_DESC, SAB_DOC_FIGURE "Hand-checked at lane gfu1: `(a)b` default RX_VM_PREFILTER "hybrid" -> "none"").
The macro is shared by FIVE tables, and `engine_answer_rows[]` (3 rows) is walked on every node of every pattern: stopping one row early returns `look-row` for every non-splice node, and `ear_row` dereferences `u.look.row` of a non-A_LOOK node.
Repro: `$R/plants/S3683/tree/build/pcrec -p rx --features all -o X.c --pattern 'abc'` (and `a|b`, `(a)b`, `a(?=b)`) -> rc 139. gdb: `#0 ear_row (select_engine.c:232) <- engine_answer :243 <- earliest_dfa_excluding :278 <- forces_registry :378`. Expected per the row: rc 0 with `RX_VM_PREFILTER "none"`.
So the row is DETECTED (LOUD), but as "the compiler segfaults", not as the fallback class it names, and its hand-check figure does not reproduce at SUBJECT (it predates commit 2's `engine_answer` use of the macro). Fix shape: rewrite DESC/FIGURE to the observed crash (and say why), or narrow the plant (e.g. a per-table test) if the row is meant to discriminate the fallback on pf_admits.

### CHECK-2 CONFIRMED (design/doc; effort small; blast: S342 row class) — S342's re-aim no longer plants the class its title names ("denial falls to UNSOUND")
tests/mech/sabotages/S342_t3_denial_falls_to_unsound.sh:22-23. BASE plant: a denied row returned an ERASED `A_EMPTY` (the GEN-4 unsound fall-through). SUBJECT plant: `look_row_admits` ignores the denial and runs the row's test, so `-fno-ctx-node` builds the SOUND A_CTX — a "lever ignored" (deafness) class, not an unsound lowering.
Repro: `TREE=plant:S342 kit/tri.sh '(?<=a|b)x' cx 0 -fno-ctx-node` -> engine dfa, default=[nomatch] vm=[nomatch] pcre2=[nomatch] AGREE (subject: engine vm, AGREE). The row's DOC_FIGURE ("`(?<=a|b)x` on "cx" matches") and header comment ("falls through to an ERASED lookaround") cannot hold; only ctxnode §3's route manifest (tests/ucp/ctxnode_route.tsv denied column) detects. Still DETECTED, but the unsound-fall-through class has NO plant now. A plant that keeps it: e.g. `if (deny) { ev->set.n = 0; return true; }`-shaped (denied row admits with empty evidence) or a fallback-row action that builds an erased node, chosen by the lane; at minimum retitle/re-describe the row.

### CHECK-3 CONFIRMED (doc; effort trivial) — S126's re-aimed DOC_FIGURE names a witness that is a ctx-node since T3
S126 SAB_DOC_FIGURE (rewritten in U1): "(?=a)b answers (0,1) on "b"". `(?=a)` is admitted by `ctx-node` (A_CTX, no `lookaround`-row mask read), so the plant cannot move it.
Repro: `TREE=plant:S126 kit/tri.sh '(?=a)b' b 0` -> engine dfa (also dfa at subject), nomatch/nomatch/nomatch AGREE. The row's header comment ("`(?=a)b` satisfies both requirements and is in lookahead.rxt by name") is likewise stale. The row IS detected (its second witness `a(?=b+c)|ab` on abd -> default match 0 1 vs 0 2; lookahead.rxt cells `(?=abc)ab`/abd, `a(?!)b`/ab, `(?:(?!))|a` move; registry tie fails 18 rows, 36 checks failed). Fix: drop the `(?=a)b` clause.

### CHECK-4 CONFIRMED (doc/maintenance; effort trivial) — S3686 is detected by a SIGSEGV in select_engine, never by nfa_look's named loud failure; that guard is unreachable by any plant
src/ir/nfa.c `nfa_look` (`!row` -> "internal error: a lookaround reached the machine builder with no lowering row"); internal.h u.look.row comment "NULL reaching the machine builder is a loud internal error there"; design §2.4 "nfa.c's loud failure fires on every lookaround".
Repro: `$R/plants/S3686/tree/build/pcrec -p rx --features all -o X.c --pattern '(?=ab)'` -> rc 139 under default, `--engine=vm` and `--engine=dfa`; gdb `#0 ear_row (select_engine.c:232) <- earliest_dfa_excluding <- forces_registry <- pcrec_select_engine <- compile_driver compile.c:2985`. Engine selection runs before the NFA build and `ear_row` reads `row->mask` unguarded, so the writer-skipped state is a crash, and the nfa.c guard is dead. Still LOUD; but the row DESC/comments promise an internal-error diagnostic. Either guard `ear_row` the same way (one loud message at the FIRST reader) or say "crashes" in the row and drop the claim from the comment.

### CHECK-5 CONFIRMED (doc; trivial) — S3685's plant still refuses (a downstream backstop), it does not "compile"
S3685 SAB_DESC "(*UCP)^\bfoo under -e utf8 compiles where it must refuse". Repro: plant -> rc 1, "internal error: a start anchor reached the character-stepped DFA past selection's `island` row (pattern offset 0)" (subject: rc 1, ISLAND_ANCHOR_WHY text). Detected only because tests/reject/run_reject_tests.sh:1788 `reject_gated` pins the message text; same for `(*UCP)\Gfoo\b`. Fix: describe it as "the refusal becomes the backstop's internal error".

### CHECK-6 CONFIRMED (design; small) — S746 and S1640 are now the same mutation
`pcrec_look_erased` has ONE caller (nfa.c:861, grep over src/lib/cli). S746 deletes the `|=`; S1640 makes the helper return 0 for any non-NULL row. Emitted C byte-identical between the two plants on all 9 prefilter.rxt patterns (only `((?:a(?*!q)|aq)(?:xy){0,4}q)` moves vs subject, identically: default nomatch on aqq/aqxyq/aaqq/aqxyxyq vs pcre2 match). Design §2.4 permitted "re-aimed onto the derived-erase helper beside S746", so this is RULED-permitted; but the row now guards nothing S746 does not, and its line-2 history text still describes "the PER-KIND ROW's ERASE column ... the TABLE the arm now reads". Recommend retire-with-reason (the design's other option) or note the duplication until U2 gives the helper its `lower` argument. Also: both rows' "6 of 53 cases fail" figures: by hand only 1 pattern / 4 cells of prefilter.rxt move (the `(?!q)` cells became ctx-nodes at T3).

### CHECK-7 CONFIRMED (design: untestable code at U1; effort n/a; blast: select_engine.c, ctxnode.c, nfa.c) — decision points landed with NO failable check (unplanted AND unreachable at U1)
Not one of these can be planted with a witness at SUBJECT, because no row admits a checker / end-mark node: (a) `analyses[]`' `attempt-look` row: `forces_attempt_look`, `attempt_look_walk`'s two facts (bot, checker_lb), `carries_checker_row`, and the `checker` argument of `earliest_dfa_excluding` (checker_lb is always false, so the row always answers ANY); (b) `look_reach`'s LOOK_REACH_NONE and LOOK_REACH_CWMAX arms; (c) `nfa_look`'s checker loud fail; (d) the `end-mark`/`product` rows themselves. The design places `attempt-look` in §3.10 (U2's row of the units table: "3.10 (seed-s..."), and §2.4 says U1 has "rows `ctx-node` and `lookaround` only". Checks consequence: these land with no row, no witness and no reach, and the U1 gate (byte identity) cannot see them by construction (graph_form.md §2.1's own rule: "a column with no reader at U1 could not fail U1's gate"). Suggest: land them with U2 (when a failable plant exists), or file the plant obligations on U2's binding list explicitly. (Scope judgment is the scope lens's; this is the check-adequacy side.)

### CHECK-8 SUSPECTED (coverage; small) — other new decision points with no sabotage row (each netted or self-detecting, not planted)
- `engine_answer_rows[]`' `stamp` fallback row (the VM_ONLY decision for EVERY non-look, non-splice node: backrefs, `(?>`, calls, \K) — no row anchors `{ "stamp", ear_always, pcrec_ast_engines }`; would be caught by registry engine-capability witnesses (64 VM_ONLY producers) if planted to `ear_any`, not confirmed by plant.
- `look_row_admits`' `!r->applies` exit: removing it calls NULL (loud); flipping it to `return true` makes `end-mark` (mask ANY, LOOK_BUILD_LOOK) admit every lookaround -> erased on the DFA, a silent answer move netted by the lookaround corpus. Unplanted.
- `look_reach`'s `if (!behind) return 0;` and LOOK_REACH_ONE arm (ctx-node raise; no row anchored the one-char raise at BASE either): netted by utfcheck's LB set (`(?<=a)b`, `(?=\b)b`), unplanted.
- axes_dump.c's `if (pcrec_look_rows[i].applies)` skip: no sabotage row has SAB_FILE axes_dump.c; removal passes NULL applies_desc to emit_pred_row. Whether any `--list-axes` pin sees it: not confirmed.
- `pcrec_bot_node` itself (internal.h, now 3 callers): S1157 plants only the nfa.c caller; the island's `start_anchor_visit` caller has no row (S3685 plants forces_island's outcome, not the predicate).

## PROBED-AND-HELD


Plant classification (REACH by hand on subject AND plant; detector cell by hand; all 20 plants built `make_rc=0`):

| row | REACH subject / plant | detector cell, plant vs subject | class |
|---|---|---|---|
| S126 | none (no SAB_REACH) | `a(?=b+c)|ab` abd: dfa 0 1 vs vm 0 2; lookahead.rxt 4+ cells move; registry tie 18 FAILs (36 failed) | SILENT-MOVE (detected) — CHECK-3 |
| S342 | 1 / 0 (MISS) | `-fno-ctx-node (?<=a|b)x` cx: vm->dfa, answer AGREE | SILENT route move only — CHECK-2 |
| S413 | REACH-LB2 / MISS | rx_VALID_LB `(?<=..)b` 2->0, `(?<=ab|c)x` 2->0, `(?<!abc)x` 3->0; `(?<=a)b` 1 held; deferred cell 3 held | SILENT-MOVE (utfcheck) |
| S746 | hybrid / hybrid | prefilter.rxt `((?:a(?*!q)|aq)(?:xy){0,4}q)` 4 cells default nomatch vs match | SILENT-MOVE — CHECK-6 |
| S1157 | none | `(?m)^b` on "a\nb": internal-error refusal vs match 2 3 | LOUD |
| S1638 | DECLINED / MISS | `a*(?=a(?!a))` aa/aaa: nomatch vs 0 1 / 0 2 | SILENT-MOVE |
| S1640 | hybrid / hybrid | identical bytes to S746 on all 9 prefilter.rxt patterns | SILENT-MOVE — CHECK-6 |
| S1668 / S1669 | REACH / MISS | `(?*a|b)(?C"x,once")c`, `(?<*a|b)…`: once-refusal gone, compile proceeds | SILENT-MOVE (callouts) |
| S1985 | none | W1 g1 0,2->1,2; W3 `(?<=(a|ab)(b|))x` abbx 3 4->nomatch; W3b 1,2->2,3 | SILENT-MOVE, matches figure |
| S1986 | none | W3b alone `(?<=a{1,2})a` aaa 1,2->2,3 | SILENT-MOVE, matches figure |
| S1987 | none | W10 `(?<=(a)|(aa))c` aac g1 1,2->-1, g2 -1->0,2 | SILENT-MOVE, matches figure |
| S3470 | none | litcompound depth 250 under `ulimit -s 432` (approximation of the 442,368-B budget thread): subject rc 0, plant rc 139; at 600K both 0. SAB_COUNT 11 = 11 `static PCREC_OWN_FRAME ` in subject nfa.c (base 10) | LOUD on budget |
| S3683 | PFA-DEFAULT / SEGV | every pattern rc 139 | LOUD — CHECK-1 |
| S3684 | SPLICE-DFA / MISS | `--no-captures (a)(?1)` dfa->vm, answers same | SILENT route move |
| S3685 | ISLAND-ANCHOR / MISS | rc 1 both, message becomes internal error | message move — CHECK-5 |
| S3686 | BUILT / SEGV | any A_LOOK rc 139; ctx-node lookbehinds unaffected | LOUD — CHECK-4 |
| S3687 | LB3 / MISS | `(?<=x(?&n))b(?<n>ab)` and `(?<=x(?1))b(ab)` LB 3->0; `(?<=..)b` held | SILENT-MOVE (utfcheck cell present: cases_10.46.tsv:920+) |
| S3688 | VM / MISS | `bar(?=baz)` barx: dfa match 0 3 vs nomatch; `a(?=b+c)|ab` abd moves; registry tie PASSES (correctly: separate from S126) | SILENT-MOVE |
| S3689 | none | registry_check (gcc'd per plant against its libpcrec.a): tie FAIL on `(?=...)`, 4 failed, 231 pass (subject 234 pass, 0 failed) | detected by tie only, as intended |

- S126 vs S3688 at U1: same answer footprint (only the `lookaround` row builds an A_LOOK), told apart by the registry tie (S126 fails it, S3688 passes it). Design-ruled (§2.4 "written at U1 beside the look-row plant"); held.
- S126 vs S3689: differ (S3689 moves no answer; tie only). Held.
- Anchors: `python3 -I scripts/m6read_check_sab_anchors.py` in the review tree: 1441 sabotages, 1503 anchor sites, "all anchors resolve"; 81 runner plants apply. §2.4's re-anchor list (S1668, S1669, S413, S1985-S1987, S128, S338, S339, S342, S746, S1640, S126, S1638, S3470, S170) all present and resolving; S128/S170/S338/S339 not prebuilt, so anchor-only (no hand cell).
- Each new row's witness is §2.4's, except S3687's utfcheck cell is the named form `(?<=x(?&n))b(?<n>ab)` rather than §2.4's `(?<=x(?1))b(ab)`; both read LB 3 at subject and 0 on the plant: held.
- Sizes: witness lengths 1-11 bytes (subjects), patterns up to the 2,511-byte litcompound nest; ~260 pcrec compiles + ~200 gcc.
CRITIC COMPLETE
