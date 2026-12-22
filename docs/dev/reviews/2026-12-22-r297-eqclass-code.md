# r297: code review of the equal-classes fix (K203), 2026-12-22

SUBJECT f854d133c on lane/eqclass; BASE 034e2d718 (its parent on lane/altboundfix, since landed on main). One function family, `src/opt/altnf.c`, with
its sabotage rows, one resource cell and two .rxt blocks. Dispositions RULED by main (Rulings at the end).

**Verdict: do not land yet.** No wrong answer and no memory fault was found, and no corpus byte moves. But two sentences of the promise are false:
a pattern BASE compiles is now refused (F1), and K203's cost is still open for branches a fold makes equal (F2). Both have a small fix, built and tried here.

## Lenses as run
| lens | model | question | why |
|---|---|---|---|
| ident | opus | does any input change output, refusal or memory safety? plus the standing questions (siblings, general form, register) | an identity claim, a new arena |
| cost | opus | is what is uncharged bounded as the header says; what does it cost? | loops over sizes the user controls |
| checks | opus | can each new or re-anchored check fail for its stated reason? | 12 rows, one new cell |

Coordinator: corpus sweep, a dual build (interval comparison beside every pointer comparison), re-runs of every finding that changes code, and a candidate fix.
F1 came from ident (cost found the charge too, without the refusal); F2 from cost and, independently, the coordinator; F3 cost and ident; F4 to F8 checks; F9, F10 ident.

## Findings

### F1 (IDENT-1, COST-3) CONFIRMED, re-run. A pattern BASE compiles is now refused. FIX-NOW
Classes chosen to fall in one bucket of the record table make each lookup walk all of them, and that walk is charged (`anf_cls_of`), so the merge's work limit is
spent before the first branch is compared. Witness: 8,190 one-interval classes in one bucket, then `|a` 62,000 times (206 KB, `-e utf8`, default limits; generator
`bucket_gen.c`): BASE compiles in 0.10 s to 376 KB; SUBJECT is refused after 5.2 s, work 1,140,522, no comparison made. No 64-bit collision is needed, only an enumeration of about a second.
It breaks K203 ("The merge's charges did not move") and K198 ("with the DEFAULT limits, no pattern main compiles was found refused"). Built patterns only.
FIX, tried: replace the bucket table by a tree on the hash's bits (four children a record, two bits a level). A lookup is then at most 32 levels plus the records that
share all 64 bits; `anf_cls_grow`, `clscap` and `ncls` go. Witness: 0.09 s, BASE's bytes. A charge stays for true 64-bit collisions; `ANF_LOOKUP_FREE` moves above 32 and
the text of `PCREC_MAX_ALTNF_WORK` in src/core/limits.def, which lists every read charged, names it (today it omits lookups).

### F2 (COST-1, and the coordinator) CONFIRMED, re-run. Branches a fold makes equal are compared whole, at every position, in every sweep. FIX-NOW
Duplicates are dropped once, before the sweeps. In `qx|qy|q*|q[xy]` the fold of the first two makes the last a duplicate; `q*` refuses the move, so both stay, and
equal branches have a partner at ALL `w` positions, not at `log2 m`. Each comparison costs one unit (the refused reach) whatever `w` is, so the limit allows about 1,000,000 x `w` positions.
Two such pairs of 15,000 letters beside a cascade of 100, 62 KB, DEFAULT limits with `-e utf8`: 37 s of compile, 11.5 G positions and 8.4 s in EACH merge call; 7,500 letters 2.2 s a call,
30,000 letters 22 s (limit spent), 60,000 letters 42 s. BASE makes the same comparisons, about 5 times slower (39 s a call at 15,000): not a regression, but K203 is marked FIXED with "so the limit bounds it".
FIX, tried, one line in `anf_merge_pass` after `m->met = true`: `if (b[h].cl[p] == b[j].cl[p]) { into = h; break; }`, the header's own DUPLICATES rule (dead whatever lies between).
Same witness: 3.8 s of compile, 75,203 positions, 0.001 s a call. It removes a branch BASE keeps, so emitted C moves for such lists: 0 of the corpus; of 80 generated lists of this shape 67 move, and all
80 agree with libpcre2 10.46 on 341 subjects each. If the lane must stay byte-neutral, the alternative is to reopen K203 for this shape and correct the text.

### F3 (COST-1, COST-2, IDENT-1) CONFIRMED. The header and K203 state bounds that do not hold. FIX-NOW (doc, with F1 and F2)
"at most two per branch" is false: a branch that passes every blocker confirms once per head (k heads: k comparisons for each of 100 branches, k = 10, 20, 40). That is harmless, since the reach walk
charges more. A branch that SURVIVES a pass makes at most one refused comparison. Not said: a refused or accepted comparison does cost one unit, through `anf_reach`.
"2 log2 m" needs its premise "no two branches equal", which F2's fix restores except where other heads stand between.

### F4 (CHECKS-2, CHECKS-3) CONFIRMED, re-run. The `cube` cell passes the defect it exists for. FIX-NOW
Ceiling: `steps <= 3 * ivs`, and both are counted by the code under test. A plant that asks for the record at each comparison reads 64,063,127 steps against SUBJECT's 86,251, four times what S4934 reads, and passes at ratio 2.0.
Floor: `ivs` is filled as the list enters, so with the merge switched off (`-fno-altcls-merge`) the cell still passes, S4934 included.
FIX: compare `steps` with a number computed from the pattern, and trace the positions stepped over by comparisons: a floor on it shows the merge was reached, a ceiling on it is F2's witness.

