# r327 widearch2: architecture re-check of docs/design/wide_class_arch.md rev 2 ([WIDE-CLASS-STEP], D227)

STATUS: RULED (main, 2026-12-23); rulings at the end.
Subject: rev 2 at 5aac4f500b34472d85c00d0ab24cc70f30987f6f (lane/widearch); its tree T = e7f76c7d2b6604e08e92d5bc28e5753b354b1945. Previous round: r325.
Freeze: main 14bf1213e, origin/main 9846f44e6. FREEZE DRIFT: main moved to 785957599 during the round (reviews and skill files only); since T nothing in src, cli, lib, decisions.md, plan.md, docs/design or docs/spec; the lane's rulings file is unchanged.
Critic texts and the verification: the directory beside this file.

## Outcome

**READY WITH LISTED TEXT FIXES.** All three critics say so independently, and I agree. RM-1 and RM-2 are right, and right at the new place. The form table, its row order and the two keys stand. Eight fixes (X1 to X8) are needed before STATUS: ACCEPTED: X1 to X5 because a build that follows the note as written fails or breaks a ruling, X6 to X8 for smaller gaps. **The two owner questions are not ready as worded** (X9, X10); replacement texts are below.

One item needs a ruling, not only an edit: **X2**. By the manager's own ruling on `landmark-walk` (0.1 against 16 instructions a byte), the stepped search needs a fast check in front of it, as match-here needs S14. That makes the feature larger, or makes many patterns with a literal in them keep today's form.

## Lenses as run

| lens | model | question | why chosen |
|---|---|---|---|
| aggregation | opus | does building it as rev 2 says add a branch, a second mechanism or a copy; do the added parts hold? | the `yields` condition, S14, the two keys and the rescue are new |
| first-unit | opus | are RM-1 and RM-2 identical, separable, asked in the right place? | the place moved to the driver; the prototype was rebuilt there, with toy rows |
| ruling, narrow | opus | does the note say correctly what D227 covers; are the two questions ready? | as the launch asked |
| coordinator | - | W15, W26 to W30 | document-level, checked inline |

Caught by: X1 aggregation and first-unit independently; X2 aggregation and ruling independently; X3, X4, X7 aggregation; X5, X6 first-unit; X8 aggregation and first-unit; X9 to X11 ruling.

## Prior findings

| status | ids |
|---|---|
| FIXED | W2 W3 W4 W5 W6 W7 W8 W9 W10 W11 W13 W14 W15 W17 W20 W21 W22 W25 W26 W27 W28 W29 W30 |
| PARTLY | W1 (X1, X2); W12 (X3); W16 (X8); W18 (X4); W19 (X6); W23 (X10); W24 (X9) |
| OPEN | none |

## Findings

"Verified" = re-run or re-read by the coordinator (verify.md).

