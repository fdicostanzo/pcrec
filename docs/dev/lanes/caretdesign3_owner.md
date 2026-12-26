# For the owner: a `^` on only some branches

A pattern such as `(?:^|\s)foo` has `^` on one branch only. Today pcrec tries a match at every position of the text for it. The proposal gives it the search most patterns already have: one pass forward to where a match ends, then back to where it starts.
The answers stay the same. Patterns that begin with `^` as a whole keep today's code to the byte.
All figures are counted instructions on trial copies, not times. Of the feature nothing is built. The change to the way back that you already granted is built and is not asked again here.

**What gets faster**

- Ordinary text: about 0.4 of today's work for the typical pattern of this kind in our lists (54 of them); `(?:^|,)x` takes an eighth. 10 of the 54 gain nothing there.
- `(?:^|b)[a-c]+\d` on 16 KB of the letter `b`: from 1,074 million instructions to 131 thousand. Today's work grows with the square of the text; the new search grows with its length.
- Asking "does it match exactly here?": `(?:^|,)[a-c]+\d` on 256 KB goes from 5.2 million instructions to 103. Where the needed byte is missing it can also cost far more; see the table.

**What gets slower**

| text | pattern | times today's work |
|---|---|---|
| one match covers the whole text: the worst we found, not a proved limit | `(?:^\|\W).*=\d(?:$\|\s)` on `=a=a=a...=7` | 8.9 (UTF-8: 5.6, `(?:^\|\s)\w+\s[0-9](?:$\|\s)`) |
| many long matches, one a line of 78 characters | `(?:^\|\W).*=\d(?:$\|\s)` | 7.6 |
| many short matches, back to back | `(?:^\|,)\w+\s[0-9](?:$\|\s)` | 3.2 |
| no match, the end of the pattern missing | `(?:^\|x)q[^;]*;(?:$\|\s)` | 3.4 |
| a text of blank lines | `(?:^\|\n)\s*(?:\n\|$)` | 4.8 |
| a CSV file, quoted fields of 80 characters | `(?:^\|,)"[^"\n]*"` | 1.8 (UTF-8: 3.2) |
| a CSV file, short fields | `(?:^\|,)[^,\n]*` | 1.8 |
| the very short text ` foo ` | `(?:^\|\s)foo(?:\s\|$)` | 2.4: 555 instructions, not 227 |
| asking "does it match exactly here?" where a byte the pattern needs is missing from the rest of the text | `(?:^\|x)[a-z]*;` on `xxx...` | 138 (UTF-8: up to 180, `(?:^\|\W).*[éè]\d(?:$\|\s)`); none of the 54 listed patterns, tried in the byte encoding |
| ordinary text, the worst of the 54 | `(?m)(\n^)` | 1.2; 6 of 107 readings are over 1.05 |

- None of the ratios for a search grows with the length of the text; the one for "exactly here" rises up to about 128 KB and then stays. For the 54 patterns, the worst text of each costs 1.3 times at the median and 3.0 at most.
- The cause is known: where a match is long it is read twice, forward and back, and the forward pass asks more questions at each character than today's code does.
- **Code size:** the typical pattern of our lists grows by 12 % (UTF-8: 22 %), the largest by 62 % (UTF-8: 105 %). Short patterns grow by about half (UTF-8: 64 %), at most to 2.6 times.
- **Compiling** takes about 1.4 times the instructions, at most 5.4. Where the new search turns out too big, today's is built after all, and compiling takes up to 9 times as long. In time that is small: 37 to 191 thousandths of a second for the largest firewall rule, and a third of a second for the slowest we tried.

**The off switch.** `-fno-one-pass-caret`, for each pattern. It brings back exactly the code pcrec writes today for that pattern. The tuning guide will say when to try it: when more than about a quarter of your text lies inside matches, or when the pattern's fixed word is frequent in it. The generated file says which search it has.

