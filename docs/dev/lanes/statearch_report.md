# Lane statearch: DFA states as code, the architecture note
2026-12-29, opus. Tree T = de928573817dbb2a65f7b1007476bd369ea967c3. Note: `docs/design/state_code_arch.md` (DRAFT, not reviewed). Evidence: `docs/dev/lanes/statearch_evidence/` (`commands.sh`, `sites.py`, `sites.txt`). Nothing under `src/` changed.

## Answer
- (a) Two writers print whole DFAs as code: the group step and the one-start-at-a-time scan. The VM's word tree is a third machine of the kind, already in VM records. One writer can serve the first two, and [JUMP-TABLE] and [CHAR-DFA] after them; the word tree later.
- (b) A way of writing one automaton in D185's stream, beside "as a table" (`rendering` in `arev.md`). Its label, jump, branch and `switch` should be the VM's own records.
- (c) Who fills the groups: 8 tables and at least 8 hand-written tests. Jumps or table: no row; the form follows from the scan. Target: two tables.
- The manager's reading: shared writer, stream records and "too large: VM" (in the split) hold. "One table" and "small: jumps, large: table" do not. "The DFA loses: VM" has no data before the timing.
- Ties: phase 3 can take the group step as its first customer.
- Premise test: the five sites exist. The moving-groups test is `select_engine.c:1848-1852`; the one-start scan is half code (each step jumps through a table of addresses).
- Census, 7,647 distinct patterns of the corpus and pcrec-bench, 7,113 compile: one-start scan 489 artifacts by default (255 DFA, 234 VM), scan edges 1,841, stay loops 187, word tree 74, group step 426 with `--engine=dfa`.

## For the owner
**Does it fit, and does it apply elsewhere?** Yes. The step that fills moving groups is the second place where pcrec writes a DFA as code. The first is the search for patterns that start with `^`, which tries one start at a time. Both print their own text today. One writer can serve both, and also the two uses on the plan: small machines as jumps, and the DFA that steps by kind of character.
**Would scan edges and the other add-ons benefit?** They are loops beside a table, for states that stay where they are on many bytes. A table needs them because it has no loop of its own; in code each state simply has its loop. So they would not use the new writer. But three places ask "does this state stay here?", each in its own words, and that should become one question.
**Is it a variation of the VM?** It shares the VM's labels and jumps, not the rest. The VM is built to try something, remember it and undo it. A DFA walk never goes back. Making it a VM program would carry that machinery for nothing. Building it apart would be the third architecture you do not want. The way between is the one you agreed to in November: one stream, where the DFA kinds and the VM kinds use the same basic parts. The VM's own tree of words already works that way.
**Is the choice made in one central table?** No. Who fills the groups is spread over 8 tables and at least 8 hand-written tests. Whether a machine is written as jumps or as a table is not chosen anywhere: it comes along with the kind of search.
**What about size?** "Small as jumps, large as a table" is not what the measurements say. Over 34 small machines the size told nothing about which was faster; how well the next step can be guessed did. Size only limits what gcc has to compile.
**The ties.** Three phases are left. The one that makes every choice say what happens when it gets too large fits this work directly. One waits until a tie is cut. The last deletes hand-kept lists, and a few of those lines are about the `^` search here.

Two questions:
1. **two-tables**: may the choice be two tables, not one? TODAY: neither exists. EXAMPLE: `(a+)b(c+)` with `--engine=dfa` finds the match with a table machine, then fills the groups with a machine written as code. "Who fills the groups" has one answer there, "how is it written" has two. LEANING: two, each the only place for its question. (D124: one table for each question.)
2. **ways-back-first**: may the ties' "every choice says what happens when it gets too large" be built together with moving groups by default, instead of waiting for the character DFA? TODAY: it waits for that DFA, with no go. EXAMPLE: `((a)|ab){0,2047}c` compiles by default, on the VM; with `--engine=dfa` it is refused, because the code for its groups is over 500,000 bytes. Once moving groups are the default, it must still compile. LEANING: yes. It keeps your order: groups, ties, then this.

## STATE AT HANDOFF
- Rulings applied: empty (the rulings file holds no R-n).
- For main: two units that change no emitted byte could land alone (one "stays here" question; one "who fills the groups" table, best before T3); two proposed register rows and one addition to row 6c are in the note. No go for any.
- Not done: no critic round; the counts of the census are floors (read from emitted text).
- OWED: none
