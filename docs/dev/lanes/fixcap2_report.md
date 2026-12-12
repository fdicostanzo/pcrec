# Lane fixcap2 report: review r228 applied to the fixcap stage-1 design (rev 2)

Lane fixcap2, 2026-12-12, opus. Branch lane/fixcap2 cut from lane/fixcap at 1f9f3ef81. Design and measure only: no
edit under `src/`, `cli/`, `lib/`, `memfn/src/`; nothing timed. Deliverable: `docs/design/dfa_engine/fixcap_design.md`
rev 2. Instruments (all under `docs/design/dfa_engine/dfa_captures/`): `fixcap_fact.py` rev 2, `fixcap_hand.tsv`
re-derived, new `fixcap_selftest.tsv`, `fixcap_witness.tsv`, `fixcap_regimes.py`, `fixcap_gatearm_out.tsv`;
regenerated `fixcap_census_out.tsv`, `fixcap_summary.txt`. New record: `docs/dev/lanes/fixcap_rulings_record.md`.
Review: `docs/dev/reviews/2026-12-12-r228-fixcap.md` with its "Manager rulings" section (session 156).

## Disposition table

One row per r228 item; "applied where" names the design section (rev 2) or instrument.

| item | disposition (as ruled) | applied where |
|---|---|---|
| A1 | FIX-NOW | 2.1: `tracked (read: delivered)` is the first row; `dead` reads the SAME per-node predicate as `pcrec_has_live_capture`, both arms (`A_REP{0,0}` prune and `A_CALL` delivers); 2.3 derives `PF_KIND_LIVE_CAPTURE` from the record (closes A1 by construction); 4.5 witnesses: deliver_forms `selfcall`/`sitecall`/`flatcall` (stay VM, NCAPS 6, listing `tracked (read: delivered)`) and `plaincall` (stays DFA NCAPS 2) as U3 listing and U4 route witnesses; sabotage (9); U3 gate |
| E1 | FIX-NOW | `fixcap_hand.tsv` re-derived FROM THE 2.1 TEXT (each endpoint on its own, canonical spelling, one value per group): the 8 utf8 rows now S+1..E-1, the two `(?<*..)z` rows S+0..S+1, the three `\10`/`\12` rows one value per group; witness subjects added; 3.2 re-counted (456 admitted / 156 width / utf8 26); 4.5: `(?i)x(k)y` is an ADMIT witness with a Kelvin subject, the decline witness is `(?i)k(a)k` |
| E2 | FIX-NOW | `fixcap_fact.py`: the text normalisers are gone; possessive, atomic, `\G`, multiline, lookaround read by a parser subclass at their real positions; a per-node caseless bit (inline `(?i)` reaches the fold-width arm); `.rxt` flag `u` no longer read as utf8; every repro of SOUNDNESS-2 / FIDELITY-3/4 in `fixcap_selftest.tsv` (19 rows, 0 FAIL); 3.1 step 2 |
| E3 | FIX-NOW | 2.1: THE CANONICAL SPELLING ("S when S-fixed, else E", per endpoint; also in the facts_listing hunk, 4.6); the repeat rule stated per position with the zero-width-body rule (the model's wider reading); worked examples corrected (`foo(bar)` S+3..S+6, `(a|bc)d` admitted S+0..E-1, the width example is now `(a|bc)(d|ef)`); 2.1a listing sample `g1=S+3..S+6` |
| E4 | DOC | 3.4 re-quoted from the committed output (738 rows, 294/426, 197 of 487, 208, 48, 35/141/164, 340 patterns); 3.3's split is now 26 walked + 32 hand (the re-derived hand table admits 32); section 8 "197 of 487" |
| E5 | DOC | 3.5's R7 table: the J1 row split into a pcrec row (52-63 states, goto form, no classes/cells printed, bound 1,701) and a spike row (68-94 states, 21-27 classes, up to 2,350 cells) |
| E6 | FIX-NOW | `fixcap_fact.py` oracle: exhaustive set over the pattern's own literal bytes first (utf8 specials in it), fold partners in the AST sampler, three match loops per subject (`step`, PCRE2's real global loop with the NOTEMPTY_ATSTART / ANCHORED retry, anchored at every position); per-arm mutants `alt`, `count`, `utf8w` committed beside `shift` (all red); 3.1 step 3, 3.2 |
| E7 | FIX-NOW | `fixcap_witness.tsv` + `fixcap_fact.py witness`: one libpcre2 witness per tracked reason (5 red, 3 conservative, all as expected); `repeated` stated as a guard (unreachable as first-met reason today); 4.5 sabotage (8) lookaround; start-reset has its libpcre2 witness but no pcrec row while `\K` is refused (stated) |
| S1 | FIX-NOW | 4.2 site 14 and U2: the FILL GATE is a writer parameter per caller (the anchored loop is ungated today); 4.3's artifact-level table splits `none` (search fill only) from `unset-loop` (anchored caller with `ncaps == 1` included) |
| S2 | FIX-NOW | section 1 (today's never-match DFA artifacts with live groups); 4.3 `unset-loop` row covers never-matching artifacts (today's bytes); 4.5 manifest population = every captures-on artifact the DFA emitter writes, with a `today` arm (D75 dead + 13 capture-bearing EMPTY_MANIFEST); 4.2 site 27 names :3552; sabotage reach lines name reachable sites only |
| S3 | FIX-NOW | 4.5: the manifest keyed by (pattern, option arm); three arms with the gate that reads each; the gate arm produced at the gate's own options by `fixcap_fact.py gatearm` and oracle-checked there; the std1 refusals and model-unread rows printed and floored by the gate |
| S4 | FIX-NOW | 4.5 re-pins: `run_anchored_match.sh` §3 (pin kept, premise re-worded), `run_nomatch_caps.sh` (count split by fact value, admitted witnesses join), `run_codegen_tests.sh` [M4.4] (R2), `run_anchored_diff.sh` §2 (admitted witnesses) |
| S5 | FIX-NOW | 4.5 sabotage (6) reach = `run_anchored_diff.sh` §2's admitted witnesses; (7) reach = one gate line compiling each census-arm pattern under the lever and asserting today's route |
| S6 | FIX-NOW | 4.1 (`--engine=vm` WHY moves to "--engine=vm" for admitted patterns), 4.5 (the four IR goldens and recursion identity's `--engine=vm` axis), 4.6 (match_api §6.3.3 hunk), section 7 (folded into `fixcap-why-offset`) |
| S7 | FIX-NOW | 4.3: the existing `-fcomments` block stays ONLY on the `unset-loop` shape (where it stays true); `per-group` lines carry no comment; no abi event; U2/U4 check the `-fcomments` bytes |
| S8 | FIX-NOW | 4.2 "NAMED DEVIATIONS": RF-7 and RF-4 skipped with their return triggers, RF-6's condition met and named, register row 19's walkers join U2; site 26 row (:3315 switches ERASE -> PRODUCT; the group-free lookaround class builds a checker product; U4 witness `(a)(?=b)`; section 6 R1 prediction); :3965 vs :3968 corrected |
| S9 | FIX-NOW | 2.1 COST: O(n), memoised width + two running-sum passes, run at E1 and E2; U3 growth check under `scripts/watchdog` (`(a)` x 2k..16k, per-doubling ratio vs x2) |
| S10 | PLAN (ruled) | 2.2 "THE FOUR WIDTH DERIVATIONS" paragraph (names the four, why stage 1 does not unify: one byte reader, D77); register row text below (Build units) for the manager to write into architecture.md at landing |
| S11 | FIX-NOW (derivation) + PLAN (unlocks) | 2.3: `PF_KIND_LIVE_CAPTURE` derived from the record, the agreement check not built, `pcrec_has_live_capture` keeps callout.c's subtree reader and becomes the shared per-node predicate; U3 gate (one census: derived bit = today's predicate). Unlock row texts below (Build units) |
| R1 | FIX-NOW | 4.6: match_api §5.4¶3, §6¶3, pattern_language §4.5¶1, tuning §2.11 `--engine` row, the guide line and README; the list is now FOUND BY GREP (the command is in 4.6) |
| R2 | FIX-NOW | 4.5: `run_codegen_tests.sh` [M4.4] (D42 item 2's own check on `a(b\|c)+d`, admitted E-2..E-1) rewritten in U4; selftest row |
| R3 | FIX-NOW, resolved by the manager under D195 | 4.4 "NO PUBLIC DENY": the test-only lever, no public flag; the D195 trigger, the accepted note's third outcome, D206 (2)'s precedent and the kill-switch gap stated as record, not as a question; section 7 |
| R4 | FIX-NOW, the manager's wording choice | section 7: proposed wording = WHY names the first TRACKED group (keeps match_api §6.3.3¶2 true, no ¶2 hunk; 40 declined patterns move) |
| R5 | FIX-NOW | header "EARLIER ROWS": [CAP-SPAN], [CAPS-KNOWN], D142 / [CAPTURES-DFA-MB], D163 add. 3 cited; which close or narrow at U4; D142's x1.13 / x1.00 and M-B's caveat in section 6's predictions; 2.1a places the anchor table as an instance of partial evaluation |
| R6 | FIX-NOW | 4.5 and U4: `FILEPIN` (D207) and `ABASEPIN` (D136 add., [RECID-A]) re-pinned at U4; `ELIDED_PATTERNS` stays the four D75 shapes |
| R7 | FIX-NOW | 4.4 OBSERVABLE: D46 met by `RX_ENGINE` because the stage-1 choice is binary; register row 7a discharged for stage 1, its event the finish stage; the listing is advisory, a test surface only |
| R8 | FIX-NOW | 4.1 OVERFLOW (today's fallback to the VM); section 7 `tag-cap-dial` (not applicable at stage 1, owner confirmation carried to the finish-stage design); header ORIGIN (add. 5's observation); section 6 (add. 4's probe moot) |
| R9 | ruled: D186 governs | section 6 LANDING: an all-parity outcome LANDS, stated before data, the reason cited as the manager's reading |
| R10 | DOC | 4.1 GIVE-UPS (D158 ONE_WAY; [GIVEUP-DIFF]'s direction check against the lever) |
| R11 | ruled: cite the record | header RULINGS RELIED ON cites `docs/dev/lanes/fixcap_rulings_record.md`. FINDING: the ruling says the record is on the lane branch at f12525f8b; it is NOT (that commit carries the design and instruments only; `docs/dev/lanes/*_rulings.md` is gitignored). This lane committed a verbatim copy of worktrees/fixcap's rulings file under a non-ignored name (see Questions) |
| M1 | FIX-NOW (ruled with M5) | section 6 GRAIN: cells are SETS (source x encoding x regime x length), the grain x1.044 was measured at |
| M2 | FIX-NOW | section 6 frozen rule rows 0-6 (void window, not-reached, SLOWER on both role-swapped passes, inconclusive re-run then SLOWER, a pooled regime cell for the equal-small-loss case, utf8 advisory); NARROWING paragraph (per-artifact admission; R4 losses not traded against R2/R3 gains) |
| M3 | FIX-NOW | section 6 regime table's population column from `fixcap_regimes.py` (31 empty-matching: R6 only; 425 with a filler; 112 R3-reachable; 32 prefilter `none` today, their own advisory set); R4 names the `--anchor-explicit` position form |
| M4 | FIX-NOW | section 6 row 5: utf8 cells ADVISORY with their own A/A band |
| M5 | FIX-NOW (ruled with M1) | section 6: 27 set cells + 6 pooled + 6 A/A + 1 positive control = 40 cells, about 53 min at quick budget 20 s, two passes; WINDOW COUNT fixed before data: one window plus at most one re-run window |
| M6 | DOC | section 6 ARMS: a gate not an attribution; the `--no-captures` DFA as an informational decomposition arm; both arms `--features all` |
| M7 | DOC | section 10 Q1 (the floor's regime), Q2 (A/A null control and the -O0 positive control), Q3 (manifest hash pinned with the frozen rule) |

## Design summary

- THE FACT (2.1): per group, first row wins: `tracked (read: delivered)`, `dead` (the same per-node predicate as
  `pcrec_has_live_capture`, both arms), `fixed` (each endpoint on its own a fixed byte offset from S or E,
  canonical spelling S when S-fixed else E), `tracked (reason)`. O(n). Home `facts.def` E1 (2.2); the E2
  invariance re-derives it; `PF_KIND_LIVE_CAPTURE` is now DERIVED from it (2.3).
- THE DFA CONSUMER (4): admitted patterns take `RX_ENGINE "dfa"`; the parameterised writer (RF-3, fill gate per
  caller) reads a two-level declared table (`none` / `unset-loop` / `per-group`, then `dead` / `span`); today's
  never-matching and dead-group artifacts keep their bytes; no new comment block, no abi event expected. RF-2
  (+K188) first. Named deviations from the accepted note: RF-7, RF-4 not built (return with the finish stage),
  RF-6's condition met. `--engine=vm` WHY moves; D158 ONE_WAY stated; overflow takes today's VM fallback.
- OBSERVABLE / FORCEABLE (4.4): D46 met by `RX_ENGINE` (binary at stage 1; row 7a deferred); one test-only lever,
  no public deny (D195, resolved).
- CHECKS (4.5): the manifest has three option arms (census, gate, today) each read by its gate at its own options;
  re-pins and rewritten checks found by grep; 9 sabotage rows with reachable reach lines.
- TIMING (6): set-grain cells, frozen rule rows 0-6, one window fixed before data, all-parity lands.
- VM CONSUMER (5): designed, deferred (D77), reads the same record.

## Population

All from this tree. The census: box-queue job `100-main-fixcap2-census` (OWNER main), green, `make -j16` plus
`eval_pcensus.py`, 8,242 compiles over 6,508 patterns, wall 30 s; its `census.tsv` is byte-identical to lane
fixcap's (`cmp` printed nothing). Then, each command from design section 11:

| number | value | command |
|---|---|---|
| captures-only rows | 820 (798 corpus, 22 bench) | `fixcap_fact.py census` (stderr) |
| admitted | 456 (446 corpus / 10 bench; 430 byte / 26 utf8; 424 walked + 32 hand) | `fixcap_fact.py summary` |
| declined | 364: unset-path 205, width 156, read 3 | same |
| declined with a fixed group | 50 | same |
| vs rev 1 | +8 (1.8 %; the eight utf8 hand rows, E1) | diff of the two `fixcap_census_out.tsv` |
| oracle | 456 checked, 1,330,764 subjects, 1,535,576 matches (step 446,061; PCRE2 loop 447,301; anchored 642,214), 0 mismatches, 0 unwitnessed | `fixcap_fact.py oracle` |
| controls | shift: 1,535,576 mismatches on 456/456; alt: 60 of 62 changed rows red (survivors `(?:()\|a)+b`, `(?:a\|()\|b){9,}c`, priority-correct); count: 9/9 red; utf8w: 1/1 red | `PROTO_SAB=... ` (section 11) |
| witnesses | 8 of 8 as expected | `fixcap_fact.py witness` |
| selftest | 19 rows, 0 FAIL | `fixcap_fact.py selftest` |
| gate arm | 56 option-bearing rows: at defaults 31 admitted, 13 declined, 12 unread; 23 rows change value, verdict or readability; oracle on the 31: 28 checked (3 refused by libpcre2 at byte), 112,842 matches, 0 mismatches | `fixcap_fact.py gatearm`, then `oracle`; the join: `python3 - fixcap_census_out.tsv fixcap_gatearm_out.tsv` comparing (verdict, groups) by pattern (lane scratch, printed 23 lines) |
| regimes | 31 match the empty subject; 112 carry an unbounded quantifier; 77 start `^`/`\A`; 152 end `$`/`\z`/`\Z`; prefilter today: hybrid 424, none 32 | `fixcap_regimes.py` |
| residual (738 measured) | layer 1 398/550; mixed 46 (48/61); none 294 (426); layer 3 197 of 487 resolvable; 204 patterns / 290 groups need a finish; cuts 208; 48 text-after-cut; windows 35/141/164 | `fixcap_fact.py residual` |
| WHY movers (section 7 wording) | 40 declined rows whose first group is resolved (37 at rev 1) | awk over `fixcap_census_out.tsv` (section 7) |
| predicate population (3.5) | unchanged: the rev 2 model re-walks the 52 rows identically | `fixcap_pred.py rows` + `census`, diffed against rev 1's block |

Not re-measured by this lane (cited): the std1 refusal count (about 211 of rev 1's 448, r228 MEASURE-6, measure lens
`measure/comp.py`): it needs about 500 compiles, a queued sweep the brief did not include.

## Build units

U1-U5 as design section 9, changed by rev 2: U2 carries the fill gate per caller, the anchored loop, the
`-fcomments` bytes in its identity sweep and register row 19's emit_dfa.c walkers; U3 carries the shared per-node
predicate, the derived kind bit (one census), the delivered witnesses, the three manifest arms, the growth check and
sabotage (1)-(4), (8), (9); U4 carries the two-level table, the lever gate line, `FILEPIN`/`ABASEPIN` re-pins, the
rewritten checks of 4.5, the grep-found spec hunks and the timing check.

REGISTER ROW TEXT (S10, PLAN; the manager writes it into docs/dev/guide/architecture.md part 3 at landing; number
taken then):

| # | remodel | shape (rule) | where | event that carries it | size, gate | deletes | status |
|---|---|---|---|---|---|---|---|
| (next) | one per-node width primitive with a UNIT column (characters, encoded bytes; the encoding descriptor its declared input) | One question, one primitive | mrl.c `cwmin_walk`/`cwmax_walk` (characters); callgraph.c's published `minw`/`cwmax` on `A_CALL`; kset.c `pcrec_width_walk` (E3 `width` fact); src/facts `group_offsets`' private byte-width walk (fixcap_design.md 2.2) | a second byte-width reader (first candidates: [DFA-WIDE]'s end-minus-width landing; the finish stage consuming fixcap_design.md 2.1a's internal-cut anchor, `lo != hi` of the same primitive) | M, no-mover (each reader's value unchanged: byte identity) | the private byte-width walk in `group_offsets` | open (proposed by docs/design/dfa_engine/fixcap_design.md rev 2, r228 S10 PLAN) |

PLAN ROW TEXTS FOR S11's UNLOCKS (each with its trigger; for the manager to file under [ENG-TDFA] or as he sees
fit):

1. [GROUP-DEMAND]'s `demanded` input lands as a COLUMN of the per-group `group_offsets` record (`to_find =
   demanded - resolved`), never a second per-group table. Trigger: [GROUP-DEMAND] chartered.
2. The VM consumer (fixcap_design.md section 5, U5) and `vm_count_slots` read the same record for "no SAVE for this
   group"; the two `rmin == 0 && rmax == 0` spellings (atomic.c and emit_vm.c) become one reader of one record.
   Trigger: section 5's compile-census trigger fires.
3. The per-node width primitive's `lo != hi` IS 2.1a's internal-cut anchor: the register row above. Trigger: the
   finish stage consumes `boundary` rows.
(The fourth unlock, the dead fill and `emit_dead_group_fill`'s gate as one table read, is done inside U4: 4.3.)

## Timing check

Design section 6, restated at set grain (M1/M5): 27 set cells (regime x length x corpus-byte / bench-byte / utf8;
9 utf8 cells advisory), 6 pooled byte regime cells, 6 A/A cells, 1 positive control (OLD -O2 vs OLD -O0) = 40 cells,
about 53 min at the bench's quick budget (20 s per arm per cell, two role-swapped passes). WINDOW COUNT fixed before
data: one bench window, plus at most one reserved for row 3's re-runs. Frozen rule rows 0-6 (void window; not
reached; SLOWER on both passes at NEW median > OLD median + OLD IQR and > x1.044; inconclusive re-run then SLOWER; a
pooled regime cell; utf8 advisory; otherwise not SLOWER). Landing passes iff no byte cell and no regime is SLOWER; an
all-parity outcome LANDS (the manager's reading, R9). Predictions before data: R1/R5 parity (the group-free
lookaround class may move either way: PRODUCT vs ERASE lowering), R2 faster (D142's x1.13 dense, shrinking for
short matches), R3 faster, R4 THE RISK, R6 parity to faster. Nothing timed by this lane.

## Questions for the manager

- R11 record (reply either way): the ruling says R1-R7's record is on the lane branch at f12525f8b. It is not:
  `docs/dev/lanes/*_rulings.md` is gitignored and that commit carries only the design and instruments. I committed a
  verbatim copy as `docs/dev/lanes/fixcap_rulings_record.md` (not matched by the ignore glob) and the design cites
  it. Leaning: keep it (it is the only committed record); if you prefer a decisions addendum or a plan note instead,
  the copy is one `git rm` away.
- `fixcap-why-offset` wording (yours, answer-free): proposed "WHY names the first TRACKED group" (section 7);
  reply with the wording you rule so the design's section 7 can drop "PROPOSED".
- The std1 refusal count of the gate arm is cited from r228 (about 211 of 448), not re-measured: a queued sweep of
  about 500 compiles at the gate's options would pin it for rev 2's 456; worth queuing before the build go, or left
  to U4's gate (which prints it)? Leaning: leave it to U4's gate.

## STATE AT HANDOFF

STATE: done. Branch lane/fixcap2: d729d0320 (instruments WIP), 5104cb20e (design rev 2, summary, rulings record),
then this report's commit. Rulings file `docs/dev/lanes/fixcap2_rulings.md`: empty at every re-read (launch, before
each commit, before this report): last R-n applied: none. Runs: the census job `100-main-fixcap2-census` green (read
from its done record); the oracle, controls, witnesses, selftest and gate-arm oracle ran in the foreground or as a
16 s background run in the lane scratch (`/var/tmp/pcrec-pcrec/scratch/fixcap2/`); nothing owed; no job left in the
queue. `make test-plan-lint` and `make test-spec-history` pass on this tree.

OWED: none
