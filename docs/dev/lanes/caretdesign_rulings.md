# Rulings for lane caretdesign (main writes, the lane reads)

R-1 (main, 2026-12-24 00:11; D229 add. 1 on main, the owner's answer to `jump-rule`): item 2 of the brief is ruled, in this order.
(1) If the backward pass can take the place the jump gave as its floor, NO pattern is an exception. Main's argument, on paper only, yours to prove or break: the jump shows that the fixed text does not occur before place p, so no match begins before p less the most characters a match can have before the fixed text. Break it on: a fixed text at an unbounded or unknown offset; more than one candidate text; a text found inside a look-behind (it lies before the match start); a caller's start inside the text; `\K`; utf8 widths; a find-all call that begins later. The floor also limits the extra work, on paper, to about the length the forward pass read.
(2) Otherwise today's search stays only where the backward pass can go past the fixed text and carry on without limit, read from the machine, never a list.
Say which holds, with the movers and the cost over the ordinary scan's own patterns too (`(?<=key=)[a-z]+[^#]*d(?:$|\b)` pays the same today).
