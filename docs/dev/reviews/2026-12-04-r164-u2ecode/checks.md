# checks findings — round u2ecode (r164)

## Findings

(started 2026-12-04: checks lens running plants S126, S3884..S3898)

### CHECKS-1 CONFIRMED -- a CK_UTF8 case aborted inside its own hook prints NOTHING and product_check exits 0
- Where: tests/core/product_check.c:1314 (`if (rc != 0 && ci->kind == CK_UTF8 && hook_ran) continue;   /* run_utf8's note */`).
- Defect: the CK_UTF8 compile ALWAYS returns rc != 0 (measured: every one of the 4 cases ends "internal error: lower_walk met a wide class ..." after run_utf8 returns, on the SUBJECT), so the `continue` is the normal path. But `hook_ran` is set BEFORE run_utf8 runs, so a `pcrec_ctx_fail` INSIDE run_utf8 (a refused checker build: exactly the failure S3893 names) takes the same `continue`: no PASS, no FAIL, no note, rc 0. The comment's "run_utf8's note" is not printed on that path.
- Repro: plant:S3893, `kit/pc.sh plant:S3893` -> rc 0, "676 passed, 0 failed", zero FAIL lines; 3 utf8-search@from PASS lines simply vanish. With a copy of product_check printing err.msg on that `continue` ($R/checks/pcu/): the three aborts are "internal error: pattern fact 'nullable' asked before its epoch (E1) was sealed".
- Only the suite's PASS-count pin (run_core_tests.sh PRODUCT_CHECK_PASS=679) turns it red. A future re-pin that "fixes the count" after an unrelated case change would lose the only signal, and a standalone product_check run reads green.
- Fix shape: distinguish "run_utf8 completed" from "hook entered" (a `utf8_done` flag set at run_utf8's end; `continue` only when it is set, else FAIL with err.msg). Effort: 3 lines. Severity: maintenance (check adequacy). Blast radius: the 4 CK_UTF8 cases and any future one.

### CHECKS-2 CONFIRMED -- S3893 is red only by a test-placement accident; the CK_UTF8 population holds no witness of the gate's defect
- Where: tests/mech/sabotages/S3893_checker_wrap_gated.sh; tests/core/product_check.c CK_UTF8 cases (lines ~301-307) and run_utf8's "every CK_UTF8 pattern is non-nullable" comment; src/ir/nfa.c pcrec_nfa_wrap_unanchored (COMPILE gate reads the HOST's `pcrec_startgate_needed`, i.e. host nullability).
- What reds S3893 today: the COMPILE gate's `pcrec_startgate_needed(cx)` reads `nullable` from inside the compose hook, before epoch E1 is sealed -> internal error (see CHECKS-1). That is an artifact of WHEN product_check's hook runs, not the named defect.
- Measured, with the S3893 plant's libpcrec.a and nfa.c's `pcrec_startgate_needed(cx)` replaced by its sealed answer ($R/checks/g/):
  - answered `false` (the real answer for all 4 cases: every host is non-nullable): 679 PASS, 0 FAIL -- S3893 goes SAME. On a non-nullable host the COMPILE gate builds no gate and the omission self-check passes (every lowered first byte of these bodies is a character start), so no answer moves.
  - answered `true` (a NULLABLE host): the 3 consumed-side cases refuse "internal error: a checker machine with a class axis" (x(?=éa), upcoming side, is unwrapped and passes).
- So the gate's real failure mode needs a NULLABLE host with a consumed-side checker under -e utf8 (minimum witness e.g. `(?<=éé)x?` or `x?(?<=éé)`); none of the 4 cases is one, by construction. If the hook ever runs after E1 (or the fact read is moved), S3893 goes SAME silently; and a reverted gate is in the real pipeline a LOUD refusal of nullable utf8 hosts (no CLI compile reaches it today: lever compiles build no checker -- measured, PCREC_DFA_BUILD_TRACE shows only search/reverse erased builds; S3893 plant vs subject CLI harness --harness=product -e utf8 on (?<=éé)x, (?<=éé)x?, (?<!éa)x+: byte-identical).
- Over valid UTF-8 the gated and ungated checker languages are equal for any body of whole characters; no answer witness of gated-vs-ungated exists in the 2005-subject x 4 pool (len 0..5 chars), and a nullable host is the only reachable difference (a refusal).
- Fix shape: add one nullable-host CK_UTF8 case (host wrap under its true gate, computed in the test, or the run_utf8 host wrapped with the anchor it needs), and re-aim S3893's SAB_REACH_POP at it. Severity: maintenance (check adequacy). Effort: small. Blast radius: the 3.1 gate's one check.

