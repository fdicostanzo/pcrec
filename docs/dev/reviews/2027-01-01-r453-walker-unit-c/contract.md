# contract

## Findings

### CONTRACT-1 (CONFIRMED, doc, effort S) — the new state legend is false for walker machines
`emit_attempt` now calls `emit_state_legend(cx, c, d, false)` (src/gen/emit_dfa.c:18182; BASE's walker comment had no state legend). The function (6197) walks from `d->s0` alone and marks ACCEPTING from `up[UPC_PLAIN].accept` alone.
`emit subj -fcomments '\Gab|^c'`: legend says `1  (no path through the transitions above; a position view can still select it)` while the code below does `if (at == 0) goto s0; goto s1;` — state 1 is the start at `search_from`, no position view.
`emit subj -fcomments '(?m)^[^,]*$'`: labels s1, s3 only; legend lists 0,1,2,3 ("only the states an attempt can reach are written" stands right above), calls state 3 (the start after a newline, `goto s3`) "no path", and marks NO state ACCEPTING although s1 does `if (at == end) { last = at; ...`.
Fix: for the walker seed the BFS with s1u[]/s1g[] too, list only written states, count end views as accepting; or drop the call.

### CONTRACT-5 (CONFIRMED, doc, S) — abi_changelog 124 entry: three claims the compiler contradicts
docs/dev/history/abi_changelog.md, new 124 bullet. (a) "Its class table ... [is] gone": a `switch` state reads `rx__walk_class[256]` (`\Gab|^c`). (b) "No stamp's value moves": `(?:^|x)[ab]*a[ab]{12}c` moves `RX_ENGINE_WHY` from "...cap: 1372319 bytes" to "1420106 bytes" (also `(?:^|x)\p{Lu}{1,34}\p{N}*,` in R/logs/sweep.-eutf8.txt). (c) "one label a state": see CONTRACT-3. Also "Every other artifact moves in the abi digits only" reads against "`_DFA_SCAN "attempt"`", but `^a|b$` (`DFA_SCAN "compound"`) moves too, 53 corpus patterns: the walker is also a compound part (same scope gap in tuning §2.66¶1).
Fix: "a class table only where a switch reads one"; "no stamp's value moves except the byte counts inside ENGINE_WHY"; "also as a part of a compound".

### CONTRACT-6 (CONFIRMED, maintenance/design, S) — register row 61 says the opposite of the design
docs/dev/guide/architecture.md row 61: "Not one of them: ... `<p>__groups` ..., and the walk of the `^` and `\G` search (`emit_attempt`)". docs/design/dfa_engine/one_writer_design.md §3: "**The loops are open text in each state.** D240 asks for a function for each planned search step ...; this is the noted deviation of the architecture register's row 61, now with two customers." The code emits open loops (`s0: while (at < end && ...) at++;`), so the design is right and the row's "Not one of them" hides a deviation (D240 add. 1). Row 61's "known:" list should name state_code.c's `write_loop`/stay rows. Row 52 (unchanged) also does not name its new reader `walk_stays` (emit_dfa.c).

### CONTRACT-7 (CONFIRMED, doc/design, S; manager to rule) — a listing column is removed against the spec's absolute rule
`--emit-facts` section `part-layout` loses `copyable` (row/layout/wrappers shift). docs/spec/table_contract.md §2¶4 "Columns are APPENDED ONLY: never inserted, renamed, removed or reordered" and lists `--emit-facts`; facts_listing.md §3¶1 "applies in full ... columns are append-only". The design (§9, "go; a listing's column is contract (D80)"), accepted by D255, ruled the removal, and abi_changelog 124 records it; but neither spec says there is an exception, so the contract now reads as broken. Fix: one sentence in facts_listing.md §4.4 or table_contract.md §2¶4 naming the pre-v1 removal (or keep the column, printing `yes`/`-`).

### CONTRACT-8 (CONFIRMED, nit) — stale sentences not changed
src/gen/NOTES.md:52 "`noinline` on the attempt route's label-table body" (no label table now; reason is the 0.43-cycle measure). tests/mech/sabotages/S1113:5,14 "P2's label-table bodies ... no longer builds" (gone, and the SAB_DESC with it). tests/startset/startset_checks.py:28 "the attempt engine's label tables". tests/codegen/run_gstart_identity.sh:7 "a `gseed[]` label table". src/ir/dfa.c:5091 "the emitter's `gseed[]` table".

### CONTRACT-2 (CONFIRMED, doc, S) — tuning.md §2.66¶2 says two false things
docs/spec/tuning.md §2.66¶2. (a) "Those that lead the state back to itself and before which no end of a match is due": `^a*` has an end due before every 'a' and its loop passes them (`while (at < end && subject[at] == 97) at++; last = at;`). walk_stays (src/gen/emit_dfa.c, `return w->loops && pcrec_dfa_stays(w->d, s, c) && !due;`) refuses only an end that DEPENDS on the byte (`split`). (b) "The last byte of the text is left to the steps where what stands at the text's end, or a newline there, decides an end." No byte is left for being last. What is left out is the VALUE '\n', wherever it stands, where the state has a last-newline view: `^[\s\S]*$` loops `while (at < end && !(subject[at] == 10)) at++;` and every other '\n' takes `at++; goto s1;`; `^a*$` passes its last 'a' in the loop.
Fix: "bytes that lead back and whose end, if any, does not depend on the byte; a '\n' is never passed by the loop where a final newline decides an end". The same wrong condition (a) is in `--list-axes` row walker-loops 1 (src/core/axes.def).

### CONTRACT-3 (CONFIRMED, doc, S) — "one label/place per state" is false where the `run` row fires on the walker
`emit subj '^(?s:.{5})x'` writes `s0: if (end - at < 5) goto done; at += 5; goto s5;` — states 1..4 have no label (same for `^[\s\S]{3}y`). False: tuning.md §2.66¶1 "one place in it per state of the machine"; match_api.md §6.3.4 DFA_SCAN "attempt" "(one place in the function a state)"; APPROACH.md engine table "one label per DFA state"; abi_changelog 124 "one label a state". Design §3 says no CORPUS walker takes `run`; patterns outside it do.
Fix: "at most one place a state".

### CONTRACT-4 (CONFIRMED, doc, S) — the rewritten emitted comment is contradicted by the code under it
emit_attempt's comment: "A state is a label and a step a jump; only the states an attempt can reach are written." `^[^,]*,`: `s0: while (at < end && !(subject[at] == 44)) at++;` steps with no jump; `^(?s:.{5})x`: reachable states 1..4 are not written; `^[\s\S]*\z`: `at = end;`.
Fix: "A state written has a label; most steps are jumps, a run over bytes that stay is a loop."

Correction to CONTRACT-1 (left as written above): its "the new state legend" and "BASE's walker comment had no state legend" are WRONG. BASE prints the same "State legend" lines for `(?m)^[^,]*$` (checked: BASE artifact against SUBJECT). The legend's faults are pre-existing, not this change's; what this change adds is only the sentence in CONTRACT-4 above it.

## PROBED-AND-HELD

- Spec hunks against the built compilers: --list-axes (walker-loops 2 rows, part table without P2, part-inline-rank texts), --list-limits (GOTO row), --help (2 hunks), registry.md row names against the listing, --emit-facts part-layout header `encoding function class callers rank row layout wrappers` = facts_listing §4.4; abi 124 in match_api (3 places); match_api §6.3.4 DFA_TABLE "none" / scan-edge reason / 6.3.11; limits.md §3.3 and §8.1¶3; tuning §2.51-2.53 after P2 (ids P1, P3-P10 as listed). Except where a finding says so, held.
- tuning §2.66¶2-4 read against walk_stays/walk_state: the four conditions of design §2 are what the code does (split due, '\n' with an eol view, stay_writes); lever is x22 as stated. Only the prose is wrong (CONTRACT-2).
- Old words grep (computed goto, jump/label table, copyable, one label per state) over docs/spec, docs/summary, README, APPROACH, testing.md, lib, cli, src, tests: remaining hits are the VM, dated history, or CONTRACT-3/8. docs/guide does not exist in the subject tree.
- Emitted -fcomments artifacts read: `^[^,]*,`, `\Gab|^c`, `\Gab*`, `(?m)^[^,]*$`: K290 range guard present on the one-attempt rows; "fully ^-/\G-anchored" bounds match. About 30 single compiles.
- D255: 1-3 recorded as ruled, nothing of point 4 was built (no match-here as code, no combined pass). D252: no row or condition in walk_*/emit_attempt names a compiler; the gcc one-round comment is a reason, the choice is BOUND's row; the emitted `do {..} while (0)` is there for `\Gab*`.
- Goals: G1 not judged here (other lenses; sweep/answers already 0 differences). G2 holds (one writer, label_printers.tsv; I did not rerun its check). G3: engine_moves=0 in every sweep log read, though byte figures grow (ENGINE_WHY +3.5% on one pattern; lost range ruled). G4 is not judged (timing later). G5: records are `CodeState`/`CodeStart` numbers and sets, no walker-only C text crosses the seam; not stress-tested.

## End
CRITIC COMPLETE
