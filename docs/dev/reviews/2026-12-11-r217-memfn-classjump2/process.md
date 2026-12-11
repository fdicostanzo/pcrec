# r217 memfn-classjump2: coordinator process record

## Timeline (2026-12-11, EST)
- 01:57 freeze (subject c5f7a1bdf, main e11c5f4ef); R/ copies; review worktree created, `nice make -j4 CC=gcc-16` (rc 0;
  two `targets-check: MISMATCH` lines in the build log, unrelated to the subject, build rc 0).
- 01:59 Mac suite lock taken (owner crit-memfn-classjump2). Evidence re-runs (oracle, oracle_x86, premise, jsplice full,
  decide, poshead): all GREEN, identical to records. jsplice finished ~02:27.
- Coordinator setup found HELD-1 (mutant count 28/23/5 vs doc 30/25/5), HELD-2 (decide.py FLOOR third term missing),
  HELD-3 (d128 zero oracle cases); all three later found by critics.
- ~02:04 five opus critics launched in one message, background, unnamed.
- Returns (all in the launch turn; files complete, CRITIC COMPLETE): L0JOB 7.5 min, MEAS 10 min, BYID 10.5 min, SPLICE-4
  15 min, SPLICE-J 22 min. No resends, no nudges, no stalls. Every final reply was "no report delivered" (expected:
  the files are the delivery).
- 02:27 URGENT L0 message to the launcher (team-lead) before the draft.
- 02:27 rulings re-diffed (no drift); inline verification (`.coord/verify/`); draft.

## Per lens
| lens | findings | verified inline | answer-level | overlaps |
|---|---|---|---|---|
| SPLICE-J | 3 (1 SUSPECTED) | SPLICEJ-1 (34/34 unparsed-helper) | 0 | SPLICE-4 on F19/F20 |
| SPLICE-4 | 8 | -1 (count), -5, -8 (crash re-run) | 0 | BYID on F27; SPLICE-J |
| MEAS | 13 | -1, -2 (26-40), -3 (c_s per cell), -6 (DFA), -12, -13 | decisions (F1) | L0JOB on F1/F2; BYID on F9 |
| L0JOB | 8 | -2, -3 (testing.md), -5 | decisions (F1) | MEAS |
| BYID | 11 + table | -5 (MF_COST shape), -6 (finder.c), -8 (neon_v.md) | 0 | MEAS, SPLICE-4 |

## Brief confusions / defects (mine)
- COMMON said D147 add. 8.1/8.2 and D204 add. 1 are in the frozen decisions.md copy; they are not (the subject branch's
  decisions.md lacks them; BYID found them at cc07c9479). The launcher listed them as in force; I did not grep the copy.
- First prompt-writing attempt used an unquoted heredoc and the shell ate backticks; rewritten with Write. No critic
  saw the broken files.
- The "splice lens now standing in the skill" was not in SKILL.md; I ran it from the launch brief's description.

## Blinding
No leak noticed. The lane report files were never opened. r216 was deliberately NOT denied (a re-check). The `.coord/`
dir was named in COMMON's denylist.

## Process observations
- Assigning ONE drill topic per lens worked: overlaps were the useful kind (independent routes to F1, F2, F19, F20),
  and no lens spent its budget on another's topic.
- Separating the L0 job into its own URGENT lens paid off. It returned first (7.5 min), with 8 findings and a
  rehearsal, so the launcher got the urgent list ~25 min after the launch.
- The coordinator's pre-brief evidence re-run found three findings before any critic. Re-reading a decide script's
  docstring against its code is cheap and should be routine.
- Splice lens: neither splicer found an answer loss, but both found that the battery's coverage claim was wrong (the
  parse limit at K 66). The value of the lens on a re-check was the COVERAGE census, not new answers.

## Proposed changes
1. pcrec-critic §4 lens table: add the SPLICE lens as a row (the launch brief says it is standing; the skill does not
   have it). Suggested text: "D | a design proved on a study harness and spliced into real artifacts | **splice** |
   Splice the design's text into the REAL emitted artifact at shapes the study cannot express (holes, wlo != 0, REST,
   K past the splicer's parse limits); census every decline/admit REASON line of the battery (a parser limit reading as
   a decline hides a K range); re-derive the population from the admission facts, not the battery's lists | opus".
   Motivation: r216 F1-F3, r217 F19/F20.
2. COMMON template (design mode): "Before stating that a ruling is in the frozen copy, grep it there"; a missing
   addendum is a FREEZE NOTE in COMMON, not a pointer. Motivation: this round's brief defect.
3. Measurement lens (both modes): "When a committed decide script carries rules in its docstring, diff the docstring,
   the design text and the code clause by clause; and drill every `next()` / min() / argmax in it with an outcome where
   the set is empty or tied." Motivation: F1, F2, F12, F13.
4. Check-adequacy lens: "a fix ruled answer-equivalent (a remembered bound, a complexity line) gets a non-answer
   detector (reads/steps) in the same revision, or the review says it is unguarded." Motivation: F21.

## Framework notes
- The coordinator pattern scaled to a 44-id re-check with five lenses at once. All critics delivered by file within 22
  minutes. The one-message early hand-back of an URGENT sub-result (the L0 list) fits the pattern well and should be
  named in §8: "urgent sub-results go to the launcher as soon as verified, before the draft".
- Inline verification (no verifier agent) was right here: every load-bearing claim was a quote, a grep or a one-call
  re-run (about 15 calls).
