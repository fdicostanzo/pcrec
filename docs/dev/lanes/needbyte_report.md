# needbyte: K249, a search that drops the test "is the needed byte still ahead?" (2026-12-24, opus)

Branch `lane/needbyte`, cut from main f92ce4e3a. Evidence: `docs/dev/lanes/needbyte_evidence/` (scripts and tables).

## Summary

- Premise test passed: 69.0 instructions a byte on `(?<=x)q[^;]*;` over `x` and 15,999 `q`; 1,624 in all with `-fno-landmark-walk`.
- The row `dominated` now holds only for what the search run on EVERY call proves. One reader, `req_proving_scan`
  (src/gen/emit_dfa.c), states that proof and the kit's row P2 decides from it, as before. No kit change, no new option.
- 137 of 11,824 corpus compiles (pattern and encoding) move. On texts without the needed byte the worst levels fall from
  16-86 instructions a byte to about 0.15 on all but four. The K249 witness goes from 69 to 7.2.
- **Two losses are left, and they pass the 5 % gate line** (rows 3 and 4 of the price table): the start scans that only some
  calls run (14 byte and 12 utf8 patterns, median 1.15 on dense matches, worst 1.26; one goes to 1.80 on another text) and
  the character walk (6 patterns priced, worst 1.33). r336 had measured 1.09 for the first.
- **Two scans are not fixed**: `rev-end` and `cover` still ask for no pre-check. Reasons and numbers below; K249 stays open for them.
- F1's shape IS reachable on main without `^`: `\bab(?:cab)*d` called from position 1 on `a` repeated, 19 a byte.

### The class: every scan that counted as proving presence

"Level" is the worst instructions a byte of one call on a 4 KiB text without the needed byte, on main.

| scan | looks for | on every call? | witness, level on main | now |
|---|---|---|---|---|
| landmark walk | its landmark L only | yes | `(?<=x)q[^;]*;` on `xqqq..`, 69; corpus worst 86 | counts only where L is one byte and the kit accepts it as the needed one |
| character walk (`char-step`) | nothing | - | `(*UCP)\bx` on `aaa..`, 16 | proves nothing; pre-check ahead of the walk |
| NEXT scan, one start state (`memchr`, offset-set, run-pinned) | the scanned byte or run | yes: every call begins in the state that scans | none found (0 above 2) | unchanged |
| NEXT scan, several start states (the `-bounded` forms) | the same | NO: a call whose left context picks another state | `(?>(?<=x)y\|z)w` from 1, 20; `(?:\b\|a)*a`, 19 | counts only if no other start can run on without the byte |
| attempt loop's context stop (`(?m)^`) | the newline before a start | NO: the first attempt runs ahead of it | `(?m)^a[^\n]*\n` on `aaa..`, 8 | the same test, from the first attempt's state |
| `rev-end` | nothing; walks back from the end | yes | `(?<=ab)c*\z`, 20; `[a-z]+@[a-z]+$` on `aaa..`, 14 | NOT fixed |
| `cover` | its window's own stop set | yes | `(?:cat\|bat)(?<=[cb]at\|a{1,3}t)s`, 52 | NOT fixed |
| `empty` | reads nothing | yes | none | holds, rightly |

The match entries (`_match`, `_match_caps`) run no pre-check and never read the row. Find-all's later calls are the
"from 1" rows: they enter through the same search with a later start. The run form goes through the same proof
(`run_verified`), so it is covered by the same rows.

### Price: instructions of a find-all, this branch over main (`price.tsv`)

| moved | n | dense | sparse | needed byte far | absent (prose) |
|---|---|---|---|---|---|
| 1 landmark walk | 100 | median 1.05, worst 1.11 | 1.03, 1.27 | 1.01, 1.23 | 0.12 to 1.00 |
| 2 attempt | 2 | 0.84 | 0.98 | 0.12 | 1.00 |
| 3 start scan, several start states | 26 | 1.15, 1.26 | 1.10, 1.29 | 1.01, 1.80 | 0.95 |
| 4 character walk | 9 | 1.19, 1.33 | 0.96 | 0.94 | 0.01 to 0.20 |
| (tried, not kept) `cover` | 114 | 1.00, 2.44 | 1.00, 5.23 | 1.00, 15.54 | 0.02 to 15.30 |

- The walk with a plain pre-check at its front cost 1.19 on dense and 1.85 on far texts (medians). Its pre-check now runs
  inside the loop, once a call, after a first landmark that gave no match. That is why a text can be read once before the test.
