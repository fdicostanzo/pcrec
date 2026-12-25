# For the owner: a `^` on only some branches

A pattern such as `(?:^|\s)foo` has `^` on one branch only. Today pcrec tries a match at every position of the text for it. The proposal gives it the search most patterns already have: one pass forward to where a match ends, then back to where it starts.
The answers stay the same. Patterns that begin with `^` as a whole keep today's code to the byte.
All figures are counted instructions on trial copies, not times. Of the feature nothing is built. The change to the way back that you already granted is built and is not asked again here.

**What gets faster**

- Ordinary text: about 0.4 of today's work for the typical pattern of this kind in our lists (54 of them); `(?:^|,)x` takes an eighth.
- `(?:^|b)[a-c]+\d` on 16 KB of the letter `b`: from 1,074 million instructions to 131 thousand. Today's work grows with the square of the text; the new search grows with its length.
- Asking "does it match exactly here?": `(?:^|,)[a-c]+\d` on 256 KB goes from 5.2 million instructions to 103.

**What gets slower**

| text | pattern | times today's work |
|---|---|---|
| one match covers the whole text: the worst we found, not a proved limit | `(?:^\|\W).*=\d(?:$\|\s)` on `=a=a=a...=7` | 8.9 (UTF-8: 5.6, `(?:^\|\s)\w+\s[0-9](?:$\|\s)`) |
| matches back to back | `(?:^\|x).*=\d(?:$\|\s)` | 5.5 |
| short matches between other words | `(?:^\|x)[a-z ]*zq(?:$\|\s)` | 4.8 |
| the end of the pattern is missing, or there only in part | `(?:^\|x)[a-z]+[0-9](?:$\|\s)` | 4.8 |
| a text of blank lines | `(?:^\|\n)\s*(?:\n\|$)` | 4.8 |
| a CSV file, quoted fields of 80 characters | `(?:^\|,)"[^"\n]*"` | 1.8 (UTF-8: 3.2) |
| a CSV file, short fields | `(?:^\|,)[^,\n]*` | 1.8 |
| the very short text ` foo ` | `(?:^\|\s)foo(?:\s\|$)` | 2.4: 555 instructions, not 227 |
| ordinary text, the worst of the 54 | `(?m)(\n^)` | 1.2; 6 of 107 readings are over 1.05 |

- None of these grows with the length of the text. For the 54 patterns, the worst text of each costs 1.3 times at the median and 3.0 at most.
- The cause is known: where a match is long it is read twice, forward and back, and the forward pass asks more questions at each character than today's code does.
- **Code size:** the typical pattern of our lists grows by 12 % (UTF-8: 22 %), the largest by 62 % (UTF-8: 105 %). Short patterns grow by about half (UTF-8: 64 %), at most to 2.6 times.
- **Compiling** takes about 1.4 times the instructions, at most 5.4. Where the new search turns out too big, today's is built after all, and compiling takes up to 9 times as long.

**The off switch.** `-fno-one-pass-caret`, for each pattern. It brings back exactly the code pcrec writes today for that pattern. The tuning guide will say when to try it: when more than about a quarter of your text lies inside matches, or when the pattern's fixed word is frequent in it. The generated file says which search it has.

**Before the feature is turned on it is timed.** The timing would have to confirm three things: the 0.4 on ordinary text; that each text named in the table costs no more than its own figure plus a quarter; and that no other text costs more than the largest figure of its kind plus a quarter. The quarter is there because counted instructions are not time. Anything above comes back to you.

**The work, in order:** two clean-ups that change no output; three pieces that also change nothing until a test switch turns them on; the timing; then the feature, its switch and the guide.

**The question, `caret-price`:** may this be built, on by default as you ruled, knowing that a text covered by one match can cost about 9 times today's work?
We lean to yes: the large losses need a text that is mostly one match, the switch undoes them, and typical text gets more than twice as fast. If no, today's search stays as it is.
