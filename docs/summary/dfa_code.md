# DFAs written as code, and who finishes a match
verified: 9059081d43e17ec80de30ec1809dbbce717e8af2 2026-12-31

**The shape.** Code or table is a way of WRITING a DFA, not a third engine (D248). Accepted note:
docs/design/state_code_arch.md (r419): one writer for states as code (today two: the group step `__groups`
in emit_finish.c and the one-start-at-a-time walker `emit_attempt`), and WHO FINISHES a match as one table.
Umbrella [STATE-CODE]; measure (D248): organized decisions, modular structure.

**Finisher table** (D253; design docs/design/dfa_engine/finisher_design.md): ten rows, asked for match-here and search; `fills` =
none, addition or walk; one place writes the choice. On main since 2026-12-31 (d87406dc9); no artifact moved.

**One writer** (D254, D255; `one_writer_design.md`, on lane/onewriter): the writer takes records, units A, B, C,
after the finisher table. A and B move no byte and are being built (lane/onewab); C moves the `^`/`\G` walker's text
and is timed first ([WALKER-RUNS]; 13 cells may lose up to 1.5 cycles). Combined passes are a named future customer.

**gcc's work on the group step** (docs/dev/lanes/gccwork_report.md; gcc 15.2, x86-64, only group steps; a
measurement, no build):
- CAUSE: gcc reads the function front to back; a later jump BACK into a state it already read as one-entry makes it
  restart. `(a|b)*a(?:a|b){9}` (1,024 states): 72,778 M instructions against 5,266 M at -O1; about 512 restarts.
- CURE: enter the walk through one `switch` naming every state: 10,302 M, walk 1 % dearer, object 12-43 % larger,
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