### CHECKS-3 CONFIRMED -- deleting a decline READER call is invisible to every check in the tree; only the table's row VALUES are checked
- Where: the reader calls in src/gen/emit_dfa.c (cand_select's `reseeds` clause, locate_rev_end_applies, pf_window_of, start_pinned_applies, start_landing_applies, dfa_seed_can_be_scan_head) and src/gen/known.c (cc_unmarked, cc_entry); the claim at docs/design/checkers.md "As built, U2e": "every site asks `pcrec_dfa_site_declines(d, SITE)`, never a fact by hand", and tests/core/CLAUDE.md's "the decline-row ... checks".
- Deletion plants built in $R/checks/del/ (one reader call removed, object swapped into a copy of the SUBJECT's libpcrec.a, harness + product_check relinked): `reseed` (cand_select clause), `revend` (locate_rev_end_applies), `cover` (known.c cc_entry) -> product_check rc 0, 679/51, ZERO output lines differ from the subject; lever section 2/2 PASS. All three SAME.
- Why: product_check's decline-row block calls `pcrec_dfa_site_declines` DIRECTLY (expectations hand-stated, independent of `decline_rows[]` -- good, and S3884..S3891 are each LOUD, 48 patterns / ~140 FAIL lines), so it checks the TABLE; no check runs an emitter site against a primed machine (default compiles build none; lever compiles decline to the VM through `product-unemitted`; checker builds happen only inside product_check). No grep/structural check counts the call sites either (grep over tests/ scripts/ tools/: only product_check.c and the sabotage rows name a site).
- So the "single source" half that is checked is "each row names the right fact"; the half that each SITE reads its row is unchecked and cannot be checked by an answer until U2e-2. Not an answer bug today (dark).
- Fix shape (cheap, now): a structural check that each `PcrecDeclineSite` enumerator is named by exactly one `pcrec_dfa_site_declines(` call outside dfa.c (grep in run_core_tests.sh or test-codegen), or record in the U2e-2 row that each site owes a deletion plant once the emitter reads a product machine, and word the As-built sentence as "declared", not as a checked property. Severity: maintenance (check adequacy) / doc. Effort: small. Blast radius: 8 sites, all dark until U2e-2.

### CHECKS-4 CONFIRMED -- ACCEPT-UNIFORM's check has no witness anywhere it looks, so it cannot go red on the defect it names; nothing records that
- Where: tests/core/product_check.c ACCEPT-UNIFORM block (`ok &= pcrec_dstate_accept_uniform(fm[i], ds) == uni`, `dist_only`), the INFO line; docs/design/checkers.md ACCEPT-UNIFORM row "DONE U2e"; src/opt/scanedge.c `class_invariant`/`acc_same`/`member_ok`, src/gen/emit_dfa.c `state_acc_varies`.
- The named defect is "compare `accept` alone". Its witness is a state whose views agree in `accept` and differ in `adist` or `edge`. Measured with an instrumented copy of product_check ($R/checks/au/, a probe over ALL SIX machines run_case builds: fd, fr, ad, ne, md2, rd -- the subject's check reads only fd and rd): over the whole case list, 325 machine reports, 23 machines with natoms > 1, 143 with a nonzero adist/edge, 16 with both -- and ZERO states where adist or edge varies across views at all (advar = edvar = 0 everywhere; witness = 0). 14 hand-built candidates aimed at the shape (`\ba(?=bc)|ab(?=c)`, `a(?=b\w)|ab\b`, `(?:a|\Bb)(?=cd)`, `ab(?=c)\b|a(?=bcd)`, ...) also gave 0. The subject's own INFO line prints 0 and nothing asserts it is > 0.
- So reverting `pcrec_dstate_accept_uniform` (or `acc_same`) to accept-only is SAME on every check (and it is `static inline` in internal.h, so product_check's own call would move with a header sabotage -- a control sharing its source, if a witness ever appears). No sabotage row was filed for it, which is honest, but checkers.md's "DONE U2e" says only "byte-identical on every checker-free build", not that the general form is UNWITNESSED.
- Fix shape: record "unwitnessed; first witness owed by U2e-2 (the first stage where an emitter reads a product machine)" on the ACCEPT-UNIFORM row and in the U2e-2 row, and make the INFO line a NOTE that U2e-2 must turn into a > 0 pin. Severity: doc / maintenance. Effort: two sentences. Blast radius: the ACCEPT-UNIFORM readers (2 sites + scanedge's member tests).

### CHECKS-5 CONFIRMED (nit) -- S3893's SAB_REACH_POP counts the enum line, so it stays REACHED with one CK_UTF8 case deleted
- Where: tests/mech/sabotages/S3893_checker_wrap_gated.sh `SAB_REACH_POP='tests/core/product_check.c|CK_UTF8 *}|4'`.
- `grep -cE 'CK_UTF8 *}' product_check.c` = 5 at SUBJECT: the 4 case rows AND the enum definition line (`CK_COUNT, CK_UTF8 }`). Floor 4 holds with any one case removed. Fix: `MIN 5`, or a regex that matches case rows only (`, CK_UTF8 },`). Severity: maintenance. Effort: one token.

## PROBED-AND-HELD

Plant classification (each plant's own prebuilt tree; outputs deleted before each compare; product_check = `kit/pc.sh plant:ID`, lever = a standalone copy of run_core_tests.sh's lever-row section, $R/checks/lever.sh, run against the plant's build/pcrec-harness; subject baseline: product_check rc 0 679/51, lever 2/2 PASS):

| row | product_check | lever section | verdict |
|---|---|---|---|
| S126 | SAME (679/51) | RED 5 FAIL (4 vm rows answer dfa; lever-off) | LOUD; also its DOC_FIGURE re-run: `a(?=b+c)\|ab` on `abd` plant `match 0 1`, subject `match 0 2`, libpcre2 `match 0 2` |
| S3884 reseed->resolves | RED rc 1, 48 FAIL cases (48 patterns name the site) | SAME | LOUD |
| S3885 window-reseed->dist | RED rc 1, 48 | SAME | LOUD |
| S3886 pinned->resolves | RED rc 1, 48 | SAME | LOUD |
| S3887 landing->resolves | RED rc 1, 48 | SAME | LOUD |
| S3888 scan-head->dist | RED rc 1, 48 | SAME | LOUD |
| S3889 rev-end->primed | RED rc 1, 48 | SAME | LOUD |
| S3890 cover-entry->resolves | RED rc 1, 48 | SAME | LOUD |
| S3891 cover-accept->primed | RED rc 1, 48 | SAME | LOUD |
| S3892 seedcol row 0 only | RED rc 1, 3 FAIL ((?:a\|ab)(?!ab), a(?!bc), (?<!ab)b(?!cb)) | SAME | LOUD (narrow: 3 witnesses, one shared message) |
| S3893 wrap gated | rc 0, 676 PASS: 3 lines vanish | SAME | LOUD only via the suite's PASS pin, and for an incidental reason (CHECKS-1, CHECKS-2) |
| S3894 admits unbounded | SAME | RED (x(?=a+) answers product) | LOUD |
| S3895 admission dropped | SAME | RED 4 FAIL | LOUD |
| S3896 DFA route open | SAME | RED 4 FAIL | LOUD |
| S3897 assert inverted | RED rc 1, 62 FAIL (internal error) | SAME | LOUD |
| S3898 lever ungated | SAME | RED (lever-off) | LOUD |

- SAB_REACH_POP: every row's FILE|EREGEX|MIN holds at SUBJECT (CK_PRODUCT 54 >= 40; CK_UTF8 5 >= 4, see CHECKS-5; each lever-row regex matches exactly 1 line). The decline rows' witness population (CK_PRODUCT) really reaches the planted table: 48 patterns red per row.
- Independence: the decline-row expectations are a HAND-STATED site->fact table (`want[]`, with a _Static_assert on PCREC_DSITE_N) evaluated against facts computed from the NFA checker lists (cons/upc) and the per-view adist accessor; it never reads `decline_rows[]`. The lever section's expectations (LEVER_WHY prefix, 10 hand-stated rows) are independent of the `analyses[]` WHY string and of the row's name. Held.
- Deletion plants ($R/checks/del/, SUBJECT libpcrec.a with one object swapped): `row` (the `product-unemitted` analyses[] row deleted) -> lever RED 4 FAIL: LOUD, the ONE-row claim is checked. `assert` (ADMISSION-COPY assert disabled) -> SAME everywhere; expected for an invariant assert (no check drives a node to N_CHK through a non-checker row; S3897's inversion is the reachable plant). `reseed`, `revend`, `cover` -> SAME everywhere (CHECKS-3).
- ONE admission home: S3894/S3895 (row answers wrong / admission dropped) both LOUD in the lever section; `checker_kind_ok` is the structural backstop only.
- UTF-8 gate pool: 4 CK_UTF8 cases x 2005 subjects (0..5 characters of `éxa`, every character boundary as start), min witness length 0 chars, max 5 chars (10 bytes); positives 132/948/420/64. Gated-vs-ungated: no answer difference exists over valid UTF-8 for whole-character bodies (both simulated sealed answers measured, CHECKS-2); the reachable difference is a refusal on a NULLABLE host.
- ACCEPT-UNIFORM: 0 witnesses over all 6 machines of every product_check case and 14 targeted patterns (CHECKS-4). product_check's own generated pools: exhaustive to maxlen (alphabet-dependent, up to 12) + 300 random longer subjects per case.
- Lever CLI reach: lever compiles build no checker (PCREC_DFA_BUILD_TRACE: search/reverse erased builds only), so S3893's plant is byte-identical to the subject on `(?<=éé)x`, `(?<=éé)x?`, `(?<!éa)x+` under `--harness=product -e utf8` (6 compiles).
- Runs used: about 100 (16 plants x 2, 5 deletion plants x 2, 6 full instrumented product_check runs, ~30 single-pattern product_check runs, ~12 CLI compiles).

## End

CRITIC COMPLETE
