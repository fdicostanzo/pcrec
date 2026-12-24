# needbyte3: what the cloud and review r348 found in the needed-byte test (K249; 2026-12-24, opus)

Branch `lane/needbyte`. Evidence: `docs/dev/lanes/needbyte3_evidence/`; the scripts are needbyte2's, with r348's texts added.
"Main" is main's code (25049b066) with the abi digits set to 119. Prices are instructions of a find-all, no timing.
**It waits for the owner's answer on the price (`early-test-price`).** This table replaces needbyte2's.

## Summary

- The cloud's three reds are settled at their causes, and a sweep of the corpus found a fourth fault of the first kind.
- r348 F1 to F4 are done. F3 is the one change to emitted code: the walk's test is now asked at most once a call (1.37 to 1.19 on its text).
- 101 of 11,840 corpus compiles move against 7a3649342, all of them walks that hold the test: F3's `if`. No answer moves.

### For the owner: gains first, then losses

| | pattern, encoding | text | main | now | ratio |
|---|---|---|---|---|---|
| gain, walk | `(?<=x)q[^;]*;`, byte | `x`, then `q` repeated | 69 a byte | 7.1 | 0.10 |
| gain, walk | `[a-z]+@x`, both | failing landmarks, no `x` | 72 a byte | 1.7 | 0.02 |
| gain, walk | `e[a-z]*@[a-z@]*;`, byte (r348's figure) | `e@e@ ` repeated | 1,416,314 | 6,497 | 0.005 |
| gain, character walk | `(*UCP)\bfoo\b`, utf8 | prose, no `foo` | 256,097 | 27,492 | 0.11 |
| **loss, walk, the worst** | `e[a-z]*@[a-z@]*;`, byte | `e@e@`, 64 KiB of `-`, `;` | 6,636 | 12,853 | **1.94** (1.98 at 256 KiB, limit 2) |
| loss, walk, below 100 bytes (r348 F5) | `(?<!a)[ts]{2,}ze?%`, byte | 22 bytes | 106 | 166 | 1.57 (a search: 1.51) |
| loss, walk, 103 corpus patterns, worst | `[a-z]+@(?=x\n)x$`, utf8 | 16 bytes | 168 | 220 | 1.31 (from 1 KiB on: 1.25 to 1.27) |
| loss, walk, matches back to back | median of 98 patterns | | | | 1.05 |
| **loss, character walk, the worst** | `(*UCP)\bfoo\b`, utf8 | 16,000 of `o`, then ` foo` | 256,330 | 848,932 | **3.31** (3.25 at 64 KiB, r348 F2) |

Every loss is linear, at most one more pass a call. The factor 2 needs a forward scan that is a `memchr` meeting nothing: 2 of r348's 402
generated walk patterns, no corpus pattern (worst 1.02 on that text from 16 KiB on).

## Decisions

- **The undeclared read (cloud red 1).** The reader was not `cand_front_first`: NEXT's `handoff-reentry` asks for the landmark's K, the K is read off
  the pre-check's site, and that site's spans now depend on the body's locator (`req_walk_set`). DECLARED in `cand_nodes[]`, carried by the
  row's own deny. No circle: LOCATE reads NEXT only by `landmark-walk`, under that row's deny, and in that world no LOCATE row reads NEXT; the
  self-check's cycle walk accepts it.
- **A second one the cloud did not name:** RETRY reads LOCATE by the same road (`ofs_test_verifies_run`: `(?<=foo)(?>bar)`). DECLARED, with a
  witness line. Found by `trace_corpus.py`, the trace compiler over the whole corpus: 212 aborts before, 0 after. The standing witnesses did not reach it.
- **`w-c3` (red 2)** is `x.*a`: no walk (`.*` consumes `a`); the scan looks for `x`, and with `a` the rarest the needed byte is `a`, which that scan does
  not prove. Still G1's identity conjunct, now by the necessary byte's side; both texts say so.
- **`[dfa-deny]` (red 3):** main's class `walk` is right, and both arms are compared again with the walk denied. Stated in tests/startset/NOTES.md.
- **F1:** tuning.md 2.54 paragraph 1, the comment over `emit_landmark_walk`, the changelog and K249 say that nothing pays for the test ahead of the forward scan.
- **F4:** three level rows: the guard (cap 2.1), the guard after a landmark that paid (2.3), a search that starts at 63/64 of the subject.

## Checks run

| check | result |
|---|---|
| trace compiler over 6,464 corpus patterns, 5 option sets | 0 undeclared reads |
| `needed_level.py` | 11 levels, 15 stamps, 0 bad; 7a3649342 1 bad (F3's row) |
| sabotage S5378 (NEXT's edge), S5379 (r348's plant Q6), S5380 (F3), S5363, S609 (re-anchored) | 5 of 5 DETECTED |
| answers against main and libpcre2, NEW under ASan and UBSan | 118 patterns and 400 generated walks, 2.7 M calls, 0 differences |
| prices, 103 walk movers and 4 patterns of r348 (`price_final.txt`, `price_extra.txt`, needbyte2_evidence/charwalk.txt) | match counts equal |
| emit_sweep against 7a3649342 | 84 movers, all in the default-engine C (F3); vm, IR, composition, dumps, facts: 0 |
| rc 0, asked for by the brief | test-cand-oracle, -memfn-deleg, -findings, -startset, -codegen, -prechecks, -memfn-reach, -memfn-stamps, -registry, -core, -rxtsource, -compound; tests/landwalk |
| rc 0 besides | test-memfn-manifest, -memfn-rows, -memfn-link, -memfn-finder, -memfn-guarded, -search-pinned, -start-landing, -doc-lint, -spec-history, -plan-lint, -claudemd-size, -ci-shards, -cloud-population; `make strict` |

test-startset and test-codegen were red once by this lane's own hand (the binary rebuilt under the first; S609's stale anchor), then green.

## State at handoff

- Done as briefed; no ruling beyond r348's in needbyte3_rulings.md. LEFT TO THE CLOUD: test-memfn-g2, test-findall, test-partlayout, test-prefilter, and every suite not named above.
- NOT RUN: test-recursion-identity (outside `make test`, the merge battery's stage); it waited 10 minutes for the box lock and was withdrawn.
- test-findings, -memfn-reach and -memfn-deleg ran before RETRY's declaration, which moves no byte (it is read by the trace build alone).
- abi 119 stays provisional; the identity pin names the lane's last src commit (c199d9b8d) and moves to the merge at landing.
- Open, for the owner: the factor 2 on the walk, and whether the character walk trades its gain on prose for a bound (needbyte2_report.md).
