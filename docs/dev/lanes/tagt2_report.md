# Lane tagt2: step T2 of the moving groups on the DFA: `--engine=dfa` writes them
2026-12-29, opus. Cut from 60ebef6c1; main (T1 landed, a86c1daa7) merged in as ruling R-1 asks. Design: `docs/design/dfa_engine/tag_design.md`, section 7's row T2 as built.

## What runs now
`(\w+)=(\d+)` or `^(.*),(.*),(.*)$` under `--engine=dfa` was refused; it compiles, and every group is libpcre2's. Without the flag no byte of any artifact moved.

| commit | item |
|---|---|
| b03e5d702 | 1: the verdict MOVING, its readers |
| 449caae2b | 2, 3, 4 in ONE commit: the walk has no caller to test it by without 3, and 4 is what the callers refuse |
| 14c902053, 166c415c9 | the check of the compiled artifacts; the emitter does each state's work once |
| dbed00a57 and after | 5 spec and guide; 6 `moving.rxt`, rows S5904 to S5920, corpus pins |
| 35453ad8e | 7: both orderings in `colour` dropped |
| 9d42b2a2a, 1ded11010, 9ab1ed3ff | what core and codegen asked; evidence; the merge |

- `src/gen/emit_finish.c` (new) writes one function, `<p>__groups`: it walks [S,E) once more and gives both edges of each moving group. Loops that write nothing become byte loops, it stops where no edge can move any more, and a search and a walk that disagree trap, never read on.
- The search is an entry of its own, `<p>__span`, which knows group 0 alone. `_search`, `_match_caps` and the retry call it, then the walk. `_match` calls no walk. The parts of a compound have their own; its shell has one more for its own retry (`a*(c^)?+$`).

## Readers of the verdict
In the design's table: `forces_captures` (writes it), `island_refuse`, `sr_captures`, `split_open`, the full move and the refusal (`select_engine.c`), `ir_refusals[]` (`compile.c`), `gf_unset`, `gf_fixed`, `emit_group_fill` (`emit_dfa.c`). Not in it: `pd_no_moving` and `pcrec_mark_finish_attach` (`mark_finish.c`).

## Declines
Text: `--engine=dfa cannot report this pattern's groups: REASON; pass --no-captures for an artifact without groups, or omit --engine=dfa`. 24 patterns are pinned to their reason, and their default artifacts' groups checked.

| REASON | example |
|---|---|
| a lookaround that is not a plain test of one byte | a lookahead of two bytes |
| \G needs the VM where groups move | `(?:\G(a)\|b)` |
| the machine that finds them is over a limit | `^(?:(.*)a(.*)b..h){256}` |
| building the machine that finds them is over a limit | the same, `{128}` |

Backreferences, recursion and the like keep "X requires the VM engine, which --engine=dfa excludes". A fifth reason, the search's own limit, is written, but no pattern I found reaches it: the older "pattern too complex for the DFA engine" comes first.

