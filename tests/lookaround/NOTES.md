# tests/lookaround — notes (moved detail; not auto-injected)

## product_resolve.rxt: run_product_emit.sh's RESOLVE section

Moved verbatim from CLAUDE.md (lane u3ba, 2026-12-09, size limit): run_product_emit.sh's RESOLVE section (lane u2e2b4fix, r173) adds cells under ASan+UBSan that the answers cannot be: the dead-twin stop (S4170), the switch's floor move to 0 (text pin; the resolve floor was deleted by lane u2e2b5, S4171 retired), the twin table's INDEXED layout under `--harness=no-premul-table` (S4172).

## product_edge.rxt: the RESOLVE driver's plants

Moved verbatim from CLAUDE.md (lane u3ba, 2026-12-09, size limit): run_product_emit.sh's RESOLVE driver copies the subject into an exact-size heap block (S4230: the one-byte under-read; S4231 the edge table's indexed layout; S4232 the edge record's view state).


## product_edge.rxt block notes (moved from CLAUDE.md, lane u3bbfix 2026-12-10)

Two blocks (`[ab]+(?<=ab)$`, `[ab]+(?<!ab)$`) need nothing of (d), and the `\B` by-class block is the one that reaches the by-class RESOLVE-to-edge leg (r174 CHECKS-5).

## Moved from CLAUDE.md (debulk, 2026-12-11)

Moved verbatim from CLAUDE.md; the guide keeps a one-line pointer where a rule still binds edits.

- **run_product_emit.sh** — U2e-2 gate item 3a (`make test-lookaround`; mech arm `prodemit`): each emitter commit's own `.rxt` file under `--engine=dfa` with build/pcrec-harness at the default (the product row; no lever since U3 step 4c), every block's artifact read for the commit's table (REACH), `_match` cells (no `.rxt` line reaches `_match`), libpcre2 ANCHORED-verified, a per-ROLE reach (each machine role's priming table, the retry's included), and FINDALL lists (`_next` from 0 where a match is empty, which `mg` cannot carry), K176's DEADSTART cells (since (c) the test is carried and NEVER taken: a marked copy must not print; `_search` answers libpcre2's under ASan+UBSan), and its DEADCOST rows (default lookahead artifacts whose forward accept reaches no dead reverse cell carry no dead-entry test), the DECLINE cells (read from `decline_rows[]`'s witness column via decline_witnesses.py; reader plants S4253, S4255-S4258, GENERATED row plants via `--plants`) the STATE COUNT rows and the CHKBUILDS rows (U3 step 1 R1: checker builds per NFA == hosted nodes; S4414). Since (f) (lane u2e2b6) it ran under `--harness=product` alone, and since U3 step 4c under no lever (the product is the default).

- **product_edge.rxt** / **product_edge.gen.py** — U2e-2 (d) EDGE-EMIT's own file (10 blocks, 138 cases, libpcre2 10.46-generated): reverse-pass lookbehind products whose walk TERMINATES at subject position 0 with a negative lookbehind pending (the EDGE accept, `rx_reverse_is_accepting_at_edge`), from 0 and from inside the window (the twin walks to 0); END view, by-class tail, an edge distance above 255, an edge-only distance, match-end lookbehinds. Same two runs; REACH reads the edge table. Plants S4190-S4192, S4194 (S4193 reds on product_resolve.rxt's END-view cells). Block notes and RESOLVE-driver plants: NOTES.md.

- **product_never.rxt** / **product_never.gen.py** — K178 (lane k178fix): five lookbehind products that never match, each accept reachable only from an INFEASIBLE start-index cell (`(?<=ab)(?<!b)c`); libpcre2 10.46-generated. Same two runs as product_prime; its FILES row reads `RX_DFA_SCAN "empty"` (the never-match proof's run walk; S4400/S4401).

- **product_walk.rxt** / **product_walk.gen.py** — U3 step 3d-A THE ONE PRIMING WALK (lane u3ba; 8 blocks, 59 cases, libpcre2 10.46-generated): witnesses of the walk's shapes `prime=sync|fold|walk`, both directions (plants S4463-S4466, S4031, S4091, S4092's second witness). Same two runs as product_prime; REACH reads the `_prime_<side>(subject, ...)` call.

- **product_resolve.rxt** / **product_resolve.gen.py** — U2e-2 (b) RESOLVE's own file (libpcre2-generated): lookbehind products asked from a start INSIDE the window, so the reverse walk takes the phase switch at `search_from` (scalar, viewed and by-class tails). No cell needs (d) EDGE: the negative blocks start above their window. Same two runs as product_prime; REACH reads `rx_reverse_twin[`. Its RESOLVE-section cells: NOTES.md.

