# tests/lookaround — notes (moved detail; not auto-injected)

## product_resolve.rxt: run_product_emit.sh's RESOLVE section

Moved verbatim from CLAUDE.md (lane u3ba, 2026-12-09, size limit): run_product_emit.sh's RESOLVE section (lane u2e2b4fix, r173) adds cells under ASan+UBSan that the answers cannot be: the dead-twin stop (S4170), the switch's floor move to 0 (text pin; the resolve floor was deleted by lane u2e2b5, S4171 retired), the twin table's INDEXED layout under `-fno-premul-table` (S4172).

## product_edge.rxt: the RESOLVE driver's plants

Moved verbatim from CLAUDE.md (lane u3ba, 2026-12-09, size limit): run_product_emit.sh's RESOLVE driver copies the subject into an exact-size heap block (S4230: the one-byte under-read; S4231 the edge table's indexed layout; S4232 the edge record's view state).


## product_edge.rxt block notes (moved from CLAUDE.md, lane u3bbfix 2026-12-10)

Two blocks (`[ab]+(?<=ab)$`, `[ab]+(?<!ab)$`) need nothing of (d), and the `\B` by-class block is the one that reaches the by-class RESOLVE-to-edge leg (r174 CHECKS-5).

## Moved from CLAUDE.md (debulk, 2026-12-11)

Moved verbatim from CLAUDE.md; the guide keeps a one-line pointer where a rule still binds edits.

- **run_product_emit.sh** — U2e-2 gate item 3a (`make test-lookaround`; mech arm `prodemit`): each emitter commit's own `.rxt` file under `--harness=product --engine=dfa` with build/pcrec-harness, every block's artifact read for the commit's table (REACH), `_match` cells (no `.rxt` line reaches `_match`), libpcre2 ANCHORED-verified, a per-ROLE reach (each machine role's priming table, the retry's included), and FINDALL lists (`_next` from 0 where a match is empty, which `mg` cannot carry), K176's DEADSTART cells (since (c) the test is carried and NEVER taken: a marked copy must not print; `_search` answers libpcre2's under ASan+UBSan), and its DEADCOST rows (default lookahead artifacts whose forward accept reaches no dead reverse cell carry no dead-entry test), the DECLINE cells (read from `decline_rows[]`'s witness column via decline_witnesses.py; reader plants S4253, S4255-S4258, GENERATED row plants via `--plants`) the STATE COUNT rows and the CHKBUILDS rows (U3 step 1 R1: checker builds per NFA == hosted nodes; S4414). Since (f) (lane u2e2b6) it runs under `--harness=product` alone.

- **product_edge.rxt** / **product_edge.gen.py** — U2e-2 (d) EDGE-EMIT's own file (10 blocks, 138 cases, libpcre2 10.46-generated): reverse-pass lookbehind products whose walk TERMINATES at subject position 0 with a negative lookbehind pending (the EDGE accept, `rx_reverse_is_accepting_at_edge`), from 0 and from inside the window (the twin walks to 0); END view, by-class tail, an edge distance above 255, an edge-only distance, match-end lookbehinds. Same two runs; REACH reads the edge table. Plants S4190-S4192, S4194 (S4193 reds on product_resolve.rxt's END-view cells). Block notes and RESOLVE-driver plants: NOTES.md.

- **product_never.rxt** / **product_never.gen.py** — K178 (lane k178fix): five lookbehind products that never match, each accept reachable only from an INFEASIBLE start-index cell (`(?<=ab)(?<!b)c`); libpcre2 10.46-generated. Same two runs as product_prime; its FILES row reads `RX_DFA_SCAN "empty"` (the never-match proof's run walk; S4400/S4401).

- **product_walk.rxt** / **product_walk.gen.py** — U3 step 3d-A THE ONE PRIMING WALK (lane u3ba; 8 blocks, 59 cases, libpcre2 10.46-generated): witnesses of the walk's shapes `prime=sync|fold|walk`, both directions (plants S4463-S4466, S4031, S4091, S4092's second witness). Same two runs as product_prime; REACH reads the `_prime_<side>(subject, ...)` call.

- **product_resolve.rxt** / **product_resolve.gen.py** — U2e-2 (b) RESOLVE's own file (libpcre2-generated): lookbehind products asked from a start INSIDE the window, so the reverse walk takes the phase switch at `search_from` (scalar, viewed and by-class tails). No cell needs (d) EDGE: the negative blocks start above their window. Same two runs as product_prime; REACH reads `rx_reverse_twin[`. Its RESOLVE-section cells: NOTES.md.

- **product_value.rxt** / **product_value.gen.py** — U2e-2 (c) THE ACCEPT VALUE's own file (10 blocks, 59 cases, libpcre2 10.46-generated): products whose accept ends the match `adist` bytes away (forward decode, the >255 `short` cell, the by-class wide table, ENG_ATTEMPT's per-view record, the landmark verify, the reverse MIN rule). Every cell needs (c) and no later site: lookbehind blocks are asked from start 0 only (a later start is (b)'s RESOLVE). Same two runs as product_prime.

- **product_prime.rxt** / **product_prime.gen.py** — [CHECKERS] U2e-2 (a) PRIME's own file (9 blocks, 80 cases, libpcre2 10.46-generated through tests/lib/p2gen.py, `mg` lines included): lookbehinds hosted as checker products whose forward start is PRIMED, plus one primed REVERSE column and two row-stride blocks (r171 CHECKS-1). Runs by test-corpus (VM answers) and under the levers by run_product_emit.sh.

- **run_lookaround_diff.sh** — the behavioural instrument, `make test-lookaround`, eight sections; §5-§7 are [VLOOKBEHIND] stage 1's gates 1, 3 and 4 (`docs/design/vlookbehind.md` §6), §6 also stage 2's gate 3, and §8 stage 2's gates 1, 8 and 10 (a) (§6.2.6). `LOOK_FLAGS` (U2e) appends flags to its compiles (`--harness=product` with `PCREC=build/pcrec-harness`).

- **lookbehind_group_alt.rxt** — K123 (lane langfix2): a lookbehind alternative that is a non-capturing or scoped GROUP of alternatives. Same-length groups compile (first branch, later branch, `(?i:`, `(*plb:`, negative, captures, nesting); different-length ones were §7.4's capability `perr` until [VLOOKBEHIND] stage 1 and answer since (never the old internal error). libpcre2 10.46-generated, no python arm; spec `lookbehind_group_alt.gen.py` beside it (tests/lib/p2gen.py).

- `d27/` — the [M6.6.3] BLINDED corpus (D27): 7 .rxt files (457 blocks, 1,819 harness cases after acceptance triage) written from the design extract and the oracles only, ... Since [VLOOKBEHIND] stage 2 it also holds the stage-2 blinded cells `vlb2_*` (lane vlbd27; README.md).

- **run_decline_pins.py** — [CHECKERS] U3 step 3's binding pins (D206; `make test-lookaround`, mech arm `declinepins`): 141 pin-arms (auto / `--engine=dfa` / `-fprefilter`) at the design's per-arm site; declined artifacts equal to today's past `scripts/emit_sweep.py`'s `DECLINE_NORM`; eleven plant witnesses. Header has the checks.
