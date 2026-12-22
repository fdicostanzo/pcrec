# looklocarch3: text pass on the kit-choice note (rev 3, from review r271)

## Summary

docs/design/memfn/look_locate_arch.md is at rev 3, with F1 to F9 of review r271 carried and rulings R-1 to R-4 applied.
No redesign, no new unit, no owner question decided, STATUS still DRAFT. The directory's CLAUDE.md line says rev 3.
`src`, `cli`, `lib`, `memfn/src` and `scripts/anchor_map.py` in this worktree do not differ from the note's TREE
(`git diff --stat 2e72a94bc HEAD -- ...` is empty), so code reads here are reads of TREE. No build and no corpus sweep.

## Findings by id

| id | what was done | how checked |
|---|---|---|
| F1 | order rewritten (unit 4, K192's fix, RM, then table and span unit); hazard section gains the table's growth rows and the utf8 shape counts; finding 5, requirement to the design and decision 10 cover the table | growth rows RE-RUN (`grow.c`, existing T and k192 binaries from the r271 scratch, the 30% table): 11.8/21.3/40.4 M, 660/2,606/10,363 M, k192fix 15.1/28.0/53.7 M; the review's figures differ by about 2 M in the small rows (another driver). Corpus shape counts 4 and 8 NOT re-run (sweep), cited to r271 |
| F2 | general form names the contained case as a D186 choice with its losing regime; open questions: none before the design, one with it; goals line names the exception | read: D186 item 2; 128 = 139 - 11 from the note's census; the `qz` figures are the note's own, not re-run |
| F3 | the carried judgement is `rb_top_landmark_free`'s answer for BACK's candidate, before AHEAD is judged | read: `rb_top_landmark_free`, `rb_top` (src/facts/req.c). The 3-pattern count is not in the note |
| F4 | `pf_emit_handoff`'s hand test added to site S4; part (3) moved from RM to the span unit (R-3); register rows 2 and 30, the seam row, RM's deletions and binding rows follow | re-run: `git grep` for the hand test at TREE (1 hit) |
| F5 | constraint 6 of question 6 | read: facts.def (epoch 2, owner req.c), `pf_derive_req_walk`, `fd_hook`, `pcrec_never_matches` |
| F6 | `rb_top_back_displaces` moved to RM's deletions; S3481-S3483 re-aimed at AHEAD; appendix row corrected | read: both `displaces` functions; the sabotage rows' anchors and headers |
| F7 | the span half's own public deny (R-4), in question 4, decision 7 and decision 11 | re-run: `(?<=qz)ef\d`, T and wide binaries, five settings; 102 is reachable on the wide build under none |
| F8 | the switch rests on D195 and the plan row's note; the owner's sentence is quoted whole and said to be about the pattern-driven raise; the second miss's stop count is marked owed; the requirements row is corrected the same way | read: `scripts/entry UTF8-RATE -l 2` |
| F9 | "all re-entering either way" replaced; the default gives up that gain; constraint 5 closed; `scripts/anchor_map.py` cited | re-run: `(?<=foobar)\d*x` (today `memchr`, wide `handoff`, both encodings); `anchor_map.py` over the nine functions: 22 rows, S3382 among them; read compound.c and compile.c's per-attempt `Job`. The 8 / 4 / 8 counts NOT re-run (sweep), cited to r271 |

Nothing was found wrong at TREE, so no finding was left out.

## Checks run

- `make -s test-plan-lint`: "PASS: plan.md lints clean", selftest 45 plants 0 failures, checks passed 2, failed 0.
- `make -s test-spec-history`: checks passed 11, failed 0.
- `make -s test-doc-lint`: "summary_lint: DONE rc=0", checks passed 20, failed 0, "doc_census: DONE rc=0".
- `make -s test-claudemd-size`: "504 CLAUDE.md file(s) within limits", checks passed 29, with the standing warning of
  157 guides not in D209 shape.

## Open points

- Two counts rest on r271, not on this pass: the re-entering split of the 11 patterns (8 / 4 / 8) and the utf8 shape
  counts with the table (4, and 8 with the wide run). Re-running them is a corpus sweep.
- A third test of the same fact sits at the hybrid prefilter's kept site in `emit_unanchored` (src/gen/emit_dfa.c; an internal error on
  `pcrec_bound_negative(req_handoff_k(cx))`, the never-primed case). F4 does not name it and it is not in the note;
  the span unit's design should decide whether it folds too.
- The span unit's list says the 3 sabotage rows in `pf_handoff_applies` are "checked against the moved predicate";
  that sentence follows from moving part (3) and is this lane's wording, not the review's.
- The commit trailer names Claude Sonnet 5.6, the model that did this lane, not the Opus 5.6 line in the brief.

## STATE AT HANDOFF

Done. Last ruling applied: R-4. Committed on lane/looklocarch3, not pushed, not merged.

OWED: none
