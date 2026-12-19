# Review r249: flipcand design rev 2.3, sized soundness re-check (DESIGN mode, one critic), 2026-12-18

DRAFT by the r249 coordinator. Every disposition is PROPOSED; the manager rules them.

## Subject

- Design: docs/design/dfa_engine/flipcand_design.md rev 2.3 (PROPOSED), commit e8d5105b6 (branch lane/fliprev2;
  head 7f8cad18c adds only the lane report, a summary line and a history line). The last reviewed revision is rev 2.2
  (e1984d35f, r248). The critic got the rev 2.2 -> 2.3 diff as a file (936 lines).
- Scope, as r248's recommendation 2 asked: LC's P(e) and the new PLACEMENT text (with the fact's `unplaced:` reasons
  and branch paths), the folds of F1-F4 and F12, and unit 2d's restore-gate overrides (F7 (B) and its second
  override under `restore=zero`).
- Build tree: main 60558887e. src, cli, lib, memfn/src, tests and scripts are identical to r248's tree 2f218a41d, so
  r248's kit was reused with its paths repointed. A fresh review worktree was built once (~1 min). Sanity check: the
  F2a splice was red, and its control had 0 diffs.
- Rulings frozen at 60558887e (decisions.md, plan.md).
- FREEZE NOTE (rulings): two rulings in force have NO RECORD yet; the manager accepted them by message:
  * fliprev2's F7 (B) second override under `restore=zero`;
  * the placement spelling.
  R-a and R-b are recorded only in r248's freeze note and ruling section.
- FREEZE NOTE (evidence): the lane's REV 2.3 splice evidence (run11.py) lives in the denied scratch/fliprev2. The
  critic re-derived every row with r248's tools instead.
- FREEZE DRIFT at hand-back: none in scope. Main moved to 043ed4d9a (the filing of r247: review files and INDEX
  only). No change under src, cli, lib, memfn/src, tests, decisions.md, plan.md or docs/design/dfa_engine.
  lane/fliprev2 is unchanged.

## Overall verdict (PROPOSED)

NOT READY FOR UNIT 4: two answer-level text defects remain. UNIT 2d IS READY once one more line is added (F3 below).

- Rev 2.3 is sound on every witness r248 raised. Each r248 witness (F1, all six F2 shapes, F3, F4, F12, F17) gives
  0 diffs under the rev 2.3 rule, and each wrong reading goes red.
- About 30 new shapes also hold. They cover:
  * polarity at depth 2, including a NEGATIVE one-character lookbehind (it lowers to NOT_PREV and is correctly not
    listed);
  * lazy, possessive and DEFINE optionality;
  * nested alternation paths, atomic groups and nested lookarounds;
  * `\K`, UTF-8 widths of 1 to 4 bytes, and caseless bodies.
- The PLACEMENT RULE has one remaining hole, in two forms. Both are about what an "alternation" or a "position" is
  when the description's grain differs from the IR's:
  * F1: one branch choice per alternation NODE, where each repeat COPY chooses for itself;
  * F2: a description position that merges several branches has no single path.
  Each is a sentence-level fix plus a witness, not a new rule. Since the fix stays at sentence level, by r244's
  condition it does not need another round. The manager can check the fold directly, with the two witnesses as
  answer-risk tests.

## Lenses as run

| lens | model | one question | why chosen | wall time |
|---|---|---|---|---|
| sound | opus | Does rev 2.3's text, applied as written and spliced into the real rx.c, lose any true match against libpcre2? (a) LC and the fact's placement, drilling every property the walk's item carried implicitly; (b) unit 2d's restore-arm overrides against every arm in walk_arms.def | launcher: SIZED soundness re-check (r248 recommendation 2); skill's r248 lesson (replaced input: list and drill its implicit properties) | ~17 min |

The critic was launched at 16:38 and finished at 16:55: file complete, CRITIC COMPLETE, lanecheck DONE. It used 280
compiles of the 900 cap, plus about 110 listings. No timing was run, and everything finished well before the 19:50
box deadline.

## Findings (PROPOSED dispositions)

**F1 (SOUND-1): a branch choice per alternation NODE, where each repeat copy chooses independently.** CONFIRMED,
verified by the coordinator. Severity: answer.
- Text: THE PLACEMENT RULE, l.205-212: "An alignment fixes ONE branch of every alternation that encloses p or a listed
  lookbehind". The fact keys each alternation by its pre-order NODE index (l.396), so the copies of a repeated
  alternation share one key. Copy placement is at l.214-216, and THE BOUNDS counts per alternation (l.288).
