# r337: large non-ASCII classes on the character-stepped DFA, design rev 2 (critic round wideclass2-design, re-check of r330)

STATUS: RULED by main, 2026-12-24 (rulings at the end).

**Subject.** `docs/design/wide_class_design.md` at 6e4acc062 (lane/wclassdesign), trial compiler on T = c03c948ff. A build would land on main 788b0010f. Scope: what rev 2 changed, and the section "For the owner".
**Verdict.**
- **"For the owner" should not go out as written.** Its headline sizes and the `\p{L}+` times are right. Four statements are false or false at one setting, and three of the four questions leave out the loss (G1 to G8).
- **No build go for U3b, U4 and U5.** U1 is ready; U2 and U3 with text fixes.
- Rev 2 cures most of r330. No wrong match was found: 326 stepped patterns on new shapes, 0 differ. What is new and wrong is around the yields (G9 to G11) and in the site table (G12, G13).

## Lenses

| lens | model | question | why chosen | raised |
|---|---|---|---|---|
| owner (goals, D227/D103 check) | opus | may the owner's section go to him as written? | the launch asks it | 11 |
| simulate (with premise) | opus | does the revised selection pick what it claims on patterns the evidence did not try? | a new predicate, a new rule for the size settings | 5 |
| fixinduced (with soundness) | opus | what did each fix add, and what does that break? | a re-check | 7 |
| readiness (sabotage rows) | opus | can each unit be built from this text, with a gate that can fail? | the last text before a go | 10 |

"Verified" = the coordinator ran it again (`v.py`, `v.txt`, `v2.txt`) or opened the quoted lines. "Critic only" = not repeated. All figures are instructions or bytes; nothing was timed.
At the freeze every count script of rev 2 was re-run: rule_index, dial, rescue2 and census2 give the committed text; cells, nomatch and vmrun differ by a few instructions; answers2 on 500 patterns of one seed, 0 differ.

## A. The section "For the owner"

