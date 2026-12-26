# For the owner: a `^` on only some branches, as it was built

You said go on 2026-12-25 to a one-pass search for patterns such as `(?:^|\s)foo`: forward to where a match ends, then back to its start. It is built, tested and still off. It goes on by default only if a timing confirms the page you saw.
All figures are counted instructions of the finished code; none is a time yet. The answers are the same as today's.

**What gets faster**

| pattern | text | today's work = 1 | you saw |
|---|---|---|---|
| the typical one of our 54 listed patterns | our specification | 0.35 to 0.37 | 0.4 |
| the same | a log file | 0.43 | **new**: you saw one text only |
| `(?:^\|,)x` | our specification | 0.12 | an eighth |
| `(?:^\|b)[a-c]+\d` | 16 KB of the letter `b` | 1,074 million instructions become 131 thousand | the same |
| "exactly here?" with `(?:^\|,)[a-c]+\d` | 256 KB of `ab` | 5.2 million become 103 | the same |

**What gets slower** (times today's work; UTF-8 in brackets where it differs much)

| pattern | text | now | you saw |
|---|---|---|---|
| `(?:^\|\W).*=\d(?:$\|\s)` | `=a=a...=7`, one match over the whole text | 8.9 | 8.9 |
| the same | lines of 78 characters, each a match | 7.6 | 7.6 |
| `(?:^\|\n)\s*(?:\n\|$)` | blank lines | 4.8 | 4.8 |
| `(?:^\|x)q[^;]*;(?:$\|\s)` | `xqa;qqqq...`, no match | 3.4 | 3.4 |
| `(?:^\|,)\w+\s[0-9](?:$\|\s)` | `,ab 7 ` over and over | 3.2 | 3.2 |
| `(?:^\|,)"[^"\n]*"` | CSV, long quoted fields | 1.7 (3.1) | 1.8 (3.2) |
| `(?m)(\n^)`, the worst of the 54 on ordinary text | a C source file | 1.2 | 1.2 |
| "exactly here?" with `(?:^\|x)[a-z]*;` | `xxxx...`, no `;` in it | 138 (another pattern: 180) | the same |
| `(?:^\|,).*?\d\b`, made up by a reviewer | a CSV file | 2.1 | **worse** than the 1.2 for ordinary text |
| `(?:^\|\b)"[^é]*=`, made up, UTF-8 | a C source file | 3.3 | **worse**, likewise; one match covers most of it |
| `(?:a(?:c\A)?+)+`, added to our lists since | our specification | 1.3 to 1.4 | **new** |
| `(?:^\|[;:])([!?][^;\n]*é)(?m:$)`, UTF-8 | `;!a a a ...é` | 4.2: the search GIVES UP, today too, and takes longer to say so | **new** |

- **Code size:** the typical listed pattern grows by 12 % (UTF-8: 19 %; you saw 22 %). A short one grows to at most 2.68 times (`(?:^|x)\w+@\w+`, UTF-8). You saw 2.6: **slightly worse**.
- **Compiling:** about 1.4 times the instructions for our listed patterns, at most 5.3 (5.4), and up to 9 where the new search turns out too big: as you saw. **New:** for the reviewer's made-up patterns the typical figure is 2.2 to 2.5.

**The switch.** `-fno-one-pass-caret` will come with the feature. It is all or nothing for each pattern: today's code, whole, or the new code, whole. You cannot keep the new search and today's "exactly here?" in one matcher.

**Programs that mostly ask "exactly here?"** and usually get no: use the switch for those patterns. If the program also searches long texts with the same pattern, compile it twice under two names, one with the switch for the question and one without for the search. That costs a second copy of the code.

**What happens next.** One night run of about six minutes. On, if ordinary text stays at 0.4, each text named here stays within its own figure and a quarter, and nothing else passes its kind's largest and a quarter. Anything above comes back to you with its cause.
