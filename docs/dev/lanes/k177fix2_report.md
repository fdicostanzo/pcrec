# k177fix2: r183 fixes on the K177 size decline

## Summary

Applied the "Manager rulings" of docs/dev/reviews/2026-12-06-r183-k177fix.md to lane/k177fix (cut from a7f004d43). Spec and test changes only; no `src/` change was needed. Premise test: the review's CON-3 witness (120 nested groups + `[ab]*a[ab]{13}c?d?e?f?`) compiles on this tip with `size-cap-retry` and gives up (`frames`) on `azq` and `aaz`, where libpcre2 10.46 answers 0 2 / 0 3.

## Fixes

- CON-3: new limits.md §8.4¶4a (rung 4b may give up where the DFA would answer; never a wrong answer; before K177 the pattern did not compile; cites tuning.md §2.11¶2); limits.md §8.4¶1 and §8.5¶1 carve 4b out; limits.md §3.3.4¶3 says it in one sentence.
- CON-1/CHK-3: limits.md §8.4¶4 states that after a decline whose VM retry is also over a cap, the refusal quotes the VM artifact's own figure and cap advice, not the declined DFA's. Diagnostic wording unchanged (manager's call; no src change).
- CON-2: limits.md §8.5¶3b says the WHY figure is the auto attempt's own (8 bytes above `--engine=dfa`'s, `size-cap-retry` vs `forced`).
- CON-5: tuning.md §2.11¶4 scoped to the state-cap overflow with the size path's cost stated; match_api.md §6.3.3¶4 gets the ENGINE_WHY exception; §6.3.3¶7 notes the earlier DFA rungs show only as notes.
- CHK-4: S238 SAB_SUITES is now `anchoredmatch fallbacktable`.

## Tests

- tests/size/size_decline_dfa.rxt second block: the witness at 70 nested groups (the review's 120 takes 33 s to compile, over the harness's 20 s budget; 60 answers, 64+ gives up; 70 compiles in ~6 s). `gu frames` on `azq`/`aaz`; `m`/`n` cells equal to libpcre2 10.46 (ctypes) on the subjects it answers. Harness: 20 cases pass, 0 fail.
- tests/codegen/run_fallback_table.sh: `fwhy seq-decl` (CHK-1, reads the ENGINE_WHY text and figures), `seq-declboth` (CHK-2, `drop-anchored > drop-premul > decline-dfa-size > drop-handoff > drop-islands > refuse@size` on 59 random words under trlowsize) and `frefmsg` (CON-1, the refusal quotes `emitted code (limit 31920)`). Suite: 169 pass, 0 fail.
- Pins: regen_pins queued (485), it commits its diff.

## STATE AT HANDOFF

Last ruling applied: R-2 (FYI only; R-1 applied). Delivered, validation OWED, queue keys in order: `485-k177fix2-pins` (regen_pins, commits), `486-k177fix2-test` (make test, after pins), `487-k177fix2-mech` (S4390, S238, after pins). A fresh agent reads the verdicts with scripts/verdict / scripts/monread. Not done: the CLAUDE.md for tests/size updated; nothing else owed.
