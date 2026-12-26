# backfloor: the backward pass stops where the forward search jumped to (unit U-F of the `^` design, with A1 and A2)

## Summary
A DFA search reads forward to a match's end, then backward to its start. Where the pre-check jumps to the fixed text, the
backward pass now stops at the jump and no longer reads the skipped text again. One match at the end of 256 KiB, instructions
for the find-all: `\bkey=[a-z]+[^#]*d\b` 4,481,554 to 25,133; `(?i)error: (.*)` without captures 4,121,162 to 25,169;
`(*UCP)\bfoo[^#]*;` (utf8, character walk) 5,292,522 to 49,666. No answer changes.
- `src/gen/emit_dfa.c`: one function, `rev_floor_of`, gives the floor by value: where the forward scan started (A2). The byte
  scan writes `search_from = handoff_position;` behind its loop; the character walk changes only its two loop breaks (A1).
- Movers: 166 byte and 224 utf8 patterns, exactly the design's lists, each by this change only. No abi step (D207).
- Test-only lever `--harness=no-rev-floor` (axis `rev-floor`, internal key x21), `tuning.md` §2.62.
- Losses, as the design priced them: 13 of 236 patterns over 5 %, worst 1.16.

## Decisions
- **The odd cell** the design did not look into (`[a-z]?error: [^#]*;`, utf8, only halves): the rest is the pre-check, which
  searches for a space and stops at two of every eight bytes of that text. Not the backward pass.
- **Cause of the losses (D233), read from the assembly.** The C of the forward loop is unchanged. The floor must now live over
  that loop, gcc gives it the register that held a table's address, and the loop loads that address again for every byte.
  With one thing changed, the floor kept in memory over the loop, 14 of the 15 rows (13 patterns, two in both encodings) read
  1.000; the 15th, `(?<=xy)xy/users\d+`, reads 1.000 when addresses need no register (`-fno-pie`). The same reload is in 33 of
  the 166 byte artifacts and 5 of the 224 utf8 ones today (35 and 10 with the floor). Nothing is tuned for it.
- **K199's entry is NOT edited**, against the design's landing list: its pattern is on the attempt scan today, so this unit
  does not move it (checked, both encodings). The sentence belongs to the unit that moves it to the ordinary scan.
- `fixcap_design.md`: U4d-i is a pointer with A4's two additions; its two other sentences that waited for it are updated.
- One difference in the oracle run is PCRE2's own (upstream U9, `a?(?:b){0,4}+a`): today's compiler answers as this one does.
- Pins: `regen_pins.py` needed `--accept-loss` for 530 -> 532 refused compiles in d3 utf8/c-vm: `(*UCP)` word boundaries
  under `--engine=vm`, a documented refusal of two of the new patterns.
- Full-suite ledger line, for the landing to add with its merge sha: `minor — U-F (D208 add. 10): a DFA search's backward pass
  stops where the handoff started the forward scan; 166 byte and 224 utf8 corpus patterns move, no answer, no abi event
  (D207); S5453-S5457 DETECTED`.

## Checks run
- `make CC=gcc`, `make strict`: pass. `emit_sweep.py` against main f74e0e364, byte and utf8: movers only in the default C text
  (272 and 366 rows: the design's patterns and this lane's own new rows), 0 on every other C stream; `--list-axes` gains the axis.
- Against libpcre2 10.46: every mover, a search from every start and a match at every position, 1.59 million questions, no
  difference but U9's pattern; generated patterns, 1.68 million, none, 0.54 million of them with the start guard off on
  damaged text; `start_moves.py` with `(*UCP)\bfoo` and `(*UCP)\Bfoo[a-z]+?` added, 25.6 million calls, 0 bad.
- New: `tests/litscan/rev_floor.rxt`, 264 answers, pass; 7 `back` cells in `gate_growth.py` count bytes read backwards:
  10 at 4 KiB and at 16 KiB with the floor, 4,106 and 16,394 without it (`(?i)error: (.*)`).
- S5453 to S5457: all DETECTED (one late; the caller's start overwritten on the character walk; dropped; dropped on the
  character walk alone; at the last landing). S5453 and S5457 first ran under a suite name that does not exist; fixed.
- Queue: test-registry, test-rxtsource, test-startset, test-startbnd, test-memfn-reach green; the corpus of tests/utf8, landwalk,
  litscan and ucp 28,193 pass; asan and ubsan on the new cases green.
- **test-codegen is RED, twice, on one check and no other**: `run_landmark_walk.sh`'s wall-time control (17.9 to 81.7 ms, then
  20.0 to 141.7 ms; it wants x8), the one that turned CI red today. The artifact it times is byte-identical to main's; run
  alone it passed 3 of 3 (x15.8 to x16.4). Main already owes that check a count of steps. Not touched here.
- tests/startbnd does not exist; `make test-startbnd` ran. Not run, by the brief: `make test`.

## State at handoff
- Branch lane/backfloor, not merged. Rulings file: empty at every reading, no entry applied.
- OWED: the recursion identity gate (about 30 minutes), queue job `main-b202612251423351108943.backfloor3-recid`, on dfb551cfc.
- The identity gate is self-pinned (both pins) to 6c4366520; the landing re-pins to its merge. The one later edit of `src/` is a
  comment.
- For the landing: the ledger line above; a design note for U-A (K199's sentence is its own).
