# Findings of the critic census, round onewab-code

## Findings

**Answer to the question.** One spelling: yes for every reader of a `Dfa` cell (no missed site). One writer of DFA states as code: yes apart from `emit_attempt` (accepted until C). Sentences around it: not all agree (below). No answer, speed or size defect found by this lens.

### CENSUS-1 CONFIRMED (maintenance/check, small; blast: the test-only lever only)
`--harness=state-records` does not check the start records. `src/gen/state_code.c` `pcrec_code_start` calls `write_ways` with no `check_ways`/`check_go`; only `ask` (:`if (w->checked) check_state(w, s, t);`) checks. `src/core/internal.h:340` says the writer "refuses a customer's record that breaks state_code.h's promises (... a jump to no place)"; `CodeStart` is such a record.
Probe: `R/census/x.tvBw/p.c` (state_code_check.c, one start jumping to `CODE_READ - 5` with `nreading` 0, lever on), built with ASan/UBSan against S/build/libpcrec.a: observed `start jumps to reading 5 of 0: ''` (accepted; `label` indexes `said[5]` of 1 byte, inside the arena so ASan is silent); expected "a jump to a place there is none of". A state number >= nstate in a start would index `queued[]` the same way. Defect of this change. Fix: in `pcrec_code_start`, `if (w->checked) for (i..n) check_ways(w, -1, c[i].way, c[i].nway);` plus one broken-start row in state_code_check.c; or say "state records" in internal.h. (By reading, the order promise "ways stand in the order of the first class" is not checked either.)

### CENSUS-2 CONFIRMED (doc, trivial)
`docs/design/dfa_engine/CLAUDE.md:17`, added by this branch: "`one_writer_design.md` — [WALKER-RUNS] design (PROPOSED, revision 3, r436 answered, D254)... its speed marks failed on one class". The document's line 3: "Status: ACCEPTED, revision 3 ... BUILD GO for units A, B, C (D255)". Fix: "ACCEPTED (D255); A, B built".

### CENSUS-3 CONFIRMED (doc, trivial)
`src/gen/emit_finish.c:13-17`: "No test is written for one, and each test below is free to answer either way on it. The end itself is tested in every state all the same". No test is below any more; they are in state_code.c, and state_code.h already states the rule. Fix: "each test the writer makes (state_code.h) ...".

### CENSUS-4 SUSPECTED (doc; the register's exception list is short)
Register row 52 (`docs/dev/guide/architecture.md`) lists the "another question" sites, but two more places ask a self-step in another representation and are not named: `src/opt/mark_regs.c:491` `e->from == e->to ? 0 : ...` (move order on the register graph's edges; BASE had it) and `src/gen/state_code.c:545` `t->way->go.to != s` in `plain` (on a CodeState record, where a self-step whose writes cannot fold is a way, not `stay`). Neither should read the `Dfa` primitive; name them in the row (or in internal.h's comment) so "one spelling" is checkable. What would confirm: the manager's reading of "the one spelling of that question" (cells only, or every representation).

### CENSUS-5 SUSPECTED (doc; contradiction partly from the design)
one_writer_design.md section 3: "The loops are open text in each state ... the noted deviation of the architecture register's row 61, now with two customers". Row 61 still lists only the window byte loop and the statement composer, and says `<p>__groups` is "Not one of them". The loops now have one home (`write_loop`, `write_loop_writes`, state_code.c). Fix: one clause in row 61 naming them. Confirm: whether row 61 means the whole walk (then no change).

