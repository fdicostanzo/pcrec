# Lane caretrm: RM-1 and RM-3, the two clean-ups in front of the one-pass `^` search

## Summary
RM-1 (`ca84e0ac7`) is built and moves no emitted byte. RM-3 (`0d15a94af`, `6764b9c00`) is built and moves none on the
corpus, the realistic list or the hand patterns, but 7 of 6,000 GENERATED patterns move: STOPPED THERE by the brief's rule.
- **The movers** (`caretrm_evidence/generated_movers.tsv`; the same 7 in byte and utf8): one attempt before, a split now.
- **Cause.** Each has a branch that can never match (`(?!)...`, `...[^\s\S]`) beside branches that all start with `^`, `\A` or
  `\G`. The old test read the machine, which knows the branch is dead (their old C says "fully ^-anchored" or "fully
  \G-anchored"). The new one reads the tree, which counts the dead branch as a way to match without an anchor.
- **Answers are equal**: old against new C, every subject up to 5 characters over `a b x \n`, every start offset: 7,737
  searches a pattern, match and span, 0 differ.

## Decisions
- **RULING ASKED, "dead branch":** (a) accept the 7; (b) teach the "every way" walk that a branch which cannot match does not
  count; (c) also ask the machine. I lean to (a): none in 6,688 real patterns, answers equal, and (c) brings back the
  read of the compiled form that RM-3 is there to remove. (b) is the fix if zero movers is wanted; it was not tried.
- A1 became three conjuncts: A1 (the DFA was chosen), A1p (some but not every way passes a start anchor; also declines a
  request for one attempt, as before), A1m (not proven to match nothing).
- A1m asks its fact in a quiet window. Asked plainly, it turned the `used` column of `--emit-facts` to `yes` on many
  patterns. By `facts_listing.md` §4.1 that column says whether a compiler pass asked, so `yes` would arguably be the
  truer word; I kept the output unmoved. Yours to overturn.
- Deleted with their last reader: `pcrec_nfa_has_bot`, `a1_attempt_all`, `pcrec_cand_plain_selection`,
  `pcrec_cand_plain_locate_asks_next`, the conjuncts' declared reads and their trace check.
- `declines.tsv` retaken: 4 candidates went from A1 to A1p; no other id changed and the admits are the same.
- S306 and S1188 re-aimed (their lines moved); S5475 to S5480 new; mech shard table regenerated. Register row 60 added
  as done, row 2 updated.
- One slip: a stray file `/tmp/x`, listed and deleted.

## Checks run
- Bytes (exit code, C, stderr) against the merge base `5e98b8300`, with `caretrm_evidence/bytecmp.py`, not `emit_sweep.py`:
  RM-1, 6,688 corpus and realistic patterns, byte and utf8, by default, `--engine=dfa`, `--engine=vm`: 0 moved.
  RM-3, the same patterns, default engine only: 0 moved; 33 hand patterns: 0; 5,999 generated (the empty one skipped): 7.
- `--emit-facts` and `--emit-ir`, 12,720 patterns: 7 moved in all (the count equals the movers'; not matched by name).
- S5475 to S5480 planted by hand: each red for its reason (S5475 by one compile, the others by `check_declines.py`, which is
  green unplanted: 17 controls, 114 candidates). S5478 again after its line changed.
- `make strict` green on the final source; the trace build's five changed files compile.
- Green at RM-3, before the quiet-window commit: first_row, start_readers, flag_access, scratch_builder, harness_levers,
  cand_rows, run_facts_checks. Sabotage anchors green at the end; cloud population and reach-arm lint green.

## State at handoff
Branch `lane/caretrm`, not merged. OWED:
- `200-caretrm-rm3bytes` (queued): RM-3 over all six arms, 12,721 patterns. It WILL end red on the 7; read
  `/var/tmp/pcrec-pcrec/scratch/caretrm/rm3_moved.tsv` for anything else.
- `201-caretrm-sections` (queued, before 20:00 or after 02:50): 15 sections, test-core, test-compound and test-codegen among
  them. None of them has run yet on either unit.
- Not run: the other engine flags of `emit_sweep.py`; the cloud `test` kind; one cloud `mechrows` run of S219, S306, S440, S1157,
  S1176, S1188, S3032, S5475 to S5480. Not sent, since the ruling may change the source.
