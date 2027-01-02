# DFAs written as code, and who finishes a match
verified: 25faaa8b5f679917ba6598f7fd5ae956191815b3 2027-01-02

**The shape.** Code or table is a way of WRITING a DFA, not a third engine (D248). Accepted note:
docs/design/state_code_arch.md (r419): one writer for states as code (src/gen/state_code.c; its
customers are the group step `__groups` and the one-start-at-a-time walker `emit_attempt`), and WHO FINISHES a match as one table.
Umbrella [STATE-CODE]; measure (D248): organized decisions, modular structure.

**Finisher table** (D253; design docs/design/dfa_engine/finisher_design.md): ten rows, asked for match-here and search; `fills` =
none, addition or walk; one place writes the choice. On main since 2026-12-31 (d87406dc9); no artifact moved.

**One writer** (D254, D255; docs/design/dfa_engine/one_writer_design.md): the writer takes records. Units A and B are
on main since 2026-12-31 (cfd059819; no artifact moved). Unit C (lane walkerc) moves the `^`/`\G` walker's text:
loops over the bytes that stay ([WALKER-RUNS]; docs/dev/lanes/walkerc_report.md). Two rows joined after its timings (D255 add. 1,
docs/dev/lanes/walkmend_report.md): `table`, a jump by label addresses, for a walk that is a list of words (without byte rates, as under `-e utf8`, by the number of
ways: docs/dev/lanes/walkutf_report.md); `loop-back`, the newline that
comes back stays in the loop up to the last byte but one. Lists with
three first letters, and lists in capitals or digits, keep `switch` (jobs 121, 122) up to 48 such states; a walk with more, or with over 256 tests, has tables throughout, for
gcc's time (docs/dev/lanes/walkfin_report.md), and so has one over the size limits (`walker-tables`); and a DFA of this route over 111,000 cells goes to the VM (docs/dev/lanes/walkfix_report.md; the number: walkfin_report.md). From 12 `switch` states on the walk's `last` starts past the text, or gcc 14 to 16 hang (K294). Combined passes are a named future customer.

**gcc's work on the group step** (docs/dev/lanes/gccwork_report.md; gcc 15.2, x86-64, only group steps; a
measurement, no build):
- CAUSE: gcc reads the function front to back; a later jump BACK into a state it already read as one-entry makes it
  restart. `(a|b)*a(?:a|b){9}` (1,024 states): 72,778 M instructions against 5,266 M at -O1; about 512 restarts.
- A cure measured and WITHDRAWN: enter the walk through one `switch` naming every state: 10,302 M, walk 1 % dearer, object 12-43 % larger,
  gcc only (hide the number with an empty `asm`; bad for clang). As a table: 711 M, find-all 1.4-1.6 times dearer.
- Real patterns: 439 of 449 cost gcc LESS with a group step than today's artifact; 435 have under 64 states.
- NO compile-time limit is needed: states and emitted bytes already bound it. Proposed, not ruled: one group-step
  state limit with an option; the 4,096-state limit on one path has no option today.

**Moving groups** (captures_tdfa.md): T3 (the default) is NO go. The walk stays ONE function: the entry switch is withdrawn, and
cutting it into functions saves nothing or is unsafe (docs/dev/lanes/growth_report.md; docs/design/plan_row_bodies/ENG-TDFA.md).

**Table or jumps** ([JUMP-TABLE], D243, after the writer): small DFAs are not turned into jump code (D225); D13
stands. What decides is how well the next state can be guessed. Portable other-language form is `switch` on a state
number ([STATE-CODE] note), not the entry switch.

**Character-level DFA** ([CHAR-DFA]; D227, D235): studied; design behind the shared predicate blocks; not built.
