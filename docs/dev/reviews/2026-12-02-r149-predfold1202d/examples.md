# r149 predfold1202d — lens EXAMPLES

## Findings

### EXAMPLES-1 (CONFIRMED, doc, low effort, blast: core.md optional-general one bullet)
Subject core.md (fold.diff:104-107): "a second `&` operand or a `~` narrows the domain as a lookaround does, and each answers as the plain spelling `/(?:(?<h>[5-9]))?x/`". The domain half holds; the "answers as the plain spelling" half is true only where the operand narrows the GROUP'S OWN value. Repro (my own model examples/my.py, run2.py; operand applied to the stretch of each hit via an end callout in libpcre2): P=`(?<h>\d)?(?<k>\d)?x`, operand `(?:\d?[5-9])?x`, `(h ?: <5)`: domain of h = 0..9 (via `37x`: h=3,k=7), WHOLE `x` HOLDS, `37x` HOLDS, `7x` HOLDS, `3x` FAILS, SEARCHED `3x x` `x`@1, FIND-ALL `37x 3x x` [(0,3),(5,6),(7,8)]; the plain spelling `(?<h>[5-9])?(?<k>[5-9])?x` fails every one of them (domain 5-9, never). Expected by the sentence: same answers. Fix: qualify "where the operand constrains the group's own text" (or add the second-place line).

### EXAMPLES-2 (CONFIRMED, maintenance, low)
predfix148_model.py printed() cuts each printed line at " (`" (line 172), so the parenthetical program and the claims inside it (`h holds 5 to 9 in the final pattern`, `only 5 to 9 reach the read`, the operands, `<5`) are never compared with what the model ran. A document edit that changes `& /(?:[5-9])?x/` to another operand, or the `<5`, in any of the four new lines leaves DOMAIN148/COND148/TWODEPTH148 green (the answers are compared, the program is not). Plants s4/s7/s8 mutate the MODEL's domain input, not a document, so they prove the check can see a wrong model, not a wrong sentence.

### EXAMPLES-3 (SUSPECTED, design, doc-only)
The two-depths line is pinned as claimed: with the outer setting renamed `g`, domain of h at the read = 5-9, `3` FAILS, `3,7` FAILS, SEARCHED `3,7 4` FAILS, FIND-ALL [] (matches print). The union-of-every-group reading (domain {3,4,5,7}, read g when h unset) gives `3` HOLDS, SEARCHED `3`@0, FIND-ALL (0,1),(2,3): so the line separates the two readings on WHOLE `3` alone; SEARCHED/FIND-ALL add nothing the whole row doesn't. The pin rests on one-rule "does not survive the loop" (core.md:1127) which the line cites only by the parenthetical; the line itself says "only 5 to 9 reach the read", fine. No defect, noted for completeness.

## PROBED-AND-HELD


- Control (test=True) reproduces the bare pattern: `x`,`3x`,`7x` HOLD; SEARCHED (0,2); FIND-ALL (0,2),(3,5),(6,7). Plain spelling without `?:` differs as expected (`3x` fails).
- core.md four new lines recomputed with my own program (not the lane's lambda): domain from the subject sentence (final pattern: `&` operands as per-hit-stretch fullmatch in an end callout, `~` as non-fullmatch; `(h ?: S)` = present-in-S or absent with some domain value in S). "A second `&` operand" dom 5-9, all FAIL/[] ; "A `~` operand" dom 5-9, all FAIL/[]; "A narrowing written as a condition" dom 0-9: WHOLE x HOLDS,3x FAILS,7x FAILS, SEARCHED x@1, FIND-ALL (1,2),(4,5),(6,7); "A label at two depths" as above. All four match print in WHOLE, SEARCHED, FIND-ALL.
- library.md "The item form, `?:`": per-pass callout model, dom d {0,1,2,3,7}: WHOLE `7,7,` H, `7,,` H, `7,1,` F, `,` H; SEARCHED `,`@1; FIND-ALL (0,3),(4,6),(7,8),(9,13) = print. Control all-true differs on `7,1,` (so the test is live). With S met nowhere ("x") every answer FAILS (matches the new bullet).
- Per-hit vs per-program domain: a per-hit domain would make `x` FAIL in "A narrowing written as a condition" (stretch `x` sets nothing); the print has `x` HOLDS, so the lines pin the program-wide (definition's own) domain, consistent with binding-fixed.
- Loop `min>=2` (`(?:(?<h>\d),){2,}x`), complement `~/[^5-9]x/`, `~/(?:[^5-9])?x/`, dead branch `(?|(?<h>\d)x|(?<h>[a-z])y)` with operand `[5-9]x`: domains narrowed as lookaround would (5-9, or 5-7 on the small pool); no contradiction with the sentence (only the second-place sibling case, EXAMPLES-1). Dead branch contributes nothing, as claimed.
- Legality: `/re/ & /re/ & (h ?: S)`, `& ~/re/`, duplicate names (core.md:1118 "not an error"), `${(d ?: "7")}`, all legal in the documents' language; `?:` item form in a hole is defined in library.md bullet. Nothing decides domain-context.
- Plants (run from R/clone; model aborts at REVIEW148 for the blinding, after the sections that matter): s4 -> DOMAIN148 FAIL; s7 -> TWODEPTH148 FAIL; s8 -> PARKED148 FAIL ('dual on 0-9','dual on {}'). Each can fail on what it claims about the model; see EXAMPLES-2 for what they do not claim. SUCC148 fails in every run in this clone (blinding).
- MINIMUM WITNESS LENGTH reached: 5 (`7,7,x` loop min 2, alphabet 3567x, pool to 7); 4 on the 12-char alphabet for second-place cases (witness `37x` is 3); item form pool to 5 (witnesses `7,7,` 4).

CRITIC COMPLETE
