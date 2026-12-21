# Verification (coordinator, inline): looklocate2 r271

Every finding was a quote claim or a short probe, so no verifier agent ran.

| finding | verdict | what was run or read |
|---|---|---|
| RULING-1 | HOLDS | own driver (`.coord/grow.sh`), T, `(?<=ab)ab[a-z]*q`, `-e utf8`, 256 KiB / 512 KiB / 1 MiB: no table 9.7 / 19.2 / 38.3 M; 30% table 658 / 2,604 / 10,361 M; with `-fno-req-handoff` 8.2 / 16.2 / 32.3 M. Emitted `memchr` bytes: 98 without, 98 + 113 with |
| RULING-1, the cure | HOLDS | lane/k192fix at 0937b0082 (unlanded), same case with the table: 13.0 / 25.9 / 51.6 M, linear. So the fix is an ORDER in the note, not a design change |
| RULING-1, reach | counted | corpus patterns whose text has K192's shape: T 4 byte, 3 utf8, 4 utf8 + table; wide 8, 3, 8 |
| RULING-2 | HOLDS | D186 item 2 read. `(?<=qz)e` on `z`-dense text, one 1 MiB search: 8.6 M to 48.4 M, fill included |
| RULING-3 | HOLDS | wide build, `(?<=qz)ef\d`: first `memchr` 122 by default and under `-fno-req-handoff`, `--memfn=no-pres-ctx`; 113 under `-fno-req-run`; today's 102 is not reachable |
| RULING-4 | HOLDS | the plan row's `utf8-weighting` and `utf8-table-form` entries read |
| FIRSTUNIT-1 | HOLDS by reading | `rb_top_landmark_free` tests `c->lo < c->hi`, the candidate's extent. The 3-pattern count was not re-run |
| FIRSTUNIT-2 | HOLDS | `pf_emit_handoff` tests `pcrec_bound_negative(kb) && !pcrec_dfa_primed(f->d)` by hand |
| FIRSTUNIT-3 | HOLDS | `rb_top_back_displaces`' body reads `w->fwd_reentry`; AHEAD's cell calls `rb_top_landmark_free` |
| FIRSTUNIT-4 | HOLDS | facts_dump.c prints epoch (cell 3) and owner (cell 8); facts.c writes `why` dead and `.arms` with the run |
| FIRSTUNIT-5 | HOLDS | each part goes through its own `pcrec_compile_driver` call; `.facts` there is the parts' report, not the facts record. `anchor_map.py` prints S3382 |
| FIRSTUNIT's identity prototype | HOLDS | patch read; re-run on T: 1,008 generated shapes + 52 corpus patterns (byte, utf8, forced VM) and 1,259 corpus patterns with a lookaround (byte, utf8, `--engine=vm -fprefilter`): 0 differences in C and `--emit-facts`, the early-ask error never fired. The full sweep was not repeated |
| COORD-1 | HOLDS | `.coord/lost.py`: of the 11 patterns, 8 byte / 4 utf8 / 8 utf8 + table re-enter today |
| the note's printed commands | reproduce | all counts of the site map, 74 lines in 13 files, 9 to 11 on unit 4's branch |
| the census | reproduces | compiled, changed, re-entering, re-entered before, 0 lost, 11 without the landmark, on T in three settings. First-byte movers 40 / 15 / 37 by my parse against 39 / 14 / 36: not pursued |

VERIFY COMPLETE
