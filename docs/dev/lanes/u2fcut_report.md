# u2fcut report: re-cut of the checkers D27 extract (P9, P10)

## Summary
Two stale promises in `docs/design/checkers_d27_extract.md` were re-cut from `docs/spec/`.
(1) P9 and §3.6: the extract promised only the 32000-state cap; it now promises both caps (state cap
and emitted-size cap) with the auto and `--engine=dfa` outcome of each, and §3.6 is re-RUN across the
bands. (2) P10's naming clause now follows the spec's "earliest DFA-excluding or product node";
`^(?=ab)(?<=ab)a` is a new §3.7 RUN row. No spec sentence disagreed with a measurement (STOP RULE
not triggered). Premise test passed: N=24 under the lever, auto -> `vm`, why `dfa over the emitted-size cap: ...`.

## Spec sentences read
- [3.3.3¶1] state-cap crossing under auto is a selection outcome (fall back to the VM); `--engine=dfa` keeps the refusal.
- [3.3.4¶3] auto-selected DFA artifact still over an emitted-size cap is declined to the VM; `--engine=dfa` keeps the refusal.
- [8.4¶1] the ladder; rung table row 4b `decline-dfa-size`.
- [8.4¶4a] rung 4b's VM artifact can give up, never answers wrongly.
- [8.5¶3b] stamps of rung 4b: ENGINE `vm`, VM_PREFILTER `none`, ENGINE_SEL `size-cap-retry`, ENGINE_WHY `dfa over the emitted-size cap: N bytes (limit CAP) at pattern offset 0`.
- [tuning.md 2.32 row 2] "naming the earliest DFA-excluding or product node (`(?<=...) at pattern offset N`; `--engine=dfa` refuses with `(?<=...) requires the VM engine, which --engine=dfa excludes`)". (grep "earliest" in docs/spec finds only this rule plus an unrelated cli.md hit.)
- The `--engine=dfa` emitted-size refusal form `pattern too large: N bytes of emitted C source (limit M ...)` is quoted in [3.12¶4] and was measured.

## Changes
Only `docs/design/checkers_d27_extract.md` (plus this report and the history index line).

P9 before: "A hosted pattern is charged to the existing DFA caps ... Over the cap with auto: vm, why `dfa overflowed: >32000 states at pattern offset 0` ... Over the cap with --engine=dfa refused `pattern too complex for the DFA engine ...` ... a size warning with exit 0 is not a failure."
P9 after: two bullets, state cap (unchanged text) and emitted-size cap (auto: `vm`, `RX_ENGINE_SEL size-cap-retry`, `RX_VM_PREFILTER none`, why FORM `dfa over the emitted-size cap: N bytes (limit CAP) at pattern offset 0`, N variable; dfa: exit 1, form `pattern too large: N bytes of emitted C source (limit CAP, ...) ...`, advice text not promised; the VM artifact may give up, never answer wrongly), the warning/notes bullet, and a band-ordering bullet.

P10 before: "`RX_ENGINE_WHY` names the lookbehind: `(\?<=...) at pattern offset N` (N is the offset of the earliest construct ... the lookbehind or the anchor), and `--engine=dfa` is refused: `pcrec: (?<=...) requires ...`".
P10 after: the why and the refusal name the EARLIEST DFA-excluding or product node, with its own spelling and offset (`(?<=...)` when it is a lookbehind; `(?=...)` for `^(?=ab)(?<=ab)a`, offset 1); the anchor itself is not the named node. Note: the old text's "or the anchor" was wrong; no row ever named the anchor.

Also: §3.6 table and its N=32 sentence re-run, N=24 answer sentence added; §3.7 three rows; §6's "P9's cap" -> "P9's caps".

## Runs
RUN on worktree build (lever = `--harness=product`, `--features all`, `build/pcrec-harness`), main 168ac86f2:
- engine by N (auto / dfa): N=8 dfa/dfa; 16 dfa/dfa; 20 dfa/dfa (802319 B); 21 dfa auto (930519 B); 22 vm, why size cap 1100484 B / refused `pattern too large: 1100476 bytes`; 24 vm 1452059 / refused 1452051; 28 vm 2347495 / 2347487; 30 vm 2902925 / 2902917; 31 vm 3209829 / 3209821; 32 vm state-cap why / refused `too complex ... >32000 states`; 33 same as 32. Bands: <=21 dfa, 22..31 size cap, >=32 state cap. Every refusal exit 1.
- N=24 stamps: ENGINE_SEL `size-cap-retry`, VM_PREFILTER `none`.
- Answers N=24: 25 x + b -> [25,26); 23 x + bd -> [24,25); lever auto (vm), default (vm) and libpcre2 (system 10.x via a scratch C driver) agree.
- `^(?=ab)(?<=ab)a`: lever and default, auto -> vm, why `(\?=...) at pattern offset 1`; `--engine=dfa` -> exit 1, `pcrec: (?=...) requires the VM engine, which --engine=dfa excludes (pattern offset 1)`.
- N=32/33 answer sentences (already RUN by the prior lane) were not re-run (N=32 answers unchanged: the state-cap row's engine and message were re-measured).
Scratch: /var/tmp/pcrec-pcrec/scratch/u2fcut/ (uncommitted). make test not run (doc lane).

## STATE AT HANDOFF
Rulings file empty; last R-n applied: none. Commit on lane/u2fcut: the extract re-cut, this report, the history index line. Nothing owed.
