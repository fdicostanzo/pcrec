# Lane fliprev3 report: [FLIP-LOSSES] design rev 2.3 -> rev 2.4 (review r249)

STATE: done. Design text only (no build go). Branch lane/fliprev3, cut from lane/fliprev2 7f8cad18c.

## Summary

docs/design/dfa_engine/flipcand_design.md is now rev 2.4. It applies review r249's four ruled findings, each at
sentence level, marked `[r249 Fn]` / "rev 2.4" inline:
- F1: per instance, not per node.
- F2: per merged branch.
- F3: the `rep` restore override.
- F4: whole-tree alternation keys.

It also does three more things:
- It records the two rulings that r249's ruling section records: F7 (B)'s second override under `restore=zero`, and
  the placement listing spelling.
- It applies review r247's CHECKS-1 design sentence to unit 2c, together with the matching CHECKS-4 fact (the named
  `\G` constructor).
- It updates docs/summary/checkers_lookaround.md's design line to rev 2.4.

No fix needed a new mechanism:
- The lookbehind-descriptions fact keeps its columns. Its branch path still names NODES.
- LC's own IR walk resolves each path pair per copy. It already had to find p's copy.
- The same walk enumerates a merged position per branch. The IR never merged the branches; only the description did.

The arch note's site list does not change, so its addendum is untouched.

Witness runs, against libpcre2 10.46, with r249's kit repointed at main's build/pcrec:
- r249's witnesses: 5 rev 2.4 rows, 0 diffs each, and every rev 2.3 reading red. The F1 node-key reading has 1,157
  diffs. The F2 one-path reading has 130, and placing both paths has 221.
- All 17 REV 2.3 rows re-ran with 0 diffs, and their wrong readings are still red.

## Findings addressed

- r249 F1 (per COPY). All in flipcand_design.md, H1:
  * THE ALIGNMENTS defines an INSTANCE: a node in one copy of each enclosing repeat whose copies the alignment places.
    Width groups are chosen per instance. Example: `(?:(?<=ab)a?b){2}d`.
  * THE PLACEMENT RULE: branch choices are per alternation instance. A path pair is resolved against the instance in
    the lookbehind's own copy. Worked example: `(?:(?<=xa)b|(?<=b)[bc]){2}d`, LC (-1 {a,b}).
  * The copy bullet: each placed copy is its own instance. Where copies share one cursor, only the `rmin` mandatory
    copies are placed, each with its own choice.
  * THE BOUNDS counts per instance, with two counted examples.
  * OUTPUT: the key names a node, and LC resolves it per copy, so the fact has no copy column.
  * Unit 4.2 says the same.
  * Tests and sabotage: a T-LC24 answer-risk block; sabotage row `lc-branch-per-copy` [(b)1]; and `lc-width-per-node`
    [(b)2], because CP2 is a gap entry.
- r249 F2 (per MERGED BRANCH). In H1 "THE POSITIONS AN ENTRY STANDS FOR", a new bullet:
  * A merged position under a LOOKBEHIND-BEARING alternation stands for one position per merged branch, each with its
    own path. Each takes the merged set, which is a superset and therefore sound.
  * Under a lookbehind-free alternation it stays one position, so the cap does not grow for plain word alternations.
  * THE PLACEMENT RULE cross-refers to it. THE BOUNDS counts it.
  * It also adds a T-LC24 row and sabotage row `lc-merged-one-path` [(b)1].
