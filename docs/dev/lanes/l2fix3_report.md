# l2fix3 report (r144 XS fix-ups on lane/l2fix2)

## STATE AT HANDOFF
OWED: none
Base 1e48fd96c (lane/l2fix2). Rulings file l2fix3_rulings.md was empty throughout: no R-n applied beyond r144's Manager rulings. Code tip of the fixes: 54a126d2e (this report is the only later commit). No src behaviour change; two src comments reworded (src/facts/req.c rb_top_rg, src/facts/facts_derive.h ReqWalkParams.handoff).

## FINDINGS APPLIED
- FIXES-1: facts_listing.md 4.1.2 para 8 now says a LOOKBEHIND run too short to be listed keeps no landmark, with `q\w*(?=bar)` as the contrast (consumed `q` is the landmark).
- FIXES-2: the six D27 cells L2-073/182/186/192/194/195 re-judged in tests/lookaround/d27_l2/l2_promise.tsv (claim = the quoted sentence, EXPECTED = its run, verdict PASS; a RE-JUDGED comment line). l2_check: PASS=196 SPEC-SILENT=67 (was 190/73). Detection shown by temporary source mutations (reverted, tree clean): alternation guard joined as left branch's (req.c ~923) fails L2-182 (plus 082/083/092); repeat-body guard appended twice fails L2-192/194/195 (and the L2-001.. family); concatenation guard crossing a non-`all` neighbour (req.c 849) fails L2-073. NOT shown: L2-186 `(?:bar(?=baz))+` -- three mutations at the repeat arms (best/exact/split values) did not move it; the cell is exact on the sentence but its detection by mutation is unproven.
- FIXES-3: spec wording only: facts_listing para 8 and tuning 2.41 para 9 now say the gate is the route flag (handoff rows not denied), not a per-artifact fact; "the one reader that pays" dropped; the two src comments say the same. The speed measurement is a PLAN note (manager's).
- FIXES-4: tuning 2.35 para 1a: "...reads adaptive-dense where row 4 is reached (no earlier row applies: `x{1,5}bar(?=baz)` has prefilter handoff and reseed clamped)".
- GATE-1: S3716's SAB_REACH now reads `req_whole_run` = `none` for `z(?=abc)` under -fno-req-handoff. It prints on the clean tree (REACH is run on the clean tree, as the matrix requires) and does not hold on the plant, which lists `7a616263`; the mech row reads reach:ok(1/1), facts 1 fail/17 pass. Note: the brief's "prints on the plant, not on the unplanted compiler" is the inverse of how the matrix uses REACH; I implemented the discriminating form (clean prints, plant differs). I did not run the plant's REACH separately beyond the matrix's own check.

## GATES
- make strict: rc 0.
- mech (queue 240-l2fix3-mech, 54a126d2e): S3716 S3717 S3713 S3715 all DETECTED, unexpected 0, undetected 0, unreached 0.
- emit identity (240-l2fix3-ident, emit_sweep ref 1e48fd96c vs 54a126d2e): ident_check 0 unexplained; no emitted byte moved.
- make test (240-l2fix3-test): GREEN, 2700s (covers lookaround, facts, spec checks, codegen).

## CLOUD RUNS
See final message / ls-remote proof below.
Dispatched at de917655b (explicit sha), proven by `git ls-remote origin 'refs/heads/cloud/main/*/l2fix3*'`: cloud/main/test/l2fix3-test and cloud/main/mech/l2fix3-mech both at de917655b. Owner main; verdicts via queuewatch (not waited on).
