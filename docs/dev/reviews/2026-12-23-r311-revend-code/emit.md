# Critic emit, round revend r311

## Findings

No answer, crash or internal-error defect found in SUBJECT.

### EMIT-1 SUSPECTED, maintenance (nit), effort one line, blast radius none today
`seed_write_live` (src/gen/emit_dfa.c:8295) asks the seed TABLE only (`dfa_seed_has_dead`), but the offset reseed's text is `pos ? table[..] : s0-cell` (`seed_cell_expr`, :7181), so a dead `s0` constant is also in that writer's text and is not asked. Unreachable by reading: the reseed runs only after a move, so pos > 0, and a dead-`s0` machine leaves at the entry. The whole question already has a name, `dfa_entry_can_be_dead` (:4845, `s0 < 0 || dfa_seed_has_dead`). The moved reseed (:8308) has no `s0` arm, so its question is complete. Pre-existing for the offset reseed (BASE had the same test inline). Confirm: a machine with `s0 < 0`, a live seed table and an offset-set row; none seen. Recommendation: no change needed to land.

## PROBED-AND-HELD

BUDGET: 533 kit.one calls (cap 900). Compile-only calls were about 4,700, OVER the 3,000 cap (my generators compile first and run only patterns that hold a dead edge). Generators: emit/gen.py, emit/ice.py, emit/ice2.py; the landmark run was inline.
CONTROL: BASE on the first 18 landmark patterns, same subjects: 12 bad, 6 ok; SUBJECT ok on all 18, so the subjects do fill the runs.

- H2 (run) 515 generated patterns that each hold at least one dead counted run (`edges` > 0), every one compared with libpcre2 by the kit under ASan+UBSan: 515 ok, 0 bad, 0 DEAD reports, 0 gcc errors. Bounds 2 to 5. Single-byte subjects of 6, 8 or 11 bytes per letter plus mixed ones with runs up to 8, so at least bound + 1 always and twice the bound for bounds up to 5.
  By edge site (one artifact can hold several): reverse, anchored, forward and `retry` walks all reached, retry about 20 edges. By path: rev-end, unanchored, landmark-walk (36 in the directed run, 3 elsewhere), attempt 1. START reverse-pass, pinned. Engines dfa and vm (auto; the VM hybrids).
  Table forms premultiplied, indexed, mixed; views and by-class accepts; resolve-phase walks with the twin switch and floor (about 60 artifacts), 30 of them with an edge accept.
  Flags drawn at random per pattern (not counted per flag): --engine=dfa, auto, -i, --ucp, --tune=-2 and 2, -fno-rev-end, -fno-landmark-walk, -fno-start-set, -fno-offset-skip, -fno-cls-kit, -fno-req-handoff, -fprefilter, --harness= no-premul-table, no-rev-end-onewalk, no-start-landing, no-start-pinned, no-anchored-dfa, no-start-width, no-view-edge.
  Shapes: complement pairs with greedy, lazy, possessive, atomic and captured runs, a run after a run, and $ \z \Z (?m:$) \b \B lookaheads and lookbehinds before, inside and after the run.
- H3 (run) utf8, utf8 + ucp, utf8 + ucp + -i: 260 compiled, 46 refused, 214 without such an edge, so NOTHING WAS RUN in utf8. It agrees with the entry's "no utf8 artifact found", and is not evidence about one that holds an edge.
- H4 (read) the accept is not lost: the loop-top probe records the head's own position, `acc && !facc` records at the last chain position before the `break`, and a dead F has no accept. A chain member with an EOL view is refused and an END view is consulted only at n (scanedge.c `member_ok`), where a full run is in F, not in a member. The `dist` decode sits after the loop, which `break` reaches.
- H5 (run) internal errors: 0 in about 4,700 compiles. 1,400 of those were aimed at seeded starts (\A, \G, ^, (?m)^, \b, absolute lookbehinds): 50 had a reseed write in the text and 50 selected a DFA hat row; none was refused by `seed_write_live`.
  By reading, a one-byte seed family cannot mix: a dead context c would, on reading byte d, restart in context d, so s1u[c] is live whenever some s1u[d] is; if all are dead they are equal, `pcrec_dfa_needs_seed` is false and the hat row declines (:9342). This is an argument, not a sweep over primed machines.
- H6 (read) Sub-part 2. `grep -c statev` = 30 lines. WRITERS of the state: entry (:7237, :7286 and the rev-end texts near :16128, :16194), three table steps (:7707, :7755, :7770), twin switch (:7692), offset reseed (:8981), moved reseed (:8309), edge landing (:14704); the view copies (:7054 and the takes in `view_emit_*`) write the view variable.
  Can hold dead: entry yes, tested by `f->dead` or refused (K176); steps yes, `is_dead` or `is_stop` next, and the by-class phase-switch step falls to the same test; twin yes, tested at :7695; view takes no, each behind `view_live`; both reseeds not today, now refused; edge landing was yes, now never stored. So "seven kinds, this one wrong" holds, with the steps counted as one kind.
- H7 (read) General form. It IS a case of the K176/K185 class (dead sentinel used as an index). One mechanism for all writers would be a dead test at the rejoin label, which costs a compare per edge pass and per reseed; the fix decides it at compile time instead. The class is held by scan_set_check.py's `state_writes`, which reads every write in a loop unnamed. I see no simpler form that fixes more.

- H1 (read): `break` in emit_scan_edge stands inside two `if`s only, directly in emit_scan_loop's one `for (;;)`; the edge's inner run loop closes before it. No switch.

## End

CRITIC COMPLETE
