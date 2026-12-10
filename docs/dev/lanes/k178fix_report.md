# k178fix — the never-match proof reads only run-reachable views (K178)

## Summary

K178 is fixed at the class level. `pcrec_dfa_accepts_nowhere` scanned every state and view of a machine. Two kinds of state hold accepts that no run reaches: (1) seeds of INFEASIBLE start-index cells (the builder fills the whole cross product of priming row and context atom), and (2) a position view's step on a byte other than its guard's. Scanning them hid never-matches. The function now reads a RUN fact (`Dfa.facts.accepts_nowhere`). The build writes that fact on every machine, using the walk `dist_accepts` already used, started only from the live starts. All five callers inherit the fix with no edit.

Premise test: confirmed on main (`a$b` read `never_matches ... no`). After the fix:
- the six default probes (`a$b`, `^a$b`, `$a`, `\Aa\zb`, `a\Zb`, `(?m)a$b`) read `empty-machine` / `RX_DFA_SCAN "empty"`;
- `(?<=ab)(?<!b)c` reads the same under `--harness=product`;
- the near-miss controls (`(?m)a$\n?b`, `a\Z\n?`, `a$\n`, `(?<=ab)(?<!a)c` under the lever) read `no` and keep their scan.

Every triage claim was checked against the code. Two corrections:
- (a) The walk at dfa.c:3314 ALSO started from every column cell, so reusing it alone fixes instance (2) only. Instance (1) needs the live-cell rule below.
- (b) The triage said "no abi bump". Wrong: never-matching artifacts move to the empty engine, so the lane bumped abi 113 -> 114 (provisional).

Validation done on the lane:
- `make strict`: clean.
- `tests/lookaround/run_product_emit.sh`: all green, product_never.rxt included, the state-count census at its exact pins.
- `product_check` normal and collide: green at the new pins.
- `start_readers_check.py`: green.
- `m6read_check_sab_anchors.py`: 0 stale.
- the two new `.rxt` files under tests/harness/run.sh, default and under the levers: all pass.
- every plant applied by hand: each witness flips as declared.

OWED: the corpus-wide sweep, regen_pins, `make test` and the mech rows (queued, see STATE AT HANDOFF).

## Fix

