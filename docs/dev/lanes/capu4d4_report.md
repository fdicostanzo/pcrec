# capu4d4: [ENG-TDFA] U4d-iv, the search that needs no VM is on by default

Branch lane/capu4d4, cut from main at c1a3982e8, main merged in (9fe13ceee: the kit's macro loop, 43146529c). abi 121 unchanged (D207: a choice moves, no scaffold text). Ready to land; it waits.

## Built

- **The switch.** `src/core/axes.def` gives `-fno-vm-free-search` the default ON and `split_open` (src/opt/select_engine.c) reads it.
  The test lever `--harness=vm-free-search` is retired; what used it now asks the default against the deny.
- **The gate** (tests/captures/run_split.sh) gained an arm `movers`: a model that reads nothing of pcrec (split_model.tsv, 33 hand
  rows, and the fixed-place model of U4b) says which corpus patterns the default moves, and the set must be equal.
- **Three latent defects of U4d-iii, found by the suites once the form was the default, and repaired.** No plain artifact moved.
  (1) An artifact that keeps only some entries wrote VM helpers nobody calls, which gcc refuses under -Werror; they are left out now
  (`vm_body_called` and its neighbours, src/gen/emit_vm.c). (2) The same artifact forgot the machine its own tie walks, and four corpus
  patterns were refused with an internal error (`dfa_member_machines`, src/gen/emit_dfa.c). (3) Under `--vm-entry-shape=1` the inlined
  search body was counted as the scan's one caller, so a `--part-layout` request was held.
- **Sabotage rows**: S5952 (default off again), S5953 (not taken with six groups), S5954 to S5956 (the three repairs). Not used: S5957-S5959.
  Re-aimed: S5600 to S5622, S5790, S5791, S5793, S5794 (the lever), S85, S264, S515, S1008, S1919, S5260, S5459 (witness or anchor).

## Movers

`movers.py` (scratch) over 8,271 distinct (options, pattern) pairs of the corpus and pcrec-bench, old compiler c1a3982e8 against new:

- 585 move (78 utf8, 9 from pcrec-bench): for 575 the search now ends at the DFA's span (`RX_VM_SEARCH "dfa"`); 10 can never match and
  become the empty DFA artifact (the design's exception). 559 are refused by both compilers alike.
- The new default equals the old compiler with the lever on, and `-fno-vm-free-search` equals the old default: 0 differences each way.
- 532 distinct texts, the number capnight timed. The design's 471 are all there; the 61 more joined the corpus after its census
  (2026-12-24). No mover lies outside the design's admitted set.
- `\b(\d{4})\b` and its kind move. **No exclusion was added** (`four-digit-loss` is the owner's). Should it be wanted, it is
  one more condition in the `return` of `split_open`, src/opt/select_engine.c.

## Checked

| check | result |
|---|---|
| run_split.sh: the default's splits against libpcre2, the model, the entries | 7 passed, 0 failed: 566 patterns, 84,900 subjects, 40,737 matches; 574 move and 372 stay as the model says |
| run_span_store.sh | 5 passed, 0 failed |
| every corpus pattern that splits, 6 entry requests, 3 arms (byte, utf8, utf8 checked), built by gcc with -Werror | 509 patterns, 9,162 artifacts, 0 failures |
| sections green on the box: registry, core, codegen, vm, compound, partlayout, prefilter, anchored-match, rxtsource, tune-dial, premul-table, endmark, entry-shape-identity, vm-frameless, search-pinned, start-landing, findall, resource, cli, spec, knowledge, possessify, rungselect, mrl, island, altcls, counterk, frame-buffer, capturediff | rc 0 |
| sections red, repaired, their scripts run again | cpset-structure, startset, prechecks, cand-oracle, findings, dfa-uniform-fold, fallback-table, ucp, memfn-deleg, checkers-d27, lookaround, startbnd: green |
| after the merge: @SECT@ | @RES@ |
| `test-tiered-entry` (not part of `make test`) | **RED, 3 checks, and red before this branch**: the old compiler c1a3982e8 gives the same three lines, corpus part included |
| `make strict` | clean on the merged tree |
| every sabotage row's reach probe, old compiler against new | 5 rows had lost their witness (S264, S515, S1008, S1919, S5459); all re-aimed |
| ubsan, asan, axes, recidentity; the changed sabotage rows | **not run on the box**: the cloud runs below |

**The reds, and how each was mended.** No answer was wrong. Most were witnesses naming a pattern with fixed groups as an example of the VM's
search; each now takes `-fno-vm-free-search` or a pattern of the same shape whose group moves:
- cand-oracle: the witnesses of cand_oracle_witnesses.tsv, each at its own row; no row lost its last pattern. fallback-table: nine sequences
  take the deny, and a new one, `seq-split`, holds the new first rung (`decline-split`, then today's rungs).
- memfn-deleg: `(x+)y` is `(x+)(x*)y`; `(x+)abcd` takes the deny. startbnd: `((?:foo)+)(?<!e-acute)` is `((?:foo)+)(?:foo)?(?<!e-acute)`, twice.
- findings, w-c4: the search lost no speed form; the cell's witness had left its site. It now has a moving group.
- dfa-uniform-fold: the check was wrong. It knew a DFA scan by its byte-class table; a one-window search has none, as match_api.md 6.3.4
  allows. It now also knows the DFA body of a VM artifact by its function.
- checkers-d27, an exception granted by main: `(a)(?<=ab)c` takes the deny, expectation unchanged. It can match no subject, so the default
  now proves it empty, where main keeps it on the VM: a gain.
- ucp, the same kind of exception, by the rule "never matches, and every group at a fixed place": 8 routes go from vm to dfa, matrix.rxt:198
  `((?=abc)z)`, 247 `((?=ab|cd)z)`, 296 `((?=a|bc)z)`, 510 `((?!)z)`, 1510 `((?<!)z)`, 2191 `((?*abc)z)`, 2247 `((?*ab|cd)z)`, 2303 `((?*a|bc)z)`.
- lookaround: six state counts of product_state_count.tsv (`((?<=abc)z)` and its kind) go from 2 to 5, within the census ceiling: the exact
  machine is counted, no longer the VM's start filter `z`.
- One floor went down: startset, 7 to 5 (two patterns that never match are now empty).
- Pins that lost rows, by name in commit ea5d589fb: 12 of the start-set DFA manifest, 26 of the D3 floor. Four looked at
  (`(\b)x`, `((?<!a)z)`, `((?<![ab])z)`, `\b(\d{4})\b`): each now takes the one-pass byte loop, "cover", in place of a skip to a start byte.
- S5952 to S5956 were not run here; that they are DETECTED is for the cloud to say.

## Repairs of the contract

- docs/spec: tuning.md (the option's row, 2.63, the dial row of 5.4), match_api.md (6.3.4, 6.3.5, 6.3.8), cli.md (1.12: `--trace` prints
  nothing for a search the DFA finishes, and how to get it; 1.13), ir_listing.md 1, pattern_language.md 4.5; lib/pcrec.h (two comments).
- docs/guide/tuning-and-limits.md (`--engine`), README's engine row, CHANGELOG, fixcap_design.md's unit table, plan.md [ENG-TDFA].

## For the landing

After the merge, in this order, each under `scripts/boxlock run`:
1. `make`, `make strict`; `python3 -I scripts/regen_pins.py --base <main before the merge>`.
2. tests/codegen/run_cpset_structure.sh: where a stamp of manifests/m5_stage1_stamps.tsv moved, take the value it prints.
3. The shard tables: tests/ci/cloud_units_plan.py `mech` and `axes`, then `bash tests/ci/cloud_population.sh`.
4. tests/codegen/run_recursion_identity.sh: FILEPIN and ABASEPIN to the landing merge (here: af3940bc0, the merge of main).
5. `bash tests/captures/run_split.sh`: the `movers` arm re-asks the whole set on the merged tree.

- **The night's timing tool** (docs/dev/lanes/capnight_evidence, `night.py` and `trial.sh`) asks `--harness=vm-free-search`, which is gone
  here. Tonight's runs use trees without this branch. A later run compares the default with `-fno-vm-free-search`.
- D208 section 6 gates the merge: the timing verdict comes first.

## STATE AT HANDOFF

- Rulings applied: R-BOX (the only one in capu4d4_rulings.md).
- OWED: none
- Cloud runs at the tip, no verdict yet: `cloud/main/{test,recidentity,axes,ubsan,asan}/capu4d4c`, and
  `cloud/main/mechrows/capu4d4c.rows.*` (two runs, the 38 new or changed rows). `capu4d4a` and `capu4d4b` are superseded.
- The full `mech` kind was not asked for; worth one run at the landing, as detectors outside the 38 rows may have moved.
- Open with the owner: `four-digit-loss`; the timing verdict of D208 section 6.
