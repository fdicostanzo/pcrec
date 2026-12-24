# r332 caretarch revision 2 (arch, re-check): `^` on the ordinary scan

STATUS: RULED (main, 2026-12-23).

## Subject
- `docs/design/caret_scan_arch.md` revision 2 at 098cddeaf (lane/caretarch), tree T = 2445eaca0; earlier round r329 with main's rulings.
- Freeze: main 295f17fc4; at hand-back 4edeba209 (lane lbcount and r331 landed: internal.h one line and the .rxt parser; no cited site, D-row or design text moved).
- The trial compilers were copied; T's source equals the architect's `old`, and T plus the committed feature_patch.py equals its `n4` (diffed).

## Verdict
**The architecture stands; the note may be ACCEPTED once the text fixes G1 to G9 are in. No third round is needed.** The two failures that reach answers (G1, G2) have small general cures, which the coordinator built and ran (`tried_fixes.patch`, two edits). **The owner question must not go out as written**: its "largest is 3.00" is wrong by two orders of magnitude for one of the 54 patterns, and it quotes half of his rule. Corrected text below.

## Lenses as run
| lens | model | question |
|---|---|---|
| fix | opus | did each fix settle its finding, and what did it add that breaks something |
| unit | opus | are RM-1, RM-3 and U-A separable, with gates that can fail, on a generated population |
| owner | opus | is `worst-text` true, fair and complete |
| coordinator | - | evidence re-runs under other hash seeds, the texts the price script leaves out, verification, trial of the cures |

What caught what: G1 fix; G2 unit (three forms) and fix (a fourth); G3 unit; G4 the coordinator, with owner for the smaller cases; G5 owner; G6 fix; G7 unit; G8, G9 fix and unit. All three critics completed; each lanecheck record is in the round directory.

## Findings
"V" = re-run by the coordinator.

- **G1. Match-here loses matches on K199's own pattern, and the note says it was checked.** (FIX-1) V. `(?<=key=)[a-z]+[^#]*d(?:$|^)` on `key=ad`, `rx_match` at 4: libpcre2 and today 2, trial -1. Also `(?:^|(?<=ab))b$` on `a1abb` at 4 and `^\s+|\s+(?<=a\s)$` on `a ` at 1. Searches are right.
  Cause: the tree-level bound (S13) does not know the "one attempt only" request. RM-3 makes these patterns splits; the split's start part is an attempt machine that holds a look-behind it cannot start with. K243's fix does not cure it.
  Why unseen: the oracle's texts are at most seven random pieces, so `key=ad` practically never occurs (adding `=` to the alphabet alone still finds nothing, V), and orc.py files any match-here difference on a split as K243.
  **FIX-NOW:** "The tree-level bound also answers `attempt` when the compile was asked for one attempt; such a split declines and the pattern takes the plain ordinary scan." Add the three witnesses, and texts built from the pattern's own matches. Tried: all three right, corpus otherwise unchanged. "Right answers, and cheaper" in (e) goes.
- **G2. "No pattern goes from the DFA to the VM" is false near a limit, and three neighbours of it are missing.** (UNIT-1, -2, -3, -5, FIX-2) V, each:
  - default options, DFA to VM: `(?:^|a)(?=[ab]{10}\d)\w+z`; 808 thousand to 1,815 million instructions at 16 KiB, quadratic where today is linear. The rung `decline-product` comes before the ones the note's trial stops.
  - default options, utf8, the VM loses its prefilter: `(?:^|\s)(\p{L}+)\d\p{L}+` on 4,000 `a`: today no match, trial gives up (-3).
  - refused where today accepts: `(?:^|\s)\p{L}+\d` in utf8 under `--size-cap=refuse`; `(^[ab]{14}a[ab]*c|d)(e|f)` under `-fprefilter`, with and without `--engine=vm`. The note names only `--engine=dfa`.
  - nothing in U-A's gate fails if the fallback is left out: the corpus column is 0 and no witness is listed.
  **FIX-NOW:** "`does-not-fit` is asked before every rung that refuses, changes the engine, declines the look-around DFA or drops a prefilter, whatever option forced the engine." The gate adds: no artifact loses its prefilter, no search that answers today gives up, nothing accepted today is refused under a public option; with these witnesses and the two the note already has. Tried: 140 pattern-and-option pairs, 0 losses; corpus rows unchanged in both encodings.
