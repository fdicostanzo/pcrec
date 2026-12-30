# tests/memfn/ — notes (history moved out of CLAUDE.md)

## run_proof.sh / proof_check.c, after D172 S2 commit 6

Since D172 S2 commit 6 (lane wsc6) the prefix facts, context spans, `absent`/`consumable`, `read_floor` and `consumer` are gone from the site, and their refusals, generated context items and SATISFIES cells with them; family A gains the window site's renderer-interface refusals (plant `S1419`); the oracle's floor is the FAILS cell below the subject; plants S1222/S1223/S1226 retired with their code, and S1255/S1256 were declared EQUIVALENT until D172 S3 retired RPT, kit_report_exact and mf_preview (lane s3): their plants, ZK6/ZK7, S1251-S1254, family D's preview checks and family C's preview renders went with them, and a REPORT site stated in terms is now REFUSED on every art (family A, C, D).

## targets

### The kit's CPU target table (lane k0, [XARCH-DEV] unit K0, R-36)
- **run_targets.sh**, **targets_check.c** — `make test-memfn-targets` (in TEST_SECTIONS; seconds; mech arm `memfntargets`, rows S2975-S2981): (1) the kit's table check's verdict (`memfn/tests/check_targets.sh`); (2) the kit's target ENTRIES against the design's rows spelled as literals in targets_check.c (floor 42 PASS lines; the host default list held to `uname -m`; the C spellings reached through `mf_target_c_of`/`mf_family_c_of`); (3) the compile cells: a kit-shaped `#if`-free fixture in the kit's own region and guard texts, 6 gcc + 3 clang cells, answers vs a naive finder, the objdump census, the family guard refusing `-m32` and aarch64 clang. RAN floor 6 gcc cells on x86-64; clang cells SKIPPED and counted where clang is absent. Rev 0's U1 harness (commit 171bdb343), its table now the kit's.

## run_targets.sh part 4 ([XARCH-DEV] U3, lane u3tgt 2026-11-08)
Real `pcrec -fmemfn-simd=TARGET` artifacts of `(?i)cat` (portable, x86-64,
x86-64-v3) at gcc / -march=native / -march=x86-64-v2 / -mno-sse2 / clang,
answers held to a naive caseless finder; the v3 object's ymm census; a
region-stripped v3 artifact must refuse at the default -march; the guard must
refuse gcc -m32 and clang aarch64. v3 cells are built but not run on a CPU
without AVX2. `simd_bounds.tsv`'s `target-text` row bounds the guard + region.
Part 4b's F1 checks (lane u3d27, D27 region suite F1, ruling R2): two v3
compound controls (`^\s+|\s+$`, plain and `--emit-main`) and a v3 `--trace`
VM artifact hold no `#include` inside the
region, include no header twice, and every part's guarded count reads 0; the
`--emit-main` compound's count equals a plain `--emit-main` `abc` artifact's
(the target's text alone). Red on the pre-fix build; rows S1896-S1899.
`target_text.moved_out` sets OFF's copy of a moved header aside (simdfloor,
libc_census's movers half).

## simdfloor ([XARCH-DEV] U2+U3, lane u3floor 2026-11-08)

The target seam removed every CPU `#if`, so C18 was re-aimed rather than
retired (target_seam.md §6.4 had proposed retiring it). The population is
every corpus cell at `-fmemfn-simd=T` for each target T whose family has a
level (x86-64, x86-64-v3 today), against `-fno-memfn-simd`. simd_levels.c
dumps the levels AND the targets with their C text (region open/close, the
family guard, hex), so the lint's admitted spellings are the kit's own. Leg
(a) (off-target preprocessing) retired with the `#if` arms; leg (c) now
allows one replaced call per SIMD FUNC; C9's nm leg expects the called helper
at every `-march` cell (the region supplies the ISA). Five artifact plants
run on every target's first mover. Floors are per target and per level
(`FLOORS`). routing_shape.py admits the one-call selector naming a level
helper defined above it (libc_census reads it too). target_text.py is the ONE
reader of the target's own text (table, admission, the cut, `aside`): simdfloor's
lint cuts with it, and libc_census's movers half (R4) compares ON to the default
with that text set aside, so no check carries a second copy of the spellings.
- policy_check.c (unit U2 fix, R-37): the kit refuses a site policy bit outside MF_P_KIT_NAMED at mf_define, hex in mf_art_error (unconditional since review 2026-11-08 r5 X-5 deleted the staging switch; linked against the library since); public header only; built by run_finder.sh (floor 4); S3000's detector.

## run_wreply.sh (moved verbatim from CLAUDE.md, lane u3d27, 2026-11-09)

- **run_wreply.sh** — the window family's REPLY check (D172 S2; wsc4, inverted at commit 5, reduced at commit 6 when the planner's pick and the inverse harness lever were deleted): every witness stamps its NEXT row at the default flags and compiles at five flag sets (K35 floors on cases and keys); REACH through a perturbed tree copy (RESEED unstated: no offset-set row, at least five witnesses moved; R stated under `-fno-run-prefilter`: the RE-SEED refusal fires); `--plants` S1413-S1414 each red (S1412 retired with the pick). Opt-in, no make target; ~10 s plus a tree build; takes the box lock.

