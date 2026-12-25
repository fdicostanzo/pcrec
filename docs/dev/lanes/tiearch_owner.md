# A choice should depend on data, not on a method: for the owner

You asked for an architectural fix, and that a choice should depend on the data it needs, not on the method that made it. We put all 88 ties on paper against your option and against one other. Nothing was changed.

**What surprised us.** Half of it is already built. Each way of finding a start declares what it hands on, and each way of finishing declares what it takes. By those lists, the fast window search may already be used in front of the backtracking engine. One hand-written line beside the lists says no.

**The two forms**

- *Yours, pairs of methods.* Each choice keeps a list: "window search: works with the DFA". A new method is added to each list where it fits.
- *Joined by data.* Each method says once what it gives. Each choice says once what it needs. The compiler works out the pairs and prints them. So your many-to-many list still exists, but as a result. A pair can still be written by hand, with its reason.

**On `(cat)`.** The window search needs someone to take a start and an end. The backtracking engine can.

    pairs:   window search: DFA             add "backtracking engine" by hand
    data:    window search gives start+end; backtracking engine takes start+end    -> allowed

**On `(\d+)-(\d+)`, where the groups move.** Suppose the DFA learns to fill such groups, so the backtracking engine is no longer needed.

    pairs:   17 places test who finishes or which engine it is; visit each one and decide
    data:    one entry for the new method: "fills groups: yes; can give up: no; ..."  nine answers,
             and three exceptions to read again

**The count, over all 88**

| | carried as they are | need something extra | not carried |
|---|---|---|---|
| pairs of methods | 64 | 22 need a test beside the pair | 2 |
| joined by data | 77 | 11 stay as exceptions, each with its reason | 0 |

The 64 flatters the pairs: a pair never says why it is there. That is how we came to have 32 ties with no known reason.
The 11 exceptions: three because an engine was named or a step is not switched on, two because you ruled where a call may give up, two small ones, and four that are only a preference with no measured price.

**What is missing today.** Positions are declared well. Other facts are not: can this call give up, is one start tried or many, who fills the groups. The code asks "is it the backtracking engine?" instead. That was true when written. The new captures work makes it false.

**Two cautions**

- *Allowed is not written.* A pattern with a back reference may use a fast byte search as far as data goes, but nobody has written that code for its loop. The printed list would show such pairs as "allowed, not written".
- *Allowed is not faster.* On most texts the window search does less work for `(cat)`, but on 8 to 16 of 96 patterns it does more. So the first steps only restate each tie and change no output. A tie with no reason would read "no price yet" and stay until measured.

**My leaning:** join by data. Four small steps come first, none changing the output; the largest rides along with the captures work you have approved, so each line is touched once. The last step is a check that refuses a new hidden tie. It cannot catch a method test hiding behind an honest name.

**What would change my mind:** if the list of facts grew past about a dozen, or if nearly all of them turned out to mean "is it the backtracking engine" with no planned method that separates them. Then your pairs, with a reason beside each, are cheaper.

**Two questions**

- `tie-form`: join by data, with your list as the printed result? I lean yes.
- `untie-price`: when a tie has no reason, may the search compete at once, or only with a measured price? I lean: only with a price.

The verdicts on the 88 were made by reading, by one reader. A second reader should check them before anything is built.
