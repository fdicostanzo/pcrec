# joinphase1: "what does the scan prove?" asked in one place (join plan, phase 1)

STATE: built and repaired (review r389, lane joinp1fix), lane/capu4d3fix 0e11b1ea5 merged in. Branch lane/joinp1fix.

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

**Not run:** a whole `make test`, and the sabotage matrix itself. Plants ran the detectors directly, not through the matrix.

The repair lane's checks:

| check | result |
|---|---|
| emitted C against 1c77dceeb, before the merge: corpus and 8,000 generated, ten arms, `byte` and `utf8` | 0 moved |
| emitted C against 0e11b1ea5, after the merge: the same; and with the split's lever on (five arms) | 0 moved |
| test-core, registry, codegen, vm, spec, cli, anchored-match, checkers-d27, memfn-deleg, memfn-arch, strict (b9a24e3cd / aa81198c2) | green |
| mech matrix rows S5583, S5584, S5608 at aa81198c2 | all DETECTED |
| sabotage anchors, reach arms, cloud population | green |

## Review r389's repairs and the second landing (lane joinp1fix, 2026-12-26)

- F1: a SPAN, NEEDS or MACHINE reader asked before E5 stops the compile; LOOSENED's exemption is said at the accessor. S5583.
- F2: three witnesses with a wider span (`one-attempt`, `size-retry`, `size-warning`); each reader told "is the span wider" is now red.
- F3: `ofs_test_of` reads `scans`. A false `run-pinned` or `run-pinned-bounded` answer is red (cand_oracle); a false
  `offset-set-bounded` one stays green in cand_rows, dfa_stamps, core and cand_oracle. No row added for F3.
- F4: a PLAN line under [CHOICE-TIES]. F5 a, b, c: facts_listing 4.6¶5, decisions 4 and 6 above, locate_finish.md.
- Cloud reds: `srccli_files` 176, `src_chdef_nosites` 142; W3.5 now expects E5, which is true (`never_matches` reads the built machines).
- Merge: the one conflict was the mech shard table, regenerated. The split's guard asks the new question MACHINE (was the machine
  lowered with nothing left out?), reader `split-search`, witness, raw count (2,3), row S5584. facts_listing 4.6¶2 covers a split.
  No start-table row of theirs needed a `SAYS_` macro added. U4d-iv's plan line names the witnesses that must stop splitting.

## State at handoff

- Code round of the repairs and the landing on main are main's. abi stays 121; the identity gate's two pins are main's.
- **Cloud `make test`: OWED (main's). Cloud mech rows: OWED (main's):** S5563-S5584 and the changed rows S140, S269, S274, S276,
  S284, S473, S476, S529, S595, S598, S600, S738, S741, S742, S746, S770, S771, S775, S778, S4600, S4797, S4798, S4802, S5224,
  S5276, S5304, S5307; with them S5608, which was not run here. S5585-S5599 are free.
- Rulings: joinphase1's R-1, R-2 applied; joinp1fix's file is empty.

## Step 0, in short

The plan's reader table was taken on lane/k262, which was set aside, so no choice on main asks NEEDS; it is built for the two
listings (R-1). The facts record's seals became a set because the attempt scan never seals E3. Forced answers are a
`pcrec-harness` lever. The long form is in this file's history at 1c77dceeb.