## run_rank.sh / rank_check.py (full index entry, moved 2026-11-10 for the 12 KB limit)

- **run_rank.sh**, **rank_check.py** — (R17-a, lane r17a: the same probe build also carries N4's door assertion, `find_door` in src/gen/emit_dfa.c: where a defined FIND's ... SINCE D172 S2 COMMIT 6 (lane wsc6, the kit manager's R1) THE CLAIM IS INVERTED: pcrec hands the kit NO ranking (the ranking and `plan_hint` are the kit's renderer interface, written by the window family's translation), so every predicate of every PRE/OFS site carries rank_n 0 and names no RUN term; pcrec's ranking (`ofs_pred_rank`, `pcrec_find_run_rank`) and its rows S731-S737 retired, and S1420 (a ranking stated on a pre-check part) is the claim's failing direction. N4's door stays.

## Purity harness (memfn plan_frame.md 3.0b, lane b30b, 2026-11-12)

`arm_fixtures --purity` asks each site NONE and framed (DEFINE) between interleaved defines and
compares the WHOLE reply with a fresh art's (memcmp; `pur_diff` names the first differing member,
or "padding"). Every ask goes through `pur_ask`: the COUNTING HOOKS (every stated callback counts;
the call fixtures state all six: fn_name, table_name, note, note_tag, member, on_cand) and the
COUNTING ARENA (every purity art allocates through `pur_alloc`) must read 0 across the ask. The
arena's populations are counted (a framed E-find ask picking PAIR; a REPORT site refused under
`no-window-search`, reaching `why_room`), a count of 0 a named failure. The call fixtures
(`pur_call_fixtures`): UNSTATED and every call above EMIT refused (S); NONE's frame part zero (T)
and blind to frame fields and `def`; NONE and framed agree on the decision group
(`offsetof(mf_wreply, framed)`); EMIT walks DEFINE|USE (U: `pur_pf_site`, where the PF memchr row
serves the define and declines a non-jump `on_miss` at USE, so mf_define renders E-stmt and mf_emit
E-find); the site's `--memfn=` options reach a framed ask (I: REPORT under no-window-search refused;
under no-fd-d1 search LIBC iff the define's text calls memchr); the SAME-CLASS-DIFFERENT-TEXT
fixture (AD: STMT/ASSIGN, STMT/ON_MISS and the PF site asked with EMIT, each text hook renamed
within its class, miss = n's text and MF_MISS_N by address included; one class-breaking case
counted). `--purity-control` prints hex dumps of each site's NONE and framed replies after one
define, its STMT EMIT replies, and the PF site's. run_finder.sh also runs `fxt --purity` (the
MF_TRACE kit: the agreement at every purity define) and pins its E-func (81) and E-generic (8)
define counts EXACT; its control (E-func declined in `e_legacy_holds`) moved no purity check and
took E-func to 0 (b30b_report.md).