| id | finding | from | verified | proposed |
|---|---|---|---|---|
| X1 | **`never_matches` is not known when the table is asked.** The condition table says "(E2): known". The fact reads the built machines and refuses to answer earlier (kset.c:704; the flag is set at compile.c:4172, after every build). Run: a toy `yields` row asking it ends `\p{L}+` in "internal error: the never_matches fact was asked before the machines were final" | AGG-1, FU2-1 | yes, re-run | FIX-NOW |
| X2 | **Speed, grows with the text: the condition has no line for the checks that skip text inside today's `composite` row.** No match in the text, 10k/20k/40k bytes: `\p{L}{2,30}@` 1,054/1,995/3,870 instructions today, 160,048/320,048/640,048 stepped; `\p{L}+@` and `x\p{L}+` the same. None of them is `landmark-walk` as compiled by default. `\p{L}{2,30}@` is D227's own example. Item 7 leaves the front as "whether"; ruling R-2 decided the same figure for `landmark-walk` | AGG-2, RULING-1 | yes, re-run | FIX-NOW, with a ruling: the front is part of the feature, or these patterns yield |
| X3 | **The rescue at `--tune=2` cannot be only a row that sets a key.** Under `auto` the ladder has by then disabled the DFA, `dfa_disabled` is only ever set, and `preferred` needs the DFA chosen, so the retry is the refused VM compile again. Witness `\p{L}(?:1,700 words)` with `--max-emit-bytes=4000000`: today refused at 0 and 2; stepped compiles at both. With the feature, 0 accepts and 2 refuses, which W12's ruling forbids | AGG-3 | the runs and the one-way flag yes; the full path is by reading, nobody built the two keys | FIX-NOW |
| X4 | **S14's class and site list are wrong, and it has no place in the order.** `verify-at` admits by `anchored_ok` alone and needs no change. Four places do: the driver's island arm (compile.c:4131), the unconditional scan edge in `build_anchored_dfa` (694), `pcrec_emit_dfa_anchored_match` (emit_dfa.c:17204), the island table pool (16664). It moves bytes of today's forced patterns, so it needs its own gate | AGG-4 | yes, by reading | FIX-NOW |
| X5 | **After RM-1 a preferred pattern over 8 sets or 32 atoms ends in an internal error,** not in the ladder row the note relies on: it is on the `vm` route, where those two limits have no text, and `decline_arrival` fails before it records the decline (dfa.c:449). Run: the nine-script pattern of PROBE 6 on a toy row: "limit 'island-sets' has no text for the vm route". RM-1 itself is unaffected | FU2-2 | yes, re-run (sets; atoms by reading) | FIX-NOW |
| X6 | **Binds lists.** Nine rows go stale, by location over the whole tree. S4481, the guard of the new table's pre-filter row, is in neither list; S3685, S3896, S4006, S4926, S5087 are listed but not as stale | FU2-3 | yes | FIX-NOW |
| X7 | **`yields` holds two decisions:** the ruled bar, and D134's measured preference, which does not exist yet and would owe a key, a sweep and a sabotage row | AGG-6 | by reading | FIX-NOW |
| X8 | Two small gaps: `raise_any` also survives a declined attempt and chooses the advice of a last refusal; the form is unset where no DFA scan is built and is not asked again when the never-match step changes `chosen` (compile.c:4189) | AGG-5, FU2-4 | yes, by reading | FIX-NOW |
| X9 | **`which-classes` is not consistent with the condition and names no price.** It says "even where it matches slower" with no exception, yet `\w+$` would keep its byte DFA. The owner has not been told of that narrowing, which applies to `\p{L}` too. It is also unclear whether he answers now or after a timing | RULING-4 | figures yes | FIX-NOW, replacement text |
| X10 | **`hybrid-prefilter` states the cost of a yes wrongly and leaves out two groups.** `\p{L}+(?=ab)` WITHOUT its pre-filter uses about a fifth to a quarter FEWER instructions on worded text; `(\p{Lu}\p{L}+)(?=ab)` uses 4 times more on lower-case Russian, 28% fewer on capitalised English. Left out: patterns that yield (`\p{L}{2,30}$`), and `^\p{L}+`, whose work P-2 hangs on this answer | RULING-2, RULING-3 | yes, re-run | FIX-NOW, replacement text |
| X11 | Three wordings of what D227 covers: the D103 row gives D227 the manager's reading; the quote of the ruling stops before "(`max-speed`) only"; answer 4 does not say whose ruling the condition is | RULING-5, RULING-6 | yes | DOC |
| X12 | Notes: "Siblings" could name `LateLadder` and `emit_island_retry`; the unlock "minimized stepped machines" has a measurement but no event; a front on the stepped search would also serve today's forced patterns | aggregation | no | NOTED |

REJECTED: none. PLAN: none.

## The text fixes

