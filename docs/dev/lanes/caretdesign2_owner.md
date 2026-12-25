# For the owner: a `^` on only some branches

A pattern such as `(?:^|\s)foo` has `^` on one branch only. Today pcrec tries a match at every position of the text for it. The proposal gives it the search most patterns already have: one pass forward to where a match ends, then back to where it starts.
The answers stay the same. Patterns that begin with `^` as a whole keep today's code to the byte.
All figures are counted instructions on trial copies, not times. Nothing is built.

**What gets faster**

- Ordinary text: about 0.4 of today's work for the typical pattern of this kind in our lists (54 of them).
- `(?:^|b)[a-c]+\d` on 16 KB of the letter `b`: from 1,074 million instructions to 131 thousand. Today's work grows with the square of the text; the new search grows with its length.
- A second, separate change helps patterns without `^` too. `\bkey=[a-z]+[^#]*d\b` on 256 KB with one match at the end: from 4.5 million to 25 thousand. The search jumps to `key=`; today the way back does not stop there and reads the whole text again.

**What gets slower**

- Where one match covers most of the text, each match is read twice: **up to about 9 times today's work**, the worst we found and not a proved limit. That one is `(?:^|\W).*=\d(?:$|\s)` on `=a=a=a...=7`. More common shapes: a text of blank lines with `(?:^|\n)\s*(?:\n|$)`, 4.8 times; a CSV file with short fields, 1.8; with long quoted fields, 1.8, or 3.2 in UTF-8.
- Matches back to back: up to 5.5 times. A fixed word that is frequent in the text: usually 1.3 to 2.5, at worst 4.8. A text without a character the pattern needs: up to 3.6.
- None of these grows with the length of the text. Over the 54 patterns of our lists, the worst text for each costs 1.27 times at the median and 3.0 at most.
- Very short texts: ` foo ` with `(?:^|\s)foo(?:\s|$)` takes 555 instructions instead of 227.
- The compiled code grows by about a tenth at the median, to a little over double for a short pattern. Compiling takes about 1.4 times the instructions, at most 5.6; up to 9 times where the new search turns out too big and today's is built after all.
- The second change costs some patterns without `^` a little: 15 of the 390 it touches lose more than 5 % on their worst text, the largest 16 %; on ordinary text the largest loss is 7 %.

**The off switch.** There will be one, `-fno-one-pass-caret`, for each pattern. It brings back exactly the code pcrec writes today for that pattern. It does not undo the second change; the existing `-fno-req-handoff` does, but it also gives up the jump. The tuning guide will say when to try the switch, and the generated file says which search it has.

**Your exception is not needed.** You ruled that no pattern is an exception if the way back can stop where the jump landed. It can: the pattern that would have cost 288 times costs 1.85.

**Before the feature is turned on** it is timed, with CSV texts among others, against limits written down beforehand. A loss larger than you were shown here comes back to you.

**The work, in order:** the second change (small); two clean-ups that change no output (small to medium, small); the new search, built but not turned on (large); the timing; then the feature, its switch and the guide.

**The question, `caret-price`:** may both changes be built, on by default as you ruled, knowing that a text covered by one match can cost up to about 9 times today's work and that the second change costs a few patterns up to 16 %?
We lean to yes: the large losses need a text that is mostly one match, the switch undoes them, and the gains are on ordinary text. If no, today's searches stay as they are.