## The D3 floor gate (lane d3wire, R-44)
`run_d3floor.sh` builds r33_sim's traced probe (build.sh), runs collect.py's corpus sweep per emit_sweep cell (byte|utf8 x c-default|c-vm) and feeds d3_floor.py, which reads d3_floor.tsv (every value the MEASURED census/compile/failed/record count EXACT (band 0: the measured spread over four sweeps is 0): below = loss, above = "census changed: re-pin"; the movers number is read live from emit_sweep DIFFER_PINS, not copied) and also holds the census as a SET against d3_census.tsv (D3F-2: a swap that keeps the counts is red, lost/gained members named; `D3FLOOR_REPIN=1 bash tests/memfn/run_d3floor.sh` rewrites it and prints the diff) and runs ten plants per cell derived from the measured sweep: S3228 (lose a census pattern; census rose past the band), S3229 (empty/truncated sweep), S3230 (floor below the DIFFER pin), S3231 (lost corpus pattern; crash wave of failed compiles), S3232/S3233 (in-place swap; a pure loss named). Review r10 (D3W-1/2/5/6/9) shaped this: the first floors were r43's, 20-31 patterns loose, and deleting Part D's three D27 witness files stayed green. Scratch is under $PCREC_TMPDIR; PROCS (default half the box) is the make -j too. D3W-6 residue: the set relation movers <= census is checked by `d3_floor.py --movers` on demand only (needs a deny_reach sweep per cell); the gate holds the census EXACTLY equal to the pinned set (the earlier "counts suffice" was refuted by r11 D3F-2). D3W-8: a third floor-table member triggers one shared floor reader. Measured 125 s at -j4, hence test-axes / opt-in, not `make test`. collect.py, build.sh, probe.c stay in docs/dev/lanes/r33_sim and are gate dependencies.

## A respelled form (moved from CLAUDE.md "Maintaining it", lane bsu1, 2026-11-21)

Worked example (lane advtri, 2026-10-08, abi 67): [MEMFN] R4h's layout
normalization respelled the five ADVANCE loops in the kit's layout
(parenthesised `more` and member, braced body, step on its own line), and
`walk-stmt`/`walk-open` stopped seeing them (4 rule-4 FAILs, 3 C12 STALE
ceilings). Both regexes were widened to the new shape, not the rows or
ceilings touched: C12 reads the same 12 forms in the same ceilings.

## span_vector_identity.py (R-47 U2, lane bsu2, 2026-11-21)

The vector span's identity gate (docs/design/memfn/block_span.md §10.2, G-4):
the deny `--memfn=no-span-vector` on the U2 binary against a REFERENCE binary
(the lane's merge base, built once) with no deny, over the corpus (byte and
utf8, both engines, both layers) and span_seed.rxt's patterns at
`--window-search-width=4095`, after the nine-spelling abi mask declared in
the file (M1-M9) and nothing else. Its second arm holds the default artifact's
movers to exactly the artifacts that call a V selector. Opt-in, no make
target; heavy (run under `scripts/boxlock run`). Usage: `--ref-bin REF
--ref-abi N --bin BIN --abi N [--jobs N] [--every K] [--cells corpus,seed4095]`.
Lane bsu2fix (review r75) changed it: the mask rows are selected by name and
replace a group only where it equals that side's STATED abi (per-row hit counts
printed); each cell holds a mover FLOOR (28 byte / 20 utf8 at width 32, 31 at
4095; span_seed.rxt is always in the population) and fails at population 0; at
a mover the default-vs-deny diff must be one definition insertion plus one walk
line per site, one call per site; the `-fmemfn-simd=x86-64` layer is in. It is
a DELIVERY step, not a ratchet (its reference is a pre-merge build): what
repeats is memfn_arm.py's span-vector DIFFER rows (block_span.md §14).

## proof_run guard-page layouts (moved from CLAUDE.md, lane bsu4p)
Since D172 S2 commit 1 (lane wsc1) proof_run repeats every call with the subject at a guard page after n, one before 0, and between SENTINEL pads (review S2's read-limit layouts); plant `S1408` (an over-read past n; wsc1's `WSC1-R1`, renamed by wsc2) is their witness.

