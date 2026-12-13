# u3fix — review r232 (u3flip) fixes (2026-12-13, lane u3fix, opus)

Branch `lane/u3fix` off 421eb77c4 (u3flip's tip with lane/u3ctxtri, lane/u3reachtri, lane/u3cmp merged; all
four are ancestors of the tip). The file name was used by an earlier u3fix lane (2026-11-08, [XARCH-DEV]); that
report stays at `f8cd86c33:docs/dev/lanes/u3fix_report.md` (its history-index line now says so).

## Fixes by id

| id | disposition | commit |
|---|---|---|
| F1 | FIX: run_lever.sh's harness arm under `-fno-long-lookaround-dfa` (REACH pin stays on the default); sweep.py's second BIN is the deny, dead "product" alias removed; `make test-restart-sweep` runs default + deny; `make test-lookaround` runs run_lookaround_diff.sh a second time with `LOOK_FLAGS=-fno-long-lookaround-dfa` | c3a0828d9 |
| F2 | FIX: run_core_tests.sh pins normalized hashes (abi number normalized) of the deny's and `-fprefilter`'s artifacts of `(?<=ab)c`, `(?<=a\|bc)c`, from BASE b95e667b9's DEFAULT; the yield row checks one program (RX_ENGINE "vm"); run_decline_pins.py's pf arm and w-yield compare against the deny's `-fprefilter` compile | ee09e5f77 |
| F3 | FIX: the `-fprefilter` refusal floor's measured count recorded beside it (tests/axes/run_axes.sh): 70950 on the base b95e667b9 AND the flip tree (the product row yields to `-fprefilter`); floor kept at 12000 | ebecf44e4 |
| F4 | FIX: run_lookaround_diff.sh counts site pins only when `LOOK_FLAGS` is empty | c3a0828d9 |
| F5 | MANAGER's (inbox line at landing) — not done here | — |
| F6 | FIX: reasons beside the lowered pins (d3_floor.tsv c-default provenance; manifest_s3_dfa.tsv's 2026-12-13 line names `\b(?:(?<=bc)d\|w)` vm->dfa) | ee09e5f77 |
| F7-F9, F11-F14 | spec hunks (below) | 694f4ecbe |
| F10 | compliance-refresh: the `(?=...)` annotation's stale claim corrected | 1687dd3c7 |
| F15 | RULED (a): abi stays 116 | a682544de, 5638f91dd |
| F16 | (a) match_api §6.3.7¶6 "under `--engine=vm`"; (c) `--help` dials wording, cli §1.18¶1; (d) limits §3.3.4a¶3 CLI refuses 0; (b) moot under F15 (a) | 694f4ecbe |
| F17 | the two live-instruction texts (run_lookaround_diff.sh header, tests/lookaround/NOTES.md run_product_emit) | c3a0828d9 |
| F18 | orientation text (d27_restart/CLAUDE.md, src/parse CLAUDE.md/NOTES.md, tests/lookaround CLAUDE.md/NOTES.md) | c3a0828d9 |
| F19-F21 | PLAN (re-bench cells, manager); tuning §2.57¶3a names the three CLASSES now | 694f4ecbe |
| F22 | PLAN (Boonies row, manager) — not done here | — |
| RETIRE trade line | length-8 libpcre2 10.46 sweep of the NINE longest-body EMPTY_MANIFEST lookaround members (six asked; ties at the cut took nine): 0 matches each over 488,281..19,173,961 subjects; control `(?<=foo)bar` matches. Verdict beside the manifest (run_dfa_stamps.sh); tool `u3fix_evidence/sweep8.c` | ee09e5f77 |
| FREEZE: u3ctxtri | already on the base (ancestor); its ctxnode_route.tsv checked by tests/ucp/run_ctxnode_tests.sh (Checks run) | base |
| FREEZE: u3reachtri | already on the base; owed S3405 + full run_prechecks.sh run (Checks run) | base |
| FREEZE: u3cmp / K190 | FIXED at the class level (below) | 5792c7e8a, 6a66f1641 |
| FREEZE: u3cmp SPEC-SILENT x4 | tuning §2.32¶1 row 2 (V1 spellings, V3 capture/call/recursion, V4 repeat's decline stamp), limits §3.3.4a¶1 (V2 `{0}` sections) | 694f4ecbe |
| FREEZE: VARIANT_PINS | re-pinned WHOLE (all ten cells) from one `--variant all --bases byte,utf8 --emit-pins` run on 694f4ecbe (box job 100-main-u3fix-floorsmeas: a == b, 0 movers, red on tag floors only); 80 leaves lowered, 90 rose (corpus +124 rows), manifests unchanged. Reasons beside the pins: emit-ir-auto's VM tags fall into `refused` (a hosted lookaround makes the artifact DFA; plain/byte tags -681, refused +805 = 681 + 124); lowered-cap stderr leaves bisected vs b95e667b9 (159 movers, lookarounds no longer hit the lowered VM code cap); the one-row `refused-vm`/`stderr-vm` fall NOT bisected further (the bare-pattern `--engine=vm` replay found 16 text-only movers, rc unchanged) | e37fd7e6a |

## K190

The class: every name selection gives (RX_ENGINE_WHY, `--engine=dfa`'s refusal, island_refuse's VM-excluding
refusals) is read through ONE predicate, `dfa_excludes_node` (src/opt/select_engine.c): a node excludes the DFA
when its own engine answer lacks the DFA, or — in the attempt form only (a BOT node outside the lookaround
bodies) — when it is a product lookbehind (attempt-look's own node). The WHY walk's separate product-record merge
is deleted. Text only: no engine moves (S4530's plant keeps every RX_ENGINE; base vs fix below).

Ruling R-1 (keep the full class) applied: checkers.md's r135 example sentences are amended in place ("SUPERSEDED
by K190"), and run_core's attempt-look block's 3 moved rows carry a one-line reason each. The compiles R-1 asks
for (default `--engine=auto`, base = a682544de's build, fix = this branch):

    base ^(?=ab)a(?<=ab)  :: RX_ENGINE "vm"  RX_ENGINE_WHY "(\?=...) at pattern offset 1"
    fix  ^(?=ab)a(?<=ab)  :: RX_ENGINE "vm"  RX_ENGINE_WHY "(\?<=...) at pattern offset 8"
    base (?<=ab)c\K       :: RX_ENGINE "vm"  RX_ENGINE_WHY "(\?<=...) at pattern offset 0"
    fix  (?<=ab)c\K       :: RX_ENGINE "vm"  RX_ENGINE_WHY "\\K at pattern offset 8"
    base (?<=ab)c(?=d+)   :: RX_ENGINE "vm"  RX_ENGINE_WHY "(\?<=...) at pattern offset 0"
    fix  (?<=ab)c(?=d+)   :: RX_ENGINE "vm"  RX_ENGINE_WHY "(\?=...) at pattern offset 8"
    base/fix ^(?<=ab)c(?<=bc) :: "vm", "(\?<=...) at pattern offset 1" (unchanged: the first lookbehind IS the excluder)

The newly named node is the real excluder; the formerly named one is not (fix, `--engine=dfa`):

    ^(?=ab)ab        rc=0 compiles   (the hosted lookahead does not exclude)
    (?<=ab)c         rc=0 compiles   (the hosted lookbehind does not exclude outside the attempt form)
    c(?=d+)          rc=1 "(?=...) requires the VM engine, which --engine=dfa excludes (pattern offset 1)"
    ^(?<=ab)c        rc=1 "(?<=...) requires the VM engine ... (pattern offset 1)" (attempt form)
    (?<=ab)c\K       rc=1 "\K requires the VM engine ... (pattern offset 8)"
    (?<=ab)c(?=d+)   rc=1 "(?=...) requires the VM engine ... (pattern offset 8)"
    ^(?=ab)a(?<=ab)  rc=1 "(?<=...) requires the VM engine ... (pattern offset 8)"

Tests: run_core_tests.sh's K190 block (9 witnesses + `\Kbar`, a deny control and a `-fno-ctx-node` control, plus
2 RX_ENGINE_WHY stamp rows: 14 checks). Sabotage S4530 (`S4530_why_names_hosted_lookaround.sh`): the walk forced
to count product lookbehinds everywhere; REACH `(?<=foo)\Kbar --engine=dfa`; planted: 14 core fails, RX_ENGINE
unchanged. Spec: cli §1.13¶1, tuning §2.32¶1 row 2. known_issues.md: K190 FIXED (5792c7e8a) — main has its own
OPEN K190 entry, so the landing sees a trivial conflict (keep the FIXED one).

FOR THE MANAGER (not edited, D27): docs/design/checkers/checkers_d27_extract.md (P10) still says the WHY names
"the earliest DFA-excluding or product node" with a `(?<=...)` example; the blinded lane's extract wants the K190
wording. tests/checkers_d27/ untouched.

## Spec hunks

Each checked by one compile on this branch (quoted in 694f4ecbe's working notes, summarized):
- F7 tuning §2.32¶3: `(?<=a)b` is "dfa" under `-fno-ctx-node` alone and "vm" with `-fno-long-lookaround-dfa`;
  attempt-form `^a(?<=a)b` is "vm"; the island refusal named.
- F8 `--list-axes` seed/primed row: "reached by default, not under -fno-long-lookaround-dfa" (src/dump/axes_dump.c).
- F9 lib/pcrec.h PCREC_NO_CTX_NODE comment; cli §1.18¶1 lists `-fno-long-lookaround-dfa` among engine-changing flags.
- F11 limits §3.1¶5 qualified for VM compiles; tuning §2.57¶2 "answer-identical as answers, not as give-ups"
  (`(?<=a{1,254}b)`: "dfa" by default, "vm" `declined-nullable-default` under the deny).
- F12 tuning §2.35¶1a examples under the deny (`x{1,5}bar(?=baz)` clamped/handoff; ` (?=the)` adaptive-dense).
- F13 pattern_language §4.5¶1 points at §2.32's lowering table (`(?=.{0,5}b)a` rc=0; `(?=.*b)a` refused under `--engine=dfa`).
- F14 cli §1.9¶7: the island refuses at the hosted lookaround's own offset (`\bc(?=ab)` at 3, `(?<=ab)\bc` at 0).
- F16 (a)(c)(d) as in the table (`--max-...=0`: "wants a positive integer below 2^64 (got '0')"; default
  `626172@0` vs `--engine=vm` `666f6f626172@3`, HANDOFF "-3").
- F19-F21 tuning §2.57¶3a: the three slower CLASSES.
- u3cmp V1 `(?*abc)z`, `(?<*ab)z`, `(*plb:(?:ab|cd))x`: "dfa" selected. V2 `(?<=(?:a{30000}b{35535}){0}x)y`: "dfa"
  selected. V3 `^(?!)(?<g>a|ab)|^(?&g)c$`: "vm", WHY capture group at 5; `(?(DEFINE)(?<d>x))(?<=ab)(?&d)`: "dfa"
  (a spliced call does not exclude). V4 `(?=a)*+ -fno-ctx-node`: "vm", `declined-nullable-default`.

## abi

F15 ruled (a): abi stays 116. Readers found by grep for 116 and 117 (D94): src/gen/emit_dfa.c
PCREC_ARTIFACT_ABI; match_api.md §1 guard (3 lines), §6 rx_info row, ¶17; run_codegen_tests.sh ABI_EXPECT;
S693 BEFORE/AFTER; abi_changelog's 117 entry removed. Identity gate (A)/(B) (run_recursion_identity.sh
FILEPIN/ABASEPIN) re-pinned first at a5d3b4417 (u3flip 4a, the flip at 116), then self-pinned at 694f4ecbe
(this branch's last src commit, K190's WHY text) — the manager re-pins to the landing merge. Re-run:
regen_pins.py (once, report read), make test-codegen (Checks run).

## Checks run

All on this branch; heavy ones under `scripts/boxlock run` (one chain, `lightchecks.sh` in scratch) with gnutimeout:

| check | verdict |
|---|---|
| `make strict` | clean |
| `scripts/regen_pins.py` (once; report read) | `SUMMARY: lost=0, problems=0`; pin files vs HEAD: no diff |
| `make test-codegen` | rc 0 (identity gate (A)/(B) self-pinned 694f4ecbe) |
| tests/ucp/run_ctxnode_tests.sh | rc 0 |
| tests/core/run_core_tests.sh | rc 0 (K190 block 14, attempt-look 22 byte-identical but the 3 WHY rows) |
| run_lookaround_diff.sh, default pass / `LOOK_FLAGS=-fno-long-lookaround-dfa` pass | rc 0 / rc 0 |
| d27_restart/run_lever.sh (deny arm) | rc 0 |
| run_decline_pins.py (under boxlock) | 156 passed, 0 failed (A=14 B=47 C=7 admit=26 yields=47) |
| run_sabotage_matrix.sh S3405 S4530 | rc 0 (both caught) |
| tests/codegen/run_prechecks.sh (full) | first run 1 red, `[3.1r] (?<=xyz)ab` RX_REQ_RUN "6162@1" (the DFA's; red on the base too, a VM witness the flip moved): the row now compiles under the deny (51a2b1040); re-run 407 passed, 0 failed |
| harness_levers_check.py | PASS (9 rows, 5 plants red) |
| m6read_check_sab_anchors.py | every runner plant applies |
| start_readers_check.py | PASS |
| `make -s test-plan-lint` / `make -s test-doc-lint` | 0 failed / doc_census DONE rc=0 |
| compliance_section.py --check / --check-annotations | PASS (144 rows; 93 records) |
| REACH_ONLY mech probe, every row (box job 100-main-u3fix-reach) | RED: 1 row unreached, S4022 (its POP probe matched the attempt-look row without the want field 5792c7e8a added): fixed (6022dc455); S4022 re-probe under the lock: `mech-reach-only: DONE rc=0 rows=1 reached=1` at 51a2b1040; the whole probe is re-queued (100-main-u3fix-reach). Totals: rows 1716, reached 989, declared-unreached 16, no-probe 709 |
| emit_sweep vs a5d3b4417 (box job 100-main-u3fix-sweep) | GREEN by its check: asymmetric 0 everywhere; movers c-default 11, c-vm 11, emit-ir-vm 11, facts 12, emit-ir-auto x3 arms 11 each, all K190 WHY text on patterns holding a lookaround (`(?<=foo)\\Kbar`, `(?<=foo)(?>bar)`, `^(?:(\\((?=.)...(?1)...)` ...); dumps 1 (`--list-axes`, F8). A first run vs e4117230d (the brief's ref, abi 117) moved all 7418 c-default/c-vm artifacts by the abi stamp alone (F15 reverts it), so the ref was moved to u3flip's 4a (the flip at 116; 4b/4c byte-identical) |
| `AXES=-fprefilter` run_axes, base b95e667b9 / tip (F3) | refused_doc 70950 / 70950, lost/gained/mismatches 0 |

Process notes: run_decline_pins.py ran once OUTSIDE the box lock (my error, while 100-main-u3flip-mechbind held the box), re-run under the lock; one single-row `REACH_ONLY` probe of S4022 likewise began outside the lock and was re-run under it.

## Owed runs

Queued (boxqueue), keys:
- 100-main-u3fix-test — `make test`, not-before 01:00. EXPECTED red ONLY on test-checkers-d27 (R-1 of u3flip).
- 100-main-u3fix-reach — REACH_ONLY mech probe, every row.
- 100-main-u3fix-mechbind — u3flip's binding rows + S4530, not-before 01:00.
- 100-main-u3fix-axes — `make test-axes`, not-before 01:00.
- 100-main-u3fix-sweep — emit_sweep vs e4117230d; its check: asymmetric 0 everywhere and every mover's pattern
  holds a lookaround (K190 text only).
Also run for this lane (measurements, read here): 100-main-u3fix-floorsmeas, 100-main-u3fix-pfaxes-base,
100-main-u3fix-pfaxes-tip.

Process note: one run of run_decline_pins.py (~150 compiles) ran OUTSIDE the box lock while
100-main-u3flip-mechbind held the box (my error); its re-run is under `boxlock run` (green, 156 checks).

## STATE AT HANDOFF

Branch `lane/u3fix` at the commit carrying this report (last code commit e37fd7e6a), clean, every r232
FIX-NOW/DOC item and FREEZE NOTE item done except the manager's own (F5 inbox line; F19-F22 plan rows). K190 FIXED
(full class, R-1). abi 116. Identity gate self-pinned at 694f4ecbe: the manager re-pins (A)/(B) to the landing merge.

Owed (queued, not waited for): 100-main-u3fix-test (red EXPECTED on test-checkers-d27 only),
100-main-u3fix-mechbind, 100-main-u3fix-axes (all three not-before 01:00), 100-main-u3fix-reach (re-queued after
the S4022 fix). Done and read: 100-main-u3fix-sweep (GREEN vs a5d3b4417), 100-main-u3fix-floorsmeas,
100-main-u3fix-pfaxes-base/-tip, 100-main-u3fix-stderrbisect.

At landing: known_issues.md K190 conflicts trivially with main's OPEN K190 entry (keep FIXED). For the blinded lane:
docs/design/checkers/checkers_d27_extract.md (P10) still describes the old WHY rule (not edited, D27).
tests/checkers_d27/ untouched. No new CLAUDE.md lines needed (u3fix_evidence/ is covered by lanes/CLAUDE.md's
`<name>_evidence/` line); history-index line added, and the 2026-11-08 u3fix line points at its report's commit.
