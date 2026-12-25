# Which choices hang on another choice (for the owner)

You said: "A follows B follows C. So changing C means losing A." That is true of today's compiler, in 88 places. We listed them all. Nothing was changed.

    reports groups? ----> ENGINE ----+--> window search      (only if the DFA finishes)
                                     +--> landmark walk      (only if the DFA finishes)
                                     +--> match-here machine (only if the DFA finishes)
                                     |        and both searches above need that machine
                                     +--> all word and byte searches (only for a DFA loop)

    can match nothing? --> NO SCAN IN FRONT --> try every position

    HOW THE START IS FOUND --> is the needed byte tested first? --> does the search jump to it?
                           --> how the start is read back

**How many ties must stay.** About half: 47 of 88. There the later choice uses something the earlier one made. If the first test found a word, the search can jump to it; with no test there is nothing to jump to. Or a call would give up where today it answers.
Nine more have a speed reason; some of those figures are old, or come from another machine.
The other 32 have no reason we could find, or one that does not hold. Most of them hurt nobody today.

**The first three worth cutting** (counts: our 5,973 test patterns and 259 bench patterns)

1. **Asking for a group loses the window search and the landmark walk.** `cat` is found by the window search. `(cat)` is not: the group moves it to the other engine, and that search is allowed only when the DFA finishes the match. Finding `cat` does not depend on who fills the group. 213 test and 8 bench patterns. The captures step you had built switched off cures those whose groups sit at a fixed place, by keeping them on the DFA; `(\d+)-(\d+)` would still lose the walk. Tonight's timing says when the window search is the faster one, so this waits for it.

2. **A pattern with a back reference or recursion gets one kind of search only.** With no scan in front, the engine steps through the text byte by byte, looking up each in a table. `(?<p>\((?:[^()]|(?&p))*\))` must start with `(`, and a fast search for one byte exists, but only the DFA may use it. 449 test and 19 bench patterns; 323 and 17 of them have no jump to a needed word either. One old figure speaks against the fast search: it was slower where 80 % of the text is that byte. Rare bytes were never measured.

3. **"It can match nothing, so a scan in front is useless" is not always true.** `a{0,4}$` is searched backward from the end of the text and reads a few bytes. `(a{0,4})$` tries every position. The reason given is right for most such patterns, but wrong for 34 of 132. We lifted the rule in a scratch copy: all 132 gave the same answers.

**Which searches win without asking a price.** The DFA itself, the backward search, the window search, the first jump to a needed word, and the narrowed start table. Each is taken as soon as it is allowed. The landmark walk does ask a price, but one of its two numbers was never measured.

**Not known:** what any of the three would gain in time. We counted patterns and compared answers; we timed nothing.
