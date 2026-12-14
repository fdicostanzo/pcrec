# u3cmp report: blinded prediction vs the flip's observed movers (U3 step 0(a), K35)

Lane u3cmp (sonnet). Branch lane/u3cmp = lane/u3flip tip e4117230d merged with u3s0a (4ae01bb8d).
Analysis only; nothing under src/, cli/, lib/ touched. Evidence scripts: `docs/dev/lanes/u3cmp_evidence/`
(`obs.py`, `cmp2.py`, `pop.py`, `wit.py`; their paths are this lane's scratch `$PCREC_TMPDIR/scratch/u3cmp/`).
Counts are `byte | utf8` unless stated. "pattern" = distinct pattern bytes; "tuple" = (pattern, base, flags).

## Populations

Common key: the bundle's tuple (pattern_esc, base, flags), 49,816 tuples = 6,227 patterns x 2 bases x 4 flag sets
(`u3s0a_inputs/tuples.tsv`; `awk -F'\t' 'NR>1' tuples.tsv | wc -l` = 49,816; `predictions.tsv` has the same 49,816 keys, 0 missing).

How the two sides were matched:
- **Predicted side:** `u3s0a_out/predictions.tsv`, already on the tuple key.
- **Observed side, method A (primary, per tuple):** I recompiled EVERY tuple with the flip's own binaries, same argv as the
  bundle (`-p rx --features all [-e utf8] [FLAG] -o - --pattern P`): `pcrec.4a` (the flip's step-4a binary, the one the sweeps M/MD/MU
  measured; `u3flip/bin/pcrec.4a`) and the sweep's base `u3flip/base/build/pcrec` (b95e667b9). Command: `python3 -I obs.py BIN OUT.tsv`.
  Base vs the bundle's "today" columns: 0 differences over 49,816 tuples (`cmp2.py`, first output line), so the bundle's "before"
  and the sweep's "before" are the same. Step 4c's sweep C (0 movers vs 4b, per the flip report) makes 4a's answers the tip's.
- **Observed side, method B (cross-check, per sweep row):** the flip's sweep mover lists (`$PCREC_TMPDIR/scratch/u3flip/movers_{M,MU,MD}.tsv`)
  mapped back to pattern bytes with `emit_sweep.enumerate_corpus` (as `classify_movers.py` does): `pop.py`.

| population fact | number | command |
|---|---|---|
| sweep corpus rows (pattern blocks) | 8,088, 0 from patterns files | `sweep_M.log` line "corpus: 8088 pattern rows (+0 from patterns files)" |
| sweep distinct patterns | 6,227 | `pop.py` |
| bundle distinct patterns | 6,227 | `pop.py` |
| in the sweep not in the bundle ("outside the bundle") | **0** | `pop.py` |
| in the bundle not in the sweep | 0 | `pop.py` |
| sweep M (byte default) c-default movers | 766 rows = 544 patterns, 0 outside the bundle | `pop.py` |
| sweep MU (utf8 default) | 812 rows = 584 patterns, 0 outside | `pop.py` |
| sweep MD (`--engine=dfa`) c-default asymmetric | 765 rows = 543 patterns, 0 outside | `pop.py` |
| sweep MD stderr movers | 799 rows = 574 patterns, 0 outside | `pop.py` |

So the populations are identical; the headline numbers differ in UNIT, not population. The flip report's 766 / 812 / 765 are blocks
(a pattern repeated in several `.rxt` files counts once per block); the prediction counts patterns. Block to pattern: 766 -> 544, 812 -> 584, 765 -> 543.
Method A and method B agree: per-tuple default-arm movers (vm/vm-stamp change) = 544 byte, 584 utf8 (463+31+45+3+2 and 496+35+45+3+3+2); `--engine=dfa` byte
refusal->artifact = 543 (498 + 45).

## Class comparison

Method A, prediction class (rows) against what happened (columns), per arm. "moved" = engine or ENGINE_SEL changed; "text" = refusal text changed.
Command: the table is `cmp2.py`'s `trans.txt` regrouped by predicted class (counts are tuples, `byte|utf8`).

Default arm:

| predicted class | predicted | observed as predicted | observed other | verdict |
|---|---|---|---|---|
| M-VM2DFA (vm -> dfa, selected) | 494\|534 | 494\|531 (463+31 byte; 496+35 utf8) | 0\|3 went vm -> vm `declined-lookaround-dfa` | 3 utf8 miss (V5) |
| C-DECLINE-LOWERBOUND | 2\|2 | 2\|2 | 0 | match |
| U-UNMOVED-VM / -DFA, V-CAPTURE, V-OTHERCAUSE, U-DFA, U-REFUSED, S-SHAPE-A | 2119+2919+29+34+1+579 \| 2138+2930+29+34+1+507+1 | all | 0 | match (no observed-only mover) |
| A-AMBIG-NONATOMIC-OR-ALPHA-SPELLING | 45\|45 | (undecided) | 45\|45 moved vm -> dfa | resolved (V1) |
| A-AMBIG-ZEROCOUNT-HUGE | 3\|3 | (undecided) | 3\|3 moved vm -> dfa | resolved (V2) |
| A-AMBIG-CALL-INLINE | 2\|3 | (undecided) | 2\|3 stay vm | resolved (V3) |

Default-arm mover total reconciliation (the headline gap): predicted M-VM2DFA 494|534 (31|35 of them declined-nullable-default) + 45|45 spellings +
3|3 zero-count = **542|582**; minus the 3 utf8 declines = **542|579**. The flip report's 511+31 = 542 byte and 544+35 = 579 utf8 are exactly that.
Site-A declines: predicted 2|2, observed 2|5 (the 3 extra utf8 are M-VM2DFA misses, V5). Per-stamp: `vm/declined-nullable-default -> dfa/selected` 31|35 = predicted 31|35 exactly.

`--engine=dfa` arm:

| predicted class | predicted | observed as predicted | observed other | verdict |
|---|---|---|---|---|
| E-REFUSAL-TO-ARTIFACT | 498\|538 | 498\|535 (refused -> dfa `forced`) | 0\|3 stay refused, old text (the V5 declines) | 3 utf8 miss (V5) |
| E-CAPTURE-ADVICE (text -> `--no-captures` advice) | 29\|29 | 29\|29 (all 58 texts are the advice sentence) | 0 | match |
| E-TEXT-MOVES-TO-OTHER-NODE | 10\|11 | 2\|2 text moved (to the capture advice, not to the predicted node) | 8\|9 refusal text UNCHANGED (still names the lookaround) | miss (V6, V7) |
| E-REFUSED-UNCHANGED, U-REFUSED, C-DECLINE-LOWERBOUND (refusal unchanged), S-SHAPE-A | 32+2710+2 \| 32+2657+2+1 | all | 0 | match |
| A-AMBIG-NONATOMIC | 45\|45 | (undecided) | 45\|45 refused -> dfa `forced` | resolved (V1) |
| U-UNMOVED-DFA | 2901\|2912 | all unchanged | 0 | match |

Flip report's "765 c-default asymmetric" = 543 patterns = 498 (predicted) + 45 (spellings, undecided). Predicted stderr movers: 543 artifacts + 29 advice + 2 text = 574 byte patterns; observed 574 (MD stderr, `pop.py`): exact.

`-fno-ctx-node` arm: M-VM2DFA predicted 832|837, observed 832|834 + 0|3 declined (V5); ambiguous spellings 96|96 moved (2|2 of them from declined-nullable-default);
zero-count 3|3 moved; call-inline 10|10 stay vm; C-DECLINE-LOWERBOUND 2|2 match; C-DECLINE-ATTEMPT-EST 1|1 observed dfa/selected (V8); S-SHAPE-A 2|2 unchanged; I-ISLAND-P11 0|1 observed text moved to the P11 sentence (matches). `-fprefilter`: 0 movers (4245+1982 byte, 4191+2036 utf8 tuples all unchanged), as predicted.

No refused/engine/stamp change and no WHY-text change occurred for any tuple outside the classes above (checked: for tuples whose engine and ENGINE_SEL did not move, RX_ENGINE_WHY text is identical base vs 4a, 0 differences, `cmp2.py`-adjacent check).

## Unpredicted movers

Observed movers whose predicted class was a non-moving class (U-*, V-*, P-*, E-REFUSED-UNCHANGED, S-SHAPE-A): **0** in every arm, both bases (49,816 tuples checked). The only observed movers outside the confident
classes are the ambiguous ones (V1-V4: 45|45 + 3|3 default moves) and the 3 utf8 declines (V5), 1|1 attempt-est (V8) and the 2|2 text moves (V6).

## Predicted but not moved

- **0|3 utf8 default M-VM2DFA, and 0|3 `-fno-ctx-node`, and 0|3 `--engine=dfa` E-REFUSAL-TO-ARTIFACT:** `(*UCP)(?<=\w)x`, `(?<!\p{L})x`, `(?<=\p{L})x` ship vm `declined-lookaround-dfa` (V5).
- **1|1 `-fno-ctx-node` C-DECLINE-ATTEMPT-EST:** `x(?!a)(?!b)...(?!q)` (17 lookaheads) went to dfa/selected instead of declining (V8).
- **8|9 `--engine=dfa` E-TEXT-MOVES-TO-OTHER-NODE:** refusal text did not move (V7). 2|2 moved to a different text than predicted (V6).
- Run_axes case counts: predicted `--engine=dfa` refused ~33,900 cases (26,300..37,700), observed 24,740 (V9).

## Ambiguous resolved

All 9 ambiguous classes of the report, with how the observed run resolved them (default arm unless noted):

| # | ambiguous class | result | resolved by |
|---|---|---|---|
| 1 | non-atomic and alpha spellings with an admissible body | MOVE like `(?=`: 45\|45 default, 96\|96 `-fno-ctx-node`, 45\|45 `--engine=dfa` (artifact `forced`) | V1 |
| 2 | hosted lookaround beside a call/DEFINE | STAY vm: 2\|3 default, 10\|10 `-fno-ctx-node`; WHY names `capture group at pattern offset N` (3) or the lookaround (the rest) | V3 |
| 3 | huge counts inside a `{0}` section | MOVE to dfa: 3\|3 (all arms) | V2 |
| 4 | possessive beside declined-nullable-default | `(?=a)*+` unchanged: vm, stamp `declined-nullable-default` stays (1\|1, `-fno-ctx-node`) | V4 |
| 5 | start anchor not at a branch start beside a product lookbehind | no tuple exposed; the two shape-A tuples seen (`\Ga*(?<=a)`, `^(?<=\x{e9})a\|b`) stay vm, stamps unchanged (as predicted for the confident class) | (no verdict needed) |
| 6 | capture-bearing never-match patterns | all 29\|29 (53\|53 `-fno-ctx-node`) stay vm, as classified | confirmed |
| 7 | decline stamp beside another cause | no tuple exposed | n/a |
| 8 | `-fno-ctx-node` island text | `(*UCP)(?<=\$)\d+\b` utf8: P11 sentence with offset 6 (`... (?aW) (pattern offset 6)`), the prediction's text | confirmed |
| 9 | estimator risk (attempt-time declines) | REALISED, in the other direction: 3 patterns the estimator passed decline (V5); the one it declined does not (V8) | V5, V8 |

## Verdict per mismatch

Counts per verdict: CLASSIFIER-MISS 4 groups (V5, V6, V8, V9), SPEC-SILENT 4 groups (V1-V4), SUSPECT-FLIP 1 group (V7). Spec cited by section, never by line.

**V1. SPEC-SILENT: non-atomic and alpha spellings (45|45 default, 96|96 `-fno-ctx-node`) MOVE.** Resolved: they host exactly as `(?=`. Examples observed to move:
`(*plb:(?:ab|cd))x`, `(?*abc)z`, `(?<*ab)z`, `(?*)z`; all 45 of the default arm, including the S131 block `nonatomic_ahead.rxt:137 (?*ab)abc`.
What the spec lacks: `tuning.md` §2.32¶1 row 1's action cell says "(and the non-atomic and alpha spellings)"; row 2's `applies` and action cells name no spelling, and extract P2 says only that they "behave alike".
Candidate spec hunk (§2.32¶1, row 2, action cell): append "(and the non-atomic and alpha spellings, as in row 1)".

**V2. SPEC-SILENT: zero-count huge sections (3|3, `(?<=(?:a{30000}){0}(?:b{30000}){0}(?:c{30000}){0}x)y`, `(?<=(?:a{30000}b{35535}){0}x)y`, `(?<=(?:a{30000}b{35536}){0}x)y`) MOVE to dfa/selected in every arm.**
The `{0}` section is not charged. What the spec lacks: `limits.md` §3.3.4a¶1 charges "the shortest match in bytes plus one" and says nothing about a `{0}` section's own NFA size.
Candidate hunk (§3.3.4a¶1): "a `{0}` section contributes nothing to the lower bound or the cells".

**V3. SPEC-SILENT: lookaround beside a call or DEFINE STAYS vm (2|3 default; 10|10 `-fno-ctx-node`).** Observed WHY: `capture group at pattern offset 5` for `^(?!)(?<g>a|ab)|^(?&g)c$` and `^(?!)(?<w>fo+)|^(?&w)-bar$`
(the group is reachable through the call, so it can be set, `match_api.md` §3.1¶4 and `cli.md` §1.13¶1 consistent), and `(\?=...) at pattern offset 7` for the recursive `^(?:(\((?=.)[^()]*(?1)?\))(x(?1)y)){0}(?2)$` (utf8 only).
Nothing says a call inlines once the lookaround stops excluding; the capture or recursion keeps it vm. Candidate hunk: one sentence in §2.32¶1 row 2 that a call or recursion in the pattern is another construct of the selection (no new rule).

**V4. SPEC-SILENT: `(?=a)*+` under `-fno-ctx-node` (1|1) is unchanged: vm, `declined-nullable-default`.** The stamp rule is unwritten; observed answer: the possessive loop's own decline stamp wins. Candidate hunk: none needed unless the owner wants it stated.

**V5. CLASSIFIER-MISS: 3 utf8 patterns the classifier moved to the DFA decline on the running-cells budget.** Patterns: `(*UCP)(?<=\w)x`, `(?<!\p{L})x`, `(?<=\p{L})x` (utf8, default and `-fno-ctx-node`; under `--engine=dfa` the refusal keeps today's text, as `tuning.md` §2.32¶1 row 2 says a declined compile "ships as under `-fno-long-lookaround-dfa`").
Repro (flip binary `pcrec.4a`): `pcrec.4a -p rx --features all -e utf8 -o - --pattern '(?<=\p{L})x'` -> `RX_ENGINE "vm"`, `RX_ENGINE_SEL "declined-lookaround-dfa"`, `RX_ENGINE_WHY "lookaround DFA: 16435 cells > budget 16384 at pattern offset 0"`;
`(*UCP)(?<=\w)x` gives 16416 cells; `(?<!\p{L})x` 16435. The spec decides it: `limits.md` §3.3.4a¶1's second bound (the cells the compile's machines intern while built) and §3.3.4a¶1's first bound (lower bound) are both stated; the classifier modelled only the first and one 17-lookahead guess of the second, and costed a Unicode letter class as cheap. The two lower-bound patterns the classifier did predict (65,536 and 65,001) match exactly. Not a spec gap, not a defect.

**V6. CLASSIFIER-MISS: 2|2 `--engine=dfa` refusals the classifier sent to "the call" text went to the capture advice.** Patterns `^(?!)(?<g>a|ab)|^(?&g)c$`, `^(?!)(?<w>fo+)|^(?&w)-bar$`.
The spec decides it: `cli.md` §1.13¶1: the refusal names a construct "only the VM runs" instead of the captures advice only where `--no-captures` "would not make it DFA-compilable". A non-recursive call is not VM-only: repro `pcrec.4a -p rx --features all --engine=dfa --no-captures -o out.c --pattern '^(?!)(?<g>a|ab)|^(?&g)c$'` exits 0 (no output text), while without `--no-captures` it prints
`pcrec: this pattern requires captures (on by default); pass --no-captures for a DFA-only artifact, or omit --engine=dfa (pattern offset 5)`. The classifier read every call as an excluder.

**V7. SUSPECT-FLIP (potential defect, pre-existing under the lever; flip is lever-identical): 8|9 `--engine=dfa` refusals still name the now-hosted lookaround instead of the construct that actually needs the VM.**
Patterns (byte | utf8 same plus the recursion one under utf8): `(?<=foo)\Kbar`, `(?<=ba)\Kab`, `(?<=foo)ba\Kr`, `(?<=foo)bar\K`, `(?<=x{1,2})(?:ab|a\Kd|ad)`, `(?<=foo)(?>bar)`, `(?<=ab)ab(\w)\1`, `(?<=ab)ab[a-z]*q(\w*)\1`, and utf8 only `^(?:(\((?=.)[^()]*(?1)?\))(x(?1)y)){0}(?2)$`.
Repro (`pcrec.4a`, built from the flip's 4a commit):

    $ pcrec.4a -p rx --features all --engine=dfa -o /dev/null --pattern '(?<=foo)\Kbar'
    pcrec: (?<=...) requires the VM engine, which --engine=dfa excludes (pattern offset 0)
    $ pcrec.4a -p rx --features all --engine=dfa -o /dev/null --pattern '\Kbar'
    pcrec: \K requires the VM engine, which --engine=dfa excludes (pattern offset 0)
    $ pcrec.4a -p rx --features all --engine=auto -o out.c --pattern '(?<=foo)\Kbar'   # RX_ENGINE "vm", RX_ENGINE_WHY "(\?<=...) at pattern offset 0"

The lookbehind is hosted after the flip (`(?<=ab)c` compiles `--engine=dfa`: 498|535 such patterns), so the sentence "(?<=...) requires the VM engine" is false for this pattern and `\K` (offset 8) is the real cause. The default-arm `RX_ENGINE_WHY` has the same fault: `(?:(?<=a)|b(?R))c` under `-fno-ctx-node` names `(\?<=...) at pattern offset 3`, not the `(?R)`.
Spec: `cli.md` §1.13¶1 ("the refusal names that construct", the VM-only one) and extract P5 ("the other reason is named in `RX_ENGINE_WHY`"). `tuning.md` §2.32¶1 row 2's phrase "naming the earliest DFA-excluding or product node" is written for the attempt-form shape and could be read as licensing it (that reading is the one that makes this SPEC-SILENT rather than a defect).
Pre-existing: the same output comes from the BASE `pcrec-harness --harness=product` (the lever) and from base pcrec without it, so the flip's identity sweep X (0 movers) is consistent. The flip makes it the default behaviour. Defect class: the naming scan reports product nodes as excluders; sibling-site count: 9 patterns here plus 2 call-bearing in V3. D26 caveat: the wording is not at issue, the NODE named is. Owner call.

**V8. CLASSIFIER-MISS: `x(?!a)(?!b)...(?!q)` (17 lookaheads, `-fno-ctx-node`) moves to dfa/selected, the classifier predicted an attempt-time decline.** Repro: `pcrec.4a -p rx --features all -fno-ctx-node -o - --pattern 'x(?!a)(?!b)(?!c)(?!d)(?!e)(?!f)(?!g)(?!h)(?!i)(?!j)(?!k)(?!l)(?!m)(?!n)(?!o)(?!p)(?!q)'` -> `RX_ENGINE "dfa"`, `RX_ENGINE_SEL "selected"`.
The author flagged it low confidence and gave the estimate (272 cells vs the 16,384 budget of `limits.md` §3.3.4a¶1); the budget decides it and the estimate was far below it. Today's `overflowed-dfa` stamp for the default arm is unchanged (U-UNMOVED-VM).

**V9. CLASSIFIER-MISS (estimator, not a spec question): run_axes `--engine=dfa` case count.** Blocks: today 4,040 refused (predicted 3,298; 3,252 if every ambiguous moved); observed 3,253 refused blocks and 787 refused->artifact (axes.tsv recompiled with `pcrec.4a`, `wit.py`; 4,048 stay dfa). Predicted 742 (+46 ambiguous) moved; observed 787: inside the predicted band, 8 blocks still refused beyond "all ambiguous move": the 3 V5 patterns' blocks and the rest of the ambiguous 53.
Cases: predicted ~33,900 (26,300..37,700), observed 24,740 documented refusals in the flip's 4c run (from 41,507): the moved blocks carry about 21 cases each against the 10.27 mean the prediction used, so the estimate band missed by about 1,500 below its low end. The floor (8,000 old; 12,370 new) is unaffected.
Island file `-fno-ctx-node`: predicted unchanged refused (63 cases, 1 block `tests/utf8/island_illformed.rxt:1284`); observed 1 refusing block of 21 (match, now with the P11 text). The flip report's 87 documented `-fno-ctx-node` refusals is from the 4c run whose scope (island file or whole corpus) the report does not state, so 63 vs 87 is NOT comparable; run `AXES="-fno-ctx-node" SKIP_ORACLE=1 bash tests/axes/run_axes.sh tests/utf8/island_illformed.rxt` on the tip to settle it (owed, needs the box).

### run_axes and survivor lists (brief item 4)

Survivors (witness blocks vm today and vm after), predicted vs observed (observed = each witness block recompiled with `pcrec.4a`, block's own `-i`/`-e utf8`; `wit.py`; mech kill verdicts NOT read: `100-main-u3flip-mechbind` was still running at 15:35):

| row | blocks | today vm | predicted survivors | observed survivors | pred-only | obs-only |
|---|---|---|---|---|---|---|
| S122 / S132 | 28 | 16 | 8 | 8 | 0 | 0 |
| S127 | 23 | 10 | 10 | 10 | 0 | 0 |
| S131 | 10 | 6 | 5 (+1 undecided) | 5 | 1 (`nonatomic_ahead.rxt:137` moved to dfa, V1) | 0 |
| S140 | 9 | 5 | 5 | 5 | 0 | 0 |
| S123 S124 S125 S129 S130 (same 1,537 blocks) | 1,537 | 1,125 | 535 (+47 undecided) | 535 | 47 (44 spellings + 3 zero-count, all moved to dfa) | 0 |

Every row keeps at least one survivor, as predicted; the five whole-directory rows are identical sets; no dfa witness block left the DFA (0 of 3,000+). Survivor lists: `u3s0a_out/survivors.txt`; the observed survivor sets are exactly the predicted definite ones.

## STATE AT HANDOFF

- Delivered: this report and `docs/dev/lanes/u3cmp_evidence/` (committed on lane/u3cmp). No edits outside docs/dev/lanes/u3cmp*. Nothing under src/cli/lib touched. No ids used.
- Rulings file `worktrees/u3cmp/docs/dev/lanes/u3cmp_rulings.md`: empty at every read (start, before the report); last ruling applied: none (brief rulings `step0a-missing`, `flip-build-go: go`, D206 + addenda 1-5 taken as given).
- Verdict totals: SPEC-SILENT 4 (V1-V4), CLASSIFIER-MISS 4 (V5, V6, V8, V9), SUSPECT-FLIP 1 (V7).
OWED: none of my own runs. Not done by me: (a) mechbind survivor verdicts (queue key `100-main-u3flip-mechbind`, running; read its `== mech run COMPLETE` trailer); (b) the island-file run_axes count on the tip (command in V9); (c) the box queue shows `100-main-u3flip-ctxnode` (route manifest 190 of 502 checks fail: `default dfa (want vm)`) and `100-main-u3flip-reach` (1 row S3405 reach MISSING) RED; not analysed here, they belong to the flip lane's owed list.
- Compiles run: 3 x 49,816 tuple compiles + 15,892 witness/axes compiles with flip binaries from `$PCREC_TMPDIR/scratch/u3flip/`, `nice 19`, 8 threads, no timing, no build in this worktree.
