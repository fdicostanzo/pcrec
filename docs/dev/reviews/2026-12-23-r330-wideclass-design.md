# r330: large non-ASCII classes on the character-stepped DFA, design rev 1 (critic round wideclass-design)

STATUS: RULED (main, 2026-12-23); rulings at the end.

**Subject.** `docs/design/wide_class_design.md` at e2e703739 (lane/wclassdesign), written against T = c03c948ff. A build would land on main 19ad2d45b.
**Verdict.** No build go for the design as a whole. U1 and U2 (the two remodels) are ready with small text fixes. U3, U4 and U5 are not ready.
The core holds: the measure, the answers of the stepped form with its front at the default flags, and the decline. What fails is around it: what yields, the way back, match-here, and the build plan.

## Lenses

| lens | model | question | why | raised |
|---|---|---|---|---|
| measurement | opus | is the timing rule sound, and does the job do what the text says and finish? | asked first, a run tonight | 10 |
| soundness | opus | does any rule of sections 5 to 7 move an answer? | a new front, a new machine, a new proof | 4 |
| simulate (with complexity) | opus | does the table pick what the design claims, and what does it refuse or slow? | a selection table and a retry | 10 |
| premise (with goals, ruling check, general form) | opus | which statement is false when checked, and are D227 and the note served? | many measured figures, two rulings | 10 |
| readiness (with check adequacy) | opus | can U1 to U5 be built, each with a gate that can fail? | the last text before a go | 14 |

"Verified" below means the coordinator ran it again (`verify/v.py`, `v2.py`, `v3.py`, `v4.py`) or opened the quoted lines. "Critic only" means not repeated. "Stand-in lines" are the design's own: 20, 20, 60, 250, none.

## A. Answers, and what compiles

**F1. Asking the `yields` row refuses patterns that compile today, at every position, `--tune=2` included.** (SIMULATE-2) Verified. `\p{L}{1,200}@`: 778,142 bytes today, "NFA exceeds 131072 states" with the row;
`<\p{L}{1,300}>` the same. Cause: the landmark predicate runs `lmwalk_conj[]`'s `g1`, which calls `pcrec_build_nfa` on the prefix (lmwalk.c:131); that limit ends the compile, and it is met before any form is chosen, so neither
the decline nor the return can help. With the yields off both step (76 and 88 KB). Section 5 calls these rows "tree only"; `g1` is not. Breaks goal 1. **FIX-NOW** (a predicate that builds nothing, or asks the bounded-prefix test first).

**F2. Under `-fno-startpos-guard` the stepped reverse walk reports a match that begins before the caller's start.** (SOUNDNESS-2) Verified. `\p{L}?Ж` on `éЖ` from 1: today (2,4), stepped (0,4). The loop tests `pos <= search_from`, then steps
back a whole character. **It is live on main** for forced patterns: `\b\w*\b --ucp` on `éa` from 1 gives (0,3). The default guard returns -7 instead. **FIX-NOW**: a bug entry of its own for main, fixed before U5, which would spread it.

