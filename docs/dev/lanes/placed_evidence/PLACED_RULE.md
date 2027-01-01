# The marks of job 115, committed before any cycle of it is read

**The marks are `../freshtext_evidence/FRESH_RULE.md`'s, all of them, for unit C and for the mend:** cells, noise, classes, GATE, KINDS, the five lines of the verdict. The code that applies them is that folder's `ana.py`, called, not copied.

**Seen before this was written:** the whole result of job 112 on the same programs and texts (UNIT C FALLS: `states=4-9 short=1`, and the word lists), and the manager's finding that 112's padding did not move many arms. No cycle of the new placing.

**What is different from 112: the placing, and with it the number of placements.**
- 112 put the padding in an object of its own before the arm's. Here it stands in the arm's assembly, right before each function that a call of `ZX_search` can run (`placed.py` says how they are found). All of an arm's functions get the same offset in a placement.
- Twelve placements, not ten: each arm is three times at each of 0, 16, 32, 48 in a 64-byte line, in an order drawn for each arm by itself; two arms of a pattern share an offset in 2 to 4 of the 12. The value of a cell is the median over the twelve.
- The sources, the objects before padding, the texts, the twins, the passes and rounds, the order of the arms and their far distances (for the first ten placements) are 112's.
- `placed.py list` has to have found every arm at every offset equally often in the linked programs; the job asks it again before it times, and the reader refuses a run where it is not so.

**What is added to the reading. None of it moves the verdict.**
1. **The cost by offset**, for unit C and for the mend: for each class below, main and the new text at 0, 16, 32, 48, each less main's median over all placements, the twin and the noise beside. An offset has a `LOSS` if the new text there is over 2 % and over the noise dearer than main over all placements;
   it has a `loss under 2 %` if only the 0.5 cycles are broken. The classes: the corpus by single facts, any corpus class that does not hold, every kind of pattern.
2. **Word lists by kind of text** (`M L E PM PF T W`), as classes.
3. **`states=4-9 short=1`** apart for VM and for DFA artifacts.
4. **The single cells that 112 called worse**, every kind of text of `(*UCP)^\s+$`, `^(\s+)*$`, `(?i:\G)*`, `(?m)^.*(8 words)`, `(?i)^.*(8 words)`.

**How they are read, said now:**

| the table says | it means |
|---|---|
| `LOSS at every offset` | the loss is the code's own, not the place's |
| `LOSS at 48 only` (or any one to three) | the place makes it; the class is still what the verdict calls it, and the report says both. At one offset of four a loss hardly moves the median of twelve: only this table shows it |
| `no loss`, where 112 had one | 112's loss came from where its arms stood |
| a loss at every offset, and `kept on its line` counts patterns | not decided by this table: gcc aligned code in those patterns to 64 bytes, and it stands at one place whatever the padding. That is a property of the code as it is emitted, and it counts; but the cause is then looked for in the loop's place first |

Costs are cycles a call, before and after, with the noise beside. A `LOSS` of the verdict is delivered with its cause (D233), as in 112.

**Control.** `ana.py selftest`: 112's six plants, and through this run's files: a loss at 48 only, at every offset, at two offsets on one pattern, none at all, and one arm that stands at 48 in all twelve placements and is dearer there: that run has to be refused by name.
