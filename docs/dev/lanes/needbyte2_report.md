# needbyte2: the landmark walk's test for the needed byte pays for itself (K249, review r344; 2026-12-24, opus)

Branch `lane/needbyte`, main merged in at 84b63451b. Evidence: `docs/dev/lanes/needbyte2_evidence/`. "Main" below is
main's code with the abi digits set to 119. All prices are instructions, no timing. **It waits for the owner's answer
on the price table.**

## Summary

- **Corrected by review r348 F1: the test ahead of the reach guard can cost 2 times; the table to read is needbyte3_report.md's.**
- **The stop rule did not trigger on the walk.** On every text tried the walk now costs at most **1.31** times main
  (was up to 475), and at most 1.19 on texts of 1 KiB and more. K249's gain stays: 69 to 7.1 a byte.
- The test is now **one `memchr` for one needed byte**, asked at two places: once a call, when the landmarks that failed have
  cost more walked bytes than a 32nd of the text; and ahead of the reach guard's break into the forward scan.
- **The character walk is unchanged by this lane, and one of its losses is above 1.5**: up to 3.25 on `o` repeated and ` foo` at the
  end for `foo` patterns (corrected by review r348 F2; 2.31 without the `foo`). A one-byte test there would end that loss and most of its gain on prose (see the table; the owner's choice).
- 114 of 11,840 corpus compiles move: 101 walks gain the test, 2 walks change a stamp only (`untestable`), 11 character walks.
- Against the first form, this one gives up its gain on prose (it was as low as 0.24 there, now 1.00).

### For the owner: gains first, then losses

| | pattern, encoding | text | main | now | ratio |
|---|---|---|---|---|---|
| gain, walk | `(?<=x)q[^;]*;`, byte | `x`, then `q` repeated | 69 a byte | 7.1 | 0.10 |
| gain, walk | `[a-z]+@x`, both | 64 KiB of failing landmarks, no `x` | 72 a byte | 1.7 | 0.02 |
| gain, walk | 103 patterns, median | the same kind of text | | | 0.04 |
| gain, character walk | `(*UCP)\bfoo\b`, utf8 | prose, no `foo` | 256,097 | 27,492 | 0.11 |
| gain, character walk | `(*UCP)\b\w+@`, utf8 | prose, no `@` | 240,098 | 1,643 | 0.01 |
| **loss, walk**, dense matches, median of 98 | | matches back to back | | | 1.04 |
| the worst | `\b[a-z]+@x\b`, utf8 | its match repeated, 64 KiB | 3,539,900 | 3,867,614 | 1.09 |
| loss, walk, words around each match | `[a-z]+@x`, byte | `see bob@y or bob@x now ` | 463 a match | 486 | 1.05 |
| loss, walk, needed byte only at the end | `(?<=x)q[^;]*;`, byte | 64 KiB | 2,032,883 | 2,366,765 | 1.16 |
| loss, walk, worst of all cells | `[a-z]+@(?=x\n)x$`, utf8 | 16 bytes, `@` then `x` | 168 | 220 | 1.31 |
| **loss, character walk**, dense | `(*UCP)\bfoo\b`, utf8 | `foo ` repeated | 1,016,081 | 1,340,323 | 1.32 |
| the worst (review r348 F2) | the same | 64 KiB of `o`, then ` foo` | 1,048,782 | 3,410,569 | **3.25** |
| F7's kind | the same | `o` repeated, no match | 256,099 | 592,634 | 2.31 |
| F7's own | `(*UCP)\bfoo\b$`, utf8 | the same | 288,119 | 592,634 | 2.06 |

The character walk with a one-byte test (tried, not kept): `o` repeated 0.94 to 1.00, worst of all 1.19, dense `foo ` 1.09;
but prose for the four `foo` patterns goes from about 0.10 to 0.94-1.00 (`charwalk.txt`, `charwalk_one_byte.txt`).
Leaning: leave it as it is. Words in prose are common, a text of one repeated letter is not, and the loss is linear.

## Decisions

- **Shape B, the walk pays (F1).** A walked byte costs at least 4 instructions, a byte of the `memchr` about 0.1. After a 32nd of
  the text has been walked the test costs about what the walk already has. Shape A (trialD: ask after 64 walked bytes, with the
  run's test) was up to 5.6 on the corpus texts and 145 on random ones.
- **The walk never tests a run.** Its search costs up to 41 instructions a byte where its scan byte is dense, and no trigger bounds
  that: shape B with a run test went to 9.85. With one byte it is bounded by construction. Cost: where a run is needed
  and only the run is absent, the walk stays at main's level (`a+xyz`, 76 a byte against 69), and a pattern with no
  single needed byte has no test (`(?i)sel(?:ab)*ect`). Both are listed as open in K249.
- **Only failed landmarks count**, at their two exits (no start found; the verify failed). A match resets nothing: the call ends.
- **P5, P6: both lines are gone**, no pattern reached them. Counting a walk that dies at its first byte was tried and dropped too.
- F4, F5, F9: text in `match_api.md` §6.3.7, `tuning.md` §2.41 and §2.54, `locate_finish.md` §4.3, the changelog's 119 item,
  the `handoff` row's `.desc`. F6: K249 lists both cases, and the run case above; the first has a general form written down.
- `tests/codegen/reqcube_check.py` expected a run block wherever a run is stated and the stamp is `emitted`; it now checks the
  walk's one-byte test there. Patterns whose only needed byte is the landmark stay `dominated`, as on main.
- `<PREFIX>_REQ_BYTE` need not name the byte the walk tests (`[a-z]+@...x` names `@`, tests `x`); the contract says so.

## Checks run

| check | result |
|---|---|
| prices, 103 walk movers, 17,802 cells (`price_final.txt`; the forms compared: `price_forms.txt`) | match counts equal; none above 1.5; worst 1.31 |
| of those cells, random texts, 6,180 | worst 1.23, none above 1.5 |
| answers against main and libpcre2 10.46, every start, ASan and UBSan (`answers2.py`) | 114 movers and 1,200 generated walk patterns, 6.8 M calls, 1.5 M matches, 0 differences |
| `needed_level.py`, 8 levels, 15 stamps | 0 bad; main 13 bad, the first form 4 bad |
| emit_sweep against main | 86 default-engine artifacts move and the facts of the same kind; `--engine=vm`, IR, composition: 0; dumps: the reworded `req-admit` row |
| sabotage S5360-S5365, and S5304, S5307-S5309, S3412, S1821, S775 | all 13 DETECTED, all reached |
| `run_landmark_walk.sh` | 82 passed, 0 failed |
| landwalk corpus (`tests/harness/run.sh tests/landwalk`) | 329 passed, 0 failed |
| `make` strict, test-codegen, test-core, test-registry, test-prechecks, test-memfn-reach, test-rxtsource, test-doc-lint, test-claudemd-size, test-spec-history, test-plan-lint, test-cloud-population | rc 0 each; test-codegen was red once, on the cube check above, and green after its fix |

## State at handoff

- Done as briefed. The whole suite is main's, in the cloud. abi 119 stays provisional; the identity pin names this lane's last
  src commit and moves to the merge at landing.
- Open, for the owner: the price table, and whether the character walk should trade its prose gain for the bound.