### Nits (one line each)
- CENSUS-6: `internal.h` comment of `pcrec_dfa_stays`: "a byte class, or a finish's last newline" omits an island's character-atom cells, which `pcrec_dfa_ncell` includes.
- CENSUS-7: state_code.c `has` is a third private copy of the `uint8_t[32]` bit test (`known.c:74 kn_has`, `lmwalk.c:60 lm_has`; 17 inline spellings in src/); pre-existing pattern, no shared helper exists.
- CENSUS-8: design section 2 says `pcrec_code_open(machine, scope, out)`; built as `(m, out)` with the arena (header says so; the design line is stale).
- CENSUS-9: `tests/core/label_printers_check.py` does not see a label literal followed by a comment (`"q%d: /* state %d */\n"` and `// ..` give `[]`; probed with its own `labels()`); the docstring's "WHAT IT CANNOT SEE" does not say so. No such printer in src/gen today.
- CENSUS-10: at landing, `docs/summary/dfa_code.md` ("today two: the group step `__groups` in emit_finish.c ...", "being built (lane/onewab)") goes stale; `docs/design/state_code_arch.md:58` still names `STAYS` and `one_way` (a dated site map; leave or mark).
- CENSUS-11 CONFIRMED (doc, this change): `tests/base/eol_scan_avoidance.rxt:362` still says "the pure-stay primitive (emit_dfa.c `dfa_edge_stays`)"; the function is deleted. Fix: `pcrec_dfa_stays` (src/core/internal.h).

## PROBED-AND-HELD
- Self-step census over S/src, cli, lib, memfn (greps of `tr[`, `== / !=` against state variables, `tr[]`-loaded locals, `scan_next`, `from/to`, `go.to`, "stay"/"self-loop" comments): every `Dfa`-cell "stays" asker reads the primitive: emit_dfa.c `stay_set`, `pick_skip_states`, `cand_from_escapes`; scanedge.c `collect` (haspred, view head, unbounded head); mark_regs.c `stays_by` (class and last-newline cell, with the list); emit_finish reads `regs.incell`, which comes from `stays_by`. Other questions, correctly left: scanedge.c chain walk `t == s` (commented), `dfa_reseed_exact`, `dfa_s0_reentered`, known.c, emit_dfa `pick_skip_states` `onedst`, ir/dfa.c prime table rows, mark_regs `settled`, minimize/partition.
- Readers of deleted or renamed names (`dfa_edge_stays`, `one_way`, `write_state`, `write_run`, `write_end`, `write_moves`, `write_jump`, `STAYS`, `state_label`, `reading_label`, `add_move`, `list_bytes`, `add_class`): none live in src/tests; only S4610's header (says "until 2026-12-31"), the S6040 plant, dated design docs/journal/ledger, and `tests/base/eol_scan_avoidance.rxt:362`, which still says "(emit_dfa.c `dfa_edge_stays`)" (CENSUS-11).
- `scripts/m6read_check_sab_anchors.py` on S: 2,668 rows, 2,767 anchor sites, all resolve.
- `label_printers_check.py`, `harness_levers_check.py` (17 rows), `check_claudemd_size.sh --all` (tests/core/CLAUDE.md 12,267 of 12,288): pass. The label list's 12 rows match src/gen; DFA state labels only in state_code.c, and emit_attempt's.
- Design section 9, unit A/B rows: S59xx anchors moved to state_code.c: done. S5921, S5926, S5910, S5927 stay in emit_finish.c unchanged (anchors resolve, no respelling was needed for 5910/5927); S5930 respelled: done. `tune_return_check.py` READERS: done (emit_finish.c has no `tune` left). Register 52 closed, 63 names state_code.c: done; 64 half, 65 untouched: as expected before C. Section 8: S4610 on internal.h, new row for the ignored list (S6037), label list, record lever: done. C rows: not built, not a finding.
- Section 4's A/B moves (the writers, `test_of`, `choose`, `intervals`, `Move`, `OneWay` out of emit_finish.c): done.
- House rules on the new files: predicates of the three tables are pure; tables are first-match via PCREC_FIRST_ROW; no dead struct field found (`from`, `CODE_DONE`, `CodeState.writes` have only the test as customer until C, as the design says); limits_check names the three sentinels; src/gen/CLAUDE.md, tests/core/CLAUDE.md, tests/captures/CLAUDE.md lines present; populations.tsv moved with the two new files. The lever is not in docs/testing.md, nor is `finish-listing` (no rule found that needs it).

## End
CRITIC COMPLETE
