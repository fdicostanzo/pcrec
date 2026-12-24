# needbyte: K249, a search that drops the test "is the needed byte still ahead?" (2026-12-24, opus)

Branch `lane/needbyte`, cut from main f92ce4e3a. Evidence: `docs/dev/lanes/needbyte_evidence/` (scripts and tables).

## Summary

- Premise test passed: 69.0 instructions a byte on `(?<=x)q[^;]*;` over `x` and 15,999 `q`; 1,624 in all with `-fno-landmark-walk`.
- The row `dominated` now reads what the body's own search proves. One reader, `req_proving_scan` (src/gen/emit_dfa.c),
  states that proof and the kit's row P2 decides from it, as before. No kit change, no new option.
- 117 of 11,840 corpus compiles (pattern and encoding) move, 6 of them cells this lane added. Of their levels on a text
  without the needed byte, all but five are now 0.18 instructions a byte or less (16 to 86 before for the two walks). K249's witness: 69 to 7.2.
- **The price on texts full of matches is above the 5 % gate line, and worse than my first report said.** A text of words
  around each match was not in it: the landmark walk goes to 1.61 there. The table for the owner is below.
- **Left open in K249**: the start scans (R-2), `cover`, `rev-end`.

### The class: every scan that counted as proving presence

"Level" is the worst instructions a byte of one call on a 4 KiB text without the needed byte, on main.

| scan | looks for | on every call? | witness, level on main | now |
|---|---|---|---|---|
| landmark walk | its landmark L only | yes | `(?<=x)q[^;]*;` on `xqqq..`, 69; corpus worst 86 | counts only where L is one byte and the kit accepts it as the needed one |
| character walk (`char-step`) | nothing | - | `(*UCP)\bx` on `aaa..`, 16 | proves nothing; pre-check ahead of the walk |
| NEXT scan, one start state (`memchr`, offset-set, run-pinned) | the scanned byte or run | yes: every call begins in the state that scans | none found (0 above 2) | unchanged |
| NEXT scan, several start states (the `-bounded` forms) | the same | NO: a call whose left context picks another state | `(?>(?<=x)y\|z)w` from 1, 20; `(?:\b\|a)*a`, 19 | NOT fixed (R-2): `dominated`, as on main |
| attempt loop's context stop (`(?m)^`) | the newline before a start | NO: the first attempt runs ahead of it | `(?m)^a[^\n]*\n` on `aaa..`, 8 | counts only if no first attempt can run on without the byte |
| `rev-end` | nothing; walks back from the end | yes | `(?<=ab)c*\z`, 20; `[a-z]+@[a-z]+$` on `aaa..`, 14 | NOT fixed |
| `cover` | its window's own stop set | yes | `(?:cat\|bat)(?<=[cb]at\|a{1,3}t)s`, 52 | NOT fixed |
| `empty` | reads nothing | yes | none | holds, rightly |

The match entries (`_match`, `_match_caps`) run no pre-check and never read the row. Find-all's later calls are the
"from 1" rows: they enter through the same search with a later start. The run form goes through the same proof
(`run_verified`), so it is covered by the same rows.

### Price: instructions of a find-all, this branch over main 422da8aa9 (`price.tsv`; median, worst)

| moved | priced | dense | words around each match | sparse | needed byte far | absent (prose) |
|---|---|---|---|---|---|---|
| 1 landmark walk | 97 of 102 | 1.05, 1.11 | 1.05, 1.53 | 1.03, 1.40 | 1.01, 1.24 | 0.12 to 1.00 |
| 2 attempt | 4 | two 0.8, two 1.3 | 1.05, 1.17 | 1.04, 1.04 | two 0.12, two 1.9 | 1.00 |
| 4 character walk | 8 of 11 | 1.18, 1.31 | 1.03, 1.22 | 0.96, 0.97 | 0.94, 0.95 | 0.01 to 0.20 |
| (taken out, R-2) start scans | 26 | 1.15, 1.26 | - | 1.10, 1.29 | 1.01, 1.80 | 0.95 |
| (tried, not kept) `cover` | 114 | 1.00, 2.44 | - | 1.00, 5.23 | 1.00, 15.54 | 0.02 to 15.30 |

- 15 of the 97 walk patterns lose more than 10 % on some text, 9 more than 15 %.
- **Row 2 is not all gain.** The corpus had two attempt patterns, both faster. The witness I added, `(?m)^a[^\n]*\n`, loses
  1.33 on dense matches and 1.9 on a text whose newline is 16,000 bytes off (1,694 to 3,267 instructions, one more `memchr`).

