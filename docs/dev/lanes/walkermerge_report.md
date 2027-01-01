# Lane walkermerge: unit C takes main in (2027-01-01)

Brief: [walkermerge_brief.md](walkermerge_brief.md). Before it: [walkerc_report.md](walkerc_report.md), [walkerfix_report.md](walkerfix_report.md). Outputs: `walkermerge_evidence/`.

## Summary
Main `c51bc6c0a` (K290 abi 123, R-72 abi 124) is in the branch; unit C is **abi 125**. The gate on the merged tree finds no wrong answer and no pattern that moves to the VM. The night's timing is built and its job written, **not queued**. The word lists (r453 F1) are still the owner's question; nothing here accepts them. The cloud runs are dispatched as this lane's last act.

## The merge
`b7e608c35`. Five conflicts, all text:
- The abi log: a new entry for 125 on top of main's 124 and 123.
- `tuning.md`: main's §2.66 is the rotated walk, so `walker-loops` is now **§2.67** (its readers: `match_api.md`, `axes.def`, `axes_dump.c`, the abi entry).
- `run_recursion_identity.sh`: main's lines, then re-pinned (below). `S693`: both histories, now 125 to 124.
- `emit_attempt`'s own range test is gone (r453 F3): K290's stands at the front of `attempt_entry`; the comment says the other bodies rely on their callers' tests. The design's section 3 says the same.
- r453 F3's `_match` case: the `[K290]` order check in `run_codegen_tests.sh` has a third witness, the moving-group pattern, whose `_match` reaches the pre-check through `rx__span`. It is a structural check, as the other two are. No suite runs `_match` from `SIZE_MAX - k` (the `.rxt` driver cannot ask it); the ASan run below did, once.

## Pins moved
| pin | moved | reason |
|---|---|---|
| abi readers | 124 to 125 | `emit_dfa.c`, `ABI_EXPECT`, `match_api.md` (five places), the abi log, S693 |
| recursion identity (A), (B) | `b7e608c35` | the merge is the last commit that moves `src/` |
| corpus censuses (`regen_pins`, lost 0) | files +1, blocks +75, lines +3595 | `tests/assertions/walker_ends.rxt` and the branch's `tests/mixed` rows |
| startset manifests | s2 forced +16 gained, 1 re-keyed; s3 1 re-keyed and 1 gained | walker_ends' blocks; two rows of `tests/mixed/filters.rxt` |
| d3 census and floor | c-vm +5 members each encoding; records +1 / +7 | walker_ends' word lists; notes re-read in `d3_floor.tsv` |
| `m5_stage1_stamps.tsv` `^foo$` | 27549 to 24934 | the one sample search that tries one start at a time, now plain code |
| expansion diff (`run_expansion_diff.sh`) | blocks 738 to 811, qualifying 442 to 500, and the rest | walker_ends alone (the generator run with and without it) |
| `# pcre2-only` count, `match_here.py` `KNOWN`, `admitted.tsv` | none | read by their sections, green |
| mech and axes shard tables | reweighted | rows S6090 to S6109 |

**One find, not a wrong answer.** The expansion diff failed on 54 of 14,506 cells after the merge of walker_ends: its starts beyond the subject's end. libpcre2 refuses such a call (BADOFFSET), the driver's oracle sweep stops at the length, so the cells had no oracle answer (`MISSING`). The driver now answers them `nomatch`, which is `match_api.md` §3.1's contract (as `verify_pcre2.py` already does), and pins their number at 54. The failure is older than the merge (it came with the rows); the branch had not run that script.

## The gate
Base main `c51bc6c0a`, new `b7e608c35`'s `src/`. `gate.sh`, `gate.log`.

| run | result |
|---|---|
| `movers.py` default / `--tune=-2` | 18,827 patterns, 15,765 accepted by both; 3,466 move (walker 1,331, group step alone 2,130, stamps only 5); 0 bad; the two engine moves are VM to DFA |
| `movers.py --engine=dfa` | 13,798 accepted by both, 2 more by the new side only; 3,702 move; 0 bad |
| group step without a walker, object code | default 2,126 of 2,130 equal, dfa 2,457 of 2,461 (the few-byte row, as in walkerfix); at `--tune=-2` none is compared |
| `arms.py --check`, default and `--tune=-2` | 703 walker artifacts, 15.0 M short and 2.39 M long calls an arm, libpcre2 asked 13.2 M; 0 differences |
| `hard_new.py` | 116 runs, 0 differences |
| `limits.py` | as walkerfix's; four largest counts are one lower on both sides (main's range test adds bytes); the three word lists still lose 62 to 67 % |
| `\G` and `^` from n+1, n+2, n+3, `SIZE_MAX`-0, 1, 2, 8, ASan, buffer of n bytes (`sm.sh`) | 10 patterns at default, dfa, no-captures (`\G(a)*` refused under dfa, as before): `rx_search` and `rx_match` all no-match, no report |

Local sections after the pins, green: codegen, cpset-structure, compound, partlayout, resource, startset, rxtsource, registry, assertions, mixed, core, memfn-d3floor, spec, spec-history, doc-lint, plan-lint, claudemd-size, strict, cloud-check. The expansion diff alone, 12 of 12. `make test-lookaround` whole was run only before the fix (it stopped at that script): the cloud's.

## Timing prepared
- The rule: `walkerc_evidence/VERDICT_RULE.md`, one dated section added before any cycle (base `c51bc6c0a`).
- Programs: built in `/var/tmp/pcrec-pcrec/scratch/walkermerge/timing` (836 MB, kept): 703 patterns, 2,412 cells.
- **One job** (the rule names gcc only, so one leg): `walkerc_evidence/walkerc-time-gcc.job`, core 6, `not-before 2027-01-02T01:05`, quiet gate, **about 11 minutes** (dry run: 60 s a placement, ten placements). Its `--dry-run` passes. Queue it: `scripts/boxqueue add --name 110-walkerc-time-gcc docs/dev/lanes/walkerc_evidence/walkerc-time-gcc.job`.
- After it: `ana.py cells OUT CELLS`, `ana.py gate CELLS`, `ana.py gate CELLS --selftest`; worse cells by `time.py OUT 6 again B n:kind ..`.
- The job reads the worktree and that scratch folder: prune neither before it has run.

## For the landing
- **The owner's answer on F1 (b)** and the timing verdict come first.
- Re-pin both identity pins to the landing merge.
- `summary_lint --drift`: `docs/summary/dfa_code.md` is drifted by this unit (its `verified:` is the landing's); `intersection.md` and `testing.md` drift too, by files this lane did not write.
- F21: one line in the bench's inbox.

## STATE AT HANDOFF
OWED: none by this lane. The cloud runs (test, recidentity, axes, asan, ubsan, mechrows; owner walkerc) are dispatched after this commit; their verdicts are walkerc's to read. The timing job is the manager's to queue.

Last entry applied: **R-14**.