**G1. The page leaves out where the new form loses.** (OWNER-1, -4, -8) Verified.
- Nested pattern, "90 to 330 times faster on English, German, Russian and mixed": true, but the same run has the other six texts slower: Vietnamese 1.8, Hindi 2.2, Chinese 2.9, Arabic 3.2, Greek 17, Japanese 544 times. With the front and the index, in instructions: Greek 3.5, Arabic 3.6, Hindi 3.0, Chinese 2.0, Vietnamese and Japanese 1.0.
- Question `repeats-at-speed` gives only the saving for `\p{Nd}{1,20}`. On Arabic digits it costs 5.3 (critic's text) to 6.9 times (a text of digits only) the instructions, untimed. Over 4 goes to him first (D227). Section 5's own "29 to 129" has no line in the evidence.
- "Every pattern we hold": 357 of the 373 movers are our own tests, 15 a property benchmark, 1 realistic. Five files grow, and what stays large (`^\p{L}+` 384 KB, most lookarounds) is not said.

**FIX-NOW** (text).
**G2. "Often 3 to 10 times slower, up to 25, or gives up" is false.** (OWNER-2) Verified in the raw file: the backtracker on the nested pattern is 348 (English), 2,625 (Vietnamese) and 218 (Hindi) times slower. 25 is the maximum of `x\p{L}+y` alone. Section 11's table leaves that cell empty. It is the strongest fact against the direction the page recommends. **FIX-NOW.**
**G3. Question `end-of-text-at-small`: wrong number, no price.** (OWNER-3, -5a) Verified. "40 KB in place of 780 KB" holds at `size`; at `min-size` today's file is 342 KB. The price is a few hundred instructions against 2.7 / 5.4 / 10.8 million at 128 / 256 / 512 KB of text. Section 4.2's `min-size` cell ("as `size`") has no run behind it: the census has no `min-size` arm. **FIX-NOW.**
**G4. The size settings also slow every pattern found by a landmark, and nobody is asked.** (OWNER-5b, SIMULATE-3) Verified at `size`: `\p{Lu}[a-z]+@` 551 times on Russian text with a rare match, `\p{Nd}+:` 49 times, `\p{Ll}[#%]` 9.2 times. The page and section 6 name only patterns pinned to the end. **FIX-NOW** (one question on both, with these numbers); the choice is the owner's.
**G5. The column he must ratify is not on the page.** (OWNER-7) Verified. 12, 12, 68, 227, none is only in section 4, and he reads this page alone. Addendum 1 says the thresholds "come from a timing over classes of different cost, not from that gap"; 68 and 227 are means of neighbours his words name, and the timing gave 28 and 59. That may well be the better choice; it is a departure and must be asked as one. **FIX-NOW** (a five-line table, its own question).
**G6. His words.** (OWNER-10, -11) The quotation "only the huge ones" is the ruling text; the question he answered "yes" to named MEDIUM classes. Whether large ones switch at "fast" was written down for him, which is the point question `speed-setting` asks. **FIX-NOW.** "Your question: ... as an island?": no record found in the files open to the round. **Main to confirm** the source or drop "Your".
**G7. Questions `speed-setting` and `over-four-times`.** (OWNER-6, SIMULATE-5) Counts verified in the evidence. The first omits `\p{Ll}+` on Russian (4.54 times), which the other choice would bring to "fast", and `\p{P}+` (308 KB saved at 1.49). The second omits searches without a match on Russian (`\p{Lu}+`, `\p{Ll}\p{Lu}`: 4.2 to 4.7 in instructions), says "non-Latin" where accented Latin is in it too, and shows a rare member of a family that holds `\b\p{Ll}+` (up to 11 to 12; critic only). Its second half needs no decision from him. **FIX-NOW.**
**G8. "Nothing changes at the fastest setting."** (OWNER-9) Verified for one: `\b\w+\b --ucp` already has this form and grows from 36,429 to 39,841 bytes with the index. Critic only: `(?:\p{L}{1,50} ){3}`, refused today, compiles through the return. **FIX-NOW** ("no pattern changes form").

## B. The yields

**G9. At the size settings the unread yield turns a linear search quadratic.** (FIXINDUCED-1) Verified. `^a$|\p{Lu}+$ --tune=-1`, `A` repeated, 2,000 / 4,000 / 8,000 bytes: 24,125 / 48,125 / 96,126 instructions today, 24.1 / 96.1 / 384.2 million stepped (4,000 times at 8 KB). The compound's second part no longer yields, so the compound is lost.
The accepted note keeps that compound only "under the condition: Q's own compile yields" (S21); the design never mentions it. One pattern of our corpus is hit: `^(?:GET|POST)\s|HTTP/\d\.\d$ --ucp`. **FIX-NOW**: a compound's part always reads the yields. Tried by the coordinator: both witnesses back to today's figures; over the 1,083 census rows that one pattern moves, at `size` (`fix2.patch`, `fix2.txt`).
**G10. "The front serves it" is false when the front's byte is not the bounded one.** (SIMULATE-1) Verified, at the DEFAULT setting: `\p{Lu}:\p{Lu}+@` on Russian with a rare match, 17,526 against 9,961,103 instructions (568 times). `:` is one byte with a bounded prefix, so the predicate says served; the front tests `@`, whose prefix is unbounded, and never jumps.
**FIX-NOW.** The direct cure does not work: the fact that names the front's byte is asked too early and ends in an internal error ("the necessary run was asked before the forward machine it is chosen for was built"). A cure from the tree alone does: served only if no other one-byte landmark has an unbounded prefix. Tried: every witness yields as today, no census row moves at `balanced` or `speed`.
**G11. Match-here: the new needed-byte test adds growth where today is flat.** (SIMULATE-2) Verified. `\p{Lu}-\p{Lu}+:`, one failing call, 64 / 128 / 256 KiB: 81 / 82 / 81 today, 6,269 / 12,414 / 24,701 stepped. G10's cure removes this witness, not the critic's others (`\w+@\w+ --ucp` and two more, today a VM). Goal 2 forbids growth. **FIX-NOW** (ask the test only where today asks it or the walk can run long; or state the exception).

## C. Building it

**G12. "K249 first", done to the letter, refuses patterns that compile today.** (READINESS-1) Verified with the critic's one-word change to the build tree: `\b\w+@`, `\bfoo\b` and `x\b\w+@` under `--ucp` end in an internal error. The same row of section 8 lacks "`preferred` only", though forced patterns must not move in U4 (FIXINDUCED-6). **FIX-NOW** (say what K249 leaves alone, or that `emit_island` and `dfa_cand_scan` change with it).
**G13. The site table is still not what was run.** (READINESS-2, FIXINDUCED-6) Verified. Missing: the early return for an island in `dfa_cand_scan` (without it `\b\p{L}+@` and `\bab\p{L}+` are refused) and the change in `req_handoff_vm_run`, which the text says was not touched. Read only: two callees of `req_scan_reentered`. **FIX-NOW.**
**G14. U3b cannot be built or judged.** (READINESS-3) Quotes checked: the class table is `src/gen/clskit.c`, not the memfn kit; its gate runs on patterns that do not step until U4; no price, check, sabotage or spec row. The home agrees with D129 and D139. **FIX-NOW** (a section of its own, or after U4's lever).
**G15. `yield-unearned` is not specified.** (FIXINDUCED-3, READINESS-5, -8) It fires on a finished artifact, for which `fit_rungs[]` has no label (verified). No list of what it clears: `dfa_disabled` left set would keep the pattern from stepping (read only). The attempt bound is wrong (read only). The price is not "one byte build": `(?:\p{L}+[ ,.]*){3,800}\?` costs 10.45 G instructions of pcrec against 2.58 G, for today's artifact (verified).
The thrown-away build leaks into the file: `\p{L}+@` ships stepped, stamped "size-cap-retry" with a note about a walk it does not have (verified). **FIX-NOW.**
**G16. The return.** (FIXINDUCED-5) Verified: it ships `RX_TUNE "min-size"`. "Replaced for the cells only" and "byte for byte `min-size`'s own" cannot both hold; which one a caller sees is a contract. Critic only: a note printed twice; parts compiled at the old position; a failed allocation in the second run reported as "too large". **FIX-NOW**, in K244's own fix.
**G17. `--emit-ir` refuses patterns it lists today.** (FIXINDUCED-2) Verified: `\p{L}{2,30}@`, `\p{Lu}{1,60}#`. The spec allows a refusal where a DFA ships, but goal 1 does not name the exception and no run asks it. **FIX-NOW** (state it).
**G18. A preferred pattern can lose its match-here machine without declining.** (FIXINDUCED-4) Verified: past 4,096 states the machine is dropped silently; `\p{L}{1,4200}@` on `1@` repeated, 16 / 32 / 64 KiB, about 120 flat today against 98,435 / 196,737 / 393,346. Needs a repeat of thousands. **FIX-NOW** (one sentence: then it declines).
**G19. Checks.** (READINESS-4, -6, -7, -9, -10, FIXINDUCED-7) Critic only, but for the mover list (its file holds 17). No trial ran the needed-byte test on forced patterns, which U3 promises; the scan-edge witness cannot fail (use `\b[a-z]{3,10}`); U4's mover floor "at least 3" where the corpus has 17; the ISO date pattern is not written out; several bound sabotage rows are missing or in the wrong unit. The balanced cell in U4 must resolve to "none", and the text gives only U5's value (READINESS-5). **FIX-NOW** (text).

## D. The direction of section 11

**G20. "Cannot give up" is false as conditioned.** (SIMULATE-4) Verified: `\p{L}{8,}` meets the condition word for word (`RX_VM_STRATS` 0x1, one repeat, nothing behind) and gives up at 32, 64 and 128 KiB, while `\p{L}{7,}` and `\p{L}{20}\p{L}*` answer. Critic only: `\p{L}{1000,}` on words of 999 letters costs 374 times the stepped form.
The five shapes section 11 lists are not refuted (three re-run, all hold). The page's sentence is about those shapes and may stand if it says so. **DOC** now; the condition is the first thing a design question `class-run-engine` must settle.

## Status of r330's findings

FIXED: F1, F2 (order only), F3 (text), F9, F17, F18, F19 (one figure not re-run).
PARTLY: F4 (G15, G16); F5 and F8 (G10, G4); F6 (G11); F7 (G4, G7); F10 (G1); F11 (G5); F12 (G12); F13 (G13); F14 (G14, G19; (a) and (c) fixed, (d) PLAN); F15 (G19, balanced cell); F16 (G15, G14).
OPEN: none.

## Probed and held

- Answers: 420 generated patterns (`(?i)`, one-character lookbehinds, `\b`, `\B`, empty matches, 180 with `--ucp`), search from every character, match-here everywhere, `rx_next`, ill-formed text: 326 stepped, 27 proved empty, 0 differ. Lookaheads are thin (9).
- 100 hand-written patterns on 15 texts at three lengths, `balanced`: no search or find-all grows where today is flat.
- The dial is the right way up on 16 patterns, but for `(\p{L}+)x`, which never steps.
- `\p{L}{2,30}@` on texts that do hold `@`: 0.01 to 1.49 times today's instructions. The page's claim is modest.
- Every function, table, test file and spec section named in section 10 exists on main; 26 free bits is right; `drop-stepped-match`'s gate can fail both ways.
- Not probed: `-fstartpos-guard=align`, `-futf-check`, `rx_next_n`, compound files, the delegated start skip (not built yet).

## By id

OWNER 1, 4, 8: G1; 2: G2; 3: G3; 5: G3, G4; 6: G7; 7: G5; 9: G8; 10, 11: G6. SIMULATE 1: G10; 2: G11; 3: G4; 4: G20; 5: G7. FIXINDUCED 1: G9; 2: G17; 3: G15; 4: G18; 5: G16; 6: G12, G13; 7: G19.
READINESS 1: G12; 2: G13; 3: G14; 4, 6, 7, 9, 10: G19; 5: G15, G19; 8: G15. None rejected.

## Freeze drift

None. main is still 788b0010f, origin/main 182a082e3 and the subject branch 6e4acc062 at hand-back, so D227, D103, plan.md and the known issues are as reviewed. Between T and the build commit 27 source files changed; every name section 10 cites survives.

## General form, and advice

- G4, G9, G10 and G11 have one root: section 6 asks about "a landmark" and "a position", while the front, the compound and match-here each depend on one particular byte or caller. State per reader which byte it uses, then ask.
- G13 repeats r330's F13. The next revision should derive the site table from the trial's diff, hunk by hunk, instead of describing it.
- A spec-first test author (D27) stays worth its cost for U5.

## Lessons for the guide

- A page written for the owner is checked against the RAW file, not the summary: the median hid the 2,625.
- A rule that says "not read at position X" is run on every client of what it switches off (here the compound).

## Rulings (main, 2026-12-24)

Verdict accepted. The owner's page does not go out before rev 3 and a check of that page against the raw files. No build go but for the bug fixes on their own (K244, K249).
- **G1 to G5, G7, G8 FIX-NOW** in rev 3 (lane wclassdesign3). The page holds the column, each question its gain and its loss with the worst case by name.
- **G4 is a question of its own** (`landmark-at-small`): the two smallest-file settings slow a pattern found by a landmark, 9 to 551 times. Main's lean for the question: a constant factor may be bought by size, growth and hundreds may not; so at those settings too a pattern whose search today jumps keeps its form unless its file is over the size limit. Rev 3 says what that would leave large.
- **G6:** the island remark is the owner's own, in the session of 2026-12-23: "We did work to structure the artifacts so that we could have different sections of one engine type be islands of the other engine type. Would this be a candidate for that?" The page may say "Your question". The other half of G6 FIX-NOW.
- **G9 to G11 FIX-NOW** as the cures tried; the root first (the advice above): per reader, which byte or caller it depends on.
- **G12** goes to lane needbyte as a ruling (K249's fix must keep `\b\w+@`, `\bfoo\b`, `x\b\w+@` under `--ucp` compiling), **G16** to lane sizereturn (K244).
- **G13 FIX-NOW:** the site table is derived from the trial's diff, hunk by hunk.
- **G14, G15, G17, G18, G19 FIX-NOW** as proposed. **G20 DOC,** and the first question of `class-run-engine`.
- Process changes accepted: both lessons, and one lens that maps each hunk of a trial patch to a row of the site table on a re-check.
