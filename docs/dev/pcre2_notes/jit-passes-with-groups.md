# How many passes PCRE2's JIT makes for a search with capture groups (10.46)

Markers: READ (seen in the source), DOCUMENTED (man page), INFERRED (my reading between lines). Unless said otherwise, the description is of 8-bit, non-UTF, complete-match (not partial) JIT code for an unanchored pattern with default optimizations.

## Answer

There is no DFA, no reverse scan and no separate capture pass. (READ, pcre2_jit_compile.c:13517-13605)

- Job 1, finding a candidate start, is a forward scan loop built into the generated function, ahead of the match code.
- Jobs 2, 3 and 4 are one and the same pass: an ordinary backtracking match run forward from the candidate. The match start is the candidate itself, written down before the match begins. The match end is wherever the cursor stands when the pattern succeeds. Group boundaries are stored as the cursor passes them.
- On failure the same function moves to a later start and goes back to the scan.
- On success the stored pointers are converted to offsets and copied into the match data. That walks the list of groups, not the text.

So in the good case the bytes before the match are read by the scan, and the bytes of the match are read once by the matching code (plus the re-reads listed near the end). The scan is a distinct inner loop; everything else is one walk.

## The steps in order (READ, pcre2_jit_compile.c:13487-13690)

1. On entry, all group slots are marked unset (pcre2_jit_compile.c:3432-3469).
2. The start search advances the cursor to a candidate.
3. If the minimum match length no longer fits between the cursor and the end, the answer is "no match" at once.
4. If a required later code unit is known, a look-ahead may search for it (see below).
5. The cursor is saved as the start of group zero. (If the pattern has \K, the attempt start is kept separately and \K overwrites the reported start.)
6. The match code runs. At its end, an end-anchored option is checked, then the empty-match rules if the pattern can be empty.
7. On success the result is copied out (pcre2_jit_compile.c:3599-3694). The return value is one more than the highest group that is set.
8. On failure the backtracking code unwinds. When nothing is left, the cursor is set to the failed start (or further, see "Restart point"), moved one character on, and control returns to step 2.

pcre2_jit_match itself only fills in an argument block and calls the generated function (pcre2_jit_match.c:80-199). In UTF mode, pcre2_match (not pcre2_jit_match) first validates the subject, which is an extra pass unless PCRE2_NO_UTF_CHECK is given or invalid UTF is allowed (READ, pcre2_match.c:7008-7070).

## When group positions are written, and what is saved

The common case is a capture group that nothing inside the pattern refers to (no backreference, no condition on it, not a possessively repeated group, no callouts in the pattern). (READ, pcre2_jit_compile.c:1146-1300 for which groups are excluded; 9661-9671 and 9989-9994 for the writes)

- At group entry the old start and end of that group (two words) are pushed on the backtrack stack, and the current cursor is written straight into the group's final start slot.
- At group exit the cursor is written straight into the group's final end slot. Nothing else is done there for a plain group.
- Backtracking out of the group pops the two words and restores the old pair (pcre2_jit_compile.c:12484-12495).
- A group with several alternatives also pushes which alternative was taken; a repeated group also pushes the cursor on each iteration.

So positions are written during the match, at entry and at exit, not reconstructed at success. Between entry and exit the slot pair is temporarily inconsistent (new start, old end), which is harmless because nothing reads it then.

For a group that is referred to inside the pattern, entry only records the start in a private scratch slot (saving its previous value), and at exit both start and end are written together, after pushing the old pair (READ, pcre2_jit_compile.c:9296-9319, 9672-9678).

Test: the pattern `(\d+)x|(\d+)` on "12y" reports group 1 unset and group 2 at 0 to 2 (restoration after the first alternative fails). The pattern `(a)(b)?` on "a" returns 2.

## Greedy single-character and class loops

Three shapes, all READ from pcre2_jit_compile.c:10536-11272 (forward) and 11774-11866 (backtracking), except where marked.

### A. The loop is possessive (written so, or auto-possessified)

A tight loop reads one byte, tests it and advances until the test fails; the cursor then steps back over the failing byte. No state is saved and there is no give-back (pcre2_jit_compile.c:11095-11169). A plus form additionally fails if nothing was consumed.

Auto-possessification is what produces this when the loop and what follows cannot share a character. The man pages say that it makes the a+ in a+b possessive, that it usually applies to character repeats at the end of a pattern as well as internally (their example: the digit repeat ending the pattern a\d+ is compiled as possessive), and that PCRE2_NO_AUTO_POSSESS or PCRE2_AUTO_POSSESS_OFF disables it (DOCUMENTED, pcre2api.3:915-926, 1893-1910 and 4400-4405; the compile step calls it at pcre2_compile.c:10845-10866). The routine that decides is in a file that is not in the reference copy. So a trailing repeat such as the `(.*)` of the second example becoming possessive is DOCUMENTED in general (INFERRED that the closing group parenthesis does not prevent it). That the routine looks past the closing parenthesis of a capture group to a following literal (so that `\d+` in `(\d+)-`, `\w+` in `(\w+),` and `\w+` in `\[(\w+)\]` all become possessive) is INFERRED; a pcre2test bytecode listing would settle it. The match results are the same either way.

### B. Greedy, give-back possible, and the very next item is a single literal character

This applies when the repeated item is a class, a type such as \w, \d or dot, or a negated character (not a plain repeated literal), and the next item is a literal with nothing in between, not even a group boundary. A caseless literal qualifies only if its two cases differ in one bit, or it has no other case. (READ, pcre2_jit_compile.c:10758-10887)

