# capu4d3: [ENG-TDFA] U4d-iii, the split of search and match-here, built switched off

Branch lane/capu4d3 from 5fc9d7e05. abi 121, one event. No default artifact moves but for the new stamp line. That line is 26 bytes of code and total, so a pattern
within 26 bytes of a size cap can now be refused or take a smaller form, as at every abi step that adds a stamp (r388 F1, accepted).

## Summary

Where every group of a pattern sits at a fixed place, a search and find-all can end at the DFA's own span and fill the groups by
addition; match-here stays the VM's. This lane builds that split and leaves it off. `-fno-vm-free-search` (bit 59) refuses it;
`--harness=vm-free-search` of the test binary turns it on; the refusal wins over the lever.

- **Decision** (select_engine.c, compile.c): `EngineFit.search`, and `split_open` for conditions 1, 2 and 5. The driver asks 4 and 6 in
  the block that builds the prefilter, which is condition 3. The `decline-split` row goes back to the unsplit form. Condition 7
  drops `size_term_applies` for a completed split.
- **Emission** (emit_dfa.c, emit_vm.c): the DFA writes the search body and the VM writes match-here. The tie's scan runs in the body, so no
  search calls a match-here entry. `pcrec_cand_finish_vm` asks match-here's hand alone.
- **Stamp**: `RX_VM_SEARCH` `"vm"` or `"dfa"`. The other `RX_VM_*` stamps read a VM cell on a split as section 4.5's table says (r373 F6).
- **Gate**: tests/captures/run_split.sh, in test-anchored-match. It covers r371 F4 (nothing after the reverse floor's line reads the
  caller's own start) and r373 F6.

ON, over the corpus: 514 of 7,226 patterns split, 53 of them utf8.

## Decisions

- **Condition 3 is not a test of its own.** Dropping it changed no pattern (its sabotage row could not go red), because condition 4 is
  asked where a prefilter is built. It is now stated once, there. S5603 is therefore not used.
- **The design's lookahead witnesses for "condition 1" are declined by size, not by condition 1.** They sit in the `declined` arm.
- **Contradictory lookarounds** (`((?=abc)z)`, 10 corpus patterns) become DFA artifacts with an empty scan: the design's exception.
- **Four or fewer corpus patterns with a landmark inside a group** (`(a+?c)`, `((?:a{0,2}a)+c)`) keep today's scan, where the same pattern without
  the group has a landmark walk. No loss against today; an unlock for later. The gate caps the count at 4.
- **An artifact that exports the search alone** keeps a VM program nothing calls (three unused-function warnings). No option asks for
  such an artifact, only the internal entry request. Answers are right. Left as is; it needs a look if that request becomes public.
- **Overlap with lane joinphase1**: compile.c, harness_levers.def, internal.h, emit_dfa.c, emit_vm.c. The second to land must
  (1) give `vm_emit_vm_free_search`'s guard a row in their `scan_asks.def`. It must ask whether the MACHINE is exact; their "span" answer is
  yes for every DFA finisher and would make the guard empty; (2) re-check `cand_project`, `req_route_one_attempt`, the FINISH rows and the
  sabotage anchors on them. Their abi is 120, this one 121.

## Checks run

| check | result |
|---|---|
| OFF, corpus, 4 arms (default, `-fcomments`, `--engine=vm`, `--engine=dfa`), against 5fc9d7e05 | equal but for the abi digits and the stamp line, with one exception: `(\p{L}{4})x` utf8 quotes a refused size 26 bytes larger, the new line |
| ON, corpus against libpcre2 | 514 patterns, 77,100 subjects, 36,683 matches, 0 wrong |
| ON, generated | 30,000 patterns, 8,501 split (1,774 utf8), 44,026,146 calls, 3,509,873 matches, 0 wrong, 0 give-ups |
| run_split.sh's cases, on the final source | 46 rows in 20 arms, 0 failed; the search alone, 5 artifacts, answers as the default form |
| anchors, reach arms, plan lint, summary lint, doc lint | green |
| **suites (registry, core, codegen, vm, prefilter, ...)** | **NOT RUN: queued, see State** |
| sabotage S5600 to S5621 less S5603 (21 rows) | each planted in a scratch copy, each red (S5602 and S5605 again after the last edit) |
| `make strict` | clean |

The OFF run, the ON corpus run and the generated run came before the last source edit (condition 3's restatement). Jobs `same`, `off`
and `anch` carry them over to the final source.

## Repairs of review r388 (lane capu4d3fix, lane/capu4d3fix)

- F2: `prefilter_retry` is false on a split; row `rank` in split_cases.tsv, a check in split_check.py, sabotage S5622, design 4.2.
- F3: S5601, S5606, S5607, S5616 now probe the site (each probe run green on the sound build). F6: `split_drop`; S5606 re-aimed.
- F1: above and in the CHANGELOG. F5: listed in [ENG-TDFA]'s row.
- Reds: four twin pins re-pinned (with `RX_VM_SEARCH "vm"` cut out each hashes to the old pin); four manifest rows +26 (that line);
  the three [K37] lines were no compiler calls (two path assignments, one existence test), rewritten in run_split.sh; no allowlist row.
- `tests/ci/cloud_mech_shards.tsv` regenerated for S5622. Gate script: capu4d3_evidence/fixgate.py.

## State at handoff

- Repair verdicts at 82f81a06c, all green: registry, core, cpset, anchored-match, codegen, strict; mech S5601 S5606 S5607
  S5616 S5622 reach and DETECTED. Gate against fa58e369f (7,226 corpus + 9,000 generated): default and lever-on text equal;
  under `--part-inline-rank=R3` only the split's scan head moves (352). Cloud run 51976087012's reds: these three only.
- The parent lane's `240-capu4d3-*` jobs run on worktrees/capu4d3 (fa58e369f): leave it until they end.
- Owed to main: the cloud `mechrows` run for S5600 to S5622; the full cloud suite; asan and ubsan of the new check; at
  landing, the recursion identity gate's two pins.
- The switch-on, U4d-iv, is not started. It waits for loop-mend (D238), and it owns the README and guide sentences.
