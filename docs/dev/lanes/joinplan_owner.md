# The join on data, in phases that each pay: for the owner

You asked for a plan in which each phase gives something by itself. Here it is. The compiler was not changed.

**The idea.** Every option says, for the pattern in hand, what it can provide: yes, no, or "not known until that machine is built". An option that leaves an answer out does not compile. I tried that with gcc, and it stops the build.

**Your two algorithms, measured.** I listed every possible search for each of our 6,232 patterns that compile. Half have at most six; the worst has 34.

- *Find all paths and take the best:* I built and ran 3,634 of them, for 489 patterns. Compared with choosing one step at a time, the best whole path was over 10 % better on only 2 patterns.
- *Phases that narrow to one path:* this is what I recommend. Each step strikes only what is impossible, never what is merely slower. If something fails late, such as a size limit, that one option is struck and the compile tries again. Today's compiler already does that, on 51 patterns.

The list of all paths is still useful, but for people and tests to read.

**What I did not expect.** On 33 of the 489, some other search we can already write is over 10 % cheaper than today's. An example is `(?<=(?>ab))c`. That is counted in instructions on made-up texts, so it is a lead and not a result. It is a matter of prices, not of this refactor.

**The phases**

| | what it does | what we get | size, in lines | can we stop after it? |
|---|---|---|---|---|
| 1 | asks "what does the fast scan prove?" in one place | the cause of today's give-up bug has one owner; the listing prints the answer | 150 new, 50 gone | yes |
| 2 | asks "who fills the groups: none, fixed, moving?" in one place | the captures work gets its seat, and a test that catches the wrong question | 120 new, 40 gone | yes |
| 3 | every choice names its way back if the result is too big | a legal pattern is no longer refused because somebody forgot the retry (four such bugs this month; it covers two fully) | 100 new, 80 gone | yes |
| 4 | pairs of options that cannot work together say so | a listing of every path, with the reason against each | 250 new, 30 gone | yes |
| 5 | a question asked before its machine exists stops the compile | mistakes of order show at once; the weakest phase | 100 new, 40 gone | yes |
| 6 | the tables' hand-kept engine lists go, and a check refuses new ties without a reason | 34 lists deleted | 240 new, 60 gone | the end |

The sizes are estimates. None of the phases is meant to change a compiled pattern. Phase 1 changes the text of one listing.

**Would it have caught this month's bugs?** Mostly not. 34 were about a search, a choice or a refusal. The plan would have prevented 3, made 6 visible, and done nothing for 25. Take the give-up bug:

    ^(?=([a-z]+)+@)a(?=(@))

The compiler asked "was a repeat loosened to make this scan?" when it should have asked "does this scan need the `@`?". A person had to see that these are two questions. Phase 1 makes sure the next reader finds both.

**The main risk.** Checking that the output is unchanged does not prove that the right question is asked. I put that bug back into its fixed copy, and none of our 6,232 patterns changed. So each phase must also show, for every place it touches, a test that fails when the wrong question is asked.

**What I would leave alone:** 9 of the 15 facts. Seven are already stated in the tables, and two have a simple question already. A tenth, "may this give up?", waits until a second engine can.

**One question, `join-phase-1`: may phase 1 be built, once the give-up fix is merged?** I lean to yes. It is small, it follows directly from that fix, and stopping after it leaves nothing half done.