**Before the feature is turned on it is timed.** The timing would have to confirm three things: the 0.4 on ordinary text; that each text named in the table costs no more than its own figure plus a quarter; and that no other text costs more than the largest figure of its kind plus a quarter. The quarter is there because counted instructions are not time. Anything above comes back to you.

**The work, in order:** two clean-ups that change no output (the question "is there a `^`?" becomes two questions and a table; the rule for splitting a pattern asks what it means instead of which search was chosen); three pieces that also change nothing until a test switch turns them on (one shared forecast in place of three, the second compile, the new search itself); the timing; then the feature, its switch and the guide.

**The question, `caret-price`:** may this be built, on by default as you ruled, knowing that a text covered by one match, or by long matches, can cost about 9 times today's work, and that asking "exactly here?" can cost well over 100 times today's where the needed byte is missing?
We lean to yes: the large losses need a text that is mostly matches, or that question asked in vain, the switch undoes them, and on ordinary text the typical pattern does about 0.4 of today's work. If no, today's search stays as it is.

---

**Added 2026-12-26, after the code review of the built search.** The new search is built and still off; the page above was written before that. In one sentence: on ordinary text a few patterns of a shape we made up for the test cost about twice today's work, and one in UTF-8 up to 3.3 times (its match covers most of the text), where the table above names 1.2 as the worst of the 54 listed ones.

- **Ordinary text, 270 made-up patterns** (200 in the byte encoding, 70 in UTF-8). Over 1.2 plus a quarter:

  | text | pattern | times today's work |
  |---|---|---|
  | a CSV file, many short matches | `(?:^\|,).*?\d\b` | 2.1 |
  | a CSV file, many short matches | `(?:^\|,)"(?:[^"\\]\|\\.)*"(?:$\|,)` | 2.1 |
  | a CSV file, matches of a line | `(?:^\|\b)\d.*(?:$\|,)` | 1.6 |

  Counted by how much of the text is matches, as the table does, all three are inside its limits (3.2 for short matches, 7.6 for long ones). A fourth row stood here, `(?:^\|\b)(#(?:[^"\\]\|\\.)*\d)(?!\w)` on our tuning guide, 1.8, "no match": that call gives up, today as with the new search; see "corrected" below.
- **Ordinary text in UTF-8 reaches 3.3** (added after the second review): `(?:^\|\b)"[^é]*=` on one of our C source files; 3.0 on the tuning guide, 1.7 in the byte encoding. One match covers most of such a text, so it is of the first kind of the table (UTF-8: 5.6) and inside it. The cause: the text is read forward and then back, and in UTF-8 the generated code has no quick skip over the characters inside the quotes, in either direction. The byte version has it; with it taken out by hand that one costs 3.3 too.
- **No match, UTF-8: corrected.** This page said that two made-up patterns with an `é` pass the table's figure for that kind (4.2 and 4.0 against 3.2 and a quarter). Both are calls that GIVE UP: `(?:^\|[;:])([!?][^;\n]*é)(?m:$)` and `(?>^\|/)://(?:[^"\\]\|\\.)*é(?:$\|,)` reach the matcher's step limit and return its error code (the first from 4 KB on), in today's code and in the new search alike. They are not "no match", and the table has no figure for them; the new search takes up to 4.2 times today's work to reach the same error. Where the 270 patterns do answer "no match", the largest figure is 3.3 (UTF-8: 1.8), inside the limit. No search on a text named in the table at the top gives up.
- **A loss the page did not name was found and closed.** A pattern that ends at the end of the text, such as `(?:^\|\s)#(\w+)$`, was read from the end; on a text that is all its own tail without the `#` that cost up to 187 times today's work. Such a pattern is now read forward, as today, after asking whether the `#` is there: 1.0 times. The price: on ordinary text it costs 0.01 to 1.0 of today's work, where reading from the end cost next to nothing.
- **The figures above, taken again on the built search:** one figure of the page is worse, the code size of short patterns in UTF-8: at most 2.7 times (the page says 2.6). On ordinary text the typical one of the 54 patterns costs 0.35 (was 0.38), the worst 1.2 as before.