**For the owner: the worst patterns.** Instructions a match, find-all; the text is the unit repeated to 16,000 bytes
(`owner_texts.py`; the `quick` text is `price.py`'s).

| row | pattern | text | main | now | ratio |
|---|---|---|---|---|---|
| 1 | `(?i)sel(?:ab)*ect`, utf8 | `select` | 212 | 235 | 1.11 |
| 1 | the same | `the select of a row ` | 366 | 590 | 1.61 |
| 1 | `[0-9]*aa[bc]`, byte | `aab` | 191 | 202 | 1.06 |
| 1 | the same | `the quick aab of a row ` | 416 | 624 | 1.50 |
| 1 | `(?<=q)@(?:a\|b)*z`, byte | `q@z` | 189 | 206 | 1.09 |
| 1 | `[a-z]+@x`, byte (typical) | `see bob@x now ` | 252 | 265 | 1.05 |
| 2 | `(?m)^a[^\n]*\n`, byte | `a\n` | 87 | 116 | 1.33 |
| 2 | the same | `abc def\nxyz\n` | 193 | 223 | 1.16 |
| 4 | `(*UCP)\bfoo\b`, utf8 | `foo ` | 242 | 330 | 1.36 |
| 4 | the same | `the foo of it ` | 402 | 480 | 1.19 |
| 4 | `(*UCP)(?m)\bfoo$`, utf8 | `foo\n` | 262 | 349 | 1.33 |
| 4 | `(*UCP)x\B`, utf8 | `xxxx ` | 163 | 199 | 1.22 |

The walk's 1.5 and more has one cause: a false landmark ahead of every match (the `e` of `the`), so each call pays the test.

- The walk with a plain pre-check at its front cost 1.19 on dense and 1.85 on far texts (medians). Its pre-check now runs
  inside the loop, once a call, after a first landmark that gave no match. That is why a text can be read once before the test.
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

1. The start scans keep `dominated` (R-2): there it means "on every call from a start state that scans", said at the site.
2. `cover` stays without a pre-check: it lost more than 5 % on 45 of 107 patterns. Its cost a byte is bounded by its window.
3. `rev-end` stays: a pre-check would read a whole text where the walk mostly reads a short tail. A cure needs a limit on how far it reads back, a new method (stop rule).
4. The attempt test asks the machine: can it loop on bytes other than the needed one, from `s0` or from any state an attempt can begin in?
5. The character walk is fixed in spite of row 4: its search proves nothing, and the absent text goes from 16 to 0.13. To undo it, set its row to `CLP_SELF`.
6. One expectation of tests/litscan/lone_byte.py moved: `(?m)^ab*c` keeps the plain pre-check under `--memfn=no-lone-byte`.
7. S5305 is re-aimed, not dropped: at an attempt that begins after a newline, witness `(?m)^(?:a|(?<=\n)b[^\n]*)\n`.
8. abi 118 to 119, provisional.

## Checks run

All after R-2, on the merge of main 7a58f0879. A second merge of main (6f5364d00) brought no change in src, lib or cli; `strict`, the anchors and the shard population were read again on it.

- Answers against libpcre2 10.46 (`diff2.py`, artifacts under ASan and UBSan): all 117 movers, every start: 619,220 cells, 172,059 with a match, 0 differ.
- Corpus sweep (`emit_sweep.py` against main with its abi set to 119): byte 63 and utf8 54 patterns move, by name in `movers.tsv`, the same 117 the census finds; none is a start scan. `--engine=vm`: 0. `dumps`: `--list-axes`, one row's text.
- `tests/litscan/needed_level.py`: 7 levels and 13 stamps hold; on main 7 of 7 levels and 7 of 13 stamps fail. The test counts basic blocks by gcc's own instrumentation, neither `perf` nor a clock.
- `test-codegen` as a whole, `test-registry`, `test-rxtsource`, `test-prechecks`, `test-core`, `test-memfn-reach`, `strict`: green.
- Sabotages S5304 to S5309, S608, S693, S738, S770, S775, S5224, S5276: DETECTED.
- Arm floors: green (`no-lone-byte` byte 29 to 27: `(?m)^a+$` and `(?m)^(?>a+)$`).
- Recursion identity, all four engine legs: 15 checks, 0 failed; (A) and (B) 5,419 of 5,419 identical against the self-pin.
- Pins: rxtsource and D3 by `regen_pins.py`, one accepted loss (utf8/c-vm failed compiles 531 to 533: R-1's two patterns, which `--engine=vm` refuses by its documented message). Shard table regenerated.

## State at handoff

- Rulings applied through R-2 (the last entry).
- FILEPIN is self-pinned to 7a58f0879, the merge of main; re-pin to the landing merge. ABASEPIN is unchanged.
- For the owner, through main: the price table above.
- Not run: the full `make test` and `make test-axes`, the sanitizer suites.
