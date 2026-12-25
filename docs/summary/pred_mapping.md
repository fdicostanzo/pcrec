# Predicate language <-> pcrec mechanism
verified: 19a0b9fa91fe0198ba4c92f3cfde676b5024986c 2026-12-25

What each predicate concept costs pcrec, and who builds it. Rule: shared blocks are specified by the predicate
session and BUILT by main; predicate-only blocks are the predicate lane's (docs/dev/pred/building_blocks.md §3,
builder column).

**Block order is main's guiding light** (owner, 2026-12-10; D208 cites it as "memory: predicate blocks are main's
guiding light", so the tree has no other record). 74 blocks: 33 category 1 (core, built together), 28 category 2 (later
units), 13 category 3; 15 of the 33 core blocks are main's (building_blocks.md §3). §7 maps the owner's three phrases to blocks. The
checker product is phase 6 (§4). Some core blocks are built, others in
part (docs/dev/lanes/blockstate_report.md §1). [CHECKERS] U7 (intersection) is built and public (D222; `&` and `~`
are final, D214 add. 1).

**One mechanism: the checker product.** Every DFA-hosted member of the conditions family is the main automaton
run in product with a small checker, differing only in WHERE the checker starts and WHERE it is read: a declared
(start, read) table (docs/design/cond_family.md §4, C3; D196 add. 2 "declared variants of ONE mechanism").
Complement = the same product with the accept inverted (bounded bodies only). Its VM twin (C4) uses the same
checker automaton.
- BUILT: lookbehind (scan start seeded, read at p) and the lookahead prefix (start p, read where it accepts,
  possibly past the match), by [CHECKERS] U1-U3; the default since the flip (see checkers_lookaround.md), for
  BOUNDED bodies only (capture-free, assertion-free, cut-free, reference-free, every repeat bounded; unbounded
  and capture-bodied lookarounds are not built, unit U6).
- BUILT: the EXACT-SPAN row for `A & B` and `A & ~B`: the consuming kind `A_BOOL` ([CHECKERS] U7a-U7e, public, off
  by default), written by pcrec's optional `&`/`~` package (module `bool-ops`, pattern_language.md §7.13; D214, D218,
  D219; checkers_lookaround.md); the predicate front end later builds the same node (span_row.md).
- NOT BUILT: the label-bounded form (start at a label's open, accept exactly at its close), which needs tag edges.

**Labels are not captures** (owner, docs/dev/pred/from_main.md M-21). A label lets a backreference use a group's
text without recording a capture. pcrec spelling `(?<:name>...)`, an extension on a PCRE2 error (D208).
- A backreference to a FINITE label is regular: carry the value in DFA state, keep PCRE's leftmost-first order
  between values (`(["']).*\1` = `".*"|'.*'`). pcrec piece: [BACKREF-FINITE] (not started; budget = the size
  policy); its fixed-offset sibling [BREF-SPAN]. Blocks: enumerate-finite, label-domain.
- A backreference to an INFINITE label is not proved regular, so it takes the VM today (D208 (3): a backreference
  compiles on the DFA wherever pcrec can prove the expansion).
- Per-group caller demand: [GROUP-DEMAND] (D208 (1)); reporting a declared capture from the DFA is a separate fact
  from matching a backreference on it (D208 add. 1): captures_tdfa.md.

**label-test-in-product (`h: S`) = the exact-span row** with S's DFA as checker. The row, the checker and its cap
exist in pcrec; the start and stop at a label do not (tag edges). The predicate session owns `h: S`'s meaning (which
pass, absence, placement).

**`(?=A)B` is NOT exact span**: A may end past B (`(?=abc)ab` on "abc"). Only a provably CONTAINED lookahead
equals `(AΣ*)&B` (cond_family.md §4's qualifier; quote it). So plain PCRE cannot reach the exact-span row in
general. The operators `&`, `~` are final
(D214 add. 1). A flag around `&` is refused, meaning open (D217; M-26). No reply yet in docs/dev/pred/to_main.md to M-23 point 1, M-24, M-26. Mechanism and syntax are untethered (D196 add. 2): the row is built for the mechanism regardless.

**When a block comes up:** say which part is pcrec mechanism (a checker row, a DFA expansion, tags) and which is
predicate meaning; check any claimed lowering for an "A can run past B" gap.
