# History of docs/dev/lanes/CLAUDE.md - moved verbatim from docs/dev/lanes/CLAUDE.md at commit d3d4c5834 (replaced there by a short index)
# docs/dev/lanes/ — per-lane restart records and delivery reports

**`BOILERPLATE.md` (2026-09-06, Frank's ruling) is the standing rules every
lane reads FIRST** — scope mandate, worktree ritual, box facts, process
rules, and the lifecycle policy (NO self-keepalive crons: subagent caches
are 5-minute TTL, measured by the tokenscan analysis 2026-09-06; finish,
hand back complete, END — never idle). Briefs name only the task, tier and
deliverable, and point here. Update it when a rule changes rather than
growing briefs back.

**`BRIEF_TEMPLATE.md` (2026-10-20)** is the manager's field list for every
lane brief (rulings quoted, id ranges, the owner's BUILD GO or "NO BUILD
GO", stop rule and premise test, owed-run wording, deliverable and reply
size); skill §3 points at it and BOILERPLATE carries the matching STOP rule.

One `<lane>_log.md` (the lane's own running log: what it did, in order,
for its restart) and one `<lane>_report.md` (the delivery: commits, the
brief's acceptance table filled with MEASURED values, findings) per lane
that chose to keep them. Optional — briefs allow it, never require it.
A `<lane>_brief.md` is the MANAGER's artifact, kept only when a lane is
PARKED mid-flight across a session boundary: the original launch brief
preserved verbatim (stale sections marked) so a fresh agent can be
relaunched onto the lane's branch without the dead session's context.
Delete it when the lane's row completes and merges.
They are the lane's voice, not the manager's: the plan, journal and
decisions log carry the manager's record, and on any disagreement the
committed docs in docs/dev/ win. Historical once the lane is merged;
never edited afterwards.

- `w11_log.md`, `w11_report.md` — [DD-13b.W1.1] (2026-08-30, lane w11):
  the .rxt HEAD grammar, `--list-source`, the three-parser identity proof
  C1, the wiring of verify_rxt.py (C3), sabotage rows S194-S204.
- `w11f_report.md` — the r46 fix lane (2026-08-30, lane w11f): the panel's
  triage on the [DD-13b.W1.1] merge (`docs/dev/reviews/
  2026-08-30-r46-w11-impl.md`) fixed finding by finding — the BLOCKER
  (leg B's escape emitting a table index instead of a byte's value), 8
  must-fix + 2 chk must-fix + sem24/32, most of the shoulds each with a
  new `.rxtin` fixture, and the manager's sem10 ruling (a blank line ends
  a `config` body exactly as it ends a block scalar). New sabotage row
  `S205`.
- `opt41_report.md` — [OPT-4.1] (2026-08-30, lane opt41): the nullability
  gate on [OPT-4]'s count-collapsed prefilter rescue. Carries the PHASE-1
  prediction table for the bench's eleven labelled forms (stated before any
  measurement), the answer to O-10 ask (iv) with its code line, two findings
  about the brief's own premises (the K39 witnesses are NOT nullable; the
  `_LANG_WHY` value alone cannot carry the measured case), and three open
  questions. No `_log.md`: the lane's ordering is in its commits.
- `w12_log.md`, `w12_report.md` — [DD-13b.W1.2] (2026-08-31, lane w12):
  targets, `rx_info.name`/`nentries`, the abi ritual and H11. **Delivered
  BUILT-NOT-VALIDATED**: the box hold was in force for the lane's whole
  working period, so every acceptance number in the report is marked OWED
  and abi site 4 (the FILEPIN) is deliberately unset — it must name the
  step's last src commit. Its report is worth reading for four defects the
  lane found by SELF-REVIEW in place of a build (a `--source`/query
  conflict tested below the query dispatch, where each query returns
  first and would have won silently; a backtick inside a double-quoted
  message; a `--lib-path` leak invariant; a config DIAMOND double-counting
  joined `pcrec` flag text) and for the finding that the `head_basic`
  fixture had been FALSE since W1.1 — its `lib` named no file and its
  `target` named no block, both inert while nothing resolved them.
- `lim1_report.md` — [LIM-1] (2026-08-30/31, lane lim1): the limits table (src/core/limits.def, 44 rows), `--list-limits`, the size-cap rescue's distinct RX_ENGINE_SEL value, S208/S209. Final wave committed by the MANAGER (takeover: the lane went unresponsive after its verification runs; content verified per the report's measured table, re-verified at landing).
- `opt5d_log.md`, `opt5d_report.md` — [OPT-5] STEP 2 design note (2026-09-01
  lane opt5d wrote rev 1; 2026-09-02 lane opt5d2 wrote REVISION 2 against the
  r49 panel, `docs/dev/reviews/2026-09-01-r49-opt5-step2.md`). The report's §5
  carries seven findings against the review and the note's premises — two of
  them real implementation-lane catches (the `rx_info` mirror appends after
  `nentries`, not `match_form`; its guard is `pcrec_artifact_has_dfa_scan`,
  not `match_form`'s engine test) — and one RETRACTED at landing (finding 4,
  the `dfa_table_name` line: the review's `:2664` was right). The one r49
  item not fully discharged is 8 (no synthetic witness reaches P3; S219 ships
  UNREACHED with the derivation).
- `edge1_report.md` — [OPT-EDGE] STEP 1 + K43 (b) (2026-09-03, lane edge1):
  the shared-sentinel edge dispatch (heads renumbered to the machine's TOP
  rows, one unsigned compare for dead-or-head, the edge blocks moved verbatim
  off the generic path) and the designated-range slot initializer. Carries the
  PREDICTION TABLE stated before any build and SCORED against the measurement,
  including three misses. Worth reading for six findings: two `-Werror`
  defects in the lane's own emitted code that no answer check can see (an
  unused label where the edge path is reached by fall-through; `(unsigned)s >=
  0u` on a machine all of whose states are heads); a NEW precondition (8) the
  mechanism forces on `src/opt/scanedge.c` (the offset-set prefilter's reseed
  is the one mid-body writer of the state variable the stop test cannot see);
  that the win is O(1) in the edge count and therefore NIL at one edge; that
  `PCREC_MAX_SCAN_EDGES` has silently changed from a hot-path budget to an
  emitted-bytes one; and that the brief's "8-edge ladder" cannot be built,
  since four is the per-machine ceiling. Its draft structural check is
  DELIVERED RED on two of four witnesses, with the three repairs that were
  tried and measured recorded so nobody re-tries them blind.
- `w13_report.md` — [DD-13b.W1.3] (2026-09-03, lane w13): the composer,
  the name grammar, the altwide dogfood and the composition identity proof,
  written entirely under the evening box hold. **Delivered BUILT, NOT
  SUITE-VALIDATED**, and its §3 is the list of what that costs. Worth
  reading for four things: §1's account of why D89 made `w1_impl.md` §2
  unbuildable as written (a THIRD tier that spends no group number, so the
  re-basing offset had to become a map); §2's eleven measurements, of which
  M3 is the sharpest — the erased tier is worth one slot against the PCRE2
  textual control, whose `groups[]` additionally exposes the wrapper name to
  the caller, which is what D89(2) forbids — and M4 is identity (A) sampled
  at 81 artifacts / 0 differing against a compiler built from `main`; §6's
  five questions, each with the provisional choice implemented and the
  alternative named, including one the lane declined to build blind (the
  `run.sh` composed-block path); and §7, the exporter rules to relay to
  pcrec-bench, with the finding that their `floor` prefix collision is
  CROSS-SET and therefore never fires on a per-set export.
- `vmfl0_log.md` — [OPT-VMFL]/[ENG-DIRECT] STEP 0 (2026-09-02, lane vmfl0):
  the census script, the hand-twin transform, and the R1 mid-flight
  ruling's arrival, in order. See `docs/dev/optvmfl_step0.md` for the
  findings themselves.
- `opt5i_log.md`, `opt5i_report.md` — [OPT-5] STEP 2 IMPLEMENTATION (2026-09-02,
  lane opt5i): the START-PINNED SEARCH ELISION — axis J, the P0-P5 predicate
  with its compiler assertion, the `RX_DFA_START` stamp and the
  `rx_info.search_form` mirror, abi 15 → 16, `tests/codegen/run_search_pinned.sh`
  and sabotage rows S218-S222. The log carries the PREDICTION TABLE written
  before any census was run and the measured comparison against it (175 pinned,
  exactly M1's number; −311,811 bytes net). The report's §7 carries seven
  findings against the note and the tree — the sharpest being that C3 holds only
  for `startpos <= n` (the emitted range guard sits above the scan, so the note's
  "on every call" is falsified by one cell per subject), that the
  `RX_DFA_TABLE` fold's reverse-drop has an EMPTY corpus population so the
  census cannot demonstrate it, and that the hybrid `window_end` clamp the note
  quotes as universal is conditional on an MRL clamp existing. The (B) identity
  pin is deliberately UNSET and owed to the manager at merge: D76's pin must
  name a commit reachable after the merge, which a lane branch's is not.
- `landing_report.md` — the union battery's [OPT-5] STEP 2 LANDING-BAR fixes
  (2026-09-02/03, lane landing): re-pins `tests/rxtsource/
  run_rxtsource_tests.sh`'s corpus census (opt5i's two new corpus files,
  +2/+5/+95, traced to the exact PASS/own-oracle split rather than
  copied from the truncated battery log) and fixes a latent `grep -c`/`||`
  bug in `tests/codegen/run_codegen_tests.sh`'s K24 control that made its
  accessor-count assertion silently vacuous on every green run. No
  `_log.md`: the lane's ordering is in its commits. Also records a
  main-tree scope violation caught and closed before any commit (exact
  timestamps in the report), separate from the manager's own journal entry
  on the same incident.
- `ccdiff1_report.md` — [CC-DIFF] STEP 1 (2026-09-03, lane ccdiff1): the two
  emitter spellings STEP 0 measured, landed as ONE abi event (16 -> 17).
  `always_inline` on a FRAMELESS VM artifact's eight entry-chain statics, gated
  on the same `has_push` bool `RX_VM_FRAMELESS` reads (a FRAMED artifact is
  byte-identical, the stamp aside), and the uniform-table fold in the DFA
  emitter — an all-equal `<m>_next_state` or `<m>_is_accepting` is not emitted
  and its accessor returns the constant, with the table parameter dropped and
  the state/class parameters kept so a call site's `subject[pos++]` still runs.
  Carries the PREDICTION TABLE written before the census, the abi site list BY
  GREP, and the two stamp rulings: `RX_DFA_UNIFORM_FOLDS` SHIPS (the fold makes
  a table ABSENT, and this tree has twice had to remove a check reading a fact
  off a macro's absence), `RX_VM_INLINE_CHAIN` does NOT (it would carry
  `RX_VM_FRAMELESS`'s value by construction). The (B) identity pin is left at
  `da4fe60` and owed to the manager at merge, opt5i's precedent.
- `edge2_report.md` — [OPT-EDGE] STEP 1.1 (2026-09-04, lane edge2): narrowing
  precondition (8), plus the ladder and floor STEP 1 left owed. Read §1.1
  first: (8) turned out to guard TWO hazards where the row named one, and the
  filed narrowing built alone would have shipped a lost-match miscompile on
  its own acceptance population — axis D's `seeded` initializer installs any
  member of the seed family before the loop, while `emit_scan_loop`'s entry
  dispatch only recognised the start state, a fact about the PASS recorded
  nowhere but in a comment in the emitter. The report carries the prediction
  table written before any edit and scored with two MISSES that are its own
  findings: the two `offset-set` artifacts DO regain an edge (on their REVERSE
  machine, which has no prefilter — STEP 1's census read the artifact-level
  prefilter stamp at the wrong resolution), and precondition (8) removed
  ENTIRELY changes nothing measurable, so the reseed hazard has no witness in
  the corpus or in ten constructed shapes. §4.2 is the entry hazard's witness
  (`foo\B` on `"xfoofoox"` answers `[]` against `[(1,4) (4,7)]`). The ladder
  and floor are designed, harnessed and rung-verified but NOT TIMED — the box
  was under hold at load 3.5-4.2 for the lane's whole write phase.
- `ccd2_report.md` — [CC-DIFF] STEP 2 + [OPT-DIAL] STEP 0 (2026-09-04, lane
  ccd2), written entirely under the box hold, so every number is a SINGLE
  COMPILE and no ns/call was taken. The entry chain becomes a four-rung
  ordinal (`plain`/`shared`/`forward`/`inline`) with a `limits.def` size
  term, two stamps, a capability probe and the dial's inventory. Worth
  reading for five things. §3.4 is the FINDING: rung `forward` has rung
  `inline`'s object-code properties EXACTLY — no entry frame, no
  stack-protector canary anywhere, no out-of-line chain symbol — at
  0.50-0.61x its `.text` and gcc time over 20 artifacts with no exception,
  so [CC-DIFF] STEP 1's six body copies were never what the mechanism
  needed (three distinct call shapes, three copies). §2.1 is the
  CORRECTNESS term the brief's framing did not have: "a frameless artifact
  has nothing to bind" is FALSE — the TRAIL is storage a frameless artifact
  can still write (`(abc)(def)` pushes nothing and saves two capture slots),
  so forwarding through a zero-capacity descriptor would turn a match into a
  `FRAMES` give-up. §3.3 is the qualification on rung `shared`: it does NOT
  delete the canary, only moves it to the three `_in` entries, which is
  structurally the shape STEP 0 measured at 0.986 (nothing) — so its run
  time is genuinely open and §6 names it as the number the row turns on.
  §6b is a BUILD DEFECT the change surfaced and fixed: `src/core/limits.def`
  was not a Makefile prerequisite, so editing a limit rebuilt nothing and
  one binary carried two values of one constant — the same defect the rule's
  own comment records for `cls_bits.inc`, one file later. And §9 carries
  [OPT-DIAL] STEP 0's count: four of twenty-one switches have a two-axis
  measured rate, two are pure wins, fifteen are unmeasured — nearly always
  on SIZE.
- `w13_runsh_composed_path.patch` — W1.3.1's starting point: lane w13's written-but-UNRUN run.sh composed-block path (dropped from lane/w13 at the manager's ruling 2026-09-04 04:3x because run.sh is the most load-bearing script in the tree and it would have landed behind three merges and a battery without its own make test). The dropped commit was 464f2896 in the w13 worktree's reflog; the patch is the durable copy. Its contract choice (the target's prefix through flush_block's tail vs the CLI allowance W1.2 refused) is Frank's question; report §18.

- `macport_report.md` — [MACPORT] (2026-09-04, lane macport, the Mac
  move's port of the test/validation infrastructure to darwin/arm64):
  watchdog and safekill's darwin arms (ps-based stats, the perl-setsid
  wrapper, and the load-bearing `exec` finding), the four shared
  tests/lib shims (assoc/loadavg/ncpu/cc_resolve), the `wait -n` FIFO
  throttle at 5 sites, tests/resource's darwin skip, and FOUR real
  latent bugs found only under genuine bash 3.2 (mapfile, a safekill
  ps-fork TOCTOU, descendant self-exclusion, and `IFS=$'\x01'` not
  splitting — the last silently no-op'ing 67 of axes_registry_check's
  96 checks). Its "unexplained bash 5.3" headline was resolved at merge
  (Frank's deliberate install, ruling R3, which the lane never consumed
  — a rulings-file poll gap); its PC-3 escalation became
  upstream_issues.md U13 (10.46→10.48 drift, classified by the
  manager's probe). The Linux arm was verified green (16/16 + 13/13) on
  ubuntubudu by the manager at landing; the shrunk item-8 shebang sweep
  was finished by the manager (six `#!/bin/bash` → `env bash`).
- `utf8design_report.md` — [M5.0] the UTF-8 DESIGN GATE (2026-09-04, lane
  utf8design; design only, nothing under `src/`/`tests/`/`docs/spec/`).
  Delivers `docs/design/utf8_design.md` + `utf8_measurements/`. Worth reading
  for three things. **It refutes its own charter in three places**: the
  `[M5.0]` row's CROSS-NOTE prescribes a `pcrec_maxw` cure that would refuse
  every lookbehind under UTF-8 (10.46 measures lookbehind length in
  CHARACTERS, so the byte-width `minw == maxw` test is the wrong instrument);
  `[DD-12]` assigns the CharSet widening to MOD-0.6 where D33 §7's own
  amendment reassigns it to this milestone; and `[DD-12] (3)` calls
  `PCRE2_MATCH_INVALID_UTF` "essentially the byte-wise semantics" when it is
  measurably not (a byte engine matches `a.c` through an `0xFF`; that mode
  does not). **Its method is new to this house** — the first lane whose
  reference oracle is on another machine, solved by bundling the borrowed
  binding chain verbatim into a stdin payload rather than copying it, so
  `br_oracle.py`'s no-second-binding rule survives the machine boundary and
  nothing is written on the old box. And **its instrument-defect list
  includes one reproduced verbatim** from `subroutines_measurements/`'s own
  recorded entry (`-o /dev/null` making compiling cells read as refusals,
  because pcrec also writes `OUT.h`) — the second time this house has
  recorded that shape, which the report argues means the durable fix is a
  shared fixture rather than another entry. Six ASKs, headed by the
  invalid-UTF semantic and by vendoring UCD data files.
- `utf8s1_report.md` — [M5.0] STAGE 1, the INTERVAL-PAYLOAD REFACTOR
  (2026-09-04/05, lane utf8s1). `A_CLASS` becomes a code-point interval list,
  `pcrec_lower_enc` lands at its derived position, `pcrec_cls_bits` becomes the
  sole path to a bitmap, `PcrecEnc` gains `max_cp`, and the identity gate reads
  100% on all four axes. Read it for the TWO ESCALATIONS in its §0, both of
  which are rulings the lane deliberately did not take.

  **§4 is the sharp one: `utf8_design.md` §2.1.2's constraint 2 is INVERTED,
  and inverted it collides with constraint 3, leaving no valid slot for the
  lowering.** The constraint's own sentence contradicts itself ("callgraph must
  run AFTER the lowering — so the lowering cannot run before :961") and the
  diagram follows the wrong half. MEASURED with a scratch REBUILDING lowering,
  which is the only kind that can test it since stage 1's byte instance
  rebuilds nothing: at the design's position it moves 45 of `tests/recursion`'s
  179 artifacts (the call site's `W` save/restore block comes out EMPTY —
  `u.call.save` derived through a stale `.body`), above the call graph it moves
  none.

  **RULED R2 while the lane ran, and CONSUMED: resolution (a).** The cure is
  the pass's SHAPE, not its slot — `pcrec_lower_enc` splices IN PLACE and never
  reallocates a node that is or contains a group root, so `:1000` stands and
  constraint 2 becomes a node-identity PROPERTY. The walk takes `Ast **slot`,
  which makes the invariant structural rather than remembered: its only
  possible write is one pointer in a parent it never rebuilt. The DESIGN-TEXT
  hunks are flagged in the report for the manager to apply at merge (D80), not
  edited by the lane.

  **§4's last two subsections carry a NEW stage-2 finding that came out of
  consuming the ruling**: `u.rep.revbody` is a reversed COPY built at
  `compile.c:988`, before the pass, and the walk does not follow it — **413
  classes across the corpus**, measured against an independently written
  census that also confirmed the walk's forward coverage EXACT (6,697 =
  7,110 − 413, zero mismatches on 2,565 compiles). Inert in stage 1; loud
  rather than silent if stage 2 ignores it.

  **§5 is the one a future reader is most likely to need: the D70 clobber has
  gone LATENT and sabotage row S121 now detects NOTHING.** `u.cls` shrank
  32→16 bytes, so `u.rep.possessive` (+49) lands on byte 1 of `n` and
  `u.rep.revbody` (+56..+63) falls outside the payload entirely — and `n <= 128`
  under `byte`, so the unguarded clear zeroes a byte that is provably already
  zero. MEASURED: with the kind guard REMOVED, 2,845/2,845 corpus patterns are
  byte-identical and `revdet_highbytes.rxt` — the file written specifically to
  detect this — reports 7/7 identical. The guard is still correct and goes live
  again at stage 3 (`\p{L}` is ~770 intervals, where a cleared byte turns
  n=256 into the EMPTY class, a LOST match), but its witness is gone.
  **RULED R2 and re-aimed in the same wave**: the row declares `SAB_REACH`
  (can the compiler build such a class at all — `\p{L}` must compile) and
  `SAB_REACH_POP` (does its own detector file carry one), both verified in
  BOTH directions, so it scores UNREACHED honestly today and the runner's
  `NOW REACHED` check fires the day stage 3 lands.

  Also worth reading: §2's account of a latent NULL deref this milestone made
  real (three probe `Ctx`es in `syntax_dump.c` reached the parser with no
  options, harmless only while nothing on a parse path read `opt`), §7's
  pricing of the render helper at 0.024% of compile time from three separate
  measurements, and §8's re-aim of four sabotage anchors — the three caseless
  rows reproducing their recorded counts (6/14/8) exactly, which is what makes
  a re-aim verifiable rather than merely resolvable.

- `k49fix_report.md` — [K49] (2026-09-05, lane k49fix): the unanchored RETRY
  ADVANCE moved off a hard-coded `pos++` onto the encoding seam, so under
  `-e utf8` a retry lands on the next CHARACTER BOUNDARY. Read it for three
  things. **§3 is a FINDING against a ruling, not against code**:
  `utf8_design.md` §5.5 asserts a mid-character start "cannot produce a wrong
  answer", Frank's **ASK 5** ruling ("leave `ENG_ATTEMPT`'s start loop alone")
  is recorded against exactly that claim, and it is FALSE — §2.6.1 of the same
  document already carried the counterexample ("'No path' INVERTS for a
  negative assertion") and the two sections were never reconciled. The lane
  filed the refutation and the re-openable marker and did NOT treat the ruling
  as overturned. **The DFA half is a separate defect, K50**, oracle-backed
  (libpcre2 answers `(3,3)` for `\B` over `61 CE B1` under both UTF option
  words; pcrec answers the `options=0` BYTE answer `(2,2)`) and reachable from
  an ordinary `startpos=0`, so the known-fail population went 2 → 2 rather than
  the 2 → 1 the brief predicted. **And §2.3 is the shape worth reusing**: the
  fix spells the boundary rule TWICE per backend (once as `next_pos`, once as
  inline `advance` text, because DD-12 (7) forbids an engine calling the
  entry), and pays for that with an agreement check that extracts the advance
  from an emitted artifact and compares it against that same artifact's
  `next_pos` — `fold_agreement_check.c`'s shape, one seam over. §5.2 flags a
  SECOND pre-existing red the lane measured and did not file: `make test-mrl`
  is red at the lane's base on `cwmax` answering 1 byte for `[^a]` under
  `-e utf8`.

- `xarch0_report.md` — [XARCH] STEP 0 (2026-09-05, lane xarch0,
  measurement only): the delivery summary for `docs/dev/xarch_step0.md`
  (Mac/M1/gcc-16 vs the bench's Linux/Ryzen/gcc-15.2 pin, compile-rate join
  plus matcher-throughput ratios). No `_log.md` — the lane's ordering is
  in its commits.

- `utf8s3_report.md` — [M5.0] STAGE 3, module `unicode-props`' PRODUCER
  (2026-09-06, lane utf8s3). `\p{L}` compiles: 45 names, both encodings, both
  polarities, in a class, under `-i`; the UCD vendored at
  `third_party/ucd-16.0.0/` behind a generic `make gen-tables`. Read it for
  five things.

  **§2's headline is the D27 corpus, not the acceptance table.**
  `tests/utf8/axis04_p_categories.rxt` was written by a BLINDED author
  against the pre-stage-2 tree with each block's oracle answer carried as a
  comment above a `perr` line. Promoted mechanically: **462 of 506 cases
  green on the first run, ZERO semantic divergences**, and all 44 failures
  the SAME compile-size refusal on six patterns.

  **§3 is K53, an ENGINE issue found through `\p`**: the OPTIONAL anchored
  DFA machine's bytes count toward `max_emit_bytes`, so it refuses patterns
  that compile without it (`\p{L}` under `-e utf8` is 1,076,640 bytes at
  default axes and **772,412** with `-fno-anchored-dfa`) — contradicting that
  machine's own design promise that its overflow is a selection outcome and
  never a diagnostic. It also refutes `utf8_design.md` §3.3's sizing
  conclusion, which measured STATES where the emitted size is
  `states x CLASSES x digits`.

  **§4b is about the whole tree and a RULING IS OWED**: the shared dlopen
  shim resolves macOS's SYSTEM libpcre2 **10.42 / Unicode 14.0.0** on this
  box, not the Homebrew 10.48 that `BOILERPLATE.md` and the `[MACPORT]`
  report both name — bare SONAMEs precede the Homebrew absolute paths. Every
  dlopen-based oracle in this repository is affected, and it re-opens what
  U13's 119 PC-3 failures actually measured. The lane added a
  Unicode-version accessor and made its own suite PRINT the resolved version
  rather than reordering the list, which would re-baseline the whole suite.

  **§5 is a cursor bug the differential structurally could not see**:
  `esc_class_value` never advanced past a produced `EXT_MEMBERS`, so
  `[^\p{L}]` excluded `{` and `}` as well as the letters. Found by the
  ORACLE-FREE invariant `[^\p{L}] == \P{L}`, because both sides of the
  membership differential compile `\p{L}` at an ATOM. `esc_atom`'s
  [M6.5.2] lesson at the class position, predicted verbatim by that entry.

  **§6 scores the brief's four traps and TWO fired inverted.** S121 did NOT
  wake at stage 3 as stage 1 predicted — and stage 1's reach probe would have
  said it had, because it asked only whether `\p{L}` COMPILES and stage 3's
  own encoding clamp makes that eight Latin-1 runs. The hazard is now proven
  STRUCTURALLY unreachable with a `\p`-free control. §9 is the caseless rule
  (`Lu`/`Ll`/`Lt` are `L&`, everything else invariant), which is why stage 4
  turned out not to be a precondition.

- `tt4m3_report.md` — [TT-4M] STEP 2c (2026-09-08, lane tt4m3):
  `HARNESS_BATCH=N` implemented in `tests/harness/run.sh` per the
  r55-revised design note. Read it for two general (non-batching-specific)
  bugs it found and fixed while building: `tests/lib/size_count.sh`'s
  `size_count_row` hardcoded the literal `RX_*` macro names, silently
  blank for any non-`rx` `-p` prefix (a first attempted fix, deriving the
  prefix from the artifact's FILENAME instead, was itself wrong and broke
  the unbatched case too — caught by re-running that leg, not assumed);
  and bash's `read` collapses/strips TAB-delimited empty fields even under
  a single-character `IFS=$'\t'`, corrupting batch member case data,
  found via a live answer-identity mismatch and fixed by packing with
  `\x01` instead. §"Findings" F4 is a suite-wiring gap the design's own
  item-5-owed sabotage row runs into: `make mech`'s `harness` suite arm
  never sets `HARNESS_BATCH`, so every line this lane added is
  structurally unreached by `make mech` today regardless of what row is
  written — the row is drafted, not committed, pending that decision.
  Delivered BUILT AND SMOKE-VERIFIED (several small-slice byte-identical
  diffs against the unbatched path, including a live degradation smoke via
  a temporary since-removed corruption hook), NOT BATTERY-VALIDATED — the
  box was held by lane utf8s4 for this lane's whole working period; §"OWED
  to the manager's 2d" names the exact commands.
- `utf8s4_report.md` — [M5.0] STAGE 4, DD-1's FOLD CLOSURE (2026-09-08, lane
  utf8s4). `(?i)k` under `-e utf8` matches U+212A: `CaseFolding.txt` vendored,
  the fold published as two `PcrecFold` objects the ENCODING chooses between,
  the caseless backreference folding code points in the artifact, S-U11 (owed
  since stage 1) live, and S-U1/2/3 DETECTED. Read it for five things.

  **§3.1 is the stage's real result and it is not in the design at all**: the
  fold applies PER CONTRIBUTION, not to a class's merged set. Folding the
  merged set is wrong in BOTH directions at once — `(?i)[\p{Lu}x]` would match
  U+0345 and `(?i)[[:lower:]]` would match U+212A, neither of which libpcre2
  does, while `(?i)[\p{Lu}k]` and `(?i)[[:lower:]k]` must still reach U+212A
  through the literal beside the produced set. So `p_class` folds its OWN
  members and unions the produced ones after; `utf8_design.md` §4.2/§4.3 say
  "the SET" and owe a hunk.

  **§3.2 is the trap an implementer walks into**: one Unicode table clamped to
  `max_cp` looks right and folds Latin-1 under `byte`. The two relations
  DISAGREE rather than nest, so the fold is a per-encoding object.

  **§3.4 is a WRONG ORACLE in the D27 corpus**, and the provenance explains it:
  axis06's four `[^\p{Ll}]` blocks were `perr` from authoring until this stage,
  so their recorded oracle had never been exercised against anything — and it
  contradicts `utf8_design.md` §4.3's own measured table, which was right.
  **A parked cell's carried oracle is an unchecked claim until the construct
  compiles.**

  **§3.11 is the seam check's own limit**: DD12a(i) excises encoding-owned
  regions by a CLOSED LIST OF ENTRY NAMES, so an entry whose body needs a
  helper grows the region without the check knowing — it reported "an encoding
  conditional reached the hot path" for three private helpers of the caseless
  compare. The check was right to fire; its region definition needed widening.

  **§3.12/§3.14 are two process findings**: rewriting `cls_casefold` staled
  S08/S09/S10, whose re-aim is verified by reproducing their own recorded
  6/14/8 counts; and the harness reported `180 passed / 0 failed` where a quiet
  box reports 237/0, so a starved worker reduces the case COUNT rather than
  failing.

- `bat4triage_report.md` — TRIAGE of the stage-4 merge battery's `test`-stage
  red (2026-09-08, lane bat4triage, log-reading + code diagnosis only, no
  suite runs — the battery was still running the axes/san/mech stages
  throughout). Every failure in `build/battery_20260908_stage4/test.log`
  enumerated and classified. TWO are real, stage-4-attributable, and FIXED
  here: `tests/codegen/run_cpset_structure.sh`'s [1c]/[2d] needles are
  literal source-text matches ([M5.0] stage 4's `parse.c`
  `cls_universe`/`enc_byte.c` struct-literal edits legitimately moved the
  text they grepped for — a check-staleness class, not a correctness
  regression) and `tests/rxtsource/run_rxtsource_tests.sh`'s census pin was
  never moved for the new `tests/utf8/fold.rxt` (+1 file/+18 blocks/+57
  lines, re-pinned here; `C3_PASS`/etc. left explicitly OWED to a Linux
  re-run). Everything else is PRE-EXISTING darwin/python noise, independently
  reproduced rather than assumed: `xargs -a`'s BSD incompatibility
  (catalogued since `76f9e85e`, predates stage 4), three genuine
  python-3.9.6-vs-reference divergences in untouched corpus files
  (`caseless.rxt`/`counterk.rxt`/`captures.rxt`, each reproduced with this
  box's own python3), a NEW finding that BSD `wc -l`/`wc -c` padding breaks
  several `[ = ]` string-equality checks in the same script (not fixed —
  out of scope, flagged for the manager), and `tests/anchored/
  run_anchored_diff.sh`'s "26 patterns fail to compile" reproduced CLEAN
  with the battery's own `build/pcrec` binary, pointing at box-load/
  watchdog contention during the concurrent `test` stage rather than a
  real compiler defect. No `_log.md`: the investigation order is this
  report's own section order.
- `santriage_report.md` — the [TT-12] battery `san`/`lint` instant-exit
  triage (2026-09-08/09, lane santriage): both stages compile the COMPILER
  AXIS through the Makefile's own `CC ?= gcc` default, which on this Mac is
  Apple clang — rejecting `-fsanitize=leak` outright (`san` died on its
  first object file, rc=2 in under a second) and lacking `-fanalyzer`
  entirely (`lint`'s own guard SKIPPED everything and read rc=0 in under a
  second, a legitimate-shaped guard hiding a real vacuity since the Mac
  move). Fixed by sourcing `tests/lib/cc_resolve.sh` in `scripts/battery.sh`
  and passing the resolved `CC` to those two stages only. History check:
  the only prior GREEN `san` in the journal predates the 2026-09-04 Mac
  move; every post-move GREEN battery ran on `ubuntubudu` — this was the
  first time `battery.sh`'s `san`/`lint` stages ever actually executed on
  darwin. Validated by reproducing the exact failing compile line and the
  `lint:` guard probe with `gcc-16` (both succeed) — no `san`/`lint`/battery
  run was started, per the box hold in force at hand-off.
- `santriage2_report.md` — K54's ROOT CAUSE (2026-09-14, lane santriage2,
  sonnet, read-only triage of the W23.1 merge battery's killed san stage):
  `ASAN_OPTIONS="detect_leaks=1"` makes every gcc-16-sanitized process on
  arm64-darwin HANG AT EXIT at ~100% CPU (240s+ observed, never returns;
  0.07s at `detect_leaks=0`) — pattern-independent, both axes, reproduced
  on trivial patterns / `--list-schema` / `--probe-ask` / a generated
  matcher. Explains BOTH killed darwin batteries end to end (the reject
  stage's 614× exit-124 "irreplaceable checks are gone" = budget-kill
  artifact; the cli watchdog CPU kills; the harness's 0-bytes-in-5h pace,
  floor-estimated ~227 CPU-hours WITH the hang). Two named residues: the
  cli log's ~39%-vs-100% hit-rate discrepancy, and the registry buffer's
  summary-but-no-rc (killed mid-tail, not trusted green). Fix (the
  Makefile `SAN_DETECT_LEAKS` derivation) landed by the manager in the
  same change; known_issues.md K54 carries the resolution addendum.
- `w23design_report.md` — [DD-13b.W23] STEP 1 (2026-09-12, lane
  w23design, opus; design only): `format_design.md` REVISION 3, the
  [B42] absorption under F-Q1/F-Q2. Read it for the one pre-ruling
  deviated from on measurement — the bench's find-all formula
  `pos = max(end, pos+1)` DOUBLE-COUNTS an empty match found beyond the
  scan position (`(?=a)` on `"xax"`: 2 vs 1), so `mc`'s spec rule is
  `match_api.md` §3.1's shipped protocol by reference — and for the two
  leanings worked to answers: the body SUB-BLOCK mechanism (customers
  `provenance` + the reshaped `variant`; regime grouping deliberately
  NOT among them) and the §4.5-item-4 regime repair via the composer's
  derived-identifier lookup (`pcrec_rxt_prefix_from_name`'s one home,
  collision refused at use, zero name-grammar-reader changes). Frank
  queue: W23-F1 `configs describe` (D93), W23-F2 `capable` in-format,
  W23-F3 the mc deviation.
  **ADDENDUM — REVISION 3.1** ([DD-13b.W23] STEP 1.1, 2026-09-12, lane
  w23recon, opus, same branch): the RECONCILIATION against Frank's two
  2026-09-12 rulings, which were issued mid-flight and never reached the
  authoring lane. §1.2 becomes a two-layer grammar (a context-free
  STRUCTURE layer + a declared SCHEMA), the head/body indentation
  asymmetry is DELETED rather than narrowed, the `version` break is
  priced and DECLINED with the keyword reserved, §2.25 designs the
  schema and `--list-schema`, and §2.26's ownership audit moves four
  spellings. Read the addendum for **F1**, the sharpest: revision 3's
  own load-bearing parser rule — "the indentation test PRECEDES token
  dispatch, in all three body readers" — is MEASURED FALSE in two of
  the three (leg B has no indentation test at all and reaches its
  catch-all by fall-through; leg C dispatches an indented pre-body line
  on its first token), so P-Q1's one parser hazard was closed by a rule
  that mostly did not exist; the two-layer split makes the hazard
  structurally impossible instead. Also **F2**, the corpus census the
  note is written against went stale with [M5.0]'s corpora (179/3,265/
  26,691 → 210/3,936/28,943), which is why §1.1 now states the
  denominator RULE instead of the numbers; and **F3**, only 26% of
  `pattern` lines are blank-preceded, which is what closes the one
  alternative to a keyword for block grouping. And **F6**, the lane's
  own additivity claim was wrong once and a PROBE found it: the new
  attachment rule is depth-sensitive where today's head rule is not, so
  a RAGGED head body (lines at differing depths) goes from accepted to
  refused — measured byte-identical on the shipped binary today. Taken
  deliberately (population measured 0 in both repos, and forced by
  two-level nesting), and it is why the note's standing rule for when a
  change needs a `version` line went from two cases to three.
  **ADDENDUM 2 — REVISION 3.2, the r57 FIX ROUND** ([DD-13b.W23] STEP
  1.2, 2026-09-12, lane w23fix, opus, same branch): the three-critic
  panel's 3 blockers / 14 must-fixes / 12 shoulds / 4 nits worked
  through. Read it for the three PUSHBACKS, each with its measurement,
  because they are where the lane did not simply comply. **(1) Two of
  the panel's four new narrowings are narrowings AVOIDED, not taken** —
  declaring the block scalar as a structure device (S3 OPAQUE REGIONS,
  the round's central fix: three critics converged on the block scalar
  as the un-modeled object, and an indented `#` inside one is PROSE
  today at rc 0) dissolves both, so the census lists five candidates and
  marks two avoided WITH the mechanism, since a later wave that weakens
  S3 re-creates them silently. **(2) K57 is filed rather than handed
  back**: the `|` block scalar's dedent strip is a BYTE COUNT, so a
  continuation line indented less than the block's first **silently
  loses content** (`  dedented-line-two` under a 4-space block decodes
  as `dented-line-two`, exit 0) — wrong under every revision of the
  note, so no design decision fixes it by arriving. **(3) The `wave`
  column is KEPT against the panel's lean**, because its consumer is
  real during the five-merge ROLLOUT even though its population is
  empty at the delivered pin — stated with its expiry condition.
  Also worth reading: the structure layer now takes **TWO** schema
  parameters rather than one, and the second (`value = prose`) is the
  open-ended one the note was already describing without noticing; the
  constraint vocabulary goes from five kinds to **eight** after four
  W23 refusal rules failed to fit five, one of them needing precisely
  the kind the same section DEFERRED with a trigger a production one
  section earlier already met; the `pattern`/`pattern-esc`
  both-in-one-block refusal is DROPPED as an EMPTY POPULATION (both are
  block openers, so a second opener starts a new block — K35 caught at
  design time, before the check existed); and the methodology note that
  is this house's THIRD recorded instance of one trap — comparing two
  emitted artifacts written to different `-o` basenames reports a false
  difference on the `#include` line, which first read as REFUTING a
  true byte-identity finding. New Frank queue item **W23-F4**
  (ready-to-ratify, manager recommends ACCEPT): the derived-identifier
  repair removes the ability to declare a deliberately NON-CALLABLE
  definition, a boundary `src/parse/rxt_source.c:288-291` records as a
  feature.
- `w23fix3_report.md` — [DD-13b.W23] STEP 1.5 (2026-09-13, lane
  w23fix3, opus; docs only): the r58 FIX ROUND, `format_design.md`
  revision **3.4.1**. §0.10 of the note is the finding-by-finding
  record; this report is what the fixes REVEALED and is worth reading
  for six things the review did not anticipate. The sharpest: **the
  ruling that removed prose values from aux bodies falsified two worked
  EXAMPLES** (§2.27's own `matrix |` and §6.2's `policy |`), which no
  critic cited because a critic cites the rule and not its
  illustrations — so a fix round's sweep must include every fenced
  block the ruling touches, found by grepping the rule's SPELLING and
  not its NAME. Also: the open-subtree parameter costs no extra SCHEMA
  COLUMN (it reads `children`, which parameter 2 already read, so the
  note says three parameters over three columns); the parameter
  incidentally CLOSES §3.3's own flagged-open `--list-schema`
  fetchability item, because all three parameters become row sets
  selected by a column value rather than a row set plus a predicate;
  sabotage row S-R6's plant gained a structural blast radius for free;
  an aux-fixture count was wrong at 3.4 and nobody had counted it; and
  §1.6.1a carried a positive assertion of the reversed decision in a
  section about something else — this round's own instance of the
  DISPOSITION-TEXT residue class the r58 panel named, which neither a
  grep nor an inverse mechanism walk reaches.
- `w23impl_report.md` — [DD-13b.W23] THE IMPLEMENTATION NOTE (2026-09-13,
  lane w23impl, opus; docs only, no runs). Delivers
  `docs/design/dd13_format/w23_impl.md` — five merges, nineteen fixtures,
  six sabotage rows S239-S245, SW1-SW19 distributed per step, and the
  bench's 41-check bar mapped onto the staging. Read the report for five
  things the plan surfaced that the brief did not anticipate.
  **The headline is that the `NF != 15` defect is ALIVE in this repo**,
  found by RUNNING the format-reader survey §2.24 obliges rather than by
  inheriting its lesson: `tests/rxtsource/run_rxtsource_tests.sh:479-494`
  asserts that every non-comment `--list-source` row has exactly
  `ncols+1` fields, unconditionally of kind, which four `#section` blocks
  violate on every row — **and its failure message names a TAB in a field
  as the only possible cause**, so a lane meeting the red after emitting a
  section goes and reads the escape function. The generalisation, third
  instance in this house: *a check that asserts a SHAPE goes stale when
  the shape gains a variant, and its FAILURE MESSAGE is a second,
  undeclared claim about the space of causes that goes stale with it.*
  Also: the other three dump readers survive sections only because every
  section's first column is an integer and no main-table `kind` token is
  one — an invariant written nowhere, now check W23-S4, with the ordering
  rule it rests on (sections FOLLOW the main table) stated while it is
  still free; why the STEP 0 legs-B/C parity fix belongs in the step that
  builds the diagnostic-CLASS machinery rather than in any harness step
  (*a refusal neither leg can produce is a refusal with no class*) and why
  leg B DETECTS a NUL rather than carrying one; that
  `pcrec_rxt_source_ncols()` has zero callers beside a comment still
  reading "THE 15 COLUMNS" over a sixteen-entry array; and why
  §2.27.3 clause 5's value-identity check gets **no sabotage row** — its
  violation is a patch somebody writes on purpose, not a corruption of
  shipped code, so the check is the detector and the review is the gate.
  §4 discharges the standing constraints explicitly: **no abi event was
  discovered** by the file-by-file plan (confirmed, not restated), and the
  withdrawn mechanisms' absence is a per-step grep rather than a promise.
  Nothing owed.
- `w23implfix_report.md` — [DD-13b.W23] STEP 1.6 (2026-09-13, lane
  w23implfix, opus; docs-only): the r59 FIX ROUND, `w23_impl.md`
  revision **1.1**. The note's own §0.5 is the finding-by-finding
  record; this report is what the fixes REVEALED, and it is worth
  reading for six things.
  **The sharpest is that the round's residue class was CITATION
  PROVENANCE rather than disposition text**: TEN wrong `file:line`
  ranges and four wrong counts, of which SW12's two comment sites came
  from `format_design.md`'s own SW12 row (one of them, `:1126-1130`,
  naming the file-level duplicate-`description` refusal — a different
  production entirely, at a plausible-enough offset that a reader
  following the citation would have found a comment about the wrong
  rule with no signal anything was wrong), and `format_design.md`
  §2.11's `run.sh:184-216` for the harness's per-file loop is wrong
  too — which is where the r59 REVIEW itself got the range it cited
  for the discovery site. A forward grep cannot see this class and an
  inverse mechanism walk cannot either; the third pass sees it only
  if the pass opens the FILE rather than comparing two documents to
  each other.
  **Second: the withdrawal-absence check grepped the wrong five
  tokens.** `testee`/`option` are LIVE format spellings at three sites
  (`rxt_source.c:149`'s two `config_vocab` rows,
  `docs/spec/rxt_format.md §1.1`'s later-wave keyword list, and
  `run_rxtsource_tests.sh:1188`'s `CENSUS_WORDS_32` whose length is
  pinned at 32), so the withdrawal costs four sites and a deliberate
  narrowing rather than "a diff and nothing else" — an absence check
  is only as good as its token list, and a list derived from the
  mechanisms somebody remembers withdrawing will miss the third.
  **Third: spec row S3 has never landed** and its WAVE LABEL is what
  made it look landed — a label says when a row was scheduled, never
  whether it shipped.
  Also: three of the four S200-S203 sabotage rows carry a stale count
  in `SAB_DESC` (not one, as the review had it) — the same
  pinned-number-in-prose class the survey those rows detect is about;
  the review's own 22-arm split (18+5) is wrong where its total is
  right (17 pinned + 5 appended, per `format_design.md` §0.7); and
  `format_design.md` §9's A1 row carries the same unverified
  block-scoped-`include` reading A2 did, which is r58-B1 recurring one
  row up in the ruled record. Its §4 is the three one-line
  `format_design.md` corrections the lane deliberately did NOT apply,
  each with its evidence, since the brief scoped the drive-by to SW12.

- `byteid_report.md` — [K59RUNG-BYTEID] (2026-09-17, lane byteid,
  measurement only): the corpus-wide byte-identity sweep confirming the
  dial+K59 train (merge `cf0962e3`) moves no emitted byte beyond the
  `RX_TUNE` stamp's own known, constant delta. 3,938 corpus pattern lines,
  1,500 movers, every one exactly +27 bytes (the unconditional
  `RX_TUNE "balanced"` line plus a same-length `.abi: 25 -> 26`
  substitution), verified by full-diff inspection across the corpus's
  whole size range, not just by size. See `docs/dev/dialtrain_byteid.md`
  for the full memo.

- `btriage_20260917_report.md` — triage of `battery_20260917_102334`'s
  `test`-stage red (2026-09-17, lane btriage, sonnet; log-reading +
  targeted fixes only — the dial+K59 train's own merge battery on
  ubuntubudu was still running its axes/san/lint/mech stages for this
  lane's whole working period). Named with a date suffix because an
  earlier, unrelated lane (`btriage2`, 2026-09-10) already committed a
  report at the un-suffixed `btriage_report.md`. **Verdict: the red does
  not block the `cf0962e3` pin** — both failures are stale test-side
  pins, neither a defect in the `--tune`/K59RUNG mechanism. (1)/(2):
  `tests/resource/run_resource_tests.sh`'s two `size_moved` witnesses
  were rescued below the 1,000,000-byte cap by K59's new `SDR_NO_PREMUL`
  drop-ladder rung, which — unlike `min-size`'s own dial position — fires
  at EVERY `--tune` position on any DFA-engine artifact the cap refuses;
  a real, intended, verified consequence the merge's own delivery should
  have re-pinned and didn't. Row 1 re-witnessed at a larger count
  (`{1,8000}` → `{1,13000}`, still refuses at 1,034,779 bytes); row 2
  (`a{5,25000}`) has NO safe larger witness — raising `N` past ~31,500
  under its deny flags hits K25's own chain-minimization slow zone before
  ever regaining the cap (measured, two substitute shapes tried and
  rejected) — so it is retired from the refusal loop and flipped to a
  dedicated acceptance check asserting the rescue itself, the same
  flip-the-assertion precedent this file's own [OPT-4.1]/[OPT-4.2] cells
  already used. (3): `tests/rxtsource/run_rxtsource_tests.sh`'s
  `C3_PASS` pin (13708) predates `e0bc115b` (lane `cmtfix`, [O-31 F1],
  merged hours before k59rung the same day) adding
  `tests/base/comment_escape.rxt`'s 6 python-verifiable cases without
  re-pinning C3 — pre-existing staleness unrelated to k59rung's own diff,
  surfaced only because this battery is the first `make test` run after
  both commits landed. Re-pinned to 13714, isolated-verified via
  `verify_rxt.py` on the single new file. Both fixes re-validated locally
  (25/0 resource, was 20/2; 212/0/1-recorded rxtsource, was 211/1) — the
  one `RECORD:` line is this box's pre-existing darwin C3
  non-native-pin behavior, unrelated to either fix.

- `w1kit_report.md` — [REVW.1] WAVE 1 STAGES 1-2, the EMISSION KIT
  (2026-09-18, lane w1kit, opus): the text layer
  (`sb_text`/`sb_textn`/`sb_field`/`sb_join`/`sb_row` in `src/core/sb.c`),
  its adoption across the five TSV producers, `cli_err`, and L10-2's
  bounded-join fix. Read §0 first: **the charter's central stage-1 proposal
  is refuted by the tree.** `lens10_emission_kit_charter.md` §2.2(4) promotes
  `rxt_source.c`'s `put_escaped` as the one field escape and names the
  registry dumps as its customers; that vocabulary DOUBLES a backslash, and
  **150 data rows** across `--list-syntax`/`--list-families`/
  `--list-definitions`/`--list-axes`/`--list-limits` carry a raw one (the
  `syntax` column is literally `\d`, and `tests/reject/` builds probe
  patterns from it). The charter half-saw this — it keeps `put_text`
  separate on exactly this ground and names the `\xNN` tail as the shared
  part — and drew the line one file too far left. The kit ships TWO
  vocabularies over ONE implementation instead.
  Also worth reading for four things. **The charter's own stage-1
  precondition is answered ZERO** (no `--list-*` row carries a non-TAB
  control byte or a wrong field count), so the escaping is insurance and
  byte-neutral *in the correct vocabulary* and a 150-row regression in the
  proposed one. **L10-2's severity is LATENT, not live** (the module list is
  179 bytes of 512, the encoding menu 10 of 128), and `pcrec_enc_names`'
  defect is worse in kind than recorded: the separator is written under a
  DIFFERENT bound from the name, so a tight cap emits `"byte, "` — a
  DANGLING SEPARATOR, a menu reading as though a name went missing rather
  than as a truncated list. **`sb_join` is DECLINED at both bounded joins
  with a measured reason** — it needs a `StrBuf`, and `pcrec_enc_names` sits
  on `pcrec_compile`'s own refusal path where a failed realloc would
  `abort()` the CALLER (coding guide §1.1); one stated policy at both beats
  one of them reaching the primitive. And **`cli_err` ships with no `where`
  parameter**: the charter's item 7 gives it one (with a `format(printf,
  3, 4)` attribute that does not match its own signature) and not one of
  `cli/main.c`'s 79 stderr sites has that shape. D26 is proven two ways by
  instruments that deliberately do not share a rule — a 79-message set
  normalized by deleting `"pcrec: "` and `"\n"` ANYWHERE (not by stripping
  a prefix and a trailing newline the way the conversion does, which would
  have read green on exactly the four ternary-tailed sites the conversion's
  own first rule got wrong) and a 1.68 MB live argv sweep. Anchors: S200
  re-aimed FILE-ONLY (the escape moved verbatim, same column — method rule
  (ii) working), S241 re-derived against the cell array; both DETECTED at
  `rxtsource:2fail/210pass` and `1fail/211pass`. PARKED on `lane/w1kit`;
  `make test` launched as the lane's last act, log path in the report.

- `w2b_report.md` — [REVW.2] WAVE 2 SLICE C, EP2 step 11 / lens 10 STAGE 3
  (2026-09-18, lane w2b, opus): the FRAGMENT RETIREMENT. `sb_fragf` /
  `sb_fragfv` landed in `src/core/sb.c` with a unit check, each emitter given
  a three-line adapter (`vm_rolef` rebuilt on it, `dfa_fragf` new), and the
  fixed scratch buffers retired across BOTH emitters in eight batches —
  **81 declarators inherited, 75 retired, 6 left on a named exclusion list**.
  Every batch byte-neutral on three independent artifact streams against a
  pinned branch-point binary (3,938-row corpus argv sweep at three argv
  shapes, 304-file composition sweep, `run_ir_listing.sh`), zero movers
  anywhere. Read it for five things.
  **§2 is the exclusion list and its reason is structural**: one standing
  scope exclusion (`Vm.up`, lens 10's own note) plus the six-buffer
  ENCODING-SEAM GUARD/ADVANCE family, whose text carries the caller's indent
  and the backend's expression and **never the `-p` prefix** — which is what
  puts it outside the K38 class the stage exists to retire, and what
  `limits.def:360` already said.
  **§3.1 measured `vm_rolef`'s truncation removal BEFORE taking it**: the
  charter names it as the one fragment builder that truncates, so removing
  the truncation could have moved a byte; a probe over the whole corpus at
  both prefixes found 7,876 compiles each, **0 truncating calls, longest role
  135 bytes against the 160 bound**.
  **§4.3 is the anchor finding.** The charter predicted 4 directly-broken
  rows by name and all four broke — but SIX did. The two it missed share a
  shape its own rule cannot see: it counted rows quoting an `snprintf` or a
  `char NAME[…]` declaration, while `S37` quotes an ARGUMENT LINE of such a
  call and `S53` quotes the CONSUMER that passes the buffer VARIABLE. *A
  buffer's blast radius is not the lines that mention the buffer; it is the
  whole statement that writes it, every continuation line of that statement,
  and every call that reads the variable.* §4.2 carries the two re-aims that
  needed thought rather than substitution — `S37`'s one anchor matches TWO
  emission paths only because it carries the shallower arm's indent, and
  `S53`'s AFTER had to change too.
  **§5.3 is a check's own blind spot, measured**: `sb_fragf`'s no-truncation
  promise is enforced by the `vsnprintf` SIZE argument and the exactness of
  the ALLOCATION is unobservable — an allocation one byte short moves neither
  `tests/core/sb_fragf_check.c` nor AddressSanitizer, because `arena_alloc`
  rounds to 16 and zeroes and ASan sees only the arena's own block `malloc`.
  And **§5.2 is what the stage's own item 0 bought immediately**: widening
  `run_ir_listing.sh` from 11 patterns to 16 with per-row `--features` (reach
  30 → 42 of 44 `vm_rolef` sites) found TWO defects in a pre-existing check
  the old eleven could not reach — an extraction counting `RX_CALL` return
  addresses as resume points, and an EQUALITY assertion where the cap's
  soundness is only an INEQUALITY.

- `w2x_report.md` — [REVW.2] WAVE 2 SLICE D, EP2 step 10 / lens 1 X8
  (2026-09-18, lane w2x, opus): THE STAMP PAIR. `sb_stampf`/`sb_stampwf`/
  `sb_stamp_str` and `sb_upper` in `src/core/sb.c`, with **57 of the 73 stamp
  sites converted across BOTH emitters, `Vm.up` RETIRED and the fragment
  census down to 6** — every batch byte-identical on four streams, so not an
  `abi` event. Read §0 first: **EP2's "52 sites" is 52 LINES over 44
  STATEMENTS**, of which only 37 are value stamps; the other 15 lines are
  seven multi-line function-like MACRO bodies whose emitted text is a program
  and which no stamp helper can take. Three readers confirmed the count and
  none decomposed it — *a census counting the right thing can still count a
  different UNIT than the work item citing it* — and the same conflation
  explains EP2's "4 abutting" anchors, which are really THREE rows stacked on
  ONE line (the four rows genuinely inside the span sit on the macro
  statements).
  Also worth reading for four things. **Lens 1's typed `emit_stamp_int`/
  `_bool` cannot be built byte-neutrally**: one file's 37 value stamps use
  seven integer spellings (`%lluULL`, `0x%xu`, `%lldLL`, …) plus six raw C
  expressions, and those are C TOKENS the artifact's own compiler reads, not
  renderings of a number — so the value is a FORMAT and the NAME is the
  literal a grep enumerates. **`Vm.up` was never the stamp helper's to
  retire** (w2b is right) **but it is `sb_upper`'s**, at three lines and zero
  reader changes across its 100 readers: lens 10 and w2b both treat retiring
  it as inseparable from a 110-site data-flow change, and moving its STORAGE
  is not that change. **§5 records an instrument defect worth inheriting**:
  `--emit-ir` at the DEFAULT engine refuses on every DFA-winning pattern, so
  the first build of the byte-identity sweep reached 1,754 of 3,938 rows and
  read perfectly green — the REACH figure caught it, not the pass count.
  And **§8's plant 2** — `%-*s` written `%*s` leaves the unpadded sub-check
  GREEN, because at width 0 the two spellings are identical, so 30 of the 37
  call sites could not have caught it and neither could a sweep built from
  the shipped population's two widths.

- `capsurvey_report.md` — **capsurvey** (2026-09-22, opus; docs-only,
  nothing under `src/`/`tests/`/`docs/spec/`, no timing, pcrec-bench
  read-only). Delivers `docs/dev/optloop/captures_via_dfa_survey.md` plus
  its census and 27 `REFERENCES.md` entries, answering Frank's *"I'd be
  interested in if anyone is capturing using dfa"*. Read it for five
  findings, of which the first reframes the brief. **F1: pcrec ALREADY
  implements the RE2/rust two-pass hybrid** — the capture-erased
  forward+reverse DFA pair hands the VM an exact anchored window and the VM
  assigns the captures, which is that design line for line — so "adopt the
  RE2 shape" is not a mechanism anyone can propose; the residual is that
  the END the DFA computes exactly is consumed only as an MRL pruning
  ceiling. **F2: and the tree has already ruled against taking that
  residual** — `emit_vm.c:12199-12213` writes out the structural
  span-equality argument and then declines it, because R21 split it into
  "erasure STRUCTURAL, span-equality BELIEVED-WITH-GATE" after K17/K18; a
  hard end bound would make a *believed* claim load-bearing in the
  unsound direction, so the residual is a GATE question, not a design one.
  **F3: the census's first cut was the wrong cut.** `RX_ENGINE` ×
  `RX_VM_PREFILTER` reads "26 hybrid"; adding `RX_ENGINE_WHY` shows 26
  patterns are VM *because of a capture group* and only 17 of those are on
  the hybrid, while 10 of the 27 hybrid rows carry `RX_NCAPS 1` and assign
  no groups at all — and those same 10 are exactly the rows where `mrl_win`
  is false, so captures and an exact end coincide on this population and
  nothing makes them coincide in general. Of the 9 capture-forced rows with
  no prefilter, **7 are patterns no DFA can express**, leaving the hybrid's
  genuinely unserved population at TWO, for [OPT-4.2]'s nullable reason
  that `f2_rescue_split.md` already owns. **F5 is a citation lesson worth
  the read**: two of sixteen `file:line` cites were wrong, and neither by
  ordinary drift — one was copied from another document in this repository
  and was exactly as stale as that document with nothing marking it, and
  one was a line number read off an EMITTED ARTIFACT rather than the
  emitter, which is precise, checkable, points at the wrong file, and
  survives a "does this line exist" check (reading the real site then
  showed there are TWO prune macros, not one). Ranking delivered:
  **one-pass DFA first** (the only construction in the survey that gives
  leftmost-first captures from a DFA, and `rx_match_anchored` is already
  the anchored capture-assigning call it would replace), (a)'s residual
  second, **TDFA a recorded deferral** (it replaces determinization AND
  minimization, and its published disambiguation policies are
  leftmost-greedy or POSIX — neither is PCRE preference; re-open condition
  named as a fragment-level tagged machine, which `APPROACH.md` §2 tier 3
  already calls "a later upgrade"). Nothing owed.

- `c2design_report.md` — **cycle-2 DESIGN NOTES** (2026-09-22, lane
  `c2design`, opus; docs-only, nothing under `src/`/`cli`/`lib/`/`tests/`/
  `docs/spec/`, pcrec-bench read-only, no timing). Delivers
  `docs/design/reqbyte_freq_pick.md` (**BUILD**: `[OPT-REQBYTE]`'s pick by
  argmin over a byte-frequency prior, PCRE2's rightmost rule surviving as the
  tiebreak) and `docs/design/reqpos_2b.md` (**BUILD**: `[OPT-REQPOS]` tier 2b
  as the necessary literal RUN; tier 2 declined and not a precondition). Read
  the report for thirteen findings, headed by the one that reshapes the first
  note: **the static byte-frequency prior ALREADY SHIPS** at
  `src/opt/prefix_k.c:91` with `[OPT-OFSK]` as its consumer, a sum check, and
  a header naming D83's findings file as the replacement for that one
  function — so the pick is a second CALL, not an interface, and it already
  delivers all three of `reqpos_census.md` §5's whole-call wins with no
  findings file (11 of 12 `capability` movers go to a strictly rarer byte in
  the bench's own subject, 0 to a commoner one). Also: `firstset_design.md`
  §5.2's proposed `double pcrec_findings_density` is refuted by
  `prefix_k.c`'s own stated integer rule; the census's "three whole-call
  answers" counts two rows pcrec already WINS, so the pick's honest D119
  improve population is 0.4294 weighted and not 1.4617; tier 2b reads no
  offset from the match start at all; 2b's decline rule cannot come from
  `freq`, by arithmetic (an independence product over-predicts the measured
  run gain by 5×/8×/**3,257×**); a run's gain is not a function of its length
  (the longest finite-gain run in the population, 8 bytes, has gain 1.00×);
  and constant-length `memcmp` lowers to one load + one compare at L ∈ {4,8}
  on gcc-16, which is a better emitted form than the row's own
  `memcpy`-into-`uint64` sketch and avoids `[WORD-FOLD]`'s over-read question
  entirely. Two drive-by corrections flagged and not fixed: `coding_guide.md`
  §3.1 and `src/gen/CLAUDE.md:25` both cite `src/core/limits.def` for
  `PCREC_ARTIFACT_ABI`, which lives at `src/gen/emit_dfa.c:51`; and bit 31 is
  the last bit spellable `1u << N` in the flags enum.
  **A SECOND ROUND the same evening** works Frank's consideration that the
  `freq` value DEPENDS ON THE ENCODING (`reqbyte_freq_pick.md` §3, a new
  top-level section with the old §3-§9 renumbered; `reqpos_2b.md` §2.3's new
  paragraph). The shipped table is keyed to `byte` by its own contents — its
  whole 0x80-0xFF half is the 2 ppm FLOOR, so under `-e utf8` it calls the
  bytes a Latin corpus uses most the rarest there are — witnessed live on
  `é@`, where the argmin would take 0xC3 (the shared UTF-8 lead byte) over a
  genuinely rare `@`, with the shipped compiler confirming today's `"64"` and
  `@é`'s `"169"`. Population ZERO on the corpus at both encodings and on the
  bench, which is the state in which a hazard ships unobserved, so event 1
  applies the pick under `byte` and DECLINES elsewhere, falling back to
  today's exact answer and making the `-e utf8` identity gates a free control.
  The encoding KEY is one `DATA`-scope schema row the format lacks, spelled
  out and left to `[DD-13b]`; and on code points vs bytes the answer is both
  as two named values — a user's exemplar carries BYTES keyed by encoding
  (an exemplar with invalid UTF-8 has no code-point histogram at all), the
  shipped named analyses carry `cpfreq` and derive to bytes through the
  encoder the tree already owns.

- `optimpl2_report.md` — **[OPTLOOP.1.impl] BATCH 2** (2026-09-22, lane
  optimpl2, opus): `[OPT-FREQPICK]` + `[OPT-REQPOS]` tier 2b as ONE `abi`
  29 → 30 event — the necessary byte chosen by ARGMIN over the shipped
  byte-frequency prior (byte encoding only), and the necessary literal RUN as a
  second accumulator on `reqbyte.c`'s own walk with its own axis (bit 31, with
  the `1ull` widening of the flags enum), its `<PREFIX>_REQ_RUN` stamp, one
  emitted scan loop for both engines, and `pcrec_sb_cstr` as the emission kit's
  third vocabulary. Read §0 for three findings, of which two are refutations of
  the ratified notes' own acceptance measurements. **`reqbyte_freq_pick.md` §8
  item 4's "`-e utf8` reads ZERO movers" is FALSIFIED by the combined event**
  and true only with `-fno-req-run`, because the RUN is deliberately not
  encoding-gated while the PICK is — all 449 utf8 movers are run gains and zero
  are byte-pick moves, and `-e utf8 -fno-req-run` reads 0 of 2,836, which
  separates the two mechanisms instead of asserting a property of their sum.
  **`reqpos_2b.md` §5.5 arm 2's `-fno-req-run` byte identity was UNAVAILABLE as
  written** until the new bit joined `rx_info.flags`' `strategy_denials` mask —
  and the three batch-1 bits are STILL outside it, so each of them moves five
  bytes of that initializer on every artifact including ones it cannot act on,
  which is the defect the mask's own comment records as measured on bit 19.
  **And the one arm of the run walk where the conservative answer deletes a
  match is not in the design's table**: `reqpos_2b.md` §2.2 lists a min-0
  repeat as contributing the empty byte set and says nothing about
  CONTIGUITY, so the first build joined the two literals around one and
  reported a four-byte run for a C-comment pattern — true of the match where
  the repeat takes zero iterations and false of every other. *An accumulator
  that carries a JOIN needs an arm for every node kind that can sit BETWEEN the
  things being joined, which is a larger set than the kinds that contribute to
  the thing being accumulated.* Movers census (base-vs-tip, same `-o`
  basename): 475 of 2,814 at default (406 gain a run, 69 move the byte with no
  run, 0 to a commoner byte), 449 of 2,836 under `-e utf8` (all run gains), 0
  under `-e utf8 -fno-req-run`. Also worth reading: §7.1, a check needle built
  from pattern-derived bytes is an untrusted regex (`grep -q` on a run starting
  with `*` read NOMATCH against text verbatim present); §7.2, the `-Wcomment`
  hazard firing twice on the LANE's own comments before any emitted text; and
  §4's two abi readers the ritual's grep is structurally blind to, both found
  by running the suites that count. `make test-axes` (restricted) and the full
  `make test` are chained detached as the lane's last act, log paths in §6.

- `nullanch0_report.md` — [NULLABLE-ANCH] STEP 0 (2026-10-08, lane nullanch0, sonnet, measurement only, nothing under `src/`): the compile-side census. The decline `lang_nullable_declinable` reads BARE nullability, which is `true` for `^`/`$`, so `^(\s+)*$` and `^(([a-z]+)*)+$` lose their prefilter though their only empty match needs offset 0 AND offset n. Corrected predicate: an E1 fact `empty_admits` (empty-path start/end mask sets). Live population 5 of 4,262 (the two bench cells + 3 corpus patterns); 9 more `vars` rows are stamped declined with the wrong cause (F1). `-fprefilter` twin: 22 ns vs 3.4 ms / STEPS give-up on near-misses, ~2-3x tax on 60 KB matching subjects; answer differential 0/88k. Census, probe, timing and differential in `docs/dev/optloop/nullanch/`.

- `recidtri_report.md` — TRIAGE of `run_recursion_identity.sh`'s 5 REDs on main 77b6b37e (2026-10-08, lane recidtri, sonnet): both classes are CHECK-side, found because the gate (opt-in, not in `TEST_SECTIONS`) never ran to completion after [ART-POSS-ARMS] added its `poss-arms-moved` bucket. (1) 10 default-axis regions: arm A is engine-selecting, moved them to the DFA where the VM-only stamp does not exist; the context-node set now tries the arms second (`poss-arm-a-engine-flip-moved`, named `POSS_FLIP_PATTERNS`). (2) 21 stamped-but-unchanged artifacts: the stamp counts verdicts on source-possessive/atomic loops, which mark nothing; excused only by a text census (`POSSRC_POP`) with a floor. Three failing-direction plants red; full gate 16/0. Finding: the stamp is not consequence-aware (optional design question).

- `<lane>_rulings.md` — the manager's rulings to a lane, written BY FILE while the lane runs (a busy lane reads messages only when it idles; the file is polled at each stage boundary — memory `pcrec-lane-hold-lift-artifact`). GITIGNORED BY DESIGN (see .gitignore): it is live coordination, not a deliverable; the lane's report §"Rulings received" restates every ruling that shaped the delivered work, and the journal carries the manager's side. When a delivered worktree is removed, its rulings file is copied here as a LOCAL, still-ignored file (edge1, w13 on 2026-09-04; lim2's was lost with its worktree — its rulings 1-5 are in lim2_report.md §7 and 6-7 in journal parts 62-64) — these local files do NOT travel by git (memory `pcrec-two-machine-split`).

- `w3_report.md` — [REVW.3] WAVE 3 (LAYERING) (2026-09-19, lane w3, opus):
  the dump tier to `src/dump/`, `src/gen/enc/` to `src/enc/`, the layer
  model in tool and prose, the rxt minimal cut, and `internal.h`'s
  declaration tail grouped by defining layer. Five item commits, every one
  byte-neutral on all four `scripts/emit_sweep.py` streams at full reach
  (3,938 argv rows x 3 shapes + 96 composition artifacts, 0 movers / 0
  asymmetric everywhere), NOT an `abi` event, no `docs/spec/` hunk owed,
  nothing owed at hand-off.
  Read §0 first — three things, of which two are refutations of the
  charter's own pricing. **The call-level back-edge census is 30, not the
  19 lens 6 §2.3 predicted**: filing `core/compile.c` in a `driver` tier
  does reclassify its 20 pipeline calls as forward edges, and it CREATES
  22 new ones pointing the other way, every one of them `ctx_fail` or
  `ctx_nomem` — *the file is itself two layers, the exact shape lens 6
  diagnosed one level up for the directory*. The item-1 dump move
  accounts for the whole 39 -> 28 drop on its own (the two L4 rows), and
  §2 separates the three numbers cleanly. **Lens 6 priced that same move
  at "0 anchors" and said in the same section that it had not run its own
  coupling grep**; run here it is two sabotage rows and 62 live citations.
  And **one check needed a fix rather than a substitution**:
  `run_cpset_structure.sh`'s CHECK 1R greps a HISTORICAL tree, so
  re-spelling its `enc.h` path would have kept the required red while
  silently changing its cause from "the field is absent" to "the file is
  absent" — *a relocation can convert a check's red into a different
  claim with nothing failing.*
  Also worth reading: §1's item-4 note on why the rxt cut costs one more
  edited file than lens 6's "2 files" (renaming `compile_driver` would
  stale ~30 comments including four `--list-axes` strings a caller reads,
  and exporting it unprefixed is lens 9's P5 hazard, so the static driver
  keeps its name behind a `pcrec_`-prefixed face); §1's item-5 note that
  the guide's own `-Wcomment` rule, read that morning, still cost a build
  (`src/core/*.c` inside a C comment); §3 on being
  `scripts/emit_sweep.py`'s first customer (it needed no change; the
  REACH figure, not the pass count, is what makes a zero-mover result
  evidence); §5 flagging the `APPROACH.md` §8 rewrite for Frank; and §6,
  headed by **wave 4's brief must cite `src/dump/axes_dump.c`**.

- `utf8k53_report.md` — [K53-SELRETRY] (2026-09-10, lane utf8k53): the
  OPTIONAL-CONTRIBUTOR DROP LADDER. On an emitted-size cap refusal with the
  optional anchored machine present, `compile_driver` drops it and re-emits;
  `\p{L}` under `-e utf8` compiles at default axes and the sixteen parked
  blocks are back in `tests/utf8/`. No new stamp, no `abi` bump. Read it for
  four things.

  **§4 is the finding the row did not predict**: the corpus population of the
  fix is NOT the `\p` family. Eight patterns stop refusing and every one is a
  wide literal alternation from `tests/rxtsource/fixtures/
  bench_altwide_0_2.rxtin` — pcrec-bench's own `altwide` witnesses — because
  the codegen census compiles corpus `pattern` lines with no encoding, so the
  six `\p` names are `byte`-clamped and tiny there. That discharges K53's own
  "filed as an ENGINE issue, not a Unicode one" rather than merely asserting
  it, and it MOVES THE REFUSAL SET, which [LIM-2]'s charter ("the refusal set
  moves NOT AT ALL", with the bench's altwide refusal table as its
  before/after control) has to be re-based against.

  **§5 is two checks going red for the right reason.**
  `run_anchored_match.sh` §5's fourth bucket — "the anchored machine
  overflowed a STATE cap" — was defined BY ELIMINATION, so the eight landed in
  it and the check advised re-deriving a 4,096-state ceiling the population had
  never approached: the right alarm with the wrong cause. And the
  `tests/rxtsource` census caught a defect in the lane's OWN corpus move (the
  splitter's last group ran to end-of-file, duplicating four blocks into
  `axis04`) that NO test could see, because the duplicates compiled and
  answered correctly. *A bucket reached by elimination is one that will one day
  hold something else.*

  **§6 is why the design promise broke.**
  `anchored_match_unwrapped.md` §5.2 enumerated the budgets the optional
  machine is charged against by walking `pcrec_build_dfa`'s PARAMETERS, and
  the emitted-bytes cap is charged three machines downstream where "whose
  bytes are these" is unanswerable — so the enumeration was complete in the
  code it read and incomplete in the property it claimed. *"Optional" is a
  claim about every resource a component consumes, and they are not all
  charged where it is built.*

  **§1.2 answers the brief's ladder question and §2 its stamp question**: the
  general "drop optional contributors" shape IS right and ships as an ORDINAL
  with one rung, because a second rung needs an ORDER and an order is a
  measured run-time cost per contributor that a sample of one cannot supply;
  and the event reuses `ESEL_SIZE_CAP_RETRY` rather than minting a value,
  since the two rungs are mutually exclusive BY ENGINE and the artifact's own
  axis stamps therefore say which fired.

- `clstudy_report.md` — [CLS-TREE] THE STUDY (2026-09-11, lane clstudy,
  opus; study only, nothing under `src/`/`tests/`/`docs/spec/`). Delivers
  `docs/dev/cls_tree_study.md` + `studies/cls_tree_study/`. Read it for
  three things. **The general form covers TWICE the population the shipped
  special case does**: 8 of the 41 distinct byte classes in the corpus take
  a one-cube test and only FOUR are case-fold pairs — `{a,c}`, `{g,k}` and
  `{A,B,a,b}` get 32-byte bitmap tables today because [FORM-CHAR]'s
  `(lo^hi)==0x20`-and-both-letters classifier is structurally blind to
  them, while the kit's O(k) `cube_of` reaches all eight without being told
  what caselessness is. **The expensive half of the analysis did not pay**:
  the exact Quine-McCluskey minimizer — Constraint 1's own textbook answer —
  costs 4.9x the discovery time to change 10 of 126 sectionings for 0.36%
  fewer ops, and was dropped. **And three bugs its own instruments caught**,
  each recorded for the instrument rather than the bug: a cost model that
  prices a form without materializing it is only safe if something
  independently builds and checks; two implementations of one algorithm
  disagreed on 12 of 36 cells while each stayed self-consistent; and a
  Pareto point dominated on BOTH axes is a modelling error, not a result —
  the sweep built to characterize a trade-off refuted the cost model that
  generated it. Headline: `\p{L}` 227,409 object bytes today vs 4,359;
  discovery 26.4 ms on the worst real set, so the D77 verdict is that
  Constraint 2's pre-analysis cache is NOT triggered.

- `abifix_report.md` — [S5-ARM] landing validation for lane abifix's fix
  (2026-09-11, lane abifin: WIP commit d22ca9df already fixed
  `tests/fuzz/pcre2_abi.h`, this lane finishes the owed validation +
  disposition). The bug: [ORACLE-LINK]/D98's dlopen-to-direct-link
  conversion moved `#include <pcre2.h>` ABOVE `#define _GNU_SOURCE`/
  `#include <dlfcn.h>` on the false claim that `pcre2.h` "does not touch
  `<features.h>`" — it does, transitively via its own `<stdlib.h>` —
  silently reintroducing the `K-uprops-abi-order` hazard for every
  consumer on glibc, invisible on darwin for two days until the header
  was next built on the Linux reference box (S5-ARM), breaking
  `dladdr`/`Dl_info` in six suite stages. Fixed by re-ordering plus a
  new portable `#ifdef NULL #error` guard that fires on darwin too.
  Read this report for two things. **§3 is the utf8-count disposition
  (I-63: expected 1833, Linux printed 1829)**, derived from `git log`/
  `git diff` over `tests/utf8/` between the pins, independent of any
  live run: `[K53-SELRETRY]`'s own corpus-move fix (`880ba16d`) deletes
  exactly 4 duplicate blocks a splitter bug had put in
  `axis04_p_categories.rxt` on top of their correct home in
  `axis12_scripts.rxt` — 1833 counted the duplicates once each, 1829 is
  the correct post-dedup number and should replace 1833 anywhere else in
  the tree that cites it. **§5 is the Linux executor's exact 6-command
  re-run list** for the red stages (`make san`; `make test-registry`
  covering both PC-3 and PC-4, which are sub-stages of the one script;
  `ENC=byte`/`ENC=utf8 bash tests/uprops/run_uprops_tests.sh`, the utf8
  arm being the one to watch for the `[STORE] 387/387` line;
  `make test-atomic`). Darwin validation in §2 is all green and
  live-confirmed (uprops byte 47/0, uprops utf8 26/0 with `[STORE]
  387/387` exactly as expected, rxtsource 119/1/0, atomic_diff 8/0)
  except the long `tests/harness/run.sh tests/utf8/` count-confirmation
  run, launched last per BOILERPLATE's DO-THEN-FINISH and left OWED with
  its log path — corroborating evidence only, since §3's arithmetic does
  not depend on it.

- `m5close_report.md` — [M5.0] CLOSE-OUT RITUAL (2026-09-12, lane
  m5close, docs-only, nothing under `src/`/`tests/`). Runs the
  `compliance-refresh` skill over the whole milestone's changes: finds
  components 1 (generated construct index) and 3 (keyed annotations)
  ALREADY MATCHED the tree — the last compliance touch (`9bbdc0f9`, part
  of utf8s5's own lane work) already covered stage 5's script row, and
  neither K53-SELRETRY's fix nor [ORACLE-LINK]'s dlopen retirement moves
  anything `--list-syntax` reports (K53 is an engine/resource issue, not
  a grammar-recognition one). Component 2 (hand-written survey prose) WAS
  stale — the unicode-properties section still described K53 as an
  unresolved, permanent five-of-45-names size blocker, unaware of the
  2026-09-10 fix — corrected in place with the fix's mechanism and the
  corpus-population finding (the fix's real customer was pcrec-bench's
  `altwide` witnesses, not `\p`). `make test-registry` GREEN (PC-3 209/0,
  PC-4 62,872 cells/0 disagreements, definitions-oracle 354 cells/0
  disagreements) after a first foreground attempt timed out from box
  contention with lane rxtnul's concurrent `make test` — re-run
  backgrounded and polled via Monitor rather than blocking. Also moves
  `[M5.0]` to `plan_completed.md` verbatim (STATE flip + one appended
  completion stamp, no row content edited) and appends the
  milestone-close journal entry citing every stage's merge commit.

- `w231_report.md` — [DD-13b.W23.1] (2026-09-13, lane w231, opus): the
  SCHEMA TABLE and its surface. `rxt_schema.def` (66 rows), its reader,
  `--list-schema` as the seventh registry dump, leg A's dispatch rewritten
  as a WALK over the table (S0-S3 and the OPEN SUBTREE), the diagnostic
  CLASS tag at 62 call sites, ten structure-layer fixtures, W23-S3's six
  arms, S241/S244, five spec hunks and the `testee`/`option` withdrawal.
  Read §3 first: it is **four places the implementation note contradicts
  itself or the design**, each with the resolution taken — headed by §2.2
  and §6.1 disagreeing about whether W23 ROWS exist at this pin (resolved
  in §2.2's favour, because §2.3 is a contract the step signs and a
  DERIVED "not in this build" list needs rows), and by SW13 promising
  `version` is RESERVED with nothing implementing it (a keyword with no
  row refuses as UNKNOWN, which is the truth about a withdrawn production
  and a lie about a reserved one — so `version` got a row with a reserved
  sentinel wave and a third refusal sentence).
  §4 is what the build found: `RxtScope` was already taken by a
  file-local typedef in `rxt_compose.c`; the old hand tables' `wave`
  values had been STALE since F-Q1 collapsed W2/W3 and nothing saw it
  because every fixture greped the phrase and never the number; and
  **W23-S3's wave arm first read 0 rows out of a population of 7 and
  printed `0 of 0`** — bash's `read` collapsing the dump's empty TAB
  fields, `tt4m3_report.md`'s trap — whose transferable half is not the
  bash defect but that *an arm deriving its population from the data it
  checks must fail on an EMPTY population, or the first thing that breaks
  its extraction turns it green.* The cardinality arm likewise had to
  become dump-driven and TWO-DIRECTIONAL before S241 had a detector at
  all: the plant moves a row OUT of the at-most-one set, so an arm
  checking only that set passes under it completely.

- `w233_report.md` — [DD-13b.W23.3] (2026-09-15, lane w233, opus): THE
  FOURTEEN PRODUCTIONS. `pattern-esc` + `--pattern-esc`, `provenance`,
  `variant`, `ext`, the head declarations, `under`/`mc`/`@file:`, §2.22's
  derived-identifier call binding, the schema's `value` and `constraints`
  columns read for the first time, eleven fixtures, S240/S245, and the
  D80 spec delta. Read §4 first: it is **the two defects this step
  shipped and then found, both by measuring a production against all
  three legs rather than by reading it**. The sharper one is `under`'s
  KEY TUPLE — the extractor read a colon that the spelling does not have
  (`under <convention> <case-line>` is space-separated; leg C REFUSES
  the colon form by name), so the convention came out empty and every
  later component slid one place left: two `under` lines differing only
  in SUBJECT or only in STARTPOS were refused as duplicates **while the
  refusing fixture went red anyway**, for a reason with nothing to do
  with the rule. The regression is therefore the ACCEPT half, and the
  transferable form is that *a refuse-only pair proves a refusal
  happened and never that it happened for its rule.* The second is
  `prose_value` reading the whole line on an INDENTED one — `tok_len`
  stops at the first whitespace byte, so it measured zero — which every
  W1 caller was structurally unable to see because all of them sat at
  indent 0.
  §5 is what neither document named, headed by **the attachment branch
  holding three mistakes under one sentence** (a deeper indent under a
  childless kind; nothing open at all; a RAGGED DEDENT — and inside an
  OPEN SUBTREE the shared sentence named a rule the subtree does not
  have) and by **the wave tier's population going to zero**, which ate
  two fixtures and forced W23-S3 arm 4's repair: W23.1's *"a population
  of ZERO is also a failure here"* conflates the broken-extractor zero
  with the empty-tier one, and the fix is to assert the EXTRACTOR's
  health independently and then report the honest zero.
  §3 is six places the tree and the documents disagree, each with the
  resolution taken — headed by four aux fixtures that had to become
  HEADLESS (a FILE-scope production is a head declaration and the head
  has one parser, so §3.2's "all three ACCEPT" is unavailable at any
  point in W23 — r59-A2's disposition one production over) and by four
  design sentences the build measured FALSE (`oracle none <reason>` did
  not exist; an oracle's engine half was a strict `ident` while
  `variant`'s testee name was not; `provenance` was not required on a
  `freq` block; §2.18's sha256-syntax claim is structurally unavailable
  at this seam, and the `--list-schema` `surface` row that declares the
  non-coverage ended MID-CLAUSE about to claim the opposite).
  `make test` and `make mech` are OWED (§6) — a battery held the box for
  the lane's whole working period.

- `w233a_report.md` — [DD-13b.W23.3a] (2026-09-15, lane w233a, sonnet):
  `include`'s HARNESS HALF, **PARKED, NOT DONE** — legs A and B are
  built and verified, leg C is built for the one thing it can do, the
  three fixtures/W23-S7/S247/the census pin/SW20 are OWED. Read §3
  first for the OWED list; §2 is the load-bearing finding a fresh
  agent must not re-litigate: **leg C cannot splice**, structurally,
  because `include` sits in `parse_rxt`'s `head_words` tuple (it is
  inherently head-scoped) and the seam ruling's head-bearing refusal —
  UNCHANGED — already raises an uncaught `ValueError` on any file with
  an `include` line, in both plain and `--dump` mode, VERIFIED live.
  §1.10.2's table reads "legs B and C" symmetrically for report/splice/
  failure-attribution; the tree says leg C's half is discovery
  SUBTRACTION only, never a three-way block-count comparison — the same
  r59-A2 disposition w233's own report already recorded for file-scope
  `ext`, recurring here because `include` cannot be moved to block
  scope at all.
  §1.1 is leg A: W23.3 never emitted an `include` ROW at all (§6.3a
  item 1's "a COLUMN on a row W23.3 already emits" was wrong about the
  starting state, though right about the SIZE of the fix) —
  `RXT_DECL_INCLUDE` now does, `value`=path as written, `name`=the
  RESOLVED REAL PATH, resolved AT PARSE TIME (a deliberate, one-
  construct exception to "the head parser touches no filesystem",
  because `--list-source` is the only call the harness ever makes over
  an `include` line).
  §1.2 is leg B: entry-set SUBTRACTION (a pre-pass over the whole
  discovered set, before either dispatch branch) and SPLICE (each
  entry's closure walked depth-first, fragments INSERTED into `files[]`
  right after their entry rather than concatenated into one stream —
  which is what keeps every diagnostic correctly attributed to its own
  physical file for free, and what makes PROCS>1 correct with no
  fragment-aware code in the dispatch loop at all). Two real bugs
  before it worked, both worth reading for the general lesson: caching
  through `x="$(fn)"` is a no-op (command substitution forks a
  subshell; the cache write never escapes it) and `cd DIR && pwd` is
  LOGICAL, not `realpath(3)`'s resolved path (macOS's `/tmp` -> `/private/
  tmp` symlink silently broke every cross-directory include-target
  lookup). Verified by hand against six constructed scenarios (flat/
  nested/cross-file-duplicate/PROCS=2/named-absorbed/corpus-control) —
  the shipped corpus has zero `include` lines and cannot exercise any
  of it structurally.

- `w234_report.md` — [DD-13b.W23.4] (2026-09-15, lane w234, sonnet):
  `--list-source`'s FOUR `#section` blocks (`provenance`/`variants`/
  `cases`/`aux`), three appended pattern-row columns (`tags`/`oracle`/
  `esc`), four new head-row kinds, and the FORMAT-READER SURVEY's own
  R5/R6 repair (both made SECTION-AWARE, never a hand-written section
  list). Read §1.4 first: **six PRE-EXISTING checks needed the same
  repair** the moment a fixture's own case line legitimately grew a
  `#section cases` block, each reproduced as a genuine regression
  against a scratch build of the branch point before being attributed
  to this change. §1.5 is S242/S243/S246 and W23-S6, worth reading for
  two corrections the hand-verify caught rather than the first draft: S242's
  actual symptom is a stronger, TOTAL refusal (not the block_line drift
  a first reading predicts — the root frame's `f->base` only reaches
  BLOCK scope through the opener transition at all), and S246 variant
  (a)'s first draft sabotaged the WRONG scope's `ext` row (FILE instead
  of BLOCK, caught because `aux_identity_edited.rxtin`'s own two `ext`
  blocks are block-scoped and the plant went silently unexercised). §2
  is a FINDING: the withdrawal-absence check's data arm cannot tell a
  withdrawn `config`-body directive from an `ext` BODY line spelled the
  same way — this lane's own first-draft fixture used `testee`,
  `format_design.md`'s OWN worked example's exact word, and tripped it;
  fixed by renaming rather than narrowing the check (a design question
  left to the manager). §3 dispositions (does not resolve) the
  `w233_report.md` §3.2 OPEN ITEM on a `pattern-esc` row's dump VALUE
  disagreement between leg A and legs B/C — population zero, the `esc`
  column added here answers a different question, and which of the two
  should change is escalated rather than guessed. 191/0/0 (was 184/0/0
  at the branch point), census 210/3936/28943 unchanged, no `abi` event.

- `w235_report.md` — [DD-13b.W23.5] (2026-09-15, lane w235, sonnet): THE
  FINAL W23 STEP. Two manager rulings implemented — R-A (the pattern-esc
  dump-value seam, A-vs-(B==C) excluded by design, given its first
  non-zero population by `pattern_esc_value_seam.rxtin`) and R-B (the
  withdrawal-absence check's data arm narrowed STRUCTURALLY, an indent
  stack tracking attachment under an `ext` opener rather than a keyword
  list, restoring `aux_identity.rxtin`'s `testee` spelling and reverting
  w234's `ref` workaround) — plus `mc_illformed_utf8.rxtin` (SW7's owed
  W23.3 fixture) and W23-S5, the `all-readers` population check
  (receipts written only when all three legs actually ran, by two
  functions and nothing else). Read §2 for two NEW findings the dry run
  surfaced: leg C refuses any file whose FIRST block opens with
  `pattern-esc` (S242's own finding one leg over, meaning
  `opener_pattern_esc_pair.rxtin` has never been three-leg-reachable
  either), and `--source`/`--target`'s config resolution silently
  prefers a target's `engine vm` over an explicit CLI `--engine=dfa`
  with no diagnostic (`cli/main.c:890-891`) — exactly the "silence is
  not acceptable" shape bench check F2 asks about. §3 is the bench
  41-check dry run itself: 25 of 41 runnable, 20 green, 3 red with an
  already-documented cause (A1/A2/B5, each reproducing `w23_impl.md`
  §5's own predicted findings live), 1 red and new (F2), 1 the
  dissolved-premise shape (B6), 16 not-runnable (missing tool/sibling
  repo, or the box constraint on G1). §4 is the consolidated
  `w23_impl.md` correction list gathered from all five step reports
  (two real corrections, both already recorded in their own reports:
  w232's `indent_under_m.rxtin` class, w233a's `include` two-leg
  symmetry). 201/0 (was 191/0), mech field validation 256/256 valid
  including new sabotage S248 (a withdrawn `config testee` row's return,
  hand-verified DETECTED against the parser arm alone).

- `rulefix_report.md` — (2026-09-15, lane rulefix, sonnet): Frank's two
  rulings on w235's two findings above, implemented. **Ruling 1**: an
  explicit CLI `--engine=` now wins over a target's `engine vm` row in
  `cli/main.c:890-891` (was silent), with a non-fatal stderr diagnostic
  naming both sources and values — "explicit" is `ts.opt.engine !=
  PCREC_ENGINE_AUTO` at the point `apply_target` reaches the row, since
  that field has exactly two writers in the tree and no separate
  tracking machinery was invented for the `--engine=auto`-vs-unset
  ambiguity the ruling itself names as acceptable to leave unresolved.
  `docs/spec/cli.md`'s "the file wins" rule gains the one named
  exception. **Ruling 2**: `verify_rxt.py`'s leg C now accepts
  `pattern-esc` as a file's first block opener (`first not in
  ('pattern', 'pattern-esc')`), fixing the defect w235 found rather than
  documenting it as a seam. `opener_pattern_esc_pair.rxtin` (S242's own
  fixture) is now reachable by all three legs — re-verified live and
  given a permanent three-legged extension of S242's check, not just a
  hand-verify. Zero corpus population moved either way (0 shipped files
  open with `pattern-esc`). `tests/rxtsource` 205/0 (was 201/0: +3
  ruling-1 checks, +1 ruling-2 three-legged check), `tests/cli` 284/0,
  `make strict` clean. PARKED on `lane/rulefix`, not merged — a battery
  was in flight for the lane's whole working period; full `make test`
  is owed to the manager at the next one.

- `battriage_report.md` — triage of the 2026-09-15 W23 merge battery's two
  non-chartered reds (2026-09-15, lane battriage, sonnet; log-reading +
  targeted fixes only, `make test`/`mech`/`san`/`axes`/`lint` never run —
  the battery's own mech/san/axes/lint stages were still running for this
  lane's whole working period). Both fixed and PARKED, not merged. [K37]:
  `tests/rxtsource/run_rxtsource_tests.sh`'s W23-S6 arm-2 build invoked
  `"$PCREC" --source` bare in two subshells; wrapped in `"$TIMEOUT_BIN" 30`
  to match arm 1 and every other `--source` site in the file. The
  `run_cpset_structure.sh` CHECK 3 manifest drift is the sharper one: both
  moved `EMITTED_BYTES` rows are traced EXACTLY (byte for byte, verified
  by recompiling both witnesses with `--emit-main`) to the already-ratified
  `05c27b43`/`e1bf0025` [PORTFIX] abi-25 label fix already on this branch
  — a legitimate consequence, not a regression — and re-recorded
  deliberately. **The finding worth carrying forward**: `e1bf0025`'s own
  grep-based abi-bump re-pin sweep (grepping for the literal old abi
  number) structurally cannot find a manifest like this one, whose rows
  never cite an abi digit at all but whose byte-count VALUES move anyway
  — a second reader class ("content depends on the scaffolding" vs. "text
  cites the abi number") the ritual's grep needs to widen to cover.
- `k57fix_report.md` — [K57] FIXED (2026-09-15, lane k57fix, sonnet): a
  `|` block scalar's dedent strip was a byte count, so a continuation
  line indented less than the block's own dedent depth had content
  silently deleted; now a REFUSAL by name, class `value-shape`, in all
  three legs (`src/parse/rxt_source.c`'s `read_prose_region`, `run.sh`'s
  `prose_take`, `verify_rxt.py`'s prose-region arm). Worth reading for
  the leg-B finding: a streaming per-line reader cannot just clear
  `prose_open` on the first refusal, because the region's remaining
  lines then fall through to the top-level dispatch and raise a SECOND,
  unrelated `structure-attachment` failure that `extract_class`'s
  last-bracket read reports instead of the real one — found live on the
  new three-leg fixture (`prose_dedent_body.rxtin`), fixed with a
  per-region latch (`prose_bad`). `prose_dedent.rxtin` is unchanged in
  content and inverted in assertion, exactly as r59-R4 predicted.
  `docs/spec/rxt_format.md`'s S3 section gains the dedent-decode rule it
  never stated (only the region's extent, before this). PARKED on
  `lane/k57fix`, not merged — the box was under BOILERPLATE's
  one-heavy-suite rule (lane dialsweep) for the lane's whole working
  period, so only rxtsource + strict ran; full `make test` is owed to
  the manager at the next merge battery.

- `dialdesign_report.md` — [OPT-DIAL] STEP 1, THE DESIGN (2026-09-16, lane
  dialdesign, opus; design only, nothing under `src/`/`tests/`/`docs/spec/`).
  Delivers `docs/design/opt_dial_design.md` and REVISION 2 of
  `docs/design/opt_dial_inventory.md`. Read §1 first — three findings, each
  of which a D6 panel should attack.
  **§1.1: the FIRST SIZE NOTCH IS EMPTY and no threshold fixes it.** Among
  the axes whose denial SAVES bytes, the measured penalties jump from
  1.00× straight to 1.794× — so every tier-one bound below 1.794 makes
  notch `−1` identical to the middle on every discrete row, and the first
  bound that does anything makes it identical to `−2` instead. The λ row
  reaches the same conclusion by an independent route (its ops cap admits
  nothing between the middle's 108 probe ops and the frontier's next point
  at 175), which the report flags as a confirmation with the caveat that
  one set is all the λ evidence there is.
  **§1.2: the FOUR-UNITS problem collapsed to ONE unknown.** Frank's
  threshold rule is stated in one unit and the inventory's rows carry
  penalties in four; the note fixes the unit as the whole-match multiplier
  and converts a COMPONENT row exactly as `1 + φ(m−1)`, which turns a
  guessed threshold into a falsifiable sentence — *`-fno-tiered-entry`
  belongs in the min-size column iff per-call entry cost is at most 24.6%
  of match time.* The report records the near-miss: an earlier draft
  invented a second "regime" with a guessed cross-regime factor, produced
  the identical table, and hid the unknown inside the guess.
  **§1.3: λ and the discrete table are NOT consistent at the extreme, and
  the reason is structural.** The consistency test is a ratio test
  checkable TODAY without the calibration constant (`ρ/σ` constant across
  positions), and it fails at `−2` — because `x₂` is a hard SAFETY CAP
  while λ=0 is a pure objective with no safety term, a shape difference no
  choice of λ repairs. The repair gives the DP the same cap
  (`ops ≤ x₂ · ops(middle)`), which `\p{L}` passes at 1.91× against 2.00×
  — and the report declines to treat that near-agreement with
  `-fno-anchored-dfa`'s own 1.99-against-2.00 as corroboration, since the
  two share no mechanism.
  §2 is what REVISION 2 found wrong in STEP 0, **none of it because a
  number moved**: the draft policy table violates STEP 0's own allowlist
  rule in STEP 0's own document (the rule in §6, the table in §3, nothing
  tying them — `learnings.md` §3's shape one document earlier in the
  pipeline); the dial's flagship `--vm-entry-shape` row has its two axes
  measured on two DIFFERENT PAIRS of rungs and the rung the default selects
  has no measured run time at all; and two axes had landed in `tuning.md`
  since STEP 0 and were never inventoried, one of which
  (`-fno-startpos-guard`) is the one axis in that document that is not
  answer-identity-preserving and so introduces a bucket STEP 0 lacked.
  §3 carries five findings the brief did not anticipate, headed by
  `-fno-anchored-dfa`'s min-size cell being admissible only as a
  DEPENDENCY on `[K53-SELRETRY]`'s drop ladder, and by the K45 check the
  dial needs being one the axes sweep structurally cannot be (the refusing
  SET compared as keys, never as a count, because this design's two
  refusal hazards run in opposite directions and a count would let both
  slip through at once). §4 is the method note on where the percentages
  came from and which denominator the threshold rule uses; §6 is the
  seven-item Frank queue. `make strict` GREEN; nothing owed.
- `dialimpl_report.md` — [OPT-DIAL] THE IMPLEMENTATION (2026-09-16/17, lane
  dialimpl, opus): `--tune=N` and its five aliases, the pinned policy table
  (`src/core/tune.c`), the `tune` config directive with D93's file-wins
  precedence, the `<PREFIX>_TUNE` stamp, abi 25 -> 26, six checks, three
  sabotage rows and the D80 spec delta. **Read §1 first: the RATIFIED `−2`
  cell violates the design's own eligibility gate, and the check the design
  chartered found it on its first run.** `--tune=min-size` COMPILES
  `[^\p{C}\p{M}\p{P}]`, which the other four positions refuse at
  `PCREC_MAX_EMIT_BYTES` — a refusal-set move, which §6.2 forbids in either
  direction. The cause is `-fno-premul-table`'s unconditional `−2` denial,
  verified independent of the dial (the bare flag does the same thing at the
  identical byte count), and the reason the table missed it is that **§3.1's
  gate 2 was asked of three rows and never of that one**: its citation argues
  `y`, `x₂` and `φ_scan`, the size and time gates, with the refusal gate
  simply absent. The general form is worth more than the cell — *any size
  lever large enough to matter can rescue a pattern the caps refuse, so gate 2
  is a question every size-side cell must be asked*. Filed as **K59** with
  three dispositions, all Frank's, rather than narrowed by the lane (k49fix's
  precedent); the corpus population is ZERO, which is exactly why the design
  bought the synthetic near-cap family and why with no F3 the hazard would
  have shipped unobserved.
  Also worth reading for four smaller findings. **The design's §5.3a manifest
  list is short by two** (it names ten `EMITTED_BYTES` rows; the file carries
  twelve), and **the named real witness moved +31 bytes where the design
  predicted 23-28** — its prefix is longer than `rx`, which is the design's own
  "compute the delta PER READER" instruction catching something. **A check's
  FAILURE MESSAGE is a second, undeclared claim about the space of causes**,
  found by this lane's own failing-direction validation: two arms went red
  blaming the WITNESS while the TABLE was wrong — `w23impl_report.md`'s
  generalisation met from the other side. And **the mech arm's `${f:-1}`
  default reads a MISSING suite log as DETECTED** rather than as ANOMALY,
  which is pre-existing across every arm and cost this lane one false
  DETECTED before the suite was committed.
- `dialsweep_report.md` — [OPT-DIAL] §7 SIZE SWEEP (2026-09-15, lane
  dialsweep, sonnet; measurement only, nothing under `src/`/`tests/`).
  Eight full-corpus passes (baseline + the six switches §7 names plus one
  bonus, `-fno-anchored-dfa`, §7 item 3) through `tests/harness/run.sh`'s
  existing `SIZELOG`/`RXTDUMP` hooks. Headline: `-fno-tiered-entry`
  graduates to a clean MEASURED TRADE (every one of 330 movers shrinks by
  a near-fixed ~1,953 B against the inventory's already-measured ~5x
  per-call win); `-fno-anchored-dfa` turns out to have the LARGEST reach
  of any switch in the whole inventory (43.39% of the corpus, monotone,
  worst case -266,794 B), replacing its old pathological-population-only
  size number. `-fno-altcls-merge`/`-fno-altcls-factor` mostly confirm the
  inventory's "likely a PURE WIN" hypothesis but each carries one real
  non-monotone counter-example, the same shape `--unroll=K`'s own curve
  warns about. `-fno-possessify`/`-fno-revdet` stay fully UNMEASURED —
  neither had a TIME number before or after; this sweep supplies only
  their size half. See `docs/dev/optdial_size_sweep.md` for the full
  per-switch memo and `docs/dev/optdial_size_sweep/` for the reproduction
  pieces. Does not edit `docs/design/opt_dial_inventory.md` itself (D80).

- `dfam12_report.md` — [LIM-2]/dfamin M1+M2 (2026-09-16, lane dfam12,
  sonnet; measurement only). M1 (candidate C's paper-partition-rule yield)
  was already fully measured by m1part (2026-09-04); this lane adds ONE
  new population m1part's own force-includes did not cover — K25's own
  chain shapes (`a{0,N}`/`(?:abcdefghij){N}`) — and finds ZERO yield
  anywhere on it (raw_n == min_n on every row; these are strict sequential
  chains with no redundancy for any candidate to find). M2 (candidate B's
  dominance prize) was DORMANT since 2026-09-04 and is built fresh here as
  a real, measurement-only `[PROBE-M2]` edit to `src/ir/nfa.c`/`src/ir/
  dfa.c`/`src/core/internal.h` (tags each `X{m,n}` tail-loop copy's NFA
  nodes, prunes a closure's position list the instant it is built, gated
  on `getenv("PCREC_PROBE_M2")`, byte-identical by default — measured, not
  argued). Real but NARROW over the shipped corpus (14.3% of 1,232 rows
  touched, 4.0% see raw-state relief, aggregate K7 relief 4.6%), rich and
  MIXED on `tests/counterk/counterk.rxt` (raw state count roughly halves
  on some rows; K7 charge alone drops up to ~2,000x on others with raw
  count UNCHANGED — two separable wins), ZERO on K25's chain shapes for
  the same structural reason M1 finds zero there, and — the sharpest
  finding — a REGRESSION on the study's own chartering witness: the K18
  census pattern goes from a clean 27,575-state compile to a hard refusal
  under the stand-in, exactly the open-loop-context brittleness
  `dfa_online_minimization_study.md` §4.3 (B2) predicted, now measured
  concretely. Read the memo (`docs/dev/dfamin_m1m2.md`) §8 for the lane's
  own B-vs-C read: neither measurement justifies building either candidate
  now, and a real verdict on B needs the general context-aware simulation
  preorder (never built here) plus the cross-product safety corpus §4.3
  already names as a precondition. The probe is committed SEPARATELY
  (not reverted) per the OPT5M2-PROBE precedent's second option, since
  `studies/lim2_m2/`'s harness links its `extern` counters directly — see
  that directory's own CLAUDE.md for what happens to it once the manager
  drops the probe commit at merge.

- `k60meas_probe.patch` — the [K60-PROBE] measurement instrumentation from lane k60meas (the `longjmp`-value candidate fix plus its attempt/absorption counters, gated on `PCREC_K60_PROBE`/`PCREC_K60_FIX`, byte-identical and behaviour-identical when off), DROPPED at merge per the dfam12_probe_m2.patch precedent; durable copy kept so the measurement is reproducible without re-deriving it. One file (`src/core/compile.c`), nothing depends on it. Re-apply with `git am` to rebuild the harness. See `docs/dev/k60_measurement.md` §4.
- `dfam12_probe_m2.patch` — the [PROBE-M2] measurement instrumentation (gated on PCREC_PROBE_M2, no-op by default), DROPPED at merge per the OPT5M2-PROBE precedent; durable copy kept because studies/lim2_m2/ links its extern counters (that directory's CLAUDE.md explains). Re-apply it to rebuild the M2 harness.

- `mojfix_report.md` — O-31 finding F4 triage (2026-09-17, lane mojfix,
  sonnet): **NOT A PCREC DEFECT, no `src`/`tests`/`docs/spec` change.**
  pcrec compiles and matches raw high-byte (>= 0x80) pattern-text
  literals correctly on every engine/capture axis, verified both on
  darwin/arm64 (default `char` unsigned, and again forced
  `-fsigned-char`) and as a light probe against the bench's own PINNED
  binary at the exact commit (a770139e) on the real x86_64 reference
  box. The bench's own `testees/pcrec/adapter.py:2961`
  (`pattern.decode("latin-1")` feeding a Python `str` into
  `subprocess.run`'s argv) corrupts every pattern byte >= 0x80 into a
  2-byte UTF-8 sequence before pcrec ever sees it — `os.fsencode`'s
  `surrogateescape` re-encode does not invert a plain `latin-1` decode,
  only a `surrogateescape` one — confirmed by direct `/proc/self/cmdline`
  measurement and by showing pcrec answers CORRECTLY on the exact
  (corrupted) bytes it was actually handed. Read-only to pcrec-bench per
  the scope mandate; the report carries the two candidate fixes (pass
  raw `bytes` in argv directly, or decode with
  `errors="surrogateescape"`) for the manager to relay.

- `f2rescue_report.md` — O-31 F2 (2026-09-17, lane f2rescue, sonnet;
  measurement only, nothing under `src/`/`tests/`): why the captures
  axis strips pcrec's own prefilter rescue on `trim-nested-star`, and
  whether the decline boundary can narrow to "declines only when a
  capture intersects the collapsed region." See
  `docs/dev/f2_rescue_split.md` for the full memo. Headline: the ask's
  premise needed two corrections first — `trim-nested-star` (and a
  second corpus instance found here, `evil-alt-nested`) never reaches
  the count-collapse rung at all (no counted `{m,n}` to collapse), so
  what fires is the collapse-AGNOSTIC default decline, not the
  rung-scoped one the ask names; and `winpath-near-miss` has zero
  capturing groups and is not in this population at all (its ledger row
  is the unrelated `auto`-vs-forced-`--engine=vm` comparison). Both
  declines derive from one local with **no capture conjunct** — captures
  matter only as one of several routes that force VM selection,
  independent of nullability. A constructed witness family shows the
  rung-scoped decline is STRUCTURALLY UNREACHABLE whenever captures are
  present (confirmed corpus-wide: 56+2 DEFAULT-decline hits, zero
  rung-form hits, across the shipped corpus and the bench's capability
  set). Verdict: the boundary cannot narrow by capture location at
  all — it is correctly testing GLOBAL emptiness-admission, which has no
  relationship to where a capture sits (demonstrated with a disjoint-
  capture witness that would wrongly build a lossy prefilter under the
  proposed narrowing). Recommends two design-event alternatives instead
  (a partial-admission prefilter; a VM step budget, the same lever O-31
  finding 3 already asks for), neither built here.
- `mechfix_report.md` — the mech arm missing-log default (2026-09-17, lane
  mechfix, sonnet): every suite arm's `[ "${f:-1}" -gt 0 ]` scored a
  MISSING/unscrapeable suite log as f=1 → a false DETECTED (S249's first
  run is the incident, flagged by dialimpl as pre-existing across all
  arms). Fixed at ONE general site — `score_arm`, the single place a
  scraped count becomes a verdict bit, all 52 sites routed through it
  (50 uniform + framebuffer/registry variants) — rendering
  `NAME:NO-LOG(<file>)` or the documented `ERRfail/?pass` cell and
  scoring `any_unmeasured` → ANOMALY (S155's vocabulary, outranked by a
  real `any_fail`), never a synthesized count in either direction. Read
  the report for the failing-direction transcript (the false DETECTED
  reproduced pre-fix on a temp tree, both anomaly variants shown
  post-fix), the healthy-path A/B (pre-fix vs post-fix driver
  byte-identical counts at the same HEAD), and the finding that S249's
  recorded `8fail/9pass` had already drifted to `11fail/9pass` under the
  k59rung merge — through both drivers, so the drift is the tree's, not
  the scorer's. PARKED on `lane/mechfix`; full `make mech` owed to the
  nightly checkpoint.

- `f3search_report.md`, `f3search_driver.c` — O-31 finding 3 ROUND 2
  (2026-09-17, lane f3search, sonnet; measurement only, nothing under
  `src/`/`tests/`): the bench's refutation of round 1 (`b"a"*17+b"!"`,
  all three captures arms >60 s, "first iteration never returning")
  answered with verdict **(a)** — the step budget is initialized ONCE
  per `<prefix>_search` call, shared across the per-startpos attempts,
  STEPS propagates out immediately, the reset does not refill, and the
  only re-arm (the deep tier) is FRAMES-gated. One call on the exact
  subject: 2.5-2.8 s typed `PCREC_ERR_STEPS` at both the tip and the
  bench's pin `a770139e`, all three arms; n=17 is exactly the first n
  where the budget fires (n=16 completes nomatch under budget). The
  >60 s is the BENCH's regime: `PROBE_ITERS["search_short"]=200`
  batches the subject 200×, each iteration legally re-pays the
  per-call budget (D51's own ~10 s-per-call envelope, pcre2's
  per-match-call shape too), and the 60 s alarm fires around iteration
  8 — the first iteration RETURNS at 2.73 s, measured with the bench
  driver's own loop shape. Recommends a bench-side fix only (break the
  batch on a first-iteration give-up; wall-cap the probe). The driver
  is the committed reproduction piece (encseam §3.1 shape + the bench
  batch loop).

- `codeguide_report.md` — THE WIRED CODING GUIDE (2026-09-17, lane
  codeguide, opus; docs only): delivers `docs/dev/coding_guide.md` (271
  lines) plus its three wiring edits — a root-CLAUDE.md situation-index
  row, a `BOILERPLATE.md` rule for code-writing lanes, and the
  `docs/dev/CLAUDE.md` entry — distilling the 2026-09-17 twelve-lens code
  review into rules a session writing C follows. Read the report for its
  CITATION VERIFICATION table (all eleven `file:line` cites opened on the
  lane's own tree rather than copied from a report; one corrected) and for
  three findings: the guide states the CURRENT `abi` value deliberately,
  accepting a known drift point the D76/D94 grep sweep will find, because
  a writer needs to know what to grep for; TWO of the review's rules have
  no home in the tree's own comments and this guide is now their only one
  (EP2's finding that no byte-identity gate reads the `--emit-ir` listing,
  and `replace.py`'s whole-file/line-agnostic anchor matching, which makes
  verbatim relocation free and RE-INDENTATION the thing that breaks an
  anchor); and the charter's comment-escape rule is narrower than the
  incident that produced it — lane `cmtfix` found TWO hazards, `*/` and
  `/*` (gcc `-Wcomment` under the harness's own `-Werror` `GENCFLAGS`),
  the second reachable with no `*/` anywhere in the file, so the guide
  states both.

- `fixnow_report.md` — [REVW.FIX] the code review's FIX-NOW pile landed
  (2026-09-17, lane fixnow, sonnet), ten commits in the synthesis's own
  order per `docs/dev/reviews/2026-09-17-code-review.md` §1: the
  `Job.scr_test`/`scr_desc` Ctx back-pointer (L8-F1, a live caller-abort
  on OOM); `san_scripts.txt` gains the cpset/mrl unit checks (L5-R0.2);
  the `lib/pcrec.h` header sweep (L9-P2/P7/P8 — the stale "utf8 not yet
  implemented" claim, `<PREFIX>_NCAPS` genericized, a false "order of
  magnitude" deleted); the `cli_parse`/`apply_target` libdirs leak plus
  `write_file`/stdout `ferror()` coverage (L8-F2/F5, discharging
  L10-L10-8); the FNV-1a helper pair (L3-F3, 9 sites deduped,
  byte-preserving); the "missing closing ) for group" `#define`
  (L3-F5, 8 sites + the registry_check.c ninth home, plus a stale
  check fix found while validating); headers for the 43 headerless
  ≥50-line functions plus the misplaced `emit_attempt` banner
  (L4-C1/C2 — read the report for the population re-derivation: the
  census tool's own `start_line` drifts on 7 of 76 rows, corrected by
  grep rather than trusted); `match_api.md` §8.0's worked example gains
  `-Wl,-dead_strip` (L6 §5.1); `select_engine.c:496`'s superseded claim
  corrected in place (L4-A2); and the pilot, `cg_walk`/`pr_walk` merged
  into `pcrec_ast_visit` (L1-X2, with both sabotage rows re-aimed and
  re-verified DETECTED at their exact pre-merge figures). Comment-only
  or byte-preserving throughout; `make strict` clean after every item.
  PARKED on `lane/fixnow`, not merged — `make test` was launched
  backgrounded as the lane's last act per BOILERPLATE and is OWED at
  hand-off (`build/fixnow_test.log` in the worktree); a bonus
  `tests/recursion/run_recursion_diff.sh` run (beyond the brief's
  stated bar, the most direct exercise of item 10's `callgraph.c` call
  sites) is also OWED, log path in the report.

- `waveu_report.md` — [REVW.U] WAVE U, the code review's NETS wave
  (2026-09-17, lane waveu, sonnet). Four deliverables, one commit each.
  L5-R0: `tests/lib/unit_cc.sh`'s `unit_build`, the one way an
  internal-property check is compiled, adopted in place at the seven
  pre-existing checks that link only `libpcrec.a` (a real
  `-Wmissing-field-initializers` gap found and fixed at
  `definitions_check.c` along the way). L5-R2: `tests/core/
  sat_arith_check.c`, the saturating-arithmetic agreement between
  `mrl_sat_add`/`vm_fadd`/`cg_sat_add` and their `_mul` siblings — the
  six functions dropped `static` (declared in `core/internal.h`, no
  `abi` event, never emitted text) — sabotage S254, the mech arm `core`.
  L5-R1: the ALLOCATION-FAILURE INJECTOR (`tests/core/alloc_inject.h` +
  `alloc_check.c`, opt-in `make alloc`, zero `src/`/`cli`/`lib` edits).
  **Confirms L8-F1 (fix-now #1, `23eb3d34`) in both directions**: built
  at that commit's parent, the `--engine=vm` witness `[a-z]{2,10}`
  reproduces SIGABRT live (`sb_grow`'s unattached-buffer `abort()`);
  on the current tree, cleanly diagnosed. **And found K60
  (`docs/dev/known_issues.md`, filed not fixed) on its first real
  run**: two other witnesses show `pcrec_compile` succeeding despite a
  forced allocation failure at a real rate (21%/8%) — a stale
  per-attempt retry-eligibility flag (`cx.size_cap_refused`/
  `dfa_overflowed`, never reset across `compile_driver`'s retry
  attempts) and the size-term ladder's own documented "any reason, this
  K is out" catch-all both silently absorb a genuine OOM into a
  successful compile from a later internal attempt — invisible to every
  answer-level check and to `ulimit -v`, which cannot steer to a
  non-final attempt. Three dispositions filed, none taken (K59's own
  precedent). L8-F6: a grep-derived allocation-site FILE-SET census
  (Section 0, `tests/resource/run_resource_tests.sh`) replacing a stale
  six-file hand list (found: two files had gained raw allocations
  unnoticed); a darwin-viable positive control (Section 2b, the
  injector, unconditional on both platforms — Section 2's `ulimit -v`
  approach has been the discipline's only control since [M4.7b] and has
  been skipped on this dev box since the 2026-09-04 Mac move, exactly
  the window F1 shipped in); three sabotage rows (S255/S256/S257, the
  discipline's first — zero before this wave), mech arm `resource`.
  Also fixes a real pipeline-exit-status bug (`"$BIN" | tee` reads
  `tee`'s exit code, never `$BIN`'s) found live when `make alloc`
  reported success despite visible `FAIL:` lines — `${PIPESTATUS[0]}`,
  the `run_registry_tests.sh` precedent, in both new scripts and in
  `run_core_tests.sh`. PARKED on `lane/waveu`, not merged — `make
  test` launched backgrounded as the lane's last act per BOILERPLATE,
  OWED at hand-off (log path in the report).

- `w1stage0_report.md` — [REVW.1] wave 1 stage 0 (2026-09-17/18, lane
  w1stage0, sonnet): the emission-kit wave's PRECONDITION stage, three
  deliverables, nothing under `src/`/`cli`/`lib/` touched. (1) The
  long-prefix full-corpus sweep (`tests/codegen/run_longprefix_sweep.sh`),
  repairing lens10_emission_kit_charter.md's [MECH-REACH] finding (the
  tree's only prior long-prefix control compiles the pattern `a`): 1,499
  of 1,500 `-p rx`-compiling corpus patterns also compile at the legal
  60-byte prefix boundary, zero gcc `-Werror` anomalies — no live K38
  recurrence found; committed baseline
  `docs/dev/w1stage0_evidence/longprefix_baseline.tsv`. (2) The `irsb`
  byte-neutrality arm (EP2's addition): a new block in
  `tests/codegen/run_ir_listing.sh` pinning the `--emit-ir` listing's raw
  bytes per pattern against a committed baseline — the stream none of the
  four standing `.c`-identity gates compare; pins the OUTPUT bytes, not
  the render mechanism (D108); sabotage S258 verified DETECTED (and
  UNDETECTED against the pre-arm commit, mech's own `git archive HEAD`
  shape). (3) The listing-reach census (EP2's addition): measures whether
  `run_ir_listing.sh`'s population reaches the rung emitters whose role
  text IS the listing — 27 of 41 `vm_rolef` call sites (66%) for the
  11-pattern fixture, 31 of 41 (76%) for the whole corpus at default
  engine selection, both missing lookbehind and subroutine-call emission
  entirely; recorded as a finding for a future stage-3 lane's population
  choice, not acted on here. See `docs/dev/w1stage0.md` for the full
  memo. PARKED on `lane/w1stage0`, not merged — full `make test` launched
  backgrounded as the lane's last act per BOILERPLATE, OWED at hand-off
  (log path in the report).
- `btriage2_20260918_report.md` — triage of `battery_20260918_051433`'s
  `test`-stage red (2026-09-18, lane btriage2, sonnet; the manager's
  battery on ubuntubudu pinned at 272bf970, the fix-now pile + wave U).
  Date-qualified for the same reason `btriage_20260917_report.md` is — an
  earlier, unrelated `btriage2` lane (2026-09-10) is on record under the
  plain name. **Verdict: the 272bf970 pin holds** — the entire red is ONE
  failure, a stale test-side witness with insufficient CPU-budget margin,
  not a defect in the fix-now pile or wave U. `tests/resource/
  run_resource_tests.sh`'s Section 1b `size_moved` loop shares Section
  1's `K7_CPU` (45s) budget; its row 1 witness
  (`(?:[a-z][0-9]){1,13000}`) measures 25.17s user CPU on the dev box —
  under 1.8x margin, well short of K7_CPU's own ~3x calibration
  convention — because its refusal path pays for TWO minimizations
  ([K59-PREMUL]'s drop ladder retries once before the final refusal;
  measured against the SAME pattern under `--max-emit-bytes=9000000`,
  which never retries, at 12.58s). ubuntubudu is a materially slower
  single core (AMD Ryzen 5 1600) than the Mac dev box that calibrated
  K7_CPU (Apple M1 Max), which is what turned an already-thin Mac margin
  into a real Linux CPU-budget miss — the battery's own trailer shows a
  near-idle box (load average 0.52 on 12 threads) at the time, ruling out
  contention. Also traced and ruled out: the three fix-now-pile commits
  since `cf0962e3` touching adjacent files (`66363dcd` header comments
  only, `5886e315` a byte-preserving FNV-1a helper refactor at `-O2`,
  `23eb3d34` an unrelated `Ctx` back-pointer attach) — none plausibly
  changes DFA-minimization cost, and row 2 of the same loop (measured
  11.27s here) shows no comparable slowdown. Fix: a new `SIZECAP_CPU`
  (default 90s) watchdog CPU budget scoped to Section 1b's two
  `watchdog` calls only — Section 1's own `K7_CPU` is untouched since
  that section's resource-ceiling IS the feature under test there.
  Re-validated locally: `bash tests/resource/run_resource_tests.sh`
  27/0/0 (1 platform-expected skip), `make strict CC=gcc-16` clean.
  `tests/resource/CLAUDE.md` updated (documents Section 1b, which the
  file's own section list had been missing since wave U added Section 0
  — a separate pre-existing staleness fixed in passing). PARKED on
  `lane/btriage2`, not merged — the manager's battery was still running
  its axes/san/lint/mech stages at hand-off.
- `santriage3_report.md` — TRIAGE of `battery_20260918_051433`'s `san`-
  stage red on ubuntubudu (2026-09-18, lane santriage3, sonnet; read-only
  log triage, fix built and validated LOCALLY on this Mac per K54 — no
  ubuntubudu run). **Verdict: the `272bf970` pin holds, does not slip.**
  `run_san_group: 37/38 scripts passed` — the sole failure is
  `tests/codegen/run_cpset_structure.sh` CHECK 4 (the interval-algebra
  model check), and it is class (ii): `main()` in
  `tests/codegen/cpset_model_check.c` never called `arena_free(&cx.arena)`
  despite every real `src/` path doing so at every exit — a pre-existing
  gap in a `tests/` unit-check program, unmasked for the first time now
  that wave U's `unit_build` threads `$SANFLAGS` into this file's compile
  ([REVW.U L5-R0.1]) AND LeakSanitizer is genuinely LIVE on ubuntubudu
  today (confirmed by this very report — K26's 2026-08-18 no-op finding
  no longer holds there). The shell's own FAIL label is misleading: the
  algebra never disagreed (`bad == 0`, "PASS" printed) — LSan's atexit
  leak report overrides the exit code the shell reads. Fixed with one
  line (`arena_free(&cx.arena);` before `return bad;`); local validation
  (plain build PASS/rc=0; the exact `SAN_CFLAGS` build with
  `detect_leaks=0`, this box's own K54-driven Darwin posture, PASS/rc=0;
  the WHOLE `run_cpset_structure.sh` script post-fix, 28/28 checks) —
  `detect_leaks=1` itself was never run locally, per K54's documented
  hang, so the literal "LSan no longer reports" is confirmed by code
  review (the only allocation site is the arena `arena_free` now walks
  and frees) rather than by a local repro; owed to the next ubuntubudu
  run. Also corrects the brief's own premise: `run_alloc_tests.sh` is
  NOT in `san_scripts.txt` at all (its own separate opt-in `make alloc`
  target) — wave U/L5-R0.2 added three manifest entries, not four, and
  `run_mrl_tests.sh`/`run_core_tests.sh` are both independently clean in
  this log. No manifest change made or needed. Branch `lane/santriage3`
  (`ddcc8c20`), PARKED, not merged.
- `k60meas_report.md` — K60 THE MEASUREMENT (2026-09-18, lane k60meas,
  opus; measurement only, K60 NOT fixed). The memo is
  `docs/dev/k60_measurement.md`; this report carries the commit list (with
  the `[K60-PROBE]` `src/core/compile.c` commit marked DROP AT MERGE, the
  `dfam12_probe_m2.patch` precedent) and four findings the brief did not
  anticipate. **The sharpest is that a defect entry's own diagnosis and its
  own repro came from different places and only the repro was checked**:
  K60 names a never-reset `cx.size_cap_refused` as its ONE CONFIRMED
  mechanism, and the `Ctx` is a loop-local `memset` at the top of every
  attempt — three lines of `compile.c` refute it, and zero of 148 measured
  absorptions involve a stale flag. **Second: a mechanism named in a defect
  entry and reached by NONE of that entry's witnesses is a mechanism nobody
  has measured** — the `[ART-SIZE]` ladder catch is excluded from W1/W3 by
  `fit.chosen == ENGM_VM` and from W2 by the `emit_code` threshold, and
  adding one witness (W4, a real corpus pattern) moved its measured rate to
  68.4%, the worst in the file, while the entry filed it as the SECONDARY
  explanation of a witness that cannot reach it. **Third, an instrument
  finding**: extending the injector's ABI produced 60 "killed by signal 11"
  trials that were entirely a stale `build-alloc/` tree — `alloc_inject.h`
  is `-include`d and cannot be a Makefile prerequisite, and the four
  injector functions cross a link boundary with no shared prototype, so a
  stale one-argument call against a four-argument definition is a wild
  pointer and a SIGSEGV *inside the injector*, indistinguishable from the
  abort/signal outcome the check detects; fixed by renaming the symbols
  with the signature change, so a stale object fails to LINK. **Fourth**:
  the lane walked into this house's recorded `-o`-basename trap on its own
  byte-identity sweep (`identical=0 differing=1158` on a comment-only
  probe), the fourth recorded instance — the durable fix is a shared
  fixture and this lane did not build one.

- `mtriage_report.md` — TRIAGE of the manager's killed `make test` at main
  `f6474777` (2026-09-18, lane mtriage, sonnet; log-reading + one targeted
  fix, no other `make`/`mech`/`san` runs before the closing full `make
  test`). Two FAILs and a `rc=124` timeout dispositioned. **The `[census]`
  FAIL was real and the check did its job**: `[D105]`'s own commit
  (`6e14d210`) deleted all five raw `malloc`s from `src/gen/emit_dfa.c`
  (`emit_state_legend`'s restructuring onto the arena), so the
  raw-allocation file-set census in `tests/resource/
  run_resource_tests.sh` correctly went red — a delivery-bar miss (d105
  moved the population its own change measures and did not re-pin it),
  re-pinned here to 9 files. `nm could not read arm_a.o` is the
  already-documented standing darwin red (`docs/dev/wake.md`), reproduced
  independently by both merged lanes at their own branch points — no fix.
  **The timeout is itself a finding, not an anomaly**: 30 of 40
  `TEST_SECTIONS` completed (28 green, the 2 above), one was mid-run at
  the kill, 9 never started; `docs/dev/tt4m_time.md`'s only recorded
  darwin serial baseline (5124.29s/~85.4 min, measured 2026-09-12/13) was
  taken against a 38-section suite, and `TEST_SECTIONS` has grown to 40
  since — so the manager's 5400s/90-min bound left ~zero margin over an
  already-stale baseline, with no concurrent-load confound (d105's own
  heavy corpus run had finished and been reported ~16 minutes before the
  manager's run launched). `bash tests/resource/run_resource_tests.sh`
  GREEN (27/0/0, 1 expected darwin skip) after the re-pin; `make strict`
  clean. PARKED on `lane/mtriage`; full `make test` launched backgrounded
  as the lane's last act per BOILERPLATE, OWED at hand-off (log path in
  the report).
- `d105_report.md` — [D105] (2026-09-18, lane d105, opus): `emit_state_legend`'s
  silent-degradation path DELETED, built as Frank re-ruled it — `path` becomes
  a fixed `LEGEND_MAX_EXAMPLE`-int local and its unbounded allocation goes, the
  four BFS arrays move to the compile's arena so refusal rides the existing
  `ctx_nomem` mechanism, and brief mode allocates neither `from` nor `via`.
  K60's LEGEND class (40 of 148 absorptions) closed: `make alloc` reads W1
  15 → 0 and W3 25 → 0 in both sweeps; W4's 108 is the disjoint ladder class
  and is untouched. Read it for four things. **§3.2's REACH census is the
  methodological point**: byte identity over artifacts that contain no legend
  proves nothing, so the second full-corpus arm counts them — 3,024 of 3,517
  compared artifacts carry one, with all three arms of the rewritten function
  represented, against zero movers in either arm (3,938 corpus pattern lines,
  1,500 compared at default axes and 3,517 at `--features all`). **§2 is a
  check-design result that arrived sideways**: the per-witness POPULATION pin
  was added for K35's reason and turned out to be the ONLY arm that fails on
  W3's sustained sweep against the unrepaired library, because that sweep
  absorbs zero even with the defect present — the absorption pin alone reads
  PASS there. **§5.2 declines sabotage row S260 with its mechanism**: a plant
  reverting the function to raw `malloc` with a silent return is undetectable
  by any arm `make mech` runs, because the `resource` arm's section 2b greps
  only for `KILLED THE PROCESS BY SIGNAL` and a silent absorption produces
  none — the trigger for building the row (K60's ladder class landing, so
  section 2b can assert the pins without taxing `make test`) is named instead.
  And **§1.2 is a defect found while validating**: `run_alloc_tests.sh` counted
  `^FAIL` out of a stdout-only log while `alloc_check` writes FAIL to stderr,
  so every red run reported "0 witness(es) misbehaved".

- `allocpins_report.md` — [ALLOC-PINS] (2026-09-18, lane allocpins, sonnet):
  D110, the ruling this lane implements — `tests/core/alloc_check.c`'s
  per-witness population expectations become FLOORS (half the measured
  population: W1 57→28, W2 11→5, W3 303→151, W4 162→81) rather than
  equality pins, `expect_absorbed_*` staying exact since both K60 classes
  are closed; `tests/resource/run_resource_tests.sh` section 2b now asserts
  `alloc_check`'s own rc + the absence of any `SUCCEEDED THROUGH` line, so a
  plant reopening either class is detectable inside `make test` itself, not
  only via the opt-in `make alloc`; `scripts/battery.sh` gains an `alloc`
  stage (after `san`, before `lint`, `make test` untouched). Two sabotage
  rows, S259 (D109's `cx.failed_nomem` propagation neutered — the ladder
  class) and S260 (`emit_state_legend`'s `dist` array reverts to a raw
  `malloc` with a silent NULL return — the legend class), both solo-run
  DETECTED — S260's second fail is a bonus: `emit_dfa.c` sits outside
  Section 0's own pinned allocation-site file set, so the plant trips that
  census too, on top of section 2b's absorption check. Floor control
  verified in the failing direction (a scratch floor set above the live
  population, reverted before commit). PARKED on `lane/allocpins`, not
  merged.

- `w2y_report.md` — [REVW.2] WAVE 2 SLICE E, EP2 steps 12-15 (2026-09-18,
  lane w2y, opus): the LAST four, so wave 2 is complete. F7 at both
  dispatchers (`vm_count_slots_look`/`vm_count_slots_rep`;
  `vm_wordb`/`vm_cap`/`vm_bref`/`vm_cat`), F14's `vm_look_behind_branch`,
  F8's `vm_listing_events` + `vm_listing_slot_row`/`vm_listing_slots` —
  verbatim relocations throughout, byte-identical on four streams per step
  against a pinned branch-point binary, NOT an `abi` event.
  Read §0 first: **EP2's anchor table is EXACT for all four steps (8/2/4/0)**,
  and the report says when that table can be trusted rather than merely
  scoring it — *a span-resolution anchor count is exact for a RELOCATION and a
  floor for a data-flow change*, which is precisely why w2a's (7 vs 9) and
  w2b's (6 vs 4) differed and these did not.
  Also worth reading for four things. **§3.2 is the finding the next
  sweep-builder needs**: the COMPOSITION arm — mandatory since w2a §4 item 6,
  because nothing else witnesses `vm_splice`'s DELIVER block — does not reach
  that block at all without `--features all`, since both deliver fixtures need
  module `recursion` and `--source` passes no features; 29 files / 84 artifacts
  at default against 32 / 96 with it, and neither figure reconciles with w2x's
  recorded 30 / 72, so three lanes have now hand-rebuilt one mandatory arm from
  prose and got three populations. **§3.3 is a vacuity check that a byte-identity
  green cannot be**: step 15 writes `irsb`, which no `.c` gate reads, so the
  3,518 listings were re-walked and classified by section — all nine rewritten
  families render rows on real corpus patterns (revdet thinnest at 58) and all
  five empty-population sentences render too; the census's own first draft read
  three families wrong because its markers were substrings of those families'
  own prose. **§4.1/§4.2 are the two re-aims that were not dedents**: S98's
  dedented `SAB_BEFORE` would ALSO have matched `vm_cost_rep` (the line that
  made the anchor unique was the `case` label the extraction deleted), and S133
  carries two anchors in one file of which only ONE moved — a whole-row
  mechanical dedent would have broken the correct half and then reported the
  row red after the re-aim. And **§2/step 15 records the one repetition lens 11
  named that cannot be folded**: the revdet slot family's three rows come from
  one loop index, so any per-family walk reorders the section.
  PARKED on `lane/w2y`, not merged.

- **dd8_report.md** — [DD-8] `--emit-ir` ADOPTS `docs/spec/table_contract.md`
  (lane dd8, branch `lane/dd8` from `7ee40500`, 2026-09-19; D106 + its three
  addenda, D108). The listing renders as machine-first TSV — NINE named
  `#section` blocks, the PROGRAM body among them
  (`label|op|args|target|note`) — through the wave-1 emission kit's `sb_row`,
  off the same `VEvent` walk as before. **§0 is the scope question answering
  itself**: D106 left open whether the body needed a sibling line-oriented
  contract, and the build says no — five columns carry all twelve instruction
  kinds and nothing had to be bent. **§2.1 is the rule that shaped every
  empty population**: the table contract makes the last `#` line before a
  section's data that section's HEADER, so a trailing remark inside an EMPTY
  section would silently become its column list — which is why an absent
  population is a ROW with empty cells, and why the reach census can count an
  empty arm as a projection instead of a re-walk. **§2.2/§2.3 are two named
  failures fixed by declaring a column**: `slots` gains a FAMILY column (w2y
  §3.3's census was defeated by families recognised from prose), and
  `prefilter` becomes nine value TOKENS matched by equality (the old `yes`
  needle was a substring of several OFF-route sentences). **§3.1 is the
  instrument finding a later lane should read before writing a byte sweep**:
  the first driver read 100% MOVERS and the compiler was innocent — the
  emitted `.c` carries `#include "<basename>.h"` derived from `-o`, so two
  different output NAMES are two different artifacts, and every prior lane
  validated against the opposite failure (a false GREEN from too little
  reach). **§3.2 adds the positive control** the `irsb` stream has needed
  since w2y: an arm that MUST move (2,804 of 2,804), so the `.c` arms' zeros
  are evidence rather than blindness. **§4.3 is a finding for [OPT-4.1]**:
  the `no-nullable-collapsed` route is a live arm of a shipped diagnostic
  that NO input can print, because [OPT-4.2]'s decline fires first and
  count-collapse can never make a language nullable — pre-existing, argued
  structurally, and not this lane's to fix. Eleven consumer scripts converted
  to declaration-based parsing (§5, with the hot-loop hoist shape in §5.1),
  `tests/lib/table.sh` given the mechanism's row-reading half, 16 baselines
  deliberately recaptured, `run_ir_listing.sh` 128 -> 144 checks, six
  sabotage rows re-driven SOLO and all DETECTED. NOT an abi event.
- `bsweep_report.md` — [BSWEEP] (2026-09-19, lane bsweep, sonnet): the
  COMMITTED emitter byte-neutrality sweep, `scripts/emit_sweep.py`, built
  once so w2a/w2b/w2x/w2y/w2census stop each re-deriving it from prose.
  Self-check (two independent builds of the same reference revision) +
  the real ref-vs-tree comparison, both against `ac21aaaf` vs. main
  `7f0f1e55` (wave 2 slice E) — 0 movers/asymmetric on all four streams,
  an independent re-verification of `w2y_report.md` §3's own claim — plus
  three isolated, reverted scratch sabotages (the `.c`-stream header
  comment; `vm_render_listing`'s own header, `--emit-ir`-only; `vm_splice`'s
  DELIVER loop, composition-arm-only, four surgically exact movers with
  `plaincall.c`'s `deliver_n == 0` as the built-in negative control).
  **Read §1.3 for the reconciliation the manager asked for mid-flight**:
  this tool's own FIRST cut measured 30 producing / 72 artifacts, matching
  w2x's recorded figure and disagreeing with w2y's recorded 32/96 — traced
  to two real bugs in `sweep_composition` itself (an `rc == 0` gate that
  skipped a fixture's genuine partial success; a composition-arm timeout
  under the argv streams' own concurrency), both fixed (`--comp-timeout`/
  `--comp-jobs`), giving a corrected 32/96 that now matches w2b's AND
  w2y's own `--features all` figure exactly — three of five lanes' numbers
  reconciled to one, w2x's left as a plausible-but-unconfirmed instance of
  the same class of bug (its own scratch driver is gone).

- `w4_report.md`, `w4_modesweep.py`, `w4_dashsweep.py`, `w4_diagsweep.sh` —
  [REVW.4] WAVE 4 (CLI + CONFIG) (2026-09-19, lane w4, opus): the axis
  table (`src/core/axes.def`, D111), the limits detector's D107 inversion,
  `SIZE_TERM_BAR_DEFAULT` to a `limits.def` row, the mode relation written
  once, and the `cli_parse` table. Six item commits plus one repair, every
  one byte-neutral on all `scripts/emit_sweep.py` streams; the wave adds
  the FIFTH stream (`dumps`, the seven `--list-*` surfaces) because the
  four `.c` streams structurally cannot see a registry dump move.
  Read §0 first — five things, of which two are refutations of ruled or
  reviewed premises. **D111's ruled ship shape for `lib/pcrec.h` (a
  generated enumeration block) was PRICED AT 650-700 LINES against its own
  ~150-line stop threshold and declined**: a row names its bit as a TOKEN
  rather than a number, so the bit stays spelled once in the public header,
  the header is byte-identical across the wave, and there is nothing to
  generate, no marker and no drift check — *a centralization that removes
  the duplication needs no instrument to watch it.* And **L11-F6's "X9 IS
  THE WHOLE REMEDY" for `emit_predicate_axes` is measurably false**: the
  function is 178 code lines before AND after, because what X9 owns is the
  flag COLUMNS and what makes the function long is ~40 per-candidate rows
  of narrative — *a centralization removes the columns a table owns, never
  the rows a narrative owns.*
  Also worth reading: the `cli/main.c:<line>` citation rot is not the
  review's 5 of 28 but effectively all 27 (resolved one by one against the
  branch-point file before anything was touched), and `docs/spec/` now
  carries ZERO of them; D107's "~14 allowlist lines" is really 40, and its
  three non-limit kinds needed a fourth; and §0 (5) names a re-pin the D94
  grep ritual is STRUCTURALLY BLIND to — `run_registry_tests.sh`'s coverage
  guard moved with item 2 while spelling a number item 2 never touched, the
  second recorded instance of *a reader whose text never cites the number
  still moves with it*. The three committed sweep scripts are the
  acceptance instruments: 1,407 mode pair/triple invocations, 248
  `--`-position invocations over 62 grep-harvested flag spellings, and 63
  diagnostic invocations, all 0 differing against the previous item's own
  binary.

- `emitverb_report.md` — [EMIT-VERB] (2026-09-19, lane emitverb, opus): the
  emitted-comment axis and its DEFAULT FLIP, two events per D112 item 4.
  Event 1 lands `-fno-comments`/`-fcomments` byte-neutrally (the first reader
  of `axes.def`'s `default_state`; the gate is `sb_cmt_open`/`sb_cmt_close` in
  the emission kit, D108); event 2 flips the default and bumps `abi` 26 -> 27.
  Read §3a first — **the `.o` proof found a real defect and it is not the one
  the brief predicted**. Five of 3,517 corpus artifacts compiled to DIFFERENT
  OBJECT FILES because `emit_vm.c`'s entry-shape AUTO rung compares
  `job->vmsb.len` — RAW emitted bytes, comments INCLUDED — against the
  4,096-byte knee, so a comment-free program crosses it and takes a different
  rung. Fixed by making the GATE size-neutral (`sb_len_uncut`), not by
  re-basing the term; whether a size term should price comment bytes at all is
  left open with its population (D77). The transferable form: *a render-time
  gate over emitted text is only neutral if nothing upstream reads that
  text's LENGTH as a decision.*
  Also worth reading for four things. **§4.4: the comment-reader census was
  done by MEASUREMENT because grep could not do it** — two passes were run
  and both were useless (needles built from shell variables; generic
  substrings matching emitted prose), so flipping the default and running
  the suites IS the census, and every red it produced is in the table with
  its conversion. **Two D94-addendum readers were found by the suites that
  COUNT rather than by the bump's grep**: the registry's axes-coverage pin
  (102 -> 108, a count of `^PASS: ` lines) and the cpset `EMITTED_BYTES`
  manifest. **§4.5 is a latent defect the third force macro made live**:
  `run_axes.sh` picked "the one DO-OR-DIE axis" by `PCREC_FORCE_*` name
  prefix keeping the last match, with two candidates already present and
  bash's hash order deciding — silent in both directions. And **§0's three
  corrections to the sources**, headed by the force macro's own spelling:
  `axes_registry_check.sh` derives the header's bit table with a
  `PCREC_(NO|FORCE)_` grep, so the deny/force naming convention is encoded
  in a CHECK and `PCREC_EMIT_COMMENTS` was invisible to it.

- `evtriage_report.md` — TRIAGE of [EMIT-VERB]'s two closing-chain reds
  (2026-09-19, lane evtriage, opus). **RED 1 (`run_specimen_identity.sh`,
  10 fails) is PRE-EXISTING and FIXED**: the branch point `4af16eb7`, run with
  its OWN script and OWN binary, returns the identical verdict — same five
  PASSes, same ten FAILs, same diff bodies, same `[strip] 22 of 1372` count —
  so the `-fcomments` conversion, the comment gate and the abi 26 -> 27 bump
  are all exonerated by one table. Two independent stalenesses, both live only
  because `make test-specimen` is an ON-DEMAND gate no `TEST_SECTIONS` member
  runs. (A) `.nentries` was missing from both exclusion lists: it reads the
  SAME `cx->n_named_groups` that `.nnames` reads and landed at abi 15, after
  both lists were written — *an exclusion list that names a family member by
  member goes stale the day the family gains one*. (B) the `[nocaps]` fill
  needle `^        for (int rx_g = 1;` matched a SECOND emission site — wave
  G's gated dead-group fill AND `emit_anchored_match_caps_def`'s
  unconditional loop in `<prefix>_match_caps` — so four FAILs were false
  positives while the property asserted had held continuously; re-aimed at the
  block header `strip_named` already anchors on, and given the POSITIVE
  CONTROL an absence assertion needs (1 block in each capture-declaring
  spelling's default artifact, 0 in `orig`'s), since an absence reads green
  when its needle dies. 13/0 after, was 5/10. **RED 2 (`make test` rc=2) is
  UNDETERMINED at hand-off**: the chain kept only `tail -60`, the trailer dir
  is markers-only and is `rm -rf`'d, and the surviving 24,948-line
  `watchdog.log` is entirely clean (zero non-`ok` verdicts) — so every failure
  was an assertion and none can be named from artifacts. §2 carries the
  not-yours rubric (the standing darwin `nm arm_a.o` red alone explains an
  rc=2) and §3 the re-run, launched as the lane's last act with its log path
  and `sections ran:` completion line. PARKED on `lane/evtriage`, not merged.

- `evtriage2_report.md` — TRIAGE ROUND 2 on [EMIT-VERB] (2026-09-19, lane
  evtriage2, opus): the `make test` reds the emitverb lane's own
  comment-reader census missed, because that census was done by running
  SUITES and `make test` runs more than the suites a lane thinks to run.
  Eight FAIL lines / five families over a complete run (`sections ran: 40/40`,
  rc 2); one is the standing darwin `nm` probe and the other four are fixed
  here. Read §1-§4 for the four dispositions, which between them are D112's
  whole question worked out on real cases.
  **§3 is the failure MODE worth carrying**: `run_backref_diff.sh` §10
  counted the role-text phrase `empty-iteration guard`, read zero on every
  fixture, and failed four times NAMING SABOTAGE ROW S107 — *a comment reader
  does not fail vaguely; it fails as the exact defect it was written for.*
  Converted to the guard's SLOT DECLARATION, which is written under the same
  `if (guard)` that writes the phrase, so it is the same fact and not a
  proxy; the 4/3/7 population reproduced unchanged, and S107 re-driven solo
  is DETECTED at `brefdiff 4fail/11pass`, the same four failures the phrase
  produced.
  **§1 is the only genuine class-2 case and the reason is structural**: an
  island's sole per-site marker is `vm_rolef` role text, its code is an
  ordinary first-byte `switch` with no island-specific token, and
  `RX_VM_ALT_ISLANDS` is already the block's second term — so a `-fcomments`
  artifact is generated with EXACTLY ONE CUSTOMER rather than switching the
  shared one. Its control is a POPULATION FLOOR, because the term is a
  biconditional and 15 of 16 fixtures exercise only its empty direction.
  **§2**: the `[M4.5c]` traced-artifact check had bound a stamp to a comment
  with one `&&` and failed naming the half that was fine (`RX_TRACE 1` was
  present throughout) — SPLIT, with a third arm asserting the default build
  carries no prose, without which a compiler ignoring the axis reads green on
  both. **So no gap D112 created was found and the abi 27 bump takes no rider
  from this lane** — a result, not an absence, since the brief allowed for one.
  **§4** is not a comment reader at all: a raw `wc -c` pin, comment-INCLUSIVE,
  where the cap it is about is comment-EXCLUDED — battriage's SECOND READER
  CLASS, third instance, and the same run proves the cap comment-invariant
  for free (its two refusal rows still print 1,034,778 / 1,335,605; a
  comment-counting cap would have ACCEPTED both). The re-pin had to be
  measured with the cell's OWN `-o` basename — a differently-named scratch
  file reads 762,107 against the check's 762,105, the `-o`-basename trap's
  fourth recorded instance. **§8** flags one pre-existing drift left alone:
  S107's `SAB_DOC_FIGURE` is +1 on both sides since §9b landed three weeks
  after it was measured.

- `evtriage3_report.md` — TRIAGE ROUND 3 on [EMIT-VERB] (2026-09-19, lane
  evtriage3, opus): `tests/codegen/run_recursion_identity.sh` at the new (B)
  pin, 7 passed / **11 failed** -> **16 / 0**, plus three more reds the
  concurrent gate surfaced. Read §0 first: the brief's lesson was "a
  known-red script masks every other FAIL in it", and the mechanism turned
  out to be worse than inattention — **the sweep loop `continue`s on a
  filter fault, so every count below it reads ZERO and every downstream
  assertion fails as a STALENESS claim about a population that was never
  measured.** That is how the script came to report, in its own voice, that
  `SIZE_TERM_REGION_MOVERS` "no longer move their program region" — false,
  and a cascade of red 1. *A filter self-check that `continue`s is a
  fail-closed gate on the whole body, and if its message does not say what
  it INVALIDATED, the counts below it get read as evidence.*
  **Red 1 is D112 class 2 and the fix is `-fcomments`, not a re-derived
  count**: one of the D37 filter's three lines is the `/* Feature set: */`
  COMMENT, and the gate reads comments a SECOND time — comparison (A)
  compares the program region unfiltered, and `vm_rolef` role text is the
  property that caught [M6.6.2] wave E's prose change. Narrowing the filter
  to two would have left a comment-free subject region compared against the
  pre-module pin's comment-bearing one, retiring the gate's most valuable
  property while reading green on the filter. Measured: 5 call-free VM
  patterns MOVED at the default axis, 4 of 5 SAME under `-fcomments` (the
  fifth is the [ENG-ISL] excuse the script already handles). Every
  SUBJECT-side generator takes the flag; `gen_b` does not — `ac4917d`
  predates the axis and REFUSES it, measured, and emits comments
  unconditionally. `gen_c` takes it too, so comparison (B) does not quietly
  lose whole-file comment sensitivity at the flip. The "exactly three"
  self-check is unchanged.
  **Red 2 needed no re-derivation and the four-tree A/B is what says so**:
  the two named size-term patterns move their region identically at
  `4af16eb7` (pre-EMIT-VERB), `385f3cab` (event 1), main default and main
  `-fcomments` — four fires on every tree, and the post-fix run reads
  `fired (4 across the axes)`, the number the A/B predicted before it ran.
  D112's open "should a size term price comment bytes" question is NOT
  landed by this evidence and stays open with its population.
  **The other three reds are two stories.** `[SEL-1]`'s `--no-captures`
  fallback population 1 -> 2 is a CORPUS event: `[ADM71.4]` (`e021b982`,
  same day) added a nullable counted repeat built to reach the DFA state
  cap, and all three compilers stamp it identically — re-pinned. The last
  two are **the [EMIT-VERB] rider's own +9 bytes** (`74c2192c` put the abi
  into the ESSENTIAL generated-by line), reaching two readers whose text
  cites a byte count and no abi digit — `battriage_report.md`'s SECOND
  READER CLASS, fourth and fifth instances. The `a{5,25000}` rescue pin
  reconciles exactly (762,104 event 1 + 1 event 2's blank line = 762,105 the
  old pin + 9 = 762,114), confirmed by DIFFING the artifacts rather than
  inferring from the size. And the cpset CHECK 3 manifest drifted on **all
  12** `EMITTED_BYTES` rows, not the 5 its own message showed: `diff | head
  -20` cut it off, and both readers of the battery log counted the
  population from the message — *a check that says "this is a DIFF TO
  REVIEW" must print the diff it wants reviewed*; window widened in the same
  commit. Validation COMPLETE (recursion-identity 16/0, vm_identity 10/0,
  resource 0 failed, cpset 28/0, specimen 13/0, comments_axis 65/0,
  test-codegen 9/10 with the standing darwin `nm` probe as the sole red,
  S40 re-driven solo DETECTED). PARKED on `lane/evtriage3`, not merged.

- **w5_report.md** — [REVW.5] WAVE 5 (public surface) + [REVW.A1], the LAST
  items of the 2026-09-17 code review (lane `w5`, opus, 2026-09-19, branch
  `lane/w5` from `25b1984f`, 13 commits). **Headline: `nm -g
  build/libpcrec.a` reports 295 exports and ZERO without a `pcrec_` prefix**
  — 34 were unprefixed at the branch point, which is neither D104's 12 nor
  the fact sheet's 29 (four more landed with [EMIT-VERB] in between, by the
  same `static`-dropped-for-cross-TU mechanism, and the population has grown
  at every measurement anyone has taken of it). Items: the §8.2 struct
  quotation goes 9 members -> 19 as shipped and `tuning.md` §4's mirror 14
  bits -> 28 with a statement that it is exhaustive and a named list of the
  four bits deliberately outside it; the mask catalogue stops delegating to
  `lib/pcrec.h` (a D80 inversion); `pcrec_limits_tsv` is DECLARED in the
  public header and its declaration LEAVES `internal.h`, with lens 9's
  `#define`-generation option declined in writing because it would be a
  second spelling of every number; two of P4's eleven constants turned out
  not to exist (`PCREC_PREFILTER_EXACT_NFA_STATES` was deleted at [OPT-4]
  and the header still described a threshold that is gone;
  `PCREC_VM_INLINE_CHAIN_MAX_BYTES` had an INVENTED prefix); and the abi
  change log is cut from four homes to one, `match_api.md` §6 (now `docs/dev/history/abi_changelog.md`), with
  `emit_dfa.c`'s 449-line narrative becoming 22 lines and a D76 addendum
  recording why §6 was the only complete one (the bump ritual already writes
  it). **The union mode membership was MEASURED AND DECLINED**: 4 acceptance
  flips over 1,407 invocations and three of the four are `--flavour`'s
  DOCUMENTED primary use (`--list-syntax`/`--list-definitions`/`--explain`);
  `w4_report`'s motivating example (`--probe-ask --flavour` "is accepted") is
  false — it is refused today, by the site's own applies-to arm. Three
  method lessons worth the read: the anchor population is a question about
  ANCHOR TEXT and `grep -rl` over-counts it by 4x while two hand-written
  extractors under-counted it (hand it to BASH, or better, use the tree's
  own `scripts/m6read_check_sab_anchors.py`, which this lane found only after
  rebuilding it); a sabotage `SAB_DOC_FIGURE` that QUOTES a check's failure
  message is a reader of that message and cites no symbol grep could find
  (S254); and `check01_isolation.sh`'s SPEC-M positive control has been DEAD
  on darwin since the two-machine split (its `EXC_SYMBOL` lacks the
  underscore darwin's `nm` prepends), A/B-ed against the branch point and
  reported rather than fixed. Merged/not: delivered on `lane/w5`, the
  wave-closing sweep and 24 of 33 sabotage re-drives OWED with commands in
  the report's §7.
- `axtriage_report.md` — TWO unrelated lanes share this name and this
  file, kept as two sections (the 2026-09-09 one was never given a
  bullet here either; both are recorded now). Section 1 (2026-09-09):
  the stage-5 battery `axes` red was `--engine=vm`'s first-ever
  documented refusal (K55, `\P{Unknown}` under `-e utf8` past
  `PCREC_MAX_VM_EMIT_CODE_BYTES`) — one `REFUSAL_PATTERN` entry, not an
  engine regression. Section 2 (2026-09-19/20, RELAUNCHED on the same
  worktree/branch name from a much later main, 25b1984f): a different
  red on a different corpus file — `--engine=dfa` forced on adm71's new
  `(?:ab){0,16000}` (`tests/base/opt41_rung_nullable_decline.rxt`,
  built to overflow `PCREC_MAX_DFA_STATES_TABLE` so `auto` declines the
  [SEL-1] collapse rung) reaches `src/ir/dfa.c:954`'s own do-or-die
  state-cap diagnostic, which tuning.md §2.11/[SEL-1] already documents
  verbatim (no spec gap) but which `run_axes.sh`'s own 2026-09-03 (K45)
  comment had explicitly anticipated and left OUT for having zero
  measured population at the time — now populated, one substring added.
  Single-file positive/negative control confirms the fix
  (`refused_undoc`: 6 -> 0); swept every OTHER axis on the same file too
  (item (d)), finding no other genuine defect, only the same
  floor-vs-scope artifact on two axes with their own K35 floors.
  Full-corpus floor confirmation and `make test-codegen` are OWED —
  `worktrees/w5`'s own `make test` held the box for this lane's whole
  working period (box-concurrency rule 9). PARKED on `lane/axtriage`,
  not merged.
- `w5r_report.md` — [REVW.5.1] the wave-5 rider (lane w5r, sonnet, 2026-09-20; item 3 landed by the manager): `--flavour` gets its OWN applies-to relation and the 13 real modes one union mask, acceptance proven unchanged (w4_modesweep.py 1,407/1,407 identical; cli 284/0; 5-stream sweep 0 movers); `tests/spec_mod0/check01_isolation.sh`'s positive control revived on darwin (nm's `_` prefix stripped where nm output is read; population 36/9/4/1 unchanged; its sabotage DETECTED solo); S107's SAB_DOC_FIGURE re-recorded as MEASURED 2026-09-20 (brefdiff 4fail/11pass; the +1 is §9b).

- `nltriage_report.md` — TRIAGE of the Linux battery's `[OPT-4.1]
  -fprefilter` red at main `05499cba` (2026-09-20, lane nltriage, opus;
  triage + targeted fix, no ssh to ubuntubudu — a battery held it).
  **Verdict: MARGINAL CPU BUDGET, not introduced by any commit in the
  suspect range.** The same compile measures 11.288 / 11.305 / 11.292
  median user-CPU seconds at `25b1984f` / `55321f28` / `05499cba` (five
  runs each, spread under 0.4% across all fifteen, byte-identical
  18,160-byte artifacts), so lane/w5's 34 renames moved nothing — and
  `src/ir/dfa.c`/`src/opt/minimize.c` differ over the range by identifier
  text alone. Two corroborations the brief did not ask for: the battery's
  OWN reported `peak rss 26796 kB` against this box's 29,056 kB says the
  killed process had reached ~92% of the work's memory high-water mark and
  was therefore doing the same work, and the check's `-O1` reference build
  is exonerated as a cost (an `-O2` build runs the case in 11.36s — it is
  memory-bound minimization, K25). `K7_CPU`=45s is 3.99x this box's number
  against the ">2x inflation under a real -j12 mix" its own calibration
  comment prices in, on a box `xarch_step0.md` measures 1.93x slower:
  `btriage2_20260918_report.md`'s finding recurring at a second cell in the
  same file.
  **Fixed on two axes rather than by widening the budget.** (1) The witness
  is scaled to the cap instead of the budget to the witness —
  `(a|b){0,12000}` at a reference cap of 100,000 rather than
  `(a|b){0,30000}` at 500,000 — which is **strictly better on every margin
  the cell depends on**: the exact artifact clears the cap by 3.74x rather
  than 1.83x (*the* margin, whose erosion made this cell vacuous four
  separate times, now the widest it has ever been), the declined-nullable
  default (12,114 B) and the collapsed rescue (18,151 B) sit 5-8x under the
  cap so the cell still tests an OVERRIDE and not a compiler that always
  takes the rung, and CPU goes 11.29s -> 1.83s for a 24.6x budget margin.
  The rescue artifact is the SAME artifact, diffed rather than inferred
  from its size — the only moving lines are the pattern text, the `-o`
  basename, the cap value and the count digits. No `SAB_REACH_POP` floor
  reaches this cell (the three naming this script all land on
  `size_rung_cell`/Section 1b, which use `$PCREC` and the real cap).
  (2) The `rc` arm becomes a `case`: the old `if [ $? -eq 0 ] ... else`
  folded a real refusal, a watchdog CPU kill, a wall timeout and an RSS
  kill into ONE message asserting that limits.md §3.3 had gone false —
  *a check's FAILURE MESSAGE is a second, undeclared claim about the space
  of causes*, in its sharpest recorded form, since the message named a spec
  section by number. 122/123/124 are now distinguished and the two
  CPU-inflation can produce route through `load_guard_tripped` (Section 1's
  [TT-10] shape); only `rc 1` keeps the §3.3 sentence.
  **The tier question answers itself from the spec**: §3.3's own next
  paragraph reads "What pcrec does NOT promise is a bound on wall-clock
  compile TIME ... D45 is a TEST HARNESS policy, not a caller-facing
  contract ... a guard on the SUITE", so a `scripts/watchdog` CPU kill sits
  on the other side of the line §3.3 exists to draw — the check was reading
  a correct spec at the wrong altitude and no spec hunk is owed.
  Validation COMPLETE on this box: resource **27/0/0** (1 expected darwin
  skip), `make strict CC=gcc-16` clean, and both failing directions forced
  (`K7_CPU=1` reports the budget rather than §3.3; a raised reference cap
  still reddens the stamp arm, so the cheap witness is not vacuous). §7
  names the one optional quiet-box Linux measurement that would pin the
  Mac/Linux ratio for the minimization path — a number no measurement in
  the tree currently holds, and which every `K7_CPU`-family budget is
  implicitly calibrated against. PARKED on `lane/nltriage`, not merged.
- `hdrgen_report.md` — [HDR-1] a purpose header for every function in
  `src/gen/emit_vm.c` and `src/gen/emit_dfa.c` (lane hdrgen, 2026-09-20,
  from `c007e9d2`; Frank's charter: "from the name, it isn't clear what
  `vm_ev` is about"). 129 headers on a measured 131-function unheaded
  population (emit_vm 26, emit_dfa 105), sized per coding_guide §4.2 — one
  line for an axis predicate or a name builder, the three-part form for the
  eleven long ones. The brief's 137 was the committed census's figure; the
  6-function gap is a banner-classification difference between two readings
  of one rule, resolved by classifying every function in both files rather
  than sampling. UNCLEAR list EMPTY. The two residual rows (`vm_rolef`,
  `dfa_fragf`) are a CENSUS ARTIFACT, not a gap: each already has a header,
  above the printf-attribute forward declaration that sits between it and
  the definition, so the mechanical rule reads the `__attribute__` line and
  scores them unheaded. Comments only, so not an abi event — and PROVEN so
  rather than asserted: `scripts/emit_sweep.py --ref c007e9d2` (see the
  report's Validation section), `make strict CC=gcc-16` clean, sabotage
  anchors 285/285 unmoved.

- `hdrrest_report.md` — [HDR-1] purpose headers for `src/`/`cli/`/`lib/`
  EXCLUDING `src/gen/emit_vm.c`/`src/gen/emit_dfa.c` (2026-09-20, lane
  hdrrest, sonnet): 276 functions across 43 files that carried no header
  (a section banner or nothing directly above the signature) at the
  branch point now carry one, sized to the function per
  `docs/dev/coding_guide.md` §4.2 as [HDR-1] extends it. Also lands
  `function_census.py`'s new `header` column (validated against the
  manager's own pre-population census: identical 504/75/338-of-917
  totals and per-file counts everywhere it listed one), the guide's
  one-sentence extension, and the regenerated
  `tools/review/out/function_census.tsv`. Zero `HDR-1 UNCLEAR` markers;
  `scripts/m6read_check_sab_anchors.py` reports 285/285 resolving
  unchanged (insertions are new lines strictly above a signature, and
  the mechanism resolves by text match, not line number). `make -j4
  CC=gcc-16 && make strict CC=gcc-16` CLEAN; `scripts/emit_sweep.py
  --ref c007e9d2` / `make test-codegen` / `make test-registry` OWED — a
  darwin battery held the box for this lane's whole working period, so
  they run backgrounded as the lane's last act, polling the battery's
  own trailer for completion first (log path and exact completion line
  in the report). PARKED on `lane/hdrrest`, not merged. Companion
  lane `hdrgen` owns the two excluded emitter files.

- `hdr2_report.md` — [HDR-2] the first-sentence header pass (2026-09-20,
  lane hdr2, sonnet): the readability experiment's fix for [HDR-1]'s own
  regression (`docs/dev/reviews/2026-09-20-readability-experiments.md`
  §1 — a header lowered function comprehension 68% -> 57% because it led
  with a tag/invariant instead of what the function does). Lands
  `coding_guide.md` §4.2's FIRST-SENTENCE rule, then re-reads every
  function header in `src/gen/emit_vm.c` (43 tag-first + 6
  cross-reference-first) and `src/gen/emit_dfa.c` (32 tag-first + 12
  backtick-first) against it, covering grade_summary2.md §(d)'s whole
  "wrong under B, correct under C" named population that lives in these
  two files (the `vm_isl_*` island-trie family among them) plus its
  field half (`Vm.cg`/`has_calls`/`nsplice*`/`nlookmark_total`/
  `ev`/`evcap`, none of which had a trailing comment before this).
  **Acceptance: functions reach 82.9% under the re-run experiment
  (bar >= 68%, MET with margin); fields read 31.9% (bar >= 42%, missed)**
  — traced to fields the grader itself named (`Vm.cx`, `Vm.enc_mask`,
  `Vm.rgn_emit`) having NO trailing comment at all and sitting on
  NEITHER of §(d)'s two named lists, so outside this row's chartered
  scope; a second guesser run scored fields far higher but its own
  grader flagged a row-alignment break past row 35 (the population's
  duplicate names, e.g. two `Vm.b` rows, make a kind/name realignment
  unreliable) and is discarded rather than reported as a pass.
  Comments only; `make -j4`/`make strict` clean, `scripts/emit_sweep.py
  --ref bc6750bc` 0 movers on all five streams, sabotage anchors
  285/285.

- `rel1a_report.md` — [REL-1.1]/[REL-1.2] (2026-09-21, lane rel1a, sonnet):
  the first README.md landing (roadmap corrected — M4/M5 shipped, M3
  streaming the one open milestone — public surfaces named and pointed
  at their owning docs/spec/ file) and `docs/pcre2_compliance.md`'s
  compliance-refresh zero-drift re-run. Docs only.
- `rel1b_report.md` — [REL-1.4] version plumbing (2026-09-21, lane
  rel1b): D115's ruling built exactly — `PCREC_VERSION` = `"0.1.0-beta"`,
  independent of `abi`, `--version`, exported from `lib/pcrec.h`, stamped
  in the emitted provenance line, abi 27 -> 28, CHANGELOG.md seeded.
- `rel1c_report.md` — the D116 README REWORK (2026-09-21, lane rel1c):
  README.md cut from rel1a's 125 lines to 65 per Frank's "brief and
  friendly, no number that can drift" ruling — the seven-section
  structure the ruling specifies, with a digit-by-digit audit of every
  remaining number's drift risk.
- `iface_digest.md` — the D116 INTERFACE DIGEST (2026-09-21): facts
  extracted for Frank's pre-guide interface discussion — the CLI, the
  four-function library surface and the generated artifact's own
  surface, every claim cited to `file:line` or a live `--help`/
  `--version` run, no recommendations.
- `edgefit_report.md` — [OPT-EDGE] I-82 LADDER FIT + m=2 MECHANISM
  (2026-09-21, lane edgefit, sonnet; data + report only, no `src`/
  `tests`): the numbers D117 rules on. The ladder fit (`t(k)=a+b·k`
  over the shared-sentinel dispatch, with the caveat that the four
  rungs are different patterns/subjects, not one machine scaled, so
  `b` is this ladder's own average slope) and the m=2 floor cell's
  bimodal signature attributed by mechanism (which BINARY moves flips
  between runs; neither round index nor measurement order predicts the
  mode) rather than dismissed as unexamined noise. Does not rule on the
  floor itself — that is the manager's, per D117.
- `rel16_report.md` — [REL-1.6] CI (2026-09-21, lane rel16, sonnet):
  `.github/workflows/ci.yml` (checkout, `libpcre2-dev` so PC-3/PC-4/uprops
  run rather than SKIP, `make`/`make strict`/`make test` at a 90-minute
  step timeout, upload-on-failure), `.github/PULL_REQUEST_TEMPLATE.md`,
  and the `docs/testing.md`/root `CLAUDE.md` CI notes. The report is the
  "does it fit?" reading plan (job status, `time`'s wall/user/sys tail, the
  `sections ran: N/M` trailer) plus the reasoned finding that NO
  per-section timing exists to read (`run_group.sh` prints none;
  `tt4m_time.md` already found the same structural gap on the Mac box) and
  a DESIGNED-not-built `test-ci` subset fallback (D77) with its removal
  order and why `test-corpus` is never a candidate for it. Cannot be
  validated further from this worktree — running Actions and reading the
  result is the manager's, per the brief.
- `backtri_report.md` — [BACKLOG-TRIAGE] (2026-09-22, lane backtri,
  sonnet, docs-only, read-only against plan.md): the triage inventory
  (`docs/dev/backlog_triage_2026-09-22.md`), 93 rows (81 not-started + 12
  dormant-started, corrected from the brief's unanchored-grep 100/102 —
  an anchored count is 81, the discrepancy traced to rows whose own prose
  says "formerly STATE:not-started"). Worth reading for the honesty-check
  findings surfaced while dispositioning triggers rather than asked for:
  [DD-1]'s remaining charter already shipped under [M5.0] stage 4's own
  "DD-1's FOLD CLOSURE" (plan.md never got a closure note); [DD-12] is a
  one-line unfinished stub superseded by the real UTF-8 design; [DD-7]'s
  both halves are already dispositioned in its own text pending one
  unverified "M4.3 panel" citation; a cluster of four rows (DD-2,
  M4-CALLOUTS, M4-SUBST, DD-6) name M4/M6-assertions as their trigger and
  that milestone shipped months ago with none of them revisited;
  [CC-CLANG] still reads "awaiting merge review" though `git merge-base`
  confirms it merged; [DD-11]'s stated M6.6 gate closed 2026-08-24 with
  the follow-on never reopened; [BENCH-1]'s own text already concedes it
  is superseded by D78/D119. Recommends folding [BENCH-1] into D119's
  OPTLOOP model and closing [OPT-4.2] (a closed Frank ruling sitting in
  an open row) as plan-row cleanup, neither acted on here (read-only).

- `profread_report.md` — [OPTLOOP.1.profile] (2026-09-22, lane profread,
  sonnet, docs-only): the I-85 profile pass (12 transcripts on
  ubuntubudu) read against `cycle1_analysis.md` §3's own EXPECT lines,
  block by block, numbers cited to transcript file:line. See
  `docs/dev/optloop/cycle1_profile.md` for the full reading. Four of
  five mechanisms (M1, M2, M3, M5) PARTIALLY CONFIRMED — real,
  correctly-directioned effects that miss a stated numeric target or
  fail a named target/carve-out cell; M4 CONFIRMED cleanly. Two
  target-cell anomalies: M2's `evil-alt-nested` twin is non-constant and
  INVERTED with subject size; M3's `json-constant` twin REGRESSES
  (×1.10 slower), refuting M3 for that row by the block's own stated
  criterion. M1's uniform ~2.2x floor gap (0.037 measured vs. 0.017
  stated) is shown NOT a set-grain artefact by direct recompute. M6
  decides its own open question (a steps-per-attempt effect, not a
  per-step one). Also finds the run's own stated pin (`405668e9`) is one
  commit behind what was actually built (`69172a00`, docs-only,
  inert for the measurements).
- `optrev_report.md` — [OPTLOOP.1.analysis] = [BENCH-REVIEW], cycle 1 of
  the optimization loop (2026-09-22, lane optrev, opus; analysis only,
  nothing under `src/`/`tests/`, nothing written in pcrec-bench). Delivers
  `docs/dev/optloop/cycle1_analysis.md` + its reproduction pieces: all 128
  (pattern, regime) cells of `capability@0.1` at pin `25b1984f` ranked by
  D119's priority rule, cause-bucketed off the D81 stamps, five target
  mechanisms with their owed Linux profile command lists, the deferral
  dispositions, and six proposed plan rows. Read the report for four
  things. **The bench's own `floor-byte` row is the control that makes the
  analysis citable**: pcrec reads 17,611 ns at 1 MiB against libpcre2's
  17,693 and rust's 17,817, so the 0.0168 ns/byte "one memchr-class pass"
  rate every winner achieves is a rate pcrec ALREADY achieves — which is
  why the gaps are attributed to pre-checks pcrec does not compute rather
  than to a speed it cannot reach; the same row read the other way shows
  `--engine=vm` on the single literal `~` costing 35x `auto`, because a
  forced VM has no prefilter and walks every start position. **A
  best-of-variants ranking hides the shipped default**, and on
  `evil-alt-nested`/`trim-nested-star` that hides 49,016x and 39,447x
  (captures move the artifact off the DFA onto a prefilter-less VM), so
  the analysis carries a separate default-config table. **The
  [OPT-FIRSTSET] witness is one construct wide and was built rather than
  argued**: `A[A-Z0-9]{16}` stamps `memchr` with a 1-byte candidate set
  and `\bA[A-Z0-9]{16}` stamps `byte-class-bounded` with the 63-byte word
  class (77.21% of the bench text), while PCRE2 records
  `FIRSTCODEUNIT='A'` for both — the named cause of [OPT-3]'s own measured
  "the skip loop skips ZERO bytes". And **an extraction bug that reads as
  a compiler bug**: `--list-source`'s `pattern` column is escaped in
  `pcrec_sb_field`'s vocabulary, so a pattern taken from it and handed
  back to `--pattern` undecoded produces nine plausible refusals ("range
  out of order in character class", "missing terminating ]") on patterns
  the bench compiles at the same pin — caught not by re-reading the
  decoder but by diffing all 64 decoded patterns against the bench's
  independently-derived `patterns/*.rx` exports, 64 of 64 identical.
  Nothing owed by the lane; the Linux profile blocks are a precondition on
  any implementation lane and are named by section id in report §5.

- `closefold_report.md` — [BACKLOG-TRIAGE]'s close/fold pass (2026-09-22,
  lane closefold, sonnet, docs-only): applies Frank's ruling "Agree with
  close items" — DD-1/DD-12/DD-7/BENCH-1/OPT-4.2/TT-14 flipped to
  `STATE:completed` with a closure note and archived to
  `plan_completed.md` (anchored counts 81→77 not-started, 19→17 started,
  reconciling exactly); [BENCH-1]'s dependency/gate text re-pointed at
  [OPTLOOP] in seven rows found by grep (BENCH-CEIL, ENG-ABS, ENG-CUT,
  ENG-ISL, ENG-PGO, SIMD-META, OPT-SIMD) without changing their STATE;
  one root-CLAUDE.md situation-index row added; [OPT-4.2]'s witness-gap
  ruling cross-referenced into `known_issues.md`'s K41 entry (no prior
  cross-reference existed). SCOPE ADDITION, same lane: Frank's
  ratification of cycle1_analysis.md §5's six proposed rows landed as
  `  - [ID]` sub-rows under `[OPTLOOP.1.impl]`, extracted programmatically
  from the source's fenced blocks and verified byte-exact before commit,
  each carrying a `(RATIFIED ...)` batch-tag prefix; not-started count
  moves 77→83 (+6).
- `capsview_report.md` — [OPTLOOP.1-CAPSVIEW] (2026-09-22, lane `capsview`,
  docs-only): Frank's apples-to-apples ruling on `cycle1_analysis.md`'s
  ranking, answered by re-ranking pcrec's SHIPPED DEFAULT (`auto-caps`)
  against capture-bearing competitor engines only, instead of §1's
  best-of-four-pcrec-variants figure. 65 of §1's 91 win/tie rows were
  carried by `auto-nocaps`, not the default; 58 of those still hold under
  the caps-only view, 5 flip to a loss (two more than §1.1 named), and one
  pattern (`wild-datetime-datefinder-alternation`) never had a real
  `auto-caps` number at all. The five §3 mechanisms are robust (move
  under 2%) under `auto-caps` alone; the remaining unexplained caps-losing
  population (25 rows, score 6.0106) is dominated by a 14-row "capture
  group" `RX_ENGINE_WHY` bucket (score 4.6833), named as the population
  for the manager's separate captures-mechanism survey. See
  `docs/dev/optloop/cycle1_caps_view.md` (the memo) and
  `docs/dev/optloop/CLAUDE.md` for the reproduction scripts/data.
- `admin1_report.md` — [MACPORT-XARGS] + [LIM-OVR] bundle (2026-09-22,
  lane admin1, sonnet). [MACPORT-XARGS] is a FINDING, not a fix: Frank
  himself closed the row's whole charter directly on 2026-09-10 (commit
  `fb1b9c5e`), four days after it was chartered and never re-flagged in
  plan.md — live-verified 212/0/1 on darwin, no code change made or
  needed; also flags that `docs/dev/backlog_triage_2026-09-22.md`'s own
  MACPORT-XARGS row cites the same now-stale 14-failure figure as if the
  row were still open. [LIM-OVR]: the audit the charter asked for
  ("audit the other five BUILD_D rows") found FOUR two-lever rows, not
  one — `PCREC_DEFAULT_WARN_EMIT_BYTES` was missed by any audit that
  only greps `cli/main.c`'s `raise_only_limits[]` table, since its
  `--warn-emit-bytes=` flag is wired through a separate bespoke
  `else if` block (it is settable, not raise-only). Built the `FLAG_D`
  token exactly as scoped (identical `-D`-movable-default machinery to
  `BUILD_D`, an honest `"flag+-D"` dump rendering) and the owed
  override-honesty check (`tests/registry/limits_check.sh` part 4, reads
  `cli/main.c` independently of `limits.def`'s own claim, both
  directions), sabotage-validated live and S208 re-aimed. `make strict`
  clean; `limits_check.sh` 27/0; `make test-codegen` 9/10 scripts (the
  sole red is the standing darwin `nm arm_a.o` probe, unrelated,
  documented in 29 other lane reports). **This landing's own count guard
  in `tests/registry/run_registry_tests.sh` (a DIFFERENT file from the
  one edited, and never re-run here) was left pinned at the pre-[LIM-OVR]
  value — see lane regred below.**
- `regred_report.md` — (2026-09-22, lane regred, sonnet) why `make
  test`'s registry section exited 1 on darwin with every check inside it,
  `limits_check.sh` included, reporting `checks failed: 0` and no `FAIL:`
  line anywhere: `run_registry_tests.sh`'s own coverage guard on
  `limits_check.sh`'s PASS count was still pinned at 24 after [LIM-OVR]
  (lane admin1, same day) added three PASS lines, taking the real count
  to 27 — a stale-pin recipe bug, not a darwin-specific red (the same
  drift reproduces identically on Linux). Re-pinned 24 -> 27 with the
  file's own explanatory-comment convention. Zero `src/` changes.
  Validation OWED at handback: the box's one-heavy-suite-at-a-time rule
  had another lane's `make test-axes` still running, so `make
  test-registry` itself was not re-run before handback — see the report
  for the exact command owed.
- `admin2_report.md` — plan archive sweep + learnings + BOILERPLATE
  (2026-09-22, lane admin2, sonnet, docs-only, three commits). (1) Moves
  62 of plan.md's 70 resident `STATE:completed` rows to `plan_completed.md`
  (the header's own promise, unhonored since same-day closefold/admin1/
  regred/capsurvey merges had already made the brief's 71/72 baseline
  stale by the time this lane started — the real count was 70, since
  `STATE:completed-in-place` is a genuinely distinct, deliberately-kept
  state the loose grep also matched). Grouped by parent `##` heading;
  [REL-1] and its 11 numbered children collapse to one stub matching the
  file's own pre-existing "archived to plan_completed.md (...)"
  convention, with a similar pointer under the still-open [SPEC-1]. Kept
  8 rows resident despite being `STATE:completed`, each argued from the
  file's own content: [TT-4]/[TT-4.1] (an adjacent STATE:started sibling,
  [TT-4M], explicitly narrates re-opening [TT-4]'s closed levers),
  [OPTLOOP.1.analysis] (the brief's named exception), [ENG-ISL.S0] (same
  shape, judged), and the four indented [DD-13a]/[DD-13b.W1]/[DD-13b]/
  [DD-13b.panel] children of the still-STATE:started [DD-13] (with
  [DD-13b.W1.3], also started, physically wedged between two of them) —
  [DD-13c], despite the similar name, is a separate non-child row and
  archived normally. Corrects one mechanical block-boundary
  mis-attribution before it shipped: a naive "next bullet or heading"
  scanner would have swept ten lines of the PARENT [ENG-ISL]'s own
  continuation prose into the archived [ENG-ISL.S0] block, because that
  prose restarts a different topic with no bullet marker of its own.
  Anchored counts reconcile exactly (81/14/70->8 in plan.md,
  203->265 in plan_completed.md). (2) `learnings.md` §3 addendum, three
  lessons from the ff63ebf3 gate misread: a coverage guard living in a
  DIFFERENT FILE from what it counts (regred's finding, its own comment
  history's fourth instance of the shape); "sections ran: N/M" counting
  launched, not passed, sections (lane axesfix's finding); and
  [MECH-REACH]'s seventh instance, a whole-window pre-check retiring a
  witness population by omitting the pattern's required byte. (3) Three
  terse `BOILERPLATE.md` additions (detached owed runs; darwin timeout
  sizing per suite, `AXES=` verified against `run_axes.sh` before
  citing; naming the FILE a "re-ran standalone, clean" claim covers) plus
  one root-`CLAUDE.md` situation-index row on reading a gate's real
  verdict. Docs-only throughout; no build or suite run applicable to any
  of the three deliverables.

- `c2prep_report.md` — **cycle-2 PREPARATION** (2026-09-22, lane `c2prep`,
  opus; docs + throwaway census instruments only, nothing under
  `src/`/`lib/`/`cli/`/`tests/`, no timing anywhere). Three deliverables under
  `docs/dev/optloop/`: `firstset_design.md`, `reqpos_census.md`,
  `onepass_census.md`. Read the report for five findings, of which the first
  two are refutations of ratified text.
  **`[OPT-FIRSTSET]`'s mechanism as ratified is UNSOUND, and its own proposed
  identity check passes it** — narrowing `rx_can_begin_match` to the AST-level
  first-byte set makes `\b(?:true|false|null)\b` report a SPURIOUS match on
  `"atrue xnull "` where the shipped artifact answers `matches=0`, because the
  DFA's start state encodes the preceding byte's word class and the bytes
  leaving it live include every word byte; `{t,f,n}` IS a subset of word-63,
  so M3's "the new set must be a subset" guard is satisfied by the unsound
  narrowing. The repair is one line reusing `rx_forward_seed_state`, a table
  the artifact already emits, and changes no count.
  **The cost model the note was chartered to supply declines nothing**:
  `skipped + steps == n` exactly, so cost per byte is `(L·b + w·a + c)/(L+w)`
  with `L = (1−d)/d`, an identity predicting the measured skipped fraction to
  within 0.03% on four configurations, whose derivative in `L` is negative for
  every admissible parameter — and the one measurement contradicting it
  (`json-constant`'s ×1.10) is the one no accounting over its own artifact's
  counts reproduces, missing it by 2.36×.
  **`[OPT-REQPOS]` tier 2 does not clear D77** (two of cycle 1's 34 losing
  cells; 6.0% of the corpus) while **tier 2b does** (27.3% of the bench, and
  five `capability` patterns whose byte is PRESENT and whose RUN is ABSENT).
  **The one-pass DFA survives its kill gate by 3×** (capture-bearing reach
  31.46% corpus / 29.41% hybrid against ~10%), with two results beyond it: the
  UTF-8 narrowing the survey expected moves that figure 0.06 points because
  46.3% of the population is excluded by node KIND first, and `pcrec_altcls`
  factoring is worth +3.16 points, so pcrec's reach is measured on pcrec's
  trees.
  Also worth reading for **F1, the cheapest item in the delivery**: 14 of 36
  `capability` patterns have a rarer necessary byte than PCRE2's rightmost
  rule picks and on three the rarer byte is ABSENT while the picked one is
  PRESENT, so batch 1's shipped pre-check cannot fire where a
  frequency-informed pick would answer the whole call in one pass — no new
  emitted mechanism, just which member of a set `reqbyte.c` already carries.
  And for **F5**, two build-time findings recorded in the probe sources: a
  census walk must fold the `A_CAT` spine iteratively (the first draft died on
  the corpus), and a census that reconstructs the pipeline must reconstruct
  every REWRITING pass above the analysis's own call site (the first draft
  read `s` where batch 1 stamps `r` on `/user|/users`, because
  `pcrec_altcls` factors it) — caught only because the census was built with
  a cross-check against a shipped stamp rather than against its own reasoning.
  documented in 29 other lane reports).

- `optimpl1_report.md` — [OPTLOOP.1.impl] BATCH 1 (2026-09-22, lane
  optimpl1, opus): the three WHOLE-WINDOW PRE-CHECKS — [OPT-ANCHOR-VM]
  (`src/opt/startanch.c`, the VM's attempt-loop start bound), [OPT-ENDWIN]
  (`src/opt/endwin.c`, the end-anchor start window) and [OPT-REQBYTE]
  (`src/opt/reqbyte.c`, the necessary-byte pre-check), each an axis, each its
  own commit group, plus ONE `abi` 28 -> 29 bump with the full D94 ritual.
  Read §0 first — three findings.
  **[OPT-REQBYTE]'s own plan row names a carve-out cell that this
  implementation FALSIFIES**: `router-prefix-order` is listed as
  byte-identical because PCRE2 records no required unit for it, and pcrec
  stamps `'r'` — the row's premise was PCRE2's derivation, and this one
  INTERSECTS an alternation's branches and does not impose PCRE2's "other
  than at its start" restriction, both deliberately. The cell is no longer a
  byte-identity control.
  **`cycle1_analysis.md`'s own M4 hand-twin over-counts the window by one**
  (`maxw(abc$)` is 3, not 4), so the landed artifact stamps a window of 4
  where the twin used 5 — the twin is sound and is not what the mechanism
  computes.
  **And two of the three mechanisms have NO answer-level detector anywhere in
  the tree**, which is why S263 measures `corpus:0fail/28960pass` beside a red
  structural arm while S264 — the one mechanism that MOVES where a search
  starts — measures `corpus:178fail/28848pass`. The trio is a small
  experiment in which optimizations a corpus can police.
  Also worth reading: §1.2 on the encoding decline discharging TWO
  obligations with one test (`start_cls != NULL` is both "no mid-character
  start" and "one byte per character", the second of which is what lets
  `pcrec_cwmax`'s CHARACTER count stand as a BYTE count); §5.2 on D107's scan
  producing a fifth and a sixth NON-LIMIT kind; and §5.4 on why every claim
  in `tests/assertions/end_window.rxt` is carried at two subject lengths.
  **TRIAGE (b1triage, 2026-09-22, sonnet), appended to the same report**:
  batch 1's owed suite runs surfaced 13 reds in `make test` plus a FATAL
  `make test-axes` baseline. 12 of the 13 are ONE mechanism, confirmed
  before any fix by grepping each witness's own emitted `!memchr(...)`:
  [OPT-REQBYTE] short-circuits to nomatch before the give-up/exemption/
  divergence path under test ever runs, because six checks' witnesses
  deliberately omit the pattern's own required byte
  ([MECH-REACH] — `tests/cli` case15, `run_gen_timeout_tests.sh`,
  `run_vm_tests.sh` §4/§4.5/§4.7, `run_possessify_tests.sh` §3b,
  `run_mrldiff.sh`'s answer-more exemption, `run_island_tests.sh` §2.20).
  `-fno-req-byte` at each exact build site, six commits, no `src/` change.
  The 13th (`run_expansion_diff.sh`'s §6.3 population) is a REAL corpus
  move — batch 1's own `tests/assertions/end_window.rxt` (+13 blocks/+66
  cells) — re-derived and re-pinned with the corpus change named in the
  pin's own comment, per that check's stated instruction.

- `fsreconcile_report.md` — `[OPT-FIRSTSET]` §4 RECONCILED against the real
  two-pass `rx_search` (2026-09-22, lane fsreconcile, opus; analysis +
  probes, nothing under `src/`/`tests/`, no clock read). Delivers
  `docs/dev/optloop/firstset_design.md` §4.6 and its instruments under
  `docs/dev/optloop/c2/`. **Verdict: §4's UNSOUND verdict STANDS on real
  binaries, and the symptom is a DELETED match rather than the spurious one
  §4.2 names** — `"atrue true"` answers `(6,10)` shipped and `matches=0`
  narrowed, restored by §4.4's re-seed. Lane `linuxask` was right that the
  reverse walk vetoes the spurious accept and right that §4.1's own witness
  reads `0,0,0`; the veto is not a rescue, because `rx_search` has ONE
  forward scan and a vetoed candidate is `return 0` for the whole call.
  Worth reading for three things. **A witness whose correct answer is the
  same under both hypotheses is not a test** — §4.1's `"atrue xnull "`
  answers `matches=0` sound or unsound, which is why a forward-only
  simulator and a real binary could disagree on it with neither being
  informative, and why I-89's F2 needs one added subject to become a test.
  **The general argument became a COUNT**: 0 of 3,535 compiled corpus
  artifacts run a candidate-start skip with no reverse walk, and 0 of 217
  `RX_DFA_START "pinned"` artifacts carry any prefilter — structurally, since
  the prefilter is gated on `!start_acc` and `pinned` requires the accept
  that implies it. **And the repair was already in the tree under another
  name**: `pf_emit_ofs_reseed`, shipped for [OPT-K] with a comment calling it
  "not optional on a machine that has one", so §4.4 is a second call site
  rather than a mechanism. Also carries a [MECH-REACH] instrument instance:
  the census's first detector required the reverse TRANSITION TABLE, which
  [CC-DIFF] STEP 1's uniform fold may delete while the reverse WALK stays,
  and read 84 false positives.

- `admin3_report.md` — three owed doc/test items (2026-09-22, lane admin3,
  sonnet). (1) The wrong `PCREC_ARTIFACT_ABI` citation (`src/core/limits.def`
  where the constant is `src/gen/emit_dfa.c:51`) fixed at its two live
  readers, `docs/dev/coding_guide.md` §3.1 and `src/gen/CLAUDE.md`; two more
  grep hits (`docs/design/reqpos_2b.md`, `docs/design/CLAUDE.md`) already
  DESCRIBE the wrong citation as a finding rather than repeating it, so left
  unedited. (2) `tests/codegen/run_prechecks.sh` §3 [OPT-REQBYTE] gains §3.6,
  five `-e utf8` witnesses in the section's own idiom — every §3.1 witness
  compiled under `byte` only, so the multi-byte lead/trailing-byte choice and
  the caseless fold's lead-byte INTERSECTION rule were exercised solely by
  the identity sweep. 113 checks -> 123 (`checks passed:`/`checks failed:`,
  the file's own trailer); no pinned total exists elsewhere for this file
  (grepped `tests/mech/`/`tests/rxtsource/` for a consumer — the mech
  `prechecks` arm scores by scraping its own log, not a pinned number), so
  nothing else needed re-pinning. (3) `docs/testing.md`'s `giveup.rxt`/
  `-fprefilter` prose (line ~3458) is NOT stale — live-verified against the
  axesfix-rewritten file (`(a*)*[bc]`/`((a)|b)*[cd]`): default still gives
  up steps/frames (2/2 pass), `-fprefilter` still builds a real hybrid
  prefilter that answers `nomatch` on both cells (2/2 fail against
  the `gu` expectation) — exactly the "2 MISMATCH" shape the prose
  describes, which is precisely what the axesfix rewrite was built to
  preserve against [OPT-REQBYTE]'s intervening whole-window pre-check. No
  edit made. A separate, UNRELATED bare-literal `(a*)*b` witness at line
  ~2437 (the `gen_run` wrapper's own fire-control example, in
  `tests/lib/run_gen_timeout_tests.sh`, not `giveup.rxt`) was found by a
  broader grep and is flagged but not touched — out of the brief's scope
  (`grep giveup` does not reach it) and its own axis interaction unverified.

- `mbread_report.md` — [B76]/O-46 M-B reduced (2026-09-23, lane mbread,
  sonnet, docs-only): pcrec-bench lane b76optloop's raw arm1/arm2
  `ns/byte` timing (block (C)) reduced into `captures_via_dfa_survey.md`
  §3.6's VM-pass share for the 17 capture-forced hybrid `capability`
  patterns. Verdict **SPLIT** — throughput regime clears the ~10%
  "not the cost" bar (median 0.00%), match regime does not clear either
  named bucket (median 32.75%, between the ~25% floor and 50% ceiling);
  5 of 16 patterns clean NOT-THE-COST, 3 of 16 clean HAS-A-TARGET, 8 in
  the gap. Flags a likely confound the split doesn't resolve: every
  match-regime subject is a tiny (5-93 byte) hand-authored literal, so
  the elevated shares there may be fixed per-call overhead rather than
  genuine capture-assignment cost — names the next measurement (re-run
  at larger subject sizes) rather than guessing. See
  `docs/dev/optloop/onepass_census.md` "M-B — measured" for the full
  table and `docs/dev/optloop/c2/onepass_mb.py`/`.tsv` for the
  reproduction.
- `b1ledger_report.md` — reading the bench's batch-1 after-measurement
  (O-45) against the D119 bar (2026-09-23, lane b1ledger, opus; analysis +
  compile-side measurement, no clock read). Per-mechanism verdicts:
  [OPT-ANCHOR-VM] MEETS, [OPT-ENDWIN] MEETS, [OPT-REQBYTE] targets meet and
  the carve-out clause FAILS. Read it for the NULL CONTROL the ledger
  contained for free — 56 of 187 artifacts program-identical across the
  pin, 16 of the 64 regressing cells sitting on them, the worst moving
  +8.46% at 35× its own IQR with `__text` byte-identical — which re-reads
  the ledger's own finding 6 from 64 cells to 14 and puts both D119 misses
  inside the band; and for the three rules the measurement produced where
  the brief anticipated one (dominance, admission, placement), each with
  its measured population. The memo is
  `docs/dev/optloop/cycle1_ledger_reading.md`; the executive summary is
  `docs/dev/summaries/2026-09-23-optloop-cycle1-exec-summary.md`.

- **b2fix section in `optimpl2_report.md` §8** — (2026-09-23, lane b2fix,
  sonnet, resumed worktree `lane/optimpl2`): triage of the OWED `make
  test` chain's known-fail red (K34 CLOSED — `[OPT-REQPOS]` tier 2b's
  necessary-run precheck proves every match of `(a|(?1)a)` and its
  `b`/`c`-tailed siblings ends in a fixed literal regardless of recursion
  depth, a genuine resolution D74's own declined route had nothing to do
  with; the 11 cells moved back to `tests/recursion/d27/sr_depth.rxt`),
  Frank's flag-bit macro directive (`PCREC_BIT(n)` respell, plus a real
  `-Wpedantic` finding that pulled `PCREC_NO_REQ_RUN` out of the enum into
  a `#define` — 2^31 exceeds `INT_MAX`, a warning `make strict` does not
  gate on but a stricter downstream build might), the three sabotage rows
  (S266/S267/S268, all DETECTED — S268's own `SAB_DESC` prose was
  tripping `run_sabotage_matrix.sh`'s trailer substring-match bug, fixed
  at the wording), and full re-validation on the final tree. See the
  report's §8 for the mechanism, the `-Wpedantic` measurement, and the
  re-run counts.

- `repin2_report.md` — post-batch-2 landing item (2026-09-23, lane
  repin2, sonnet): re-pins `tests/codegen/run_recursion_identity.sh`'s
  `RECURSION_IDENTITY_FILEPIN` from `6ab2464e` (batch 1's own merge,
  which optimpl2 left it at per D76) to `8e4e9c6c` (the batch-2 merge,
  abi 30). Gate 16/0; `scripts/emit_sweep.py --ref c051a69b` self-check
  PASSED and the real sweep matches the predicted five-stream shape
  exactly (c-default/c-vm move on every reached artifact, emit-ir-vm 0
  movers, composition header-only at 98/98, dumps +2 rows). Also carries
  the abi-29-reader grep sweep: every hit besides the FILEPIN itself was
  already correctly updated historical narrative, except one unsent
  draft executor ask (`docs/dev/optloop/linux_ask_i89.md`) that
  deliberately pins main at the batch-1 commit for a scoped measurement
  — flagged for the ask's owner, not touched here.

- `repin3_report.md` — post-`[OPT-PRECHECK-ADMIT]` landing item (2026-09-23,
  lane repin3, sonnet): re-pins `tests/codegen/run_recursion_identity.sh`'s
  `RECURSION_IDENTITY_FILEPIN` from `8e4e9c6c` (batch 2's own merge, which
  admitimpl left it at per D76) to `6ef76820` (the admitimpl merge, abi 31).
  Gate 16/0; `scripts/emit_sweep.py --ref 32902104` self-check PASSED and the
  real sweep matches the predicted five-stream shape exactly (c-default/c-vm
  move on every reached artifact — the abi header plus the new `RX_REQ_WHY`
  stamp, three sample diffs confirm nothing else moves; emit-ir-vm 0 movers;
  composition header-only at 98/98; dumps 0 movers, matching admitimpl's own
  prediction that no registry surface moved). Also carries the abi-30-reader
  grep sweep: every hit besides the FILEPIN itself was already correctly
  updated by admitimpl's own delivery (the resource/cpset pins, the
  match_api.md §6 change log, now `docs/dev/history/abi_changelog.md`) or is a deliberate historical/dated citation.

- `axesrec_report.md` — (2026-09-23, lane axesrec, sonnet, docs-only):
  reconciles pcrec-bench outbox O-47's three "facts beside your stated
  EXPECTs, reported not reconciled" against I-89 block (A)'s own real
  transcript. **Verdict: all three are ONE mechanism, not three, and it
  is a reporting artifact in O-47's own prose, not a pcrec finding** — a
  constant +2-row mislabeling (confirmed for all seven cited figures
  against the raw log) that quoted every named axis's data from the row
  two positions later in the per-axis run order. Read against the
  correct row, bits 28-30 (batch 1's own axes) read clean
  `24,343/0/0/0` each on Linux, identical to darwin's restricted run and
  to I-89's own EXPECT; `-fprefilter` carries its real, already-
  documented 15,426-row refused-documented population (floor 12,000);
  `-fno-possessify` is clean and the 230-row exception belongs to
  `-fno-counter`, already one of I-89's four documented exceptions.
  `run_axes.sh` is unchanged in classification logic between the O-47
  pin and `main` (diff is `[b2fix]`'s `PCREC_BIT(N)` respelling only),
  ruling out a script-version explanation. See
  `docs/dev/optloop/axes_reconciliation_2026-09-23.md` for the
  row-by-row evidence and a named (evidence-backed) mechanical cause for
  the offset; `linux_ask_i89.md` annotated in place with a dated
  correction note.
- `rxtfix_report.md` — triage of the full darwin gate's `test-rxtsource`
  red on `b1885a83` (2026-09-23, lane rxtfix, sonnet): lane b2fix's K34
  closure deleted a known_fail file and placed its 11 cells by hand into
  an already-census-counted corpus file, without re-running the
  corpus-wide census `test-rxtsource` pins — neither of b2fix's own two
  touched checks (the known-fail ratchet, the recursion diff) could see
  the population move, since both are answer-level and every cell reads
  correctly either way. Four census literals re-derived from the
  mechanism (`CENSUS - kf = RUNSH`), each moving in its OWN shape rather
  than by one delta copied three times: `CENSUS_FILES`/`CENSUS_BLOCKS`
  drop by what the deleted file held (214->213, 3957->3954),
  `CENSUS_LINES` is UNCHANGED (the 11 lines reappeared inside a
  file the census already counted), `RUNSH_LINES` moves the OPPOSITE
  direction (29026->29037) because the known_fail EXCLUSION itself went
  to zero while `RUNSH_FILES`/`RUNSH_BLOCKS` stay put (the census and the
  exclusion cancelled). `test-rxtsource` 212/0/1 (was 202/9, the 1 RECORD
  a pre-existing darwin python-version-skew note), `test-known-fail`
  green. Adds `learnings.md` §3.z: a corpus-content RELOCATION between two
  files needs the corpus-wide census re-run too, not just the two files a
  lane's own answer-level checks touch — checked against §3.y (a
  different, coverage-guard-in-another-file instance) first, and is a new
  instance, not a duplicate.

- `g3rec_report.md` — (2026-09-23, lane g3rec, sonnet, docs-only):
  reconciles pcrec-bench's [B78]/O-48 answer to `cycle1_ledger_reading.md`
  §8's I-91 block, forwarded as inbox I-93. **G3 (PLACEMENT) is REFUTED ON
  x86_64** — no `.part.0` partial-inlining split at either pin on the box
  that measures the ledger, so `nested-comment-rec`'s regression is
  UNATTRIBUTED; §4.1's next-ranked hypothesis is not confirmed by Block
  C's own disassembly either. Resolves the `wild-secrets-github-pat`
  no-`rx_search_run`-symbol fact (a frameless VM artifact's always-inline
  entry rung, [CC-DIFF] STEP 1, unrelated to batch 1) and the 15-vs-16
  program-identical population gap (two different identity criteria; the
  one differing pattern named). Archives the transcripts at
  `docs/dev/optloop/runs/2026-09-23-i93-8d716693/`, appends §9 to
  `cycle1_ledger_reading.md`, updates the exec summary and
  `docs/dev/optloop/CLAUDE.md`, and drafts an I-98 candidate block to
  re-run the placement hand-twin under the bench's own driver.

- `nocapsview_report.md` — (2026-09-23, lane nocapsview, sonnet,
  docs-only): renders `docs/dev/optloop/cycle1_nocaps_view.md`, the
  nocaps-vs-nocaps half of D119's two-class-pure-ledger ruling.
  **REVISED same day** after the manager forwarded pcrec-bench's own
  authoritative classification table (I-99/I-100) — `rust-default` moves
  from caps into the scored NOCAPS class (a ruling on its declared
  per-call `captures_at` cost, I-100 point 2) — and Frank added a
  standing cross-class anomaly query (I-101) as a new §6. Revised
  headline: BEFORE 87/113 win-or-tie (77.0%), AFTER 92/113 (81.4%),
  losing score 7.6062 → 4.0091; `rust` is the losing competitor on
  17/26 BEFORE and 18/21 AFTER rows. Batch 1's mechanisms still land (8
  flips to win); 3 flip the other way, including the two floor-entry
  catastrophes (`winpath-near-miss`/thr, `email-nested-plus`/thr — the
  required-byte-absent cost `cycle1_ledger_reading.md` §5 already priced,
  reproduced to within 25 ns, now 256×/215× losses since `rust` answers
  these two patterns even faster than `pcre2-dfa`). §6 (I-101): 40/29
  cells show a capturing competitor beating `auto-nocaps`, but 30/25 are
  `pcre2-jit` (non-algorithmic, excluded elsewhere); the real population
  is 10 BEFORE / 4 AFTER non-JIT anomalies — two AFTER ones are the same
  floor-entry cells, two (`wild-waf-crs-942140-dbnames`,
  `-942360-concat-sqli`, losing to `re2`) persist both pins, unrelated to
  batch 1. Flags an open item: `cycle1_caps_view.md`'s own CAPS table
  still scores `rust` as caps and is unrevised (owned by lane
  `capsview`).

- `vardesign_report.md` — THE VARIABLE DESIGN SET (2026-09-23, lane
  vardesign, opus; docs-only, nothing under `src/`/`cli`/`lib/`/`tests/`, no
  runs). Delivers `docs/design/variables_common.md`, `variables_pattern.md`,
  `replace_design.md` and `variables_roadmap.md` against Frank's 2026-09-23
  charter. Read the report for the four opinions it was asked for (the two
  call interfaces, the null-variable model, caseless viability) and for five
  findings, of which three correct the charter's own premises. **The
  search/replace half was already designed and ruled** — D38 settled all
  fourteen of `subst_template_design.md`'s questions in 2026-08-14, so that
  note is the design of record and `replace_design.md` adds only the caller's
  variable environment. **"Callouts that return strings? I think we support
  that" is not the case**: native callouts are match-or-fail only, ruled at
  D38 and enforced at every generated call site with `__builtin_trap()`,
  while the string-returning sibling `rx_renderfn` is ruled (D38 Q13),
  carried in `docs/spec/match_api.md` §2, and reserved with no producer. And
  **caseless is viable today while the charter's own preprocessing proposal
  is the one to decline** — `bref_match_caseless` ships and already handles
  length-changing folds end to end, whereas pre-folding a value cannot work
  because a fold is a relation between two sides and the subject side is not
  folded. Two measured findings carry the pattern side: **`${...}` in a
  pattern is a spelling PCRE2 accepts and that NO SUBJECT CAN MATCH** (`$`
  asserts the next byte is a newline; `{` is not one) — verified on the
  shipped compiler, against python `re`, and exhaustively over every subject
  of length 0..7 from a targeted alphabet, with a corpus population of 0 of
  4,198 `pattern` lines, where the proof rather than the zero is the evidence
  — and **the VM's runtime span compare already exists and is not the literal
  emitter**: there is no compile-time-literal `memcmp` in `emit_vm.c` (the
  one hit deduplicates class bitmaps), while `vm_bref` reads a runtime
  `(start,end)`, calls through the encoding seam and returns a LENGTH rather
  than a boolean precisely because a fold can change it. Nothing owed.

- `b2ledger_report.md` — reading the bench's batch-2 after-measurement
  (O-49) against the D119 bar (2026-09-23, lane b2ledger, opus; analysis +
  compile-side measurement, no clock read). Per-mechanism verdicts:
  [OPT-FREQPICK]'s target MEETS (`nested-comment-rec` 9.3 ms → 23.1 µs on
  4/4, absolute after-value predicted to 0.2%) with one hazard its own
  design note classified as a gain; [OPT-REQPOS] tier 2b's targets meet and
  the carve-out clause FAILS. O-49's 17 missing target rows classify **6
  removed outright by lane admitimpl's parked fix, 6 the run mechanism's own
  defect, 5 cells already at the measurement floor** — each by compiling the
  pattern with a compiler built from `cb437f26` and diffing the stamps and
  the emitted pre-check, never by resemblance. Read it for the null control
  (131 of 192 artifacts program-identical, **34 of 34 named non-target
  regressions sitting on them**, +41.09% at the worst); for tier 2b's loop
  costing one `memchr` CALL per occurrence of its SCAN BYTE rather than of
  the run (`router-prefix-order` 315 → 39,098 calls, 97% of its +80.83%);
  for O-49's largest movement being a pick move to an ABSENT byte on a
  ONE-ATTEMPT artifact, which the design note lists among effects that "are
  gains"; for the named falsifier being anchored and therefore losing its
  whole pre-check under the fix; and for the fix's one-byte scoping
  declining the form of one pre-check that costs 315 calls while admitting
  the form that costs 39,098. The memo is
  `docs/dev/optloop/cycle2_batch2_reading.md`; instruments and the
  null-control population are `docs/dev/optloop/b2ledger/`.

- `k65fix_report.md` — [K65] fix (a) (2026-09-25, lane k65fix, opus): on a
  VM route with no DFA scan the pre-check tests EVERY necessary-set member
  (`emit_req_set_rest`, `Job.req_set`), so NOMATCH-vs-give-up no longer
  follows the pick. Regression `tests/base/k65_precheck_whole_set.rxt` +
  `run_prechecks.sh` §5.8 (renumbered at the k66fix landing rebase — the
  lane's own report still says §5.7, its number before chkgaps' concurrent
  §5.7 landed on main) + S277; census
  `docs/dev/optloop/admitfix/k65_census.py`: 452 of 6,642 movers, all pure
  6-line insertions; abi 33 -> 34.
- `k66fix_report.md` — [K66] (2026-09-25, lane k66fix, opus): K65's fix (a)
  extended to runs — on a VM route with no DFA scan a necessary run longer
  than its 8-byte window is also compared whole (`emit_req_run_rest`,
  `ReqRun.whole`), so NOMATCH-vs-give-up no longer follows the window pick.
  Regression `tests/base/k66_precheck_whole_run.rxt` + `run_prechecks.sh`
  §5.9 (renumbered at landing, same reason as K65's §5.8 above) + S278;
  census `docs/dev/optloop/admitfix/k66_census.py`: 12 of 6,642
  movers; abi 34 -> 35. Landing/rebase record: see the report's own
  "landing" section.
- `k64fix_report.md` — [K64] fix A (2026-09-25, lane k64fix, opus): G2's
  VM arm declines the pre-check only on a LINEAR one attempt (an exact hybrid
  in front, or a frameless program — `Job.vm_frameless`), one conjunct in
  `req_route_one_attempt`. Regression `tests/base/k64_precheck_forced_vm.rxt`
  + `run_prechecks.sh` §5.6 + S274 (answer-detectable, unlike S269/S270);
  census `docs/dev/optloop/admitfix/k64_census.py`: 176 movers, 41 of them
  on the AUTO route (backref / linked-call VM artifacts, which have no hybrid
  to be exact) — a finding against the brief's prediction, covered by the
  rule. No abi event.
- `b84read_report.md` — reading the bench's [B84] admission-fix acceptance
  ledger (O-52) against I-102 (2026-09-25, lane b84read, opus; analysis +
  step-count measurement only): the one new give-up is K64 — a G2 defect
  on framed forced-VM artifacts that re-exposes a 25b1984f-era outcome;
  (c)'s miss is null; the 29 G2 cells itemized and MET; dispositions. The
  reading is `docs/dev/optloop/cycle2_admitfix_reading.md`, instruments
  `docs/dev/optloop/admitfix/`.
- `admitimpl_report.md`, `admitimpl_census.py`, `admitimpl_answerdiff.py` —
  [OPT-PRECHECK-ADMIT] (2026-09-23, lane admitimpl, opus): the whole-window
  pre-checks' ADMISSION, ratified G1 + G2, `abi` 30 -> 31 for one new stamp
  `<PREFIX>_REQ_WHY`. Read §0 for three findings, of which the first two are
  refutations. **The brief's own suggested stamp spelling is refuted by the
  suite**: folding the decline into `<PREFIX>_REQ_BYTE`'s value hides the
  DERIVED byte on exactly the declining artifacts, so `run_prechecks.sh`
  §3.7's whole `[OPT-FREQPICK]` surface goes vacuous as G1's population grows
  and a compiler that stopped deriving bytes would read identical to one that
  derived and declined — four of the six reds that fix produced were that,
  and the shipped split (`REQ_BYTE`/`REQ_RUN` name the ANALYSIS, `REQ_WHY`
  names the EMISSION) cleared them with no witness rewritten. **G1's fire
  condition has collapsed to IDENTITY under `byte`** because
  `[OPT-FREQPICK]`'s argmin always picks a byte at least as rare as the one
  escaping the DFA's start state — so the density comparison's non-identity
  arm has an empty population today and the only witness that exercises it as
  a comparison is one where it must NOT fire. And **`router-prefix-order` is
  no longer the cell the ledger measured**: batch 2 gave it a RUN on the same
  byte as its prefilter, and a run check dismisses strictly more than a
  `memchr` does, so it is not dominated by one and keeps its check. Movers
  census 1,100 of 2,814 at `--features all`, 0 refusal mismatches on three
  axes, every mover a pure text DELETION with zero added lines; REF-vs-TIP
  answer differential 240/240 identical over 6,000 cells. The two
  reproduction scripts are committed beside the report (`w4_modesweep.py`'s
  precedent). Sabotage rows S269/S270 are the first two in the tree whose
  plant cannot move an answer in either direction.

- `o51read_report.md` — reading pcrec-bench's O-51 against inbox asks
  I-103/I-103a (2026-09-23, lane o51read, sonnet, docs-only): see
  `docs/dev/optloop/cycle2_i103_reading.md` for the full reading and
  `docs/dev/optloop/CLAUDE.md` for the archive pointer
  (`docs/dev/optloop/runs/2026-09-23-o51-i103/`). Headline: router's
  `(b)−(c) ≈ 0` matches I-103's EXPECT exactly (the run form is router's
  whole pre-check cost); keyword's same delta is positive and same-order
  across two sessions but the IQR-crossing verdict flips with single-run
  noise (a decision-rule robustness finding, not resolved here — I-104's
  own ask); memchr-run beats the inline scalar hand-twin on all six
  measured cells at both 2.8%/3.2% frequency; the crossover constant does
  not condition on two points 0.36 percentage points apart, shown and
  stopped rather than forced. Designs (not builds) cycle 3's well-
  separated pattern pair: no real capability pattern's run scan byte
  clears 6% (widest real spread 0.4773%-3.2067%), so the report verifies
  the byte-pick argmin mechanism against all 14 real run-carrying cases
  from `src/opt/prefix_k.c`'s shipped table (14/14 exact) and uses it to
  propose a synthetic `e`/space-run witness — `'e'` is the table's second-
  highest-ppm entry and already occurs at 8.5212% in the EXISTING
  throughput subjects, so no new subject text is needed. Last act: bench
  inbox entry I-105 ("I-103 logs fetched"), releasing `/tmp/optloop5`.

- `litrun_report.md` — `[OPT-VMLIT]` trigger read (2026-09-23, lane
  litrun, sonnet; measurement only, nothing under `src/`). Reads against
  the plan row verbatim (TRIGGER PARTIALLY MEASURED 2026-08-31 by
  [OPT-5] STEP 0) rather than re-deriving the question from scratch.
  **Closes the row's open half**: gcc-16 -O2/-O3 never fuses a
  hand-written `&&` chain of scalar per-byte tests on its own, arm64 or
  x86_64 (light tailnet probe) — only explicit `memcmp()` gets gcc's own
  fusion (11→3 loads arm64, 11→2 x86_64), the same lowering
  `docs/design/reqpos_2b.md` §3.2 already measured for the search-side
  prefilter (cited, not re-derived), now confirmed at a second landing
  site with the added negative result that `&&` alone never gets it.
  **Is explicit that it does NOT measure the row's own named trigger**
  (`bench/bounded`'s `ctx-lazy-*`/`ctx-greedy-*` + `bench/loglines`'s
  `level-context` vs `pcre2-jit`) — out of this lane's light-probe scope,
  still owed as a real bench-window run. Reports a SECOND,
  independently-found population instead: crossing
  `b2ledger/stampdiff.json`'s `RX_ENGINE` against the 60 losing
  match-regime cells of `cycle1_caps_view.md`+`cycle1_nocaps_view.md`
  finds only **5** genuine VM-route losing cells with a real literal run
  ≥4 (3 `wild-secrets-*` patterns; 2 other raw hits were a
  `(?<name>`/`(?&name)` group-syntax false positive, caught by
  hand-check) — rules out the prefilter as their cause (`RX_VM_PREFILTER`
  already `"hybrid"` on all three). Points at already-designed siblings
  rather than inventing mechanisms: caseless is `[WORD-FOLD]`'s own
  AND-mask cube compare, not a new masked compare; `[CLS-TREE]`/
  `[OPT-CLSPACK]`'s atom-table form is named as the adjacent but
  different per-position kit member. **Recommends `[OPT-VMLIT]` stay
  `STATE:not-started`** — the "never memcmp" clause is now fully
  measured, but the row should not open on this lane's 5-cell population;
  names the still-owed ctx/level-context-vs-JIT bench run as the actual
  gate. Memo: `docs/dev/optloop/vmlit_trigger_read.md`.

- `varmvp_report.md` — **[VAR] THE MVP's PATTERN HALF** (2026-09-23, lane
  varmvp, opus): M1-M8 + M10, `abi` 31 -> 32. `${name}` in a pattern, whose
  bytes the caller supplies per call. Read §0 for the eight findings, of
  which five are refutations of the design set's own sentences and three are
  defects the checks found on their first populated run.
  **The sharpest is that a mechanical "join `A_BREF`'s case label" pass over
  the 43 `AKind` switch sites gets 42 right and the wrong one is SILENT**:
  in `atomic.c`'s nine predicate walks, eight ask something general (a
  backreference is a leaf) and ONE — `pcrec_has_bref` — asks "does anything
  here compare SUBJECT TEXT TO SUBJECT TEXT", where `case A_BREF:` IS the
  question. Found by READING the `-fprefilter` refusal, which named "a
  backreference" for a pattern that has none; no test could have gone red,
  because the one caller that reads it for a decision ORs it with `has_var`.
  **Second: two checks this landing was the first to POPULATE both failed in
  the K35 shape.** The rxtsource census counted ONE block opener and the
  format has had two since W23.3 — its own header calls it "a control for
  all three parsers" — and nothing failed because the corpus had zero
  `pattern-esc` blocks until this module added one. And leg C's first version
  counted the binding lines as EXPECTATIONS, putting 45 entries into a total
  the census does not count; C3's own sentence about expectations going
  somewhere neither counted nor reported is what said so.
  Also worth reading: the +34-byte var-free identity measurement (four
  witnesses, 13 KB to 762 KB, at the same `-o` basename, six changed lines
  each) which is STRONGER than the design's own MECH-M1 wording; the
  `PcrecEncEntry.requires` column and why all three alternatives to it were
  worse; and §2's three failing-direction plants on the expansion grammar,
  where emitting ONE WORD PIECE PER BYTE reddened NOTHING because the round
  trip is an agreement between the parse and the render and the render
  flattens exactly that representation.

- `vartriage_report.md` — TRIAGE of varmvp's five red `make test` sections
  (2026-09-23, lane vartriage, sonnet): test-cli, test-registry,
  test-codegen, test-assertions, test-cpset-structure and
  test-anchored-match, on the same `lane/varmvp` branch. Reproduced each
  section by running its own script(s) STANDALONE rather than by parsing
  the full log's line ranges — the log is interleaved output from a
  non-`-j1` `make -k` run, confirmed by finding `test-registry`'s own
  "registry well-formedness" output printed inside what looked like
  `test-cli`'s own range. **ONE real defect, fixed in `src/`**:
  `pcrec_construct_built_status` (`src/dump/syntax_dump.c`) had no arm for
  an `RK_BARE` row that is `RS_MODULE` — `${name}` is the first one (every
  earlier `RK_BARE` row is `RS_BASE` and short-circuits before this
  function runs), so it fell into the general doorway arm, which
  `RK_BARE` constructs can never satisfy (no doorway, by design), deriving
  `PCREC_BUILT_DEFECT` unconditionally. Fixed with a new arm mirroring
  `RK_QUANTSUFFIX`'s existing one — precedented by the row's OWN header
  comment in registry.c, which names that precedent explicitly.
  **Everything else is stale pins or a test-harness fragility**, all
  downstream of `${name}`'s row existing or the M6 mid-flight seam-pair
  rename (`bref_match`→`span_match`) landing after some manifests were
  already re-pinned for the abi bump alone: registry's row/family/SR-8/
  built-status counts and three PASS-line coverage guards (the SECOND
  READER CLASS this house keeps re-finding — a reader whose text never
  cites the number still moves with it); `docs/pcre2_compliance.md`
  regenerated with `compliance_section.py --write`; cpset's one
  backreference-bearing manifest row, re-pinned and VERIFIED by diffing a
  scratch build of the rename's parent commit against the current tree at
  the same `-o` basename; and `run_anchored_match.sh`'s K53 drop-rung cap,
  whose margin eroded across several same-day landings until the smallest
  witness crossed it — re-measured by binary search on the cap itself,
  reading the artifact's own stamp rather than a diagnostic's byte count.
  **The test-harness fragility**: three codegen identity scripts
  (`run_endvar_identity.sh`/`run_wordctx_identity.sh`/
  `run_mlinectx_identity.sh`) read the corpus's pattern lines through
  plain `open()`, which cannot survive module `vars`' own corpus carrying
  a deliberate raw non-UTF-8 byte (`^${v:-\xff}$`, testing that a default
  value may contain an arbitrary byte) — fixed with
  `errors="surrogateescape"` on both the read and the write side,
  verified to round-trip the exact byte rather than re-encode it.

- `recidfix_report.md` — the FOURTH READER (2026-09-23, lane recidfix,
  sonnet): `tests/codegen/run_recursion_identity.sh`'s corpus lister has
  the identical `open(src)`-cannot-decode-the-vars-byte defect vartriage
  fixed in three [M6.2] scripts, and was not among those three — its
  `checks passed: 2 / checks failed: 12` empty-population red was this
  same class, root-caused rather than assumed and fixed identically
  (`errors="surrogateescape"` both directions). `FILEPIN` re-pinned
  `6ef76820` → `809aab12` (D76, the [VAR] MVP merge, abi 31 -> 32).
  **With the population restored, comparison (B) is CLEAN on every axis
  (0 differing) and `[ART-SIZE] SIZE_TERM_REGION_MOVERS` fired live again
  with no re-derivation needed** — the described bug is fully closed.
  **Comparison (A) — program region vs the frozen pre-module pin
  `ac4917d` — surfaced a SEPARATE, real divergence for the first time**:
  170 call-free (backreference-bearing) patterns now differ on all four
  axes, root-caused (built the `ac4917d` reference directly and diffed a
  witness's program region) to the varmvp lane's own ruled seam-pair
  rename (`d93aa931`, `bref_match`→`span_match` — the same rename
  `vartriage_report.md` already names for its cpset manifest fix, one
  gate over). This gate is opt-in and appears never to have run with a
  real population since the rename landed. FILED rather than fixed: the
  file has an established shape for exactly this class
  (`island-moved`/`fold-moved`/`size-term-moved` named exception
  buckets, each with a non-vacuity arm), and building one correctly is
  check-design work outside this lane's time box — left for a ruling on
  the bucket's shape.
- `enctriage_report.md` — TRIAGE of `run_encoding_checks.sh`'s five reds
  (2026-09-25, lane enctriage, opus). NO DD-12 (7) violation: all five
  were CHECK GAPS from four emission changes that landed while DD12a(i)
  compared zero pairs ([EMIT-VERB]'s nonessential K50 marker,
  [OPT-ANCHOR-VM]'s `attempt_max` guard, [OPT-ENDWIN]'s byte-only clamp,
  [OPT-FREQPICK]/[OPT-PRECHECK-ADMIT]'s byte-keyed prior), plus
  `var_valid`'s call site. The three "[K50]" reds share those causes, and
  the manifest is untouched. Each cause is now a named, counted, floored
  region held to its own stamp (`SELECT_BAD`), sabotage-validated four
  ways. 11/0 at slice 250; the full-population run is OWED. Side finding:
  mech's `encoding` arm has no clean baseline, so S229/S-U8 read that arm
  DETECTED by default while the script was red.
- `cmpmap_report.md` — `[OPT-LITSCAN]`'s coordination map lane (2026-09-25,
  opus, docs only): delivered `docs/design/compare_stack.md`, the
  site inventory, duplications, shared primitives, per-row declarations
  and the gated sequence for every overlapping literal/class/fold/scan
  mechanism. Its load-bearing challenge is that the four losing WAF cells are
  DFA-route with no literal-compare site, so the exact VM compare and a
  WAF attribution read come before any caseless mask.

- `varland_report.md` — recidfix's owed bucket, BUILT AND CLOSED
  (2026-09-25, lane varland, sonnet): `run_recursion_identity.sh`'s
  comparison (A) is fully GREEN on all four axes (16/0 trailer), via TWO
  new named exceptions — a MECHANICAL REWRITE (`bref_rename_rewrite()`)
  admitting the ruled [VAR] M6 seam rename (`bref_match`→`span_match`,
  155 of 170 patterns on every axis) and a marker-based admission for
  module `vars`' own `${...}` construct (`run->var_value[`, 15 of 170),
  each with an independent-text-census non-vacuity arm. Read §0 for
  seven findings, the sharpest being finding 7: wiring the gate's first
  ever `tests/mech/run_sabotage_matrix.sh` arm (`recidentity`, for
  negative-control row **S273**) found that `run_recursion_identity.sh`
  (like its two siblings `run_atomic_identity.sh`/`run_backref_
  identity.sh`) structurally CANNOT be scored inside that matrix at all —
  every scratch tree there is `git archive HEAD | tar -x` with no `.git`
  (MECH-2), and the gate needs full git history to `git archive` its
  pinned reference commits, so it failed UNCONDITIONALLY (not merely on
  S273) until a `git rev-parse --is-inside-work-tree` guard routed "no
  git history" to a loud SKIP — the retroactive explanation for why
  `atomicidentity`/`brefidentity` have sat registered with zero rows
  since 2026-08-22. S273's own claim (the bucket does not admit a
  resembling-but-different off-by-one) was validated MANUALLY instead,
  against a hand-sabotaged compiler and the real pre-module reference
  binary. Also finds (finding 1) the report's own "165≈170" was a
  coincidence of magnitude, not composition — 15 of the 170 are module
  `vars` patterns entirely, not backreferences. Part (b)'s three
  `emit_sweep.py` cells: `dumps movers=4` fully dispositioned (all
  legitimate `vars` registry/limit/schema additions); `composition`/
  `emit-ir-vm` dispositioned from a real sweep run (see report §5).

- `varfollow_report.md` — [VAR] MVP FOLLOW-UPS (2026-09-25, lane
  varfollow, sonnet, docs-only): the four items `varmvp_report.md`
  §0.2/§0.3/§5/§6 and `tests/vars/gen_corpus_plan.md` §6 left owed. Two
  design-note debt sentences (`variables_pattern.md` §3's SR-9 mechanism,
  `variables_common.md` §4.1's module-off claim) edited in place rather
  than left as report-only. Both `gen_corpus_plan.md` §6 census cells
  CLOSED, with a correction found while closing the first: the plan's own
  "16 of 18, missing `${v+w}`/`${v:+w}`" mis-named one of the two
  actually-missing cells (`${v:+w}` SET already had a cell; `${v-w}`'s
  was the one genuinely missing beside `${v+w}`'s). `VE_VAR`'s D77
  trigger restated explicitly in `plan.md`'s `[VAR]` row rather than
  cited bare. **Worth reading for what it found rather than what it was
  asked to do**: re-running `tests/codegen/run_encoding_checks.sh`'s
  DD12a(i) fresh (rather than trusting `varmvp_report.md`'s number
  forward) found FIVE failing checks today, not the report's three — the
  other two (an 11-row `#UNDECLARED`-form exact-match list no longer
  matching; 102 of 244 strict-identity pairs differing outside every
  excused region, dominated by `RX_END_WINDOW`-stamped anchor patterns)
  look like the SAME shape as the M6-rename finding one lane over — a
  check dead at exactly the moment a landing needed it, this time for
  [OPT-ENDWIN] (merged one day before this instrument's revival) rather
  than the seam-pair rename — but neither diagnosed nor fixed here (no
  `src/` access in this lane's charter). Filed in the new `plan.md` row
  `[K50-DD12AI-MANIFEST]` rather than folded silently into its three
  chartered items.
- `s1b_report.md` — `[OPT-LITSCAN]` S1 revision 2, OPTION B (2026-09-25,
  lane s1b, design only, D122 addendum 4): the run-pinned decision moves
  from a `prefix_k.c` stage-1 table to a row pair at the head of
  `dfa_pfs[]` (`prefix_k.c` only publishes the pin fact); `OfsTest` as the
  one derivation every `<p>_ofsskip` reader reads; the 32-bit DFA_SELECT
  deny plumbing found; the census re-run under B's own predicate
  (`docs/dev/optloop/s1/census_b*`). Awaits a FULL D6 panel.
- `chkgapsmerge_report.md` — landing `lane/chkgaps` (four check-design
  closures) onto main after `lane/k64fix` fixed K64 concurrently
  (2026-09-25): the three-file conflict (both lanes registered a new mech
  arm entry, both re-pinned the rxtsource census, both numbered a new
  `run_prechecks.sh` section "§5.6" — chkgaps' renumbered to §5.7), S276's
  re-anchor (its target function was the exact one k64fix's fix A
  rewrote — anchor drift caught LOUD by the mech matrix as `ANOMALY`, per
  design, never a false verdict), and the retirement of chkgaps' own
  `tests/known_fail/k64_precheck_forced_vm.rxt` (superseded by k64fix's
  passing regression at the same basename in `tests/base/`, net +0/+0/+0
  on the rxtsource census). `make test` launched detached as the lane's
  last act; verdict OWED, log path in the report.
- `findb3_report.md` — `[FINDINGS]` step B3 (2026-09-26, lane findb3,
  sonnet): the analyzer PROTOTYPE, `scripts/pcrec_analyze.py` (design.md
  §10/§13's B3 row), grown from `docs/dev/findings_measure/scripts/
  ngram_count.py`'s counting shape. The four command forms (§10.2),
  sharding with the k=1 exception and the cpfreq lead-byte seam ([r2
  A-1]/[r2 A-2]), `--merge`/`--digest-only`/`--check` (fails CLOSED on a
  missing source, [r2 A-5]'s analyzer-level analogue), and the freq/cpfreq
  collision-free declaration split ([r2 M-B1]). `tests/findings/
  run_analyzer_tests.py` (`make test-findings`, light, deliberately NOT in
  `TEST_SECTIONS` — B0/B1/B2 have not landed): 35 checks green, 2 OWED
  items named rather than skipped (R27a needs B2's `--list-analysis`;
  python≡C needs B6's `analyze/`). Read the report for the manager-review
  judgment calls the design left open at B3's altitude — chiefly `--merge`
  gaining `--bytes`/`--sha256` flags (beyond §10.2's literal CLI table) to
  make its own documented shard-total integrity check possible, and the
  reading taken for "normalizes to RUNEST's unigram" (count identity with
  `ngram_count.py` plus an independent §2.5 reimplementation, since B1's
  own function does not exist yet). MERGED 2026-09-26.
- `s1build_report.md` — `[OPT-LITSCAN]` S1 steps 1-5 built per
  `docs/design/litscan_s1.md` revision 3 (2026-09-25): uint64 deny
  plumbing, P4 `emit_exact_compare`, `OfsTest`, the run pin, G1 widened and
  the run-pinned row pair with `-fno-run-prefilter` (bit 32), abi 35 -> 36.
  Movers equal the census BY ID (corpus 505, not 513 — `census.py`'s
  non-ASCII argv bug found and fixed); sabotage S279-S284 (row (j)
  UNDETECTED with its measured derivation); step 6 NOT built, the report
  states what it must re-derive on K66's shared scan loop. Finish (lane
  s1finish): registry/resource re-pins, sabotage S285-S289. MERGED 2026-09-26.
- **findb0_report.md** — [FINDINGS] B0 (2026-09-26): the `.rxt` format
  rows for the findings design — the `analysis` bundle (new `bundle`
  scope), DATA `encoding`/`serves`/`row` grammars, the bundle-level
  (query, encoding) collision, CONFIG `analysis` as one name, the
  `pcrec`-line `--analysis` and include-fragment refusals, the conjunctive
  provenance conditions; `rxt_format.md` hunks; S290/S291, S248
  re-anchored. Light targets green; full `make test` OWED.
- `s1step6_report.md` — `[OPT-LITSCAN]` S1 step 6 (2026-09-26), Q1's
  conversion: the run pre-check's scan loop and K66's whole-run loop (both
  callers of `emit_run_scan_loop`, converted together) become calls of
  file-scope `<p>_reqrun`/`<p>_reqrun_whole` blocks written by the
  offset-skip block's emitter, now `DfaForm`-free (`ofs_test_emit_fn`);
  abi 36 -> 37. Movers = exactly the run-pre-check artifacts, residue
  byte-identical (bench 236/1,167, corpus 763/10,818, 0 bad); readers
  re-derived incl. `run_encoding_checks.sh`'s normalizer and
  `run_dfa_stamps.sh`'s marker; S267 (stale REACH since step 5) / S278 /
  S279 re-anchored, S293 new. Heavy battery status in the report.
- `pfdesign_report.md` — `[PATFACTS]` step 2 (2026-09-26, lane pfdesign,
  opus, design only): the inventory's Delta 2026-09-26 (R13 = the
  `[OPT-REQRUN-ENC]` incident as a D120-class redundancy, R14, R15) and
  `docs/design/patfacts/design.md` (lazy memoized accessors, three sealed
  epochs, core vs derived, one owner per derivation, the prior's NONE once
  per question kind, fact vs row denies, B1/S2a first customers, the
  step-3 migration order, the `--emit-facts` inspection listing, ten questions for Frank). D6 panel next.
- `reqrunenc2_report.md` — `[OPT-REQRUN-ENC]` stage 2 (2026-09-26, lane
  reqrunenc2): builds the manager's ruling on the stage 1 census —
  candidate R, `rn_scan_index`'s `!bytekey` branch returns `r->n - 1`
  (rightmost, matching `rb_pick`'s own fallback) — WITH an abi bump
  (37 -> 38, overruling the census's own "no abi bump", k64fix's
  stamp-VALUE-and-emitted-text precedent). Full D76/D94 ritual (match_api.md
  §6 (`§6¶17`; the change log is now `docs/dev/history/abi_changelog.md`), a dated reqpos_2b.md §2.3 amendment, the tuning.md §2.28 spec hunk,
  src/opt/CLAUDE.md's design entry, (B) re-pinned to `fe5a0bbc` — this
  lane's own last `src/` commit, per the k66fix/s1build/s1step6
  self-pin convention); a new structural check (`run_prechecks.sh` §4.9:
  `é@` stamps the byte `'@'` not the shared UTF-8 lead byte 195,
  `Москва`'s picked byte is asserted outside the `0xC2-0xF4` lead-byte
  range by a range test, and the `byte`-encoding control is unaffected);
  sabotage S294 (structural detector only, S266's precedent one call site
  over). `make strict`/`run_codegen_tests.sh`/`run_prechecks.sh` all
  green; the recursion-identity re-pin and the mech/full-suite runs are
  OWED at hand-off (log paths in the report). PARKED on `lane/reqrunenc2`,
  not merged.

- `pf30_report.md` — `[PATFACTS]` steps 3.0a + 3.0 (2026-09-26, lane pf30,
  opus): `src/facts/` (the `internal.h` split, `facts.def`/`facts.h`/
  `facts.c`, `Job.pf` with the E2 accessors, the start-anchor/end-window/
  necessary-set-run relocations one per commit, the descriptor as a declared
  input), the include-graph + link-symbol check, the shared fact renderers,
  and `--emit-facts` with its spec page and checks (S296-S300). Zero movers
  on every gated commit (s1_identity.py over byte/utf8 x six deny configs).
  Read §4 for the S297 signature trap. Heavy validation OWED in a detached
  chain, logs in §5.

- `q4amend_report.md` — D126 Q4 (2026-09-27, lane q4amend, opus, design
  only): `docs/design/findings/design.md` §6.1-§6.3 amended so the prior's
  NONE answer is spelled ONCE PER QUESTION KIND (PICK / COMPARE / MASS)
  inside its primitive, never at a reader; §6.3 re-cited against main and
  PATFACTS rev 2's B1 (readers moved beside the primitives, `reqbyte.c`
  deleted, S266/S288/S294 re-anchors named). The report lists each NONE rule
  as spelled, six open items and the stale spots left unfixed outside §6.
- **findb1_report.md** — lane `findb1` (opus, 2026-09-27): [FINDINGS] B1 =
  [PATFACTS] step 3.1, abi 39 -> 40. The byte-rate accessor and four rate
  primitives (NONE spelled once per kind), the rate readers moved into
  `src/core/findings.c` (`reqbyte.c` deleted), `src/findings/default.rxt`
  with its committed embed + build-tool pre-parse (per-compile parse measured
  ~20% of a minimal compile), `<P>_FINDINGS` + `rx_info.findings`,
  `tests/findings/run_findings_tests.sh`, S301. Per-commit A/B results, the
  two mover manifests (the byte one holds one quoted-size bench row — a
  ruling owed), the abi and byte-count readers, deviations (committed `.inc`,
  owner column, stamp position) and the open list.
- **pf32_report.md** — lane `pf32` (opus, 2026-09-27): [PATFACTS] step 3.2,
  E1 kinds + nullable, no abi event. `src/facts/kinds.c`/`widths.c`, the
  eager E1 seal, the E1 invariance cross-check at the E2 seal with
  `run_facts_checks.sh` [facts-e1] and S302/S303, the readers moved to the
  accessors and the two `EngineFit` copies deleted, five re-anchored rows.
  Per-commit A/B (zero movers), the validation verdicts, the no-`CALL`-bit
  deviation, and S303's second detector (K50's machine self-check).
- **pf34_report.md** — lane `pf34` (opus, 2026-09-27): [PATFACTS] step 3.4,
  E3 the k-set walk + pin, no abi event (FLAGGED as a possible mover). §1 is
  the pre-lane grep of every `run_pinned`/`run_o` reader and its kind gate;
  then `src/facts/kset.c` (`kset_walk`, `run_pin`), the per-branch E3 seal
  and its two decline tokens, the selection's own rates, `us_run_pin`,
  `run_facts_checks.sh` [facts-e3] with S306/S307, four re-anchored rows,
  the per-commit A/B gates, the census re-run and the widened-domain count.
- **pf35_report.md** — lane `pf35` (opus, 2026-09-27): [PATFACTS] step 3.5,
  node nullable (R4), no abi event. §1 is the grep census of every
  node-nullability spelling (two definitions: `vm_nullable` and the E1 fact's
  `pcrec_minw(root) == 0`). §2 is the pre-edit finding that stopped the step:
  the two DISAGREE on `A_CALL` (greatest vs least fixpoint; emitter-time vs
  seal-time), K69. What landed is c1 only: `vm_nullable` exported as
  `src/opt/mrl.c`'s `pcrec_nullable`, under the zero-mover gate. The E1
  migration waits on K69's ruling.
- **k69fix_report.md** — lane `k69fix` (opus, 2026-09-27): K69 fixed by
  disposition (a), [PATFACTS] step 3.5 closed, abi 41 -> 42. A call's
  nullability is `minw != 0`, published by `callgraph.c` before the E1 seal
  (the least fixpoint), and E1 composes `pcrec_nullable(root)`. §2 the mover
  census (zero on main's corpus and the bench; the new k69.rxt's six
  quantified left-recursive calls) and the correction to the predicted list
  (pf35's M2 movers were a swap-build artifact); §3 the libpcre2 10.46
  transcript; §4 S318/S319; §5 the abi readers; STATE AT HANDOFF the chain.
- **s2a_report.md** — lane `s2a` (opus, 2026-09-27): [OPT-LITSCAN] S2a, the
  VM's exact literal run as ONE P4 compare, abi 40 -> 41. `pcrec_lit_run`
  (the one node-grain fact, three readers), the island's single-child chains
  as P4 compares at their depth, P4 made extern, the D51/D49 budget sentence,
  `-fno-lit-run` + `<PREFIX>_VM_LIT_RUNS` (added pending a ruling; recursion
  identity (A)'s third region-moving excuse), S304/S305 DETECTED, movers =
  exactly the 1,081 run-compare artifacts + one acceptance mover, the bench
  predictions, and the detached chain's STATE AT HANDOFF. Its TRIAGE section
  (lane s2afix, 2026-09-27) records the chain's reds: all were instrument
  defects or a stale witness. Among them, gcc's inlined `memcmp` is invisible
  to ASan, and a necessary run is shielded from its own edge. It also adds
  §7.1 (factoring × lit-run 2×2) and §7.2 (the L-sweep).
- `o64read_report.md` — lane o64read (2026-09-28): the [B108]/O-64 reading of `[OPT-LITSCAN]` S2a at `a32bc86e` (deliverables in `docs/dev/optloop/b108_reading.md`, the exec summary, and memcmp study §12).
- **findb2_report.md** — lane `findb2` (opus, 2026-09-27): [FINDINGS] B2,
  resolution + CLI + library, NO abi event (0 of 12,876 corpus
  artifact-configs move against the branch point). `src/parse/rxt_find.c`
  (S1/S2/S3, include_next, the default terminal by identity),
  `--analysis` (fill-only), the `-I` lift, `--list-analyses`/
  `--list-analysis NAME|FILE`, the `pcrec_options` fields,
  `tests/findings` sec. 6-sec. 11 (fixtures #1-#22, REACH, witnesses, K65
  give-up identity under bundles, the sampled slice with GIVEUP1=0, table
  contract), the FINDINGS axis, S308-S317 (all detected locally). Read §3
  for F-9: its per-attempt witness population is empty, so S314 is
  detected through the per-compile half.
- **findb5_report.md** — lane `findb5` (opus, 2026-09-28): [FINDINGS] B5's
  BUILD half, NO abi event (0 changed of 1,316 bench artifact-configs
  against the branch point; corpus in the owed chain). `cpfreq` (schema
  row, `U+HHHH` keys, `PCREC_MAX_FIND_CPFREQ_ROWS`), `encode-utf8`/
  `encode-latin1` beside the derivation vocabulary in `findings.c` (the one
  path the accessor and the listing read), `pcrec_utf8_encode` hoisted into
  `src/enc/`, the shipped `log`/`weblog` bundles generated from
  `third_party/`, `gen-tables` -> `gen-findings`, `tests/findings` sec. 12,
  twelve rxtsource refusals, S325-S328, the R35 census (both bundles'
  movers non-empty; `iso-ts` reproduces). Read §6: the shipped corpora are
  ASCII-only, so under `-e utf8` every non-ASCII byte ties at the floor and
  the run reader's leftmost tie re-creates O-60's lead-byte pick; the
  default path's utf8 lottery is NOT fixed by B5.
- **findb6_report.md** — lane `findb6` (sonnet, 2026-09-28): [FINDINGS] B6,
  the analyzer in C. `analyze/` -> `build/pcrec-analyze` (own CLAUDE.md), a
  separate zero-dependency binary ported 1:1 from `scripts/pcrec_analyze.py`
  (B3), four commits (build; repoint the acceptance suite + prove agreement
  with `run_analyzer_agree.py`, 47/47 PASS, while the prototype still
  existed; switch both `third_party/*/generate.py` AND two internal
  `run_findings_tests.sh` call sites found by grepping the tree rather than
  assumed; delete the prototype and convert the agreement check into
  `run_analyzer_pinned.py`, design.md §11.8's own suggested pinned-output
  shape, 11/11 PASS). Read it for the FINDING against §13's own B6
  acceptance line: `make gen-tables` is NOT byte-identical before/after the
  switch, because the generators' committed HEADER text names the
  analyzer's path by string, and the port itself changes that string --
  confirmed comment-only (the parsed table and every digest are untouched)
  and idempotent after the one corrective regeneration. Also worth reading
  for the port's own four findings (the canonical-kind-order rendering
  rule holding regardless of `--scan`'s typed order; `--merge`'s
  order-independence, which simplified the port; a dead branch in the
  bundle-text parser mirrored deliberately rather than "fixed"; the full
  Unicode well-formed-UTF-8 table, not a naive continuation-byte check,
  verified against CPython on 800 seeded-random invocations) and the
  coordination note for lane findb4 (bigram is already a full `analyze/`
  CLI/bundle-text citizen; only the BUNDLE-scope schema row is B4's).
- `ucpu1_report.md` — [UCP] U0 + U1 (2026-09-28, lane ucpu1): module `ucp`
  (`(*UCP)`, `--ucp`, `flags u`, `(*UTF)`/`(*UTF8)`, O-71's implied modules),
  the definitions table's first wiring (DEFK_SET), the T2 fold table, the
  byte tier, the wide-set/UCP-`\b` refusals, the oracle-store UCP config, the
  identity-gate numbers and the sabotage rows S333–S336.
  `ucpu1_evidence/` holds the corpus generator (`gen_ucp.py`,
  `gen_corpus.py`), the two remote 10.46 probes (`remote_verify.py`,
  `remote_latin1.py`) and the 10.46 re-verification transcript.
- `ucpu2_report.md` — [UCP] U2 (2026-09-29, lane ucpu2, opus): the CONTEXT
  NODE (`A_CTX`, `\b`/`\B` retired into it), T3's first-match recognizer
  (`src/parse/ctxnode.c`, `-fno-ctx-node`), UCP `\b` under `-e byte`, and the
  per-machine context-set TABLE with atoms replacing the fixed UPC if-chain
  (r1 GEN-1), abi 45 -> 46. The identity gate (every differing artifact
  reverts byte for byte under `-fno-ctx-node`, or is a UCP `\b` row), the
  mover census (159 = the design's 158 + one the LANGUAGE predicate found),
  10.46 agreement, S337–S343, eleven re-aimed anchors, and two fixes the
  corpora forced (a dead reverse `s0` with live seeds; a shared context set
  losing its second reader). `ucpu2_evidence/` holds the generators, the
  10.46 transcripts, the mover census and the identity sweep.
- `triu2_report.md` — TRIAGE of ucpu2's full `make test` red (2026-09-29,
  lane triu2, sonnet): two re-pins by mechanism (CHECK 2b's allowlist gains
  `src/parse/ctxnode.c`; `run_search_pinned.sh` §9's force-axis floor
  20 -> 12, A/B-ed 23 -> 14), the anchored match-here entry's
  `is_accepting[-1]` read on a dead seed (§4, a REAL regression), and the
  two premul-table check gaps (§5). Landed with lane ucpu3.
- `tri220_report.md` — TRIAGE of S220's UNEXPECTED in ucpu2's mech chain
  (2026-09-29, lane tri220, sonnet): the row's UNDETECTED expectation was
  stale (a one-character lookahead's machine needs no seed, so P2's
  start-state check becomes its sole guard); flipped to DETECTED. The exact
  witness is OWED to a build-capable follow-up.
- `ucpu3_report.md` — [UCP] U2 LANDING (2026-09-29, lane ucpu3, opus): the
  triu2/tri220 merges; the anchored entry entered at the dead state now
  returns -1 at entry (`DfaDir.dead_entry`, gated by `dfa_entry_can_be_dead`,
  whose seed half is `dfa_premul`'s old seed clause factored out), a logic-
  only change on 54 lookbehind artifacts, no abi event;
  `tests/anchored/run_anchored_dead_entry.sh` (reach / answer / ASan arms,
  red on the unfixed compiler); `run_anchored_diff.sh`'s per-kind failure
  tags; and `run_premul_table.sh` rewritten over the SET of machines with
  the seed clause read off the emitted cells (68 false reports -> 0, two
  sabotages fire). §2.5 is the ASan sweep that bounds the hazard to the
  anchored entry.
- `adm131_report.md` — D131's docs (2026-09-29, lane adm131, docs only):
  clsfit's λ diff hand-applied to `opt_dial_design.md` §4 / `tuning.md`
  (did not `git apply --check` cleanly — the file had drifted); the
  `[CLS-TREE]`/`[OPT-CLSPACK]`/`[SEL-COST]`/`[LIST-TABLES]` plan.md rows
  each appended with their D131 disposition; `[FINDINGS-BENCH-TIERS]`
  closed and archived to plan_completed.md; new row `[FIND-DOMAIN-CHECK]`
  filed; the B115 executive summary plus a second-section CLS-TREE S0
  addendum. Three judgment calls flagged for Frank (OPT-CLSPACK's STATE
  tag, closing FINDINGS-BENCH-TIERS outright, the addendum's placement).
- `clsid_report.md` — [CLS-TREE] S3's byte-identity instrument (2026-09-29,
  lane clsid, sonnet): `scripts/cls_identity.py`, the (encoding, features)
  triple sweep utf8k53_report.md §3.2 described and never committed; REACH
  read from the VM listing counterfactual (no compiler stamp exists), two
  positive controls, baseline main-vs-main 15,771/15,771 identical, REACH
  1,421, 856 s at 2 workers.
- `clss1_report.md` — [CLS-TREE] S1 (2026-09-29, lane clss1, opus): the
  class-matcher kit in `src/gen/clskit.{c,h}`, with no emitter calling it,
  no abi event and nothing caller-visible. It carries:
  - the seven leaf forms and the size-only sectioning DP `K`, integer Q16
    and cross-checked against the study;
  - the whole-set `P3`/`P2`/`B1`;
  - the byte atom table;
  - D131's `--tune` class-form selection as ONE first-match table of rows
    as data.
  `tests/clskit/` (`make test-clskit`, in `TEST_SECTIONS`) checks every
  emitted form on every code point over the 312 uprops sets, the K53
  twelve, the 41 byte classes and the proptest compositions. It also runs
  a census and the study cross-check. The sabotage rows are S360-S363 on
  the new `clskit` mech arm, all DETECTED. **Read §3 first: a STOPPED design
  point.** The table's byte predicates can only read the DP's MODEL bytes,
  which run ~13% under the measured object for `K`. So D131's `0` row takes
  `P3` on 2 of the K53 twelve where the ruled evidence says 12; a ruling
  is owed.
- `clss1b_report.md` — [CLS-TREE] S1 follow-up (2026-09-29, lane clss1b,
  sonnet): closes clss1's §3 STOPPED point and applies three more manager
  rulings, all in the same worktree/branch. **D131 addendum 1**:
  `PLACE.kit_disp_bytes` (578 B, a CONSTANT fit — `measured - model` over
  the K53 twelve at λ=4, sweep_k53.tsv; a per-section linear term was
  tried and explains only R²=0.06, rejected), read by the SELECTION's
  `kit_sel_bytes()` alone (never by the DP's own sectioning bytes or by a
  chosen `CLSF_KIT` row's reported bytes). Reproduces clsfit's ruled picks
  on the K53 twelve EXACTLY — 12/12 K at `−2`, 12/12 P3 at `0`, 12/12 P2
  at `+2` — where the unadjusted model read P3 on only 2/12 at `0`. **The
  `studies/` dependency is retired**: `tests/clskit/ref/` freezes the
  EIGHT Python modules the suite actually needs (crosscheck.py's own
  "six" undercounted two transitive `import`s inside `bench_bytes.py`/
  `proptest.py`, found by trying to import the six alone), each with a
  provenance header, verified byte-identical to the live study's output
  before the switch. **The atom table leaves the per-class `ROWS`**: D131
  item 6's atom table is an artifact-level choice (a per-set table has no
  input for an artifact-wide byte-class-site count) — the row, its
  predicate tag, `CLSD_ATOM` and `ClsSelectIn`'s now-dead atom fields are
  gone; the atom FORM, emitter and differential (which exercised it
  directly, never through `ROWS`) are untouched. `make strict` clean,
  `test-clskit` 5/5 (20,685 selections, 0 disagreements — 591×5×7 after
  the row removal), `limits_check` 35/0, `test-codegen` 11/12 (the sole
  red is the standing darwin `nm` probe), S360-S364 all DETECTED (S363
  re-anchored in-lane after `make test-codegen`'s own SABANCHOR check
  caught the drift this lane's own edit caused; S364 is the new row, the
  S363 shape one predicate over).

- `clstri_report.md` — triage of [CLS-TREE] S1's two Linux reds (2026-09-29,
  lane clstri, sonnet): test-clskit's gcc-15 GENCPU timeout fixed by packing
  atomic groups into compile units by EMITTED BYTES (591/591 on the Mac), and
  test-rxtsource C3's pin move diagnosed as stale pins (census +318 since
  2026-09-25, identical on both boxes for the box-independent classes), not
  box-dependent and not S1's; re-pinned to the Linux py3.14 numbers.
- `k7273_report.md` — K72 FIXED + K73 HELD (2026-09-29, lane k7273, sonnet):
  `\h \H \v \V` under `-e utf8` become PCRE2_UTF's lists via `DEF_ENCODING_UTF8`'s
  first producer (`tests/utf8/hv_space.rxt`, 420 oracle-read cells on 10.46,
  spec hunk in `cli.md`, rxtsource re-pinned). K73 measured, not fixed: the
  oracle advances any start on a continuation byte to the next non-continuation
  byte; pcrec's guard exempts 0; the fix is an abi event and a startpos-rounding
  contract choice, options in the report. Evidence in `k7273_evidence/`.
- `k73utf_report.md`, `k73utf_evidence/` — K73 FIXED, ruling (a), plus the
  [UTF-VALID] design note (2026-09-29, lane k73utf, opus). One emitter
  primitive, `pcrec_emit_start_zero`, carries the offset-0 start rule with
  three actions (SEEK / SKIP / NOMATCH). It seeks the VM's
  `attempt_position` rather than `search_from` so that `\G` stays false.
  The unwrapped DFA `_match`'s missing K50 guard was found and fixed, and
  `run_startbnd_diff.sh` now sweeps `_match`. The change is abi 46 -> 47.
  The mover census: 0 byte movers, 1,361 utf8, 386 utf8-vm, 0 unpredicted.
  The 10.46 transcripts, probes and census script are in the evidence dir.
  Findings F1-F5 cover a pre-existing end-of-subject divergence, the
  find-all loop meeting K50 at a stray continuation byte, the
  pattern-esc-first head census, the always-emitted K50 guard comment, and
  pre-existing encoding-check reds. Part 2 is
  `../../design/utf_valid_design.md`.
- `u2land_report.md` (2026-11-21, lane u2land, sonnet) — the kit's R-47 U2+U2b merged onto main and re-pinned abi 111 -> 110; the 2026-09-29 [UCP] U2 landing report of the same name is kept verbatim inside it (entry below).
- `u2land_report.md` — [UCP] U2 landed onto current main (2026-09-29, lane
  u2land, sonnet): the four-conflict merge, C3 pins combined by mechanism
  (U2's +230 on clstri's two-tier pins), Mac section verdicts, and the Linux
  full run owed with its log path.
- `k67_report.md` — K67 FIXED (2026-09-29, lane k67, opus): [OPT-CLOSURE-CTX]
  + [OPT-RETRY-REUSE]. The ctx!=0 closure memo's 466 ns/visit was a CLUSTERED
  HASH (`(k * FNV) >> 20` cannot carry the state into a small table's slot
  bits), fixed by `hash_slot` in `src/ir/dfa.c`; a loop on no epsilon cycle
  opens no context (`eps_cyclic`, exact); and `src/opt/dfamemo.c` memoizes
  build+minimize across the driver's retry attempts, keyed by content. K67
  78.4 s -> 0.37 s CPU, byte-identical (cls_identity 15,843/15,843,
  emit_sweep 0 movers); census over 15,843 triples 584 s -> 147 s
  (`scripts/compile_time_census.py`, new). Guard: tests/resource §1c.
- `s3build_report.md` — [CLS-TREE] S3 (2026-09-29, lane s3build, opus): the
  `A_WCLASS` node, every reader walking its byte child, byte-identical over the
  `scripts/cls_identity.py` triple sweep. Read §2: the inventory's rows 5/6
  (`vm_det_seq`/`vm_cap_offsets`) are reached by the cursor rung and walk the
  child (a loud arm would have refused `(é)+`), and the union aliasing means
  the kind guard, not the distinct member, is what makes a set-reading
  mistake loud.
- `clspack_report.md`, `clspack_census.py`, `clspack_census.tsv`,
  `clspack_size.tsv` — [OPT-CLSPACK] BUILT (2026-09-30, lane clspack, opus):
  D131 item 6's shared atom table as an ARTIFACT-level first-match table in
  `src/gen/clskit.c` (`TAB_ROWS`: `atom` at >= 11 table-read byte classes and
  <= 64 atoms, else `site`), the VM re-spelling its finished program's table
  reads, `-fno-cls-pack` (bit 38), `<PREFIX>_VM_CLS_ATOMS`, abi 47 -> 48.
  Read §0: the shipped corpus has no artifact the row fires on (witnesses in
  `tests/base/clspack_atoms.rxt`), and the first build let the shorter atom
  spelling move the VM's entry rung (fixed by choosing the rung first). The
  census script is the movers-by-ID instrument (6 = 6 predicted); the two TSVs
  are its output and the size table.
- `k75m_report.md` — K75's measurement (2026-09-30, lane k75m, sonnet,
  measurement only): what libpcre2 10.48 does for an EXPLICIT startpos on a
  true mid-character position (A), a stray continuation byte (B) and a
  truncated sequence's continuation (T), with and without
  `MATCH_INVALID_UTF`, anchored and not. Headline: PCRE2 draws no A/B line
  (typed error without the flag, advance with it, for all three); K75 is the
  find-all loop's, and `p = next_pos(s, n, end - 1)` repairs five patterns'
  19,608-subject divergences with no engine or abi change. Memo
  `docs/dev/k75_measurement.md`; evidence in `k75m_evidence/` (own CLAUDE.md).
- `land4_report.md` — [CLS-TREE] S4 + [OPT-CLSPACK] LANDED onto main's tip (2026-09-30, lane land4, sonnet): ONE abi event 47 -> 48 (the readers found by grep, K73's 47 entry kept), spec §2.35 -> §2.34, `-fno-cls-kit` also denies the atom row (manager ruling (a); `[deny-kit]`, S406, S401 re-anchored), every pin combined by mechanism, recursion-identity (A) ctx-node bucket combined with the atom axis. `cls_identity.py --ref main` explained (normalized run 514 movers / 67 refuse->ok; under `-fno-cls-kit` 21 movers, 0 asymmetric). Linux full `make test` OWED.
- `reseed_report.md` — [OPT-HYB-RESEED] (2026-09-29, lane reseed, opus): the
  VM hybrid's retry, re-seeding from the prefilter or stepping, chosen per
  CALL by ONE first-match table (`pcrec_reseed_rows`: exact /
  adaptive-dense / adaptive / fixed), with `-fno-hyb-reseed` (bit 37),
  `<PREFIX>_VM_RESEED` and abi 46 → 47 (49 at the land5 landing, after
  the S4/CLSPACK 48). Read §1 for the five deviations from
  the brief. The sharpest is that N is not one number: the step cost varies
  ~5× with the program's frame discipline, so the calibration is one row per
  class. The report also carries the D77 census (439/455 clamp-free
  over-approximating hybrids), the identity sweep (6,756 rows, 0
  violations), the per-startpos answer differential, S370/S371, the Mac
  scratch table and a DRAFT bench ask (not sent). Design:
  `docs/design/hyb_reseed.md`. **§10 is fix lane `reseedfix`'s record
  (2026-09-30, after the r1 panel) and supersedes the earlier sections
  where they disagree**: a fifth row `clamped`, a smaller adaptive text,
  the timing re-run with its noise floor (×0.62 XCALL trigger cell), and
  §4's six DIFFs traced to the differential's own driver.
- `land5_report.md` — [OPT-HYB-RESEED] LANDED on land4 (S4 + CLSPACK), abi 48 -> 49
  (2026-09-30, lane land5, sonnet): the reseedfix merge, spec §2.33 -> §2.35, bit
  37, registry axes pin 155, the cpset manifest's three hybrid rows, the land4
  re-merge, and the validation numbers (recursion-identity 16/0, idsweep 0
  violations / 895 adaptive movers, answer_diff 0 DIFF over 2.36M cells, S370-S372
  DETECTED); `-fno-hyb-reseed` axes and the Linux full `make test` are owed with log
  paths.
- `citri_report.md` — TRIAGE of CI's `test-clskit` red at main `58a2a417` (2026-09-30, lane citri, sonnet): 23 of 51 checker units exceeded D45's 10 s compile CPU on CI's gcc-13.3 (~10x the Mac's gcc-16 CPU to compile the same text, while the units RUN only ~1.7-2x slower — a compiler-version effect, not load, not a regression; inferred from the CI artifact joined against local per-unit times, gcc-13 itself not run). Fixed in `tests/clskit/` only: variants (not whole groups) packed into 250 KB units, the composition-law bundle the only indivisible part, sets counted by `idx=` and variants by sum, per-unit compile-CPU headroom printed every run. `make test-clskit` 5/0 locally; CI verification owed.
- `k75fix_report.md` — K75 FIXED (2026-09-30, lane k75fix, sonnet): D132 item 1 / ruling M1. The spec find-all loop resumes after a non-empty match at `<prefix>_next_pos(s, n, end - 1)`; protocol/contract only (no `src/` change, no abi event). Spec hunks (match_api.md §3.1, rxt_format.md `mc`), every find-all driver, six libpcre2-verified `mc` witnesses, S407/S408, and the drafted bench I-note (not sent).
- `clss2_report.md`, `clss2_tune_sweep.py`, `clss2_tune_sweep.tsv` — [CLS-TREE] S2 BUILT (2026-09-30, lane clss2, opus), the row's last step, as D131 item 5 re-scoped it: the VM's byte-class test chosen by `clskit.c`'s `ROWS` (four byte rows; `vm_cls_shape` retired), the kit's byte forms at `--tune=-2`/`-1` only, then the scan edge's axis-I `kit` body as a SEPARATE abi event (50 -> 51 -> 52 -> 53 on the lane). The fold's default and `-fno-cls-fold`'s retirement are HELD pending Frank (report §7). The sweep script is the mover census at the size-leaning positions `scripts/cls_identity.py` (default position only) cannot see; the TSV is its non-`same` rows. **Review fixes (lane clss2fix, 2026-09-30, D139, review r3; abi 52->53)** appended as its own section: the scan edge reads the class-form table through the shared emitters, byte-kit only where smaller, the D138 Q1 default held as one VM-only row, registry pin V-1, the widened PART 4/5 and §3e/§3f checks, mech S433-S436; its validation chain log is named there.
- `parkmeas_report.md` — D137 (2026-09-30, lane parkmeas, sonnet, docs only): the parked rows' measurement and bench needs, one per row (A1-A8), each with a ready-to-send lane brief (opt3s3, opt5pk, attemptcensus, islcensus, pfx0, tt4mattrib) or bench I-note draft; 12 bench-only questions for relay (A9); and the [OPTLOOP] candidate re-homing (part B). Finding: ENG-ABS's witness gate was already met (cycle-1 M5, x3.51 upper bound).
- `pfx0_report.md` — [PFX-1] STEP 0 census (2026-09-30, lane pfx0, sonnet, measurement only): every prefixed identifier in four artifact kinds and a 825-artifact sweep classified EXPORTED/SPEC-CITED/INTERNAL (83% internal), the 86-file/501-hit reader list (harness: zero), the emitted-bytes saving (0.5-1.0% at `-p rx`, 8-30% at long prefixes, objects unchanged), the finding that prefix length moves the VM entry-shape rung, and the confirmed missing abi-versioned block guard. Verdict: W1.3.1's four sites already read only exported names (unblocked); PFX-1 STEP 1 is a wide sweep needing its own design.
- `pfknow_report.md` — [PF-KNOW] (2026-09-30, lane pfknow, fable, research only, D140): what a successful prefilter proves to the VM (the leading/trailing fixed-width choice-free segment, exactly; the whole-program case is the one-pass survey's subset), measured static (3,347 artifacts) + dynamic (gcov) + hand twins (x1.00 sparse, x1.13 whole-VM dense); DFA/VM class-table sharing refuted on benefit (3.4 KB corpus-wide). Note: docs/design/pf_know.md; study: studies/pf_know/.
- `uvbuild_report.md` — [UTF-VALID] BUILT (2026-09-30, lane uvbuild, opus): `-futf-check` (the `whole` contract, PCRE2_UTF's), `PCREC_ERR_UTF` (-9), `<prefix>_valid_upto` in every artifact (one validator; `var_valid` re-spelled on it), the parse-time LB fact, and D133's `-fstartpos-guard=align`; ONE abi event 49 -> 50 with its reader list; the new `tests/utfcheck/` suite against a committed libpcre2 10.46 transcript plus python as a second oracle; `make test-axes`' `-futf-check` arm; mech S409-S414. Two findings: PCRE2_UTF clips backwards reads at `f` (the design's §1.4 mechanism was wrong; a pinned 4-cell divergence class), and a pre-existing DFA dead-group `caps` write on a no-match. A Linux full `make test` is owed.
- `pfdrop_report.md` — D135 BUILT (2026-09-30, lane pfdrop): the size-cap ladder as one first-match table (`fit_rungs[]`), a last rung dropping the VM hybrid's prefilter (`(\p{Xwd})` -e utf8 now compiles; `RX_VM_PREFILTER_WHY`), and `--fast-or-fail` denying every degrading rung via one predicate. Rung-cost measurements (Mac, directional), degrading classification, spelling proposal and five questions for the manager, S420-S423, validation chain owed.
- `k7980_report.md` — K79 + K80 FIXED (2026-09-30, lane k7980, opus), one abi event 53 -> 54 (D143): the emitters see a two-byte prefix placeholder and `pcrec_sb_render_prefix` writes the caller's `-p` onto the finished text, so no size-predicated selection reads the prefix (`-p rx` byte-identical; `tests/codegen/run_prefix_invariance.sh` 9/0, 0/9 on the pre-fix compiler; S437); the shared ABI block's guard carries the abi as its value with a mixed-abi `#error` (K80-a/b/c, S438). Light targets only; the full suite and mech are owed.
- `k7980tri_report.md` — triage of lane/k7980's red post-merge Mac `make test` (2026-10-03, opus): one real regression, k7980's own (the `--emit-ir` `caps` row escaped the K79 prefix placeholder into `\x01Q_NCAPS`; fixed a111a150, reads `cx->user_prefix`); every other red (vm_oracle, possdiff, PC-4, 21 corpus cells) was wall-timeout stalls at 32 kB RSS, green on targeted re-run. Full run owed at scratch/full2.
- `artmgr_report.md` — [ART-MGR] (2026-09-30, lane artmgr, design only): the artifact-manager direction document (docs/design/artifact_manager.md) — static catalog over [V-E]'s rx_info entry pointers, a separate hosted loader library, compile-on-demand + cache, pcrecgrep, finders; hazards (K80/K79, RTLD scope, cache-dir security, freestanding), stages S1-S7 with D77 triggers, nine open questions; plan row [ART-MGR] in Beyond M7.
- `k78_report.md` — K78 FIXED (2026-09-30, lane k78, opus), abi 54 -> 55: a DFA artifact's dead-group PCREC_UNSET fill moves from the `<prefix>_search` entry to each success path (`emit_dead_group_fill`), so a no-match leaves caps untouched; VM, hybrid, `_match_caps` and `_in` entries checked clean. New check `tests/codegen/run_nomatch_caps.sh` (7/0; 4 of 7 red on the pre-fix compiler), sabotage S439, mech arm `nomatchcaps`. Light targets only; the full suite, mech and recursion identity are owed.
- `rel02_report.md` — [REL-0.2] (2026-10-03, lane rel02, sonnet): `PCREC_VERSION` 0.1.0-beta -> 0.2.0-beta (not an abi event; same-length string), CHANGELOG cut into a dated 0.2.0-beta section from `git log v0.1.0-beta..HEAD`, every doc naming the current version updated, readers found by grep. Untagged, unpushed; full `make test` owed.
- `selcostdes_report.md` — [SEL-COST] step 1 + [SEL-SIZE] design (2026-10-03, lane selcostdes, opus, design only): docs/design/sel_cost.md. No bucket clears D119's bar as a compile-time selection term, because the material losses flip sign by subject or regime. [SEL-SIZE] is refuted: 170 warned auto-DFA artifacts, mostly altwide DFA wins, and the witness loss is the same at 67 KB as at 477 KB; it is [OPT-VEDGE]'s `\z` scan-edge gap. The note carries the admission rule and the design of record for when that rule fires. Compile-only census plus Mac scratch timings in docs/design/sel_cost/.
- `xcalldes_report.md` — [OPT-HYB-RESEED-XCALL] design (2026-10-03, lane xcalldes, opus, design only): O-81's slow cells pay the emitted retry's SHAPE, not per-call re-learning, so XCALL reaches 1 of 14. It proposes [OPT-HYB-RESEED-FORM] (A1 `anchored` row, 48 artifacts; A2 call-free step loop chosen by an x86 bake-off) and holds the hint (B2 `_search_ex`). docs/design/xcall.md; probes studies/hyb_reseed_cal/shape/.
- `s4des_report.md` — [OPT-LITSCAN] S4 DESIGN (2026-10-03, lane s4des, opus, design only): docs/design/litscan_s4.md — one run-compare emitter (four rows, `memcmp` kept as the exact fallback), P2's cube into src/core, the VM masked run, and S4(a) the caseless necessary run kept out of dfa_pfs[]; three commits / abi events / bits 42-44; alpha cells with a base/deny noise floor; eleven questions. Probes: spelling decides branchiness, literal-constant words fold, word loads are ASan-visible, a scratch probe contradicts the exact arm's 5.6-7.6%.
- `s4rev_report.md` — [OPT-LITSCAN] S4 C3 r1 REVISION (2026-10-03, lane s4rev, opus, design only): litscan_s4.md §2.3 rewritten against the light panel (S1-S4, C1-C7; §R1). The changes: one triple and one ranking over (T,K) positions (a byte or a two-member cube), the cube hull, the pick by the existing readers, one floor `PCREC_MIN_REQ_RUN_BITS`, and `done[]`/`req_pick` made exact-only. Compile-only census (docs/dev/optloop/s4/c3census/): exact-only artifacts are byte-identical (0/603), 18 new exact-run movers, 10 pins lost, 2 `run-pinned` selections moved. Shape changed beyond the fixes, so a second light round is recommended.
- `s4rev2_report.md` — [OPT-LITSCAN] S4 C3 r2 REVISION (2026-10-03, lane s4rev2, opus, design only): litscan_s4.md against round 2's nine findings (§R2). Pair arm: every search inside the guarded loop, dispatch re-keyed (pair arm first), `T & ~K == 0` stated and checked; PICK takes cube candidates (NONE inside); "byte-identical" reworded as facts; the pin keeps its exact stretch. Census re-run: 603/603 exact-run facts identical incl. window/req_byte/pin, 41 movers, both `run-pinned` witnesses keep their row (0 selections move), 1 G1 verdict moves. Shape unchanged.
- `gaprep_report.md` — [OPT-GAPREPORT] FIRST INSTANCE (2026-10-03, lane gaprep, analysis only): docs/dev/optloop/gapreport_2026-10-03.md on the seven fc719ca4 report groups. Of 603 like-for-like cells, auto leads pcre2-jit on 501, ties 15, trails 87. The cause groups, with a D119 scalar-evidence column, are START-SET (FIRSTSET+VMSEED, one question), CTX, NULLABLE-ANCH (NEW), U8-PICK (NEW, a suspected utf8 offset-0 loss) and CI (round 1). SIMD and FUNDAMENTAL dispositions are recorded. Also a ≤4 slate and seven bench questions.
- `rsform_report.md` — [OPT-HYB-RESEED-FORM] round 1 (2026-10-03, lane rsform, opus): A1 BUILT, the undeniable `anchored` row in `pcrec_reseed_rows` (the shared start_anchor fact; an anchored hybrid's C equals its `-fno-hyb-reseed` C byte for byte), abi 55 -> 56, codegen check (5), S441, FILEPIN re-pinned, `docs/dev/reseed/anchored_sweep.py` (identity + mover census). A2 NOT built by ruling: its x86 gcc+clang form bake-off kit is `studies/hyb_reseed_cal/bakeoff/` (prep on the Mac, scp, one command). Plan rows filed: FORM (started), POLICY (not-started); both XCALL entries HELD.
- `vedge_report.md` — [OPT-VEDGE] the view-tolerant scan edge (2026-10-03, lane vedge, opus), abi 55 -> 56 on its branch (landed as 56 -> 57 on lane/r1land), `-fno-view-edge` (bit 42): scanedge.c precondition (3) admits END-view-only members on exit-at-`n` machines (`end_is_exit`), and precondition (6) trims a view-target head instead of refusing the chain (the reverse half of `(?:[a-z]{0,n})\z`). `cls-upto-N\z` x3.1-x4.4 on the Mac scratch tier, a ~2x VM residual (the reverse pass itself), 1 of 143 bench size warns retired; the size half's second mechanism, [OPT-ENDTERM], is prototyped and filed, not built. Also short-call regressions (+0.7-4 ns, the edge's known fixed entry term), S440, view_edge.rxt, census section (6). The corpus run and the deny-axis sweep are owed.
- `s4build_report.md` — [OPT-LITSCAN] S4 C0+C1 BUILT (2026-10-03, lane s4build, opus): C0 moves the byte cube into src/core (`pcrec_cube_of`/`pcrec_cls_cube`) with zero emitted-byte movers; C1 is one run-compare emitter (`src/gen/runcmp.c`, rows `overlap`/`memcmp`) that P4's callers now call, with `-fno-run-overlap` (bit 42), `<PREFIX>_RUN_WORDS` and abi 55 -> 56 (landed on lane/r1land as bit 43, abi 57 -> 58, S442-S445). The report carries the mover census against the design's prediction, the deny-restores-abi-55 arm, S440-S443, the Linux alpha script (`docs/dev/optloop/s4/alpha_c1.sh`), C2 HELD with its witness requirement, C3 not built, and the owed long runs.
- `r1land_report.md` — [OPTLOOP] round-1 LANDING STACK (2026-10-03, lane r1land, opus): lane/rsform, lane/vedge, lane/s4build merged onto lane/r1land in that order, each its own --no-ff merge plus a renumbering commit: rsform abi 56 (S441); vedge abi 57, bit 42, S440; s4build abi 58, bit 43, tuning §2.38, S442-S445; registry axis pin 171 -> 177; registry.md 115 rows / 40 axes; FILEPIN re-pinned to the stack; rxtsource census re-pinned for vedge's view_edge.rxt. test-registry + test-rxtsource green on the Mac, test-codegen in the report; full make test, test-axes, mech rows and the Linux alpha kits owed.
- `r1tri_report.md` — triage of lane/r1land d832fc2a's three Linux reds (2026-10-03, lane r1tri, opus): all three are STALE PINS, with no regression and no stall. The fixes: test-lookaround's §6.3 population re-pinned for [OPT-VEDGE]'s view_edge.rxt (DELTA 3, +17/+2,703); test-resource's K59-PREMUL rung 762551 -> 762574 for S4 C1's `RX_RUN_WORDS` stamp, diffed at the same basename; and wclass [W1] accepting C1's overlap-word spelling (c3build's hunk). All three sections are green on the Mac.
- `c3build_report.md` — [OPT-LITSCAN] S4 C3 BUILT, the caseless necessary run (2026-10-03, lane c3build, opus), on lane/r1land: (T, K) run positions (a byte or a two-member cube), the cube hull, the information ranking with `PCREC_MIN_REQ_RUN_BITS` 16, PICK over cube candidates, the exact-stretch pin, the run compare's masked `words`/`bytes` rows, the pair-arm leapfrog (dispatched first, every search inside the guard), `-fno-req-run-fold` (bit 44), tuning §2.39, abi 58 -> 59, S446-S456 (the design's S445-S455 renumbered). Mover manifest = the census's 41 exactly (0 off-diagonal, deny arm identical on 7,802); answer differential and ASan/UBSan sweep 104/104 identical over 125,328 cells; G1 moves 7 verdicts where the census predicted 1 (finding 1). Linux alpha (`alpha_c3.sh`), full make test, test-axes and the ship-mover manifests owed.
- `c3land_report.md` — [OPT-LITSCAN] S4 C3 landed onto main a588c668 (2026-10-03, lane c3land, opus): lane/c3build merged with main (r1tri pins + gapreport); one conflict, this index's tail. The K59-PREMUL rung was re-measured and is UNCHANGED at 762574: against main at the same `-o` basename, only the abi digits differ. No abi readers came in from main. Mac sections green: registry, rxtsource, resource, cpset-structure, lookaround and recursion-identity 16/0, and codegen 13/14 (the only red is darwin `nm`). Linux full make test + mech S446-S456 + test-axes `-fno-req-run-fold` are OWED: `scratch_lx/run_c3.sh` waits for bk2, then logs to `scratch_lx/c3_4b9bb911.log` (sha 4b9bb911).
- `a2build_report.md` — [OPT-HYB-RESEED-FORM] A2 round-1 bake-off READ (2026-10-03, lane a2build, opus): NO FORM CLEARS both compilers (possq: only f1 reaches the deny on gcc, none on clang; best f3 +3.95 ns/call, +342 us/pass), so A2 is NOT built and no abi/bit/S-id was taken. Round 1 timed 20 of 40 rows: its pack carried an uncommitted `bakeoff.sh` whose label line stopped `set -e` at the first single-subject row, so the utf8 cells and `lpatom` never ran; the clang lkapos/lkaverb keep rows' 31.5% floor is a deterministic re-link effect, UNMEASURED. Kit fixed (dirty-kit refusal, ERR/EXIT traps, `table.py`/`deltas.py`, `aL` keep floor, form `f1i`), results under `studies/hyb_reseed_cal/bakeoff/results/round1_2026-10-03/`, round-2 pack built for the manager's Linux run.
- `r1alpha_report.md` — [OPTLOOP] round 1 Linux alpha timings prepared and LAUNCHED (2026-10-04, lane r1alpha, sonnet): one serial driver `scratch_lx/run_r1alpha.sh` (log `scratch_lx/r1alpha.log`; `VEDGE_RC`/`C1_RC`/`C3_RC`/`A2_RC`, `ALL_DONE`) for the owed [OPT-VEDGE], S4 C1, S4 C3 alphas and the A2 lpatom rerun. New `docs/dev/optloop/alpha_vedge.sh` (D144 add. 1 conforming; base 74017b71, not 14e78104), `alpha_c1.sh` DENYFLAGS + abi-59 normalizer. A2 bug: sdrv.c `caps[1][2]` overrun on a matching subject of a captured pattern zeroed the timer, calibrating 50M iterations; fixed on lane/a2fix 7a1f6c50 (caps[64][2], ROWCAP, per<1 guard, ONLY= resume). Timings OWED.
- `r1read_report.md` — [OPTLOOP] round 1 Linux alpha RESULTS read (2026-10-04, lane r1alpha, sonnet): VEDGE big wins but not closeable clean (short-call entry term +1.3..+8.7 ns past floor; base10num-grok mix4k/hex4k +4.2/+6.6 us; upto-1024/256 mix/hex +78..+537 ns); C1 `overlap` keep (weak: 8/15 witness wins, controls spread 0.013 ns/B; alpha_c1.sh twin now skipped, not fatal, where C3 folded the run); C3 union-select WIN (-0.4..-0.5 ns/B) but 7 unlisted movers REGRESS (userpass +0.94, mod-i/r, cls-fold-pair, ci-strasse, alt-shared) + ~35 short-call cells; A2 DROP (40/40 timed, no form passes both compilers, only lpatom had a capture group).
- `k82diag_report.md` — K82 DIAGNOSIS (2026-10-04, lane k82diag, opus, no src change): S4 C3's seven movers are THREE causes, none the masked compare: (A) `userpass` — the run pre-check REPLACED the rare absent `memchr('=')` and the `user` run is present, so the gate passes 100% and the DFA prefilter scans everything (twin T1 = BASE exactly); (B) mod-i/mod-r/cls-fold-pair/cls-pair-ctl/ci-strasse — a low-information run's gate passes on match-dense text, its candidate discarded, the engine rescans (mod-i's pair arm also re-reads 4.8x the subject, fresh streams per call); (C) `alt-shared` — NONE's rightmost PICK scans a UTF-8 lead-byte pair (twin T2 recovers ~80%). The short per-call term is the pair arm's two fresh `memchr` calls (flat ~10.06 ns on Linux glibc). Fix proposal: `req_admit` as a first-match table with `run-common` (rate-priced run information < 16 bits declines the run block; NONE = popcount, byte-identical) and `set-leads` rows, plus PICK's NONE answer by uniform mass; abi event; bench census of predicted movers; keep-on recommendation conditional on the fix building next.
- `k82cost_report.md` — K82 cause (B) DESIGN (2026-10-04, lane k82cost, opus, no src change): `docs/design/litscan_k82b.md`.
  - **The model.** It is an expected-cost argmin over {none, byte, run, byte-then-run}. Bundle rates (markov1 run-rarity, byte-rate) are priced against measured machine terms (memchr entry, ns/B, ns/stop) and the engine's E.
  - **Oracle rates** call every K82 cell right.
  - **With no exemplar** (the bench) it declines none of the 5 movers: NONE run-rarity is cardinality.
  - **The call span W is decisive.** The declined 16-bit knee is log2(64 KiB).
  - **Twin T3** (the gate's candidate handed to the engine) recovers the movers W-free, Mac.
  - **Recommendation:** handoff row first, then the cost row + B4 once a per-form E probe exists.

- `memfnreq_report.md` — [MEMFN] R1 REQUIREMENTS (2026-10-04, lane memfnreq, opus, docs + one probe): `docs/design/memfn/requirements.md`, with the menu F1-F13, the binding-form first-match table and RB/N requirements, the survey rubric, the unknowns and three Frank questions (Q1, the licence of generated output, comes first). The Mac probe (`docs/design/memfn/probes/`) found three things. memchr's call term is ~0.3-1 ns, not glibc's ~3.4. The K82 pair arm's cost is two calls and two passes, which only a fused kernel removes. And an inline byte loop loses to memchr from 2-4 B, so a short span needs a loop-free path. The same probe, pinned on ubuntubudu, is OWED.
- `memfnisa_report.md` — [MEMFN] R1b ISA SELECTION AND CHECKING (2026-10-04, lane memfnisa, opus, docs + Mac probes): `docs/design/memfn/isa_selection.md`. Mac findings: selection on a cached word (flag, pointer, multiversioning) costs about a direct call; an uncached query is ~930 ns; `__builtin_cpu_supports` answers 0 for everything on Darwin; Apple clang lowers multiversioning to a dyld `__func_variants` table (R1 finding 5 narrowed). Declared-ISA design (stamp + caller-once check) and a first-match selection table. OWED: `probes/linux_run.sh`, one pinned Linux run for both memfn lanes.
- `memfnsurvey_report.md` — [MEMFN] R2 SURVEY (2026-10-04, lane memfnsurvey, opus, docs + scratch probes): `docs/design/memfn/survey.md`. 21 projects scored against R1's rubric; no candidate passes all must-haves, so the verdict is BUILD by translating Rust `memchr` (Unlicense: clean under both Q1 readings), with F4/F5 classifiers designed per ISA. Measured on the Mac: Arm OR memchr beats libSystem 1.3-1.6x; the NEON `tbl` byteset beats a table loop 6.7-7.6x; PCRE2-JIT scans 3+-member classes with no SIMD on arm64. Linux timing is OWED.
- `memfnmap_report.md` — [MEMFN] R1d INTEGRATION MAP (2026-10-04, lane memfnmap, opus, design only): `docs/design/memfn/integration.md`. Inventories pcrec's scan/verify/classify tables (T1-T9) and table-less scan sites (N1-N7). SIMD joins as rows of ONE new nested scan-form table `SCAN_ROWS` (sites as bits), not as vector twins of `dfa_pfs[]` rows. Seven sites do not slot cleanly as built, including two `strcmp`-on-row-name readers that are latent today. Boundary (c): the kit holds per-ISA primitives plus a composition generator with hooks; pcrec keeps selection, operands and fusion. Q12-Q17 and the R4 plan text.
- `memftwin_report.md` — [MEMFN] R1d HAND TWINS (2026-10-04, lane memftwin, opus, measurement; docs + probes): `docs/design/memfn/twins.md`, evidence `docs/design/memfn/probes/twins/` + `probes/out/twins/`. Tailored vs generic, Mac directional: a per-shape set classifier saves ~600-1,000 ns per 64 KiB miss over the generic nibble lookup (not for eq3; loses for `\w`), but on dense text the find-first restart dominates; a fused pair-filter scan+verify cuts the emitted K82 run gate ~7x on all three cells; a `static const` descriptor through one header kernel compiles to the hand kernel (gcc-16, clang). OWED: the Linux run (`twins_run.sh`, appended to `linux_run.sh`).
- `k82fix_report.md` — K82's knob-free half BUILT (2026-10-04, lane k82fix, opus), abi 59 -> 60: (A) the pre-check admission as a first-match row table (`req_admits[]`, listed as `--list-axes` axis `req-admit`) whose `set-leads` row tests the necessary set's pick before the run search where it is strictly rarer than the run's scan member (`-fno-req-set-lead`, bit 45, tuning §2.40); (C) PICK's NONE answer = uniform-mass argmin, ties to the rightmost. Movers = k82diag §4.3's row-4 list + alt-shared exactly (0 off-diagonal, deny arm identical); row 3 (`run-common`) declined, cause (B) left for [FINDINGS.B4]. S457-S462, S294 re-anchored, S452 re-aimed (reqcube S2c); `alpha_k82.sh` for the Linux alpha; C3's stack-frame control replaced by level-context.
- `k82hand_report.md` — K82 (B)'s HANDOFF DESIGN (2026-10-04, lane k82hand, opus, docs only, from lane/k82fix abi 60). Delivers `docs/design/litscan_k82h.md`: the run pre-check's candidate becomes the scan start `lo = max(search_from, c − K)`. K is a new core fact, the run window's max BYTE offset from the attempt start (`ci-strasse` K = 2 via `ſ`; not `cwmax`). The proof is a startpos advance (`\G` keeps `search_from`; utf8 rounds up). The slotting is a new `req_uses[]` table, `-fno-req-handoff` bit 46, `REQ_HANDOFF`, abi 61. The prototype census gives 47 bench / 160 corpus movers, `union-select` unmoved. Also: validation plan, S463-S472, 12 hazards, 8 questions. Instruments in `docs/dev/optloop/s4/k82hand/`.
- `k82hbuild_report.md` — K82 (B)'s HANDOFF BUILT (2026-10-05, lane k82hbuild, opus), abi 60 -> 61, from main per Frank's Q8: `req_uses[]` (axis `req-use`, `-fno-req-handoff` bit 46, in `strategy_denials`) keeps the run gate's first window hit and starts the body's scan at `max(search_from, c − K)`, K the new core fact `req_run_maxoff` (bytes, req.c's walk); `<PREFIX>_REQ_HANDOFF` on every artifact (Q3 (a)); Q10's count-collapsed decline. Movers = the design's census exactly (bench 47, corpus 160, 0 off-diagonal, deny identical); 0 defects over 4.4M every-startpos cells plain and ASan/UBSan; invariant F 0 violations vs libpcre2 over 1.05M cells; K − 1 plant 90/109; `handoff.rxt`, prechecks §5.12, DD12a(i) region (v), S463-S477; `alpha_k82h.sh` written, not run. Deviations in §9 (the (d') witness, S464's plant, the unanchored route masking a short K).
- `optsets_report.md` — [OPT-SETS] DESIGN NOTE 1 (2026-10-05, lane optsets, opus, docs only): `docs/design/option_sets.md`. The model has four parts:
  - **Sets.** A set is a named bundle (a partial assignment), either pinned or derived from a registry predicate when pcrec is built. Sets combine by compatible union, and a disagreement is refused by name.
  - **Families.** A family (`tune`, `isa`, `vector`) is an exclusive group, and it is an axis, so its members replace each other.
  - **Precedence.** Explicit beats a set regardless of argv order. D93 still holds per axis across sources.
  - **Constraints and classes.** One first-match constraint table, plus a class column shared with [AXES-DENY-MASK].

  The note also re-expresses the dial as five pinned members, defines the `RX_SETS` stamp, sets out the test-axes/gates/mech/bench treatment, and asks twelve questions. The trigger is [MEMFN] R4c plus a second vector deny, R4g, or a bench request.
- `k82alpha_report.md` — K82 (A)+(C) Linux alpha READ (2026-10-05, lane lxread, opus; read only): `alpha_k82.sh all` from lxrun's quiet-box driver (BASE c4c70f2c abi 59, NEW eb6fe6139 abi 60, DENY `-fno-req-set-lead`). `userpass` cured (-0.93 ns/B, = pre-C3), `alt-shared` -0.065..-0.091 (~80% of C3's loss recovered; cross-run residual +0.013..+0.021 noted), C3's customers and cause (B) unchanged, union-srch the instrument. One regression past the floor: `cls-n-uc` +0.025..+0.031 ns/B, the set-leads `memchr('m')` that never rejects on match-dense text — draft K85 in §2. Transcript `docs/dev/optloop/s4/k82alpha_lx.txt`.
- `lxread_report.md` — lane lxread (2026-10-05, opus, read-only): the delivery note for the 2026-10-05 Linux results read — `k82alpha_report.md` and `docs/design/memfn/linux_results.md` plus the transcript archives; lists the two archived-script defects read around and the three items left open.
- `memfnk0_report.md` — [MEMFN] R1d REVISION 2 (2026-10-05, lane memfnk0, opus, design only): `docs/design/memfn/integration.md` rev 2 on Frank's Q12 ruling. It adds K0, the capability-and-price query: an opaque ISA token (default `portable`, fixed), arch-neutral queries, measured per-arm price lists, and ONE arch-blind `kit` row selected by dominance over the site's proven span × density box. The calibration data lives in `memfn/cal/<arm>/`, and v4/SVE are UNPRICED. The revision removes revision 1's vector rows and [OPT-SETS]'s ISA sub-panels. Its checks include C3 (the end-to-end control) and C4 (the arch-blindness detector, measured at 1 hit today). Q18-Q23 are new, and the R4 order is revised with a zero-mover K0 stub.
- `memfndel_report.md` — [MEMFN] R1d REVISION 3 (2026-10-05, lane memfndel, opus, design only): `docs/design/memfn/integration.md` rev 3 on D146, DELEGATION. pcrec hands the kit (pcrec-memory-functions) a search SITE (an op over a conjunctive predicate of byte-set/masked-run terms, proven facts, a policy word) through text hooks and gets code back; it decides only which sites are delegated (by op type) and which profile each gets (`baseline` = its own frozen pre-migration text; `portable`, the default during the SIMD hold; `native`). Its scalar forms migrate into the kit customer-first at zero movers (implement with a shadow comparator, then replace). Guards: kit on/off timing, the kit's tests, the abi ritual for kit byte moves, C4 rebuilt, cross-target syntax. In-tree `memfn/` first; R4a-R4j; Q24-Q34. Supersedes the unmerged `lane/memfnk0r3`.
- `memfnsetup_report.md` — [MEMFN] IN-TREE SUBTREE + REVISION 4.2 (2026-10-05, lane memfnsetup, opus, docs + skeleton, no code): `memfn/` set up per Q36 (CLAUDE.md with D146/D147's layer rules, README, 0BSD LICENSE, `docs/requests.md`/`responses.md` single-writer pair, journal, kit-session wake template, src/include/tests stubs; no Makefile wiring until R4a); root CLAUDE.md pointers; `docs/design/memfn/integration.md` rev 4.2 applying D147 (§L: the scalar arms are the live scalar layer, the baseline a per-step comparator, `memfn-off` withdrawn, each kit change's own deny its OFF arm, both layers read, the stamp reports the SIMD layer; Q35/Q36 recorded ruled, Q38 revised, Q50-Q52 new); R-1 (the R4b measurement) filed.
- `memfnr43_report.md` — [MEMFN] integration.md REVISION 4.3 (2026-10-05, lane memfnr43, opus, docs only). It folds D147 addenda 1-7: Q35-Q42 and Q50 ruled, Q51/Q52 rejected. There is ONE SIMD switch `-fno-memfn-simd`/`-fmemfn-simd`, OFF by default (OFF is portable C; ON is CPU-specific, its contents and cascades the kit's choice). Every search site migrates under a checked site manifest (C17). The planner moves live at M5, with M5′ as the adoption event. The stamps are `MEMFN_FORMS` plus a `MEMFN_LIBC` record. §22 and §23 are rebuilt; Q53-Q55 are new. The option_sets.md cross-note and the memfn/ docs are updated. Judgement calls are listed for the manager.
- `startset_report.md` — START-SET design lane (2026-10-05, lane startset, opus, design only): `docs/design/startset.md` ([OPT-FIRSTSET] + [OPT-VMSEED] as one D124 mechanism). The D77 census at abi 61 (VM hat 17 bench / 59 corpus at auto, a bounded run 0 / 10; DFA hat 18 / 58), hybrid re-seed soundness measured (768 lost / 0), the VM-hat and DFA-hat twins, the E ⊆ S control (685 / 0, which caught the census's own argv defect), and Q1-Q9.
- `o83read_report.md` — bench O-83 READ + gap report 2 + round-2 inputs (2026-10-05, lane o83read, opus, docs plus one instrument fix):
  - **Deliverables.** The exec summary (`docs/dev/summaries/2026-10-05-bench-o83-round1.md`) and the second gap report with its judgement (`docs/dev/optloop/gapreport_2026-10-05.md`, `judgement_gapreport_2026-10-05.md`).
  - **Instrument fix.** `gapreport/extract.py` had been reading cross-pin reports last-row-wins; it now keeps the newest pin.
  - **Findings.** The bench reproduces every K82 alpha magnitude. K81's entry term shows on the bench's `floor` whole-subject cells. The flagless [CLS-TREE] S2 range respelling has a consistent regime split; a draft K87 row is included. SEL-LIT is new.
  - **Also carries** the relay text for the bench's two citation questions and its two-sided question, and the round-2 candidate table for Frank.
- `memfnmanifest_report.md` — [MEMFN] R-3 part 1 / R4a, the site-manifest item (2026-10-05, lane memfnmanifest, kit session; zero movers): `tests/memfn/site_manifest.tsv` (13 search/span-compare sites, all `pending`, N7 included per Q54), the search-form vocabulary born for C12 (`search_vocab.tsv`), and C17 (`make test-memfn-manifest`, in TEST_SECTIONS: rule 1 static over src/gen+src/enc, rule 2 UNREACHED with a reachable-tripwire, rule 3 VACUOUS, rule 4 per emitter, K35 floor 13 as a literal). Mech arm `memfnmanifest`, rows S478-S480 DETECTED (single-row runs).
- `memfnr4b_report.md` — [MEMFN] R-1 / R4b (2026-10-05, kit session pcrecdev3, lane memfnr4b, opus): the fused scan+verify measurement on the post-handoff build (d4d9ed90, abi 61). Probe twins `emit`/`swar`/`swlf`/`ffl` over us/up/mi + K85's cls-n-uc, throughput + per-call, both layers; Linux verdict §9 (gcc 15.2, 3 launches): R4d's trigger MET at SIMD-off on union-select (swar 1.4-2.0x both regimes), lead order part of the form (userpass), K85's dense loss removed by the fused forms. Transcripts `docs/design/memfn/probes/out/twins/r4b/linux/`.
- `memfnr46_report.md` — [MEMFN] R-2 after its panel (2026-10-05, lane memfnr46, kit session, design only): integration.md rev 4.6. Applies the r5 light panel's 23 findings (`docs/dev/reviews/2026-10-05-r5-memfn-rev45.md`): the set-leads lead is OPTIONAL on DFA-scan routes and REQUIRED on no-DFA routes (A1, the blocker, K65); `use` per instance; composite `empty` MISS; one dense `preds[]` numbering; the VM hybrid handoff route; mech re-pointing at R4c's REPLACE; §14-§16 line citations replaced by function names; C11's FORMS half UNREACHED until R4e′; bench attribution by build recipe; Q53-Q55 refined, still open. R-1 probe comments scoped to DFA routes. Rules nothing.
- `memfnr45_report.md` — [MEMFN] R-2 item 1 (2026-10-05, lane memfnr45, kit session, design only): integration.md rev 4.5. Folds R-1's Linux verdict (lead order part of the composite site's form, regime boundary, R4b DONE, R4d's trigger MET at SIMD-off, 16 B note for R4e′, K85) and D149 (§8.6 K-7); abi-number staleness fixed. Rules nothing.
- `k82halpha_report.md` — K82 (B) HANDOFF Linux alpha + K85 re-measure READ (2026-10-05, lane k82halpha, sonnet; read only): `alpha_k82h.sh all` (BASE cdc50d5b abi 60, NEW 3481682b abi 61, DENY `-fno-req-handoff`). Cause (B) cured (mod-i/mod-r -0.85/-0.82, cls-fold-pair/-ctl -0.35/-0.42 ns/B), customers kept, userpass cured, alt-shared -0.022/-0.042, five of six outside movers win; one loss past the floor, `lit-l31` mat-l31 +0.149 ns/B (draft K88). K85 persists (+0.023..+0.036 ns/B NEW vs `-fno-req-set-lead`, though cls-n-uc is now net -0.13..-0.17 vs abi 59); the K85 script's deny omitted `-fno-req-handoff`. Transcripts `docs/dev/optloop/s4/k82halpha_lx.txt`, `k85alpha_lx.txt`.
- `r1mtriage_report.md` — TRIAGE of round 1's red full mech battery (Linux, c4c70f2c: 408 rows, unexpected 7 / undetected 14 / unreached 5 / anomalies 3) (2026-10-05, lane r1mtriage, opus). No compiler regression. Four stale [MECH-REACH] probes re-pointed (S268/S280/S305 by round 1's C3/rsform, S278 since [FIND-TIE]); S294's dead anchor already re-anchored on main; S297 exposed `[facts-link]` as VACUOUS ON ELF (GNU `nm -u` prints `U name`), fixed with an accessor-join control; S220's 2026-09-29 "NOW DETECTED" was a clean-tree red, and the real P2-alone witnesses `(?!a)`/`x*(?!a)` now sit in run_search_pinned.sh §1; S168/S185/S222's BUILD-FAILED anomalies were AFTER-text rot from tour1/S1/U2. Every fixed row re-ran solo DETECTED on Linux; the facts control was proven to fire on the old parse.
- `r1gclose_report.md` — [OPTLOOP] round 1 CLOSED (2026-10-05, lane r1gclose, sonnet): plan/learnings (§3.ab) close-out, S220's answer cells `(?!a)`/`x*(?!a)` in lookahead.rxt (generator-derived, plant makes 3 of 73 cells fail), the rxtsource census/C3 re-pin, and the view-decliner re-sweep (SEVEN P2-refused corpus patterns, not three). The S220 solo mech row is OWED with its log path in the report.
- `ssrev_report.md` — START-SET review r4 consolidation + startset.md REVISION 2 (2026-10-05, lane ssrev, opus; design + measurement only). All 34 r4 ids are dispositioned in `../reviews/2026-10-05-r4-startset.md`.
  - **The BLOCKER is measured**: the DFA hat's `T = S ∩ E` loses 11,040-60,430 cells on 6 corpus movers. (a) `S ∩ E*` ≡ (b) `S` (E* = 256 on every seeded machine): 0 diffs over 13.58M cells. Under the `T ⊊ E` admission they are mover-identical to (c): 18/38.
  - **Controls built**: C-SS\* with walk plants, and the start-byte oracle (0 violations over 202.7M VM-hat cells).
  - **Six questions for Frank**: Q-R1..Q-R6. Instruments: `docs/design/startset/rev2/`.
- `memfnskel_report.md` — [MEMFN] R-3 part 1 / R4a (2026-10-05, kit session, lane memfnskel, opus): the kit's code skeleton linked into libpcrec, calling nothing but `mf_options()`. `memfn/include/memfn.h` (MF_SITE_ABI 2, MF_VOCAB 2, MF_NS), K2 composer + the GENERIC SCALAR ROW, K1 reference functions, empty `options.def` + accessor/parser, PROVENANCE.md; Makefile `KITFLAGS` (no -Ilib/-Isrc); `--list-axes` `memfn` section (empty; floor UNREACHED until R4d) with spec hunks and consumers selecting via `table_main`; `tests/lib/lib_srcs.sh` for from-source builds; C15/C16 (`make test-memfn-link`) with witnesses. Zero movers; 20 contract choices listed.
- `memfng2_report.md` — [MEMFN] R-3 / R4a, G2 (2026-10-05, kit session, lane memfng2, opus, D27-BLINDED in a cell: memfn.h + the contract only). The kit's own tests: a generated site space (4,011 sites, 20/20 combinations) rendered through the kit, compiled (gcc, clang, ASan+UBSan) and checked against the author's own byte-loop reference on generated subjects with guard pages; K1 checked; witnesses W1-W3 fire. FOUND three kit defects: F1 VERIFY ignores its empty range (an answer defect and, at lo>n, an over-read), F2 ON_CAND+NOP refused (totality), F3 out-of-enum `empty`/`need` rendered instead of refused. Q-G2-1..17 contract questions.
- `memfnfix_report.md` — [MEMFN] R-3 / R4a (2026-10-05, kit session, lane memfnfix, opus): G2's F1-F3 fixed (VERIFY honours `[lo, n − end_back)` and reads nothing on an empty range, `lo > n` included; ON_CAND renders NOP; out-of-enum fields refused) plus the kit session's refusals for Q-G2-3/4/9-12/15 (Q-G2-13 revised: an unsatisfiable run byte renders constant false), the RULED/OPEN notes in memfn.h, integration.md rev 4.7 (§R4.7 by-id table; D147 addendum 10 folded: Q53-Q55 RULED). `run_g2.sh --quick` = `make test-memfn-g2` (a `make test` section, 52-62 s Mac); `make test-memfn-g2-full` opt-in. G2 reads 0 failed in both modes. Zero movers.
- `memfnstamp_report.md` — [MEMFN] R-3 part 2 / R4a′, the kit's two stamps, PRE-BUMP (2026-10-05, kit session, lane memfnstamp, opus): `<PREFIX>_MEMFN_FORMS "none"` + `<PREFIX>_MEMFN_LIBC` on every artifact, written by the kit (`mf_stamps`, `mf_art_note_libc`) over a mark both engines write after `RUN_WORDS`; the LIBC inventory is a finishing pass over the whole artifact (`src/gen/memfn_stamps.c`, mechanism (b)). C11 `make test-memfn-stamps` (names from `nm -u` of the `-O0 -fno-builtin` object; 918 artifacts, K35 floors; FORMS half UNREACHED), mech arm `memfnstamps` S513-S517 DETECTED, match_api §6.3 hunk, mover-census classifier `tests/memfn/stamp_mover_census.py`, byte-count re-pins. The abi bump and its readers are the later step (§8 of the report).
- `memfnbump_report.md` — [MEMFN] R4a′ re-pins on the merged tree + the abi bump 62 -> 63 (2026-10-06, kit session, lane memfnbump, opus). Commit 1: the four pins MEASURED on lane/memfn-r4a2 after its merge of main 57db5152 (m5_stage1_stamps.tsv x12, resource 762697, FILEPIN) plus a fifth red found by test-codegen, `run_size_term.sh`'s cap-rescue cap 31,900 -> 32,300 (bisected). The census's `stamps+size` class is now restricted to the ONE named mover (size_ladder_prefilter_drop.rxt, with its cause). Commit 2: abi 63, readers by six greps with hit counts, match_api §6 change-log entry (now `docs/dev/history/abi_changelog.md`). Census CLEAN at both steps, Mac suites green bar the darwin nm red. The Linux `make test` command block is §6.

- `ssedge_report.md` — START-SET edge cases + mutation detection (2026-10-05, lane ssedge, opus; design + probes + DRAFT cells only), D148 addendum 1. startset.md §6.4; instruments + 80 draft blocks / 2,070 libpcre2-generated cells (10.48 == 10.46 on all) in `docs/design/startset/edge/`.
  - **Every listed mutant is detected at answer level** except two equivalent ones (argued, with their checks).
  - **Two of the note's claims refuted**: the unconditional re-seed loses on ordinary seeded movers (`(?:\b|xy)a`/`xya`), and `Tdfa` is not a sound floor (`(?:\b|x)y`/`xy`). The DFA hat is `-bounded`-only; the collapsed failing witness exists. S481/S482 are unreachable, S480/S483-S485 weak, S503/S504 proposed.- `ssbuild01_report.md` — START-SET stages 0+1 BUILT (2026-10-05, lane ssbuild01, opus; zero movers, no abi event): K84 fixed (`DfaPf.scan`, designated `dfa_pfs[]`, `run_cand_rows.sh`, S495); the `start_set` core fact (`src/facts/startset.c`, spec hunk), the route mask (`DfaSel.route`, `DfaPf.routes`/`emit_vm`, routed walk), the FIND primitive `pcrec_emit_find`; `tests/startset/` (C-SS\*, NULLABLE ⇒ start_set.nullable, option witnesses; S501/S502); the census re-run with per-block options (`docs/design/startset/s1/`) and the stage-2/3 mover manifests. Found: axis C's `strcmp` on `dfa_views` row names (K84's sibling, not fixed).
- `ssbuild2_report.md` — START-SET stage 2, THE VM HAT, BUILT (2026-10-05, lane ssbuild2, opus), abi 61 -> 62: `first-class` on the VM route of `dfa_pfs[]` (table form only, Q-R5), V, the entry/retry seek, `-fno-start-set` (bit 47), `<PREFIX>_VM_START_SCAN` on every artifact; movers == the manifests by ID (176 auto / 2,560 forced corpus, 17 / 274 bench, 0 off-diagonal); the every-startpos differential + start-byte oracle 0 defects; ssedge's cells in `tests/startset/`; the run_axes product arm; S478-S500 rows; `alpha_s2.sh` written, not run. Full-corpus `AXES=-fno-start-set` green (product arm 22,467 mover cases); finding: the hat's table is size-term input (§6). Full Mac `make test` launched as the lane's last act, the whole `test-axes` sweep and the Linux alpha OWED (§7).
- `ssbuild3_report.md` — START-SET stage 3, THE DFA HAT, BUILT (2026-10-06, lane ssbuild3, opus), abi -> 64 (63 reserved for the kit's R4a′): `first-memchr-bounded`/`first-class-bounded` on the DFA route of `dfa_pfs[]` (`T = S ∩ E*` admitted iff a proper subset of `E`, the `T == S` and seeded ⇒ views assertions, the CONDITIONAL re-seed, `DfaPf.scan_set` so G1 and the re-seed density read `T`); movers == manifest_s3_dfa by ID (71 corpus / 18 bench, 0 off-diagonal); the HAT=dfa every-startpos differential 0 defects; ssedge's DFA-hat drafts home plus `dfahat_paths.rxt`; S480-S490 + S504 (S481/S482 re-aimed, S487/S489/S490 UNREACHED by construction), S495/S501/S502 gain arms; the count-collapsed witness shown on the built artifact; `alpha_s3.sh` (F3 at the dense movers) written, not run.
- `artgen_report.md` — [ARTREV] S5, the generalizer for the pilot (2026-10-06, lane artgen, opus, docs + census, no `src/`): `docs/dev/optloop/artrev/generalize.md` maps the 25 counted leads to 15 ideas with emitter sites, populations counted by `artrev/gen/census.py` (31/31 controls), known/new, START-SET stage-3 interaction, give-up tags and draft plan rows. The `confirmed` column is left empty for S4.
- `starttable_report.md` — the ONE START-STRATEGY TABLE design (2026-10-06, lane starttable, opus, design only): `docs/design/start_table.md`. It folds 5 arrays and 5 inline start decisions into one `cand_rows[]` (a slot × route first-match walk, 37 rows in 8 slots) and finds three non-answer disagreements plus a stale `--list-axes` desc. The no-mover plan has eight commits, abi unchanged: 6 sabotage rows re-aimed, 47 re-run, and `emit_sweep` gains `-e utf8` + `--emit-facts` arms. The note also gives sockets for D151's reverse-walk row, I5 and K90, and nine questions for Frank. Instruments in `docs/design/start_table/`.
- `decsurvey_report.md` — the dispersed decision-families survey (2026-10-06, lane decsurvey, opus, read-only, docs only): `docs/design/decision_families_survey.md` ranks 13 families. Four inconsistencies were probed live: run-pinned unreachable whenever the run reader and the offset-k pick disagree, ties or not; bits 18/21 unmasked in `rx_info.flags`; `--emit-ir` prune-ceiling vs the stamp on `a*`; `UNROLL_K_WHY` precedence. Two were read-confirmed: the collapse rung's predicate is not its gate, and the listing does not know [PF-DROP]. The note also proposes D137-shaped evaluation rows.
- `starttabrev_report.md` — start_table.md REVISION 2 (2026-10-06, lane starttabrev, opus, design only): the light D6 panel applied (§R table). Inventory DERIVED by call graph + deny-delta census (201,320 compiles) + sabotage anchors, with a completeness check (114/114); routes by the prefilter's engine (7 route classes); typed handoffs and the re-entry graph (Frank's "VM then prefilter?"); C5b makes P2/N7/R3/attempt_cand read BOUND; D-4; 14 re-aim / 81 re-run sabotage rows derived from an edit set; [SABANCHOR] named as the existing per-commit gate; Q1-Q10. Its "Revision 2.1" section (lane starttabrev3, same day) records the short re-check's fixes: total anchor-owner resolution (100/15/85), per-row progress obligations, `cand_route_of`, the C0 trace instrument, measured utf8/`-i` floors, the all-flag sample, three new instruments, and the plan.md FILED rows from the decision-families survey and the [ARTREV] pilot.
- `flagbits_report.md` — K92 (2026-10-06, lane flagbits, sonnet): `rx_info.flags`' strategy mask DERIVED from `axes.def` (masked unless named kept), so bits 18 (`-fno-size-term`) and 21 (`-fno-scan-edge`), the last two strategy deny bits the hand-kept OR never listed, stop moving `.flags`; abi 64 -> 65; the meta verdict on what `.flags` means (the REQUEST minus the answer-identical strategy denials, masked unconditionally by class, not the effective options); `run_prechecks.sh` 6b sweeps every registry `-f` spelling; S65/S67/S295 re-aimed. Owed: mech solo rows and the full `make test` (log paths in the report).
- `alphas3_report.md` — START-SET stage 3 (the DFA hat) Linux alpha READ (2026-10-06, lane alphas3, sonnet; read only): `alpha_s3.sh` (BASE 5d47db6b abi 63, NEW 8148e034 abi 64, DENY `-fno-start-set`) plus an extension for D148 addendum 4 (Q3: the 30 G1-elided one-byte-T movers timed with / without the pre-check, `-fno-req-byte` and a one-line `keep` twin; Q4: the `T ⊊ E` null cells) and a synthetic short-call probe for the K90 comparison. No wrong answer; 6 of 7 IMPROVE groups MET (aws -2.85 ns/B, level-context -80%), the four `ctx-*` hybrids REGRESS +4..6% on `bnd:t-letters`; Q3: elided FASTER on 41 of 60 cells, SLOWER beyond the null band on 9 absent-byte `memchr`-floor cells by +2.6..+9 ns/call (0.4%), not separable by pattern shape; Q4 null cells WIN 6-13%; issues I1-I6 listed, none filed. Raw data `docs/dev/optloop/startset/alpha_s3_results/`.
- `r4caxis_report.md` — [MEMFN] R4c lane AXIS (2026-10-06, sonnet): pcrec's one kit axis `-fno-memfn-simd`/`-fmemfn-simd` (bits 48/49, OFF by default, INERT), masked in `strategy_denials`, `--list-axes` rows, `pcrec_memfn_policy(flags)` (the `MF_P_PORTABLE_ONLY` derivation CORE calls), D80 hunks (tuning §2.43, registry §6 131/44, match_api C11), registry pin 199 -> 205, C11 identity half "identical (no SIMD form)". emit_sweep vs 691a8b7c: artifacts 0 movers, stream 5 = exactly the 2 new rows. Axes sweep and full `make test` OWED.
- `r4cchecks_report.md` — [MEMFN] R-4 / R4c lane CHECKS (2026-10-06, sonnet): C4 (`make test-memfn-arch`, 9 classes, allowlist counted at birth 15 hits/11 rows, compiler-derived plants), C12 ceilings (`c12_ceilings.tsv`: memchr 8 in emit_dfa.c, memcmp 1 in runcmp.c; REPLACE lowers the one number), C13 declared UNREACHED (red the day a producer exists), C14 shape bounds compiled against limits.def, C17 rule 2 re-keyed to `mf_define`/`mf_emit` with a traced corpus-pass census (UNREACHED loudly until a row is `delegated`; machinery proven on a synthetic caller and a scratch-tree planted caller), the VM hybrid handoff witnesses (`handoff.rxt` +3 blocks, `run_handoff_reach.sh`), mech arms `memfnarch`/`memfnforms`/`memfnreach`, sabotage S518-S529 all DETECTED. OWED: make test, Linux box run of C4 (box-dependent plants), the I2 driver (waits for main's C0).
- `r4ccore_report.md` — [MEMFN] R-4 / R4c lane CORE (2026-10-06, kit session, lane r4ccore, opus): M1 migrated implement-then-replace, ZERO MOVERS (emit_sweep 0/0 on all five streams at both commits; the I1 shadow comparator also clean over 12 comment/deny/encoding arms). The kit's first scalar arms `memfn/src/ofsskip.c` + `precheck.c` (arms write straight to the sink; selection sees the define's hooks); pcrec's `src/gen/memfn_sites.{c,h,def}` (DELEG_SITES with the use ceiling, per-attempt `mf_art`, sink, C10 per row/instance); builders `req_site_define`/`ofs_pred_of`/`ofs_site_define` beside the decisions (the BOUNDARY LIST, §3). C5 `make test-memfn-arms` (arms.tsv), C10 `make test-memfn-deleg`. Manifest PRE/OFS/SETREST `delegated`; mech 20 rows: 11 re-anchored, 9 unchanged; S514 re-aimed. Findings: arm applicability vs hooks (G2), the `on_miss`-leaves contract gap (interim CHOSEN, ruling requested). Licence ruling pending (Q1); full make test, mech rows, I2 axes OWED.
- `r4cfix_report.md` — [MEMFN] R-4 / R4c lane FIX (2026-10-06, opus): integrates CORE with the kit branch's AXIS + CHECKS (merge, 3 conflicts) and applies the rulings: one policy derivation (`pcrec_memfn_policy`), the D145 addendum 1 licence spelling (C16 8/0), C12 memchr ceiling 8 -> 2 (20 forms), C17 rule 2 LIVE on the real corpus through pcrec's DOOR `pcrec_memfn_define` (door accounting; 103 site renders, both rows reached), S524/S528 re-aimed, and Q-G2-18 (`mf_site.on_miss_leaves`, `MF_SITE_ABI` 3, the precheck row's `miss_leaves` column, CORE's on_miss text sniff deleted). emit_sweep vs 691a8b7c: artifacts 0 movers, stream 5 = AXIS's 2 rows. R-4 charter-vs-committed table. OWED: make test, the mech rows, I2, Linux verdict, G2 coverage of on_miss_leaves (kit).
- `r4clx_report.md` — [MEMFN] R4c lane LX (2026-10-06, opus): the 91f5b607 Linux reds triaged with evidence and fixed. C4 classes 1-2 widened from the full ISA-macro population (whole-population plants; macro-only names; GCC_HAVE_SYNC excluded from class 1 with reason); memfnarch rows demand a green clean C4 (Linux S519-S523 DETECTED were vacuous); S287 flipped DETECTED; S526 two-site (build-refusal verdict proposed, not built); S527's SAB_DESC verdict-word trap; I2 judge `memfn_r4c_i2.py` with declared, measured exceptions + planted controls; memfn-simd arms dropped; `memfn_r4c.sh` RERUN mode (STEPS/TESTSECTIONS/MECHROWS/I2ARMS) and the exact RERUN command. Linux re-run OWED.
- `r4c2fix_report.md` — [MEMFN] R4c′, the pcrec manager's R4c review fixes (2026-10-07, opus). r4ccore §3's boundary list re-pinned plus B19-B21. A NULL pre-check site under an emitting admission refuses the compile (S566). The I2 selftest gains inert-branch plants. C11 covers both SIMD layers. `m_sahf.txt` replaces the empty `m_lahf-lm.txt`, and C4 fails on any empty dump. S524/S525 reach lines, the S511 prose and the `strategy_denials` naming are fixed. `memfn_r4c_gate.py --zero-dumps` is added. OWED: the zero-mover gate vs 81bc13de and the four solo mech rows (detached chain, §4).
- `stc0_report.md` — [START-TABLE] C0, the sweep instrument and Frank's Q3 trace experiment (2026-10-06, lane stc0, opus; tooling only, no `src/` on the lane branch). `scripts/emit_sweep.py` gains a sixth stream (`--emit-facts`), `--extra`/`--arms start` with 64 pinned DIFFER cells (manifests, asserted zeros, a null arm), `--patterns-file`, a `cflags` pass-through and the `--trace` family. New `scripts/trace_diff.py`, two self-tests, and the mech arm `emitsweep`. Failing direction: both plumbing plants and all four trace-diff weakenings go red. The emit_sweep arms and deny_census agree on all 62 cells of the 1-in-10 sample. Trace experiment (prototype on `scratch/stc0-trace`): BAR MET. Every reached plant was caught, including a bytes-identical row change (trace 176, bytes 15). Rename, move and reformat gave 0 false alarms. C1 must use a literal site (never `__func__`) and gate on the SET compare (an extra ask false-alarms the ordered one). Follow-up lane stc0b (2026-10-06) discharged the owed items: the full-corpus every-flag sweep and two-build gate ran on ubuntubudu (543 s / 585 s at -j10, rc 0), the four `-fno-length-prune` cells re-pinned (449/112, 678/0, 468/118, 815/0), the every-flag mover table is report §6 (four non-start flags move `REQ_WHY`), sabotage rows S550-S555 are all DETECTED, and main (abi 65) is merged in.
- `round3sel_report.md` — [OPTLOOP] round 3's DRAFT selection (2026-10-06, lane round3sel, docs only): delivers `docs/dev/optloop/round3_selection.md` (8 ranked rows + 4 backups, kanban-ordered, gates marked against [START-TABLE] C7 / memfn R4c). Finding: [OPT-ENDTERM] is cited as a filed row in two places and has no plan.md row.
- `stc1_report.md` — [START-TABLE] C1, the selection trace (2026-10-07, lane stc1, opus). `PCREC_CAND_TRACE_REC`/`_RECF` in `src/core/internal.h` print one record per start decision under `-DPCREC_CAND_TRACE` at 24 site keys: the walks, §0a's inline sites, the route dispatches, K65/K66, `prefix_k`'s `nsel` and the kit's B1-B20 decision reads. The default build gets no code. Frank's two C1 conditions are met: `"" site` makes a non-literal site a compile error, and `emit_sweep --trace` gates on the SET compare with the ordered compare as a diagnostic. §2 is the re-derived edit set, C2's input. §3 re-derives the instruments on post-R4c main: the inventory went 125 -> 127, five members undispositioned after R4c; `call_graph.py` now skips trace records; S526's file-scope `_Static_assert` is unresolved on main too. §3.1 lists edit-set additions proposed and not applied (K65/K66, B1/B6 restatements). §5.1: every every-flag start mover is a trace mover (20/20 cells). §5.2 names the OWED long runs.
- `axtri_report.md` — TRIAGE of the overnight `AXES_FULL=1 HARNESS_BATCH=64` `make test-axes` red at main 041e450a (2026-10-07, lane axtri, opus): two reds, neither an answer defect. (A) 19 `-fno-req-byte` GIVEUP1 cells in `tests/litscan/reqcube.rxt` (S2b/S2c K65-shape witnesses landed after the manifest; step-budget bisection shows the same nomatch once the budget covers it) → Group E5. (B) the `-futf-check` arm's 990 ill-formed cells printing `giveup -9`: HARNESS_BATCH's dispatch.c kept its own give-up-word table without `utf`/`unset-var` (its second drift from driver.c) → one shared `tests/harness/outcome_word.h`. Proposes deriving the req-precheck GIVEUP1 rows from artifact stamps. Targeted re-run owed at handback. **Section 2** (2026-10-11, a second lane `axtri`, opus): lane/rlhbuild's red `make test-axes` (7 axes: `-fno-offset-skip` + six `--analysis=` bundles, undocumented refusals on `tests/utf8/axis01_encoded_length.rxt`) is ONE real regression: pcrec SIGSEGVs on unbounded recursion RECOVER `landing` -> NEXT `handoff-reentry` -> FIRST `handoff` -> `cand_path_members` -> RECOVER. Fixed by RECOVER reading NEXT under `PCREC_NO_REQ_HANDOFF` (`CandNode.under`); emit_sweep 0 movers on byte/utf8 x default/`-fno-offset-skip` (29 crash rows now compile), targeted axes 7/7 OK, cand-oracle 91/0. Open: the read graph does not model PATH reads.
- `possarms_report.md` — [ART-POSS-ARMS] design lane (2026-10-07, lane
  possarms, opus, design only). Delivers `docs/design/poss_arms.md` and
  `poss_arms_measurements/`.
  - **Verdict:** both arms are SOUND only as restated.
    - Arm A is `first_of`'s `A_CTX` arm valued from the gate's truth table
      and the loop's LAST-set polarity, for a greedy `m ≥ 1` loop. It is
      refuted as worded by `(?i)k+\b` under utf.
    - Arm B is the union over every `A_CAP` a reference can read, folded
      when the reference is caseless. Its tripwires are `(*ACCEPT)` and
      `MATCH_UNSET_BACKREF`.
  - **Pre-existing findings:**
    - a possessify miscompile at subroutine-call targets on main
      (`(a+)b(?1)a`);
    - possessification's give-up surface is not one-way (a WORK give-up can
      appear);
    - the byte backend's caseless backref folds ASCII only under `--ucp`.
  - **Census:** 3 bench / 3 corpus default-route movers.
  - **Also:** `run_possdiff.sh` cannot reach either arm today; S560-S565 are
    reserved.
- `k93fix_report.md` — K93 FIXED-pending-merge (2026-10-07, lane k93fix, opus): possessify (and the free discharge's survey, the same walk) judges a quantifier inside a subroutine-call target under the JOIN of every call site's context (`CallCtx`, keyed by group number, fixpoint over context-only walks, lookaround-held calls join TOP). `tests/recursion/k93.rxt` (libpcre2 10.46 transcript in the report), `tests/possessify/calls.txt` + per-file `# features:`, section 8, S586-S588 DETECTED. Movers: 21 k93 witnesses + 1 answer-identical lost possessification (`nocaptures.rxt:76`); bench 0. `(?R)` diverges from 10.46's DEFAULT (U18, Frank to rule). Full make test owed.
- `possarms2_report.md` — [ART-POSS-ARMS] REVISION 2 (2026-10-07, lane
  possarms2, opus, design + measurement, no `src/` change). It discharges
  every row of the D6 panel (`../reviews/2026-10-07-r-poss-arms-panel.md`)
  and delivers `docs/design/poss_arms.md` rev 2 and
  `docs/design/poss_arms_measurements/rev2/`.
  - **A-F1 fix (a):** A1's continuation unions the call-site join at a
    called group's end. Without it, A1 re-opens K93 on every call pattern
    (16 `k93.rxt`).
  - **The P = {0,1} join:** a per-P value is ill-defined across gate sets
    and recovers 0 marks.
  - **Route flips:** 0 of 4,132, with 186 at risk. Arm B's deny bit is NOT
    engine-selecting (a backreference is VM-routed), which refutes that half
    of C-1.
  - **The exhaustive-subject possdiff:** all six plants plus the A-F1 and
    termination plants are detected, and REACH is 11/11.
  - **CLAIM-vs-MARK:** 0 of 10,315 rows disagree. It first found two gaps
    in the independent predicate.
  - **The ablation table:** every conjunct is load-bearing except
    greedy-only (0/1,134).
  - **A0 family sweep:** 3,000 claims, 0 diverging.
  - **Work budget:** on one committed subject it goes 394 → 1,199, the
    hand-possessive number.
  - **[POSS-CTX-TABLE]** is filed.
- `rxspin_report.md` — re-pin of `test-rxtsource` for `tests/possessify/composition_d27.rxt` (2026-10-07, lane rxspin, sonnet): +1/+676/+9002 census, C3_SKIP/PCRE2ONLY +9002. The file was the FIRST head-bearing file WITH a body (`oracle`/`description` head lines), which broke four rxtsource premises (leg C's head-file exclusion, C3's refusal, leg A's one-row-per-file head count, the keyword census); fixed in the file (head lines to comments), alternative recorded.
- `stc2_report.md` — [START-TABLE] C2, the one start table implemented (2026-10-07, lane stc2, opus): `CandRow`/`cand_rows[]` (37 rows, unique identities with a `tok` column for today's spelling), `CandSel` (= `DfaSel` + `vm`), `cand_select`, `cand_route_of`, `CandSlot`/`CandVmFacts`/`CandRoute` in `internal.h`; no reader switched. Under `-DPCREC_CAND_TRACE` a both-walks oracle at all 13 old decisions (both orders via `-DPCREC_CAND_NEW_FIRST`, quiet nested walks, a table self-check, a `CANDROW` hit counter) plus a route oracle; `tests/codegen/run_cand_oracle.sh` (`make test-cand-oracle`, 42 witnesses, every row reached), mech arm `candoracle`, S594-S599 all DETECTED. §4 lists eleven places the design was wrong or open (identity uniqueness vs §2.2's names, §1.2's accepts, `cand_select`'s duplicated route, the family needing a `TABLE_ROOTS` root). Full-corpus sweeps, test-codegen and make test OWED in a detached chain.
- `cgtri_report.md` — TRIAGE of `make test-codegen`'s two reds on main cda5a360 (2026-10-07, lane cgtri, opus), both exposed by `tests/possessify/composition_d27.rxt` and both CHECK-side, no `src/` change, no K-entry: (1) the empty-engine manifest in `run_dfa_stamps.sh` was stale, +17 contradictions each re-derived and each all-`n` against 10.46; (2) the scan-edge census's P3 asserted STEP 1's un-narrowed precondition (8) ("any edge"), and `(?:\b(?1)|x)(a+)` carries a correct edge on a head its seed table cannot install (1,500/1,500 subjects identical vs libpcre2 10.46). P3 now asks (8)'s own seedable-head question (`seeded_heads_on`, planted both directions), and the narrowed-away population is counted as FINDING P2e.
- **asstri_report.md** — lane `asstri` (sonnet, 2026-10-07): first Linux-box `test-assertions` red = `run_wordctx_identity.sh` positive control, 5 vacuous-assertion patterns (`(?:\B|)`, `(?:\b)??`) from composition_d27.rxt agree with the knob build; CHECK-side stale population (A/B on 27455a1d^ identical), not box-dependent. New mutant-proved "vacuous assertion" bucket. No src/ change.
- `stc3_report.md` — [START-TABLE] C3 (2026-10-07, lane stc3, opus): NEXT and RECOVER read `cand_select`. `dfa_pfs[]`/`dfa_search_starts[]` are deleted into `cand_rows[]` (payloads `u.pf` = the old `DfaPf`, `u.recover.pinned`); N12's four readers go through `attempt_next_of` on `CAND_ROUTE_ATTEMPT`; fourteen `job->engine` tests read `cand_route_of` (the fifteenth is C5b's); the `prefilter`/`search-start` `--list-axes` rows project the table. Zero movers, no abi event. Re-aims: S222/S283/S284/S490 plus S495; S594/S595 re-homed onto the trace build's hit counter. §4 records seven design corrections, each with a recommendation: `dfa_select` stays for the machine-form axes, `dfa_search_start_of` is kept, the declared RECOVER route-field trace move, the held `DfaSel` sweep, and others.
- `n3_report.md` — [MEMFN-ROWCON] N3 (2026-10-07, lane n3, opus; kit only, no `src/` committed): the row-contract gate ENFORCES at define (arm walk and run walk: a failing row is declined, no row left is a refusal naming the fields via `gate_describe`) and at use (`mf_use`'s re-check refuses). Rulings made real: F1 (`s`/`n`/`lo` read at define), unstated `miss`, K-1 (`fn_ref` is a hook id, 0 UNSTATED, used on FUNC by every name-rendering row: the general mechanism, no FUNC special case), refusals name fields. The pre-check is split by handoff (`precheck`/`precheck_assign`, one form id); ofsskip's ad hoc K96 floor/miss tests are deleted, shown covered by 20 `arm_fixtures --gate` cases (a gate-off plant flips 19/20). A trace build keeps `would_decline` = "the gate moved this selection" (`DECLINED:PRED_HOLDS`, `moved_from=`). G2 quick: hook-nonident/miss-unstated/refusal-unnamed pass strict; fn_ref-unstated needs a G2 change (5 listed). pcrec without R-6 refuses exactly the N2 cells; with a scratch R-6, none. Census/identity gate/full G2/make test/mech OWED (§6).
- `admin1008_report.md` — lane admin1008 (sonnet, 2026-10-07, docs/tests only): BOILERPLATE's box facts rewritten for the Linux dev box (K54 does not apply there), the clskit checker-run wall backstop and the rxtsource W23-S7 `--dump` ceiling re-derived from measurement, tuning.md §2.32's masked-vs-engine-moving wording fixed against `emit_dfa.c`'s `kept` set (with the open code question), and admin1007's emit_sweep floor proposal answered with a recommendation instead of a build.
- `possarms21_report.md` — [ART-POSS-ARMS] REVISION 2.1 (2026-10-07, lane possarms21, opus, design + measurement, no `src/`): N1 fixed in the prototype (arm B's TEXT_FIRST), greedy-only load-bearing (477/3,964 lazy rows diverge), both arms' folds de-quadraticked (A1's own quadratic newly found), predicate frozen with two rule-level edits answered per the manager's four conditions, R-5/R-6/R-7 designed, `run_composition.sh` hook. Battery on Linux 10.46; owed items listed.
- `possbuild_report.md` — [ART-POSS-ARMS] BUILT (2026-10-07, lane possbuild, opus, with sonnet sub-lanes possbuild-pd/-cm/-rx): arms A (A0/A1) and B in `src/opt/possessify.c` per poss_arms.md rev 2.1, deny bits 50/51 (A kept/engine-selecting, B masked), `<PREFIX>_VM_POSS_ARMS`, R-5 always-on, `PCREC_MAX_POSS_REF_DEPTH`, abi 65 -> 66; the exhaustive arms possdiff, oracle cells, CLAIM-vs-MARK against the build (0 mismatches), R-6/§3.3 tripwires, sabotage S560-S565/S601-S604. Six deviations from the note with reasons (the fold relation is the seam's; B-depth's branching witness). The slot chain (make test, mech, composition, K35 census, test-axes) OWED.
- `stc4_report.md` — [START-TABLE] C4 (2026-10-07, lane stc4, opus): PRESENCE and FIRST read `cand_select`. `req_admits[]`/`req_uses[]` are deleted into `cand_rows[]` (payloads `u.admit`, `u.use`); `pcrec_req_admit_row`/`pcrec_req_use_row` project the listed rows (bool past the end); the entry slots are asked on CAND_ROUTE_DFA with a trace-build cross-route check (`cand_hit_every`, new S600); D148 Q2's `DfaSel` -> `CandSel` sweep rides C4 (S518-S521/S527 re-aimed); re-aims S462/S473. Zero movers on the light gates, no abi event; the heavy chain (full sweep, both trace orders, make test, 32 mech rows) is OWED, armed detached on `.lift`. §4 carries six design questions with recommendations (the entry route, why the sweep is C4's, `rerun_at` naming no C4 row).
- `stc5_report.md` — [START-TABLE] C5 (2026-10-07, lane stc5, opus): RETRY, BOUND, WINDOW and WIDTH read `cand_select`, so the table now decides every slot. `pcrec_reseed_rows[]`, the `VRS_*` tags and `vm_reseed_holds` are deleted into the RETRY rows (`u.reseed`, `CandReseed` in `internal.h`; `pcrec_reseed_row` projects them); the end-window clamp, root-minw test, `start_max` and `attempt_max` read their slot's row (`u.window`, `u.width`, `u.bound`), as do `<PREFIX>_END_WINDOW`/`_VM_START`/`_VM_ROOT_MINW` and `--emit-ir`'s `root-minw`; the VM reads an opaque `CandRow` through `pcrec_cand_select_vm` and typed accessors; the both-walks oracle is retired (`run_cand_oracle.sh` builds one trace compiler); `[cand-no-name-strcmp]` covers every slot (S605). Re-aims S263/S371/S441/S556, S372 re-verified. Zero movers on the light gates, C1 trace identical record-for-record, no abi event; the heavy chain (full sweep, trace vs both main orders, make test, 39 mech rows) is OWED, armed detached on `.lift`. §4: nine design questions/choices with recommendations (one selection vs no eager plan in the VM's phase order, the VM's view of the table, the WINDOW/WIDTH payloads, the edit-set amendments, the `rerun_at` gap again).
- `stc5b_report.md` — [START-TABLE] C5b (2026-10-08, lane stc5b, opus): the four BOUND restatements become BOUND READERS — P2 (both arms, each on its own route), N7's anchoring conjunct, R3 and N12's `attempt_cand` read BOUND through one selection read `cand_read`/`CAND_BOUND_ONE`; `CandNode.reads[]` is §1.3's selection DAG per route, checked in the trace build (`undeclared-read`, new S606) and by the self-check (unasked route, cycle). Re-aims S269/S274/S276/S441/S492 with intent re-verified by plant; `[cand-no-name-strcmp]` covers `cand_read`; call_graph.py reads a macro's `#define` line and computes reaches-seed as a fixpoint (both neutral on main). Zero movers on the light gates, C1 trace identical apart from the four declared BOUND-reader site keys (`trace_declared_C5b.txt`), no abi event; the heavy chain (full sweep, declared trace sweep, codegen, make test, 22 mech rows) is OWED, armed detached on `.lift`.
- `posstri_report.md` — TRIAGE of lane/possbuild's four red `make test` sections (2026-10-07, lane posstri, sonnet): all check-side, no `src/` change. cpset-structure [2b] allowlist (`possessify.c`'s `cls_polarity` interval sweep) and [3] manifest (+29 stamp line x4; `(\w+)\s+\1` frameless under arm B, possdiff-checked); rxtsource +0/+71/+590 pcre2-only; `run_size_term.sh` §9 pool gains `((a)|ab){0,17}c`; startset VM-hat manifests +70/+71 rows from `census_s1.py`. Validation chain armed detached on possbuild's SLOT_DONE + `.lift`.
- `possfin_report.md` — [ART-POSS-ARMS] closing triage (2026-10-07, lane possfin, sonnet): S602 re-classified as a DECLARED EQUIVALENT mutant (UNDETECTED, with the measured argument: the witness never walks its cycle, and the CF_DONE memo caps the planted recomputation at ~2 x depth, artifacts and census byte-identical); `build_census.py --diff` no longer needs census-mode env; census re-run 0 DIFF over the 4,132 common rows, 10 new vm->dfa default-route flips on post-r21 corpus rows (arm A, for the manager to rule); possbuild_report's final stage table (addendum 2). Validation armed detached on `.lift`.
- `posswcls_report.md` — TRIAGE of [CLS-TREE] census [5b] red on the [ART-POSS-ARMS] arms (2026-10-07, lane posswcls, opus): the four shared `A_CLASS`/`A_WCLASS` arms in `possessify.c` (`cap_index`, `text_first`, `ps_node`, `item_first`) read no set and run above the encoding lowering, so no miscompile (60,400 differential cells vs libpcre2 10.46, 0 diffs, A1/B reach read off `RX_VM_POSS_ARMS`). Each now has its own arm (the house idioms: a leaf `return`, or a loud `pcrec_wcls_misplaced` by name). 24 wide-class cells were added to possessify.rxt. The R4SUM population now compiles each pattern under its block's `encoding`/`flags`, and rxtsource was re-pinned. Full `make test` OWED.
- `r4g_report.md` — [MEMFN] R4g / M2, PF migrates into the kit (2026-10-07, lane r4g, opus): implement-then-replace, zero movers on 13 shape compiles (I1 shadow at IMPLEMENT). The kit's `memfn/src/pffind.c` (four rows with `uses`/`serves`: `pf_memchr`, `pf_memchr_bounded`, `pf_walk`, `pf_walk_bounded`), DELEG_SITES row PF, `pcrec_emit_find` as the site builder; manifest PF delegated, C12 memchr 2 -> 1 and walk-fmt deleted, C5 PF fixtures. Read §2.3: the memchr site is the search + NULL test + store (a pointer is not a FIND result), with `return 0;` and the clamp passed as pcrec's hooks. S68 (kit-side), S524, S478 re-pinned, all nine anchored rows solo DETECTED; start_table anchors re-derived. §19 row 6 NOT moved (a ruling owed). Identity gate, N2 census, make test and the full mech list OWED (§8).
- `r4gfix_report.md` — [MEMFN] R4g follow-up (2026-10-07, lane r4gfix, sonnet; kit only): fixes the blinded G2pf findings. F1: the PF rows serve ANY for `preds`/`ret_pred` (fields irrelevant to FIND), while `on_miss_leaves` stays a decline (reason commented). F2: memfn.h comments say `result` is UNSPECIFIED on a miss when `on_miss_leaves` = 1. F3: `mf_emit` selects over define|use phases, while `mf_define` stays define only. arms 138/0. Zero movers proven by the R4g landing chain's identity gate.
- `n2pool_report.md` — [MEMFN-ROWCON] census tooling (2026-10-07, lane n2pool, sonnet; probes only): `n2_census.py` runs ONE pool across all arms, with no per-arm barrier (Frank's observation: the stragglers left one compile running). It uses per-arm reorder buffers so results are byte-identical; arm jsons are written atomically when an arm's last job lands, so runs are resumable. Identity and kill-resume are proven on a small selection.
- `admin1008b_report.md` — lane admin1008b (sonnet, 2026-10-07, tooling/docs): `emit_sweep.py` runs every stream in ONE pool (stdout byte-identical to the per-stream form on four old-vs-new comparisons incl. a 130-mover run; full-population wall 1.5-2.4x faster at equal CPU), `sabotage_anchors.py` derives `rerun_at` from a commit's actual diff plus the walk-reach relation (`--step`, reproduces 14/23 of stc4's and 32/33 of stc5's judgment re-runs; differences listed), `run_cpset_structure.sh` [2b] gains a function-scoped allowance (`ALLOW_FN`, STALE controls, fixture check; posstri's rewrite at merge described), BOILERPLATE gains the never-idle-wait and mech-id rules. Full `make test` owed, armed detached.
- `n4_report.md` — [MEMFN-ROWCON] N4 (2026-10-07, lane n4, opus; tests + trace-only kit change, zero pcrec movers): `tests/memfn/rows.tsv` (13 kit rows, closed reach reasons, witness, signature, control), `row_floors.tsv` (PLACEHOLDERs, the measuring census command in its header), `make test-memfn-rows` (`run_rows.sh`/`rows_check.py`: the row set derived from an MF_TRACE build both ways, runcmp's rows against `--list-axes` and tuning.md §2.38, signatures held to witness AND control with the trace agreeing, a sibling-exclusion sweep), `REACH_DROPPED` in the trace, `n2_report.py --floors/--propose` and the census DONE line's `floors=`. No spec hunk (arms and witnessed rows are not caller-observable). Hand plants P1-P11/F0-F4 all red; the full census that pins the floors and `make test` are OWED (§8).
- `r4hprep_report.md` — [MEMFN] R4h PREP (2026-10-08, lane r4hprep, opus; kit-only, zero pcrec movers): Q-R4h-1 (a) `mf_site.count_by_caller` (MF_SITE_ABI 4 -> 5, the caller-owned ADVANCE counter, `count` made a USE by a new conditional `uses` entry, GATE_WHEN), the G3 ADVANCE hook classes CONJ/POSTFIX/EXPR_STMT (lexical, conservative), Q-G2-5 recorded ruled, memfn.h's MF_MAX_BACK comment reconciled with Q-G2-9; 2 pinned ADVANCE fixtures, 19 gate cases, rows_check check E (classes read off an MF_TRACE build), 4 plants red; 18/18 byte-identical compiles, G2 quick 45.2M/0. Identity gate, G2 full, make test, 17 mech rows OWED to the slot.
- `stc67_report.md` — [START-TABLE] C6 + C7 (2026-10-08, lane stc67, opus), the last steps of refactor A, which is COMPLETE. C6: every start axis's `--list-axes` rows project `cand_rows[]` by `list[route]` (`pcrec_cand_list_row`, `emit_cand_axis`), each row's `desc` beside it (D-3's stale text moved verbatim), `CandList.fact_deny` the listing's projection of a fact deny (§3.7), the per-axis accessors deleted; `--list-axes` byte-identical. By the manager's ruling on stc5b §4 item 1, G1/F1/R4 read through `cand_read` with each edge declared in `cand_nodes[].reads` (trace identical apart from C6's declared `attempt-next` records; S607-S610 new, S606 re-aimed). C7, the declared listing commit (NOT an abi event): D-3 corrected, the five hand-stated start axes list as `kind=list`, 19 cells declared and checked (`start_table/listing_declared_C7.tsv`, `listing_diff.py`, both directions run), spec hunk `docs/spec/registry.md` §6. Zero emitted-byte movers on the light gates; the heavy chain (sweeps, listing, trace, codegen, make test, 77 mech rows) is OWED, armed detached on `.lift`. §4: six design corrections with recommendations (the edit set's grain decides the re-aim list; a row's stamp is its slot's; fact denies stay listing data until the `landmark` column has a reader). §7 lists the plan rows gated on C7.
- `nullanch1_report.md` — [NULLABLE-ANCH] BUILD (2026-10-08, lane nullanch1, opus), abi 66 -> 67: the E1 fact `empty_admits` (`src/facts/widths.c`, the empty-path start/end anchor masks; forced at the E1 seal, held to the lowered tree and to bare nullability by `pf_check_e1`), read by `lang_nullable_declinable` in both scopes (a `${...}` pattern keeps bare nullability so F1's token holds, filed on [DEC-FALLBACK]). Movers = the predicted five exactly (ESEL declined-nullable-default 112 -> 107), full-width differential 0/58.2M, oracle-first `tests/base/nullable_anch.rxt` with two give-up -> nomatch cells, [anch] witnesses, S611-S613 DETECTED, timing and K97 (the long-match tax). Instruments in `docs/dev/optloop/nullanch/`. Full `make test`, codegen, recursion identity and 12 mech rows OWED on `.lift`.
- `advtarget_report.md` — [MEMFN] R4h FROZEN ADVANCE TARGET (2026-10-08, lane advtarget, opus; kit text + tests, zero pcrec movers): 8 fixtures (STAY fwd/rev/view, EDGE unbounded/counted fwd/rev, VMSPAN with/without `it_`) with pcrec's real hook texts and an opaque member, pinned (arms 58 -> 74 rows) and frozen verbatim under tests/memfn/pins/r4h_target/ with a `pcrec today:` trailer, run_arm_pins.sh check 8 byte-for-byte + planted control; kit decisions kept (parens, braced body, own-line counter, ULL cap); per-shape (a)/(b)/(c)/(d) delta table; 0/9 witness compiles moved.
- `decfbdes_report.md` — [DEC-FALLBACK] refactor B's DESIGN NOTE (2026-10-08, lane decfbdes, opus, design only): `docs/design/dec_fallback.md` rev 1. Four first-match tables (T1 `fit_rungs[]` extended to the one ladder keyed by the arrival label set; T2 the prefilter admission merged with the `--emit-ir` chain, F1 a visible row; T3 the collapse gate + PFLW; T4 `UNROLL_K_WHY`) plus an attribution walk for `ENGINE_SEL`, a pure no-mover. B0-B7 on A's shape; 11 derived re-aims. Findings: F-B1 (`a${v}b` lists `--engine=vm`), F-B2 (a false listing desc), F-B3, F-B4, and §4.1's split (only `pfc_rep` is drift; the nullable conjunct is a token mover). Eight questions for Frank.
- `r4h_report.md` — [MEMFN] R4h / M3 (2026-10-08, lane r4h, opus): STAY, the scan edge's two loops and VMSPAN at stride 1 migrate into the kit, implement-then-replace, ZERO MOVERS, no abi event, no kit source change (the generic ADVANCE render reproduces main's normalized text). DELEG_SITES STAY/EDGE/VMSPAN; `PcrecAdvance` + `pcrec_memfn_advance_site` with builders `stay_advance`/`edge_advance`/`vm_span_advance` beside their decisions (member = pcrec's own test text, `count_by_caller` 1 for `scan_run_length`/`it_`); `vm_emit_span_scan` split (`vm_stride_loop` = VMSTRIDE). I1 shadow 17,504 corpus compiles x 4 configs, 78,298 sites, 0 mismatches; 38/38 witness compiles byte-identical. Manifest 9/4, C12 6 rows / 8 forms (floor 6). S72/S214 (kit-side, scoped by `count_start`)/S512 re-anchored; S614-S616 new (S617 unused); anchors re-derived, all resolve. Identity gate, N2 census, G2 full, make test and the mech list OWED (§8).
- `decfbrev2_report.md` — [DEC-FALLBACK] refactor B's design note REVISION 2 (2026-10-08, lane decfbrev2, opus, design only): `docs/design/dec_fallback.md` rev 2, PROPOSED, panel-addressed, with a per-finding §R for the light D6 panel (critB2 B1, M1-M7, m1-m5; critB1 MAJOR-1..3, m1-m3). Row 0 `forcing` sits ahead of `nomem`, and the attribution walk goes back through the fired rows. The §4.1 waste fix is filed as [DEC-COLLAPSE-WASTE], with the three-way split measured. The B0/B1 instruments are designed: the emit-ir-auto stream plus `check_ir_value` rows (the B4 hard gate), a stderr+rc stream, five variants with utf8 bases, `row_reach`, the trace's post-row state, and `run_fallback_table.sh` with the observed-stamp leg the registry legs retire behind at B5. There is a 34-row sabotage plan. BUILT: the derived reader census (408 lines) and a row-reach PROTOTYPE (`docs/design/dec_fallback/reach/`, 60 runs, 0 mismatches against probes, stamps and `--emit-ir`), which gives every row a witness or an UNREACHED argument. Finding F-B5: `--pattern-esc` is ignored by `--emit-ir`/`--emit-facts`. Open for Frank: Q1, Q2, Q4(b).
- `m4_report.md` — [MEMFN] R-7 / M4 (2026-10-08, lane m4, opus): MLINE (`emit_attempt`'s `(?m)^` skip) migrates into the kit, ZERO MOVERS, no abi event. Phase A (kit-only, MF_SITE_ABI 6): Q-R7-1 a reads-below FIND's range bounded by its reads (reaches n), Q-R7-2 `MF_EMPTY_AT_N`, Q-R7-3 the LOOP_EXIT `on_miss` class the generic row never serves, row `pf_memchr_back`, fixtures, nine gate cases, run_arm_pins.sh check 9. Phase B: `PcrecFind` generalized (site id, term offset, floor; moved to gen/memfn_sites.h), DELEG_SITES MLINE, I1 shadow 21,890 compiles / 693 sites / 0 mismatches, REPLACE 26,268 corpus pairs + 33 witnesses byte-identical; manifest 10/3, C12 memchr row deleted (5 rows / 7 forms); S82/S524 re-pinned, S511 re-aimed to VMSTRIDE, S617-S619 on new mech arm `memfnarms`. G2 is RED by design until a blinded lane re-derives the reads-below range and adds an AT_N family (§7); census/identity gate/G2 full/make test/38 mech rows OWED (§8).
- `m7scope_report.md` — [MEMFN] R-8 / M7 step 1 (2026-10-08, lane m7scope, opus, READ-ONLY): N7 scoping — edit set over both encodings, boundary (kit renders the compare LOOP only; backend keeps signature, fold and failure text), vocab gap (MF_VOCAB 3: MF_OP_MISMATCH, MF_T_REF, MF_H_ON_DIFF; MF_SITE_ABI 7), overlap vs refactor B DISJOINT, utf8 caseless walk split to N7U, S513/S517 anchors move, Q-R8-1..10.
- `m6scope_report.md` — [MEMFN] R-10 / M6 step 1 (2026-10-08, lane m6scope, opus, READ-ONLY): VMSTRIDE needs no MF_VOCAB bump (generic ADVANCE over W set terms; MF_SITE_ABI 8: multi-term ADVANCE, MF_MAX_TERM >= 32, span_hi = iterations; one vm_span_advance for every stride); N6 is an engine step, not a search site — retire by ruling; overlap vs B4/B5 DISJOINT; lazy-rung rmin prefix loop is an unlisted span loop (Q-R10-7); S511 re-aim; Q-R10-1..12.
- `ttune_report.md` — [TT-JTUNE] (2026-10-08, lane ttune2, sonnet): `scripts/perfrun` and the rotation ledger for tuning `make test` parallelism by the natural process; BOILERPLATE.md's heavy-chain template now calls it.
- `decfbB1_report.md` — [DEC-FALLBACK] refactor B step B1, THE FALLBACK TRACE (2026-10-08, lane decfbB1, opus; `#ifdef PCREC_CAND_TRACE` text only, not an abi event). Five slots on C1's macros (`fallback` with the post-row state tuple, `admit`, `gate`, `stwhy`, `attrib`); the B1 gate CLEAN (0 default-build movers, every variant); the CROSS-RECORD agrees with decfb0's probes and the rev-2 prototype; `docs/design/dec_fallback/row_reach.py` and `cross_record.py`; `run_fallback_table.sh` (a) SEQUENCES; K99 filed; emit_sweep PINS re-pinned; mech S620-S626. Finding F1: the size term's restart leaks the ladder's K (refusals at lowered caps). Heavy chain armed on `.lift`.
- `decfbB0_report.md` — [DEC-FALLBACK] refactor B step B0, the INSTRUMENTS (2026-10-08, lane decfbB0, opus, with sonnet sub-lanes decfbB0a/b/c; no `src/` change). emit_sweep `--variant` (five limit variants, byte+utf8 bases, witness-checked plumbing because `--list-limits` prints the def literal), the `emit-ir-auto` and `stderr` tally streams, `VARIANT_PINS` measured in emit_sweep's own population, `--trace` per variant with trace_diff's `--order`; `docs/design/dec_fallback/attempt_hist.py` (parent vs child); the B0 gate run CLEAN (main vs branch, all cells, 0 movers). Sub-lane reports: `decfbB0a_report.md` (alloc_check W5, row 0's witness; finding: `pcrec_emit_facts` aborts on OOM in its listing renderer), `decfbB0b_report.md` (the 18+ hand-written `check_ir_value` rows, `run_fallback_table.sh` with the observed-stamp leg, `tests/lib/spec_extract.sh`), `decfbB0c_report.md` (`trace_diff.py --order`, `call_graph.py --family fallback`, `sabotage_anchors.py --edit-names/--final`). Heavy chain armed on `.lift`.
- `decfbB2_report.md` — [DEC-FALLBACK] refactor B step B2, IMPLEMENT (2026-10-08, lane decfbB2, opus; no reader switched, not an abi event). T1 `fit_rungs[]` gains rows 0-4 and the `on`/`fof`/`sets`/`cells`/`ukw`/`note`/`retries`/`repeat` columns (`fit_select` asks only rows `on` a size label; `fof` keeps `--fast-or-fail` on the size rows); T2 `pf_admits[]`, T3 `pflw_rows[]`, T4 `st_whys[]` and the attribution walk built beside the old derivations; `fit_tables_selfcheck` and §1.9's invariants; the trace build's both-derivations oracle in both orders at every arrival and token site. `run_fallback_table.sh` (d), `docs/design/dec_fallback/oracle_sweep.py`, the limits.md §8 `fof` wording, S421/S423 re-aimed, S627-S645. Finding for B4: replacing the admission flips `--emit-facts`' `used` column on backref/linked-call patterns. Heavy chain armed on `.lift`.
- `b2tri_report.md` — TRIAGE of decfbB2's light-tier cross_record red (2026-10-08, lane b2tri, opus): class (b), an instrument problem. B2's `#ifdef PCREC_CAND_TRACE` oracle lines duplicated or displaced three of `reach/build_reach.py`'s nine exact-text probe anchors, so arm (b) built nothing; arm (a) had AGREED. The three anchors were re-pinned to their untraced lines; probe text, the uniqueness assert and cross_record.py are unchanged. B2's no-new-CANDTRACE-record claim holds (identical slot counts at a29f02dd and HEAD). The report carries the solo re-run, a failing-direction plant, and the oracle_sweep/attempt_hist verdicts.
- `m7_report.md` — [MEMFN] R-8 / M7 (2026-10-08, lane m7, opus): N7, the encoding seam's byte-wise span compare LOOP, migrated into the kit at ZERO MOVERS, no abi event, no spec hunk. PREP (kit-only): MF_VOCAB 3 (MISMATCH/ON_DIFF/REF), MF_SITE_ABI 7 (fold_kind; ref/reflen/fold), `memfn/src/mismatch.c` (one renderer as two rows: generic for exact/expression folds, `mismatch_inplace` for the in-place fold), frozen targets `tests/memfn/pins/n7_target/` + C5 checks 10/11. IMPLEMENT: D58 addendum 2's keyed side table (`PcrecEncSite`), DELEG_SITES N7, shadow 43,800 compiles / 0 mismatches. REPLACE: the site token `PCREC_ENC_SITE`, N7 delegated + N7U pending, C12 span-index rows deleted, the libc_names rider, S513 re-aimed to strlen, new S666-S673 (hand-measured DETECTED); 43,800 corpus pairs / 0 movers. Findings: emit_vm.o lacked its memfn.h Makefile dependency; the K79 placeholder defeats a lexical call test; S670 moves answers no answer suite sees. G2 red until a blinded lane; slot chain in §8.
- `decfbB3_report.md` — [DEC-FALLBACK] refactor B step B3, REPLACE THE DISPATCH (2026-10-08, lane decfbB3, opus; not an abi event): the recovery point's five tests become one `fit_walk(&fs, fit_labels(&cx))`, the code-action rows a switch and every retrying row's state its `sets` cell in one routine; `fit_select`/`dropped_*` deleted, `fit_record` grows the fired record in the default build, the notes loop over fired rows. The oracle's arrival/notes checks retired; fbt (d) shrinks, (e) the hand-written drop notes and a first-rung (c) witness added. `probes_b3.py` re-anchors decfb0's probes (attempt_hist `--parent-patches`), the prototype's probes re-anchored. S253/S259 re-aimed (S-F1 is an equivalent mutant), S646-S651 new, S633's B3 detector gap found and fixed. Light tier and heavy chain armed detached.
- `s670cell_report.md` — answer detector for sabotage S670 (2026-10-08, lane s670cell): caseless.rxt (generated) +2 blocks and caseless_ucp.rxt (UCP byte + utf8) +6 blocks where a caseless backreference span runs past the subject end, libpcre2 10.46 expectations; PASS clean, caseless.rxt 14 and caseless_ucp.rxt 54 cases fail under the hand-applied plant; rxtsource census re-pinned (+8 blocks, +51 lines).
- `m6_report.md` — [MEMFN] R-10 / M6 cut to VMSTRIDE (2026-10-08, lane m6, opus): the VM span scan at stride > 1 migrated into the kit at ZERO MOVERS, no pcrec abi event, no spec hunk, NO MF_VOCAB bump. PREP (kit-only): MF_SITE_ABI 8 (the strided ADVANCE: W REQUIRED SET terms at offsets 0..W-1, Q-G2-9 relaxed on ADVANCE only; MF_MAX_TERM 32; kit-owned reads `s[cursor + i]`; span_hi in iterations), gate fields `stride`/`cursor`, K1 `mf_ref_skip_blocks`, frozen targets `tests/memfn/pins/m6_target/` + C5 checks 12/13. IMPLEMENT: `PcrecAdvance.stride` stated by every builder, ONE `vm_span_advance`, DELEG_SITES VMSTRIDE, shadow 62,216 compiles / 1,477 sites (strides 2..32) / 0 mismatches. REPLACE: `vm_stride_loop` deleted, VMSTRIDE delegated + the lazy rmin prefix listed as VMLAZY (pending, Q-R10-7), C12 walk-open out / span-count in, S511/S526 re-aimed, S676-S678 S680-S685 hand-measured DETECTED, 62,216 corpus pairs / 0 movers. N6 untouched (Frank's Q-R10-1). Slot chain in §8.
- `decfbB4_report.md` — [DEC-FALLBACK] refactor B step B4, REPLACE THE ADMISSION (2026-10-08, lane decfbB4, opus; not an abi event): `prefilter_decision` walks T2 and writes `fit.pf_admit`, the verdict and the declined-nullable flags from the row; `lang_nullable_declinable` and both ternaries deleted, row 3 is F1's holder; the `--emit-ir` `prefilter` line lists the row's `list`/`note` cells (the chain's prose moved verbatim). The admission's nullability fact stays asked up front (decfbB2 finding 7 is wider than rows 1-2: `empty_admits` has no other asker). The oracle's admit/admit-listing checks retired; fbt (d) 191 -> 164. Re-aims S102 S165 S216 S272 S612 plus S625/S640 (derived) and S176 (`--step` calls it a re-run; its old plant is a no-op at B4). `state_readers.sh`'s existence check was fail-open on comments (fixed). Light tier armed on `.go-light`, heavy chain on `.lift`.
- `m7fix_report.md` — the four defects M7's landing chain found, fixed (2026-10-08, lane m7fix, opus; light work only): `mismatch_inplace`'s `applies` states its shape (it returned 1, so the gate moved every generic selection: 7,726,522 census would-declines at zero movers; 0 movers over 43,870 pairs, G2 quick 0 failed with the row chosen 2,670 >= 2,403); the N2 census's zero rules enforced (rc 5) and its report blaming the DECLINED row (`moved_from`), plus a sample runner `tests/memfn/run_n2_sample.sh`, mech arm `n2sample` and row S668 (hand-measured red/green); S512's POP re-pinned to `C17_ROW_FLOOR=14`; the startset VM manifests +8/+8 for s670cell's blocks (bench rows deliberately not refreshed). The solo mech rows and the slot's full runs are listed in §5/§6.
- `decfbB5_report.md` — [DEC-FALLBACK] refactor B step B5, REPLACE THE TOKEN DERIVATIONS (2026-10-08, lane decfbB5, opus; not an abi event): `esel_of` returns the attribution walk (premise check kept), the collapse gate walks T3, `UNROLL_K_WHY` is T4's, `VM_PREFILTER_WHY` is the fired row's `pfwhy` cell; the four ternaries/tests, the write-only `prefilter_declined_nullable{,_default}`, the both-derivations oracle, fbt (d) and `oracle_sweep.py` deleted; the registry's two source legs retired in the ternary's own commit (pin 214 -> 210) behind fbt (b). fbt (a) gains `trace_sane` (the invariants' in-suite check, red-tested); `FB_ROOTS` gains the token walks + `st_whys` (family 86 -> 98, the parent identical under the same roots). Spot identity 132/132 default + trace; re-aims S238 S422 S626; 71 mech rows. Light tier armed on `.go-light`, heavy chain on `.lift`.
- `decfbB6_report.md` — [DEC-FALLBACK] refactor B step B6, THE LISTING READS THE TABLES (2026-10-08, lane decfbB6, sonnet; not an abi event, `--list-axes` byte-identical). `engine-route`, `size-term` and `prefilter-lang` project an `axlist` column on T1-T4 (`FbList` cells holding today's order, name and desc verbatim; B7 corrects the wrong ones) through `pcrec_fb_list_row`/`emit_fb_axis`; `forced`/`selected` have no row and sit in `esel_ends[]`. Re-aims S627 S640 S642 S644; five-stream sweep 0 movers; heavy chain armed on `.lift`.
- `r9d_report.md` — [MEMFN] R-9, the R4e′ DESIGN PASS (2026-10-08, lane r9d, opus, design only, D147 addendum 11): integration.md REVISION 4.9 (§R4.9). SCAN_ROWS is the kit's own form tables, with SIMD rows that declare a layer, a `levels.def` ISA level and their own deny. Under the floor rule, a SIMD rendering is the SIMD-off rendering plus guarded text (C18, by the preprocessor). The section also covers: the derived short-span reach; the filed run-time cascade; the verdict regime (core plus idle SMT sibling, same-`-march` comparator, one binary per arm, a placement control); the per-row bar, with C19 re-opening on scalar changes; and batch 1 (the pre-check composite's window run with no lead, `vrun-w32`/`vrun-w16`). Seven findings in R-1 lead with F-R9-1: its 16 B column ran the scalar path in every cell. Q-R9-1..8 were for Frank (all of Q-R9-1..11 are now RULED, D155 and addendum 1), RQ-1..5 for main. **Revised the same day after the D6 panel r9** (report section "Revision after panel r9"): a zero-mover FUNC-body seam `fn_rows[]` (BODY/PREFIX slots) precedes batch 1; one kit walk and one deny carrier; neutrality to pcrec's length decisions by construction; a two-tier regime (D144 addendum 4: official verdicts are pcrec-bench runs on each targeted box) with the bench submission; Q-R9-1 resolved, Q-R9-9 new; a 43-id completeness table.
- `decfbB7_report.md` — [DEC-FALLBACK] refactor B step B7, THE DECLARED LISTING COMMIT (2026-10-09, lane decfbB7, sonnet; not an abi event). The `--list-axes` text moves by exactly `docs/design/dec_fallback/listing_declared_B7.tsv`: engine-route order swap, `kind=list` on three axes, F-B2/size-cap-retry descs, T1/T2 listed as `fallback`/`prefilter-admit`. Carries the bench inbox note text.
- `w5fix_report.md` — alloc_check W5 reaches its arm robustly (2026-10-09, lane w5fix): the witness pattern `(?:a?){N}` is chosen by measurement from an ordered candidate list, not pinned to one boundary-lucky N; K35 floor unchanged
- `k100_report.md` — K100 + K98 FIXED (2026-10-09, lane k100, opus; no abi event). K100: a restarting fallback row's `sets.restart` routine also restores the caller's unroll K (`user_unroll_k`), so a restarted size term re-runs its ladder; regression `run_size_term.sh` §10 (lowsize reference compiler, red 34/1 before the fix, 38/0 after), S696; the K entry's second witness was wrong (`--tune=min-size`'s 40,000 threshold sits above the variant's 30,000 code cap). K98: `main` decodes `--pattern-esc` once above every mode (`cli_dispatch`), so `--emit-ir`/`--emit-facts`/`--count-groups` read the decoded pattern; nine `tests/cli` checks, `cli.md` hunk. Heavy chain (make test, emit_sweep plain/lowsize/lowboth, 16 mech rows) armed on `.lift`.
- `r4e0_report.md` — [MEMFN] R-11 step R4e′.0, THE FUNC-BODY SEAM (2026-10-09, lane r4e0, opus; kit-only, ZERO MOVERS, no abi event): `fn_rows[]` in `memfn/src/ofsskip.c` (BODY `fn-pair` above its floor `fn-memchr`, today's two bodies verbatim; PREFIX born empty), `ofs_fn_define` as the seam (BODY then PREFIX, text order PREFIX helpers / head / BODY loop), and ONE shared walk `kit_walk` (`memfn/src/compose.c`) for the arms, the run compare and `fn_rows[]`; trace table `fn`, reach registry 16 -> 32; rows.tsv/row_floors.tsv gain the two rows (g2 floors measured, pcrec floors owed to the census); S454/S570 re-aimed, S686-S689 new; anchor maps regenerated by script. Light gates clean (sample emit_sweep 0 movers on every stream, G2 quick 0 failed, codegen 15/15); the slot chain (identity gate, N2 census, G2 full, make test, 52 mech rows) is §6. §2.1 lists the deviations, including the open trace word for an empty PREFIX outcome.
- `decattr_report.md` — [DEC-VAR-ATTRIB] + [DEC-COLLAPSE-WASTE] (2026-10-09, lane decattr, opus), ONE abi event 68 -> 69. T2: `var-nullable` deleted (F1: `${...}` stamps `selected`), `var` a construct row listing `no-variable` (F-B1; moved to row 3, a flagged deviation), `size-dropped` listing `no-size-cap` (§4.5). T1 rows 3 and 6 ask `fit_collapse_can_help` (form (a): classes (i)/(ii) no longer offered; every differing compile 3 -> 2 attempts; `(\p{Xwd})` ×1.42 compile CPU). Mover manifest (`docs/design/dec_fallback/collapse_waste/`, all declared shapes), listing manifest `listing_declared_decattr.tsv`, S697/S698 new, five re-aims. Heavy chain armed on `.lift`.
- `r4e0b_report.md` — [MEMFN] R-11 step R4e′.0b, THE ROUTING (2026-10-09, lane r4e0b, opus; a pcrec abi event, 69 -> 70, the manager's number, 69 another lane's): every offset-skip/pre-check FUNC's loop moves under `<fn>__body` and the FUNC becomes the one-call selector (`fn_head`/`fn_selector`, D155 item 6 + addendum 1); no deny (the floor shape, with citation). ONE abi commit with every reader by grep (§3), including the new class of readers that extracted the FUNC's loop by name. G1 (`docs/design/memfn/probes/r4e0b/`): text exact on 3,334 routed artifact-streams; +121 + 2·len(name) + tables per FUNC; assembly NOT identical on 326 of 2,452 movers (utf8 K50 guard epilogue, byte block order); timing of those null. New C11 routing leg (`tests/memfn/routing_shape.py`), S690-S695 DETECTED. Slot chain §7.
- `r12scope_report.md` — [MEMFN] R-12, READ-ONLY scoping of the last two `pending` sites (2026-10-09, lane r12scope, opus). VMLAZY: migrate by re-expression into the existing VMSPAN/VMSTRIDE ADVANCE plus the rung's own reach test (no `MF_VOCAB`/`MF_SITE_ABI` move; advnorm-shaped normalize, then a zero-mover REPLACE). N7U: retire by ruling on a byte-domain criterion (the migrate contract, `MF_VOCAB` 4, is priced). Finding: `$_valid_upto`'s ASCII SWAR skip is an unlisted byte-domain site (Q-R12-5). Overlap with R-13, ordering vs R4j, S706-S715 budget, Q-R12-1..7.
- `vmlazy_report.md` — [MEMFN] R-12's VMLAZY build (2026-10-09, lane vmlazy, opus): NORMALIZE (pcrec abi 70 -> 72; 71 is RQ-3's) re-spells the VM cursor rung's lazy rmin prefix as the span scan capped at rmin plus the rung's reach test (`vm_span_reach`, shared with the greedy arm); REPLACE (zero movers) routes it through VMSPAN/VMSTRIDE (`vm_emit_span_scan` takes the cap) and DELETES the VMLAZY row; VALID (zero movers) lists `$_valid_upto`'s ASCII SWAR skip `pending` with a vocabulary re-sweep (no third site). G1 (`docs/design/memfn/probes/vmlazy/`): movers by id = the lazy-prefix artifacts only (40/122/39/106 per stream, 0 OTHER, 0 entry-shape movers), assembly moves on all 307, timing null within noise; S706-S710, S712 new, S685 retired (declared UNREACHED), S680/S693 re-aimed. Slot chain §8.
- `n7uret_report.md` — [MEMFN] R-12 N7U retired (2026-10-09, lane n7uret, sonnet, light): manifest row N7U, the `span-decode` vocab line and its C12 row deleted (C17 floor 14 -> 13, C12 floor 2 -> 1), S512 re-pinned, comment/prose retirements; memfn checks + strict green, S511/S512 DETECTED; decisions.md D58 add. 2 revisit close owed to main.
- `vmlmerge_report.md` — [MEMFN] R-12 VMLAZY landing prep (2026-10-09, lane vmlmerge, opus, light): main's RQ-3 (abi 71) merged under VMLAZY's 72, readers by grep, S693 AFTER 71 (DETECTED solo), FILEPIN self-pinned; 12 light suites green, `test-recursion-identity` RED on (A) (the lazy-prefix movers re-spell the VM program region; needs an eighth-exception ruling), emit_sweep lowered-cap tallies may move by 1 (owed at the slot); its "§ recursion-identity bucket (lane vmlrid)" section builds that exception (R1: `lazy_prefix_rewrite`, the eighth named exception, census + set equality per axis, planted control, S711) and records the gate's re-run verdict.
- `revdes_report.md` — [OPT-REVEND] DESIGN + HAND-TWIN (2026-10-09, lane revdes, opus; design only, nothing under `src/`): `docs/design/revend.md` (one WINDOW-slot row `rev-end` handing `LOWER = s*`, the artifact's own reverse machine seeded at `n`/`n-1`, a new fact `end_pin`, `-fno-rev-end`; utf8 discharges K49/K50 by construction; subsumes W1 on the DFA route, Q1) and `studies/revend_twin/` (43 patterns, 0 twin disagreements over 755,385 cells + find-all, libpcre2 agreeing except K74; two sabotage controls red; 1 MiB tails x10^3-x10^5). Carries the bench predictions table for O-91 ask (2), three questions for Frank, three bench-only questions, and the 7 sabotage ids owed.
- `rq3_report.md` — [MEMFN] RQ-3 (2026-10-09, lane rq3, opus), abi 69 -> 71 on its branch, landed as 70 -> 71 on R4e′.0b: SIMD bytes neutral to every length decision (the bracket + decision view in `core/sb.c`: the knee/VM_PROGRAM_BYTES, the caps/size term/ladder and quoted figures, the ladder trial abort; reader census by grep with file:line), reported (`<PREFIX>_SIMD_GUARDED_BYTES`, fixed-width hex because the stamp is itself measured), checked with no cap (`make test-memfn-guarded`: stamped <= Σ row bounds, a `-DPCREC_SIMD_WITNESS` build's arithmetic and neutrality), S699-S703 DETECTED. Kit gap: `mf_sink` has no `simd_open`/`simd_close` members yet. Heavy chain armed on `.lift`.
- `r13_report.md` — [MEMFN] R-13, R4e′ BATCH 1 (2026-10-09, lane r13, opus): the first SIMD rows `vrun-w32`/`vrun-w16` as PREFIX rows of `fn_rows[]` over `fn-pair` (guarded per-level helpers + the D155 selector chain), CANDIDATE, `-fmemfn-simd` OFF by default, NO pcrec abi event (SIMD-off sweep 0 artifact movers). `mf_sink.simd_open/_close` (MF_SITE_ABI 10, renumbered from 9 after RQ-2) wired to RQ-3; levels.def/`mf_levels()`; the walk's `--memfn=` deny; `policy` a bit-set gate field; G2's SIMD family (`memfn/tests/run_g2_simd.py`); C18's four legs + guard lint + C9-x86 (`make test-memfn-simdfloor`); `simd_accept.tsv` + check F; S716-S730. KA-only filter until RQ-2 (§3 item 2); OWED list §8.
- `revrev_report.md` — [OPT-REVEND] design REVISION 2 + the deciding timing (2026-10-09, lane revrev, opus; design only, nothing under `src/`): form C (walk-only) primary, the panel's X1-X13 dispositions, identity of forms C/A/B over 74 patterns (0 twin diffs), five controls red, four-arm interleaved timing (C fastest on every matching cell bar the tie; beats W1 on all 47 bounded cells, so Q1 collapses), the bench predictions table, 16 sabotage ids and the reader list.
- `u8pick0_report.md` — [U8-PICK] STEP 0, the two-artifact twin (2026-10-09, lane u8pick0, sonnet; measurement only, nothing under `src/`): the bench's 12 `lit-*` utf8 cells compiled `-e byte` vs `-e utf8` and timed on the bench's regenerated subjects (sha-checked), 15 interleaved pinned passes, answer identity 0 diffs. `lit-sharp-s` is a utf8-only PICK DEFECT (x6.3 vs the byte twin: the utf8 NONE rate picks `e`); `lit-offset-at-head` and `lit-1ch-4b` are pick defects in BOTH encodings (x7.3 / x2.9 against a scratch structural UTF-8 prior); cyr-run, 1ch-3b, nfc-pair, mixed-ascii are not pick cells; the remodel overlap ([TIE-ALIGN], landmark pick) explains no cell. Carries the fix sketch (a `cpfreq` utf8 block in `default.rxt`, an abi event), bench-pin calibration (P arm) and four bench-only questions. Instruments in `studies/u8pick_twin/`.
- `locfin_report.md` — D156 LOCATE × FINISH DESIGN (2026-10-09, lane locfin, opus; design only, nothing under `src/`): `docs/design/locate_finish.md` (six typed locator results with `CAND` added to D156's list, six finishers, obligations O1-O10, posture derived per pair; LOCATE and FINISH as two new slots of the one `cand_rows[]`; REVEND as a LOCATE row with E13 withdrawn, its tie table as FINISH rows, stage 2 NEUTRAL but FILED; the backreference relaxed-reverse locator; build L0-L5) and the census `studies/locate_finish/` (every artifact in one of eleven today's pairs; stage 2 0 bench / 13 corpus; findings F-1..F-6). Six questions for Frank; a FULL D6 panel is next.
- `walksurvey_report.md` — the GRATUITOUS-WALK SURVEY (2026-10-09, lane walksurvey, opus; survey + measurement only, nothing under `src/`): per-phase subject-load instrument over every bench cell and corpus block, twelve classes ranked by bench impact; headline K4 (reverse pass re-deriving a landed start, 51% of bench patterns, twins −20..−42%) + K3 sibling, the K5 latent quadratic in the folded required-run gate (~200x off-bench), filing suggestions F1-F4. Doc `docs/dev/walk_survey.md`, data `studies/walk_survey/`.
- `encinv_report.md` — ENCODING DATA INVENTORY + LAYOUT PROPOSAL (2026-10-09, lane encinv, opus; nothing under `src/`/`tests/`/`docs/spec/` moved): `docs/design/encoding_data_layout.md`. Every encoding-keyed data set is listed with file:line consumers. Most of it turns out to be code-point (repertoire) data. The diagnosis: there are two per-encoding registries (`lower_ops[]` restates `onebyte_max`, so the third-encoding recipe is false), five capability inferences assume ASCII-compatibility, two match-time fold-table mechanisms exist, the encoder lives in the shared file (the `core/findings.c -> enc/enc.h` back-edge, measured), and a third encoding touches 15 places, 9 of them avoidable. The proposal keys each data set by content axis and makes `PcrecEnc` the manifest. It also covers eight no-mover steps (E8 is spec-moving), [U8-PICK]'s utf8 prior as a `cpfreq` block in `default.rxt` (the chain terminal does not follow its own `include`, measured), and six questions for Frank.
- `locfin2_report.md` — D156 LOCATE × FINISH REVISION 2 (2026-10-09, lane locfin2, opus; design only, nothing under `src/`): `docs/design/locate_finish.md` rev 2 applies the full D6 panel (38 ids, §R2 table): the result is a product type (`CAND` = `LOWER`, `CT_WINDOW` deleted, a boundary projection for superset bodies), FINISH = four actions × a DFA/VM hat folding `dfa_matches[]`, totality on (locator route, finisher route), relocate to the fallback row with a progress check, posture as derived classification + declared contract with a give-up differential; `where_to_start.md` §2.2 corrected (E1, gate G4); census controls C4 and two-sided C3 (0 disagreements); L0's re-aims derived from `studies/locate_finish/l0_edit_set.tsv` (6 re-aim / 18 re-run). Seven questions for Frank.
- `locfin21_report.md` — D156 LOCATE × FINISH REVISION 2.1 (2026-10-09, lane locfin21, opus; design only, nothing under `src/`): `docs/design/locate_finish.md` rev 2.1 applies the re-check (27 ids, §R2.1 table): a PATH derivation (§2.7: rows declare `.needs`, membership = needs ∩ built, every machine/slot reader reads it) moves into L0 ahead of the `dfa_matches[]` fold (fixes LR-S1's NO-ROW blocker on 1,231 hybrids; rev 2's L2.0 absorbed; the off-path stamp rule generated at L2.1, D-2 its first cell); FINISH = four rows with route hats and machine availability; `(I, e, D)` keyed on `CT_*`; an erasure record; G4 a closed predicate in both notes; GIVEUP1 direction-checked with W1's witness constructed; `[START-LANDING]` placed in RECOVER. Census control C5 (membership vs text, 0 / 5,355); edit set 55 entries, 8 re-aim / 35 re-run derived. §8 restated with both critics' judgments.
- `lfl0_report.md` — [OPT-REVEND] L0 BUILT (2026-10-09, lane lfl0, opus): locate_finish.md rev 2.1's no-mover L0. It has three commits plus follow-ups:
  - LOCATE/FINISH slots, LOCATE `empty`/`composite`, and §2.7's PATH derivation (rows declare `needs`; members = needs ∩ built, read by every membership reader; quiet in the trace build);
  - `dfa_matches[]` folded into FINISH `verify-at`/`search-from`, with CT_* hands, the meet `caller ⊓ body`, the NEEDS half and the `match` listing as a table projection;
  - `.giveup` deleted, `.contract`, `Nfa.erased`, and the boundary projection at `mrl_win`.

  Evidence: 0 emit_sweep movers at every commit, every stream, arm and variant; trace SET gate clean (records floors re-pinned); census C1-C5 + C5-L0/C6/C7 at 0. Spec hunk LR-S10 (match_api.md + tuning.md). The 8 re-aims are mech DETECTED. Ten new rows are plant-validated (ids per the report). Heavy chain OWED on `.lift`.

- `lfltri_report.md` — TRIAGE of lfl0's red `test-registry` (2026-10-09, lane lfltri, sonnet): one failing check, `limits_check.sh` `[code]` (the D107 scan) on `enum { CAND_FIN_REPORT = 1, ... }` at `src/gen/emit_dfa.c`; class (b), a legitimate disposition for a no-mover, fixed with a NON-LIMIT allowlist entry and its reason (no src, spec or pin change; the registry guard's 37 is unchanged). Carries the chain's remaining verdicts, the light re-validation, a trial merge against main (one conflict, `docs/spec/match_api.md`, resolution described; `test-spec-history` 64/0 after) and what the manager owes (a post-merge battery, not a full re-run on lfl0's tip).
- `landdes_report.md` — `[START-LANDING]` DESIGN + HAND-TWIN (2026-10-09, lane landdes, opus; design only, nothing under `src/`): `docs/design/start_landing.md` (RECOVER rows `end-minus-width` and `landing` ahead of `reverse-pass`, each proved identical to today's reverse-pass start per call; the one-character fact Λ owned by `src/facts/kset.c`, the tolerant-utf8 first-character guard, the excursion condition FILED at ≤ 0.58 ms; RECOVER asks gain FINISH's `hand` so `rev-end`'s speculative end takes neither row) and `studies/start_landing/` (310 bench rows twinned per call, 0 differences; seven failing controls; timing −29..−42%; predictions). Five questions for Frank, findings F-L1..F-L5.
- `landrev_report.md` — `[START-LANDING]` REVISION 2 (2026-10-09, lane landrev, opus; design + hand-twin only, nothing under `src/`): `docs/design/start_landing.md` rev 2 applies the D6 panel (24 ids, §R2). The utf8 guard becomes SL-G1's POST-LOOP SKIP (proof in full, §2.5.2), twinned in assert mode beside Fix A on an extended ill-formed pool (0 differences each over 98.3 M cells), timed linear on six hostile 1 MiB subjects where revision 1's restart is quadratic (2.99 s / 4.67 s at 64 KiB), and picked by measurement on well-formed text; a standing 10 s hostile cell. Λ stated over `start_cls`/`onebyte_max`, Λ.2 an assertion implied by K50-NULLGATE's checked omission; the width is `[bmin, bmax]` from the one frontier iterator; the hand as product masks; the edit set, sabotage re-aims and readers DERIVED (`edit_set.tsv` + `sabotage_anchors.py`, `readers.sh`, `witness_movers.py`); the standing gate `run_start_landing.sh`; candidates U1/U2 with triggers; §9 restated. `locate_finish.md` L2.2 gains an `[r2-landing]` note.
- `rq2_report.md` — [MEMFN] RQ-2 / D157 (2026-10-09, lane rq2, opus; `MF_SITE_ABI` 8 -> 9, a kit contract event; no pcrec abi event): `mf_pred` gains, appended last, the position ranking as FACTS — `rank_n` (0 = no facts), `rank_pos[MF_RANK_MAX]` (the RUN term's offsets ordered by pcrec's prior rate, lowest first, ties to the higher offset) and `rank_ppm[MF_RANK_MAX]` (each one's rate); `MF_RANK_MAX` 32 derived from `PCREC_MAX_REQ_RUN_SCAN` (`_Static_assert`ed, never truncated; corpus longest PRE 32 / OFS 8). Reader `pcrec_find_run_rank` (src/core/findings.c), builder `ofs_pred_rank` (emit_dfa.c); pcrec's own pick is unchanged and no selection rule over the ranking is pcrec's. `make test-memfn-rank` (a `-DPCREC_RANK_PROBE` build vs an independent brute force over the whole corpus, K35 floors), mech arm `rank`, plants red, sabotage rows S731-S737 (written by lane rq2land, see the report's addendum, which also carries the lowsize/lowboth variant re-pin cause). §0 records the path: a first build (`plan_pos2`), main's HOLD, then D157. Zero movers SIMD-off and SIMD-on. Heavy chain armed on `.lift`.
- `rankuse_report.md` — [MEMFN] R-13 follow-up, THE KIT READS RQ-2's RANKING (2026-10-09, lane rankuse, opus; no pcrec abi event, SIMD-off byte-identical): the vrun rows' candidate mask ANDs a second position KB = the first ranked position (`mf_pred.rank_pos`) other than KA, KA alone where the ranking states none; WHICH derived from the order (rates never read), HOW MANY two as an `UNMEASURED DEFAULT` with its deny `--memfn=no-vrun-kb` (registry floor 3), DISTANCE none beyond KB != KA (derived for correctness). `compose.c`'s `rank_ok` refuses a malformed ranking; guarded bounds re-measured 2,700/2,800; G2's SIMD family states generated rankings (seven modes, ties, junk past rank_n, malformed copies) and holds the rendered loads to the rule; S750-S754; the RQ-4 timing question (DEFAULT vs KB-DENY vs OFF) stated exactly.
- `specclean_report.md` — [SPEC-CLEAN] (2026-10-09, lane specclean, opus): `docs/spec/match_api.md` rewritten FACTS-ONLY (5,807 → 3,140 lines, 151 anchors, encodings/positions gathered into a new §9). Its history went to `docs/dev/history/match_api_record.md` and its `abi` change log to `docs/dev/history/abi_changelog.md` (a ruling is asked: D76 [REVW.A1] had named §6 the log's home). The claims ledger `studies/specclean/claims.tsv` maps 2,187 claims with 0 unmapped. The lane found 22 doc defects against the code, among them a §2 "verbatim" block missing `rx_var`, `<PREFIX>_BT_FRAMES` (never emitted), `pcrec_options` short five members, and three false stamp claims. 1,356 citations were logged and 429 re-pointed. The spec extractors now anchor on `<!-- value-set: RX_X -->` markers. `make test-spec-history` flags history in docs/spec/*.md against an allowlist and a known-debt baseline, with a pending sabotage row whose S-id is unallocated. The report also has the per-doc history-density survey.
- `specnum_report.md` — [SPEC-CLEAN] numbering (2026-10-09, lane specnum, sonnet): `docs/spec/match_api.md` gets permanent hierarchical numbers for its 54 sections and 379 paragraphs (`§3.1.3`, `§6.3.4¶11`; `¶` rather than a dot because a section can hold both subsections and paragraphs), a generated table of contents (`scripts/spec_toc.py`, 17-check self-test), and the checks in `tests/spec_history/spec_cites.py` (numbering well-formed, contents current, no dangling `match_api.md §N` anywhere in the tree, no line-number citation left; 64 checks, was 55). The 151 specclean anchors are replaced by number-derived ones; 291 citation lines in 127 files were re-pointed (`studies/specnum/`). S748 landed; a second row (the dangling-citation plant) is drafted and needs an id. The rule is in docs/spec/CLAUDE.md for other spec docs to adopt. Full `make test` and S748's mech run OWED (detached chain, trailer in the report).
- `spectri_report.md` — triage of lane specnum's red `test-spec-history` (2026-10-09, sonnet): both failures were `specnum_report.md` quoting the check's own planted citations as literals (dangling-number and line-number forms) which the tree-wide citation scan read as real; fixed by rewording the report, no allowance or pin changed. Section re-run 64/0, spec_toc self-test 17/0; no full `make test` owed for these fixes alone.
- `planaudit_report.md` — stale STATE:started audit (2026-10-10, lane planaudit, sonnet): 1 row closed ([ART-POSS-ARMS]), 5 retagged, 1 UNCLEAR ([OPT-VMSEED]), 4 accurate; table of evidence per row.
- `specreg_report.md` — [SPEC-CLEAN] registry.md and table_contract.md facts-only and numbered (2026-10-10, lane specreg, sonnet): 720 -> 208 and 174 -> 127 lines, marker lines 63 -> 0 and 13 -> 0, history frozen in `docs/dev/history/{registry,table_contract}_record.md`, the old registry section numbers kept so existing citations resolve, 15 line citations and the rule-prose citations re-pointed to numbers, baseline rows removed, cite floors set. Carries the claims ledgers, 17 code-wins disagreements (counts, the module roster, force-bit axes, family `built` rule, definitions tags) and four open questions.
- `speclim_report.md` — [SPEC-CLEAN] limits.md and cli.md facts-only and numbered (2026-10-10, lane speclim, sonnet): old section numbers kept so existing citations resolve, history frozen in `docs/dev/history/{limits,cli}_record.md`, claims ledgers, the code-wins list, line citations re-pointed, baseline rows removed and cite floors set.
- `specsmall_report.md` — [SPEC-CLEAN] facts_listing.md, ir_listing.md and findings.md facts-only and numbered, plus the `-i` --help wording and the tests/registry/CLAUDE.md row-count note (2026-10-10, lane specsmall, sonnet): old section numbers kept (findings section 3a included), history frozen in `docs/dev/history/{facts_listing,ir_listing,findings}_record.md`, claims ledgers, the code-wins list, citations re-pointed, baseline rows removed and cite floors set.
- `specrxt_report.md` — [SPEC-CLEAN] rxt_format.md facts-only and numbered (2026-10-10, lane specrxt, sonnet): the `.rxt` format and driver protocol numbered into sections 1-6, history frozen in `docs/dev/history/rxt_format_record.md`, 17 code-wins corrections (block `description |`, repeated `budget` fields, operative `features only`, the `oracle` grammar and `oracle none`, the example's failing case, the driver's `[var...]` arguments and more), claims ledger, 61 line citations re-pointed, baseline rows removed and the cite floor set.
- `spectune_report.md` — [SPEC-CLEAN] tuning.md facts-only and numbered (2026-10-10, lane spectune, opus): 4,336 -> 1,182 lines, every section number kept (§2.1-§2.45 included), history frozen whole in `docs/dev/history/tuning_record.md`, claims ledger `studies/spectune/claims.tsv` (434 units), 16 code-wins corrections, dangling and line citations re-pointed, the facts-why and spec_cites readers re-pinned, baseline rows removed and the cite floor set.
- `lflaxtri_report.md` — triage of lfl0's test-axes AXIS FAIL lines (2026-10-10, lane lflaxtri, sonnet): three cases (nullable_anch.rxt:48/:67, composition_d27.rxt:8336), all byte-identical on main and lfl0 — missing GIVEUP1_ALLOWANCE rows for corpus cells newer than the last whole-corpus sweep, not regressions; the proposed rows landed on main as Group H.
- `rev2corp_report.md` — [OPT-REVEND] stage-2 correctness corpus (2026-10-10, lane rev2corp, sonnet): tests/revend/stage2_captures.rxt, 119 capture-bearing end-pinned blocks (families A-N mapped to locate_finish.md risks), libpcre2 10.46 oracle-first with an independent re-verifier; green on default and --engine=vm before the build exists.
- `rxtread_report.md` — [RXT-READERS] (2026-10-10, lane rxtread, sonnet): the three .rxt readers agree on one grammar for `oracle` (defname engine ids, `oracle none <reason>` at block scope) and `var`/`var-unset` (malformed lines refused value-shape); census, 7 three-leg fixtures, two B/C gaps found by the fixtures and fixed.
- `sstri_report.md` — triage of main's test-startset red at 660973bf (2026-10-10, lane sstri, sonnet): stale mover manifests only; rev2corp's stage2_captures.rxt movers pinned (+1 auto, +84 forced, +1 dfa), not lfl0
- `revbuild_report.md` — [OPT-REVEND] L1 + L2 with stage 2 folded in, BUILT (2026-10-10, lane revbuild, opus), abi 72 -> 73 (on R-12's 72): the `end_pin` fact and the parameterized reverse block (L1, no mover); the generated stamp rule (L2.1, 638 movers, all `DFA_START` -> `attempt-start`); LOCATE row `rev-end` with its tie arms, FIN1 `nomatch`, the deference (L2.2, 274 movers); the walk inside exact VM hybrids (stage 2, 89 of 119 `stage2_captures.rxt` blocks move). Window twin 0 differences, E-VR 0 on 101 exact hybrids; answer net `tests/assertions/rev_end.rxt`; S758-S781 all DETECTED. Read §4 item 1: LR-S12's ladder clause needed the anchored drop read by the row's fired bit, not the ladder's ordinal.
- `revtri_report.md` — TRIAGE of lane/revbuild's five red `make test` sections (2026-10-10, lane revtri, opus): no answer regression. The utf8 cells of rev_end.rxt were mis-scored by two byte-only verifiers (verify_pcre2.py now skips non-byte `encoding` blocks; the expansion driver gains rule Q7, pins re-derived as DELTA 4). run_premul_table.sh learns the rev-end walk's scan marker. Two cand-oracle witnesses were re-aimed or added for stage 2. The K50 manifest was re-derived for the rev-end walk's undeclared axis-C view form, from a full-population delta against main. Finding: main's own full-population DD12a(i) does not match the manifest (pre-existing).
- `revfloor_report.md` — [OPT-REVEND] form-census floor re-derivation (2026-10-10, lane revfloor, sonnet): `run_form_census.sh`'s `run-pinned-bounded` floor was crossed (20 -> 9, floor 12) by lane/revbuild. A per-pattern A/B of all 4,643 corpus patterns (main a15fb77b vs lane/revtri) names the 11 that left: every one is end-pinned (`$`, `\z`, `\Z`) and now stamps `RX_DFA_SCAN "rev-end"`, so the move is the expected one. Floor re-set 12 -> 7, and the never-floored `RX_DFA_SCAN "rev-end"` value (235) gets a floor of 200 and a completeness-loop entry.
- `r13merge_report.md` — main a15fb77b merged into [MEMFN] R-13 (2026-10-10, lane r13merge, opus): eight conflicts resolved; R-13's spec text re-expressed facts-only in SPEC-CLEAN's numbered structure (limits §8.3¶3, registry §6¶8a/¶8b with the `memfn` floor literal, tuning §2.43¶3a/¶3b + ¶4, match_api §6.3.10¶4/¶7/¶9), per-hunk tables, history dropped (records FROZEN); no emitted byte moves, abi stays 72; light validation verdicts with times.
- `slbuild_report.md` — [START-LANDING] SL1-SL3 BUILT + the SL4 relay draft (2026-10-10, lane slbuild, opus), abi 73 -> 74. The edit set was re-derived against main (§0; SL3's hand was already built by revbuild). It covers:
  - SL1, the facts `land_char`/`width`, checked by census agreement and a hand-witness table.
  - SL2, the RECOVER rows `end-minus-width` and `landing`, with the post-loop utf8 guard, one success-site emitter and deny bits 53/54. Movers: bench 210+88, corpus 2,592+833. Five FIT movers are re-witnessed. `make test-start-landing` and `landing_illformed.rxt` come with it, along with Q2's no-guard timing.
  - SL3, RECOVER's per-hand totality in the self-check.
  - Sabotage S782-S791 and the bench readers to relay.
- `sweepfloor_report.md` — start-sweep DIFFER_PINS re-pin after [OPT-REVEND] L2 (2026-10-10, lane sweepfloor, sonnet): five stale floors (byte run-prefilter/end-window/req-run, utf8 req-handoff/req-run) re-set; per-pattern A/B of a15fb77b vs 7388f1c0 over 4527 patterns shows all 95 leavers are end-pinned and rev-end at 7388f1c0; the `$` end-window manifest replaced by `^$`.
- `sltri_report.md` — TRIAGE of lane/slbuild's seven red `make test` sections (2026-10-10, lane sltri, opus): no answer regression, no `src/` change. Five sections were [START-LANDING] FIT movers: size-rung witnesses that take `landing`/`end-minus-width`, drop the reverse machine and fit with no rung; each was re-aimed with the masked `-fno-start-landing` (K53: plus `-fno-start-width`). `run_dfa_stamps.sh` did not parse (an apostrophe in slbuild's awk comment), so its `[start]` check had never run; it now passes. The findings S1 scanner was made literal-aware: braces and `/*` inside string literals had been swallowing `req_byte_dominated_by`. The start sweep's composition-producing floor moved 38 -> 37 because slbuild's second block made `size_ladder_prefilter_drop.rxt` a definitions library. The full `make test` and the S787/S791 mech re-runs are armed behind slbuild's chain.
- `rq4h_report.md` — [MEMFN] RQ-4 tier-U timing HARNESS + slot20 (2026-10-10, lane rq4h, opus; built, NOT run): `docs/design/memfn/probes/rq4/` (51 cells: R-1 four, 39 slot18 vrun movers, KB-common, sparse-pick fn-pair, 8 non-vrun nulls; driver timing the emitted `rx_search`; runner with byte-identity facts, live-dispatcher check, answer check, interleaved taskset timing; table with D−K and ON−OFF null bands); `worktrees/memfn-slot/slot20/run.sh`, ~75 min est.; tiny dry run in `slot20/dryrun/` (not a reading).
- `et1twin_report.md` — [ENG-TACTICS] stage 1's D77 trigger (2026-10-10, lane et1twin, opus; measurement only, nothing under `src/`): the K12 recount at main c87d20af under G2 (walk_survey's instrument re-run; m_gap unchanged by REVEND/START-LANDING; 5.84 ms of 15.8 survive the stated G2, essentially all `loglines/ipv6`; altwide/sfx-* pass only a factor-free G2 refinement) and reverse-inner hand twins on ipv6, kv-quoted and sfx-64 built around the unmodified artifacts (REVEND's `(?:P·L)\z` artifact as the reverse walk, `rx_match_caps` as the anchored finish), answer-identical to today's artifact and libpcre2 10.46, timed scratch-tier; trigger verdict per cell and the `rev-inner` row stage 1 would build. Harness `docs/dev/optloop/et1twin/`.
- `rinmodel_report.md` — G2's factor-free arm, the soundness re-run (2026-10-11, lane rinmodel, sonnet; model + transcripts + docs only, nothing under `src/`): `rinner_model.py` gains the arm as its own conjunct (no string of P contains L as a factor AND L border-free), decided on P's automaton (NFA x KMP product), never from a pattern list. Re-run at the previous populations on libpcre2 10.46: 0 wrong among the 200 / 13,940 (byte) and 93 / 6,484 (utf8) splits admitted ONLY by the arm (+7.3% / +4.7% over the literal arms), plus two extended-literal runs and the altwide/sfx-64/256 shaped cases. Negative controls find wrong answers when either conjunct is dropped (floored walk: 702 / 214 / 256 / 226 factor-present, 13 / 0 / 18 / 9 bordered), `[a-z]+xy` and a stem-containing-`ing` sfx case fail as expected, and the arm's decision procedure agrees with brute-force enumeration (0 unsound, 0 incomplete). Finding: the walk floor must be the previous hit's first byte + 1, NOT its end (`floor_end` is wrong under the literal arms too).
- `rincensus_report.md` — [ENG-TACTICS] stage 1's deciding census and the model gaps (2026-10-11, lane rincensus, sonnet; census + model + docs, nothing under `src/`): how many patterns the ruled gates (G1, G2 with all three arms, G3, ONE common L across top-level branches, not start-anchored, DFA route) admit, outside `loglines/ipv6` and `altwide/sfx-*`: bench 12 eligible / 6 LIVE at F = 2 (2.43 ms of upper-estimate weight, 95% `loglines/ipv4`), corpus 135 / 79, a hand-written realistic catalog 18 / 10, with the F = 1 and generous-reading variants, off-route counts and walk_survey's weights (control: its K12 total reproduced). Model against libpcre2 10.46: the planted F1-F4 rows, the per-branch form (ii) tactic 0 wrong, `unionmin`/`floor_end`/`floor_bytehit` and the distinct-landmark scan detected, and a COMPOSITION gate the ruled text lacks (a fixed-width arm composes only at one common width; 372 shaped wrongs without it). Findings: G3 declines `altwide/sfx-*` at F = 2 (ratio 1.00), `ipv4`/`dotted4`/`csv5` need the peeled repeat, the factor-free arm is the only admitting arm for 0 bench patterns at F = 2. Instruments in `docs/design/where_to_start/`.
- `rlhtwin_report.md` — [REQ-HANDOFF-L1] measurement + design scope (2026-10-11, lane rlhtwin, opus; nothing under `src/` on the lane branch, a NOT-FOR-MERGE scratch emitter on `lane/rlhtwin-scratch`): why the K82 handoff misses one-byte landmarks (the necessary SET carries no offset; `len >= 2` guards follow from that), the smallest general change (per-member set offsets, a landmark K, the `handoff` row reading it, deny reused), and twins on loglines/ipv6 + ipv4 identical to today and libpcre2 10.46. The ENTRY-only generalization captures 0-6% of reverse-inner's win. The handoff RE-ENTERED at the forward scan's restart point captures 109-120%, and reaches sfx-64's −93% with no G2; kv-quoted gains nothing. Harness `docs/dev/optloop/rlhtwin/`.
- `rewtwin_report.md` — [OPT-REVEND] `rev-end-width` MEASURED (2026-10-11, lane rewtwin, opus; measurement only, the twin on `lane/rewtwin-scratch` NOT for merge): K103 fix (b) on bench O-96 (c)2's litrun cells (texts from the bench's published `bench/litrun/patterns/`). The twin replaces the rev-end walk on a fixed-width DFA-hat body with AT(n-1-W) then AT(n-W) to the match-here entry; identity 0 differences over 70 rows x 6.07M cells vs libpcre2 10.46 (a utf8 n-W lands mid-character: declined, the build owes a boundary test). Layout-controlled timing (8 pads): no K103 floor vs `-fno-rev-end` on this box (today 1.7-2.6x faster); with the verify INLINED the twin is +1..+8% on W <= 4 and wins `abc$` -21% (the `$` two-seed loop), `lit-l31/l40` -24..-31%, aws -44%, github-pat -72%; as a call it loses 27-35% on W <= 4. Finding: github-pat's reverse walk over its 82-byte class tail costs x1.24 (short) / x10 (class-tail subjects) vs the window, on AUTO's VM hybrid too. The general change: `end-minus-width` takes WINDOW handing AT to FINISH `verify-at`. Data `docs/dev/optloop/rewtwin/`.
- `r15scope_report.md` — [MEMFN] R-15 step 1, READ-ONLY scoping of the one-byte ASSIGN gate row (2026-10-11, lane r15scope, opus; no code, no build): the site (ALL_PRESENT/ASSIGN, `ret_pred` a one-member SET) exists only under [REQ-HANDOFF-L1]; generic is chosen because `precheck_applies` requires a RUN ret_pred; all three cells' member is ONE byte (`:`/`.`), so the scalar form is `memchr` as a third row of precheck.c's renderer with the kit's first scalar options.def deny (OFF arm = generic); the kit row lands first at zero movers (`pending-site`), L1's merge is the one abi event, movers proven by a stamp-derived population vs a deny-diff; S800-S804, the G2 gate-family extension, light/heavy split; the twin that justifies the row (generic under re-entry) is unmeasured; Q-R15-1..5 (the re-entry's site statement decides whether the row is hot).
- `r14b_report.md` — [MEMFN] R-14's BUILD (2026-10-11, lane r14b, opus; no pcrec abi event, SIMD-off byte-identical): each vrun candidate is verified only over the run positions its filter did not prove (KA, and KB when the mask reads it), with no verify where nothing is left; runcmp.c `run_cmp_render_trim` (the whole run's row and word width, so no new helper declaration), deny `--memfn=no-vrun-trim` (registry floor 4), G2's SIMD family `deny-trim` class and a verify-read check from the generated masks, S793-S796; the bound is unchanged because the whole-run arm stays selectable. Before/after text, light identity, the OWED heavy list and the re-timing question are in the report.
- `r14p_report.md` — [MEMFN] R-14 follow-up, the PADDED WORD verify (2026-10-11, lane r14p, opus; no pcrec abi event, SIMD-off byte-identical): in the vrun helpers' MAIN path a run of 3 or 5-7 bytes is verified by ONE masked 4/8-byte word (one load, one branch where the words form took two), legal because the main guard holds E = P - L more bytes (the loop alone leaves the top lane NO byte past its run); final block and `__body` keep the trimmed compare; runcmp.c `run_cmp_render_pad` (caller-stated `over`, no default; locals, no new helper declaration); deny `--memfn=no-vrun-pad` == 14143d53; G2 1d check + edge counter + `pad-margin` plant; S797-S799; OWED full identity gate, G2 full, make test, re-timing arm.
- `s21prep_report.md` — [MEMFN] R-14 slot21 PREPARATION (2026-10-11, lane s21prep, sonnet; harness + slot script, nothing run): the RQ-4 timing harness takes a configurable arm list (`rq4_arms.py`: slot21 = DEFAULT/NOPAD/FULL/KBDENY/OFF, slot21x adds FULLKB; slot20's three arms and its table unchanged, re-rendered byte-identically) with per-pair null bands, the re-read of slot20's 179 KB losses (`--prior`), `--estimate` and `--drop-regimes`; `worktrees/memfn-slot/slot21/run.sh` (build/strict/SABANCHOR, six identity sweeps incl. both deny wrappers, G2 full, make test, 31 mech rows, the 5-arm timing last; ~3 h 30 min est., timing 114 min) with a dry run in `slot21/dryrun/`. Finding: `--memfn=no-vrun-trim` alone no longer reproduces R-13's rendering once the padded word exists; the FULL arm (`no-vrun-pad,no-vrun-trim`) does (51 cell patterns, 0 movers vs 9fefd983).
- `r15b_report.md` — [MEMFN] R-15 BUILD (2026-10-11, lane r15b, opus; no pcrec abi event, ZERO movers on main): the row `precheck_assign_byte`, a third row of precheck.c's one renderer, keeps the pre-check's first byte for the handoff with one `memchr` behind the empty test (a statement expression, so a site's second use declares nothing twice); the kit's first SCALAR deny `--memfn=no-precheck-assign-byte` (`arm.opt` + `arm_table`'s accessor; registry floor 6, tuning §2.43¶3c); reach `pending-site:REQ-HANDOFF-L1`. Main byte-identical (1-in-8 sample, four arms, only `--list-axes` moves); under `lane/rlhbuild` merged in scratch the three cells render memchr ASSIGN at entry and re-entry, the deny reproduces rlhbuild's generic text byte for byte, answers equal to main and libpcre2. C5 check 14 (UBSan), G2's landmark sites + `run_g2_gate.sh` + mech arm `g2gate`, S800-S804 all DETECTED solo; the OWED heavy list and the L1-merge items made stale on purpose are §6/§7.
- `r16b_report.md`, `r16b_movers.py` — [MEMFN] R-16 BUILD (2026-10-11, lane r16b, opus; no pcrec abi event, SIMD-off byte-identical): KB, the vrun rows' second filter position, renders at w32 ONLY (D147 addendum 16), keyed by the level's `npos` in vrun.c's per-level table `ops_of[]`, so the w16 helper (standalone or the w32 helper's rung) filters on KA alone and its verify compares KB's position again; deny `no-vrun-kb` unchanged. Re-pins: w16 guarded bound 2,700 -> 2,400 (vrun.c, simd_bounds.tsv, limits.md §8.3¶3), G2 verify-shape `none` floor 19 -> 8, vrun-kb's w16 acceptance lines removed. G2's SIMD family filter rule made per level (`KB_LEVELS`, whole AND final block, `KBLVL_FLOOR`), cli (?i)cat cases per level, S815-S819 all DETECTED solo (S753 re-run). The movers script classifies SIMD-on movers (every changed line in a `__w16(` helper or the guarded stamp). Light tier green; full identity sweeps, G2 full, mech, make test and re-timing OWED to the kit manager's slot.
- `u8short_report.md` — [START-LANDING] bench O-97 ask 1 (2026-10-11, lane u8short, sonnet, compile-only, no timing): the 12 utf8 search-short slower patterns classified at 7388f1c0 vs b8337c33 vs b8337c33 with the deny pair: 7 landing (guard decode inlined, rx_search +0x17f bytes, no call/frame/walk term), 5 end-minus-width (purely subtractive code, scan byte-identical), 0 pick defects; disposition ACCEPT, one relay question (is a cell per-subject or per-call: 10..92 ns over 75-112 subjects = 0.1-1.2 ns each = slbuild's guard cost).
- `lrvm_report.md` — [LOSS-REVIEW] phase 1, the VM-route share (2026-10-11, lane lrvm, opus, docs only): `docs/dev/optloop/lossreview/vm.md`. 37 cells, 34.6 ms lost vs jit, C1 BACKREF-ATTEMPT 79% (PLT-called seam entries under `-fPIC`, frameless trail, dense VM hat); C2 VM-hat table form; C3 one-byte memchr restart. 20 answer-identical twins, timing owed.
- `lrdfa_report.md` — [LOSS-REVIEW] phase 1, the DFA-route share (2026-10-11, lane lrdfa, opus; analysis + counted work, no timing): 55 trailing DFA cells, 29 attributed (51.2 ms) by cause with fix-existing candidates, 19 answer-checked twins owed timing. Reading `../optloop/lossreview/dfa.md`.
- `lrrev_report.md` — [LOSS-REVIEW] phase 2, `fixes.md` REVISION 2 (2026-10-11, lane lrrev, sonnet; docs + no-clock counts): the r2 D6 panel's dispositions applied by finding id, [ADAPTIVE-ARM]/[SIZE-KNEE] filed, and three counts in `docs/dev/optloop/lossreview/rev2/` (ATTEMPT-SPLIT size 1.21x/0.92x of the object; word-wait share 66-79% with 4.05-4.37 B stay runs; boundary-pair/entries ratio hex8 0.391, dbnames 0.581, json-constant 0.195).
- `msthink_report.md` — [MATCH-SPLIT] thinking lane (2026-10-11, lane msthink, opus; docs only, no census, no timing): delivers `docs/design/match_split_requirements.md` (requirements, costing, five questions for Frank, the survey design); findings: the quadratic trim class on the ATTEMPT route, redundant/dead `^` paying the full attempt loop.
- `rlhbuild_report.md` — [REQ-HANDOFF-L1] BUILT (2026-10-11, lane rlhbuild, opus), ONE abi event 74 -> 75: the K82 handoff generalized to a landmark of any length (the run window, else the one necessary byte; facts `req_set_maxoff` + `req_landmark_maxoff`), entered (FIRST's `handoff`, the byte gate ASSIGNing) and RE-ENTERED (NEXT row `handoff`, `CM_LOWERBOUND`, `CR_DFA`, the pre-check site's second use from `scan_position`, reseed/round-up where moved), one deny `-fno-req-handoff`, and a derived K admission against the displaced start-byte row. Finding: the re-entry closes a selection-read cycle (NEXT->FIRST->PRESENCE->NEXT), resolved by deny-masked reads (`CandNode.under`/`by`). Identity 0 diffs on 8 cells vs main/deny/libpcre2; handoff.rxt +24 blocks; S805-S814; timings, the R-15 generic-vs-memchr delta and the bench relay draft.
- `rlhtri_report.md` — triage of lane/rlhbuild's test-encoding-checks red (2026-10-11, sonnet): R-15 one-line miss test not excised by run_encoding_checks.sh; one-hunk fix, section green.
- `l1tri_report.md` — triage of lane/rlhbuild's remaining validation-chain reds + land prep (2026-10-11, lane l1tri, opus): merged rlhtri + axtri; recursion-identity's (B) FILEPIN re-aimed (a6dfa071 predated the kit R-15 ASSIGN render, 176 movers all in those lines); emit_sweep start-arm floors re-pinned (handoff now survives `-fno-req-run` via the byte landmark); S806/S807 re-aimed (their landing witnesses never reached the plants: the alternation's width shift, and bounded min-0 repeats lowered to alternations) with two 5.12a rows, both DETECTED. STEP 3 validation chain owed with log paths.
- `r17s_report.md` — [MEMFN] R-17 READ-ONLY SCOPING + TWIN DESIGN (2026-10-11, lane r17s, opus; no `src/`/`memfn/` change, no timing): small / one-cube / one-range FIND sets. No new pcrec fact is needed for any shape SIMD-off (the set bits are already in `mf_term.set`; `pf_memchr` declines a `table_ref` and a NOP range, `pf_walk` takes everything else); pcrec owes the promised density facts (N1, to hold a memchr form at the VM hat's dense regime) and a file-scope sink at the PF/MLINE door (N2, SIMD layer only, D155). Population over emitted C (corpus, bench); OFS/PRE never scan a multi-member set (0 of 757 bodies). ci-strasse is not a set walk at this tip; alt-distinct-lead's set is 3 one-byte cubes and its scan is 43% of its time. Leaning: ONE general term-list row family in `pffind.c`. 65 twins over 14 cells answer-checked exhaustively (1.87G calls, 0 mismatches; plant 14/14; ASan+UBSan clean); the timing harness is written and dry-run, its run OWED. Instruments `docs/design/memfn/probes/r17/`.
- `r17r_report.md` — [MEMFN] R-17 REVISION 2 (2026-10-12, lane r17r5, opus; design + harness source only, nothing run): `docs/design/memfn/setfind.md`. It designs the small-set FIND as the degenerate case of D161's window search (W1-W5 carried now, W6-W10 R-18's). The note covers:
  - `mf_set_terms` (cubes, modular arcs, the complement form, IDDFS with a labelled budget, EXACT/LOWEST tags);
  - stateful mask and ring forms, with a proof that they equal the stateless answer for every candidate sequence;
  - the adaptive switch, with the density gate a fallback only;
  - main's storage question (`mf_locals`, dominance, lifetime, cursor guarantees, pcrec stems);
  - one routing event (a zero-mover seam R17-a, then the byte move R17-b);
  - checks, and sabotage S820-S842 (18 more ids requested);
  - all 36 panel r3 ids.

  The follow-up measurement's source is `probes/r17/*_r2.*`. Every run is OWED; its command and completion line are in the report.

  The report's "revision 2.1" section (lane r17r21, 2026-10-12, text only) records the r4 light re-check's 24 dispositions applied to `setfind.md`. Four were corrected against the code (K1-5, K1-6's VM half, K2-1's flush half, K2-6's include slot). The sabotage ids are renumbered to S826-S843. The section also lists the OWED items and a charter-vs-committed checklist.
- `r17a_report.md` — [MEMFN] R17-a, THE ZERO-MOVER SEAM of R-17 (2026-10-12, lane r17a, opus; `MF_SITE_ABI` 10 -> 11, no pcrec abi event): setfind.md rev 2.3 §11.1 built. Window fields W0-W2 on every forward FIND, W4 `decl_point` / W5 stem on the set sites, `mf_locals` (binding `s`/`n`) and `mf_defined` (`reads_table`, `includes`), the storage refusals, the DFA set rows defined at a new `u.pf.emit_define` (after the run pre-check's site: defining at `emit_block` renumbered R-15's handle-named local, 9 movers, fixed), the VM hat one site defined above `_run`, tables iff `reads_table`, N4's door under `PCREC_RANK_PROBE` (control fired). emit_sweep 0 movers (plain, start arms, `-fmemfn-simd`, `-e utf8`); memfn suites, codegen, G2 quick green; S846-S849 DETECTED solo. Nine deviations and the OWED heavy list in the report.
- `pcudes_report.md` — [PRIOR-COST-UNIFY] design note (2026-10-11, lane pcudes, opus, design only): `docs/design/prior_cost_unify.md` rev 1 — census of the twenty members by question kind (VERDICT the new one), the scan-expectation primitive, the two-plane operation-kind table, D158's weight half checkable at table-build time, migration U0-U5 (K105 via [ADAPTIVE-ARM]), five questions for Frank.
- `pcurev_report.md` — [PRIOR-COST-UNIFY] design note REVISION 2 (2026-10-11, lane pcurev, opus, design only): the r3 light panel applied (§R2 by id); the census DERIVED by call graph from the `pcrec_find_*` rate primitives with a completeness check (10 decisions in 9 functions), the per-counter D158 check on an `axes.def` meter column with a site-derived control, the arithmetic grid with planted off-by-ones, Q4's exemplar probe; finding F-8: the alternation island is a second D158 violator (WORK give-up where `-fno-alt-island` answers). Instruments in `docs/design/prior_cost_unify/`.
- `pcureport_report.md` — report for Frank on [PRIOR-COST-UNIFY]'s input formulas as shipped (2026-10-11, lane pcureport): `docs/dev/summaries/2026-10-11-prior-cost-inputs.html` + generator; members, adapters judged deliberate/incidental with corpus reach from stamps, an assessment, three charts.
- `twintime_report.md` — [LOSS-REVIEW] quiet-box twin timing slot (2026-10-11, lane twintime, sonnet; scratch tier, nothing under `src/`): candidate 1's seam twins timed against fixes.md r2's per-cell bands (bak-1 confirmed +13.5%; bak-2 +9.7% and mod-j-uc +5.6% borderline at their bands' low edges; phone layout-dominated; the PLT is ~80-87% of bak-2's gain) and T5 (`fo20`: six pick-defect cells +53..+94%, ci-strasse -11.6%, an unlisted `cls-s-ucp` mover +66%). See `docs/dev/optloop/lossreview/twintime/summary.md`.
- `wingame_report.md` — memfn's "search for the window" (D161) gamed out before any request (2026-10-11, lane wingame, opus; design study, counts only, nothing under `src/`): `docs/design/memfn/window_search_game.md` + `window_search_game/` (span extractor checked against the k-set walk, five kit policies, the counting simulator). Answer: the kit ranks stops from D161's inputs, but span-vs-span depends on the consumer's price shape (DFA per window byte vs VM per start, opposite orders on syslogbase) and on survivor rates the unigram table misses by 21x-1,750x; the contract needs omin, a per-route consumer price, optionally a joint survival rate. Population run (327 patterns) done: the consumer flips WHETHER to search on 18 patterns, WHICH span on 1-3; data in `window_search_game/data/`.
- `wingame2_report.md` — the window-search game extended with Frank's P6 `refine` policy (2026-10-11, lane wingame2, sonnet; counts only): bounded-gap relative distance needs no new fact (152/152 pairs); P6 wins 3x-6x only under a per-start (VM) consumer, never under the DFA; unbounded gap = forward class search (pays for the VM, not the DFA); a tail-only presence gate never lost; the reply must name which span's window it hands back. §8 of the note.
- `a5inv_report.md` — [PRIOR-COST-UNIFY] chunk 1, the A5 investigation (2026-10-12, lane a5inv, sonnet; read-only analysis, stamps plus a gdb code-path probe, no timing): is `pcrec_dfa_cand_ppm`'s "no scan means 10^6 ppm" branch a bug or intent? DELIBERATE-BUT-UNRECORDED: the reason ("every position is then a candidate") was in the code comment of `eeab6527` (it is still in today's `emit_dfa.c` comment; the design docs kept only the fact — recorded there 2026-10-12). The summary's weight is wrong: of its 16 artifacts only 12 take a 10^6 branch (6 ATTEMPT, 6 `empty` whose retry loop is dead code), and 4 `rev-end` artifacts read a real mass off a forward scan the artifact does not carry (finding F1); 6 of 35 corpus dense answers have any run-time consequence, bench 0. D158 untouched. The ATTEMPT start direction is clock-only and bounded; the measurement is named, not run.
- `mssurvey_report.md` — [MATCH-SPLIT] STEP 0, the class-mix survey (2026-10-12, lane mssurvey, sonnet; compile-only plus one load-count arm, nothing under `src/`): counts per mix label and route over bench/corpus/catalog/idioms, the pin-only population, the quadratic-risk work counts, controls C1-C6 and the trigger verdict. Instruments `docs/dev/optloop/matchsplit/`.
- `seambuild_report.md`, `seambuild_movers.py` — [LOSS-REVIEW] candidate 1 BUILT (2026-10-11, lane seambuild, opus), abi 75 -> 76: the encoding seam's `<prefix>_span_match`, `_span_match_caseless` and `_back_step` become `inline_def` entries (`static inline`, ahead of the VM body, declared nowhere, not exported; the N7 site rendered in the inline half by `residual_sites`), spec §3¶2, the three fold-agreement checks re-homed into the artifact's TU, [M5-SEAM] split into exported/inline halves plus an `nm` export arm, DD12a(i)'s `SIG_RE`, the cpset manifest's two seam rows, S825 (DETECTED) and S394/S673/S693 re-aimed. The movers script is the census: every artifact that moves carries an entry and nothing else moves (691/691/723/723 on four arms). Chain verdicts owed (`build/land/chain.log`).
- `pathreads_report.md` — [CAND-PATH-READS] (2026-10-12, lane pathreads, opus; trace build only, no emitted byte, no abi event): the start table's read graph declares PATH reads (`CAND_PATH_READS` on FIRST; RECOVER reads LOCATE; NEXT's K admission reads its own slot under its deny), and the trace build holds every selection made inside a running predicate to a declared edge (`cand_nested_read`). Reach proof: S844 (RECOVER's handoff deny dropped) reads 90/0 green on main and 85 red, 71 `table-read-cycle`, on the lane; both default builds SIGSEGV on `-e utf8 -fno-offset-skip '€+'`, now a `landing` witness. S607 re-anchored. Heavy chain OWED (`build/land/chain.log`).
- `msdesign_report.md` — [MATCH-SPLIT] 4a design note (2026-10-12, lane msdesign, opus; design only, nothing under `src/`): `docs/design/match_split_pinonly.md`. Floor classes (S, G) plus at most one racing class need no state and waste nothing, so 4a admits S+E/G+E (22 of 35 pin-only; 9 of K106's 11 trim shapes, the utf8 outage form, the wrapper strip). The locator is the attempt loop at the floor, then the factored rev-end walk over the BOT-killed reverse machine Q, with ties resolved in the locator. One new fact `pin_split`, LOCATE row `split` on CR_ATTEMPT, two BOUND floor rows, RECOVER's ATTEMPT cell, rung `drop-split`, `RX_DFA_SCAN "split"`, and the deny bit 55 (Q1). Cost by counted loads (K106 128,040,002 -> 2) with a no-constant dominance admission. Q1-Q3 and unlocks U1-U8.
- `r17b_report.md`, `r17b_movers.py`, `r17b_movers.out` — [MEMFN] R17-b, R-17's ONE SIMD-OFF BYTE MOVE (2026-10-12, lane r17b, opus; abi 76 -> 77, `MF_SITE_ABI` 11 -> 12): setfind.md rev 2.3 §11.2 built. The stateful row `pf_terms_mask` (`mask8_swar` behind `<stem>__next_candidate`, covers from `memfn/src/terms.c` at K = 4, the W8 sub-block `PCREC_MFK_W8_H` from `memfn/src/mfk.c`, deny `--memfn=no-pf-terms-mask`), const subject heads on the bodies holding it, the bound-`n` guard and the trace trap, N6's reserved prefix in `valid_prefix`, the method-blind spec hunks, the setfind checks (`make test-memfn-setfind`, mech arm `setfind`, S850-S854 DETECTED solo) and G2's setfind family. `r17b_movers.py` is the MOVER CENSUS over emitted C with its own cover search (never the kit's `moved`); `r17b_movers.out` its full-population run: 4,542 patterns x 5 arms, BAD 0. Read the report's §6 for the four places the design was silent or the budget binds.
- `r17b2/` — [MEMFN] R17-b's cover-search budget, RESOLVED (2026-10-12, lane r17b2, opus; same abi event 77): the tools behind `r17b_report.md` §6.2's resolution. `build.sh TREE OUT` builds `harness` (the tree's pruned `memfn/src/terms.c` beside the OLD search from 174f3e320 with its node cap lifted, one line per set: SAME / DIFF / REF-INCOMPLETE, nodes, ms, both covers); `collect.py` gathers every set a table walk reads in deny-arm artifacts of the corpus and the bench patterns (11 arms); `gen.py` is the generated set space (every singleton, pair, cube, range and arc, sampled near-cubes, unions of 2-8 terms, G2-shaped unions, scattered bytes, one- and two-member neighbours of every corpus set, each with its complement); `mkpin.py` writes `tests/memfn/pins/setfind_t3_sets.txt` from `collect.py`'s output.
- `r17c_report.md`, `r17c_nearcap.py` — [MEMFN] R17-b's review fixes plus the size-ladder kit rung (2026-10-12, lane r17c, opus; inside abi 77 and MF_SITE_ABI 12, no bump). Changes:
  - **mf_use**: refuses a use whose `s`/`n` differs from its binding (A-S1).
  - **needs_const_subject**: `mf_result.keeps_storage` is restated under this name (B-N4).
  - **Nits**: the W8 block's `__extension__` and `unsigned first_lane` (B-N2, A-N3); an ASCII-only prefix fold (B-N7); the method-blind spec and listing text.
  - **drop-kit-bytes**: the new size-cap ladder rung (limits.md §8.4 row 2; `-fno-kit-size-drop`, bit 55). It denies every kit row that `options.def`'s new `size` column declares byte-adding. It reads them through `mf_opts_size_relief`/`mf_art_sized`, so pcrec names no row. Witness: `(?:[a-z][0-9]){1,12520}`.
  - **U1**: the artifact-level cover check (`tests/memfn/setfind_cover.py`, run_setfind.sh section 5).
  - **Sabotage**: rows S867-S870.
  - **slot25_run.sh**: the slot25 judges, in `docs/dev/optloop/slot25_run.sh`.
  - **r17c_nearcap.py**: the near-cap refusal census and the U4 lowered-cap mover manifest generator, written by a sonnet helper.
- `mscomp_report.md` — [COMPOSITE] design note (2026-10-12, lane mscomp, opus, design + hand-twin): `docs/design/composite.md`, the composite artifact as a general tool with [MATCH-SPLIT] as first client; the twin's differential (0 differences / 1,416,556 cells), D163's literal controller refuted (Q must start past the floor), counted loads (K106 128M -> 3), the build plan B0-B6 and five questions.
- `mscomp2_report.md` — [COMPOUND] design note REVISION 2 (2026-10-12, lane mscomp2, opus, design + hand-twin): `docs/design/compound.md` (renamed from `composite.md`, D163 add. 2), every panel r1 finding dispositioned (table finding → section): always on with one harness-only lever (`build/pcrec-harness`), combinators over locate × finish, per-part options, one prologue from P, F as a BOUND (not `_match`, measured), pin-only first build (bench 0), captures on demand as a client; twin2 on the shipped config 0 differences over 2,170,123 cells, three plants fire, counted loads, size/one-TU generators.
- `endmark_report.md` — D164 THE MATCH-END MARK design note (2026-10-12, lane endmark, opus, design only): `docs/design/endmark.md` + `docs/design/endmark/`. The lowering is exact against libpcre2 10.46: 28.2M cells, 0 differences, six plants red. It adds an enclosing-capture rule. The forward DFA gives each path an accept with a mark distance under D3's prune. B3 is one seed, and ties are decided by a static `mark_prio` fact or FINISH (3.00× → 1.00×/2.00× counted). Census: 2 bench / 22 corpus VM → DFA, 266 rev-end movers. F4 is a live stale `RX_ENGINE_WHY` offset. Q1-Q4.
- `b3cost_report.md` — B3 (the match-end mark on rev-end) costed at the TAGGED reverse machine's size (2026-10-12, lane b3cost, sonnet; counts only, nothing under `src/`): 266 rev-end artifacts (bench 9, corpus 257), real-pipeline reverse DFAs for `X$`, `X\n?\z` and the tag product of `X\z` x `X\n\z`; controls 266/266 (today, untagged) and 244/266 (tag product; 22 ctx rows unverified). Tagged 1.90x states, +19% table bytes, at most 2.00x on the raw machine; 35 corpus artifacts exceed 2x only against today's scan-edge-compacted counts. Instruments `docs/design/endmark/b3cost_probe.c` and `census/b3cost.py`.
- `d161note_report.md` — chunk 2's D161 contract note (2026-10-12, lane d161note, opus, docs only): `docs/design/memfn/window_contract.md`. The site is a bounded sub-problem (spans with `move_back`/`overshoot` plus the sequence fact). The analysis object has kinds and provenance. The kit runs a chain with [KIT-VERIFY]. One `span_facts` producer, the retirement sequence, and the ratify/reject table for R-17's proposals.
- `b3meas_report.md` — B3 (the match-end mark on rev-end) MEASURED (2026-10-12, lane b3meas, opus; no `src/` change): today's shipped rev-end artifacts vs a B3 hand twin (one walk over the tagged product of pcrec's own `X\z`/`X\n\z` reverse DFAs) and a restyled control R (today's algorithm in the twin's code style), 139 distinct byte artifacts answer-checked against libpcre2 10.46 (90.95M exhaustive cells, 0 wrong), loads counted, ns/call per regime (lines / 4 KiB / 1 MiB, with and without a final `\n`) with an A/A floor and a second run. B3 saves a pass only on the 30 tie-capable artifacts with a final `\n` (R/B3 2.25-2.39x, about 10 -> 4 ns/call; `(?s)(.+)$` 1 MiB 622 -> 213 µs); elsewhere 0.95-1.16x, with a 5-10% loss on long no-`\n` walks; a narrower fix (tag only tie-capable, seed by the last byte) gets the same win. Instruments `docs/design/endmark/b3meas/`.
- `b3rev_report.md` — B3 REVISED into a build-ready design (2026-10-12, lane b3rev, opus; design + measurements, nothing under `src/`): `docs/design/endmark.md` §R, tag only where the artifact can tie. Form table F0 denied / F1 one-seed (223) / F2 tagged (43) / F3 two-seed (0 shipped) / F4 overflow; `$`'s lowering an NFA-build parameter (S1), accept value = distance set (S3), declines never refusals (S4), VM keeps the assertion (S6). Measured: tagged reverse 151 -> 281 after scan-edge, add. 4 forward +34% / anchored +32% and the lowered verify-at faster, N-sweep linear, refusal set +0 (+10 without declines), [REVEND-WALK-FORM] decided (form W). Requests 10 sabotage ids. Instruments `docs/design/endmark/b3rev/`.
- `wcrev_report.md` — window_contract.md REVISION 2 (2026-10-12, lane wcrev, docs only): applies review r4 and D161 add. 7-8. The reply is a stream of exact span-0 starts, and context checks are not spans. The producer is narrowed to hull spans in the position-pin family, with presence in its own T-PRES table. S1 is an abi event. Proven facts are kept and layer-invariant (R2 rejected). Has the S3 file list and the filed facts.
- `wcrev3_report.md` — window_contract.md REVISION 3 (2026-10-16, lane wcrev3, docs + one compile-only census): the design main's E-1 implements. The analysis object is built from one kinds table and handed once on `mf_art_begin`. The [KNOW-SRC] sibling check finds `_FINDINGS` OFFERED vs `_MEASURES` CONSULTED; CONSULTED is chosen, so E-1 is zero-mover. Measured: 0 default corpus artifacts stamp `""`. Applies winreq C-1..C-16, with C-7's ledger text in Appendix A. Q3/Q4 open.
- `cpb02_report.md` — [COMPOUND] B0-B2, the no-mover train (2026-10-12, lane cpb02, opus): B0 [EMIT-ENTRIES] internal (`src/gen/entries.c`: entry table, per-shape edges, closure, `pcrec_entry_linkage` at every definition/declaration site; the hybrid's `"static "` its first customer), B1 part mode and `CompPart` (`src/core/compound.c`, `__<role>` prefixes at the placeholder, shared blocks dropped, `PB_ONE_ATTEMPT` on BOUND's `attempt-gstart`, the table-build self-check), B2 the tree-hook list and `src/opt/derive.c` (kill, prune, group-keep, G5's independent walk) plus `RF_CROSSES_ATTEMPTS`. Zero emit_sweep movers at each step (default + `--arms start`); new section `make test-compound` (B0 vs the plain artifact's `nm -g`, B1 one TU with a hand controller run against P, B2 vs `twin2.derive` by language). Findings: the `rev-end` tie edge, the stale §E.4 decline list.
- `cpcall_report.md` — D163 addendum 5, the compound/callout alignment note (2026-10-12, lane cpcall, opus, docs only): `docs/design/compound_callout_alignment.md`. No B0 conflict. Two items must change before B4: `match_api.md` §4¶10's call-site rule binds B4's controller (the first composed call site), so one call-site code table serves parts and callouts; and `CompPart` gains its `groups` map. It adds one captures map/inbound channel/delivery, one meter per exported call, a namespace table, an owner-tagged session cache, and a link-level stamp kind. Soft B1/B2 items, U1-U6, Q1-Q3.
- `citri2_report.md` — TRIAGE of CI red since 2026-10-10 (2026-10-13, lane citri, sonnet; the second lane named citri; the 2026-09-30 one is `citri_report.md`): `make strict` fails on ubuntu-latest's gcc 13.3 with a `maybe-uninitialized` false positive at `src/parse/rxt_source.c:783` (`row_check`'s `one`), first triggered by `081480e16` ([RXT-READERS], which only added an unrelated function); reproduced with Ubuntu's gcc 13.4 extracted into `build/gcc13/` (dev boxes' gcc 15/16 do not warn); one-line initialization fix, whole-tree strict clean under gcc 13.4. `make test` has not run on CI since 10-10, so further CI-only reds are possible. Includes the facts on why the red went unseen.
- `plclean_report.md` — [PLAN-LINT] step 2, the plan.md cleanup (2026-10-12, session 111, lane plclean, sonnet, docs only): plan.md 262 -> 165 rows, 478,969 -> 270,716 bytes, rewritten into Policy / Active / Candidates / Backlog / Boonies / Deferred; 26 completed or closed rows archived to plan_completed.md (Frank's session-111 rulings on DD-6, DD-2, OS-2, TT-13, TT-15, MECH-3 applied), 60 stubs and index copies deleted with their free text kept verbatim in plan_completed.md's 'Retired free text' section, 13 duplicate or superseded rows merged, four wedged rows repaired (the triage found three; [ART-MGR] inside [V-E] was a fourth), nine rows over 5 KB split into `docs/design/plan_row_bodies/`, and 109 `plan.md:<line>` citations converted to `[ID]` citations in 36 files. Lists the rows left for a ruling ([BENCH-UTF8], [SR-8], [DOC-BM]'s unverified constraint, [OPT-VMSEED]'s kept remainder) and the lint-debt table that is step 3's ratchet baseline. `make test-spec-history` 145/0.
- `planlint_report.md` — [PLAN-LINT] step 3 (2026-10-12, session 111, lane planlint, sonnet, docs + scripts, no C): every plan.md row normalised to the one canonical format (head, `filed:`, one dated `status`, `next:`/`trigger:`, `refs:`, a charter of at most 6 lines; the old head parentheticals moved verbatim to plan_completed.md), `scripts/plan_lint.sh` (17 strict rules, planted-violation self-test, `--stale` report) wired as `make test-plan-lint`, and the opt-in `scripts/hooks/pre-commit` gate (`make hooks HOOKS=pre-commit`, ~60 ms, lints the staged content). Carries the (ID, STATE) identity check output, the rows whose meaning had to be judged, and four findings against the brief's premises: [SR-8] was BUILT by D67 (the named tripwire function no longer exists), [FORM-CHAR2]'s archive drops the merged [CLS-FOLD-WAF744] research item from plan.md, two more wedged fragments ([PC-2] under [PCRE2-UP]; [FIND-TIE]'s tail note under [FIND-DOMAIN-CHECK]), and the first draft of PL14 went green on a pattern `git grep -E` rejected.
- `citime_report.md` — TRIAGE of CI run 38345462196, `make test` killed by its 90-minute step timeout (2026-10-13, lane citime, sonnet, analysis only): verdict GROWTH not a hang (68 sections now vs 42 on 2026-09-22; 56-85 min completed walls since 10-09; killed 3.4 min into G2's SIMD family at minute 87 with 15 sections behind it, projected 95-110 min), attribution to the kit sections, a second defect (`run_g2_simd.py` pins `taskset -c 12-15`, absent on the 4-vCPU runner, so the SIMD family would be red regardless), and a recommendation (per-section CI timestamps, then a sharded matrix; no bare timeout raise).
- `cishard_report.md` — [CI-SHARD] (2026-10-13, lane cishard, sonnet): CI's `make test` sharded into a 3-job matrix after citime's growth finding. The split is the declared table `tests/ci/shards.tsv` (section, shard, weight, weight source; first-pass weights are LOCAL-box ledger medians plus labeled estimates, g2's SIMD family unmeasured), `make test-shard SHARD=K/N` (`test:`'s accounting over the shard's list), `make test-ci-shards` (the K35 control: exact set equality with `TEST_SECTIONS`, the workflow matrix, nine planted self-test cases), per-section timestamps via `scripts/sectiontimes` (reused from perfrun; `report --open` for killed runs) uploaded on success and failure, and `shard_rebalance.py` to replace weights with runner seconds. Projected ~35 min per shard (x1.44 ci_scale from the one runner datum); shard step timeout 60 min with its basis. Not run: any full shard (box held); `act` absent.
- `cishard2_report.md` — [CI-SHARD] (2026-10-13, lane cishard2, sonnet): triage of the first sharded run 38354147463. Shard 1's two reds: test-memfn-g2 (the kit's `taskset -c 12-15` on 4 vCPUs, lane g2pin) and test-startset (OURS: make exports `SHARD=1/3`, which `vmhat_diff.py` reads as its own job-subsetting env, so every shard silently ran a third of the diff jobs; the make variable is now `CISHARD`). Shard table rebalanced to runner seconds (g2 ESTIMATED 1535, startset LOWER BOUND), 37.1 min projected per shard; shard step timeout 60 -> 55, job 80 -> 70, basis stated. Top-15 measured section times inside.
- `s157tri_report.md` — TRIAGE + FIX of mech row S157 reading UNDETECTED on main (2026-10-13, lane s157tri, sonnet): cause is a detection gap from k93fix 121cdac9d (callee verdicts join every call site's follow, so the old `^(a?)(?1)+a$` witnesses no longer reach S157's arms; bisected 54c42e36a nomatch -> 121cdac9d match). Not an equivalent mutant: an UNCALLED group's `a?` still depends on `first_of(A_CALL)`. Two oracle-written cells added to quantified.rxt via gen_corpus.py (`^(a?)(?2)$(?(DEFINE)(a))`, `(?2){2}`); single-row verdict UNDETECTED 0fail/57pass -> DETECTED 4fail/64pass.
- `mechwit_report.md` — nine UNREACHED mech rows re-pointed at default-path witnesses (2026-10-13, lane mechwit, sonnet; tests and docs only, no `src/`): S237/S238, S252/S253, S421-S423, S264 and S614 had gone UNREACHED on main because [START-LANDING] and [OPT-REVEND] moved their witnesses off the sabotaged sites (the sites stay live behind `-fno-start-landing`/`-fno-rev-end`). Per-row table (old witness, why unreached, new default-flag witness, reach evidence, solo verdict before/after: all nine now DETECTED, unreached 0), the detectors that moved with them (`run_anchored_match.sh` §6d, `run_tune_dial.sh` §6, resource `[PF-DROP]`, S614's harness target), and the margins of each size witness (tightest 4.7%).
- `s636tri_report.md` — TRIAGE + FIX of mech row S636 reading UNDETECTED on main (2026-10-13, lane s636tri, sonnet): a detection gap, not an unreached site; since [OPT-REVEND] L2 the anchored drop reads the row's fired bit, so the plant (drop-anchored's sdr cell keeps NONE) moves no artifact byte, only the trace tuple's `sdr=`. Added `fstate seq-anch 1 'sdr=1'` and a default-path chain witness `seq-anchland` (`\p{N}\p{L}\p{Lu}` -e utf8, 30%/24% size margins) to `run_fallback_table.sh` (143 -> 146), plus a reach probe on the row. Single-row verdict UNDETECTED 0fail/143pass -> DETECTED 2fail/144pass.
- `cishard3_report.md` — TRIAGE of CI run 38358125348 (2026-10-13, lane cishard3, sonnet): shard 3's only red is test-rxtsource, REAL stale census pins (s157tri's `4ba75935f` added +2 blocks / +11 case lines to quantified.rxt without a re-pin; reproduces locally, fixed: 7 pins); shard 1's only red is the kit's `taskset -c 12-15` on a 4-vCPU runner (lane/memfn-g2pin). Also corrects the brief: main's local mt111 log was red on the same section.
- `ci4tri_report.md` — TRIAGE of CI run 38387939363 (2026-10-13, lane ci4tri, sonnet): shard 1 red is only test-memfn-g2, RUNNER-ONLY (the kit's x86-64-v4 AVX-512 build SIGILLs on a runner without AVX-512; no gate in run_g2_simd.py); not B4, not a timeout (shard 1 28.5 min). Kit fix requested, not made.
- `cpb4_report.md` — [COMPOUND] B4, the driver (2026-10-12, lane cpb4, opus), abi 76 -> 77. `compound_rows[]` (split, pin-only, admission as listed conjuncts A1-A5, A1 the one engine gate) with `compound_place[]` and the table self-check; the walk and the shell (`src/gen/emit_compound.c`: parts plus a `first-nonzero` controller); ONE call-site code table (match_api §4¶10); `drop-compound` in `fit_rungs[]`; `<PREFIX>_COMPOUND` on every artifact with the stamp catalogue (`src/gen/stamp_kinds.c`; `MEMFN_FORMS` the parts' union); the harness lever (`build/pcrec-harness`, `--harness=no-compound`) and its fence; the namespace table. Gates G1-G7 green, the admitted population by ID (97 corpus, 0 bench), the decline controls re-derived (A2 witnesses `(?m)^a|b$`), sabotage S891-S910 (16 DETECTED, 4 UNREACHED declared), new mech arm `compound`, `tests/lib/compound_art.{sh,py}` for machine-stamp sweeps. The full make test, test-axes, recursion-identity and mech runs are owed until box_hold lifts (`build/sc/posthold.sh`).
- `b3build_report.md` — D164 B3 BUILT, the match-end mark on rev-end (2026-10-12, lane b3build, opus), abi 76 -> 77: the form table F0-F4 (`-fno-rev-end-onewalk`, bit 56; axis `rev-end-form`), `$` lowered as an NFA-build parameter with the tail read off `\Z`'s definitions row, the accept value as the distance set compared at four sites, the tie fact, `mark_prio` and FINISH `prio-const`, the walk in form W, optional builds declining to F4, fit rung `drop-end-mark`. `tests/endmark/` (`make test-endmark`), b3diff vs libpcre2 0 diffs, movers 420 == 420 by id, S881-S890 and 18 re-aimed rows plant-tested DETECTED. Findings: SAB_REACH reads `--emit-facts`; G3 omits scan-edge tables; the compound G3 tightening waits for B4's merge. Full make test, test-axes, recursion-identity and mech OWED (box_hold).
- `restri_report.md` — TRIAGE + FIX of test-resource red at e842fe537 (2026-10-13, lane restri, sonnet): stale K59-PREMUL byte pin (`a{5,25000}`, 762884 -> 762911), moved by B4's `#define RX_COMPOUND "none"` stamp (+27, diffed against pre-B4 compiler); not a regression, not flaky; mechwit witnesses and S421-S423 untouched.
- `o101ans_report.md` — FACTS for bench O-101's four asks (2026-10-13, lane o101ans, sonnet; no rulings, DRAFT answers marked): the K admission is vacuous at K 0 for a caseless run on the displaced row's set (no cost/run-length term; the +3% was pcrec's check bound, not a design bound) and the re-entry never runs on landmark-absent subjects (identical memchr counts); `f-tag` x2.40 is per-landmark-stop cost (4 vs 2 memchr), not a floor; the seam's four slower cells have byte-identical `rx_search` at -O2/-O3; rev-end Zen 4 measured only (rewtwin).
- `origsurvey_report.md` — FACTS (2026-10-13, lane origsurvey, sonnet; no design/ruling): per R17-b ALPHA cell, the origin pcrec searches from vs every necessary condition, byte density AND landings, measured on the kit's subjects; ~43% of loss ns is WRONG-ORIGIN (dfa-hat prefix set dominates; needs [OPT-A] multi-literal / parked rev-inner), ~53% is `bounded` whose \W side is rarer per byte but not per landing. Script + inputs in `origsurvey/`.
- `b3tri_report.md` — TRIAGE of B3's heavy-chain reds (2026-10-13, lane b3tri, sonnet): make test reds = stale instruments, not B3 regressions (premul-table scan/dead-seed readers, endvar identity premise vs F2 tagged walk, cpset [2b] allowance for `eol_tail_plain`, K50 manifest: 24 end-pinned rows back to the gate class); recursion-identity red = escaped-paren classifier bug (pre-existing, split.rxt); test-axes rc 124 = 7200 s chain budget with no headroom since B4 (all 50 finished axes answer-identical). Tests/manifests only.
- `regimefacts_report.md` — FACTS (2026-10-13, lane regimefacts, sonnet; no timing, no design, no recommendation): Frank's "ocean liners and dinghies" split as numbers from existing data. Per-form fixed term F and per-byte c on the kit's Zen 4 vecspike log (walk 4.3 ns + 0.190 ns/B, n* 23 B; AVX2 10.5 ns + 0.0108 ns/B, n* ~975 B) and on the bench's Zen 1 `floor` rows (8.86 ns + 0.0168 ns/B, n* ~527 B; ~14.2 ns per landing, g* ~845 B); the 30,117 measured bench cells by length band (86% of short/match cells are dinghies by length; 74% sit within 2x the empty-call floor; 16% of throughput cells have a match every < 100 B); the gaps and the 92-cell grid that would fill them; six bench-only questions. Scripts and outputs in `regimefacts/` (own CLAUDE.md).
- `slotarms_report.md` — PREPARED, not timed (2026-10-13, lane slotarms, sonnet): pcrec's per-engine C_call / C_match / c_byte arms for the joint Zen 4 slot (6 cells, 14 arm lines, 56 arm-rows, ~5-7 min; kit ext contract); engines stamp-verified, no kit form on the path, 77 answer checks vs python re green; kit-harness layout + own `time.sh`. Files in `slotarms/` (own CLAUDE.md).
- `armread_report.md` — FACTS (2026-10-13, lane armread, sonnet; no timing, no recommendation): pcrec per-engine (DFA/VM/hybrid x p1/p2/p3) C_call, c_byte, C_match from the joint slot EXT rows; DFA/hybrid linear and separable (C_call 2.25/3.55 ns, c_byte 0.1885), VM C_call not separable (2.05 vs 3.9-7.2) and C_match varies with match density; crossovers L*, g*; vs kit walk 0.19. Inputs/script in `armread/` (own CLAUDE.md).
- `r17d_report.md` — [MEMFN] R17-b's OWED CHECKS (2026-10-12, lane r17d, opus; no emitted byte moved, no abi event): sabotage rows S820-S843 per setfind.md §12.5's rev 2.3 table (cover-search plants in the pruned search, cache-path rows with gcov dynamic reach via `tests/memfn/setfind_reach.sh`, S823/S838 UNREACHED until the SIMD arms, S839 RESERVED), the new mech arm `g2setfind`, T2's golden pin (`tests/memfn/pins/setfind_terms.tsv`, `setfind_t2.py`, its own round-trip arithmetic), T4's `pcrec_cube_of` cross-check (`setfind_t4.c`), G2's Q8 / shadow-hook batch / Q10, the `init` C-check, and A-N2 documented (U1 covers it). Every row's solo mech verdict and log path is in the report's table.
- `vecspike_reading.md` — the vecspike + vecspike2 TIMING READING (2026-10-13, lane spikeread, sonnet, read-only over the kit's spike1 slot logs `worktrees/memfn-slot/spike1/{time.log,v2/time2.log}`; Zen 4 CPU 14, 5 launches). Reports, per cell and width (8 B / SSE2 / AVX2), the kept find vector against the walk and against the same width unkept; the alignment prologue; vecspike2's multi-position dfa-hat filter; a verdict for each prediction id; and which of R17-b ALPHA's 30 losing groups each variant turns. Interpretation is labelled (§7).
- `costmodel_report.md`, `costmodel/` — the search-form COST MODEL BY REGIME (2026-10-13, lane costmodel, kit-manager-spawned; analysis only, no clock, no build): R17-b's ALPHA, the vecspike/vecspike2 variants and slot2's kernel sweep placed in three regimes split by two counted facts (DINGHY L < 64 B per call; TUG g < 18 B per use; LINER), re-scored in absolute ns and ns/MiB (the 62/87/11 tally weighs −0.68 ms of wins against +2.48 ms of losses, 85% of the loss in three 1 MiB dense rows), the per-form mechanical terms (cold/warm per-use, per-byte rate, wasted scan, fresh-subject branch term) with fit quality per regime, the gap-not-bytes density answer and crossovers, the closed-form estimator with a priced row table (`costmodel.py --price`), the regret of each information source per regime (SIMD-off needs the gap, SIMD-on needs the call span, the D165 iterator with KEEP needs little), rules of thumb and the owed measurements.
- `grid1_report.md`, `grid1/` — the joint timing slot for costmodel §F F1/F2/F3, BUILT AND CHECKED, NOT RUN (2026-10-13, lane grid1): design, counts, gate and findings in the report; `grid1/README.md` is the arm contract external sets (lane slotarms) plug into; slot dir `worktrees/memfn-slot/grid1/`.
- `gridread_report.md`, `gridread/` — the READING of the grid1 slot (2026-10-13, lane gridread, analysis only): noise and NULL rule, costmodel's terms re-fitted as absolute per-arm fits (the walk pays +4-5 ns per unpredictable fresh landing; c_cold ~2.5 ns for every form; SIMD F = the walk's at n >= 64), costmodel's estimator out of sample (sign 81/78/99%), measured g*/L* (W=64: g* 4-5 B, L* 15-30 B), regime boundaries, the fresh/shape/alignment/stateless/hat axes, the re-priced table and regret per information source, and the §E rules verdicts; `python3 -I gridread/gridread.py OUT`.
- `regeval_report.md` — the [REGIME-EVAL] design lane's delivery record (2026-10-13, lane regeval, design only): points at `docs/design/memfn/regime_eval.md` and its in-sample replay prototype `docs/design/memfn/regime_eval/`.
- `r17bp_report.md` — R17-b′'s design note (2026-10-14, lane r17bp, opus, design only): delivers `docs/design/memfn/r17b_prime.md` (the candidate-finder table, the emitted N dispatch, D166's measurement table, contract gaps, bytes/abi/stamps, denies and controls, acceptance, Q-R17P-1..8) and its compile-only instruments `docs/design/memfn/r17b_prime/` (cover-shape census, size twins, walk-helper asm check).
- `r17bp3_report.md` — R17-b′ design note REVISION 2 (2026-10-14, lane r17bp3, opus, design only): `docs/design/memfn/r17b_prime.md` rev 2, the ONE design for the kit's first candidate-finder delivery against MAIN's code: scope (set FIND, one-byte stops, presence + handoffs as one window request), `fd_rows[]` with a SLOT column (21 rows designed, 18 locked at B4), the step plan B0-B9 (B0-B3b zero-mover = the first delivery; B4 the routing commit/lockdown, one abi event), the contract (a PRESENCE span class, range binding, proven facts for pcrec's six readers, K65 per consumer, C-1..C-16 mapped), measurements M1-M23 (8 ABSENT) with cards, ONE zen4-grid2 slot (~88 min required, ~96 with optional), R17-b″'s seam, Q-R17P-1..8 closed and Q-R17P-9..14 new, findings F10-F21.
- `r17bp4_report.md` — R17-b′ design note REVISION 3 and its panel record (2026-10-16, lane r17bp4, opus, design only): `docs/dev/reviews/2026-10-16-r1-memfn-r17bp.md` (70/70 ids dispositioned) and `docs/design/memfn/r17b_prime.md` rev 3: the define-time query `mf_ask` (facts in, form CLASS out; lands in B1, B2 depends on it), sites per activation (`attempt_entry` the third caller, two sites on a hybrid), `fd_rows[]` as a `kit_table` with one comparator, link attributes, `basis`, a `routed` bit (23 rows, 19 locked at B4; D1c, D1w, F2, R7w), artifacts-only zero-mover with sweeparm's arms and declared listing deltas, M as a parameter, K5/S per D167 add. 1, grid2 ≈ 91-129 min, predictions against main's walk; Q-R17P-15..25.
- `regeval3_report.md` — [REGIME-EVAL] regime_eval.md REV 2 (2026-10-14, lane regeval3, opus, docs only plus `regime_eval/rev2_arith.py`): the D6 panel r1's 33 ids applied and marked `[r1 <id>]` with a by-id map (§R): the blinded pick oracle as a D27 cell task, UNSCORABLE twin-owned H rows and C2, every bar a formula in walk-cost units with quadrature noise, power floors, G0 and a sealed holdout, G2 caps from zen4-grid2's streamed in-sample cells, CB out of the denominator only with condition 3b, cross-fit regret, SET-MISMATCH anchors, J2a under the bench boundary, the `picks.tsv` interface, ~431 min in five judge slots; Q-REVAL-12..16.
- `sbscope_report.md`, `sbscope/` — D161 addendum 14 SCOPING (2026-10-14, lane sbscope, opus; read-only, no `src/`/`memfn/` edit, no timing): the single-byte FIND's move into the kit. Inventory of every pcrec-side one-byte/set scan decision on main (the `cand_derive` count rule, the NEXT rows, the VM hat's Q-R5 table rule, MLINE's `attempt_cand`, PRESENCE/G1, the handoff K admission, R4) and the six pcrec readers of the scan form; what NONE means per site (answer- and give-up-safe on DFA consumers; NOT on the VM hat or the no-scan VM-route pre-check, GIVEUP1 groups E/F/F5, D158); the zero-mover conditions F1-F8; libc today (memchr/memcmp, no deny on the plain PF rows or MLINE; three sites with no libc-free row); MLINE as D161 add. 7's context predicate; requests P1-P8 / kit work K1-K8; census over corpus/bench/rwquest (rwquest 74/172 single-byte; the ruling's 92 not reproduced).
- `pcscope_report.md`, `pcscope/` — D161 add. 14's one window request, the PRESENCE and HANDOFF side (2026-10-14, lane pcscope, opus, read-only scoping): inventory of the pre-check/handoff decisions with file:line on main, the give-up obligation (only no-DFA-scan routes: 248 default / 2,299 `--engine=vm` corpus artifacts; three witnesses), presence as a span bounded below only with RANGE-level binding, R-18/window_contract impact, zero-mover conditions, request lists, and the population census (`pcscope/census.py`, `kinds.py`).
- `winreq_report.md` — the ONE window-request list for D161 add. 14 (2026-10-14, lane winreq, opus, docs only): sbscope + pcscope merged and deduped (11 pcrec-side items, 13 kit items, 16 `window_contract.md` revision items, 12 rulings Q-WR-1..12 incl. Q-PC-1..4), the knowledge that prices the pre-scan row (E, N, M, the missing consumer cost, rx_iter state bytes 24/32/40/48), merged zero-mover preconditions and 17 sabotage ids needed.
- `rwcorpus_report.md` — FACTS (2026-10-14, lane rwcorpus, sonnet; no patterns, no timing): held-out real-world SUBJECT corpus recipe for [REGIME-CORPUS] step 1: 7 classes (logs, code, prose, structured, markup, non-English, binary-ish), ~600 MiB incl. raws in gitignored `worktrees/.corpus/`, 88 sha256-pinned manifest rows with licenses, scrubbed of IPs/emails; per-file shape tables; Arabic/Devanagari not found license-clean. Scripts in `rwcorpus/` (own CLAUDE.md).
- `msetdes_report.md` — [MEASURE-SET] design lane delivery record (2026-10-14, lane msetdes, design only): points at `docs/design/measure_sets.md` (format, store, loading, kit channel, listing, envelope, install tool, checks, Q-MS-1..8).
- `rwquest_report.md` — BLINDED USER QUESTIONS (2026-10-14, lane rwquest, sonnet): 177 PCRE2 questions over the 7 corpus classes (~25 each) with flags, run mode, guessed vs python-measured frequency (160 compile in python re, 17 py-unsupported with hand equivalents); findings: every prose and non-English file is CRLF, head-sample counts mislead on sorted files, two non-English files are not what their name says. Files in `rwquest/` (own CLAUDE.md).
- `msetrev_report.md` — [MEASURE-SET] design REVISION 2 (2026-10-14, lane msetrev, design only): applies the D6 panel r1 to `docs/design/measure_sets.md` (section wire shape, one canonical key + cards, ksgen C pre-parse, MOVERS at landing, latest-set default until M2, empty/on-load stamp + rx_info mirror, R-MS1..5 requests, transitive staleness, reader-owned envelope direction, per-group gates/PARTIAL, REACH floors, the shared `src/core/ksrc.c` knowledge-source module); both panel questions RULED (D166 add. 2); §9 = [KNOW-SRC] (module + one census tool, built first, round-trip identity, analysis-format open item).
- `iterdes_report.md` — [FINDALL-NEXT] DESIGN (2026-10-14, lane iterdes, opus; design + hand twin, nothing under `src/`/`tests/`, no clock): `docs/design/findall_iter.md` (rx_iter with S = 56 B derived from a storage-row table, `<prefix>_next` = one exported call per match, PCRE2 global iteration via the `reports_empty`-gated retry, the kit seam, the parity gate's design, the abi event and its readers, S923-S942, stages I0-I4, four questions for Frank) and `docs/design/findall_iter/` (libpcre2 global-loop semantics probe over 29,502 corpus pairs: 1,063 differ from §3.1.3's loop and 374 refute its subset claim; the iterator hand twin, 60 cells ALL OK incl. 25 retry cells against libpcre2; init and static-label codegen probes). (Revision 1's numbers: S = 56 B and the FRESH_AT state are superseded by revisions 2 and 3, `findall_iter.md` §1.3/§R3.)
- `iterrev_report.md` — [FINDALL-NEXT] `findall_iter.md` REVISION 2 (2026-10-16, lane iterrev, opus; design text only, nothing measured): the iterator as compound controllers (`next` = `iterate`, the retry a guarded `first-nonzero`, split's combinator, with a `meter` column), `__find`'s layout from the part-layout row (revision 1's §2.2 kept as the `0` cell), internal batching in `<prefix>_buffers`' new `batch` region (identity to K = 1 by construction; ships in I1 only if the parity slot's `B64` arm wins), `(s, n)` bound at init with setters, F-1's residual twins, S derived from declared words (64 B today under D167 add. 1 A10), a NEW-DATASET section; Q-I1..Q-I4 for Frank; findings F9-F13; sabotage proposals S1009..S1016.
- `iterrev3_report.md` — [FINDALL-NEXT] `findall_iter.md` REVISION 3 (2026-10-16, lane iterrev3, opus; design text plus one compile-only layout probe): panel r5 discharged (all accepted except IT4, rejected by D165 add. 3). No owner check, so misuse is undefined; the batch region comes through `rx_iter_batch`, not `<prefix>_buffers`, with the batch ABI unconditional in I1 and the fill an `iterate`-row cell; S deferred to I2; bind normalizes fields (IT1); a drained batch ends without searching (IT2); §3.4a conditional on Q-I1; one plant and floor per residual twin in `make test-codegen` (`-fPIC`); a target per detector; sabotage rows S1038..S1046. `sizeof(rx_iter)` measured at 96 B (I1) / 160 B (I2); revision 2's layout was 152 B, not the predicted 160 B.
- `rwquest2_report.md`, `rwquest2/SEALED.md` — BLINDED USER QUESTIONS, second sealed reserve "j1b" (2026-10-14, lane rwquest2, sonnet): 165 PCRE2 questions over the 7 corpus classes; only the sha256 is committed (`rwquest2/SEALED.md`), the content is withheld in `worktrees/.corpus/sealed/` (gitignored). Report: method, disclosure, data surprises, no question content.
- `cmpentry_report.md` — every exported entry as a compound controller over shared parts, and the dial deciding inline vs shared (2026-10-14, lane cmpentry, opus; assessment/design only, no `src/`): delivers `docs/design/compound_entries.md` + `docs/design/compound_entries/` (entry map; gcc's two copy/inline refusals as hard constraints; shared-part cost 5-29 callgrind Ir per call, PLT +4.8; a `part-layout` dial row generalizing `--vm-entry-shape`, cells `†`; one `entry_rows[]` table with derived edges, E0 before the iterator's I1; F-1 the compound controller PLT-calls `_next_pos`/`_valid_upto`).
- `cmprev_report.md` — `compound_entries.md` revision 2 (2026-10-16, lane cmprev, opus; design text only, no `src/`, nothing measured): D163 addendum 7 applied. Five distinct pinned part-layout policies, a static edge rank R0-R3 as the hotness vocabulary, `θ_hot` as the one set-read value (declines when absent), one first-match table L0-L11, the family lens and the iterator's consumption table; Q6-Q9 for Frank.
- `fddocs_report.md` — docs-only sync of the kit's record-branch documents (lane/memfn-r17) onto main (2026-10-16, lane fddocs): per-path class and action.
- `grid2p_report.md`, `grid2/` — the PREP lane of the zen4-grid2 timing slot (2026-10-16, lane grid2p, sonnet; builds and checks the harness, does NOT run the timed slot): r17b_prime.md §5.4's one streamed-condition slot as `docs/dev/lanes/grid2/` (extends grid1: three new mkvar variants — dispatch twins, the walk-in-helper scaffold, the one-byte/NONE arms —, the streamed subject generator E4 imports, libpcre2 10.46 as the gate's oracle, method `kit-grid@2` with `walk#c` and the pre-registered rerun rule, one `slot.sh` that builds, gates and times and ends COMPLETE/FAILED in `slot.status`, the D166 add. 1.1 counter suggestion with its check). The report carries the DRY run's verdict, the full-slot wall estimate, the deviations from the spec text and a charter-vs-committed checklist.
- `fdb0_report.md` — [MEMFN] R17-b′ step B0, R17-a's seam PORTED to main (2026-10-16, lane fdb0, opus; `MF_SITE_ABI` 10 -> 11, no pcrec abi event): R17-a's seven code commits cherry-picked clean onto main 063b4a4b4 (the kit files had not moved; emit_dfa.c/emit_vm.c/internal.h auto-merged), the N2 `pf_walk` floor ported from slot24 (608765 -> 430563), one stale `src/gen/CLAUDE.md` sentence fixed. emit_sweep 0 movers on plain/start arms/`-fmemfn-simd`/`-e utf8`/`--engine=vm`/all variants, trace SET gate clean (the two rc 1 runs are main's stale floors, identical both sides); memfn sections, registry, rxtsource, codegen, G2 quick green; S846-S849 + S478 DETECTED solo. make test, the 51+6 derived mech rows, G2 full and the N2 census OWED to the kit slot.
- `grid2r3_report.md` — the zen4-grid2 harness brought from r17b_prime.md rev 2's §5.4 to REV 3's (2026-10-16, lane grid2r3, sonnet; builds and checks, does NOT run the timed slot): item 2a (N = 33..46), 3a (three cover shapes), 3v (VM_ATTEMPT cell `o-vm`), NONE as an extra arm, the cross-launch rerun trigger, `provcheck.py` (the compiler's commit/abi/staleness recorded, every timed arm's signature and route asserted, the rev-3 items censused against literal expectations; exit 4), the plants for all of it, grid2p's deviations 1-8 re-judged, the new wall estimate at 3.4 and 5 launches. DRY, no-clock gate and plants verdicts in the report.
- `msrev3_report.md` — [MEASURE-SET]/[KNOW-SRC] design REVISION 3 (2026-10-16, lane msrev3, opus, design only): answers the r2 light re-check of `docs/design/measure_sets.md` (all 8 majors + 11 minors accepted, n7's normalization deferred to M4): the fourth kind (evaluator params, §9.11 format), every resolver divergence a kinds-table column, digest ITEM/STAMP roles with literal grandfathered domains, R5 decoded = independent, the census as an `emit_sweep.py --data` mode, the movers census keyed by transition, R-MS6, libc-only parts with the kinds table at the library tier; OQ-1 (who reads evaluator params) for Frank; finding F13 (15, not 11, sabotage rows anchor in findings.c).
- `cmprev2_report.md` — `compound_entries.md` revision 3 (2026-10-16, lane cmprev2, opus; design text only): panel r3's 27 findings discharged. Changes: an artifact table first (T0 `0`/`†`, T1/T2 `+1`'s declines); an OWNED row P1 (the VM entry chain, [OPT-1]'s `_deep`, the seam); one `copyable` fact; a wrapper table; layout rendered after every length decision; `entry_rows[]`'s rank column as new E0 data; `θ_hot` gains `none`; only `_WHY`/`_THETA` stamped. The family recount drops the unification-threshold argument. S999-S1008 proposed; Q6-Q9 open.
- `wcfix_report.md` — window_contract.md REVISION 3.1 (2026-10-16, lane wcfix, docs + compile-only censuses): panel r4 discharged in full (B1 by a non-raising offer plus rule 9 "an underivable kind refuses iff consulted", with the refusal population counted across the analysis axis; the render point after `mf_art_end`; content-sourced provenance as Q5; X1's perturbation check C-PERT, whose prototype found F-5, the stamp reporting only the final attempt, now Q6). Proposes S1027-S1034; names the owed `measure_sets.md` render-point sibling edit.
- `cmprev4_report.md` — `compound_entries.md` revision 4 (2026-10-16, lane cmprev4, opus; design text + scratch-grade compile-only `.o` size probes): D163 addendum 8 applied. The part layout becomes three VALUED controls: `--part-layout=CLASS:V` over four classes, `--part-inline-rank=R` (θ_hot's manual setting; `measured` reads the set) and `--part-residual=V`. The five positions are preset rows of control values in `TUNE_TABLE`, and an explicit control beats the preset. Part-table rows P1-P10 are control rows with the constraints first. Held requests are stamped `/held`, never refused, and `<PREFIX>_PART_LAYOUT` returns. Also: Q6 ruled, Q7-Q9 reframed, spec hunks owed at E1. Findings: the value parameters have no single-source table (U-V), and the largest `.o` lever is the owned `--vm-entry-shape` (+40..86% `.text`). Three new sabotage plants need ids.
- `e0build_report.md` — [COMPOUND] E0 BUILT, the zero-mover `entry_rows[]` (2026-10-16, lane e0build, opus; no abi event): E0a (controller rows over part references, each with a shape `when` and a hand-written RANK R0-R3, the compound controller's rows and operand ids; an always-on both-walks oracle against `entry_edges[]`, 0 disagreements over 29,848 corpus compiles) then E0b (the closure reads the derived edges, the hand list deleted, `PcrecEmitIn.edge_rank` reports them); the rank fixture `tests/compound/entry_ranks.tsv` + `check_entry_ranks.py` (every rank witnessed; the hybrid re-seed population 910 R3 / 449 R2 held to the emitted text), S1008. E0c (per-combinator entry emitters) NOT built. The emit_sweep zero-mover proof and `make test` are a detached chain on `.lift` (`build/land/chain.sh`).
- `clscand_report.md` — [VM-CLSMASK] candidate census (2026-10-16, lane clscand, opus; measurement only, nothing under `src/`/`tests/`): delivery record for `docs/dev/clsmask_candidates.md` (per-site class-test instrument over every VM-routed artifact, validated against walk_survey's load hooks; ranked candidates, ipv4 verdict, five timing candidates).
- `e0c_report.md` — [COMPOUND] E0c BUILT (2026-10-16, lane e0c, opus; zero movers, no abi event): every exported matcher entry written through its `entry_rows[]` row's combinator emitter (`src/gen/emit_comb.c`: forward, finish-at, locate-then-finish; first-nonzero in emit_compound.c), the combinator column read (`pcrec_entry_comb`). Sampled emit_sweep 0 movers, test-codegen/test-compound green, S1069-S1078 hand-validated, S179/S180/S183/S190 re-aimed; the full every-arm sweep, make test and 31 single-row mech rows are a detached chain on `.lift`.
- `ksrc_report.md` — [KNOW-SRC] K0 + K1 BUILT (2026-10-16, lane ksrc, opus; no abi event, zero movers): the knowledge-source parts `src/core/ksrc.c` (libc-only: name rule + classification, the one stop loop `pcrec_ks_resolve`, fill-only `pcrec_ks_pick`, `pcrec_ks_digest` with literal NUL-inclusive domains), the analysis and `lib` rows (`src/parse/ks_analysis.c`, `ks_lib.c`; every divergence a column, incl. two beyond §9.5: `join` and the nouns), the kinds table at the library tier; `emit_sweep.py --data` (analysis by the `-DPCREC_KS_TRACE` lookup trace with the stamp as cross-check, limits by `-D` builds) reproducing hand-made movers lists on both fixtures (`tests/findings/data_census/`, tests/findings sec. 13); K1's rewiring of rxt_find's stop loop, both `lib` searches, the CLI's fill-only and classification and findings.c's two digests, with the `-DPCREC_KSRC_BOTHWAYS` debug check; the derived edit set + re-aim map (`docs/design/measure_sets/`: S313 RE-AIM into `pcrec_ks_pick`, S309/S255 RE-RUN); `tests/findings/ksrc_zero_mover.sh` (655 resolution cases, 0 differ); S963/S986/S989/S1049/S1050. The full emit_sweep zero-mover sweep + `make test` are a detached chain on `.lift` (`build/land/chain.sh`).
- `comppin_report.md` — main merged into the kit branch (E0 + swfix), composition floors pinned for `-fmemfn-simd` / `-fcomments` (2026-10-16, lane comppin): measured 37/106, self-test plants.
- `fdb1_report.md` — [MEMFN] R17-b′ step B1, the facts, the query and the finder table, UNROUTED (2026-10-16, lane fdb1, opus; `MF_SITE_ABI` 11 -> 12, no pcrec abi event): `body`/START, `mf_ask` + pcrec's trace-build reader shadow, `mf_measures`/`consulted`, `mf_analysis` declared, `mf_form_hash`, `fd_rows[]` (19 rows) with listing, cards, sets, the harness lever and the committed predicted-mover manifest; five `fd-*` denies. emit_sweep 0 movers on every arm, stream 5 = the declared five rows; seven sabotage rows DETECTED solo. Registry and G2 quick re-runs OWED after three check fixes.
- `b1fix_report.md` — lane b1fix (2026-10-17, sonnet): main (int3: B0 + E0c + KNOW-SRC) merged into the kit branch with zero conflicts, then B1's triage reds: cli/CLAUDE.md reworded so the G7 lever fence stays green (no allowlist widened), run_axes.sh's memfn reach bounded by `$TIMEOUT_BIN` for K37 (reach measured 144 s vs a 3600 s ceiling), PL14 already fixed by main. Finding: `memfn_arm.py` has no MEMFN_CLASS rows for B1's five `fd-*` denies (test-axes memfn arm red, measurement owed).
- `fdclass_report.md` — the memfn arm's five missing classes (2026-10-17, lane fdclass, sonnet): `fd-r0`/`fd-r5`/`fd-r8`/`fd-ndisp`/`fd-d1` measured by runaxes' method at the B1 tip (every cell differ 0 of 4624, 40 rows) and entered as ASSERT_ZERO in `MEMFN_CLASS`; memfn arm 245/0, strict and test-codegen green. `fd-d1` becomes DIFFER at B2 (D1 routed, ~1,004 sites to D1w's walk): B2's landing must re-measure it.
- `fdb2_report.md` — [MEMFN] R17-b′ step B2, one-byte FIND routed (2026-10-16, lane fdb2, opus; `MF_SITE_ABI` 12 -> 13, no pcrec abi event): D1/D1c/D1w `routed`, the one-byte site as a SET term with the table offered, miss/move as hooks (the kit writes guard, post-test, bounded block and moved test), `site_kind`, `need`'s UNSTATED zero, G1/R4/L4 on `mf_ask` with the shadow retired, F-B1-3 via `mf_class.proven_prev`, the harness-only arm-entry counter (R-MS6), and fdb1's floor token corrected to `kit.eps.streamed.slope` (separate commit). emit_sweep 0 movers on every arm except the declared `--memfn=no-fd-d1` flip (1,004 / 985); mech rows, SKB2 and the routed census were still running in the detached chain at hand-off.
- `fdb2land_report.md` — R17-b′ B2 landed onto the new kit base (2026-10-17, lane fdb2land, opus; no abi event): main aa66dbd64 merged clean, then lane/fdb2 with two doc conflicts (cli/CLAUDE.md keeps the no-spelling reword with R-MS6 described by effect; the lanes index). `drop_rms6.diff` was regenerated and applies. `fd-d1` was re-measured as DIFFER (1,004 / 985 on c-default, 0 on c-vm, both layers), and the memfn arm reads 257/0. All memfnfinder rows are DETECTED solo after the summed-count fix (S1080/S1081/S1083 included). The six light sweeps against the new base show 0 movers except the declared fd-d1 flip. Suites are green except test-compound's fence (main's ruling 4 pending). The heavy-slot OWED list is in the report.
- `r23_report.md` — [MEMFN] R-23 (2026-10-17, lane r23, sonnet): `mf_site.body` is a STATED fact, MF_SITE_ABI 13 -> 14 (no pcrec abi event, zero movers). The kit's `site_check` refuses an UNSTATED body (and PARAM / out-of-enum, as before); pcrec's common constructor writes none and its six builders state ONESHOT; G2 and the finder check state every body value; S1089 DETECTED, S919 retired UNREACHED (its plant acts on a state no site reaches). The reader and builder lists by grep, the abi readers, six emit_sweep arms + the memfn reach arm at 0 movers, and the OWED heavy list are in the report.
- `e1build_report.md`, `e1build_evidence/` — [WINDOW-E1] E-1 BUILT (2026-10-17, lane e1build, opus; no abi event, zero movers): every compile attempt builds the kit's analysis object once, eagerly, after its chain resolves (`pcrec_memfn_analysis_build`) and hands it to `mf_art_begin`; `find_queries[]` is the query vocabulary's one home; the byte-rate derivation is split into a non-raising status derivation and the ask path's raise; `pcrec_find_offer` evaluates T-KIND; each data block carries its provenance stanza through findgen. Departures D1-D8 (the kit layout lacks `bytes`/`fidelity`; `fidelity synthesized` is a prior per D162 add. 4; the trace lives in the KS build), the G1-E1 emit_sweep product (`g1e1_sweep.sh`), C-E1-1..6 and C-PERT (run_findings_tests.sh sections 14/15, structural_check.py S4), sabotage S991-S996/S1027-S1031/S1034 with a light pre-check (`plant_precheck.sh`), and the owed heavy list.
- `r24_report.md` — [MEMFN] R-24 (2026-10-17, lane r24, sonnet): `mf_prov` carries the answering block's `bytes` and `fidelity` (an UNSTATED zero; the findings vocabulary's three tokens), MF_SITE_ABI 14 -> 15 (no pcrec abi event, zero movers). pcrec's mapping is `pcrec_memfn_prov_stanza` (src/gen/memfn_sites.c); no kit row reads either field (grep-checked); finder_check family L with `tests/memfn/prov_check.c`; S1092 DETECTED. The vocabulary's source, the abi readers, six emit_sweep arms + the memfn reach arm, what E-1's merge must wire and the OWED heavy list are in the report.
- `rpunion_report.md`, `rpunion_evidence/` — [WINDOW-E1] RP + the union over compile attempts (2026-10-17, lane rpunion, opus): RP renders `<PREFIX>_FINDINGS` and `.findings =` after `mf_art_end` over a second mark kind (`pcrec_emit_ks_mark`), zero movers (C-RP: the G1-E1 emit_sweep product, `census.py` unmasked, the 97 compound witnesses); then the stamp lists a query any attempt (or compound part) asked (`Ctx.find_union`, harvested at `job_cleanup`; `PcrecPartFacts.find_consulted`), abi 78 -> 79, readers by grep, spec hunks, mover census (`census.py --mask-abi`: 114 stamp-only movers, the 2 F-5 witnesses plus 112 compound shells under the `-fno-req-byte` arms), C-PERT's F-5 bucket retired (before red / after green, both slices), S314/S693 re-aimed. Departures D1-D10; the compound movers (D5) are the one point for the manager to confirm.
- `b3a_report.md` — [MEMFN] R17-b′ step B3a, the ST3 shadow (2026-10-17, lane b3a, opus; `MF_SITE_ABI` 15 -> 16, no pcrec abi event, zero movers vs 184fc9110): presence STATED on the merged site (`mf_site.pspans` + `head_max`, `mf_span_class`, PR-5/6/7), PRES unrouted; KW-8's kit ports of pcrec's five priced picks (`memfn/src/presence.c`, `mf_pres_ports`) compared beside pcrec's own in the trace build (100% agreement over corpus/bench/rwquest, per-pick non-trivial floors, a planted disagreement per pick); the PR-11 control over count-collapsed hybrids; the three main-side PROPOSED diffs (DELEG_SITES `entry` column, site-manifest use points, C10 presence fixtures) under `docs/design/memfn/r17b_prime/b3a/proposed/`; S1093..9 all DETECTED. The pcrec builder lines are flagged for main's review in §1; OWED heavy runs in §7.

- `ksrc23_report.md`, `ksrc23_evidence/` — [KNOW-SRC] K2 + K3 BUILT (2026-10-17, lane ksrc23, opus; no abi event, zero movers): K2 deletes K1's `-DPCREC_KSRC_BOTHWAYS` copies and the `pcrec_find_name_ok` wrapper, turns `scripts/findgen.c` into `scripts/ksgen.c` (`ksgen KIND OUT FILE...`, an arm table keyed by the kinds table) and `gen-findings` into the instance of one static-pattern rule `gen-<store>` (the generated table moves one comment line, `findings.o` byte-identical, `gen-tables` clean after); K3 adds part 6 (`KsOut`, the row's writer and derived-section columns, `pcrec_ks_view_write`, `pcrec_ks_derived_section`), the analysis kind's canonical view (a normalized `.rxt` that IS a loadable bundle; blocks in file order) and decoded view, `--list-analysis NAME --view=V`, analyze/'s whole-bundle reader and `--dump-doc`, and `tests/knowledge/` (`make test-knowledge`, R1-R3/R5 over 40 items, mech arm `knowledge`, S961/S962/S984 re-stated for the analysis kind and DETECTED). The derived K2/K3 maps are in `docs/design/measure_sets/`; departures D1-D11 and the owed heavy runs are in the report.

- `b3b_report.md`, `b3b/` — [MEMFN] R17-b′ step B3b, the PRES rows and D2 ROUTED (2026-10-18, lane b3b, opus; `MF_SITE_ABI` 16 -> 17, `MF_VOCAB` 3 -> 4, no pcrec abi event, zero artifact movers): `fd_pres` decides each presence span by the routed P0/P2/P3/P9 with P4 an order row; pcrec lays the pre-check out from the links and the kit checks the layout; `pres_proof` a stated site fact; bit 45 retired to `--memfn=no-pres-set-lead` with `PCREC_NO_REQ_SET_LEAD` a working alias (Q-19, tested); three kit denies (floor 11 -> 14); the declared stream-5 delta checked both ways; KW-8 on the kit-sourced proof 100%; S1103-S1110 new and ten rows re-aimed, all DETECTED solo. `b3b/` holds the PROPOSED main-side ENTRY-use diff and the OWED heavy `chain.sh` (own CLAUDE.md). Its §8 is lane b3bfix's review-fix round (b3brev): the derived mech rows, `presence_deny.rxt` and the deny-answers check, `kit_ask`'s one refusal path, the deciding PRES rows carried in `mf_class` (MF_CLASS_V 4), the PR-8 negative control, and S1122 (the P0-predicate-false substitution, placed by the kit manager).

- `e1_report.md`, `e1_evidence/` — [ENTRY-TABLE] E1 BUILT, the part-layout controls (2026-10-18, lane e1, opus), abi 79 -> 80: `src/core/part_layout.def`, three `pcrec_options` fields with `--part-layout=CLASS:V`/`--part-inline-rank=R`/`--part-residual=V`, the artifact / part / wrapper first-match tables in `src/gen/part_layout.c` (K, T1/TM/T2, T0/T3; P1-P10; W1/W2) read off the entry table's derived edges and rendered after every length decision (marks counted out of both decision views), TUNE_TABLE's three columns all `†`, the `<PREFIX>_PART_LAYOUT`/`_WHY` stamps, the `--list-axes` and `--emit-facts` sections, `tests/partlayout/` (an independent evaluator judging the object), the test-axes arm, S1111-S1118. Zero default movers by emit_sweep against c88537116 on the pre-bump commit. Findings: gcc accepts `always_inline` on an exported callee (no LK-9 detector); `shared` as `noinline` failed `-Werror` at -O1 on empty-language hybrids (a false positive, shown in `e1_evidence/`), so `shared` writes `noipa`; row TM added.
- `attrtab_report.md` — [ATTR-TABLE] BUILT (2026-10-18, lane attrtab, opus; zero movers claimed, no abi event): E1's `layout_texts[]` moved to `src/gen/attr_text.c` as the one value-to-guarded-text table (`PcrecAttr`, the `__has_attribute` guard stated once as `ATTR_GUARDED`), read by the VM entry chain's `ai`/`ai_body` (A1), [OPT-1]'s `_deep` `noinline` (A2), K24's guarded `noclone` (A3) and the part-layout table; each writer keeps its decision. `tests/partlayout/writers.tsv` gains a `text` column the census checks; S1113/S1119/S1124 re-aimed onto the table, S1123 (the noclone row's guard altered) new. The eight emit_sweep arms, eleven solo mech rows and `make test` are a detached chain on the rulings file's `GO attrtab` (`build/land/chain.sh`).
- `kvcensus_report.md` — the [KIT-VERIFY] proof census (2026-10-18, lane kvcensus, opus; compile-only, nothing under `src/`): the memo `../kvcensus.md`, instruments and data `../kvcensus/`; selftest 57/57, census 5,183/5,183 rows; findings: scan-restart origins (9% of PF/OFS sites), width-1 context already sent as a shifted origin, R-25's 524-site exposure.
- `u1design_report.md` — [KIT-VERIFY] U1 design note (2026-10-18, lane u1design, opus; design only, nothing under `src/`): delivers `../../design/kit_proof.md` + `../../design/kit_proof/` (WHOLE-COVER definition and stage-1 population 71 bench / 686 corpus; LOCATE row `cover` handing SPAN to the existing FIN2, T-PROOF folded into `cand_rows[]`; the `\b` context read off the anchored machine's seed table; R-26 drafted after R-25; [MATCH-KNOWN]'s first member; staging Z0-Z2 then B1; Q1-Q4 for Frank).
- `u1rev_report.md` — [KIT-VERIFY] U1 design note REVISION 2 (2026-10-18, lane u1rev, opus; design only): applies the r3 panel to `../../design/kit_proof.md` (§R2 maps every finding; `cover_conj[]`, the `span_facts` slice, R-26's `ctx[]` carrier and REQUIRED-all REPORT, harness-routed Z2 and B1 after B4, X0 per-byte oracle, S1130-S1148 PROPOSED); recount 66 / 560 native, 46 / 413 utf8 by `kit_proof/conj.py`; lists what it could not discharge.
- `u1rev21_report.md` — [KIT-VERIFY] U1 design note REVISION 2.1 (2026-10-18, lane u1rev21, opus; design only): applies the re-check of revision 2 to `../../design/kit_proof.md` (§R2.1). C9 now covers the walk at every depth 0..k (K1: `ab|a$\n` had been admitted and was wrong), and the admitted set is unchanged at 1,197. C2 is retired, so U-ctxorigin's joins are in U1. The note names `mf_preview` as the harness lever's kit channel, makes C14 equality on REPORT, re-aims S1136, declares S1143 UNREACHED and makes S1139 two edits. X0/X1 and the `span_facts` half of C8 are still owed.
- `ctxspan_report.md` — [DD-11.5] re-scoped design note (2026-10-18, lane ctxspan, opus; design only): `../../design/ctx_span.md`. It covers the D168 span-context producer (one `span_facts` walk, a first-match input table, `MkCtx` in `MkLang`, F-1 against kit_proof §5.2) and part 2's census by grep: 14 of 16 `multiline` reads deleted, `N_BOT_M`/`N_EOL_M` 9 deleted plus 2 fn-derived, 84 `A_BOL`/`A_EOL` lines stay. abi 80 → 81 with DFA list-order movers. It also lists the libpcre2 equivalence probes and Q1-Q6.
- `dd11set_report.md` — [DD-11] family survey (2026-10-18, lane dd11set, sonnet, survey only): delivers `../dd11_family_2026-10-18.md`; five-line state of [DD-11.5] and proposed dispositions.

- `rowfix_report.md` — two memfn kit sabotage rows restored (2026-10-18, lane rowfix, opus; tests/probe scripts only, no `src/`/`memfn/src` change). S689: `n2_census.sh` matched the floors summary as one spelling, so since b3breach appended `ask_mismatch=M` every N2 run read rc 4 and every `n2sample` row read DETECTED on a clean tree (fixed: read field by field); and the row's plant (kit_walk's empty-slot rule) had been an equivalent mutant since R-13 batch 1 put rows in PREFIX (55d5ece2c), so it was re-aimed at `fn_select`'s optional PREFIX walk (DETECTED, noend 33). S1085: since lmfacts (fe7ece905) the plant flips `\B(?<!a)d` to the handoff, so no PF site is defined and the asked-class hold had one side; a candoracle witness under `-fno-req-handoff` restores it (DETECTED 1/165). Finding: candoracle's reach test counts readers' reads, so an artifact selection move under a plant is invisible to it.

- `r25_report.md` — [MEMFN] R-25 (2026-10-18, lane memfn-r25, opus; no pcrec byte, no MF_SITE_ABI move): `proven0`/`proven_prev` name only bytes the selected row TESTS. `arm.tests` is a declared per-row fact (EVERY / REQUIRED / UNSTATED, every row writes it), `kit_class` reads it in one place and refuses a FIND row stating UNSTATED; the white-box fixture `tests/memfn/proven_check.c` (test-only rows, member-string oracle, three plants red then green); emit_sweep 0 movers on six arms (the start arm's rc 1 is a pre-existing b3b manifest pattern absent from the corpus); S1018/S1083 re-anchored. Full `make test` owed.
- `ctxspan2_report.md` — [DD-11.5] design note REVISION 2 (2026-10-18, lane ctxspan2, opus; design only): `../../design/ctx_span.md` rev 2 applies review r4 and rulings Q-r4-1..3 (the ONE 9-cell truth table, A1's per-direction absent read, the `\A`/`\z` second census with an NFA-level fold leaning, stage 1 EXACT items only with R-26.7 filed, the producer as the extended `kset_walk`, every list derived: abi readers by recipe, the sabotage population by edit set + anchor map, 5 retire / 1 re-aim / 24 re-run), plus kit_proof's r4 edits (B9, B1, Q-r4-3) and evidence `../../design/ctx_span/`; new findings N-1..N-3.
- `ctxspan21_report.md` — [DD-11.5] design note REVISION 2.1 (2026-10-19, lane ctxspan21, opus; design text only, nothing run in a bench window): `../../design/ctx_span.md` rev 2.1 applies critR's re-check (R1 the row-gated absent index, S341 re-aimed; R2 per-thread in-span narrowing with the narrowed sets in `MkLang` and `KsetWalk` unmoved, S1150 PROPOSED, kit_proof `[r4rc R2]`; R3 refuse-by-name; R4 edit set vs real diff; unlocks U1/U2/UL-k); the OWED list.
- `ctxbuild_report.md` — [DD-11.5] part 2 P2a-P2c BUILT (2026-10-19, lane ctxbuild, opus; abi 80 -> 81): `src/core/ctxfn.def` (the one 9-cell A_CTX truth table, derived predicates, the row-gated absent index R1), `(?m)^`/`(?m)$` as A_CTX rows built by the parser, the multiline field / `N_BOT_M`/`N_EOL_M` / newline row / `PCREC_NO_MLINECTX` deleted, run_mlinectx_identity retired, wordctx population re-defined, CK-8, sabotage S1151-S1161 + S341 re-aim + five retired; light checks only (bench window), the owed heavy list, the edit set regenerated from the real diff, the D62 addendum text.
- `devmethods_report.md` — the development-methods hand-off lane (2026-10-20, docs only): delivered `docs/dev/devmethods/` (the portable hand-off, 14 ranked proposals for this project, the four journal reader notes); lists what it could not verify.
- `ctxp2d_report.md` — [DD-11.5] P2d BUILT, the `\A`/`\z` fold at the NFA layer (2026-10-20, lane ctxp2d, opus; NO abi event, zero movers): `N_BOT`/`N_END` deleted, `^`/`\A`/`\z` lower through `pcrec_anchor_ctxfn` to ctxfn.def rows SUBJECT_START/SUBJECT_END (the AST kinds stay), the VM's two hand arms collapse onto `vm_ctx_row`, `Clo.bot_ok` deleted, `cr_ctx_reads` reads `ctxfn_reads_membership` (load-bearing through `clsctx`/views, not atoms: assertions §1d); CK-8 at 10 rows; S1171-S1176; light checks only, the owed heavy list.
- `ctxp2e_report.md` — [DD-11.5] P2e BUILT, the `\A`/`\z` fold at the AST (2026-10-20, lane ctxp2e, opus): `A_BOL`/`A_END` deleted, `^`/`\A`/`\z` are A_CTX pin rows (`pcrec_ast_pin`), ctxfn.def's CLASS column (derived by grid equality, static-asserted; CK-8's class half against libpcre2), the 8 §4.6 sites switch on `pcrec_ctx_class`; zero movers by the light probe (abi bump held for the manager); S1186-S1197, S49/S1174/S1176 re-aimed, S1172/S1173 gain a class second site; the owed heavy chain. `ctxp2e_rulings.md` — its rulings file.
- `runkit_report.md` — the run-control tool family (2026-10-20, lane runkit, opus; apply_here.md proposals 2 + 6 as one build): `scripts/boxlock` (flock box lock, nesting by token, orphan detection), `scripts/chainrun` (one chain/waiter per tree, DONE only after the last stage, heavy stages take the lock), `scripts/watchrun` (exits once on an actionable state, never on startup state), `scripts/verdict` (the one log-verdict reader); the lock wired into perfrun, battery.sh, mech, emit_sweep corpus runs, test-axes and test-ksweep (default on, waiting); self-tests plant each historical bug class; rulings owed in the report.
- `boxqueue_report.md` — [BOXQUEUE] BUILT (2026-10-21, lane boxqueue, opus; scripts and docs only): `scripts/boxqueue`, the box-wide job queue (jobs as scripts called `--dry-run` / `--ready` / work; exit codes 0/75/76/77; declared cap/patience/expect populations checked against the run's own log; one runner taking the box lock per job; `batch` from a chainrun stages file) with its 53-check self-test (10 plants); the `TOOL: DONE rc=N` completion convention (verdict, watchrun, emit_sweep.py's trailer); BOILERPLATE's `make mech IDS` template bug fixed. Requirements table, deviations, kit/bench opt-in and the bench inbox draft.
- `grid2read_report.md` — the READING of the completed zen4-grid2 timing slot (2026-10-16, lane grid2read, sonnet; analysis only, no timing, no build): r17b_prime.md REV 3 §5.4/§9.3's constants and predictions from `worktrees/memfn-slot/grid2/`, each with regime, layer, absolute floor and confidence, both layers (SIMD-off, SIMD-on). Contamination accounting for the 19:38:11-19:39:30 window: ONE visit (F3 `f3-dig` n64k, 45 launch rows), re-timed clean by the harness's own requeue, no required cell lost; three further load-suspect visits outside the window (two F3, one F1) treated per arm, with a 2-minute re-run of the two F3 cells OWED. `kit.eps.streamed.slope` 0.113% (regime split confirmed); beta by shape (V1 saves +42.0% on (1,0,0), +1.2% on (2,0,0), loses 13-46% on three shapes); M9's 36 B crossover and M15's gap threshold CONTRADICTED; the pay rule fails T2/T3 on every twin so B4 ships no dispatch; what B4's rows take. Scripts, `keys.tsv` (270 rows in the finder's spellings) and `SHA256SUMS` in `docs/design/memfn/r17b_prime/grid2read/`.
- `rev4_report.md` — R17-b′ design note REVISION 4 (2026-10-20, lane rev4, docs only): `docs/design/memfn/r17b_prime.md` rev 4 for B4. grid2read's contradictions are folded in, row by row with sources: R1 deleted, R0 retired, R5 on a stated regular regime, R2's unpaid dropped, no dispatch, F0/F1 not built, F2/P1 open. D169 (V1 under unknown landing predictability) is B4's default. B4's gates: D163 add. 8 met, E8 and M0 owed. The report also has the owed items, the pre-registered expected-loss rule, Q-R17P-26..28 with leanings, and a checklist.
- `rev41_report.md` — R17-b′ design note REVISION 4.1 (2026-10-21, lane rev41, docs only): `docs/design/memfn/r17b_prime.md` rev 4.1 applies three settled answers to rev 4's §7.3 questions. Q-R17P-26 (Frank): a set site's form is chosen by its cover's TERM COUNT, V1 at ≤ 2 and the walk at ≥ 3, so R7 keys on the count, R7w keeps only the 3+ case and the 54 no-key sites route by count (their split OWED to the regenerated manifest). Q-R17P-27 (Frank, YES): F2 defaults to V1 at B5 with its g = 2 cells named expected losses. Q-R17P-28 (kit manager): P1 recorded as fired on the letter, not built. Each edit maps to its section; the report has the charter-vs-delivered checklist.
- `adm1021_report.md` — F-3 registry text fix (the `^`/`$` row descriptions no longer name the deleted A_BOL; compliance section regenerated, no emitted byte moves, no abi event) + plan rows [MECH-REACHONLY] and [RECUR-AUDIT] (2026-10-21, lane adm1021, sonnet).
- `x0oracle_report.md` — kit_proof X0, the libpcre2 oracle on conj.py's reading (2026-10-21, lane x0oracle, opus; instruments in `docs/design/kit_proof/x0/`, no `src/`): NOT PASSED by the stop rule. It is clean beyond U1 on the 1,197 census-admitted patterns (0 part-1 differences, 18.95M differential cells), but two real reading defects turn up outside that population: R1, an unseeded entry read as row 0 (admits `\Zx`-class impossible bodies), and R2, the plain-walk hull dropping eol-view bytes (`(a$\n)|ab`). There are 99 admitted patterns outside §1.2's population. All plants go red, S1150's check included. Five oracle defects were found and fixed, one an upstream MIU anchored-skip.
- `reachonly_report.md` — [MECH-REACHONLY] (2026-10-21, lane reachonly, sonnet): `REACH_ONLY=1` for the sabotage matrix (reach probes on the clean tree, no plants; `mech-reach-only: DONE rc=N` trailer) + self-test + delivery-bar line; sweep wall time and today's unreached list owed (queued).
- `r26z1_report.md` — [MEMFN] R-26.1-R-26.5, kit_proof Z1 BUILT (2026-10-21, lane r26z1, opus; MF_SITE_ABI 17 -> 18, MF_CLASS_V 4 -> 5, no pcrec abi event, zero movers on the plain and rwquest arms, the rest queued as `500-kit-r26z1-heavy`): span 0's class stated (BOUNDED / CONTEXT), its prefix facts, `ctx[]`/`nctx` with `absent`/`consumable`, `read_floor`, `MF_SK_REPORT` refused at selection (no row), `mf_class.proven[]` with proven0/proven_prev copied; the generic row is the only one that tests context spans; checks `tests/memfn/run_proof.sh` (part `proof` of `make test-memfn-finder`), plants S1221-S1226 red. Findings F-1..F-5 (BOUNDED never stated by B3b; the class and field spaces full; a wider SATISFIES item proves only its outermost position; consumer's zero is RESULT).
- `m0build_report.md`, `m0build/` — [MEASURE-SET] M0 BUILT (2026-10-21, lane m0build, opus), abi 81 -> 82 with the K112 rider: the measures kind row (`src/core/ks_measures.c`, the section-TSV reader in ksrc part 1), `measure_store/` with `zen4-grid1@1` as the `idk` default, `--measures` + the `measures` config line (fill-only), `<PREFIX>_MEASURES` + `rx_info.measures` (`""` on every artifact: no kit row consults a set before B4), `--list-measurements` with its views, `docs/spec/measures.md`, R1-R5 against an independent reader, S1227-S1246 (the design's ids renumbered, table in §5). `m0build/census.py` is the mover census (base vs lane, five arms, the declared scaffolding removed; it also writes `measure_store/movers/0001.tsv`). make test, the census and 31 mech rows are queued boxqueue jobs; verdicts OWED (§7).
- `r26zk_report.md` — [MEMFN] R-26.6, kit_proof Zk BUILT (2026-10-21, lane r26zk, opus; no MF_SITE_ABI move, no pcrec abi event, zero movers expected, the nine arms + mech + make test queued as `500-kit-r26zk-heavy`): the kit's class and field sets widened to 128 bits (`kit_set`, F-2), the REPORT kind's own class, the REPORT row `RPT` UNROUTED (the composer's form held to prove every REQUIRED set exactly; otherwise it does not apply, never NONE), the harness-only `mf_preview(art, "R-26.6")`; checks in `tests/memfn/run_proof.sh` families C/D; sabotage S1251-S1256 (ZK6/ZK7 proposed without ids). Questions Q1-Q4 and findings F-1..F-3 at its top.
- `x0fix_report.md` — kit_proof revision 2.2 (2026-10-21, lane x0fix, opus; no `src/`): fixes X0's R1 (kvdfa and C6 read the EMITTED entry constant on both arms) and R2 (the hull includes the byte consumed through the eol view at a subject-final `\n`, per the true-set ruling; plant `plain-walk`), corrects §5.2's C8 sentence, files U20 (the documented MIU skip applied before ANCHORED), adds the table-side K35 count (`conj.py census` F). The recount and the X0 re-run ran (`300-x0fix-recount`, `530-x0fix-x0run`) and lane x0read read them: **X0 PASSES** on revision 2.2's reading (0 differences beyond U1, every plant red), the population is 79 / 712 native and 51 / 526 utf8 patterns (1,288 distinct), one inconclusive-cell caveat; the report's "READ (x0read)" section has the numbers.
- `b4prep_report.md` — R17-b′ B4's five pre-brief OWED items (2026-10-21, lane b4prep, opus-tier; measurement and record only, no kit code): the V1 attribution (text, object code and driver byte-identical in grid1 and grid2 on the six shared cells, so the text does not explain M9), main's walk against the slot's walk (identical but for the abi number and one unread stamp macro), the pre-registered expected-loss list with the relay draft and one rule gap for main, the term-count lever set and tooling for the regenerated mover manifest; the F3 re-time and the manifest sweep are QUEUED (`520-kit-b4prep-f3rr`, `521-kit-b4prep-manifest`) and OWED. Artifacts under `docs/design/memfn/r17b_prime/b4prep/`.
- `parity_report.md` — [FINDALL-NEXT] the pre-build PARITY SLOT (2026-10-21, lane parity, opus; harness only, nothing under `src/`): the twin re-spelled to findall_iter.md revision 3 (bind at init, header-only compare, setters, IT2 fill, batch cell off|fill, ASan mode), drv.c's batched `I == B` check, the timing driver `tdrv.c`, `parity.sh` (12 subcells x 9 arms x R1/R2; an answer gate G1-G4 before any clock) and the `150-parity-slot` boxqueue job (quiet gate, cpu7 pinned, 5 launches); queued, not run. Report has STATE AT HANDOFF, the arm decisions and readings for the manager.
- `k113_report.md` — K113 a compound part inherits the walk's analysis chain and object (2026-10-21, lane k113, sonnet; zero movers, no abi event): `PcrecMeasInherit` extended with `chain` and `analysis`; check `tests/compound/run_part_analysis.sh`, sabotages S1331-S1332; C-E1-4 compound witness now counts compiles by reader records (stale expectation, not a defect).
- `partmeas_report.md` — [MEASURE-SET] a compound part inherits its walk's resolved measurement set (2026-10-21, lane partmeas, opus; no abi event, zero movers): `PcrecEmitIn.meas` (`Job.meas`, its stamp, the kit view), `pcrec_meas_resolve` resolves nothing for a part, `Job.mf_ms` built eagerly per attempt (`pcrec_memfn_measures_build`); premise: a part re-resolved P's options (the shipped path) or read the DEFAULT under the harness lever. Trace-build `MFMEAS` record + synthetic per-part consult; `tests/compound/run_part_measures.sh` (inheritance by object address, the shell's union stamp), S1291-S1295, spec measures.md §5¶8. Finding: the analysis chain re-resolves per part too (filed). emit_sweep, make test and the mech rows are queued and OWED.
- `watchidle_report.md` — [WATCH-IDLE] BUILT (2026-10-21, lane watchidle, sonnet; scripts and docs only): boxqueue's three honesty gates at add/retry/batch (bare `expect none` refused, `log=PATH`, `last=` needs a read-back `witness`, valid forms printed; queued jobs keep the lenient grammar) and the idle-box alarm in the runner (IDLE-SUSPECT per job, HOLDER-IDLE-SUSPECT for a foreign lock holder, UNMEASURED defaults, `idle-ok`, never kills); boxqueue.test 53 -> 79 checks with 6 new plants.
- `runnerfix_report.md` — [WATCH-IDLE] follow-up (2026-10-21, lane runnerfix, sonnet; scripts and docs only): the queue runner no longer skips a pending job silently (every skip logs one line naming the job and reason, and `status` shows it in place of "not asked yet") and re-execs itself, same pid/lock/log, when its own script changed under it and no job is running (the miss: a runner older than the `idle-ok` grammar rejected a job for 37 idle minutes); boxqueue.test 79 -> 86 with 3 new plants.
- `x0fix_report.md` — kit_proof revision 2.2 (2026-10-21, lane x0fix, opus; no `src/`): fixes X0's R1 (kvdfa and C6 read the EMITTED entry constant on both arms) and R2 (the hull includes the byte consumed through the eol view at a subject-final `\n`, per the true-set ruling; plant `plain-walk`), corrects §5.2's C8 sentence, files U20 (the documented MIU skip applied before ANCHORED), adds the table-side K35 count (`conj.py census` F). The recount and the X0 re-run are QUEUED and OWED (`300-x0fix-recount`, `530-x0fix-x0run`); the report carries the fresh agent's checklist.
- `z2build_report.md` — [KIT-VERIFY] U1 Z2 BUILT (2026-10-21, lane z2build, opus; no abi event, zero default movers by the light probes): the span_facts slice (an exact per-thread subset walk in `src/facts/kset.c`), MkEnd/`cover_conj[]` C1-C14 and the `cover` LOCATE row with `emit_cover` (src/gen/known.c), routed only by the harness lever `--harness=kit-proof`; true exact_len over the SENT sets on every start-origin FIND site; `tests/kitproof/` (`make test-kitproof`, mech arm `kitproof`, S1130-S1149); C17 reaches the harness-routed site through `site_census.PASS_CONFIGS`; ruling 1's pattern decided (0 differences over 66.2M cells per encoding). Heavy checks queued as boxqueue 540-543-z2build; the deviations (no `kask`, the C17 row `delegated`, the lever fence allowlist widened) are listed in the report.
- `r27_report.md` — [MEMFN] R-27.1 DESIGN ONLY (2026-10-21, lane r27, opus; no build go, no `memfn/src` edit): the REPORT site's speed on candidate-free text as the D161 window search (the stop is the least byte-rate mass position, memchr for one member or the walk for a set, then ofsskip's verify chain over the rest). Existing rows alone qualify on 3 of the 8 cells (the literal ones, with RPT re-describing span 0). The rest need two extensions to existing rows: E1, a set scan with the kit's own test; E2, ctx items and table-less sets in verify_chain. A measured failure shift (E4) is a candidate for hex8. Includes the soundness argument, proposed plants, and timing job `580-kit-r27-cover` over hand-rendered PRO/SHF arms (evidence `r27_evidence/`), OWED at handoff.
- `dd10_report.md` — [DD-10] the compiler's C-stack budget (2026-10-22, lane dd10, opus; zero movers expected, no abi event): spine iteration in pcrec_minw/cwmax/cwmin, startanch, endwin, rxt_compose, vm_det_seq (K114 FIXED: 200k capture alternatives SIGSEGV'd an 8 MB stack); rb_walk values in depth slots and the VM cursor scratch in PCREC_OWN_FRAME helpers; worst at depth 250 5.4 MB -> 634,504 B; limits.md §3.10 states 768 KB, held by tests/thread/run_compile_stack.sh (make test-stackdepth); mech arm compilestack, S1336-S1340; findings: memfn 36 KB frames, ExtResult msg[256] the next parser lever, no caller nesting limit ([IFACE-PUSH] candidate).
- `dd10b_report.md` — [DD-10] follow-up, the parser's per-level stack (2026-10-22, lane dd10b, opus; on lane/dd10, merge after it; zero movers expected, no abi event): ExtResult.msg from an inline char[256] to arena text (`pcrec_ext_msgf`, same 256-byte cut), the lookbehind width buffer to the arena; lookaround nest 2,480 -> 736 B/level (634,504 -> 198,760 B at depth 250), plain groups 944 -> 416; worst now `(a(a…)?)?` 362,736 B (possessify, analysis-bound); limits.md §3.10 budget 768 -> 432 KB by measurement, run_compile_stack.sh adds `(?i:` and named-group nests; mech S1440; findings: possessify first_of/text_first the next lever.
- `dd10fix_report.md` — [DD-10] pre-merge review fixes for dd10+dd10b (2026-10-22, lane dd10fix, opus; on lane/dd10b; no abi event, zero movers expected, proof OWED as queue job 686-dd10fix-sweep): `PCREC_SPINE_EACH` (core/internal.h) replaces nine hand-written spine loops (minw/cwmax/cwmin, sa_walk, ew_walk_marked, rb_walk_at, rc_find_root_call, with an assert); K130 FIXED (sa_walk's quadratic cwmax-of-prefix: a 40,000-byte literal 4.05 s -> 0.36 s); `PCREC_COMPILE_STACK_BUDGET` limits.def row read by run_compile_stack.sh, which now fails on driver errors and on refused width cases (the 20,000-capture case had been refused, testing nothing), adds calls/compound/unbuilt families and skips at non-default CFLAGS; 64 KB guard; limits.md §3.10 worded as measured; registry guard 37 -> 39 (dd10's anchor had moved it unpinned); S1336/S1337 re-aimed, S1480; make lint frame ceiling NOT built (listed).
- `dd10tri_report.md` — [DD-10] triage of the red test-codegen in 686-dd10fix-test (2026-10-22, lane dd10tri, sonnet; on lane/dd10b): only [SABANCHOR] was red, 3 stale sabotage anchors (S332/S446/S807) moved by the intended refactor, re-anchored (348d1b755); owed runs 687-dd10tri-codegen and 687-dd10tri-test.
- `b4p_report.md`, `b4p/` — [MEMFN] R17-b′ B4′, LOCKDOWN under the walk ruling (2026-10-21, lane b4p, sonnet; no pcrec abi event, zero artifact movers by the 24-cell hand comparison, the sweep queued): R7w is the MEASURED default for every set FIND; R7, R5, R0 withdrawn (ids reserved) and `fd-r0`/`fd-r5` retired (`memfn` floor 14 -> 12, a declared stream-5 delta checked both ways by `docs/design/memfn/r17b_prime/b4p/dumps_delta.py`); the `routed` bit, the trace-only shadow, FDKEY and POSCOV deleted, the REPORT row staying preview-held. Finding: routing R7w with its old contract made the kit refuse 48 proof sites its walk arm cannot serve, so R7w now uses `site_kind` and serves `table_ref` REF. S917 UNREACHED, S922/S1079/S1105 re-aimed, S1020/S596 re-anchored. Heavy validation queued: 555-kit-b4p-sweep, 560-kit-b4p-heavy.
- `uwin2_report.md` — [MEMFN] D172 window_site.md rev 2 (2026-10-21, lane uwin2, opus; design only): panel r2 and the kit manager's rulings applied; no plan hint (prefix_k's rules as kit rows over pcrec's frequencies, constants as data), adoption via a new ALTERNATIVES fact, S1+S2 one landing at one MF_SITE_ABI event, S3 = B1; S2 request text in Appendix A; D-hors threshold OWED to job 581.
- `wsc1_report.md` — [MEMFN] D172 S2 COMMIT 1, the kit's window family (2026-10-22, lane wsc1, opus; kit lane, no pcrec builder edit, no MF_SITE_ABI number move): the window site's facts appended to `mf_site` (spans with start/sets/core/verify, alternatives with ENTRY, table offers, `wfloor`) and to fields.def (read only through `gate_in.wf`), the phase-1 ask `mf_wdecide`, Tables A/M (MARGIN)/C/D/E and the TIE table in `memfn/src/window.c`, prefix_k's integers as `plan_cost.def`, the floor row with one hoisted core bound and the three-way edge guard, all reachable ONLY under `mf_preview("window-family")`; E-func/E-stmt render the plan translated into today's row's site. G2's window family (`memfn/tests/run_g2_win.sh`, run_g2.sh §4w) green with 8 of 8 plants red; proof_run gains guard-page and sentinel layouts (review S2) with witness WSC1-R1. Findings F-1..F-18 (F-1: C-meet must not read a PARKED alternative's R without the re-seed). Heavy run `575-kit-wsc1-heavy` (emit_sweep plain vs 7050f8652 + make test) QUEUED and OWED.
- `wsc2_report.md` — [MEMFN] D172 S2 kit rulings on commit 1 + COMMITS 2 and 3 (2026-10-22, lane wsc2, opus; three commits for separate review): (a) kit path, plant ids S1400-S1408 and the F-8 ruling (R identified by shape, UNIQUE per alternative, `wf_check` refuses a second; plant S1409); (b) pcrec path, R-29's window facts stated BESIDE the old fields at the PF site (PARKED `{0: k0}` + RESEED from the walk, R as positions at the pin's offset), the offset-skip block, MLINE both callers, the VM hat and Z2's cover, zero movers by construction (sample 66/66 identical), the pre-check's FUNC parts NOT stated (the kit refuses facts on a site with no pred terms; two parts are two candidates; asked); (c) kit path, the trace SHADOW `wf_shadow` (lever MF_WSHADOW) + `memfn/tests/wshadow.py`, full corpus reading over 7087 sites: reseed 0, pin 0, stop 35, plan/group 558, arm/text 45, in two classes (523 bounded PF sites whose `{1: any}` enters the family's plan, 45 of them rendering pf_walk for pf_memchr; 35 VM hats with an empty start set read as A-empty, text equal). The heavy job `576-kit-wsc2-heavy` (emit_sweep x4 vs 3cd809da1 + make test) is OWED. Deviations D-1..D-9.
- `wsc3_report.md` — [MEMFN] D172 S2 COMMIT 3, the shadow to ZERO (2026-10-22, lane wsc3, opus; two code commits by path class): (a) kit path, ruling 1 C-bound (a full-set position is the bound alone; plant S1410), ruling 3 window facts PER PART (`mf_pred.nalt`/`alts`/`wfloor`, decided as the part's offset-skip FIND site), F0 as the first verify-YES span at 0, C-pin's clause 4 over the other spans, R's member/stretch keyed on R's verify, the shadow's per-part records and declared equivalence table (`never-yields`, ruling 2), `--pattern`; (b) pcrec path, both pre-check parts stated, R as the WALK-PROVEN stretch (ruling 4: wsc2's whole window was unsound on `xy.*xy(?i:z)`; witness S1411), the DFA hat's T (D-2), the offset-skip block's D11 bound (D-5), and the Makefile's missing known.o -> memfn.h dependency (W3-1). Full shadow 0 on every column over 8157 sites (1070 parts; 69 two-part pre-checks) and G2. Findings W3-2 (preview REPORT plan form, S3's question), W3-3 (`@idx` readers at commit 6). Heavy job `578-kit-wsc3-heavy` OWED.
- `wsc4_report.md` — [MEMFN] D172 S2 COMMIT 4, the two-phase ask under the lever (2026-10-22, lane wsc4, opus): (a) pcrec path, the harness lever `--harness=window-reply` (the art previews the window family; phase 2 renders every window site), the phase-1 ask `mf_wdecide` over the DFA prefilter's statement (one derivation, `ofs_window_of`), the offset rows' pick clauses read the reply through the declared map `next_keys[]` (run-pinned = C-pin + RE-SEED, offset-set = RESEED; the run facts still asked so `used` does not move), the RE-SEED refusal on a non-re-seeding row, a loud guard on an offset-set row with no planner selection; no kit commit (the reply carried every field); (b) `tests/memfn/run_wreply.sh`: lever ON vs OFF identity over witnesses reaching every key, reach through a perturbed tree copy, plants S1412-S1414 red, `--sweep` for commit 5. Notes for commit 5 (pick-planting mech rows S281/S289 stop deciding) and commit 6 (the one `@idx` resolver). Heavy job `579-kit-wsc4-heavy` OWED.
- `wsc5_report.md` — [MEMFN] D172 S2 COMMITS 5 AND 6 (2026-10-22, lane wsc5, opus): commit 5 flipped the window family to the default (pcrec previews it, NEXT reads the phase-1 reply; inverse lever `window-legacy`), witnessed by emit_sweep vs 3cd809da1 at 0 movers on five arms and a 30-row derived mech set (S281/S289 retired for S1415/S1416); commit 6, PARTIAL: the family is every art's (old path and `wf_shadow`/`wshadow.py` deleted, `"window-family"` step retired), NEXT/OfsTest/OFFSETS read the reply only, `src/opt/prefix_k.c` deleted (B5: the builder asks the byte-rate), one run-member resolver `req_run_member` for `@idx`/REQ_BYTE/the note/set-leads/the shadow, finder row D2 retired, `MF_SITE_ABI` 20, spec hunks (match_api §6.3.1¶5a, tuning §2.14, §2.30¶2, findings §4); NOT done pending the kit manager's R1 (old-field retirement), R2 (the pin's placement), R3 (RPT vs §4's "until S3"). Findings: job 579's red is the G7 lever fence (wsc4's run_wreply spelled the harness option), cleared at 6-t1; a `--list-limits` description mover filed. Heavy job `580-kit-wsc5-heavy` OWED.
- `wsc6_report.md` — [MEMFN] D172 S2 COMMIT 6 COMPLETED (2026-10-22, lane wsc6, opus), the kit manager's rulings R1-R3: R1, pcrec's window sites and pre-check FUNC parts state R-29's facts only (6-p3, src/ only; `ofs_pred_of`/`ofs_pred_rank`/`pcrec_find_run_rank` and the old-field builders deleted), and the kit DELETES W0-W2, the prefix facts, `absent`/`consumable`, `ctx`/`nctx` (with the generic row's context test), `read_floor` and `consumer` with their site_check rules and gate fields (6-k4, 6-k5), keeps `plan_hint`/`plan_pos`/`rank_*`/`end_back`/`span_class`/`need` as the RENDERER INTERFACE (the translation's and G2's) and REFUSES a window site stating one (`wf_old_fields`, plant S1419); `MF_SITE_ABI` 20's text records the layout move; R2, the FALLBACK (the general form moves the facts stream's `run_pin` row on every listing), general form FILED; R3, RPT and companions kept until S3 (window_site.md §4/Appendix A notes; the §4/§2.7/Appendix A conflict recorded). Sabotage: S731-S737, S849, S1222, S1223, S1226 retired (successors S1420, S1419); S460, S1137, S1148 re-aimed; S287's detector to offsetskip; S1255/S1256 declared equivalent (RPT's exactness unobservable after R1). test-memfn-rank inverted (pcrec states no ranking). Light checks green after one fix (6-p4: a missed `end_back` reader refused every bounded set PF FIND). Findings: wsc5's job 580 was cancelled unrun. Heavy job `582-kit-wsc6-heavy` OWED.
- `wsc7_report.md` — [MEMFN] D172 S2 COMMIT 6, FINAL FIXES (2026-10-22, lane wsc7): the trace shadow's span read is a non-pass ask (`pcrec_fact_span_stated`), the 6-p4 positional read of the D11 bound replaced by the define's own holdback, S293 retired for S1421 and S1138 re-aimed (both DETECTED solo), `PCREC_OFSK_MAX_SET`'s description reworded (F-3), and emit_sweep's declared-delta checks (`--facts-declared-moves`, `--dumps-declared-rows`) for the span_facts used yes->no listing delta; heavy job `583-kit-wsc7-heavy` owed.
- `corefix_report.md`, `corefix/` — K128 + K129 FIXED (2026-10-22, lane corefix, opus; abi 82 -> 87 per ruling R1): an unbounded VM repeat `X{m,}` (m >= 1, nullable body) now treats an EMPTY last mandatory iteration as ending the loop, as PCRE2's one-repeating-bracket compile does (`(?:()|a)+?b` on "ab": group 1 unset, not (0,0)); found on the way, the counter rung's pre-pass never counted its tail guard (slot alias with the counter); every VM entry resolves caller variables before any proof-based exit (`a${v}` unset: `_search` -8, not 0; utf8 `_match` on a leading 0x80 -8, not -1). New `tests/captures/empty_iteration.rxt` (libpcre2-generated, U21), vars entries arm, S1470-S1475, spec match_api §5.1¶3a / vars §5; mover census + 600-pattern libpcre2 differential + reach-only as queue jobs 704-corefix-*.
- `cfsize_report.md` — NEST8 K=1 -> K=2 after K128, diagnosed and STOPPED under the stop rule (2026-10-22, lane cfsize, opus; no code change): not the node count. K128's one trailed guard seed per `+` entry adds +25 pt, which tips K=1's subject_ceiling to 17 < 18. The §3.3a capacity floor then correctly excludes K=1. Root amplifier: `vm_counter_fits` sends `X+` to a one-trip counter at K=1, against its own comment. Excluding rmin<2 restores K=1 (48,303 B), but it moves non-K128 shapes and needs a ruling. Corrected reach job prepared (build/cf/jobs/712-cfsize-reach).
- `cfcount_report.md`, `cfcount/` — `vm_counter_fits` keeps `X+` off the counter rung at K=1 (2026-10-22, lane cfcount, opus; ruling R3, rides abi 87): an unbounded repeat takes the rung only at rmin >= K and rmin >= 2, as its comment already claimed; NEST8 back to K=1 (`size-model`, 48,304 B) with run_size_term.sh §3 and S191 unchanged; direct rung-stamp cells in §3, sabotage S1476. Also K128's owed pins from 704-corefix-test (S38 anchor, ir-listing baseline `(|a)+`, start-set manifests +17/+34). Validation queued as 713-cfcount-* (mover + size census main / pre-fix / lane, differential, reach, make test, 19-row mech).
- `speclang_report.md` — [SPEC-LANG] (2026-10-21/22, lane speclang, opus; docs + one check, no `src/`): `docs/spec/pattern_language.md`, pcrec's own definition of its pattern language (numbered from birth; renamed from the provisional `syntax.md` because that stem collides with `spec_cites.py`'s citation pattern), every construct verified against the binary and libpcre2 10.46 (~330 cells + a 21-set x 256-byte class sweep); §10 indexes all 142 `--list-syntax` rows, held by `tests/registry/syntax_index_check.py` in `test-registry`. Findings: a tier-1 wrong answer (`(?x)` ignores no Unicode Pattern_White_Space under utf8), the `(?J)` module disagreement (registry `modifiers`, refusal `backrefs`), two accepted-syntax refusals (non-ASCII group names under utf8, whitespace in `\x{}`), five low ones; compliance-page stale rows listed. `make test` OWED as job 690-speclang-test.
- `langfix_report.md` — the speclang defect fixes (2026-10-22, lane langfix, opus; parked on lane/langfix, no abi event): K115 `(?x)` skips Unicode Pattern_White_Space under utf8 (the wrong answer), K116 Unicode group names under utf8 (`[\p{L}_][\p{L}\p{Nd}_]*`, 128 bytes, every name reader), K117 spaces/tabs around `\x{...}` digits, open-gate malformed `\p` drops "requires module", D65 built status probes every encoding (`(*UTF)` built); K118 `(?J)` two-module ownership left OPEN for a design call (a declared per-letter module column); corpus xmode_utf8/utf8_names/xbrace_space, sabotage S1386-S1393; make test + mech owed as queue jobs 695/696-langfix.
- `langfix2_report.md` — the blinded adversary langmisc's defect fixes (2026-10-22, lane langfix2, opus; parked on lane/langfix2, no abi event): K122 possessive under `(?U)` was lazy (the wrong answer, both engines), K123 lookbehind internal error on a group-of-alternatives branch (one split `pcrec_lookbehind_branches`, nbr authoritative), K124 option-only group bodies repeatable (the group seal clears `not_repeatable`), K125 `\400`-`\777` under utf8, K127 a lookbehind re-entering itself through a call refused (libpcre2's err 125 rule, measured); K126 CLOSED as a doc fix (R1: `-i` is an option); F7/F10/F12/F13 documented, F14 `--features=` + trailing comma; F8/F9 candidate rows, F11 not pcrec's (uutils timeout). Corpus 5 files, sabotage S1450-S1455, S136 re-aimed; make test + mech owed as 698-langfix2-test/mech.
- `langfix3_report.md` — the langrev pre-merge review applied to lane/langfix2 (2026-10-22, lane langfix3, opus; no abi event): K127 follows a nested LOOKBEHIND's calls (libpcre2 refuses `((?<=(?2)))(a(?<=(?1)))`; only lookaheads are skipped), 4 perr + 2 accepted rows, S1490, S1455 re-anchored; K124's seal clears the option run's flag in place instead of wrapping, so `((?i))a`/`x(?>(?i))y`/`(?<n>(?i))a\k<n>` are byte-identical to the merge base again (S1452 re-anchored); lower_enc.c seal now documented as redundant (plan candidate: remove at the next abi event); generator tracked as tests/lib/p2gen.py + per-corpus `.gen.py` specs; syntax_index_check.py floor 142. make test + mech + the old-vs-new emitted-C proof owed as 699-langfix3-test/-mech/-k124diff.

- `lf3tri_report.md` — triage of 699-langfix3-test's two red sections on lane/langfix2 (2026-10-22, lane lf3tri, sonnet; no abi event): both stale pins moved by the branch's own new corpus files, no regression. `test-memfn-arch` C4 read the subject string `adx` in lookbehind_group_alt as the ADX ISA (+2 allowlist rows); `test-startset` [vm-movers] lacked the new files' blocks (manifests +15 auto / +81 forced, census_s1.py, 0 existing rows moved). Sections confirmed alone; full make test requeued as 707-lf3tri-test.
- `vrepin_report.md` — emit_sweep `--variant all` lowered-cap tag floors below pin (2026-10-22, lane vrepin, sonnet; premise confirmed, first-parent bisect queued as 705-vrepin-bisect, cause and re-pin OWED).
- `r28_report.md` — [MEMFN] R-28, the kit's compile-time stack frames (2026-10-22, lane r28, sonnet; zero movers, no abi event): four kit frames over 4 KB (`form_hash` 36,368, `set_terms` 36,256, `kit_report_exact` 4,448, `form_hash_text` 4,352) all moved under 3,600 B (heap block table, heap `target`s with a -1 refusal, per-offset proof row, narrower tables); the kit's measured chain 47.1 -> 13.7 KB; the bar held by a frame check in `run_link_checks.sh`. Finding: neither big frame was on `pcrec_compile`'s path (no caller), so dd10's `a` baseline is 31,668 B before and after. S1255 re-anchored. Heavy validation queued as `570-kit-r28-heavy`.
- `substext_report.md` — [M4-SUBST] module subst-extended BUILD (2026-10-22, lane substext, opus; NO rx abi event, 44 rx compiles byte-identical; the support unit's text and id change): conditionals (padded pieces), escapes through the definitions layer's shared decoders, `\NN` refused, case forcing as the DECLARED table `case_rules` driving `<p>_region`/`<p>_match` (sizing then writing pass, NOSPACE with exact `sneed`), `rx_subst_case_utf8` in the support unit, `--features subst-extended`, `PCREC_MAX_TEMPLATE_NESTING` 10; `tests/subst-extended/` 83 cells (79 against pcre2_substitute 10.46, 0 disagreements; every mapped code point), the composed-rx no-map witness (OWED 5); rows S1530-S1539, S1380/S1381 re-anchored. OWED: 340-substext-{build,strict,test,mech}; a D-number for the support-unit abi stance (§10¶3).
- `wsframe_report.md` — [MEMFN] R-29 support, D172's window.c frames under R-28's bar (2026-10-22, lane wsframe, opus; zero movers, no abi event): `mf_wdecide` 10,720 -> 64 B (`wf_dec` calloc/free, -1 refusal, terms.c's shape) and `e_legacy_holds` 5,088 -> 48 B (`wf_legacy` from `wf_prepare`'s art-arena allocation); 76 compiles byte-identical; largest kit frame stays 3,600 B.
- `landcf_report.md` — lane/corefix prepared for landing (2026-10-22, lane landcf, sonnet; no new behaviour): main merged, abi 87 renumbered to 83 (five reader files), light checks green, full test and mech queued as 720-landcf-test / 720-landcf-mech.
- `r29rev_report.md` — [MEMFN] R-29 (D172 S2) pre-merge review of lane/memfn-ws @ 25ec6f665 (2026-10-22, lane r29rev, opus; read-only): MERGE on every point — job 586 green at a2d4d9738 vs bf33d2dab (0 make error lines, 0 movers on five sweeps), compose.c keeps R-28 exactly, wsframe heap/arena moves leak-free, wsc8 note fix witnessed by the -fcomments arm, no pcrec abi event, MF_SITE_ABI 20 readers consistent, D80 hunks present, facts span_facts used yes>no (3451) declared and expected; merge-tree tree == branch tree. Nits N1-N4 filed in the report.
- `s3_report.md` — [MEMFN] D172 S3 (REPORT routed + D-hors), BUILT (2026-10-22, lane s3, opus; part 1 the first lane's stop at Q1-Q3, part 2 the build under main's R1-R6): S3 commit e1e95a584 (one commit: kit + pcrec + abi 83 -> 84 PROVISIONAL + spec + manifests + retirements). The window family's Table E gains E-find (deny `wf-find`; B the FIND slot's form read `fd_find_form`, C-run via runcmp, D-hors on a dense stop, deny `wf-hors`, HORS_MIN 145,822 ppm PROVISIONAL), ordered after the legacy rows; the floor serves no REPORT site; RPT/kit_report_exact/SF_PROOF_EXACT/FF_PROOF/mf_preview retired; `cover` routed by default (locate 2, unanchored -> 3), RX_DFA_SCAN "cover", C17 COVER delegated. Predicted mover manifest 24/24 agree, OFF arm 24/24 byte-identical to c3ea619c3 but the abi digits; G2 window 7,640/0 + 12 plants red (S1422/S1423 new); witnesses re-aimed under `--memfn=no-wf-find` or to non-fixed-width variants, population floors re-pinned. OWED: jobs 587 (census, make test, mech 108 rows, reach) and 588 (§6 timing) staged under docs/dev/lanes/s3_job_*; evidence in `s3_evidence/`. Findings F-1 (a latent S2 floor/edge question), F-2 (ff_name A3/RUN), F-4 (the kit-proof lever inert). Part 3 (lane s3fix, 2026-10-23): the D6 review's fixes A-I folded, S3 commit now a962449c4 (match_api §1¶7 guard 84; fix C, D-hors declining at max shift 1 with plant S1424, later WITHDRAWN; census SIMD/norun arms; 588 stratified mover sample of 24, findings only; runcmp cover witness; floors pinned at the measure; ideas log +3); F-5 (K27 `abc` fixture now cover). Part 4 (2026-10-23, Frank's ruling): fix C withdrawn, S3 commit now d3886a656 (D-hors admission = e1e95a584's plus fix B's asserts; manifest back to 24 rows, plants 12 of 12 red); K27 fixture on both arms (F-5; the uncommitted edit had truncated run_codegen_tests.sh, rebuilt); job 588 gains a findings-only "D-hors admission (E[sh])" reading over 12 sites stratified by E[sh] = sum rate[b] x sh[b] (esh_588.py, pick_esh_588.py, esh_588.tsv), ~16-17 min. Part 7 (2026-10-23, the S3 code review r1's C1 build, Frank's go): S3 commit now b5b85aeac (folded by plumbing; the ten later commits replayed); E-find asks the FIND slot about its stop (`fd_find`, `fd_find_form` retired) and renders the deciding row's pick (B-fn: PAIR through fn-pair's offset-skip function with its SIMD rows; B-pair; B-memchr; B-walk); PAIR a FIND-slot row, D1c serves REPORT, KD_ALL's REPORT widening reverted on the inert/PRES rows, a window site's table_ref UNSTATED; Table D a kit_table; the floor and E-find share frame/prologue/test; descs by behaviour (D174); G2 +300 caseless sites, plants S1425-S1429 red; SIMD floors 46/46 and 6 on the default path; census per block options (881 tasks; 18 cover only under options, 183 not cover under them); rows.tsv PAIR; window_site.md rev 3.3 DRAFT; 588's mover sample now part of the bar (foobar match/real cap 1.052); 587/588 re-staged, OWED. Findings F-C1-1 (WALK/one/norun's two-byte non-cube stops, PAIR's scope: a design question), F-C1-2 (a multi-byte stop below the candidate has no row: cover declines), F-C1-3 (the FIND slot asked at the OFF variant). Part 8 (code review r2, lane s3pair, 2026-10-23): S3 commit bc675b020; PAIR widened to any two-byte window stop (facts TWO_MEMBER + WINDOW_STOP; STRETCH_CUBE retired; native routes unmoved); one two-stream renderer `ofs_pair_text` (fn-pair's bytes unchanged, B-pair's guard out front); Table D's rows carry their actions; spec rows by behaviour; test-axes' MEMFN_CLASS gains wf-find/wf-hors (floors owed); emit_sweep's -fmemfn-simd cells back at 22/15 (a judged trade, 8.8); G2 +300 two-byte sites (pair 352, walk 114: 103 stops walk->PAIR), plant S1540, 18/18 red; predicted_r2 40/40; 587/588 re-staged on worktrees/s3pair; differential, census and axes measure OWED. Part 9 (trailing checks after job 606, 2026-10-24): census twin rule rebuilt (both ways on the twin's stamps; refused listings and text-only twins counted; 606's 165 and the chain's 19 rows all twin-explained, both censuses unexpected=0), cpset `(?i)HeLLo` 21700->22441 (the rebuilt S3 window text), the cover_pick PAIR reader verified (K50 addition not needed), the 4 differing identity pairs read hunk by hunk.
- `casespell_report.md` — caseless spelling identity check (2026-10-23, lane casespell, sonnet; no abi event): `tests/codegen/run_case_spelling_identity.sh` in `make test-codegen`; 22 cells (6 spelling groups x dfa/vm x byte/utf8) identical after an exact count-checked pattern-echo mask, gcc -O2 `.text` identical, two positive controls; no case leak on main; side observation (?i)abc vs (?i:abc) VM program 634 vs 577 B.
- `datad_report.md` — [DATA-PLAN] design note `docs/design/data_plan.md` (2026-10-24, lane datad, opus; design only): a `\p{L}` matcher's 185 KB is the UTF-8 byte DFA (no property data; VM kit form 8.5 KB); pcrec's UCD tables are a format issue (delta-varint 3.6x, 208 -> 58 KB after [UPROP-MORE]); shared data parts via content-id COMDAT measured on gcc/GNU ld; four questions for Frank.
- `flagfix_report.md` — [FLAG-SPELL] a concatenation drops an empty that carries nothing (2026-10-24, lane flagfix, opus; no abi event): `p_cat` drops it after the quantifier binds, so `(?i)abc` == `(?i:abc)` (VM -57 B per run; `a(?i)bc` regains its required run + handoff); ctxnode CAT arm simplified; case-spelling flag groups bare vs scoped + S1560 + mech arm `casespell`; S338 re-aimed; R1 cells `tests/modifiers/empty_drop.rxt`; corpus sweep 366 mover patterns, 0 answer diffs; 615-flagfix-test queued
- `inlinecdes_report.md` — [INLINE-C] design note `docs/design/inline_c.md`, pattern side (2026-10-26, lane inlinecdes, opus; design only): one `A_CALLOUT` node for `(?C`/`(?{`, one call site + return table (+2 trap rows), width classes, optimizer rule, `verify` as a VM hybrid (`scan-end` row), `--allow-code` + `sha256=` pin gate, 6-stage plan; 4 STOP-RULE conflicts read and recommended; 2 questions for Frank.
- `inlinecrev1_report.md` — [INLINE-C] `docs/design/inline_c.md` rev 1 (2026-10-26, lane inlinecrev1, opus; design only): every r1 finding and ruling applied by id (FR1-FR6 = Frank's 2026-10-26 rulings); stage 1 split 1a (per-kind attribute row, zero movers) / 1b; `verify` as the D156 FINISH row `check-tail`; firing classes + `once`; budget step per fire; GRANT column; pins reuse `sha256 <hex64>`, one SHA-256 in a leaf `shared/`; stage 3 scheduled; 2 questions for Frank.
- `ic1a_report.md` — [INLINE-C] stage 1a, the per-kind attribute row (2026-10-26, lane ic1a, opus; no abi event): `src/core/kindrow.def` (TEXT/PATH/READS/ERASE per AKind, a missing row is a compile error, `tests/core/kindrow_check.sh`); fact walks, possessify follow, prefilter lowering and the marked set read it; S1638-S1641 + ten re-aimed rows; found `pcrec_bref_mark` reading `u.bref` on A_VAR nodes; zero-mover sweep + make test queued (`520-ic1a-test`).
- `ic0_report.md` — [INLINE-C] stage 0 (2026-10-26, lane ic0, sonnet; abi 87 -> 88): the shared-block comment on `rx_matchfn` now says a call site PROPAGATES `PCREC_ERR_INTERNAL` (was "traps on"); readers by grep, FILEPIN self-pin, identity proof by a patched-reference sweep.
- `lanecheck_report.md` — [LANECHECK] v1 (2026-10-26, lane lanecheck, sonnet): `scripts/lanecheck` (an agent checks its DELIVER block, numbered prose issues, only a pass writes NAME.done) and `scripts/lanewatch` (missing/stale/hand-written markers, misses log); self-test scripts/tests/lanecheck.test.
- `ic1b_report.md` — [INLINE-C] stage 1b, the extern-bound callout call site (2026-10-26, lane ic1b, opus; abi 87 -> 89 provisional): module `callouts` ((?C), (?Cn), (?C"name,attrs")), `vm_callout` producer, `callsite_rows` lifted with a `conv` column, firing classes + `once`, `tests/callouts/` vs libpcre2 (opts off), the `.rxt` `callout` line and harness manifest, S1646-S1659; jobs 540/541/542 queued; `ic1b/movers.py` the zero-mover census.
- `ic1bfix_report.md` — [INLINE-C] stage 1b fixes for review r2 (2026-10-26, lane ic1bfix, opus; main merged in, abi 88 -> 89): every FIX-NOW (ABI-name binding rule, non-atomic lookaround live, empty attributes, one declaration shape reader, escaped echoes, facts honour `--callout`, binding rows, one visit, culprit-naming `once` refusal, manifest refusals that reach the cases), PC-3 family row, rxtsource arm pin, S1660-S1663; jobs `ic1bfix_job`/`_mech_job`/`_axes_job` not-before 2026-10-27T12:00.
- `sanred_report.md` — full-suite san red at 7d3be7ec7 (2026-10-27, lane sanred, opus; no abi event): one LSan leak, `--callout`'s realloc'd declarations never freed by `cli/main.c` (from [INLINE-C] 1b, 9cec74703); freed on every exit, four exact-stderr CLI cases in `tests/cli/run_cli_tests.sh`; open: `run_callouts_tests.sh` not in the san list.
- `subtri_report.md` — bench O-109 substitution losses triaged (2026-10-27, lane subtri, opus; measurement only, no build): find-all is 99% of each; 5b = leading-class start (forward DFA steps 93% of bytes; `@`-driven twin x75 instr), 7 = req-run position discarded (first-class `h` loop 66%; run-driven twin x10.7), 2 = hybrid prefilter on `/` with the `admin/` run used once (run-driven + `d` twin x9.2); evidence `subtri_evidence/`.
- `reqvm0_report.md` — [REQRUN-VM] step 0 (2026-10-27, lane reqvm0, opus; read-only, no build): the VM-only exclusion (k82h Q7, Frank "file, don't build" with a trigger) and the hybrid no-re-entry (rlhbuild, "retries are RETRY's") were SCOPE, not soundness; hybrid prefilter re-entry is answer-identical and give-up-preserving; VM-only is answer-identical but moves give-ups one way (probe `(a?){25}a{25}xyz`) and needs a ruling against §3.1¶14/Q10; first-match admission table; whole-run landmark for VM-only (K65).
- `ic2_report.md` — [INLINE-C] stage 2, embedded C (2026-10-27, lane ic2, opus; abi 89 -> 90; main 614d45eb3 merged): module `code-c`, the tagged ``(?C`c: ...`)`` spelling only (R1: `(?{` to [SCANNER-DOGFOOD]), GRANT column (`--allow-code`/`allow_code`), generated function + macro set + `#line`, `code-header`, span helpers, `tests/code/` vs libpcre2, guide chapter, S1680-S1685; zero movers outside `(?C` (`ic2_movers.py`); jobs 620/621/622-ic2-{test,mech,axes}.
- `ic2fix_report.md` — [INLINE-C] stage 2 fixes for code review 2026-10-27 r1-ic2 (2026-10-27/28, lane ic2fix, opus; abi 90 still open): every FIX-NOW (UCD-derived refused-character table, -Werror-clean unreached sites, unset-by-length spans, macro set once before #line, catalogue-keyed live stamps, facts listing stops at the code block, grant as a module mask, manifest grant allow-list, no partial multi-target writes, one describe grant, cli code options, check floors/pins), span-fold, goal 3b restated, S1720-S1721; jobs 640/641/642-ic2fix-{test,mech,axes}.
- `reqvm1_report.md` — [REQRUN-VM] build (2026-10-27, lane reqvm1, opus): the required-run handoff on both VM routes at the one PRE site; the VM hybrid prefilter re-enters (NEXT `handoff`), the VM attempt loop takes FIRST rows `handoff-attempts` / `handoff-attempts-entry` (whole-run landmark and K; one-way give-up movement, witness `(a|aa){0,10}cxyz`); bench subst case 2 x1.61, case 7 x2.53 instructions:u; S1700-S1707.
- `reqvm1rung_report.md` — [REQRUN-VM] size-cap rung (2026-10-28, lane reqvm1rung, opus): `fit_rungs[]` row `drop-handoff` (limits.md §8.4 row 4a, between drop-premul and drop-prefilter by measured cost) gives up the VM-side handoff rows the attempt emitted (attempt loop, hybrid prefilter re-entry; `Job.req_handoff_vm` / `Ctx.req_handoff_dropped`); seq-pfcd2 compiles again as the `-fno-req-handoff` artifact; S1708-S1714.
- `reqvm1land_report.md` — [REQRUN-VM] landing (2026-10-29, lane reqvm1land, sonnet): merge of lane/reqvm1m (abi 91), FILEPIN re-pin to the merge commit, ledger and plan close-out, filings K131 / R-30 / [RUNG-HYB-GROW], push.
- `revwalk_report.md` — D161 add. 17 reverse-walk start-recovery family (2026-10-29, lane revwalk, opus; design + census only, no build): first-match tier table T1 fixed / T2 one plain run / T3 forced-boundary segments (superset inner segments) / T4 reverse DFA; plain runs are exact without landmark exclusion (exclusion = cost); `back_walk` facts.def row proposed; ADVANCE-widening kit request DRAFT; census + libpcre2 model (0 wrong); evidence `revwalk_evidence/`.
- `l9look_report.md` — bench O-112 unusual@0.1 diagnosis (2026-10-29, lane l9look, opus; no build): default-arm FRAMES on flat input is TRAIL growth (RX_CUT never compacts; spliced (?&sp) = 9 trailed writes/byte), a correctness-adjacent give-up (libpcre2 answers); trail-compaction twin answers all flat subjects; rates = trail traffic + serial alternation try + call-snapshot width; js-1m x21.9 is mostly first-touch of 339 MB in a one-iteration timing; DEFINE is module recursion; unterminated-5m is the req-byte-set dismissal.
- `primesurv_report.md` — cross-bench survey for the primed optimization list (2026-10-29, lane primesurv, sonnet; read/analyze only, no build): cell inventory from subst O-109, unusual O-112 and regular O-111 plus targets_2026-10-26, grouped by shared mechanism (P1 start recovery, P2/P3 VM frame retention, P4+P8 scan-edge admission/selection merged, P5 residual after REQRUN-VM, new P9 keyword-set window candidates, new P10 required-byte reject); P6 and P7 are not library gaps; the 614d45eb3 regular window has no library comparison.
- `p48_report.md` — primed P4+P8 scan-edge admission and pricing (2026-10-29, lane p48, opus; design + measurement only, no build): O-111 base10num loss = the seeded loop-entry jump onto an UNBOUNDED head (bounded-only entry rule: twin answer-green, 297 movers); cls-s-uc = edge-vs-stay loop-shape effect (±6%, sign unpredictable, held behind P1); measured break-even k*≈2.3 bytes (ins) / ≈1 (cycles); byte prior cannot admit (context-blind); one-state relaxation sound both directions, priced row 4 keeps 84 corpus / 69 bench edges; first-match SCAN_SITE_ROWS table; card kit-advance@1; evidence `p48_evidence/`.
- `vmbc_report.md` — candidates B + C designed (2026-10-29, lane vmbc, opus; design + twins only, no build): SLOT-FLOW = slot liveness + available copies on the VM flow graph (push->resume and exit->return edges, sound by TRAIL-EQ) deletes dead writes (B) and narrows each linked call's restore to W ∩ live-after-return at its own return label (C, stock-restore model, K36 fixed by construction); rule (iii) untrailed writes measured zero extra, not recommended; B+C twin idents 191.7->91.7 M, nest-brace 162.7->91.0, splice 47.8->20.4, js 260.7->72.6; default depth nest-brace 85->511 / JSON 19->291 (frames-bound; jit 176/150); 0 diffs on 5,460 twin cells + harness sample 345/0 x2; ONE build in two stages; full census = build STEP 0; evidence `vmbc_evidence/`.
- `p1dsg_report.md` — primed P1 build design under D161 add. 17 "Structure" (2026-10-29, lane p1dsg, opus; design + twins only, no build): ONE new LOCATE row `landmark-walk` in `cand_rows[]` (after `cover`, before `composite`; replaces filed `rev-inner[-bounded]`): rev(P.L) seeded at each landmark hit, kit EDGE ADVANCE inside, FIN3 verify-at / one VM attempt, reach guard -> FIN4; first-match admission rows (excl-cand / excl-lower + UNIQUE-start refinement, libpcre2 model PASS); 5b twin x70.4 instr (edge 2.4%), dup-param twin x1.33-1.45 per line (no bench cell moves); dense-landmark negative control -> priced rarity row + card lwhit/lwbyte; stage 1 DFA hat (p48 row 4 inside), stage 2 VM hat after L3 + GIVEUP-DIFF; evidence `p1dsg_evidence/`.
- `altd_report.md` — candidate D designed (2026-10-29, lane altd, opus; design + twins only, no build): FIRST-DISPATCH = a VM-program pass on B+C's flow graph (FIRST+ backward fixpoint; cuts, callouts, backrefs, unknown = OPAQUE; returns fork to every return label) rewriting each choice point into a byte `switch` over per-class candidate chains in original order; admission table (alternation / optional: any class drops a continuation; loop iteration: only when the body's own bytes drop the exit). B+C+D twins: nest-paren 25.0 -> 3.7 M instr (jit 10.4), nest-brace 91 -> 16.7 (50.4), js 73 -> 42.7 (58.6); default depth nest-brace 511 -> 2046, JSON 291 -> 408, specimen 1024 -> 2049; 7,280 identity cells 0 diffs; harness samples 103/0 and 1,269/0 after the commit-opacity rule the first sample forced. Evidence `altd_evidence/`.
- `trailgen_report.md` — VM-wide trail census + trail structure review (2026-10-29, lane trailgen, opus; design/measure only): B removes 0.4 % of trail on flat bench VM patterns; new UNDO-DEAD verdict (old value dead at every unwind target -> untrailed write; general form of [ART-TRAIL-ELIDE]) -87.8 % entries / -21.7 % instr on 41 flat artifacts; register-resident run cursors (R) -8..-20 % instr on non-inlined matchers; packed 8 B entries and narrow frames filed; one build: R, SLOT-FLOW verdicts (DELETE/UNTRAIL/KEEP), C; corpus census owed as build STEP 0
- `p1dsg2_report.md` — P1 landmark-walk design REV 1 applying review 2026-10-29 r1 landwalk (2026-10-29, lane p1dsg2, opus; design + measurement only, no build): UNIQUE restated over (state, class) pairs incl. the floor accept (dup-param accepted, nullable-\b and positional witnesses rejected, libpcre2-checked), BOT-family declines; every hand walked through the take cells (anchored-A conjunct kills the AT self-cycle, search-from gains a DFA LOWER relocate cell); declared landmark choice rule; `next-landmark` conjunct reads NEXT (stage-1 bench population 4 rows, 5b the only mover x70 instr / x44 cycles, stack-frame dropped); rarity = req_landmark_admits with K = walk + k_hit; dense-landmark loss a bounded non-goal; compound_place row `step-table`; 10 plan rows, 5 critics.md lessons
- `vmcons_report.md` — ONE consolidated design of the VM trail + dispatch build (2026-10-29, lane vmcons, opus; design + composed twins only, no build), applying review 2026-10-29 r3 vmtrail and ruling R1: Stage -1 extends the VM event stream (reads, SET sources, conditional edges, both cuts, locals, push site kinds) with a text-vs-event completeness check; one statement-kind table with one column per analysis and a refuse-the-function row; slot-flow verdicts in ordered rounds (DEAD/COPY to a fixpoint, UNTRAIL last); a three-walk pipeline (stock -> D -> verdicts, each pass reads a real emission); D one public deny + count stamp, verdicts on the existing `--harness=` test lever, R/C-move no flag (+1 flag bit, trigger not reached). Full stack R+B+C+U+D measured: nest-paren 3.87 M instr (jit 10.35), nest-brace 15.31 (50.40), js 38.43 (58.58), idents 53.78 (82.09), comment 101.96 (86.50, residual); C ablated drops depth to 119/21; D stage 1 first (stage 2 filed); D-first order identical; 21,840 identity cells 0 diffs. Two landings (Stage -1 + R; then pipeline + D1 + C + verdicts), one STEP 0. Evidence `vmcons_evidence/`.
- `ic3_report.md` — [INLINE-C] stage 3, sha-pinned includes and the reviewer's view (2026-10-29, lane ic3, opus; abi 91 unchanged): `sha256 <hex64>` on include/lib (one SHA-256 in `shared/`), the every-chain rule, the definition-site view (§1.9 rows 3b/4 lifted), lib code-headers, `--include-block` (harness FILE-path compile, §5.2), `--list-callouts`, F27 mode-class column, F38 node source; sabotage S1760-S1764; `ic3/movers.py` the mover census.
- `simdset_report.md` — standalone SIMD kernel "find any of 2-3 arbitrary bytes" (2026-10-29, lane simdset, kit; generalizes [MEMFN-PAIRSIMD]; NOT ROUTED, no deny, no abi event): `memfn/src/vany.c` + `mf_kernel_find_any` (memfn.h; body, w16/w32 helpers, selector), G2 find-any family `memfn/tests/run_g2_any.py` (run_g2.sh 4y; 160 kernels, 20.3 M checks per build x4 builds, guard pages, 13 plants), card `kit-kernels@1` UNMEASURED, finder_check reads every card table; NEON OWED; zero-mover sweep OWED (job 696-simdset-sweep); 5 open questions (pricing route, form hash, timing driver, ops-table unification, NEON).
- `p1dsg3_report.md` — P1 landmark-walk design REV 2 applying re-check review 2026-10-29 r5 landwalk2 (2026-10-29, lane p1dsg3, opus; design + measurement only, no build): L6/L8 read a COUNTERFACTUAL memo of NEXT (the walk denied down the read chain; rev 1's live read had two fixed points on kv-quoted, ipv4, ipv6, dotted4), L1 = finisher-dfa (hybrids decline before ML), overlapping hit stream (twin 0 wrong, control 2,654), UNIQUE reach transitive and pre-edge, AT gets an asker (verify-at serves seeds, search-from the caller only; locate-at-recursion withdrawn), table-progress-rank reads the fallback's FINISH hands, landmark-margin primitive, CompConj shape, compound.md row-3 text instead of a code row, ladder rung SDR KEEP; stage-1 bench population 3 (5b the mover)
- `p910_report.md` — primed P9 + P10 designs (2026-10-29, lane p910, opus; design + twins + census, no build): P9 = the leading-`\b` second seed state is never skipped (state 0 gate; scanedge precondition (8) + the 192 stay threshold refuse it); row `seed-window` = the start skip at every seed state as the window FIND (kset_walk sets + the -1 context term), answer-identical, x1.03-2.2 instructions in every regime, the DFA-local stay skip rejected (loses on short words); level-context's gap is SIMD; P10 = PRESENCE row `one-attempt-paced` (exact presence check at a derived checkpoint, ski-rental bound), hazard x26-35, prose unchanged, codegen-perturbation gate; no shared mechanism with each other or P1, P9 a sibling of P4+P8; evidence `p910_evidence/`.
- `vmcons2_report.md` — VM trail + dispatch build design REV 2 (2026-10-29, lane vmcons2, opus; design + survey only, no build), applying review 2026-10-29 r6 vmcons and its ROOT-CAUSE RULING: PRINTING IS RECORDING — one writer `vm_stmt` (own file, opaque buffer), every statement kind a row of one table, a per-statement token signature checked at compile time (mismatch or unmodelled kind = V0), the corpus check replaced by a structural one; survey: 132 body print calls = 91 statement sites (21 OK, 4 operand gaps, 20 wrong kind, 46 unrecorded) + 23 frame prints + 4 delegated writers, all routable byte-identically. GUARD skip edge (S-1), BRANCH_FAIL/VAR/BREF (S-2), typed SEEK and FIRST+ position rule (S-3), SPAN/ISLAND group openers (S-5), kept-ordinal restore (S-6), sid = (node, instance, line, k) with K2/K3 checks that can fail (S-4/SEAM-1), rounds in memory (SEAM-2), phantom cap dropped (SEAM-4), EXPECTED-MOVES (SEAM-5). Plan: (a) refactor byte-identical, (b) R, (c) analysis build; STEP 0 after (a) with record/text agreement card 0n. Premise S-2 reproduced. Evidence `vmcons2_evidence/`.
- `recida_report.md` — [RECID-A] recursion-identity (A) RE-BASED (2026-10-29, lane recida, sonnet; manager ruling: re-base, not a ninth exception): (A) compares the call-free program region against `ABASEPIN` = 7234c2e86 (the [EMIT-BIDI] merge, earliest commit whose regions equal main's: 0 of 4480 patterns differ on all four axes) instead of ac4917d, ten pin-relative exception paths deleted (size term, elision-in-(A), island/fold/lit-run/atom/possessify deny-restore buckets, arm-A flip, bref-rename, range-from-0, var-construct, ctx-node, layout canonicalizer, lazy-prefix rewrite); the 167 unattributed movers = 17 pre-existing (7 `(?U)`-possessive + 10 lookaround) + 66 K128 + 84 [FLAG-SPELL]; the bref-rename bucket 401 -> 330 because 74 of its 404 also moved; answer checks (47 patterns, 38,771 cells) 0 differences vs libpcre2; validation OWED as queue job 698-recida-gate. Evidence `recida_evidence/`.
- `p1build_report.md` — P1 landmark-walk STAGE 1 BUILD (2026-10-29, lane p1build, opus): design rev 3 applying review 2026-10-29 r7 landwalk3 (RECOVER asker derivation + NULL-slot refusal, inline seed verify, LOCATE kask, rung readers, deny at the ML gate, used-mark restore, FINISH-only asker trap), then the DFA hat (`landmark-walk` LOCATE row).
- `vmcons3_report.md` — VM trail + dispatch build design REV 3 (2026-10-29, lane vmcons3, opus; design + measurement only, no build), applying review 2026-10-29 r8 vmcons2 and its ROOT-CAUSE RULING second pass: THE RECORD IS THE SOURCE — each site builds a typed record, one renderer per kind prints it (the token signature dropped), value fragments are typed piece lists or kit text written in place and lexed (R1 control, R2 labels, R3 scope writes, R4 helper registry; refusal = V0), one writer by a tiling invariant (uncut length per record) and a one-call frame, no new buffer (FIX-3 dissolved); render_check: 98/98 body statement spellings match 47 renderer templates (STOP RULE not triggered); kit census 49 windows 0 refused, 12 sabotages detected. SOUND-1 (SPAN init-only opener, membership by span id), SOUND-2 (island opener on the root LABEL), SOUND-7 (SNAPSHOT/RESTORE kinds, self-copy refused), FIX-2 (K2 under pin-nset on record streams, pair entries, K4), FIX-8 executor, FIX-9 V0 by walk; mis-typing table M1-M15; cells C5b/C5c/C7a/C7b/C6/C8 vs libpcre2. Premise (SOUND-6 twin under rev 2's signature) reproduced. (a) now size L, byte-identical, no abi bump. Evidence `vmcons3_evidence/`.
- `trailgc_report.md` — K134 trail compaction build (2026-10-29, lane trailgc, opus; STOPPED): TRAIL-SEG compaction with a half-capacity amortization hysteresis built in the emitter (all flat cscan subjects answer = libpcre2; nest-brace 49 -> 80 levels; `^(a(?1)?b)$` 342 -> 512, trail exactly 6n-3); stopped because compacting at the trail write costs +5-13 % non-full-path instructions (a rejoining cold path breaks gcc's depth CSE), against the brief's 0-instruction bar; options at-write / at-cut (+1-2 %, partial) / second matcher text (0, 2x text) for a ruling.
- `trailgc2_report.md` — K134 trail compaction at checkpoints (2026-10-29, lane trailgc2, opus; option 4 BUILT): checkpoints on backward gotos + region returns (vm_goto/vm_jump/vm_region), floor = cap - min(sites, cap/2), quarter-room stop (D183); +1.1-2.1 % instr vs option 1 +5-13 %; specimen 763 (4n+17), nest-brace 85; run_trail_compact.sh + S1790-S1796; abi 93 provisional; gap to pcre2-jit attributed to B (trail on flat), C (call snapshot), D (nest-paren)
- `trailgc3_report.md` + `trailgc3/` — review 2026-10-29-r2 applied to K134 (2026-10-29, lane trailgc3, opus): F1 compaction walks at most `cap` top frames (12 visits/write; witness 2.37 s -> 0.00 s), F5 fast tier never compacts (cscan seg5 tiered +15.1 % -> +0.84 %, specimen +19.5 % -> +3.7 %), F3 both-entry table (spec/parens +3.6-4.0 %, to Frank), S1797-S1799, 7 plan rows, guide both-entries rule; jobs 690/691-trailgc OWED
- `fsfix_report.md` — fix of the four full-suite reds on cb32eda28 (2026-10-30, lane fsfix, sonnet): --code-header slot zeroed (S1850), unpinned-middle test runs from a short path (256-byte msg is the documented contract; STOP on enlarging it), named SIMD witnesses + simd-form-named floor (S1852), sr_depth give-up allowances keyed by case text (S1853), the 8 new give-ups are handoff_vm.rxt
- `p1tri_report.md` — triage of the 710-p1build-test reds on lane/p1build (2026-10-30, lane p1tri, opus): main merged in (abi 95 provisional over main 93), every red classified (2 inherited, 1 real non-ASCII --list-axes literal, the rest checks/pins/witnesses the walk moved: dfa-stamps walk marker, search-pinned/start-landing read rewind past the walk loop and fold ML+MA, prechecks deny the walk, startset route/class-deny, c3 witness, LMHIT door caller, cpset +8,137); section re-runs, the startset census (manifests OWED) and 709-p1tri-test queued.
- `p1pin_report.md` — re-pin of the startset mover manifests on lane/p1build (2026-10-30, lane p1pin, sonnet): +27 forced / +2 s3_dfa landwalk.rxt rows; census_s1.py now denies the walk and skips code-callout blocks (the first census had listed 18 tests/code rows the suites cannot produce and dropped 7 real s3_dfa movers); test-startset green.
- `p1kind_report.md` — lm_has_kind with no `default:` on lane/p1build (2026-10-30, lane p1kind, opus): the landmark walk's g1 \G/\K read now runs through pcrec_ast_visit; the old switch missed no reachable node (only a dead \G in a {0}/DEFINE body ever reaches g1; live \G is the attempt engine, \K a VM finisher), so no wrong answer before the fix; six libpcre2 landwalk.rxt blocks, five structural witnesses, sabotage S1855, startset forced manifest +6.
- `p1rxt_report.md` — rxtsource census re-pin on lane/p1build (2026-10-30, lane p1rxt, sonnet): +6 blocks / +26 lines from p1kind landwalk.rxt, 4 pins in run_rxtsource_tests.sh moved to 6304/75730; validation queued as job 700-p1rxt-rxtsource.
- `p1mech_report.md` — P1 mech rows on lane/p1build (2026-10-30, lane p1mech, opus): S1822/S1824 were never detected (job 713 was their first run) and were invisible by construction; S1824 re-armed by dropping the landmark-walk predicate's duplicate anchored_ok re-read (row 2 + the memo key are the one mechanism); S1822 retired UNREACHED (row 2 implies row 1: A is built only for a DFA finisher), its re-arm tripwire cand_rows_check.py [cand-ma-dfa-only]; S811's reach probe compiles with run_prechecks.sh's walk deny; validation queued as 760/761/762-p1mech.
- `p1prep_report.md` — P1 landing preparation on lane/p1build (2026-11-01, lane p1prep, opus; no code): timing 712-p1build-timingr read (5b x68.8 instr, a+b x5.1; the one non-N1 loss is [LANDWALK-PRES] x0.77, N1 cells inside the ruled bound); the identity (A) +1 movers are two NEW landwalk.rxt patterns byte-identical to main (vm `(?i)[a-z]+@X`, default `[a-z]+@x(?:(y|\G)+){0}`); landing draft (abi 95 if R-30 lands first, else 94 by landing order; readers, FILEPIN, D184, ledger major, S1855, merge risks incl. P10 tuning.md §2.54 collision); [LANDWALK-PRES] not a gate, declared-row fix named.
- `vmrec_report.md` — [VMREC] step (a), the record-first VM emitter refactor (2026-10-29/30, lane vmrec, opus; BUILT, identity owed): every VM body byte from a typed record's renderer in new src/gen/vm_stmt.c (29 kinds, one renderer each, strict tiling, respell closes the body, one-call frame incl. the guarded copy); emit_vm.c holds no body buffer; ST static one-writer scan (run_stmt_writer.sh, mech arm stmtwriter); S1840-S1849; 30 anchors re-aimed in 29 rows; byte-identical by hand (128 spot compiles), E1 = job 740-vmrec-ident (69 emit_sweep arms) + 741 test + 742/743 mech OWED. No abi, no flag.
- `vmrecm_report.md` — merge of main into lane/vmrec after the kit simdset merge (2026-10-31, lane vmrecm, sonnet): two conflicts (S146 plant, index line), S146 re-aimed to vm_stmt.c names; job 740's seven red arms explained (stale composition floors fixed by the merge; nocaptures/fno-splice-calls/fprefilter cannot meet the DELIVER or reach witnesses by construction; fstartpos-guard was scraped text, not a flag); jobs 744-747 queued, OWED
- `vmrecf_report.md` — fixes for the three step-(a) make-test reds on lane/vmrec (2026-10-31, lane vmrecf, sonnet): TT-9 san exclusion for run_stmt_writer.sh, C15 `pcrec_` prefix on 43 vm_stmt exports (+ dead vm_b_step deleted), site-manifest companions for vm_piece_render; byte-identical (64-compile spot, 0 differ); validation jobs 744-747-vmrecf queued
- `vmrecg_report.md` — repair of the five anomalous re-aimed sabotage plants on lane/vmrec (2026-10-31, lane vmrecg, sonnet): S105/S106/S135/S36/S1845 now compile warning-clean under the harness flags and are wrong as described (hand-verified); S684's UNDETECTED traced to the plant (its re-aim closed the while-condition literal, so no vocabulary line recognises it), NOT the check, which still fires rules 1 and C12 on the open spelling; no emitted byte or kit change; job 748-vmrecg-mech queued (OWED).
- `vmland_report.md` — landing of lane/vmrec (2026-10-31, lane vmland, sonnet): merge 3bc599c92, D182/guide 2.7/[VMREC] row, emit_sweep declared identity arm set (IDENT_*, two exempt rows), codegen check queued as 759-vmland-codegen; push and prune owed to the manager.
- `axtri1031_report.md` — triage of the red test-axes census floors (2026-10-31, lane axtri, sonnet): kit S3 (0f425c2d0, abi 92) `cover` scan moved 884 patterns, six floors stale on main too; re-pin plus a new cover floor prepared on lane/axtri, census run owed.
- `file1101_report.md` — six owed plan rows and a lesson (2026-11-01, lane file1101, sonnet, docs only): [PIN-MSG-DEPTH], [X-NEL-RAW], [QORDER], [LM-SPINE-DEPTH], IFACE-PUSH message-tail candidate, INLINE-C FYIs, learnings 3.ac.
- `qorder_report.md` — [QORDER] + [QUEUE-CAPKILL] box-queue ordering (2026-11-01, lane qorder, sonnet): start order by expected run length via a declared first-match table (`est`/`run-total`, reservation/override/starved/length), whole-tree cap kill (safekill + `boxlock holders` sweep), `.window` `not_before=`, queuewatch WINDOW-MISSED; boxqueue.test 174, queuewatch.test 67; bench inbox entry drafted, deploy steps in the report.
- `stream2_report.md` — "one instruction stream" round-2 revision (2026-11-01, lane stream2, opus, design text only): docs/design/stream/approach.md REV 2 (goals F1-F4 first, speed a gate; part table with per-part oracles and a checkable F1 claim; target-neutral record level; two-way seam = run-time hand + plan-time card cited to today's backward channels; admission table with full conjuncts, sources, D158 contract and lever per row; X1-X17 recount; consumer kind by behaviour; proofs P-c, P-b, P-d after p1build); round-1 inputs in docs/design/stream/round1/; two pcre2-reader asks.
- `scensus_report.md` — compile-only censuses M0-M6 for the one-instruction-stream design (2026-11-01, lane scensus, sonnet): `scensus_evidence/census.py` (corpus 5,210 + bench 356 patterns, plants + parse-control), M1 landmark-admission split NOT MEASURABLE TODAY (proxy only); full sweep OWED as queued job 798-scensus-run (not-before 2026-11-03T01:00).
- `r30b_report.md` — [MEMFN] R-30 option A (2026-10-29, lane r30b, opus; abi 92 -> 94): an ALL_PRESENT pre-check no longer asks the run window beside the whole run that implies it (kit rule: a FUNC run part contained, same bytes/masks/scan byte, not ret_pred, is implied and dropped); the whole run's compare leads with the window's bytes; test-only lever `--harness=pres-window` (`mf_lever`); case 7 find-all 1,279.1M -> 898.4M instructions:u, no near-miss row slower; plants S1543-S1548; heavy job staged (`r30b_job_kit-r30b-heavy`, not queued).
- `r30bfix_report.md` + `r30b2_jobs/` — R-30 job 697 reds fixed on the merge of main 5c60e118c (2026-10-31, lane r30bfix, opus; abi 93 -> 94 provisional, (B) self-pin 975ed3a9c): reqcube k66 from the facts (fails under `--harness=pres-window`), simd-form floor 6 -> 8 measured, lever fence allows S1548, S678 re-planted warning-clean (plant defect predating R-30); eleven one-stage boxqueue jobs staged, not queued; census BASE 5c60e118c. (Triage: `r30btri_report.md`, lane r30btri, same day.)
- `landr30_report.md` — landing of kit R-30 as abi 94 (2026-11-01, lane landr30, sonnet): merges of lane/memfn-r30b (one docs-index conflict, both sides kept) and lane/memfn-wake1030, (B) pin re-pinned to cd4c36b92, abi readers by grep, ledger line; strict/codegen/registry/rxtsource green, make test owed as queue job 799-landr30-test
- `rulepilot_report.md` — [PRICE-BAKEOFF] rule-list pilot (2026-10-31, lane rulepilot, opus): can <= 3 rules over stated facts reach 95 % of the measured best search strategy; inventory 139 sites with >= 2 forceable arms (590 arms, 30 deny-set picks; no-search/L-ROW 128 sites, kit within-site and route seeds excluded), 24 pieces (5 FITTED), exhaustive pre-registered search with seeded stratified split + tail bar, drill 4/4 (planted/beyond/noise/null); spec `docs/design/pricing_rulepilot.md`; jobs 790-797 (~3.6-4.2 h, not-before 2026-11-02T05:00, window not yet cleared with Frank) OWED rulepilot-time.
- `pricesurvey_report.md` — survey for pricing STRATEGY as well as tactics, stage 1 of survey/inventory/requirements/design/critics (2026-10-31, lane pricesurvey, opus; read-only): 16 search tasks with sites and deciders, strategies built/filed/closed per task, rate vs scan variations, 16 couplings (where best-per-strategy is inexact), data held and missing, open questions incl. the dropped consumer price (D161 add. 6) and the multi-variable risk.
- `r32_report.md` + `r32_jobs/` — [MEMFN] R-32 re-aim of sabotage row S526 (2026-11-02, lane r32, sonnet): the row read ANOMALY since 7047b69e4 because C14's FAIL line quoted the probe compile's gcc `file:L:C: error:` text (NOCOMPILE_ERE); `c14_asserts` in form_checks.py now prints only the tripped assert message; by-hand plant fails the check with 0 NOCOMPILE_ERE matches; one-row mech job staged, not queued.
- `p1land_report.md` — landing of P1 ([LANDWALK] stage 1) as abi 95 on lane/p1build (2026-11-02, lane p1land, opus): merge of main 0da7ab3bb at f5de088bf (nine conflicts, all abi readers or docs), abi 94 -> 95 readers by grep, (B) FILEPIN re-pinned to f5de088bf, D184, ledger line (major); strict/codegen/registry/rxtsource on the merge; make test, mech and identity queued as 830/831/832.
- `kitunits_report.md` — 2026-11-02 read-only survey of the memfn kit's choice mechanism (units U1-U14, duplicate deciders, scenario assembly, costs, pcrec-side choosers; verdict on Frank's units statement).
- `r33_report.md` + `r33_sim/` — [MEMFN] R-33 simulation of the owner's inner-first find-the-span pick (2026-11-02, lane r33, opus; a study, no code change, no timing): probe over 6,115 compiles (corpus, bench, job 588, rule-pilot arms; jobs 240/241); agree 3,092-3,097 of 3,443 units; differences come mostly from "2 members = PAIR" (225) and RESEED admitted everywhere (95-100); smp20 flips only under the per-byte-scan key; the sim picks measured-slower on the six D-hors sites and on 3-4 confounded rule-pilot sites.
- `sp1a_report.md` — [MEMFN] span_pick stage 1 unit 1a (2026-11-03, lane sp1a, opus; build go): `mf_set_terms`/terms.c and the inert finder rows R3a/R3b/R4 deleted (MF_CLASS_V 6, no byte move), the decider census map + check (`tests/memfn/decider_census.*`, in test-memfn-rows), ratchet R20-R27 15 -> 11, `reach_equal.py`, the frozen bench list `spanpick_bench_patterns.txt` (392); witness queued as box-queue jobs 300-305.
- `sp1afix_report.md` — [MEMFN] span_pick 1a code-review FIX-NOW items (2026-11-03, lane sp1afix): `reach_equal.py` derives the gone set, compares per pattern, fails on failing-pattern sets, `--limit` = LIMITED trailer; census exact member count, body-required fn, labelled plant guards; KN_H deleted; witness re-queued as jobs 310-313.
- `sp1f_report.md` — [MEMFN] span_pick stage 1 unit 1f (2026-11-03, lane sp1f, opus; build go): finder rows R8/R1/R2, their denies `fd-r8`/`fd-ndisp`, the residual N step and the §2.5 pay rule (`mf_finder_pay`) deleted (MF_SITE_ABI 21, MF_CLASS_V 7, no byte move); registry.md §6¶8b floor 14 -> 12; emit_sweep `--dumps-declared-gone`; S1025 retired; ratchet 11 unchanged; witness queued as box-queue jobs 330-339.
- `sp1ffix_report.md` — [MEMFN] span_pick 1f review fixes (2026-11-03, lane sp1ffix, sonnet): fd-d1 `--list-axes` text + stale options.def/memfn.h comments, controls for `--dumps-declared-gone` and the selfcheck gate, `selfcheck-NAME` exemption, duplicate-REF-key guard, S919 re-aimed at the use-site shape (still UNREACHED); gate set re-queued as kit-sp1f2-*.
- `sp1g_report.md` — [MEMFN] span_pick stage 1 unit 1g (2026-11-03, lane sp1g, opus; build go): provenance leaves the seam: `mf_akind` {tag, version, present, digest, payload}, `mf_prov`/`mf_prov_source`/`mf_prov_fidelity` and pcrec's stanza mapping deleted (MF_SITE_ABI 22, no byte move); KSRCTRACE object record reads the offer; finder_check L(1)-(3) retired, L(4) re-aimed at the digest (hand plant RED); S1092 retired; prov_check.c build-only; gates prepared as kit-sp1g-* jobs 350-359.
- `sp1gfix_report.md` — [MEMFN] span_pick 1g review fixes (2026-11-03, lane sp1gfix): finder_check L rewritten (seam allowlist, rate-site digest loop with reach control, no-`digest` scan), trace DIGEST read from the built object, offer invariant digest clause, S1856 (S1092 successor), prose/comment marks, gate job set kit-sp1g2-*
- `sp1b_report.md` — [MEMFN] span_pick stage 1 unit 1b (2026-11-04, lane sp1b, opus; build go): U4 one mass primitive `kit_mass` over a position multiset (a set or a cube per position, capped/uncapped, the declared NONE row: one floor over the member count), `cube_mass`/`window_mass`/`kit_set_mass`/`kit_set_sum`/`uniform_mass` deleted; U5 `tie_over` deleted, P3 set pick reads TIE row `T_PRES_MEMBER`, the run window `T_WINDOW` (`kit_tie_takes` kit-wide); golden test `tests/memfn/mass_check.c` (3 plants RED); census 51; S1097/S458 re-anchored; no mover, no MF_CLASS_V/MF_SITE_ABI/abi/spec; ratchet 11 -> 7 (R22 recipe needs restating); gates prepared as kit-sp1b-* jobs 360-369.
- `sp1c_report.md` — [MEMFN] span_pick stage 1 unit 1c (2026-11-04, lane sp1c, opus; build go): U2 one run member `kit_run_member` (window.c, kit-wide; ties per T_MASS_STRETCH; `exact`, `after`), asked by window.c's run_member, P3's run scan and translate's ranking (derived, insertion sort and `cube[]` gone); D187 set-only `kit_mass(rate, set, n, cap)` (`kit_pos` and the cube path deleted), `kit_run_set` the one run-position-to-set conversion, `kit_presence_check` refuses a non-normal presence run byte; KITMASS counter retired; census 50; S1095/S1097/S458 re-anchored + hand-measured; no mover (spot 1760/1760), no MF_CLASS_V/abi/spec, MF_SITE_ABI 22 -> 23 (ruled: the refusal); ratchet 7 -> 5 (R24 -2); gates prepared as kit-sp1c-* jobs 380-389.
- `sp1d_report.md` — [MEMFN] span_pick stage 1 unit 1d, the planning core (2026-11-04, lane sp1d, opus; build go): ONE candidate builder `cands` (C-meet positions with mass/stop/stretch, walked offsets on their OWN sets, F0) read by every Table A row (`mass_domain` deleted, A-model's private enumeration gone); THE PICK's one before-relation `kit_pick_takes` asked by all five argmins; T-VERIFY step list (C-member, C-bound applied); MFTRACE WCAND; F12 normal form one spelling (`run_pos_sat`); the PURITY HARNESS (arm_fixtures --purity, plant RED, control reached, sticky-err fenced); census 52; S1095/S1096 re-anchored + hand-measured; no mover, MF_SITE_ABI 23 / MF_CLASS_V 7 unchanged; R21 restatement proposed (1 -> 0); F13 OWED; gates prepared as kit-sp1d-* jobs 400-409.
- `rpsurvey_report.md` — [RUN-POS-SET] survey (2026-11-05, lane rpsurvey, sonnet): caseless UTF-8 positions DO cut required runs; trigger FIRES on bench/utf8 ci-* cells (ci-strasse 3 of 7 positions, ci-moskva/greek-run/e-acute/sigma run lost); only k and s among ASCII letters, 941 of 1454 simple-fold classes cut; kset already keeps full byte sets; evidence in rpsurvey_evidence/.
- `altthink_report.md` — thought lane (2026-11-05, lane altthink, opus; no build): Frank's "folds as alternations, one alternation reduction"; reasonable as a POSITIONAL reduction (naive at parse or by enumeration); utf8 folds already lower to alternations, the parallel logic is req.c's class vs alt arm + lowering's unfactored alt + its A_EMPTY seal; corrects rpsurvey's moskva/greek derived numbers (mixed-length о/с/в, ϐ); fold classes keeping the run 513 -> 766 (lowering factoring) -> 1019 (set positions) -> 1417 (superset hull); measured (?i)москва DFA tables 380 -> 300; byte identical by construction if confined to lowering; evidence altthink_evidence/.
- `altdesign_report.md` — [RUN-POS-SET] design lane (2026-11-05, lane altdesign, opus; no build): docs/design/alt_normal_form.md rev 0, one alternation normal form with one owner (width groups, exact sibling merge, facts-only superset hull) called from UTF-8 lowering and altcls; every req_run reader audited (none assumes exactness); stages 1 (byte zero movers) / 2 / 2b / 3 / 3m with D186 kinds, gates, sabotage witnesses; measured stage-1 predictions (Ελληνικά 0 -> 10, москва tables 1140 -> 900); [DFA-ALPHA-MERGE] filed; evidence `altdesign_evidence/`.
- `scoreboard_report.md` — PCRE2 completeness scoreboard (2026-11-05, lane scoreboard, sonnet; facts only, nothing under `src/`): 20 ranked gaps (16 syntax constructs libpcre2 10.46 accepts and pcrec refuses with every module on, plus verbs/limits and two resource caps), counts from the 6,304-pattern corpus, 392 bench patterns, 32 wild and 40 realistic patterns; variable-width lookbehind is the only gap with double-digit counts (37 corpus); 150 of 392 bench patterns need a non-default module; six document/compiler disagreements recorded; no accept-but-differ found. Evidence: `scoreboard_evidence/gaps.tsv`.
- `condinv_report.md` — [CONDITIONALS] investigation (2026-11-05, lane condinv, opus; no build): every condition kind but DEFINE refused; 164 libpcre2 10.46 cells (set-to-empty is set, dup-name any-set, name beats R, (?(Rn) most-recent call, atomic assertion, negative-condition captures kept); demand 0 (the 5 corpus cells are pcrec's own refusal pins, 1 bench syntax probe); general form one A_COND node (set/look/callctx/const) reusing vm_bref's test, vm_look, pcrec_bref_resolve; VM-only; first slice set+assertion; evidence condinv_evidence/.
- `vlbinv_report.md` — [VLOOKBEHIND] investigation (2026-11-05, lane vlbinv, opus; no build): PCRE2 10.46 variable lookbehind measured (branches in order, longest step-back first within a branch, end-check backtracks, non-atomic retries shorter, cap 255 on every branch once any varies); the 37 corpus rows are pcrec's own refusal pins (1 false positive, `${v}`); general form = per-branch step-back loop (fixed width is its one-turn case), VM-only, covers 32/37 (+ backref width 36); expansion rejected (143,967 branches on the bench pattern); evidence `vlbinv_evidence/`.
- `vlbdesign_report.md` — [VLOOKBEHIND] design (2026-11-05, lane vlbdesign, opus; no build): note `docs/design/vlookbehind.md` (PROPOSED rev 0). B (step-back loop) and D (reverse DFA then forward VM) are one mechanism, candidate starts farthest first, differing only in the candidate SOURCE, a D186 choice row: `range` (B) ships in stage 1, `reverse-dfa` (D) HELD (needs B's forward run for captures/atomic/nested lookaround/callouts; not a client of `emit_landmark_walk` today, made of its parts; home = roadmap A-REV in a VM body); fixed width folds byte-identical; 10+6 sabotage witnesses; evidence `vlbdesign_evidence/`.
- `vlbrev1_report.md` — [VLOOKBEHIND] design rev 1 (2026-11-05, lane vlbrev1, opus; text only, no build): `docs/design/vlookbehind.md` PROPOSED rev 1 applying review 2026-11-05 r3: §5.1 re-sketched (retry frame saves the cursor, hand-executed on 4 cells), one-length bytes a declared emission row selected by lo==hi (owner Q1 re-asked), 65535 ceiling + policy cap, stage-2 reference rules and refusals, D142 class in gate 1, W3b/W6/W9b/W11/S136 repairs; HELD row [LB-EXIST] filed; evidence `vlbrev1_evidence/`.
- `harvsrc_report.md` — [UTF-RW] sourcing plan (2026-11-05, lane harvsrc, sonnet; research only, nothing downloaded): 18 candidate real-world pattern sources with license, dialect, extraction, bias; recommends OWASP CRS full, the Davis 2019 research corpus (Perl/PHP slice, license unconfirmed), editor grammars (Oniguruma dialect); i18n data (libaddressinput, libphonenumber, CLDR) is validator-shaped; most counts and licenses INFERRED from search snippets; Frank approvals listed.
- `altrev1_report.md` — [RUN-POS-SET] design rev 1 (2026-11-05, lane altrev1, opus; no build): docs/design/alt_normal_form.md rev 1 applies review r2 + Frank's rulings O1-O5: tree rewrites exact under ONE adjacency test (fixed-width prefix key, EMPTY kept in its slot; SND-1/SND-2 reproduced vs libpcre2), facts from one description per fixed-width piece (per-length pieces for mixed-width letters, `(?i)москва` 4 pieces; REP/lookaround arms staged), abi call reversed, stages 1/2a/2p/2b/3 with witnesses that can fail; C1 sound, C2 sound-under-condition (adopted), C3 sound (built), C4 unsound; evidence `altrev1_evidence/`.
- `arevdesign_report.md` — [STREAM] area A-REV design (2026-11-05, lane arevdesign, opus; no build): note `docs/design/stream/arev.md` (PROPOSED rev 0) + the roadmap A-REV area plan. Four reverse walks on main (three already share `emit_reverse_block`); one operand record per walk, two walk behaviours carrying the five exits, a VM-record host (`VK_AUTO`, a per-instance static function); first client lookbehind `reverse-dfa` as rows `exist`/`gate` (sound on the atomic counter-example via `Nfa.erased`); steps S1-S5 byte-identical first; R03 recipe restated, R28 added; D-next draft and 4 owner questions.
- `altrev2_report.md` — [RUN-POS-SET] design rev 2 (2026-11-05, lane altrev2, opus; no build): docs/design/alt_normal_form.md rev 2 applies re-check r4: adjacency test re-derived from side effects (moved branch only; disjoint head / same width without writes / refuse; `(?:ab|a\Kd|ad)` probed vs libpcre2), one merge procedure (M → P → S), one description module at both levels, unit in its EMPTY arm (kind row untouched), island reads the set with today's admission, info per reader, 0 new flag bits (10/11/44 re-specified), r4 disposition table §15; covering-cube question open for Frank; evidence `altrev2_evidence/`.
- `vlbrev2_report.md` — [VLOOKBEHIND] design rev 2 (2026-11-05, lane vlbrev2, opus; text only, no build): `docs/design/vlookbehind.md` PROPOSED rev 2 applying re-check 2026-11-05 r6 (V1-V17): trail term `2 + Σ_range (hi−lo+1)` derived from vm_cost_look/vm_plan_capacities (exact on `(?<=a{1,2})x`/`bax`, witness W12), K134 checkpoint on the loop, D_i a SLOT_COUNTER slot, per-reader columns in §5.1b, limits rows in schema (§5.2a), zero-width-repeat stated divergence, [DD-14.LB] refusal reversed; the §5.1 change list for arev rev 1; IFACE-PUSH candidate in its row body; evidence `vlbrev2_evidence/`.
- `vlbpieces_report.md` — [VLOOKBEHIND] owner's fixed/variable piece walk probed (2026-11-05, lane vlbpieces, opus; design + probes, no build): `docs/design/vlookbehind_pieces.md` PROPOSED rev 0; libpcre2 10.46 vs a three-evaluator model over 54,579 cells (control 0 diffs): the backward walk is exact for existence-only forms and for positive atomic bodies with <= 1 variable piece or groups right of the last, differs on captures/overall match otherwise; verdict (b) narrowed: range loop stays, re-spelled with the cursor rung's discipline (trail 2 + n_range); fixed-tail hoist and backward span count HELD; evidence `vlbpieces_evidence/`.
- `arevrev1_report.md` — [STREAM] area A-REV design rev 1 (2026-11-06, lane arevrev1, opus; text only, no build): `docs/design/stream/arev.md` PROPOSED rev 1 applying review 2026-11-05 r5 + Frank's 2026-11-06 addendum: one direction-neutral automaton-run record (DfaForm made into it, no C text), one walk behaviour (farthest above a bound), CT_* hands, one machine table (S1M), a part + in-body VK_AUTO call record; first client the lookbehind HAND-OFF as a proof step (existence on lang=same, else candidates farthest first confirmed by the forward body run), `!pcrec_nfa_has_bot` before the build (F1/F2); recipes R28' 5 / R03' 3 / R10' 1 restated; F1 cell reproduced vs libpcre2; evidence `arevrev1_evidence/`.
- `arevrev2_report.md` — [STREAM] area A-REV design rev 2 (2026-11-06, lane arevrev2, opus; text + probes, no build): `docs/design/stream/arev.md` PROPOSED rev 2 applying re-check 2026-11-06 r1 and its four manager rulings: A1 the existence row on `(?<*` pushes the next branch's frame (review sweep re-run, 0 of 552,900 differ), A2 conjunct (c0) an AST NFA-state bound before any NFA build, A3 read set clipped + `from` selects the view by position; rows become proposals P1-P11 for vlookbehind (which owns them), witnesses `HO-*`; the in-body call as record MEMBERS in the code-segment slot (only the effect set waits for [VMREC] (c)); [ROWCONJ] and a `--harness=` lever in S3's prerequisites; evidence `arevrev2_evidence/`.
- `vlbrev3_report.md` — [VLOOKBEHIND] design rev 3 (2026-11-06, lane vlbrev3, opus; text + probes, no build): `docs/design/vlookbehind.md` PROPOSED rev 3 applying Frank's cursor-rung ruling; verdict ALWAYS (two spelling conditions: UTF-8 far retry, step bounded by the cursor); one trailed `LO_i` per range branch, trail term `2 + range branches`, work `2·hi − lo`, D_i/V3 arm/growable deleted, checkpoint only where the body writes the trail; W6/W11/W12 re-aimed, W13-W16 new; §16c arev pick-up list; evidence `vlbrev3_evidence/` (8.58M-cell candidate check, 54,579-cell sweep, 52 libpcre2 cells).
- `vlbrev4_report.md` — [VLOOKBEHIND] design rev 4 (2026-11-06, lane vlbrev4, opus; text + probes, no build): `docs/design/vlookbehind.md` PROPOSED rev 4 applying re-check 2026-11-06 r2 (F1-F9): forward step as seam entry `$_fwd_step` (no existing byte moves), DD12a(i) region (1) and K49 sites derived from the seam, W-low answer cell `(?:(?*.*(?<*a?))b)*$` on `bc` [2-2], one artifact-wide `<p>_lb_count`, `LO_i` sub-block of the low family, S133/S123/S-U4 anchors, gate-1 modes byte/utf8/utf8-invalid, VMREC.md home, stage-1 build-unit table; evidence `vlbrev4_evidence/`.
- `featfam_report.md` — [FEAT-FAMILIES] feature families design (2026-11-06, lane featfam, sonnet; docs + measurement, no build): `docs/design/feature_families.md` PROPOSED rev 0; 150-of-392 reproduced; registry-derived basic (assertions fails on `\K`); graduation table (quoting/named-groups lack panel + differential); bench 392 under std1/basic/extended/pcre2/all (extended 333 vs std1 229); D37 addendum draft; spec-hunk list.
- `gradthink_report.md` — D37 graduation rule vs feature families (2026-11-06, lane gradthink, sonnet; thought lane, no build): recommends (b) reduced: retire per-module panel+PC-3 criterion (PC-3 is existence-only so its half never discriminated), keep frozen-set mechanics, add a whole-set release checklist (9 items, script-producibility marked); gaps: quoting/named-groups no live libpcre2 diff, fuzz alphabet base-tier, open wrong answer K74 (assertions, utf8); D37 addendum draft in the report.
- `famdef_report.md` — [FEAT-FAMILIES] pre-move work (2026-11-10, lane famdef, sonnet): quoting + named-groups libpcre2 differentials (`tests/families/`), `fuzz.py --set extended`, release checklist draft; default move HELD (`\K` not yet its own module, owed runs unread).
- `famdef2_report.md` — [FEAT-FAMILIES] `\K` split out of `assertions` into module `match-start-reset` before the first freeze (2026-11-10, lane famdef2, sonnet): FEAT bit 20, registry row, corpus/script/generator follow-ups, spec hunks, abi 98 -> 99 (module name joins the stamp, the `ucp` precedent), gates queued 421-425, frozen-list and announcement drafts; default still not moved.
- `compref_report.md` — compliance-page refresh (2026-11-06, lane compref, sonnet; docs only): resolved the scoreboard's six source disagreements by compile + libpcre2 10.46 (4 doc fixes: Character types `\v`/`\p` rows, `becomes` for 7 unbuilt rows, new `(?|...)` survey row, [M4-CALLOUTS] closed to plan_completed; 1 already consistent: `(*atomic:)`); added [VLOOKBEHIND]/[CONDITIONALS] status and K74 annotations; open: PLANNED vs PLANNED-HARD grading of `(?(R)`/`(?(assert)`.
- `ratchet3_report.md` — roadmap §5 A-REV ratchet restatement (2026-11-06, lane ratchet3, sonnet; docs only): R03 → R03' (3), R10 → R10' (1), new R28' (5) recounted at 60b130fb4 by arev.md §4.3 recipes; baseline 29 → 36 by re-definition; [GIVEUP-DIFF] widened to the variable-lookbehind hand-off row; weakness noted: R10' "static callees" clause over-counts unless the shared renderers are excluded.
- `sp1e_report.md` — [MEMFN] span_pick stage 1 unit 1e, the phase-2 tables (2026-11-05, lane sp1e, opus; build go): T-FIND ONE walk (`fd_route` merged into `fd_find`, both askers, the asker fact `SF_ASKER_PAIR`), window.c's Table D dissolved (D-hors the finder's first FIND row; D-one the renderer rows' resume; B-hors renders HORS), the composer's renderer rows `fd_renderers`; DECLARED row map `tests/memfn/row_map.tsv` (rows_check M, `reach_equal.py --map`); MF_CLASS_V 8, MF_SITE_ABI 23; R20 3 -> 2; zero movers (spot 1021/1021 SAME; REACH through the map 0 differ); gates 420-429 prepared.
- `sp1efix_report.md` — [MEMFN] span_pick stage 1 unit 1e, the review fixes (2026-11-05, lane sp1efix, sonnet): `fd_decide` walks with the asker's gate_in (D-hors's `core` clause can refuse; G2 plant S1549), the row map held to BASE's trace both ways with one parser (row_map.py) and a literal pin, FDROUTE prints `ren=` and renderer_rows.tsv declares the pairs (rows_check R), one `KIT_COST_` enum, run_g2_win.sh plants S1405/S1410 re-anchored, trace-only reason class, stale Table D docs; zero movers, MF_SITE_ABI 23, MF_CLASS_V 8.
- `land1106_report.md` — landing (2026-11-06, lane land1106, sonnet): span_pick stage 1 unit 1e merged (sp1e + k1102), R20 3 -> 2, four [SP1E-*] rows, stage 1 complete.
- `altbuild_report.md` — [RUN-POS-SET] BUILD stages 1, 2p, 2b (2026-11-06, lane altbuild, opus; build go stages 1/2p/2b): stage 1 the lowering's merge + the island's set reading (abi 96; R1/R2 knee island cell ruled a D186 cell, [ISL-PRICE] filed); stage 2p `req_pieces` (facts only; S1886/S1887 DETECTED); B0 for 1+2p green; stage 2b the owner (`src/opt/altnf.c`: M on the 3-row adjacency test, P, S, re-run; `PdHead` combinators; `PCREC_MAX_ALTNF_WORK` 1,000,000 by census; 36,000/36,000 random cases agree with libpcre2; 117 movers vs 1+2p, all predicted classes; S1888-S1893 validated, mech OWED) STOPPED on the island cap-ladder witness going vacuous, plus a pre-existing cap-guard defect under `-fno-altcls-factor`; evidence `altbuild_evidence/`.
- `altbuild_report.md` "Lane altfix" — [RUN-POS-SET] (2026-11-06, lane altfix, opus): triage of owed jobs 301 (u1 instrument defects, fixed), 302 (rxtsource census re-pin), 303 (stage 1's table shrink emptied the size-ladder witnesses, re-aimed; S238 count; recursion identity self-pin); review r5 altcode's ruled fixes: EMIT-1 (the island reads a class as member words), EMIT-2 (`drop-islands` the last VM rung), EMIT-3 (the size row counts the chain before rule M's folds, by provenance), SLOT-2/3/4/6/7, CON-1/2, TRD-2/3/4/5, CHK-2/5/8; S1990/S1991 + mech arm `island`; S1883-S1885 retired.
- `altbuild_report.md` "Lane u1tri" — [RUN-POS-SET] (2026-11-06, lane u1tri, sonnet): triage of job 161 (U1 bench/utf8, 2 findings): both `vmbytes grew` on the -fno-cls-kit proxy route only (kit-on VM route shrinks, auto route identical) = instrument defects, fixed (`denied-kit-growth` class); 2 refusals = retired (prp-l, prp-notl); gate by hand 0 findings.
- 2026-11-07 alttri (sonnet): triage of altfix jobs 171 (make test, 7 red sections) and 180 (mech1, 4 unreached): re-aims, pins, allowlists; batch b202611070125512685420 queued; docs/dev/lanes/altbuild_report.md "Lane alttri".
- `s2design_report.md` — [MEMFN] span_pick stage 2 design (2026-11-06, lane s2design, opus; design only): `docs/design/memfn/span_cards.md` rev 0 — `kit-grid@3` cards (unit `kit.find_byte.walk`, find_hit, verify_cmp, enter; SIMD forms as method tokens; memchr-back deferred), producer `memfn/measure/` with raw.tsv kept, noise channel (MF_SITE_ABI 24, noise state), set format 2 (`pcrec-meas-2`, grid1 untouched), coverage factor z = 2, step-0 census confirmed (SRS §7 step 0), units S2a-S2f; DEFAULTS reading for main.
- `s2rev1_report.md` — [MEMFN] span_pick stage 2 design REVISION 1 (2026-11-06, lane s2rev1, opus; design only): `docs/design/memfn/span_cards.md` rev 1 from review 2026-11-06-r4 as ruled — every finding id dispositioned (§R1); scalar cards only, row 1 a scalar-layer row, the SIMD job (vrun, D188) unit S2g HELD on the owner's SIMD model; producer split along measure_sets §7.1 (kit probes + cards, estimator/gates as spec text, per-launch `cells`, slot harness); executable integer estimator + drills (`docs/design/memfn/span_cards/`); z = 3.0; derived noise `-`; DEFAULTS flips at S2e (main ruled (B)); charter-vs-committed checklist.
- `spandir_report.md` — forward DFA spans vs reverse walks (2026-11-06, lane spandir, opus; study only): scan edges and stay skips already run on every reverse machine through one pass, one emitter and one kit ADVANCE site (corpus 857 reverse vs 1,275 forward emitted spans; census `spandir_evidence/`); `(?<=a{1,254}b)`'s reverse span comes free at A-REV S3; fold the two stay-skip renderers at S1; keep prefilters, the bound accepts, VM spans and revdet apart; the real limit is the one-exit scan shape in both directions (U1, SUSPECTED widening).
- `qspeed_report.md` — box-hours measurement (7 days of queue records) and the `boxqueue batch --snapshot` quick win; light-job sharing and the rest written up, not built.
- `s2rev11_report.md` — [MEMFN] span_pick stage 2 design REVISION 1.1 (2026-11-06, lane s2rev11, opus; design only): `docs/design/memfn/span_cards.md` rev 1.1 from re-check 2026-11-06-r5 as ruled and R-35 (c)-(e) — every r5 id mapped (§R1.1); placement drawn per launch, fixed control executable, HELD on a repeated cause; paired delta NULL rule (FRG dropped); format 2 with `events` cells and `class` in the digest; cell-less embed with a `file_cells` listing column; z = 3.0 re-drilled (one event) in one kit policy table; movers.py census tool; S2g HELD until [XARCH-DEV]'s go; R-35 narrowings listed for main's ack; drills place/floor/tree added; charter-vs-committed checklist.
- `s2rev12_report.md` — [MEMFN] span_pick stage 2 design REVISION 1.2 (2026-11-06, lane s2rev12, opus; design only): `docs/design/memfn/span_cards.md` rev 1.2 from re-check 2026-11-06-r6 as ruled — every r6 id mapped (§R1.2); a delta row's base named in its cells' ids (rows keep `inputs` `-`); kit-side run record `span_cards/slot/run_record.tsv` (never-ran jobs, J1 verdict and cells, floor clauses); rows record `kit:form.<id>=<hash>` deps; one first-match outcome table (`outcome_drill.py`); drift in standard errors (K_MED derived); NULL sign test over the trimmed six; J1 m 0.5 / k 5 by a stated sweep rule; run id in the placement seed; nothing S2a builds changed (needs S2a: none); charter-vs-committed checklist.
- `s2a_report.md` — [MEMFN] span_pick stage 2 unit S2a, the noise channel + set FORMAT 2 (2026-11-06, lane s2a, opus; R-35): `mf_measure` noise_state/noise_e6, MF_SITE_ABI 23 -> 24 (no pcrec byte, no PCREC_ARTIFACT_ABI move); format 2 (noise + `class` in digest `pcrec-meas-2`, `events` cells, refusals, `KS_MEAS_MAX` equality TU), the fill format rule, ksgen + raw-row compare, MFMEAS noise columns; sabotage S2900-S2910 planted red and reverted; gate jobs 460-468 prepared, not queued.
- `kitland_report.md` — landing (2026-11-06, lane kitland, sonnet): kit span_pick S2b then S2a merged (only index-file conflicts, both sides kept); build/strict/test-registry/test-plan-lint green; ledger S2a minor, S2b none, D177 row 5 fires; s2b worktree pruned, s2a kept (recently modified), kit branches kept.
- `vlbbuild_report.md` — [VLOOKBEHIND] stage 1 BUILD (2026-11-06, lane vlbbuild, opus; build go stage 1): bounded variable-width lookbehind (exact width pair, 65535 ceiling, 255 cap once any branch varies; cursor-rung candidate loop, farthest first, trailed LO slot, `$_fwd_step` seam entry); K137 fixed, abi 95 -> 96; 32 corpus rows flipped (15 D27 under R1, libpcre2-only); gates 1/3/4 + encoding checks green; R2 STEPS give-up ~K^2 (7,890 bytes at K=254); S1960-S1980 + six legacy rows re-cut; bref_oracle byte-mode latin-1 fix; D189; identity/mech/make test OWED as box jobs 200-208.
- `reachtri_report.md` — triage of 6 unreached reach rows (S518-S523) (2026-11-06, lane reachtri): clean-tree C4 red from "adx" lookbehind subjects; 4 allowlist rows (tests/memfn/c4_allowlist.tsv); REACH_ONLY S518-S523 owed (job 226-mttri-reach6).
- `vlbbuild_report.md` §"lane mttri" — triage of vlbfix's red make test on lane/vlbbuild (2026-11-06, lane mttri, opus): five sections, all real and branch-owned; pcre2_ctypes str stays latin-1 under PCRE2_UTF (test-vars), registry limits coverage 39 -> 41, rxtsource census/RUNSH/C3 pins (+2/+37/+232), start-set VM mover manifests (+3/-1, +74/-25, each row classified); memfn-arch already fixed by reachtri; validation queued as jobs 220-228.
- `vlbbuild_report.md` (REWRITTEN, stage 2) — [VLOOKBEHIND] stage 2 BUILD (2026-12-01, lane vlbbuild, opus; design rev 5.4 §6.2, lb-budget side A): backreferences in a lookbehind — one group table + one SCC loop (cwmin fixpoint and `pcrec_cwmax_static` retired), the judging walk (dup name / re-entry / width table, CLEAN mark), the describe route through the driver's front half; gates 1/3/7/8/10 green, gate 10 (b) report axes; S3693-S3712 + 15 rows re-anchored, S-U10 retired; flagged mover `(?<=(?:a{0})*)x` now refused (libpcre2 too). Stage 1's text: `git show c44649a69:docs/dev/lanes/vlbbuild_report.md`.
- `vlbfix_report.md` — [VLOOKBEHIND] stage 2 review r146 fixes (2026-12-02, lane vlbfix, opus, on lane/vlbbuild): one sorted pending-lookbehind driver (C-6/S-6), describe-route early stop (C-4 b), pcrec_cwmin deleted (S-10), spec hunks CONTRACT-1..4, 7 perr cells re-cut, SAB-1..8 rows, K168/K169/U28, growth witnesses in tests/resource 1d
- `vlbfix2_report.md` — [VLOOKBEHIND] stage 2, the owner ruling "zero-count-accept: width" (2026-12-02, lane vlbfix2, opus, on lane/vlbfix2 from 7c9fb38eb): `{0}` is width 0 inside a lookbehind (mrl/callgraph/lj_walk), 12 perr cells withdrawn and 16 P10 cells added, S3776-S3779, the first `--harness=no-min-width` axes allowance, the FLOORS and DD-13 re-pins left to queued measurements.
- `vlbfix4_report.md` — [VLOOKBEHIND] stage 2 second red triage (2026-12-02, lane vlbfix4, opus, on lane/vlbfix3): vlb2_match.rxt:1344 is the known recursion-loop give-up from a second file, GROUP I axes keys made file-free (R-1); C3 re-pin; S151/S152/S219 NOW DETECTED was the base tree's red (no flip; the mech harness arm lacks a clean-tree baseline, a finding); D3 floor re-pin queued as a box job (R-2).
- `vlbfix5_report.md` — [VLOOKBEHIND] stage 2 mech-row reds (2026-12-02, lane vlbfix5, opus, on lane/vlbfix4): S1969 re-aimed (stage 2 split the 65535 ceiling into the walk's stop and the width table's reason; boundary reject row), new S3780 (the walk's stop), S3707/S1455 plants re-anchored after the zero flag's removal, gate 10(a) through pcrec_run --hostile (S3711's runaway allocation lost cloud shard 66).
- `id1tri_report.md` (+ `id1tri_judge_v2.py`) — triage of the RED identity gate id1 (2026-11-06, lane id1tri): (B)/(A) differing=0 on all four axes; the judge's manifest-vs-mismatch comparison re-judged GREEN by judge v2.
- `vlbland_report.md` — landing (2026-11-07, lane vlbland, sonnet): [VLOOKBEHIND] stage 1 merged at c44649a69 (abi 96), identity pins re-pinned, plan filings, ledger major line.
- `vlbmerge_report.md` — [VLOOKBEHIND] stage 2 brought up to date with main (2026-12-03, lane vlbmerge, opus): main (L2, [DFA-MIN-FAST], [GRAPH-FORM] U1/U2 stage A) merged into lane/vlbland; 17 conflicts resolved (the port lowers through the U1 row on the pending table, the judging walk raises LB through the row column), sabotage re-anchors, generated tables and population pins re-measured.
- `vlbtidy_report.md` — r156 F1-F4 tidy after the stage 2 merge (2026-12-03, lane vlbtidy, sonnet): dead `PcrecLookIn.widths` path deleted, design text restated, S413/S3687 made disjoint timing mirrors, S1985-S1987 header notes; K170/K171 filed.
- `xarchseam_report.md` — design lane (2026-11-07, lane xarchseam, opus): the per-target seam note `docs/design/memfn/target_seam.md` PROPOSED rev 0 for [XARCH-DEV]; premise grep counts, the one stamp conflict and its resolution, questions with leanings.
- `xarchrev1_report.md` — design lane (2026-11-07, lane xarchrev1, opus): filed review 2026-11-07-r1-xarch (+ lessons L1/L2) and wrote `docs/design/memfn/target_seam.md` rev 1 applying its RULING (target table, single list axis, additive region pair probed at 12 cells, compound-part variants with the elision fact, per-call probe); disposition table per finding.
- `stackfix_1107_report.md` — bug fix (2026-11-07, lane stackfix, opus): CI test-stackdepth red after c44649a69; `vm_look_behind`'s new label table (inlined into the recursive `vm_emit_node`) moved to the arena, frame 672 -> 576; optnest/altnest/grp @250 back below the 65722f996 high-water (370672/294072/158616); altbuild adds no growth; emitted bytes identical.
- `u25_report.md` — upstream-issue lane (2026-11-07, lane u25, sonnet): U25 (10.46 interpreter variable-length lookbehind crosses the invalid-UTF barrier), the pcre2 note landed, a narrow 5-cell oracle tolerance in `tests/lookaround/vlb_one.sh`.
- `citri_report.md` — CI triage (2026-11-07, lane citri, sonnet): run 42377116304 red; test-stackdepth optnest@250 = real compiler stack growth from c44649a69 (+33 KB, not fixed); lookaround s5 utf8-invalid cell = suspected vanilla-vs-Ubuntu libpcre2 10.46 oracle difference (unproven).
- `skillrev_report.md` — skills review (2026-11-07, lane skillrev, opus): manager skills checked against two weeks of journal misses (26 rows); main skill split into an always-on core + trigger-loaded monitoring/landing/peers files, BOILERPLATE run rules moved to RUNS.md, one queue-verdict path (monread) for main and the kit, unconditional replies, owner command offers; hook/lanecheck/memory changes proposed only.
- `hookrole_report.md` — per-session hooks (2026-11-07, lane hookrole, sonnet): `scripts/session_role main|kit` registers a manager by session id; monitor_unread.sh reads `monread <role>`, post_compact.sh injects the role's own wake/owner (no role = notice, nothing consumed/injected); lanecheck: `owed: none` needs a declaring OWED line, rulings entries need the last id named.
- `gestalt_report.md` — tooling (2026-11-07, lane gestalt, sonnet): `scripts/gestalt [--owner main|kit]`, a read-only <2 s status printer (load, box lock, queue, watchers/active worktrees, live Claude sessions, CI, unread monitor counts) plus self-test and a step 0 in both heartbeat prompts.
- `gestalt2_report.md` — tooling (2026-11-07, lane gestalt2, sonnet): `scripts/gestalt` gains disk, per-role context (transcript usage numbers only), subscription (statusline snapshot, stale-flagged) and git lines; sessions on one line with roles.
- `stline_report.md` — tooling (2026-11-07, lane stline, sonnet): `scripts/statusline.sh` is pcrec's own project-local status line (ctx tokens against the owner's autoCompactWindow, 5h/7d, main ahead/dirty, queue running job) writing full per-session and usage-latest snapshots under $PCREC_TMPDIR/statusline/; gestalt reads them.
- `citri2b_report.md` — CI triage (2026-11-07, lane citri2, sonnet): run 42393813165 test (3/3) red = test-lookaround §5 same U25 mechanism, vanilla oracle returns an underflowed (2^64-2) group-1 start in 2 cells; tolerance extended to wrapped starts in vlb_one.sh.
- `s2c_report.md` — [MEMFN] span_pick stage 2 unit S2c, the producer (2026-11-06, lane s2c, opus; R-35): span_cards rev 1.3 (READY-1..9); formhash entry table + renderer entry (walk/libc unmoved, walk-set folded), kit-grid@3 cards, check C card guard (17), measures.md §3.4-§3.5 + §2.2¶5; the slot harness (span_cards/slot/) with every job's dry run green under s2c-dry; placement phases read on object alignment (deviation for main); sabotage S2930-S2932 + slot-local (j)-(l2) red; emit_sweep spot 0 movers; gate jobs 470-474 and S2d window jobs 480-489 prepared, not queued.
- `s2cdoc_report.md` — [MEMFN] span_cards rev 1.3 text for the kit manager's two S2c rulings (2026-11-06, lane s2cdoc): S2c-1 placement phases min(3, 64/A), S2c-2 walk-set folded into walk, the quiet placement screen as S2d's first step; S2a fix d9afba62b merged, limits_check green.
- `s2cfix_report.md` — [MEMFN] code review 2026-11-06 r9 (memfn-s2c) FIX-NOW + DOC items (2026-11-06, lane s2cfix, opus): G4 fold hash (settest 68dc869d44ec0026, rc-words 3e58ff9dd5712452), EMIT-3 majority lowering shape, SLOT-17 gate in memfn/data/policy.tsv; G1 timed-entry gate with sentinel + population + every launch + manifest; G2-G8, W1-W3 (slot/jobs/ committed), CONTRACT-1/3/4/6 spec hunks; sabotage S2933 red/green + slot rows (l3) S2934, (g2) S2935, (g3) S2936, 8/8 DETECTED; dry runs green under s2c-dry; emit_sweep 0 movers; gate jobs 473 N=14, 474 rows=8.
- `s2cfix2_report.md` — [MEMFN] review r9 fix check, FIX-1..8 (2026-11-06, lane s2cfix2, opus): run record pins cards + policy (sha-256), est reads only them; DIM_FIELD key-arm check per dim; FROZEN resolved to full sha; S2934 re-aimed to launch gates; vcls by lowering (c2 alu1 217, cmp2 75 of 292); drv round ACC check + `drv check` in dry runs; placement screen job 480-kit-s2d-screen gates J1-J5; draft cards as declared (check C EQUAL); slot rows (f1) S2937, (f2) S2938, (f6) S2939; emit_sweep 0 movers; gate job 474 rows=11.
- `s2rev14_report.md` — [MEMFN] span_cards rev 1.4, the kit manager's R14-1..R14-4 on the first S2d window (2026-11-06, lane s2rev14, opus): null verify base = its class arm's own loop minus the compare (one source text, NULL-BASE check); sub-resolution delta rows measured within r = 3 s.e. of the median (measures.md §3.5¶3a); co-runner log at every quiet check + record `quiet` section; est `ungated` + box-state/bimodal notes; replay over s2d-20261106: only floor:byte.libc fails; slot rows S2940-S2945; gate job 474 rows=17.
- `s2rev15_report.md` — [MEMFN] span_cards rev 1.5, the kit manager's R15-1..R15-3 on the second S2d window (2026-11-07, lane s2rev15, opus): the fused-compare bound (a verify_cmp class whose compare is a load-op on the candidate load, a fact read off every launch executable by two readings, mnemonics vs bytes; value 0, noise max(r_max, |med|), tag fused-load-op; measures.md §3.5¶3b); the draft names its est commit (§3.5¶8a); r_max_e6 56070 measured over both windows; window 2 re-scored FULL; slot rows S2950-S2952; gate job 474 rows=24.
- `s2c15fix_report.md` — [MEMFN] review r11 on span_cards rev 1.5, REV15-1..10 (2026-11-07, lane s2c15fix, opus): est reads the fused-compare fact only from manifest-pinned executables (stems from the pinned plan, record pins manifests), exactly one subject read and it the compare (38-3B, 80/81/83 /7, F6/F7 /0; any operand through a %rdi-derived register; symbol range; VEX/EVEX), a fused null base refused, bound value max(0, med); draft inputs blob-identical at HEAD, timed = exclusion list NON_TIMED; drill.py ¶3b; sabotage S2953-S2963 (35/35 DETECTED); window 2 re-scored: rows identical, FULL (s2d2/r11_rows.txt); no timed binary changed.
- `s2e_report.md` — [MEMFN] span_pick stage 2 unit S2e "the set", kit request R-35 (2026-11-07, lane s2e, opus): zen4-grid3@1 from window 2 scored by est fd75d4119 (FULL, digest 2d2b3c0861443bec reproduced), cell-less embed (strip step, ksgen `file_cells`, listing column), DEFAULTS idk -> zen4-grid3@1 (movers/0002.tsv, census owed), recompute check meas_recompute.py (spec-only), check C measure_store pass (33 rows, 0 stale), fused-compare STANDING RULE, vcls [^x] -> alu1 (c2.alu1 220, cmp2 70), sabotage S2964-S2974 all DETECTED, libpcrec +16029 B; gate jobs 480-486 dry-run, not queued.
- `kitland2_report.md` — landing (2026-11-07, lane kitland2, sonnet): kit S2c+S2e (lane/memfn-s2e @ 1b6f88b34) merged at 692ec83b7, then lane/memfn-k1102 (memfn/docs only) at 03ddf925d; 5 index/allowlist conflicts kept both sides; zen4-grid3@1, 0 movers, no abi bump; ledger minor.
- `xarch1_report.md` — [XARCH-DEV] target seam build, unit split (2026-11-07, lane xarch1, opus): target_seam_units.md rev 1 under R3/R4 (pcrec carries no CPU knowledge; targets are opaque tokens, the table is the kit's, parsed at option parse): K0 (kit) FIRST -> P1 (pcrec structure, 0 bytes) -> U2+U3 one landing -> K2 -> U4 -> M1 -> U5 held; cite drift at 49bdd374d (`sahf` missing from x86-64-v3); rev 0's pcrec U1 built under R1 (171bdb343: table, gcc -march check, list table, 9 compile cells) and reverted under R3 (05d713ac6); STOPPED at R3's code wait.
- `altcatch_report.md` — [RUN-POS-SET] catch-up onto main (2026-11-07, lane altcatch, opus): merge of main d9908dfc3 (VLOOKBEHIND, abi 96) at c9dca3c84, abi 96 -> 97; tests/altcls/altnf_lookbehind.rxt (18 libpcre2 blocks); S420 reach probe re-aimed (`--features assertions`); re-pins (recursion identity, rxtsource, limits count 82); test/mech/reach/axes OWED.
- `alttri2_report.md` — triage of the 210 altcatch-test red (2026-11-07, lane alttri2, sonnet): three sections (test-memfn-arch, test-encoding-checks, test-startset), one cause (the merged-in tests/altcls/altnf_lookbehind.rxt unknown to three instruments); fixed by 2 C4 allowlist rows, 1 K50 gate-refinement row, +1 auto/+18 forced VM-hat mover rows; no engine change; confirming run queued as alttri2-test.
- `altland_report.md` — landing (2026-11-07, lane altland, sonnet): lane/altbuild merged at f77ed1130 (abi 97), identity pins re-pinned, r5 PLAN items filed; solo sections owed as queued job main-altland-solo.
- `compref3_report.md` — compliance-page refresh (2026-11-07, lane compref3, sonnet): lookbehind stage-1 annotation re-measured on both sides, consuming-callout wording added; alternation landing needs no page change; test-registry owed
- `u30d_report.md` — span_pick unit 3.0 design (2026-11-07, lane u30d, opus): `docs/design/memfn/plan_frame.md` rev 0 for R-35 item 2: the phase-1 ask states its NEXT rows' frame (the offset-skip block's; the run window states none) with hooks and an `mf_wcall` call kind; the reply gains frame row, method, renderer, resume; the asker fact retires into one renderer table (r2 F5/F9); units 3.0a (kit-only) and 3.0b (seam + 5 pcrec asks, one MF_SITE_ABI event, MF_CLASS_V unchanged); row 1 needs an inline one-member finder first; 6 questions.
- `u30d1_report.md` — span_pick unit 3.0 design rev 1 (2026-11-07, lane u30d1, opus): `docs/design/memfn/plan_frame.md` rev 1 applies Frank's 11-07 rulings: the find-then-verify plan is a TRIPLE (search = T-FIND's method, candidate stream ONESHOT/MASK/SHIFT, check = T-VERIFY's plan); the reply gains `stream` (`mf_wstream`) and `fused` in place of rev 0's `resume` and `renderer`; Table B splits into a search renderer table (rev 0's, kept), a stream renderer table and check rows, B-fn a fused row, zero movers; vrun/vany as compositions in later units; row 1 waits for the inline one-member finder; sabotage K-N; Q7-Q10.
- `u30d2_report.md` — span_pick unit 3.0 design rev 2 (2026-11-07, lane u30d2, opus): `docs/design/memfn/plan_frame.md` rev 2 applies review r12 (F1-F34) as the kit manager ruled it: `wf_plan_brow` keeps T-FIND's row; per-frame skeleton rows and loop-state slots; the gate scoped to slot FIND; the libc union over three pieces; one stream rule (Table S over an intersection); tables keyed by T-FRAME ids; the reply gains `search`, `plan_test`, a triple per SIMD rung (with a sink bracket fact, Q13) and an enum `fused`; ONESHOT -> RESTART; unbuilt stream rows to a NOTE; 31 sabotage rows; units kept, 3.0b L, a D27 seam author; Q11-Q13 new.
- `u30d3_report.md` — span_pick unit 3.0 design rev 2.1 (2026-11-07, lane u30d3, sonnet): `docs/design/memfn/plan_frame.md` rev 2.1 applies the kit manager's single Q13 ruling: F13 is a label, not a rung list; `nrung`/`rung[]`, `mf_wrung`, `mf_wcheck`, `MF_WRUNG_MAX`, the `fs` argument of `mf_wdecide`, the sink counter and sabotage rows W and AE are removed; the gap is stated in §2.3 (under `-fmemfn-simd` the artifact may run vrun's VECTOR/MASK/TRIM while the reply names the OFF triple); plan row RUNG-LIST filed with trigger "row 1 compares a SIMD-on cell, or the first MASK producer lands"; Q13 ANSWERED; 3.0b stays L with 17 sabotage rows.
- `u30d4_report.md` — span_pick unit 3.0 design rev 2.2 (2026-11-07, lane u30d4, opus): `docs/design/memfn/plan_frame.md` rev 2.2 applies re-check review r13 as the kit manager ruled it (every accepted id, R1-R19, R21-R28; R20 noted): the agreement narrowed (the frame part held to the stored record by a per-frame field map in §4.1; the decision group re-derived through `decide`, controls the purity harness and ASK-3); a separate `stop_test` beside `plan_test[]` (TABLE = hook stated AND offered, matched by offset; G2 marker `g2w_t<id>_<ref>[`); ST-many a named refusal after the gate; 3.0a builds only what the define renders (reply-only outputs, the `fn_rows` pick column and the allocator to 3.0b); narrowed census shapes, the support pin's reader, REACH scope, purity population, sabotage hosts and re-aims; VECTOR to RUNG-LIST, whose trigger is restated; 3.0b 18 rows (S2994-S3011); Q14 (`stop_test` on byte-tested stops, row AF) and Q15 (three either/or forms) new.
- `s30a_report.md` — span_pick stage 3 unit 3.0a, the triple's tables and Table B's split, the asker fact retired (2026-11-07, lane s30a, opus; R-35, kit-internal): window.c support table `wf_support`, Table S, renderer tables `ren_skel`/`ren_search`/`ren_stream`/`ren_check`/`ren_fused` via one accessor `ren_find`, plan function `wf_plan_site`; `fd_find` takes the asker's frame, `fd_holds` gates slot FIND on `wf_renders`, ST-many a named refusal; SF_ASKER_PAIR/renders_pair deleted, `fd_renderers` into the E-stmt rows; FDROUTE `frame=`, renderer_rows re-keyed + `fused`, rows_check §R refusal invariant and §S support pin; zero movers on the light witnesses; sabotage S2982-S2993 (Q undetected, declared); gate jobs 500-509 dry-run, not queued.
- `s30afix_report.md` — s30a Deviation 6 fixed (2026-11-07, lane s30afix): rows_check §S reads the RULING quote from the working-tree file the row names (memfn/docs/responses.md), never `git show`; sha is provenance only; fail-closed on absent quote or missing file; both plants red
- `s30arev_report.md` — code review r1 s30a's FIX-NOW and DOC sets on lane/memfn-s30a (2026-11-09, lane s30arev, opus): the ST-many refusal raised only where Table E answers E-find, from one Table S text; disjoint key bits and a named `wf_renderable`; E-find predicate and fused-key self-checks; E-stmt rows drop unread cells; FDROUTE from the rendering row (`wf_stmt_row`); Table E `_Static_assert`; rows_check §S duplicates, ledger allowlist, `RULING (D190, kit-stated line)`, and §P hosting plants B/C (SILENT-MOVE, triple detector) and M; census shapes and S2985's b1 copy; S2993 re-measured a SILENT MOVE and moved to memfnfinder; zero bytes (G2 identical, emit_sweep sample 0 movers); jobs 500-509 refreshed, not queued.
- `kitfile_report.md` — filing (2026-11-07, lane kitfile, sonnet): D190 (search/stream/check composition ruling) and plan rows [RUNG-LIST], [PIECE-ACCEPT-RULE], [PIECE-COVERAGE] filed for the memfn kit; docs only.
- `spanarms_report.md` — [REPEAT-RUN]/[REQ-EMPTYCAT]/[REQ-LOOKAROUND] design note docs/design/span_arms.md rev 0 (2026-11-08, lane spanarms, opus): REP as `X^m` through CAT (two decompositions), EMPTY as the width-0 unit (exact/guarded), positive lookaround as a guard with a REACH; reader census (7 assumption rows; AHEAD needs no reader code, BACK needs four changes incl. the kit's omin >= 0); units E1 R1 E2 L1 L2 L3 R2, each census-triggered; design only.
- `k0_report.md` — [XARCH-DEV] target seam unit K0, the kit's CPU target table, kit request R-36 (2026-11-07, lane k0, opus): memfn/src/targets.def (facts) apart from targets_c.def + targets.c's C section (C spellings, per the 2026-11-07 C-or-Rust ruling) + memfn.h's target section (tokens generic/x86-64/x86-64-v3/aarch64, families with default lists and the host default, needs, features; region and guard texts via mf_target_c_of/mf_family_c_of; parse entries for pcrec's option parse; CPU predicate deferred to U4); the table check (memfn/tests/check_targets.sh, gcc -march control ADOPTED, plus the host chain vs the guards) at make/strict/test-memfn-targets; compile cells 9/9; mech arm memfntargets S2975-S2980 (S2980: C text in a facts row); 0 emitted bytes; gate jobs 450-453 owed.
- `k0fix_report.md` — [XARCH-DEV] unit K0 fix (2026-11-07, lane k0fix, sonnet): family and target tokens made DISJOINT (families `amd64`/`arm64`) for Frank's one-flag `-fmemfn-simd[=TOKEN,..]` ruling: families `amd64`/`arm64` (Go/Debian names; `x86_64` is one typo from the target `x86-64`), targets `generic`/`x86-64`/`x86-64-v3`/`armv8-a` (gcc -march names; aarch64's target renamed); the parser no longer reads `_` as `-`; the table check holds one token space; sabotage S2981 (`x86_64` as a family); `mf_host_family` and a `doc` line per row added to job 453 (7 rows).
- `k0fix2_report.md` — [XARCH-DEV] unit K0 fix 2 (2026-11-08, lane k0fix2, sonnet): sabotage S2977 (region drops its gcc target pragma) declared `SAB_EXPECT=COMPILE-CATCH` because its designed catch is the fixture failing to compile; the mech matrix had scored that ANOMALY and job 453 went red; the single-row run is OWED (box lock yielding to a queue job).
- `mechtri_report.md` — triage of 3 UNEXPECTED mech rows from full battery 500-main-fullsuite2 (2026-11-08, lane mechtri, sonnet): S50, S806 re-aimed (the [ALT-NF] folds moved their witnesses), S-U10 (variable lookbehind turned its refusal into a varying branch) gets a codegen back_step fixture; undetected/unreached otherwise unchanged; build/test/mech owed as queued jobs.
- `p1cpu_report.md` — [XARCH-DEV] unit P1 (2026-11-08, lane p1cpu, sonnet): the ONE flag `-fmemfn-simd[=TOKEN,..]` / `-fno-memfn-simd` (last wins), tokens opaque and parsed by the kit at option parse (refusal text unchanged), a first-match `simd_rows` table in `src/gen/memfn_targets.c`, the kit's policy bit read off the set, one-member lists only until U4, `pcrec_options.memfn_simd`, `--list-cpu-targets`; 0 artifact bytes, no new flag bit; spec hunks cli.md §1.24/§2.16, tuning.md §2.43¶3e, match_api.md §8.2¶7d; cli cases and sabotage S1864-S1869
- `p1tri_report.md` — triage of the make test RED on lane/p1cpu (2026-11-08, lane p1tri, sonnet): five sections = one inherited (S2977, cured by merging main) + four P1 test-side pins/shapes (flag accessors, mode pin 19/24, option census, K35/K37); 0 emitted bytes moved
- `spanarms2_report.md` — [REQ-LOOKAROUND]/[REPEAT-RUN]/[REQ-EMPTYCAT] docs/design/span_arms.md rev 1 per review 2026-11-08 r1 as ruled (2026-11-08, lane spanarms2, opus; design only): STOP-RULE finding (D168's signed-offset half unbuilt; span_facts declines on every A_LOOK), the lookaround ITEM as its first member; guards met in rr_cat (T4: 8 combinator rows); reach = [omin, maxoff]; census A1-A12 (BACK: 7 sites); facts.def harness deny source; lb_max is a policy, not a bound (nested lookbehind measured); 5 plan rows; evidence spanarms2_evidence/.
- `spanarms3_report.md` — [REQ-LOOKAROUND]/[REPEAT-RUN]/[REQ-EMPTYCAT] docs/design/span_arms.md rev 2 per re-check review 2026-11-08 r2 as ruled (2026-11-08, lane spanarms3, opus; design only): S1 A3's BACK move fixed (`max(posvar, c − K)`, W-L10); S2 ITEM covers A_CTX NEXT/PREV and A_LOOK alike (six witnesses re-spelled, W-C1); S8 the producer = the body's description placed at the cursor + kset's in-span half (D168 addendum text, coordinate flag); S9 walk-parameter table; S4 CAT-SET + consumed-only pick (A13); S6 DEAD column; S5 kept ends; S10 lb_bytes a step-cost cap (UTF fact); evidence spanarms3_evidence/.
- `u3tgt_report.md` — [XARCH-DEV] unit U3 (2026-11-08, lane u3tgt, opus): the art's CPU target stated to the kit on every art (`mf_art_target`), the kit's family guard + target region placed (guarded bytes), `<PREFIX>_TARGETS` on every artifact, `pcrec_memfn_policy`/bit 0 retired; abi 97 -> 98 jointly with the kit's U2 (merged alone, twice); spec match_api §6.3.10¶14-15/§10.7¶4, tuning §2.43, cli §1.24¶3; S1864 retired, S1870-S1872 new; movers proof `u3tgt_movers.py`
- `u2_report.md` — [XARCH-DEV] memfn target seam unit U2, the kit half of R-37 (2026-11-08, lane u2, opus): levels name their `needs`; `mf_art_target` states the target; the `target` gate field admits a level iff the target supplies its needs; the kit text has zero CPU `#if` (one-call selector, `#if`-free level blocks); `MF_SITE_ABI` 25; target features are each target's COMPLETE set, held to gcc both ways; the `MF_TARGET_REQUIRED` switch (0 until the joint U2+U3 merge) refuses unstated arts and policy bit 0; 0 default-flags movers (sample); S2994-S2999 plus the re-aims, S726 declared UNDETECTED; the U3 interface sheet; validation jobs 560-569 written, not queued.
- `u3fix_report.md` — [XARCH-DEV] U3 onto the kit's finished U2 (2026-11-08, lane u3fix, opus): lane/memfn-u2 7fb1fa153 and main 550e23364 merged alone; `MF_TARGET_REQUIRED` 0 -> 1 (no fixture needed moving; finder 3316/0, arms 374/0); 0 movers vs 59846b211 (1,500 patterns x 6 cells); abi 98; FILEPIN 2567ce447; `MF_P_PORTABLE_ONLY` define kept (compose.c's refusal reads it); FINDING simd_floor_check.py never re-aimed (red); six main-u3fix-* jobs queued (the file name was reused by the 2026-12-13 u3fix lane; this report is at `f8cd86c33:docs/dev/lanes/u3fix_report.md`)
- `spanarms4_report.md` — docs/design/span_arms.md rev 2.1 per review 2026-11-08 r3 (L1 readiness) as ruled (2026-11-08, lane spanarms4, sonnet; text only): READY-1 W-T1 under `--memfn=no-fd-pres-pick` + the window condition, READY-2 W-D5 a structural note, READY-3 `WIT` additions in the gate, READY-4 the `-fno-ctx-node` equality named on rows that can fail, READY-5 `dead` > `harness:` > existing why values, READY-6 the D168 addendum's members/widening/bound, READY-7 reader census, READY-8 S-L in L1's gate, READY-9 `look` restores E-5 as E2's plain unit, READY-10 a plant per dead member (W-D1..W-D7); flagged W-T2/W-T3 for the window condition.
- `spanarms6_report.md` — docs/design/span_arms.md rev 2.2 per review 2026-11-08 r4 (L2/L3 readiness) as ruled (2026-11-08, lane spanarms6, opus; design + single-pattern measurement): every finding re-checked (15 HOLD, READY2-1 PARTLY: W-T2/W-T3 cannot fail even under `--memfn=no-fd-pres-pick`, now listing rows + literal answer witnesses W-T2a/W-T3a); the scan member is the KIT's one decision over a stated consumed extent (kit request §8.2 parts A/B); pin reads `cons`; K = `omin + at` of either sign (W-L11, W-L12); A8 admitted at signed K (W-L13, W-L14 the re-entry's reaching witness); L3's sites in A-POSDOM's table shape (§8.1); evidence spanarms6_evidence/.
- `citri3_report.md` — CI triage (2026-11-08, lane citri3, sonnet): run 42530231132 test (1/3) red = test-memfn-targets, the x86-64-v4 cells execute AVX-512 code on a runner without it (SIGILL); K0 merge introduced it; cells now compile everywhere but run only with avx512f (counted skip, floor adjusted).
- `citri4_report.md` — CI triage (2026-11-09, lane citri4, sonnet): run 42542841971 test (3/3) killed at the 65 min step timeout inside test-subst-d27, no red section; slow runner (shard 3 ~1.23x its green wall, same code), not a hang; shards re-balanced from green run 42535444227 (3128 s each) and step timeout 65 -> 75.
- `u3floor_report.md` — [XARCH-DEV] U2+U3 follow-up (2026-11-08, lane u3floor, opus): `make test-memfn-simdfloor` re-aimed for the target seam (per-target population at `-fmemfn-simd=T`, scaffolding lint whose spellings come from the kit's `mf_target_c_of`/`mf_family_c_of` via simd_levels.c, leg (a) retired, (c) one replaced call per SIMD FUNC, per-target/per-level floors, five in-run plants); routing_shape admits the one-call level selector; S724 re-aimed; main-u3floor-sections/-mech queued
- `u3mov_report.md` — [XARCH-DEV] U3 follow-up (2026-11-08, lane u3mov, sonnet): the declared-movers proof (u3tgt_movers.py) repaired for the kit final U2 one-call level selector (83 unpredicted at x86-64-v3, all the removed lower-rung selector arm `return rx_reqrun__w16`); predicts the removal below the lane selector top rung; no answer change (86 comparisons vs python re); full proof unpredicted 0 at both targets.
- `u2fix_report.md` — [XARCH-DEV] unit U2 fix, R-37 (2026-11-08, lane u2fix, sonnet): at MF_TARGET_REQUIRED mf_define refuses any policy bit outside the kit named set MF_P_KIT_NAMED (hex in the message); compose.c no longer names MF_P_PORTABLE_ONLY; S3000 (declared undetected); switch-1 reds identical to u2_report.
- `u2c4_report.md` — [XARCH-DEV] unit U2 C4 + S3000 (R-37, 2026-11-08, lane u2c4, sonnet): the arch-blind 13 FAILs are main's stale allowlist/check against U2's rows (this branch and lane/u3tgt both read green with their own allowlist; one hit left on u3tgt is the u3floor matrix comment); S3000 detector tests/memfn/policy_check.c (kit built -DMF_TARGET_REQUIRED=1, run_finder.sh, floor 4), S3000 now DETECTED
- `u2rev_report.md` — review 2026-11-08 r5 xarch FIX-NOW, the kit half (2026-11-08, lane u2rev, opus): X-1 headers become `mf_includes` facts (`MF_INC_LEVEL_W16/W32`, `mf_include_c`, `memfn/src/includes_c.def`), the kit writes no `#include`, the host places them at file scope ahead of the region (consumer-TU witness 4 red on u3tgt, 4 green on the preview); X-5 `MF_TARGET_REQUIRED` deleted (refusals unconditional) and `mf_art_begin`'s art-level policy dropped; X-3 S2997 retired; SEAM-5 the find-any kernel refuses an unbracketed sink and reports `includes`; `MF_SITE_ABI` 26; 0 default-flags movers, -fmemfn-simd movers header lines only; S3001-S3004; what u3crit must read; sheet rev 1.2; jobs 560-569 refreshed.
- `u2house_report.md` — review 2026-11-08 r5 xarch HOUSE-6/7/8 (2026-11-08, lane u2house, sonnet): every `gate_in` initializer in memfn/src designated (13 sites), formhash.c entry-table comment rewrapped, fields.def comment that the NO_<level> classes are positional after SIZE; -Werror clean, formhash.o .text identical, the other five differ only in zero-init scheduling; run_arch_blind has 7 pre-existing S3001-S3004 failures.
- `u3crit_report.md` — [XARCH-DEV] U2+U3 review 2026-11-08-r5-xarch, the pcrec FIX-NOW half (2026-11-08, lane u3crit, opus): the region holds no #include (X-1, X-2): a guarded TARGET HEADERS mark ahead of the open, rendered at the finishing pass with the kit's includes facts (mf_include_c) and a compound part's <string.h>; 4 consumer-TU cells green; target derived once onto the Ctx; one region close + open-region alarm; family compare by name; per-target guarded arms, S1885/S1895; spec §6.3.10/§2.43/§8.3; kit lane/memfn-u2 merged twice (bc05bbd6c, 43ea5eedd); default artifacts byte-identical to u3tgt, -fmemfn-simd movers header lines only (49 DFA + 24 VM per target).
- `u3d27_report.md` — [XARCH-DEV] U3, the D27 region suite landed (2026-11-09, lane u3d27, opus): tests/memfn/d27_region/ as `make test-memfn-d27region` (8,154 checks + a self-checked control; F2's expectation now the VM frame-size refusal, ¶4's identity admits a moved header, both manager-ruled); F1 fixed: pcrec's own `#include` lines inside the region (a compound part's, `--emit-main`'s, a `--trace` VM's) are held behind a mark every length decision skips and placed once ahead of the region by the one helper (`pcrec_emit_include_line`, `PcrecPartFacts.string_h` retired); run_targets 4b F1 cells, S1896-S1899, S1685 re-aimed; spec F2/S1 S2 S3 S4 S5 S8; abi 98; movers vs 825d87aae: header lines only.
- `u3lint_report.md` — [XARCH-DEV] U3 follow-up (2026-11-09, lane u3lint, sonnet): three test-codegen lints on lane/u3d27 fixed (K35 LC_ALL=C sort in run_targets.sh, TT-9 run_d27_region.sh excluded as NO-C-RUN, SABANCHOR S1685 re-anchored and S1895 SAB_COUNT 2); test-codegen green, d27region 8154/0.
- `u3mech_report.md` — [XARCH-DEV] U3 follow-up (2026-11-09, lane u3mech, sonnet): mech rows S1870 and S1895 scored ANOMALY because their detector artifacts fail to compile by design; re-declared `SAB_EXPECT=COMPILE-CATCH` (plants unchanged); anchors and test-codegen green; mech verdict OWED (main-u3mech-mech).
- `u3mt_report.md` — [XARCH-DEV] U3 follow-up (2026-11-09, lane u3mt, sonnet): make test red in test-resource, test-cpset-structure, test-memfn-arch on the joint landing; first two = +34 bytes/artifact (the new `#define RX_TARGETS "none:generic"` line, abi 98), re-pinned/re-recorded; third reworded (held_marks_bytes helper); make test OWED (main-u3mt-maketest).
- `u3aside_report.md` — [XARCH-DEV] U3 follow-up (2026-11-09, lane u3aside, sonnet): emit_sweep's target set-aside covers the header lines the target places ahead of its region (R1) via tests/memfn/target_text.py (target_table, same_but_target, an empty `=`-arm now refused); arm start -fmemfn-simd=x86-64 MOVERS 53/24/44/17 -> 0, rc=0; strict and test-codegen green.
- `simdskip_report.md` — [XARCH-DEV] U3 follow-up (2026-11-09, lane simdskip, sonnet): one rule in run_g2_simd.py and run_targets.sh, a target whose fact checks failed is not compiled (skip counted and printed, a skip with no fact failure is a FAIL); S722 g2simd 19/1612, S725 g2simd 2/1611 + memfntargets 2/0, S3002 g2simd 2/1570, no compiler error in any log; unplanted 1638/0 and 42/0.
- `s2977fix_report.md` — S2977 re-declared (2026-11-09, lane s2977fix, sonnet): the entries' region-text check (targets_check.c, "its region pushes its needs for gcc and clang, no arch=") catches the missing gcc target pragma, the compile cells being skipped; row is `SAB_EXPECT=DETECTED`; the single-row matrix run is OWED (box lock yielding to queue jobs).
- `sae1_report.md` — [REQ-EMPTYCAT] span arms unit E1 (2026-11-09, lane sae1, opus): T2 row 1 built as the first-match `rb_rep_rows` table in req.c (a width-0 repeat is the unit at m = 0, the body's value at m >= 1, `all` true); the walk-parameter table `ReqWalkParams` + `src/facts/walk_arms.def` (arm `empty`), the test-only `--harness=restore=` lever and the `harness:<arm>` listing token (facts_listing.md §4.1.3¶4a); witnesses tests/litscan/spanarms.rxt (W-R4, S-g respelled), S1905-S1908; census/identity tooling (census_e1.py, ident_check.py, emit_sweep --movers-out); flagged: T2's `all` moves E-4's `(?:\b)+` under E1; gates OWED (main-sae1-*).
- `sae2_report.md` — [REQ-EMPTYCAT] span arms unit E2 (2026-11-09, lane sae2, opus): T3 built as the first-match `rb_zero_rows` table in req.c (E-1 `A_EMPTY`, taken from stage 2a by ruling R1, under arm `empty`; E-4 and E-5 as the plain unit under the new arm `zero`): every node that consumes nothing is CAT's unit; desc.c `zero` (an inexact width-0 group); match_api §6.3.7¶6 / tuning §2.28¶1 state the run attempt-relative (R3, `\K`); witnesses in tests/litscan/spanarms.rxt (S-L, W-E3, S-g at E2's site), S1925-S1929; census_e2.py (per producer kind, R-span movers via mk_rtrace.sh); gates OWED (main-sae2-*), axes held per R-AXES.
- `sae1fix_report.md` (2026-11-09, lane sae1fix, sonnet): the ruled FIX-NOW set of the E1 code review (2026-11-09-r3-sae1): the restore lever reaches compound parts (`PcrecMeasInherit.walk_arms`), the m>=1 piece description, the T2 loop bound, the req.c comments, the tuning §2.28¶3 and facts_listing §4.1.3¶4a hunks, the lever's error text, `[facts-arm]` artifact/utf8/m>=1/split cells, sabotage S1909 and S1910; gates re-queued as main-sae1-{ident,axes,mech}-2.
- `sae1tri_report.md` (2026-11-09, lane sae1tri, sonnet): triage of E1 identity job main-sae1-ident-2 RED: ident_check was clean (0 unexplained); verdict flagged the job's own `emit_sweep rc=1` / `DONE rc=1` echoes (job defect); re-queued as main-sae1-ident-3 with the lines reworded.
- `sae2fix_report.md` (2026-11-09, lane sae2fix, sonnet): merged lane/sae1 into sae2 (conflicts in req.c, facts_listing 4.1.3 para 4a, src/facts/CLAUDE.md, this index), then the ruled FIX-NOW set of the E2 review (2026-11-09-r4-sae2): REQ_BYTE = a byte every successful attempt consumes across the contract family, T3 rows carry their own description, stale comments, a `zero` split-part cell, the empty-engine manifest pin for `abcd(?:\b)+efgh` (the red test-codegen script); gates re-queued as main-sae2-{census,ident,reach,maketest,mech}-2 and main-sae2-axes.
- `s30amrg_report.md` — 3.0a brought up to main after the U2+U3 landing (2026-11-09, lane s30amrg, opus): merge ba3933ba4 (compose.c define_sel and window.c wf_prepare/wf_plan_site resolved with designated `gate_in`; docs unioned; memfn/tests/NOTES.md born); the support pin's LIBC ledger is D190 (F14); zero bytes vs main cf578177e (G2 window plain+traced, finder hashes; the emit_sweep sample left to identity jobs 501-503 by the kit manager's ruling); jobs 500-509 refreshed (71 identity arms, 21 reach arms, 64 mech rows, cap 7200), not queued.
- `r38s_report.md` — [MEMFN] R-38 interface sheet (2026-11-09, lane r38s, opus, design only): `docs/design/memfn/span_runs_sheet.md` rev 0: the run as ONE uncut presence span in set form, new pure fact-time entry `mf_run_decide` (scan + verified extent), `omin` signed (no kit bound), `head_max` int64 (position-0 K), retired agreement checks with independent controls C1-C4, units K38-1..3, one MF_SITE_ABI event for A+B; six open questions.
- `r38s1_report.md` — [MEMFN] R-38 interface sheet rev 1 (2026-11-09, lane r38s1, design only): `docs/design/memfn/span_runs_sheet.md` rev 1 applies review 2026-11-09 r2 r38s as ruled: the reply rides `mf_ask`'s class (`mf_class.run`) at pre-check site construction in src/gen (no new entry); the earned skip is pcrec's on SUFFICIENT + OUTPUTS-DETERMINED + the whole verified extent; controls with reaching witnesses; new K38-2a (G2 presence family + probe lever); K38-2 a pcrec abi event with four counted populations; Q1-Q6 RULED, Q7 open.
- `r38s11_report.md` — [MEMFN] R-38 interface sheet rev 1.1 (2026-11-09, lane r38s11, doc only): `docs/design/memfn/span_runs_sheet.md` applies re-check review 2026-11-09 r6 r38s2 as ruled: F-A..F-O (F-G as PLAN P5), Q7 RULED (`@` of REQ_RUN a first-match table; `req_run` retires into `req_whole_run`), run pin RULED (whole run clipped to the k-set walk; `pcrec_run_pin`'s rate pick a third decider; placement-only pin P6).
- `r38s12_report.md` — [MEMFN] R-38 interface sheet rev 1.2 (2026-11-09, lane r38s12, doc only): `docs/design/memfn/span_runs_sheet.md` applies diff check r7 r38s11 as ruled: `w` defined and the clipped run's residual `dominated` -> `emitted` flip counted as population 4; C1's near-miss precondition; `req_handoff_k`/`emit_req_handoff_rest` fates; RQ-2 ranking source recommended (from `run_decide`); two off-by-one cites.
- `k381_report.md` — [MEMFN] R-38 K38-1, ONE run decision inside the kit (2026-11-10, lane k381, opus; no seam move, zero bytes): presence.c `kit_run_decide` (scan + verified stretch, the incumbent rule) asked by P3 and the twin's mass, fd_pres's P0/P9 keep, window.c's verify-YES member and RQ-2 ranking (option A); `kit_run_member` gains a tie argument, called only by it and the verify-NO prefilter member; decider_census.py section D (RUN CALLERS, exact, two plants) and tests/memfn/run_decide_check.c (per-reader, 11 cases); S1095/S1096 re-aimed, S1107 kept, S3005/S3006 new; finding: A-mass's in-stretch stop is not a reader (C-pin de-pins under a run-decision-only tie); jobs 510-519 dry-run, not queued.
- `k382a_report.md` — [MEMFN] R-38 K38-2a (2026-11-10, lane k382a, opus; zero bytes, MF_SITE_ABI 26): the in-run stop (window.c `a_mass_choose`) a counted reader of `kit_run_decide`; the test-only lever `run-tie-left` (`kit_run_opts_of`, TIE row `T_RUN_LEFT`; pcrec `--harness=run-tie-left`); G2's PRESENCE family (`memfn/tests/run_g2_pres.sh`, run_g2.sh 4p: generated pre-check sites on P0/P2/P3/P9 x 3 targets x lever, C2's text classifier, lever witnesses, layouts U/L/A, the occurrence oracle's records; oracle OWED to k382o); plants S3007 (A) S3008 (B, the oracle's, OWED) S3009 (C), mech arm `g2pres`; S1095/S3006 re-anchored; gate jobs 540-549 not queued.
- `k382afix_report.md` — [MEMFN] R-38 K38-2a, code review 2026-11-10 r2 k382a's FIX-NOW set (2026-11-10, lane k382afix, opus; test-side, zero bytes): G2 presence records at the CALLER boundary (ORC-1, plant S3010 RED, green before), per-bit near-misses in EXTENT/SOUND/uses (FAM-3, plant S3011), an absent oracle a FAIL (ORC-2), S3012 the in-run stop's filter (FAM-5) + decider_census D's limit, g_active reset (ORC-4), EMIT-2/FAM-1/FAM-4 texts, FAM-2/ORC-3/EMIT-3 as sheet §5 K38-2 PLAN; plant-mode `cp -rL`; gate jobs 550-559 (kit-k382b-*) dry-run, not queued.
- `sar1_report.md` — [REPEAT-RUN] span arms unit R1 (2026-11-09, lane sar1, opus): T2 rows 2-3 as rows of E1's first-match `rb_rep_rows` (an exact repeat is `X^c`, a variable one `X^c · gap` for head/best and `gap · X^c` for the tail, c = min(m, storage-bound saturation), width always exact); `pcrec_pd_pow` (pieces of `X{m}` only); restore arm `rep` (walk_arms.def); witnesses W-R1..W-R6 in spanarms.rxt, [facts-rep], sabotage S1915-S1921; S463 and the handoff-reach entry witness re-aimed; census_r1.py (repeats spelled as copies); gates queued as main-sar1-*, axes held by R-AXES.
- `sar1fix_report.md` — [REPEAT-RUN] span arms R1 review fixes (2026-11-09, lane sar1fix, opus): merged lane/sae1 into lane/sar1; review 2026-11-09-r5-sar1 FIX-NOW set: the run choice `rn_choice_rows` (information, the byte-rate's rarer scan member, nearer offset, content order; no choice by argument order), `req_whole_run` relabelled DERIVED (rulings R1), SLOT-1/2/4, CONTRACT-1/2, CHECK-1..4 (S1922, S1923, `handoff_vm.rxt` entry block, S1919 DFA reach); `A{33}x` +86% on English text left to the run-locator pricing PLAN row; `tiecensus.py` evidence; gates main-sar1-*-2 OWED
- `sar1mrg_report.md` — span arms R1 merged onto main's E1+E2 (2026-11-10, lane sar1mrg, opus): one `rb_row_into` dispatch (const `RbWalk*`; T3 `rb_zero_rows` for TEXT ZERO, T2 `rb_rep_rows` from the `A_REP` arm), walk arms empty/zero/rep, specs state all three units; re-pinned facts-arm cells (tie rule on E2 cells), rxtsource 318/6479/76520, startset spanarms rows unioned, k50 `\Gcat\Kdog` retired; per-unit EXACT identity pairs A-D (a tie-neutral probe, since R1's tie rule has no arm) and census/ident/maketest/axes/mech queued OWED.
- `docfmt_report.md` — [doc format] index + details format design for decisions/plan/known issues (2026-11-10, lane docfmt, opus): census, one format + `scripts/entry` + plan_lint folded into doc_lint, size targets, migration M0-M13; design only (docs/design/doc_index_format.md rev 0).
- `docfmt1_report.md` — [doc format] rev 1 of docs/design/doc_index_format.md with the owner's answers (2026-11-10, lane docfmt1, opus): leveled accessor `scripts/entry` (levels 0/1/2, item grep, `--work` view) over one profile table, soft file caps with a gestalt `docs:` line, opus statement writers + opus critic, known issues unit 3, kit proposal §8; one new question (line limits hard or soft); design only.
- `docfmt2_report.md` — [DOC-INDEX] rev 2 of docs/design/doc_index_format.md (+ appendix) applying review 2026-11-10-r1-docfmt as ruled (2026-11-10, lane docfmt2, opus): addendum owner table + independent control, G4 cite resolver, inbound pass and seven critic questions, rulings lists, lint section born in T1, order T1 -> 1 -> 1.S -> T2 -> 2; filed [DOC-INDEX] and D192.
- `docfmt3_report.md` — [DOC-INDEX] rev 3 of docs/design/doc_index_format.md (+ appendix) applying re-check 2026-11-10-r2-docfmt2 as ruled (2026-11-10, lane docfmt3, opus): every-line addendum scan + marker rule (193 markers), per-extent control with plants P1-P21, derived addendum headings, cite-to-id by named id/content anchor, dangling baseline, hooks in the common git dir, ratchet baseline, T1 gestalt row + plants J1-J10; D192 item 7 (owner: decisions index at wake, plan index on first need); [CITE-FORMS] filed
- `dix10_report.md` — [DOC-INDEX] unit 1.0 (2026-11-10, lane dix10, opus): `scripts/doc_census.py` (193 markers / 57 mentions, gates a/b/c, P20), the decisions addendum owner table `docs/dev/doc_index/decisions_owners.tsv` + 41 hand rulings (D89 a2-a4 in D94; D81 abi reset; D76 date), `scripts/doc_control.py` (per-extent clauses i-vi, plants P1-P21 red, correct toy green, witnesses), `tests/doc_lint/run_doc_index.sh`; doc_cites.py owed.
- `dixt1_report.md` — [DOC-INDEX] T1 built (2026-11-10, lane dixt1, sonnet): `scripts/entry` (levels 0/1/2, routing, item grep, `--work`, `--rev`, `--over-cap`, `--selftest`), `scripts/doc_profiles.py` (the one profile table), the gestalt `docs` row, PL18, `make test-doc-lint`, docs/dev/doc_format.md; J1-J10 each red before its fix.
- `condsurv_report.md` — [COND-FAMILY] master row + survey (2026-11-10, lane condsurv, opus; design/survey only, no build): `docs/design/cond_family.md` rev 0, 17 PCRE2 + 11 pcrec members (on no row before: script runs, scan_substring, pattern-variable and template set-tests), 12 machinery rows, common elements (condition node, name table, ONE checker product with (start, read) rows, VM-drives/DFA-checks), first piece = the checker product for capture-free lookarounds; two pcre2-reader notes (script-run-evaluation, dfa-matcher-conditions); evidence condsurv_evidence/.
- `cloudres_facts.md` — [CLOUD-SUITE] research facts (2026-11-10, lane cloudres): battery stages and commands, mech/axes/san shapes, CI as it stands (shard runtimes vs the 75-min step limit), runner vs box environment, host tools. Facts only; input to clouda.
- `clouda_report.md` — [CLOUD-SUITE] piece A (2026-11-10, lane clouda, sonnet): `.github/workflows/cloud-test.yml` (push of cloud/OWNER/KIND/NAME runs the CI shard jobs + one gathered verdict), `tests/ci/cloud_gather.sh` (+ test), `scripts/cloudrun` (push, ledger, prune; never waits), queuewatch's CLOUD-DONE event (+ queuemon row).
- `vlbrev5_report.md` — [VLOOKBEHIND] stage 2 design rev 5 (2026-11-10, lane vlbrev5, opus; design text only): review 2026-11-10 r3 vlb2 applied with its rulings — one group width column in callgraph (calls + references, lexical bound under `{0}`), lookbehind-scoped walk, shape-5 split, 47-row acceptance table, gates/sabotage SV1-SV11, units V1-V7; `docs/design/vlb_d27_extract.md`; drafted K140, plan-row note and [REF-WINDOW]; evidence `vlbrev5_evidence/`.
- `vlbrev51_report.md` — [VLOOKBEHIND] stage 2 design rev 5.1 (2026-11-10, lane vlbrev51, opus; design text only): review 2026-11-10 r5 vlb3 applied with its rulings — DEFINE definition-only mark (G1), one rule table in HEAD's control flow with the emptiness drill (G2/G3), ceiling-under-`{0}` stated divergence (G4), post-order judging (G7), re-entry sentence (G9), one callgraph table keyed by group number with the `cwmin` fixpoint retired (G11), `--count-groups` runs the checks (G14); `vlb_d27_extract.md` re-cut; drafted K141/K142, K140 widening, [BRANCH-RESET] and verbs notes; evidence `vlbrev51_evidence/`.
- `vlbrev52_report.md` — [VLOOKBEHIND] stage 2 design rev 5.2 (2026-11-10, lane vlbrev52, opus; design text only): readiness review 2026-11-10 r6 vlb4 applied with its rulings — a written-order judging walk replaces post-order (RDY-1), lookbehinds nested in lookaheads close cycles (RDY-3), the clamp at `PCREC_W_UNBOUNDED − 1` in the lookbehind entries (RDY-2), RDY-4..11; one critic diff check (DC-1..9 applied); found the PCRE2 DEFINE-in-lookbehind bug; drafted K143, merged K141, an upstream issue; `vlb_d27_extract.md` re-cut; evidence `vlbrev52_evidence/`.
- `ucpu3b_report.md` + `ucpu3b_evidence/` — [UCP] U3 the island DFA built as a capability route (2026-11-10, lane ucpu3b, opus): character-stepped NFA/DFA, selection row `island`, `RX_DFA_SCAN "island"`, UCP `\b`/`\B` and wide sets under utf8 build; twin set 0/280,512 vs libpcre2 10.46; abi 98 unmoved; gates queued 430-433, D134 measurement/card/sabotage rows OWED.
- `ucpu3fix_report.md` — review 2026-11-10 r4 ucpu3 FIX-NOW items on [UCP] U3 (2026-11-10, lane ucpu3fix, opus): char-step names (D174), refusals under every engine with `(?aW)` as the way out, leftmost offsets, `RX_DFA_START "reverse-pass"`, the general table pool `src/gen/tblpool.c` (char-step adopted; byte machines filed as an abi event), `$_decode_back` seam entry, the UCP route table and `PCREC_UCP_NARROW_MAX_INTERVALS` retired, edge-block/`mg`/ill-formed corpus with named divergences, `run_charstep_tests.sh` (route pin + MIU verifier), mech S3030-S3035; drafts of D130/D134/D58 addenda, a known_issues row and PLAN rows.
- `ucfix_report.md` — landing of lane/ucpu3fix onto main + the cloudtri fix (2026-11-11, lane ucfix, sonnet): rxtsource census re-pin +2/+29/+8711, char-step / decode_back witnesses, sabotage rows S1152/S1176/S222/S440 re-anchored.
- `cloudc_report.md` — [CLOUD-SUITE] piece C (2026-11-11, lane cloudc, sonnet): kinds `axes`, `ubsan`, `asan` as rows (population column), `AXES_PLAN=1` in run_axes.sh, shard tables + `cloud_units_plan.py`, shard wrappers, population checks with selftests, failing lines in the gathered verdict.
- `reweigh_report.md` — [CLOUD-SUITE] reweigh (2026-11-11, lane reweigh, sonnet): per-unit shard timing record (`units.tsv`, `wall_s`), `cloud_measure.py` + committed `measured_KIND.tsv`, table-driven `make cloud-reweight` (kinds-table `reweigh` column), the REWEIGHT-DUE verdict trigger; first reweigh of all four kinds (test 1282 -> 1216 s, axes 3826 -> 3102 s, san 12 -> 4 shards).
- `r39_report.md` — [MEMFN] R-39 g2 shard selector (2026-11-11, lane r39, sonnet; kit tests only, no pcrec-side edit): `memfn/tests/run_g2.sh --quick --part K/N` over 24 units (`g2_units.tsv`, declared weights, greedy deal), `g2_parts.py gather` = exact-population check + section 4b (a)-(e) over the parts + totals, 15 plants in `g2_parts_selftest.sh`; N=4 balanced by weight 250-253 of 1006; gate jobs 590-592 prepared, full-size walls OWED to 591.
- `k382_report.md` — [MEMFN] R-38 K38-2, the SEAM EVENT (2026-11-11, lane k382, opus; pcrec abi 99 -> 100, re-bumped 100 -> 101 over main's pffix by k382m, MF_SITE_ABI 27 / MF_CLASS_V 9): the necessary run stated uncut in set form, the kit derives the ONE run part from it and its decision (`mf_class.run`, mode table `fd_run_modes`), signed omin/K, twin at max(K,0) over the reply; pcrec cuts no window, `<p>_reqrun_whole`/R-30 led compare/`pres-window` gone, REQ_RUN the whole run with a first-match `@` table; G2 presence family on the seam form (W-L1, W-K1..W-K4b, FAM-2, ORC-3, S3060-S3064); mover census `k382_evidence/census.py` (+ the cover-row defect it found); fates (S278 kept re-aimed, 7 retired), S3042; gate jobs 600-609 not queued.
- `k382fix_report.md` — [MEMFN] R-38 K38-2, code review 2026-11-11 r1 k382's ruled findings F1-F19 (2026-11-11, lane k382fix, opus; abi stays 100): run dominance reads the kit's run reply (F2; P4f flips reverted), one run floor `kit_run_floor` + G2 generic pass (F1), `req_run`/`req_run_maxoff` rows retired (F5), cover `@` from the find (F3), REQ_BYTE the fact (F10), explicit run modes (F12), run-link member 0 (F13), F14/F16 controls (W-K1b), spec F2/F5/F6; rows S3043-S3048, re-aims S299/S1908/S3042/S3061/S453; census GREEN; gate jobs 600-609 re-pointed, not queued.
- `k382m_report.md` — [MEMFN] R-38 K38-2 brought up to date with main e889ba64c (2026-11-12, lane k382m, opus; pcrec abi re-bumped 100 -> 101 over [PFFIX]): the merge, readers by grep, the census re-based and fixed (x-arms predict from BASE's facts under the arm's own flags), the cloud reds sorted stale base vs K38-2 and the K38-2 reader moves the sheet's §4.3 declared done, gate jobs 600-609 re-pointed.
- `k382c2b_report.md` — [MEMFN] R-38 K38-2's findings reader c2b settled (2026-11-12, lane k382c2b, opus; ruling (A)): c2a/c2b read `REQ_RUN`'s `@` table rows 1/2 (`_reqrun` block or not), witnesses re-pinned (w-c2b now run-pinned `[a-z]abcdefghijkl\d+`), disjointness plants, spec findings §4; the adversarial census regeneration queued as job 591-kit-k382c2b-gen2.
- `k382cen_report.md` — [MEMFN] R-38 K38-2 census fix after gate 601 went red on 91 rows (2026-11-12, lane k382cen, opus): the P2s cover rule reads the find's OFFSET against BASE's `req_run_maxoff` (byte value alone no longer refuses), the find reader widened to every kit E-find form by grep (window.c B-memchr/B-pair/B-walk/B-fn, ofsskip.c bodies), `/abcd[xy]/user` ruled explained (find at +6 outside the run 0..4), `--control plant-in-run` non-vacuity, run-pinned refused before cover.
- `k382mech_report.md` — [MEMFN] R-38 K38-2, the three sabotage rows mech 607 shard 1 read red (2026-11-12, lane k382mech, opus): S448 re-anchored (`r->whole_len`; the plant now moves only the OfsTest record's readers, REQ_WHY dominated, detector reqcube_check.py check 6), S526 BUILD-REFUSED (emit_dfa.c's `PCREC_MAX_REQ_RUN_SCAN <= MF_WSPAN_POS` assert), S461 re-aimed to pcrec's own pick (REQ_BYTE, run_prechecks.sh `[5.11c]`); job 598 queued, verdict owed.
- `k382cm_report.md` — [MEMFN] R-38 K38-2 against cloud mech run 43239936557 (2026-11-12, lane k382cm, opus): mech shard table regenerated by cloud_units_plan.py (retired S449/S1543-S1548 out, new rows in; 1244 ids), S446/S1917/S1906/S1930 reaches re-aimed (REQ_RUN's `@` optional, match_api §6.3.7¶7 row 3), S3006 re-planted on the 4-field mf_run_reply; job 599 queued, verdict owed.
- `k382cm2_report.md` — [MEMFN] R-38 K38-2 against cloud mech run 43261368093 (2026-11-12, lane k382cm2, opus): S278's K38-2 plant was dead (a second P0 row after the real one in finder.c `fd_run_modes[]`, first match); kept and re-planted on P0's own row (WINDOW), sheet §5 FATE note; box never ran S278 at K38-2 (608/609 cancelled); shard 11 = S517 (already fixed); job kit-k382cm2-rows and 7 shards owed.
- `k382n_report.md` — [MEMFN] R-38 K38-2 brought up to date with main 51481d1b3 (2026-11-12, lane k382n, opus; pcrec abi re-bumped 103 -> 104 over [S1], 101 unused): the merge (10 conflicts), readers by grep, FILEPIN self-pin a08b3160d, mech/axes shard tables re-derived by cloud-reweight, S1909's stale reach re-aimed to the @-less restored run, census sample GREEN 0 unexplained vs BASE 51481d1b3, gate jobs 600-606 re-pointed and 607-609 dropped.
- `pffix_report.md` — the `-fprefilter` axis's three lost-other rows fixed at both causes (2026-11-11, lane pffix, opus): an accept-free DFA machine is the empty engine on both routes (`dfa_accepts_nowhere`, abi 99 -> 100, 18 corpus patterns join the empty bucket), and a generated-C compile failure is a named axes red (RXTDUMP `CCFAIL` rows).
- `reqlast_report.md` — [REQ-PAST-LAST] facts and census (2026-11-12, lane reqlast, sonnet; no code): no route stops past the last occurrence of an unbounded required run (both handoff rows need a finite K); 250 of 5,023 corpus patterns could use the stop; build = the handoff-attempts row with the jump dropped.
- `kclose4_report.md` — R-13a variant TAG-floor drops explained (2026-11-12, lane kclose4, opus): job 580 BASE dc1988069 vs tip read identical a/b, so the floors were stale on main (cause (i)); lowsize/lowboth falls are lowered-cap refusals (`no-linked-call`/`yes-collapsed` -> `no-size-cap`); emit_sweep VARIANT_PINS byte cells re-pinned from the 580 pins (utf8 untouched).
- `gesttest_report.md` — tooling (2026-11-12, lane gesttest, sonnet): `scripts/tests/gestalt.test` brought up to gestalt's current `open` row (started rows idle > 7d, oldest named; raw count only past 25) and the owner-only context row (> 80%); 76/3 -> 87/0.
- `gestpoll_report.md` — tooling (2026-11-12, lane gestpoll, sonnet): gestalt `pollers` row flags >= 2 live copies of the same background `until/while ... sleep` shell loop (pids + oldest age, from fake-able /proc); gestalt.test 93 -> 98/0 incl. a grouping-drop plant.
- `mechfast_report.md` — [CLOUD-SUITE] faster cloud mech runs (2026-11-12, lane mechfast, sonnet): baseline run 43261368093 (wall 3h10m: 35 min queue + 137 min slowest shard, setup 22-30 s/shard), mech re-split from measured times (4 rows still estimated), 90 shards over-split at max_parallel 30 (predicted 83 min vs 137), and `scripts/cloudrun --kind mechrows --rows ID,ID` for named-row re-runs.
- `xarchfix_report.md` — kit check (2026-11-12, lane xarchfix, opus): memfn/tests/check_targets.sh's needs-suffice cell reports a missed level as a check MISMATCH in words (compiler output in a kept scratch file, no-helper via a marker file), never a compiler `error:` line or generated `#error` on its output, so [MECH-NOCOMPILE] scores the catches DETECTED; S726 back from COMPILE-CATCH to DETECTED; row job 589-kit-xarchfix-rows GREEN (18 memfntargets rows as declared, 0 anomalies).
- `nevermatch_report.md` — [NEVER-MATCH] beyond pffix (2026-11-12, lane nevermatch, opus): a VM hybrid whose prefilter machines admit no match is the DFA empty artifact under `--engine=auto` (16 corpus patterns, abi 100 -> 102), fact `never_matches`; the MRL ceiling is not a proof (saturation), dead VM branches 0 at top level.
- `nmfix_report.md` — witnesses re-aimed after [NEVER-MATCH] (2026-11-12, lane nmfix, sonnet): cloud run 43250434663 reds on 3 shards (assertions STRATS, ucp route manifest, fallback-table seq/rec witnesses) were patterns that can no longer reach their site; test files only.
- `minw_report.md` — [FIND-MINW] part A (2026-11-12, lane minw, opus): searches stop where fewer bytes remain than every match needs (WIDTH row `min-width` on every route; DFA unanchored entry + skip landing, VM entry + attempt bound; abi 100 -> 103; `--harness=no-min-width` inverse lever; tuning.md §2.55), and part B's draft kit request (R-40: a per-site "bytes a useful candidate needs" fact).
- `minwfix_report.md` — [FIND-MINW] landing fix (2026-11-12, lane minwfix, sonnet): triage of lane minw's red cloud run 43251014331 (3 shards, all pins/witnesses the width stop moved: lowsize cap 31815 -> 31920 in prefilter and fallback-table, prechecks 1.1b/1.2 re-aimed to the anchored attempt_max).
- `s1land_report.md` — [S1] landing (2026-11-12, lane s1land, sonnet): lane/nevermatch + lane/minw merged onto main 3b52b096d, abi 100 -> 103 (101/102 unused), recidentity re-pinned to 06699f615; conflicts were numbers and lists only.
- `dfacap_report.md` — [ENG-TDFA] research, captures without the VM (2026-11-12, lane dfacap, opus; research only, no build): `docs/design/dfa_captures_research.md` + `docs/design/dfa_captures/` census. 815 of 2,353 VM rows (bench 22 of 62) are on the VM for captures alone; +43 with a capture-free lookaround; 88 capture-inside-lookaround and ~940 other-cause rows stay VM. Leftmost-first tagged DFA = D3's priority construction + per-thread tag maps (INFERRED); one-pass/tag-determinism/full TDFA are admission levels of one construction; staged path 0-4, Stage 0 on [CAPTURES-DFA-MB]'s trigger, checker product first.
- `oracle49_report.md` — [ORACLE-UPGRADE] make test against the PCRE2 10.49 oracle build queued (2026-11-12, lane oracle49, sonnet): job `300-main-oracle49-maketest` (starts 01:00), asserts resolver = 10.49 before and after; no test-code change needed (PKG_CONFIG_PATH + LD_LIBRARY_PATH); disposition rules for diffs vs the 10.46 baseline.
- `upwatch_report.md` — [PCRE2-DEFLB] recorded as U26 (reported upstream #1072, 2026-11-12) + `scripts/upstream_watch` and `docs/dev/upstream_tracked.tsv` (daily follow-up of issues we filed) + a once-a-day `upstream` row in gestalt (2026-11-12, lane upwatch, sonnet).
- `capspike_report.md` — [ENG-TDFA] tagged-DFA captures spike (2026-11-12, lane capspike, opus; study only, `studies/dfacap_spike/`): Python leftmost-first TDFA, 70 hard cases (lazy, K18 empty iterations, last-iteration, bounded, anchors, one-byte context assertions) PASS vs libpcre2 10.46; 730/815 captures-only rows admitted, 751,945 subjects, 0 mismatches five ways (incl. pcrec VM); fixed-offset classes + union-find colouring make every anchored machine copy-free (84% register-free, max 6 registers).
- `flagprep_report.md` — [FLAG-DEMOTE] groundwork (2026-11-12, lane flagprep, sonnet; design map only, no build go): `docs/design/flag_demote_map.md` — internal deny word (tagged keys + `Ctx.xdeny`, one accessor), per-flag site list for the 20 + the alias drop, commit order, bench inbox draft; findings: compound parts drop the lever, no abi bump expected, the lever fence and pcrec-bench (DENY_FLAGS, selfcheck, list_axes.tsv) are contract breaks needing rulings.
- `s2prep_report.md` — [RUN-POS-SET] stage 3 + R-38 Part D readiness for set S2 (2026-11-12, lane s2prep, opus; readiness only, no build): memo `docs/design/run_pos_set_stage3_readiness.md`. K38-2 already carries the run in set form (no new seam field) but three kit sites assume one member or a two-member cube (Part D needs a kit build, one landing); stage 3 needs 2a's ALT row (1) to pass through non-product alternations; the superseded cap moves every class in every encoding (census first); draft build brief + kit request text; 7 questions with leanings.
- `or49disp_report.md` — [ORACLE-UPGRADE] disposition of the 5 make-test reds against PCRE2 10.49 (2026-11-12, lane or49disp, sonnet): registry = missing 10.49 PC-3 floor (155338, applied); uprops d27 + ucp (38 cells) = Unicode 16 vs 17 (new letters, Extended_Pictographic drops U+1F000..1F003); subst/d27 = 10.49 changes (`\K`-via-recursion now -75, `\G` global follows Perl, ill-formed advance, `$+`) plus one candidate PCRE2 bug (final empty match lost after a trailing ill-formed unit); 7 rulings, CI pin cannot move alone.
- `upbug27_report.md` — is the lost final empty match after a trailing ill-formed unit under MATCH_INVALID_UTF a PCRE2 bug? (2026-11-12, lane upbug27, sonnet): verdict BUG, unreported; not #945 (JIT-only) — `pcre2_match` itself (10.46 = 10.49) cannot find an end-of-subject match (`\z`, `$`, NOTEMPTY_ATSTART `x*`) past a trailing ill-formed unit, exposed since 10.47 by `pcre2_next_match`; issue drafted (upbug27_issue.md), row U27.
- `k382land_report.md` — landing of the kit's R-38 K38-2 (lane k382land, 2026-11-12, sonnet): lane/memfn-k382 merged clean as 7c16349d7 (abi 104), identity-gate FILEPIN re-pinned, strict green after a stale-libpcrec.a rebuild; mech row S708 re-aimed (padding useless behind the [S1] min-width stop; appended `|q` width-1-alternative blocks) and DETECTED; rxtsource pins moved; make test queued OWED.
- `factdeps_report.md` — [FACT-READS] (proposed) fact-consumer inventory + three-layer check sketch (2026-11-12, lane factdeps, opus; read-only, no build): memo `docs/design/fact_consumers_inventory.md` — 60 consumer functions/95 asks, `cand_nodes[]` as the slot-grain precedent to extend with a facts column, 4 ballast asks behind `used`, 17 orderings (incident 1 is an EMITTED-order defect: move/re-check axis), seam domains (`head_max` takes 2^40), failure modes per incident/layer, two debug run times (compiler refusal; matcher `--harness=verify-proofs` fact/proof checks), 11 units R0-R10.
- `ssfix_report.md` — re-pin of the start-set VM mover manifests for the S708 witness blocks (lane ssfix, 2026-11-12, sonnet): census delta is exactly the `(a)(?:ab){2,}?ac|q` blocks (+1 auto, +2 forced); `make test-startset` green.
- `andspike_report.md` — PCRE2-callout exact-span oracle spike for X & Y and predicates (2026-11-12, lane andspike, opus; study only, `studies/andspike/`): end-callout enumeration + exact-span check on 10.49, two X & Y implementations (enumerate-then-check vs one PCRE2 run with a nested check); 51/51 hand cases, 0 disagreements in 64,200 enumerations vs re / own backtracker / callout-free PCRE2, laws hold except the reported match of X&Y vs Y&X (10.2% differ), predicates 12,400/12,400; NO_AUTO_POSSESS load-bearing, \K not reflected in start_match, COMMIT/SKIP split the two implementations; 8 semantics questions with recommendations; callout corpus ideas (R1).
- `upbug28_report.md` — verdict on the PCRE2 \K / callout start_match report (2026-11-12, lane upbug28, sonnet): reproduced on 10.46 and 10.49 (interpreter), already reported upstream as #1040 and fixed by merged PR #1043 (2026-10-23, after 10.49); STOP RULE, nothing to file.
- `s1design_report.md` — plan_frame.md §5 3.0b and span_runs_sheet.md K38-3 re-based on main 35bee4da9 after K38-2 (2026-11-12, lane s1design, opus; design only, `[s1d]` marks): ASK-2 VOID (req_run_member gone), ASK-6 new (req_run_at's cover-row ask, NONE), MF_SITE_ABI 27 -> 28, MF_CLASS_V 9 unmoved, 3.0b's 19 sabotage rows expected S3078-S3096; K38-3 = per-(level, layout) W-K4 cells read from the kit's target table + the step-back card cell (UNMEASURED), no byte; separable, K38-3 first.
- `s1fix_report.md` — review 2026-11-12 r1 memfn-s1 applied as ruled (all as proposed) to plan_frame.md §5 3.0b and span_runs_sheet.md K38-3/Order (2026-11-12, lane s1fix, opus; design only, `[r1s1 S1-n]` marks): traced purity + window-family passes carry E/E2; ASK-6's refusal loud (main approves at GO) + §7 Q16 general form; successor probe specified (broken since U2, NONE, byte-equal JSONL, `__typeof__` + link-check line, collect.py copied); K38-3 cells count arm entries, W-K4b ASan runner, card at ver 4, family floor rule; shared hands named; 3.0b first, K38-3 in parallel.
- `s1fix2_report.md` — review 2026-11-12 r2 memfn-s1b applied as ruled (all as proposed) to plan_frame.md 3.0b/§2.2/§2.3/§4.2/§7 and span_runs_sheet.md K38-3 (2026-11-12, lane s1fix2, opus; design only, `[r2s1 ID]` marks): traced purity pass held to PURITY_FLOOR + exact per-frame wfE counts; libpcrec_mftrace.a's builder is the Makefile, traced G2 pass green first; ASK-6 plant `call` 0 (row AG or control, main's), fail after `done:`; successor probe's four-file job set; Q16 reworded over ask kinds (3 built members); translate's kit_fail fenced; AF's pinned-stretch path; K38-3 recording-build entry counters (L count-only, A loop on its own stream), asan.log read + oracle as second detector, set writer split by ver + meas_recompute, dim check scoped, exact-0 cells.
- `b30b_report.md` — [MEMFN] plan_frame.md 3.0b (2026-11-12, lane b30b, opus; zero pcrec bytes, MF_SITE_ABI 27 -> 28, MF_CLASS_V 9): `mf_wdecide(art, site, def, call, out)` with `mf_wcall` (NONE/DEFINE/EMIT; UNSTATED refused) and the reply's frame part appended last; the MF_TRACE agreement at every window define (`define_sel`, `wf_agree`); pcrec ASK-1/3/5, ASK-6 loud (a `req_run_at` refusal fails the compile); purity harness 7874 checks + traced counts; G2 framed ask, frame cells/classes, traced window pass; successor census probe `span_pick/probe/`; sabotage rows S3078-S3097, S686 re-aimed; gate job 591-kit-b30b-gate.
- `k383_report.md` — [MEMFN] R-38 K38-3 built (2026-11-12, lane k383, opus + a sonnet card sub-lane; zero movers): the presence family counts arm ENTRIES per (level, layout U/L/A) in the recording build (L count-only, A a count-only loop on its own stream; K38-2 pins unchanged), CELL_FLOORS by the family rule, exact 0 where not admitted, level-list coverage from the kit; W-K4 plants S3098-S3101 (S3100/S3101 under ASan, asan.log read), controls S3102-S3104, mech arm g2pres-asan; card `kit enter_back 4` with plan/est/record/meas_recompute per ver, scoped dim check (S3105); finding: art.py has no step-back artifact, J5 dry run refuses; gate job kit-k383-gate owed.
- `s1fix_report.md` — review r1-s1 FIX-NOW fixes on the landed S1 code (2026-11-12, lane s1fix, sonnet): spec hunks (CONTRACT-1/2, NMSOUND-1), emit-ir wording, pf_close soundness comment, `vm_general_min_width` helper, dead ATTEMPT branch removed, run_prechecks §1.3b + sabotage rows S3070-S3073 (the brief's S1965-S1974 were taken); no artifact byte moved (sweep owed).
- `reqpast_report.md` — [REQ-PAST-LAST] build (2026-11-12, lane reqpast, opus): `req-use` row `handoff-attempts-unbounded`, `handoff-attempts` with K unbounded (no move; the re-entry's miss stops the VM attempt loop past the whole run's last occurrence); stamp RX_REQ_HANDOFF "unbounded"; under -fno-req-handoff; abi 103 -> 105; tuning.md §2.41¶8c; S1955-S1957; DFA route left out (not the same row's form).
- `rpfix_report.md` — review r2-reqpast FIX-NOW items on lane/reqpast (2026-11-12, lane rpfix, sonnet): identity-gate FILEPIN/ABASEPIN re-pinned to abi 105 (CON-1), run_prechecks 5.12b/c admit the unbounded stamp (CHK-4), 5.12l re-ask-kept pin (CHK-1), `b*xx(?=q)` and `a+xyz` re-entry witnesses (CHK-2/3), hybrid decline pin (CHK-5), S3074-S3077; spec wording (EMIT-1, CON-2, TH-1); plan row started in Active (CON-4); no emitted byte moved.
- `rpfix2_report.md` — re-derive three stale sabotage anchors (S463, S470, S471) after the rpfix EMIT-4 round moved their text in `emit_req_handoff_rest` (2026-11-12, lane rpfix2, sonnet): same sites and faults, anchor check 0 stale; test-only change.
- `rpfix3_report.md` — STOPPED (2026-11-12, lane rpfix3, opus): mapping the 2^40 `head_max` to 0 refused. memfn.h declares 0 as "no handoff" (not ASSIGNing), and on an ASSIGN site 0 would state distance 0 (presence.c prices it as free); options (a) state as ON_MISS, (b) kit request for a declared unbounded value (TH-5), (c) interim C10 re-pin; no code change.
- `rpland_report.md` — STOPPED (2026-11-13, lane rpland, sonnet): `git merge main` into lane/rpfix gave 12 conflicts incl. emit_dfa.c vs K38-2 (req_run retired for req_whole_run, round buffer, spec prose); merge aborted, branch unchanged; needs an opus port lane.
- `rpport_report.md` — [REQ-PAST-LAST] ported onto main's K38-2 run API (2026-11-13, lane rpport, opus): lane/rpfix squash-merged and its 12 conflicts resolved on K38-2's vocabulary (whole run, least candidate; bounded branch keeps main's text), abi 104 -> 105, identity self-pin 8942e88d4 (eager facts ask fixed), S463/S693 re-aimed, census 7041/98459; STOP RULE did not fire (candidate semantics keep the stop exact); cloud test/axes/mechrows OWED.
- `pdesign_report.md` — the kit's design for R-38 Part D, wide run positions (2026-11-12, lane pdesign, opus; design only, no build): `docs/design/memfn/part_d.md` rev 1 — scan findable-only (one member or a cube), wide positions verify-only by `kit_set_test`, a stated decline; R on window sites stays shape-identified; no `MF_SITE_ABI` event, one `MF_CLASS_V` event, no new reply field; units D0-D3; latent `run_bytes` UB and unguarded `rr.scan` reads found.
- `pdrev2_report.md` — rev 2 of the kit's R-38 Part D design (2026-11-12, lane pdrev2, opus; design only): `docs/design/memfn/part_d.md` rev 2 applies review 2026-11-12 r1 memfn-partd as ruled — the derived run part a direct translation of the reply (F26), a scoped ofsskip admission (F9), R on window sites by role (F11, one `MF_SITE_ABI` event; the verify-YES reading MEASURED to move cover bytes, raised as Q1), the decline after P2, REQUIRED runs verified scan-less (K66), witnesses for F1-F4/F7, units D0-D3 readiness, pcrec-side facts for stage 3.
- `pdrev3_report.md` — rev 3 of the kit's R-38 Part D design (2026-11-12, lane pdrev3, opus; design only): `docs/design/memfn/part_d.md` rev 3 applies re-check review 2026-11-12 r2 memfn-partd2 as ruled — a no-scan run run-less in P2 (P3), the scan-less body `fn-every-pos` first by fact with its own UNMEASURED card (P2, P9), D3 READY on the `MFTRACE run_part_terms` record with a G2 pre-landing floor (P15), `leads`/`rlead` retired on non-cube runs (P8, joint), R by role scoped to a window site's alternative (P14), pcrec-side facts incl. `gate_need` on a tested run (P1).
- `pdrev4_report.md` — rev 4 of the kit's R-38 Part D design (2026-11-12, lane pdrev4, opus; design only): `docs/design/memfn/part_d.md` rev 4 applies narrow re-check review 2026-11-12 r3 memfn-partd3 as ruled — D3's `run_part_terms` record traced through G2 AND `collect.py`'s `summarize` (RDY-1..6: define-path print, `G2SITE` join, `DIFFER_PINS` landing cell), FIX-2..9 check controls (site-file hash, decline counters, the decline row literal, the `every-pos` instance), the shadow's `dominated`/`rdom` retired on non-cube runs (FIX-1, joint; [SHADOW-TABLE]); §9 re-stated final for the stage-3 brief.
- `partd_report.md` — [MEMFN] R-38 Part D BUILD D0-D2 + R-41 (2026-11-13, lane partd, opus; STATE stopped: D3 not built): MF_SITE_ABI 29 / MF_CLASS_V 10, the PD decline after P2, findable-only scan, scan-less REQUIRED runs by `fn-every-pos` (card kit-grid@5 UNMEASURED), direct translation with scoped ofsskip, R by role, deny `run-verify-wide` (ASSERT_ZERO cells), MF_HEAD_UNBOUNDED; G2 wide stream with today's site file pinned by sha-256; plants S3106-S3119; box gate 597-kit-partd-gate and the cloud kinds OWED.
- `partd2_report.md` — [MEMFN] R-38 Part D finished (2026-11-13, lane partd2, opus): main c5b3c2c22 merged (MF_SITE_ABI kept 29), R-41's constant renamed MF_HEAD_MAX_UNBOUNDED, D3 BUILT (record kept by collect.py's summarize, census0's one parser, settest cn+ bounds, G2SITE join, run_part_census.py, production-path check, plants S3120-S3122 + p14), d27fix F1's tie honoured by run_rank (probe: d27frame green, control red); gate 597-kit-partd2-gate OWED.
- `qreap_report.md` — boxqueue cancels pending jobs whose prerequisite ended failed past a 1800 s retry window, reason `prerequisite-failed:KEY` (2026-11-13, lane qreap, sonnet): change in `boxqueue after`, self-test case 18b; no live-queue touch.
- `d27fix_report.md` — D27 author s1d27's findings on kit 3.0b's framed ask, fixed as the kit manager ruled (2026-11-13, lane d27fix, opus): F1 pinned run ranks under the member's tie + ask never 0 with the art's error, F2/F3 EMIT ask refuses the use's refusals (NOP decl, decl_point 1), F4 plan_test OWN inside a run compare (no ABI move), F5/A1-A7 spec text; tests/memfn/d27_frame/ adopted (make test-memfn-d27frame); S3120-S3124; gate kit-d27fix-gate owed
- `partdland_report.md` — [MEMFN] main dd5143e8d (d27fix) merged into lane/memfn-partd (2026-11-13, lane partdland, opus): 5 conflict hunks (window.c member_opts + translate ranking take Part D's run_rank with d27fix F1's `ro`; S3006 keeps run_rank's anchor; journal both), every other d27fix hunk kept; shard table regenerated; MF_SITE_ABI 29; d27frame on the merged tip; gate 597-kit-partdland-gate OWED.
- `partdfix_report.md` — [MEMFN] job 597's four reds fixed on lane/memfn-partd (2026-11-13, lane partdfix, opus): c01877 was the D3 production check's join (records of a declined compound part's art; now joined on the shipped, last art, `--self-test` fixture), probe.c's stale mf_art_begin wrapper (shifted args since u2rev; R33RATE junk) fixed + prototype asserts, S3113 re-aimed at G2's COVER check (measured), emit_sweep `--arms-ref-predates`; no byte moved; gate 598-kit-partdfix-gate OWED.
- `rps3_report.md` — [RUN-POS-SET] stage 3, pcrec half of S2 (2026-11-13, lane rps3, opus): run positions are byte SETS (D187), union affixes, info = 8-ceil(log2|S|), the TESTED-run predicate, `req-admit` row `untestable`, shadow retirements on wide runs, spec hunks; interim domain (2, cube) keeps every artifact byte-identical until the kit's Part D lands; §9 items 7/9 and the domain flip OWED to the joint landing.
- `rps3b_report.md` — [RUN-POS-SET] stage 3 follow-ups on lane/rps3 (2026-11-13, lane rps3b, opus): [SABANCHOR] S266/S294/S463 re-derived (S294 plants both PICK tie lines), the test-only levers `run-pos-sets` (stage-3 domain) and `alt-union-run` (`rr_alt` row 1 as the first-match `rr_alt_rows`), the [facts-ahead] pre-kit check, step 0 census (7423 patterns: 354/10/371 movers, counted listing, not a gate), the landing flip lines OWED.
- `rps3c_report.md` — [RUN-POS-SET] stage 3 cloud reds on lane/rps3 (2026-11-13, lane rps3c, opus): `(a|b){1,30000}` over test-resource's CPU budget was glibc AVX-512 memcmp in `pcrec_minimize_dfa` turned layout-sensitive (same 220e9 instructions, 92M dTLB misses), fixed with int loops (31-41 s -> 14 s); `untestable` unreachable on today's kit (0 of 7423 swept), declared as a ROW line in cand_oracle_unreached.tsv until Part D.
- `s2land_report.md` — [RUN-POS-SET] S2 joint landing (2026-11-13, lane s2land, opus): lane/memfn-partd, lane/memfn-k1108, lane/rps3 merged (one union-resolved history conflict); the flip (PCREC_MAX_REQ_RUN_POS_SET 128, cube clause and lever (9) retired); abi 105 -> 106, identity self-pin 686237858; R-41 guard dropped; reqcube/facts-rep stage-3 movers re-shaped; `untestable` witness + S3128; run-verify-wide deny cells DIFFER (provisional floor 1); rule (1) left off (no owner ruling); queued gates and cloud runs OWED.
- `s2tri_report.md` — [RUN-POS-SET] S2 landing triage (2026-11-13, lane s2tri, opus, six helpers): every cloud red of test 43526131486 / axes 43526187676 a flip mover (2 -> 128: classes and unions became run positions); K66/S2b/S2c gu controls and ~40 check witnesses re-aimed with `.`, re-pins with causes, three readers taught the set spelling, the island chain leg carries the fired drop-handoff rung; 15 mech REACH probes re-aimed; no pcrec regression, no kit-side defect; cloud runs + sweep OWED.
- `s2axes_report.md` — [RUN-POS-SET] S2 landing cloud axes red 43535669918 (2026-11-13, lane s2axes, opus): the five vrun rows' @simd utf8 floors dropped because stage 3 states utf8 caseless `s`/`k` as WIDE positions and `vrun_applies` declines multi-term parts by design (part_d.md §3.1, §6 C4); RIGHT, no regression; six lost corpus patterns' wide-free siblings added as witness-only (`VRUN_U8`), floors unchanged; precheck-assign-byte's shard-7 red left untriaged (out of brief).
- `s2pre_report.md` — [RUN-POS-SET] S2 landing cloud axes red 43535669918, row precheck-assign-byte c-default 123<131 / 178<189 (2026-11-13, lane s2pre, opus, staged): stage 3 set runs absorb the one-byte ASSIGN landmark (a class beside the byte joins the run, `rx_reqrun` replaces the memchr), so the deny is inert there; RIGHT, no regression found; one corpus loss named (dotted4 `(?:\d{1,3}\.){3}\d{1,3}`), the rest OWED by sweep 599-kit-s2pre-sweep; floors/witnesses unchanged pending it.
- `s2pre2_report.md` — [RUN-POS-SET] S2 landing, precheck-assign-byte floors restored (2026-11-14, lane s2pre2, opus): sweep 599's 9 byte / 11 utf8 c-default losses each classified RIGHT by single compiles (stage 3 set run replaces the one-byte landmark; no regression); eleven `.`-separated sibling witnesses in memfn_arm.py (PAB_BOTH/PAB_U8) project 133/189 against floors 131/189, no floor lowered; other rows' cells only rise.
- `r43_report.md` — [MEMFN] R-43, D3 pcrec-artifact floor + run-verify-wide reach re-measure (2026-11-14, lane r43, opus): `r33_sim/runpart_floor.py` (census of shipped-art records with an unspelled SET term >= literal floor >= the deny movers 58/117/99/181 per cell, + per-pattern containment), collect.py `--flags` (one sweep per emit_sweep cell), `deny_reach.py`; plants S3140/S3141 (job plants); pre-S2 reach 0 in all cells.
- `r1on_report.md` — [RUN-POS-SET] stage 2a rule (1) `alt_union` default ON, abi 106 -> 107 (2026-11-14, lane r1on, opus): `rr_alt_rows` row 1 restorable by the walk arm `alt` (`--harness=restore=alt`, an internal axes arm) replacing the retired AHEAD lever `alt-union-run`; [facts-ahead] default cells + `alt` twins with one witness per s2r1b census mover class; S-c in spanarms.rxt; sabotage rows S3129-S3132; tuning.md §2.28¶3 spec hunk.
- `predspec_report.md` — [COND-FAMILY] #6 preliminary predicate spec for critical analysis (2026-11-14, lane predspec, opus): `docs/design/predicates_draft.md` (DRAFT rev 0, §§0-15, RULE/REASONING/STATUS per section, eight worked acceptance cases with capability level and expected behaviour); 16 contradictions between notes and 18 open items listed with both readings, none resolved; documentation only.
- `predx_report.md` — [COND-FAMILY] #6 "how would this work?" exploration of `docs/design/predicates_draft.md` (2026-11-14, lane predx, fable): two end-to-end traces (E-CAL, E-JSONL); a construct-by-construct LOWERING table with DFA-ability and blow-up sites; thirteen programs in the language (nine briefed + four probes) with 45 friction points; eight compile errors + seven hard-to-diagnose rules; a formal core (grammar, kinds, typing, denotation) exposing 14 ambiguities; prior art (XDuce/CDuce, Raku, PEG/combinators, RE2/Rust, Pomsky/rx, Relax NG, Hyperscan, Dhall); proposed resolutions for C1-C16 plus C17-C18; gaps/closure (pullback as one mechanism, context-marked sets, `&`-with-array classification, compile-time checks); meta-feature verdicts; 20 ranked suggestions; 14 owner questions. Analysis only, no build.
- `predspec2_report.md` — [COND-FAMILY] #6 predicate spec rev 2 (2026-11-14, lane predspec2, opus): `docs/design/predicates_draft.md` DRAFT rev 2 folds every 2026-11-14 ruling/lean after rev 0 (C2/C4/C9, predx Q1-Q14, no alphabetic keywords, import/export as functions + modules as maps, `@` statements, pullback pipeline with right-associative `&`, arrays of filters, enumerate, `&` at `vm`, class-count relations, empty-match + named warnings, `occurs`); superseded text replaced; 10 §13 items RESOLVED; 12 new contradictions among the rulings (C17-C28) and 7 open items (O19-O25) listed; three examples added; documentation only.
- `predspec3_report.md` — [COND-FAMILY] #6 predicate spec rev 3 (2026-11-14, lane predspec3, opus): `docs/design/predicates_draft.md` DRAFT rev 3 folds the owner rulings from "Q1 critic framing" to "transforms are FILTER MODIFIERS" (G0 look-alike consistency first, C22 condition binding + labelled arguments, Q1 string sets + edge-assertion error, filter modifiers with the naming/docs rules, pure `&`) and the FIX-NOW dispositions of review 2026-11-14-r1-predspec; NEW §0.1 LOOK-ALIKE TABLE (L1-L38), §12.12 E-CTX-1..7; contradictions C29-C32 and the review's unruled OWNER items as O26-O38 listed, not resolved; documentation only.
- `mfind_report.md` — [MEMFN] the inline one-member finder (2026-11-14, lane mfind, opus; UNPICKED, zero default bytes, no abi event): BODY `fn-mfind` (exact SWAR, MASK stream) + PREFIX `mfind-w16`/`mfind-w32` in ofsskip `fn_rows[]`, renderer in vrun.c; test-only lever `mfind` (pcrec `--harness=mfind`, test-axes internal arm); form-hash shape MF_FH_OFS + 4 entries, kit-grid@6 cards find_byte/find_hit UNMEASURED; G2 one-member family (`run_g2_mfind.py`, 4z, plants S3150-S3159); slot-harness gaps listed; timing plan prepared not queued; gate 620-628 (kit-mfind-gate) queued.
- `mfindfix2_report.md` — [MEMFN] code round r2-memfn-mfind FIX-NOW fixes (2026-11-15, lane mfindfix2, opus; zero default movers): F1 mfind guarded_max a cap by construction (fit test, pinned), F3 RUN_WORDS, F9 one-byte plants S3173/S3174, F10 `beyond` subjects, F12 G2 site shapes + mfind x SIMD axes job, F13, F14 floors 36; F4/F6/F8/F11 wording; R1 (F5 instrument only) labels.
- `covcap_report.md` — [COVER-CAP] design for lifting the `cover` route's 24-position cap (2026-11-15, lane covcap, opus; design only, no build go): `../../design/cover_cap.md` rev 0. The 24 is pcrec's `PCREC_PREFIX_K_MAX` (the k-set walk's bound, chosen for the offset-k skip), inherited by the span slice; the next bound is the kit's `MF_MAX_SPAN_POS` 32 (past it a kit request). Chosen: split the slice's bound (new row `PCREC_SPAN_EXACT_MAX` 32, asserted against the kit's) and bring C7 to the design's `k ≤ 32`; movers estimated (bench `lit-l31`, `hex32`, `dig-exact-32`, `hex32-id`; corpus ~2), answer-identity and re-timing plans, three owner questions.
- `covcap2_report.md` — [COVER-CAP] rev 1 (2026-11-15, lane covcap2, opus; design only, no build go), after Frank's ruling "why any bound at all": `../../design/cover_cap.md` rev 1 removes the length bound. The slice states as far as it proves (only the 512-subset compile budget, UNMEASURED and a cliff, census owed); the machine walk reads the slice's length; an end-to-end inventory of ~30 bounds (pcrec, seam, kit); two stages (stage 1 pcrec only, a capacity row reading the kit's 32; stage 2 with a counted seam, kit request draft, facts only); both stages abi events; size measured linear in k (class runs grow vs a flat engine); rev 0 round findings answered.
- `slotx_report.md` — [MEMFN] the slot harness's three pieces for the kit-grid@6 cards (2026-11-14, lane slotx, opus; harness/measurement only, no emitted byte): per-arm kit target region + ISA check (w32 under x86-64-v3; cell_text `target`/`target_isa`), find_hit@6 `reject` dim (site run `xy`, realized-reject gate check), ver-6 planning (`card_of`, JMB/JMH, window `mfcard`, draft split by ver); plants S3160-S3167 all LOUD; w64 + IPv4 axes OWED; timing jobs kit-mfcard-time prepared not queued; gate 640-649 (kit-slotx-gate) queued.
- `slotxfix_report.md` — [MEMFN] the FIX-NOW items of review 2026-11-15 r1 (memfn-slotx) (2026-11-15, lane slotxfix, opus; harness only, no emitted byte): ISA check by encoding + table held to the targets (F1/F2), per-job sabotage control (F3), v1 want (F4), write_draft self-test cases + interim mixed-target refusal (F5/F8), J6B/J6H -> JMB/JMH (F9), the family guard in `--frame` (F10); rows e1-e4 S3168 S3169 S3171 S3172.
- `slotxf8_report.md` — [MEMFN] review 2026-11-15 r1 (memfn-slotx) follow-ups (2026-11-15, lane slotxf8, opus; docs only, no emitted byte): F7 done (measure_sets §7.2's binding sentence; card comment, cards CLAUDE.md and mfind report point at it); F8 STOPPED at the brief's STOP RULE (span_cards §2.7 spells no per-target class for x86-64-v3 nor one telling generic from x86-64; question to main); no new rows.
- `covcap3_report.md` — [COVER-CAP] rev 2 (2026-11-15, lane covcap3, opus; design only, no build go) on Frank's exact/hull span model: `../../design/cover_cap.md` rev 2 replaces the subset-exploring walk by a straight walk (one thread subset per depth, ends at the first branch, liveness by two linear reachability passes, no budget, no length bound; `PCREC_SPAN_WALK_SUBSETS` deleted); census over 11,738 compiles: 1,852 covers today, 4 lost (2 corpus test patterns), every long fixed shape a straight line; the hull (`kset_walk`) and its N kept off the cover path; kit request as capability only.
- `covcap4_report.md` — [COVER-CAP] rev 3 (2026-11-15, lane covcap4, opus; design only, no build go): round covcap-r2 (`../../reviews/2026-11-15-r5-covcap-r2.md`) applied; WALK CHOICE: the exact stretch is read from the anchored machine (`kn_walk` unbounded, byte-set product rule) and the NFA span slice is deleted: 0 of 1,852 covers lost, 18 k = 1 corpus covers gained, Z2 ruling 1 stands; C8's second machine replaced by libpcre2/X0 and `-fno-scan-edge` controls; owner criteria filed as D198; critic process edits (per-lens scratch, today-number commands, kept-function property).
- `covcap5_report.md` — [COVER-CAP] rev 4 (2026-11-15, lane covcap5, opus; design only, no build go): round covcap-r3 (`../../reviews/2026-11-15-r6-covcap-r3.md`) applied; rev 3's `PCREC_MAX_EXACT_SPAN` deleted (it could never bind: the anchored machine's existing 4096-state ceiling caps the stretch at 4095); walk stops at min(L, first accept); listing record/columns, controls table, delivery-bar text fixes; critic process edits (unbuilt-rule run kit; kit round lessons).
- `covcap6_report.md` — [COVER-CAP] rev 4.1 (2026-11-15, lane covcap6, opus; design text only, no build go): round covcap-r4 (`../../reviews/2026-11-15-r7-covcap-r4.md`) text fixes FI-1..FI-6, READY-1..READY-5 (FI-3: C9 checks the rows at k, decline witness `a(?:b|c)(?:$|q(?<=x))`); plan rows [COVER-DEPTHS], [NFA-PROV-CONJ]; critic process edits (kit reuse, depth-range mapping, r3 lesson 1).
- `fixposts2_report.md` — FIX-NOW findings of review 2026-11-15 r1 posts2 (2026-11-15, lane fixposts2, sonnet): one bounded first-match row scan for req.c's four `{row, arm}` restore tables (CONTRACT-1), `INTERNAL_ARMS` derived from `walk_arms.def` (CONTRACT-4), S3012's reach measured not requested (PLANTS-1), D27 `# arms:` headers, memfn_arm corpus-only floors, the spec/sabotage-row doc fixes and the `[RUN-LOWINFO-HEAD]` Boonies row; emit-neutrality, floor re-measure and cloud runs OWED.
- `fixposts2b_report.md` — FIX-NOW findings of review 2026-11-15 r3 fixposts2 (2026-11-15, lane fixposts2b, sonnet): req.c's row scan respelled as a bounded statement macro `RB_ROW_SCAN` with each catch-all a structural default outside its table (CONTRACT-1/3), `rn_better` tie-to-`a` restored (CONTRACT-2), S3012's reach gated on the filter-decisive population and agree == rendered (CHECKS-1), `INTERNAL_ARMS` read by cpp and counted both ways (CHECKS-2/3), vrun utf8 floors pinned from the recorded counts (CHECKS-4), D27 `# arms:` headers without counts (CHECKS-5/6); emit identity 490 pairs SAME, emit_sweep/mechrows/cloud test OWED.
- `fixposts2d_report.md` — FIX-NOW findings of review 2026-11-15 r4 fixposts2c (2026-11-15, lane fixposts2d, opus): `RB_ROW_SCAN` captures the deciding row (one evaluation per row, braced; RESPELL-2/3), S474 re-anchored, S711 reach re-aimed at its detection cells (SABROWS-1), S3012 figure as a clean-tree reach (SABROWS-2), tuning.md §2.28¶3 `[DIOP]`, axes comments; review r4 committed; emit identity 490 pairs SAME; cloud test/mechrows/axes OWED.
- `predspec5_report.md` — [COND-FAMILY] #6 predicates_draft.md rev 5 (2026-11-15, lane predspec5, opus; design only, no build go): folds COND-FAMILY CF:749-end (C33-C35, `!` parked, the ten 2026-11-15 entries: filtered-span `^`/`$`, C9 confirmed, numbers one kind, `count()` then `occurs` by budget, currying deferred) and the audpred audit fixes; status marks RULED/LEAN/OPEN; NEW §0.2 phase 1 scope; O39-O40.
- `predspec6_report.md` — [COND-FAMILY] #6 predicates_draft.md rev 6 (2026-11-15, lane predspec6, opus; design only, no build go): folds the owner's "type picture" ruling (CF:846-878: two value kinds, condition = macro, filter a role, one input rule, comma = next entry with `[ ]` any one / `( )` all together, the record never a value, a search returns an rx); §5.4 becomes THE grammar summary; all twelve §12 cases re-checked unchanged; map literal withdrawn (LEAN); L43-L47, O41-O47; C19/O30 resolved.
- `predspec7_report.md` — [COND-FAMILY] #6 predicates_draft.md rev 7 (2026-11-15, lane predspec7, opus; design only, no build go): applies review r8 (P6-1..P6-18) as ruled: G0b + mark table + kind table + two-way census, look-alike classes, one span per filter role (LEAN), the owner's search-array note and example (§2.6), §0.3 words; O48-O52, O31 widened, C25 reopened; r8 critic texts copied; census lens row in pcrec-critic.
- `predspec9_report.md` (+ `predspec9_reading.py`/`.out`, the libpcre2 + Python `re` oracle) — [COND-FAMILY] #6 predicates_draft.md rev 9 (2026-11-15, lane predspec9, opus; design only, no build go): folds the owner's last two 11-15 entries (CF:927-961): ONE READING (PCRE's parse) for a condition on any label, some-parse SUPERSEDED, C36/O33 resolved; `search(x, min = 0)`, `contains` = `search(x, min = 1)`, no `max`; zero iterations hold; validation by existing assertions; O57 (owed cost measurement), O58, O59.
- `predspec10_report.md` — [COND-FAMILY] #6 predicates_draft.md rev 10 (2026-11-15, lane predspec10, opus; design only, no build): review r10 applied, CF:962-1000 folded (R-1: per-match rule RULED); open owner questions in plain words.
- `predspec11_report.md` — [COND-FAMILY] #6 predicates_draft.md rev 11 (2026-11-15, lane predspec11, opus; design only, no build): review r12 applied (SIMULATE-1 rows re-applied under the anchoring ruling; refusal narrowed; rx-`&` under ON an owner question).
- `covs1_report.md` — [COVER-CAP] stage 1 build (2026-11-15, lane covs1, opus): the cover's exact stretch read off the anchored machine (no new limit, 4095 positions), C4 `erased`/`island` guards, C15 `statement-fits`, `--emit-facts` section `cover`, the NFA span slice + `span_facts` + `PCREC_SPAN_WALK_SUBSETS` deleted, abi 107 -> 108, S3220-S3225, S1149 retired; validation queued as `covs1-*` box jobs.
- `covs1f_report.md` — [COVER-CAP] stage 1 fixes from code review r9 covs1 (2026-11-15, lane covs1f, opus): VIEW-wins walk stop (listing k), utf8/high-byte kitproof witnesses + S3226, reach `--why` pins, measured mech shard table + WEIGHTS arm, emit_sweep declared-gone/new fixture, door floor 61, list-limits text, kit_proof.md table, census correction.
- `mcfixa_report.md` — [MEMFN] review 2026-11-15 r5 (memfn-mfindcomb) groups A-C (2026-11-15, lane mcfixa, opus; harness/cards/docs only, no emitted byte): timed `_time` inline as pcrec emits it (gate a separate object, TIMED-SHAPE check), every ran job's manifest checked, duplicate cell/cell_text refusals, ISA level from the kit's target facts, unit row in every ver-6 set (drafts load), D197 declared rule PER ISA LEVEL (d197_rule.tsv, drill 18/18; needs main/Frank yes), memchr variant recorded (-AVX512F does NOT select AVX2 on glibc 2.43; -AVX512VL does), size beside timing; plants S3188-S3196; jobs 600-609 re-staged not queued.
- `mcfixb_report.md` — [MEMFN] review 2026-11-15 r6 (memfn-mcfix) FIX-NOW items (2026-11-15, lane mcfixb, opus; slot harness + kit enum sentinel, no emitted byte): D197 rule pinned in the record and held to one experiment (windows, run ids, commit, plan, fold, confirm cells), second-run NOT-WIN row, refused/absent confirmation INCONCLUSIVE, R1 confirm re-scores only CONFIRM levels, shipped arm refuses tunables, cells files pinned, TIMED-SHAPE per-form callees + section/indirect refusals, FF__COUNT, --sites<80 refused; plants S3206-S3215.
- `j4fix_report.md` — [MEMFN] slot TIMED-SHAPE crash on J4's cell-less null bases (2026-11-15, lane j4fix, opus; harness only, no emitted byte): timed_form keys them (TIMED_CALLEES row null: none), other cell-less wrappers refuse; shape-selftest control + plant S3220; sabotage m6 S3221; full slot table green.
- `pinfix_report.md` — [MEMFN] slot pin tolerance (2026-11-15, lane pinfix, sonnet; harness only, no emitted byte): est.py refuses a missing cells/manifest pin on a windowed record (legacy = no `window` key still priced, NOTE), S3224-S3226; 609/610 pass --second from window.vars FIRST_RUNDIR(+_AVX2).
- `covs2d_report.md` — [COVER-CAP] stage 2 design addendum (2026-11-15, lane covs2d, opus; design only): cover_cap.md rev 5 §11: counted seam to 4095, C15 re-read as a user-settable cover width limit (limits.def row, measured default, 32 UNMEASURED until timed; public option deferred to [IFACE-PUSH]), owner's long-span rendering direction quoted for the kit, one timing night (stage-1 owed + stage 2, dense near-miss), kit request draft, staging and sabotage count.
- `covs2f_report.md` — [COVER-CAP] stage 2 cover_cap.md rev 5.2 (2026-11-15, lane covs2f, opus; design only): review r15 (covs2e readiness re-check) filed and applied, FIND-1..FIND-20 + DRIFT-1 (route reading RULED, D198 addendum 1); size-cap re-route criterion, membership-only proof + end-at-k rows, B-only default cells; R-45 kit request text ready to file.
- `predspec12_report.md` (+ `predspec12_anchor.py`/`.out`, the libpcre2 + Python `re` anchoring oracle) — [COND-FAMILY] #6 predicates_draft.md rev 12 (2026-11-15, lane predspec12, opus; design only, no build): folds the owner's ONE anchoring rule and `anchored()` (CF:1001-1024; L63 moves, L68/L69 new, every row and case re-applied), the naming audit of provided transforms (`search` OPEN, candidates, lean `occurrences`), owner questions carried in plain words.
- `predspec13_report.md` (+ `predspec13_anchor.py`/`.out`, the libpcre2 + Python `re` emulation of the `&` rule by position and the `anchored` wording check) — [COND-FAMILY] #6 predicates_draft.md rev 13 (2026-11-15, lane predspec13, opus; design only, no build): `occurrences`, exact-ended `anchored`, rx-text `&` where `|` alternates, both `&` operands filter roles with `anchor.operand`, the rule tested in eight positions; review r14 fixes; owner questions O64/O65.
- `predspec14_report.md` (+ `predspec14_anchor.py`/`.out`, the libpcre2 + Python `re` oracle extended with `anchored` in a hole, the whole-match warning by place, `padded`'s ruled body, the split-fields time range and the tuple-compare sketch; `predspec14_census.py`, the anchor-word census) — [COND-FAMILY] #6 predicates_draft.md rev 14 (2026-11-15, lane predspec14, opus; design only, no build): "matches its stretch whole" wording (THE ONE WHOLE-MATCH RULE), `anchored` a plain macro (no error in a hole), one `anchor.whole` warning by role, `padded(rx) := /0*(?:${rx})/` (L13 moves), `unpadded` cut, bodies of the provided transforms (four not plain macros: owner question primitive-transforms), tuple-compare sketch.
- `predspec15_report.md` (+ `predspec15_anchor.py`/`.out`, the libpcre2 + Python `re` oracle: the warning's edge criterion with counter-cases per place, the 3-field tuple compare, the `any_case` body test, `anchored` vs the tie, the word-boundary example) — [COND-FAMILY] #6 predicates_draft.md rev 15 (2026-11-15, lane predspec15, opus; design only, no build): merged lane/predspec14, filed review r16, applied it: `anchor.whole` has ONE edge criterion, THE ROLE TABLE (one list, per-place fix hints), no authorship exemption (RULED), bodies verbatim, `length`/`month_numbered` bodies (two transforms remain without one), provenance and words.
- `predspec16_report.md` (+ `predspec16_anchor.py`/`.out`, the libpcre2 + Python `re` oracle: the tuple family against integer order, the worked tuple rows, E-JSONL without `json.quoted`, `any_case` by `enumerate` for finite filters) — [COND-FAMILY] #6 predicates_draft.md rev 16 (2026-11-15, lane predspec16, opus; design only): tuple compare in the first library (names OPEN, **tuple-names**), `json.quoted` cut, `any_case` a primitive for now with follow-up O70; plan rows [PRED-REREAD], [BLESSED-CALLOUTS].
- `covs2a_report.md` (+ `covs2a_evidence/`: predict.py stage-2 copy, sweep and prediction logs) — [COVER-CAP] stage 2 unit A (2026-11-15, lane covs2a, opus): MkEnd points at the record (no copy), PCREC_DEFAULT_WINDOW_SEARCH_WIDTH row (32 UNMEASURED, FLAG_D, limits.md §3.12), --window-search-width=N / window_search_width (not stamped), C15 width-limit, kitproof loader (W, @D/@LD, width=N), S3223 bypass + S3234 off by one; route-identical to main at 32 (0 artifact movers over 7,071 rows).
- `predspec17_report.md` (+ `predspec17_check.py`/`.out`, the libpcre2 + Python `re` oracle: the decomposed tuple family over author patterns against integer order, rev 16's bodies vs the decomposed form, the worked rows) — [COND-FAMILY] #6 predicates_draft.md rev 17 (2026-11-15, lane predspec17, opus; design only): tuple compare decomposed into a projection of the author's labels and an array compare, names and argument order ruled, label section `(h:)` OPEN (**label-section**), O70 route (a) exposed options.
- `predspec18_report.md` (+ `predspec18_check.py`/`.out`, the libpcre2 + Python `re` oracle: optional, non-digit, repeated and looped compared labels, leading-zero and captured bounds, wrong-length calls, searched programs, a computed label, the worked rows) — [COND-FAMILY] #6 review r17-predspec17 filed and predicates_draft.md rev 18 (2026-11-15, lane predspec18, opus; design only): strict tuple forms corrected, unset/bound/repeated readings stated, readings (a)/(b) as amendments (**macro-arguments**), bare compared field RULED out, other-side mark as second **label-section** candidate, **looped-compare** to the owner.
- `predspec19_report.md` (+ `predspec19_check.py`/`.out`: rev 18's populations re-run over field references, 48,797 calls 0 differ vs rev 18's form; the binding-rule table (B)) — predicates_draft.md rev 19: the other-side sigil `^h` (ruled), §4.1's field-reference exception, macro-arguments answered NO, looped-compare warn (`compare.looped`); owner questions reference-index, bound-reference (lane predspec19, 2026-11-16).
- `jointexp_report.md` (+ `jointexp_check.py`/`.out`: the joint condition's rectangle expansion vs integer tuple order, 27,752 cases 0 differ; looped, optional, calendar, strict, product=record populations) — `docs/design/joint_condition.md`, EXPLORATION of a condition over several labels at once (holds with new concepts: the product as a value, an arity on sets, the record on the left of `:`, componentwise modifiers); owner questions tuple-value, set-arity, unset-component, joint-loops, modifier-lift, record-is-product (lane jointexp, 2026-11-16).
- `tupleval_report.md` (+ `tupleval_check.py`/`.out`: projection loses the pairing on a non-product table, CIDR blocks as dictionary ranges vs `ipaddress`, `$`-tuples over repeated labels unpaired, literal vs padded tuple equality, dictionary vs product order; 47,357 cases 0 differ) — `docs/design/joint_condition.md` §4A, the full account of the tuple as a value (relation to the record, the one-entry case, reaching the parts, the definition, general use, errors, the `( )`/`,` census, the manager's m1-m6 tested); owner questions tuple-parts, colon-scope, two-orders (lane tupleval, 2026-11-16).
- `tupleval2_report.md` (+ `tupleval2_check.py`/`.out`: dictionary order for k = 2, 3, 4 written as a first/rest LIBRARY and run against Python integer tuple order, the three library-author slips each refused, taking a set apart exact only on one tuple or a product; 42,079 cases 0 differ) — `docs/design/joint_condition.md` §4A revised on the owner's 09:49-09:58 entries: reaching the parts reopened with both positions laid out (§4A.3), §4A.11 the first/rest idea worked (helps at a named price); owner questions first-rest, tuple-parts (lane tupleval2, 2026-11-16).
- `unsetdef_report.md` (+ `unsetdef_check.py`/`.out`: an author-written default for an absent label, `((h, m = 0): R)`, unfolded to the rows plus the slice at the default on the unset branch, checked on optional minutes/seconds, versions, looped items, alternatives, a computed label; the guard "m unset" shown essential; several-string defaults EVERY/SOME vs rev 18 decided-prefix; 233,720 cases 0 differ, sabotage 168 differ) — `docs/design/joint_condition.md` §4B new, the owner's 10:18-10:43 entries applied, §8 rewritten; owner questions unset-component (to close), default-unused (lane unsetdef, 2026-11-16).
- `jcfold_report.md` (+ `jcfold_check.py`/`.out`: record = product with a default (both routes engine-run), the record at different depths with zero passes (5 of 1,110 differ: a contradiction), the `$`-bound start/end pair over 168 classes, the three-field month-name range, the at-most-2k-1 row count for k = 2, 3, 4, nested-loop pairing; 2,019,088 cases 0 differ, sabotage 3,825 differ) — `docs/design/joint_condition.md` brought to the RULED state on the owner's 11:05-11:35 entries (J1-J9 stated once in §2; §4C corrections and the manager's readings tested; §4D the record derived rule by rule; §9 what rev 20 of predicates_draft.md must change); contradictions zero-pass-record, library-not-syntax, retire-paused; open items tuple-parts, label-twice, pairing-loop (lane jcfold, 2026-11-16).
- `span4k_report.md` — [MEMFN] R-45 plan B (lane span4k, 2026-11-16): the window-span carrier (counted lists in host storage, `mf_rows`, MF_SITE_ABI 30), `proof_n`/`proof` (MF_CLASS_V 11), the kit working state per extent, MF_WREACH 4096, witness row (a) S3242; 0 movers; the WSPAN_POS 4095 raise held on `lane/memfn-span4k-raise`, row (b) waits on main B5.
- `span4kfix_report.md` — [MEMFN] R-45 plan B, the ruled r27 code-round fixes (lane span4kfix, 2026-11-16): TRI-1, MEM-1, SEAM-1..6, CHECK-2/3/4, EMIT-1, HOUSE-1/2/4/5, AX-1; plants S3250-S3253; 0 movers; the raise re-cut as one commit with READ-1 (run-part declining row, S3254) on `lane/memfn-span4k-raise`.
- `scanrow_report.md` — [MEMFN] review 2026-11-16 r13 JF-4 (a) (2026-11-16, lane scanrow, opus; slot harness + kit job set, no emitted byte): d197_rule.tsv `refusal` table, a refusal naming only find_byte@6 scan rows never vetoes a level verdict (scan printed unpriced with est's gate reason, named on every verdict line); est names its refusals (cause, keys); replay_zen4-1.txt; S3238-S3241; job set JF-2 arm_run, JF-3 fresh rundirs, R2 609 rc = d197 rc.
- `r45read_report.md` — the kit's R-45 reply (rev 4, lane/memfn-r45 fee80b67b) read against `docs/design/cover_cap.md` §11 and the built unit A (lane/covs2a, review r18): 11 contradictions, the five manager answers checked (all hold, three with named collisions), 14 cover_cap edits owed, 27 combined-branch work items, 5 questions for the kit (read-only lane, no code).
- `r45chk_report.md` — the kit's R-45 reply rev 6 (lane/memfn-r45 69acf5376) checked against r45read's C1-C11/Q1-Q5 by id (9 fixed, 2 addressed, 1 partly, 3 pcrec's, Q1 unanswered in the document); new in rev 5/6 (segmenter-terms mover predicate, the MFWSTMT trace record, the twice-void rule), 9 pcrec work items, 2 kit items (read-only lane, no code).
- `revjc_report.md` — admin lane: files review r26 (jointcond round on docs/design/joint_condition.md, 37 ids ruled 2026-11-16) with its sibling directory, applies the four accepted process changes to the pcrec-critic skill (section 4: change-table completeness row, simulate same-set drill, ruling-check verbatim diff; section 5 COMMON: one quote-verifying lens), the three lessons to docs/dev/guide/critics.md, the dated framework note (lane revjc, 2026-11-16).
- `jcfold2_report.md` (+ `jcfold2_check.py`/`.out`: the manager's zero-pass wording tested: (RZ) re-run 0 of 1,110 differ from the `&` reading, nested (ZN) 0 of 2,526 read per reach with 10 of (NL)'s 73 answers moving, non-product sets (ZJ) as R's projection, defaults (ZD), single label (Z1); 14,937 cases 0 differ, sabotage 2,444 differ) — `docs/design/joint_condition.md` brought to the state after the owner's 12:45-12:51 entries (zero-pass-record into J7, library-not-syntax and retire-paused into item 9, §4D, §8, §9; §4E the corrections and the wording's four corners: an empty part, the domain of "some value", nested answers that move, an unread default) (lane jcfold2, 2026-11-16).
- `jcfix_report.md` (+ `jcfix_check.py`/`.out`: (ZE) zero-pass-empty, a set empty only through `$a`, five rules incl. the manager's lean (one projection rule over the groups' strings) and the lean on (RZ)/(ZN)/(ZJ); (UP) a pass that never reaches the pairing loop, readings X/W/W'/Y vs three single-label readings; (OP) an optional label inside a pass, 8 of 259 differ under the per-match reading; (DM) the dictionary domain, 900 of 11,000 unpadded, (O) 1,800 unpadded under DOM; 186,727 cases 0 differ, sabotage 578 differ) — `docs/design/joint_condition.md` §4F: critic round jointcond's fixes as the manager ruled them (verbatim zero-pass wording, GROUP-ZERO, DOM, TUPLE-BINDING, MIXED-RECORD, the lift by distribution, G1-G3 restated, §9 rows 47-54) and the owner's label-twice (CF 13:16) folded; the report drafts the owner questions zero-pass-empty and pairing-loop (lane jcfix, 2026-11-16).
- `land1116_report.md` — landing lane land1116 (2026-11-16, sonnet): five branches merged (memfn-d3wire, memfn-scanrow, r45chk, revjc, jcfix), index-append conflicts resolved keep-every-line (R1), checks green, ledger lines.
- `ledg1116_report.md` — admin lane ledg1116 (2026-11-16, sonnet): the green cloud full suite on e43603862 recorded in the D177 ledger (table row, GREEN line, 14 landings moved to the Covered block), counters reset to major 0 / minor 1.
- `absent_report.md` (+ `absent_check.py`/`.out`: (SP) the spelling test, 28 rows in 11 groups of equal patterns, languages and parse kinds RUN by probe groups; (MV) what moves on the ruled populations (U), (S), L56/L65, (RZ), (ZD), (ZJ), (ZN), (OP), (UP), (DL), (D1), 48,180 answers, plus ADDED (D1)/(DA)/(DL) without defaults; (TM) the time example; (EQ) record vs `&`, 0 differ under every option; (R2) the owner's optional mark on the label and on the filter; (DU) default.unused inverts under H; (AU) author forms; (ZE) zero-pass-empty under each option; 72,196 engine cases 0 differ, 53,366 control comparisons 0 differ, sabotage 210 differ) — a condition on an ABSENT label, design only: today's line (T-pass, T-match), absent holds (H, H-d2), absent fails (F), the lane's X1 (only an alternative fails), and author-controlled forms U1-U5 (U5 the owner's optional mark, rulings R2; in-set markers rejected by R1) side by side for the owner's absents-hold direction (CF 13:38); no ruled text changed (lane absent, 2026-11-16).
- `absimpact_report.md` (+ `absimpact_check.py`/`.out`: the candidate absent-label rule R (a condition needs a text; the mark `h?` and the default `h = v` as the author's controls) against today's line per statement kind: lane absent's 28 spelling rows, a list (1,111), `occurrences` hits (5,461, hits RUN from an unrolled body vs find-all), a hit that may lack its label, a record over an optional field (259), the zero-pass record (1,110), zero-pass-empty (11,100), a labelled alternation (36), the time example (11,110); look-alike rows L36, L55, L56, L65, L52, L30, L23, L16, L50; library bodies and §12 (0 stated answers move); where absence-holds was chosen (CF:180, CF:933, CF:997-1000, 12:45 and future item 6) and the one-mark restoration of each; sub-choices (all on none, `!` of a mark, mark on a never-absent label, mark with default, mark in group questions, zero-pass-empty, `label.unset` noise) and R-kinds beside R-intent (rulings R1); 27,487 engine cases 0 differ, sabotage 4,858 differ) — a decision aid for the owner's "what is the impact across other statements", design only, no ruled text changed (lane absimpact, 2026-11-16).
- `absfold_report.md` (+ `absfold_check.py`/`.out`: the owner's LOCKED absent-label rule (CF 14:31: one kind of absence, a condition on an absent label fails, the optional mark `m?` and the default `m = v` on the label, not both) folded into `docs/design/joint_condition.md` as §4G with [§4G] corrections through J6, J7, §3, items 3-8, §4B, §4D-§4F, §6-§8 and §9 rows 55-68; every quoted table re-run under the rule (69,441 engine cases 0 differ, sabotage 160); the sentences that stated the old answer; contradictions (`all` over none in three readings, the mark's F1/F2, its domain, a marked absence in `some`, the all-looped optional-field shape, record = `&` needing the per-pass reading); question drafts all-over-none, zero-pass-empty (marked labels), mark-in-count) — design only (lane absfold, 2026-11-16).
- `file28_report.md` — admin lane: files review r28 (absfold round on joint_condition.md §4G, 12 items ruled 2026-11-16) with its directory, applies the three accepted process changes (pcrec-critic §4 DOMAIN drill + post-commit-readings sub-part, always pre-create findings files), the two guide lessons and the framework note; prunes 7 of 13 delivered worktrees and branches (6 held by the 120-minute quiet gate).
- `absfix_report.md` (+ `absfix_check.py`/`.out`: review r28 (absfold) dispositions A-L applied to `docs/design/joint_condition.md` as §4H with [§4H] tags and §9 rows 69-73; the owner's 15:23 optional-as-loop ruling and 15:27 mark-domain principle (wording provisional, 15:29) stated; three mark domains run (ANY/GROUP/VALUES; VALUES splits neither spellings nor sets), the computability table (lookaround, possessive, conditional, backreference, recursion, context), `?`-as-loop both readings, `all` as every-label-marked, the general form re-run 233,574 cases 0 differ; 14,014 engine cases 0 differ) — design only (lane absfix, 2026-11-16).
- `predspec20_report.md` (+ `predspec20_check.py`/`.out`: twelve prior lane scripts re-run byte for byte (12 of 12 SAME) and the undefined items of the absent-label rule run: DOM not computable (backreference), match-context (branch reset), a default inside `all`, zero-pass-empty, computed labels and `$a` on absent inputs, the mark through a macro, the merged never-consulted warning; 821 engine-run cases, 0 differ) — rev 20 of `docs/design/predicates_draft.md`: joint_condition.md §9 rows 1-73 applied (the joint condition, tuple sets and arity, the absent-label rule with the mark and the default, the pairing rule; the `lex_` direction retired and the sigil paused, rev 19's text moved to §16), design only.
- `file29_report.md` — admin lane: files review r29 (predspec20 round on predicates_draft.md rev 20, groups A-Q ruled 2026-11-16, group A with the owner's domain-scope answer against the manager's lean) with its directory, applies the five accepted process changes (pcrec-critic §4 ruling-check, simulate REAL MODE and DOMAIN drill, §6.2, §5 COMMON), the four guide lessons and the framework note.
- `predspec21_report.md` (+ `predspec21_check.py`/`.out`: the mark's domain read from the PROGRAM, six candidates side by side (the ruled variant well-founded, record = `&` kept, no equal-behaviour split, `&` commutative), a mark under negative polarity (adding a condition turns FAIL into HOLD through a compound `!` or a downward group question; never through a default), one witness re-examined, record vs joint with an own-label `$` (0 of 12,546); 75,530 engine-run cases, 0 differ) — rev 21 of `docs/design/predicates_draft.md`: review r29 groups A-Q and the owner's 16:13-16:44 answers applied; joint_condition.md §4H.4 and §4H.1 amended; mark-under-not and one-witness left OPEN (lane predspec21, 2026-11-16).
- `raisefix_report.md` — [MEMFN] R-45 raise, review r28 R28-1 (lane raisefix, 2026-11-16): the term rule's witness (40 unspelled positions refused naming the term count, 32 define), plant S3258, purity pin 13272; R28-4/R28-5 wording (WF_LEGACY_POS added; the width-4095 RCDIFF a lost compile, READ-3); the raise re-cut as one commit over 60c2958ae.
- `covs2b_report.md` — [COVER-CAP] stage 2 unit 1 (2026-11-16, lane covs2b, opus): the combined branch (main + lane/memfn-span4k 60c2958ae + the raise 9d4907a16, 0 movers at width 32 by emit_sweep), the cover seam assertion (lower-only ceiling `-D`), pcrec's non-cover window statement bounds `PCREC_WSTMT_POS`/`_REACH` asserted at `req_pres_spans`/`pf_window_of`, B5's short-range error restored, S3260-S3262, abi 108 -> 109; W1-W27/P1-P9 status and three follow-up units
- `covs2e_report.md` (Part 1, the lane name reused 2026-11-16, sonnet) — [COVER-CAP] stage 2 unit 3: cover_cap.md rev 5.3 (the kit's R-45 reply applied: E1-E16 as 16 inline `[R-45 reply]` marks, pcrec's own bounds `PCREC_WSTMT_POS`/`PCREC_WSTMT_REACH`, B5's restored error, abi 109, READ-3 stated open for covs2c), W27 design-tier reader notes (kit_proof, ctx_span, run_pos_set readiness, stream/approach, kvcensus.md edited; kvdfa.py:25 and the memfn design notes flagged). Part 2 of the file is the earlier covs2e lane's rev 5.1 report, verbatim.
- `covs2c_report.md` — [COVER-CAP] stage 2 unit 1 follow-up (2026-11-16, lane covs2c, opus): the position writers take the Ctx and refuse a position past the span's len (B1; S1418/S3048 re-anchored), witness row (b) S3263 (proof range cut + R-short deleted, B5's text hand-probed), the `MFWSTMT` trace record (trace build only, 0 movers), r27 READ-3 reproduced and STOPPED (cover past the code cap at width > ~3,328; options in LEFT OPEN).
- `axtri1116_report.md` — triage of the red cloud axes run 43979627350 of lane/covs2b at df4d38bdb (2026-11-16, lane axtri1116, opus): class (c) infrastructure, shard 4/20 runner lost communication (no log, no make line; gather red only as MISSING); no fix; fresh axes run axtri1116-axes dispatched on the branch tip (3ec992759 + report)
- `covs2g_report.md` — [COVER-CAP] stage 2 unit 2, the checks past 32 (2026-11-16, lane covs2g, opus; tests only): kitproof `W` twins + n >= 33 answer rows with end-at-k (floors 60/21/140), mech S3264 (P1+P2), S3265 (P3+P4), S3266 + run_anchored_match.sh §4c (the seam assertion by message), the test-axes width arm, run_cover.sh under the sanitizers, covcost2 record, predict.py re-pointed to MFWSTMT (FORM at h*, selftest); evidence in covs2g_evidence/
- `covs2gtri_report.md` — triage of the red cloud test run 43995673790 of lane/covs2b at d5016fdc8 (2026-11-16, lane covs2gtri, opus): class (b), shard 5 test-codegen K37: covs2g's width arm in run_axes.sh called `--list-limits` unbounded; fixed with `"$TIMEOUT_BIN" 60` (d60241110); covs2gtri-test and covs2gtri-axes dispatched
- `covs2fix_report.md` — review r32 (round covs2code) fixes on [COVER-CAP] stage 2 (2026-11-16, lane covs2fix, opus): FIX-NOW/DOC F2 F3 F4 F5 F9 F10 F11 F12 F14 F16 F17 F18 F19 F20 applied (0 emitted bytes moved over 268 compiles, no abi event); PLAN rows COVER-NEARMISS-SKIP, COVER-C15-CONJ, COVER-PLANT-PIN, SAB-REFUSE-TEXT, COVER-S1418-REACH, COVER-AXES-REACH, COVER-ANSWERS-SYNC (under COVER-CAP), SETTABLE-LIMITS (under IFACE-PUSH); F1 left to the owner
- `covs2land_report.md` — merge of the kit branch lane/memfn-forms @ 105bf8ef4 (span forms + cards harness, R-45 plan A) into the cover-cap line lane/covs2b @ 28af649c9 (2026-11-18, lane covs2land, sonnet; no new code): six listed conflicts resolved, cloud shard tables regenerated, abi stays 109, local checks green, cloud runs dispatched
- `forms_report.md` — kit lane forms (2026-11-17, opus): R-45 plan A built on lane/memfn-forms: the span forms I / L / H(h) in window.c, option row `span-loop` (pair; floor 13 -> 14), the test-only lever `span-head=N`, cards C1-C5 (kit-grid@7) and their script memfn/tests/span_forms/cards.py (dry run 1,374 cells, 21 drills, identity check); 0 movers at width 32, 1 at width 4095; plants S3276-S3279; R28-2/R28-3 recorded UNREACHED.
- `r45_report.md` — the kit's reply DRAFT to R-45 (window spans up to 4095), `docs/design/memfn/r45_reply.md`: general span carrier (arrays out of `mf_wspan`/`mf_wreply`, counted proof `proof_n` in the caller's arena), `MF_MAX_TERM`/`MF_WMAX_SPAN` decoupled at 32, forms I/L/H(h) cards C1-C5, dense near-miss read as O(n*k), `MF_SITE_ABI` 30 + `MF_CLASS_V` 11; sizes by a `sizeof` probe; card numbers OWED to a kit window (lane r45, 2026-11-16).
- `r45b_report.md` — R-45 reply rev 2 applying design review r20 as ruled (lane r45b, 2026-11-16, design only): proof range one past the statement and every tested offset (refused, never clipped); lists in CALLER-supplied `mf_rows` sized by a pure `mf_rows_need` (principle 9); deep-compare rule and every reader by grep; S526 kept on `MF_MAX_TERM`; two proof-range witness rows; combining default rule H(h*), h independent of the width default; plans A/B to the owner; near-miss skip on a trigger (D77).
- `r45c_report.md` — R-45 reply rev 3 applying re-check review r22 as ruled (lane r45c, 2026-11-16, design only): three declared kit refusals and the after-unstated witness row; cover ask storage to the ceiling (B5 sees every over-read); rows only for proving classes; define/internal producers sized by one rule; finite-h default, largest among equals, deterministic equal set against I; test-only head lever + identity check; G2 length draws and a counted line; force reader; cover_cap edits and plan A's fallback/costs; plain-word slugs.
- `r45e_report.md` — R-45 reply rev 5 applying main's check r45read (Q2-Q5 as the kit answered and main accepted) (lane r45e, 2026-11-16, design only): dominance-cycle clause RULED; full possible-mover population (every window site, cover or not, with a repeated multi-member stretch past h*; nothing moves at h* >= 32; uuid a width event) and the facts main's sweep predicts it from; R1 reads NOT-WARM and short-subject-search (added cells and cost); width cells on the REBUILT binary everywhere; owner's three rulings and main's five answers recorded as RULED; §8 rewritten.
- `formsfixa_report.md` — kit lane formsfixa (2026-11-17, opus): review r35 fixes on R-45 plan A, the cards half: lane/memfn-r45 merged (docs-only, F22); cards.py F2-F11 (floor sized to the comparison count: noise drill P(h*!=64) 0.033/0.027 over 300 nights; gap bimodality test: unimodal void 2.0 % of nights; C3 at h*; gate fails R0; largest-surviving fallback; rerun; approx regimes void by method; identity census from the sweep); r45_reply rev 7; F1/F21/F24 spec text; review r35 filed.
- `formsfixb_report.md` — kit lane formsfixb (2026-11-17, opus): code review r35 F12-F17/F20/F23/F29 on lane/memfn-forms: G2 window family reaches past offset 64 (twins derived from the kit bounds, ruling R1; rc mixed, straddle and wide REPORT streams; long rows 500/1024 under head/deny/force; exact loop pin; deterministic breaks; every finite grid head floored; head 0 sanitized), the lever parse digits-only to MF_SPAN_HEAD_MAX, one --memfn= tokenizer; plants S3280-S3284.
- `formsfixd_report.md` — kit lane formsfixd (2026-11-17, sonnet): code review r36 G1/G9/G10/G11/G13-grid on lane/memfn-forms: G2's default pass pins the shipped head from a G2 literal 64 and its per-family loop counts equal the head-64 pass's; wide-report census floored; lever strict-parse rows (CLI and mf_lever); S727 re-anchored to kit_opt_denied; head grid asserted against cards.py; plants S3285-S3289.
- `formsland_report.md` — kit lane formsland (2026-11-17, sonnet): merged formsfixa and formsfixb into lane/memfn-forms (one docs-only conflict), applied the cross-lane doc lines, validated locally (movers 0); F15 arm-I zero-loop assertion still absent from cards.py
- `formsfixc_report.md` — kit lane formsfixc (2026-11-17, opus): review r36 G2-G8/G12-G14 on lane/memfn-forms: per-(regime, layer) floor (pool launch-sigma bound; heterogeneous noise drills 0.000, control 0.173), G3 as rulings R1 (I's reading pooled over arms with I's measured artifact; split drills 0.000, control 0.397; fast head split a recorded residual 27/100), kept-is-not-won pick, CHOSEN top, R3 over moving classes, c3 deny check, identity refusals; r45_reply rev 8; review r36 committed
- `formsland3_report.md` — kit lane formsland3 (2026-11-17, sonnet): merged formsfixe and formsfixf into lane/memfn-forms (no conflicts); validated locally (g2 quick 70358673/0, run_g2_win 151 s, cards selftest 89/0, dry failures 0, mech shard table PASS, movers 0).
- `formsfixg_report.md` — kit lane formsfixg (2026-11-17, opus): review r38 J1/J2/J3/J4/J7/J8/J9 + the class drill on lane/memfn-forms: per-pattern twin term, launches in interleaved rounds, class drill 84 rows (worst 0.020), confirm by re-run (rulings R2; power 282/274 of 300 vs 294; fast-split limit retired 27 -> 0/100), per-source identity reach, c3 vacuous reason; r45_reply rev 10; review r38 committed; selftest 182/0
- `formsfixh_report.md` — kit lane formsfixh (2026-11-17, sonnet): r38 J5 (section (4) red names the forwarded-head cause; comment claims only the parse) and J6 (G2 default pins counted directly, floored, total == default + force); S3310-S3312 DETECTED.
- `formsfixi_report.md` — kit lane formsfixi (2026-11-17, opus): review r39 K1-K6, K8, K12 on lane/memfn-forms: layout twins (I.lt, aa-twin, the confirm's fresh .cf twins; the layout twin term; the night prints its between-exe offset), R0 over the confirm, reading B, one owed list (rule/rerun, recorded G2), checked controls; r45_reply rev 11.
- `formsfixk_report.md` — kit lane formsfixk (2026-11-17, opus): review r41 L9/L5/L6/L8 on lane/memfn-forms: layout POOLS (in-TU prelude + alignment variant, per-launch draws recorded, every variant gated, dry proves per-loop phase spread and refuses) replace the layout twins (I.lt, aa-twin, the layout term, I.cf/h<N>.cf deleted); strict args + G2 record keyed by run id and sha; STOPPED: rho/heads-only/void/power drill rows miss, four questions to the kit manager.
- `formsfixl_report.md` — kit lane formsfixl (2026-11-18, opus): review r44 A-L on lane/memfn-forms (rev 13): variant x regime interaction read + cell void, per-(cell, head) layout floor, pool refusal 32-B half, confirm rounds (own draws, own I), fresh run id, CC in the exe key, K6 placed by construction, power line bracket, POWER_RECORD checked and re-pinned; dry over all cells OWED (job 420-kit-formsfixl-dry).
- `formsfixm_report.md` — kit lane formsfixm (2026-11-18, opus): review r45 FORMS8-1..5 on lane/memfn-formsfixl (rev 13.1): the interaction test against each text's own pure error (winsorized, regime-shaped, kurtosis-shrunk F), the void's whole-night scope stated, POOL_SIZE other than 4 refused at start, INTER_SHARE / coupling / SIGMA_READ_BIAS docs; POWER_RECORD re-pinned.
- `predspec22_report.md` (+ `predspec22_check.py`/`.out`: rev 22 of predicates_draft.md: `!` takes a pattern or a set, never a condition (census of every `!`, each condition site rewritten; complemented patterns checked well-founded and order-free; rev 21's 29 compound moving pairs, rewritten, 0 move); a mark inside `none` left as is and documented with the `6,` example and two avoiding spellings; the closing example per intent; one-witness stated) — lane predspec22, 2026-11-16, design only.
- `read3file_report.md` — admin lane: files plan row [COVER-SIZE-LADDER] (child of [COVER-CAP]; r27 READ-3, the code-size cap at --window-search-width=4095; unruled, record only) and appends the r30 framework note to docs/dev/meta/coordinator_framework.md.
- `condkind_report.md` (+ `condkind_evidence/`: a declarative engine for the owner's SQL model, order-swap and sabotage checked) — EXPLORATION, rules nothing: docs/design/condition_kind.md, a condition as its own kind (source row = subject, result row = one match with passes nested, condition = a test of one row, the two nots); the optional mark side by side (any text / the label's regex domain / IS NULL OR / as ruled, two transparency units; the ruled candidate = rev 22 on 346 programs, 0 differ); rulings re-read; owner questions source-row, mark-range, condition-not.
- `condkind2_report.md` (+ `condkind2_evidence/`: the no-mark model run, every marked program searched for a defaults-only rewrite, order-swap and sabotage checked) — EXPLORATION, rules nothing: docs/design/condition_kind.md Part II, the owner's SQL model without the optional mark: 314 of 314 rev 22 marked programs rewrite with one constant per label (219 with the mark deleted); one shape (a joint relation against a narrower label) needs a sentinel; the default's scope side by side; questions drop-mark, default-scope, default-value (2026-11-16).
- `defscope_report.md` (+ `defscope_evidence/`: every scope option for a default run against one battery and Part II's 339-program rewrite, order-swap and sabotage checked) — EXPLORATION, rules nothing: docs/design/condition_kind.md Part III, the scope of a default: per condition / per entry / whole statement / positional / declared / `$` reads the statement; the whole-statement reading lets an added condition admit subjects (1,666 of 68,328 pairs); "all" as SQL's ALL; question default-scope (2026-11-16).
- `searchrow_report.md` (+ `searchrow_evidence/`: a span-level evaluator for six candidates of the searched result row, order-swap and sabotage checked) — EXPLORATION, rules nothing: docs/design/condition_kind.md Part IV, searched mode: a complement that removes MATCHES (not subjects) gives both `t2 & !q` FAILS on `9:30` and `/\d+/ & !/0+/` HOLDS `7` on `0 7`; no candidate keeps that, D196's retry and "adding a condition never admits" together; questions complement-per-match, complement-retry, nested-complement (2026-11-16).
- `predspec23_report.md` (+ `predspec23_evidence/`: the ruled condition model as a two-mode evaluator, NOT on a condition implemented from the 23:48 record, order-swap and sabotage checked) — docs/design/predicates_draft.md rev 23: a new §R (one definition block, three spellings of not, the whole-text question, r31 text items, examples that moved, 118-site change table, ruling table); the mark and `all` out; questions whole-text, pass-table, group-truth (2026-11-16).
- `predspec23b_report.md` (+ `predspec23b_evidence/`: two-mode re-runs of every rewritten example and the two whole-text routes with find-all, importing predspec23's evaluator, order-swap and sabotage checked) — docs/design/predicates_draft.md rev 23 body completed: the mark, DOM and `all` gone from every live sentence, REV 23 NOTEs 0; §R.4.1 the two whole-text routes (a lookahead the hole rule already allows vs `text.none`); superseded-in-part notes on joint_condition.md and predicates_future.md 3/6/8/11/12; question lookahead-labels (2026-11-17).
- `predspec23c_report.md` (+ `predspec23c_evidence/`: imports predspec23b's evaluator and overrides the `|` search order to branch-major; two-mode re-runs of every count it touched, order-swap and sabotage checked) — docs/design/predicates_draft.md rev 23.1: review r33's fixes (branch-order stated and the evidence engine corrected, `when` with its mode, L83 under NOT, default.unused polarity-aware, the §5.2 error after polarity, a condition its own kind, place table, hit list, find-all not monotone); predicates_future.md items 15-16; questions pass-and, condition-or (2026-11-17).
- `file34_report.md` — files review r34 (round predspec231, re-check of predicates_draft.md rev 23.1) with the manager's dispositions (NOT STABLE; branch-order withdrawn; owner questions branch-scope and record-under-not); critic skill rows (fix-induced verifier-number diff, mode-closure find-all place, ruling-check derivation, coordinator setup-result check), guide lesson, framework note (2026-11-17).
- `file40_report.md` — files review r40 (round predspec24, re-check of predicates_draft.md rev 24) with the manager's dispositions (NOT STABLE; nine owner questions by slug, pass-own-labels not asked; fixes in lane predspec241); critic skill rows (simulate anchored/`\b`/lookahead operand drill and the labels-compared key check, mode-closure CAPTURE-STATE drill, COMMON SWAP-can-fail), guide lessons, framework note (2026-11-17).
- `file42_report.md` — files review r42 (round predspec242, confirming re-check of predicates_draft.md rev 24.2; number repeats the August r42) with the manager's dispositions (NOT STABLE narrowly; empty-pass, outer passes, four entailed closures and test.never told; operand-context narrowed and looped-warning asked; fixes in lane predspec243); critic skill rows (COMMON quotes the subject's rule; nullable-body and two-depth pass-form drill; temporal-rule lookaround drill), guide lessons and framework notes.
- `file43_report.md` — files review r43 (round predspec25, re-check of predicates_draft.md rev 25 spanning 24.3-25) with the manager's dispositions (eleven groups A-K all FIX-NOW/PLAN; owner questions number-names, hole-in-filter, hit-carry, product-order, value-is-pattern, path-and-ambiguity, backref-across-parts; "right side of `&`" corrected as the manager's slip); critic skill additions (simulate parser-predicate diff, ruling-check record-restatement diff, fix-induced withdrawn-term grep, COMMON ships the last-reviewed diff, COMMON says a failed final reply needs no escalation), guide lessons, framework note (2026-11-18).
- `predspec23d_report.md` (+ `predspec23d_evidence/`: reads the predspec23/23b/23c/searchrow engines and re-runs every line under §2.2's canonical numerals, plus review r34's witnesses; order-swap and sabotage checked) — docs/design/predicates_draft.md rev 23.2: review r34's fixes (counts under §2.2, L83 281, `t2 & !q` 2,940, closing default `m = 0`; branch-order withdrawn -> branch-scope OPEN; record-under-not, when-meaning, polarity-rule, complement-place, hit-list asked; one consolidated open-questions table); predicates_future.md items 17-18 (2026-11-17).
- `pathimpact_report.md` (+ `pathimpact_evidence/`: a PCRE path enumerator checked against Python `re`, the earlier engines re-run under the rule, every worked line, property and OPEN candidate under (ii) beside rev 23.2's (iii); order-swap, sabotage and the (iii) rule switch checked) — DESIGN EVIDENCE, rules nothing: the owner's 2026-11-17 branch-scope ruling (a condition is one more piece; it backtracks into `|` and every choice point) measured against predicates_draft.md rev 23.2: 30 lines and 1 engine line move; section 4.5's "filters the parse, never steers it" and the "adding a condition can admit" claim reversed; seven points OPEN.
- `rxmodel_report.md` (+ `rxmodel_evidence/`: a ctypes harness on libpcre2-8 with string callouts, and one model script that loads pathimpact's engine in memory and compares every regex model with every candidate; sabotage checked) — DESIGN EVIDENCE, rules nothing: a regex model for each open predicate choice (the owner's 2026-11-17 direction), run on PCRE2 10.46: the callout base model equals the branch-scope rule; U1, C1, LA1, NA1, the hit list, EXISTS and the `when` filter form have exact models; regex's NOT is two-valued (contradicts condition-not's absence rule) and its `&` is in context (the 11-15 string-set ruling is `A & (0: B)`); the owner's lazy-gap `occurrences` model re-enters (H2); loop passes, all hits and the whole-subject gate written as noted exceptions (2026-11-17).
- `lastpass_report.md` (+ `lastpass_evidence/`: loads pathimpact's path enumerator and rxmodel's libpcre2 harness; every catalogued looped-label line of predicates_draft.md rev 23.2 under both defaults in three modes, R checked against libpcre2, the T switch and a sabotage) — DESIGN EVIDENCE, rules nothing: owner question last-pass-default (a looped label read after its loop: every pass, or the last pass that set it, regex's): 16 of 104 bare looped-label lines move; pass-table, pass-and, loop-condition dissolve for the bare label; the named every-pass request's minimum; under the one-pattern `occurrences` every-hit questions need committed hits (2026-11-17).
- `archreview_report.md` — [ARCH-STEP] unit A2 (2026-11-17, lane archreview, opus; read-only, rules nothing): architecture-level review of the tree at cd781a306 with re-run review metrics (function census 2,657 functions, 2 include back-edges, 154 clone groups): decisions still chains (a table's answer re-dispatched in emitters, request refusals, CLI options, per-kind leaf lists), parallel mechanisms (width/first-set walks, sat arithmetic, text re-read), contract-less seams (Job/Ctx blackboard, call-level back-edges, emit_dfa.c as shared core, post-render string splices), where COVER-CAP/COND-FAMILY/FLAG-DEMOTE/S4/VLOOKBEHIND/stream land, 11 options (4 not worth it), guide gaps.
- `rxlib_report.md` (+ `rxlib_evidence/`: the construct definitions as an expander, three before/after examples on libpcre2-8 against Python `re` intent oracles, the separator loop against a split oracle, every section-7 candidate run; sabotage checked) — DESIGN NOTE `docs/design/rx_module.md` (rev 0, rules nothing): the owner's `rx` module and sequence operator (predicates_future 21) with the quantifier operators (rulings R2): 25 constructs, each as regex text and level; the draft's §2.5 no-concatenation lean and `join`/`list_of` as the starting point; findings: a two-copy separator loop reads the FIRST item under PCRE's duplicate-name rule, assertions cannot be `€` operands under the hole rule, `(?:\d+)??` is not `\d*?`; eleven owner questions (2026-11-17).
- `archgoals_report.md` — [ARCH-STEP] unit A3 (2026-11-17, lane archgoals, opus; documents only): docs/dev/guide/architecture.md made the live architecture document: five ranked goals (DRAFT), per-rule HISTORY and BEFORE DESIGN lines, the stale `dfa_pfs[]` idiom corrected, eight NEW draft rules from A1/A2, and a 22-row ride-along register (+ considered-not-adopted list); questions for the owner.
- `predspec24_report.md` (+ `predspec24_evidence/`: loads lastpass's engine (pathimpact's path enumerator, rxmodel's libpcre2 harness) in memory; a 68-line catalogue under rev 24 and rev 23.2, the old meanings, 20 callout models on libpcre2, properties, every open candidate, whole-text legality; order swap, sabotage and a rev 23.2 switch checked) — predicates_draft.md REVISION 24, the owner's 2026-11-17 rulings (regex behaviour): §R replaced (two-valued conditions that re-enter the pattern, the last pass, `when` = `x & (NOT c | p)`, the one-pattern occurrences, noted exceptions), 28 of 68 lines move, every old meaning written and run at 0, whole-text legal in WHOLE mode (the searched form's missing rule named), the SQL picture's atomic clause refuted for an inner condition; open table rebuilt (2026-11-17).
- `archroles_report.md` (+ `archroles_evidence/`: a retro architecture note for the lookaround module at 74947afd8) — [ARCH-STEP] unit A4 and A6 first half (2026-11-17, lane archroles, opus; documents only): the `pcrec-architect` writer skill (procedure, site-map classes, the note template, size trigger PROPOSED) and the `pcrec-critic` ARCHITECTURE mode (four A lenses: aggregation, site-map completeness, register, first-unit identity; goals, seam and ruling lenses extended); the retro test named the D70 union, the width library below parse and the context table, and changed the template (generic writers, binding checks, D-row revisit triggers).
- `archgoals2_report.md` — [ARCH-STEP] goals revision (2026-11-17, lane archgoals2, opus; documents only): docs/dev/guide/architecture.md part 1 reshaped to the owner's review and in his order (contained decisions with tables as the technique; data with its code via accessors, NEW; module vs layer seams); layer direction merged into the call-level layering rule; NEW rules for accessors and module seams; D185 addendum (manifesto principle 7/F4 scoped); pcrec-architect gains the `ACCESSOR` site class.
- `archgoals3_report.md` — [ARCH-STEP] goals revision 3 (2026-11-17, lane archgoals3, opus; documents only): docs/dev/guide/architecture.md to the owner's "shape-goal: I agree" and his judgement statement: four goals (the shape goal is now a rule under data-with-its-code), a judgement section (goals weighed; small noted deviations as part-3 register rows; "settling until <event>"), part-3 row kinds and status values; architect and critic skills report noted deviations.
- `predspec241_report.md` (+ `predspec241_evidence/`: lane predspec24's engine with review r40's five fixes (body conditions carry, loops export every label, `&`/`!B` on the stretch's own text, labelled WHOLE keys, an ORDER CHECK replacing the swap); 38 libpcre2 callout models; PART Q the owner questions with every candidate, the pass-own-labels candidate and its ramifications, operand-context) — docs/design/predicates_draft.md rev 24.1 (2026-11-17, lane predspec241, opus; DESIGN ONLY): review r40's fixes, exception-rule applied (§R.6 and the looks-like-regex list), eleven owner questions in §R.8, none chosen; predicates_future.md item 22.
- `archbackflow_facts.md` — [ARCH-STEP] fact sheet (2026-11-17, a read-only sonnet agent for the manager): the emitter-to-driver back-flow classified (which Job fields the emitters write and who reads them; which limits are measured on emitted text and which in plan units; the size-cap ladder's rungs); evidence for the owner question emitter-backflow; its field list is the agent's own enumeration, marked INFERRED.
- `predspec242b_report.md` (+ `predspec242b_evidence/`: executes predspec241's engine in memory with its pass-own candidate as the rule plus the outermost view; helper-group libpcre2 callout models; the switch back to rev 24.1 byte-identical; sabotage caught) — docs/design/predicates_draft.md rev 24.2 (2026-11-17, lane predspec242b, opus; DESIGN ONLY): the owner's evening rulings on labels in loops (after-loop-read, nested-pass, the black-box principle, a matching language): 17 of 68 catalogue lines move, §R.4 23 of 23 at 0 with W1c's optional item restored, joint-last-pass dissolves, six new owner questions by slug.
- `archtiers_report.md` — [ARCH-STEP] five-tier restructure (2026-11-17, lane archtiers, opus; documents only): docs/dev/guide/architecture.md re-cut into the owner's tiers (high-level rules = the four goals under the gate; sub-rules grouped under each, plus "rules that serve the gate" and "how a design is written"; corollaries with "follows from" lines; considerations; evidence and history), all 27 rules moved word for word (seven pointer edits listed), the placement a DRAFT for the owner; the architect and critic skills' part/goal references updated.
- `predspec243_report.md` (+ `predspec243_evidence/`: executes predspec242b's engine in memory with three fixes, the trailing empty iteration a pass, the pass forms on the outermost loop's passes, FIND-ALL as PCRE2's global loop; the structural-unrolling libpcre2 model as the control; 0 changed lines of rev 24.2's answer file; sabotage caught) — docs/design/predicates_draft.md rev 24.3 (2026-11-17, lane predspec243, opus; DESIGN ONLY): review r42's fixes as the manager disposed them; §R.8 split into the manager's readings told and the questions still asked.
- `predspec244_report.md` (+ `predspec244_evidence/`: a new small path enumerator with three label rules (the one rule, rev 24.3's, the capture); the marker model on libpcre2 as the control; 82 of 82 printed label lines of rev 24.3 reproduced; sabotage caught) — docs/design/predicates_draft.md rev 24.4 (2026-11-17, lane predspec244, opus; DESIGN ONLY): one label rule (branchings reset), the hit list atomic and anchored, the filter sentence, join order, zero-place; §R.8 re-cut with one spellings list.
- `predspec25_report.md` (+ `predspec25_evidence/`: predspec244's engine loaded in memory, an rx-module expander, a value-hole instantiator with libpcre2 as the legality judge, a numbering step, the static-order model as a control; 42 of 42 checks, sabotage caught) — docs/design/predicates_draft.md rev 25 (2026-11-17, lane predspec25, opus; DESIGN ONLY): pass-start-read, array-slot, label-flow (revising shared-label), numbers by the nearest pattern, label numbers tried; the warnings set (`pcrec.`, library paths); the rx module (sequence operator, holes by position, counts, one repeat, nine postfix operators); five new owner questions.
- `predspec251_report.md` (+ `predspec251_evidence/`: predspec25's engine loaded in memory; review r43's answer-level witnesses re-run on libpcre2 and the one-rule engine, 25 of 25 checks; sabotage rows for the product order, the joined copies, the parse clause and the operator order, each caught) — docs/design/predicates_draft.md rev 25.1 (2026-11-18, lane predspec251, opus; DESIGN ONLY): review r43's fixes A-J as the manager disposed them; "an `&` operand" (the manager's slip corrected); one operator table; seven owner questions (number-names, hole-in-filter, hit-carry, product-order, value-is-pattern, path-and-ambiguity, backref-across-parts); rx_module.md superseded banner.
- `predspec26_report.md` (+ `predspec26_evidence/`: a standalone libpcre2 model of the owner's 2026-11-18 rulings, 111 of 111 checks, 13 sabotages each caught; manager readings checked) — predicates_draft.md rev 26: the 11-18 rulings folded, §R rebuilt on ONE PLACE TABLE, the value hole fleshed out (lane predspec26, 2026-11-18).
- `layoutrow_report.md` — plan row [LAYOUT-DRAW] (one shared layout-draw module for the layout-control family; not started, harness tooling) and three simulate/perturbation-lens lessons from kit round r44 in docs/dev/guide/critics.md (2026-11-18, lane layoutrow, sonnet; DOC ONLY).
- `file47_report.md` — files review r47 (round predspec26, re-check of predicates_draft.md rev 26) with the manager's dispositions (A1-A6, B1-B13, C1-C4, D1-D5 FIX-NOW, E1 PLAN, the conditional FREEZE DRIFT folded; owner questions number-in-loop, backref-label, hit-carry-depth, caller-ambiguous); critic skill additions (second-place edge case, mutate one arm of a cited check, restructure mapping, minimum witness length in COMMON, one lens per drill topic), guide lessons, framework note (2026-11-18).
- `predspec261_report.md` (+ `predspec261_evidence/`: predspec26's engine copied with review r47's evidence fixes in place, PARTS R47 and COND added; 156 of 156 checks, 29 sabotages each caught) — predicates_draft.md rev 26.1: review r47's fixes and the owner's conditional rulings (guarded form, when-default/test/peek, single argument an error, `then` required) (lane predspec261, 2026-11-18, opus; DESIGN ONLY).
- `predspec27_report.md` (+ `predspec27_evidence/`: standalone, PARTS BL, VD, UT, Q, TT; 21 of 21 checks, 8 sabotages each caught) — predicates_draft.md rev 27: one type (a match is an rx; two forms of each operation; UNDER CONSTRUCTION), backref-label = capture, value-hole ruled; the manager readings tested (14 supported, 2 not, 2 untestable) (lane predspec27, 2026-11-18, opus; DESIGN ONLY).
- `predspec271_report.md` (+ `predspec271_evidence/`: standalone, PARTS B, C, D, K, J, H, A, CL, I, TT; 16 of 16 checks, 9 sabotages each caught; earlier models re-run byte for byte) — files review r48 (predspec27) with the manager's RULED dispositions and writes predicates_draft.md rev 27.1: every ruled fix A-N, P-V (array-lift answers back to RULED, the m1 array consequence withdrawn; unset-in-hole and construction-line re-cut; the number domain, the composition rule, path order, written order); owner questions hole-flags, hole-reads-capture, construction-line, under-construction-class, number-domain; predicates_future item 31 (2026-11-18, lane predspec271, opus; DESIGN ONLY).
- `predspec28_report.md` (+ `predspec28_evidence/`: standalone, PARTS PW, NW, FL, AC, UN, CN, HR, SN, DW, TT; 19 of 19 checks, 14 sabotages each caught): predicates_draft.md rev 28, the fold of the owner's 2026-11-18 evening rulings (nine + array-in-hole by the rulings file).
- `predspec281_report.md` (+ `predspec281_evidence/`: standalone, PARTS PR, CO, PO, FF, NW/NE, NC, SN, DD, RC, TT, UN, PW; 28 of 28 checks, 22 sabotages each caught): predicates_draft.md rev 28.1, review r52's fixes as the predicate manager ruled them, numeral-width RULED canonical (rulings file R1); review r52 filed.
- `predspec29_report.md` (+ `predspec29_evidence/`: standalone, PARTS PO, FF, CO, NE, DD, SC, TA, TB, PL, AC; 28 of 28 checks, 22 sabotages each caught): predicates_draft.md rev 29, the owner's six 2026-11-19 rulings folded (padded-order, flags-scope, class-order, dollar-diagnostic, number-edges, same-name-count) and plus-operands (rulings file R1), the manager's readings 1-19 tested, tasks T-a..T-c
- `predspec291_report.md` (+ `predspec291_evidence/`: standalone, rev 29's PARTS plus TX, FA, SQ and the review r54 checks; 41 of 41 checks, 35 sabotages each caught): predicates_draft.md rev 29.1, review r54's P29-1..16 applied as the predicate manager ruled them (parsed alone, one warning trigger, the dollar form on the parse, the hint by place), padded-lazy-sparse RULED "stated behavior" (rulings file R1), the manager's readings 1-4 tested; review r54 filed
- `archdense_report.md` — [ARCH-STEP] pilot on [REQ-PAST-LAST] (2026-11-18, lane archdense, opus; architecture only): docs/design/dense_hit_arch.md (full form, 5 decision sites; one remodel first, U1 the kit presence reply widened from leftmost hit; register row P1 proposed, the resume-after-failure family; owner questions lookahead-home, streaming-meaning, scan-reentry-too, gate-comparator, split-deny); ten skill-friction items.
- `archdense2_report.md` — fix round on review r49 (2026-11-18, lane archdense2, opus; architecture only): filed docs/dev/reviews/2026-11-18-r49-archdense.md (+ dir) with the manager's RULED dispositions; docs/design/dense_hit_arch.md DRAFT rev 2 (groups A-L applied as ruled: walk, scan admission and kept-hit declarations as sites; U1 split U1-k/U1-p; two request texts; cadence row P2 proposed; one owner question, lookahead-home).
- `archlook_report.md` — [ARCH-STEP] pilot on a real feature (2026-11-18, lane archlook, opus; documents only): docs/design/req_lookaround_arch.md, the architecture note for [REQ-LOOKAROUND] (span_arms L1-L3) at main 57fcb5737: full form, 28 sites, five no-change remodels that land first (RbRuns builders, K stated/none, one landmark-move emitter, one scan-member pick + consumed-extent accessor, an lb_max accessor), owner questions context-producer-home and remodel-go, and the SKILL FRICTION list for the pcrec-architect skill.
- `archlook2_report.md` — files review r50 (archlook: ARCHITECTURE round on req_lookaround_arch.md) with the manager's ruled dispositions and round files (plan line cites scrubbed to tags), and revises docs/design/req_lookaround_arch.md to DRAFT rev 2: A1-A18 applied as ruled (MF_SITE_ABI 29; never family one home, READY-5 listing kept; RM-3 arithmetic only, two A-POSDOM rows; anchor-map binding lists; offset-bound family; owner questions context-producer-home (D172, [CTX-FACTS-NEG] fork) and remodel-go (census first)) (2026-11-18, lane archlook2, opus; documents only).
- `landarch_report.md` — landing of the two architecture notes (2026-11-18, lane landarch, sonnet; docs only): lookaround note rev 2.1 (confirm critic's ten edits), lane/archdense2 and lane/archlook2 merged, register rows 21-29 entered, size moves, ledger line
- `predrole_report.md` — session role `pred` for the predicate-language manager (2026-11-18, lane predrole, sonnet; harness scripts only): session_role, post_compact.sh (pred wake + owner re-entry), monitor_unread.sh (silent for pred), tests/hookrole.test extended (22 pass), docs; gestalt read, unchanged.
- `spanarms7_report.md` — span_arms.md rev 3 (2026-11-18, lane spanarms7, opus; design only): L1-L3 re-based on req_lookaround_arch.md ACCEPTED rev 2.1 at main 8993b8f82 (§14: D-1..D-16 answered, item form (a) SHARED via the head column, never rows shared with derive.c, K three-state with omin = min(0, K), order L1 → L3 → L2; §12 rev 3 D168 addendum text); readings m1/m3 supported, m2 not as worded; owner questions none
- `spanarms8_report.md` — review r51 filed (dispositions RULED) and span_arms.md rev 3.1 (2026-11-18, lane spanarms8, opus; design only): all 47 r51 findings applied as ruled (D-8 guard per row + end clamp, empty consumed extent, `++ rg` to L2, never rows as kindrow.def's NEVER column RM-6, census stop on the model, spec hunks); RULING-5 facts ([CTX-SIDES-PRODUCER]'s trigger fired 2026-10-23)
- `covland_report.md` — [COVER-CAP] landing prep (2026-11-19, lane covland, sonnet): merged memfn-relabel64 + main (six doc conflicts); STOPPED: at a lowered cap the width-4095 cover compile fails rc 1, contradicting limits.md [3.12¶4]; no spec edit, no cloud suite.
- `covtri1119_report.md` — triage of the cover-cap line's cloud reds on 52afb3a81 (2026-11-19, lane covtri1119, sonnet): test shard 1 timeout (g2 window family +34% wall vs the 35 min limit; limit_min 50), mech S526 (stale row, new memfn_sites.h assert; BUILD-REFUSED) and S1138 (const mf_wspan.set; plant casts); no src/ change
- `preddoc1_report.md` (+ `preddoc1_evidence/`: 36 of 36 checks, 33 plants each caught) — the PILOT of the reorganized predicate documents (2026-11-19, lane preddoc1, opus; design only): the six `docs/design/predicates*.md` files, `core/principles/*` and `core/holes/*` in full with the owner's 2026-11-19 rulings, the rest skeleton; the manager's readings 1-12 tested (new owner question bare-condition-labels); `docs/dev/pred/doc_ratchet.tsv`; the lint's two L4 limits proved (rulings file R1, R2)
- `preddoc2_report.md` (+ `preddoc2_evidence/`: 25 of 25 checks, 17 sabotages each caught) — the predicate documents moved to `docs/design/predicates/` (2026-11-19, lane preddoc2, opus; design only): lint L1-L12 (principle, skeleton, see, was/formerly, module/default; mutation 212/196/16/0), `scripts/entry` resolves a previous tag; principle statuses, zero-values split; `peek`, `when`, its test and `rx.repeat` moved to the library with run bodies (the consuming-test warning stays core)
- `preddoc3a_report.md` (+ `preddoc3a_evidence/`: 40 of 40 checks, 21 sabotages each caught) — core part A of the predicate documents converted (2026-11-19, lane preddoc3a, opus; design only): `core/model`, `core/patterns`, `core/labels`, `core/conditions`, `core/filters` in full (28 ruled, 2 reading, 3 open: group-truth, caller-ambiguous, number-in-loop as new pieces); a path model of the ruled words with lowering and printed-answer controls; the manager's readings 1-3
- `preddoc3b_report.md` (+ `preddoc3b_evidence/`: 17 of 17 checks, 17 sabotages each caught) — core.md's values, arrays, operators, diagnostics and spellings converted in full and the new section core/modules (the owner's 2026-11-19 import rulings) (2026-11-19, lane preddoc3b, opus; design only): 21 ruled, 7 reading, 3 open, 2 under-construction; parked/import-symbols/import retired into core/modules/import.
- `preddoc3c_report.md` (+ `preddoc3c_evidence/`: 23 of 23 checks, 21 sabotages each caught) — the predicate library converted and the parked file finished (2026-11-19, lane preddoc3c, opus; design only): every `?`/skeleton library piece bodied or primitive (15 ruled, 18 reading, 2 open, 3 under-construction; new limited, length, month_numbered, capture, each); all 38 ideas-file items parked with trigger and source; import-symbols deleted (8 L5 record-tag failures left as allowed); census 61 of 72 rows accounted.
- `preddoc4_report.md` (+ `preddoc4_evidence/`: 17 of 17 checks, 17 sabotages each caught) — review r59's design-bearing findings applied to the predicate documents (2026-11-19, lane preddoc4, opus; design only): padded's body fixed to count holes and built from its text; one piece each for `0` and negation; new core pieces comparisons/tuples/computed-labels/metadata/negation/standard-library/naming; library some/count/every-pass/assert/pattern/eval; R-1: every call-form provided name in the library with a `defined:` line (15 native); lint 4573 passed, 0 failed.
- `preddoc5_report.md` — review r59's lists homed and the review filed (2026-11-19, lane preddoc5, opus; design only): 33 rulings, 59 slugs, 36 names, 25+7 rejected candidates, each with a disposition; parked entries' sources as classed rulings items; new under-construction library pieces with `defined: ?`; doc_format's `defined:` line and "the core holds syntax and meaning"; no status rose to ruled; lint 4850 passed, 0 failed.
- `preddoc6_report.md` (+ `preddoc6_evidence/`: 10 of 10 checks, 9 sabotages each caught) — review r60's FIX-NOW batch applied to the predicate documents and the review filed READY WITH NAMED RESIDUALS (2026-11-19, lane preddoc6, opus; design only): positional list open for tuple and map, the effects as library pieces, the looped warning as last ruled (open looped-warning), source-row, one body each for contains/endsWith, open call-forms, `rx.digit`, condition-group restated from the draft, five rejected lines, three slugs homed; doc_format's DELETE form.
- `predloop_report.md` (+ `predloop_evidence/`: 20 of 20 checks, 20 sabotages each caught) — the owner's ruling class-positions (nested loops, classes descending) folded into the predicate documents (2026-11-19, lane predloop, opus; design only): class-positions and class-index merged, class-value opened; the manager's reading (c) lazy + greedy NOT SUPPORTED (`12`, not `123`).
- `predasc_report.md` (+ `predasc_evidence/`: 24 of 24 checks, 26 sabotages each caught) — the owner's ruling quantified-order (PCRE's priority order; classes lowest to highest; sorting only when asked) folded into the predicate documents (2026-11-19, lane predasc, opus; design only): class-order, enumerate, class-value, left and sort restated; 9 printed lines changed, the bounded lazy + greedy lift reports `123` again.
- `predfix61_report.md` (+ `predfix61_evidence/`: 15 of 15 checks, 13 sabotages each caught) — review r61 (predfold1119)'s FIX-NOW items F-A..F-M applied to the predicate documents as the manager ruled them (2026-11-19, lane predfix61, opus; design only): export statement 3 closed under `_` part labels, the polarity of an always-unset read, the composed partition, "visible" for "whole rx"; four open pieces (flat-read-outside, bare-nested-scope, array-vs-passes, class-hole-order); the review filed with its directory.
- `l1build_report.md` — span_arms L1 steps (1)-(2) (2026-11-19, lane l1build, opus): the census first (`l1build_evidence/census_l1.py`, an exact-set byte model + the base compiler's facts of the narrowed spelling, TOP set step; 54 predicted movers, all corpus fixtures: 51 dead, 3 req_set/req_byte; 0 bench; §14.4's 26 expected rows agree, req_set_maxoff added), then RM-1 (stated empty `RbRuns`/`ReqRun`), RM-6 (kindrow.def NEVER column read by derive.c via `pcrec_never_by_row`), remodel 3 (the head's per-kind rule `pcrec_ph_node` in desc.c, `anf_head` its first caller); S1638-S1641, S1891 re-aimed; identity gates and mech rows OWED as box-queue jobs; the feature not built.
- `l1wclass_report.md` — triage of lane l1build's test-cpset-structure red (2026-11-19, lane l1tri renamed, sonnet): the wclass census [5b] bans a shared A_CLASS/A_WCLASS label run that remodel 3 introduced; A_WCLASS given its own arm in desc.c and altnf.c, answer-identical.
- `l1fix_report.md` — review r53's FIX-NOW items on lane/l1build (2026-11-19, lane l1fix, opus): F1 twin case `^a|(?!^)b$` + S3355 (negative-LOOK NEVER override), F2 S3356 (A_CAT NEVER cell; S899 re-described), F3 altnf_rules.rxt S-b block + S3357 (head rule's BREF wall), F4 SUBJECT-numbered anchor map, F6 derive.c leaves read the NEVER row and a NODE row fails loudly, F8 ph_wmul reads pcrec_sat_mul, F9 loud NULL body, F10 docs (+F7 row-5 note), F12 CENSUS-VERDICT line + rc; byte-identical src commits gated by emit_sweep/ident_check.
- `l1feat_report.md` — span_arms L1 the FEATURE (2026-11-19, lane l1feat, opus): E-5i lookaround item (lookahead head, lookbehind description reversed, A_CTX set), RbRuns lg/rg/never with rr_cat's CAT-R/L/EDGE meets and ALT's post-step, TOP (RB_ROW_EACH, no rows) + set step, the `dead` why, the `look` arm; facts_listing §4.1.3¶1/¶1a/¶4a; spanarms.rxt §5.7 L1 rows (libpcre2-8), [facts-look], reqcube WIT ws4, mech S3365-S3383 + S1925 re-aimed; two-sided compare 54/54 model movers agree, 249 observed-only classed by explain_l1.py (leaf-dead, spelling, rep-copy, utf8-only); identity/mech/axes/test queued (OWED at handoff).
- `l1tri2_report.md` — triage of the red make test on lane/l1build (2026-11-19, lane l1tri2, sonnet): rxtsource census pins and startset vm manifests re-pinned for r53 F3's altnf_rules block; the site census gains a fixed DFA_HAT witness (its strided sample dropped the only one); no regression.
- `l1ttri_report.md` — triage of the red make test on the L1 landing branch (2026-11-19, lane l1ttri, sonnet): empty-engine manifest +10 never-match patterns; stackdepth regression fixed by splitting the lookaround body descent from the item frame (req.c); memfn-arch adx subject hits stopped for a ruling.
- `l1ftri_report.md` — triage of the red identity job on lane/l1feat (2026-11-19, lane l1ftri): a JOB defect (the grep copied emit_sweep's rc=1 trailer); ident_check 0 unexplained; fixed `l1ftri_evidence/ident.sh`.
- `l1d27_report.md` — span_arms L1 D27 blinded witnesses (2026-11-19, lane l1d27): 88 witnesses (A run joins, B dead, C controls), answers identical to libpcre2 on both engines, 29 listing shortfalls in five findings F1-F5.
- `l1ffix_report.md` — review r55 FIX-NOWs and the D27 dispositions on L1 (2026-11-19, lane l1ffix, opus): CAT-SET back in rr_cat (choice-free set), the pin claims only walk-proved positions, one never leaf on an empty position, spec hunks, sabotage rows re-aimed, the compare instrument revised; D27 F1-F5 stated limits checked by tests/lookaround/d27_l1/.
- `l3build_report.md` — span_arms L3 remodel commits (2026-11-20, lane l3build, opus): RM-2 (`PfBound`, K's three states, the -1 sentinel retired), RM-3 (`emit_req_move_open`, one move-arithmetic emitter), RM-5 (`pcrec_lb_max`), RM-4 (`pcrec_run_scan_index`), remodel 5 (`rn_cmp`); S463/S467/S1957/S3075/S470/S809/S901/S453/S474 re-aimed; identity, trace, mech and make test queued as box-queue jobs; the feature not built.
- `k146fix_report.md` — K146 fixed (2026-11-20, lane k146fix, opus): the VM emitter and vm_cost dispatcher arms in their own frames (PCREC_OWN_FRAME), island/revdet scratch split out; new `lookrep` DEPTH_FAMILIES row, 297,536 B at depth 250 (main SIGSEGV from 180); zero emitted-byte movers; limits.md §3.10 re-measured.
- `k147fix_report.md` — K147 and K149 fixed (2026-11-20, lane k147fix, opus): possessify's FIRST fold on an explicit arena stack (`first_eval`; arm B's re-entry costs no C stack), own frames for gk_build, pss_walk, pss_rep and startset's ss_walk; DEPTH_FAMILIES rows brefrep, brefsrep, litrep, ncaltrep; zero movers; limits.md §3.10 restated; proposed filing: compile_ast (ir/nfa.c) at 440,176 B on `(?:abc|abd(…abe)*)*`.
- `k147f2_report.md` — review r64 applied to the K147 fix (2026-11-20, lane k147f2, sonnet): limits.md §3.10 ¶1-¶5 and the limits.def rows restated from the worst-position measurements (344,560 B margin-bearing worst; K152 literal-branch nest 440,560 B), DEPTH_FAMILIES rows for `*+` and the trailing element, B-depth BOUND cells K=64/65 + sabotage S3440, gk_build/ss_walk onto PCREC_SPINE_EACH, stale names, K152 + [K152-NFA-DEPTH] + [ARENA-REGROW] filed, pcrec-critic process changes.
- `k152fix_report.md` — K152 fixed (2026-11-21, lane k152fix, opus): the NFA builder's `compile_ast` arms in their own frames (`PCREC_OWN_FRAME`) and one recursion site in `nfa_cat`; witness 306,032 B (base dies), plain nest 293,744 B (base 440,176), litpost 317,744 B, the new worst; DEPTH_FAMILIES nclitrep/litpost/nclitpost/litcompound; S3470; limits.md §3.10 restated; 0 emitted-byte movers.
- `specfix2_report.md` — review r70 applied to the spec_mod0 suite (2026-11-21, lane specfix2, sonnet): known-findings waiver keyed on the full disagreement, stale line honest, doc counts, [SKIP-VISIBLE] plan row, critic-skill waiver-flip line.
- `specland_report.md` — landing of lane/specfix2 on main (2026-11-21, lane specland, sonnet): merge 559289e85, three keep-both conflicts (plan.md, this index, the critic skill row), make test-spec 14/14, push held because CI on origin/main was still running.
- `bspan3_report.md` — block_span.md rev 3 (2026-11-21, lane bspan3, opus; kit design lane): review r68 applied (population 3 bench sites, SPAN-SEED, U2b a machine-code census only, the `wrap-differs` owner fork, the C18 amendment, one selector writer, T-vscan on R7w); design only.
- `bspan4_report.md` — block_span.md rev 4 (2026-11-21, lane bspan4, opus; kit design lane): review r69 applied (stretch list stored once, `fn_selector` lifted only, SPAN-SEED a committed `.rxt` with MEMFN_CLASS + per-check wiring, C-own stretches, the C18 -O0 rule re-worded and drilled at B 16/32, identity-gate mask drilled on a real bump (M9 found), CANDIDATE until every bench box); design only.
- `bsu1_report.md` — R-47 unit U1 of block_span.md (2026-11-21, lane bsu1, opus): rev 4.1 (r71 applied); `wf_span_head` becomes the span form table wfS (T-deny/T-force/T-lever/T-head, contracts), the stretch list stored once, skip a plan fact, w->head retired; SPAN-SEED .rxt (41 patterns, 1145 cases); identity gate 0 movers over 10 arms x 2 engines, no mask; S3278-S3282 re-aimed.
- `bsu2_report.md` — R-47 units U2 and U2b of block_span.md (2026-11-21, lane bsu2, opus): the vector span's wrapper (T-vwin/T-vscan, vs<j> + `__body` + the selector through the lifted `kit_selector`, the `span-vector` deny at both layers), abi 109 -> 111, SLOT-1/2/7, the deny identity gate (tests/memfn/span_vector_identity.py, 0 differences, movers = the V sites 28/20), MEMFN_CLASS/DIFFER_PINS pinned at the measure; U2b machine-code census GREEN (bench sites IDENTICAL, 48 of 128 grid DIFFERS).
- `bsu2fix_report.md` — review r75 fixes to R-47 U2 (2026-11-21, lane bsu2fix, sonnet): the identity gate floors/V-site diff shape/named abi-checked mask rows/x86-64 layer, trace readers tolerate wfS tags, `fd_tables_check` (+S3510), block_span.md rev 4.2 (D201 add. 4, `wrap-clang` open), spec/help text; abi stays 111, no emitted byte moved.
- `predscope_report.md` (+ `predscope_evidence/`: 20 of 20 checks, 21 sabotages each caught) — the owner's rulings of 2026-11-21 folded into the predicate documents (lane predscope, opus; design only): pure-label (statement 5 narrowed to captures; `[x = A]` a label and no capture), the `_` labels, zero-in-definition (`0` per definition), his three scope examples in bare-nested-scope (still open for a label of the user); a new under-construction piece lib/structural/capture/add-on; the manager's readings tested.
- `predarr_report.md` (+ `predarr_evidence/`: 17 of 17 checks, 17 sabotages each caught) — the owner's rulings of 2026-11-21 array-vs-passes (a) and joint-in-some folded into the predicate documents (lane predarr, opus; design only): the group questions and `h[k]` read the array of settings (lib/counting some, count, occurs revised; the array piece ruled; group-truth and every-pass re-put, still open); a joint entry inside a group question refused, "same item" written on the item (user-doc list item 30). Owner questions left: record-in-some, count-several; group-truth's close proposed.
- `predfix77_report.md` (+ `predfix77_evidence/`: 20 of 20 checks, 20 sabotages each caught) — review r77's ruled dispositions (predfold1121, A1-A12, D1-D13) applied to the predicate documents (lane predfix77, opus; design only), with the owner's array-in-piece ruling (b) of 2026-11-22 (a bound piece's group question reads only what it can see; "or A SEQ /B definition/" in place) folded; bound-condition kept open with his position (b) stated; the review filed as docs/dev/reviews/2026-11-21-r77-predfold1121.md.
- `predbound_report.md` (+ `predbound_evidence/`: 21 of 21 checks, 20 sabotages each caught) — the owner's rulings of 2026-11-22 bound-condition (b) and count-in-set (b) folded into the predicate documents (lane predbound, opus; design only), with binding-prefix (ruled, R-1), values in a joint entry (R-2) and label-reference ruled "required" (R-3; this lane's programs re-spelled, the sweep left to the next lane); parked declared-labels and unqualified-after-definition.
- `bsu3_report.md` — R-47 unit U3 of block_span.md (2026-11-21, lane bsu3, opus): the vector span's w32 level block (`__w32`/`__w32_b` bracketed by V's own writer, the selector's replaced call, the include bit, `span-vector@w32`), SLOT-3/SLOT-4, abi 111 -> 112; F2 82/82 MATCH; SIMD-off movers 0, x86-64-v3 movers = the V sites (28/20/31); C18 head family + -O0 rule (S3515), CHECKS-8 V head lint, guarded bound 1700.
- `bsu5_report.md` — R-47 unit U5 of block_span.md (2026-11-22, lane bsu5, sonnet): card C6 `span_vector` + its clang sibling C6c in cards.py (kit-grid@8, UNMEASURED, CANDIDATE), the formhash SPAN shape + `span-vector` entry + `mf_form_entry.k`, S2930 re-aimed; no emitted byte moved (356/356 identical), no timing.
- `bsu5fix_report.md` — review r79 FIX-NOW/DOC items on R-47 U5 (2026-11-22, lane bsu5fix, opus; zero movers, 356/356 identical, no timing): formhash SPAN folded into WINDOW (per-entry k, ppm), span-vector instances b16/b32/off with one plant per renderer branch; committed rule c6_rule.md (sha 9a2875a6bf089837) + rule_710.md, H64.b own pool, A/A VOID clause, fresh re-time pool, UNIT/VERDICT/RECORD, `cards.py c6selftest`; layer table with compiler + alignment columns, C6c = clang -O2 + gcc -Os; reach build; check_c6 on the texts; block_span.md §2.2.1/§8/§12/§14; jobs kit-bsu5fix-test / kit-bsu5fix-mech owed.
- `bsu6_report.md` — R-47 unit U6 of block_span.md (2026-11-23, lane bsu6, sonnet; no product code): abi decision (no bump, unfiltered grep, all readers at 112), the G1 manifest and dry run (`tests/memfn/g1_span_vector.py`: 28 movers per layer, 3 real, all bins UNREACHED), the C6/C6c timing plan (56 timed cells, ~16 min est. on the dev box; finding: no command times C6 yet), axes and REACH_ONLY owed as jobs kit-bsu6-axes / kit-bsu6-reach.
- `bsu6t_report.md` — R-47 U6's C6/C6c TIMER (2026-11-23, lane bsu6t, opus; test harness only, no timing): `cards.py time` (reach N/A, every pool built before the clock, the CPU-quiet control ported from 710, first pass + fresh-pool re-time, deadline/NOT-RUN, the `#c6` record) and `cards.py c6decide`; DRY mode with a guarded clock; c6selftest 52/0; C1-C5 identity proof (`bsu6t_evidence/`); the window request.
- `bsu6fix_report.md` — r80 review fixes to R-47 U6 (2026-11-23, lane bsu6fix, opus; test harness only, no timing): C6 RULE-1/2/3/4, layout-disjoint pools with a bounded redraw, exe-id wiring + reader checks, gatefail rows, `time --prepare` / no-compile `time` with window flags, harness sha in the header, G1 outcome counts; checks OWED to queue jobs kit-bsu6fix-inlane / kit-bsu6fix-selftest (`bsu6fix_evidence/`).
- `bsu6fix2_report.md` — job 754's red on bsu6fix fixed and run in-lane (2026-11-23, lane bsu6fix2, opus; test harness only, no timing): the window keeps VOID BY METHOD rows `method`, refusal rows name their reason, direct WINDOW and DRY-probe drills, a self-sufficient compile-gate drill; mutant harness pinned (79 killed, R13/X6 equivalent); G1 case setup fixed and judged; full selftest OWED as kit-bsu6fix2-selftest (`bsu6fix2_evidence/`).
- `bsu6fix3_report.md` — job 756's one red (r38 J2) fixed (2026-11-23, lane bsu6fix3, opus; test harness only, no timing): the J2 drill's prepare_cell stub was stale since bsu6t's retime argument (every cell void, 0 launches); C1-C5's time_cells launch plan shown unchanged vs 412afe9f5; drill moved to selftest_j2 (every row must read ok) and run by c6selftest too; full selftest OWED as kit-bsu6fix3-selftest (`bsu6fix3_evidence/`).
- `bsu6par_report.md` — `cards.py selftest` on the box's cores (2026-11-23, lane bsu6par, opus; the owner's parallelism ruling; test harness only, no timing): `memfn/tests/parpool.py`, an ordered fork pool (`-j N`, a scratch per worker, output identical to `-j 1`), the selftest split into 218 units; identity vs job 757's serial log OWED as kit-bsu6par-selftest; the other kit runners listed with a parallelism verdict each (`bsu6par_evidence/`).
- `bsu4g_report.md` — [MEMFN] R-47 U4 part 1 (2026-11-22, lane bsu4g, opus; zero movers): G2-V unit (every V rendering of a set x k space at x86-64-v3, windows flush against PROT_NONE pages, vs python re over the written class) and whole (pcrec artifacts both layers, widths 32/4095, find-all over the six regimes + staircases, k-source V counts), memfn/tests/g2_vspan.py as run_g2_win.sh section V; plants S3525 (a) / S3526 (b), mech suite g2v; findings: plant (b) misanswers on D-hors where B divides K, the literal-run kind has no V population; jobs kit-bsu4g-test / kit-bsu4g-mech owed.
- `bsu4fix_report.md` — review r78 FIX-NOW items on R-47 U4's checks (2026-11-22, lane bsu4fix, opus; test/doc only, zero movers): G2-V guard self-witness (GUARD-*-LIVE) + driven floors (placements by address, runs per layer, staircase), LO/K vs the case, coprime fill; `tests/memfn/span_ksource.py` the one k-source reader (+ predicate controls); span_pins C-own, census prints, distinct cells, cell 16 both stretches, per-handle + utf8 census, T-deny cells 21-22 (floor 22); routing controls (level below, helper params, both legs), `--selftest`; C11 quick funcs 150; NAMED None; S3526/S3531 headers, block_span.md §10.1/§10.2/§14 text; every gap mutation RED; jobs kit-bsu4fix-test / kit-bsu4fix-mech owed.
- `k159fix_report.md` — K159 fixed (2026-11-22, lane k159fix, opus): `pcrec_width_walk` stops at a repeated frontier set (Brent checkpoint, exact compare), answers identical by construction; nested + d=14 20.2 s to 0.07 s CPU; guard `[facts-width-cpu]` (5 CPU s, d=14) + S3505; evidence `k159fix_evidence/width_cells.py`; sweep/width/mech/timing jobs and cloud make test owed at delivery.
- `k159r81_report.md` — review r81 fixes to K159 (2026-11-22, lane k159r81, sonnet): `[facts-width-bounded]` (3 bounded widths) + S3541 subset-stop plant, `w.cur` distinctness comment, `-m 1g` on the guard, re-measured figures; files [WIDTH-PATH-BOUND] and K160/[K160-ALTNF-CUBIC]; mech job 200-k159r81-mech owed.
- `k159k37_report.md` — the K37 red on k159fix's CPU guard fixed (2026-11-22, lane k159k37, sonnet): watchdog and "$PCREC" on one line.
- `k159land_report.md` — K159 landed on main (2026-11-22, lane k159land, sonnet): merge d912756d1, facts checks 18/18, pushed.
- `predref_report.md` (+ `predref_evidence/`: 8 of 8 checks, 10 sabotages each caught) — the label-reference ruling swept over every printed program of the predicate documents (15 programs re-spelled, 29 spans left with their reasons), the flat-read statements rewritten, helper-captures folded (label-only `hit` in `occurrences`/`hits`, the label-only group under construction, the open call-prefix) (2026-11-22, lane predref, opus).
- `predcall_report.md` (+ `predcall_evidence/`: 14 of 14 checks, 13 sabotages each caught) — call-prefix case 1 folded (a macro's name qualifies the labels its call surfaces, under binding-prefix's two rules), closed-argument ruled (a) in the new piece closed-argument, settling case 2, "[ c = B(A) ] does not allow c.A" in the paths piece, his second `hits` example run, the assert remark and the standard library's computed uses noted (2026-11-22, lane predcall, opus).
- `predfix82_report.md` (+ `predfix82_evidence/`: 22 of 22 checks, 21 sabotages each caught) — review r82's ruled dispositions applied to the predicate documents (no owner words): engine fixes (`_x` closure, a later `&` operand, the `&` ambiguity, text-counted uses, a prefix reaching only its own definition's uses), nested paths and the index through a path run, two open pieces (two-sources, idiom-confirm), a successor check over six earlier models, the review filed (2026-11-22, lane predfix82, opus).
- `l3feat_report.md` — span_arms L3 the FEATURE (2026-11-20, lanes l3feat then l3feat2, opus): TOP BACK row (run begins inside a lookbehind, signed K), consumed extent, signed move + end clamp, per-sign re-ask; the forward-scan handoff re-entry DECLINED at K < 0 (R-1, premise (3) refuted by W-L17); CONFORM-1; abi 109 -> 110; spec hunks; sabotages S3405-S3413.
- `l3tri_report.md` — triage of the L3 feature's cloud make test reds (shards 6/13/14) and REACH red (2026-11-20, opus): no regression; D27 L1 A22/C07 re-pinned, cpset manifest re-recorded, DD12a(i) taught the K < 0 entry move and the presence order (S3450), S3381 reach re-aimed.
- `l3r65_report.md` — review r65 rulings applied to span_arms L3 (2026-11-20, opus): A FIXED by a declared `displaces` column on TOP's BACK row (no displacement of a bounded consumed run where a forward scan may re-enter; the six named shapes byte-identical to BASE), B card restated (code half asked of the owner), C/D/F/G/H/I/M/N/O/R fixed, plan rows [L3-CONS-REENTRY] [L3-BACK-CLIP] [REQ-CAND-STRUCT] [LB-NEST-CAP], S3455, axes floors restored by A.
- `l3r66_report.md` — review r66 rulings applied to span_arms L3 (2026-11-21, opus): EMIT-2 (`fwd_reentry` true under `--engine=vm -fprefilter`) and EMIT-3 (BACK keeps a bounded byte landmark: `displaces` reads the root's set) both back at BASE; the six r65 A patterns and the census re-checked; CHECK-1/2/3, TRADE-1..4, EMIT-1 records; S3480-S3485; plan rows [L3-BYTE-LANDMARK-WIN] [WTPRUNE-QUIET]; D191 addendum 3.
- `l3enc_report.md` — why span_arms L3's pick rule keeps a run under byte and drops it under UTF-8 on `(?<=a)(b)\1x` (2026-11-20, opus): STOPPED (b), the consumed `best` differs because the run choice's rarity row reads the byte-rate, declared for `byte` only (D123-4); no code change; checker/proxy ruling owed.
- `l3land_report.md` — landing of span_arms L3 on main (2026-11-22, lane l3land, opus): merge d92d672be of main (U3 at abi 111) into lane/l3land, L3 re-pinned 110 -> 112 (six readers), recursion FILEPIN to the merge, rxtsource counts recounted, the vm_forced manifest union checked against census_s1.py (0 rows moved), ledger/plan/register rows; D3-FLOOR re-pin STOPPED (main's span_seed.rxt rows are outside R-1), the member diff in the report; local codegen/registry/rxtsource GREEN; four cloud runs owed.
- `l3repin_report.md` — the D3-FLOOR re-pin run for the L3 landing (2026-11-22, sonnet): re-pin run under R-2; census and floor left uncommitted for l3fin.
- `l3fin_report.md` — check and commit of the L3 D3-FLOOR re-pin (2026-11-22, sonnet): diff holds only the R-3 classes (l3d27, failed +1, c-vm +7, span_seed, K146/K147), no member lost, no floor drops.
- `l3merge_report.md` — merge of lane/l3mechtri 6dd4a4c7c (L3 at abi 112) onto main 0c8ee75dd (2026-11-22, lane l3merge, sonnet): three append-only doc conflicts, facts checks 18/18.
- `u4land_report.md` — merge of the kit's R-47 U4 (3e62406e2, checks only, abi 112 unchanged) onto main 65ad0f18f (2026-11-22, lane u4land, sonnet): clean merge, strict/plan-lint/build green; cloud runs are the gate.
- `preddef_report.md` (+ `preddef_evidence/`: 22 of 22 checks, 22 sabotages each caught) — the owner's ruling default-export (a part used alone is protected) folded into the predicate documents, with export-list and his two-name-spaces caveat (rulings file R-1, R-2): a four-row analogy table, a new ruled piece export-list, two open pieces (argument-default, capture-export) run under both candidates, one program re-spelled, five turned into compile errors, ten printed lines marked awaiting argument-default, a successor check over seven earlier models (2026-11-22, lane preddef, opus).
- `predfix83_report.md` (+ `predfix83_evidence/`: 25 of 25 checks, 25 sabotages each caught) — review r83's ruled dispositions applied to the predicate documents (no owner words): engine fixes for the `&` ambiguity from outside and through lists, lists through calls, a binding's name and its labelled uses, a part label over an expression, a read inside an argument; argument-default corrected before it is asked; idiom-confirm closed (one-use-read ruled by default-export); the name table (core/modules/names, a reading); the name grid (96 cells, 7 undecided, all argument-default); review r83 filed (2026-11-22, lane predfix83, opus).
- `predspot_report.md` (+ `predspot_evidence/`: 27 of 27 checks, 29 sabotages each caught) — five owner rulings of 2026-11-22 folded into the predicate documents: argument-default (an error; a label names a spot, an argument is a template), wrapper-export (a), transform-export (bodies restated with an export list on their spot, lib/convention/argument-labels), program-options (`@options(..)`, a lexical file scope) and hole-flags (only an explicit `i` passes a hole; weak values do not propagate; `m`, `s` no longer inherited); a 144-cell name grid, a 128-cell flag grid, sweeps of every printed line (1 answer changed, group 1).
- `predfix84_report.md` (+ `predfix84_evidence/`: 37 of 37 checks, 43 sabotages each caught) — review r84's ruled dispositions applied to the predicate documents (no owner words): hole-flags reading (e) scoped by `@options` position, flags of a binding where written, one ordered statement of a flag's sources, prefix_in placed, contains reads the last occurrence; the successor model (parameter rename, part-label paths, argument label-reference, `@options` position, grid arms that can fail, sweeps that fail on undeclared reds); four slugs left open with each candidate's run line; review r84 filed; A4, A7, C3, C4, C5, D2 left to the fold lane.
- `predfold1123_report.md` (+ `predfold1123_evidence/`: 18 of 18 checks, 24 sabotages each caught) — the 2026-11-22 late and 2026-11-23 rulings folded into the predicate documents, with zero-open (R1): argument-label (new core/labels/export/arguments; argument-default's readings withdrawn; two-sources ruled), the label parameter's five ruled siblings, the optional entry `?:`, the capture request's shape and the array request, an effect under negation, zero-in-loop (b), zero-condition-binding an error, binding-fixed as a principle, `0` read open; the successor model (predfix84's engine plus the fold extensions); zero-open cited in history only, for the merge.
- `predfix86_report.md` (+ `predfix86_evidence/`: 29 of 29 checks, 36 sabotages each caught) — review r86's ruled dispositions applied to the predicate documents (no owner words), with closing-own-label (ruled pass, R1) and label-hole-full folded and the manager's R2 on the lane's STOP (reading (c) kept; the JSON sketch re-spelled): optional-label's edges restored as errors with open optional-entry-edges and optional-label-general, `C(_:)` refused, `when`'s then-read legal, `0` beside `&`, `?:` on a nullable loop (libpcre2), capture-in-set open, marking and quote fixes; the successor model (`_` on a spot as `[_ = ..]`, the caller's own label through a closing body, the expansion drill, pinned-commit quotes, per-piece DOC); review r86 filed (docs/dev/reviews/2026-11-23-r86-predfold1123.md).
- `predfold1123b_report.md` (+ `predfold1123b_evidence/`: 18 of 18 checks, 25 sabotages each caught) — the owner's 2026-11-23 rulings after zero-open folded into the predicate documents: count-unspecified, unspecified-rule (new core/operators/bindings/unspecified), call-forms (one head per name; candidate (a) rejected), repeat-head (head (i); the compile-time conditional parked), closing-own-label cites as `rulings:` items, binding-as-label (argument-default reversed; ANSWERS CHANGED listed), label-doors (new core/labels/rule and the ownership table core/labels/ownership); reading (a) of label-parameter-omitted withdrawn; lib/modifiers/padded-to (placeholder name); five owner questions left (list-is-label, both-uses, pair-twice-alone, padded-to-name, owner-reads-blank).
- `predfix88_report.md` (+ `predfix88_evidence/`: 25 of 25 checks, 39 sabotages each caught) — review r88's ruled dispositions applied to the predicate documents (no owner words), with the manager's notice R-1 (shorthand-is-callers: nested-made not written): label-reference, the unspecified overlay with open exact-count-unspecified, a default's VALUE per copy (array count through libpcre2), the written-out shorthand limited, the protected shorthand, open stacked-chain, the ownership table re-cut, the spot a label is ON, `_` per position (G4), padded_to ruled, parked triggers, details marks; the successor model (predecessors re-run against their own pinned libraries with every red declared verbatim, the table and rule sentences read from the documents, a name grid, loud not-modelled refusals); review r88 filed (docs/dev/reviews/2026-11-23-r88-predfold1123b.md).
- `predfold1124_report.md` (+ `predfold1124_evidence/`: 20 of 20 checks, 20 sabotages each caught) — the owner's 2026-11-23 late rulings folded into the predicate documents: shorthand-is-callers (condition 4 counts the caller's labels; `B(A)` is `B([A = A])`), path-rules (new core/labels/rule/paths, six rules; stacked-chain answered; label-doors (b)/(c) withdrawn), capture-in-set error, exact-count-unspecified error, the manager's two options closures, R-1 options-reach-constants yes and R-2 option-hole-explicit explicit (record cited in history only, to add at the merge), the parked effect-form piece; the successor model (15 earlier models re-run against pinned libraries, 50 reds declared verbatim).
- `grow9_report.md` (+ cloud run OWED) — growth sweep: CPU-second time bounds with a wall hang guard (`--bounds`), per-doubling CPU report (`--doubling`), OCCASIONAL tier (107 compile-only cells), ordered `-j` pool, shard table re-folded from red shards (76 shards); K159 confirmed (nested `+` x2 per level); the report surfaced the possessive/star depth nests (x12-15 per doubling) and the character spines (quadratic to n=4000)
- `grow9fix_report.md` (+ cloud run grow9fix dispatched) — review r89 applied to the growth sweep: doubling-gate fix + stubbed gate check (`tests/growth/gate_check.sh`), pool worker failures named, serial doubling report, library wall guard capped under the cloud kill, matcher bounds, the 107 cells back in the default tier (shard table re-folded, 96 shards), K161/K162 filed, plan rows WATCHDOG-CPU-CLOCK and GROWTH-AXES.
- `b152attr_report.md` (STATE: stopped, bisect OWED) — bench window b152 (O-122) attribution lane: `char-step` locate-row question answered (an omission: the candidate entry has no `.list`; draft row order 1), regression attribution and the landmark-walk size question owed to a queued compile-only bisect
- `archrev_report.md` — [KIT-ARCH-STEP] stage 2 (2026-11-24, lane archrev, opus; documents only): the kit's architecture review note `memfn/docs/arch_review_2026-11.md` (R-49) at a0f13ad83: four sections, 15 suggestions ARV-1..15 smaller-first, 5 proposed register rows, register/plan drift, one owner question (window-file-split).
- `archrev2_report.md` — [KIT-ARCH-STEP] stage 2, revision (2026-11-24, lane archrev2, opus; documents only): `memfn/docs/arch_review_2026-11.md` rev 2 answering review r91 F1-F20 at T a0f13ad83: ARV-9 re-sized L with every window.c section placed and its binding checks named, new ARV-16 (position primitives leave window.c; deletes the presence<->window cycle), ARV-17, ARV-18 (ARV-1 split), ARV-6/11 one family, ARV-10/12 re-scoped, ARV-14 on its own trigger (main R-1), a design hand-off section, owner question window-file-split re-posed; no id renumbered.
- `archrev3_report.md` — [KIT-ARCH-STEP] stage 2, second revision (2026-11-24, lane archrev3, opus; documents only): `memfn/docs/arch_review_2026-11.md` rev 3 answering review r92 G1-G12, G14 at T a0f13ad83: ARV-16 deletes the presence<->window cycle only when `wf_ties` moves and the home is presence.c or takes `kit_mass`; :231-278 is ARV-5's alone; ARV-9's header (types/macros, >=55 statics), binders and at-turn counts; ARV-10's reversed reader and G2 re-cut; ARV-12 bounded (5 fields leave); ARV-8 registration to H7 (static vs first walk); ARV-1/14/18 one row per member (translate:grouping to ARV-18, P2 to ARV-1); §9 re-grounded (row 9 against (A), the kit split as the records define it, R-1 verbatim) and a new part 2 per r92's G13 ruling (ARV-16 vs "do not split now", leaning none); no id added or renumbered.
- `archrev4_report.md` — [KIT-ARCH-STEP] stage 2, third revision (2026-11-24, lane archrev4, opus; documents only): `memfn/docs/arch_review_2026-11.md` rev 4 answering review r93 H1-H9 at T a0f13ad83, every cited record re-run at T first: §9 part 2 restated as facts with costs and buys under both options (the second-move cost added), part 1's leaning scoped off the 11-06 words; P2's dominance compare ARV-1 -> ARV-18 (gate doc + one census row); `ren_fused`'s D197 link dropped and a carrying event proposed; `full` owned by H3; counts corrected (ARV-16 and ARV-5 plants conditional, types/macros/enumerators >=17/22 via new C-72, 19 harness `mf_art_begin(` lines); B6/B-s2 level cite :4412/:4459; the R1 filing listed as a filing; no id added or renumbered.
- `wsplitd_report.md` — [KIT-ARCH-STEP] window family split DESIGN (2026-11-24, lane wsplitd, opus; documents only): `docs/design/memfn/window_split.md` + `window_split/` census instruments: ARV-9/16/5 as one unit, 21 files for window.c + `kit_mass`, owner's one-table-one-file rule per table, `window.h` by census (79 statics/34 types at the pure move), accessors A1-A5, commit order, moved binders, gates, open choices O1-O7, findings F1-F7.
- `wsplitd2_report.md` — [KIT-ARCH-STEP] window family split DESIGN rev 2 (2026-11-24, lane wsplitd2, opus; documents only): `docs/design/memfn/window_split.md` rev 2 answering review r95 W1-W37 with O1-O7 as ruled; a committed CUT ASSEMBLER (`window_split/assemble.py`) builds the tip tree in scratch, 82/82 `gcc-16 -fsyntax-only` (plain + MF_TRACE); `binders.py` re-aim table + compile probe, `rekey.py`, `tables.py`; build depends on lane/memfn-plantcheck (C0).
- `plantri_report.md` — TRIAGE (2026-11-24, lane plantri, sonnet; static, no fix): stale source plants embedded in the four `--plants` runners (win/pres/proof/wreply), 81 plants: 77 OK, 4 STALE (S1423, S3092, S1224, S3064 edit 1), none ambiguous; class anchor drift in a hand-copied test-side literal outside the mech tripwire's population, no automated `--plants` caller; fix shape one shared applier + [SABANCHOR] pass; evidence in plantri_evidence/
- `k155fix_report.md` (+ cloud test/growth runs k155fix dispatched) — K155 in its general form, partial by ruling R-3: census of builders live across a refusal; 23 compile-path StrBufs on `pcrec_sb_scratch`, compound part texts arena-owned (`pcrec_arena_own`); guard `tests/core/scratch_builder_check.py` (S3570-S3572) + alloc_check stranded-heap property; the three whole-artifact rewrites, minimize.c and clskit wait on [ARENA-SCOPES]; K155 stays OPEN
- `k155fix2_report.md` — review r96's FIX-NOW items on lane/k155fix: COST-1 (the `${...}` intern key rendered once, `Ctx.var_exp_keys`; peak RSS x0.23-x1.04 of BASE) and the 23-site retention census; alloc_check W6 compound witness + S3580; scanner per-declarator + control plants (S3581-S3584); measures FILE read allocates before fopen; caller-owns rule
- `plantfix_report.md` — FUW-12's class fix (2026-11-24, lane plantfix, opus; D203 bug fix, no src/cli/lib/memfn/src edit): ONE plant applier `tests/lib/plants.py` (dialects win/pres/wreply, bit for bit), the four `plant_spec` runners apply through it and gain `--plant-check`; scripts/m6read_check_sab_anchors.py's RUNNER PLANT PASS ("runner plants checked: 81", literal floor 81; STALE/AMBIGUOUS/MISSING FILE/NO SPEC/ORPHAN; mech rows' output unchanged); S1423, S3092, S1224, S3064 edit 1 re-aimed and shown red under --plant(s); controls C0-C6 + mech identity; R-1's twin census (40 twins: 16 equal, 23 comment-only, S1540 an id collision). Evidence `plantfix_evidence/`.
- `plantfix2_report.md` — review r94's fixes to the runner plant pass (2026-11-24, lane plantfix2, opus; D203 bug fix, no src/cli/lib/memfn/src edit): tests/lib/plants.py's ONE apply loop (check = the loop over an in-memory copy of the --plant copy's file set) and a `dump` entry; ORPHAN from `declare -f plant_spec`; discovery by callers of the applier cross-checked against plant_spec definers (NOT_RUNNERS declared); exact per-runner pins; twin equality + id-collision checks (39 twins equal; runner S1540 -> S1544); one shared deadline, group kill, bounded pipes; `--selftest` (planted faults in tree copies) run by [SABANCHOR]; the r94 critic's mutant gate. Evidence `plantfix2_evidence/`.
- `s3012tri_report.md` — TRIAGE (2026-11-24, lane s3012tri, opus; no fix): why G2 presence plant S3012 is NOT DETECTED: its witness stopped reaching at d5f9da41b (partd direct translation; presence sites never walk window.c Table A, a_mass_choose called 0 times, planted text byte-identical); the mech twin was re-aimed to g2win (812637dd5) but the runner row kept `mf_define`; target-independent, not plantfix; a real defect for the window family (agree 157/200), EQUIVALENT for g2pres; class runner plants verified to apply, never to detect; twin-detector census 1/41; pres reach census; evidence in s3012tri_evidence/
- `s3012fix_report.md` — S3012 re-homed plus GF-1's twin-check hole closed (2026-11-24, lane s3012fix, opus; D203 bug fix, test side only, no kit bytes). S3012 moved from run_g2_pres.sh to run_g2_win.sh. There it asserts an in-run DECIDE FAIL (`plant_expect`, new to that runner) and is the declared twin of mech S3012 (arm g2win). PLANT_PINS: win 39, pres 34; 39 twins. scripts/m6read_check_sab_anchors.py: a twin is valid only if an arm in its row's SAB_SUITES runs its runner in DEFAULT mode, with the arms read from run_sabotage_matrix.sh's arm table and closed over nested runner calls; otherwise TWIN DETECTOR MOVED. PLANT_TWINS must be ONE literal (TWINS NOT EXPLICIT). 12 selftest cases; harness T1-T15 all killed (80 total: 78 killed, P15/N15 equivalent as before). The 4 runner headers state the --plant pass form. PLAN item for main: a scheduled Linux --plants detect job per runner. Evidence: `s3012fix_evidence/`.
- `wsplitd3_report.md` — [KIT-ARCH-STEP] window family split DESIGN rev 2.1 (2026-11-24, lane wsplitd3, opus; documents only): `docs/design/memfn/window_split.md` rev 2.1 answering review r98 R1-R26 as ruled: every Mac gate arm's base run recorded green (test-memfn-finder's purity reach and test-memfn-stamps red on the Mac at the base: moved to Linux, open choices OC1/OC2), binders.py's per-commit population with floors (drilled: a re-keyed broken AFTER goes red), `repoint.py` per-unit lists, `w32reach.py` arm-3 counter, `kit_run_set`/`kit_run_at` to kit_pos.c (82/82 syncheck).
- `wsplitd4_report.md` — [KIT-ARCH-STEP] window family split DESIGN rev 2.2 (2026-11-24, lane wsplitd4, sonnet; documents only): `window_split.md` rev 2.2 applying r99's RULING: build STEP 0 (Linux base run of every Linux-listed arm), S3012 moved to run_g2_win.sh (PR #1 pins win 39/pres 34), C0a for the awk -v defect (0 sibling sites), OC2/OC3 reasons, DOC items; syncheck 82 PASS unchanged.
- `c0a_report.md` — C0a (2026-11-24, lane c0a, sonnet): `run_purity_reach.sh` passes its multi-line NEVER to awk via ENVIRON (macOS awk refuses a newline in -v); test-memfn-finder green on the Mac (0 failed); sibling grep found no other multi-line site.
- `tt6fix_report.md` — the runner plant pass misread `tests/lib/timeout_bin.sh`'s [TT-6] stderr notice as UNREADABLE (2026-11-24, lane tt6fix, opus; D203 bug fix, test side only): scripts/m6read_check_sab_anchors.py now reads the --plant-check protocol from stdout + exit code only and SHOWS runner stderr (deduplicated, attributed), never parses it; the CC_RESOLVE_ANNOUNCED instance pre-set removed; --selftest 68 -> 74 cases (notices forced on, green; red drills with the notice on); harness E1-E9 + P5 re-spelled, P4/P4b retired, 12/12 killed; sibling census (20+26 py files, 94 shell capture sites): no other defective consumer; evidence in tt6fix_evidence/.
- `arenabuild_report.md` — [ARENA-SCOPES] C0 census + R1 (`pcrec_sb_adopt`) + T1 (`tests/core/memgate/`) + F1 (the arena registry: scopes, holds, `pcrec_err_chan`, unwind/check_closed, minimize first client; W7 + SEEN gate in alloc_check; scope_check.c; scanner scope rules; S3593-S3602); three STOP reads (W7 budget, one peak artifact, one 8 MiB rung move + instr max band) reported for rulings
- `arenabuild2_report.md` — [ARENA-SCOPES] F1 rulings R-1..R-4: W7 stride 4 + DFA-memo exclusion bound by an alloc_check assertion (S3603); memgate counts requested bytes (R-2 cell 0); registry as one LIFO array with position+stamp handles (`ArenaHold`, `pcrec_hold_set`); STOPPED: the 8 MiB rung on depth/ncaltrep@250 still moves (thresholds), and the array costs +512 B peak on 4,464 compiles
- `arenabuild3_report.md` — [ARENA-SCOPES] F1 rulings R-5/R-6: R-3's one-array registry reverted to F1's per-record form (R-1/R-2 kept, W6 pin 1010); the owner's rung rule built into memgate `rungs` (a compile/refuse move with an unchanged requested-byte peak is a LAYOUT move, `VERDICT LAYOUT`); depth/ncaltrep@250 reads LAYOUT (+12,288 extent, 0 requested)
- `arenafix_report.md` — [ARENA-SCOPES] review r104 fixes: memgate ERR/threshold/exit-status verdicts with a fake-side control, scope_check tagged-abort refusals, scanner rule gaps, S3598 dropped, three PLAN rows
- `predfix90_report.md` (+ `predfix90_evidence/`: 26 of 26 checks, 18 sabotages each caught for its named arm, a mutation gate over the lane's arms) — review r90's ruled dispositions applied to the predicate documents (no owner words): the path-rule cells no printed line reached (a public label over a sequence, rule 4 repeated, the two-level wall, rule 6 below a label over an expression or a hole, reading (e) restricted), six open pieces (sent-label-wall, skip-past-wall, equivalence-inside, shorthand-outside, alone-as-middle, group-as-node PLAN), argument-default narrowed, the reversed sentences and stale marks; the successor model (a PATH10 walker, a 3050-cell GRID against a separate evaluator, line-number-free and class-keyed successor declarations, a canary); review r90 filed (docs/dev/reviews/2026-11-25-r90-predfold1124.md).
- `predmap_report.md` (+ `predmap_evidence/`: 54 cases, 0 failed) — study of how a map accessor `m[key]` would be used in the predicate language (uses, clash grid, numbers, pattern keys, tables, modules, join siblings, three candidate rule sets, owner questions); nothing ruled, no document edited.
- `f3_report.md` — [ARENA-SCOPES] F3: the three whole-artifact rewrites (nb, tail, o) as STRBUF scope clients; scanner rows + `shape:NAME` and alloc_check filed-stranding table deleted; S3572/S3584 re-aimed; W6 re-pinned; K155 closed in code; SCOPE-4 measured (above noise on VM utf8 wide classes only).
- `predfold1125_report.md` (+ `predfold1125_evidence/`: 15 of 15 checks, 15 sabotages each caught, 17 successor models with 61 declared reds) — the owner's 2026-11-25/27 rulings folded into the predicate documents: bang-split (`!` a test's not, `~` a set's or pattern's complement, `^A`/`!^A` the lookahead; every printed `NOT`/`!` re-spelled, census 415 operators), drop-not, array-argument (`q(@d, S)`, `every`), brace-counts, string-literals, map-creator (members and selection), and-not; review r109 F5/F7/F13 (the family table with a DFA column)/F14; rulings file R-1..R-6 (sent-label-wall, label-needs-mark, skip-past-wall, equivalence-inside, alone-as-middle with the path walker patched and its outside-read model defect fixed, shorthand-outside); five parked pieces; 10 open pieces left.
- `predfix111_report.md` (+ `predfix111_evidence/`: 14 of 14 checks, 14 sabotages each caught, 18 successor models with 67 declared reds) — review r111's ruled dispositions applied to the predicate documents and the owner's group-node and peek-name folded: a named group of rx text a step (its two exceptions, capture by request and `\k<name>`), peek kept, the label-kind table core/labels/rule/kinds and a path walker written from it, the operand-kind by operator table, label-needs-mark its own piece, map-creator line 7 whole; owner questions left gate-twice-scope and gate-beside-label.
- `predfold1127_report.md` (+ `predfold1127_evidence/`: 13 checks with plants and a walker written from the ruling, 19 successor models with declared reds) — the owner's one-path ("yes all five": a step is skipped only where exactly one label of that name is visible from the start) and gate-beside-label ("error") folded: a new piece core/labels/rule/one-path, rule 4 restated, alone-as-middle's marked readings ruled, 8 printed reads now compile errors each with a full-path line keeping its answers; owner questions left array-gate and body-own-name.
- `predfix112_report.md` (+ `predfix112_evidence/`: 11 checks with one plant each, the one-path walker patched for body-own-name, 20 successor models with declared reds) — review r112's ruled dispositions applied (the one-path marking convention, the true count of moved reads, two kind rows, small marks) and the owner's array-gate ("error") and body-own-name (a path that skips nothing is always legal) folded: `c.d` and both `B.d` read the body's own again; one owner question left (gate-beside-direct).
- `predarg_report.md` (+ `predarg_evidence/`: a census of 111 reads through a macro or into an argument by route, 29 probes and the moves, each RUN, the in-force walker with the candidate as modes) — a STUDY of the owner's strong lean no-path-through-argument: 9 printed lines move to errors (all but one re-spelled with the same answers), 3 errors turn legal under one reading of the carve-out; 11 problems and 7 owner questions (carve-out-reading, hits-through-hit, list-over-label, forwarded-place, caller-label-export, sent-over-body-label, named-list-use).
- `predfold1128_report.md` (+ `predfold1128_evidence/`: 16 checks and 18 plants (at least one per check), the walker patched for the place rule, front ends for named lists and declared references, 21 successor models with declared reds) — five owner rulings folded (gate-beside-direct, carve-out-reading, caller-label-export, named-list-use, param-reference) and the strong lean no-path-through-argument applied and marked at 38 sites; 10 printed lines moved; three unasked questions printed as marked readings (lane predfold1128).
- `predfix113_report.md` (+ `predfix113_evidence/`: 11 checks and 14 plants (at least one per check), the walker's place boundary read literally for a sender's label, front-end switches for the marked cells, 22 successor models with declared reds) — review r113's ruled dispositions applied to the predicate documents (RULING-1..8, EXAMPLES-1..5; the strong-lean marker at 40 sites; owner questions reference-example-checked with two named-list cells, and label-above-call with the lean's confirmation); no owner ruling folded (lane predfix113, 2026-11-28).
- `f4_report.md` — [ARENA-SCOPES] F4, K163 FIXED: the lent channel (`pcrec_ctx_lend`/`_unlend`, counted in `pcrec_err_chan`), two holds in `walk_part`, the part forms copy on the heap through its own channel (`PcrecPartFacts.hold` replaces `into`); W7 lent-window row (INFO 0); W6 re-pinned 1016 of 1061; sabotage S3653.
- `f4flag_report.md` — [ARENA-SCOPES] F4 cost try (K163): monotonic lent count (one add, no flag read) + one cold `noipa` nomem helper in arena.c; `pcrec_arena_alloc` +7.0 -> +4.0 instr/call vs pre-F4 on ncgroup.plus.second.lit@250; S255 re-aimed.
- `f4land_report.md` — [ARENA-SCOPES] F4 landing docs: r110 filed + ruled with the f4flag follow-up round, the lent cost recorded beside memgate and in arena_scopes.md, K163/D109 addenda, the row moved to plan_completed.md, critic skill + guide lessons.
- `predfold1129_report.md` (+ `predfold1129_evidence/`: 10 checks and 15 plants (at least one per check), its own gate walker GATE129 and a mechanical regex builder, 23 successor models with declared reds) — seven owner rulings of 2026-11-28 folded (reference-example-checked, named-list-body-read, label-names-gate, argument-is-gate, part-of-argument, last-placement, same-path-last); the strong-lean marker retired (40 to 0); four open readings left to the owner, both readings run.
- `predfix114_report.md` (+ `predfix114_evidence/`: 11 checks and 18 plants (at least one per check), GATE129 amended for ordered stacked labels, calls, explicit-label twins, lists and loops, a loud fallback, 24 successor models with declared reds) — review r114's ruled dispositions applied to the predicate documents (F1 by the owner's correction on stacked labels, F2-F28), his answer on list-over-label, and the rulings list-opens-one-step, a list that passes nothing and branch-in-loop folded; owner questions gate-beside-direct-branch, group-over-hole and others left (lane predfix114, 2026-11-28).
- `predfold1130_report.md` (+ `predfold1130_evidence/`: 10 checks and 15 plants (at least one per check), GATE129 amended for a group around a hole, the gate beside a direct branch, a reference over a name placed twice, argument-level names and a caller's read of an argument never placed, a census of every printed program committed before the fold, 25 successor models with declared reds) — six owner rulings of 2026-11-28 folded (group-over-hole, gate-beside-direct-branch, reference-placed-twice, argument-level-names, caller-reads-placed-part with a parked piece, last-placement-warning); 14 base legality moves, each declared; sent-over-body-label left open, both readings run (lane predfold1130, 2026-11-28).
- `predfold1131_report.md` (+ `predfold1131_evidence/`: 9 checks plus PLANTS1131 (14 plants, at least one per check), a front end over predfold1130's engine reading the ruled spellings (`a=`, `x=`, `_=`, `=date`, `=(=year)`; symbol-two-names; line 7's call errors), a census of every printed program committed before the fold, the predecessor's three reds declared) — argument-kinds (line 3 withdrawn) and symbol-two-names folded, chain-setting parked with the array argument; 55 printed programs respelled, 1 base legality move (`C(_=)` error to legal), 10 new three-mode lines (lane predfold1131, 2026-11-28).
- `predfix115_report.md` (+ `predfix115_evidence/`: 10 checks and 16 plants (at least one per check), a front end over predfold1131's engine for group-over-hole's gate in `hits`/`occurrences`, a caller's label through the call, a symbol's own name through the call, and a read past a gate beside an optional; a census of the four constructs review r115 names; the spelling check widened to every non-quote, non-history line; predfold1131's three reds declared) — review r115's ruled dispositions applied to the predicate documents and the review filed; the owner's three answers during the lane (R-1 symbol-through-call, R-2 two-caller-names, R-3 gate-beside-optional) folded.
- `predfold1132_report.md` (+ `predfold1132_evidence/`: 11 checks and 13 plants, a reference front end (a path or a passed-on reference inlined) over predfix115's engine, a brute-force resolve-then-insert engine (re-casings) with the old rule as its control, a census committed before the edits, a ratchet sweep) — the three 2026-11-28 night rulings folded (settings-counted-where-set, reference-forms, resolve-then-insert: new piece core/holes/resolve, `any_case` defined by its body, `pcrec.flags.filter` withdrawn; two printed lines move), with review r115 GENERAL-3/GRID-5 and GENERAL-6 as one sentence each (gates, flow).
- `predfix116_report.md` (+ `predfix116_evidence/`: 11 checks and 13 plants (at least one per check; two for F-5's two prefilter effects), RESOLVE116 over predfold1132's engine with the unstated prefilter removed and "regular" as "has an automaton", the open cells each re-run in both answers, a 24-cell name grid with its deciding sentences, the 16 house marks checked against record titles; successor of predfold1132): review r116's FIX-NOW set applied to the predicate documents and the review filed (lane predfix116).
- `predfold1201_report.md` (+ `predfold1201_evidence/`: 4 checks and 7 plants: the lane's new example lines run by python `re` hand translation, a brute-force case-mark model and libpcre2; the case-mark set rule; the applied record entries; predfix116 re-run in full with each red declared by its FAIL line; `blocks/` re-derives building_blocks.md's data with predblocks1's checker): lane predfold1201, the 2026-11-30/12-01 rulings fold, phases 1 (meaning folds, r117 filed, R4) and 4 (parked pieces); phases 2 (respell) and 3 (syntax summary) handed on.
- `predrespell1201_report.md` (+ `predrespell1201_evidence/`: `respell.py` (the scripted respell, rules R1-R16, base files only), `census.py` (old-spelling census, every remaining occurrence classed), `add_rulings.py`; the model's 6 checks and 6 plants: new lines run by python `re`/libpcre2, R1's loop line REFUTED by libpcre2 and declared, every moved answer declared, a 33-cell read grid, the census, predfold1201's chain with its one red declared): the 2026-12-01 syntax rulings respelled into core/library/parked.md and review r138's FOLD items with the syntax summary (lane predrespell1201, 2026-12-01).
- `predgraph1_report.md` (+ `predgraph1_evidence/`: `pgraph.py`, a Python prototype of the predicate graph form (character edges with case marks, boxes, one checker product for `&`/`~`/lookarounds, a backtracking matcher and a DFA, the predicate spelling and PCRE text), 32 ruled programs, three differentials against libpcre2/python `re`/re-casings, two round trips, 14 plants covering 16 check families): the graph-form spike the owner asked for on 2026-11-30, its limits as language decisions (lane predgraph1).
- `predblow1_report.md` (+ `predblow1_evidence/`: `growth.py`, 37 families of plain-regex and predicate shapes at doubling sizes over the graph-form prototype (NFA, built and minimal whole/search DFA), tagged-DFA capture costs, pcrec's own machines and caps, a lazy-DFA visit count, steering rewrites checked on python `re` and libpcre2, 9 checks and 7 plants; `realcensus.py`, the repository's 6,099 .rxt patterns compiled for machine sizes): where the state count explodes (the overlap tail after an unbounded loop, ambiguous complements, many-operand `&`/lookahead stacks) and how the language could steer away (lane predblow1, 2026-11-30).
- `predgraph2_report.md` (+ `predgraph2_evidence/`: `ptags.py`, a Python prototype carrying capture tags through `&` (both sides; B as an ordered tagged checker), `~` (labels cancelled), tagged lookahead obligations (first path, shadow set, pure merge) and operand anchors, determinized to a TDFA; 504 programs, 20,664 subjects, 0 mismatches against libpcre2 and the definition run; 15 plants covering 54 check families; growth families incl. a two-pass option for the right side's labels): step 2 of graph-form-order, the owner's captures-in-DFA question (lane predgraph2).
- `predfind1_report.md` (+ `predfind1_evidence/`: `lockstep.py`, k-fold `&` of regular filters, k = 1..8, JSONL rows and "contains": one minimal product DFA vs k DFAs in lockstep vs a lazy product on seeded line sets, answers checked against a python `re` lookahead spelling, 5 checks and 5 plants): step 1 of graph-form-order, the findings document `docs/dev/pred/graph_form_findings.md` for main's architecture step on a graph form shared by pcrec and the predicate language (lane predfind1, 2026-11-30).
- `predfix118_report.md` — review r118's ruled dispositions applied to `docs/dev/pred/graph_form_findings.md` (D196 and D23 in section 3, today's code mapped in section 4.5, the reverse direction and the D153/A-REV overlap in section 8.2, siblings and unlocks in section 8.3, four owner cells in section 8.1, numbers corrected) and the review filed as `docs/dev/reviews/2026-11-30-r118-predfind1.md` (lane predfix118, 2026-11-30).
- `predblocks1_report.md` (+ `predblocks1_evidence/`: `blocks.tsv`, 72 building blocks and 104 no-block rows covering the 334 pieces of the three predicate documents; `blocks_check.py`, 7 checks with one plant each, the core's phases and first candidates): the owner's first-set-test method applied, the proposal `docs/dev/pred/building_blocks.md` (lane predblocks1, 2026-11-30).
- `predfix119_report.md` — review r119's ruled dispositions and the owner's first-build-engine (b) applied to `docs/dev/pred/building_blocks.md` and `predblocks1_evidence/` (four blocks into category 1, the VM an opt-in, the defined behaviour at the cap, a builder column, the phases as dependency order; checker C8 derives edges from the pieces' `needs:` lines with a declared waiver table) and the review filed as `docs/dev/reviews/2026-11-30-r119-predblocks1.md` (lane predfix119, 2026-11-30).
- `graphform-arch2_report.md` — rev 1 of `docs/design/graph_form_arch.md` ([GRAPH-FORM] architecture note): reviews r120 (F1-F18, as ruled 2026-12-01) and r121 (F1-F16) applied at T f90cb23b7; the lands-first set empty, four proposed register rows, one new owner question e2-placement (lane graphform-arch2, 2026-12-01).
- `mincensus_report.md` (+ `mincensus_evidence/`: stress series, top-30 phase split, over-0.1s census rows, the three scripts) — [DFA-MIN-FAST] step 1 (2026-12-01, lane mincensus, sonnet): census of every slow compile on 2930c53ba (25,959 triples incl. the bench population via a BENCH_ROOT override; 184 rows over 0.1 s) and per-phase perf profiles; minimization n^2 confirmed (97.6-98.4% self, not 99.9%), plus six other nonlinear phases (subset construction n^1.7 on wide literal alternations, refusals that burn 11 s first, the post-cap 0.28 s DFA-attempt plateau, find_pos_mass/req_cube on long literals and lookbehinds, cc_width n^2, NFA build to the limit); 8 proposed rows, none filed.
- `graphdesign_report.md` — rev 0 of `docs/design/graph_form.md` ([GRAPH-FORM] design of the first units against the accepted note rev 2): A_LOOK lowers into the family's checker rows (a consuming kind added with its first writer), the lowering table widened with a recorded row, one checker mechanism in dfa.c (a per-thread payload for obligations and later tags, a per-state consumed-side checker vector, a widened accept value), tag edges in the same payload, the case mark's layout, and [ENG-LOOK] as units U1-U3 with their gates; e2-placement designed both sides (lane graphdesign, 2026-12-01).
- `l3close_report.md` — [REQ-LOOKAROUND] L3 close-out (2026-12-01, lane l3close, sonnet): mech red = stale S501 plant (K147 void ss_walk), fixed 0aa8d52be; D3-FLOOR re-pin already on main (a243b8f30), CHECK green at bcfd4fc7d; no cloud dispatch needed.
- `vlbrev53_report.md` — [VLOOKBEHIND] stage 2 design rev 5.3 (2026-12-01, lane vlbrev53, opus; design text only): readiness re-check 2026-12-01 r124 vlb5 applied with its rulings — the per-group CLEAN mark (set at return, shared across lookbehinds) with its soundness argument and O(N + R + C) walk cost (COMPLEXITY-1/6), the SCC condensation in reverse topological order with no row cap and "the parser bounds" struck (COMPLEXITY-2), libpcre2's err-135 budget as REQ-OPEN lb-budget (both sides), the clamp as a guarded wrapper over pcrec_sat_*, the describe route's gate hand-off, §6.2.9's register paragraph as row 4's note, gate 10 (growth), SV20/SV21; premise test run (k = 20 refused at HEAD).
- `minfast_report.md` — [DFA-MIN-FAST] step 2 design (2026-12-01, lane minfast, opus; design text only): `docs/design/min_fast.md` rev 0 + `docs/design/min_fast/` prototype: Valmari partial-function refinement as PR-1's primitive (`src/ir/partition.c`), byte identity by proof + prototype sweep (0 movers, 14,911 minimize calls), witnesses 4-6 s -> 0.02-0.03 s, units B1-B3 (B3 serves `refine_by`); finding kset-quad (wdrain/wclose).
- `graphdesign2_report.md` — rev 1 of `docs/design/graph_form.md` ([GRAPH-FORM] design, 2026-12-01, lane graphdesign2, opus; design text only): reviews r126 (A1-A10, D1-D16, readiness, DOC) and r125 (F1-F15) applied; the reverse pass designed as its own case (min accept value, min scan, below-`search_from` RESOLVE twin) and checked on the adopted literal model `docs/design/graph_form_model/` (611,290 cases, 0 wrong vs libpcre2); the seed-site list; one restriction input; PR-4 at U2.
- `vlbrev54_report.md` — [VLOOKBEHIND] stage 2 design rev 5.4 (2026-12-01, lane vlbrev54, opus; design text only): fix-induced check 2026-12-01 r127 vlb6 applied with its rulings — the followed column's nontrivial SCC SATURATED after Tarjan with a written exactness argument and its two dependencies (COST-1/2; the opaque in-component term to K164), the CLEAN mark keyed by NODE (SOUNDNESS-2), SV21's discriminating witness `(?<=(x(?<=\2)))(b\1)y` (libpcre2 125 @6, SOUNDNESS-1), the inline-descent clause, the whole walk iterative on arena frames, O(D·N + R + C), the index array in struct CallGraph, per-column truncation direction, possessify's CF_BUSY/CF_DONE named as the sibling, lb-budget's interim (refuse as today); §16i.
- `minfast2_report.md` — rev 1 of `docs/design/min_fast.md` ([DFA-MIN-FAST] design, 2026-12-01, lane minfast2, opus; design text + re-timing only): review r128 applied (B3 split to [REFINE-BY-PRIM] with its dedupe/island prerequisites; the primitive's contract (a)-(e); every K7_CPU/SIZECAP_CPU cell re-timed today vs prototype, K7_CPU 45 -> 10 s and SIZECAP_CPU deleted; witnesses at 30000 with the RX_ENGINE_SEL reach probe and S-b's CPU; the gate runs the rows by id).
- `l2rev36_report.md` — span_arms §14.4 L2 design rev 3.6 (2026-12-01, lane l2rev36, opus; design text only): review r131 applied as ruled — AHEAD's `displaces` cell (c) with the widened signature, the forward re-entry argument at K >= 0 (sites R1-R5), routes per cell, extents, the empty-extent population, S3383 deleted / S3409 re-aimed / S3413 reused / S3455 re-anchored, census K/HANDOFF/SCAN columns, the facts_listing §4.1.2¶8 hunk, plan-row dispositions, the owner's "L2: go".
- `graphdesign3_report.md` — rev 2 of `docs/design/graph_form.md` ([GRAPH-FORM] design, 2026-12-01, lane graphdesign3, opus; design text + model only): reviews r129 (A1-A8, D1-D19, P1, readiness, DOC) and r130 (N1-N10) applied; the RESOLVE twin a minimization input (labelled transition `SW`, joint partition; `graph_form_model/gfmin.py`: 631,101 cases 0 wrong minimized, twin-dropped plant 228 wrong); `adfa`/`nedfa` PRIME, ENG_ATTEMPT/`\G` DECLINE; DECLINE as a machine fact; RESOLVE quadratic (C(n+2,2)) charged to the state cap; new 3.11 bound table with CPU witnesses; formability by reach; host anchors span-relative; room per machine role.
- `graphdesign4_report.md` — rev 3 of `docs/design/graph_form.md` ([GRAPH-FORM] design, 2026-12-01, lane graphdesign4, opus; design text + model only): reviews r133 (SEEDS-1..4, BOUNDS-1..11) and r134 (M1-M7) applied; find-all retry root NO_NEW_ACCEPT; dead-start readers read the start-index column; machine-fact record `primed`/`resolves`/`dist_accepts` (rev-end at LOCATE, cover); ENG_ATTEMPT decline as `analyses[]`'s `attempt-look` admission row (stamps unchanged); WHOLE as a `(?:P)\z` build; adfa optional on its own cap; 3.11 from built counts, both budgets; r133's seeds drivers adopted (3,994,499 cases 0 wrong at every machine-entry site, each fix's plant red).
- `graphdesign5_report.md` — rev 4 of `docs/design/graph_form.md` ([GRAPH-FORM] design, 2026-12-01, lane graphdesign5, opus; design text + model only): r136 K1 (a PEEK-read member lives to its scope's end, never counts toward "obl empty", fresh on re-entry; r136's predicate model adopted as `graph_form_model/predmodel.py`, `PEEK_LIFE=scope`: 603 -> 0 wrong, plant red, rev 3's 3,994,499 cases byte-identical), r135 FIXCHECK-1/-3 (attempt-look WHY = the earliest node by one WHY walk; node_derived, after captures), DOC FIXCHECK-2/-4/-5, K2, K3, K4; r135's two manager rulings recorded.
- `predfix141_report.md` (+ `predfix141_evidence/`: the model, the new chain head, 10 checks and 10 plants (example lines run by python `re`, the empty-loop LABEL through a per-pass marker by libpcre2, `x{}`, every moved answer declared, the read grid, a census derived from the as-put tables, no prose ellipsis in code, every ruling cited, the blocks checker, the chain declarations with non-declarable classes transitive); `add_rulings.py` fixed, `elide.py`, `census141.py`, `blocks_fix141.py` + `blocks/`): review r141 filed and its ruled fixes applied to the predicate documents, the empty-loop correction withdrawn (lane predfix141, 2026-12-01).
- `predfold1202_report.md` (+ `predfold1202_evidence/`: the model, the new chain head, 12 checks and 12 plants (predfix141's model re-run with its one red declared, tuple-brackets' answers and the braces answer by libpcre2 with the label through a per-pass marker, `(\w)\1` as the 63-way alternation, the read grid, the five folds, every entry cited, the carried census and blocks checker); `fold1202_apply.py`, `blocks_fold1202.py` + `blocks/`, `census/`): the five late 2026-12-01 entries (default-equals, tuple-brackets, the VM-verdict observation, vm-switch-in-set-one, default-imports) folded into the predicate documents and building_blocks.md (lane predfold1202, 2026-12-01).
- `predfold1202b_report.md` (+ `predfold1202b_evidence/`: the model, the new chain head, 8 checks and 8 plants (predfold1202's model re-run with its 26 differing lines declared, optional-general (a) by libpcre2 with the label through a per-pass marker, number-in-loop, the export and name grids, the folds, every entry cited, the carried blocks checker); `fold1202b_details.py`, `blocks/`): the last six 2026-12-01 entries (export-choice, `pcrec.everything`, condition-group and number-in-loop closed, optional-general (a), `pcrec.rx`, nested-binding-list) folded into the predicate documents and building_blocks.md (lane predfold1202b, 2026-12-01).
- `predfix142_report.md` (+ `predfix142_evidence/`: the model, the new chain head, 13 checks and 13 plants (predfold1202b's model re-run with its 26 differing lines declared; the absent part's domain computed from the pattern through libpcre2; one witness per entry; one value per label; the ability rule's interval line; the `$`-read refusal's witness; the record De Morgan; the in-loop bound; the `_`-only export row; the rulings quote boundary; the doc folds; every entry cited, the 2026-12-02 MANAGER one included; the carried blocks checker); `add_rulings.py` (the extractor, its quote boundary fixed), `fix142_apply.py`): review r142 filed and its ruled FIX-NOW/DOC items applied to the predicate documents (lane predfix142, 2026-12-02).
- `l2build_report.md` — span_arms §14.4 L2 (AHEAD) built (2026-12-01, lane l2build, opus): rev 3.7 text (r132 FIX-NOW), [REQ-CAND-STRUCT] remodel (`RbCand`, identity 0 movers), TOP's AHEAD row + BACK's `++ rg` clause + the shared landmark-free predicate, contract hunks, 33 predicted movers (census two-sided 0), plants S3673-S3680, S3383 deleted; make test/strict/identity/D3-FLOOR/mech rows green; cloud test/mech/axes dispatched.
- `l2fix2_report.md` — the whole L2 fix-up (2026-12-01, lanes l2fix + l2fix2, opus): review r140's items (MOVERS-1 running best, CHECK-2/3/4, REMODEL-1/2, RESEED-1 doc + measurement, D27 L2 cells re-judged), R-1 back-run-floor, R-3 `rb_top_rg` (the right guard joined only where a handoff row may take the run; `-fno-req-handoff` = main's counts), plants S3713-S3717; evidence `l2fix_evidence/`.
- `gfu1_report.md` — [GRAPH-FORM] U1, the lowering-row record (2026-12-01/02, lane gfu1, opus; code, no movers). Contents: `PCREC_FIRST_ROW` (register row 19) with the three hand walkers moved onto it; `pcrec_look_rows` with action, evidence, host, mask and reach columns (rows `end-mark`/`product` present and unadmitted); row actions write `u.look.row`; the derived erase; `engine_answer_rows[]` (splice, look-row, stamp); the 18-row registry tie; the `attempt-look` analyses row; plants S3683-S3689; r137 J1-J3 and r135/J5 doc riders. Both emit sweeps (default and `--no-captures`) had 0 movers; make test was green.
- `gfu1fix_report.md` — [GRAPH-FORM] U1 fix-up after review r143 (2026-12-02, lane gfu1fix, opus; code, no movers). Contents: `pcrec_look_row_of` (the one read of an A_LOOK's row, loud at the first reader); the `stamp` row refuses an A_LOOK (VM_ONLY single source by mechanism); F3 strip of the `attempt-look` row and the `product`/`end-mark` rows to U2/U4 with a where-it-goes table; kindrow A_LOOK erase cell restored; sabotage S3718/S3719 new, S342 re-planted unsound, S1640 retired, S3683/S3686/S126/S3685/S746 re-described; register row 19 status text for the manager.
- `gfu1land_report.md` — [GRAPH-FORM] U1 rider after review r145 (2026-12-02, lane gfu1land, sonnet; text and one REACH, no movers). Contents: architecture.md register row 19, graph_form.md §2.4 and units-table U1 as-built text, two sibling stamp comments, S3686 REACH greps RX_ENGINE "vm".
- `gfu2_report.md` — [GRAPH-FORM] U2 stage A (2026-12-02, lane gfu2, opus; code, no movers, STATE: stopped per R-1). Contents: `NfaLower` with `look` at every build site, `Nfa.look`/`nchk`; N_CHK with loud arms; `NState.mark` (CaseMark) and the memo key; the build-site table (`pcrec_bs_*`); `PCREC_DFA_BUILD_TRACE`; the by-name AXIS D lookup; plant S3728; S746/S890/S189/S889 re-anchored; the proposed U2b-U2f split.
- `minbuild_report.md` — [DFA-MIN-FAST] build units B1+B2 (2026-12-01, lane minbuild, opus): `src/ir/partition.c` (Valmari partition refinement, contract (a)-(e), caller's Scope) + `tests/core/partition_check.c`; `pcrec_minimize_dfa` on the primitive (Moore deleted, rebuild verbatim); emitted C byte-identical (emit_sweep movers 0, all streams + variants); K25 FIXED/K58 CLOSED; K7_CPU 45 -> 10 s, SIZECAP_CPU deleted, tests/resource Section 1d witnesses; S3663-S3665; alloc_check W6 re-pinned 1080/1141; variant tag floors stale at base (finding).
- `minfix_report.md` — review r139 FIX-NOW fix-ups on lane/minbuild (2026-12-01, lane minfix, sonnet): comments, S3665 reach floor + one canon literal, S3663 corpus-arm re-measure (reason reproduces; arm stays core), budget figures; emitted C identical.
- `predfold1202c_report.md` (+ `predfold1202c_evidence/`: the model, the new chain head, 5 checks and 5 plants (predfix142's model re-run with its 33 differing lines declared; absent-domain (a) cited at both its tags, the `\d\d` domain by libpcre2; `math`, `assert`, `json` into `pcrec` with a spelling census; the GENFORM-7 parked piece with one D-entry reproducing seven printed lines; the carried blocks table)) — lane predfold1202c (opus, 2026-12-02): the manager's absent-domain fold re-greened, math/assert/json moved into `pcrec`, parked/ideas/absent-set.
- `predfix149_report.md` (+ `predfix149_evidence/`: the model, the new chain head, 11 checks and 11 plants (predfix148's model re-run with its four reds declared by their text; ten printed lines PARSED from the documents and run through libpcre2, each program compared with the one the chain ran, a document-side plant; the `"0"` identity run on two domains; every record entry cited at its tags; the manager's re-export reading tested), the edit record `fold149_apply.py`, the carried blocks table with `label-domain` -> `emptiness-equivalence`): review r149's ruled dispositions applied (lane predfix149, 2026-12-02).
- `predfold1202e_report.md` (+ `predfold1202e_evidence/`: the model, the new chain head, 9 checks and 9 plants (predfix149's model re-run with its three reds declared by their text; the domain-context printed lines PARSED from core.md and run through libpcre2 with the domain over any surrounding text, the (a) alternative shown to part; the manager's empty-domain reading run over the pool; the no-go-back table re-run; every record entry in range cited at its tags)): domain-context (b) folded (lane predfold1202e, 2026-12-02).
- `predfold1202f_report.md` (+ `predfold1202f_evidence/`: respell.py, the scripted `...` -> `..` respell; the model, the new chain head, 12 checks and 12 plants (predfold1202e's model re-run with its three reds declared by their text; the `...` census of the six files; the no-go-back piece's printed lines run through libpcre2; both RULING entries cited at their tags; R1-R5, R4 NOT SUPPORTED over a pool)): no-go-back (`::`, PCRE's `(*SKIP)`) and sequence-mark (`..`) folded (lane predfold1202f, 2026-12-02).
- `predfold1202g_report.md` (+ `predfold1202g_evidence/`: respell.py, the scripted respell of the moved names; modules.tsv; details_fold.py; the model, the new chain head, 11 checks and 11 plants (predfold1202f's model re-run with its four reds declared by their text; the old/new spelling census of the six files; every module line against the record's table; the no-go-back lines run through libpcre2, two new on `abc`; the three record entries in range cited at their tags; R1-R3 SUPPORTED)): pcrec-first-level folded (lane predfold1202g, 2026-12-02).
- `predfix150_report.md` (+ `predfix150_evidence/`: fold.py/details_fold.py (review r150 dispositions), fold2.py/details_fold2.py (point-scope confined, R-1), fold3.py (R-2), fold4.py (R-3 colon-lexing), fold5.py (R-4 rx-text `(*SKIP)`), fold6.py (R-5 skip-over); the model, the new chain head, 16 checks and 16 plants (predfold1202g's model re-run as committed and without its NOGOBACK1202G, every red declared by its text; the printed `::` lines PARSED and run through libpcre2 with point-scope emulated as subroutine calls, `&` and conditions by callouts; the `(A :: B) & C` table; the domain with the point kept; the sort readings; the skip-fail idiom; the filed review)): review r150 applied, point-scope folded, the review filed.
- `predfold1202h_report.md` (+ `predfold1202h_evidence/`: fold.py/details_fold.py; the model, the new chain head, 12 checks and 12 plants (predfix150's model re-run, every red declared by its text; the "Rx text" lines run through libpcre2; the bare-label lines through python re; the placed-copy capture witness; own-name recursion; the bare-name grid)): rx-skip-scope (a), bare-label-pattern/clash, own-name recursion (under construction), namespace-construction and r150 RULING-9 folded.
- `predfix151_report.md` (+ `predfix151_evidence/`: fold.py/details_fold.py (review r151 dispositions), rulings_fold.py (R-1 bare-name-conditions, R-2 `?:` on `$h`) with details_fold_lib.py, rulings_fold2.py (R-3 optional-on-always-set); the model, the new chain head, 19 checks and 19 plants (predfold1202h's model re-run, every red declared by its text; F1-F12 each checked; libpcre2 runs as PCRE's contrast; the bare-name grid and the `?:`/always-set lines through python re; the "placement" census; the filed review r151).
- `predfold1203_report.md` (+ `predfold1203_evidence/`: fold.py, fold2.py through details_fold_lib.py; the model, the new chain head, 9 checks and 9 plants (predfix151's model re-run, its four reds declared by their text; the 2026-12-03 entries cited at all 12 tags; the manager's readings of one-label-rule and bare-name-in-hole tested; the bare-name grid by spelling, 44 cells; the two hole lines run in python re and libpcre2; the sweep of label settings named like bindings)): one-label-rule readings (2)-(4) SUPPORTED, (1) UNTESTABLE, a hole's own binding the clash's remaining case; bare-name-in-hole's other positions NOT SUPPORTED as worded, restated.
- `predfix152_report.md` (+ `predfix152_evidence/`: fold.py (review r152 A1-A6 and one-kind-per-name), fold2.py (four stale details readings marked); the model, the new chain head, 9 checks and 10 plants (predfold1203's model re-run, its six reds declared by their text; the r152 MANAGER and one-kind-per-name entries cited at all 10 tags; the fold census of the retired diagnostics; the name grid, 161 cells, two independent arms; the sweep fixed for r152 A7)): lane predfix152, review r152's fix lane (2026-12-03).
- `predfold1203b_report.md` (+ `predfold1203b_evidence/`: rename.py (the census renames, `date` to `ymd`, 47 lines), fold.py, fold2.py, fold3.py (R-1 binding-names-own-group); the model, the new chain head, 9 checks and 9 plants (predfix152's model re-run, its two reds declared by their text; the no-shadowing RULING and DISCUSSION cited at their tags, naming-pass (5) marked REVERSED; the fold census of the reversed rule; the name grid, 159 cells, two arms; the renamed lines re-run by an interpreter in both spellings; the reuse sweep)): no-shadowing and binding-names-own-group folded (lane predfold1203b, 2026-12-03).
- `predfix157_report.md` (+ `predfix157_evidence/`: fix.py (review r157 dispositions: A1-A4, A6, A7, A9, A11, A12, U1; renames.tsv), fix2.py (one more residue reading), fix3.py (R-1 label-paths); the model, the new chain head, 10 checks and 21 plants (predfold1203b's model re-run, its four reds declared by their text; the r157 MANAGER entry cited at its five tags, the label-paths RULING at its three; the fold census with r157's synonyms; the name grid as pinned data, 216 cells, every verdict tied to its sentences' polarity, the six label-paths lines RUN; the sweep's ten arms each with a plant and a witness; the negative sweep over all six files); predfix157_mutate.py, the r157 grid critic's mutation driver adapted, 47 of 48 caught, Q2 named): review r157 (predfold1203b) applied; label-paths folded (ruled during the lane); A8 planned (lane predfix157, 2026-12-03).
- `gfu2b_report.md` — [GRAPH-FORM] U2b (2026-12-03, lane gfu2b, opus; code, dark, no movers expected): the forward checker product in dfa.c (payload table `obl`+`dist`, `gchk` tuples, tentative accepts + per-view `adist`, NO_NEW notempty root, fourth `refine_by` kind), `checker_build` + `memo` column (dfamemo.c), N_CHK lowering (nfa.c), the three loud arms made real, minimize.c adist split; tests/core/product_check.c vs libpcre2; plants S3781-S3792; r147 items; SOURCE ORIGIN hook; split: projection, utf8 gate, CPU pin, ISLAND-VARIANT to U2c+.
- `gfu2bfix_report.md` — [GRAPH-FORM] U2b r153 fixes (2026-12-03, lane gfu2bfix, opus; still dark): REV-EDGE (reverse upcoming side = left; the EDGE ACCEPT view column), check adequacy (P2 errors, atom-aware shapes, exact pins 269/47, decline row under ulimit), one charge-and-test `subset_charge`, checker once per Nfa, side/pol one home, ONE builder with `NfaLower.island` + `Nfa.lower`, doc/PLAN carried table in graph_form.md; plants S3793-S3798; R-1: W6 alloc red was one new scope allocation (folded), not a swallowed NULL.
- `u2c1_report.md` — [GRAPH-FORM] U2c-1 (2026-12-03, lane u2c1, opus; byte-identical refactors, dark): INTERN-FAMILY (`IdTab` for lctx/payload/gchk, one `Memo`, `resolve_into`, `acc_admit` rows), BUILD-KIND-ROW (`build_kinds[]`), CAND-NAMED-WALKER (form W selects `constant`; `DfaEdge.takes`), BUILD-SITE-CAP (`PcrecLimitId`, `pcrec_limit_value`, `cap`/`cells` columns); plants S3815-S3822; cost within 0.5%.
- `u2c1fix_report.md` — [GRAPH-FORM] U2c-1 r158 fixes (2026-12-03, lane u2c1fix, opus): lctx IdTab UNCHARGED (CTX-CHARGE; run_n1_budget.sh §7 pin), pair fast path (CTX-COST: nested-loop family at/below base, heavy rows within 0.52%), S3797 re-anchored, S3821 plant-sensitive REACH, S3825-S3827 IdTab/Memo compare+hash plants, resolve_into fails loudly, limit accessor domain (READ_FIXED/READ_RAISE); RAISE-ONLY-FAMILY and PAYLOADS-COLUMN filed.
- `u2c1tri_report.md` — triage of the U2c-1 make test RED (2026-12-03, lane u2c1tri, sonnet): one case, test-registry limits_check flagged the new `NO_RAISE = -1` sentinel; class (a), allowlisted test-side; nothing else red.
- `checkersname_report.md` — rename [GRAPH-FORM] to [CHECKERS] (2026-12-03, lane checkersname, sonnet): tag, docs/design/checkers*.md paths and live prose; comments/docs only; one diagnostic string in nfa.c left for the manager.
- `u2c2opt_report.md` — [CHECKERS] CHARGE-UNTESTED optional half DESIGNED (2026-12-03, lane u2c2opt, opus; design only): ONE decline function for every cap, a mandatory machine `pcrec_ctx_fail`s, an optional one longjmps to its build-scoped catch (no partial view; optional return-path plumbing deleted); today an optional match-here build OOMs under 2 GB from k = 22; pin k = 26 through an optional row; open ruling `build-catch` (a second setjmp).
- `u2c2_report.md` — [CHECKERS] U2c-2 decline frame BUILT (2026-12-03, lane u2c2, opus; dark, byte-identical): R-1's ONE recovery frame (src/core/frame.c, `unwind_rows[]`, `pcrec_frame_land`) for compile_driver and the optional DFA build; ONE decline exit `dfa_decline` over `decline_kinds[]`; memory gate (valgrind/LSan clean, W8 decline-window fail-at-N both kinds); plants S3834-S3838, S3797/S3798 re-aimed; priming/emission/lever row NOT started (U2c-3).
- `u2c3_report.md` — [CHECKERS] U2c-3 engine half (2026-12-03, lane u2c3, opus; dark, byte-identical by construction; R-1 re-split, the lever moved to the U2d/U2e unit): the priming table (`pcrec_prime_walk`, own `priming-*` build-site rows, cap + cells), the start-index column (`Dfa.seedcol`, `pcrec_dfa_seed_of`), the machine-fact record, sparse `gchk` + the projection (GCHK-DENSE); product_check from every nonzero start vs libpcre2 (528/41), CK_COUNT rows; PROJECTION-NONMONOTONE measured; sabotage S3839-S3844.
- `u2d_report.md` — [CHECKERS] U2d the reverse pass and the RESOLVE twin (2026-12-03, lane u2d, opus; dark, byte-identical, no emitter change): `DState.phase` in the key, `twin_of` (tentatives only, dead = STOP), RESOLVE under NO_NEW with the carried (`dist > 0`) rule, joint minimization (phase in `init`, switch label `ncls + 2`), Part 8's accept-admission row fired; product_check reverse@from + find-all vs libpcre2 (675/51), exact reverse count pins (n = 64, the cap at 250, 260 refuses); sabotage S3864-S3873.
- `u2e_report.md` — [CHECKERS] U2e the decline readers, the distance readers, the UTF-8 checker gate and the lever row (2026-12-04, lane u2e, opus; R-1 option (ii): the emitter split out as U2e-2; default byte-identical): the reader census; `decline_rows[]` (eight sites, one fact each) and the dead-start column readers; ACCEPT-UNIFORM; `PcrecWrapGate` (the checker wraps ungated); the `product` row under `--harness=product` with `pcrec_look_product_body_ok` (ADMISSION-COPY) and its DFA route declined by `analyses[]`' `product-unemitted`; `LOOK_FLAGS`; emit_sweep KEY@F new rows; sabotage S3884-S3898.
- `u2c2fix_report.md` — [CHECKERS] r160 FIX-NOW on the U2c-2 recovery frame (2026-12-03/04, lane u2c2fix, opus; byte-identical): [SEL-1] record on the mandatory arm only (3 hand save/restores deleted), `unwind_rows[]` gains arena-top (DECLINE-only, precondition proved by reading), opt, build-site, facts-quiet (`pf.used` pairs reshaped to a quiet depth), trace quiet/comp-reading; FAIL-jb check; drills by message, scope_check stop + timeout; plants S3854-S3862.
- `u2c3fix_report.md` — [CHECKERS] r161 FIX-NOW on the U2c-3 engine half (2026-12-04, lane u2c3fix, opus; dark, byte-identical): merges u2c2fix; u2c3tri reds (GCHK_PENDING allowlisted, `src/facts/nfa_width.h` public NFA-grain width walk); `gchk_expand` O(1) checker read + CPU ratio row; `near_table` once per Nfa charged by work; seedcol rows charged; `primed` read off the built column (rev 3 superseded); priming declines with the host's kind (`decline_framed`); product_check scan edges, behavioural facts on 4 machines, `\G` from s1g, 64-look FAIL; pins 543/51; sabotage S3904-S3913; PLAN rows SEEDCOL-DEDUPE, PRIME-WALK-WIDTH, DEPTH-WALK-PRIMITIVE, CLASS-REFINE-COPIES.
- `u2dfix_report.md` — [CHECKERS] r162 FIX-NOW on U2d (2026-12-04, lane u2dfix, opus; dark, byte-identical): merges u2c3fix (product_check re-applied onto r161's walkers, pins 690/65); twin store via a temporary; phase closed under transitions (facts); the both-plants witness; test-only `Dfa.hash_collide` + `product_check collide` (the phase compare's net); per-class stepping CHARGED on checker products (k-alternated family refuses at the reverse build, 4.9 s -> 0.9 s); r161's CPU ratio row -> deterministic READ ratio (`Ctx.chk_reads`); pins 704/65 + collide 689/65; sabotage S3934-S3936; carried rows MACH-MODES, STATE-KEY-FIELDS, STEP-CHARGE-ALL.
- `u2c2fix2_report.md` — [CHECKERS] r163 FIX-NOW on the recovery frame (2026-12-04, lane u2c2fix2, opus; no emitted byte moves): `pcrec_ctx_fail` raises through the receive table (r160 U1); a FAIL frame per forced ask (`pf_force_one`), FIT_FORCE_NEXT / `goto facts_force` / the `forcing` fit row deleted (`--list-axes` fallback rows renumber); parse-context row + ONE shared sub-parse push/pop (R-2), facts-arms row; R-3 declined view emptied; arena POISON variant in `make asan` trees (R-1 control); W5 eol row; plants S3924-S3926, S646/S3835/S3856/S3862 re-aimed.
- `u2efix_report.md` — [CHECKERS] r164 FIX-NOW on U2e + THE merged U2 stack (2026-12-04, lane u2efix, opus; no default byte moves): merges u2dfix, u2c2fix2 (main contained); R-1 at class level (`pcrec_dfa_interior_dead` over every start-index column row; the pair proof and both ENG_ATTEMPT BOUND rows); start-reader census by role as a CHECK (tests/core/start_readers.tsv, 39 rows + decline-site uniqueness, R-14); `pcrec_dview_dist_cmp` (R-4); `pcrec_dfa_seed_rows` (R-6); `harness-only:` cli_flag kind (R-8); R-12/R-13 product_check (E1 sealed, nullable host); scanedge chain compare inlined (perf a{1,4200} +1.33% -> +0.81%); pins 724/66, collide 704/66, axes 249; K172 filed; sabotage S3949-S3953; R-3/R-5/R-7 PLAN in U2e-2.
- `u2stackfix_report.md` — [CHECKERS] review r165 FIX-NOW list on the merged U2 stack (R-1..R-10): two-body decline proof, one empty-value cache writer, no-re-entry landing, emit_sweep gone KEY@ORDER, start readers by member/call, reach regexes on witnesses (lane u2stackfix).
- `fencefix_report.md` — G7 harness-lever fence check (c) narrowed to the public surface (docs/guide, README*, examples/, lib/; docs/spec only on `harness-only` lines); ALLOW regex gone (lane fencefix).
- `u2e2design_report.md` — [CHECKERS] U2e-2 the product machine's EMITTER, design only (2026-12-04, lane u2e2design, opus; no src edit): checkers.md REVISION 5 — `primed` AXIS D row + pooled priming table, RESOLVE as a moving reverse floor, `1 + adist` accept cells (B3 `accv` forward, MIN reverse), EDGE table, attempt-look first, `product-unemitted` deleted last, rev-end fact SET + marked `erased`, one lever table (K172), eight deletion plants; ACCEPT-UNIFORM witness `abcd\b|ab(?=cd)`; PROJECTION-NONMONOTONE measured (copies) and fixed first by content-keyed checkers; E-1 scratch probe of today's emitter on product machines (4 wrong cells); E-5 product_check dist_accepts FAILs.
- `u2e2rev_report.md` — [CHECKERS] U2e-2 emitter design REVISED per review r167 (2026-12-04, lane u2e2rev, opus; no src edit): checkers.md REVISION 6 — scan-edge member test reads the twin (U1, prototyped), per-state tables in the form's layout with spliced sketches run vs libpcre2 (U2), attempt records by view + one decode in emit_scan_loop (U3), R1 withdrawn and PROJECTION-NONMONOTONE re-carried (D1), revend_build_one's less-exact conjunct (D2), witnesses re-aimed (C1-C5); K174 filed.
- `u2e2rev2_report.md` — [CHECKERS] U2e-2 emitter design REVISED per review r168 (2026-12-04, lane u2e2rev2, opus; no src edit): checkers.md REVISION 7 — UCP island declines product lookarounds via its own declared exclusion (A1, prototyped), product_check's reverse simulator gains the scan-edge arm (B1, prototyped: green on U1, red on the U1 fault), composed (g)(2) plant, landmark one home + R7 exact census, primed-reverse member, (f)'s test-side readers, wide table, u8 plants, libpcre2 as §4's oracle + per-commit .rxt under a product-emit lever, carried trigger reworded (B10).
- `u2e2b1_report.md` — [CHECKERS] U2e-2 build step 1 (2026-12-04, lane u2e2b1, opus): K174 fixed (dist_accepts a run fact + sampling rule), remodels R2-R10 default byte-identical (attempt-look row + one WHY walk, lever table, side-reach accessor, decline fact sets, acc_value_kinds, cand .decline column, twin conjunct + reverse scan-edge arm, bound column, island exclusion list); S3990-S4006; stopped before emitter (a) PRIME.
- `u2e2b1fix_report.md` — [CHECKERS] U2e-2 step 1 fix-up per review r170 (2026-12-04, lane u2e2b1fix, opus): the reach-agreement floor a run fact, decline-column ROLE table, lever check hardened, attempt-look row, S4005 COMPILE-CATCH, S3685/S3891 narrowed, Scope pool helpers, next_subject, island mask column, why_from_walk, named extra-subjects line; sabotage S4020-S4022; PLAN rows PRODUCT-NODE-RECORD, [SAB-WITNESS-LINE], [STRICT-HARNESS]; default byte-identical.
- `u2e2b2_report.md` — [CHECKERS] U2e-2 build step 2, emitter commit (a) PRIME (2026-12-04, lane u2e2b2, opus): AXIS D `primed` row first, priming table pooled once (`prime_pool_emit`, role accessor `dfa_prime_of` checked), window walk + column read at every start; tests/lookaround/product_prime.rxt (libpcre2) + run_product_emit.sh (mech arm `prodemit`); S4030-S4032; start-readers census gains `prime`; emit_sweep declared-new renumbering; reconciliations (11 vs 10 attempt records; `primed` over-approximation harmless); default byte-identical; stopped before (b).
- `u2e2b2fix_report.md` — review r171's rulings on U2e-2 (a) PRIME (2026-12-04, lane u2e2b2fix, opus): K176 filed and fixed (a reverse walk entered on a dead start: every backward walk's caller names its no-start exit, `emit_scan_loop` refuses a dead-capable form with none; default byte-identical); run_product_emit.sh gains per-role REACH and K176 DEADSTART cells under ASan+UBSan; stride blocks in product_prime.rxt; one seed-table printer; emit_sweep KEY@ORDER descending; S4063-S4065; checkers.md (a) corrections + PRIME-ROLE-TABLE carried.
- `wclassfix_report.md` — [CHECKERS] U2e-2 step 1 fix: `bot_outside_looks` gave A_WCLASS the A_CLASS leaf arm (wclass census [5b] red); now descends its byte child; default byte-identical (lane wclassfix, sonnet).
- `u2e2b2abi2_report.md` — K176 dead-start test off the default hot path (2026-12-04, lane u2e2b2abi2, opus): RECOVER asks `dfa_seeded_entry_can_be_dead` (a dead seed cell only where a forward accept reaches it), the 28 default lookahead rows are 113's text again (+2.8% row back to base), abi 113 (the 114 bump withdrawn by lane u2e2b2abi3); run_product_emit K37 bound + TT-9 manifest row + DEADCOST rows; S4063 re-anchored, S4080/S4081; sweep movers declared by class (check_mover_class.py).
- `u2e2b2abi3_report.md` — abi 114 reverted to 113 (2026-12-04, lane u2e2b2abi3, sonnet): default artifacts are byte-identical to the pre-K176 base 5fba6db1c, so the provisional bump is withdrawn; every reader back to 113, the 114 changelog entry removed, K176 and the u2e2b2abi/abi2/fix report texts state the final fact; gates green, owed runs 350 (make test) and 351 (emit sweep vs 5fba6db1c, expected movers none).
- `u2e2b3_report.md` — [CHECKERS] U2e-2 step 3 (b) RESOLVE STOPPED on its premise (2026-12-04, lane u2e2b3, opus): every RESOLVE-phase accept has adist >= 1, so (b) without (c) records a start below `search_from` (spliced, `(?<=ab)c+` `abc`@2 -> `0 3` vs `2 3`); the design orders (c) before (b); r171c NOTE-2 done (S4063 narrowed).
- `u2e2b3c_report.md` — [CHECKERS] U2e-2 (c) THE ACCEPT VALUE (2026-12-04, lane u2e2b3c, opus): `1 + adist` in the accept cell (dist row, typed cells, forward decode once per scan, reverse MIN rule, ENG_ATTEMPT `att_record`); (a) PRIME pooling of unwalked machines fixed (R-1); product_value.rxt; dead-start proof (RECOVER's dead entry unreachable since (c)); S4085-S4093.
- `u2e2b3cfix_report.md` — [CHECKERS] U2e-2 (c) r172 fixes (2026-12-04, lane u2e2b3cfix, sonnet): `att_record` distance row S4120; MATCHES rows for the scan-edge chain; `acc_cell_type` asks the kind once (-0.3% instructions on 1,000/2,000-word alternations); the tagged/dist non-combination asserted once in src/ir/dfa.c (`acc_kind_checked` deleted, S4121); DEADSTART KEEP docs; interim BASE-right/(c)-wrong cells recorded in checkers.md.
- `u2e2b4_report.md` — [CHECKERS] U2e-2 step 4 (2026-12-05, lane u2e2b4, opus): r172b carried docs (CLOSURE-1: chain landing record live on scalar-plain, kept); remodels IDENTITY-3 (`dfa_walks`, one walked-set derivation) and IDENTITY-4 (`acc_value_kinds[]` rows carry their acts); (b) RESOLVE built (moving reverse floor, `rx_reverse_twin[]`, phase switch; twin targets are scan-edge VIEW targets, a design addendum); `tests/lookaround/product_resolve.rxt`; S4130-S4132; lever-wrong cells 49,228 -> 3,360, all (d)'s.
- `u2e2b5_report.md` — [CHECKERS] U2e-2 step 5 (d) EDGE-EMIT (2026-12-05, lane u2e2b5, opus): r173b NETS-1/2 docs; the reverse EDGE table `<p>_reverse_is_accepting_at_edge` read at the switch's floor-0 arm (`dist_accepts` counts the edge); the resolve floor DELETED (r173b ruling 3: poisoned-prefix clean on all 21 twin forms); product_edge.rxt (9 blocks); plants S4190-S4194, S4171 retired; r172 population lever-wrong 3,360 -> 0.
- `u2e2b5fix_report.md` — [CHECKERS] U2e-2 (d) r174 fixes (2026-12-05, lane u2e2b5fix, sonnet): `emit_state_table` (one per-state table loop, default+lever byte-identical), exact-size heap RESOLVE driver + edge cells (S4230-S4232), product_check edge-only case and floor-free simulator, product_edge `\B` block, checkers.md AS BUILT/GENERAL-6 docs.
- `u2e2b6_report.md` — [CHECKERS] U2e-2 step 6 (2026-12-05, lane u2e2b6, opus): r174b closure rulings; GENERAL-4 (rev-end's set `primed` alone, S4250 the now load-bearing erasure conjunct); STRUCTURE-2 (edge table folded where it equals accept, S4251/S4252); (f) product-unemitted and the product-emit lever deleted; (i) decline-site deletion plants S4253-S4258 (landing/cover-entry UNWITNESSED); (j) ACCEPT-UNIFORM `> 0` pin, S4259; gate item 4 as a pinned 51-row check; validation owed as queue jobs 420-427.
- `u2e2b6fix_report.md` — [CHECKERS] U2e-2 step 6 r175 fixes (2026-12-05, lane u2e2b6fix, opus): the edge guard/fold/table read `dist_accepts`' run-read population (`PcrecDfaFacts.edge_read`, renumbered by scanedge), guard hoisted ahead of the fold (S4300); gate item 3 MET (run_lookaround_diff.sh §4 the libpcre2 answer gate, 156 patterns, site floors; §7 by engine); cover-entry WITNESSED (S4301), landing REACH rows (S4302), the decline list tied to decline_rows[]; uniformity edge arm (S4303); S4259 answer net; carried rows LANDING-DELETE-OR-PROVE, DECLINE-KIND, FOLD-FAMILY.
- `k178fix_report.md` — K178 (2026-12-06, lane k178fix, opus): the never-match proof reads only run-reachable views (`facts.accepts_nowhere`, the `dist_accepts` walk over live starts; `seed_cells_live` drops infeasible start-index cells); abi 113 -> 114 provisional; never_reach.rxt, product_never.rxt; plants S4400-S4402.
- `k178fix2_report.md` — K178 r184 fixes (2026-12-06, lane k178fix2, sonnet): ANSWER-1/CHECKS-1 comments, CHECKS-3 `\z` controls (red under S4402), V1 kept-clause comment (NOTED equivalent mutant), main merged, abi 114 readers re-grepped, FILEPIN re-derived, pins regenerated; test/mech/sweep/d3 pins queued.
- `k178fix3_report.md` — K178 first-make-test triage (2026-12-06, lane k178fix3, sonnet): six red suites all expected K178 consequences (19 newly empty-engine patterns libpcre2-confirmed, never_reach.rxt population, W6 absorption pin 1080->1100, prechecks lookahead row, endmark census row); [facts-e3] widened-domain witness OPEN; suite re-runs queued as 700-k178fix3-suites.
- `k177fix_report.md` — K177 (2026-12-06, lane k177fix, opus): the size-cap ladder's `decline-dfa-size` row (limits.md §8.4 rung 4b): an auto DFA artifact still over an emitted-size cap after its own rungs ships on the VM (`size-cap-retry`, ENGINE_WHY the refused figures); `--engine=dfa`/`--size-cap=refuse` still refuse; S4390, S238 re-aimed; NFA-state-cap sibling flagged; validation owed as queue jobs 479-483.
- `u2fcut_report.md` — re-cut of the checkers D27 extract (2026-12-06, lane u2fcut, sonnet): P9 now promises the state-cap AND emitted-size-cap ladder (limits.md §3.3.4¶3, §8.4 rung 4b, §8.5¶3b) with the §3.6 table re-RUN across the bands (N=22..31 size cap, N>=32 state cap); P10 names the EARLIEST DFA-excluding or product node (tuning.md §2.32 row 2), `^(?=ab)(?<=ab)a` added to §3.7. Doc only.
- `u2fwire_report.md` — checkers D27 cells wired into `make test` (2026-12-06, lane u2fwire, sonnet): section `test-checkers-d27` (~21 s, 140,299 cells), output dir option, loud SKIP without libpcre2, CI shard row (ESTIMATE), plant red on P12 `a(?=bc)`.
- `u2ffix_report.md` — r187 harness fixes for tests/checkers_d27 (2026-12-06, lane u2ffix, sonnet): broken compile never holds, per-group cell-count floor (`gen.py --record` re-pins), harness errors exit 2, P1 identity, matcher exit status, oracle-version SKIP, temp-root output, TT-9 row, extract §3.3 row corrected from a RUN; 11 plants.
- `shardfix_report.md` — cloud shard tables dropped rows (2026-12-06, lane shardfix, sonnet): cloud-check red on main (183 mech plants S3781..S4411, product/span-vector axes jobs, run_product_emit in the sanitizer table) fixed by `make cloud-reweight`; generator now emits the bare `--window-search-width` word; cause = generated snapshot tables with an opt-in check no one is made to run; options to put the population check in make test.
- `recidk177_report.md` — recid re-pin + [linkage] size-figure fix (2026-12-06, lane recidk177, sonnet): ABASEPIN 354daf172 -> d5bf65ea0 (cloud run 47730329669, 3 explained); [linkage] normalises only the digits of the declined-DFA size figure in the size-cap why text (wording/CAP still compared); plants red; src untouched.
- `u2fd27b_report.md` — blinded D27 re-derivation of the checkers P9/P10 cells from the re-cut extract (2026-12-06, lane u2fd27b, sonnet, CELL): 140,299 cells, 0 not holding (line added by the manager at landing; the cell lane has no repo access).
- `u2fd27c_report.md` — blinded D27 cells for the checkers default engine of hosted rows, P8 can-match facts, every extract RUN row, P5 named reason (2026-12-06, lane u2fd27c, sonnet, CELL; R-1 removed unpromised wording checks): 142,586 cells, 0 not holding (line added by the manager at landing).
- `u2fd27_report.md` — blinded D27 spec-first tests of the [CHECKERS] promises (2026-12-06, lane u2fd27, sonnet, CELL): 136,171 cells, 0 wrong answers; findings F1/F2 (became K177/K178) and F3 (ruled no; extract re-cut) (line added by the manager at landing).
- `nodumpsan_report.md` — non-dumpable crash drivers vs sanitizer deaths (2026-12-06, lane nodumpsan, sonnet): `tests/lib/nodump.h` (CRASH-MARKERS) turned UBSan's abort_on_error SIGABRT into exit 1, reddening run_code_tests.sh's other-signal control under `make ubsan`; header is now a no-op under `PCREC_SANITIZED` (one define in the Makefile's UBSAN_/ASAN_/SAN_CFLAGS) or GCC's `__SANITIZE_ADDRESS__`/`__SANITIZE_THREAD__`; plain build stays non-dumpable; local ubsan/asan/plain runs OWED (box lock wait).
- `axesdoc_report.md` — the axes sweep's undocumented `--engine=dfa` refusals on the K177/K179 size rows (2026-12-06, lane axesdoc, sonnet): one substring ("bytes of emitted C source (limit") added to the existing `--engine=dfa` REFUSAL_PATTERN entry, citing limits.md §3.3.4¶3/§8.4; the 2-file local subset reads 0 undocumented / 26 documented; class cause: the axes gate is not in `make test` and no landing rule runs it for a refusing corpus row; cheapest guard proposed, not wired.
- `guards_report.md` — two landing guards from the 2026-12-06 full-suite reds (2026-12-07, lane guards, sonnet): `make test-cloud-population` (a TEST_SECTIONS member; the mech/axes/ubsan/asan population checks, ~6 s, fix command in its failure text) and one BOILERPLATE sentence making a `.rxt`-editing lane run the `--engine=dfa` axes sweep on its files.
- `landproof_report.md` — [CHECKERS] U3 prerequisite LANDING-DELETE-OR-PROVE (2026-12-07, lane landproof, opus): outcome (B). start_landing.md §2.4 refuted on a primed machine (`[ab](?:c(?<=xac)|)` on `xa`: 0,2 vs libpcre2 1,2), the `landing` decline kept, its assert reads the start-index column, landing WITNESSED by two DECLINE cells (DECLINE_REACH deleted), S4302 re-described, S4412 the pair plant.
- `landfix_report.md` — r188 FIX-NOW F1-F6 on the landproof change (2026-12-07, lane landfix, sonnet): the `landing` assert reads `dfa_start_from_context || dfa_needs_gseed` (one primitive, not a hand copy), S4412 re-aimed (both plants DETECTED), docs corrected (cause = a checker context byte outside the first-byte set; the refuted L3 "asserted" text removed).
- `pinproof_report.md` — [CHECKERS] U3, r188 F7 (2026-12-07, lane pinproof, opus): the `pinned` premise refuted on a primed machine (a primed search enters a start-index cell P3 never reads; `(?<!ab)c*` on `aba` from 2: 2,3 vs libpcre2 3,3; hunt on the decline-and-assert-read-off plant: 135 of the 228 pinned-taking patterns wrong, 255,368 cells (272 generated, 212 of the 228 moved from another form, 77 answer-free)), the decline kept, `start_pinned_assert_routing` reads `dfa_start_beyond_seed || dfa_needs_gseed`, S4255 re-described (compile failure), S4413 the pair plant; P3-over-the-column proposed, not built.
- `pinfix_report.md` — r189 FIX-NOW on pinproof (2026-12-07, lane pinfix, sonnet): declaration order, assert/comment wording, hunt populations reconciled, SEED-FACT-ACCESSORS carried row; no answer moves.
- `u3plan_report.md` — [CHECKERS] U3, the default flip, designed (2026-12-07, lane u3plan, opus): checkers.md REVISION 8 (steps 0-5, goals GU1-GU4); observed movers at 4a887001c 520 VM->DFA (514 corpus, 6 bench) + 2 same-engine artifact movers (x65 compile, rep 10 class); bytes/compile medians x0.63/x0.64, `\p{L}` lookbehinds x17 bytes (reach is the wrong proxy); size policy options P1 reach-admit / P2 size-decline / P3 budget-row (recommended); deny `-fno-lookaround-dfa` proposed; island wording proposed; bench designed, NOT run (pcrec-bench writes outside scope), missing rev-end/large-reach/grower bench cells named; evidence u3plan_evidence/. REVISION 10 (2026-12-08, lane u3rev10, opus, review r191): cells budget scored at site B by a scratch counter build, derived 16,384; lower bound over the NFA's checker entries; fit row mirrors decline-dfa-size; owner questions with facts run.
- `u3s1_report.md` — [CHECKERS] U3 build step 1 (2026-12-08, lane u3s1, opus): SEED-FACT-ACCESSORS (six `pcrec_dfa_*` seed-fact accessors in dfa.c, start_readers_check arm 2c; fix 4f05cdaf7: cc_entry asks `pcrec_dfa_boundary_start` alone so the cover-entry decline stays load-bearing), PRODUCT-NODE-RECORD (`cx->product` {first, first_lb}; R-1: earliest_dfa_excluding a pcrec_ast_visit callback, the "one walker" design sentence corrected), NESTED-LOOP-GROWTH R1 (node-keyed `nfa_chk`, CHKBUILDS leg, S4414; 0 lever movers, not the design's declared five), ONE-DECLINE-TABLE (decline_rows[] witness column, decline_witnesses.py, generated plants S4415-S4422 all red); default and lever byte-identical at every commit.
- `u3s2_report.md` — [CHECKERS] U3 build step 2 (2026-12-08, lane u3s2, opus): the public deny `-fno-long-lookaround-dfa` (bit 58, D206; row 2 of `pcrec_look_rows[]`, tuning.md §2.57), row 2 yields to `-fprefilter` (`PcrecLookRow.yields_to`), `--list-axes` row 2 = the deny (harness-only arm, S3953 and `pcrec_harness_lever_name` retired; registry pin 249 -> 251), cloud shard row, S4423/S4424 with kill rows; re-aims: 13 moving lookaround REACH probes (simulated flip), registry_check.c and ctxnode §3 beside -fno-ctx-node, two-arm lever checks as lever vs lever + deny; emit_sweep lever+deny vs fedd02745 0 movers.
- `u3s3_report.md` — [CHECKERS] U3 build steps 3 + 3c (2026-12-08, lane u3s3, opus): the size policy under the lever (site A lower bound over nfa->chks[], site B cells budget 16,384, site C every other exit; fit row `decline-product`, stamp `declined-lookaround-dfa`), the public dial `--max-lookaround-dfa-cells` (raise-only, limits.md §3.3.4a), the node-free island wording, DECLINE-UNIONS, binding pins run_decline_pins.py, plants S4425-S4442 (mech arm `declinepins`), card_decline_cost.sh; evidence `u3s3_evidence/` (frozen decline list).
- `u3slow_report.md` — [CHECKERS] U3 bench SLOWER cells explained (2026-12-09, lane u3slow, opus, analysis only): 16 B154 SLOWER cell-regimes in four classes: A the priming walk (fixed W-step dependent chain; sync-prime / counter fold), B re-seeding NEXT rows declined on primed machines (checkers.md 3.10 DECLINE->PRIME trigger fired; 7 rows + window site), C DFA `_match_caps` -> `_match` PLT self-call in -fPIC .so (4 emitter sites), D redundant entry skip on dense look-ahead; one noise cell; counted-run residue the only mismatch, no decline predicate recommended; hand-patched emitted C + fuzz in `u3slow_evidence/`.
- `tailcomp_report.md` — large-subject capability cells behind competitors (2026-12-09, lane tailcomp, opus, analysis only): the throughput regime is find-all but Vectorscan runs at boolean grain (no start, stops at first match), so the tail family's x71/x30 is a weaker question (pcrec leads every span-returning engine; AVX2 reverse-run hand twin x12 = [OPT-SIMD]'s unbuilt scan-edge SIMD form); FIXABLE class C: start-anchored one-attempt patterns with an unbounded leading loop (moment-iso8601, email-owasp, trim-nested-star) where §2.29's `one-attempt` decline and rev-end's R2 premise fail (req-byte twin x0.028 on the long subject, x160 worse elsewhere: lazy check or end reject); literal scans = [OPT-SIMD]/vrun; concat-sqli = [ENG-ABS-CARET]/[MATCH-SPLIT]; datefinder caps = size-cap hybrid drop; evidence `tailcomp_evidence/`.
- `rstheory_report.md` — restart soundness theory (2026-12-09, lane rstheory, opus, design and proof only): docs/design/checkers_model/restart_theory.md: a DFA state is its residual and `s0` at a scan position is the empty-past search of the rest; a FRESH restart with its landing accept read is sound iff the true and the empty-past searches from the restart point end alike (independent of the landing); every emitted row dominates both kinds of start, so moves of at least the context width W are always sound (K182 = W 1; F-4 = a short primed move); compile-time predicate ADMIT with the machine fact EN (s0-fresh implies EN, strictly); the six known defects as clause violations; bounded check `restart/` (pcrec emitted tables vs libpcre2 10.46).
- `rsrev2_report.md` — restart theory REVISION 2 (2026-12-09, lane rsrev2, opus, documents and instruments only): review r202's rulings applied to docs/design/checkers_model/restart_theory.md with no theorem changed (premises (i) semantic, (ii) no BOT/\G, (E) bytes, (m) minw; D4 per RECOVER form; the PARKED row + Lemma D (e); ADMIT's SCOPE column, unerased machines only); instruments: statement-order loop forms, folded end tables, machine hashes, one admits(), an ENFORCED verdict with plant controls, rsmut (C3/T7/G1/A1 go red, RUN), rssites (grep-generated site census), rsexec (executed-C verdict); the full re-run + executed-C OWED in job 300-main-rsrev2-check.
- `k182fix_report.md` — K182 (2026-12-09, lane k182fix, opus; review r199 ANS-1): a DEFAULT wrong answer, the offset-set/run-pinned rows re-seeded at the scan's own position and dropped a loop thread minimization merged into s0; fixed by `pf_emit_ofs_land` (reseed only where the skip moved), siblings classified with witnesses, 62/280 generated patterns wrong -> 0, program-only (abi 114, (B) self-pin), witnesses in tests/offsetskip/, S4443/S4444; validation owed as queue jobs 200-main-k182fix-test / 300-main-k182fix-mech.
- `u3bc_report.md` — [CHECKERS] U3 build step 3d-C (2026-12-09, lane u3bc, opus): the one twin rule for every entry (F-1 extended: an entry another emitted function calls is `static <p>__<entry>`, exported ones forward; accessor `pcrec_entry_call_name`), abi 114 -> 115, intra-artifact PLT edges 7/8/4/7 -> 0, opt-in card `tests/codegen/card_plt_self.sh`, sabotage S4453, emit_sweep `--twin-normalize`.
- `u3ba_report.md` — [CHECKERS] U3 step 3d-A built (2026-12-09, lane u3ba, opus): ONE priming walk per direction `<prefix>_prime_<side>` in three shapes (fold / sync / walk, first-match `prime_walk_rows[]` in dfa.c, `prime=` on the build trace); lever only, no abi; premise pair walk in product_check.c; `tests/lookaround/product_walk.rxt`; plants S4463-S4466, S4031/S4091/S4092 re-anchored; site manifest row PRIMESYNC pending; counters vs u3slow hand patches.
- `u3fixd_report.md` — [CHECKERS] U3 step 3d designed (2026-12-09, lane u3fixd, opus, design only): checkers.md REVISION 12, four units: 3d-C intra-artifact calls through static `_body` bodies (7 emitter sites, PLT census 7/4 edges per DFA/VM artifact; abi STEP under D207), 3d-A sync-prime + length fold in one priming walk, 3d-B primed reseed on five rows admitted by the new fact `s0-fresh` (K<0 SOUND under the fact; K=0 unsound without it, witnesses RUN), 3d-D entry skip elision by an implication fact; acceptance = pinned Part A re-bench at the 3d tip; budget 16,384, no --tune cell.
- `u3fixd2_report.md` — [CHECKERS] U3 step 3d revised per r199 (2026-12-09, lane u3fixd2, opus, design only): checkers.md REVISION 12.1: K182 a prerequisite; its conditional reseed does NOT suffice on primed machines (F-4 drill, `u3fixd2_evidence/`), so 3d-B reuses it and keeps `s0-fresh`; accept re-test, fact site after minimization, one reseed predicate, three rows gain, run-time card; 3d-C ten sites, `<prefix>__<entry>` bodies, no spec promise; 3d-D fact over verified positions; acceptance rules before data with D206 add. 4 (parity-naming: b, floor source to confirm).
- `u3fixd3_report.md` — [CHECKERS] U3 step 3d revised per r201 (2026-12-09, lane u3fixd3, opus, design only): checkers.md REVISION 12.2: 3d-B accept re-test = the loop's own top accept REPLAYED (B-7), `pf_emit_ofs_land` the fourth predicate reader (B-8), drill F-5 (462 rows, three loop shapes, 0 wrong in applicability; controls red); 3d-D elides the block only with the same replay, `CT_CAND` rows only, S-NEW-9 killed by the identity sweep's mover list (F-6); 3d-C one twin rule (enc.c F-1, C-4 (i)); acceptance floor x1.044 (R-2) in D206 add. 4 with readings (b)-(e).
- `u3bbcol_report.md` — K186's second `.decline` column read routed through ONE reader `cand_row_declined` (2026-12-10, lane u3bbcol, opus): `cand_select` and `window_reseed_admitted` both ask it, no answer difference (the keyed offset rows are all `CDR_SEL` = the forward machine), start_readers_check `COLREADS = 1`; identity 0 diffs over movers/cousins/corpus sample on two arms.
- `u3bdplan_report.md` — [CHECKERS] U3 steps 3d-B and 3d-D re-planned on restart theory REVISION 2 (2026-12-10, lane u3bdplan, opus, design only): checkers.md REVISION 12.3: a site census of every restart site on main with its ADMIT row by name (3d-B: five landing kinds on three rows, scope by the `primed` conjunct, parked rows ungated, the K182 class guarded twice); 3d-D with RS-3's read set, route-DFA only, DEFER proposed; F-7 drill on today's tree (witnesses 0 wrong, hazard control red on every row); census C-1 and drill F-8 queued (`u3bdplan_evidence/`).
- `u3bdfix2_report.md` — [CHECKERS] review r207's rulings applied to checkers.md 3d-B/3d-D, REVISION 12.4 (2026-12-10, lane u3bdfix2, opus, design only): 3d-B BUILD PLAN (B-1..B-8, checks C-B1..C-B4), nine-cell per-regime cost table, census-unread closed (148 movers), F-7b pin/pinb re-drill at own offset (`u3bdfix2_evidence/`), 3d-D DEFERRED with corrected guard/fact/F-8.
- `engcomp_report.md` — [ENG-COMPOSE] architecture note written (2026-12-10, lane engcomp, opus, design only): `docs/design/eng_compose_arch.md` DRAFT at T=537d1af22, the general form (host + guest members, typed hand-off, one admission row / budget / fit row / lever each), ten members, 21-site map, four remodels first (RM-1 decline->fit key + H-LADDER owner step, RM-2 budget home, RM-3 planner-written member presence (6c facts 1-2), RM-4 `fit_walk` onto row 19), PR-A/PR-B proposed, the building blocks placed in the composition, owner slugs adopt-shape / one-attempt-budget / vm-guest-under-restriction.
- `engcomp2_report.md` — [ENG-COMPOSE] arch note REVISION 1 per review r210 (2026-12-10, lane engcomp2, opus, design only, fresh architect): every r210 finding dispositioned; NO remodel lands first (RM-1..RM-4 become register rows PR-C/PR-D/PR-H/PR-I and row 19, each with its carrying event; tagged-dfa-registers gated on none); general form restated in D185 frame with four widenings; sites S22-S29 added (build-site/DECLINE frame, look_cells, kit ADVANCE sites, conjunct tables, compound typing, VM_ONLY registry, iter_retry_rows, restriction readers); PR-A withdrawn, PR-C..PR-J proposed; owner questions adopt-shape (CONFIRM) and optional-spend-cap (replaces one-attempt-budget); vm-guest-under-restriction folded into size-policy / captures-in-DFA.
- `engcomp3_report.md` — [ENG-COMPOSE] arch note REVISION 2 per reviews r211 + r210 (2026-12-10, lane engcomp3, opus, design only, fresh architect): started from a census of every declared table at T (517 items; 52 homes in the form, 383 arrays outside with reasons; appendix A); general form = the existing DfaCand/PCREC_FIRST_ROW row prefix + RESTRICTION, BUDGET (checkers.md columns + D158), HAND-OFF (run-time hand + plan-time card), PRESENCE, FALLBACK columns, D185 differences tabled; sites S30-S36 added; every r211 finding dispositioned; register rows given real events (row 1 rides tagged-dfa-registers; PR-F's [ROWCONJ] trigger fired, overdue); owner questions adopt-shape, optional-spend-cap (meets R-3's second shape, amends D206 (1)), vm-guest-under-restriction (unruled half, mapped to D208 + add. 1).
- `engcomp4_report.md` — [ENG-COMPOSE] arch note REVISION 3 per review r213 (2026-12-10, lane engcomp4, opus, design only, fresh architect): census widened (name case, multi-word types, non-static const locals, singleton objects; 719 items, 202 new classed); every r213 FIX-NOW fixed; one HAND-OFF home not in r213 found (the VM entry's FINISH asks, S37/PR-L), which triggers a one-lens re-check.
- `u3bb_report.md` — [CHECKERS] U3 step 3d-B BUILT (2026-12-10, lane u3bb, opus): units B-1..B-7 (one predicate, start-cell and replay helpers, widened agreement check, the fact `s0-fresh`, the VM-hybrid scope assertion, primed reseed admitted by `s0-fresh` under the lever), lever movers = the census 148, pinned-reach constructed (`product_reseed.rxt`), sabotage S4480-S4488; B-8 timing run queued (`u3bb_evidence/`).
- `u3bbfix_report.md` — [CHECKERS] review r208 rulings applied to U3 3d-B on lane/u3bb (2026-12-10, lane u3bbfix, opus): CONTRACT-2 scan-edge precondition narrowed to primed reseeds that can fire (edge back on all 7 lost movers; `(?<=ab)a*` instructions = BASE), K186 class fix (`window_reseed_admitted`) with the lever internal-error census, checks (HYBRID/STAMPS sections, S4489, `lever_mover_check.py` = C-B3/C-B4), spec (match_api §6.3.4/§6.3.7, tuning ¶8a/§2.18), FACT-1 trace `s0_fresh=budget`, STRUCT-1/3/6/9 (`u3bbfix_evidence/`).
- `k185_report.md` — K185 (2026-12-10, lane k185, opus): gcc -O2/-O3 -Werror `accepting[65535]` on lever artifacts; the seeded scan-edge entry loses its fall-through `&& !is_dead` conjunct (class: an emitted dead test that does not leave; 6 sites, 1 non-leaving); abi unchanged (D207), (B) self-pinned; per-PR check `tests/codegen/run_opt_werror.sh` + population sweep `opt_werror_sweep.py`.
- `winfin_report.md` — [KIT-WINSPLIT] window split build VERIFIED and merged with main (2026-12-10, lane winfin, opus; no code change): per-commit Mac G1 arms + G2 default arm green at 25/25 commits C0b..U24 (zero movers), pre-merge tip vs base all three G2 arms + w32reach 28/20, origin/main edac5b629 merged (107a478b0), Mac tip gates G1-G4/G6/G7 on the merge; Linux arms listed as owed to main.
- `neonvd_report.md` — [MEMFN] R-48 NEON V design note (2026-12-10, lane neonvd, opus, design only): `docs/design/memfn/neon_v.md` rev 1 PROPOSED: bitmap `tbl` block at B 16, V level table + ARV-6/ARV-11 first (N1), wrap bounds layer-invariant (IFACE-4), deny `<deny>` SIMD layer, abi at N2, card C6-N with a Darwin clause, G2-N by a D27 author; M1 Max probes (6.6-41x pass, +0.2-0.6 ns fail0).
- `neonvd2_report.md` — [MEMFN] R-48 NEON V design note rev 2 answering review r209 by id (2026-12-10, lane neonvd2, opus, design only): pcrec-side unit P1 (header writer keyed on "has a level", request to main), vany SKIP, SOUND-2 spec hunks, card data in N2, (form, level) deny, accessors dropped, shared `vs_span_fn`, the §8.4 per-host-family check fixes, SOUND-1 hoist; probes committed in `docs/design/memfn/neon_v/`; MEAS-2 re-run (fail0 per-call delta harness-bound, +0.035..+0.53 ns; mixed inlining refuted), MEAS-1 re-run (`\d{32}` scan site +13 % reproduces; the first-byte pre-test does not recover it); window_split.md §9 IFACE-4 corrected.
- `neonvd3_report.md` — [MEMFN] R-48 NEON V design note rev 2.1 answering review r212 by id (2026-12-10, lane neonvd3, opus, design only): 46 findings + C-3 as ruled; N0 arm64 table-check rules (no-needs compiler control, admission floor cell, SKIPPED-counted, needs-suffice at floor + enable(need)) drilled with gcc-16 (needs-"" plant RED); c6n clauses (TRIGGER max ratio, RE-TIME of real-site cells above 1.05, NARROW-OR-BLOCK first match, ACCEPTANCE needing a real-site WIN) drilled over C6s own functions (19/19); ARV-11 for V only, every op a row cell, V level table deny column; window_split.md §9 "vform calls it".
- `neonvd4_report.md` — [MEMFN] R-48 NEON V design note rev 2.2 answering review r214 by id (2026-12-10, lane neonvd4, opus, design only): 25 findings as ruled; rule 5's cell instantiates what it keeps (extern use per kept function), name grammar + V selector drop, re-drilled on generator-rendered text (n0_drill 23/23, needs-"" plant RED on q16 text); tool-resolution rule 8, C18 Mac column from a base run; c6n clauses k-range-first NARROW, V-body UNREAD, re-read, arm adoption, spin VOID/REFUSED drilled with a mutant pass (45/45, 12 killed, 2 equivalent); Q-9 answered from measured window-site ratios; rules 4/5 unchanged beyond r214's proposal.
- `neonn1_report.md` — [MEMFN] R-48 NEON V unit N1 (2026-12-10, lane neonn1, opus, build, no mover): ARV-11 for the V form (levels_c.def, `kit_level_c(art, lv, b, op)` with the admission-implication rung rule), the static V level table with its x86 row and deny column, shared `vs_span_fn`/`vs_set_bitmap`, `vs_nib_b` with no intrinsic in window_vform.c, `WF_VBLK_MAX` deleted, ARV-6 (vany through `kit_selector`); S3535/S3526/S3525/S3534/S2996 re-aimed, C4 rows lowered; emit_sweep zero movers on three arms; Linux G2 and mech detection legs owed.
- `neonn0_report.md` — [MEMFN] R-48 NEON V unit N0 BUILD (2026-12-10, lane neonn0, opus; no emitted byte moves): the ONE line diff primitive in tests/memfn/target_text.py (ordered (op, line) records; GNU diff or config-isolated git; rc not 0/1 a FAIL; C18 standing `(?i)cat` mover control) first; then check_targets.sh's arm64 rules 1-8 (per-family floor/enable columns, no-needs control, admission floor cell, SKIPPED-counted under unconditional floors, needs-suffice over both G2 generators instantiated, stamp tokens, TARGETS_GCC from CC); drilled against the built check (n0_built_drill.sh 18/0).
- `rd27fix_report.md` — fixes for review r219 on the scan-restart D27 corpus (2026-12-11, lane rd27fix; branch restartd27).
- `rd27rch_report.md` — scan-restart D27 corpus reach floor and runner hygiene (2026-12-11, lane rd27rch; proposes [UTF8-RESTART-CELLS], [RESTART-REACH-MATRIX]).
- `land1211c_report.md` — landing of restartd27 (scan-restart D27 corpus, 332 cases, reach floor 15) on main (2026-12-11, lane land1211c, sonnet; clean merge, stale libpcrec.a link failure cleared).
- `land1211d_report.md` — landing of p1inc ([MF-INC-LEVEL], NEON V P1) and arfresh (fresh library archive) on main (2026-12-11, lane land1211d, sonnet; clean merges).
- `mech1211tri_report.md` — triage of the red cloud mech kind on 8ebbb8813: S219 expectation flipped to DETECTED, S4030 plant covers its second reader, S3061 recorder stall unresolved (2026-12-11, lane mech1211tri, sonnet).
- `neonn2_report.md` — NEON V unit N2: the q16 (arm64) level row, `span-vector@q16`, deny `span-vector-q16`, abi 115 -> 116, per-family checks (2026-12-11, lane neonn2, opus; kit branch lane/memfn-neonv).
- `neonk5_report.md` — the four K5 make-test reds on lane/memfn-neonv @ dd36aec89 (2026-12-12, lane neonk5, opus): S3515/S3534 re-anchored (n2r224 vs_head form), a line cite removed, docs/design/memfn/CLAUDE.md in the D209 shape, d27frame D1w floor re-pinned (N2's new deny shifts the generator draw; proven by a withheld-option experiment).
- `anchormap_proto_report.md` — scripts/anchor_map.py FILE:FUNC skips forward prototypes (header ending in `;` before any `{`) and resolves to the definition; emit_rev_end/emit_landmark_walk/emit_attempt now map to their bodies (2026-12-12, lane anchormap, sonnet).
- `tdfaarch_report.md` — [ENG-TDFA] architecture note `docs/design/dfa_engine/tdfa_arch.md`: tagged DFA registers, 24-site map, 4 remodels first (register row 1, one captures verdict, one DFA success writer, checkers_arch PR-4), owner questions captures-in-dfa-target / dfa-reports-captures / tagged-admission-gate (2026-12-12, lane tdfaarch, opus; no build go).
- `tdfaarch2_report.md` — [ENG-TDFA] architecture note rev 2 (review r226 fixes): 32-site map, RF-1 conditional, RF-2 a diagnostic mover, RF-5 payload members as rows, stage-1 route (B), owner CONFIRMs dfa-reports-captures / tagged-admission-gate (5 free bits) (2026-12-12, lane tdfaarch2, opus; no build go).
- `tdfaarch3_report.md` — [ENG-TDFA] architecture note rev 3 (review r227 fixes): sites 33 (entry table, finish-at form) and 34 (declined optional DFA move), RF-6..RF-9, B3 noted deviation, D75 zero-tag member, Seams up-row, register/roadmap verdicts completed, Q2 tagged-admission-gate restated whole (tag-default / tag-loss-bar / tag-cap-dial) (2026-12-12, lane tdfaarch3, opus; no build).
- `tdfaeval_report.md` — [ENG-TDFA] evaluation of the owner's shared-sentinel tagged finish (`docs/design/dfa_engine/tdfa_eval.md`): pipeline = LOCATE unchanged + anchored finish over [S,E]; Moore split +13% states on 113 op rows; prototype 0 mismatches vs libpcre2 (69 cases + 273 rows); first unit = engine-neutral fixed-offset groups (409 of 739) (2026-12-12, lane tdfaeval, opus; no build go).
- `fixcap_report.md` — [ENG-TDFA] stage 1 design, fixed-offset captures with no extra pass (`docs/design/dfa_engine/fixcap_design.md`): one per-group E1 fact (dead/fixed/tracked) in facts.def; DFA consumer after RF-2 + RF-3; VM consumer designed, deferred (D77); 448 of 820 captures-only admitted, libpcre2 oracle 0 mismatches; frozen x1.044 timing check gates the landing (2026-12-12, lane fixcap, opus; no build go).
- `fixcap2_report.md` — [ENG-TDFA] stage 1 design rev 2: review r228 applied as ruled (A1 delivered arm, canonical S/E spelling, hand table from the text, model fixes, three manifest option arms, set-grain timing gate); 456 of 820 admitted, libpcre2 oracle 0 mismatches over three match loops, per-arm mutants red (2026-12-12, lane fixcap2, opus; no build go).
- `fixcap_rulings_record.md` — lane fixcap's rulings R1-R7 verbatim, committed by lane fixcap2 (the polled rulings file is gitignored; r228 R11).
- `fixcap3_report.md` — [ENG-TDFA] stage 1 design rev 3: review r230 applied as ruled (delivered row keyed on reached `deliver_to` slots in the liveness walk, the `{0}`-call class + fixture, today-arm gate, three-state gate accounting, start-reset and never-match sabotage, 914 capture-plus-other WHY movers named; section 6 grain and window count OPEN awaiting pcrec-bench I-187); 456 admitted unchanged (2026-12-12, lane fixcap3, opus; no build go).
- `fixu1_report.md` — [ENG-TDFA] stage 1 unit U1 (RF-2 + K188): the `captures` row's one recorded verdict (`EngineFit.caps_verdict`) read by the override, `island_refuse` and the `--emit-ir` refusal; artifacts byte-identical; K188 fixed.
- `fixu1fix_report.md` — [ENG-TDFA] stage 1 U1, review r231's fixes (lane fixu1fix, opus): `forces_captures` records its verdict at its own exits (`Ctx.caps_verdict`, zero = UNWRITTEN, refused); `--emit-ir` refusal: DEAD parenthetical true of the class, a fourth island-route arm naming `(?aW)`; spec §1.13¶1/§2.10¶1; register row 54.
- `neonn3_report.md` — R-48 NEON V unit N3 (2026-12-12, lane neonn3, opus): the G2-N D27 extract, G2-V at arm64 (per-family target, Mac floors, CHECK-4 vw literal, SLOT-4 host probe), NEON mech rows S4500-S4506 + the `other-family` skip class, region_placed dropped, strict stale-build guard, d27.py re-aim, G1 q16 manifest/dry.
- `u3untri_report.md` — [CHECKERS] U3 acceptance (bench O-127, I-185): triage of the five unpredicted SLOWER cells (2026-12-13, lane u3untri, opus, no fix, no timing): `asr-lb-fixed` x4 = the lever's restart scans the lookbehind context byte 0xC3 (handoff admission ties under the uniform utf8 prior; pre-3d, K105 family; proposed K row); `lka-verb` = the same program as named `lka-pos`; `lkb-pos` throughput = 3d-B's primed handoff with a mispredicting SYNC-PRIME walk per landing, match = +22 instructions per call at the primed entry; `end-alt-z-lb` `-fno-rev-end` = 3d-A entry change vs drift, interleaved re-run asked; K35: 4 of 24 moved bench patterns had no acceptance reading (identity sweep, all bench sets).
- `u3flip_report.md` — [CHECKERS] U3 step 4, the lookaround default flip (2026-12-13, lane u3flip, opus): 4a gate drop at the old abi (0 movers vs the lever), 4b abi 117 + pins, 4c `--harness=product` retired from every reader; Observed facts for step 0(a).
- `u3fix_report.md` (+ `u3fix_evidence/`) — review r232 (u3flip) fixes (2026-12-13, lane u3fix, opus): F15 (a) abi stays 116; K190 FIXED at the class level (one predicate `dfa_excludes_node`; WHY names the node the DFA really excludes; S4530; R-1 amends r135's examples); F1-F4, F6, F10 (compliance-refresh), F16-F18, RETIRE length-8 sweep; spec hunks F7-F14, F19-F21 classes, u3cmp V1-V4; VARIANT_PINS re-pin; owed make test/reach/mechbind/axes/sweep queued
- `lossread_report.md` — pcrec's worst competitor losses on capability@0.4, same window 2026-12-13 at 8ebbb8813 (lane lossread, opus, analysis only; owner request): 31 losing cells / 62 engine-cells reproduced from the records; seven classes by loss mass (C2 literal-set search with a one-byte landmark x25.1 is the largest, 11 cells; C3 = K181 x35.7; C4 VM class-run double walk, logparse-atomic-removed x18.7; C1 scalar class-table start scan x11.1, used by 22 of 70 patterns; C5 datefinder size cliff; C6 `^` arm; C7 residue); cachegrind instruction locations per cell; top proposal = one multi-position byte-set filter in the kit (existing rows [OPT-A]/[MEMFN-PAIRSTOP]/[MEMFN-PAIRSIMD]/[CAND-SPAN]), gated on -fmemfn-simd being off by default; evidence `lossread_evidence/`.
- `lossplan_report.md` — capture of the lossread findings in plan rows, K181, the reading-rule note and the new [SIMD-DEFAULT] row; docs only (lane lossplan, 2026-12-13).
- `u3s0a_out/` (report.md, predictions.tsv, classify_u3.py, counts/axes/survivors/island files) — [CHECKERS] U3 step 0(a): the BLINDED D27 prediction of the lookaround default flip's movers on the u3s0aprep bundle (lane u3s0a, sonnet, cell; report text written by the manager after a hook refused the cell write): default VM->DFA 494|534, --engine=dfa refusal->artifact 498|538, axes floors hold, every sabotage row keeps survivors; 9 ambiguous classes; K35's independent side for the flip's sweep (2026-12-13).
- `u3d27_report.md` — [CHECKERS] U3 step 0(a), the D27-authored half: blinded re-aim of tests/checkers_d27 (and its extract, re-cut from the spec) to the lookaround default flip; arms default + deny; 141,568 cells, 0 not holding (lane u3d27, sonnet, cell at lane/u3fix; report written by the manager from the author's text, 2026-12-13).
- `u3red_report.md` — triage of the 11 red make-test stages on the lookaround default flip (lane u3red, sonnet): 10 stages stale pins/readers re-aimed (deny `-fno-long-lookaround-dfa` restores each old value), one b-candidate not fixed (test-encoding-checks DD12a(i): byte/utf8 REQ_RUN and ofsskip differ on a DFA-hosted ASCII lookbehind); the segfault and the "internal error: compound part" lines are deliberate control rows, not defects
- `u3k191_report.md` — K191 brief (byte/utf8 REQ_RUN divergence on a DFA-hosted lookbehind, lane u3k191, opus, 2026-12-14): STOPPED, premise failed: the divergence is the spec'd byte-only default byte-rate prior (findings.md §2¶7), declared by RX_FINDINGS; `--analysis weblog` makes both encodings agree and the lookbehind-free twin `(?:cat|bat)s` diverges identically on main; a DD12a(i) prior_form coverage gap, not a compiler defect; options A/B/C for the manager
- `u3k191b_report.md` — DD12a(i) prior_form fourth shape (run-pick position: only REQ_RUN @ moves, ofsskip body on the byte side) as a counted, floored, byte-rate-stamp-declared admission with a negative control cell and sabotage S4535; stale K50 [alttri2] row retired (lane u3k191b, sonnet, R-1; stage/codegen/mech runs OWED, queued)
- `u3fdp_report.md` — triage of the fd-pres-g1 memfn-arm reach floor drop on the lookaround default flip (lane u3fdp, sonnet): 278/275 lookaround movers moved VM hybrid -> DFA, deny `-fno-long-lookaround-dfa` restores all; expected, floors re-pinned 949/878 -> 859/762
- `u3land_report.md` — landing of the lookaround default flip (U3 step 4): merge of lane/u3fdp (merge 0ee804f35), two docs conflicts resolved (index lines both kept, K190 FIXED), [CHECKERS] status, Boonies row [LOOKBEHIND-RUN-COST] (r232 F22), full-suite ledger MAJOR line; make strict + plan-lint clean (lane u3land, sonnet).
- `u3mech_report.md` — triage of the five mech rows red on the lookaround default flip (S1971/S1962/S1972 VM witnesses off the default route, S3974/S3975 k172row floor after the product-row retirement): all stale, re-aimed (new SAB_HARNESS_RXTFLAGS knob, deny flag; floors 9->8); REACH_ONLY over 413 lookaround rows: 0 unreached
- `u3mech2_report.md` — triage of S484 (dfahat memchr clamp re-seed) and S1986 (lookbehind tail possessified) red on the lookaround default flip: both stale; S484 re-aimed by adding a deny-flag fixture run to run_dfahat_checks.sh, S1986 by SAB_HARNESS_RXTFLAGS; no hole (lane u3mech2, sonnet).
- u3mech3 (2026-12-14): S1988 re-aimed check side (DD12a(i) deny arm); S3061 anomaly noted, not a flip row
- `u8census_report.md` — [UTF8-RATE] fail-fast census (2026-12-14, lane u8census, sonnet): MOVERS; a scratch utf8 byte-rate table moves ~500 of 13,157 utf8 compiles on UTF-8 mass alone (~2,000 if any rate is served), the kit's choices move too; code-point or block uniform tables leave K189 unfixed, only a Latin-weighted one fixes it; evidence in u8census_evidence/.
- `tdfau2_report.md` — [ENG-TDFA] stage 1 U2 (RF-3): one parameterised DFA success writer `pcrec_emit_dfa_success` (guard/line shape, fill gate, naming, return as a `PcrecSuccess` argument) behind the four writers and emit_comb.c's anchored fill; row-19 walkers `dfa_select`/`pcrec_revend_form` on `PCREC_FIRST_ROW`; emit_sweep 0 movers; S788/S510/S439/S190 re-anchored; the fill gate found byte-only (no row) (lane tdfau2, opus).
- `tdfau2fix_report.md` — review r233 FIX-NOW set on [ENG-TDFA] U2: one group-0 helper `emit_group0` (byte-identical, emit_sweep 0 movers default/-fcomments/arms), dead-group retry findall cells + S4538 (V1, GUARD_FILL fill omitted, DETECTED), S510 guarded-only, S221 reach narrowed, S788 re-anchored, the doc pass incl. registry.md §6¶4; U4 and row-19 plan items (lane tdfau2fix, opus).
- `u3floor_report.md` — four emit_sweep --arms DIFFER floors re-pinned after the lookaround default flip (hyb-reseed 357/355, fd-pres-g1 859/762; deny restores all movers); finding: nothing runs the corpus floors automatically (2026-12-15, lane u3floor, sonnet)
- `armfloor_report.md` — the emit_sweep `--arms start` corpus DIFFER floors now run: tests/axes/run_arm_floors.sh, last step of `make test-axes` and cloud axes shard 1; planted floor 358 vs measure 357 reads FAIL (2026-12-15, lane armfloor, sonnet)
- `jitloss_report.md` — fact lane: cause census of the 34 syntax@0.2 cells lost to pcre2-jit at b159 (SCATTERED: 13 memchr on a frequent first byte, 2 DFA table loop without skip, 5 VM route, 13 marginal); evidence on plan [OPT-A].
- `ci999_report.md` — CI red on main 999d834f0 (shard 5, test-codegen): TT-9 found the new tests/axes/run_arm_floors.sh in neither san manifest; fixed by an OWN-TIER row in san_excluded.txt, test-codegen green (2026-12-15, lane ci999, sonnet).
- `fliploss1_report.md` — [FLIP-LOSSES] step 1 fail-fast census: 555 lookaround patterns flipped DFA-hosted, 62 movers (K1 rare-byte per-candidate re-entry 25, K3 dense short lookbehind 37), early-reject class has none (STOP); evidence in fliploss1_evidence/ (2026-12-15, lane fliploss1, sonnet).
- `flipspike_report.md` — [FLIP-LOSSES] pre-check spike of four fix ideas by hand-edited emitted C: pre-verify (b) VALIDATED with a k+1-window soundness condition, one-entry-per-run (a) and scalar resumable memchr (d) REFUTED, memchr2/3 (c) WEAK; new: a seed-state skip recovers the walk-stuck K1 movers (x10-x25); evidence in flipspike_evidence/ (2026-12-15, lane flipspike, opus).
- `fliparch_report.md` — [FLIP-LOSSES] architecture note docs/design/dfa_engine/flipcand_arch.md for the candidate pre-verify (b) and the seed-state skip (E): 14-site map, three byte-identical remodels first (seed-image primitive, fresh-start fact over a target set, NEXT entry set as a row field), one owner CONFIRM (flip-recovery-bar); population census at T in fliparch_evidence/ (2026-12-15, lane fliparch, opus).
- `fliparch2_report.md` — [FLIP-LOSSES] architecture note rev 2 (review r235 applied, fresh architect): (b) homed in D168 add. 4's one producer as a pattern fact, both kit-seam branches carried, RM-1..RM-3 conditional on the seed-state skip with corrected readers/checks, three owner questions (flip-recovery-bar restated, flip-flag-budget, flip-verify-home) (2026-12-15, lane fliparch2, opus).
- `fliparch3_report.md` — [FLIP-LOSSES] architecture note rev 3 (review r237 + owner rulings flip-recovery-bar and negspan-design applied, fresh architect): (E) restated as [CLASS-RUN-SKIP]'s first consumer on the STAY seam (R-54; RM-3/P-1 withdrawn, image form conditional), (b)'s home records completed (D168 add. 4 shape, D161 add. 16, REQ-LOOKAROUND rulings, RM-7), two owner questions restated (flip-verify-home, flip-flag-budget) (2026-12-15, lane fliparch3, opus).
- `flipdesign_report.md` — [FLIP-LOSSES] design lane: flipcand_design.md rev 0 ((b) as the walk-produced landmark context stated on the PRE site, branch B, positive only; (E) facts on the STAY seam for R-54), premise C28 confirmed, kit requests KR-1/KR-2 drafted (2026-12-15, lane flipdesign, opus).
- `sumtier_report.md` — the summary tier: docs/summary/ (4 pilot summaries, INDEX, FRESH.md), scripts/summary_lint.py (RED refs/header/budgets, anchor-text DRIFT, 26-case selftest) in make test-doc-lint, gestalt `summary` row; process edits proposed (2026-12-15, lane sumtier, opus).
- `sumfix_report.md` — r236 FIX-NOW on the summary tier: 13 accuracy fixes, [U3-REBENCH] row, summary_lint ancestor/code-span/whitespace/addendum fixes + 33-case selftest (2026-12-15, lane sumfix, sonnet).
- `flagmap2_report.md` — [FLAG-DEMOTE] build map rev 2 from r241: internal keys as a separate type (address of their axes.def PCREC_XAXIS row, PcrecXSet word) so the compiler refuses mixing with public bits; F1-F23 disposed (2026-12-15, lane flagmap2, opus).
- `flagbuild_report.md` — [FLAG-DEMOTE] build, PARTIAL (C0+C1): internal deny keys (PcrecXKey/PcrecXSet, type-refused mixing with public bits), the proving pair premul-table x0 + alt-island x1 as pcrec-harness levers, checks/identity arms/mech rows S4566-S4576; 0 default bytes moved, two-binary 0 movers; C2-C6 remain (2026-12-15, lane flagbuild, opus).
- `flagbuild2_report.md` — [FLAG-DEMOTE] build continued (C2..): batches of demoted deny flags as pcrec-harness levers on C1's internal-key mechanism, the pcrec_run lever rule (a --harness= call runs on pcrec-harness), R-3/R-4 fixes; state in the report (2026-12-15, lane flagbuild2, opus).
- `flagtri_report.md` — [FLAG-DEMOTE] red triage: G6's derived size-figure line class (emit_sweep), registry axes pin 311, R-6/R-7 witnesses (fallback table note-decl-nopremul/-tune2, seq-cmppart; S4569/S4570 red under plant), the lever-to-non-harness-ref class (fallback trace refs, run_rev_end); mech shard 22 infra, 84 kit-known S3061 (2026-12-15, lane flagtri, opus).
- `flagtri2_report.md` — [FLAG-DEMOTE] cloud reds at aceffdee4 in five classes: grown-struct positional test rows (product_check/alloc_check xdeny), levers outside the lever rule (b3 gates, facts rget, anchored K53 builds; Python callers onto tests/lib/pcrec_lever), lib/pcrec.h lever mentions (G7 fence), cand_rows designated-row reader, cand-oracle-shipped population by spelling; R-2 shipped identity on the cand-oracle population (2026-12-16, lane flagtri2, opus).
- `flipdes2_report.md` — [FLIP-LOSSES] design rev 2 from review r242: LC stated on every PRE presence entry as the keep-only-if-all union over every alignment (positions x width groups on either side x item groups), one-span form with EXACT/HULL marks, RM-7 first, verdict rule made total, arch RM-1 vs kit RM-1 separated; 17-arm spliced-rx.c drill vs libpcre2 0-diff on the rule (2026-12-15, lane flipdes2, opus).
- `flipdes21_report.md` — [FLIP-LOSSES] design rev 2.1 from review r244: an unbounded piece or a wall ends the map (F1), a negative lookbehind constrains nothing but its alignment counts (F2), one verdict table for census + units + end-of-go (F8/F9), RM-7 shape as the design's H1 decision (F10), unit-tagged fixtures/rows, census-and-size and small-refactors sections; 39-case spliced-rx.c drill vs libpcre2, one witness per desc.c piece kind, 0-diff rule, every sabotage red (2026-12-15, lane flipdes21, opus).
- `tdfau3_report.md` — [ENG-TDFA] U3: the `group_offsets` fact, dark (src/facts/groups.c on the shared `pcrec_live_arm`; kind bit derived; E2-checked); 0 emitted-byte movers (default/-fcomments/arms start); manifest agrees with 8 named (3 manifest `\10`/`\12` rows wrong per libpcre2); S4546-S4551, S174 re-anchored; lever row and composition listing deferred to U4 (R-1, R-2) (2026-12-15, lane tdfau3, opus)
- `tdfau3fix_report.md` — [ENG-TDFA] U3 review r240 fixes: go_visit descends by `pcrec_live_arm` only (F4), spine scratch from the arena (F6, W6 1160 -> 1136, W3 4063 -> 2748), pinned manifest counts + reason coverage (F5), rows S4552-S4555, spec 4.1.2 p5b, fixcap_design.md rev 3 addendum section 12 (WHY movers 105/26/783, floor 236); 0 movers vs lane/tdfau3 (2026-12-15, lane tdfau3fix, opus)
- `u3tri_report.md` — [ENG-TDFA] U3 cloud red triage: test-cpset-structure [5b] (A_WCLASS shared a label run with A_CLASS in groups.c go_note/go_body after r240 F4); structural only, no wrong offset (utf8 witnesses vs libpcre2); A_WCLASS given its own arm; 0 movers vs 0895b55ed (2026-12-15, lane u3tri, opus)
- `flipref_report.md` — [FLIP-LOSSES] units 2a + 2b (byte-identical refactors): RM-5 the one pure-stay primitive `dfa_edge_stays` (joiners pick_skip_states count, cand_from_escapes; S4610 stay-primitive-neighbour + `.*=.*` answer row), the entry-byte accessor `req_pres_byte` (nine term[0] reads) and the one entry-kind read `pcrec_memfn_pres_kind`; S459 re-anchored (2026-12-18, lane flipref, opus).
- `fliprev_report.md` — [FLIP-LOSSES] design rev 2.2: unit 2d (arch RM-7) to option (b) under D168 add. 5 (`item-home`): the item stays the run walk's; desc.c gains the piece description's per-kind rule (the walk reads it, byte-identical) and a new E2 fact states each positive lookbehind's body width groups for LC (owner a new src/facts file, not the desc.c carve-out); LC's P(e) made fact-derived (no walk state, no STOP); build-lane facts F1-F4 folded (2026-12-18, lane fliprev, opus).
- `fliprev2_report.md` — [FLIP-LOSSES] design rev 2.3 per review r248: LC's EMPTY clause (empty consumed extent), ONE placement rule carried in the lookbehind-descriptions fact (branch path, never under a zero-admitting repeat or a negative lookaround), offset interval, byte grain, PREV row exactly, per-width-group count; R-b (the fact lands in unit 4 with LC; 2d the rule only, `A_REP` decision asked once with restored `empty`/`zero` overrides); 17 spliced witnesses 0 diffs vs libpcre2; arch note R-c addendum (S30-S32) (2026-12-18, lane fliprev2, opus).
- `fliprev3_report.md` — [FLIP-LOSSES] design rev 2.4 per review r249: placement and width groups per INSTANCE (repeat copy), a merged description position per merged branch, restored `rep` keeps `runs.maxw == 0`, alternation keys over the whole tree; rulings (i)/(ii) recorded; r247 CHECKS-1 for 2c; 22 spliced rule rows 0 diffs vs libpcre2, rev 2.3 readings red (2026-12-18, lane fliprev3, opus).
- `flipref2_report.md` — [FLIP-LOSSES] unit 2c built (arch RM-1, the seed-image iterator `PcrecSeedIter`/`pcrec_dfa_seed_iter` joining unanch_start, reseed_cell_accepts, precondition (8); S4620-S4622) and unit 2d STOPPED (the lookbehind item is the run walk's output, not a pattern fact: no byte-identical desc.c stored fact; options (a)/(b) for the design owner) (2026-12-18, lane flipref2, opus).
- `fliprefx_report.md` — [FLIP-LOSSES] fix lane for code review r246 (2026-12-18).
- `flipref2x_report.md` — [FLIP-LOSSES] fix lane for code review r247 (2026-12-18).
- `flipref3_report.md` — [FLIP-LOSSES] unit 2d built (byte-identical): desc.c per-kind description rule `pcrec_pd_node` + repeat decision `pcrec_pd_rep_form` + byte alphabet `pcrec_pd_bytes`, read by the req walk (F7 (B), three restore overrides); S4640 pdrule-split-as-copies, S1905/S1906 re-aimed into desc.c; validation queued (2026-12-18, lane flipref3, opus).
- `landctx_report.md` — [FLIP-LOSSES] unit 3 / kit R-55 design: the landmark context on PRE presence entries as R-53's per-offset OPTIONAL SET terms read as a check (MF_SITE_ABI 31 seam), `pc` CHOICE table, `c >= w` bounds test, `no-pres-ctx` deny; premise probe in `landctx_evidence/` (lane landctx, 2026-12-19).
- `landctx2_report.md` — [FLIP-LOSSES] unit 3 / kit R-55 design rev 1, fixing review r251: the context stays in the landmark entry (`kit_pres_landmark` + `kit_pres_ctx`), `pc` asked once at define after the render row and the FUNC's rungs, one parameterised chain writer `kit_ctx_chain`; finding map A-X (lane landctx2, 2026-12-19).
- `landctx3_report.md` — [FLIP-LOSSES] unit 3 / kit R-55 design rev 2, fixing review r252: two accessors `kit_pres_head` (read by `pres_layout_check`) and `kit_pres_landmark` (defined on it), the run's own length L, by-value `site_rec.pc`, an EXACT G2 check with a member-landmark layout and BODY axis, the run comment's PC1 form as a unit-4 abi step; finding map F1-F19, Q-8..Q-10; F1 premise test and plant `rev1sub` in `landctx3_evidence/` (lane landctx3, 2026-12-19).
- `landctx4_report.md` — [FLIP-LOSSES] unit 3 / kit R-55 design rev 3, fixing review r253: `fn_define` split into a decide half (walks + the `pc` ask) and a render half at LC-0 so `run_comment` reads the decision (byte-identity statement over every caller), the ask population, three oracle replies, reach counters from the `G2SITE` trace join, a comments-open render, the rung reply at every pass; finding map PFX-1..8, CHECKS-1..8 (lane landctx4, 2026-12-19).
- `lc0_report.md` — [FLIP-LOSSES] unit 3 / kit R-55 unit LC-0 BUILT (byte-identical): the presence entries' accessors (`kit_pres_member_term`, by-value `kit_pres_run_span`, `kit_pres_ctx`, `kit_pres_head`, `kit_pres_landmark`), `kit_back_bound`, `set_at` through `wf_at` (declaration moved to kit.h), `fn_define` split into `ofs_fn_decide`/`ofs_fn_render`; plants S4650/S4651, mech S691/S692/S695 re-anchored (lane lc0, 2026-12-19).
- `lc1a_report.md` — [FLIP-LOSSES] unit 3 / kit R-55 unit LC-1a BUILT (kit seam event, `MF_SITE_ABI` 30 -> 31, no pcrec byte moved): the widened presence entry (member context terms, run `start` -w with L = `len` + `start`), `ctx_exact` with its three clear sites (wf_old_fields also closes omin/member_order), r255 F10's depth refusal with no clamp in `kit_pres_ctx`, the G2 ctx table + twin, mech S4660-S4663 (lane lc1a, 2026-12-19).
- `lc1afix_report.md` — review r256's FIX-NOW items on R-55 LC-1a (no byte, no `MF_SITE_ABI` move): F1 the presence check before the parts' readers on mf_define/mf_ask/mf_emit + a refuse-safe run view, F3 wf_old_fields refusing a window site's `preds[]`/site-level presence facts, F4/F5 instrument fixes, F2/F9/F10/F11; G2-P derived rows, G2-W rows, mech S4664/S4665 (lane lc1afix, 2026-12-20).
- `lc1b_report.md` — [FLIP-LOSSES] unit 3 / kit R-55 unit LC-1b BUILT (no corpus byte, no `MF_SITE_ABI` move): the `pc` CHOICE table (PC1 ctx-check / PC2), `site_rec.pc`, `kit_ctx_chain` with the member memchr-loop and run verify-chain renders, the `pres-ctx` deny row, the PCTX writer, reach pass 5, G2's landmark-context family (EXACT check vs the lcg2 D27 oracle, PC2 identity gate, comments-open, firewall), the kit card, mech S4670-S4679 (lane lc1b, 2026-12-20).
- `lc1bfix_report.md` — review r257's FIX-NOW items on R-55 LC-1b (no corpus byte, no `MF_SITE_ABI` move): the design's LC-1b plants as run_g2_pctx.sh cases S4680-S4698 with mech twins (S4686, S4698 runner-only), per-row SAB_REACH tokens, S4694 (S801's PC1-loop twin) + run_arm_pins.sh check 14b, PCTX `render=` read off the record, the `pc` inputs by pointer/row flag with one `pc1_why`, ROWS_FLOOR 38, tuning ¶3c wording, SOUND-1 design clause (lane lc1bfix, 2026-12-20).
- `lc1bland_report.md` — Linux landing of kit R-55 LC-1b (no pcrec byte move, `MF_SITE_ABI` 31): pctx FLOORS re-pinned at measure less ~10% with x86 d./a. floors, d27frame/arm pins/axes green, `make test-memfn-g2` rows (b) pc/PC1 never chosen left OPEN for the kit, plan rows MEMFN-G2-TESTEDRUN and MEMFN-SERVES-ALL (lane lc1bland, 2026-12-20).
- `u7design_report.md` — [CHECKERS] unit U7 made build-ready: docs/design/checkers/span_row.md (the exact-span row, `A & B` / `A & ~B`; units U7a-U7e, first-writer question, no length bound on the complement) + the model `checkers_model/span/` (541,456 cases, 0 mismatches, two plants red) (lane u7design, 2026-12-21).
- `rowclose_report.md` — owner ruling finished-rows: seven finished plan rows closed, follow-ups promoted; [KIT-ARCH-STEP] left open.
- `criticskill_report.md` + `criticskill_rules.tsv`: the pcrec-critic skill split into a 22 KB SKILL.md and seven files read by trigger; r266 to r274 process changes folded in.
- `dfacost_report.md` — [DFA-WIDE-STATES] study (lanes dfacost, dfacost2), timed 2026-12-22: at equal loops touched bytes, not cells, slow a table DFA; pcrec's own loop change above 65,535 cells costs about 1.5 times; text corrected after r279 (dfacost3); `&` stays on the general limits; options ranked. Code: studies/dfa_cost/.
- `unit4_report.md` — [FLIP-LOSSES] unit 4 ((b)1) BUILT: facts `lookbehind_descs` + `landmark_ctx` (src/facts/landctx.c), the pre-check states each presence entry's landmark context (kit PC1 renders the reject), abi 116 -> 117, S4699-S4713, H6 timing instrument `unit4_evidence/timing.py`; [DESC-NODE-FACT] trigger fires by its letter (register row 57 proposed).
- `unit4fix_report.md` — review r258 FIX-NOW items on [FLIP-LOSSES] unit 4: F1 (a full LC line stack ends the line, never drops the next item; S4715), F2 staged omissions listed unplaced ([LC-PLACE-STAGED] filed), F3-F12 docs/rows/specs, F13-F21 the H6 timing instrument computes its verdict; unit 4's five red make-test sections triaged (stale pins + the kit's P4 decline in simd_floor_check).
- `u4merge_report.md` — landing preparation for [FLIP-LOSSES] unit 4 (merge of lane/u4verdict, identity pins to faca4d8bb, cloud test + recidentity dispatched).
- `landu4_report.md` — landing branch for [FLIP-LOSSES] unit 4: merge of lane/u4merge into main as e6b866f10, pins regenerated, cloud test + recidentity dispatched.
- `k192fix_report.md` — K192: the kept gates (a re-entry's byte gate remembers its last hit); K101 confirmed fixed; K195 filed.
- `k192fix2_report.md` — review r273's corrections to the K192 fix: held-byte loop dropped, S4769 out, S4770 and S4771 in, every gates.rxt block red under S4766.
- `landstack_report.md` — landing stack: K192 (merge 01ced3599) then the early size refusals (merge fc26015de), pins regenerated, cloud runs landk192 and landearly dispatched.
- `lookrm_report.md`, `lookrmfix_report.md`, `landrm_report.md` — [LOOK-LOCATE] unit RM (the necessary run is chosen where the machine is known), review r281's fixes, and its landing (71e5379cc).
- `quadwalk_report.md` — [COVER-WALK-QUAD]/[KSET-QUAD]: the cover walk and the byte-width walk expand each state once; `pcrec_scc` shared.
- `quadwalkfix_report.md` — review r282's fixes to the two compile walks and the landing (rows S4825, S4826; [WIDTH-PATH-BOUND] closed).
- `altbound_report.md`, `altboundfix_report.md` — K197 and K198 (the alternation owner's memory and uncharged passes), and review r283's fixes: a read priced at 1/64 unit, 64-bit hashes, one pair of width tables, rows S4849-S4856.
- `ledgerbuild_report.md` — K196: one compile run, every VM attempt stopped at the size limits, the VM-node limit a size refusal; rows S4907 to S4913.
- `ledgerfix_report.md` — K196 landing fixes (review r294): capacities clamped, no useless ladder after a node stop, `--size-cap=refuse` past the node limit, a declined island analysis gives its memory back (K208); rows S4957 to S4966, S701.
- `bool7a_report.md` — [CHECKERS] U7a: the five answer-identical refactors before the exact-span row, and a check of every decline refusal text (S4924-S4926).
- `bool7b_report.md` — [CHECKERS] U7b: the optional package `bool-ops`, the node `A_BOOL`, every non-size refusal of `A & B` / `A & ~B`; no program with an `&` compiles yet (S4927-S4929, S4941-S4954).
- `eqclass_report.md`, `eqclassfix_report.md` — K203: equal classes of a merge call share one record, and review r297's fixes: the records in a tree, a branch a fold made equal is dropped, counts against the pattern (S4934-S4937, S4981-S4984).
- `classfold_report.md` — K211 and K212: a folded class is one growing set published once, the class kit prices a section by a step from the last (S5022-S5028).
- `stackfix_report.md` — the fixes of reviews r302, r303 and r304 on lane/landstack3: possessify's answer guards, a broken compile asked for before any landing, the class-fold witnesses, the config walk's row (S5059-S5072; K222 filed). The 2026-11-07 lane of the same name is `stackfix_1107_report.md`.
- `k50harvest_report.md` — [K50-DD12AI-MANIFEST]: the hot-loop comparison's 1,076 movers by cause, the comparison at equal byte rates over the whole corpus, the manifest deleted (S5221-S5230).
- `k50fix_report.md` — review r319's fixes to the hot-loop comparison: removed regions bounded by content, the start gate judged both ways, one compiler speed fault found (`$|a` under utf8), S5269-S5276.
- `oldchecks_report.md` — K171 (the mech harness arm compares failing case keys with the clean tree), K35 (LC_ALL=C on every sort/uniq/comm, the check widened), K145 (`oracle none` unrun), K131 and K26 closed (S5166-S5167).
- `armbase_report.md` — K225: every mech arm is scored against the clean tree, the codegen arm no longer red for any plant (S5181, an inert plant), 13 rows it never caught re-homed, RX_DFA_TABLE checked (S744), arm `ctextascii`, the reach-arm lint reads what runs.
- `armbasefix_report.md`, `armbasefix_evidence/scoring_mutants.py` — the fixes of review r314 on K225 (2026-12-23, lane armbasefix, opus): one clean run per arm and target, a self-test that catches every broken scoring rule, the `rxtsource` hash stands aside in a plant tree (S5251, S5252).
- `slowwalks_report.md`, `slowwalks_vmreach.patch` — K215, K216, K219 and K220 (2026-12-23, lane slowwalks, opus): group names, a target's configs, prefix clashes and trusted files are looked up, a name's references share one member list (S5111-S5121); K219's rest is in src/gen, its fix shape prototyped in the patch, not applied.
- `bool7dfix_report.md`, `bool7dfix_notes.tsv` — the fixes of review r309 on U7d (2026-12-23, lane bool7dfix, opus): filter tables charged to the subset elements, six messages and pages, the spec-first cases as `test-bool-ops-d27` (S5103-S5109).
- `slowfix_report.md` — the fixes of review r308 on lane slowwalks (2026-12-23, opus): shared member lists get answer tests and a random search (S5137, S5138, S5143), the last slow name lists are keyed, what is left is K223 (S5136-S5143).
- `slowwalks_report.md` — K215, K216, K219 and K220 (2026-12-23, lane slowwalks, opus): group names, a target's configs, prefix clashes and trusted files are looked up, a name's references share one member list (S5111-S5121); K219's rest is lane vmreach's.
- `vmreach_report.md` — K219's rest: what a called group reaches is walked on from a callee's walk (S5126-S5133).
- `vmreachfix_report.md` — review r310 of K219 fixed: the order the call graph is asked in (a largest callee last), the inlined calls' blocks walk only what they reach, ten counted shapes (S5171-S5180; S5130 deleted).
- `oldcrash_report.md` — K99, K184, K180: a listing out of memory returns NULL, a kept iterator compiles and answers, `--emit-ir` follows the shipped engine; two new bugs described (S5156-S5160).
- `oldcrashfix_report.md` — the fixes of review r312 on K99/K184/K180: K227 closed at the parse entry, three failure carriers and the command line under the injector, the entry-answer check reads every group (S5191-S5194).
- `stampabi_report.md` — K36, K209, K233, one abi event (118): the region exit tests before it reads, a ceiling of 0 means none, the table stamp is held to the tables written (S5256-S5260).
- `lbcount_report.md` — K168 (which lookbehinds count toward `rx_VALID_LB`), K143 closed (f6b360cfe), [VLB-PERR-PIN] built as `perr <offset>` (S5264-S5267).
- `lbtrim_report.md` — K168's code taken back out of lbcount (closed as a stated divergence, U26; S5264-S5266 gone); [VLB-PERR-PIN] closed.
- `scratchprune_report.md` — D226: `scripts/scratchprune` and the one remover `scripts/saferemove.py`; tmpdir.sh and wtprune --dir use it; first list in `scratchprune_evidence/`.
- `scratchfix_report.md` — D226, review r320's fixes F1 to F13 on `scripts/scratchprune`, `saferemove.py` and `wtprune`; new lists `list2_scratch.txt` and `list2_age.txt` in `scratchprune_evidence/`; `make test-remover`.
- `scratchfix2_report.md` — D226, review r323's fixes: one `judge()` for the list, the move and the deletion; `wtprune --dir` takes the named directory only, `--force` copies before it removes; lists `list3_scratch.txt`, `list3_age.txt`.
- `oom2_report.md` — K226 and K228: a landing for an arena no compile owns, a compound part that broke refuses the compile, every function of lib/pcrec.h driven through failing allocations (S5211-S5220).
- `oom2fix_report.md` — review r318's fixes: one probe for every file call that can fail for want of memory, a swallowed failure is a red, the command line under the injector in the `resource` arm (S5253-S5255, S5261-S5263).
- `notknown_report.md` — K234: a file call that fails for any reason but "no such file" refuses and names the path and the cause; which searches change from skipped to refused; the descriptor limit under test (S5277-S5280).
- `notknownfix_report.md` — review r324's fixes on K234: a key for a file already read falls back to its spelling, one declared exemption for the injectors, refusals compared by path and reason (S5286-S5289).
- `widearch_report.md` — the architecture note for [WIDE-CLASS-STEP], D227 (docs/design/wide_class_arch.md): the machine form as a declared table, one key as the way back.
- `widearch2_report.md` — rev 2 of that note after review r325: the condition on the preferred row, the form table asked in the driver, one line per finding W1-W30.
- `reread_report.md` — study of searches that read the same text again (K195, K199, K201, K202): census, PCRE2 growth, a hand-made scan memory on emitted C; note `docs/design/search_reread.md`, scripts `reread_evidence/`.
- `anafix_report.md` — K230 (2026-12-23, lane anafix): the analyzer's default scan is what the compiler reads, its usage text, the guide chapter on analyses (S5241).
- `anafix2_report.md` — the fixes of review r317: K230's class (every analyzer form that ends rc 0 loads in the compiler, or usage names it) and K231, the merge's dead stack read (S5247-S5250).
- `compmatch_report.md` — K243 (2026-12-23, lane compmatch): a split's match-here takes no end window; the check of match-here at every position (`tests/anchored/run_match_here.sh`), S5290-S5292.
- `compmatchfix_report.md` — review r333's six findings on K243 (2026-12-24, lane compmatchfix): the end window is a verdict on a one-attempt body, the check's four split forms and floors, S5293, the sanitizer runs.
- `charstart_report.md` — K242 and K245 (2026-12-23, lane charstart, opus): the character-start test follows every act that moves a start; the stepped reverse walk has a floor; tests/utf8/start_moves.py, the check over every row that moves a start; the list of acts.
- `sizereturn_report.md`, `sizereturn_evidence/` — K244 (2026-12-24, lane sizereturn, opus): a compile refused for its size is run once more at `--tune=min-size`, so no position decides which patterns compile (S5320-S5325).
- `slowlist_report.md` — K223 (2026-12-23, lane slowlist, sonnet): the lists still read once per item are keyed, sorted or made a graph node; only the kit's `mf_art_begin` is left (S5298-S5303); evidence in `slowlist_evidence/`.
- `stampfix_report.md` — the fixes of review r322 on lane/stampabi: the K209 refusal told and celled, the [K36] check counts the return's read (S5281), one reader of `_DFA_TABLE`, the ceiling spec text, one IR baseline re-pinned.
- `caretarch_report.md`, `caretarch_evidence/` — architecture note for `^` on the ordinary scan ([ENG-ABS-CARET], D228; 2026-12-23, lane caretarch, opus): the row tried in a scratch copy, population by group, the split and start-pinned patterns that must stay; note docs/design/caret_scan_arch.md.
- `caretarch2_report.md`, `caretarch2_evidence/` — revision 2 of that note after review r329 (2026-12-23, lane caretarch2, opus): the scan-choice table with its fallback tried in a scratch copy, every corpus pattern drilled, answers against libpcre2, the largest slowdown over all texts, one line per finding.
- `caretarch3_report.md`, `caretarch3_evidence/` — revision 3 of that note, text and numbers after review r332 (2026-12-23, lane caretarch3, opus): costs with the cheap texts kept, an oracle that plants the pattern's own matches, the limit witnesses.
- `inputfix_report.md` — K246, K247, K239, K240 (2026-12-24, lane inputfix, opus): a library's own bad `lib` line is refused, a library is one file whatever its spelling, a failed read is never the end of the file, a refusal keeps the caller's text; S5310-S5315.
- `readfix_report.md` — review r338's repairs, K251, K252, K253, K254, K256 (2026-12-24, lane readfix, opus): a pin on a file that does not parse is checked, the header's name reaches the artifact as written, a cut output is not exit 0, messages escape control bytes, an unreadable file's refusal names the asking line; S5334-S5339.
- `bugset3_report.md` — K257, K248, K255 (2026-12-24, lane bugset3, opus): one corpus walk for every reader, code padding bounded at column 1,000, library paths that do not add up.
- `smallchecks_report.md` — K241 and two check faults (2026-12-24, lane smallchecks, sonnet): the pre-commit hook runs its shell checks by `bash`; emit_sweep no longer drops a corpus file it cannot list (the "577 < 670" floor); search_kit.md refreshed (S5330-S5333).
- `needbyte4_report.md`, `needbyte4_evidence/` — D232 (2026-12-24, lane needbyte4, opus): the character walk starts at the word its pre-check found; prices over 6,432 cells, the edge test measured, the d3 floor re-pinned with its 20 members listed.
- `needbyte3_report.md`, `needbyte3_evidence/` — K249 after the cloud and review r348 (2026-12-24, lane needbyte3, opus): two undeclared selection reads declared, the walk's test asked once a call, the owner's corrected price table.
- `needbyte2_report.md`, `needbyte2_evidence/` — K249 after review r344 (2026-12-24, lane needbyte2, opus): the landmark walk tests one byte once its failed landmarks have paid for it; the owner's price table; the character walk's open price.
- `needbyte_report.md`, `needbyte_evidence/` — K249: a search keeps the needed-byte test unless its own search proves it (2026-12-24, lane needbyte, opus, abi 119): the table of every scan that counted as proof, prices by scan, what stays open (the start scans, the attempt scan, `rev-end`, `cover`).
- `sizereturn2_report.md`, `sizereturn2_evidence/` — K244, second half (2026-12-24, lane sizereturn2, opus): a compile refused for its emitted bytes is run at min-size, balanced, max-speed; the check that the list covers every cell; the cost.
- `ceiling_report.md`, `ceiling_evidence/`, `ceiling2_report.md`, `ceiling2_evidence/` — K236 (2026-12-24, lanes ceiling and ceiling2, opus): the stamped `subject_ceiling` counts the work no byte pays for; ceiling2 repairs review r350 (lazy loops, bodies that cannot consume, a witness and a row a term, the price after the size stops).
- `borrowtree_report.md` — D230: `scripts/borrowtree` lends a source copy for one command and removes it through saferemove.py; what keeps a copy, the measured cost of a copy, linked builds measured (2026-12-24, lane borrowtree, opus).
- `borrowtree2_report.md` — D230, review r353 repaired: one new environment for every process borrowtree starts, only finished copies are kept, marks on kept copies, the self-test green however it is started (2026-12-24, lane borrowtree2, opus).
- `capdesign_report.md`, `capdesign_evidence/` — the [ENG-TDFA] U4 design rewritten (2026-12-24, lane capdesign, opus): recount, the full move's gains and losses, the timing rule, four units.
- `capdesign2_report.md`, `capdesign2_evidence/` — that design revised after review r354 (2026-12-24, lane capdesign2, opus): search and find-all end at the DFA's span, match-here keeps today's VM code; measured at five tunes, 41 M calls against libpcre2.
- `capdesign3_report.md`, `capdesign3_evidence/` — text repairs from review r356 (2026-12-24, lane capdesign3, opus): the split decided where the prefilter's language is known, a declined split leaves today's bytes, the reader table, the timing rule on made-up results.
- `capdesign4_report.md`, `capdesign4_evidence/` — the same design repaired for U4d after review r359 (2026-12-24, lane capdesign4, opus): the search never calls match-here (rule, repair, both candidates measured), the reader table from U4a's code, a witness for each asker, 10 M calls with texts of 65 KB and caller buffers.
- `capu4a_report.md`, `capu4a_evidence/` — [ENG-TDFA] U4a groundwork (2026-12-24, lane capu4a, opus): the analyses table's recorded-answer column, the finisher's route asked by a stated asker (reader table), the one-writer census of DFA success sites.
- `capu4a2_report.md` — [ENG-TDFA] U4a, the r359 fix batch (2026-12-24, lane capu4a2, sonnet): three askers by switch, each recorded answer written exactly once, the census reads more spellings; S5416, S5417.
- `charspan_report.md`, `charspan_evidence/` — study (2026-12-24, lane charspan, opus): a DFA over character kinds, where its gain comes from (size; state as code, not rows), the first-match table that would choose byte or character step, run over 1408 patterns, and the owning table of every other choice; [WIDE-CLASS-STEP].
- `capu4b_report.md` — [ENG-TDFA] U4b (2026-12-25, lane capu4b): `--emit-facts FILE.rxt --target NAME` lists one target of a `.rxt` file; [facts-cli] and [facts-groups] (d) checks, sabotage S5431.
- `capu4b2_report.md` — [ENG-TDFA] U4b, the r361 repairs (2026-12-25, lane capu4b2): two compare rows, spec sentences.
- `landu4b_report.md` — landing of U4b into main (2026-12-25, lane landu4b, sonnet): merge 21d1fe2ac, mech shard table regenerated.
- `blockstate_report.md` — the 15 main-built category-1 predicate blocks: 3 built, 9 in part, 3 not; next is tag edges (2026-12-25, lane blockstate, sonnet; facts only).
- `plantcheck_report.md` — every mech plant still compiles (2026-12-24, lane plantcheck, sonnet): `m6read_check_sab_anchors.py --compile`, `[SABCOMPILE]` in test-codegen, S4793 repaired.
- `cutsuite_report.md` — K259: a mech arm whose runner ends non-zero with 0 failures is unmeasured; seven plants keep their symbol used (2026-12-24, lane cutsuite, sonnet).
- `mechtrust_report.md` — review r362 repaired on the joined K259 and compile-pass branches: one `LOADERS` table, two mech arms (2026-12-24, lane mechtrust, sonnet).
- `needbyte5_report.md` — review r357 fixes on the Unicode word search (2026-12-24, lane needbyte5, sonnet): the second longest-distance witness and S5418, the driver refuses a long token, K249 states the worst cases found so far, main merged, abi 120.
- `landnb_report.md` — landing of the needed-byte test and the Unicode word search (K249, D232, abi 120) over captures U4a and U4b (2026-12-25, lane landnb, opus): merge f047b50bf, byte sweeps against the branch.
- `capu4c_report.md` — [ENG-TDFA] U4c: a full DFA artifact reports groups at fixed places (2026-12-25, lane capu4c).
- `capu4d3_report.md`, `capu4d3_evidence/` — [ENG-TDFA] U4d-iii: the split built, off by default; `RX_VM_SEARCH`, `-fno-vm-free-search`, abi 121 (2026-12-26, lane capu4d3).
- `capu4c2_report.md` — U4c, the r364 fixes F1-F7: D27 cases regenerated, NULL asks, two witnesses, S5446 (2026-12-25, lane capu4c2, sonnet).
- `capdesign5_report.md`, `capdesign5_evidence/` — fixcap_design.md repaired for U4d after review r365 (2026-12-25, lane capdesign5, sonnet): two more split conditions, a long-line floor as its own unit, U4d as four units, the flag `-fno-vm-free-search`, the owner's page with the wider loss count.
- `stalewit2_report.md` — S4949 and S4950 re-witnessed; all 82 `boolops` sabotage rows detected (2026-12-25, lane stalewit2, sonnet).
- `pairland_report.md`, `pairland_evidence/` — PAIR's two repairs (D221 addendum 3; 2026-12-24, lane pairland, opus): the text is tested first, a search is priced in cycles; pairwhy's table by the real compiler, every corpus mover counted, the second timing prepared with its verdict rule (S5389-S5392).
- `pairland2_report.md` — PAIR merged with main, the timing rule takes D221 addenda 4 and 5, pins regenerated, five cloud kinds sent (2026-12-24, lane pairland2, sonnet).
- `ceiling3_report.md`, `ceiling3_evidence/` — K236 (2026-12-24, lane ceiling3, opus): repairs from review r358: one rule for untested iterations, the stack budget kept, a search for bounded lookaround bodies, the check over `_match`, `_next`, `-i` and utf8, a witness and a row for each term of the cycle price.
- `landstack8_report.md`, `landstack8_evidence/` — landing of PAIR (D221) and K236 over the needed-byte test and captures step 3 (2026-12-25, lane landstack8, opus): the movers against each parent's own, the patterns where the two search changes meet.
- `onecause_report.md`, `onecause_evidence/` — K235 (2026-12-24, lane onecause, opus): one cause for a failed compile (`PcrecCause`); only a compound part that declines falls back to the plain form (S5340-S5344).
- `slowuni_report.md`, `slowuni_evidence/` — K158 fixed, K162 and K166 closed by measurement, K164 narrowed (2026-12-24, lane slowuni, opus): the passes over the finished VM body read it once, a cycle's widths are re-evaluated only where a value they read fell; S5383-S5386.
- `landstack9_report.md`, `landstack9_evidence/` — landing of K235 (one cause for a failed compile) and K158/K164 (slow compiles) over main (2026-12-25, lane landstack9, opus): 0 movers; every corpus pattern made a branch of a compound, at the shipped and at low limits.
- `caretdesign_report.md`, `caretdesign_evidence/` — the design of `^` on the ordinary scan (2026-12-24, lane caretdesign, opus): the backward pass's floor at the entry's jump tried on every pattern it changes, a nearer one refuted by a corpus witness, the newline-only line-start test measured, the timing's verdict rule.
- `caretdesign2_report.md`, `caretdesign2_owner.md`, `caretdesign2_evidence/` — revision 2 of the design of `^` on the ordinary scan (2026-12-25, lane caretdesign2, opus): r336's findings, the needed-byte test kept for moved patterns, a second whole run where the machines do not fit, the landing table run on the figures (`verdict.py`), a loss probe (`loss.py`), and the owner's page.
- `caretdesign3_report.md`, `caretdesign3_owner.md`, `caretdesign3_evidence/` — revision 3 of the design of `^` on the ordinary scan (2026-12-25, lane caretdesign3, opus): r368's findings, the needed run kept for moved patterns, match-here kept from growing with the text, four units each with a test-only lever, the loss probe with bodies ending in a byte, a run and a set, and the owner's page.
- `choiceties_report.md`, `choiceties_owner.md`, `choiceties_evidence/` — which choices of a search depend on another choice (2026-12-25, lane choiceties, opus, reading only; [CHOICE-TIES], D234): 88 ties in `ties.tsv`, each judged; a census with 7 one-condition lifts and 2 denies; the first three worth cutting.
- `walkrun_report.md`, `walkrun_evidence/` — K249, the landmark walk and the needed run (2026-12-25, lane walkrun, opus): five forms priced, none built, a ruling asked; the walk's growth check counts blocks, not time.
- `tiearch_report.md`, `tiearch_owner.md`, `tiearch_evidence/` — architecture note on tied choices (2026-12-25, lane tiearch, opus; [CHOICE-TIES], D234 addendum 1), `docs/design/choice_ties_arch.md`; revision 2 by lane tiearch2 the same day, after review r370: three roads scored by one rule (they differ on 11 conditions), each "allowed" pair opened in a borrowed compiler (`open.py`), K262 as the worked example; no `src/` change.
- `k263_report.md` — K263 (2026-12-25, lane k263, opus): a possessive or atomic item that can never match kept its cut in the compound part `q`; the split derivation drops it; S5472, S5473.
- `joinplan_report.md`, `joinplan_owner.md`, `joinplan_evidence/` — the join on data in phases (2026-12-25, lane joinplan, opus; [CHOICE-TIES], D234 addendum 2), `docs/design/choice_join_plan.md`: every whole path of every pattern counted by striking table rows, 3,634 paths run, slot by slot against whole paths, the wrong question planted, 34 bugs of the month judged.
- `k261_report.md` — K261 fixed (2026-12-25, lane k261, opus): the end-mark tie fact is a run fact, and the marked machines get their scan edges after the swap; tests/endmark/tie_sweep.py, S5458-S5460; five sibling checks listed.
- `k262late_report.md`, `k262late_evidence/` — K262 fixed at the give-up (2026-12-25, lane k262late, opus): a search asks for a needed byte's absence where it would give up, and nothing else moves; S5505-S5514, the give-up sweep and the price tables.
- `shownpat_report.md` — every pattern shown to the owner as a test (tests/shown/), lane shownpat.
- `caretua1_report.md`, `caretua1_evidence/` — unit U-A1 of the one-pass `^` search (2026-12-25, lane caretua1, opus): the scan-choice table's start-anchor rows with `ordinary` denied, selection's forecast compared with the table on every compile, `--harness=scan-choice`; S5520-S5530.
- `caretua2_report.md`, `caretua2_evidence/` — unit U-A2 of the one-pass `^` search (2026-12-25, lane caretua2, opus): a first run that meets a limit is answered by today's compile, tried by `--harness=first-run-over`; S5490-S5502.
- `tagcensus_report.md`, `tagcensus_rule.md`, `tagcensus_evidence/` — study (2026-12-25, lane tagcensus, opus): what the VM's second pass costs a captures-only pattern whose groups move, and what a tagged DFA walk over the known span gives back; count and instructions, the timing by a night job.
- `findwhy_report.md`, `findwhy_rule.md`, `findwhy_evidence/` — why the window search is slower than the DFA walk on short class patterns (2026-12-25, lane findwhy, opus): a compare chain where a table was priced, and a loop gcc merges; 843 searches counted, the finisher condition shown to be a habit, night timing `290-findwhy-timing` owed.
- `carettime_report.md`, `carettime_owner.md`, `carettime_rule.md`, `carettime_evidence/` — the one-pass `^` search (2026-12-26, lane carettime, opus): the owner's page on the final code, the frozen rule of its timing, the job and its analysis; not timed.
- `r64des_report.md`, `r64des_evidence/` — design of the byte loop's vector form (2026-12-26, lane r64des, opus): `docs/design/memfn/walk_vector.md` rev 0, why no SIMD form is taken today, the contract conflict Q-1 (placement A/B/C), stop-set exactness census, NEON/x86 find prototypes.
- `r64des2_report.md`, `r64des2_evidence/` — rev 1 of `docs/design/memfn/walk_vector.md` after review r390 (2026-12-26, lane r64des2, opus): homes (vany's kernel generalised, the (form, level) relation, fn_rows' PREFIX walk), four placements (A, B, B', C) by bytes, vany-shape prototype with plants, (A)'s OFF census.
- `joinphase1_report.md` — phase 1 of the join plan (2026-12-26, lane joinphase1, opus): what the search's scan proves is asked in one place under three names, the facts record knows when a machine is built, a start-table row states its answers or does not build; no emitted byte moves; S5563-S5582.
- `r64cut_report.md`, `r64cut_evidence/` — rev 2 of `docs/design/memfn/walk_vector.md` cut to placement (A) by D240 (2026-12-26, lane r64cut, opus): the byte loop as its own always-inline function at every layer with today's text in `__body`, vector rows as its bodies, units U1/U2 wrapper/U3, pcrec hunks, the wrapper's timing shape; (A)'s OFF census re-counted (gcc-16 -O2 moves 52 of 143).
- `r64rev3_report.md`, `r64rev3_evidence/` — rev 3 of `docs/design/memfn/walk_vector.md` after review r395 (2026-12-27, lane r64rev3, opus): the ONE (form, level) table `formlevels.def` with its member x column table (V and vany keep their walkers, a noted deviation), the wrapper as a function slot over the chosen search row, shared level-block/token writers, V's membership writers split (q16 bit by `bb`), rungs and the four-value token set, S5668/S5669; q16 candidate-terms plants (`wv_cand`), the U1 render diff and its control.
- `r64rev31_report.md`, `r64rev31_evidence/` — rev 3.1 of `docs/design/memfn/walk_vector.md` after review r396 (2026-12-27, lane r64rev31, opus): V's level choice moved under `kit_walk` in U1 (prototype `v_under_kit_walk.patch`: render diff empty over 96 files, identity sweep 0 movers at four arms), no `fn` column (the slot reads the plan's pick; OVER = `walk-fn`), H6 taken on r396's evidence, the re-aimed four-member reach plant (run), `kit_pos_ranges`, row 56/61 restated, the -O0 vector-only map and S5670.
- `caretwhy_report.md`, `caretwhy_evidence/` — why the one-pass `^` search is over its limits (2026-12-27, lane caretwhy, opus): the state read from a table is a serial load a byte, and a `memchr` that moves nowhere; each checked by one change; the null arm's noise is code placement and the driver's slot order, with a method that averages it out.
- `capwhy_report.md`, `capwhy_evidence/` — why some patterns get slower when captures leave the VM (2026-12-27, lane capwhy, opus): gcc joins start and end into one 16-byte store, the start state after a lookbehind is read twice, the window search's byte loop below six compares; `lay.py` (arms over 48 layouts), `wide.py` (all splitting patterns), `census.py`.
- `r59oom_report.md`, `r59oom_evidence/` — kit R-59 / K222 (2026-12-26, lane r59oom, opus): MF_NOMEM, the out-of-memory answer of every kit entry that allocates on the C heap; the witness tests/memfn/run_nomem.sh; main's mapping patch; six plants.
- `kitbugs_report.md` — the kit's three bug repairs made ready to land (2026-12-26, lane kitbugs, opus): R-59 / K222 with pcrec's mapping, R-61 / K223, R-63 / K229, and review r392's eleven findings; S5700-S5709, S5720-S5723, S5730-S5734; `test-memfn-n2sample`.
- `loopmend_report.md`, `loopmend_rule.md`, `loopmend_evidence/` — the table form of the window search's byte loop (D238, R-62): the design page, the rule frozen before timing, 170 new patterns, the timing job and the bundle for the Mac (2026-12-26).
- `r62build_report.md`, `r62build_evidence/` — kit R-62 built (2026-12-27, lane r62build, opus): row B-walk-table, the window search's byte walk reads a 256-byte stop table at six written compares or more with no table offered (deny `byte-table`); its text equals loopmend's timed text; G2 walk-table stream; S5750-S5759.
- `k264_report.md`, `k264_evidence/` — K264, the size figure with a vector form taken (2026-12-27, lane k264, opus): every piece of text that differs between SIMD off and on, replaced pieces counted as the SIMD-off text they stand for, equal figures demanded by the floor check, S5760-S5764; one piece left to the kit.
- `r62cause_report.md`, `r62cause_evidence/` — why clang's `[[:xdigit:]](?!\w)` can lose with R-62's table (2026-12-27, lane r62cause, opus): the misses sit on the next-byte `\w` test's jump, on a short text the predictor learns by heart; the gcc cell is code placement; `place.sh` (arms over paddings), `where.sh` (misses by jump from branch stacks).
- `r62fix_report.md` — R-62's fixes (2026-12-27, lane r62fix, opus): review r397's FIX-NOWs, merges of main and r62cause, the cloud reds of 152a93640 (G2 window log: stdout/stderr splice; S5758 COMPILE-CATCH).
- `r64u1_report.md`, `r64u1_evidence/` — R-64 unit U1 of `docs/design/memfn/walk_vector.md` rev 3.1 §9.1 built at 0 bytes (2026-12-27, lane r64u1, opus): the ONE (form, level) table `memfn/src/formlevels.def` (`FLV_*`, `mf_formlv[]`, widened `mf_formdecl`, `mf_lvin`), H6's shared writers `kit_level_block`/`kit_note_form`, V's level choice under `kit_walk` (table wfV), spellings via `levels_c.def`, H5's membership writers and `kit_pos_ranges`, row 56's index half (`wf_at`), vany's mask columns; the render diff adopted into `memfn/tests/` (`make test-memfn-render`); render diff empty, identity sweep 0 movers at four arms.
- `r64u1fix_report.md`, `r64u1fix_evidence/` — R-64 U1 fixes (2026-12-27, lane r64u1fix, opus): every FIX-NOW of code review r391 (S794 re-aim, the render diff's vacuous-pass holes, S3004 per-member re-aim, `wf_at` 64-bit, the level block closes on failure, vany names its rows by index + the walker census, indented-row parsers, `kit_level_cells`, `void *ctx`, the `lv` assert, comment fixes), its DOC items in walk_vector.md, and U1's two cloud reds (S794 SABCOMPILE, C4 allowlist S4502/S4506); 0 bytes.
- `caprep_report.md`, `caprep_evidence/` — design of the two repairs of the DFA captures (2026-12-27, lane caprep, opus): the joined store and the start after a lookbehind; `docs/design/dfa_engine/capture_repairs.md`.
- `caprepb_report.md`, `caprepb_evidence/` — build of the first repair (2026-12-27, lane caprepb, opus): a span's end stored as unsigned, its check and sabotage rows, the corpus sweep and answer run.
- `caprepc_report.md`, `caprepc_evidence/` — captures repair 1 after review r402 (2026-12-27, lane caprepc, sonnet): the copying loop timed (`([a-z]+)` split 1.28, over the 1.10 line, open), the mech shard table back to 120 and its recipe, the span check's skips and its `^|$` witness.
- `k265_report.md`, `k265_evidence/` — K265, a loop never gives back before a group and its reference that can only be empty together (2026-12-27, lane k265, opus): the rule (a nullable reference to a group a cut or a loop sets has no first-character set), the sweep run_refempty.sh, S5810-S5814, and a second bug left open (a loop body with two empty ways).
- `k266_report.md`, `k266_evidence/` — K266, a loop whose body has two empty ways that leave a group differently is not made possessive when something reads the group (2026-12-27, lane k266, opus): (U3) in possessify.c, twoways.rxt, the sweep's second half, S5820-S5827
- `stackd27_report.md` — five branches (memfn-r64 landing, captures repair 1, K265/K266, shown4, mactools) merged into one landing stack, with review r406's fixes (2026-12-27, lane stackd27, sonnet).
- `k266c_report.md` — review r404's fixes to the K266 repair (2026-12-27, lane k266c, opus): the read groups come from `pcrec_bref_mark`, exact mark counts for six keeping clauses, 18 blocks in twoways.rxt, S5824/S5825/S5827 re-aimed, S5835, S5836
- `refloop_report.md` — review r403 F3 (2026-12-27, lane refloop, opus): a loop whose body holds a reference no longer makes its groups vary (`cap_index`, possessify.c); sweep and random generator extended, S5840 to S5843
- `k275_report.md`, `k275_evidence/` — K275, an unlimited count on a lookaround is minimum + 1 (2026-12-27, lane k275, sonnet): the libpcre2 table, the K128 bisect, S5846, lookaround_count.rxt.
- `hunt1_report.md`, `hunt1_assumptions.md`, `hunt1_evidence/` — the hunt for wrong answers in possessify and the readers of its marks (2026-12-28, lane hunt1, opus): none found; beside it K275 (working name), a lookaround under `+` gets one pass too few
- `k276_report.md`, `k276_evidence/` — K276, a lazy loop on the backward walk was stamped short on the trail (2026-12-28, lane k276, opus): the cost model class table by arm, `need_check.py`, S5847, k276_lazy_trail.rxt.
- `shown6_report.md` — the hunt's give-up patterns and the patterns mentioned since shown5 become tests (2026-12-28, lane shown6, sonnet).
- `k271_report.md`, `k271_evidence/` — K271, a one-pass `^` search that gives up costs about what ships (2026-12-27, lane k271, opus): one machine of it may cost `PCREC_MAX_ONE_PASS_WORK` closure steps; 42, 41 and 23 times the switch's compile before, 1.79, 1.55 and 1.20 now, 0 movers; S5774-S5777; r408 F1-F3.
- `caretland_report.md` — lane/k271 (the one-pass `^` search, on by default) merged with main, pins regenerated, the D3 record loss and its cause (2026-12-28, lane caretland, sonnet).
- `hunt2_report.md`, `hunt2_assumptions.md`, `hunt2_evidence/` — rule hunt, group 2, counted loops (2026-12-28, lane hunt2, opus): K276, a lazy bounded loop on the backward rung stamped too small a trail (false `PCREC_ERR_FRAMES`); 259,613 random patterns with no wrong match; 30 planted mistakes; a libpcre2 JIT crash.
- `hunt3_report.md`, `hunt3_assumptions.md`, `hunt3_evidence/` — the hunt for wrong answers in the skips to a possible start (2026-12-28, lane hunt3, opus): the skips held; found K277, a counted run on the backward pass drops the smaller start; proposed tests `k277.gen.py`
- `k277_report.md`, `k277_evidence/` — K277, a counted run's own start was dropped where the landing accepts for a pending lookbehind (2026-12-28, lane k277, opus): the class table, `k277_run_sweep.py`, S5848, lookbehind_run_start.rxt.
- `k278_report.md`, `k278_evidence/` — K278, a pattern refused as too large although it compiles without the prefilter a DFA overflow left (2026-12-29, lane k278, opus): the drop waits until every `--tune` position was refused; `movers.py`, S5960-S5963, overflow_prefilter.rxt.
- `k278b_report.md`, `k278b_evidence/` — review r421's fixes to K278 (a waiting row is asked for at every arrival) and K281 (no table drop after a DFA overflow), with the three checks that read the refused hybrid's quoted size (2026-12-30, lane k278b, opus): S5965, S5966, `rounds.py`.
- `hunt4_report.md`, `hunt4_assumptions.md`, `hunt4_evidence/` — rule hunt, group 4, the backward pass and accepts that carry a distance (2026-12-28, lanes hunt4 opus and hunt4b sonnet): no wrong answer in 184,647 pattern runs; all 18 planted mistakes seen, the counted-run ones weakly.
- `runrows_report.md`, `runrows_evidence/` — the counted-run planted mistakes of hunt4 become tests in `tests/lookaround/lookbehind_run_start.rxt` (2026-12-28, lane runrows, sonnet).
- `land1229_report.md` — the landing of lane/stack5 and lane/runrows (2026-12-29, lane land1229, sonnet): K277 FIXED, ledger, [RULE-HUNT] closed; cloud test and recidentity owed.
- `tagdesign_report.md`, `tagdesign_evidence/` — design and model of moving groups on the DFA (2026-12-28, lane tagdesign, opus): a state stays its thread list, 28 large patterns fit (at most 186 states, 48 registers), 0.39 of today's instructions at the middle, four build steps; `docs/design/dfa_engine/tag_design.md`.
- `tagdesign2_report.md` (evidence shared: `tagdesign_evidence/`) — the group-marks design revised after r412 (2026-12-29, lane tagdesign2, opus): the model on pcrec's own views and starts, 0 wrong groups, the retry's start, the loop rule by bytes, the timing rule as code; `docs/design/dfa_engine/tag_design.md` rev 2.
- `tagdesign3_report.md` (evidence shared: `tagdesign_evidence/`) — review r413's text fixes to the group-marks design, rev 3, the pop and ratio scripts re-run, the rare-regime bar drilled (2026-12-29, lane tagdesign3, sonnet).
- `growth85_report.md` — the growth check's red `alt_lit` edge cell: the captures repair's unsigned end store (a4f5dba4b, D245) added 60 counted bytes to a cell 5 under the cap; the cell moves 70586 to 70578 (2026-12-29, lane growth85, sonnet).
- `r64rev4_report.md`, `r64rev4_evidence/` — rev 4 of `docs/design/memfn/walk_vector.md` for the owner's D240 addendum 1 (2026-12-29, lane r64rev4, opus): the window search's byte walk a named file-scope macro by default, the function only under a vector level; prototype 21 sites, tokens and machine code equal to today's at gcc-16 and clang -O2/-O3 (84 of 84), the function control moving where U2's census said; the vector side by hand on 3 sites (answers 0 mismatches, NEON body in); (P) as a narrow C18 amendment for main to rule.
- `r64rev41_report.md` — rev 4.1 of `docs/design/memfn/walk_vector.md` answering review r414 (2026-12-29, lane r64rev41): every FIX-NOW and DOC item, the census's counted floor and mover-set rule, the C18 amendment's wording and checks (today's detector, admitted headers, leg (d)'s walk-name clause), ids S5890-S5899; `von_proto.py` fixed and re-run in `r64rev4_evidence/`.
- `r64u2p_report.md`, `r64u2p_evidence/` — R-64 unit U2' built (2026-12-29, lane r64u2p): the window search's byte walk as the file-scope macro `<UP>_MF<h>_WV` by default, deny `walk-vector`; the two proofs (tokens 1212/1212; Mac machine-code census 4 cells PASS at de44e34dc, U2NOW deciding per ruling R-2); the x86 census box job `300-kit-u2pcensus`; S5890/S5891/S5899.
- `r64u2pfix_report.md`, `r64u2pfix_evidence/` — review r415's fixes to R-64 U2' (2026-12-29, lane r64u2pfix): every FIX-NOW and DOC item; the [facts-decisions] walk witnesses with a floored exempted-line count; S5950 (the define side's parameters); the census tool's one-arm-refused STOP, floor source and U2NOW basename; F14 (main's (a)): the rung-4b give-up stated in tuning/registry and limits.md §8.4¶4a made general, the edge pinned in test-codegen `[walk-cap-edge]`; main's stop check 0 of 15662 rows at default options.
- `suitefix_report.md` — the factoring limit that went red on a slow cloud machine judged by a count of classes looked up (CPU limit now a runaway stop, S5900); the axes shards re-weighed from seven runs, 24 shards, predicted slowest 81 min (2026-12-29, lane suitefix).
- `tagt1_report.md`, `tagt1_evidence/` — step T1 of the moving groups on the DFA, dark (2026-12-29, lane tagt1, opus): the finish's NFA, origins, registers, early end and a listing replayed against libpcre2, 0 wrong groups in 216 M matches; `X{n,}`'s last required pass must be the loop's own (R-1); S5850 to S5872; no emitted byte moved.
- `tagt1fix_report.md`, `tagt1fix_evidence/` — review r416's fixes to step T1 (2026-12-29, lane tagt1fix, opus): the step over the last newline was not asked for its operation list (one wrong group), every loop over a row's cells read, eight faults the suite passed now red, the reasons for no finish made true; 0 wrong groups in 227 M matches; S5873 to S5883; no emitted byte moved.
- `tagt2_report.md`, `tagt2_evidence/` — step T2 of the moving groups on the DFA (2026-12-29, lane tagt2, opus): `--engine=dfa` writes them (`src/gen/emit_finish.c`), 0 wrong groups in 18.6 M matches, 0 movers without the flag, a match 0.42 of the default's instructions (median of 28 patterns, worst 0.67); fields split by a byte they can hold still grow with the square of their number.
- `tagt2fix_report.md`, `tagt2fix_evidence/` — review r418's fixes to step T2 (2026-12-29, lane tagt2fix, opus): a run of bytes that decide nothing is one step (gcc 15,464 to 1,344 M on a 128-byte literal), a walk over the code limit refused at once with `--no-captures`, 23 rows S5921 to S5943; twelve named patterns had a group no subject set; 0 wrong groups in 19.0 M matches against libpcre2 and the forced VM, 0 movers without the flag.
- `sumref2_report.md` — the checkers_lookaround and pred_mapping summaries refreshed against 76e9441b4 (2026-12-29, lane sumref2, sonnet).
- `shown7pins_report.md` — the corpus pins re-made after lane/shown7's group_shapes.rxt: rxtsource counts, 58 start-set movers, the D3 floor (2026-12-29, lane shown7pins, sonnet).
- `capnight_report.md`, `capnight_evidence/` — the timing night for groups at fixed places prepared (2026-12-29, lane capnight, opus): `set.tsv` (72 judged patterns, 22 watched), section 6's rule as `rule.py` with a self-test, `night.py` (three arms, 48 code layouts, every group against libpcre2; about 7 minutes of machine time), the job script; `movers.tsv` and `moverule.py`, 40 default patterns moved by captures repair 1; `vmrule.py`, the frozen reading of the [VM-CAP-STORES] part. Nothing timed that counts.
- `statearch_report.md`, `statearch_evidence/` — architecture note on DFA states written as code (2026-12-29, lane statearch, opus): `docs/design/state_code_arch.md`; one writer on records shared with the VM, two choice tables, a corpus census of the sites.
- `statearch2_report.md` — revision 2 of `docs/design/state_code_arch.md` after review r419 (2026-12-29, lane statearch2, opus): one writer of states as code, one table for who finishes a match, the groups' filler read off it; the census splits scan edges into runs that stay and runs that count.
- `statearch3_report.md`, `statearch3_findings.txt` — nine text fixes to `docs/design/state_code_arch.md` after the re-check of revision 2; the note is ACCEPTED (2026-12-29, lane statearch3, sonnet).
- `r64u3_report.md`, `r64u3_evidence/` — R-64 unit U3 built (2026-12-30, lane r64u3, opus): the window search's walk gets vector level bodies (walk-vector-w32/-w16/-q16) behind the walk macro, with the narrow C18 amendment, the per-writer -O0 control and every U3 sabotage row; the default output unmoved (0 movers), G2-WV 0 mismatches at both layers; abi 121 -> 122; the timing rule `u3time_rule.md` (DRAFT) and job `300-kit-u3time` OWED.
- `r64u3fix_report.md`, `r64u3fix_evidence/` — review r424's fixes to R-64 U3 (2026-12-30, lane r64u3fix, opus): every FIX-NOW and DOC item; the timing job `300-kit-u3time` runnable end to end (the judged yardstick T without the rows, main's conditions (a) and (b), VOID/NONE/completeness, U3T_Q16, the size column) with its standing 2-row `--smoke`; one kit head writer and published op lists (0 movers); the C18 walk lint by position with the order clause; sabotage rows S5975-S5986 and mech arm `memfnrows`.
- `r64u3fix2_report.md`, `r64u3fix2_evidence/` — R-12 on R-64 U3 (2026-12-30, lane r64u3fix2, opus): `memfn/tests/check_targets.sh` cuts the needs-suffice cell by a callee FIXPOINT, not a selector name list (the x86 w16 cell kept `<H>wv` over a dropped `__w32`, S3004 ANOMALY in the cloud), with the in-script `cut_control`; S5981's REACH reads the guarded-bytes stamp so the plant flips it.
- `r64u3rb_report.md`, `r64u3rb_evidence/` — R-64 U3 re-based on main a6502f523 alone (2026-12-31, lane r64u3rb, opus; R-20): the merge, 0 default and deny movers against main, the 28 vacuous wv reach probes and S5658 mended under reach_shape.py and the two fake compilers, RECHECK-2's `_W[A-Za-z]` place lint, the pin package.
- `r64u3rb2_report.md`, `r64u3rb2_evidence/` — R-64 U3 re-based on main a second time, onto af99e4aae (2026-12-31, lane r64u3rb2, opus; R-23): the merge and its shared files, 0 default and deny movers against main, the vector-on movers equal to the level census, the pin package, the suites at the tip and at BASE.
- `tieback_report.md`, `tieback_evidence/` — every choice names its way back (2026-12-29, lane tieback, opus, design only; [CHOICE-TIES] phase 3), `docs/design/choice_ways_back.md`: one way back is missing at shipped limits (a filter kept after too many DFA states, then too much text), 71 of 7,647 patterns at lowered limits, 0 with a three-line trial.
- `gccwork_report.md`, `gccwork_evidence/` — why gcc works long on the group step: jumps back into one knot of states make its value numbering start again; seven ways to write the walk, 449 real patterns, the limits (2026-12-29, lane gccwork, opus).
- `loopwhy_report.md`, `loopwhy_rule.md`, `loopwhy_evidence/` — why the byte loop is fast or slow (2026-12-29, lane loopwhy, opus): one cause for [WALK-APART] and [WALK-GAIN], the jumps taken a byte, which gcc sets by where it puts the shared step; no pattern fact picks between the two old texts; one loop with a hint takes both steps at one jump at one to four compares (120 of 120 fresh patterns by count); cycles OWED, job 290-loopwhy-timing.
- `capu4d4_report.md` — U4d-iv, the VM-free search for groups at fixed places on by default (2026-12-29, lane capu4d4, opus): 585 of 8,271 patterns move, 575 of them to a search without the VM, 0 wrong against libpcre2; three latent defects of U4d-iii repaired.
- `unrun6_report.md` — the six opt-in targets nothing ran: verdicts, times, proposed homes; `test-specimen` mended (2026-12-30, lane unrun6, sonnet).
- `capu4d5_report.md` — review r423's fixes on the fixed-place switch, documents and tests only: which patterns get the VM-free search, what the movers check does not ask (80 patterns, listed), answers of the denied artifacts, four sabotage rows (2026-12-30, lane capu4d5, opus).
- `capu4d6_report.md`, `capu4d6_evidence/` — main with K278 merged into the fixed-place branch: a dropped VM-free search and a prefilter whose drop waits, in one compile; the default against the denied build at four sets of lowered limits, no defect; S5987, S5988 (2026-12-30, lane capu4d6, opus).
- `k278d_report.md` — the allocation-failure test accepts `says_add`'s declared fallback (`tests/core/alloc_fallbacks.tsv`), aims at every call of it and reads what it says; S5968; the branch's second walk of the size ladder costs 345 allocations for nothing where no row can wait (2026-12-30, lane k278d, opus).
- `finisher_report.md`, `finisher_evidence/` — design of one table for who finishes a match (2026-12-30, lane finisher, opus): ten rows, asked for match-here and search, a struck row as the way back; tried on a scratch copy at 0 movers over 9,633 patterns; beside it a use of freed memory behind `--harness=finish-listing`.
- `finisher2_report.md`, `finisher2_evidence/` — that design corrected after review r427 (2026-12-30, lane finisher2, opus): how groups are filled and whether a row may be struck are columns, the gate as whole commands with an `&` pattern file, the planted rows tried; T3's row added alone to the corrected trial works and falls back.
- `finab_report.md` — units A and B of the finisher table built (2026-12-30, lane finab, opus): the prefilter's language is asked in selection and the boundary refusals are rows; 0 movers.
- `finc_report.md` — review r439's fixes and unit C (2026-12-31, lane finc, opus): `finisher_rows[]` answers who finishes a match-here and a search, a late no strikes its row, one writer; 0 movers.
- `r67list_report.md`, `r67time_rule.md`, `r67list_evidence/` — R-67's frozen exam (2026-12-30, lane r67list, sonnet): 190 patterns nobody has timed (30 each at 1-4 compares, 60 table, 10 five), the reading rule and its verdict program; no time was taken.
- `k285b_report.md`, `k285b_evidence/` — K285's leak closed at the class level (`RowState`, restored whole by the late ladder); patterns past the size limits get their prefilter back or a true stamp; S6014-S6016, growth `late_pf` (2026-12-30, lanes k285b and k285c, opus).
- `k283_report.md` — K283: the finish listing built into the machine the attach builds again; it now leaves the compile alone; S5989 (2026-12-30, lane k283, sonnet).
- `reachlint_report.md` — a sabotage row whose reach probe cannot fail (its miss line holds the expect) is refused: `tests/mech/lib/reach_shape.py`, [REACHSHAPE]; S5667, S5890, S5891, S5950 mended (lane reachlint).
- `r67time_result/` — R-67, the gcc one-loop byte walk: timed 2026-12-31, FAILS (7.9 % of natural cells over 1.10): verdict, cells, breakdown by compares (main).
- `laneclose_report.md` — D256: a lane's own cleanup inside `scripts/lanecheck` (`scratchprune --lane`, `keep:` lines) (lane laneclose).
- `capu4d7_report.md`, `capu4d7_evidence/` — D257: fixed-place groups on by default with one temporary row, `narrow-place`: 17 texts keep the forward scan on the DFA, checked against libpcre2 by `tests/captures/place_model.py`; S6020 to S6024 (2026-12-31, lane capu4d7, opus).
- `capu4d8_report.md` — the FIX-NOW findings of review r443 on the D257 row: wording, four small gaps in its checks; no emitted byte moves.
- `onewriter_report.md`, `onewriter_evidence/` — the `^` walker in the group step's form, timed over all 492 corpus artifacts of the walker (1,607 cells better, 5 worse), and the design of the one writer; the marks, the trial, gcc's time and the size limits (2026-12-30, lane onewriter, opus).
- `onewriter2_report.md`, `onewriter2_evidence/` — the one-writer design revised after r434; the text unit C would write compiled, checked against libpcre2 and timed once: 0 wrong, better in 1,369 cells of 1,683, but the frozen marks fail on one class of 27 cells; the largest counts before and after (2026-12-30, lane onewriter2, opus).
- `onewriter3_report.md`, `onewriter3_evidence/` — the one-writer design's revision 3, review r436 answered in text: the group step's record re-written from the words alone (0 texts moved), the suites that read the walker's text with their new readers and size witnesses, the proposed gate in `ana.py` (2026-12-30, lane onewriter3, opus).
- `onewab_report.md`, `onewab_evidence/` — the one writer of DFA states as code built and the group step made its customer (units A and B of the one-writer design): no emitted byte moves; the identity runs `ident.py` and `sweeps.sh` (2026-12-31, lane onewab, opus).
- `finc2_report.md` — the FIX-NOW items of review r442 on the finisher table (2026-12-31, lane finc2): a reject row for the order of the first two rows, a wider one-writer check, words; 0 movers.
- `finc3_report.md`, `finc3_evidence/`, `finc3_brief.md` (review r442) — main with fixed-place groups by default merged into the finisher table's branch (2026-12-31, lane finc3, opus): 0 movers against main at every setting run, 23 sabotage rows detected.
- `featmix_report.md` — the shared set of patterns that mix the features (`tests/mixed/`, 94 rows, 61 with `&`) with a check that each reader sees every kind, and the facts pcrec states proved over the corpus (`tests/factproof/`); S6050 to S6057 (2026-12-31, lane featmix, opus).
- `vmtwin_report.md`, `vmtwin_evidence/` — K289: patterns whose search moved to the DFA stopped testing the VM; `RXTVM=1` runs them again on it, 13 planted bugs seen again, S6060 to S6067 (2026-12-31, lane vmtwin, opus).
- `r70_report.md`, `r70_evidence/`, `r70time_rule.md` (DRAFT) — R-70: the landmark walk byte loop rotated (`mf_site.hit_stream`, MF_SITE_ABI 32, deny `walk-rotated`), census, jump proof, answers, the draft timing rule (lane r70).
- `r70fix_report.md`, `r70_evidence/fix/`, `r70_evidence/time/copyrun.sh` — review r444's fixes to R-70: literal leg jobs and their copy proof, the reader's completeness/precedence/both-legs rules, selftest 24/24, the groups-off -i movers, rows S6072/S6073/S6076 (lane r70fix).
- `r71_report.md`, `r71_evidence/`, `r71time_rule.md` (DRAFT) — R-71: the rotated walk OFF by default, exp1 (`__builtin_expect` on the guard) behind the PAIR lever `--memfn=walk-rotated`; identity to R-70's parent, the lever's movers = R-70's, the 128-row fresh draw, the timing job (110/111 jobs, r71t.py, r71t_read.py with the FRESH verdict) and its selftest (lane r71).
- `r71fix_report.md`, `r71fix_evidence/`, `r71_evidence/time/pre71.sh` — review r451's fixes to R-71's timing rule (still DRAFT): the closing line reads both lines of every leg (a FRESH FAIL under a whole-leg VOID, FRESH-only VOIDs named), 35-case selftest with crafted populations and mutants, R-70's pre-job checks restored in the jobs (answers with guard pages, jumps), REACH of S6030/31/32/34 on the forced artifact, the draw re-run (lane r71fix).
- `r71gate_report.md`, `r71gate_evidence/`, `r71_evidence/time/gate71_selftest.sh`, `r71c_evidence/walkstop.py` — R-3: main's gcc pre-check stop (jumps.py `?` on 3 rows, an x86 false probe); the gcc gate now reads E with r71c's walkstop.py (jumps.py recorded), census 1.00 on 556, a 2-jump mutant STOPs (lane r71gate).
- `r72_report.md`, `r72_evidence/` — R-72: the rotated walk ON by default (D258), both loops behind the text's own `#if defined(__GNUC__) && !defined(__clang__)`; force = R-71's line alone, deny = the text before R-70; the compile-only object check (objcheck_cmd.sh, 684 rows), the shape check (landwalk §5), S6074, S6033 re-aimed (lane r72).
- `r70why_report.md` — why R-70's rotated walk lost 32 gcc cells (gcc 15.2 placed the loop after the function's `ret`) and the one-change exp1 check (the hint); landed by lane r72fix with review r454 F9 (lane r70why; its evidence stays on origin/lane/memfn-r70why).
- `r71c_report.md` — R-71's exp1 census: the hinted loop inline, the landmark exit still out of line on 347 of 556 rows; landed by lane r72fix with review r454 F9 (lane r71c).
- `r72fix_report.md`, `r72fix_evidence/` — review r454's rulings on R-72: the default walk as ONE file-scope macro `<UP>_MF<h>_PFWALK` (D155 add. 1), abi 124, F2-F9, Mac stamps/simdfloor/G2/plants/emit_sweep/objcheck (lane r72fix).
- `r72merge_report.md`, `r72merge_evidence/` — main d1e7c3b83 (K290, abi 123) merged once into R-72 (abi 124 kept), pins to the merge, shards regenerated; the 684-row objcheck re-based NEW-internal (gcc default == own forced, clang default == deny == main) with a K290-only text check against R-71; Mac stamps, emit_sweep, objcheck (lane r72merge).
- `r69d_report.md`, `r69d_evidence/` — R-69's design (`docs/design/memfn/walk_bound.md` rev 1): R-67's gcc loop with the stop-path bound kept (N.bnd's form, general d), the bit-test threshold T from a calibration draw judged on a disjoint verdict draw, the clang object check and fold census, rows `walk-loop`/`walk-loop-bits`, abi event, the owner's comment, shape check and S6075; predictions and a directional gcc-16 probe (lane r69d).
- `r69d2_report.md`, `r69d2_evidence/` — R-69's design rev 2 (`docs/design/memfn/walk_bound.md`, review r447 as ruled in r69d_rulings.md R-2): no bit test (T = none), the stop-path bound at every site (w = d included), one draw with every input written, `kit_compiler_block` in its own commit with its byte-identity proof, the stop-path bound census (Mac prototype `stoppath.py`: w > d KEPT 80 of 82 at -O2, S6075 red), R-67's rule verbatim plus a diff list, plan row [PROTECTED-FORMS] (lane r69d2).
- `r69d3_report.md`, `r69d3_evidence/` — R-69's design rev 3, the last (`docs/design/memfn/walk_bound.md`, r447's re-check `fixind_rev2.md` FI-1 to FI-16 as ruled in r69d_rulings.md R-3): the stop-path census becomes a LISTING with no red condition (pairing by the marked loop's index, MERGED dominates UNREAD, a selftest of two planted listings; Mac prototype `stoppath3.py`), the draw's `d w bits` columns and r447 ref, `kit_compiler_block` with finished arms and a NULL-condition one-arm call, per-macro identity counts, and §12 the BUILD PLAN (units B0, A, B, L, P, T, R) (lane r69d3).
- `r67design_report.md`, `r67design_evidence/` — R-67's design, `docs/design/memfn/walk_loop.md` rev 1 (2026-12-30, lane r67design, opus, design only): the loop as a macro chosen by `#if` on the compiler, the test in its own macro, composition with U3, prototypes over 605 sites; the cover row's loss is `\b(\w\w)\b` alone.
- `r67rev2_report.md`, `r67rev2_evidence/` — R-67's design rev 2, `docs/design/memfn/walk_loop.md` (2026-12-30, lane r67rev2, opus, design only): review r425 applied as ruled; the one loop at 1-4 compare walks only (tables and five compares keep today's text), a kit-spelled bit test at the 91 bit-test candidates, the WL pair's place clause both ways, guard-page answers; the 605-row census re-run.
- `r67u1_report.md`, `r67u1_evidence/` — R-67 unit U1 built (2026-12-30, lane r67u1, opus): the window search's loop as one loop under gcc by an `#if` in WL's own macro (clang unmoved in tokens and code at 365 of 365), the D252 check with its controls and S5999, S5990-S5998, the night job `300-kit-r67time` and its 2-row smoke.
- `r67loop1_report.md`, `r67loop1_evidence/` — R-12 (r426 LOOP-1) fixed (2026-12-30, lane r67loop1, opus): the gcc WL arm's start clamped into [S, S + N] where RAISE writes (one predicate `wf_raises`), the shape check's clamp clause and RAISE witness, walkloop_raise.rxt (libpcre2) and its guard-page check; only g0008/g0026/g0040 move against fefe435e8.
- `r67pins_report.md` — R-17 (2026-12-30, lane r67pins, sonnet): R-67's last cloud red mended with tests and docs only: the four C3 population pins re-pinned from cloud run 52852987891 (Linux, python 3.14), tests/memfn/CLAUDE.md back under its shape target (walk-pin rule to NOTES.md), the stale candidacy phrase (members or non-members within 64) in wrap_shape_check.py and S5998, and R-16's fixed not-before for r67time_job.sh with its selftest.
- `r69why_report.md`, `r69why_evidence/` — R-69 NEED 1: the cause of R-67's 13 natural losers at one and two compares, read from the x86 machine code (N drops O's stop-path bound branch) with its one-change timing (lane r69why).
- `r69build_report.md`, `r69build_evidence/` — R-69 built (2027-01-01, lane r69build, opus): units B0 (R-67 re-based), A (`kit_compiler_block`, byte-neutral, 3,870 pairs) and B (the stop-path bound kept, the PLACE CLAUSE, S6075, abi 126), Mac checks and what is owed to the cloud and Linux.
- `r69list_report.md`, `r69list_evidence/` — R-69 unit L: `fresh69.py`, `verdict69.py`, `texts69.py`, the rule generator; `fresh69.tsv` (the draw) OWED to main on Linux (lane r69list).
- `r69rule_report.md`, `r69time_rule.md` — R-69's timing rule, generated by `rule69_gen.py` from main's draw (lane r69rule).
- `r69job_report.md`, `r69job_evidence/` — R-69 units P and T as queue jobs (`120-main-r69pre.job` compile-only, `121-main-r69time-gcc.job` the timing), their shared steps `r69run.sh`, the §4.4 jump listing `jumps69.py`, the C67 loser list, the reader checked on the whole population (lane r69job).
- `r69shape_report.md`, `r69shape_evidence/` — R-69 unit P read before the timing: KEPT/MERGED is the pattern's class (w = d = 0 with a trivial window test), not the build; the draw holds no w = 0 row by construction; x86 UNREAD is mostly the reader's missing memory-operand compare (lane r69shape).
- `r69zero_report.md`, `r69zero_evidence/` — R-69's SECOND timing population (main's R-11, the w = d = 0 class): the draw script `fresh69z.py`, texts `texts69z.py` (short = 4,096 unique shuffled pieces), the pieces proof, the rule generator, `verdict69z.py`, jobs 106 (build) and 113 (timing), the w = d = 0 loop read in both arms, the stop-path reader's x86 memory-compare mend (lane r69zero).
- `r69zwhy_report.md`, `r69zwhy_evidence/` — why some w = d = 0 rows of R-69's second population lose: not a lost bit test (same C test in O and N) but N's gcc-only pointer loop placing the step after the test (2 taken branches a byte where O takes 1), read on arm64 for z0098/z0101; x86 gcc 15.2 reading owed (lane r69zwhy).
- `r69pl_report.md`, `r69pl_evidence/` — which timing verdicts the pad held still (mkso in-file pad: N pinned by the hint reordering gcc functions, R-67/R-69/R-69z; pad object before the arm: both gcc arms pinned by section alignment, R-66/R-70/R-71/R-72) and the open cause of z0071/g0060 losing after another text, with one Linux check (lane r69pl).
