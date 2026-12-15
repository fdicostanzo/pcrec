# Predicate language <-> pcrec mechanism
verified: 45aa532bea999bf6743ae8f431f2f8d9453e81d3 2026-12-15

What each predicate concept costs pcrec, and who builds it. Rule: shared blocks are specified by the predicate
session and BUILT by main; predicate-only blocks are the predicate lane's (docs/dev/pred/building_blocks.md §3,
builder column).

**Block order is main's guiding light.** 74 blocks: 33 category 1 (core, built together), 28 category 2 (later
units), 13 category 3; 15 of the 33 core blocks are main's. Block 1 was the
checker product; what pcrec gains from each block: docs/dev/pred/building_blocks.md §7.

**One mechanism: the checker product.** Every DFA-hosted member of the conditions family is the main automaton
run in product with a small checker, differing only in WHERE the checker starts and WHERE it is read: a declared
(start, read) table (docs/design/cond_family.md §4, C3; D196 add. 2 "declared variants of ONE mechanism").
Complement = the same product with the accept inverted (bounded bodies only). Its VM twin (C4) uses the same
checker automaton.
- BUILT: lookbehind (scan start seeded, read at p) and the lookahead prefix (start p, read where it accepts,
  possibly past the match), by [CHECKERS] U1-U3; the default since the flip (see checkers_lookaround.md).
- NOT BUILT: the EXACT-SPAN row (start at a group/label open, accept exactly at its close): the consuming kind
  `A_BOOL`, "a second kind, added with its first writer" (docs/design/checkers/checkers.md §1.1, §1.3, unit U7).
  Its writers: the predicate front end and [POSTFACT]; whichever builds first builds it for both.

**Labels are not captures** (owner, docs/dev/pred/from_main.md M-21). A label lets a backreference use a group's
text without recording a capture. pcrec spelling `(?<:name>...)`, an extension on a PCRE2 error (D208).
- A backreference to a FINITE label is regular: carry the value in DFA state, keep PCRE's leftmost-first order
  between values (`(["']).*\1` = `".*"|'.*'`). pcrec piece: [BACKREF-FINITE] (not started; budget = the size
  policy); its fixed-offset sibling [BREF-SPAN]. Blocks: enumerate-finite, label-domain.
- A backreference to an INFINITE label stays VM-shaped (block match-time-read).
- Per-group caller demand: [GROUP-DEMAND] (D208 (1)); reporting a declared capture from the DFA is a separate fact
  from matching a backreference on it (D208 add. 1): captures_tdfa.md.

**label-test-in-product (`h: S`) = the exact-span row** with S's DFA as checker. pcrec builds the row, the
checker and its price/cap; the predicate session owns `h: S`'s meaning (which pass, absence, placement).

**`(?=A)B` is NOT exact span**: A may end past B (`(?=abc)ab` on "abc"). Only a provably CONTAINED lookahead
equals `(AΣ*)&B` (cond_family.md §4's qualifier; quote it). So plain PCRE cannot reach the exact-span row in
general. Owner LEANS to new syntax, probably an optional `&` (intersection), spelling TBD: a lean, not a ruling
(M-21). Mechanism and syntax are untethered (D196 add. 2): the row is built for the mechanism regardless.

**When a block comes up:** say which part is pcrec mechanism (a checker row, a DFA expansion, tags) and which is
predicate meaning; check any claimed lowering for an "A can run past B" gap.
