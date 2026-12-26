# joinphase1: "what does the scan prove?" asked in one place (join plan, phase 1)

STATE: built, waiting for lane/capu4d3 to land first (R-2). Tree: 5fc9d7e05 (main).

## Summary

What the search's scan proves is asked in one place, `pcrec_scan_says(cx, READER)` in `src/gen/emit_dfa.c`, with three questions kept apart:
is the scan's span the match's (SPAN), does it refuse every text without the needed text (NEEDS), was a repeat count loosened (LOOSENED). Every
place that asks is a row of `src/gen/scan_asks.def` with its question; there are 12. No emitted C moves. abi stays 120.

**Against the plan, plainly: no choice asks NEEDS.** The plan's table has readers of it on lane/k262, which was set aside. On main it is built for
the two listings only (R-1), and 42 corpus patterns would move if the choices asked it. The plan has a dated line at its table.

- **The facts record's steps** are a set, with two new ones: the forward machine is built (E4), every machine is final (E5). Both are sealed on
  both scans and on a compile without a scan. An ask before its step stops the compile. Two hand-written guards and the flag `Job.machines_final` are gone.
- **The tie:** each of the 57 rows of the start table is written with `SAYS_<SLOT>(..)`, whose arguments are its answers. A row without the
  macro, or with an argument missing, does not build. **The gap:** a row that is nothing but its macro builds; `make test` catches it
  (`cand_rows_check.py`, `[cand-row-ties]`), a plain `make` does not.
- **The listings:** `--emit-facts` has a section `scan`, `--emit-ir` the rows `prefilter-span` and `prefilter-refuses`. Over the corpus, 126 byte
  patterns have a scan in front of the backtracking engine that does not refuse a text without the needed text. That is where K262 lived.
- **Deleted:** `pcrec_cand_lang_exact`, `pcrec_vm_prefilter_window`, `Job.machines_final`, the two guards, the copy of "is anything needed" in
  `vm_asks_absence` (now `pcrec_states_needed`, as `rev-end` asks it). The per-row fields `presence`, `proves` and `scan` moved out of the two payloads.
- **Size:** src and cli 513 lines in, 223 out (the estimate was 230 and 190). The excess is the walk brought from lane/k262 (about 80), the
  readers' table with the test lever, and the accessor's comments.

## Decisions

1. **LOOSENED is not a proof and has its own readers.** `req_route_one_attempt` asks it for a price since K262.
2. **A test lever, not a flag:** `--harness=scan-ask=READER:yes|no`, in `build/pcrec-harness` only. The shipped command refuses it.
3. **Three raw reads stay,** each listed by file and count in the test, any other is red: the stamp `RX_VM_PREFILTER_LANG` (abi), cover's C4
   (SPAN is yes for every DFA finisher, C4 can say no there), the trace record that compares the accessor with the raw fact.
4. **A wrong SPAN is a refused compile, not a wrong match,** in the two readers `vm-window` and `projection`: they are the two halves of one
   boundary, and lying to one alone trips the assertion between them. The row S140 lies to both, and loses matches; S742 plants S140's line and so lies to `jump-gstart` too.
5. **One listing cell changes meaning by the shared question:** `used` of `req_set` reads `no` for 637 corpus patterns that state no needed text. The
   give-up now asks `req_byte` and `req_whole_run`, whose `used` stays `yes`; no pass asks `req_set` itself there.
6. **S4797 and S4802** now plant in the one guard and in the seal; **S4798** plants in the driver. Their sites are gone. S4797's and S4798's defects are the same; S4802's is not (it was "no engine chosen", now "a seal passed out of order": the old defect is S4797's).
   S4798 was first re-aimed wrongly: I planted it on the unanchored scan, where a finished machine always has states, so it did nothing (job
   229-joinphase1 ended red on it, the other 22 rows as wanted). The check had not lost its reach. The row now plants the same defect, "is it built"
   read off the states, on the anchored scan, where `^\B\b` finishes with none; `run_dfa_stamps.sh` is red on it (run by hand from 80907d677).

## Checks run

Old compiler: main 5fc9d7e05. Compared are the whole C text, the messages and the exit code, `byte` and `utf8`, all modules on.

| check | population | result |
|---|---|---|
| emitted C, ten arms: default, `--engine=vm`, `--engine=dfa`, prefilter on, off, counts loosened, VM with prefilter, no jump, no `rev-end`, size warning | 6,827 corpus patterns | 0 moved |
| the same ten arms | 30,000 generated patterns, 24,750 compile | 0 moved |
| emitted C, every `-f` flag of `axes.def` (30), `-i`, `--ucp`, both ends of `--tune` | 6,827 corpus patterns | 0 moved |
| `--source` files and the `--list-*` tables (`emit_sweep.py`) | 520 files (40 produce C), 7 tables | 0 moved |
| both listings, old against new, every changed line counted | 6,827 corpus patterns | the epoch cells, the new fact, section and rows, and decision 5; nothing else |
| strict; `test-core`, `test-spec`, `test-cli`, `test-registry`, `test-codegen`, `test-vm` | | green |
| S5563-S5582, S4797, S4798, S4802, each planted in a copy, its detector run | 23 rows | 23 found; S5580 and S5581 by the build |
| every sabotage anchor; the cloud tables | 2,445 rows | green |

