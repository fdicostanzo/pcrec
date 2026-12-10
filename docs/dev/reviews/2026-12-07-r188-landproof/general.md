# r188 landproof, lens general

## Findings

### general-1 (CONFIRMED by grep, maintenance, effort S, blast: one function) the assert's condition is a hand copy of two predicates the tree already computes
src/gen/emit_dfa.c:10670-10674 (SUBJECT) spells `dfa_needs_seed(fd) || s1u[UPC_PLAIN] != s0 || seed_rows > 1` and then loops `s1g[u] != s1u[u]`. emit_dfa.c:4517 `dfa_start_from_context(d)` is exactly the first three disjuncts (comment: "the one derivation the seed form and the seed table's dead-cell readers share"; its body already carries the same `pcrec_dfa_seed_rows(d) > 1` clause) and :4502 `dfa_needs_gseed(d)` is the loop. Sibling count: dfa_start_from_context has 4 readers (4531, 4592, 6845 + def), the new site is the 5th spelling of the same fact. The change added the 3rd disjunct to a hand list instead of calling the helper, so the next widening of "seeded" (as r164 R-6 did to dfa_start_from_context) will again miss this assert, the very defect class the row closes. General form: `bool seeded = dfa_start_from_context(fd) || dfa_needs_gseed(fd);` (identical truth table; both helpers are defined above :10669). Unlock (trigger: the next RECOVER row that asserts an unseeded premise, or the excursion product of start_landing.md 2.3): the premise "unseeded" becomes one named predicate `dfa_unseeded(d)` read by the assert and the L3 census.

### general-2 (CONFIRMED, doc, effort S) start_landing.md still states the refuted claim in three places next to the new paragraph
- 2.6 predicate block, row L3 (line ~551-555): "ASSERTED, not a conjunct: Λ.1 implies it (the census: 0 of the 2,225 Λ-OK compiles is seeded)". The new paragraph directly beneath (line 564-570) says the opposite ("L3 is therefore a CONJUNCT for that case"). The block (the thing a reader greps) is unchanged.
- 2.4 Lemma 1's proof (line 333-335): "Λ.1 implies F is unseeded" and "F holds only fresh threads, which is the start closure, which is state 0" are unqualified; the new paragraph is a postscript after the QED, so Lemma 1 as printed is a false theorem on its own terms. Needs "(on an unprimed machine)" in the Lemma statement.
- 8 (d) line 623-624 ("L3 asserted rather than tested: a pattern with an assertion-free start closure whose machine is nevertheless seeded") is the sabotage-list entry for exactly this and is not updated (a witness now exists: `[ab](?:c(?<=xac)|)`).
- the code comment (emit_dfa.c:10659-10662) keeps "(census: 0 of 2,225 Λ-OK compiles seeded)" and "implies an unseeded one"; the census predates the product lever (it cannot cover primed machines).

### general-3 (CONFIRMED, doc nit) wrong direction cross-reference
start_landing.md 2.6 new paragraph ends "Why the decline is load-bearing: §2.4 below, 'On a primed machine'". 2.4 is ABOVE 2.6 (headings: 2.4 line 275, 2.6 line 542). The quoted heading is bold text, not a heading, so it is also not a link target.

### general-4 (CONFIRMED, doc, imprecision) checkers.md landing witness row (line 1046) says the deleted site "answers 0,2" for both cells
On plant:S4412, `[ab](?:c(?<!xac)|)` on `zxacb` from 0 answers `1,3` (libpcre2 `2,3`); only the `xa` cell answers 0,2. The row's mechanism sentence ("lands on x, ... answers 0,2") is true of the first cell only. Same wording in the checkers.md 794 closed row ("answers 0,2 with the decline deleted", there scoped to `xa`: fine).

### general-5 (SUSPECTED, design, effort S, blast: `pinned` row) the sibling RECOVER assert did not get the primed read
`start_pinned_assert_routing` (emit_dfa.c:10636-10657) checks `s1u[UPC_PLAIN] != fs`, `s1g != s1u`, and seed liveness only under `dfa_needs_seed`; it never reads `pcrec_dfa_seed_rows`. `pinned` also has `DFACT_PRIMED` as its only decline fact (src/ir/dfa.c:4087), so it has the identical shape "decline = sole guard, assert blind to the start-index column" that the landing row had. Of the 2 RECOVER rows with an `_assert_` (pinned, landing; the other sites reading `decline_rows[]`: 11977 generic, lmwalk.c:412, known.c:275/296, emit_dfa.c:7553/14498) only landing now reads the column. Confirm: a pinned-reaching primed witness under the S4255 deletion (does the answer move or does P0/P3's assert fire?). S4255's red cell says the deletion is already caught as an answer, so this may be moot; the question for the owner is whether "assert reads the column" is the house rule for every RECOVER row (then a one-row table `{row, assert}` , trigger: next RECOVER row) or landing-only.

### general-6 (HELD note, maintenance) decline and assert read one fact
`pcrec_dfa_primed` is true iff some row past 0 differs, which implies `nprime > 1`, so `pcrec_dfa_seed_rows(fd) > 1` == `pcrec_dfa_primed(fd)` for a built machine; the assert is a second reader of the decline's own fact (as designed, "second guard", S4302 proves it fires). Not two mechanisms; the planted deletion of the decline is exactly what it exists to catch. Held.

## PROBED-AND-HELD
- sweep plant:S4412 `[ab](?:c(?<=xac)|)` and `[ab](?:c(?<!xac)|)`, alphabet abcxz, len<=6, every startpos: cells 131836 wrong 13242 for BOTH (doc's figure reproduced exactly). Minimum wrong witness length 2 (`xa` from 0).
- r175's five shapes (`a(?:c(?<=xac)|b*)`, `a(?:c(?<=xac)|)d*`, `a(?:cc?(?<=xac)|)`, `a(?:c(?<=xac)|b|)`, `a(?:c(?<!xac)|)d*`) on plant:S4412, alphabet abcdxz len<=6: 380,713 cells each, 0 wrong (answer-free claim holds). 
- `zxacb` from 0 of the `(?<!xac)` pattern: libpcre2 2,3 (doc's expected answer true); S4412 gives 1,3.
- cross-refs: `decline_rows[]` at src/ir/dfa.c:4084 with `landing` = DFACT_PRIMED (resolves); `primed` fact = pcrec_dfa_primed (resolves); start_landing.md 2.3 excursion condition exists (line 229/270); no surviving `DECLINE_REACH` use outside comments/lane reports/history; run_product_emit.sh cells 227-228 match checkers.md.
- compiles used: 7 (2 + 5 sweeps) + 1 run, far under 400.

## End

CRITIC COMPLETE
