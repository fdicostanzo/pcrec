# losscause: what each change should do, written before any cycle of this lane was read (2027-01-01, 15:30)

Known before: job 115's figures, and both arms' assembly. Tools: `lab.py`, `layout.py` (question 1), `edits.py` (2 to 5).

**1. The mend on word lists.** Main and the mend have the same states, the same jumps, the same instructions in each state. They differ in where the states stand against each other: main's first state is the first block,
the mend's the last; the order of the others differs at the ends. H1: the places alone decide. Then (a) main with the mend's places takes the mend's wrong guesses (W: 1,070 to about 1,320), and the mend with main's places main's;
(b) with a drawn order of the states both texts take the same wrong guesses at each order, and the orders spread as widely as main and the mend lie apart. If (a) and (b) fail, H1 is wrong: then it is the registers, or the jump's distance from its label.

**2. Short runs.** In `^\s*$\n`, `(*UCP)^\s+$`, `^(\s+)*$`, `^[^,]*$\n` the byte `'\n'` stays, but unit C's loop leaves on it (before the last byte it means something else), tests it, and comes back. Main's jump goes to one place for all bytes that stay.
H2: each such byte is a wrong guess. Counted in the texts, bytes that leave and come back, a call: 146 M 5.08, L 1.86, PF 0; 145 M 0.91, L 0.29; 7258 M 2.99, L 1.40; 2014 M 3.80, L 1.53, PM 0. Job 115's extra guesses: 4.85, 2.44, -0.08; 1.47, 0.28; 3.87, 2.36; 4.43, 2.23, 0.09.
Change: one line before the loop, the same loop over the set with `'\n'` in it, up to the last byte. Wrong guesses fall to main's or near (146 M from 5.9 to about 1), cycles to main's or below; the same line with the old set changes nothing. Main with unit C's loop takes unit C's guesses.
`^(?:\w+ )+$` is another thing: the loop's end and then which byte ended it, wordcause's first cause. One jump a byte in the word brings L from 8.6 to about 6.

**3. `(?m)^.*(8 words)`.** In the mend gcc made the entry's jump and the first state's into one, in the head of the function (`.L10`): three instructions and one jump more for each byte that stays there, 43 a call on L. And gcc puts the other states on 64, the head not, so the head's jump moves against them with the offset.
Change: the first state gets its own jump. Instructions fall from 350 to about 307 on L, cycles to main's, and the loss at 32 goes.

**4. `(?i:\G)*` on T.** Each call starts at the end of the last one. Unit C's text has a conditional move on that value, main's a branch that guesses past it: one cycle on the chain from call to call, 4,453 calls a text. Change: a branch for the move, minus 4,450 or so; the move in main, plus as much.

**5. Short failing calls on VM artifacts.** They fail on their length. Main's refusal falls through to its `ret`; in unit C gcc jumps to a shared one. Change: let it fall through: one cycle less. Main with a jump: one more. At 48 unit C's head (three moves before the test) runs over the line's end: with the two moves behind the test the cycle at 48 goes too.