## Answers
18,645,623 matches of 6,654 patterns, each asked five ways (search and match-here at every start, find-all with real retries, find-all by 3, the whole text): **0 wrong groups** (`populations.txt`). libpcre2 judges; the forced VM is the second witness on all 58 named patterns, and judges alone on 7 where libpcre2 gives up or is wrong (U9).
- Corpus: all 430 captures-only patterns that have a walk, 18 more refused. For 2 of 1,873 random anchored patterns neither judge finished, so those two are NOT checked; the check is red above 1 %.
- Movers without the flag: 0 in 22 streams, 9,549 patterns, against a86c1daa7; also 0 after each earlier step against 60ebef6c1, but the emitter commit 166c415c9 and the colouring were swept together, not one by one.
- Plants: 17 rows, `before` and `loopend` among them, each red here by a named pattern. S5904 and S5913 are red partly because gcc refuses the text. One plant I wrote first (a compound's retry entering the ordinary start) changed no answer; it was replaced by S5917, a shell without a walk.

## Cost: user instructions, no timing (`instr28.txt`, `own_cost.txt`)
| the 28 patterns, `--engine=dfa` over the default | median | least | most |
|---|---|---|---|
| a match | 0.416 | 0.001 | 0.671 (py-trace: 2,612 to 1,754) |
| a KB with no match (24 patterns) | 0.999 | 0.995 | 1.012 |
| text + data | 0.65 | 0.42 | 1.54 (log-dots) |
| gcc -O2 | 0.55 | 0.35 | 1.68 (log-dots) |

| a match | default | dfa | no groups | | a match | default | dfa | no groups |
|---|---|---|---|---|---|---|---|---|
| kv | 613 | 401 | 344 | | syslog | 1,863 | 961 | 712 |
| log-class | 4,091 | 2,379 | 1,601 | | nginx-error | 21,735 | 4,087 | 2,727 |
| log-dots | 159,959 | 3,242 | 1,601 | | kv-quoted | 985 | 517 | 401 |
| comma-2 | 5,865 | 3,108 | 2,132 | | kv-loop | 1,772 | 791 | 527 |
| comma-4 | 18,639 | 3,320 | 2,045 | | path-ext | 4,499 | 799 | 443 |
| comma-8 | 297,985 | 3,603 | 2,096 | | email-loops | 2,494 | 980 | 709 |
| comma-12 | 4,543,484 | 2,828 | 1,748 | | loops-3 | 2,627 | 949 | 581 |
| nested-ab | 539,163 | 521 | 423 | | py-trace | 2,612 | 1,754 | 1,422 |
| comma-8-lazy | 11,071 | 1,951 | 1,311 | | iso8601-moment | 969 | 491 | 345 |
| comma-8-class | 4,675 | 2,129 | 1,490 | | ipv4-owasp | 898 | 405 | 263 |
| csv-quoted | 2,485 | 1,080 | 730 | | userpass | 3,726 | 1,370 | 1,038 |
| uri-rfc3986 | 1,449 | 943 | 564 | | log-dots-lazy | 13,865 | 2,461 | 1,601 |
| semver | 1,239 | 492 | 311 | | words-16 | 3,520 | 1,765 | 921 |
| ls-long | 2,374 | 1,064 | 676 | | dots-any-8 | 7,700 | 1,581 | 1,187 |

The first table's sizes and counts are the final build's; this one was taken before the colouring change, which moved the median and the worst by nothing.
- Register copies: 184 a match, summed over the 28; 17 run none, log-dots most (106). Dropping either ordering changes no copy run there. Over 1,672 moving patterns no register count changes, and the crowded-first order cost 10 copies; the copy-sparing choice was never taken (`orderings.txt`).

## Not good, and what contradicts the design
1. **Fields split by a byte the fields can hold grow with the square of their number:** `^(.+)\W(.+)..$` gives 29, 83, 194, 380 KB of C for 4, 8, 12, 16 fields, and 20 are REFUSED under `--engine=dfa` (613 KB, limit 500 KB), after 2,844 M instructions. The default takes 20 in 208 KB. Without groups the search alone grows the same way (18 to 169 KB). Comma fields are linear in size.
2. **pcrec's own work on comma fields grows with the cube:** 33, 166, 1,132 M for 32, 64, 128 fields (default 26, 46, 88); 79 MB. It is step 1's register analysis (r416 F12), not the emitter. The dearest refusal takes 562 MB. A limit on that work is owed before T3 (r416 F10).
3. The walk is not "called from every success site": the caller that has S and E calls it (design sections 7 and 9 say so now).
4. `.rxt` has no `engine dfa`; `moving.rxt` is run again by `run_finish.sh` with the flag on the command line. I did not extend the format.

## Spec sentences changed
cli.md §1.13 (¶1, new ¶1a, ¶1b), §2.10¶1; match_api.md §3.1¶4, §5¶3a, §5.4¶3; pattern_language.md §4.5¶1, §7.13¶3a; tuning.md §2.63¶6, §5's `--engine` row; limits.md §3.3.3¶2b, §8.4¶1g, §8.8¶5; `lib/pcrec.h` (NCAPS); guide `tuning-and-limits.md`.

## Checks here
Green on the merge 9ab1ed3ff: strict, core, registry, codegen, captures (2,095 cases), anchored-match, rxtsource, memfn-manifest, memfn-arch, partlayout, compound, plan-lint, doc-lint, claudemd-size, spec-history; byte identity.
The `--engine=dfa` axis over the whole corpus, 122,548 cases: 105,257 agree, 17,288 refused with a documented text, 0 undocumented, 0 wrong. The run was RED on three cases (`giveup.rxt:52`, `:57`, `k64_precheck_forced_vm.rxt:39`): the default's VM gives up, the DFA answers "no match", which is right. They are now named in `run_axes.sh`, and the refusal floor is half the new count (8,640, was 12,370); after that only the two files were run again, where all three are allowed.
Under ubsan here (R-1), 4 processes: `run_fixed_captures.sh` 43 s, `run_split.sh` 94 s, `run_finish.sh` 211 s, all green. The shard table still carries its 30 s estimate for each.

## Cloud runs
All at 9d4f9b23f, the last commit but this section's own; no verdict was waited for. `git ls-remote origin 'refs/heads/cloud/main/*/tagt2*'`:
```
9d4f9b23fcbcb6dcdf5f87317ce79235e057da4f refs/heads/cloud/main/asan/tagt2
9d4f9b23fcbcb6dcdf5f87317ce79235e057da4f refs/heads/cloud/main/mechrows/tagt2.rows.S5904_S5905_S5906_S5907_S5908_S5909_S5910_S5911_S5912_S5913_S5914_S5915_S5916_S5917_S5918_S5919_S5920
9d4f9b23fcbcb6dcdf5f87317ce79235e057da4f refs/heads/cloud/main/recidentity/tagt2
9d4f9b23fcbcb6dcdf5f87317ce79235e057da4f refs/heads/cloud/main/test/tagt2
9d4f9b23fcbcb6dcdf5f87317ce79235e057da4f refs/heads/cloud/main/ubsan/tagt2
```

## STATE AT HANDOFF
STATE: done, all seven items. Branch lane/tagt2. Last ruling applied: R-1. OWED: none. The change waits for its code review.
