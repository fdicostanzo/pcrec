# A choice should depend on data, not on a method: for the owner

You asked for an architectural fix: a choice should depend on the data it needs, not on the method that made it. This page replaces the first one, which had mistakes. The compiler was not changed.

**"Even the ones that are ok today might not be good tomorrow."** You were right, and one was already not good today. Take this pattern, on a text of thirty letters `a`:

    ^(?=([a-z]+)+@)a(?=(@))

There is no `@` in the text, so the answer is "no match", and a quick look for an `@` would say so at once. pcrec skips that look when it trusts the fast scan in front to prove there is no match. Its condition asks: was a repeat count loosened to build that scan?
None was. But the scan had left out the lookaheads, so it proved nothing about the `@`. The search tries every way to split the letters and gives up. Without the `^` the look is made, and the answer comes at once.
Our own list of 88 had this condition as needed and still true. It asked how the scan was made. It should ask whether the scan finds too much. The bug is being fixed on its own.

**What the 88 ask for**

- 45 ask for something the method alone decides, such as "does it report a start and an end?". 34 of these only repeat what the tables already say, and can be deleted. Two more can go once the table has a word for what they say.
- 31 ask for something the pattern decides, such as "does this scan find too much?". The same kind of scan is exact for one pattern and not for the next, so no list of methods can answer it.
- 12 stay as they are, each with a written reason: a rule of yours, an engine asked for by name, a preference, or something not built yet.

**Three roads**

- *Your list, many-to-many.* In its best form it names groups, and each pair has a reason: "window search: works with whatever takes a start and an end".
- *Joined by data.* Each method says in one place what it gives. The compiler works out the pairs.
- *One question for each fact.* Every condition that needs "can this give up?" calls the same small function.

For facts the method alone decides, the first two are the same thing: a group named after what its members hand on is the join, written from the other side. For facts the pattern decides, all three need the question. So the roads differ on a handful of conditions, six at most, and our count does not pick a winner.

**A method to come.** Suppose the DFA learns to fill groups that move, as in `(\d+)-(\d+)`. Today 17 conditions must be read again and at least 4 changed. After any of the three roads the same facts must be proved, about ten of them, each asked in one place. We have not shown that it is less reading. The difference is a forgotten answer. Your list and the join can both stop the build, if every method must be named as in or out. A question goes on giving its old answer.

**Two cautions**

- *Allowed is not built.* For `(cat)` the window search could work in front of the backtracking engine, but three places say no. With all three opened in a test copy, six such patterns gave the right answers. A seventh, whose scan finds too much, gave up until that was refused, so one of today's conditions must stay. Two other pairs that look allowed crashed the compiler: nobody has written their code.
- *Allowed is not faster.* A tie is only removed with a measured price, by your rule that no kind of text may get slower.

**My leaning: one question for each fact now, the join when work starts on the DFA that fills moving groups.** The questions are the first part of the join, so little is thrown away. The first question to write is "who fills the groups: none, fixed or moving?" The order: delete the repeats, put the conditions in one kind of table with a reason on each, write the questions, then add a check that refuses a new tie without a reason. None of this is meant to change the output, and each step is checked for that.
The captures work does not wait for this, and does not make it cheaper. The check would not have caught the bug above: that condition read a real fact, but the wrong one. Only running it finds that.

**One question, `tie-form`:** your list with named groups, the join, or one question for each fact, with the join when work starts on the DFA that fills moving groups? I lean to the last.
What would change my mind: a date for the DFA that fills moving groups, then the join at once; or finding that most conditions are only preferences, then your list, because a pair with its reason is all there is to say.