- Witness: `(?:(?<=xa)b|(?<=b)[bc]){2}d` on "xabbd".
  * libpcre2 matches 2-5: copy 1 takes branch 1, copy 2 takes branch 2.
  * The default compile is the RUN `626264@0/fffeff`, K 0.
  * The node-key LC (-1 {b}) has 191 diffs in the coordinator's pool (exhaustive to 6 + 1,000 random) and 1,157 in
    the critic's.
  * The per-copy LC (-1 {a,b}) has 0 diffs. The control has 0 diffs.
- The same class has a second dimension, width groups per node: `(?:(?<=ab)a?b){2}d` on "ababbd" has 406 diffs under
  the critic's per-node reading.
- It also appears under a capture group. It does not appear when a one-copy alignment already frees the offset
  (`{1,2}`: held).
- PROPOSED FIX-NOW (text, S):
  * An alternation, and a bounded variable-width piece, under a repeat whose copies the alignment places has one
    choice PER COPY, counted per copy in THE BOUNDS.
  * Otherwise, a lookbehind under a lookbehind-bearing alternation inside a repeat of two or more copies is not placed.
  * The fact's branch path then needs the enclosing repeat's copy, or LC takes the copy from its own IR walk (which it
    already does for p).
  * Add the witness as answer-risk test and sabotage `lc-branch-per-copy`.

**F2 (SOUND-2): a position that merges several branches has no single "own path".** CONFIRMED, verified. Severity:
answer under either literal reading; the per-branch reading holds.
- Text: l.162-163 says p is a BYTE position of the DESCRIPTION, where same-width branches hull-merge (the F4 fold).
  l.207-209 says "p's own path fixes the alternations enclosing p". The F2e example (l.211) presumes a per-branch p,
  which the grain sentence does not give.
- Witness: `(?:(?<=xw)a|(?<=yw)b)cd` (RUN `[6162]6364@1`). Coordinator pool: 20,607 subjects, control 0 diffs.
  * "first branch's path", LC (-1 {w}, -2 {x}): 7 diffs, "ywbcd".
  * "both branches on the path", an EMPTY meet: 21 diffs, every match lost.
  * per merged branch, (-1 {w}, -2 {x,y}): 0 diffs.
- PROPOSED FIX-NOW (text, XS):
  * A description position that merges positions of different branches stands for one alignment per merged branch,
    each with that branch's path. Equivalently, the alternation is a branch CHOICE, counted in THE BOUNDS.
  * Two sibling sentences carry this.
  * Add the witness as an answer-risk test.

**F3 (SOUND-3): a third restore arm, `rep`, splits the rule's `A_REP` decision from `runs.maxw == 0`, and rev 2.3
names no override for it.** CONFIRMED today's value; the moved value is SUSPECTED. Severity: maintenance/test (a
mover on the restore lever; no default-compile answer).
- Under `restore=rep`, an `X{0}` body falls to the GAP row: `rb_rep_gap_val` (src/facts/req.c:1257) writes `none` of
  width 0.
- Today, `xy(?:a{0})*zw` under `restore=rep` gives `req_whole_run 78797a77` (coordinator re-ran it; row 1 joins). The
  rule's predicate would not fire there; the critic hand-derived `7a77`.
- The critic hand-applied the other arms:
  * `tie`, `alt` and `look` do not disagree;
  * under `empty` the cut disagrees, but row 1 is already passed over.
- Text: l.370-374 states the `maxw` predicate only under the `zero` bullet. The 2d gate scope (l.955-957, l.966-970)
  names two witnesses.
- PROPOSED FIX-NOW (text, XS):
  * Write "under EVERY restored arm, row 1's predicate is today's `runs.maxw == 0`".
  * Name `xy(?:a{0})*zw` under `restore=rep` (today `78797a77`) in the restore gate beside the other two.
  * Anchor as for the `zero` override.
- This is the only finding that touches unit 2d. With it folded, 2d is ready.

