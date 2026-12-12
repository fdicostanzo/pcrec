# tdfaeval — evaluation of the shared-sentinel tagged finish ([ENG-TDFA]) — report

Lane tdfaeval (opus), 2026-12-12, branch lane/tdfaeval from main a8f52579f. Evaluation only: no edits under
`src/`, `cli/`, `lib/`, `memfn/src/`; no make test, no suites, no timing. Deliverable:
`docs/design/dfa_engine/tdfa_eval.md` (Q1-Q7 with evidence), instruments and outputs in
`docs/design/dfa_engine/dfa_captures/eval_*`.

## Pipeline as it would run

LOCATE unchanged: today's forward walk to the match end E, reverse walk to the start S (anchored patterns:
forward only). FINISH: the tagged ANCHORED machine entered at S with byte S-1's context, stepping S..E-1, the
end views resolved at E, groups read off the final state (register, or a fixed offset from S or E). It sits
where the hybrid calls `rx_match_anchored` today (route (B)), keeps today's pass count (three passes over the
span), and cannot fail. Evidence: the emitted `x(a|b)+y` artifact (`RX_ENGINE "vm"`, `rx_prefilter` forward +
reverse to a window, then the VM at its start) and its `--no-captures` twin (`RX_ENGINE "dfa"`, same walks,
`rx__match` the anchored walk with a per-byte accept probe and dead test) (tdfa_eval.md §1). Not the reverse
pass (no forward priority there), not the forward scan (stage 4: start tags, ops over unmatched text).

## Findings per question

- Q1 (tdfa_eval.md §1): pipeline above. PREMISE CORRECTION: inside [S, E] the state is never dead, so a
  known-span finish has no dead test to share; the compare is free only if the finish reuses the generic walk
  (which pays accept probe + dead test per byte) or the machine already has scan-edge heads (today's
  `--no-captures` artifacts: anchored machine 196 of 820, any machine 306, `eval_stopcount.py`).
- Q2 (§2): Moore split over 739 measured: +1,207 states on 123 rows; the 113 op-bearing rows 8,931 -> 10,123
  (+13%), per row median +2, p90 +14, max +497; ratio to untagged median 2.00, p90 4.49 (unminimized).
  Where: between `pcrec_build_min_dfa` and `pcrec_scanedge_dfa` in `build_anchored_dfa` (src/core/compile.c).
- Q3 (§3): one contiguous range works under both representations, ordered `[plain][tag][head][dead]`;
  head-and-tag states in 2 patterns; register row 52's event fires (a tag self-loop is not a pure stay);
  tagging removes scan-shaped states in 6 patterns; sabotage rows S213-S215, S227, S888, S3905, S3906,
  S4230, S4487 need re-aiming, none is invalidated; the kit reads no state layout (DELEG_EDGE carries class
  set and span; `grep -rn "is_stop|scan_span|cell_of" memfn/src`: 0 hits).
- Q4 (§4): the realized machine already writes self-loop fixed-offset values once at exit (90 loop-capture
  patterns are zero-op). Of the 23 per-iteration rows: 22 involve a multi-state cycle, 1 a partial self-loop,
  2 have a uniform self-loop (write-once exact). The loop class takes the rare path once per writing byte.
- Q5 (§5): of 739 measured, 409 need NO finish machine (all groups fixed functions of the span), 217 need a
  finish walk without operations (offsets per final state), 113 need register operations. The fixed-offset
  fact is engine-neutral and the first separable unit.
- Q6 (§6): table of (A) this, (i) branchless op write, (ii) direct-coded, (iii) op-load branch: (A) costs
  one compare (or nothing where a stop test exists) and +13% states; (i)/(iii) one op load per byte, no
  states; (ii) zero common-path cost, a new emitter form. The D186 risk is DFA finish vs today's VM finish
  span loops on long class runs, not among the four.
- Q7 (§7): prototype `eval_proto.py`: 0 mismatches vs libpcre2 10.46 on 69 of the spike's 70 cases
  (153,966 matched subjects; 1 case not copy-free) and on 273 population patterns (all 113 op rows + 160
  random; 114,420 matched subjects), for both the Moore finish and the write-once variant. Controls: ops not
  applied -> 18/70 cases mismatch; ops one position late -> 18/70.

## Comparison

See tdfa_eval.md §6. In short: per matched byte, baseline known-span walk = one table load. (A) +0 or +1
compare-branch on a register, +13% states on op rows, scanedge permutation gains a key; (i) +1 load +1 store
always; (iii) +1 load +1 predictable branch; (ii) +0 but a direct-coded emitter (D82 compile-time trade),
cells p99 1,640 max 15,992. Choosing among them needs M1 (§9).

## Recommendation

Tell the restarted design lane: (1) pipeline = LOCATE unchanged + anchored finish over [S, E] with S-1's
entry context; (2) first unit = the engine-neutral fixed-offset fact (409 of 739 measured get a DFA artifact
with derived groups and no third pass; the VM hybrid can use it too), second the operation-free finish (217),
third the tagged finish with operations (113); (3) for the third, the shared sentinel is answer-exact and
cheap in states; adopt it where the finish is the generic walk or M1 shows a compare beats an op load, order
the range `[plain][tag][head][dead]`, rule row 52 (admit uniform self-loop tag heads with write-once,
decline the rest), re-aim the scanedge sabotage rows and the start-readers census at landing; (4) known-span
scan edges in the finish (dead is not a door inside [S, E]) are a separate lever that decides whether a DFA
finish beats the VM finish's span loops; (5) still needs timing: M1 (four arms of the finish loop) and M2
(DFA finish vs VM finish on long class runs), both specified in tdfa_eval.md §9 and NOT run.

## Open questions for the owner

- `finish-loop-shape` — TODAY: the anchored DFA walk pays a per-byte accept probe and dead test because it
  does not know the end; a finish over a known span needs neither, which removes the compare your idea
  shares. EXAMPLE: `(\d+)-(\d+)` on `12345-678`: the known-span finish is 9 table steps and one tag
  operation at `-`; the generic walk is 9 steps + 9 accept probes + 9 dead tests, and the tag rides the dead
  test for free. LEANING: decide by M1 (a hand-twin, one cleared timing window); until then design the
  finish as a known-span walk and keep the top-range tag test as its cheapest per-byte form.

## STATE AT HANDOFF

STATE: delivered. Evaluation complete; no owed runs. Rulings file
`docs/dev/lanes/tdfaeval_rulings.md` was empty at every checkpoint: last ruling applied "none".
Box note: the population compile census ran J=12 niced with the box lock free; the structure census, the
prototype and the stopcount ran niced at J=4 or below WITHOUT the box lock (the lock was held by the kit's
non-timing mech jobs queued until evening; my first attempt waited on it and was cancelled by safekill).
No timing ran. Scratch: `$PCREC_TMPDIR/scratch/tdfaeval/` (census.tsv, tag_census re-run identical to
tdfadesign's tag_census_out.txt).
