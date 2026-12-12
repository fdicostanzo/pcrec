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
### The SIMD floor rule, C9 (R-13; per host family since NEON V N2: NOTES.md)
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