src/ir/dfa.c:
- `dist_accept_walk` takes its READ as a parameter (`DrRead`): `dr_dist_read` (`dist_accepts`, unchanged) or `dr_accept_read` (any accept, through the shared `pcrec_dview_accepts`, the predicate minimization's filter reads). There is one walker and one start set, not a second traversal.
- `seed_cells_live` (new): the column cells a priming run can select. Row 0 stays whole, because the one-row `seeded` form and the reseeds read it as `s1u[]` at any context byte. A later row r is live with atom u only if some row r' and byte b give `pt->tr[r', class(b)] == r` and `atom(b) == u`: the context byte is the priming walk's last step (`seed_emit_primed`). This over-approximates the runs (every r' is asked, reachable or not). The walk skips dead cells. `pt` is the build NFA's priming table: `build_dfa_body` passes `nfa->prime`, and `pcrec_dfa_edge_views` gained a `pt` parameter, passed by its one caller (src/opt/dfamemo.c).
- `build_dfa_body` writes `d->facts.accepts_nowhere = run_accepts_nowhere(...)` on every machine, at the build, before any pass rewrites `tr`. The scan-edge pass deletes chain interiors from `tr`, so a walk at emit time could miss states and falsely prove a never-match. Minimization keeps the fact: it merges only states of equal accept output. The memo copies the fact with the machine.
- Island machines decline the walk. Their character cells are not byte classes (ir/CLAUDE.md: every byte-path reader declines on them), so they keep the whole-table form (`table_accepts_nowhere`).
- `pcrec_dfa_accepts_nowhere(d)` is `d->n == 0 || d->facts.accepts_nowhere`. A zeroed record claims nothing.

Minimization filter: untouched. It reads `pcrec_dview_accepts` as before, so the two still agree. Construction is untouched, so no state count moves. The prodemit state-count census (51 rows at exact pins) and product_check's count rows are green. STOP RULE not triggered.

Wider effect, by design (one start set): the live-cell rule also narrows `dist_accepts` and the reverse edge-read population on product machines (lever only).

Sibling not changed: `pcrec_dfa_interior_dead` still reads every column cell. A column with only infeasible live cells is therefore not "interior dead". That is conservative, and the lane noted it rather than widened the change.

Second step, out of scope: pruning infeasible cells at construction.

Spec:
- `facts_listing.md` §4.1.2¶12: `empty-machine` is defined over the views a search can reach.
- `match_api.md` §6.3.4's `"empty"` row: the new cause, with witnesses.

## Movers

Default route:
- Every pattern now proved never-matching moves from a scan loop to the empty engine.
- Measured by hand: `a$b`, `^a$b`, `$a`, `\Aa\zb`, `a\Zb`, `(?m)a$b`, `a$\nb` (stamps change `unanchored`/`attempt` -> `empty`, `PREFILTER/TABLE/START/MATCH` follow, the tables go).
- Every artifact also moves in the abi spelling (113 -> 114).
- On the default route the fact is the only reader the change can move: `dist_accepts` and the edge reads exist only on product machines.
- The CORPUS-WIDE count is OWED: job `484-k178fix-sweep` runs emit_sweep (c-default, c-vm, facts, composition, stderr) main vs the frozen PRE-BUMP candidate (scratch `candbin/pcrec`, abi still 113). Every mover it lists should be a never-match class mover. Movers file: `/var/tmp/pcrec-pcrec/scratch/k178fix/movers.tsv`; log: the job's `job.log`.

Lever route: all 41 product_* corpus patterns compiled with main's and the lane's `pcrec-harness` (`--harness=product --engine=dfa`). There is 1 mover, of the same class: `(?m)(?<=\n[ab])$[ab]+?` (a whole-pattern never-match, now `empty`). It was an EDGE-FOLD witness in product_edge.rxt, so it moved to product_never.rxt: EDGE_FOLDS loses one row (3 remain) and S4300 keeps two witnesses. No `dist_accepts` / edge-read narrowing moved any other lever artifact in that population.

## Plants

- **S4400** (prodemit): the live-cell rule removed, so every cell is a start. Hand-applied: `(?<=ab)(?<!b)c` under the lever stamps `"unanchored"` again; product_never.rxt's FILES row reads `_DFA_SCAN *"empty"` and goes red.
- **S4401** (codegen prodemit): the fact read back as the whole-table scan. Hand-applied: `a$b` stamps `"unanchored"` and `^a$b` stamps `"attempt"` (run_dfa_stamps.sh's new `empty` witnesses go red); the product witness goes red too.
- **S4402** (harness core), THE DANGEROUS DIRECTION: the forward walk drops the END view's accept read, a reachable accept treated as unreachable. Hand-applied: `a\z` (and the lever witness) stamp `"empty"`, a static NOMATCH on a matching pattern. Caught by the corpus answers (every `\z`/`$`-pinned `m` line) and product_check's never-match line.
- Re-anchored, intent unchanged: S3990 (the call gained `nfa->prime`); S4194 (`dr_reads` reads `rd`; the plant still drops the edge term); S693 (abi 114/113); S4300 (header notes that its third witness moved).
- S4403-S4409 are unused.

Witnesses and controls added:
- tests/assertions/never_reach.rxt + .gen.py: 7 never-match blocks and 4 near-miss controls, libpcre2 10.46 via p2gen, 97 cases, all pass.
- tests/lookaround/product_never.rxt + .gen.py: 6 lever blocks, 54 cases, pass default and under the levers; its FILES row is in run_product_emit.sh.
- run_dfa_stamps.sh: `empty` witnesses `a$b`, `^a$b`.
- product_check.c: the control case `(?<=ab)(?<!a)c`. Pins 833/79 -> 843/82, collide 812/79 -> 822/82.
- start_readers.tsv: a `seed_cells_live` FACT row.

`verify_pcre2.py` printed SKIP on this box ("libpcre2-8 is not loadable") although p2gen linked `-lpcre2-8` fine. The expectations are p2gen's (libpcre2); the re-verify runs where the oracle loads.

## Abi

Movers exist (`a$b` and siblings: emitted bytes move), so this IS an abi event (D76/D94). The lane bumped 113 -> 114, provisional, and the manager assigns the number at landing. Readers found by grep:
- `src/gen/emit_dfa.c` `PCREC_ARTIFACT_ABI`;
- `tests/codegen/run_codegen_tests.sh` `ABI_EXPECT`;
- `docs/spec/match_api.md` (the guard block's three spellings, the `rx_info` row, §6¶17);
- `tests/mech/sabotages/S693`;
- `docs/dev/history/abi_changelog.md` (new entry);
- the spec hunks above cite abi 114.

Identity gates:
- `run_recursion_identity.sh` FILEPIN is self-pinned to 5acf18fff, the lane's last src commit. The manager re-pins it to the landing merge.
- ABASEPIN is unchanged. Whether the program region of any call-free corpus pattern moved is the recid verdict's question; never-match movers lose their scan body, so (A) may differ on them. That ruling belongs to the manager at the landing.

`make test-codegen` runs inside job 482.

## STATE AT HANDOFF

- Branch lane/k178fix. Last src commit 5acf18fff (abi bump); later commits are tests, pins and this report.
- Rulings file: empty (no R-n applied).
- Owed jobs, queued (nice 19, `bash -n` clean):
  - `481-k178fix-pins`: regen_pins; commits its diff, or exits 1 on a LOSS (uncommitted). The block moved from product_edge.rxt to product_never.rxt should read as a re-keyed twin, not a loss.
  - `482-k178fix-test`: make test, after the pins job.
  - `483-k178fix-mech`: rows S4400 S4401 S4402 S3990 S4194 S693 S4300, after the pins job.
  - `484-k178fix-sweep`: the mover census above.
- A fresh agent reads the four verdicts (`scripts/boxqueue state KEY`, the job logs) and fills the corpus mover count into Movers. If 481 exits 1, a human reads its LOSS list.
- Product_check's pins were measured on this box; make test confirms them.
