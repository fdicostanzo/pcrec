# r454 walk-default: the rotated byte loop on by default (R-72, D258), code round

Status: DRAFT, dispositions PROPOSED.
Subject: origin/lane/memfn-r72 at c3218463c. Base: b7e963b89 (an ancestor). Main at freeze and at hand-back: 608bfd26b.
FREEZE DRIFT: the branch moved to d66b89998 during the round; that commit touches only the lane's own report.

## Lenses as run

| lens | model | question | why | caught |
|---|---|---|---|---|
| emitted vs replaced | opus | what is worse or different, at every site and every compiler | emitted C; compiler arms | F2, F3 |
| check adequacy | opus | does each check and row fail for its reason; do other readers still read right | 12 rows, a shape check, other readers | F1, F4, F6, F7, F8 |
| ruling check + contract | sonnet | are code and prose true to the rulings and the spec | D207, D252, D258 | F4, F5, F6, F9 |

Performance was not reviewed (ruled).

## Findings

### F1 (checks-1). Two standing suites go red: the default text has an `#if` inside a working function. CONFIRMED, severity build. Proposed FIX-NOW
- `tests/memfn/routing_shape.py` refuses a conditional directive in any function body except a selector's. Two suites in `make test` read it: `test-memfn-stamps` (`libc_census.py:193`) and `test-memfn-simdfloor` (`simd_floor_check.py:663`).
- Critic's run: `bash tests/memfn/run_libc_census.sh --quick` in the subject tree: rc 1, 38 passed, 2 failed (`\p{L}+[.?!]` and `(?:^|b)[a-c]+\d`: "holds a directive: #if defined(__GNUC__) && !defined(__clang__)").
- Coordinator's check: `routing_shape.check()` is clean on BASE for 5 patterns. On the subject's default it is red for the 4 that take the table walk, and clean with the option forced or denied. `test-memfn-simdfloor` itself was not run; it calls the same function.
- The rule is the owner's: D155 addendum 1, "A function that does work never contains `#if`". Nothing in the subject names D155. D252 and D258 item 2 let "the form's own text" hold the `#if` and do not say whether that reaches into a function body.
- Two ways out:
  - (a) **A file-scope macro with two arms, used once in the body** (the window walk has such a macro). D155 stays as it is, and D252's ruling 1 speaks of macros.
  - (b) **Rule that D258 amends D155 for this block**, and teach `routing_shape.py` exactly these five lines, with planted controls.
- Recommended: (a). Tried by editing the emitted C (`review/fixtrial.py`), 4 patterns, gcc 15.2 and clang 21 at -O2: the disassembly is the same as the subject's default in 8 of 8, the shape rule passes in 4 of 4, and -Wall -Wextra -Werror is clean. Not tried in the kit, nor on the 684 timed rows, which must be compared again.
- (a) needs its own answer on `abi`: it adds a file-scope definition, and D207 counts declarations and layout as scaffolding. It also moves the text that the shape check, G2's census, S6033, S6073, S6074 and S68 quote.

### F2 (emitted-1). The longer text can change the route of an artifact just under a size cap. CONFIRMED, severity doc. Proposed DOC
- The block adds about 295 bytes. Input `review/cap.pat`, re-run by the coordinator: BASE 999,912 bytes, landmark walk kept. Subject: 1,000,207, so the walk is dropped (`size-cap-retry`, scan `unanchored`, 641,923 bytes); with `--size-cap=refuse`, refused. Denied: as BASE.
- Answers stay right. It follows from D252's "a size or a refusal reads the whole text, all arms". tuning.md 2.66¶3 states that rule but not this consequence: one clause.

### F3 (emitted-2). registry.md 6¶8a still says `span-loop` is "the one `pair` row". CONFIRMED. Proposed FIX-NOW (one sentence)
`options.def` has two pair rows; the subject's own table row calls `walk-rotated` a pair.

### F4 (checks-2, rules-6). The owner's note lacks two sentences that the request asks for. CONFIRMED. Proposed FIX-NOW
requests.md ("the loop's shape is protected once it passes") wants the comment to say that a new timing is owed before anyone changes the loop, and that the check reads our text, not what a later compiler does with it. Neither is in `pf_walk_use`'s note, the shape check or S6074. The check and the planted bug are there and work. No check holds the note itself; nothing asks for one.

### F5 (rules-1, rules-5, part of checks-3). The stated reason for the hint is wrong. CONFIRMED. Proposed FIX-NOW
- tuning.md 2.66¶2 says the form without the hint lost its timing because of clang's call path. requests.md R-71 records 32 losing gcc cells, because gcc 15.2 puts that loop behind the function's `ret`.
- S6074's header gives the clang reason too, and the note in `pffind.c` has "keeps the call path". clang no longer reads this arm by default, so a reader could drop the hint as useless: the very edit that S6074 guards against.
- `pffind.c` and `options.def` say "clang loses"; D258 item 4 has 326 cells gained and 274 lost, medians 0.98 to 1.02.

### F6 (checks-3, rules-3, rules-4, rules-7). Comments still describe the earlier state. CONFIRMED. Proposed FIX-NOW
- "OFF by default": S6032, S6034, S6073, S6076, and memfn/NOTES.md's MF_SITE_ABI 32 entry.
- S6073 says no hit-stream site takes the plain arm; S68 says such a site writes only the rotated line, and that S6033 plants "the deny unread". All three are false now.
- memfn.h's history calls the pair row a `deny`.

