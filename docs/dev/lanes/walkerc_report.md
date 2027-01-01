# Lane walkerc: unit C of the one writer, the `^`/`\G` walker

Brief: [walkerc_brief.md](walkerc_brief.md). Design: [one_writer_design.md](../../design/dfa_engine/one_writer_design.md), revision 3, sections 2 to 9. Runs and their outputs: `walkerc_evidence/`.

## Summary
The `^`/`\G` walker (the search that tries one start at a time, stamp `RX_DFA_SCAN "attempt"`) is now written by the one writer, `src/gen/state_code.c`: a label a state, a test or a `switch` on the byte, a loop where a byte leads back. Its own printer, its four tables, their columns, `uncopyable` and the layout row P2 are gone. abi 124.

- **Answers:** no difference between the old and the new text, nor between the new text and itself without loops.
- **A bug in today's text was found on the way, K290:** `\G` searched from beyond the text's end. It is fixed on main by its own lane.
- **Speed is NOT measured.** Everything for the run is ready ("What the timing needs"). The unit should not land before that verdict.
- **Range:** as D255 accepted it; no corpus pattern moves to the VM, two patterns of this lane's move from the VM to the DFA.

## What changed
- `src/gen/emit_dfa.c`: `emit_attempt` keeps its entry, its start loop and the prefilter; the walk is made of records by `walk_end`, `walk_to`, `walk_stays`, `walk_state`, `walk_start`, `walk_gseed`, `walk_write`. Register `last`; list 0 writes nothing, list 1+k writes `last = at - k`.
- `src/gen/state_code.c`: section 3's spelling for both customers (the walker and the group step): forms from three first-match tables (`stay_forms`, `end_forms`, `way_forms`), a run of plain steps on few lines, a byte set that two places test written once.
- **One start is no loop.** With one start the text is `do { .. } while (0)`-shaped and not a `for`: gcc unrolled a loop of one round, and `^(?:[a-f]\d){500}$` took it over a minute instead of half a second. Check 1a' and S6100 hold it.
- **Deviation from the design:** the lever `walker-loops` is an axis key (`--harness=no-walker-loops`, `xaxes.def`) and not a row of `harness_levers.def`: that file's levers pass a word to a check; this one takes a form away, which is what the axis table is for, and `make test-axes` sweeps it from there.
- Readers: every one of section 9, and those the runs found (the report's list is the diff of `tests/`). Three are worth a look:
  - `tests/captures/span_store_check.py` does not ask the store's join on `^|$`'s `rx_match_caps` where the scan is `compound`: gcc 15 now copies the `^` part's short search into it, and joins two registers of that part, not of the span store. The control that the joined store is seen still has to be positive.
  - `tests/codegen/run_wordctx_identity.sh` has a bucket "always holds" for `^f\Bo` and `^x\Bfoo`: the new text prints no test that cannot fail, so removing the assertion changes nothing. Each member is proven by a changed pattern that does differ.
  - `tests/captures/split_cases.tsv`: `^(\p{L}{3})$` fits the DFA now (row `split`); the declined row stands at ten letters.
- Spec: `match_api.md`, `tuning.md`, `limits.md`, `registry.md`; the abi's log entry; design section 3 corrected (K290).

## Movers and answers
PENDING-FINAL

## Population
PENDING-FINAL

## Checks and planted bugs
PENDING-FINAL

## Limits
PENDING-FINAL

## What the timing needs
PENDING-FINAL

## For the landing
PENDING-FINAL

## STATE AT HANDOFF
PENDING-FINAL
