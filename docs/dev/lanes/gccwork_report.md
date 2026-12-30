# Lane gccwork: why gcc works long on the group step
2026-12-29, opus. Measurement only: no line of `src/`, `cli/`, `lib/`, `memfn/` or `tests/` changed. Rulings applied: R-1, R-BOX.
"Work" is gcc's own user instructions in millions (M), `gcc -O2 -c` of the whole artifact, gcc 15.2, x86-64. The manager's figures reproduce: 72,777 M, 5,266 M at -O1, 486 M without groups.
## Answer
**Why is it slow, when jumps are bread and butter?** Jumps are cheap for gcc; jumping BACK into the middle of code it has already read is not. gcc reads the function front to back and notes what each value equals. A state first seen with one way in is noted as "the position here is the one from there". A later jump back into that state proves the note wrong, and gcc starts again from that state. In `(a|b)*a(?:a|b){9}` every state can be reached from every other, and half of the 1,024 are entered from behind: gcc starts again about 512 times. At -O1 it makes one pass and never starts again. The manager's guess is right.

**Can the emitted C avoid it?** Yes, without slowing the walk: enter the walk through one `switch` that names every state. Each state then has two ways in from the start, so gcc makes almost no false note: no block is read more than three times.

| `(a\|b)*a(?:a\|b){N}`, states | today's default (backtracking) | group step as it is | with the entry switch | as a table |
|---|---|---|---|---|
| N = 7, 256 | 828 M | 6,333 M | 2,408 M | 549 M |
| N = 9, 1,024 | 876 M | 72,778 M | 10,302 M | 711 M |
| N = 10, 2,048 | 938 M | 271,290 M | 24,637 M | 920 M |

**Does it matter for real patterns?** Hardly. Of 449 patterns of our tests and pcrec-bench that get a group step, 439 cost gcc LESS than today's artifact (middle: half). Ten cost more, four more than twice, and those four are three made-up shapes. The one with the knot is this example, in the tests twice.

**What is the objective limit, and how does a user turn it up?** Two hard numbers exist: states, and bytes of C (500,000, `--max-emit-code-bytes`). The bytes stop a large walk first, at about 2,300 states. From 256 states on, the work I saw stays under about 0.1 M times the SQUARE of the states, so the two numbers do bound it: the worst that passes today is about 340,000 M, near a minute of gcc. The state limit has a gap: where the pattern has its own match-here machine it is 4,096, and no option raises it.
**I recommend:** no limit on compile time; one state limit of the group step's own, with an option; the entry switch for walks of 256 states or more, gcc only, when step T3 makes the group step a default. Nothing is urgent before that.
## Cause
Scripts: `docs/dev/lanes/gccwork_evidence/`. gcc's own statistics (`-fdump-tree-fre1-stats`) on the walk of N = 9, first value-numbering pass (FRE):

| | block visits | visits a block | most for one block |
|---|---|---|---|
| -O1 | 4,103 | 1.0 | 1 |
| -O2 | 1,179,444 | 287 | 512 |
| -O2, entry switch | 10,258 | 1.6 | 3 |
| -O2, entry by a table of labels | 5,128 | 1.0 | 1 |

By shape, one bare function of n states (`shapes.py`, `shapes.txt`), work in M:

| shape | n = 256 | 512 | 1,024 | visits a block at 1,024 |
|---|---|---|---|---|
| tree, or ladder (forward jumps only) | 1,169 / 1,289 | 2,552 / 2,651 | 5,128 / 5,585 | 1.0 |
| knots of 64 states in a row | 1,997 | 4,003 | 8,820 | 15.7 |
| one knot, 2 ways out | 3,773 | 12,299 | 44,154 | 230 |
| one knot, 8 ways out | 3,297 | 8,392 | 22,139 | 87 |
| straight chain | 3,231 | 11,109 | 34,005 | 1.0 |
| each state on, or back to the first | 5,125 | 18,152 | 72,481 | 1.4 |