The listings over the corpus, `byte`: 2,009 patterns with a DFA search and 1,163 with a scan in front of the VM refuse; 126 with a scan in front
of the VM do not; for the rest nothing needed is stated or there is no scan.

**Not run:** a whole `make test`, and the sabotage matrix itself. My plants ran the detectors directly, not through the matrix.

## State at handoff

- Code round and merge are main's.
- **Cloud `make test`: OWED (main's).**
- **Cloud mech rows: OWED (main's).** New: S5563-S5582. Changed: S140, S269, S274, S276, S284, S473, S476, S529, S595, S598, S600, S738, S741, S742,
  S746, S770, S771, S775, S778, S4600, S4797, S4798, S4802, S5224, S5276, S5304, S5307. S5583-S5599 are free.
- **With capu4d3** (whoever lands second): `scan_span_is_match` is the old accessor A; `cand_project` and `req_route_one_attempt` ask
  `pcrec_scan_says`; every start-table row's `.slot = CAND_SLOT_X` is `SAYS_X(..)`, so a new row of theirs does not build until it has one; one row
  each in `harness_levers.def`; `srccli_all` in `tests/lib/populations.tsv`; the generated mech shard table. A new reader of
  `prefilter_collapsed` or of the erasures is red in `scan_asks_check.py`.
- No abi event. The specs moved are `facts_listing.md` and `ir_listing.md`.
- **R-2, NOT YET DONE, waits for main's word:** capu4d3 lands first. Then: merge main; its guard in `vm_emit_vm_free_search` calls the deleted
  `pcrec_vm_prefilter_window` and must ask whether the MACHINE is exact, `!cx->job->nfa.erased`, not SPAN (yes for every DFA finisher): a new
  question and a row in `scan_asks.def`, answered in `pcrec_scan_says`, with its witness in `scan_asks_check.py` and a sabotage row (S5583 on); new start-table rows take their `SAYS_` macro; strict, the gate against the new main,
  S5608.
- Last ruling read: R-2. Applied: R-1.

## Step 0

**What main has that the plan did not know.** The plan's reader table was taken on lane/k262, which was SET ASIDE (review r381). K262 was
fixed at the give-up instead. So on main `scan_proves_needed`, `pcrec_nfa_needs_run` and "where the test stands" do not exist, and
**no choice on main asks fact B** (does the scan refuse every text without the needed text). Asking B where the plan's table has it
would bring back the 42 corpus movers and r381's prices. The gate is 0 movers, so it is not done: B is built for the two listings, which
is what makes K262 visible, and as the named question a later reader can ask. Its machine half is taken from lane/k262 (2c06f4e38; r377: 0 false yes).

| reader on main | asks today | becomes |
|---|---|---|
| one attempt drops the test (`req_route_one_attempt`) | count loosened, raw | C by name: a price since K262, not a proof |
| `dominated` drops the test (`req_proving_scan`) | whose search stands for it | the rows' answer, tied (task 3) |
| where the test stands, both lines | not on main | - |
| the VM's window end; `cand_project`; first jump, the `\G` line | A, through two functions | A, one accessor |
| end marks; size retry of the collapse; first jump | count loosened, raw | C by name |
| `--emit-ir`, the size warning | count loosened, raw | C by name; the listing also prints A and B |
| stamp `RX_VM_PREFILTER_LANG` | the machine's count bit | stays (abi) |
| cover's C4 | the DFA's own "something was loosened" | stays raw: A says yes for every DFA finisher, C4 can say no there |
| NEW `vm_asks_absence` (K262) | is anything needed stated | `pcrec_states_needed`, the one home (it has two readers already: `rev-end`'s R5, the compound) |
| NEW U-A1's table, U-A3's `present`, `front` | which scan; does the test stay in front | no reader of A, B or C; unchanged |

**Order.** (1) steps of the facts record: "forward machine built" and "machines final", sealed on both branches and without a scan; both
hand guards go. (2) B's machine half as a fact; accessor for A, B, C; readers one by one. (3) the forced-answer lever and the witnesses.
(4) the tie on all 57 rows. (5) listings with their spec. (6) sabotage rows, pins, gate.
**Why sealed steps become a set:** the attempt scan never seals E3, so with one rising number a later step would make E3 facts look
askable there. An ask of a new step before its seal is always the internal error, never `absent`.
**Forced answers live** in `build/pcrec-harness`, as a row of `harness_levers.def` (`--harness=scan-ask=READER:ANSWER`): no new build, and
the shipped CLI refuses it. The readers are rows of one small table, each with its question, so the test counts them.
**Estimate again,** without forms and `island`: about 230 lines in, 190 out, of which about 110 / 100 are table rows rewritten in place.
**abi: no event.** No emitted byte moves. The listings are not artifacts; their specs move here. 120 stays.
**Shared with capu4d3:** the accessor A (they list it last), `cand_project`, `req_route_one_attempt`, the comment block at `EngineFit`'s
collapse field, the FINISH rows (I change only each row's `.slot` text), `harness_levers.def` (one row each). Whoever lands second re-does the rows by script.
