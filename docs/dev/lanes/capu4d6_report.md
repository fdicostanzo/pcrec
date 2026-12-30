# capu4d6: main, with the false-refusal fix, merged into the fixed-place branch
Branch lane/capu4d4, main 71a5ba30e merged in (7e5cc4aad). No source line was changed. It waits for the owner's `byte-loop-gcc`.

**Answer: the two units meet without a defect.** A pattern whose VM-free search is dropped compiles, or is refused, as
under `-fno-vm-free-search`: the same artifact text, the same message.

## The meeting, read and run
`([A-Z])\p{L}{1,80}, \p{Lu}\p{L}{1,80}` under utf8 does both at the shipped limits.

- **Is the split denied in the second round too?** The denial does not carry over; the split is tried and dropped again in every
  run, since each starts from the caller's options. The result is the same. The extra tries cost 7 % here (10,316
  against 9,676 million instructions). `limits.md` §8.4¶1e says so now.
- **Can a dropped attempt set `row_waits`?** No. `decline-split` is taken ahead of the table and of the ask.
- **Which refusal is told?** The last run's at the position asked for, as in the denied build, word for word.
- **Over the corpus** (`capu4d6_evidence/meet.py`, `meet.txt`): 7,655 patterns, two encodings, four sets of lowered limits, the default
  against the denied build. Every dropped split gives the denied build's outcome, text, notes and retry rows. In 23 compiles
  a dropped split and a waiting row met (14 compile, 9 are refused); two of the four sets reach that, the other two do not.
- One difference, not of the meeting: `(a){2,4}?` in utf8 ships as a split (the smaller text) at a limit that refuses the denied build.

## Tests
- `run_fallback_table.sh`: the pattern above, with the rows of all its runs, its text against the denied build's, and its refusal
  under `--size-cap=refuse` against the denied build's. 334 of 334.
- `fallback_forms.py`: `-fno-vm-free-search` is a fourth form (the way back of `decline-split`), and `split-wait` a required pattern.
- S5987 (the split is not dropped in the second round) and S5988 (the wait is lost after a dropped split): both DETECTED, 4 checks each.

## Merge
- D3 floors measured on the merge: 174 / 770 and 225 / 884 on the default cells, 6 above this branch before; against main, the loss
  ea5d589fb accepted. No other corpus pin moved. Mech shard table planned again; identity gate pinned to 7e5cc4aad.

## The option sweep's arm floors (R-1)
- Stale under the new default, mended in `scripts/emit_sweep.py`; no other floor was red. Witnesses: `(abc)+` for `(ABC)`, `(a)\1` for
  `(\b)x` (byte, utf8); both still read the step by default.
- `--harness=no-end-window`, byte: floor 272 to 253. With `-fno-vm-free-search` on both sides the arm changes 288; the 35 between
  all read `RX_VM_SEARCH "dfa"`, and none joined (`capu4d6_evidence/armloss.py`, `armloss.tsv`).
- `run_arm_floors.sh` whole, PROCS=8: `PASS: run_arm_floors: every DIFFER floor holds`. `emit_sweep.py`'s own test: 49 of 49.

## Checked
Green on the box: strict, test-codegen, test-registry, test-doc-lint, test-spec-history, test-plan-lint, test-ci-shards, test-resource,
test-claudemd-size, test-rxtsource, run_split.sh (7 of 7), `cloud_population.sh`, the sabotage anchor and reach checks. The D3 floors were
re-measured, not run as a gate. Not run here: the whole `make test`, the identity gate; the cloud runs have them.

## STATE AT HANDOFF
- Last ruling applied: R-1.
- OWED: none
- Cloud runs, no verdict yet: `test`, `recidentity`, `mechrows` (28 rows) at 42610131f, `axes` at the tip, all named capu4d6. After
  42610131f only `emit_sweep.py` and these files changed. The runs of capu4d5 and capu4d4c were left alone.
- At the landing: re-pin the identity gate to the merge; the shard table is current for this tip only.