- **product_value.rxt** / **product_value.gen.py** — U2e-2 (c) THE ACCEPT VALUE's own file (10 blocks, 59 cases, libpcre2 10.46-generated): products whose accept ends the match `adist` bytes away (forward decode, the >255 `short` cell, the by-class wide table, ENG_ATTEMPT's per-view record, the landmark verify, the reverse MIN rule). Every cell needs (c) and no later site: lookbehind blocks are asked from start 0 only (a later start is (b)'s RESOLVE). Same two runs as product_prime.

- **product_prime.rxt** / **product_prime.gen.py** — [CHECKERS] U2e-2 (a) PRIME's own file (9 blocks, 80 cases, libpcre2 10.46-generated through tests/lib/p2gen.py, `mg` lines included): lookbehinds hosted as checker products whose forward start is PRIMED, plus one primed REVERSE column and two row-stride blocks (r171 CHECKS-1). Runs by test-corpus (VM answers) and under the levers by run_product_emit.sh.

- **run_lookaround_diff.sh** — the behavioural instrument, `make test-lookaround`, eight sections; §5-§7 are [VLOOKBEHIND] stage 1's gates 1, 3 and 4 (`docs/design/vlookbehind.md` §6), §6 also stage 2's gate 3, and §8 stage 2's gates 1, 8 and 10 (a) (§6.2.6). `LOOK_FLAGS` (U2e) appends flags to its compiles; §4 pins the product's emitter-site counts by default since U3 step 4 (`--harness=product` reached that route until 4c), off under `LOOK_FLAGS=-fno-long-lookaround-dfa`.

- **lookbehind_group_alt.rxt** — K123 (lane langfix2): a lookbehind alternative that is a non-capturing or scoped GROUP of alternatives. Same-length groups compile (first branch, later branch, `(?i:`, `(*plb:`, negative, captures, nesting); different-length ones were §7.4's capability `perr` until [VLOOKBEHIND] stage 1 and answer since (never the old internal error). libpcre2 10.46-generated, no python arm; spec `lookbehind_group_alt.gen.py` beside it (tests/lib/p2gen.py).

- `d27/` — the [M6.6.3] BLINDED corpus (D27): 7 .rxt files (457 blocks, 1,819 harness cases after acceptance triage) written from the design extract and the oracles only, ... Since [VLOOKBEHIND] stage 2 it also holds the stage-2 blinded cells `vlb2_*` (lane vlbd27; README.md).

- **run_decline_pins.py** — [CHECKERS] U3 step 3's binding pins (D206; `make test-lookaround`, mech arm `declinepins`): 141 pin-arms (auto / `--engine=dfa` / `-fprefilter`) at the design's per-arm site; declined artifacts equal to today's past `scripts/emit_sweep.py`'s `DECLINE_NORM`; eleven plant witnesses. Header has the checks.

## Moved from CLAUDE.md (D209, 2026-12-11)

The whole former directory guide, verbatim (the guide is now purpose + one line per file; file-specific rules below stay in their entries).

# tests/lookaround — module `lookaround` ([M6.6.2])

`(?=X)` `(?!X)` `(?<=X)` `(?<!X)` and the two non-atomic spellings `(?*X)`
`(?<*X)`. Design: `docs/design/lookaround_design.md`, panel-approved at R33.

**ALL SIX CONSTRUCTS ARE BUILT AS OF WAVE D.** Wave B+C landed the lookahead
half and DECLINED the three `(?<` tails at `WANT_RESULT`, which is what kept
their registry rows `unbuilt`; wave D landed the back-step seam entry, deleted
the decline, and added the five lookbehind files (`lookbehind.rxt`,
`lookbehind_widths.rxt`, `startpos.rxt`, `nonatomic_behind.rxt`,
`workbudget.rxt`). Wave E adds `prefilter.rxt`, wave F `alpha_spellings.rxt`.
`gated.rxt` carried the split's own three enabled-but-unbuilt cells and wave D
RETIRED them — they would now be pinning a lie, and `lookbehind.rxt` asserting
the same three spellings compile and match is the control that says the count
going down is the module landing.

## Files

- **gen_corpus.py** — the generator, and it exists FOR THE `# pcre2-only` MARKING rather than for convenience.
- **lookahead.rxt** — `(?=` and `(?!`: bodies, contexts, degenerate forms.
- **captures.rxt** — the four polarity/outcome combinations with `g` lines: retention inside a positive assertion, the undo when a positive one fails, the discard inside a ...
- **quantified.rxt** — `(?=a)*` and family, including §2.6's five empty-iteration cells.
- **nonatomic_ahead.rxt** — `(?*` only, and `# pcre2-only` IN ITS ENTIRETY (python has no `(?*` at all, G5) — computed, not declared, ten blocks of ten.
- **lookbehind.rxt** — `(?<=` and `(?<!` with FIXED bodies and SAME-length alternatives, which is what keeps the file python-verifiable: python's rule is narrower than ...
- **lookbehind_widths.rxt** — DIFFERENT-length branches, `# pcre2-only` in its entirety (G1).
- **lookbehind_group_alt.rxt** — K123: a lookbehind alternative that is a GROUP of alternatives; libpcre2 10.46-generated (`lookbehind_group_alt.gen.py`). Full entry: NOTES.md.
- **startpos.rxt** — `ms`/`ns` cells over a lookbehind, and **the axis a startpos-blind corpus would miss entirely**.
- **nonatomic_behind.rxt** — `(?<*`, `# pcre2-only` (G5), carrying §3.6's measured witness `(?<*(a)|(ba))c\2` on "bacba" BY NAME **and its atomic control** ...
- **workbudget.rxt** — §3.7's long-subject LEADING multi-branch lookbehind (R33 C1-6), so the `n·Σk_i` charge shape is MEASURED rather than reasoned about.
- **lookbehind_variable.rxt** — [VLOOKBEHIND] stage 1: the BOUNDED variable-width bodies refused.rxt held until the stage built the loop, now libpcre2-answered (`# pcre2-only`, python refuses them all).
- **lookbehind_variable_witness.rxt** — the sabotage witnesses W1-W16 (vlookbehind.md §7), libpcre2-generated from `lookbehind_variable_witness.gen.py` (tests/lib/p2gen.py); each S19xx row names its block.
- **refused.rxt** — the `perr` cells: §2.5's UNBOUNDED width family (pcrec AGREES with PCRE2's err 125), §2.7's `\K` refusal, the unterminated forms ...
- **gated.rxt** — the module gate and D65's `built` column, cell by cell: the closed gate, the wrong module, the three lookbehind rows' enabled-but-unbuilt refusal (the ...
- **alpha_spellings.rxt** — ALL TWELVE `(*` alpha spellings ([M6.6.2] wave F; design §2.1, §10.2), 26 blocks / 55 cells / 1 `perr`, and `# pcre2-only` in its ENTIRETY — ...
- **prefilter.rxt** — §10.1(1)'s qualifying shapes, and the ONE file in this directory whose cells were chosen by MEASURING A COMPILER rather than by reading the design.
- **run_lookaround_diff.sh** — the behavioural instrument, `make test-lookaround`, eight sections; `LOOK_FLAGS` appends flags to its compiles. Full entry: NOTES.md.
- **vlb_cells.py** / **vlb_one.sh** — §5's cell set (bounded variable lookbehind, four oracle modes, counted per mode) and its per-pattern compare against libpcre2.
- **vlb_accept.py** — §6: the accept set inside libpcre2's, and the `width LO..HI` judgment against libpcre2 at `max_varlookbehind = 0`.
- **vlb2_cells.py** — §8 (a): [VLOOKBEHIND] stage 2's cell set (backreferences in a lookbehind: position x class, spellings/case/polarity rotated; three modes, population pinned), compared through `vlb_one.sh`.
- `d27/` — the [M6.6.3] BLINDED corpus (D27), plus stage-2 `vlb2_*` cells (README.md). Full entry: NOTES.md.
- `d27_l1/` — span_arms L1's D27 BLINDED witnesses (lane l1d27, 88; answers ride test-corpus) and their listing check in `make test-lookaround`.
- `d27_l3/` — span_arms L3's D27 BLINDED witnesses (lane l3d27, 136; answers ride test-corpus) and their listing check (`d27_l1/check_listing.py` on this dir) in `make test-lookaround`.
- `d27_restart/` — scan-restart D27 blinded corpus (305 cases; its deny arm `run_lever.sh` here, review r232 F1).
- `d27_l2/` — span_arms L2's D27 BLINDED promise cells (lane l2d27, 536: listing + answers vs python `re`) and their own checker `l2_check.py`, run by `make test-lookaround`; own CLAUDE.md.
- **product_prime.rxt** / **product_prime.gen.py** — U2e-2 (a) PRIME's own file (libpcre2-generated); runs by test-corpus and by run_product_emit.sh (`--engine=dfa`). Full entry: NOTES.md.
- **product_value.rxt** / **product_value.gen.py** — U2e-2 (c) THE ACCEPT VALUE's own file (libpcre2-generated). Full entry: NOTES.md.
- **product_resolve.rxt** / **product_resolve.gen.py** — U2e-2 (b) RESOLVE's own file (libpcre2-generated). Full entry: NOTES.md.
- **product_walk.rxt** / **product_walk.gen.py** — U3 3d-A THE ONE PRIMING WALK (lane u3ba). Full entry: NOTES.md.
- **product_reseed.rxt** / **.gen.py** — U3 3d-B THE PRIMED RESEED (lane u3bb; libpcre2-generated): restarts on primed `s0-fresh` machines; plants S4483-S4488 (header). Same two runs; REACH reads the primed reseed text (K186's cousins: `DECLINED`).
- **lever_ierr_census.py** / **lever_ierr_cousins.txt** — K186's opt-in lever internal-error census (queue job; header).
- **product_never.rxt** / **product_never.gen.py** — K178: lookbehind products that never match (S4400/S4401). Full entry: NOTES.md.
- **product_edge.rxt** / **product_edge.gen.py** — U2e-2 (d) EDGE-EMIT's own file (libpcre2-generated); plants S4190-S4192, S4194. Full entry: NOTES.md.
- **run_product_emit.sh** — U2e-2 gate item 3a (`make test-lookaround`; mech arm `prodemit`): each emitter commit's own `.rxt` under `--engine=dfa` with build/pcrec-harness at the default (no lever since U3 step 4c); REACH, `_match`, role-reach, FINDALL, DEADSTART/DEADCOST, DECLINE, STATE COUNT and CHKBUILDS rows. Full entry: NOTES.md "Moved from CLAUDE.md".
- **run_decline_pins.py** — [CHECKERS] U3 step 3's binding pins (D206; `make test-lookaround`, mech arm `declinepins`). Full entry: NOTES.md.
- **run_decline_pins.sh** — [TT-9] san shim for the pins (r197 F12).
- **card_decline_cost.sh** — U3 step 3's opt-in COMPILE-PIN card (not `make test`): declined vs today's `instructions:u` per pin, bounds in its header.
- **decline_witnesses.py** — U3 step 1 ONE-DECLINE-TABLE: the one reader of src/ir/dfa.c `decline_rows[]`'s `witness` column (cells or the `cost` kind), for run_product_emit.sh.
- **product_state_count.tsv** — U2e-2 gate item 4: the census's 51 single-occurrence lookbehind rows (`docs/dev/lookaround_census/eng_look_growth_61cbc894.tsv`), each with its `n_after` ceiling, its exact lever-on minimized search count (two-sided pin) and its pattern; read by run_product_emit.sh.
- `run_expansion_diff.sh`, `expand_corpus.py` — section "`run_expansion_diff.sh` + `expand_corpus.py` — THE SUBSTITUTION DRIVER (wave E2)" (history file)

## What this directory does NOT hold

- **The proof that the ceiling is DROPPED in the artifact.** `prefilter.rxt`
  asserts the ANSWERS; that the stamp, the `--emit-ir` description and the two
  lines that BUILD the ceiling all agree is `[M6.6-LOOKAROUND rule 1]` in
  `tests/codegen/run_codegen_tests.sh`, which is the same function
  `[M6.4-ATOMIC rule 1]` calls. R31 E3's finding is why both exist: a check on
  the stamp alone is GREEN on a half-done edit that leaves the ceiling live.
- **The byte-identity gate** is `tests/codegen/run_lookaround_identity.sh`,
  opt-in as `make test-lookaround-identity`, on the ruling
  `test-atomic-identity` and `test-backrefs-identity` have.
- **The `\K`-refusal's module attribution** and the six rows' closed-gate
  diagnostics live in `tests/reject/`: a `perr` block asserts only THAT a
  pattern is rejected, never WHY, and for a module boundary the why is the
  point.
- **`(?=(?i))*`** — accepted since K124 (lane langfix2); its cell lives with
  the other group spellings in `tests/modifiers/optrun_group.rxt`, the one
  home of that question.

History (long narrative moved verbatim, not auto-injected): `docs/dev/history/claude_md/tests__lookaround.md`.

See also NOTES.md in this directory (moved detail).
