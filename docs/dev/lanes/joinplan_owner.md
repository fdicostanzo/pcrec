# The join on data, in phases that each pay: for the owner

You asked for a plan in which each phase gives something by itself. Here it is, corrected after a review. The compiler was not changed.

**The idea.** Every option says, for the pattern in hand, what it can provide. An option that leaves an answer out would not compile. I tried that in a copy of our real start table: 57 rows, nine ways to forget an answer, and each one stops a plain `make`. Today nothing stops it: a new row with three fields filled in builds without a word.

The build can stop a forgotten answer. It cannot stop a wrong one; only a test does that.

**Your two algorithms, measured.** I listed the different programs the compiler can write for each of 6,232 patterns, staying with the engine it picks today. Half have at most six, the worst 34. Counting only the search, half have at most three, the worst 21. I built and ran 3,634 of them, for 489 patterns.

| how the choice is made | over 10 % behind the best program, of 489 patterns |
|---|---|
| find all paths, take the best | 0 |
| step by step, knowing what each finished program costs | 2 |
| step by step in today's fixed order | 33 |
| step by step with one average price for each option | 79 |

So how we choose hardly matters; knowing the prices does, and simple prices are worse than what we have. The compiler knows no prices today.

- *Phases that narrow to one path:* this is what I recommend, in today's order. Each step strikes only what is impossible, never what is merely slower. If something fails late, such as a size limit, that one option is struck and the compile tries again. Nothing gets faster or slower by it.
- *Find all paths:* useful as a listing for people and tests.
- Better prices would mend the 33, and this plan does not. They are counted in instructions on made-up texts, so they are leads. An example is `(?<=(?>ab))c`.
- Another engine can be cheaper too. `(cat)` with the DFA asked for by name takes 0.55 to 0.75 of today's instructions where the text has matches. That is the switch your captures step 4 is about.

**The phases, in the order I would build them**

| | what it does | what we get | would a user notice? | size, in lines | when |
|---|---|---|---|---|---|
| 1 | asks "what does the fast scan prove?" in one place, and ties every row of the start table to its answers | the give-up bug's cause has one owner; a question asked too early stops the compile; the character DFA you approved has its place | no | 260 new, 170 gone | first, once the give-up fix is merged |
| 3 | every choice names its way back, for each kind of limit it can hit | a legal pattern is no longer refused because somebody forgot the retry | only where a retry is missing, and I found no new case today | 220 new, 160 gone | together with the character DFA, which needs it |
| 4 | pairs of options that cannot work together say so | a listing of every path, with the reason against each | no | 250 new, 30 gone | only when we want to cut a tie |
| 6 | the tables' hand-kept engine lists go, and a check refuses new ties without a reason | 34 lists deleted | no | 240 new, 60 gone | last |

We can stop after any of them. The sizes are estimates. Phase 2, "who fills the groups", is mostly built already with the captures work, so its rest goes there. Phase 5 is now part of 1.

**Is a pattern refused today for want of a retry?** I looked. Of our 6,760 patterns 7 are refused for a limit, and no other choice compiles them. Of 143 made-up large ones, two compile with a smaller unroll factor. That case is known: the smaller factor would limit how long a text can be, so the compiler does not take it by itself, and the error names it. So phase 3 mends nothing today. It stops the next missing retry; there were four such bugs this month. That is why it is not first.

**What is never built.** You called the join on data the gold standard. This plan stops short of it. Of the 15 facts, five get one answer in one place. The other ten stay as they are, because each already has one owner. No engine is picked by matching what it needs against what others give, and no path is priced. I think that is the right place to stop. A bug or a new engine that has to touch one of the ten in three places would change my mind.

**Would it have caught this month's bugs?** Mostly not. 34 were about a search, a choice or a refusal. The plan would have prevented 1, made 7 visible, and done nothing for 26. Take the give-up bug:

    ^(?=([a-z]+)+@)a(?=(@))

The compiler asked "was a repeat loosened to make this scan?" when it should have asked "does this scan need the `@`?". A person had to see that these are two questions. Phase 1 makes sure the next reader finds both.

**The main risk.** Unchanged output does not prove that the right question is asked. I planted a wrong answer in each of the twelve places phase 1 touches. In five of them our 6,232 test patterns did not notice. For three of those five there are now patterns that do; for the other two the wrong answer cannot show today, and the plan says why.

**One question, `join-phase-1`: may phase 1 be built, once the give-up fix is merged?** I lean to yes. It is the phase with something to show now: two bugs of this kind were found this month, their question gets one home, and from then on a new option that leaves an answer out does not build. Phase 3 mends nothing today, so I would build it with the character DFA, whose patterns must be able to go back to stepping by byte. If you would rather stop here and keep only the repaired bugs, that is a fair answer too: no user would notice phase 1.
