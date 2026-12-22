# ledgerfix: the landing fixes of the memory fix (K196), review r294

Lane ledgerfix (opus), 2026-12-22, branch lane/ledgerfix, cut from lane/attemptledger 00b823b03.

## Summary

- Capacities stop at 2^40 instead of wrapping (F1). The three families of the review give up on 0 of 47 cells; before, 29, 33 and 33.
- A refused compile no longer runs a ladder that cannot help (F2). The review's witness: 9 to 11 s, was 43 s.
- `--size-cap=refuse` refuses a pattern whose default program passes the VM-node limit (F3 b).
- A declined island analysis gives its memory back (F6, K208). The 45-character witness: 24 MB, was 3,082.
- No byte, status or message moved over the corpus, byte and utf8, `auto`, `vm` and `dfa`.

**One finding main should read (F3 b).** The ruling says "a default attempt that stopped at the VM NODE limit", and names six nested `{41}`. At the default limits that pattern stops on BYTES (1,500,228 against 500,000), so the rule as worded would not refuse its own witness. Main refused it because its complete run went on to the node limit. What is built meets both sentences: under the switch the count pass also counts the nodes the program will charge, and a default past the node limit is refused whichever limit would come first. Running the default without a byte stop instead gives the same verdict at 1,573 MB, so it was not done.

## What was fixed

| item | commit subject | what |
|---|---|---|
| 1, F1 | published capacities stop at 2^40 | `cost_clamp` at every node of `vm_cost` and at every sum of `cost_add` |
| 2, F2, F10 | a drop row is not retried ... | `size_rung_past_nodes`: a rung of this ladder run was within the node limit |
| 3, F3 b | --size-cap=refuse refuses ... | `prog_nodes`, `prog_isl`, `prog_chain` in the count pass; `size_ask_nodes` set by the driver |
| 4, 6 | cells and rows | below |
| 3, 5 | spec and listing texts | F3, F4, F5, F7, F11, F13 |
| 7, F6 | a declined island analysis gives its memory back | arena mark around `vm_isl_build`, released when it declines |

**Item 1.** One node multiplies a clamped number by a repeat count (at most 65,535) at most twice and adds small terms, so nothing after the clamp passes 2^57. The other numbers multiplied down the same nest were read: the slot and node counts (`vm_copied`), the widths (`pcrec_vm_fmul`, `pcrec_wclamp_mul`), the first-set and call sizes (`pcrec_sat_mul`, `go_mul`) all saturate already. `lm_maxw` in `src/gen/lmwalk.c` multiplies plainly; its comment says the NFA-state limit bounds it, which I did not prove. Four nested `{0,65535}` still give up on 39 of 47 with 2,048 frames: there the frames run out, which the ruling allows.

**Item 3.** The new count was held against the nodes emission charged, on the corpus (byte, utf8) and 6,500 generated patterns: equal, or lower in two shapes. A lookbehind of several literal branches can count 4 too few. A program whose islands were all given up for their total size counts about a fifth to a third too few, so such a program just over the node limit can still ship under the switch. limits.md §8.4¶3 says so. The check build (`PCREC_SIZE_FLOOR_CHECK`) refuses a count that is too high. The count changes nothing without the switch.

**Item 7.** What the analysis allocates is the word list, the trie and its stack. Only `VmIsl.nd` and `VmIsl.acc` are read after the call, by `vm_isl_emit`, for an accepted island; the cost and count readers take numbers. So a declined analysis is released whole and an accepted one is kept, in proportion to the text written from it. Run under AddressSanitizer with the arena's poison variant on 1,242 alternation patterns, `vm` and utf8: clean.

**Checks and rows.** S701 is back with its new edit. New: S4957 (F1), S4958 and S4959 (F2, both halves), S4960 to S4963 (F3 b), S4964 (F9), S4965 (F12), S4966 (K208). S4967 and S4968 are unused. S4777's text is respelled, so [SABAFTER] is green. S644 is re-aimed at a listing text that changed. `VM_COST_MOST` is on the non-limit allowlist of `limits_check.sh`, with its reason.