### F5 (CHECKS-4, CHECKS-6) CONFIRMED by the critic. Nothing sees a lookup that degrades or loses its charge. FIX-NOW with F1
A table that never grows passes every cell the critic ran (stair 200 was not run) and refuses `cascade 28000`; dropping the lookup's charge is seen by nothing. With F1's tree the first plant is gone; F1's witness as a cell (it must compile, to BASE's branch count)
plus one sabotage row that makes the tree a chain covers both.

### F6 (CHECKS-1) CONFIRMED, re-run. The second collision block never tests a prefix. FIX-NOW (one line)
Under S4935 `[A]x|[B]y` is folded by the merge (MERGES 1, FACTORED 0), so it is red for the first block's reason. Ending the branches `xq` and `yr` gives MERGES 0, FACTORED 1, and two wrong answers against libpcre2; SUBJECT agrees with it.

### F7 (CHECKS-5) CONFIRMED by the critic, collision re-computed. If the class hash changes the two blocks stop colliding and stay green. FIX-NOW (small)
`altnf_hash_copy` greps for constants, so an added line passes it, and its message names three other words. Name the blocks in its message and it in their comment; better, count hash matches with unequal lists in the trace and require one.

### F8 (CHECKS-7) S4900's id, file name and the joinhash text still say "hashes". FIX-NOW (wording)

### F9 (IDENT-2) Private interning again. PLAN
src/ir/dfa.c `IdTab` calls itself the one interned-tuple table ("never a fourth hand-written table"). It could not serve here (static to that file, int tuples, charges the subset budget), so the choice stands; one plan row for a
shared class-set interner (altnf, `vm_wcls` in src/gen/emit_vm.c, the lowering), trigger: the next user.

### F10 (ident, in passing) Not this change. PLAN
Several hundred different large classes compile slowly on both trees: 500 of the form `[\p{L}<c>]`, VM, size limits lifted, 18.3 s BASE and 19.1 s SUBJECT; the critic's 1,000 take 48 s, over half in `pcrec_clskit_partition` by its profile. No K entry names that function: file one.
Also [K160-ALTNF-CUBIC] suspects a hash re-read that K198 removed and cites src/gen/altnf.c (now src/opt/altnf.c): correct the row. K160 is neither cured nor worsened.

## Probed and held
- Corpus: 6,271 pattern lines, all features, `-e utf8` and `-e byte --engine=vm`: BASE, SUBJECT and the dual build agree on every rc, byte and message.
- Limit spent at every point (ident): BASE's and SUBJECT's merge on one list, 96,500 paired runs with a read priced at one unit, 27,406 at the shipped price, 85,603 with 3-bit hashes and the lookup charge off: 0 differences in trees, counts or units. Every difference found comes through the lookup charge (F1).
- Lifetime: nothing that leaves the call points into the scope's arena; one exit after the open, longjmp unwound by the recovery frame; ASan with freed memory overwritten on 4 patterns, and 6 injected allocation failures: clean.
- Everyday cost: a dozen words x1.000, wide-class patterns x1.0002 to x1.0013 in instructions, peak memory level.
- Rows: all 12 plants go red on SUBJECT's witness for the reason in their header, but for S4935's second block (F6). Plants for a bad join, a bad window, a stale hash sum and an unclosed scope are all seen.
- Candidate with F1 and F2 together (`candidate_altnf.c`): corpus 0 movers in both arms; cascade 28,000, wcascade, clskey and dead keep BASE's bytes; `cube` prints SUBJECT's numbers. No suite, mech or ASan run was made on it.

## Freeze drift
- The branch moved during the round to aab8552df: two commits after the subject (an allocation re-pin and a structure-check waiver). `src/opt/altnf.c` is unchanged; the two commits are not reviewed. F1 changes what the call allocates, so that pin is re-taken after it.
- main moved from dff2472e4 to 62eb9066f: lane/altboundfix (this subject's base) and the tool fixes landed, S1881 re-aimed. decisions.md and the guide did not change; plan.md did, with no ruling this round relies on.

## Completeness
IDENT-1 F1; IDENT-2 F9; COST-1 F2; COST-2 F3; COST-3 F1; CHECKS-1 F6; CHECKS-2, -3 F4; CHECKS-4, -6 F5; CHECKS-5 F7; CHECKS-7 F8.
Re-run by the coordinator: F1, F2, F4, F6, F10's timing. Taken from the critic's record: F3's counts, F5, F7's plant, F8.

## Lessons for the guide
1. A new charge on an old budget can refuse what compiled before: attack the CHARGE as well as the cost it bounds.
2. A bound that says "of m different items" needs the step that keeps them different named; here it ran once and folds undid it.
3. A ratio check whose two sides are both counted by the code under test cannot see them rise together.

Critic texts and the scripts are in the sibling directory (`ident.md`, `cost.md`, `checks.md`, `candidate_altnf.c`, `bucket_gen.c`, `dup_gen.py`, `dup_oracle.py`).

## Rulings (main, 2026-12-22)

- **F1 to F8: FIX-NOW,** one fresh lane (eqclassfix) on lane/eqclass aab8552df; its branch REPLACES lane/eqclass.
- **F2: the fix is taken, not the reopening.** The header's own rule says such a branch is dead; the emitted C moves only for lists where a fold makes two branches equal, it gets smaller, and answers are checked against libpcre2. It is no interface change (D207).
- **F9: PLAN,** a ride-along register row (trigger: the next user of an interned class set). **F10: filed as K212;** the stale plan row went with K160's closing.
- The memory left in the fold is K211, after this lane.
- Process changes 1 to 3: accepted.