**F3. U3 makes a forced pattern refuse that compiles today.** (READY-4) Verified. `\b(?:1,850 words)\b --ucp --size-cap=refuse`: 823,940 bytes today, refused at 1,086,404 with the fourth machine. Without that flag the size ladder drops the
machine, and `RX_ENGINE_SEL` moves from "selected" to "size-cap-retry". "1.6 to 2 KB" is not general (critic only: +226 KB at 1,728 words). Breaks goal 1. **FIX-NOW** (say who gives the machine up, and add the refusal comparison to U3's gate).

**F4. The return, as written, cannot work and has no bound.** (READY-1, SIMULATE-1, READY-7) The struct and its comment verified; the rest by reading. (a) `LateLadder` is the state at the first refused VM attempt, not at the entry, and has no `dfa_disabled`; left set, that field
excludes the DFA, so `preferred` never holds after the overflow the return is for. The prototype calls the whole driver a second time, so it did not test the text. (b) Section 8's condition admits a pattern that was `preferred` and declined, and would build the failed machine again;
the prototype excludes it. (c) `decline-step` still applies under K-dial, so "one for the return" can be a whole second ladder. (d) `fit_fired`, `find_union`, `meas_union` and `raise_any`, named by the note, do not occur in the design. **FIX-NOW** (one table: each cross-attempt field, restored, cleared or kept).

## B. Speed that grows with the text

**F5. The landmark predicate is not a superset.** (PREMISE-2) Verified. `\p{Ll}[#%]` and `\p{Ll}{2}[;:]` on Russian lower case: 8.0 instructions a byte today (`landmark-walk`), 85.8 stepped, no match. Section 5 leaves bounded prefixes to the front, but a landmark of two or more bytes gives the front no needed byte.
The census said 0 because, of its patterns over the floor, today walks one (critic only). With the prototype's `maxw < 0` test off both yield. **FIX-NOW**, together with F1: they pull against each other.

**F6. Match-here loses its needed-byte test.** (SIMULATE-3) Verified. One failing `rx_match` of `\p{L}+ing` on a run of `a`, 128 / 256 / 512 KiB: 12,402 / 24,691 / 49,266 today, 1,966,132 / 3,932,213 / 7,864,373 stepped (159 times); on Han text 8,694,363 at 128 KiB (701 times). Section 6 tried only texts that fail at the first character. Breaks goal 2. **FIX-NOW** (the entry test in front of match-here where today has it, or a yield).

**F7. Goal 2's own check fails on non-Latin text without a match, and goal 2 outranks goal 3.** (PREMISE-4, SIMULATE-4) Verified: `\p{L}\d` 15.6 against 85.4, `\p{Lu}+` 17.0 against 88.8 (5.5 and 5.2 times); critic only: up to 13.7 times. Section 2 shows the Russian losses honestly but calls them no growth and does not say a goal is missed.
**FIX-NOW** (text), and **main rules**: the set test (P-1) before `preferred`, or a different check for goal 2. The coordinator would put P-1 first; it is also ruling 3 of section 11.

## C. What the rule picks

**F8. The yields turn the dial upside down.** (PREMISE-3, SIMULATE-7) Verified. `\w+@ --ucp`, min-size to max-speed: 992,325 / 54,742 / 54,746 / 54,743 / 936,517 bytes; `\p{L}+@` 804,523 / 49,610 / 49,614 / 49,611 / 744,919; `\p{Greek}{2,}\p{Lu}{2,}:` keeps 599,669 at min-size. At min-size today's file just fits, so nothing drops the walk and the yield stands.
D227 rules that the size positions step more, not less. **FIX-NOW.** One general form for F1, F5 and F8, from the critic: ask "does the front already serve this pattern as fast as today's walk?" once for every walk, in place of "would today walk?".

**F9. The rule steps patterns that gain nothing, and misses large ones.** (SIMULATE-5, -6, -8, PREMISE-6) Sizes verified. Larger when stepped: `\p{Greek}{1,975}@` 92,039 to 171,821; `\p{Lu}\p{L}{0,5}[;#]` 57,530 to 65,588. Missed: `\p{sc:Cyrillic}{1,60}` (cost 19, floor 20) keeps 732 KB at every position, while `\p{Cyrillic}{1,20}` (21) steps to 37 KB;
`\p{Greek}.{0,6}\p{Greek}` keeps 677 KB. Copies that merge are overcounted (`\p{Greek}{0,12}\p{Greek}*`, sum 338, 78,540 to 39,319 at `speed`). The 0.87 correlation is carried by patterns without copies; on the 34 where sum and largest differ it is -0.12 (critic only). "0 left over 250 KB" is true of the census, not of the rule.
**FIX-NOW** for the claims and a stated answer to "stepped is larger" (compare the two files, or accept it with its count); the floor's cliff **PLAN**.

**F10. "Speed is about the table, not one class" meets words the owner said yes to.** (PREMISE-5) Verified in D227 addendum 1: he was asked about "medium classes keeping the big table at 'fast'". `\p{Nd}{1,20}` (class cost 25) stepping at `speed` is that case. **To the owner**, with the example. Small: 5 census patterns.

**F11. D103: the four numbers are a ruled diff.** (PREMISE-10) The frozen rule gives a proposal; the design has no step in which the owner ratifies the column. **FIX-NOW** (one sentence).

## D. The build plan

**F12. U4's gates are wrong both ways.** (READY-2, -10, -14) Verified: with no lever, `foo\b$a`, `x\b\w+y` and `\b\B` under `--ucp` move from `char-step` to `empty`, so "default output byte-identical" is false; with the lever, `\p{L}+$` reads the whole text because `yields` is in U5. The accessor of section 7 is also true of forced patterns, which U4 must not touch. **FIX-NOW** (a mover list with a floor; `yields` into U4; the accessor reads the row).

**F13. Section 7 describes a front that was not run.** (READY-3) Verified by diff: the prototype never touches `pf_vm_start_applies`; it uses a private table `rx_isl_startset`, and it changes `req_handoff_applies`, `req_scan_reentered` and `req_pres_spans`, which section 7 does not name. The figures are the prototype's. **FIX-NOW** (name the real sites and the kit site kind; say the figures are the private scan's).

