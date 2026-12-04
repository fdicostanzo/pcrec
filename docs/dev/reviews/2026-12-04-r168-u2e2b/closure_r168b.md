# Closure check r168b: U2e-2 REVISION 7 (lane/u2e2rev2), one critic (opus), 2026-12-04

Subject: docs/design/checkers.md on lane/u2e2rev2 (03f830971), the section "U2e-2: the emitter (REVISION 7)", diffed against REVISION 6 (lane/u2e2rev). Ruled fixes: docs/dev/reviews/2026-12-04-r168-u2e2b.md. Review worktree worktrees/crit-u2e2c at main f1fc76676 (src/cli/lib/tests as the revision's base). Lane reports not read.
Kit: COPIES only, under this dir: b1/ (the lane's pc_rev.c, rebuilt against the U1 tree u2e2rev/nodecline and the U1-FAULT tree crit-u2e2b/nodecline), a1/ (the lane's R10 prototype harness, run read-only), tree_g/ (a copy of the U1-FAULT tree plus a (g)(2) conjunct prototype, env G2_OFF disables it), pcre2_oracle built from the worktree's tests/fuzz/pcre2_oracle.c. Everything under nice -n 19 and timeout.

## Verdicts

| Q | item | verdict |
|---|---|---|
| 1 | A1 | CLOSED (one robustness NOTE, F3) |
| 2 | B1 | CLOSED (E-14 reproduced exactly) |
| 3 | B2 | CLOSED (composed plant reproduced; NOTE F5) |
| 3 | B3, B4, B5, B6, B7, B8, B10, N1 | CLOSED |
| 4 | B9 | PARTLY: oracle, subjects, floors CLOSED; the per-commit check has no REACH and no named runner (F1); the lever's deletion is a procedure, not a check (F2) |
| 5 | new faults | no default byte move found; no goto; two small findings (F1 the witness-cannot-go-red class, F4) and two NOTEs |

Overall: READY for a build go, with F1 and F2 as text fixes (small; no re-check needed, verifiable at landing).

## Q1 A1: the route census and the witness

Own census (worktree): `analyses[]` rows and masks: captures (VM), registry (VM), product-unemitted (VM), dfa_overflow (VM), island (`bot ? 0 : ENGM_DFA`, the only VM-excluding row; select_engine.c:466-476, verdict handled apart at :1548-1566). So the island is the only row whose AND with the deleted row's VM was empty. AGREES with E-13.
Lowering: the design's grep `pcrec_nfa_lower_(island|product|erase)` gives exactly E-13's lines. But "nothing else" is not true of the LOWERINGS: `pcrec_build_nfa(` has two more callers with a LITERAL NfaLower the named-constant grep cannot see: compile.c:480/485/489 (`revend_build_marked`, `{ em->tail, ..., NFA_LOOK_ERASE, false }`, the marked set: (g)(2)'s route) and dfamemo.c:305/313 (the checker body build, which refuses an erased body). Both are routes the design already handles ((g), `checker_build` in its erasure census), so NO answer hole; but the build lane's re-run grep inherits the blind spot. The collapsed rebuild (compile.c:3263/:3277) is VM-only (pflw rows: `wanted` = VM prefilter), held.
Witness reproduced: a1/harness (post-(f) + R10) `--harness=product --features all -e utf8 --ucp '(?<=ab)\bc'` -> refused "a lookaround hosted as a checker product beside a word boundary over the Unicode word set is not supported yet; restrict the word set with (?aW) (pattern offset 0)"; with A1_NOEXCL=1 (the plant) -> `RX_ENGINE "dfa"`, `RX_DFA_SCAN "char-step"`, artifact on `ab c` -> `match 3 4`, on `abc` -> nomatch; libpcre2 (own oracle, `(*UTF)(*UCP)`) on `ab c` from 0 and 3 -> nomatch. One declared row, one home (the island's exclusion list), lands as R10 before the emitter commits and (f): as ruled.

- **F3 (NOTE, robustness of a check the design asks the lane to re-run).** Replace (e2)'s second grep by the ONE builder's callers, `git grep -n 'pcrec_build_nfa(' -- src` (src/ir/CLAUDE.md: every NFA build takes its NfaLower through it), each caller routed; E-13's "nothing else" corrected to name compile.c:480 and dfamemo.c:305 as the two literal-NfaLower builds and the item that covers each.

## Q2 B1: reproduced

pc_rev.c (the lane's copy; diff vs today's product_check.c is exactly the arm, `rev_read`, `switched`, and `pcrec_scanedge_dfa(cx, rd, false, false)`), built -Werror with unit_cc.sh's flags against each tree:
- U1 tree, full list: 724 PASS 0 FAIL.
- U1-FAULT tree, full list: 721 PASS 3 FAIL: `(?<=foo)bar` reverse@from 1/3, `(?<!ab)b+` 2,446/76,013, `(?<=ab{3})b*` 5,969/31,613. `(?<=a\d{5})c+` (alphabet a1c): FAIL reverse@from 111/257 (`a11111c@2`: -1 vs 6); U1 tree 10/10 PASS.
- Today's check on the fault (PC_NORSE, no pass on rd): 724/724 green, and `(?<=a\d{5})c+` 10/10 green: today's product_check cannot see U1. CONFIRMED.
- Arm disabled on the U1 tree (PC_NOARM): red on correct machines: `(?<=ab{3})b*` 5,969/31,613; `(?<=ab)\d{4,8}c` 4 FAIL (reverse 1/1, reverse@from 2/2, find-all 1/22,145, facts); `(?<=ab)c+\d{4}` 4 FAIL; `(?<!ab)c+\d{4}` 4 FAIL (57/57); with the arm 10, 10, 13 PASS. The three chain-bearing members are green on the FAULT tree too (their chains' twins are STOP), so they test the ARM, while `(?<=a\d{5})c+` tests the conjunct: the case list separates the two plants. Read of the arm: the early-stop leaves S at the head and the switch reads the head's twin (the U1 mechanism); the span-exit takes scan_next; entry always has pos > floor. Held.

## Q3 B2-B8, B10

- **B2 CLOSED.** Composed plant reproduced on tree_g (U1-FAULT tree = (1) reduced to `resolves`, today's `DFACT_RESOLVES` rev-end row, dfa.c:3818, plus a prototype of the conjunct `xnfa.erased & ~nfa.erased` before the marked builds): `ab(?=cd)[cd\n]+$` / `abdd\n`: conjunct ON -> `rev-end`, `revend_dist` 0, nomatch (= libpcre2); conjunct OFF -> `rev-end`, `revend_dist` 4, `match 0 5` (red). `x(?=ab)[ab\n]+$` / `xba\n`: ON nomatch, OFF `match 0 4`. So the composed red is the CONJUNCT's, not (1)'s alone.
  - **F5 (NOTE).** The plant row should record this third arm ((1) reduced, conjunct present -> green on the witness), the fact that makes the composed red attributable to the conjunct; mech supports the two-site plant (`SAB_FILE2`, 72 rows use it).
- **B3 CLOSED.** `git grep 'pcrec_dfa_site_declines('` outside dfa.c: 8 calls (emit_dfa.c 4977 rev-end, 6987 window-reseed, 10118 pinned, 10173 landing, 11376 reseed, 13723 scan-head; known.c 275 cover-accept in `cc_unmarked`, 296 cover-entry in `cc_entry`) = the design's census (4 to the column, 4 literal, + landmark literal at the build gate = 9). Signature kept; restated start-readers rule falsifiable on the four named shapes; S3952's anchor is `start_pinned_applies`' literal (re-aimed as written); S3884-S3891 exist and anchor on dfa.c rows (re-anchored at R5).
- **B4 CLOSED.** product_check (U1 tree): `x*(?=ab)[ab]+` `primed 0001`, 13 PASS; `(?=ab)|a` `primed 0001 dist 1100`; `(?<=ab)c+` `primed 1110` (the forward floor member). Each floor names its member.
- **B5 CLOSED.** Own grep (the design's pattern) -> tuning.md:753, dfa.c:3532, select_engine.c (5 lines), ctxnode.c:186-187, run_core_tests.sh:412, start_readers.tsv:17, S3896 (5 lines): every hit routed in (f). run_core_tests' LEVER_WHY rows (10, four `product`) re-pinned as written. Small read for the lane: the new (e2) row EXPECTS A REFUSAL, which the existing loop reports as `bad` ("did not compile"); it needs its own arm.
- **B6, B7, B8(1)-(4), B10 CLOSED** as each finding asked (B6 type/accessor/plant; B7 re-aimed witnesses with edge/adist 300; B8 `accv` column + `emit_init` declaration with initial 1 (every forward form calls `emit_init`: `entry_set` is set only on rev-end's reverse forms, emit_dfa.c:14548/14611), `before == -1` spelled in both windows and the floor, `pcrec_tbl_type` confirmed `unsigned char`/`short`/`int` (tblpool.c:32-42), `cc_unmarked` confirmed C5; B10 rep 1/2/5 answer cells and trigger reworded). N1 items present (FIXIND-5's :341 now "NODE-keyed").

## Q4 B9

Oracle: §4's verdict re-specified to libpcre2, VM a second opinion: CLOSED. §4-only subject set (26-subject pins unmoved): CLOSED. Floors counted by `run_arm` on stamps: CLOSED. Per commit, 3a:
- **F1 (FIX, text; the "witness that cannot go red" class).** 3a's per-commit `.rxt` files assert answers only. Every 3a answer is also libpcre2's, and the VM answers it right: a run in which the levers do not reach the DFA (a lever dropped, K172's own class; `product-unemitted` not lifted; a flag misspelled in the runner) is GREEN on the VM, so "the commit's text is exercised the day it lands" is assumed, not checked, against standing question 2's own rule (REACH on the artifact, never assumed). Also no runner is named: `make test` runs `.rxt` with no RXTFLAGS and `build/pcrec` (which refuses `--harness=`), so the lane must add a section (precedent: tests/ucp/run_ctxnode_tests.sh, tests/endmark/run_b3_checks.sh invoke tests/harness/run.sh with RXTFLAGS). Fix: name the runner (which suite script, `PCREC=build/pcrec-harness`, the two `--harness=` flags) and make each 3a file unable to pass off the DFA: force the engine (an `--engine=dfa` the file or runner carries, which REFUSES while the row declines) and/or the runner reads the artifact's `RX_ENGINE "dfa"` plus the site's stamp (`reverse-pass` for (b)/(d)) per file, as gate item 3's floors already do in `run_arm`.
- **Parallel mechanism? HELD, with F2.** `product-emit` is one more `bit` row in (h)'s one declared table (one declaration, one reader, the `product-unemitted` row), answer-free, test-only, consistent with the owner's "a wrongness-risk change gets a test-only lever"; it is a temporary scaffold for a second ROW (`product` admits the lowering, `product-emit` lifts the engine decline), not a second spelling of `product`. Not a special case in the r164 R-7 sense.
- **Each commit gets an oracle-verified test:** yes in text (files named per site with libpcre2 answers, E-16's answers among them), modulo F1.
- **F2 (FIX, text; deletion is not checked).** At (f) the lever loses its only reader; nothing goes red if its `.def` row, field and argv spelling stay: the (h) structural check tests member <-> row, not row <-> reader; `-Wall` does not flag an unread struct field; "the same grep -> 0 lines" is a lane procedure. General form (catches it and every future dead lever): the structural check also asserts every `bit` row's ID is read by at least one `pcrec_harness_lever_on(` call outside cli/ (and every `value` row's field read outside the parser); red at (f) if `product-emit` survives the row.

## Q5 new faults

- Default bytes: R10's visit runs only on island patterns without a start anchor, finds no CHECKER-hosted node without the lever (the same per-node read `product-unemitted` makes, which never fires by default: run_core_tests' lever-off row), so mask/why/stamps are today's; `product-emit` is harness-only; the (g)(2) conjunct is identity-held by r168 and my prototype is lever-irrelevant. None found.
- Goto: none added (the design's emitted shapes use none; `revend_build_one` declines by `return false`).
- Second homes: **NOTE F6.** Between R10 and (f) the per-node test (`pcrec_look_row_of(cx, a)->dfa_host == LOOK_DFA_CHECKER`) is spelled in `product_seen` AND the island exclusion unless R10 extracts one helper both call; after (f) it is read by the island exclusion and `attempt-look`'s clause (b). Say R10 extracts ONE per-node predicate (e.g. "node is product-hosted") that all three call.
- **F4 (small).** K174's sampling-bound half is spelled for `dist_accepts` only; the same class hits `primed`: `product_check '(?<=a{300})c+' ac` (U1 tree) -> FAIL `facts: search: primed 1 (answers moved by the column: 0)`. B7's witnesses live in the answer gate (fine), but a lane that also adds them to product_check's case list goes red. Either keep them out of product_check (say so) or state K174's NOTE rule for every sampled fact.
- Hand lists: (e2)'s lowering grep (F3).

## PROBED-AND-HELD (counts)

E-14: 4 product_check variants x full list (724 cases each) + 4 added members x 4 variants, all exactly as cited. E-13: refusal, plant artifact, 2 subjects, libpcre2 2 starts. (g): 2 witnesses x conjunct on/off on a prototype tree. B4: 4 fact lines. Decline-site census 8/8; (f) grep 7 files; analyses[] 5 rows; NfaLower builders 6 callers.