### F7 (checks-4). G2's census claims more than it reads. CONFIRMED by reading. Proposed FIX-NOW (small)
For an unset site it asks for the rotated line and the three directives, not for the plain line or the order its comment promises. The shape check does see an empty `#else` (planted, red), so nothing is uncovered. Add the plain line, or narrow the comment.

### F8 (checks-5). Nothing in CI sees the preprocessor pick the `#else` arm. CONFIRMED by reading. Proposed FIX-NOW (small)
CI has no clang. The plain loop's answers do run, through the denied arm. A check without clang: `gcc -E -P -D__clang__` of the default equals the deny's, and plain `gcc -E -P` equals the force's (the critic found both equal on 3 patterns).

### F9 (rules-2). The spec and the kit's note cite two reports that are not on main. CONFIRMED. Proposed DOC
`r70why_report.md` and `r71c_report.md` are neither in the subject nor on main. Land them with this change, or cite what does land. The timing results are on lane/r71time-linux only.

## Asked and answered

- **Is it an `abi` event?** No, as the subject claims. D207 steps for entries, symbols, `rx_info`, stamps and scaffolding. The block replaces one statement inside a function and adds no declaration, stamp or comment; the only difference from BASE is the block. Remedy (a) of F1 reopens the question.
- **D252:** no row, condition, option or limit names a compiler (grep of src, cli, lib, memfn). Held.
- **The owner's request (notes, a check, a planted bug):** check and planted bug yes; notes in part (F4, F5).

## PROBED-AND-HELD

- Corpus sweep, 9,727 patterns, byte and utf8, both engines, subject against BASE: denied, 0 differ. Default: 13 entries (byte) and 9 (utf8) differ on the default engine, 0 on the VM.
- Answers: 154 patterns, about 115,000 calls a build, default, forced and denied against BASE, every start and every match, guard page: 0 differences under gcc and clang. 51 patterns clean under ASan and UBSan.
- Warnings: 700 cells (gcc and clang, five standards, -Weverything included): none new in the default text.
- Other compilers, emulated only: clang posing as plain GNU C (rotated arm) and a compiler without `__GNUC__` (plain arm) compile and answer right. The rotated arm needs only `__builtin_expect`, which BASE's text already uses unguarded. Intel's compiler and tcc were not run.
- Sites: one statement of the fact in src; the block never lands in a `#define`.
- Rows: each of the 8 landwalk rows with a reach probe prints on the clean compiler and not on its plant. All 8, and S68, turn the shape check red; clean, it is 125 of 125. S6035, S6036 and S6072 fail their own G2 cases alone.
- Own plants: `#else` arm emptied, hint 0, `!defined(__clang__)` dropped, `#if` inverted, block at every site: all red. Three were green and move no reachable artifact. Arms swapped and `__GNUC__` dropped were not planted.
- Recursion pins: 70720cd74 is an ancestor and the last commit that touches src, cli, lib or the kit's code.

## Completeness by id

emitted-1 F2; emitted-2 F3; checks-1 F1; checks-2 F4; checks-3 F5 and F6; checks-4 F7; checks-5 F8; rules-1 F5; rules-2 F9; rules-3 F6; rules-4 F6; rules-5 F5; rules-6 F4; rules-7 F6.

## Lessons for the guide

- A change that writes a preprocessor line into emitted text runs the directive lint (`routing_shape.py`) before it is delivered, and cites D155.

## Main's rulings (2027-01-01)

- **F1: FIX-NOW, way (a).** The two arms become one file-scope macro, used once in the body. It satisfies both rulings as they stand: D155 addendum 1 (no `#if` in a function that does work) and D252 ruling 1 (the kit may emit macros whose arms differ by compiler). D155 is not amended and `routing_shape.py` is not taught an exception. The macro is named in the kit's own family (`<UP>_MF<h>_...`), defined only where the site uses it, once per site; forced and denied texts stay as they are, without a macro.
- **`abi`: an event.** match_api.md 6¶17 counts "every declaration, comment and macro the artifact carries" as scaffolding. This change is abi **124** (123 is K290's, which lands first; lane walkerc moves to 125), with every reader of the number found by grep.
- **The timing stands only if the code does:** the compile-only comparison runs again on the new tip, 684 rows, gcc against R-71's forced arm and clang against today's default. A row that differs goes back to main.
- **F2: DOC**, one clause in tuning.md 2.66¶3. **F3, F4, F6: FIX-NOW.** **F7: FIX-NOW**, by adding the plain line to what G2 reads.
- **F5: FIX-NOW.** The reason is gcc's layout (the loop behind the function's `ret`), in tuning.md, `pffind.c` and S6074's header. For clang the text gives D258's figures, not "clang loses".
- **F8: FIX-NOW**, the `gcc -E -P` check, both arms, over the patterns the shape check already reads.
- **F9: FIX-NOW** in place of DOC: the two reports land with this change.
- **Also owed by the finding's cause:** `make test-memfn-stamps` and `make test-memfn-simdfloor` are run on the new tip before hand-over.
- **Process change accepted:** a subject that adds a preprocessor line to emitted text has the emitted-text lints run over its movers at setup, and before its lane delivers.