- **X1.** Condition table, `empty`, last cell: "its proof (`never_matches`) reads the built machines and refuses to be asked before they are final: NOT known. As for `landmark-walk`, the design finds a predictor on the tree or yields on a wider test". S22: "(E2; of the two, `end_pin` only)". Item 2: "above all `landmark-walk` and `empty`, neither known in time". Another way the design may weigh: `empty` above `char-step` in `cand_rows[]` (not run; it moves the bytes of a forced pattern that matches nothing).
- **X2.** Two lines in the condition table: "a required byte or run tested in front (`\p{L}{2,30}@`, `\p{L}+@`)" and "a skip to the next possible start (`x\p{L}+`)"; both: "a text without it is passed at about 0.1 instructions a byte, stepped reads it at 16"; the first is known when asked, whether the second is chosen is not. S13's last words: "its front is REQUIRED where today has one, or the pattern yields". Item 7 asks which front and how, no longer whether. `emit_island` refuses a pre-check by name today (emit_dfa.c:16679) and is a site. Answers 3 and 4 name the front beside S14.
- **X3.** S6: "ROW for the declined stepped attempt; WIDEN for the rescue: it returns to the compile's entry state, which no `sets` cell can do. The late ladder's saved state (`LateLadder`) is the model and is shared, not copied". K-dial: add "asked after the late ladder has also failed; if the stepped attempt fails too, the compile ends with today's own refusal". Answer 3: "one ladder row and one return to the start". Item 6: add "on which arrivals, the VM's limits as well as the DFA's".
- **X4.** S14's class: "a new entry on an existing walk (`isl_forward`, as `emit_island_retry` uses it); `verify-at` AS-IS", with the four places. Under "Not remodels": "S14 is the feature's first unit that moves bytes: after RM-1 and RM-2, before `preferred`, with its own gate (answers against libpcre2, a match-here growth check, the `abi` question)".
- **X5.** Limits table, row "8 sets, 32 atoms": add "after RM-1 a preferred machine is on the `vm` route, where these limits have no text, and `decline_arrival` fails before it records the decline. The feature records first, or counts early (item 5); decline_refusal_check.c's audit moves with it".
- **X6.** RM-1: "S5086, S4926 and S5087 go stale, one new edit each". RM-2: "S4022, S4428 and S4481 go stale; S3685, S3896 and S4006 need new edits if the exclusion rows lose their `mask`".
- **X7.** "`yields` holds the ruled condition only. D134's row, if the measurement asks for one, is its own row after `at-max-speed`, with its own key. A test can turn `yields` off."
- **X8.** Add `raise_any` to the survivors. RM-2: "The form is unset where no DFA scan is built and is not asked again when the never-match step changes `chosen`; a reader outside the build tests for both."
- **X11.** D103 row: "the byte DFA at `max-speed` is D227's; keeping the whole of today's compile there is the manager's reading (r325)". Quote through "only". Answer 4: "(the manager's ruling, r325; the owner has not been asked, see `which-classes`)".
- **X10, P-2's event:** "for the pre-filter, the owner's answer to `hybrid-prefilter`; for `^`, S14 landing or [UCP-LOOKBUDGET] opening".

### The two questions, reworded (the critic's drafts, lightly edited by the coordinator)

**`which-classes`.** You ruled for `\p{L}`: the stepped form by default, even where it matches slower, and the byte DFA only at the fastest setting. Should the same hold for every class with a large non-ASCII part, such as `\p{Lu}`, or `\w` with Unicode rules on? TODAY: `\w+` is 613 KB of C as a byte DFA and 36 KB stepped; `\p{Lu}+` is 204 KB and 30 KB. A YES COSTS speed: the hand-made trial behind your ruling was 1.2 to 1.65 times slower than the byte DFA, and up to 2.8 times slower than the VM with its pre-check; `\w` itself is not timed yet. A NO COSTS the large files and slow compiles for these classes at every setting. You said of a related limit: "perhaps we need one for \w and similar large classes" (D206 addendum 3). ONE THING TO KNOW, for `\p{L}` too: I read your ruling as accepting a slower walk, but not reading a whole text that today is hardly read. So `\p{L}+$`, which today reads only from the end, keeps today's form. Say so if you meant otherwise. LEANING: yes now; `\w` is then timed before the build, and an extreme loss comes back to you.

**`hybrid-prefilter`.** Some patterns with `\p{L}` stay on the backtracking VM, because the stepped form lacks something they need or would lose what is fast today. Many have a byte DFA in front that skips to likely starts, and that DFA is the large table again. Should it, too, exist only at the fastest setting? EXAMPLES: `\p{L}+(?=ab)` is 559 KB of C with it and 40 KB without. Without it the search took about a fifth to a quarter fewer instructions on English and Russian words, since every letter is a possible start. `(\p{Lu}\p{L}+)(?=ab)` is 692 KB and 44 KB; without it, 4 times more instructions on lower-case Russian, about a quarter fewer on capitalised English. `\p{L}{2,30}$` (509 KB) is in this group too: it is fast because it reads from the end. A YES COSTS speed where likely starts are rare, up to about 4 times in what was measured, and more for a pattern read from the end. A NO COSTS the large file at every setting. This does not touch `\p{L}{2,30}@`, which your ruling already moves. LEANING: no for now; decide after these patterns are timed.

