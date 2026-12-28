# r66why: what tonight's one-change timing decides

FROZEN 2026-12-28 by its own commit, before any time of these variants was looked at. Written knowing last night's verdict (`r66time_evidence/verdict_20261228.txt`), the assembly and the instruction counts.

**Arms** (`r66why_evidence/build.py`, its header says what each is): `ta` before, `tb` the same again, `zw` after; C variants `cs` (the look as a statement), `cq` (only where the position has left the search's start), `cb` (the same scope without a test: the first search peeled off the loop); assembly variants of `zw`, one change each: `xn` no look (a nop in its place), `xl` load and compare without the jump, `xj` jump without the load, `xf` the load from `subject[0]`, `xp` the look just before the call.
**Texts**: last night's, call find-all; and for the break-even 256 KiB texts whose looks find the byte with share p, drawn at random (`r`) or in a repeating cycle of 20 (`c`), for the forward row (`f`), the landmark walk's forward row (`l`) and the back row (`k`).
**Figures**: user cycles (ns beside), 24 layouts (places in the 64-byte line and the arms' order drawn anew), 5 samples each, the median; an arm is its mean over the layouts. D = arm less the mean of `ta` and `tb`, over the looks. Noise N = the larger of |tb - ta| and twice the standard error of D.

## 1. The cause of o003's 4 cycles (read on `spec`; `source` and `log` must agree, else "not settled"); D is `zw`'s
| # | if | cause |
|---|---|---|
| 1 | `xn` keeps D/2 or more | the code around the look (gcc's registers), not the look |
| 2 | `xl` keeps D/2 or more, `xj` does not | the load; and if `xf` does not keep it, that it waits for the position |
| 3 | `xj` keeps D/2 or more, `xl` does not | the jump |
| 4 | both keep it | one instruction more in that place, whatever it is |
| 5 | neither | only the two together |
The raw counters (`pmc`) are for explaining, they decide nothing. o017 has the same search function, instruction for instruction: a cause must also say why o017 pays 1.

## 2. A cheaper writing
`cs` or `xp` is cheaper than `zw` if its D is lower by more than both noises on more than half of the ordinary cells with 1,000 looks, and nowhere higher by more than 1 cycle a look.

## 3. Break-even
The share p at which D crosses 0, by a straight line between the two neighbouring texts, for `r` and `c`, for `f`, `l` and `k`.

## 4. Scope
For `zw`, `cq`, `cb`: the mean over the twelve ordinary patterns of D / before, and D on c1, h1, h2, h3. These are figures for the recommendation, not a verdict.

NO VERDICT at all if c1 `zw` is not faster than before, or over 5 % of the readings shared the counters, or an answer differs.

## Second round (added after the first round was read, before any time of these arms was looked at)
Round 1 said, for o003 and o017: the code AROUND the look costs more than half (rule 1, line 1). Round 2 (`build2.py`) asks which part of it. Arms on o003 and o017, all without a look, `xn` with ONE thing put back as `before` has it: `ya` the hit's position goes on in the register the call returned it in; `yb` the same, and the freed copy leaves no nop; `yc` the length is made in place, no copy; `yd` before's way out of the function; `ye` the state's reload after the subtraction, as before; `yf` all of these. And `wa`, on o016 and o021 too: `before`'s own code with only the compare and its jump added.
- The part whose arm takes away half or more of `xn`'s D is the cause; if none does but `yf` does, it is their sum; if `yf` does not, it is not settled.
- `wa`'s D is the price of the look by itself; `zw` less `wa` is what gcc's rewriting around it costs.

## Third round (added after round 2 was read, before any time of it was looked at)
Round 2 on o003: equivalent code around the look moves the match by 0 to +6 cycles, in no order of its instruction count (`yc`, `yf` and `wa` hold fewer instructions than `xn` and cost more). So the cost is not work; something waits. Suspect: the next search's start is `c[0][1]`, which gcc writes as the upper half of one 16-byte store and the caller loads as 8 bytes. One change, in every arm alike (`build3.py`): the C is compiled with `-fno-tree-slp-vectorize`, so the captures are written by 8-byte stores; the search function's text stays as it was.
- If on o003 `zw`, `wa` and `yc` all fall to less than half of their D of round 2, the wait is that store's: shown.
- If one of them keeps half or more, the suspect is refused and the report says the wait's place was not found.