- **The size of one knot counts, not the size of the function**: sixteen knots of 64 cost a fifth of one of 1,024. More edges do not make it worse.
- **There is a second cause**, the last two rows: a long chain. State 1,000 stands behind 999 tests of the same position, and several passes (jump threading, value ranges, dominators) carry all of them along. A real pattern of it: `(?:(a{1,1000})b)*c`, 1,002 states, 84,847 M; `{1,2000}` 339,554 M, and in a second run beside other work it passed my 60 s limit. -O1 does not cure this one (26,352 M). Runs without a choice are already one step (r418 F1).
- What was refuted: hiding the position from the compiler leaves the knot as it is (72,360 M); keeping it in memory makes it worse (223,675 M).
- clang has no such restart (11,063 M at N = 9) and has bad cases of its own: nginx costs it 246,364 M WITHOUT groups, so the search does that, not the group step.
- **Stop rule:** only gcc 15.2 is installed, so I cannot say whether other versions do the same. -Os and -O3 do (72,759 and 72,918 M).
## Ways to write it
Same artifact, only the walk changed (`variant.py`, `forms.py`). N = 9 beside `(?:(a{1,1000})b)*c`; walk cost = instructions a match of the whole find-all, against the form of today, gcc.

| form | gcc's work, M | clang's, M | object bytes | walk, N = 9 / count / middle of the 28 |
|---|---|---|---|---|
| as it is | 72,778 / 84,847 | 11,063 / 22,984 | 66,204 / 73,517 | 1 |
| **entry switch** | 10,302 / 17,398 | 7,866 / 5,157 | 94,428 / 82,221 | 1.01 / 1.00 / 1.01 |
| entry by a table of labels | 7,815 / 7,257 | 8,822 / 7,034 | 77,372 / 84,333 | 1.03 / 1.05 / 1.05 |
| position hidden (empty asm) | 72,360 / 13,344 | 6,666 / 10,419 | 66,620 / 74,221 | 1.01 / 1.04 / 1.00 |
| functions of 64 states | 7,554 / 12,032 | 3,696 / 3,675 | 91,162 / 65,699 | 1.83 / 1.01 / 1.00 |
| `switch` on a state number in a loop | 38,499 / 40,603 | 12,925 / 15,582 | 89,596 / 95,277 | 1.15 / 1.24 / 1.00 |
| table | 711 / 3,002 | 661 / 4,877 | 50,718 / 79,079 | 1.43 / 1.44 / 1.57 |
| `optimize("O1")` (measuring tool only) | 5,466 / 26,352 | no effect | 83,146 / 73,523 | 1.01 / 1.00 / 1.01 |