- r249 F3 (`rep`). In H1 "HOW THE RUN WALK READS IT":
  * A third override bullet for restored `rep`, with witness `xy(?:a{0})*zw`.
  * A closing sentence: "UNDER EVERY RESTORED ARM T2 row 1's predicate is today's `runs.maxw == 0`". Under `empty`,
    row 1 is passed over.
  * Unit 2d's override list, the 2d gate's named witnesses and the units-table row now say three overrides and three
    witnesses.
  * TODAY values were re-run at main's build with `build/pcrec-harness --features all --harness=restore=<arm>
    --emit-facts --pattern 'xy(?:a{0})*zw'`. `req_whole_run` is `78797a77` under the default, `rep`, `zero`, `tie`,
    `alt` and `look`, and `7a77` under `empty`.
  * `xy(?:\b)*zw` under `zero` gives `78797a77`, as rev 2.3 said.
- r249 F4 (DOC). OUTPUT now says the alternation key is "NUMBERED OVER THE WHOLE TREE", with the reason (the F2e
  aliasing). THE WALKERS says LC's alternation numbering alone covers the whole tree.
- Rulings recorded, per r249's "Manager's ruling":
  * (i) in the `zero` override bullet and in unit 2d;
  * (ii) in THE LISTING VALUE.
- r247 CHECKS-1 (unit 2c's sentence), in "Small refactors" 2c:
  * `seedit-unanch-rows` is now DETECTED by its byte witness. The two `none` stamp rows `(?<=c|zca)a*` and
    `(?<=a|bc)d*` in tests/lookaround/run_product_emit.sh come from lane flipref2x.
  * The old "no answer or byte detector exists" was true for answers only.
  * Following CHECKS-4: `seedit-pre8-s1g` is DETECTED by `core` through `pcrec_dfa_seed_iter_g`, and the start_readers
    row text is `s0 +pcrec_dfa_seed_iter_g`.
  * The BUILT line names flipref2x b4313959e. The units list and the [2c] sabotage line follow.
- Not addressed: none.

## Witness runs

- Tools: r249's kit (`splice.py`, `lc.py`, `dr.py`, `cmpdrv.c`), copied to `$PCREC_TMPDIR/scratch/fliprev3/` with only
  the paths changed.
- Binaries: main's build/pcrec and build/pcrec-harness (built 14:48), copied to `scratch/fliprev3/bin/`. Their src is
  identical to 60558887e and to this branch's base (`git diff --stat 7f8cad18c 60558887e -- src cli lib memfn/src` is
  empty).
- Command: `python3 -I $PCREC_TMPDIR/scratch/fliprev3/tools/dr.py $PCREC_TMPDIR/scratch/fliprev3/tools/w24.py`. Log:
  `scratch/fliprev3/w24.log`.
- Size: 21 patterns, 86 builds and links, run serial under nice. It finished before 17:05.
- Pools: exhaustive to length 6-8, plus 3,000 random subjects up to length 40, at every start offset.
- Every unspliced control had 0 diffs.

| witness | LC (rev 2.4) | diffs | rev 2.3 reading (control red) | diffs, minimal subject |
|---|---|---|---|---|
| `(?:(?<=xa)b\|(?<=b)[bc]){2}d` dfa (r249 F1) | -1 {a,b} | 0 | one choice per node: -1 {b} | 1,157 "xabbd" |
| `((?<=xa)b\|(?<=b)[bc]){2}d` default | -1 {a,b} | 0 | -1 {b} | 1,157 "xabbd" |
| `(?:(?<=xa)b\|(?<=b)[bc]){1,2}d` dfa (held case) | -1 {b,c}, -2 {a,b} | 0 | sabotage -2 {b} | 3,780 "xabd" |
| `(?:(?<=ab)a?b){2}d` dfa (F1 width group under `{2}`) | -1/-2/-3 {a,b} | 0 | one width per node: {a},{b},{a} | 406 "ababbd" |
| `(?:(?<=xw)a\|(?<=yw)b)cd` dfa (r249 F2) | -1 {w}, -2 {x,y} | 0 | first branch's path: -2 {x} | 130 "ywbcd" |
| (same) | | | both paths placed: -2 empty | 221 "xwacd" |

r248's witnesses (the design's REV 2.3 table) were re-run in the same run. Each rule LC had 0 diffs:
- F1, F2a-F2h, F3, F4 (`-e utf8`), F12, F17 (per group, and per alternative), F11a, F11b, R4-11.

Each wrong reading was red:
- 650 (F1), 94,884 (F2a/b/c/f/g/h), 40,768 (F2d), 13,378 (F2e), 94,564 (F3), 917 (F4), 4,062 (F12), 20,290 (F17
  sabotage), 1,279 (F11a), 32,014 (F11b), 4,851 (R4-11).
- These counts differ from the REV 2.3 table because the pool seed differs (29 here, 23 there).

Totals: 22 rule rows at 0 diffs and 21 controls at 0 diffs. Controls for F1 and F2 (rev 2.3 readings) are red, as
required. The design's REV 2.4 table records all of this.

Other checks:
- `make -s test-plan-lint` PASS.
- `make -s test-spec-history` PASS.
- `scripts/summary_lint.py` rc=0. It reports one drift warning I did not cause: search_kit.md against
  memfn/docs/requests.md and [FLIP-LOSSES], verified be39d948b.

## STATE AT HANDOFF

- Commits on lane/fliprev3: the rev 2.4 design text, the summary line, this report and the history index line.
- Rulings file: empty at every checkpoint. Last R-n applied: none.
- Owed: none. Validation is complete.
- No src/cli/lib/memfn edits, and no box lock was taken. Scratch is at `$PCREC_TMPDIR/scratch/fliprev3/`.
- The design cites docs/dev/reviews/2026-12-18-r249-fliprev2-sound.md. That file is on main, not on this branch,
  because the branch was cut before it was filed. The cite resolves at merge.
- For the manager:
  * Unit 2d is unblocked by F3's fold (r249 recommendation 2).
  * r249's recommendation 3 (the conditional and branch-reset placement rows) is a REGISTER/plan line for the manager
    to file. Not done here.
