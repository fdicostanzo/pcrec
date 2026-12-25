# The join on data, in phases that each pay: for the owner

You asked for a plan in which each phase gives something by itself. Here it is, corrected after a review. The compiler was not changed.

**The idea.** Every option says, for the pattern in hand, what it can provide. An option that leaves an answer out does not compile. I tried that in a copy of our real start table: 57 rows, eight ways to forget an answer, and each one stops a plain `make`. Today nothing stops it: a new row with three fields filled in builds without a word.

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
| 3 | every choice names its way back, for each kind of limit it can hit | a legal pattern is no longer refused because somebody forgot the retry | yes, the only one | 220 new, 160 gone | now |
| 1 | asks "what does the fast scan prove?" in one place, and ties every row of the start table to its answers | the give-up bug's cause has one owner; a question asked too early stops the compile; the character DFA you approved has its place | no | 260 new, 170 gone | after the give-up fix is merged |
| 4 | pairs of options that cannot work together say so | a listing of every path, with the reason against each | no | 250 new, 30 gone | only when we want to cut a tie |
| 6 | the tables' hand-kept engine lists go, and a check refuses new ties without a reason | 34 lists deleted | no | 240 new, 60 gone | last |

We can stop after any of them. The sizes are estimates. Phase 2, "who fills the groups", is mostly built already with the captures work, so its rest goes there. Phase 5 is now part of 1.

@@PAGEHOLES@@

**What is never built.** You called the join on data the gold standard. This plan stops short of it. Of the 15 facts, five get one answer in one place. The other ten stay as they are, because each already has one owner. No engine is picked by matching what it needs against what others give, and no path is priced. I think that is the right place to stop. A bug or a new engine that has to touch one of the ten in three places would change my mind.

**Would it have caught this month's bugs?** Mostly not. 34 were about a search, a choice or a refusal. The plan would have prevented 1, made 7 visible, and done nothing for 26. Take the give-up bug:

    ^(?=([a-z]+)+@)a(?=(@))

The compiler asked "was a repeat loosened to make this scan?" when it should have asked "does this scan need the `@`?". A person had to see that these are two questions. Phase 1 makes sure the next reader finds both.

**The main risk.** Unchanged output does not prove that the right question is asked. I planted a wrong answer in each of the twelve places phase 1 touches. In four of them our 6,232 test patterns did not notice. For two of those four I found patterns that do; for the other two the wrong answer cannot show today, and the plan says why.

**One question, `join-phase-3`: may phase 3 be built now?** I lean to yes. It is the one a user can feel, it waits for nothing, and stopping after it leaves nothing half done. Phase 1 would be asked for when the give-up fix is in.
