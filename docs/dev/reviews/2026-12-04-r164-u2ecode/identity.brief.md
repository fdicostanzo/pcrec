# CRITIC identity (opus): u2ecode — IDENTITY (emitted vs replaced, cost)

Read $R/COMMON.md first (R=/var/tmp/pcrec-pcrec/scratch/crit-u2ecode). Your dir: $R/identity. Budget: 900 runs.

THE ONE QUESTION: Is every change this subject makes on the DEFAULT path a no-op on every machine a default compile
builds, so default artifacts are byte-identical to BASE (and main), at unchanged compile cost?

(a) THE EQUIVALENCE ARGUMENT, READ THEN PROBED: for each replaced predicate (emit_dfa.c `state_acc_varies`,
`dfa_start_from_context`, `dfa_seed_has_dead`, `unanch_start`'s start-accept loop, `locate_rev_end_applies`,
`pf_window_of`, `start_pinned_applies`, `start_landing_applies`, `cand_select`, `dfa_seed_can_be_scan_head`;
known.c `cc_unmarked`, `cc_entry`; scanedge.c `class_invariant`, `member_ok`, `acc_same` vs the deleted
`end_acc_of`/`acc_of` pair; select_engine.c's new `analyses[]` row; nfa.c's wrap gate), state what the subject
reads that BASE did not, and whether it can differ on a CHECKER-FREE machine. In particular read
`pcrec_dview_accept_cmp`'s definition: which members does it compare (accept, adist, the EDGE accept, others), and
can any of them differ between two states or two views of a checker-free machine (the END view, `\b`/`\B` and
ctx-node context atoms, `$`/`\z`/`(?m)$` views, tagged/B3 machines, reverse and anchored machines, utf8)? Build
witnesses for each "can differ" and compare BASE vs SUBJECT emitted C (kit/pair.sh). The coordinator's sweeps
(base-vs-subject over 6,554 + 1,650 rows, main-vs-subject over 1,650) land in $R/sweeps/: read them when they
arrive and do not repeat them; spend your compiles on CRAFTED witnesses the populations may lack, across encodings
(`-e utf8`), `-i`, `--engine=dfa|vm`, and the deny flags that move a site (`-fno-offset-skip`, `-fno-ctx-node`,
others you find by grep beside each changed site).
(b) COST AND DUMPS: compile cost (`perf stat -e instructions:u`, `taskset -c 7`, >= 5 repeats, BASE vs SUBJECT) on
heavy rows: the nested-loop family (e.g. `(?:a(?:b(?:c)*)*)*` nested deeper, `(?:ab(?<=ab)){64}`), the context
family (many `\b` / one-character lookarounds, `(?<=[^a]{16})a|...`), a long alternation, and the new
`analyses[]` row's AST visit on a large pattern: is every delta within 1%? Then every DUMP (`--list-axes`,
`--emit-facts`, any other `--list-*`/`--emit-*` the CLI has) BASE vs SUBJECT: is every delta a declared one
(the spec §2.32 lever column; scripts/emit_sweep.py's new KEY@F rows)?

Findings file: $R/identity/findings.md (exists; APPEND). Deliver: $R/identity/deliver.txt; lanecheck name `identity`.