- Row 3 costs 12 to 49 instructions a match, one more `memchr` call. The handoff is already used there. I found no existing
  mechanism that avoids it, and invented none.
- Four walk patterns stay above 1 a byte. `[0-9]*aa[bc]` (52) and `[a-z]+@(?=x\n)x$` in utf8 (39): the kit scans the run on a
  common byte, and the ordinary search costs about the same (47 and 39). Two forms of `[a-z]+@(?:[a-z]+@)*[a-z]+` (15): the one read.

### The refusals, and what replaced them

Each body refused a pre-check with an internal error because its row said none could be admitted, so an admitted one
meant the table and the emitter disagreed. The walk and the character walk now emit it, so theirs are gone. `cover` and
`rev-end` keep theirs, and the reason is the same one.

**F19.** `dominated` no longer keeps the handoff out of the landmark relocation. What does: the handoff is taken only by
a body whose front asks FIRST (`cand_front_first`). The walk, the character walk and `rev-end` do not, and the walk's
relocation starts at its own `lmwalk_start`. `emit_presence_only` asserts it. It is reachable: without the predicate
`(?<=q)@(?:a|b)*z` ends in that internal error (S5309). For `rev-end`, `dominated` still holds too.

**R-1.** `\b\w+@`, `\bfoo\b` and `x\b\w+@` under `-e utf8 --ucp` compile, scan `"char-step"`, `REQ_WHY "emitted"`, no
handoff: the island now writes the pre-check after its range guard. All three are in the answer net and the stamp list.

## Decisions

1. `cover` stays without a pre-check: it lost more than 5 % on 45 of 107 patterns. Its cost a byte is bounded by its window.
2. `rev-end` stays: a pre-check would read a whole text where the walk mostly reads a short tail. A cure needs a limit on how far it reads back, a new method (stop rule).
3. The start-scan test asks the machine: can it loop on bytes other than the needed one without entering the scanning state? Patterns whose other starts die at once keep `dominated`.
4. The character walk is fixed in spite of row 4: its search proves nothing, and the absent text goes from 16 to 0.13. To undo it, set its row to `CLP_SELF`.
5. Two expectations of tests/litscan/lone_byte.py moved: under `--memfn=no-lone-byte` those patterns now keep the plain pre-check.
6. abi 118 to 119, provisional.

## Checks run

- Answers against libpcre2 10.46 (`diff2.py`, artifacts under ASan and UBSan): all 137 movers, both encodings, every start: 712,047 cells, 198,560 with a match, 0 differ. The answer net tests/landwalk/landwalk.rxt grew to 329 cells, all from libpcre2.
- Corpus sweep (`emit_sweep.py` against f92ce4e3a with its abi set to 119): byte 77 and utf8 66 patterns move, by name in `movers.tsv`; that is the 137 plus six cells this lane added. `--engine=vm`: 0. The axes sweep over landwalk.rxt: 0 mismatches, 0 undocumented refusals (its population floors are red on a one-file run).
- New check `tests/litscan/needed_level.py` (in `make test-memfn-reach`): basic blocks a byte at n, 2n, 4n, counted by gcc's own instrumentation, so neither `perf` nor a clock. On main 10 of 10 levels and 8 of 13 stamps fail.
- Sabotages S5304 to S5309: DETECTED. S5306 was UNDETECTED at first; its witness is now a pattern that needs the clause. Re-aimed rows S608, S693, S738, S770, S775, S5224, S5276: DETECTED.
- `strict`, `test-registry`, `test-rxtsource`, `test-prechecks`, `test-core`: green. `test-codegen`: one red, a new corpus pattern missing from the list of empty-engine members; named, and `run_dfa_stamps.sh` is green after it. The whole target was not run again.
- Recursion identity, default engine: (A) and (B) 5,414 of 5,414 identical against the self-pin.
- Pins: rxtsource, startset and D3 by `regen_pins.py`, one accepted loss (utf8/c-vm failed compiles 531 to 533: R-1's two patterns, which `--engine=vm` refuses by its documented message). Arm floor `no-lone-byte` byte 29 to 26, the three patterns named there; every other arm held.

## State at handoff

- Rulings applied through R-1 (the last entry).
- FILEPIN is self-pinned to 447a11f8f; re-pin to the landing merge. ABASEPIN is unchanged.
- For main to rule: whether rows 3 and 4 of the price table are accepted, and whether K249's open part (`cover`, `rev-end`) gets work.
- Not run: the full `make test` and `make test-axes`, the sanitizers, the [vm] half of the recursion identity gate to its end.
