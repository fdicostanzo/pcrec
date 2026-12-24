# compmatchfix: review r333's six findings on K243

## Summary

All six findings of `docs/dev/reviews/2026-12-23-r333-compmatch-code.md` are done, on top of lane compmatch's branch.

- **F2.** On a one-attempt body the end window is now a verdict: `if (subject_length > W && search_from < subject_length - W) return 0;`. It replaces the decline; the WINDOW row admits again and the part's stamp carries the bound. The loss against the release is gone, and every cell measured is cheaper than the release (table below).
- **F1, F3.** The generated pool gains `(?<=\n)` and `\b` as middles and a hand list, with a floor for each of the four split forms, read off the emitted text. New sabotage row S5293 for the `pred-memchr` condition; it is detected.
- **F4.** `make test` runs the generated splits whole and every 10th corpus pattern: 23 s at 3 jobs, where it was 2m27. The header gives the whole-corpus command (`EVERY=1 bash tests/anchored/run_match_here.sh`).
- **F5.** The script is in `tests/lib/san_scripts.txt` and out of `san_excluded.txt`. When `GENCFLAGS` holds `-fsanitize` it builds with those flags and runs the splits only.
- **F6.** The sentence in `compmatch_report.md` is corrected.
- K243's entry has the general form and the unlock, not built.

Instructions per call (user mode, 64 KiB text, -O2). "Reads" is a text that begins with bytes the pattern can consume; "strangers" is one that does not.

| pattern | entry, text | main | decline (06ed50da2) | verdict (now) |
|---|---|---|---|---|
| `(?:^\|b)a$` | search, both texts | 111 | 107 | 84 |
| | match-here at 0, both | 65 | 61 | 38 |
| `(?:^\|b)q{1,200}$` | search, reads / strangers | 114 / 114 | 2505 / 109 | 73 / 73 |
| | match-here at 0 | 68 / 68 | 2459 / 63 | 27 / 27 |
| `(?:\A\|b)q{1,400}\z` | search | 114 / 114 | 4108 / 108 | 89 / 89 |
| | match-here at 0 | 51 / 51 | 4045 / 45 | 26 / 26 |

What moves against main, by sweep, both encodings: corpus 0 of 11,826 compiled artifacts; generated pool 292 of 2,252. All 292 have one shape: the clamp's two lines become the one-line verdict, 35 bytes smaller. No stamp, interface or scaffolding byte moves, so no abi number. (Against 06ed50da2 the same 292 move, by that line and the part's `END_WINDOW` stamp.)

## Decisions

- **One place decides.** The row says that the window is used; `pcrec_emit_end_window_clamp` says how, from the emission request. The decline is gone, not kept beside the verdict.
- **Four forms**, by what the artifact shows: `floor-only` (no search part), `seeded` (the attempt's start state chosen by the byte before), `next-byte` (its accept read by the next byte), `groups` (more than the whole-match span). Counts 12, 168, 170, 6; floors 12, 160, 160, 6. The hand list alone makes `floor-only` and `groups`, so those floors are exact.
- **S5290 re-aimed**: it now turns the verdict back into the move. Its reach witness reads the part's stamp (`RX__F_END_WINDOW "3"`), which shows the window is admitted on the part, not only that the pattern is a split.
- **GENCFLAGS is read for a sanitizer only.** Elsewhere the batches stay at -O0, for the build time.
- **Spec**: `tuning.md` [2.26¶4b] restated, one clause in `match_api.md` [6.3.7¶3].
- **The unlock has a catch**, written in K243's entry: under utf8 the width counts characters, so a verdict there needs a bound in bytes.

## Checks run

This worktree, before the last merge of main unless said.

- The critic's pools on this compiler: `mem` 1,728 artifacts, 576 splits, 675,722 cells, 0 wrong; `dead` 432 artifacts, 282 splits, 171,726 cells, 0 wrong.
- The new check: 2,252 generated artifacts, 902,638 cells, 0 wrong; one corpus pattern in ten, 1,156 artifacts, 267,597 cells, 0 wrong. The whole corpus was NOT run again: its emitted text is the same as main's.
- The generated splits under asan with leak checking, and under ubsan: 0 failures, 0 reports, about 3 minutes each at 1 job.
- Search answers: `check_split_diff.py` over the 292 moved artifacts, 2,927,196 cells against the unsplit form and libpcre2, 0 failures.
- `S5290`, `S5291`, `S5292`, `S5293`, through their runner: each DETECTED, reach 1 of 1, the clean tree green.
- `make` sections, all exit 0: test-anchored-match, test-compound, test-codegen, test-cand-oracle, test-registry, test-rxtsource.
- `make strict`, the four doc lints, `cloud_population.sh`, `m6read_check_sab_anchors.py`, `check_sab_reach_arms.py --selftest`, `summary_lint.py --drift`: clean.
- NOT run here: the whole `make test`, the whole sanitizer runs, other sabotage rows.

## State at handoff

Rulings file: header only, no entry applied. Main merged at c51494d5c or later (documents and scripts only, no compiler source); after it the build, `make strict`, the doc lints, the population checks and the new check ran again.

Cloud runs dispatched for main at the branch head, verdicts not awaited: `cloud/main/test/compmatchfix`, `cloud/main/asan/compmatchfix`, `cloud/main/ubsan/compmatchfix`, `cloud/main/mechrows/compmatchfix.rows.S5290_S5291_S5292_S5293`.

Nothing is open. Lane compmatch's own cloud runs (`cloud/main/*/compmatch`) tested the replaced form and do not count for this commit.