- **G3. RM-3 moves bytes: a mix of `^` and `\G` becomes a split.** (UNIT-4, -7) V: `(?:^|\G)a+`, with the feature off, goes from one attempt to a split (10,792 to 12,878 bytes of C); 4 of 620 generated patterns. The note's words are right; the walk it leans on keeps `^` and `\G` as two bits and answers "none" for the mix. The corpus has no such pattern, so every gate passes. The property form was also never run on its own: the trial still reads the route.
  **FIX-NOW:** "A1 needs its own bit, 'every way passes SOME start anchor'; `pcrec_start_anchor`'s 'none' does not say that. Controls `^a+|\Gb$` and `(?:^|\G)a+`." P-9's sentence says what was run.
- **G4. The largest loss is not 3.00; for K199's pattern it is about 250 times, on a plain text.** (coordinator) V. price.py leaves out every text that today reads in under 20,000 instructions ("a constant would decide them"), which are exactly the texts today skips fast. On `d` + newline repeated, 256 KiB: 24,774 to 6,291,511 instructions (254). On 200 KB of docs/dev/decisions.md without its `#`, with one match at the end: 24,799 to 3,848,086 (155). With G1's cure the text without a match is flat, the one with a match stays (up to 288). Today jumps to `key=` with a byte search; the new form reads the text. Over the other 53 the left-out texts give at most 1.32, a constant per call. Recounted, byte: median 1.27, 29 over 1.25, 10 over 2; utf8: 1.23, 24, 9. The same pattern gains on other texts (12,271 million to 120).
  **FIX-NOW:** the numbers in answer 2, P-10 and the question; price.py keeps those texts and prints both counts; a design item: "a pattern that today skips by a required literal and would read everything".
- **G5. The question is incomplete.** (owner-1 to -5) V for 4.77 and 1.84 and the quotation.
  - 3.00 is a figure for 54 patterns: `(?:^|\n)\s*(?:\n|$)` on newlines does 4.8 times.
  - "Texts packed with matches or near-matches": `(?:^|,)[^,\n]*` on a plain CSV file does 1.84 times; one long match is enough elsewhere.
  - His rule has three allowances. The question quotes the first only; the second (an off switch) is the one this rests on, the third (shipped off) is a choice he has.
  - "A sample would not choose for you: the loss depends on how dense the matches are" does not follow; pcrec's sample counts bytes, not matches.
  - Missing: what "no" means, that answers do not change, that the user must know the switch.
  **FIX-NOW:** the text below.
- **G6. `line-start` keeps patterns that have no line start, and they stay quadratic.** (FIX-3) V: `(?:^|(?<=a))[a-c]+\d`, 67 million at 4 KiB, 1,074 million at 16 KiB, before and after; with `[ab]` in place of `a` it is cured (critic). **FIX-NOW:** the row asks for the NEWLINE; other one-byte look-behinds go to `ordinary`.
- **G7. Binding checks.** (UNIT-6) V for S1160's anchor. None is listed for S18 (18 sabotage rows sit in `fit_rungs[]`; S238 counts copies of a line); S1160's anchor line is rewritten, so it needs a re-aim; `a1_reads[]` is a source table, not a check. **FIX-NOW,** text.
- **G8. The table's inputs and two sites.** (FIX-4, -5, -6) V for the memo key. The table is not "asked of the NFA" for three of its rows (tree walk, one-attempt request, ladder bit). The machine memo's key (src/opt/dfamemo.c, `entry_matches`) must name the new input "takes the row", and is not on the site map. S5's "none of them meets it" holds for attempt machines only: three of the six readers are asked of ordinary machines too. **FIX-NOW,** three sentences.
- **G9. Small texts.** (FIX-7, -8) The "absent" part belongs to the look-around item (D168 addendum 4), not to [CTX-FACTS-NEG]; both missing S19 witnesses exist: `(?:^)?[a-c]+\d` (scan edge, V), `ab\A` (pair proof). **DOC,** same change.

## Status of r329's findings
FIXED: F2 F3 F4 F7 F9 F10 F11 F12 F13 F14 F15 F16 F18 F19 F20 F21 F22 F25 F26 F28 F29 F30 F31. PARTLY: F5 (G2), F6 (G3), F8 (G4, G5), F17 (G9), F23 (G9), F24 (G7), F32 (total order done; the left-out texts, G4). F27's sentence is now false (G1). None OPEN.

## The owner question, corrected (replaces the whole `worst-text` entry)