**F14. Checks.** **FIX-NOW** for (a) to (c), **PLAN** for (d). (a) U3's sabotage witness `(?<=x)[^\p{L}]?漢` is not a forced pattern, so it cannot fail in U3 (READY-5, verified). (b) No row for the landmark handoff, each yield, K-dial, the floor, the `excluded` row, the advice texts, the public switch; "growth" has no script or bound (READY-13, SOUNDNESS-4).
(c) The note's C-15 lists tests ABOUT the form, not those that use `\p{L}` to reach the byte DFA: run_fallback_table.sh, run_anchored_match.sh §6d, run_resource_tests.sh, run_tune_dial.sh; a K-form arm of the corpus is owed (READY-6; two files opened). (d) `answers.py` has no `rx_next`, no start offset of its own, no lookahead, no `(?i)`, no ill-formed text (SOUNDNESS-1).

**F15. Keys and cells.** (READY-8, -9, -11) `-fno-char-step` cannot be a public bit and also "set" an internal key: axes.def holds one row for one switch; take the public bit from U4. Rows `dfa` and `vm-prefilter` both say "always", so the second is never reached; `dfa` needs "the DFA was chosen" (verified). A `none` cell and the all-sentinel `balanced` row both read 0 (sentinel verified in tune.c). **FIX-NOW.**

**F16. Stamps and spec.** (SOUNDNESS-3, PREMISE-7, -8, READY-12) Verified: `\p{L}{2,30}@` stepped runs a handoff and stamps `RX_REQ_HANDOFF "none"`; the returned `(?:\p{L}{1,50} ){3}` stamps "selected", which match_api.md defines as "nothing overflowed"; a stepped `empty` file is 46,744 bytes against 27,352, with unused tables.
READY-12 lists the spec sections in the wrong unit and those missing (critic only). **FIX-NOW** in the text; no `abi` step was found needed.

**F17. Obligations of the note without an answer.** (PREMISE-10, READY-13) No mention of axes.def rows and their sweep (D111), [LOCATE-CHARSTEP-ROW], H-LADDER, `fit_seq_legal[]`, the eng_compose_arch.md row, `island_ascii_only`, or S3032, S5013 and S5067. Grep verified for the first group; the three sabotage files exist. **FIX-NOW** (a line each).

## E. The timing (delivery 1)

**T1 to T6, all MUST or recommended edits:** taken by main in 5a26da729 before any data: the absolute path, the raw file per run, the verdict that counts stops, D227's upper side, and the loss that reads the class's own text. The queued job's `--dry-run` answers rc 0 from a copy, and its script gives the expected lines on three made-up outcomes.
Section 3.3 still says "median over its texts" and does not say what "all accepted" or "dearest not accepted" gives (MEASUREMENT-9). **DOC**.
**F18. OPEN BEFORE THE RUN: which bytes are G?** (from PREMISE-9; computed by the coordinator) The script counts the header, 15,536 bytes in both arms, because it compiles with `-o -`. On made-up losses the choice moves the lines: at 3.5 times, header in gives 12, 22, 52, none; header out gives 12, 22, 32, 104, so it decides whether `speed` has a line. The raw file holds the sizes, so either can be read later, but
the choice must be written down before the data. The coordinator recommends header out: it is the same in both forms, and the design's opening figures (816 and 34 KB) leave it out. **main rules.**

## F. Text

