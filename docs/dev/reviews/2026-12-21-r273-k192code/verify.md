# verify: k192code (coordinator, inline; no verifier agent: every claim was one kit call or a quoted line)
All calls: python3 -I kit/kit.py COORD ... V1/V2/V3 are coordinator plants on the SUBJECT.
- CHECKS-1 HOLDS. S4766 plant, block 2's pattern on 15 subjects rebuilt from the block's recipe: 167 cells, 0 diffs. Subject `tex z tex tex te1z.`: plant no match, libpcre2 [16,19); SUBJECT agrees with libpcre2.
- CHECKS-2 HOLDS, both halves. V1 (`bool out = false;`, the no-run arm removed): gate_growth.py 13 cells, 0 failed; `a.{0,3}q` under no-fd-pres-pick on "q "*k+"aq" goes 4208650/16805898/67166218 (SUBJECT 12298/24586/49162). V2 (only gate[0] re-asked): `x.{0,3}ab.{0,3}q[0-9]*7` under the same deny, prefix "x ", unit "ab q 7 ": 2.43 loads a byte against SUBJECT's 1.00. V2 was not run through gate_growth.py; no cell there has two gates.
- CHECKS-3 PARTLY. For set-rest members `held` is never true: the kit has already dropped every member the verified run holds (memfn/src/finder.c:936). Only the HEAD can reach the test undecided. V3 (print when held is true): 0 prints in 26 emits (12 patterns, default and deny, plus 2). Whether a head can ever be held is NOT settled.
- CHECKS-4, -8 HOLD (quoted lines; growth_S4766.txt rc 0). CHECKS-6 HOLDS (one md5 for SUBJECT, S460, S1108). CHECKS-5, -7 by reading only, not re-run.
- COMPLEX-1 HOLDS (3.00 against 8.00 loads a byte, under the deny). COMPLEX-2 HOLDS (168409248 on both trees, x3.99); it is K195, on main's list.
- GENFORM-1, -2 HOLD (emitted text). GENFORM-3 PARTLY: a held rest member cannot reach the gate list (finder.c:936); a held head beside an unheld member still could.
- SOUND-1 HOLDS under the deny: --engine=dfa refused at 1014678 bytes; auto goes dfa 971696 -> vm 81173 bytes. At default flags the same pattern is 970670 bytes on both trees.
- Merge: see review.md.
