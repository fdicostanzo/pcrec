# Lane fixcap report: design of stage 1 of DFA captures (fixed-offset captures, no extra pass)

Lane fixcap, 2026-12-12, opus. Branch lane/fixcap cut from main a1f888264. Design and census only: no edit under
`src/`, `cli/`, `lib/`, `memfn/src/`; no make test, no suites, nothing timed. Deliverable:
`docs/design/dfa_engine/fixcap_design.md`. Instruments: `docs/design/dfa_engine/dfa_captures/fixcap_fact.py`,
`fixcap_hand.tsv`; outputs `fixcap_census_out.tsv`, `fixcap_summary.txt`.

## Design summary

- THE FACT (design section 2): one per-group, engine-neutral record, `dead` / `fixed (S|E +- k .. S|E +- k)` /
  `tracked (reason)`, defined universally over accepting paths (so it holds for any match any engine reports).
  Home: a `facts.def` row `group_offsets`, epoch E1 (selection runs at E1, before the encoding lowering), widths in
  BYTES through the encoding descriptor; checked on every compile by the E2 invariance re-derivation on the
  lowered tree and by agreement with `PF_KIND_LIVE_CAPTURE` (D75's `dead` is the fact's zero member, one
  predicate). Rejected home: the group table (`Ctx.grouptab`: built only with calls/lookbehinds, characters).