- **Groups:** every form gives libpcre2's groups. As it is, entry switch, `switch`, table and functions of 4: 71 named, 28 large, 693 family and 111 corpus patterns, 2.49 million matches each; the others: named and large (`groups.txt`; its FAIL lines say only that another form has other text). In a compound with several walks the table form left the text unchanged.
- **The attribute is out** (R-1). The 15.2.0 manual says it too: "The optimize attribute should be used for debugging purposes only. It is not suitable in production code." ([Common Function Attributes](https://gcc.gnu.org/onlinedocs/gcc-15.2.0/gcc/Common-Function-Attributes.html)). Switching off only the value-numbering passes does nothing for the count (81,458 M).
- **The price of the entry switch:** the number it reads must be hidden from gcc by one empty `asm`; the object grows by 12 to 43 % on the large walks; small walks gain nothing (the 28: work 1.03, at most 1.21). It works by how gcc's pass works today: a later gcc could undo it, and then the work is back, the answers stay right. **Not for clang:** `^(.*) - (.*) \[(.*)\] ..` with 55 states goes from 1,759 M to 52,684 M there, and two walks get slower (N = 9: 1.25, N = 10: 1.46).
- **The table** is the cheapest to compile everywhere in gcc and the only form whose work barely grows; the find-all costs 1.4 to 1.6 times as much (at most 2.1). It is the answer if walks of many thousand states are ever wanted. One clang run of it passed 60 s (55 states, 49 registers).
**Real patterns** (`real.py`, `real.tsv`): all 5,766 patterns with a parenthesis, no sample; 449 distinct ones get a group step, 15 of them pcrec-bench's.

| gcc's work, M | middle | 90 % | 95 % | 99 % | most |
|---|---|---|---|---|---|
| tests (434): today / group step | 876 / 424 | 1,578 / 667 | 1,826 / 741 | 5,336 / 4,574 | 32,480 / 73,236 |
| bench (15): today / group step | 1,123 / 426 | 2,616 / 2,220 | | | 16,507 / 9,326 |

435 of the 449 have under 64 states, six have 256 or more. The worst ten a person would write (group step, today, states): a date and time spelled out by month 9,326, 16,507, 392; nginx error line 7,683, 5,336, 163; access log with `.*` 2,296, 1,363, 55; user and password 2,220, 2,616, 80; `(\p{Lowercase}+)(\p{Uppercase})` 1,995, 1,464, 169; `(\w+)=(\w+)` in UTF-8 1,462, 2,112, 4; `(\w+)@(\w+)` the same; `(\w+)=(\d+)` 1,459, 2,047, 4; `^(.+)\W(.+)..$` 1,326, 1,653, 72; ISO date 789, 1,403, 26.
## The limits
What stops the group step under `--engine=dfa` (`ceiling.sh`, `ceiling.txt`):

| limit | default | binds where | option |
|---|---|---|---|
| bytes of C outside tables | 500,000 | knots and counts at about 2,300 states (some 210 bytes a state); nginx-like at about 1,500 | `--max-emit-code-bytes` |
| states, pattern searched from each start (`^`) | 10,000 | after the bytes are raised | `--max-dfa-states-goto` |
| **states, pattern with its own match-here machine** | **4,096** | **`(a+)x*b{5000}c` with default options** | **none** |
| state-set elements | 48,000,000 | `^(a\|b)*a(?:a\|b){12}` once the bytes are raised | `--max-subset-elems` |
| table entries (states x classes) | 2,000,000 | not reached here | none |

- **The 4,096 is reachable, and it refuses a cheap walk.** `(a+)x*b{5000}c` compiles without groups; with them it is refused for "4096 states", although its walk would be 4 states and 479 bytes of C (the same pattern behind `^` shows it): the limit counts states before runs are joined. `--max-dfa-states-goto=1000000` changes nothing. `docs/spec/limits.md` §3.3.3¶2b says "the same ceilings", but §3.3.1's table does not list this one.
- **Five patterns of the 5,766 are refused for the group step's limits**, all made up (`refused.txt`): two by bytes, three `{4000}` counts by the 4,096.
- **Proposed:** one limit of the group step's own for both kinds of pattern, 10,000 states, raise-only, `--max-group-states=N`, named in the refusal. The bytes stay the bound that keeps gcc's work down.
- **Compile time needs no limit of its own.** States and bytes are counted before gcc runs and already bound it (worst seen, about 0.1 M x states squared; with the entry switch 82,929 M at 2,002 states). A user who raises the bytes accepts the square: N = 11, 4,096 states, passes 60 s as it is, 63,964 M with the switch.
- **For T3**, where today's program is the alternative, the question is choice, not refusal: 443 of the 449 have fewer than 256 states, and 256 is where a knot starts to cost several times today's artifact (6,333 M against 828 M).
- **Not measured:** seconds (an evening box), other gcc versions, arm64, memory of gcc.
**Patterns for the suite** (none gives a wrong answer): `(a+)x*b{5000}c` (refused, no option), `(a+)x*b{4000}c`, `(?:(a{1,1000})b)*c`, `(?:(a{1,2000})b)*c`, `(\w+)=.{0,10}(\d+)`, `(\w+)\W+(?:\w+\W+){0,5}(\w+)`, `(\w+)[^\n]{0,8}error`, `(\w+) .{0,12}x`.
## STATE AT HANDOFF
STATE: done. Branch lane/gccwork. Last rulings applied: R-1 and R-BOX. OWED: none. Nothing runs.
