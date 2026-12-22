# criticskill report: the critic skill cut down, round notes r266 to r274 folded in

## Summary

- `.claude/skills/pcrec-critic/SKILL.md` went from 97,475 to 21,640 bytes. The rest sits in seven files beside it, reached from a trigger table at the top of SKILL.md. `predicate_rounds.md` is unchanged.
- Rules outside SKILL.md carry ids (290, such as `SC-31`, `SIM-3`, `BR-9`), so briefs, drafts and process notes can cite one.
- Every proposed change and lesson of r266 and r268 to r274 is in as a general rule, the manager's `merge-base --is-ancestor` rule too (SKILL.md section 3.2).
- One paragraph with eight bullets was added to `docs/dev/guide/critics.md`; two sentences there were updated.
- Section numbers 1 to 9 keep their meaning, so no pointer elsewhere needed an edit.

## Files and sizes

| file | bytes | read when |
|---|---|---|
| SKILL.md | 21,640 | every round |
| briefs.md | 6,030 | every round, coordinator only |
| setup_code.md | 8,592 | code mode |
| setup_design.md | 4,136 | design mode |
| arch_mode.md | 8,206 | arch mode |
| lenses_design.md | 19,002 | the headings of picked lenses |
| lenses_code.md | 12,114 | the headings of picked lenses (code, and shared with design) |
| provenance.md | 26,683 | before changing or dropping a rule |

Pointers: `grep -rn 'pcrec-critic'` over .claude, docs, scripts, tests, memfn and CLAUDE.md. The live ones (pcrec-manager section 5 and its table, pcrec-architect, pcrec-predicate-manager section 4, guide/architecture.md, guide/critics.md, reviews/INDEX.md "filing step", meta/coordinator_framework.md) name the skill, a mode or the lens table; all still hold. Filed reviews and lane reports cite sections 2 to 9 as history; the numbers still exist, though much of what they cite in sections 3 to 5 now lives in the files above. They also cite old line numbers of SKILL.md, which were already stale; not edited.

## Rules dropped or in conflict

Dropped: no rule. One unit of the old text (a heading) has no new home. Two rules were REPLACED by accepted changes:
- A review worktree in code and design mode, and its exception in the launch prompt: now `git archive` exports with the denied files deleted (r266, r269). The `wtprune` step stays for a round that still made one. The guide's matching sentence was updated.
- "Never `scripts/entry`, it reads the live tree": the tool now has `--rev SHA`, so section 3.3 allows it with the freeze commit.

In conflict or doubtful, for the manager to rule:
1. **Who creates the findings file.** Old text: the critic creates it as its first action, and also: the coordinator always pre-creates it (design), with the reason given as "made unconditional". Kept by mode in BR-22. Suggest pre-creating in code mode too.
2. **A refused findings-file write.** One rule said SendMessage the coordinator, a later one said return it as final text. BR-26 asks for both.
3. **emit_sweep.py `--no-self-check`.** Accepted from r269, but the script's own help says it is NOT recommended. SC-10 states it as a time-limit measure for a background run.
4. **Denying a plan row.** BR-10's grep `^- \[TAG\]` misses nested rows (65 in plan.md today); AR-13 uses an indent-tolerant grep. Suggest the tolerant form in both.
5. **"Background" launches.** r271 and r274 report the Agent call blocking until every critic ended, so the monitoring steps and the 20-minute replacement rule cannot run in such a session. Both cases are described in sections 5.4 and 6.1.
6. **The line-cite hook.** The old text says both that the pre-commit hook rejects a spec line cite and that it missed two. Section 9.2 relies on the make targets.
7. **2 to 5 critics** against the sized one-critic round (section 2.8). Both kept.
8. **Two sentences were broken in the old text** (section 3's evidence re-run, and section 5's COMMON contents, pasted twice around other paragraphs). Rejoined as SD-10 and section 5.1.

Added by this lane, not proposed by a round: SC-2. `scripts/m6read_check_sab_anchors.py` asks git for the tree's files, so in an archive export it reported runner rows as NOT READ until `git init` and `git add -A` were run there. Without it the change to exports would have weakened that check.

## Checks run

- **Old rule to new home:** `docs/dev/lanes/criticskill_rules.tsv`, 582 rows. The splitter cuts the old text into sentences and long clauses and keeps all of them, with no "is it an instruction" filter, so headings and incident notes have rows too. 581 mapped, 1 dropped. Several rows with the same home were merged.
- **The checker can fail.** It exits 1 on a unit with no row, a rule-id cite nothing defines, a duplicate id, or a code token of the old text found in no new file. Three plants (a mapping removed, a bad cite, a token removed) each gave rc 1; the clean run gives 0 errors. 19 lost tokens were waived by hand, most of them old paths now written with `R`. The scripts are in the lane's scratch dir, not committed.
- **40 rules at random, seed 20261221,** read old against new: no rule missing; 2 had lost a useful detail (units 75 and 239), both restored.
- **40 more from the units over 200 characters, seed 7:** no rule missing; 4 had lost a detail (77, 215, 217, 262), all restored.
- The mapping was written by the same author as the new text, and the samples were read by that author too. 502 units were not re-read in a sample.
- `make -s test-plan-lint`, `test-doc-lint`, `test-spec-history`, `test-claudemd-size`: all rc 0.
- Not tested: a live round on the new files.

## STATE AT HANDOFF

- Branch lane/criticskill, committed; not pushed, not merged.
- No rulings file and no deliver file existed for this lane.
- For the landing: the lane index line in `docs/dev/history/claude_md/docs__dev__lanes.md` was not added, since the brief limits this lane's edits to the skill directory and critics.md. Suggested text: "`criticskill_report.md` + `criticskill_rules.tsv`: the pcrec-critic skill split into a 22 KB SKILL.md and seven files read by trigger; r266 to r274 process changes folded in."
- OWED: none
