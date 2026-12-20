# Review r246: flipref-code (code), DRAFT with proposed dispositions

- Subject: branch lane/flipref, SUBJECT 481660a5ceb11bc8cf76749364a98ca4d96bfb0e, BASE 2f44004d5 (the lane's parent = main at the freeze). Units 2a (RM-5, the pure-stay primitive `dfa_edge_stays`) and 2b (the entry-byte accessor `req_pres_byte` and the entry-kind read `pcrec_memfn_pres_kind`) of docs/design/dfa_engine/flipcand_design.md rev 2.1, "Small refactors (D191 add. 2)". Claimed byte-identical. Adds sabotage row S4610, re-anchors S459, adds one `.*=.*` block to tests/base/eol_scan_avoidance.rxt, re-pins the census counts.
- Freeze: rulings at main 2f44004d5; no main commit landed during the round (no FREEZE DRIFT).
- Coordinator setup: review tree built; BASE archive build; BASE/SUBJECT `-DPCREC_CAND_TRACE` pair; plants S4610 and S459 (exact SAB_COUNT, binaries deleted before make); REACH run on plant and unplanted for both rows; `scripts/m6read_check_sab_anchors.py` PASS; `tests/ci/cloud_population.sh` RED (CLOUDPOP-1); corpus identity sweep (scripts/emit_sweep.py, BASE vs SUBJECT, unlocked, streams c-default / c-vm / stderr) over the default arm, the `-e utf8` arm and the trace pair (see "Identity sweep" below).

## Lenses as run

| lens | model | question | why chosen |
|---|---|---|---|
| genform (general form + house rules) | sonnet | Is each primitive the ONE spelling of its question (joiners re-derived by grep), and the right shape and home? Plus the two standing questions (sibling of a family, general form + unlocks) | a refactor whose whole claim is "one spelling"; plain C structure |
| checks (check adequacy) | sonnet | Can each new or changed check fail on the defect it names, and does it reach its site (S4610, S459, the binding rows, the re-pins)? Owner of all plants | the subject adds S4610 and re-anchors S459 |
| equiv (emitted vs replaced, zero-mover cap) | opus | Is every replaced expression equal to its replacement on every reachable input, not only the corpus? | zero-mover unit: compile cap ~800, budget spent reading the equivalence argument (§4) |

Sized at 3 per the launcher's brief. No complexity lens: the only loop changed (`req_set_rest_members`) went from 256 x n to n + 256.

## Which lens caught what

- genform: GENFORM-1 (missed pure-stay joiners in src/opt/scanedge.c), GENFORM-2, GENFORM-3, GENFORM-4, GENFORM-5.
- checks: CHECKS-1, CHECKS-2 (both refuted or reduced by the coordinator's plants), CHECKS-3, CHECKS-4.
- equiv: no answer/speed/size finding; EQUIV-1 (same root as GENFORM-3).
- coordinator: CLOUDPOP-1.

## Findings and proposed dispositions

### CLOUDPOP-1 (coordinator; CONFIRMED; process/check; make test RED) -- FIX-NOW
`bash tests/ci/cloud_population.sh` at SUBJECT exits 1: `FAIL: kind mech: ... DROPPED (in no shard): S4610`, FIX line `make cloud-reweight KIND=mech`. A row in no cloud shard turns make test red (k182tri, r204 CHECK-5). Fix: regenerate tests/ci/cloud_mech_shards.tsv with `make cloud-reweight KIND=mech` and commit it on the branch.

### GENFORM-1 (CONFIRMED by quote; maintenance; small) -- FIX-NOW (comment) + PLAN (route)
`dfa_edge_stays`' comment says "The one spelling of the question", but src/opt/scanedge.c asks the same question three more times through locals: :586 `if (nx == s)` (the unbounded self-loop head; its own comment at :577-584 says `cand_from_escapes` "derives its table from exactly this row"), and :459 / :505 (`t == p`, `t == s` as exclusion guards over `tr[cls]`). The design's joiner grep (`tr[..] ==/!= state`) cannot see a spelling through a local, so its list (scanedge 311 and 789 as non-joiners) missed these. src/opt cannot call a `static` in src/gen/emit_dfa.c. Correctly NOT joiners (checked): scanedge :311/316/328/789, :604; emit_dfa.c :9096, :10517; known.c :117; dfa.c :1787/1828.
Proposed: FIX-NOW narrow the comment to what is true at SUBJECT (the emitter's one spelling; name scanedge.c's three as the remaining spellings). PLAN: a ride-along on register row 52 (pure stay) whose event is the next unit that touches scanedge's self-loop test or kit RM-1's delegation (D211): move the primitive to an inline beside `pcrec_scan_has` (src/core/internal.h) and route scanedge :586 (and :459/:505). The move is NOT FIX-NOW: the design homes it in emit_dfa.c on purpose (site_manifest.tsv's STAY companions, C17, READY-5 (b)), so a move has its own check to clear. The manager rules.

### GENFORM-2 (CONFIRMED by reading; maintenance/doc; tiny) -- DOC
`PcrecPresKind` is a two-valued enum read only as `== PCREC_PRES_RUN` (3 sites); `PCREC_PRES_MEMBER` is never read. A `bool` predicate would be the smaller altitude. The header says "The one read of an entry's kind", but the kit keeps its own recognizer (memfn/src/presence.c:88-93 `kit_pres_run`, compose.c:667), out of pcrec's reach (D146/D147). Proposed: say "pcrec's one read" and cite memfn.h's public statement of the layout, so a layout change on either side turns up in one grep. Reduce the enum to a bool at the author's discretion (NOTED, not required). Home and name are right (memfn_sites.c states the run's layout; D174 governs caller-facing names, which this is not).

### GENFORM-3 + EQUIV-1 (same root; SUSPECTED latent, unreachable today; maintenance) -- DOC
`req_set_rest_members` is now identical to the old loop only under an invariant: every verified order-2 member's term has exactly one set bit, and no two members share a byte. The old loop appended every set bit, once per entry; the new one takes the first set bit and dedups. EQUIV proved that the invariant holds on every path today: `req_pres_spans` is the only pspans writer on pcrec's side (no other `->pspans`/`.pspans` assignment under src/), each member is written by `pcrec_memfn_term_byte` (memset + one bit), and the shadow's copy shares the pointer. It also proved the run entry's term[0] is arena-zeroed, so the old `mf_term_byte` already returned -1 there. Nothing STATES the invariant, though, and req_pres_byte's own comment anticipates the layout change that would break it ("other positions before offset 0"). Proposed: a one-line comment in `req_set_rest_members` naming the invariant (or an internal-error `pcrec_ctx_fail` on a member whose byte is -1). Optional nits from GENFORM-3: hoist the second `req_pres_byte` call into a local; the `(int)i != run` conjunct is now redundant with `>= 0` (keep it if S459's anchor needs it: S459 quotes that line).

### GENFORM-4 (CONFIRMED by reading; no defect) -- NOTED
`req_site_note` (emit_dfa.c:1479, `mf_term_byte(&p->term[0])` on `site->preds[part]`) reads the BUILT part predicate, not a pspans entry, so it is correctly not routed. The kit's own term[0]-byte readers are kit-internal (D157). The design's "req_site_define x2" in its nine-site list is a miscount: the nine are 1 in req_set_rest_members, 1 in req_site_define, 1 each in req_parts_in_whole / req_landmark_k / req_landmark_hit_ppm, and 4 in req_pick_shadow. BASE has exactly nine pspans term[0] reads, and all nine are routed. DOC for the design's owner at the next revision; no subject change.

### GENFORM-5 (standing question: general form + unlocks) -- NOTED
(i) A pure stay is "the edge from st on cl lands in X" with X = st. The other values of X: s0 (`dfa_s0_reentered`, :10517), s1u (:9096) and an arbitrary t (known.c:117, scanedge in-degrees). A `dfa_edge_to(d, st, cl, x)` would be the general form. Trigger to build it: a fourth into-X reader, or a divergence bug between two of them. (ii) `req_pres_byte` + the kind read are an entry VIEW (kind, byte, order, need). Trigger: the offset-0 layout change named in req_pres_byte's comment, or a third entry attribute read at 3+ pcrec sites (`need` is read raw at 2 sites today). Build nothing now (D77).

### CHECKS-1 (CONFIRMED in part, then reduced by the coordinator; doc) -- DOC
S4610's plant makes every reader wrong at once. On `.*=.*` that yields NO table, so the row itself exercises only direction (i) of the design's two (no table) and reaches (ii)'s wrong answers only as a consequence of the wrong exit set. The coordinator built the critic's proposed stay_set-only plant (V1): tables are still emitted, and the harness on eol_scan_avoidance.rxt is RED 154/15, the three new `.*=.*` rows included. So the (ii) direction IS bound by the subject's suites, but by no row that demonstrates it. Proposed: DOC. Reword the row header's "TWO DIRECTIONS" to say the plant shows (i), and that a stay_set-only wrongness is caught by the harness arm (V1: 15 cases). Adding a second row is optional (manager's call; the design asks for one row).

### CHECKS-2 (SUSPECTED by the critic) -- REJECTED (refuted)
The claim: a count-only wrongness in `pick_skip_states` is undetected and costs speed only. The coordinator's plant V2 (count reader planted to the neighbour) emits 0 `_stay` tables for `.*=.*` under `-fno-scan-edge`. The test-codegen fixture "skip states: '.*=.*' emitted NO skip table" therefore fires; the harness is green, as the critic predicted for answers. It is detected.

### CHECKS-3 (CONFIRMED; no defect) -- NOTED
On the S4610 plant, 25 of the 28 harness failures sit in pre-existing rows of eol_scan_avoidance.rxt. The new block's 3 `m` rows are red and its `n` row passes. The new rows are partly redundant as a detector. They are still the design's named witness and the only `.*=.*` row with a line before the match, so keep them.

### CHECKS-4 (CONFIRMED in the diff; doc) -- FIX-NOW (text)
The re-pin of tests/memfn/d3_floor.tsv rewrote the provenance cells of byte/c-default and utf8/c-default, and in doing so dropped the "([CHECKERS] U3 flip: 101 -> 89, records 577 -> 550 ... r232 F6)" and "145 -> 132, records 731 -> 677" annotations. The numbers are right; the history of why the floor moved is lost from the file. Proposed: restore the two annotations, appended to the new provenance. The tool cause (pinregen rewrites the whole cell): NOTED for the pinregen owner.

## Identity sweep (coordinator)

- default arm (streams c-default, c-vm, stderr): population 8089, movers 0, asymmetric 0.
- `-e utf8` arm (c-default, c-vm, stderr): population 8089, movers 0, asymmetric 0.
- trace pair (`-DPCREC_CAND_TRACE` BASE vs SUBJECT; c-default + full stderr, so every MFPICK/MFPRES record): population 8089, movers 0, asymmetric 0.
- NOT run by the coordinator: the `--arms start` arm and the deny arm `-fno-long-lookaround-dfa` (the design's gate names both; the lane's own validation carries them).
- equiv's own off-corpus probes: 185 BASE/SUBJECT pairs (37 patterns x 5 arms: --features all, -e utf8, --engine=vm, -fno-req-run, -fno-req-byte), 0 differ; trace pair 111 pairs (rx.c + MFPICK/MFPRES/CANDTRACE stderr), 0 differ.

## PROBED-AND-HELD (consolidated)

- Equivalence (2b): the single-writer argument for pspans, the one-bit distinct members, the arena-zeroed run term (old -1 == new -1), index safety of the gate / landmark maxoff[] / pick-shadow `(x+1)%nm` arms; (2a) the same state and class expressions, the complement, dead edges. 592 compiles.
- Joiner inventories: stay (14 tr-compare hits classified), entry byte (9 routed of 9 in BASE; 4 builder writes; 1 preds[] read), run test (2 pcrec sites routed; 3 kit-side).
- Plants: S4610 (codegen fixture red, SILENT-MOVE; harness 141/28), S459 (LOUD kit refusal, as its header says; anchor once), V1/V2/V3 (all detected; see CHECKS-1/2). REACH on both rows prints on the unplanted compiler only.
- Anchors: S01, S78, S614, S72, S1101, S1102, S3048, S3412, S459, S4610 each occur once at SUBJECT; no row quotes a removed line except S459 (re-anchored). m6read_check_sab_anchors.py PASS.
- Re-pins: rxtsource +1 block / +4 lines / C3 PASS +4 / VERIFIABLE +4, d3 compiles +1 in all four cells, the manifest +1 row (hex = `.*=.*`, line 365) = exactly one new 4-case block; the four expectations agree with libpcre2 10.46.

## By-id completeness

CLOUDPOP-1 FIX-NOW; GENFORM-1 FIX-NOW (comment) + PLAN (route); GENFORM-2 DOC; GENFORM-3/EQUIV-1 DOC; GENFORM-4 NOTED (+ design DOC); GENFORM-5 NOTED; CHECKS-1 DOC; CHECKS-2 REJECTED; CHECKS-3 NOTED; CHECKS-4 FIX-NOW (text).

Verdict proposed: the subject is answer- and byte-identical as claimed. It may land once CLOUDPOP-1 (required: make test is red without it) and the small text fixes are on the branch.

## Lessons for the guide

1. A joiner census "by shape" (`tr[..] == state`) misses spellings that go through a local (`int nx = ...tr[c]; if (nx == s)`). The joiner question should grep the local-variable form too (`t == p`, `nx == s` after a `tr[` load), or name the question in words and grep the COMMENTS that state it (scanedge.c's comment named cand_from_escapes outright).
2. For a row whose plant makes ALL readers of a primitive wrong at once, the coordinator should also build one plant per reader at setup (the r233 per-arm rule applied to a primitive's readers). This round's three single-reader plants took about 1 minute and settled CHECKS-1 and CHECKS-2 without a verifier.

## Manager's ruling (2026-12-18)

Every disposition RULED AS PROPOSED: FIX-NOW CLOUDPOP-1, GENFORM-1 (comment; the route is a PLAN ride-along on register row 52), CHECKS-4; DOC GENFORM-2, GENFORM-3/EQUIV-1, CHECKS-1; NOTED GENFORM-4/5, CHECKS-3; REJECTED CHECKS-2. Fix lane fliprefx (sonnet) on lane/fliprefx off lane/flipref. The queued make test/mech at 481660a5c were cancelled (known red on CLOUDPOP-1) and re-queued by the fix lane on its tip. Process changes 1-3 ACCEPTED into the pcrec-critic skill (sections 3 and 4). Remaining identity arms (2a deny; 2b start, deny) finish in the flipref lane's detached sweeps before landing.