## span_pins.py (R-47 U4, lane bsu4p)
The T-table pin cells and SPAN-SEED's V-site census, called from C18's main (one counter, one `checks passed` line, so the `simdfloor` mech arm scores it). `run_simd_floor.sh` builds `build/libpcrec_mftrace.a` and links a traced CLI (the finder row of §10.1's k source); the harness binary gives the head-0 loop text. Both are required arguments of simd_floor_check.py.

## Purity harness index entry (moved verbatim from CLAUDE.md, lane plantfix, 2026-11-24, for the 12 KB limit)
- `arm_fixtures.c --purity` / `--purity-control` (span_pick 1d): THE PURITY HARNESS (11 sites; NONE and framed replies, fresh art vs interleaved defines, whole-reply memcmp; the sticky-err fence; 3.0b's fixtures: NOTES.md "Purity harness"). run_finder.sh floors it EXACTLY, runs it plain and on the MF_TRACE driver `fxt` (E-func/E-generic define counts EXACT), plants `nsites`-keyed A-mass and M-parked rows (RED, control moved), and runs **run_purity_reach.sh** over **purity_rows.tsv**: each window.c table row dropped must move a reply or be declared unreached.

## Moved from CLAUDE.md (debulk, 2026-12-11)

Sections moved verbatim from CLAUDE.md; the guide keeps a one-line pointer.

### C5 and C10 (lane r4ccore, R4c)
- **arm_fixtures.c** — (R17-a, MF_SITE_ABI 11, lane r17a: every kit call states a forward FIND's window as pcrec's builders do, `fx_win`/`FXW`, applied after the fixture's ... Since D172 S2 commit 6 (lane wsc6) `fx_win` states span 0's class only (the renderer interface): W0-W2 and the R-26 prefix/context facts left with their fields, and the nine window gate cases with them (`GATE_CASE_FLOOR` 98 -> 89).
- **pins/arms.tsv** — C5's pins: arm (the kit's form id), fixture, part (`def`/`use`), bytes, sha256. Recorded at R4c's IMPLEMENT commit, whose I1 shadow comparator proved ...
- **run_arm_pins.sh** — C5 (`make test-memfn-arms`, in TEST_SECTIONS).
- **pins/r4h_target/** — R4h's FROZEN TARGET (lane advtarget, 2026-10-08; its own CLAUDE.md): one `<fixture>.c` per in-loop ADVANCE shape, a 3-line header, the kit's text ...
- **pins/n7_target/** — M7's FROZEN TARGET (lane m7, 2026-10-08; its own CLAUDE.md): one `<fixture>.c` per byte-wise span-compare shape (exact, the UCP expression fold, ...
- **pins/m6_target/** — M6's FROZEN TARGET (lane m6, 2026-10-08; its own CLAUDE.md): one `<fixture>.c` per strided span-loop shape (possessive with/without `it_`, greedy ...
- **run_deleg_sites.sh** — C10's static half (`make test-memfn-deleg`, in TEST_SECTIONS): DELEG_SITES (`src/gen/memfn_sites.def`) against D91's budgets (this file's ...

### The row manifest, signatures and floors (lane n4, [MEMFN-ROWCON] N4)
- **rows.tsv** — THE KIT'S ROW MANIFEST (row_contracts.md rev 4.1 §4), HAND-maintained: one line per row of the kit's selection tables (13 at N4: the composer's 9 arms, ...
- **row_floors.tsv** — per-row CHOSEN floors: `pcrec_floor` over the full N2 census (`-` for a non-`pcrec` row), `g2_floor` over G2's quick tier.
- **rows_check.py**, **run_rows.sh** — `make test-memfn-rows` (in TEST_SECTIONS; ~3 s; §P plants rows B, C, M).
- **row_map.tsv**, **row_map.py** — the DECLARED row map (1e): rows moved across tables, and its ONE parser; rows_check M (pinned in run_rows.sh) and `reach_equal.py --map` (held to BASE's trace both ways).
- **renderer_rows.tsv** — the declared (frame, method row, renderer row) triples of `MFTRACE FDROUTE` (3.0a); rows_check R holds every traced triple to it.
- **stream_support.tsv** — the support pin (3.0a §2.5.2); rows_check S, vs `arm_fixtures --streams`.
- **decider_census.tsv**, **decider_census.py** — THE DECIDER CENSUS (span_pick.md rev 5.2 §The tables; unit 1a, lane sp1a): the declared map of every kit decider to its question table or named exception, its backstop grep and plants, and (K38-1, section D) the exact callers of `kit_run_member`/`kit_run_decide`; run by `make test-memfn-rows`. A stage-1 unit that moves a decider edits its row.
- **reach_equal.py** — REACH EQUALITY between two MF_TRACE builds, per pattern and arm; gone rows DERIVED, equal to `--gone`; failing sets compared; `--map` compares through row_map.tsv; `--limit`/`--no-corpus` are smoke runs (trailer LIMITED, exit 3) (span_pick stage 1's witness; opt-in, no make target, heavy).
- **mk_mftrace_lib.sh** — builds `build/libpcrec_mftrace.a` (make rule of the same name): build/libpcrec.a with its kit members swapped for `-DMF_TRACE` builds, the ...
- `occurrence_oracle.py` (+ `_selftest.py`) — K38-2a occurrence oracle (D27-blind, sheet §3.3; k382o_report.md).
- `arm_fixtures.c --only FIXTURE` (N4) renders one fixture alone, so a traced run's rows are that fixture's.
- `arm_fixtures.c --site-text ID [CLS]` / `--site-parts ID [CLS]` / `--hash-text FILE|-` / `--facts ID [CLS]` / `--frame` (+`--target-facts`) (S2c, kit.h): an instance's text (whole or FILE/BODY), any text's hash, the slot's facts; `--hash`: `FORMCLS` lines, per-instance R-MS3 fixtures (r9).
- `arm_fixtures.c --purity` / `--purity-control` (span_pick 1d): THE PURITY HARNESS, floored and planted by run_finder.sh, with **run_purity_reach.sh** over **purity_rows.tsv**. Full entry: NOTES.md "Purity harness index entry".
- **run_n2_sample.sh**, **n2_sample_patterns.txt** — [MEMFN-ROWCON] N2's zero rules on a SAMPLE (`make test-memfn-n2sample`, a `make test` section since K229; mech arm `n2sample`).

### The SIMD floor rule, C9-x86 (R-13)
- **run_simd_floor.sh**, **simd_floor_check.py**, **simd_levels.c**, **target_text.py** (C11, emit_sweep; the one line diff; NOTES.md) — `make test-memfn-simdfloor` (in TEST_SECTIONS; mech arm `simdfloor`).
- **simd_bounds.tsv** gains each SIMD row's measured bound (`vrun-w16`, `vrun-w32`); a MEMFN_FORMS token `FORM@L1+L2` is bounded by the sum of its rows `FORM-Lk` ...
- **libc_census.py** (C11): its SIMD-on half is the MOVERS half since R-13: an ON compile equals the default exactly where its `MEMFN_FORMS` reads `none` (`MOVERS_FLOOR`, ...
- **simd_accept.tsv** — THE SIMD ACCEPTANCE RECORD (integration.md §R4.9.6): one line per SIMD row x level x official CPU class (zen1, zen4), every line CANDIDATE at ...
- **run_targets.sh**, **targets_check.c** — `make test-memfn-targets`; NOTES.md "targets" (+U3 part 4).
- **run_d27_region.sh**, **d27_region/** — `make test-memfn-d27region`: the D27 spec-first suite of the CPU-target text, plus its control. Own CLAUDE.md.
- **run_d27_frame.sh**, **d27_frame/** — `make test-memfn-d27frame` (`-full` opt-in): D27 suite of 3.0b's framed ask, its control and empty run. Own CLAUDE.md.
- **run_pres_picks.sh**, **pres_pick_witnesses.tsv** — KW-8's named witnesses (R17-b′ B3a, lane b3a): a `-DPCREC_CAND_TRACE` pcrec compiles each line (pick, nontrivial, ...
- **run_pr11.sh**, **pr11_front.py**, **pr11_witnesses.tsv** — the PR-11 control (R17-b′ B3a): over count-collapsed VM hybrids (`RX_VM_PREFILTER_LANG "count-collapsed"`), ...

### SPAN-SEED (R-47 U1, lane bsu1; docs/design/memfn/block_span.md §10.1)
- **span_seed.rxt**, **gen_span_seed.py** — the vector span's corpus witnesses (41 patterns, python-`re` cases), GENERATED: re-run, never hand-edit.
- **span_pins.py** — U4: the 22 T-table pin cells and SPAN-SEED's V-site census (byte + utf8), run inside C18 (docstring).
- **span_ksource.py** — §10.1's k source, one reader for span_pins.py and g2_vspan.py; its predicate controls.
- **span_vector_identity.py** — U2's identity gate (§10.2 G-4); a delivery step, heavy, args in NOTES.md.
- **g1_span_vector.py** — U6 G1 dry.

### The finder table's B1 checks (lane fdb1, [MEMFN] R17-b′ B1)
- **run_finder.sh**, **finder_check.py** — `make test-memfn-finder` (in TEST_SECTIONS, CI shard 3; mech arm `memfnfinder`; seconds). Check C reads every `memfn/data/cards/*.tsv` by listing (floor 3), holds each card row's shape and the `kit:form.`-dep guard (named deps resolve; count EXACT, the constant in finder_check.py, not restated here); check B: an id's hash = its instances' fold (S2933).
- **proven_check.c** — R-25 (lane memfn-r25): the form class's proven sets honour the row's declared `tests`.
- **mass_check.c** (1b/1c goldens: `kit_mass`, `kit_run_set`, `kit_run_member`, the normal-form refusal; floor 41), **run_decide_check.c** (K38-1: the run decision's readers, the verify-YES stretch included; floor 13): parts of test-memfn-finder.

## Moved from CLAUDE.md (D209, 2026-12-11)

The whole former directory guide, verbatim (the guide is now purpose + one line per file; file-specific rules below stay in their entries).

# tests/memfn — pcrec's side of the memfn kit's checks ([MEMFN])

pcrec's checks on the search-code kit (`memfn/`, D146/D147;
`docs/design/memfn/integration.md`). The kit's OWN tests (G2) live under
`memfn/tests/`, not here. Born at R4a (2026-10-05) with C17.

## Files

- **site_manifest.tsv** — THE CHECKED SITE MANIFEST (integration.md §R4.3.4, D147 addendum 5): one row per search or span-compare site pcrec emits (13 at R4a: PF, PRE, ...
- **search_vocab.tsv** — THE SEARCH-FORM VOCABULARY: the text shapes that count as a search form when an emitter spells them.
- **c17_lex.py** — the emitter reader.
- **site_manifest_check.py** — C17 itself.
- **site_census.py** — C17 rule 2's mechanism: `find_callers` (calls to `mf_define`/`mf_emit` under `src/`, attributed to the enclosing function, comments and strings ...
- **run_site_manifest.sh** — the entry point (`make test-memfn-manifest`, in TEST_SECTIONS; mech arm `memfnmanifest`).
### C4, C12, C13, C14 and the reach floor (lane r4cchecks, R4c)
- **arch_blind_check.py**, **run_arch_blind.sh**, **c4_allowlist.tsv** — C4, the arch-blindness detector (`make test-memfn-arch`; mech arm `memfnarch`).
- **form_checks.py**, **run_form_checks.sh**, **c12_ceilings.tsv** — C12, C13, C14 (`make test-memfn-forms`; arm `memfnforms`).
- **run_handoff_reach.sh** — the VM routes' handoff reach floors (`make test-memfn-reach`; arm `memfnreach`): four VM hybrid witnesses (two with the prefilter's re-entry, [REQRUN-VM]) and the VM attempt loop's rows: four admitted witnesses (re-entered or entry-only, one with its utf8 round-up line) and the declines pinned to `none` ...
### C11's routing leg (lane r4e0b, R4e'.0b)
- **routing_shape.py** — C18's ROUTING leg (D155 item 6 and addendum 1): every offset-skip/pre-check function in an artifact (a `static inline size_t` named by pcrec's ...
### C15 and C16 (lane memfnskel)
- **run_link_checks.sh** — [MEMFN] R4a: `make test-memfn-link`, a `make test` section; C15, C16 and R-28's frame check (no kit function over a 4 KB stack frame, `-O2 -fstack-usage`, with a planted-fat-frame witness); the census probe's compile (3.0b).
- **c15_allowlist.txt** — C15's exceptions, one undecorated symbol per line, each with its reason.
### C5 and C10 (lane r4ccore, R4c)
- C5/C10: `arm_fixtures.c`, `pins/arms.tsv`, `run_arm_pins.sh` (`make test-memfn-arms`), `pins/{r4h,n7,m6}_target/` (frozen targets, own CLAUDE.md), `run_deleg_sites.sh`. Full entries: NOTES.md "Moved from CLAUDE.md".

### The row manifest, signatures and floors (lane n4, [MEMFN-ROWCON] N4)
- Row manifest: `rows.tsv`, `row_floors.tsv`, `rows_check.py`/`run_rows.sh` (`make test-memfn-rows`), `row_map.*`, `renderer_rows.tsv`, `stream_support.tsv`, `decider_census.*`, `reach_equal.py`, `mk_mftrace_lib.sh`, `occurrence_oracle.py`, `run_n2_sample.sh`, and the `arm_fixtures.c` modes (`--only`, `--site-text`, `--purity`). Full entries: NOTES.md "Moved from CLAUDE.md".

### The finder table's B1 checks (lane fdb1, [MEMFN] R17-b′ B1)
- Finder: `run_finder.sh`/`finder_check.py` (`make test-memfn-finder`), `proven_check.c`, `mass_check.c`, `run_decide_check.c`. Full entries: NOTES.md "Moved from CLAUDE.md".

### The per-offset proof and the context spans (lane r26z1, [MEMFN] R-26 Z1)
- **run_proof.sh**, **proof_check.c**, **proof_run.c**, **proof_meta.h** — R-26.1-R-26.5's checks (MF_SITE_ABI 18), part `proof` of `make test-memfn-finder` ... Guard-page layouts and plant S1408: NOTES.md. Later history of this check (D172 S2 commit 6, S3): tests/memfn/NOTES.md.
### D172 S2 commit 4's lever check (lane wsc4)
- **run_wreply.sh** — the window family's REPLY check (D172 S2; wsc4-wsc6). Opt-in, no make target; ~10 s plus a tree build; takes the box lock. Full description: NOTES.md "run_wreply.sh".
- RUNNER PLANTS (the four shell runners: run_proof.sh, run_wreply.sh, memfn/tests' run_g2_win/run_g2_pres): applied ONLY by `tests/lib/plants.py`; `--plant-check` feeds [SABANCHOR]'s plant pass. Add to `plant_spec` AND `PLANTS`, move its PLANT_PINS pin; a mech-shared id: in PLANT_TWINS's literal, its row's arm runs it.
### The guarded-bytes check (RQ-3, D155 add. 2)
- **run_simd_guarded.sh**, **simd_guarded_check.py**, **simd_bounds.tsv** — `make test-memfn-guarded` (in TEST_SECTIONS; mech arm `simdguarded`).
### The SIMD floor rule, C9-x86 (R-13)
- SIMD floor: `run_simd_floor.sh` (`make test-memfn-simdfloor`), `simd_floor_check.py`, `simd_levels.c`, `target_text.py`, `libc_census.py`, `simd_accept.tsv`, `run_targets.sh` (`make test-memfn-targets`), `run_d27_region.sh`, `run_d27_frame.sh`, `run_pres_picks.sh`, `run_pr11.sh`. Full entries: NOTES.md "Moved from CLAUDE.md".

### The position ranking (lane rq2, [MEMFN] RQ-2, D157)
- **run_rank.sh**, **rank_check.py** — the ranking claim, INVERTED since D172 S2 commit 6: pcrec hands the kit no ranking (every PRE/OFS predicate has rank_n 0); S1420 is the failing direction; N4's door (`find_door`) stays. History: NOTES.md.

- **run_d3floor.sh**, **d3_floor.py**, **d3_floor.tsv**, **d3_census.tsv** — D3 floor gate: `make test-memfn-d3floor`, last step of test-axes; also cloud shard 1; not in `make test`. See NOTES.md.

### SPAN-SEED (R-47 U1, lane bsu1; docs/design/memfn/block_span.md §10.1)
- SPAN-SEED: `span_seed.rxt` (GENERATED by `gen_span_seed.py`; never hand-edit), `span_pins.py`, `span_ksource.py`, `span_vector_identity.py`, `g1_span_vector.py`. Full entries: NOTES.md "Moved from CLAUDE.md".

## Maintaining it

- **A new search form in an emitter:** add a row, or name the function on
  its site's existing row, and raise the floor if you added a row.
- **A respelled form the vocabulary no longer sees:** rule 4 says so. Teach
  `search_vocab.tsv` the new shape; never delete the row to get green
  (worked example: NOTES.md "A respelled form").
- **A migration step's REPLACE commit:** flip its rows to `delegated`.
  From then on, rule 3 holds pcrec to spelling none of them.
- `c4_populations/` — C4's COMMITTED compiler populations (`gcc -dM -E` dumps
  per ISA flag set, one directory per compiler/target/box). arch_blind_check.py's
  `population_controls()` plants classes 1-2 from every one, on every run, so
  the Mac checks ubuntubudu's gcc x86 vocabulary (R4c, 2026-10-07). An empty
  dump fails its population, with a scratch control on every run (R4c′).
  Own CLAUDE.md.

- **prov_check.c** — BUILD-ONLY (run_finder.sh compiles it `-fsyntax-only -Werror`): a static assertion of `mf_akind.digest`'s offset; finder_check L is the digest check.
- Also (one-line entries for these are in the history file): `c10_onebyte.tsv`, `run_arm_reach.sh`, `run_libc_census.sh`, `run_presence.sh`.

History (long narrative moved verbatim, not auto-injected): `docs/dev/history/claude_md/tests__memfn.md`.

## NEON V N2 (lane neonn2, 2026-12-11; docs/design/memfn/neon_v.md §8.4)
- simd_floor_check.py (C18) reads the HOST family from `platform.machine()`: the text legs run at every target; the toolchain legs ((b), C9, the -O0 rule and its control) run for the host family only, the other family's SKIPPED and counted. The dumper's (`simd_levels.c`) `target` rows end in the target's `needs` column; an empty region is legal exactly where needs are empty. arm64 C9 compilers: gcc-16 and /usr/bin/clang.
- libc_census.py (C11): the ON arm is `-fmemfn-simd=armv8-a` on an arm64 host, the bare `-fmemfn-simd` (the host's default list) otherwise, as before N2; `MOVERS_FLOOR` per family.
- run_targets.sh part 4: an arm64 host runs the armv8-a consumer cells (own floor `ARM_CONSUMER_CELLS`); the x86 cells are SKIPPED and counted there.
- span_vector_identity.py: the level block shape per family (amd64 block_span.md §4.1, arm64 neon_v.md §3.3); layer `a64` (armv8-a); `--ref-deny` runs the reference under the span-vector deny.


## Directory walks are exact-pinned (moved from CLAUDE.md, r67pins 2026-12-30)
- DIRECTORY WALKS ARE EXACT-PINNED (D209 item 4; lane kitpins, docs/dev/lanes/kitpins_report.md): every check here (and memfn/tests/run_g2_{win,pres}.sh) that walks memfn/src, src/, memfn/data, measure_store or pins/ reads its count BY NAME from tests/lib/populations.tsv (kit_src_c/_ch/_chdef, kit_files_c16, genenc_ch, srccli_files, kit_cards/_sets, measure_sets, *_target, c4_pop_*): adding or deleting a kit source = a row edit in the same change.