(If X2 is ruled "yield" and not "front", the last sentence but one is false and must go.)

## PROBED-AND-HELD

- RM-1 + RM-2 rebuilt at the new place, rows carrying the lowering record: 494 rows identical in artifact, exit code, stdout and stderr (85 `char-step` artifacts; over 100 of this route's refusals; 46 rows stop at option parsing and test nothing).
- At the new place a toy `preferred` row leaves these byte-identical to today: `--engine=vm` with and without `-fprefilter`, `\p{L}+$`, `\p{L}{2,30}$`, `^\p{L}+`, the compound `^a|\p{L}$`, captures, a lookahead, `&`, a forced `\b\p{L}+`. `--emit-ir` prints a true reason. r325's W3 and W4 are gone.
- Every reader between the old place and the new was listed; none reads the form. The encoding lowering changes class nodes, so the class-size fact reads the lowered tree.
- The keys cannot loop: each is set once. `--engine=vm` meets neither row. Where the DFA was not disabled (`--engine=dfa`, `--size-cap=refuse`), K-dial alone is enough for the rescue.
- The six T4 differences and all owner quotes match their sources. No D-row answers either question.

## Not checked

- The two keys, the ladder row, the dial row and the rescue exist in no prototype. No stepped artifact with an anchored machine exists.
- No emitted C was run for answers; identity of text stands in for that. RM-1 alone, without RM-2, was not built.
- SUSPECTED, no witness: a rescue row placed before the late unroll ladder would ship a stepped form at `--tune=2` for a pattern today's ladder ships; X3's "after the late ladder" covers it.
- `foo\p{L}+` (68,956 instructions on 20,000 bytes, per the critic) was not re-run. owner.md is denied, so "neither is answered there" is unverified.
- Instruction counts are on made-up texts and are not times.

## Completeness by id

AGG-1 X1; AGG-2 X2; AGG-3 X3; AGG-4 X4; AGG-5 X8; AGG-6 X7; standing questions X12. FU2-1 X1; FU2-2 X5; FU2-3 X6; FU2-4 X8. RULING-1 X2; RULING-2 X10; RULING-3 X10; RULING-4 X9; RULING-5, RULING-6 X11.

## Recommendation

Rule X2 first. Then one short fix pass over the listed sentences, and the manager compares the diff with this list; no third critic round. The design round must test X3 and X5 on a build, since no prototype has the keys. The questions go to the owner in the new wording.

## Lessons for the guide

- A fact's epoch is not its availability: "known when asked" is checked at the fact's own accessor, or by a toy row that asks it. (X1)
- A condition written as a list of rows also needs the checks INSIDE a row: list what each slot of the outranked row skips. (X2)
- "A row that sets a key" is enough for a retry only if everything the failed run set can be unset. (X3)

## Rulings (main, 2026-12-23)
Ready with listed text fixes, as proposed. One text pass (lane widearch3), main compares it with this list and marks the note ACCEPTED; no third round.
- **X2: the front is part of the feature.** The owner's ruling was given on `\p{L}{2,30}@`; yielding there would leave his own example on the large table. The required-byte check in front uses the sites that exist (rows PRE, PF, OFS), facts sent as today; no private copy. For the skip to the next possible start (`x\p{L}+`) the design adds the front or the row yields, whichever is smaller; it says which patterns yield. A forced pattern gains the same front only as a separate, later unit: it moves its bytes.
- **X1, X3 to X8: FIX-NOW as proposed. X11: DOC. X12: NOTED.**
- **X3:** the rescue shares `LateLadder`'s saved state. The design proves by a run that no dial position refuses what another accepts.
- **X4:** S14 is the first unit that moves bytes, with its own gate; the front of X2 is the second; `preferred` comes after both.
- **X9, X10: the reworded questions go to the owner,** `which-classes` now, `hybrid-prefilter` after tonight's timing, since its leaning rests on a timing.
- Process: AGG-8 and FIRST-6 extended, AGG-9 and the gcc-command line in briefs.md added.