- The loop runs forward byte by byte. At each position it asks "is this byte the following literal?" and, if so, remembers the position; it keeps the earliest and the latest such positions.
- It saves no state per byte: two words for the whole loop.
- When the class stops matching, the cursor jumps to the latest remembered position, the literal is treated as already matched (stepped over, not tested again), and the rest of the pattern runs.
- Give-back walks backwards byte by byte looking for the previous occurrence of the literal, stopping at the earliest remembered one. A position not followed by the literal never reaches the rest of the pattern.
- If no occurrence was seen, the loop fails.

### C. Greedy, give-back possible, anything else follows (class, group boundary, assertion, end)

The loop runs forward byte by byte, saving nothing per byte; two words are kept (where give-back must stop, and the current end). Each give-back steps the end back one character, stores it, and re-runs the rest of the pattern. No following character is consulted. (READ, pcre2_jit_compile.c:10889-11001 and 11826-11857)

A special case: greedy dot-all `.*` outside UTF does not read the bytes at all; it sets the cursor to the subject end and gives back one at a time, even when a literal follows (READ, pcre2_jit_compile.c:10698-10719). Lazy repeats are a different scheme and were not examined.

So for the two loop questions: a class followed by something it cannot overlap is, if auto-possessified, shape A (entered byte by byte, nothing saved, no give-back). A class followed by an overlapping literal is shape B (skips give-back positions by the literal) or, across a group boundary, shape C (does not).

## Restart point after a failure

READ, pcre2_jit_compile.c:1371-1745 (selection), 13553-13555 and 13657-13680 (use).

If the first variable-width thing in the pattern is an unbounded single-character or class repeat (it may sit inside plain capture groups, as `\w+` and `\d+` do in the examples), the generated code records where that run ended. When the attempt fails, the next attempt starts one character past that run end, not one past the previous start. So the leading run is traversed once, not once per start inside it.

A few later unbounded repeats get a weaker version: each remembers how far it got, and a later attempt that reaches it at or before that point fails immediately (READ, pcre2_jit_compile.c:10573-10574). All of this is off for anchored patterns or with start optimizations disabled.

Test: `(\w+),(\w+),(\w+)` on "ab,cd;ef,gh,ij" matches 6 to 14 with groups 6-8, 9-11, 12-14. Attempts begin at 0, 3 and 6 only; offsets 1 and 4 are never tried (visible in speed, not in the result).

## What the start search uses, and whether bytes are read again

Chosen once at JIT-compile time, first that applies (READ, pcre2_jit_compile.c:13523-13533):

1. A scan of the pattern's fixed-width prefix, over a small fixed number of positions, collecting which code units each position allows (pcre2_jit_compile.c:5741-6230). From it, on hardware with vector support, two positions a short distance apart, each allowing at most two units, are searched as a pair (pcre2_jit_compile.c:6251-6297). Otherwise either a Horspool-style skip table over a run of several constrained positions plus one checked position, or a search for one position's one or two units (pcre2_jit_compile.c:6385-6611).
2. A known first code unit (with its other case when caseless).
3. A start-of-line condition: search for the newline.
4. A set of possible first bytes (a bitmap from the study step, pcre2_study.c:1929-2030): one byte at a time, tested by range compares or a table lookup (pcre2_jit_compile.c:6807-6877).

The prefix scan does not follow a repeated type such as `\w+` or `\d+` (repeated literals are followed), so both example patterns begin with an open-ended item and, by my reading, fall to case 4: scan for a first word character, or a first digit (INFERRED from pcre2_jit_compile.c:5828-6230; confirm with pcre2test's pattern information output).

Re-reading: the search only positions the cursor at the candidate start, backing off by the checked offset. The match then reads every byte again from the candidate, including those the search inspected. No result of the search is carried into the match. (READ for the byte-at-a-time loops, pcre2_jit_compile.c:6299-6383; INFERRED for the vector kernels, whose file is not in the copy)

Required-code-unit look-ahead (READ, pcre2_jit_compile.c:6879-6953): when the pattern has a necessary last code unit (the comma in the first example) and the remaining subject is shorter than a fixed, large bound, the code searches forward from the candidate for that unit. It remembers where it found it and does not search again until the start passes that point. If it is absent, the whole call returns "no match". The match later reads those bytes again. For longer subjects the look-ahead is skipped.

## Bytes that can be read more than once

- Bytes checked by the start search, read again by the match.
- The stretch scanned by the required-unit look-ahead.
- Give-back in shape B (walking back looking for the literal), and the rest of the pattern re-run after any give-back.
- Text revisited by later start positions after a failed attempt.
- UTF validation by pcre2_match, when it applies.

## Worked second example

`(\d+-\d+) \[(\w+)\] ([^:]+): (.*)` on "10-20 [info] app: started" matches 0 to 25 with groups 0-5, 7-11, 13-16, 18-25. If the auto-possess inferences above hold, the match is a straight run: every loop is possessive, no loop pushes anything, and only the four groups push their old pairs. The `[^:]+` loop stops at the colon by its own class test.

## Not checked

The vector search kernels, the generator of the code that tests one character against a class, and the auto-possessification routine (their files are not in the reference copy). Partial matching, UTF and UCP variants, lazy repeats, repeated groups in detail, and pcre2_dfa_match (which the JIT does not serve). Nothing was run.

## Cited by

(none yet; the manager fills this in when code leans on the note)
