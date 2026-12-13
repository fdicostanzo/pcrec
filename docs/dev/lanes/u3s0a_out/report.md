# u3s0a report: blinded (D27) prediction of the lookaround default flip's movers

Author: lane u3s0a (sonnet, D27 cell, 2026-12-13). Its Write of this file was refused by the subagent-write
hook; the author returned the text and the MANAGER wrote this file from it (sections Disclosure..Predictions
table from the lane's final output, the rest from its messages 1/3-3/3), verbatim apart from layout.
U3 step 0(a), [CHECKERS]: K35's INDEPENDENT side for the flip's sweep diff (manager ruling `step0a-missing`).

Counts are tuples of `tuples.tsv` (49,816 = 6,227 patterns x 2 bases x 4 flag sets), shown as byte | utf8 unless a section says blocks.

## Disclosure

- **Read, outside the cell:** only `docs/dev/lanes/BOILERPLATE.md`.
- **Read, inside the cell:**
  - `u3s0a_inputs/README.md` and `checkers_d27_extract.md` (whole).
  - `docs/spec/`: `tuning.md` (§2.32, §2.57, §2.5¶11, §2.41¶8a), `limits.md` (§3.3.4, §3.3.4a, a §8.4 row), `match_api.md` (§6.3.3 around lines 2085-2125, §3.1¶4, grep for NCAPS), `cli.md` (§1.9, §1.11, §1.13), and `pattern_language.md` by grep only.
  - Bundle data (`tuples`, `census`, `axes`, `witnesses`, `island`) only through my own scripts, `head`, `awk` and `grep`. I never opened `gen/*.py`.
- **Scratch written:** `/var/tmp/pcrec-pcrec/scratch/u3s0a/`, which holds inspection scripts only.
- **Never read:** `src/`, `tests/`, `cli/`, `lib/`, other worktrees, git history, `docs/design/checkers/checkers.md`.
- **Injected at spawn:**
  - The root `CLAUDE.md`, `~/.claude/CLAUDE.md` and the memory index.
  - `docs/CLAUDE.md`, `docs/dev/CLAUDE.md` and `docs/dev/lanes/CLAUDE.md`.
  - The git status and recent-commit titles.
  - None of it shaped a prediction. The root note on D26 (diagnostic wording is the wrong tier) is why I say "text changes" instead of inventing wording where the spec gives none.
- The compiler was not run at all (no `build/pcrec`, no `pcrec-harness`).

## Classifier

- **Parser:** `classify_u3.py` has its own PCRE parser, with real code-point intervals for classes and scoped `(*UCP)`/`(?aW)` handling.
  - Under utf8, `(?i)` on `k` or `s` counts as non-ASCII, because they fold to U+212A and U+017F.
  - `\h`, `\v`, `\D`, `\S`, `\W` and `\p` are non-ASCII sets.
- **Lookaround classes:** row 1 is a one-byte-character body, decided on the AST shape. Row 2 is a capture-, assertion-, cut- and reference-free body with every repeat bounded and no nested lookaround. `bad` means an inadmissible body, `amb` means the spec is silent.
- **Decision list:** first match per arm.
- **Today's columns:** used only as the "before" side of the diff.
- **Calibration against today's data forced three model choices:**
  - Row 1 is decided on the AST shape: `(?<=(?:ab){0}c)x` is `vm` today, so it becomes row 2 after the flip.
  - The `--engine=dfa` refusal names the earliest excluding node, and the captures advice comes only after the node scan.
  - A capture group's reason outranks any node in the default arm.

## Predictions

| class (what it predicts) | default | --engine=dfa | -fno-ctx-node | -fprefilter |
|---|---|---|---|---|
| M-VM2DFA (vm to dfa, sel becomes "selected") | 494 \| 534 | - | 832 \| 837 | 0 |
| E-REFUSAL-TO-ARTIFACT | - | 498 \| 538 | - | - |
| E-CAPTURE-ADVICE (text becomes the `--no-captures` advice) | - | 29 \| 29 | - | - |
| E-TEXT-MOVES-TO-OTHER-NODE | - | 10 \| 11 | - | - |
| C-DECLINE-LOWERBOUND (site A, stamp only) | 2 \| 2 | 2 \| 2, refusal unchanged | 2 \| 2 | 0 |
| C-DECLINE-ATTEMPT-EST | 0 | 0 | 1 \| 1 | 0 |
| I-ISLAND-P11 | 0 | 0 | 0 \| 1 | 0 |
| S-SHAPE-A-ATTEMPT-VM (no change) | 0 \| 1 | 0 \| 1 | 2 \| 2 | 0 |
| V-CAPTURE-UNCHANGED | 29 \| 29 | - | 53 \| 53 | 0 |
| V-OTHERCAUSE-UNCHANGED | 34 \| 34 | - | 114 \| 114 | 0 |
| U-DFA-UNCHANGED (product lookaround, already dfa today) | 1 \| 1 | - | 1 \| 1 | 0 |
| A-AMBIG-* (see Ambiguous) | 50 \| 51 (+3 \| +3) | 45 \| 45 | 110 \| 110 | 0 |

(1) Movers.
- Default movers with today's sel `declined-nullable-default`: 31 | 35. In the -fno-ctx-node arm: 76 | 76.
- The 40 utf8-only default movers are one-character bodies with a non-ASCII member, such as `(?<=.)x` and `(?<=[^a])x` (tuning.md §2.32¶2 sends these to row 2).
- -fno-ctx-node adds about 340 more, because the spec says any one-character body takes row 2 under that flag.
- One never-match pattern, `(?m)(?<=\n[ab])$[ab]+?`, is already dfa today, so it does not move.

(2) Site-A declines (stamp only).
- This is the lower-bound test of limits.md §3.3.4a¶1: the sum of (shortest match in bytes + 1) over hosted lookarounds exceeds 16,384.
- The engine stays `vm`; `RX_ENGINE_SEL` becomes `declined-lookaround-dfa`, and `RX_ENGINE_WHY` becomes `lookaround DFA: lower bound <lb> cells > budget 16384 at pattern offset 0`.
- Population: `(?<=a{65535})x` (lb 65,536) and `(?<=(?:a{1000}){65})x` (lb 65,001).
- Under `--engine=dfa` they stay refused with today's text.
- Four similar patterns are refused today by a limit and stay refused.

(3) ENG_ATTEMPT-declined.
- I read it as an attempt-time decline (the running cells count or another DFA limit), as opposed to site A's pre-check.
- Only `x(?!a)(?!b)...(?!q)` (17 lookaheads) qualifies, under -fno-ctx-node. It is `vm` "overflowed-dfa" in the default arm today, so I expect the product attempt to cross a limit and decline. Confidence is low.
- If the word means the attempt-form scan route instead, that is shape A (a start anchor beside a product lookbehind), and it changes nothing: default 0 | 1, -fno-ctx-node 2 | 2.

(4) Unicode-`\b` island text.
- island.tsv legs R10-a and R10-b-default change to the extract's P11 text: `a lookaround beside a word boundary over the Unicode word set is not supported yet; restrict the word set with (?aW) (pattern offset 0)`. Both are still refused.
- Leg R10-c, `a\bc`, is unchanged.
- In tuples.tsv the only tuple is `(*UCP)(?<=\$)\d+\b` under -fno-ctx-node, utf8. The default arm has none.

(5) Capture-bearing `--engine=dfa` refusals.
- 29 | 29 tuples change to `this pattern requires captures (on by default); pass --no-captures for a DFA-only artifact, or omit --engine=dfa (pattern offset N)`. Examples: `(?=ab)a(b)`, `((?<=abc)z)`, `((?!)z)`.
- 10 | 11 more move to the text of the next excluding node: `(?<=foo)(?>bar)`, `(?<=foo)\Kbar`, `(?<=ab)ab(\w)\1`.

(6) Refusal to artifact: 498 | 538 tuples go from refused to a `dfa` artifact stamped `forced`. These are capture-free, with every excluder a hosted lookaround. Example: `(?<=ab)c`.

(7) `-fprefilter`: 0 movers, matching the design's expectation of 0.

(8) `-fno-ctx-node`: the mover count is in the class table; the other classes are listed there too.

## Run_axes counts

- Island file under `-fno-ctx-node`: `refused=63`, unchanged, so the floor of 40 holds.
  - The single refusing block (line 1284, `(*UCP)(?<=\$)\d+\b`) is still refused, now with the P11 text.
  - If the `REFUSAL_PATTERN` in `run_axes.sh` does not match the new sentence, `refused_undoc` becomes 63. That is a documentation matter, not a count change.
  - No other island block has a lookaround, so none is added.
- Whole-corpus `--engine=dfa`: refused blocks fall from 4,040 (23 dfa->refused + 588 refused->refused + 3,429 vm->refused) to about 3,298; 742 blocks move to artifact, 53 are ambiguous (3,245 if all of those move).
  - Point estimate for cases: about 33,900 (41,507 x 3,298/4,040), scaled from the mean of 10.27 cases per refused block. If the 742 movers carry 0.5x to 2x the mean, the range is 26,300 to 37,700.
  - Block counts are firm; the case count is the weakest number in the report. The floor of 8,000 holds by 3x or more.

## Survivors

Witness blocks that stay on vm (today vm and predicted vm).

| row | blocks | today vm | survivors | with a lookaround | undecided | forced vm |
|---|---|---|---|---|---|---|
| S122 | 28 | 16 | 8 | 7 | 0 | 0 |
| S132 (same 28 blocks) | 28 | 16 | 8 | 7 | 0 | 0 |
| S127 | 23 | 10 | 10 | 10 | 0 | 0 |
| S131 | 10 | 6 | 5 | 5 | 1 | 0 |
| S140 | 9 | 5 | 5 | 4 | 0 | 0 |
| S123, S124, S125, S129, S130 (each) | 1,537 | 1,125 | 535 | 531 | 47 | 142 |

Every row keeps at least one survivor.
- S122/S132: `lookahead.rxt` lines 94 `(?=(?=a)a)ab`, 101 `(?=(?!x)a)ab` (nested), 107 `(?=a+b)aab` (unbounded), 116 `(?=(a+)b)a+b`, 129 `(?!(a+)b)a+b`, 136 `(?=(a|ab))a`, 149 `(?=(a|ab))\1$` (captures/backref), 260 `a\Kb` (no lookaround, `\K`).
- S127: `quantified.rxt` lines 60 `^(?:(?=(a)))*a$`, 103 `(?=a)*+a`, 115, 139, 266, 282, 299, 331, 357, 388 `((?=a)*)a`. Causes: captures and possessive repeats of lookaheads.
- S131: `nonatomic_ahead.rxt` lines 39 `(?*(a|ab))\1$`, 65 `(?*(a+)b)a+b`, 88 `(?*(a))a`, 120 `(?=(?*a)a)ab`, 129 `(?*(?=a)a)ab`. Line 137 `(?*ab)abc` is undecided (non-atomic spelling).
- S140: `prefilter.rxt` lines 39, 67, 93 (`((?:a(?!q)|aq)(?:xy){0,N}q)`, capture-wrapped), 112 `((?:a(?*!q)|aq)(?:xy){0,4}q)`, 130 `((?:a|aq)(?:xy){0,4}q)` (no lookaround; the capture keeps it vm).
- The five whole-directory rows: 535 survivors, mostly in `d27/matrix.rxt` (209), `d27/vlb2_match.rxt` (174), `d27_l3/l3d27_witnesses.rxt` (42), `d27/spellings.rxt` (19). Full per-pattern listing is in `survivors.txt`.

## Ambiguous

Spec silent; not resolved by running the compiler.

1. Non-atomic and alpha spellings (`(?*`, `(?<*`, `(*pla:`, `(*naplb:` ...) with a long, otherwise admissible body: 45 | 45 per arm, 96 | 96 under -fno-ctx-node. Extract P2 says they "behave alike" (alike each other, or alike `(?=`?); tuning.md §2.32 row 2 names no spelling. If they host like `(?=`, add them to the movers and to E-REFUSAL-TO-ARTIFACT.
2. A hosted lookaround beside a call or DEFINE: 2 | 3 (10 | 10 under -fno-ctx-node). Today `dfa` artifacts exist with groups reachable only through a call or under `{0}` (match_api.md §3.1¶4, cli.md §1.13¶1). Nothing says whether such a call inlines once the lookaround stops excluding.
3. Huge counts inside a `{0}` section of a hosted body: 3 | 3 (`(?<=(?:a{30000}){0}...x)y`). Extract §5 S1 says the section vanishes for length, not whether the NFA ceiling counts it first.
4. A hosted lookaround beside a possessive quantifier with today's sel `declined-nullable-default`: `(?=a)*+`, 1 | 1 under -fno-ctx-node. No stamp rule is stated.
5. A start anchor not at a branch start beside a product lookbehind: 0 tuples. "Routes to the attempt form" does not say which anchor positions count.
6. Capture-bearing patterns that never match: some are `dfa` today (`((?=a)z)`, `(ab)(?<=a)c`, `(a)\b(b)`). A capture-bearing pattern with a hosted lookaround could also ship `dfa` if it never matches. I classified all 29 | 29 as staying vm (53 | 53 under -fno-ctx-node).
7. Whether the decline stamp applies when another cause already forces vm: no tuple is exposed.
8. The -fno-ctx-node island text: I assume a row-1 body promoted by the axis counts as "product" for P11. One tuple depends on it.
9. Estimator risk: my only attempt-time decline is the 17-lookahead chain. A hosted pattern whose real cell count lies between my estimate and 16,384 is invisible to me.

## STATE AT HANDOFF

- Delivered in `docs/dev/lanes/u3s0a_out/`: `predictions.tsv` (49,816 rows: pattern_esc, base, flags, predicted_class, detail), `classify_u3.py`, `counts.txt` (every class x arm x base), `axes_counts.txt`, `survivors.txt`, `island_pred.txt`, and this report (written by the manager from the author's text).
- Nothing owed. Compiler not run (by rule). No lanecheck (the cell has no git).
- Last ruling applied: manager 2026-12-13 `step0a-missing`, as stated in the brief.
- Weakest numbers: the `--engine=dfa` corpus case count, the 45-pattern spelling class, the single attempt-time decline.
