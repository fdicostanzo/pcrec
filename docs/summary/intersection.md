# Intersection and difference: `A&B`, `A&~B`
verified: 5dc45240908adc5f1efc843a922434d6d4396e75 2026-12-31

**What.** The LEFT operand takes the text and alone decides which end wins (its own preference order); each FILTER
only says yes or no to exactly the same stretch (D196: "the left operand chooses"; `&` binds looser than
concatenation, tighter than `|`). `A&~B` keeps a stretch only where B does not match it. An operand sees only the
stretch (`^`, `$` are its ends). Contract: docs/spec/pattern_language.md §7.13; human tier
docs/guide/matching-two-conditions.md.

**State.** Built and public ([CHECKERS] U7a-U7e, D222 build go). Off by default: `--features all,bool-ops` (`all`
does not name the module). PCRE2 has neither operator; without the module `&`, `~` are literals. DFA only: no VM
behind it, so a DFA limit refuses the pattern. No size limit of its own (D219; study [DFA-WIDE-STATES]).

**Refused** (§7.13¶4): an inline flag around `&` (D217, meaning open); `&!`, or-not, xor not built (D218); `&` in a
filter or a lookaround; `\b`, `\B`, lookaround, `\G`, multiline anchors, calls in an operand; anything needing the VM
(atomic left over, `--engine=vm`); UCP `\b` beside `&` under utf8. A lookaround BESIDE the operands compiles only if
the DFA hosts it.

**Groups** (§7.13¶3a): reported where every one is at a fixed place or can never be set (`(a+)b&a*b` reports group
1). A moving group, also under `--engine=dfa`, or a group inside a filter, is refused; `--no-captures` drops them.

**Rulings.** D196 and add. 1, 2 (spelling of the family decided together; mechanism and syntax untethered: the IR
operator serves lookarounds without the syntax), D214 (optional package; add. 1 `&`/`~` final), D217, D218, D219,
D222.

**Design and tests.** docs/design/checkers/span_row.md rev 3 (mechanism: the checker product, checkers_lookaround.md,
pred_mapping.md). Tests: tests/bool_ops/, tests/bool_ops_d27/.

**Open.** The flag around `&`; wider `~` use once its meaning is defined (D218); 32-bit states
([DFA-WIDE-STATES]); the predicate front end builds the same node later (pred_mapping.md).