- **`worst-text`: may patterns with `^` on only some branches change to the one-pass search, with a switch to go back?**
  - TODAY. For `(?:^|\s)foo(?:\s|$)` pcrec tries a match at every position in turn. Most other patterns are searched in one pass: forward to where a match ends, then back to where it starts.
  - THE CHANGE. These patterns get the one-pass search too. The answers stay the same. Patterns with `^` at the front of every branch keep today's code.
  - HOW MANY. 54 patterns of our tests and realistic list. One of them is realistic, a ModSecurity rule.
  - IT WINS where matches are few. On 256 KiB of our own documentation the median pattern does 0.38 of today's work, the example an eighth, the ModSecurity rule a third. Five of the 54 do more, at most 1.22 times. Some searches whose time grows with the SQUARE of the text no longer do.
  - IT LOSES where matches are dense or long, because each match is read twice. On the worst text we found for each pattern, the median does 1.27 times today's work, and 10 of the 54 more than double. For all but one the worst is 3.00. Outside our list we saw 4.8 (`(?:^|\n)\s*(?:\n|$)` on blank lines). For some patterns such text is normal: `(?:^|,)[^,\n]*` on a CSV file does 1.8 times.
  - THE ONE EXCEPTION. `(?<=key=)[a-z]+[^#]*d(?:$|^)`, a test pattern. Today it jumps straight to `key=`; the new search reads the whole text, and on a long text with a single `key=` near the end that is 150 to 290 times the work. On other texts the same pattern is one of the big winners. The design has to say what happens to patterns of this kind.
  - SIZE. The compiled code grows by a median of 1.12 times, at most 1.62; for UTF-8 1.18 and 2.05.
  - THE SWITCH. A compile option, per pattern, keeps today's search. The user has to know to use it: pcrec cannot tell in advance how often a pattern will match.
  - IF NO, these patterns stay as they are. A third way is to ship the change switched off.
  - WHY ASK. Your rule is that no existing regex gets slower, "with the caveat that in practice a few percentage on rare forms was ok and a turn off option was allowed. Plus, it was fully acceptable if default off". This is more than a few percent, so it rests on the switch.
  - LEANING: yes, on by default, with the switch, provided the design keeps today's search for the exception's kind. All figures count instructions, not time; a timing that includes a CSV file comes before it lands.

## Probed and held
- Both drills re-run under another hash seed: files identical to the committed ones. Prices re-run under another seed: every headline line the same, given what the script measures.
- Remodels alone on 620 generated patterns: 616 identical, the other 4 are G3. Every `pinned`, `line-start` and `does-not-fit` pattern of that set is byte-identical at default options.
- Moved patterns of the generated set against libpcre2, captures included: 317,648 questions, 0 different; 51,404 more on hand-made limit patterns, 0 different. Subjects up to 36 bytes, so give-ups and long literals are out of reach there (G1, G2).
- With the refusal lifted and non-ASCII text: 33,274 questions, 0 different. F2's cure holds.
- "Not by one byte": six patterns with `^` or `\A` on every branch, identical. The example's 2.52 and one eighth, the sizes, "one in ten" and SQUARE reproduce.
- RM-2's withdrawal is right for attempt machines. RM-1 stands alone.

## Not verified
The sibling with `[ab]` in G6, the CSV table's other rows, FIX-6's reading of the six readers and UNIT-6's count of 18 rows are the critics' runs or readings. No timing and no test suite ran. The cures were tried on the trial compiler and prove the sentence, not a design.

## Lessons for the guide
- A price script that drops cheap texts drops the texts a prefilter makes cheap: the largest loss sits there.
- An oracle that sets a known bug apart by SHAPE hides new bugs of the same shape.
- Random short texts do not reach a pattern with a literal of four or more characters: plant the pattern's own matches.

## Rulings (main, 2026-12-23)

- G1 to G8 FIX-NOW and G9 DOC, as proposed: a fresh architect lane (`caretarch3`), text and numbers only, no third round; main reads the diff and marks the note ACCEPTED.
- G4: main repeated both quoted figures on the round's compilers (254 times on `d` + newline, 1.8 on a made-up CSV). The design keeps today's search for a pattern that today skips by a required literal, by a rule over a fact and never a list (D228).
- The corrected `worst-text` goes to the owner now; the design starts after the answer.
- Process changes 1 to 3 accepted: AR-26, AR-27, AR-28 in arch_mode.md.