**F4 (critic NOTE): the alternation key's numbering must be global.** Not a finding. Severity: doc.
- l.396-397 says LC's IR walk computes the same pre-order index. THE WALKERS (l.441-443) calls LC's walk "the
  smallest (the pieces between an entry's positions and its context)". A local walk cannot number the tree's
  alternations globally, and a local numbering that aliases a lookbehind-bearing alternation to p's own would bring
  back the F2e loss.
- PROPOSED DOC: one clause at l.396, "numbered over the whole tree".

## PROBED-AND-HELD (summary; full list in review/sound.md)

- The critic listed eleven implicit properties of the walk's item (P1-P11) and drilled each one: polarity,
  optionality, branch path, copy identity, copy count, nesting, domain cut, start of subject, consumed extent and `\K`,
  atomic/possessive, byte grain.
- r248's witnesses under rev 2.3 (11 patterns): every rule LC had 0 diffs and every wrong reading was red, with diffs
  from 650 to 94,884.
- New shapes that held, each with its sabotage red:
  * depth-2 polarity: `(?!(?=(?<=ab)c))cd`, `(?!(?<=a))cd`, and `(?<!a)cd` (NOT_PREV, not listed; the wrong reading
    is red at offset 0);
  * optionality: lazy `??` and `{0,1}?`, DEFINE (lowered to `{0,0}`), quantified `(?<=ab)?`, possessive `?+`;
  * rmin >= 1: `+` and `{2}`;
  * alternations: different widths, three-way, two-deep nested paths, atomic;
  * nesting: lookahead-in-lookahead and lookahead-in-lookbehind-in-lookahead;
  * width-0 lookbehind groups `(?<=^|a)` at offset 0;
  * `\K`;
  * UTF-8 `.`, mixed 1/2/3-byte classes, caseless `(?i)ks` with U+212A/U+017F;
  * a gap inside a right-side lookahead (min- and max-width readings both red);
  * member entries, where the F1 class cannot recur.
- Pools: exhaustive to length 5-8 plus 3,000 random to length 40, every start offset, libpcre2 10.46. The minimum
  witness length reached is 5 or more in every pool. 41 controls, all at 0 diffs.
- Restore arms: both claimed TODAY values were verified (`[ab](?<=(?:a{0})*b)x` under `empty`: req_set 120 / none;
  `xy(?:\b)*zw` under `zero`: 78797a77).
- Not drilled, because pcrec refuses them at this tree: conditionals (including a lookbehind CONDITION), branch reset
  `(?|...)`, and the verbs. These need a placement line when their modules land, since a conditional is an
  alternation and a CONDITION has both polarities; see the lessons. Also not drilled, for lack of a spliceable PRE
  site: four shapes, listed in sound.md.

## By-id completeness

SOUND-1 -> F1, SOUND-2 -> F2, SOUND-3 -> F3, NOTE -> F4. Nothing dropped.

## Recommendation (PROPOSED)

1. A small fix lane (sonnet fits; text only) folds F1-F4 into rev 2.4. That means three sentence changes, one
   restore-gate witness and two answer-risk tests with their sabotage rows. The manager checks the fold against the
   witnesses. No further critic round is needed unless the fix goes beyond sentences, per r244's condition.
2. Unit 2d may build after F3's line is folded.
3. A REGISTER/plan line, built under D77: when the conditional or branch-reset modules land, THE PLACEMENT RULE gains
   their rows. A conditional's branches are an alternation. A lookbehind CONDITION is both polarities, so it stays
   unplaced. Trigger: the module's lowering lands.

## Lessons for the guide

- The r248 lesson ("list every property the replaced input encoded implicitly") worked. Its list needs one more
  standing property: INSTANCE vs NODE identity. A rule keyed on an IR node, such as one choice per alternation or
  one width per piece, is wrong wherever a repeat or a merged description position makes one node stand for several
  instances. The critic found both F1 and F2 from this single question. Proposed text for the soundness row: "...
  and for every rule keyed on a node (one choice, one width, one key), drill the node under an exact repeat and at a
  merged description position."
- When the subject's kit is reused and src is unchanged, a sized round costs about 20 minutes end to end.

## Manager's ruling (2026-12-18)

Every disposition RULED AS PROPOSED: FIX-NOW F1 (the placement rule's branch choice is per repeat COPY / instance, not per alternation node; a per-node width group under an exact repeat likewise), F2 (a merged same-width description position places per MERGED BRANCH, the reading that held 0 diffs), F3 (restore arm `rep`, witness `xy(?:a{0})*zw`, keeps `runs.maxw == 0` like `zero`; the one 2d item); DOC F4 (alternation keys numbered over the whole tree). FREEZE NOTE answered by recording here, as the manager's rulings of 2026-12-18 (after rev 2.3): (i) F7 (B)'s second override: under `--harness=restore=zero` the walk's row 1 keeps `runs.maxw == 0` (witness `xy(?:\b)*zw`), now joined by `rep` (F3); (ii) the placement spelling of the fact's listing (`L<k>@A<i>.<b>=...`, `unplaced:`, `!` = exact) as lane fliprev2 wrote it. Fix lane fliprev3 (sonnet; sentence-level) writes rev 2.4, plus r247's CHECKS-1 design sentence for unit 2c; the manager checks the fold against r249's witnesses (no further round if the fix stays sentence-level, per the coordinator). Process change (soundness: drill every node-keyed rule under an exact repeat and at a merged description position) ACCEPTED into the pcrec-critic skill.
