# looklocarch report: architecture note for [LOOK-LOCATE] and the [UTF8-RATE] table

Lane looklocarch (opus), 2026-12-21. A document only: no product code, no register edit.

## Summary

- **The premise needs correcting.** The accepted loss on `(?<=é)x` under utf8 is not removed by this follow-up with
  the 30% table. In that table `x` is rarer than either byte of `é`, so searching all of `éx` still searches `x`. On
  text half `x` with no `é`: 0.085 G instructions before unit 4, 3.739 G with unit 4, 3.739 G with the table added,
  3.949 G with the table and the whole span. One owner question follows (`loss-stays`).
- **The span half is mostly built.** The wide run, its statement to the kit, the kit's pick and the negative move all
  exist and run on the forced VM route. One rule in `src/facts/req.c` (`rb_top_back_displaces`) withholds the run on
  default compiles, for a reason that no longer holds on primed machines.
- **Population:** of 854 corpus patterns with `(?<=`, the wide run is withheld on 212 (byte) and 218 (utf8). How many
  of those have a primed machine is NOT known; the design's first census must count it, and stop if it is small.
- **No new kit fact is needed.** The run carries it. Unit 4's context stays a filter.
- **Table and span are independent**, each landable and measurable alone.

## Note

- Path: `docs/design/memfn/look_locate_arch.md` (STATUS DRAFT, FORM full).
- Tree: T = 345f7b1b7 (lane/u4tri3). The note says which cited sites differ on main: unit 4's only.
- Remodels first, both byte-identical: RM-1 stores the consumed run and the wide run side by side; RM-2 moves "which
  run is this machine's landmark" to where the machine is known, and deletes the prediction made before it.
- Finding F-1: `(?<=foo)[ab]` states no run because an unstated one-position run counts as a landmark to keep. This
  also stops the plan row's own example, `(?<=\x00\x01)[a-z]+`. It costs speed only, never an answer.
- Brief against tree: the premise test passed on all six patterns. Two additions: the two searches also disagree in
  byte mode (`(?<=é)xy`: `x`, then 0xC3), and the lookahead half already works on the DFA route.
- Register: rows 1, 10, 21, 22, 24, 30, 31, 32, 37, 40, 41, 47, 48, 56 looked up. One row proposed (the kit scanning
  from an exact context position) and one re-aim proposed (row 10's event).
- For the plan, if the manager agrees: [SPAN-PICK-UTF8] is answered by the table; [L3-BYTE-LANDMARK-WIN] is absorbed
  for primed machines.
- REQ-OPEN: no result of the bench's six-table run was found. It affects the table's numbers only.

## Owner questions

- **loss-stays**: accept that unit 4's loss on `(?<=é)x` stays under the 30% table? Leaning: yes, keep the table, treat
  the loss as the price of any fixed table (`--analysis` is the cure), and build the follow-up for its other gains.
  Full TODAY / EXAMPLE / LEANING in the note.

## Checks

- Premise, table and span probes: `docs/dev/lanes/looklocarch_evidence/probe.sh`, on T's binary.
- Census: `docs/dev/lanes/looklocarch_evidence/withheld_census.py`, run twice with the same counts.
- Instruction counts: one run each on synthetic text, a sign check only. Re-run: `docs/dev/lanes/looklocarch_evidence/signcheck.sh`.
- `make -s test-plan-lint`: PASS, 0 violations. `make test-doc-lint`: 20 passed, 0 failed.
- `scripts/summary_lint.py --drift`: two summaries drift (`checkers_lookaround.md`, `pred_mapping.md`), neither from
  this lane's files.

## STATE AT HANDOFF

- Branch `lane/looklocarch`; the note, this report, the evidence scripts and one index line.
- Last rulings entry applied: none (the rulings file is empty).
- Owed runs: none. Next: the critic round, launched by the manager.