- THE DFA CONSUMER (section 4): the `captures` row of `analyses[]` (site 1) admits a pattern whose every group is
  `dead` or `fixed`; the artifact is `RX_ENGINE "dfa"`, `RX_NCAPS` > 1, the same forward + reverse walks as the
  `--no-captures` artifact, and the groups written by the ONE success writer from the found span (a declared
  per-group table: `dead` / `span` / `none`). Needs RF-2 (else `--engine=dfa` refuses admitted patterns; carries
  K188) and RF-3 (the four writers + emit_comb.c's fill become one); NOT RF-1, RF-4..RF-9, register row 52.
  Compound declines span-derived parts (no mover). No new stamp, so no abi bump expected (D207); observable through
  `RX_ENGINE`/`RX_NCAPS` and the `--emit-facts` row; forceable through ONE test-only harness lever
  `no-group-offsets` (the timing twin and the identity gate's old-route arm).
- THE VM CONSUMER (section 5): separable (skip SAVEs and trail entries for `fixed` groups, write them at success),
  designed, NOT built in stage 1 under D77: for admitted patterns the DFA consumer already removes the VM; the
  remaining reach is unmeasured (47 partially-fixed captures-only rows; 888 of 914 VM-for-capture-and-more rows
  outside the model's parser). Trigger: the fact's listing row counts VM artifacts with a `fixed` group after
  stage 1 lands.
- Checks: the identity gate's hand-named dead-group list generalises to a COMMITTED MANIFEST from the
  model + libpcre2 oracle (shares no source with the C walk), asserted both ways; 7 new sabotage rows; spec hunks
  match_api §5¶3 and §3.3¶1, lib/pcrec.h's NCAPS comment, cli.md's refusal text, facts_listing.md, decision-log
  addenda for D42.2, D44.6, D163 add. 2-3.

## Population

Re-derived with this lane's own definition (the model of design section 2.1). The population compile is
tdfaeval's unchanged `eval_pcensus.py`; the run is box-queue job `main-fixcap-census` on this tree's `build/pcrec`
(its result: see STATE AT HANDOFF). The tree's `src`, `cli`, `lib`, `memfn`, `Makefile` and `tests` equal those
of tdfaeval's tree (`git diff --stat a8f52579f a1f888264 -- src cli lib memfn Makefile tests`: empty).

- 820 captures-only rows (798 corpus, 22 bench), all given a verdict (780 by the model's walk, 40 from the hand
  table).
- ADMITTED 448 (438 corpus, 10 bench; 430 byte, 18 utf8). Declined 372: `unset-path` 205, `width` 164, `read`
  (backreference) 3.
- Movers: all 448 admitted rows leave the VM hybrid for `RX_ENGINE "dfa"`; nothing else moves.
- Oracle: libpcre2 10.46, 448/448 admitted checked, 1,146,462 subjects, 388,368 matches compared per group,
  0 mismatches, 0 unwitnessed patterns; control `PROTO_SAB=shift` red on 448/448.
- Against the evaluation's 409 (machine-level reading): +113 structural-only admits (61 zeroreg, 2 ops, 50 the
  evaluation could not measure), -74 priority-only fixed patterns (`(a+)(a+)`, `(a|aa)+b`, `(a*)*`) the structural
  fact cannot see; design section 3.3. Stop rule not met (448 near 409, explained; 0 mismatches).

## Build units

| unit | what | gate | size | separable |
|---|---|---|---|---|
| U1 = RF-2 + K188 | one recorded captures verdict read by the override, `island_refuse`, `--emit-ir` | byte-identical artifacts; refusal text moves (spec, `REFUSAL_PATTERN`, witnesses) | S | yes |
| U2 = RF-3 | one parameterised DFA success writer | byte identity (`emit_sweep.py`) | S-M | yes |
| U3 the fact (dark) | `facts.def` row, walk, E2 invariance, liveness agreement, listing, lever row | byte-identical artifacts; listing pins; C fact vs manifest; sabotage rows 1-4 | M | yes |
| U4 the DFA consumer | row 1 reads the fact; the writer's per-group table; compound decline; manifest gate; witnesses; spec; re-pins | answer identity; movers = manifest; no abi bump expected; THE TIMING CHECK gates the merge | M-L | no |
| U5 the VM consumer | design section 5 | its own | M | yes, DEFERRED (D77) |

Binding rows per unit (anchor_map at this tree): RF-3's S190, S235, S3031, S510, S788, S82, S439, S1135, S1144,
S221; S174 on `pcrec_has_live_capture`; RF-2's neighbours S3035, S40; zero rows anchored in `forces_captures`,
`pf_check_e1`, `pcrec_pattern_kinds`, `a1_attempt_all`. VM consumer: S177, S305 in `vm_count_slots`.

## Timing check

Class-pure (D119 add.): default build vs the same build under `--harness=no-group-offsets` (today's VM hybrid),
same patterns. Population: the admitted manifest (10 bench patterns on bench subjects, 438 corpus patterns on
generated subjects). Regimes R1 find-first sparse, R2 find-all dense, R3 long span, R4 anchored `_match_caps`
(PREDICTED risk, listed before data), R5 no match, R6 empty-match find-all; lengths 16/256/4,096. FROZEN RULE
(D206 add. 4 row 2): SLOWER iff NEW median > OLD median + OLD IQR AND NEW/OLD > x1.044; the landing passes iff no
SLOWER cell; a SLOWER cell narrows the admission row and is re-timed; an un-narrowable loss is an owner
EXCEPTION. utf8 cells reported separately (the floor has no utf8 cell). Needs a cleared timing window (bench
window or owner-cleared), a quiet box, the bench building both testees; a same-window A/A above x1.044 voids the
window. Nothing timed by this lane.

## Questions for the manager

- `fixcap-deny` — TODAY (run): `foo(bar)` compiles to `RX_ENGINE "vm"` with the hybrid; after U4 it is
  `RX_ENGINE "dfa"` with g1 = E-3..E (hand-worked from the fact; oracle-checked in the census). Question: a public
  deny flag for the new route, or only the test-only lever? LEANING: lever only (D195: work-removing, risk is a
  wrong answer; the gating timing check and D186 narrowing handle a slow class); free public bits stay 5.
- `fixcap-why-offset` — TODAY (run): `(a)x+(b)c*` reads `RX_ENGINE_WHY "capture group at pattern offset 0"`
  (a captures-only pattern: `RX_ENGINE "dfa"` under `--no-captures`, run); EXAMPLE (hand-worked from the fact):
  group 1 is `fixed` (S+0..S+1) and the group that actually keeps it on the VM is group 2 (`tracked`, width) at
  offset 5. Question: keep naming the first group (no stamp mover on VM patterns) or name the first tracked
  group? LEANING: keep at stage 1.

## STATE AT HANDOFF

STATE: delivered (design + census). Rulings file `docs/dev/lanes/fixcap_rulings.md`: read at start and at each
commit, empty; last ruling applied: none. Queued job: `main-fixcap-census` (box queue, non-timing, about 400 s,
waiting behind the kit's `kit-n34-k2`) — CENSUS_JOB_STATE. Commits on lane/fixcap: see `git log a1f888264..`.