**F19. DOC.** Section 3.1 "in the order of cost over the whole list, one exception" is false: 5 inverted pairs, 3 of them not `\w`'s (PREMISE-1). Two size conventions in one document, mixed in section 4's table; "53 to 98 instructions" is from an older prototype, the committed file gives 60 to 100 (PREMISE-9). "50 of the 52" is a property of that pool: on the critic's 28 patterns 3 of 11 went (SIMULATE-9; one witness verified).
The committed `rescue.txt` was made with a shorter `shapes.txt`: re-run at the freeze it does 7,110 compiles, not 6,120, and gives 60 / 2 / 101 uneven and 111 rescued, not 52 / 2 / 83 / 93; the conclusion stands (coordinator). The cost function should state a memo by class: `\p{L}` written 500 times is about 6.5 G instructions an attempt by arithmetic (SIMULATE-10).

## Probed and held

- Cost: 27 of 27 classes by an independent method; D227's hand counts for Greek, Cyrillic and Han are wrong, as the design says.
- Answers at default flags: soundness 305 stepped patterns with contexts, `$` in the middle, offsets and `rx_next`, 0 differ (261 against libpcre2, 44 on ill-formed text against today); premise 181 more, 0 differ.
- K-form: 17 compiles that declined a stepped build are byte-identical to K-form from the start and to today, two of them refusals (coordinator; critics had not run it).
- Section 2's table, 3.4, the census counts, the compile-work figures and the 9,500 answers reproduce. The block bound of the cost function holds. 26 free bits is right.
- All functions and tables the design names exist on main; its lists of moved sabotage rows are placed right.
- Not probed: `-futf-check`, `-fstartpos-guard=align`, `rx_next_n`, the index arm's answers, `--emit-ir`; soundness's pools did not use `--ucp`.

## By id

MEASUREMENT 1 to 6: E (taken). 7: E, expected stop. 8, 10: E, minor. 9: E, DOC. SOUNDNESS 1, 4: F14; 2: F2; 3: F16. SIMULATE 1: F4; 2: F1; 3: F6; 4: F7; 5, 6, 8: F9; 7: F8; 9, 10: F19.
PREMISE 1, 9: F19 (9 also F18); 2: F5; 3: F8; 4: F7; 5: F10; 6: F9; 7, 8: F16; 10: F11, F17. READY 1, 7: F4; 2, 10, 14: F12; 3: F13; 4: F3; 5, 6, 13: F14 (13 also F17); 8, 9, 11: F15; 12: F16. None rejected.

## Freeze drift

Main moved 19ad2d45b to 6a9b4681e: the scratch remover and D48 addendum 1, no change under `src/`, to D227, plan.md or the note. The subject branch moved to 5a26da729 (timing scripts only). Between T and the build commit lane oom2 changed 62 files; the names the design cites survive, line numbers in compile.c have shifted.

## General form, and advice

- The return is one cell of "about to be refused: compile once more with the smallest position's cells". K244 (the refusal set differs by `--tune` today) asks for that general case, so weigh the two together before U5.
- For U5, whose switch and refusal promise are a contract, a spec-first test author (D27) is worth its cost.

## Rulings (main, 2026-12-23)

Verdict accepted: no build go. One revision (lane wclassdesign2) after tonight's three timings, then a re-check of what it changes.
- **F1, F5, F8 FIX-NOW, by the critic's general form:** one question for every walk, "does the front already serve this pattern as fast as today's walk?", asked by a predicate that builds nothing. The yield is not read where it makes a size position ship the larger file.
- **F2** filed as K245, repeated by main; fixed on its own with K242 (lane charstart), before U5.
- **F3, F4, F6, F11, F12, F13, F14 (a) to (c), F15, F16, F17, F19 FIX-NOW** as proposed. F4: weigh K244's general return first ("about to be refused for size: compile once more with the smallest position's cells"); this feature's return is then one cell of it.
- **F7:** ruled after the timing's index arm is read. Main's lean is the coordinator's: the set test (P-1) before `preferred`.
- **F9 FIX-NOW** for the claims and for a stated answer to "stepped is larger"; the floor's cliff and F14 (d) **PLAN**, as lines in [WIDE-CLASS-STEP].
- **F10** goes to the owner with tonight's numbers, as one plain example.
- **F18 ruled before any data:** the shrink reads the `.c` file alone, the `.h` left out (94e8d6ca2).
- The four numbers are main's proposal and the owner ratifies the column (F11, D103).
- Process changes: all three accepted.
