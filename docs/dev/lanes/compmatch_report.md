# compmatch: K243, a split's match-here reports a match that starts elsewhere

## Summary

K243 is fixed at its cause. The part of a split that answers `<prefix>_match` is one attempt at the position it is given; the end-window clamp moved that position first. The table row that chooses the clamp (`cand_window_applies`, src/gen/emit_dfa.c) now declines a one-attempt request, as it already declined `\G`. `(?:^|b)a$` on `xxxxxba\n` answered match-here 2 at positions 0 to 5 before, and at position 5 only now. `rx_search` answers did not change.

New check: `tests/anchored/run_match_here.sh` asks match-here at every position of short texts, against libpcre2 anchored there and against the artifact's own search. Populations: 1,800 generated artifacts (900 splits in two encodings) and the whole corpus. Part of `make test` (section test-anchored-match), 2m27 at 3 jobs.

What moves: 216 of the 1,800 generated artifacts, all in byte encoding, each 112 bytes smaller (the clamp's text; the part's `END_WINDOW` stamp reads `"none"`). 0 of 11,824 corpus artifacts. No interface or scaffolding byte, so no abi number.

## Decisions

- **The start test main proposed is right but not needed.** With the clamp declined, the part's one attempt can only begin at the position asked, so a run-time test would never fire. The question "should the start-moving prologue run for a pinned entry" is answered no, at the row that chooses it.
- **`\K` in a part**: a pattern with `\K` takes the VM, and the split needs the DFA, so a compound never holds one (`(?:^|b)\Ka$` compiles to `RX_COMPOUND "none"`). Match-here with `\K` was checked against libpcre2 on the VM and is right.
- **utf8 was never wrong**: the end window is declined where a computed offset can land inside a character.
- **`.rxt` cannot ask match-here**, so the shapes live in the new check and not in a corpus file.
- **IDs used**: S5290 (the fix undone), S5291 and S5292 (the search-filter form's start test removed from `_match` and from `_match_caps`), on a new mech arm `matchhere`. S5293 is unused.
- **Sanitizers**: the new script is listed in `tests/lib/san_excluded.txt` with its reason. So a split's match-here is not run under asan or ubsan.
- **Spec**: `docs/spec/tuning.md` [2.26¶4b] states that an entry answering at one position never takes the window. `match_api.md` §3.2 already forbade the wrong answer.

The class: every entry that answers "at this position".

| entry | how it gets its answer | why its start is right |
|---|---|---|
| split `_match`, `_match_caps` | the part's one attempt | nothing in the part's front moves the start (this fix) |
| `search-filter` `_match`, `_match_caps` | the whole search | tests that the match begins at `ctx->pos`; S5291, S5292 |
| `unwrapped` `_match`, `_match_caps` | its own anchored machine from `ctx->pos` | no clamp and no prefilter on that body |
| `nomatch` form | constant -1 | no start |
| VM `_match`, `_match_caps`, iterator retry | one anchored attempt at `ctx->pos` | the VM writes its clamp in the search entry only |
| DFA iterator retry | the anchored body | as `unwrapped` |
| the `_in` forms | forward to the entry above, or run the same VM body | as that entry |

`_next` and `_next_n` (batch) are searches, not match-here. Read by hand, not each separately tested: the VM and iterator rows. Not examined: the machines a VM artifact embeds for lookarounds (checker products). They are not public match-here entries; they were exercised only through the corpus patterns that use them.

What else can move a start in the attempt front: no pre-check is emitted on a one-attempt body (the `one-attempt` row of PRESENCE takes it, `REQ_WHY "one-attempt"`), so there is no handoff to move the start (corrected after review r333 F6); the first-byte `memchr` declines a one-attempt request, but see the next point; the landmark walk belongs to another route, which a one-attempt part refuses.

**A gap in the new check.** I also removed the one-attempt condition from the `pred-memchr` row by hand. The new check stayed green: no wrong answer appeared in the generated splits. I did not establish whether that condition is redundant or the pool misses its shape. No sabotage row was added for it.

What it costs, in instructions per call (user mode, 64 KiB text, -O2), before and after:

| pattern, text | search | match-here at 0 |
|---|---|---|
| `(?:^\|b)a$`, match at the end | 143 / 139 | 78 / 74 |
| same, no match | 112 / 108 | 78 / 74 |
| same, text begins `ba` | 112 / 127 | 78 / 93 |
| `(?:\A\|[bc]{1,200})a\z`, match at the end | 178 / 173 | 80 / 75 |
| same, text begins `ba` | 130 / 143 | 80 / 93 |

The extra work is one attempt at the start of the text, which reads at most the pattern's greatest width.

## Checks run

Direct exit codes, this worktree, at most 3 busy processes:

- Premise: K243's repro red on main's compiler (2b6cfdbd6), right now.
- `make strict` 0; `test-compound` PASS; `test-registry test-cand-oracle test-gentimeout` 0; the four doc lints 0.
- `test-codegen`: red once (the new script's python line had no wall bound, the K37 check), 0 after `$TIMEOUT_BIN` was added. `test-core` and `test-rxtsource` 0 in the same first run.
- The new check, generated pool: old compiler 70 artifacts red (1,601 of 726,620 cells); new compiler 0. 628,144 cells asked of libpcre2; 76,757 cells of splits have a match further on.
- The new check, whole corpus, new compiler: 11,724 artifacts, 7,021 with a match, 2,727,189 cells, 0 failures; libpcre2 gave no answer on 140 of 2,279,570 cells asked. 7 cells differ on two utf8 patterns where libpcre2 is wrong (U29); the check requires that they still differ. 4,692 cells gave up (endless recursion), 102 artifacts are outside (they need the caller's functions or variables). The final script was not run over the corpus with the old compiler; the emitted text of the corpus is the same under both (next line).
- Movers, old against new compiler: corpus 0 of 11,824 compiled; pool 216 of 1,800.
- `rx_search` unchanged: `tests/compound/check_split_diff.py` over the 216 moved splits, 2,197,288 cells of search, captures, match and find-all against the unsplit form and libpcre2, 0 failures.
- `make test-anchored-match` 0 (its three scripts; both populations of the new check whole).
- S5290, S5291, S5292: each DETECTED, reach 1 of 1.
- `m6read_check_sab_anchors.py`, `check_sab_reach_arms.py --selftest`, `cloud_population.sh`, `summary_lint.py --drift`: clean.
- NOT run here: the whole `make test`, asan, ubsan, the sabotage rows other than the three new ones (the first three are the cloud runs below).

## State at handoff

Rulings file: header only, no entry applied. Main merged twice, the last time at 757a400c4, with the cloud mech shard table regenerated; the suites above ran before that second merge, and after it the build, `make strict`, the generated-pool check, the four doc lints and the population checks ran again.

Cloud runs dispatched for main, verdicts not awaited: `cloud/main/test/compmatch`, `cloud/main/asan/compmatch`, `cloud/main/ubsan/compmatch`, `cloud/main/mechrows/compmatch.rows.S5290_S5291_S5292`.

Open for main: the `pred-memchr` gap named under Decisions; whether a split's match-here should ride the sanitizers.