**Texts.** limits.md §8.1¶5, ¶6, §8.4¶1c, ¶3, ¶4, §8b¶3; tuning.md §2.5¶7, §2.16¶1, §2.17¶3, §2.41¶9b; cli.md §1.15¶5; match_api.md §6.3.3; `--help`; `lib/pcrec.h`; `--list-axes` engine-route row 8 and size-term row 5. Row 4 (`cap-rescue`) is unchanged: it only fires after a finished default, so its text is true. The K196 entry's 5.3 MB for `--unroll=1` reads 17 MB today and is corrected.

## Checks run

Identity against 00b823b03, 6,264 patterns a cell, artifact, status and message compared. Every row but the last: 0 moved, 0 newly refused.

| cell | identical | refused the same |
|---|---|---|
| byte auto / vm / dfa | 5,685 / 5,685 / 3,473 | 579 / 579 / 2,791 |
| utf8 auto / vm / dfa | 5,757 / 5,732 / 3,521 | 507 / 532 / 2,743 |
| limits lowered to 31,920 and 60,000: auto / vm / refuse | 5,600 / 5,580 / 5,520 | 664 / 684 / 744 |
| byte, `--size-cap=refuse` | 5,683 | 581 |
| generated, 4,000 each: `vm` / `vm` at the lowered limits / `--size-cap=refuse` | 3,834 / 2,064 / 3,843 | 166 / 1,936 / 157 |
| nested repeats, 400, default | 391 | 9 |
| nested repeats, 400, `--size-cap=refuse` | 256 | 11 |

The last row has 133 patterns newly refused, the twelve printed ones all with "VM exceeds 131072 emitted nodes". That is item 3 b. Against the compiler from before K196 (the review's BASE build), under the same switch, on the first 150 patterns of that seed: accepted and refused agree on all 150, and the 99 accepted artifacts are identical. 13 refusals differ in text; the four printed were "out of memory" there, under a 4 GB cap, and name the node limit here. Peak memory 4,094 MB there, 222 here.


| memory or work | before | after |
|---|---|---|
| F1: give-ups of 47, `{1,4096}`x6, `{1,65535}`x4, `{1,60000}`x5 | 29, 33, 33 | 0, 0, 0 |
| F2: review witness (414 KB, limits 4e9) | 43.4 s (the review's reading) | 9.2 and 10.8 s |
| F2: `seq-nodes`, VM attempts | 18 | 12 |
| F9: ring of 12 calls over seven nested `{41}`, with its plant | 1,329 MB | 9 MB |
| K208: three nested `{41}` over `[a-t][a-t][a-t]\|z` | 3,082 MB, 5.7 s | 24 MB, 2.5 s |
| K208: 160 of that alternation in a row | 1,106 MB | 40 MB |

- Compile cost, 15 everyday patterns, default, `vm` and utf8: x1.0001 instructions in total, x1.0006 at worst.
- `make strict` rc 0. `run_fallback_table.sh` 191/0, `run_compile_stack.sh` 101/0, `run_cli_tests.sh` 0 failed, `run_registry_tests.sh` no failure, `limits_check.sh` 45/0. `run_size_term.sh` 70/0 before the texts and item 7; its first half (35 cells, all the new ones) again after them.
- Every new row and S701 was planted by hand in a private tree and its cell failed. S701 ran with the named witnesses only. The matrix itself has not run them.

## STATE AT HANDOFF

- Rulings file: empty, nothing to apply.
- `docs/dev/known_issues.md` on this branch has no K207 to K210. K208 is fixed here: main closes it at the landing.
- limits.md §8.4¶1c now states K207's two gaps as today's behaviour; whoever fixes K207 changes that paragraph.
- Owed: the cloud runs dispatched at delivery (test, recidentity, and the rows by `mechrows`), all named `ledgerfix`.
- Nothing is queued on the box.
