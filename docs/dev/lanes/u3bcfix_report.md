# u3bcfix report — review r204 fixes on lane/u3bc (U3 step 3d-C)

## Summary
Every FIX-NOW of review r204's manager rulings is applied on lane/u3bc (base tip bb5eae516), 8 commits, each
check fix shown RED on its defect. Two K entries filed (K183, K184) and the STRUCTURE-6 plan row carried.
abi stays 115: the one scaffold-byte move beyond the lane's own twin lines is none (the forward-rung `_in`
prototype's `static` is a twin line of the lane's own, same abi 115; `--twin-normalize` sweep reads 0 movers).
The queued 200-main-u3bc-test and 300-main-u3bc-mech read `TREE=.../worktrees/u3bc` at run time and pin no
sha (checked in worktrees/.boxqueue/pending/): no re-queue needed. Not touched: the design file
(checkers_rev12.2.md, not in this tree; its EMITTED-1 sentence is owed to its owner, the card header and
tests/codegen/NOTES.md carry it), docs/dev/lanes/u3bcfix_rulings.md (empty throughout).

## Fixes
| item | commit | what |
|---|---|---|
| CHECK-1 | 413d9cf2e | S183 SAB_AFTER arms swapped back: the plant now drops `_search_in`'s NULL line (the S-FB5 line), keeps the match pair's. Matrix: DETECTED, corpus 4fail/12pass, framebuf 9fail/6pass, codegen 2fail/361pass (the codegen arm now fires on the S-FB5 text check itself) |
| CHECK-7 | 8d61f4914 | S-FB5 negative grep reads `rx__?search_in\(`; shown by hand: old pattern blind to `return rx__search_in(..., NULL);`, new catches it (and the exported spelling) |
| CHECK-2 | 2eb45815d | card_plt_self: a cell pcrec compiled and the C compiler refused (`build-failed`) FAILS and is named by id; timeouts tallied apart; new `product` witness (`--harness=product`, `a(b\|c)+d`, twin rx__search). RED: a CC wrapper refusing sources that define `rx__match_caps_in` -> `build-failed=4`, 4 named FAILs, card FAIL (before: floor-only, would PASS). Clean `--every 60`: PASS (ok=456 refused=20, 0 build-failed). EMITTED-1: header sentence on `--emit-main` outside the population |
| CHECK-3 | 21fe2faa3 | run_residual_twins `misses` keys on PLT32 to ANY symbol the object defines (T), no pairing with a surviving local twin. RED by hand: `(a)\|b*` --engine=vm with line 420 `rx__match_caps(` respelled `rx_match_caps(`: no local twin symbol, new reading prints `MISS rx_match_caps` (old reading: nothing). S1304 now DETECTED twins:3fail/6pass and S4453 twins:4fail/5pass by the reading; script 9/9 green |
| CHECK-6 | 28c9ed59d | emit_sweep row 1 deletes a forwarder only when its call arguments are its parameter names in order. RED: `return rx__match_caps(ctx, 0);` stays text (was normalized to TWIN); the real forwarders (incl. `capture_spans` function-pointer and vars params) still normalize to empty |
| CONTRACT-1 | bbb67affd | the false clause withdrawn from match_api.md section 1 (text back to base's); no new contract sentence. K183 filed |
| LANDING-2 | bbb67affd | the static-arm instruction record (r204's table, `rx_search: endbr64; jmp rx__search`) in tests/codegen/NOTES.md beside the card |
| EMITTED-2 (b) | 8d61f4914 | NEXT_N dropped from ENTRY_TWINNABLE_MASK with its reason (head literal `<p>_next_n`, no forwarder signature; a row that gets an edge into it routes the head through the accessor first). `rx_next_n` exports unchanged |
| STRUCTURE-1/2/5 | 8d61f4914 | `pcrec_entry_exported_name` (the exported-spelling member of the accessor family; the 4 hand-written `"%s_%s"` sites use it) and `pcrec_entry_forwarded` (exported AND twinned; 3 sites). Dead params dropped: `pcrec_emit_compound_match`'s `fn`, `emit_anchored_match_def`'s `matchfn`, `pcrec_emit_dfa_anchored_match`'s `g`, `fwd_own`'s `in_storage` and its discarded `"%s_in"` strings. CARRIED, not done: `emit_search_head`'s `fn` (plumbed through ~9 DFA emitters and `pcrec_emit_search_head`) and the ENTRY_DECL `twin` flag, which is a POSITION parameter (static half or exported half of one entry), not derivable from the entry; both kept as-is, reported not hidden |
| STRUCTURE-3 | 8d61f4914 | `pcrec_entry_twinned` checks a residual against the backend's table: a residual that is `inline_def` fails with an internal error instead of an undefined `<p>__<name>` (assert, not derivation). Not shown RED by a planted backend (no backend row can be edited without moving src/enc); the branch is straight-line and builds clean |
| D6 `_in` prototype `static` | 8d61f4914 | the forward-rung `_in` prototype is written by `pcrec_entry_def_storage` (so an exported twin's prototype is `static`); `-Werror` build of VM artifacts clean |
| (own) S1074 | 46fb54ecc | the signature drop moved S1074's anchor; re-anchored (m6read anchors: 0 stale) |

## K entries
- K183: prefix `P` and `P_` in one translation unit collide on the twin spelling `<P>__<name>`. Repro run on main 487f4903b (2 names: `x__next_pos`, `x__valid_upto`) and on this branch (6 names); class, house rule (match_api.md s1 p6; cli.md reservation row), 11 sibling spelling sites in 6 emitters; fix shape not built.
- K184: every request keeping `next`/`next_n` (or exporting `next_n` alone) refused with `internal error: SIMD bracket: a scaffold bracket opened mid-line`, both trees (repro through tests/compound/compound_drive.c with two extra request rows, since no CLI carrier); cause `ENTRY_DECL` writing `static ` then `pcrec_emit_next_decl` opening its own bracket (sb.c:273); sibling count 1 opener, 2 callers.
Both inserted ahead of K181 in docs/dev/known_issues.md; main also inserted K182 at the same spot, so the landing merge conflicts there (keep all). Plan row `[ENTRY-INTERNAL-NAME]` (not-started, trigger = the review's) before `## Boonies`; `make -s test-plan-lint` PASS.

## Validation
- `make strict`: clean (after the unused-param drop). Build -j8 clean.
- `make test-codegen` (run 1, before S1074's re-anchor): exactly one failure, `[SABANCHOR]`, the S1074 anchor; fixed in 46fb54ecc, `python3 -I scripts/m6read_check_sab_anchors.py` now 0 stale (1694 rows). The codegen re-run is OWED to the queued make test.
- `tests/mech/run_sabotage_matrix.sh S183 S1304 S4453`: 3 rows, 0 unexpected, 0 undetected (numbers above).
- card_plt_self: `--witnesses-only` 8/8 PASS; `--every 60` PASS; RED plant above.
- run_residual_twins.sh: 9/9.
- identity sweep `emit_sweep.py --ref 83a7ffa70 --twin-normalize --every 6` (SAMPLED, 231 s): rc 0, 0 movers, TWINS 7294 (c streams) and 90 (composition). The full (non-sampled) sweep is OWED.
- not run: the full test-codegen after S1074, `make test` and mech (queued), the compound/findall/registry suites.

## STATE AT HANDOFF
- Branch lane/u3bc tip = this report's commit (the last u3bcfix commit before it is 46fb54ecc). Rulings file: empty, last entry applied: none.
- Owed keys: main-u3bc-test; main-u3bc-mech (queue keys 200-main-u3bc-test; 300-main-u3bc-mech).
- OWED: queued `200-main-u3bc-test`, `300-main-u3bc-mech` (not-before 2026-12-10T01:00; they test this tip, no sha pinned); full emit_sweep vs 83a7ffa70 (after 01:00 or before 19:55).
- Landing steps stay the landing lane's: CHECK-5 (`make cloud-reweight KIND=mech` on the MERGED tree), LANDING-3 (FILEPIN to the landing merge, both comment chains), and merge conflicts in known_issues.md and plan.md (add-add at the insert points).
- Clock note: no box work after 19:55.
