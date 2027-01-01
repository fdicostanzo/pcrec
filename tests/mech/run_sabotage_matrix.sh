#!/usr/bin/env bash
# tests/mech/run_sabotage_matrix.sh — GENERATE the sabotage detection tables
# instead of hand-writing them ([MECH-1], subsumes [MECH-2]).
#
# WHY THIS EXISTS. Every "disabling X fails N cases" figure that used to live
# by hand in tests/*/CLAUDE.md goes stale silently, and every attempt to
# maintain such a figure by hand in this project has failed at least once —
# including twice in the same review (see tests/reject/CLAUDE.md). One prior
# figure was contaminated because a hand-rolled copy+sed+`git checkout` loop
# reverted a sabotage with `|| true` inside a tarball copy that is not a git
# repo, so a second sabotage landed on top of the first without anyone
# noticing ([MECH-2]'s lesson). This script owns the sabotage edits, applies
# each to a FRESH tree copied straight from `git archive HEAD` (one tree per
# sabotage, never reused, never reverted), VERIFIES the edit actually landed
# before trusting the tree, builds it, runs the suites the sabotage's own
# documentation says are relevant, and prints a diffable matrix. Docs should
# cite this script's OUTPUT, not a copied number — re-running it is how drift
# gets caught.
#
# Every sabotage is a small file under tests/mech/sabotages/S<NN>_*.sh that
# sets SAB_ID, SAB_FILE, SAB_SUITES, SAB_DESC, SAB_BEFORE, SAB_AFTER (and
# SAB_COUNT, default 1, and SAB_HARNESS_TARGET for corpus-suite sabotages).
# tests/mech/lib/replace.py is the ONLY thing that edits a sabotaged file: it
# refuses to run unless the BEFORE text appears in the target file EXACTLY
# SAB_COUNT times, and refuses to trust the result unless AFTER text is found
# in it afterward. That is the MECH-2 lesson applied per-file rather than
# trusted to a revert.
#
# Usage:
#   bash tests/mech/run_sabotage_matrix.sh              # run every sabotage
#   bash tests/mech/run_sabotage_matrix.sh S13           # run just S13 (id
#                                                         # prefix match)
#   bash tests/mech/run_sabotage_matrix.sh --help        # the field list
#   KEEP=1 bash tests/mech/run_sabotage_matrix.sh        # keep scratch trees
#   VALIDATE_ONLY=1 bash tests/mech/run_sabotage_matrix.sh  # fields only,
#                                                         # seconds, no build
#   REACH_ONLY=1 bash tests/mech/run_sabotage_matrix.sh  # every row's reach
#                                                         # probes on the clean
#                                                         # tree; no plants
#
# [MECH-REACH, 2026-08-25] A ROW WHOSE WITNESS IS A CONSTRUCT DECLARES ITS
# REACH. Three optional fields, and the verdict they can produce.
#
#   SAB_REACH         a command, run on the CLEAN tree BEFORE the sabotage is
#                     applied, whose stdout+stderr must contain the literal
#                     SAB_REACH_EXPECT. `$PCREC` is the clean tree's binary,
#                     `$TREE` its root, `$REACH_TMP` a scratch dir which is
#                     also the cwd (so a probe that writes an output file
#                     cannot write into the shared clean tree).
#   SAB_REACH_EXPECT  ONE REQUIRED LITERAL SUBSTRING PER LINE, all of which
#                     must appear. Typically the EXACT diagnostic each witness
#                     produces AT THE SABOTAGED SITE -- that is what makes the
#                     check about reach rather than about the construct being
#                     refused somehow, somewhere. Several lines because a
#                     row's detector is usually several witnesses at one site,
#                     and asserting one of them leaves the rest free to expire.
#                     A probe MUST be able to fail: no line it prints with echo
#                     or printf, other than a whole expect line, may contain
#                     one (`else echo NO-X` against the expect `X` passes both
#                     ways). Write the miss line without it (`miss: ...`). The
#                     runner FATALs on it (lib/reach_shape.py has the rule).
#   SAB_REACH_POP     zero or more `FILE|EREGEX|MIN` lines: the file must hold
#                     at least MIN lines matching EREGEX at HEAD. The count is
#                     PRINTED whether it passes or fails. The regex is
#                     everything between the FIRST and the LAST `|`, so an
#                     ERE alternation inside it needs no escaping.
#   SAB_REFUSAL_RE    REQUIRED for SAB_EXPECT=BUILD-REFUSED (forbidden otherwise): an ERE the
#                     failed build's log must match -- the guard that MUST refuse, so a plant
#                     refused by some other error reads UNDETECTED (r245 F13).
#   SAB_REQUIRE       space-separated instrument requirements; the vocabulary
#                     is CLOSED and today holds exactly `asan`.
#
# [admin1007] SAB_EXPECT=BUILD-REFUSED. A row whose sabotage must make the
# sabotaged tree's `make all` FAIL (a plant that a compile/link-time guard --
# a static assert, a missing symbol, a -Werror-grade check -- is meant to
# refuse) declares it. Build fails: verdict DETECTED. Build succeeds: verdict
# UNDETECTED ***UNEXPECTED***, counted and exit-1 like any mismatch; no suite
# runs either way. Without the declaration a failing build stays the
# BUILD-FAILED ANOMALY (an unbuildable tree measured nothing).
#
# [MECH-NOCOMPILE] SAB_EXPECT=COMPILE-CATCH. A row whose plant is meant to
# make a GENERATED or COMPILED artifact fail to build (a _Static_assert, a
# missing declaration, a header edge a check compiles without -I) declares it.
# Some arm's log carries a compiler error (`NOCOMPILE_ERE`): verdict
# DETECTED-BUILD. No arm's artifact failed to compile (the catch stopped
# firing, or something else caught the plant): UNDETECTED ***UNEXPECTED***,
# counted and exit-1. Undeclared, the same compile failure stays ANOMALY.
# THE ANOMALY CEILING: the run exits 1 when `anomalies` exceeds
# MECH_ANOMALY_CEILING (default $ANOMALY_CEILING_PIN below, 0), so an unmeasured
# row cannot leave the matrix green.
#
# A row failing SAB_REACH/SAB_REACH_POP is **UNREACHED**: a THIRD verdict
# beside DETECTED/UNDETECTED/ANOMALY, counted in the trailer, RED in the
# headline, and its sabotaged tree is never built. A row may declare
# `SAB_EXPECT=UNREACHED` with a mandatory `SAB_EXPECT_REASON`, and the
# reverse direction is checked too (`NOW REACHED`), on the same argument
# `SAB_EXPECT`'s `NOW DETECTED` rests on.
#
# A row declaring SAB_REQUIRE the run cannot satisfy is **ANOMALY**, never
# UNDETECTED (Frank's ruling 2026-08-25): an absent instrument is the absence
# of a measurement, and reporting it as "the guards missed it" is a claim
# about the CODE and a false one.
#
# THE SAME RULE HOLDS FOR AN ARM'S OWN LOG (lane mechfix, 2026-09-17): a
# suite log that is MISSING/EMPTY (`NAME:NO-LOG(<file>)`) or holds no
# scrapeable failure total (the `ERRfail/?pass` cell) is **ANOMALY**, never
# a synthesized count in either direction -- neither DETECTED (the old
# `${f:-1}` default, which scored a suite that NEVER RAN as having caught
# the plant; S249's first run is the incident) nor UNDETECTED. `score_arm`
# below is the one place a scraped count becomes a verdict bit; a real
# failure from another arm still outranks the anomaly, S155's own rule.
#
# WHY (docs/dev/plan.md [MECH-REACH]; D69 addendum). S70's four escape
# witnesses were retired ONE PER WAVE as module `assertions` implemented the
# constructs they probed, and after [M6.5.2] retired the last one not a single
# row in the tree still reached `UNBUILT(at, "\%c", c)` -- the only text S70
# deletes. The row went on scoring for two milestones and certified nothing;
# a full 180-row matrix eventually read UNDETECTED. The "expired claim"
# doctrine watches only UNDETECTED->DETECTED, so the DETECTED->certifies-
# nothing direction had no checker at all. S155 is the same shape through a
# different door: a witness FILE whose relevant population went to zero.
#
# Env:
#   CC              C compiler for the sabotaged trees' own `make all`
#                   (default: gcc)
#   MECH_SCRATCH    scratch root for tree copies (default: a mktemp dir under
#                   $TMPDIR, or /tmp)
#   MECH_ARM_WALL   seconds one suite arm may run (default 14400, [K292])
#   MECH_CLEAN_WAIT seconds a row waits for another row's clean run of its arm
#                   (default MECH_ARM_WALL + 600)
#   KEEP=1          do not delete scratch trees on exit (prints their paths)
#   JOBS            parallel make jobs per tree build (default: tests/lib/
#                   procs_default.sh's count — [CORPUS-PCAP], the box's own
#                   performance-core count on darwin, nproc elsewhere —
#                   divided by PROCS when PROCS > 1 so concurrent tree builds
#                   do not oversubscribe the box)
#   PROCS           run N SABOTAGES concurrently (default 1 — serial,
#                   unchanged). Each run_one already works in its own
#                   $MECH_SCRATCH/$SAB_ID tree; in parallel mode each writes
#                   its matrix row to its own file and the rows are merged in
#                   sabotages/ listing order, so the matrix stays diffable.
#                   [TT-MECHPAR] rows are scheduled as a slot pool: the next row
#                   starts when ANY running row exits.
#                   In BOTH modes the row count is now guarded against the
#                   number of sabotage definitions requested: a run that
#                   produces no row (e.g. a definition failing validation) is
#                   a loud FATAL, not a silently smaller denominator.
#                   [TT-8 FIX] PROCS ALSO DERIVES INNER_PROCS, a per-row
#                   shard-width budget for the two suite arms (`reject`,
#                   `harness`) that read PROCS from their OWN environment to
#                   pick their internal worker count (tests/reject/
#                   run_reject_tests.sh's REJECT_SHARD dispatch,
#                   tests/harness/run.sh's per-file dispatch). Computed the
#                   same way JOBS already is (nproc/PROCS, min 1) and passed
#                   EXPLICITLY on each inner invocation's command line —
#                   never left to the environment. Before this fix, PROCS
#                   (an env var, once set by the caller, keeps bash's export
#                   attribute through this script's own `PROCS="${PROCS:-1}"`
#                   reassignment) reached those two scripts UNDIVIDED: at
#                   `PROCS=4` (this repo's `make mech` default, Makefile's
#                   `PROCS=${PROCS:-$(nproc)}`), up to 4 concurrently-running
#                   ROWS each additionally sharded 4-way internally the
#                   moment they hit `reject` or `harness` — up to 16-way
#                   fan-out on top of the row-level concurrency the box was
#                   actually sized for. Measured directly (ps-sampled during
#                   a single-row `PROCS=4` run of S15: `run_reject_tests.sh`
#                   spawned 4 `REJECT_SHARD_TOTAL=4` workers from a run
#                   requesting exactly ONE sabotage — the leak does not need
#                   PROCS>1 at the ROW scheduler to fire, since a lone row
#                   still inherits the unwidened PROCS from its own
#                   environment). docs/dev/chain_profile.md "(b) mech
#                   per-row scoping" named this risk from reading the
#                   dispatch code; this is the confirming measurement and
#                   fix. At outer PROCS=1 (a lone row, whether from the
#                   default or an explicit `PROCS=1`) INNER_PROCS is
#                   `ncpu/1 = ncpu`, same precedent as JOBS already sets for
#                   the build step at PROCS=1 — the one running row is
#                   entitled to the whole box for its own internal work.
#                   That is a REAL change from pre-fix PROCS=1 (which left
#                   the inner suites serial, since nothing was in the
#                   environment to leak): validated to produce the SAME
#                   fail/pass figures per row as the old serial path, which
#                   is reject's/harness's own established contract for their
#                   PROCS mechanisms ("Summary line format is identical in
#                   both modes") — see docs/testing.md and tests/mech/
#                   tt8_mech.md for the measurement.
#
# SUITE VOCABULARY (the words that may appear in a sabotage's SAB_SUITES):
#   codegen  trie  reject  harness   — the original four
#   registry  pc3  cli                — added 2026-08-12 (MOD-0.8c slice 1)
#   vmidentity  vm                     — added 2026-08-15 ([M4.5b])
#   endvaridentity  assertions         — added 2026-08-19 ([M6.2] wave A)
#   wordctxidentity                    — added 2026-08-19 ([M6.2] wave B)
#   mlinediff                          — added 2026-08-19 ([M6.2] wave C;
#                     its `mlinectxidentity` sibling retired at [DD-11.5] P2c)
#   gstartidentity  gstartdiff        — added 2026-08-19 ([M6.2] wave D)
#   kresetdiff                         — added 2026-08-19 ([M6.2] wave E)
#   irlisting                          — added 2026-08-15 ([M4.5c])
#   gentimeout                         — added 2026-08-15 ([M4.5c fix], D45)
#   possdiff                           — added 2026-08-16 ([ENG-BREP])
#   possessify                         — added 2026-12-22 (r299 F5: the exact marks, stamps and self-checks; possdiff sees answers only)
#   refempty                           — added 2026-12-27 (K265: run_refempty.sh, against libpcre2; possdiff's patterns hold no such reference)
#   rungdiff                           — added 2026-08-16 ([ENG-BREP] rung-select)
#   counterkdiff                       — added 2026-08-17 ([ENG-BREP] counter-K)
#   counterk                           — added 2026-12-22 (K214: the counter rung's own checks)
#   mrldiff  mrl                       — added 2026-08-17 ([M4.6d] MRL pruning)
#   prefilter                          — added 2026-08-17 ([M4.6f] D46 prefilter close-out)
#   altdiff  altcls                    — added 2026-08-17 ([OPT-ALTCLS] alternation->class normalization)
#   atomicdiff  atomicidentity         — added 2026-08-22 ([M6.4.2] module atomic-groups)
#   brefdiff  dupnamesdiff  brefidentity — added 2026-08-22 ([M6.5.2] module backrefs)
#   recursion — added 2026-08-24 ([DD-14] wave B+C); like `lookaround` below
#     it is wired at the wave that builds it rather than at the module's
#     close, because two of that wave's rows are unscoreable without it: S158
#     lives on the `--no-captures` axis, for which NO `.rxt` directive exists
#     anywhere in this tree, and S154's halved trail charge changes no answer
#     until a capacity is crossed, which a fixed-length corpus cell cannot
#     reach on purpose.
#   anchdiff  anchoredmatch          — added 2026-08-29 ([ENG-ABS]); `anchdiff`
#     runs tests/anchored/run_anchored_diff.sh and `anchoredmatch`
#     tests/codegen/run_anchored_match.sh. Wired as their OWN arms for
#     `offsetskip`'s reason, and with a sharper version of it: MEASURED at the
#     row (S189), an anchored-form defect that changes ANSWERS leaves the
#     corpus green AND the structural check green, because the corpus drives
#     `<prefix>_search` and the structural check reads the artifact's shape.
#     `anchdiff` is the only instrument in the tree that can be red for it, so
#     folding it into `harness` or `codegen` would report it as a sabotage of
#     something else — or, worse, as no sabotage at all.
#   matchhere                       — added 2026-12-23 (K243);
#     tests/anchored/run_match_here.sh's generated splits, `anchdiff`'s
#     sibling for the match-here forms that one does not read.
#   sizeterm  resource              — added 2026-08-29 ([ART-SIZE] STEP 2);
#     `sizeterm` runs tests/codegen/run_size_term.sh and `resource`
#     tests/resource/run_resource_tests.sh. Registered BEFORE the three rows
#     that need them (S191-S193), per the R31 C11 lesson below. `sizeterm` is
#     the sharpest instance in this file of the reason these arms are separate:
#     the size term chooses `K`, the counter rung's chunking factor, and an
#     artifact built at the WRONG K answers every subject in the repository
#     correctly — so a selection defect is invisible to every oracle,
#     differential and identity gate here, and only a SIZE assertion can be red
#     for it. Rows on this arm are EXPECTED to score `corpus:0fail`.
#     `resource` is the only arm that asserts an emitted-size cap's TRUE side
#     (§1b: an over-cap shape refused, then re-accepted when the raise-only
#     override is raised past it) — a refusal is a contract, and nothing else
#     in the tree states this one.
#   framebuffer  stackdepth        — added 2026-08-25 ([DD-14.FB], D71 item 2);
#     registered BEFORE the six rows that need them, per the R31 C11 lesson two
#     paragraphs down. `framebuffer` runs tests/recursion/run_frame_buffer.sh
#     (the NULL-equivalence spread and the mmap'd reservation) and `stackdepth`
#     runs tests/thread/run_stackdepth_tests.sh (the 128 KB thread). Neither is
#     foldable into `harness`, and the reason is the one `vmidentity` gives for
#     itself: what they guard — that a CALLER-SUPPLIED capacity is the one the
#     matcher uses, and that the working storage is off the entry's stack frame
#     — is orthogonal to every answer-checking cell in the corpus, and a
#     sabotage of one must not be reported as coverage by the other. Note that
#     `stackdepth`'s script prints a KNOWN: line on a green run (K33, pinned by
#     D73) and the scrape below reads only its `checks passed:`/`checks failed:`
#     totals, which exclude it — so a pinned row can never be mistaken for
#     detection.
#     **`framebuffer` IS RUN WITH `REQUIRE_ASAN=1`** ([srMech 2026-08-25],
#     Frank's ruling on S155). Its SS2 is the only instrument in this tree that
#     reads an out-of-bounds WRITE rather than an ANSWER, and S155 is a row
#     that changes a write and no answer at all. On a box where the overrun
#     lands in slack the allocator owns, SS2's two `one-short` arms read
#     1/-3/-3 and PASS -- and S155 would score `UNDETECTED`, which is a claim
#     about the CODE and a false one. The flag makes the script exit 3 on a
#     failed preflight, this
#     arm records `framebuf:UNMEASURED-no-asan`, and the verdict block turns
#     that into an ANOMALY. This is SKIP-IS-NOT-A-PASS applied to an
#     INSTRUMENT instead of an ORACLE -- the same rule `pc3` has had since
#     MOD-0.8c: a net that was not in the water caught nothing for a reason
#     that is not about the fish. MEASURED, because the first version of this
#     paragraph asserted the opposite and was wrong: on THIS box a sabotaged
#     S155 build fails SS2 with OR without the sanitizer (the overrun corrupts
#     the heap and glibc aborts, exit 134). Detection-by-abort is a property of
#     the ALLOCATOR, not of the test, so the flag stays as the guard for a box
#     where the write lands in slack and nothing notices.
#   compilestack — added 2026-10-22 ([DD-10]); runs
#     tests/thread/run_compile_stack.sh against the sabotaged tree's own
#     build/libpcrec.a: pcrec_compile at the nesting cap and on long chains on
#     a thread of docs/spec/limits.md §3.10's budget. Its own arm for
#     `stackdepth`'s reason one level up: a walk that recurses per element, or
#     a frame that grew, answers every corpus cell correctly on the main
#     thread's 8 MB, so no answer-checking arm can see it.
#   utfcheck — added 2026-09-30 ([UTF-VALID], D133); runs
#     tests/utfcheck/run_utfcheck.sh. Registered with the arm and before
#     S409-S413, which name it.
#   partlayout — added 2026-10-18 ([ENTRY-TABLE] E1); runs
#     tests/partlayout/run_partlayout_tests.sh. Registered with the arm and
#     before S1111-S1118, which name it.
#   prodemit — added 2026-12-04 ([CHECKERS] U2e-2 (a), lane u2e2b2); runs
#     tests/lookaround/run_product_emit.sh on the tree's build/pcrec-harness
#     (each emitter commit's own .rxt file under the product levers, its
#     REACH, its `_match` cells, its per-role REACH and its K176 DEADSTART
#     cells, and its DEADCOST rows). Registered with the arm and before
#     S4030-S4032, S4063-S4065 and S4080-S4081, which name it. Its own arm: no corpus compile sets the
#     levers, so an emitter defect behind them leaves every other arm green.
#   declinepins — added 2026-12-08 ([CHECKERS] U3 step 3, lane u3s3); runs
#     tests/lookaround/run_decline_pins.py (the size policy's pins x arms and
#     its plant witnesses, the tree's build/pcrec-harness against its
#     build/pcrec). Registered with the arm and before the step's rows, which
#     name it. Its own arm: the policy is lever-only, so every other arm is
#     green on its plants.
#   lookaround — added 2026-08-23 ([M6.6.2] wave B+C, R33 C2-7); the design put
#     it at wave F, and two of wave B+C's own rows (S131's atomicity flag and
#     S122's cut) cannot be scored without its DISAGREEMENT assertion
#   laexpand   — added 2026-08-24 ([M6.6.2] wave E2, R33 C2-7 / design §11);
#     the SUBSTITUTION DRIVER. It is a different KIND of net from `lookaround`
#     above and the difference decides which rows it can score: `lookaround`
#     runs the module's OWN corpus, ~175 hand-shaped blocks; `laexpand` runs
#     8,260 libpcre2-verified cells belonging to a module that already ships,
#     re-expressed as lookarounds — DEPTH on one body shape (a class or a
#     literal) where the other is BREADTH. It is also the SECOND arm here that
#     can decline for want of an oracle, which is why the verdict block below
#     no longer names `pc3` as the only one
#   limits — added 2026-08-30 (D90/[LIM-1]); runs tests/registry/
#     limits_check.sh, its OWN arm rather than `registry` for that script's
#     own stated reason: `registry` deliberately skips any wrapper whose
#     coverage guard fires on a changed PASS COUNT, and limits_check.sh's
#     row-count-by-manifest check IS such a guard. Registered before S208/
#     S209, its two consumers.
#   encoding — added 2026-09-06 ([ENCCHK-DD12A]); runs tests/codegen/
#     run_encoding_checks.sh, [M5.0] stage 2's structural + differential
#     acceptance for the encoding backend. Registered because it never
#     existed at all: S229's own header names this script's advance-
#     agreement section as ITS detector and records, in the same breath,
#     "that suite is not wired into this matrix's dispatch today". S229 and
#     S-U8 (whose header carries the identical unfulfilled claim about the
#     clamp-stride probe) both gain it in the same change.
#     **[chkgaps, 2026-09-25] SCORED AGAINST A CLEAN-TREE BASELINE, NOT
#     AN ABSOLUTE COUNT** (docs/dev/lanes/enctriage_report.md finding 4):
#     the script is opt-in and rides no `TEST_SECTIONS` entry, so it went
#     standing-red on main for two weeks (D118, 2026-09-21, until
#     enctriage's fix) with nothing to notice, and every row naming
#     `encoding` scored DETECTED regardless of its own plant for that
#     whole window. Every arm is now held to the clean tree (K225,
#     `clean_verdict`), this one by no rule of its own (r314 F9).
#   pc4 — added 2026-09-09 (mechreach triage of S-U11). Builds
#     tests/registry/pc4_check.c ALONE (no pattern-space sweep, no gcc
#     fan-out — the full run_pc4.sh differential is deliberately still
#     NOT an arm here) and runs it against /dev/null, which is enough to
#     exercise `check_1n_fold()` in full: that function runs
#     UNCONDITIONALLY before pc4_check.c ever opens its patterns.tsv
#     argument. The exact-population assertions past that point (273
#     patterns etc.) fire on this synthetic empty input regardless of any
#     sabotage, so the fail count this arm reports is scoped to
#     `FAIL: pc4: 1:n fold` lines only, never a bare total. S-U11 is the
#     row this word exists for: its detector had no suite to run in at
#     all before this (the `registry` arm builds registry_check.c, never
#     pc4_check.c) and scored a real UNDETECTED once its [MECH-REACH]
#     probe was separately fixed.
#   recidentity — added 2026-09-25 (varland lane, the [VAR] M6 seam-rename
#     named-exception bucket). Runs
#     tests/codegen/run_recursion_identity.sh, the ONE identity gate in the
#     tree with NO arm here before this — its two from-source reference
#     builds (a pinned pre-module commit AND the current abi's file pin) made
#     it the most expensive row this vocabulary can name, which is why no
#     prior row asked for it. Its own arm for `atomicidentity`'s reason: what
#     it guards (comparison (A)'s program-region claim, and specifically
#     whether the fourth named exception's MECHANICAL REWRITE admits only
#     the difference it was built to explain) is orthogonal to every other
#     identity gate. S273 is the row: a defect in `vm_bref`'s emission that
#     is NOT the ruled rename still changes an ANSWER, so `brefdiff`/
#     `harness` catch it too — this arm's job is narrower and sharper than
#     either: proving the new bucket's admission rule did NOT absorb it.
#   clsfold — added 2026-09-25 ([chkgaps] check-design closure); runs
#     tests/codegen/run_cls_fold_agreement.sh, the VM class-fold shape
#     (emit_vm.c's vm_cls_shape/vm_cls_test) tied to src/core/fold.c's real
#     table. Its own arm because `codegen` and `harness`/S228's own
#     detector (tests/base/cls_fold.rxt) both reach only the RECOGNIZER's
#     conjuncts, never the emitted compare's own numeric constant, which is
#     the population this arm exists for. Registered before S275, its
#     first consumer (renumbered from S273 to avoid colliding with the
#     k64fix/varland lanes' own S273/S274).
#   ctxnode — added 2026-09-29 ([UCP] U2); runs tests/ucp/run_ctxnode_tests.sh:
#     the context-node corpus (tests/ucp/ctxnode.rxt + tests/utf8/
#     axis13_ctx_illformed.rxt) DEFAULT and under `--harness=no-ctx-node`, and the
#     route manifest. Its own arm because its §2 is the only net that can see
#     a T3 denial falling through to an unsound lowering (S342, the GEN-4
#     shape): on the default path the denied row never fires, so `harness`
#     is green on it by construction. Registered before S337-S343.
#   charstep — added 2026-11-10 ([UCP] U3, review r4 ucpu3 checks-9, lane
#     ucpu3fix); runs tests/ucp/run_charstep_tests.sh: the character-stepped
#     DFA's corpus (island.rxt with its edge blocks and retry cells, the
#     ill-formed file), its route pin and its libpcre2 re-check. Its own arm
#     because no other arm both runs those files and is cheap. Registered
#     before S3030-S3033.
#   clskit — added 2026-09-29 ([CLS-TREE] S1, lane clss1); runs
#     tests/clskit/run_clskit_tests.sh, the class-matcher kit's differential
#     (emitted C against a reference on every code point), population census
#     and cross-check against studies/cls_tree_study/. Its own arm because
#     NOTHING ELSE IN THE TREE CALLS src/gen/clskit.c at S1: every other arm
#     scores a kit sabotage `0fail` by construction, so a row on this word is
#     detected here or nowhere. Registered before S360-S363, its consumers.
#   clspack — added 2026-09-30 ([OPT-CLSPACK], lane clspack); runs
#     tests/codegen/run_clspack.sh: the shared atom table's row read off the
#     artifact (the atom count stamp against a count computed from the
#     -fno-cls-pack artifact's own bitmaps), both thresholds, the deny, every
#     --tune position, and a 343,040-cell answer differential against
#     -fno-cls-pack. Its own arm because the row is ANSWER-IDENTITY-
#     preserving: a threshold or deny plant moves no answer, so `harness` is
#     green on it by construction. Registered before S400-S406.
#   wclass — added 2026-09-29 ([CLS-TREE] S3, lane s3build); runs
#     tests/codegen/run_wclass_census.sh: the AKind switch census (every
#     switch handles A_WCLASS, none shares an arm with A_CLASS, none has a
#     default:) and four reader witnesses read off emitted artifacts. Its own
#     arm because S3 is BYTE-IDENTICAL by design: a wrong A_WCLASS arm moves
#     an artifact and no answer (the island, the cursor rung, the literal
#     run), so `harness` is green on it by construction, and the one wrong
#     arm that IS loud (a reader rendering the set) is loud only through the
#     kind guard this arm's W4 witness reaches. Registered before S365-S366.
#   island — added 2026-11-06 ([RUN-POS-SET], review r5 altcode EMIT-1/3,
#     lane altfix); runs tests/island/run_island_tests.sh: the island's
#     structural checks, read off emitted artifacts (stamps, declines, the
#     size row, the cap guard, and section 12's fold witnesses). Its own arm
#     because an island that is or is not built moves no answer, so
#     `harness` is green on it by construction. Registered before S1990-S1991.
#   prefixinv — added 2026-09-30 (K79, lane k7980); runs
#     tests/codegen/run_prefix_invariance.sh: the same pattern at prefixes of
#     1, 2, 3, 23 and 60 characters must give the same artifact up to the
#     prefix's spelling. Its own arm because a prefix-dependent SELECTION
#     moves no answer, so `harness` is green on it by construction.
#     Registered before S437.
#   fixedcaps — added 2026-12-25 ([ENG-TDFA] U4c, lane capu4c); runs
#     tests/captures/run_fixed_captures.sh: every group a DFA artifact reports,
#     on every entry, against libpcre2 (and the definition of `&`). Its own arm
#     because the harness runs these patterns on the default engine, the VM.
#     Registered before S5436.
#   vmfree — added 2026-12-26 ([ENG-TDFA] U4d-iii, lane capu4d3); runs
#     tests/captures/run_split.sh: the VM-free search, read beside the denied
#     artifact over the corpus, held to a model of which patterns take it,
#     asked against libpcre2, and its witnesses in a check build of the
#     sabotaged tree. Its own arm because a pattern that wrongly keeps the VM's
#     search answers right everywhere else. Registered before S5600.
#   spanstore — added 2026-12-27 ([ENG-TDFA], D241, lane caprepb); runs
#     tests/captures/run_span_store.sh: the end of a span is stored as
#     unsigned, read in the emitted text, in -Wconversion and in gcc's machine
#     code. Its own arm because a joined store is only slow: no answer shows it.
#     Registered before S5790.
#   finish — added 2026-12-29 ([ENG-TDFA], lane tagt1); runs
#     tests/captures/run_finish.sh on its NAMED patterns, the declined ones, the
#     comma fields and the 28 large ones alone (POPS): the finish of moving groups, walked from its
#     listing against libpcre2; no artifact is asked (`moving` does that);
#     its named patterns alone, so that no row rests on a random one. The rows'
#     REACH lines prove that the named pattern has a finish, no more: that the
#     changed line runs is what the red answer shows.
#     Registered before S5850.
#   moving — added 2026-12-29 ([ENG-TDFA] step T2, lane tagt2); runs
#     tests/captures/run_finish.sh's second reader alone (ARTIFACTS), on the named
#     and the declined patterns, and its own judge and starts inside a character
#     (`guard`): the compiled artifact of a pattern whose groups
#     move, asked through every entry against libpcre2 and the forced VM.
#     Registered before S5904.
#   nomatchcaps — added 2026-09-30 (K78, lane k78); runs
#     tests/codegen/run_nomatch_caps.sh: every entry that takes a caps array,
#     on a sentinel-filled array, must leave it untouched on every
#     non-success return and write all NCAPS pairs on a success, over
#     dead-group DFA witnesses and a corpus slice on both routes. Its own arm
#     because a caps write on a no-match moves no RETURN value, and the
#     harness's driver never reads caps after a 0. Registered before S439.
#   vmrerun — added 2026-12-31 (K289, lane vmtwin); runs
#     tests/harness/vm_rerun_check.sh from the SABOTAGED tree: the harness's
#     second run of a DFA block on the VM (RXTVM=1) happens and can fail, and
#     this script's own `harness` arm asks for it. Its
#     own arm because `harness` reads answers, and a re-run that is skipped
#     moves none. Rows: S6060-S6067, S6086-S6089. Verdict: its `checks passed:`/`failed:`.
#   dfastamps — added 2026-10-10 ([OPT-REVEND] L2, lane revbuild); runs
#     tests/codegen/run_dfa_stamps.sh: every DFA-scan stamp held to the
#     emitted text it names (the scan, the prefilter, since L2.1 the start
#     recovery). Its own arm because a stamp that names a selection the
#     artifact does not run moves no answer. Registered before S758.
#   revend — added 2026-10-10 ([OPT-REVEND] L2, lane revbuild); runs
#     tests/codegen/run_rev_end.sh: the `rev-end` walk's witnesses per tie
#     arm and decline, and the corpus under `-fno-rev-end` (a declining
#     artifact byte-identical, a walking one carrying its walk iff stamped).
#     Its own arm because the row is answer-identical by construction.
#     Registered before S758.
#   endmark — added 2026-10-12 (D164 B3, lane b3build); runs
#     tests/endmark/run_b3_checks.sh: the `rev-end` walk's form table — the
#     answers under three arms, the named witnesses, the probe census (an
#     independent construction), the gates and the declines under reference
#     builds. Its own arm because every form is answer-identical by
#     construction. Registered before S881.
#   revtwin — added 2026-10-10 ([OPT-REVEND] L2, lane revbuild); runs
#     tests/revend/run_window_twin.sh: the inlined walk's window against the
#     composite's, the answers against `-fno-rev-end` and libpcre2, and E-VR
#     0 on exact hybrids. SKIPPED (not scored) without libpcre2. Registered
#     before S758.
#   casespell — added 2026-10-24 ([FLAG-SPELL], lane flagfix); runs
#     tests/codegen/run_case_spelling_identity.sh: spellings of one caseless
#     pattern (letter case, and since [FLAG-SPELL] the bare `(?i)abc` against
#     the scoped `(?i:ABC)`) emit the same matcher. Its own arm because every
#     spelling is answer-identical by construction, so no answer-keyed arm
#     can see a spelling reach the emitted code. Registered before S1560.
#   startlanding — added 2026-10-10 ([START-LANDING] SL2, lane slbuild); runs
#     tests/codegen/run_start_landing.sh: the two RECOVER rows' witnesses, the
#     corpus sweep with floors, the stamp against the text, the answers
#     against the triple-deny build, and the hostile-utf8 10 s cell. Its own
#     arm because both rows are answer-identical by construction. Registered
#     before S782.
#   findall — added 2026-10-21 ([FINDALL-NEXT] I1, lane i1build); runs
#     tests/findall/run_findall_tests.sh: <prefix>_next against libpcre2's
#     global iteration over tests/findall/cells.tsv on three engine arms, the
#     iterator's state-machine arms, the <PREFIX>_ITER_RETRY stamp against the
#     text, and the ASan cells. Registered before S1297.
#   subst — added 2026-10-22 ([M4-SUBST] phase B, lane substb2); runs
#     tests/subst/run_subst_tests.sh: the subst artifact's cells against
#     pcre2_substitute and their generic arms, the template refusals and the
#     header contract. SKIPS its oracle arms (not the section) without
#     libpcre2. Registered before S1346.
#   trailcompact — added 2026-10-29 ([K134], lane trailgc2); runs
#     tests/vm/run_trail_compact.sh: the VM trail checkpoints' cycle and
#     margin check on the emitted C, the witnesses' answers at every trail
#     capacity against a large-buffer run, the floor that only a compaction
#     answers below, every witness's single fast-tier escalation, the
#     bounded-work run (lane trailgc3) and the corpus-wide cycle check. Its own arm
#     because a compaction that stops reaching a loop moves no corpus answer
#     at the stamped capacities the corpus uses. Registered before S1790.
#   ceiling — added 2026-12-24 (K236, lane ceiling); runs
#     tests/vm/run_subject_ceiling.sh: generated patterns at every subject
#     length up to the stamped ceiling. Its own arm because a stamp that
#     promises too much moves no answer, so no other suite runs an artifact at
#     the length it promises. Registered before S5366.
#   stmtwriter — added 2026-10-30 ([VMREC] (a), lane vmrec); runs
#     tests/codegen/run_stmt_writer.sh: the static scan that the VM body
#     buffer has one writer (src/gen/vm_stmt.c). Its own arm because the
#     body's run-time tiling check only fires on a compile that reaches the
#     foreign write, and a write on an unreached path (the comment tier, a
#     rare rung) moves no answer. Registered before S1840.
#   skippins — added 2026-11-21 (review r72 CHECKS-1, lane bsu1fix); runs
#     tests/codegen/run_skip_pins.sh: the E-find search rows' `skip` column
#     held to the artifact (the proved position is not re-tested). Its own arm
#     because a re-tested position moves no answer and no G2 pin. Registered
#     before S3500.
#   twins — added 2026-10-21 ([FINDALL-NEXT] I1, lane i1build); runs
#     tests/codegen/run_residual_twins.sh: every residual call reaches its
#     static twin in a -fPIC object (no PLT relocation). Registered before
#     S1297.
#   memfnmanifest — added 2026-10-05 ([MEMFN] R4a, lane memfnmanifest); runs
#     tests/memfn/run_site_manifest.sh, C17: the checked site manifest
#     (integration.md §R4.3.4) against what src/gen/ and src/enc/ spell. Its
#     own arm because a search form spelled outside the manifest, or a stale
#     manifest row, moves no answer and no artifact byte, so every other arm
#     is green on it by construction. Static: reads the sabotaged tree's src/
#     and tests/memfn/, runs no binary. Registered before S510-S512.
#   memfnstamps — added 2026-10-05 ([MEMFN] R4a′, lane memfnstamp); runs
#     tests/memfn/run_libc_census.sh --quick, C11: <PREFIX>_MEMFN_FORMS and
#     _MEMFN_LIBC on every artifact, LIBC equal to the compiled object's
#     `nm -u` libc names. Its own arm because a wrong LIBC value moves no
#     answer, and every identity gate compares against a tree that carries
#     the same wrong value. Registered before S513-S517.
#   simdguarded — added 2026-10-09 ([MEMFN] RQ-3, lane rq3); runs
#     tests/memfn/run_simd_guarded.sh --every 40: it builds the sabotaged
#     tree's own WITNESS compiler (-DPCREC_SIMD_WITNESS, a synthetic guarded
#     block through the sink) and holds its artifacts to the sabotaged
#     tree's plain build's, blocks and stamp aside, plus the stamp's bound.
#     Its own arm because the plain build has no guarded byte, so a length
#     reader that forgets the subtraction moves no artifact, no answer and
#     no identity gate. Registered before S699-S703.
#   simdfloor — added 2026-10-09 ([MEMFN] R-13, lane r13); runs
#     tests/memfn/run_simd_floor.sh (the whole corpus: its floors are full-population) with the sabotaged tree's own
#     pcrec: C18's legs, the scaffolding lint and C9 at every target with a
#     level (re-aimed for the target seam, lane u3floor). Its own arm because
#     SIMD text sits only under -fmemfn-simd=TARGET: every answer arm runs at
#     the default (no SIMD text).
#     Registered before S716-S730.
#   g2simd — added 2026-10-09 ([MEMFN] R-13, lane r13); runs
#     memfn/tests/run_g2_simd.py --quick against the sabotaged tree's
#     build/libpcrec.a: G2's SIMD family (the batch-1 site space against G2's
#     own byte loop at every level, guard pages, the class table, the bounds,
#     the plants). Its own arm because make test-memfn-g2's quick tier is a
#     much longer run than these rows need. Registered before S716-S730.
#   rank — added 2026-10-09 ([MEMFN] RQ-2, lane rq2); runs
#     tests/memfn/run_rank.sh: it builds the sabotaged tree's own PROBE
#     compiler (-DPCREC_RANK_PROBE, every PRE/OFS predicate's mf_pred.rank_*
#     on stderr) and holds each ranking to a brute force over the whole
#     corpus (seconds). Its own arm because nothing reads the ranking yet,
#     so a wrong ranking moves no artifact, no answer and no identity gate.
#   memfnarms — added 2026-10-08 ([MEMFN] M4, lane m4); runs
#     tests/memfn/run_arm_pins.sh, C5: every kit arm's fixture renderings
#     against their pins, the row-contract gate cases (check 6) and the
#     reads-below FIND's behaviour (check 9: its fixtures' text run on fixed
#     subjects). Its own arm because a kit row the corpus reaches through
#     another row, or not at all, moves no pcrec answer and no artifact byte
#     (S617-S619: the `+ k` store, the read-bounded range, LOOP_EXIT).
#     Links the sabotaged tree's build/libpcrec.a. Registered before S617.
#   memfnfinder — added 2026-10-16 ([MEMFN] R17-b' B1, lane fdb1); runs
#     tests/memfn/run_finder.sh: the kit's FINDER TABLE and its B1 entries
#     (the table's self-check, form hashes, the method cards and sets, the
#     set's channel and the shadow's decisions under no set, the full
#     synthetic set and each read key removed in turn, the define-time query
#     family, the pay rule's arithmetic grid; seconds). Its own arm because
#     no finder row is routed before B2: a broken row, query, lookup or pay
#     rule moves no artifact byte and no answer. Links the sabotaged tree's
#     build/libpcrec.a and compiles its memfn/src with -DMF_TRACE.
#     Registered before S917, S919, S1018, S1020 and S1025. S1089 (R-23)
#     joined it: the finder check's call-mode family; S919 is retired UNREACHED.
#     R17-b' B4' (lane b4p, 2026-10-21): S916 retired with R0 (it was a design-
#     table id, never registered as a file; its id is reserved), S917 is
#     UNREACHED (LOCKDOWN withdrew R0, R5 and R7, the only rows reading a set
#     key), S1020 is re-anchored to R7w.
#     S1092 (R-24) joined it too: the finder check's provenance family L (retired at span_pick 1g).
#     D172 S3 (lane s3, 2026-10-22): S922 retired with the preview hold it
#     planted (no row is held for a step since RPT retired; no successor: the
#     LOCKDOWN has no held row), S1251-S1254 with mf_preview and S1255-S1256
#     with RPT and kit_report_exact (window_site.md §4; their successors are
#     the window family's REPORT controls in memfn/tests/run_g2_win.sh and its
#     plants S1422/S1423). tests/memfn/run_proof.sh's two unnumbered plants
#     ZK6 and ZK7 (never matrix rows) retired with them, for the same reason.
#     S1079/S1105 (re-aimed at fd_row_decides at B4', when the `routed` bit
#     they planted was deleted) are re-anchored from fd_row_decides to
#     fd_route/fd_pres.
#     span_pick 1f (lane sp1f, 2026-11-03): S1025 retired with the §2.5 pay
#     rule it planted in (`fd_pay`, deleted with R1 and R2, the only rows that
#     paid, and `mf_finder_pay`/`--pay-grid`, its detector's entry: nothing is
#     left to plant or to detect; no successor, the rule is gone).
#     span_pick 1g (lane sp1g, 2026-11-03): S1092 retired with the provenance
#     stanza mapping it planted in (`pcrec_memfn_prov_stanza`, deleted with
#     mf_prov when provenance left the seam; finder_check L's parts (1)-(3),
#     its detector, retired with it). L's re-aimed part (4) (no kit row reads
#     `mf_akind.digest`) was planted by hand in the lane (sp1g_report.md).
#     span_pick 1g fix (lane sp1gfix, 2026-11-03): S1856, S1092's successor,
#     plants that class in `kit_byte_rate` (finder_check L, rewritten with
#     the rate-reading sites, a reach control and a static no-`digest` scan).
#   g2gate — added 2026-10-11 ([MEMFN] R-15, lane r15b); runs
#     memfn/tests/run_g2_gate.sh: G2's gate family ALONE (`g2_gen
#     --gate-only 1`: the §15.5 composite and R-15's landmark sites and their
#     near-misses) against G2's own reference, plain and ASan+UBSan, the
#     landmark census, the row's reach by trace and a W2 control (~30 s).
#     Its own arm because the R-15 row has no pcrec site until
#     [REQ-HANDOFF-L1] lands and make test-memfn-g2's quick tier is a much
#     longer run than these rows need. Registered before S800-S804.
#   g2pres — added 2026-11-10 ([MEMFN] R-38 K38-2a, lane k382a); runs
#     memfn/tests/run_g2_pres.sh with G2P_NOASAN=1: G2's presence family
#     (generated pre-check sites on the P0/P2/P3/P9 routes, every target of
#     the U2 list, default and run-tie-left passes), C2's text classifier,
#     the lever witnesses, layouts U and L, the oracle records (taken at
#     the caller boundary) and the oracle step (tests/memfn/
#     occurrence_oracle.py; the file absent is a FAIL, review 2026-11-10 r2
#     k382a ORC-2). Its own arm because the presence family has no pcrec
#     observable before K38-2 (the lever's tie compiles are refused until
#     then). Registered before S3007-S3009; S3010-S3012 (lane k382afix) ride
#     it too.
#   g2pres-asan — added 2026-11-12 ([MEMFN] R-38 K38-3, lane k383); runs
#     memfn/tests/run_g2_pres.sh WITH its ASan+UBSan build (G2P_NOASAN
#     unset): layout A, the subject at offset 1..W-1 from a W-aligned heap
#     block, is W-K4b's detector (an aligned-down load never leaves its
#     page, so layout L's guard cannot see it). Its own arm because the
#     whole family under ASan costs ~1.8x g2pres (measured by lane k383:
#     the --plant ASan path 80 s vs 44 s per plant on the dev box). Rows:
#     S3100, S3101.
#   g2v — added 2026-11-22 ([MEMFN] R-47 U4, lane bsu4g); runs
#     memfn/tests/run_g2_win.sh --v: section V alone, G2-V's unit (every
#     vector-span rendering of a generated set x k space, windows flush
#     against a PROT_NONE page at each end, against python re) and whole
#     (pcrec's artifacts at both layers and widths 32/4095, find-all over the
#     cards' regimes and the near-miss staircases, subjects flush against a
#     PROT_NONE page at each end). ~30 s; its own arm because the window
#     family's full run costs ~220 s and reads none of the vector span's
#     text. Links the sabotaged tree's build/libpcrec.a and runs its
#     build/pcrec. Rows: S3525, S3526.
#   g2wv — added 2026-12-30 ([MEMFN] R-64 U3, lane r64u3); runs
#     memfn/tests/run_g2_win.sh --wv: section WV alone, G2-WV (the walk
#     form's level bodies at both layers: a generated stop-set x offset space
#     through pcrec's artifacts at -fno-memfn-simd and at the host family's
#     targets, each artifact's own macro expanded, every (n, c) in three guard
#     layouts, against the walk's contract over python re's reading of the
#     class). ~45 s per target; arm64 runs armv8-a (q16), amd64 x86-64 and
#     x86-64-v3 (w16, w32). Runs the sabotaged tree's own build/pcrec. Rows:
#     S5650, S5651, S5653-S5656, S5659, S5668.
#   g2n — added 2026-12-12 ([MEMFN] R-48 unit N3, lane g2nwire); runs
#     memfn/tests/g2n/run_g2n.sh: G2-N, the D27-blinded vector-span test
#     (R-48's design note 8.2): its own generated pattern space compiled with
#     the family level on and off, answers vs python re on guard-page
#     subjects, the compile surface, a floor on artifacts whose MEMFN_FORMS
#     names a vector span. It SKIPS on a host of another family, which the
#     family-tagged rows never reach. Scored by its trailer: a nonzero rc is
#     a failure. ~4 min; runs the sabotaged tree's own build/pcrec.
#     Rows: S4500-S4503.
#   g2win — added 2026-11-14 (lane mechund); runs memfn/tests/run_g2_win.sh:
#     G2's window family (generated window sites against g2/g2_win_ref.c's
#     decision, the in-run sites under the lever run-tie-left included).
#     Its own arm because since [RUN-POS-SET] stage 3 the derived run part
#     is a direct translation of the reply, so g2pres no longer sees
#     a_mass_choose's in-run filter (S3012); the window family's DECIDE
#     check does. Links the sabotaged tree's build/libpcrec.a.
#   mfclass — added 2026-12-27 (lane r62axfix); runs tests/memfn/run_class_population.sh:
#     the kit's deny rows (options.def, as `--list-axes` lists them) equal the
#     keys of tests/axes/memfn_arm.py's MEMFN_CLASS (no compile, seconds). Its
#     own arm: the plant moves no answer. Row: S5845.
#   memfnrows — added 2026-12-30 (lane r64u3fix, review r424 CHECKS-2 (i)); runs
#     tests/memfn/run_rows.sh, `make test-memfn-rows`'s rows_check.py (the row manifest, the
#     SIMD rows' acceptance lines and the GRANT_OPEN hold with its in-script control; no
#     matcher compile, seconds). Its own arm: the hold moves no answer and no emitted byte.
#     Links the sabotaged tree's build/libpcrec.a. Row: S5983.
#   memfnd27frame — added 2026-11-13 ([MEMFN] span_pick 3.0b, lane d27fix);
#     runs tests/memfn/d27_frame/run.sh at D27_QUICK=1: the D27 spec-first
#     suite of the framed phase-1 ask (mf_wdecide against mf_define's and
#     mf_emit's own output, seeds 1-3 plain and seed 1 traced; ~40 s). Its
#     own arm because a framed reply that disagrees with its define moves no
#     pcrec byte (pcrec reads none of the frame part) and the agreement
#     holds the define's record, not the define's output. Builds the
#     sabotaged tree's build/libpcrec_mftrace.a. Rows: S3120-S3124.
#   memfndeleg — added 2026-10-09 ([MEMFN] M6 follow-up, kit session);
#     runs tests/memfn/run_deleg_sites.sh, C10: every DELEG_SITES row against
#     D91's use ceiling, the vocabulary probe and the planted control. Its own
#     arm because a delegated site's budget row moves no answer and no
#     artifact byte. S683 named this suite from M6 (2026-10-08) before the arm
#     existed and scored UNKNOWN-SUITE (an anomaly) in slot14. Links the
#     sabotaged tree's build/libpcrec.a. Registered before S683's re-run.
#   n2sample — added 2026-10-08 ([MEMFN-ROWCON] N2, lane m7fix); runs
#     tests/memfn/run_n2_sample.sh: the N2 would-decline census
#     (docs/design/memfn/probes/rowcon/n2_census.sh, its own driver and
#     report) on a dozen witness patterns x 3 arms, with an -DMF_TRACE pcrec
#     built from the sabotaged tree. Red iff the census's rc is nonzero (rc 5:
#     a would-decline or a no-row selection). Its own arm because a kit row
#     whose `applies` holds too widely is DECLINED by the contract gate and
#     the walk lands on the row it would have chosen anyway: no answer, no
#     artifact byte and no pin moves (M7's inplace_applies moved 7,726,522
#     census selections at zero movers). The full census is a slot run; this
#     sample is not it. Registered before S668.
#   memfnnomem — added 2026-12-26 (K222, R-59; lane kitbugs); runs
#     tests/memfn/run_nomem.sh: the sabotaged tree's kit built twice (plain and
#     -DMF_TRACE) with each of its heap calls refused in turn; each refusal must
#     answer MF_NOMEM. Its own arm because run_link_checks.sh, the script's
#     caller in `make test`, scores it as one check among thirteen others.
#     Registered before S5700.
#   memfnarch — added 2026-10-06 ([MEMFN] R4c, lane r4cchecks); runs
#     tests/memfn/run_arch_blind.sh, C4: the arch-blindness detector
#     (integration.md §10.4) over the sabotaged tree's src/, cli/, lib/ and
#     tests/ against its counted-at-birth allowlist, with compiler-derived
#     plants. Its own arm because an ISA word in an emitter moves no answer
#     and no artifact byte. Static: needs $CC for the plants, no binary.
#     Registered before S518-S523.
#   memfnforms — added 2026-10-06 ([MEMFN] R4c, lane r4cchecks); runs
#     tests/memfn/run_form_checks.sh, C12/C13/C14: the emitted-form ratchet,
#     the on_cand declaration and the shape bounds compiled against
#     limits.def. Its own arm because a re-spelled search form or a lowered
#     shape bound moves no answer on the corpus. Static plus one syntax-only
#     compile. Registered before S518-S523.
#   memfnreach — added 2026-10-06 ([MEMFN] R4c, lane r4cchecks); runs
#     tests/memfn/run_handoff_reach.sh: the VM hybrid handoff route's reach
#     floor (integration.md §15.5). Its own arm because losing the route
#     moves no ANSWER (the handoff is an optimisation) and the identity
#     gates compare against a tree that lost it too. Compiles with the
#     sabotaged tree's own build/pcrec. Registered before S518-S523.
#   memfntargets — added 2026-11-07 ([XARCH-DEV] unit K0, lane k0, R-36);
#     runs tests/memfn/run_targets.sh (`make test-memfn-targets`): the kit's
#     CPU target table check (memfn/tests/check_targets.sh, against gcc's own
#     -march and the guard column under four preprocessor targets), its
#     entries against the design's rows as literals, and the region and
#     family-guard compile cells (seconds). Its own arm because no pcrec
#     caller reads the table before P1 and no artifact carries its text
#     before U3: a broken row moves no answer and no artifact byte. Links the
#     sabotaged tree's build/libpcrec.a. Registered before S2975-S2981.
#   emitsweep — added 2026-10-06 ([START-TABLE] C0, lane stc0); runs
#     scripts/tests/emit_sweep.py.test (the arms family over its own manifest
#     population, the sabotaged tree's build/pcrec) and
#     scripts/tests/trace_diff.py.test (pure python). Its own arm because both
#     are facts about the sweep TOOLING, which no compiler suite reads: a row
#     here scores `corpus:0fail` by design. Registered before its rows.
#   precommit — runs scripts/tests/pre_commit_gates.test: commits through the
#     sabotaged tree's own pre-commit hook in a throwaway repository (K241).
#     Its own arm because no compiler suite runs a hook. Registered before
#     S5330-S5333.
#   candoracle — added 2026-10-07 ([START-TABLE] C2, lane stc2); runs
#     tests/codegen/run_cand_oracle.sh: builds the sabotaged tree's sources
#     with -DPCREC_CAND_TRACE into the row's work dir (twice until C5, old
#     decision first and -DPCREC_CAND_NEW_FIRST, while old decisions were
#     left to compare against) and compiles every witness line; a witness
#     that no longer reaches its row, an entry slot choosing differently on
#     another route, or a table self-check failure fails it. Its own arm
#     because, at C2, `cand_rows[]` had no reader in a default build: a plant
#     on it moved no artifact byte and no answer. Since C3-C5 the table
#     decides each slot, so a row plant also MOVES the artifact; the arm stays
#     the one that names the row. Registered before S594-S599.
#   fallbacktable — added 2026-10-08 (decfbB0b, [decfb B0] item 11); runs
#     tests/codegen/run_fallback_table.sh from the SABOTAGED tree (its
#     reference compilers are built from the tree's own sources, the
#     compiler under test is the tree's build/pcrec): the observed-stamp leg
#     (every ENGINE_SEL / UNROLL_K_WHY value stamped by a witness, held to
#     match_api.md §6.3's sets) and the VM_PREFILTER_LANG_WHY / _WHY forms.
#     Its own arm because the fallback tables' stamps move no answer and no
#     other suite reads them off a witness per value. Registered before its
#     rows. Verdict: the script's `checks passed:`/`checks failed:` summary.
#   casemap — added 2026-10-22 ([SUBST-CASE], lane substcase); runs
#     tests/oracle/case_map_check.py: the generated case map
#     (src/core/case_tables.inc) against the committed libpcre2 10.46 store
#     for every scalar value. Its own arm because the table is not yet read by
#     the compiler: a plant on it moves no artifact and no corpus answer, and
#     only the oracle comparison can be red for it. Verdict: the script's
#     `checks passed:`/`checks failed:` summary. Registered before S1520.
#   axesmemfn — added 2026-10-16 ([RUNAXES], lane runaxes); runs
#     tests/axes/run_axes.sh with MEMFN_REACH_ONLY=1 AXES=--memfn
#     MEMFN_EVERY=40 from the sabotaged tree (its build/pcrec, python3): the
#     `--memfn=` arm's REACH alone (tests/axes/memfn_arm.py over the cells
#     run_axes.sh composes, a 1-in-40 corpus sample). Its own arm because the
#     arm's answer-identity JOBS cannot see their own plumbing: a cell that
#     lost its `--memfn=` spelling compiles the base build on both sides and
#     agrees on every case. Needs no baseline and no harness run (~15 s).
#     Verdict: the script's `checks passed:`/`checks failed:` trailer.
#     Registered before S1026.
#   ctextascii — added 2026-12-23 (K225, lane armbase); runs
#     tests/codegen/run_ctext_ascii.sh (emitted text is pure ASCII, escaped,
#     and compiles). Its own arm because `codegen` runs run_codegen_tests.sh
#     alone: S1620-S1622 named `codegen` and this script never ran for them.
#     Verdict: the script's `checks passed:`/`checks failed:` summary.
#   axesreg — added 2026-12-04 (lane armfix, r165 R-8); runs
#     tests/registry/axes_registry_check.sh from the SABOTAGED tree (its
#     build/pcrec and build/pcrec-harness): the `--list-axes` dump against
#     docs/spec/tuning.md and cli/main.c, both directions, and every dumped
#     cli_flag run against the product and the harness driver. Its own arm
#     because the `registry` arm builds registry_check.c and never runs this
#     script: a plant on the dump (S3953's unmarked lever) read UNDETECTED
#     there although the script reds. Verdict: the script's
#     `checks passed:`/`checks failed:` trailer. Registered before S3953.
#   compound — added 2026-10-12 (lane cpb4, [COMPOUND] B4); runs
#     tests/compound/run_compound_unit.sh (`make test-compound`) from the
#     SABOTAGED tree: the part/derive/entry unit checks, the split compound
#     against the lever and libpcre2 (G2+G4), counted work (G3), the
#     admitted population by ID, the lever's fence and property, and the
#     shell's structure. Its own arm because the compound's controller, its
#     admission and its lever are read by no other suite per witness.
#     Registered before S891-S910. Verdict: `test-compound: PASS|FAIL`, the
#     FAIL lines counted.
#   kitproof — added 2026-10-21 (lane z2build, [KIT-VERIFY] Z2); runs
#     tests/kitproof/run_cover.sh (`make test-kitproof`) from the SABOTAGED
#     tree: the `cover` row's verdicts on the harness-routed artifacts, the
#     cover section's records (the span slice's statements until lane covs1,
#     [COVER-CAP] stage 1), and every answer against libpcre2 10.46's
#     committed ones. Its own arm because the `cover` row is routed only by
#     the test harness's lever, which no other suite compiles under. Rows:
#     S1130-S1144, S1148, S3220-S3226 (S1149 retired with the slice). Verdict: the script's `checks passed:`/
#     `checks failed:` trailer.
#   spechistory — added 2026-10-09 (lane specclean, [SPEC-CLEAN]); runs
#     tests/spec_history/run_spec_history.sh against the SABOTAGED tree's
#     docs/spec/: the history-marker check (allowlist + known-debt baseline)
#     and, since lane specnum, the numbered-spec checks (paragraph numbers,
#     the generated contents, every citation of a numbered doc in the tree).
#     Its own arm because it reads spec TEXT, which no other suite reads for
#     this property. Row: S748. Verdict: the script's
#     `checks passed:`/`checks failed:` summary.
#   boolops — added 2026-12-22 ([CHECKERS] U7b, lane bool7b); runs
#     tests/bool_ops/run_bool_ops_tests.sh (`make test-bool-ops`) from the
#     SABOTAGED tree: module `bool-ops` off and on, every refusal's whole text,
#     the anchor resolver. Its own arm because no other suite names the module
#     (`all` leaves it out). Rows: S4927-S4929, S4941-S4954. Verdict: the
#     script's `checks passed:`/`checks failed:` trailer.
#   mixed, factproof — added 2026-12-31 ([FEATURE-MIX], [FACT-PROOF], lane
#     featmix); run tests/mixed/run_mixed_tests.sh (`make test-mixed`) and
#     tests/factproof/run_fact_proof.sh (`make test-factproof`) from the
#     SABOTAGED tree. Their own arms: no other suite asks whether a reader kept
#     the `&` rows, and the `facts` arm missed both fact bugs S6054 and S6055
#     plant. Rows: S6050-S6059, S6070, S6071. Verdict: their `checks passed:`/`checks failed:`.
#   definitions — added 2026-12-23 (review r308 F3, lane slowfix); runs
#     tests/definitions/run_definitions_tests.sh (`make test-definitions`) from
#     the SABOTAGED tree: composed sources against hand-written flat patterns
#     and an outside oracle. Its own arm because no other suite RUNS a composed
#     matcher that reads a duplicated name twice. Row: S5137. Verdict: the
#     script's `checks passed:`/`checks failed:` trailer.
#   callouts — added 2026-10-26 ([INLINE-C] stage 1b, lane ic1b); runs
#     tests/callouts/run_callouts_tests.sh (`make test-callouts`) from the
#     SABOTAGED tree with its generated population cut to 300 (floor 250):
#     the corpus, its libpcre2 oracle, the generated differential with the
#     firing-class bound, the driver checks, the class table and the
#     refusals. Its own arm because module `callouts`' callees are linked
#     only by this directory's manifest and its checks.c, which no other
#     suite builds. Rows: S1646-S1655, S1657-S1669. Verdict: the
#     script's `checks passed:`/`checks failed:` trailer.
#   code — added 2026-10-27 ([INLINE-C] stage 2, lane ic2); runs
#     tests/code/run_code_tests.sh (`make test-code`) from the SABOTAGED
#     tree: the corpus (with t2/ and frag/, whose blocks expect refusals),
#     its libpcre2 oracle, the refusals, the entry-point table, the
#     diagnostics, header placement, the live-macro, span-helper and
#     call-form checks. Its own arm because the section's grant, user
#     source and fixtures live only in that directory. Rows: S1680-S1685, S1740-S1741,
#     and from the r1-ic2 review's fixes (lane ic2fix) S1720-S1721.
#     Verdict: the script's `checks passed:`/`checks failed:` trailer.
#   landwalk — added 2026-10-29 ([LANDWALK] stage 1, lane p1build); runs
#     tests/codegen/run_landmark_walk.sh: the `landmark-walk` row's named
#     witnesses per admission row, the deny both ways (a walk leaves, a
#     declining artifact is byte-identical) and the reach guard as a cost.
#     Its own arm because the row is answer-identical by construction.
#     Rows: S1820-S1829 (S1822 retired UNREACHED; re-arm tripwire
#     `cand_rows_check.py` [cand-ma-dfa-only]) and S1855 (lane p1kind, g1
#     reads nested \G/\K). Verdict: the script's trailer.
#
# THE THREE NEWEST WORDS WERE REGISTERED FIRST, DELIBERATELY, which is the
# lesson R31 C11 left one module earlier: this vocabulary is CLOSED, so a
# sabotage naming a word that does not exist yet is scored UNKNOWN-SUITE and
# cannot be scored AT ALL. Fifteen of [M6.5.2]'s NINETEEN rows (S102-S120)
# depend on `brefdiff` or `dupnamesdiff`, so the registration precedes the
# measurement rather than following it. `brefidentity` is REGISTERED AND
# RESERVED with ZERO rows as of the merge (2026-08-22): the one-shot identity
# gate is not a per-sabotage suite today; the lane's own candidate for it is
# S103 (publish-at-open perturbs A_CAP emission, which backref-FREE patterns
# share) — on the [M6.5] close's residual list, not wired by a merge-time guess.
#
# THE TWO NEWEST WORDS WERE A BLOCKER, NOT A DETAIL (R31 C11). This vocabulary
# is CLOSED — the `*)` arm below scores an unrecognised word as UNKNOWN-SUITE —
# so four of [M6.4.2]'s thirteen rows (S91, S92, S96, S97) could not have been
# SCORED AT ALL until `atomicdiff` existed, and the design's slice ordering
# says the registration must PRECEDE the sabotage measurement rather than
# follow it.
#
# COST, measured before the three new arms were wired rather than asserted
# after (docs/dev/plan_completed.md's [MOD-0.8c] row forbids claiming a cost): one scratch
# archive tree at 11352be on a 12-core box, `git archive HEAD` 0.04s + `make
# all -j12` 0.75s, then per suite, build AND run —
#   registry  0.60s  (0.38 build + 0.14 run + 0.08 compliance_section.py x2)
#   pc3       4.36s  (1.05 build + 3.31 run)
#   cli       5.46s
#   reject   54.75s  <- the arm S15-S19 already paid, for scale
# So all three new arms together cost about a fifth of the one arm those rows
# already ran. PC-4 (run_pc4.sh, 2.50s) is deliberately NOT an arm, for the
# reason `make bench` is not one: no sabotage's only signal is a semantic
# differential today. Add it the day one is, with the sabotage that needs it.
#
# What this does NOT do: it does not run `make` in the real repository (every
# build happens inside a scratch copy), it does not edit any file outside
# tests/mech/ or the scratch trees, and it does not commit anything.
#
# Completion: a successful run ends with a grep-able trailer line,
# `== mech run COMPLETE: ...` (row count, undetected/anomaly counts, SHA).
# Poll a run's log for that trailer (or FATAL) to know whether it finished;
# never poll with `pgrep -f` — see the comment at the trailer for why that
# check lies.

set -u
# [TT-6]/K37: the coreutils timeout every bounded call here uses.
. "$(dirname "$0")/../../scripts/tmpdir.sh"    # TMPDIR -> the pcrec temp root even when not run under make
. "$(cd "$(dirname "${BASH_SOURCE[0]}")/../lib" && pwd)/timeout_bin.sh"
# [MECHROT-C] THE ONE WALL BOUND every suite arm runs under (lane mechrot; s44tri: S3789 hung
# a cloud shard 3 h in an unbounded checker). Each arm's command is written
# `"${ARMT[@]}" bash "$tree/..."`; ARMT (defined beside score_arm) also records every
# command that ends non-zero, so a killed or stopped-early runner is never read as
# "0 failed" (K259). 14400 s is four times the longest arm seen ([K292]), which
# was CUT at 3600 s (the clean full-corpus `harness` arm on a slow cloud day, its
# true time unknown); the slowest completed figures are 2889 s (`harness`, an
# ordinary day) and 2557 s (`simdfloor`). Override with MECH_ARM_WALL. An
# arm that reaches it writes `TIMEOUT after N s (not a verdict on the code)` into
# its log and is never scored as a failure. The per-PR
# census scripts/check_matrix_arm_bounds.py fails a new unbounded arm.
# How long a row waits for another row's clean run of the same arm (clean_baseline).
CLEAN_WAIT="${MECH_CLEAN_WAIT:-$((${MECH_ARM_WALL:-14400} + 600))}"
# Every arm runs in a sabotage-matrix tree. A check of the TREE'S OWN TEXT (the sabotage
# table's anchors, a hash of a source region) is red for any plant whatever it does, so
# it stands aside where this is set and the tree has no .git (K225, r314 F5; S5181, S5251).
export MECH_PLANT_TREE=1

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# [MECH-REACHONLY] MECH_SAB_DIR: the definitions directory; set only by the self-tests (reach_only_selftest.sh, nocompile_selftest.sh).
SAB_DIR="${MECH_SAB_DIR:-$SCRIPT_DIR/sabotages}"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
. "$ROOT_DIR/tests/lib/cc_resolve.sh"   # [MACPORT] resolves a real GNU gcc when bare gcc is Apple clang
. "$ROOT_DIR/tests/lib/resolve_pcre2.sh"   # [ORACLE-LINK] D98: the pc3/pc4 arms build pcre2_check.c/pc4_check.c, which direct-link libpcre2 now
. "$SCRIPT_DIR/lib/reach_fake.sh"
. "$ROOT_DIR/tests/lib/procs_default.sh"   # [CORPUS-PCAP] perf-core count on darwin, else NCPU — this row's own JOBS division wants the box's real usable-for-CPU-bound-work core count, not nproc's efficiency-core-inclusive total
KEEP="${KEEP:-0}"
# [MECH-REACH] VALIDATE_ONLY=1 -- source every selected definition, run the
# FIELD VALIDATIONS, and stop. It exists because those validations are FATALs
# raised INSIDE run_one, i.e. when a row actually runs: a malformed
# SAB_REACH_POP on row 140 of a full matrix is a finding that arrives eighty
# minutes in and takes the run with it. This mode reuses the SAME checks --
# it is an early exit inside run_one, not a second copy of the rules, which
# would be a control with its own source. It builds nothing and runs nothing.
VALIDATE_ONLY="${VALIDATE_ONLY:-0}"
# [MECH-REACHONLY] REACH_ONLY=1 -- run every selected row's SAB_REACH /
# SAB_REACH_POP probes on the clean tree and stop: no archive, no plant, no
# per-row scratch tree, no suite. The probes are the SAME block run_one's
# full run executes (an early exit after it, not a second copy of the
# rules). One line per row; ends with the `mech-reach-only: DONE rc=N`
# trailer; exits 1 when a row NOT declared UNREACHED reads unreached.
REACH_ONLY="${REACH_ONLY:-0}"
[ "$REACH_ONLY" = "1" ] && [ "$VALIDATE_ONLY" = "1" ] && { echo "FATAL: REACH_ONLY and VALIDATE_ONLY are exclusive" >&2; exit 2; }
PROCS="${PROCS:-1}"
case "$PROCS" in (''|*[!0-9]*) echo "FATAL: PROCS must be a positive integer, got '$PROCS'" >&2; exit 2;; esac
[ "$PROCS" -ge 1 ] || { echo "FATAL: PROCS must be >= 1, got '$PROCS'" >&2; exit 2; }
ncpu="$PROCS_DEFAULT"
if [ -z "${JOBS:-}" ]; then
    JOBS=$(( ncpu / PROCS )); [ "$JOBS" -ge 1 ] || JOBS=1
fi
# [TT-8 FIX] the per-row budget for the two suite arms that read PROCS from
# THEIR OWN environment to pick an internal worker count (`reject`,
# `harness` — see the header comment above). [portsplit] The
# sharded sweep arms (`anchdiff`, `anchoredmatch`, `searchpinned`,
# `vmframeless`) read it too and take it the same way. Computed exactly like JOBS,
# and always passed EXPLICITLY on those two arms' command lines below —
# never left for the environment to supply, which is what let the outer
# row-concurrency PROCS leak into inner suite sharding undivided (measured:
# a single-row `PROCS=4` run spawned 4 REJECT_SHARD workers instead of the
# whole-box share a lone row should have gotten).
INNER_PROCS=$(( ncpu / PROCS )); [ "$INNER_PROCS" -ge 1 ] || INNER_PROCS=1
# [admin1007] EVERY positional argument is a requested id, and EVERY requested
# id must select at least one definition or the run is a FATAL: the selector
# used to read only "$1" and silently drop the rest, so a 35-id invocation
# ran 1 row and exited clean. `IDS` is the requested list; `ONLY` stays the
# first id for the --help dispatch below.
IDS=("$@")
ONLY="${1:-}"

# [admin1007] THE TRAILER COUNTERS READ THE VERDICT COLUMN ONLY. They used to
# `grep -c` the whole tab-joined row line, so a SAB_DESC that merely CONTAINED
# a verdict word (S268's and S527's "UNREACHED") inflated the count of a row
# whose verdict was a plain DETECTED. `vcount ERE` counts the rows of
# "$results_file.rows" whose LAST tab field matches; `vrows ERE` prints them.
vcount() { awk -F'\t' -v re="$1" '$NF ~ re {n++} END {print n + 0}' "$results_file.rows"; }
vrows() { awk -F'\t' -v re="$1" '$NF ~ re' "$results_file.rows"; }

# SELFCHECK_VERDICT_COLUMN=1: a sabotage-style self-check of the above. One
# fake row per verdict word, each carrying that word ONLY in its description
# (verdict DETECTED), plus one row per word carrying it ONLY in the verdict.
# Every description-only row must count 0 under EVERY counter; every
# verdict-only row must count exactly 1 under its own. Builds nothing, reads
# no definition, prints no `mech run COMPLETE` trailer.
if [ "${SELFCHECK_VERDICT_COLUMN:-0}" = "1" ]; then
    sc_dir="$(mktemp -d "${MECH_SCRATCH:-${TMPDIR:-/tmp}}/vcol-selfcheck.XXXXXX")"
    results_file="$sc_dir/r"
    words=("UNEXPECTED" "UNDETECTED" "ANOMALY" "APPLY-FAILED" "BUILD-FAILED" "FATAL" \
           "SKIPPED-no-oracle" "UNREACHED" "NOW REACHED")
    : > "$results_file.rows"
    for w in "${words[@]}"; do
        printf 'S0\tf.c\tdescription mentions %s only\tsuites\tbits\tDETECTED\n' "$w" \
            >> "$results_file.rows"
    done
    sc_bad=0
    for w in "${words[@]}"; do
        n="$(vcount "$w")"
        [ "$n" = 0 ] || { echo "SELFCHECK FAIL: description-only '$w' counted $n (want 0)"; sc_bad=1; }
    done
    : > "$results_file.rows"
    for w in "${words[@]}"; do
        printf 'S0\tf.c\tplain description\tsuites\tbits\t%s (verdict)\n' "$w" \
            >> "$results_file.rows"
    done
    for w in "${words[@]}"; do
        n="$(vcount "$w")"
        [ "$n" = 1 ] || { echo "SELFCHECK FAIL: verdict-only '$w' counted $n (want 1)"; sc_bad=1; }
    done
    rm -rf "$sc_dir"
    if [ "$sc_bad" -eq 0 ]; then
        echo "== SELFCHECK_VERDICT_COLUMN OK: ${#words[@]} words, description-only counts 0, verdict-only counts 1 =="
        exit 0
    fi
    exit 1
fi

# `--help` prints the ROW FIELD LIST rather than only the invocation forms,
# because the thing a reader opens this script for is almost always "what may
# a sabotage definition set". [MECH-REACH] added four fields and a verdict,
# and a mechanism nobody can find is a mechanism nobody uses.
case "$ONLY" in
-h|--help|help)
    cat <<'USAGE'
usage: bash tests/mech/run_sabotage_matrix.sh [S<id> ...]

  no argument   run every sabotage under tests/mech/sabotages/
  S<id> [S<id>..]  run just those rows (matched at the id boundary: S10
                selects S10_*.sh and never S100_*.sh). EVERY id given must
                match a definition, or the run is FATAL (exit 2): an
                unknown id is never silently dropped.

env: CC, KEEP=1 (keep scratch trees + logs), MECH_SCRATCH, JOBS, PROCS
     REACH_ONLY=1     evaluate every selected row's SAB_REACH/SAB_REACH_POP
                      on the clean tree, apply no plant, run no suite; one
                      REACHED / UNREACHED / declared-UNREACHED / NO-PROBE /
                      NOW-REACHED line per row, then a
                      'mech-reach-only: DONE rc=N' trailer. rc 1 iff a row
                      not declared UNREACHED reads unreached. JOBS caps the
                      one clean-tree build.
     VALIDATE_ONLY=1  source every selected definition, run the FIELD
                      validations, print one 'FIELDS OK' line each and
                      stop. Builds nothing, runs nothing, measures
                      nothing -- and deliberately does NOT print the
                      '== mech run COMPLETE' trailer a watcher polls.

A sabotage definition (tests/mech/sabotages/S<NN>_*.sh) sets:

  REQUIRED
    SAB_ID SAB_FILE SAB_SUITES SAB_DESC SAB_BEFORE SAB_AFTER

  OPTIONAL
    SAB_COUNT            occurrences SAB_BEFORE must have (default 1)
    SAB_FILE2 SAB_BEFORE2 SAB_AFTER2 SAB_COUNT2
                         a second coordinated site (a one-hunk mutation
                         cannot falsify a defence-in-depth pair)
    SAB_HARNESS_TARGET   scope the `harness` arm to .rxt files or dirs (blank-
                         separated; a list that runs no case is UNMEASURED)
    SAB_GROUPS           scope an arm to named check groups of its section:
                         blank-separated ARM:GROUP[,GROUP..]; the arms that take
                         one are `compound` and `resource` (names: each script's
                         GROUPS_ALL). An unknown name, or a selection under which
                         no check ran, fails the section
    SAB_HARNESS_RXTFLAGS extra pcrec flags for the `harness` arm (RXTFLAGS), for a
                         plant on a route the default no longer takes (the VM
                         lookaround code: -fno-long-lookaround-dfa)
    SAB_DOC_FIGURE       the row's own record of what it measured
    SAB_EXPECT           DETECTED (default) | UNDETECTED | UNREACHED |
                         BUILD-REFUSED -- checked in BOTH directions, a
                         mismatch exits 1. BUILD-REFUSED: the sabotage must
                         make the BUILD fail; failing = DETECTED, building =
                         UNDETECTED ***UNEXPECTED*** (no suite is run)
                         COMPILE-CATCH: the plant must make an ARM's artifact
                         fail to compile (a compiler error in the failing
                         arm's log); that = DETECTED-BUILD, none =
                         UNDETECTED ***UNEXPECTED***
    SAB_CATCH_OPTIONAL   OPTIONAL, COMPILE-CATCH rows: set to 1 when the compile
                         catch is environment-dependent (the plant's compile
                         error is real on one box and absent on another with
                         the SAME gcc, S1896 on the cloud runner, run
                         43131030250). A row the checks detect but whose
                         compile did not fail then reads DETECTED, not
                         UNEXPECTED; a row nothing detects is still red
    SAB_EXPECT_REASON    REQUIRED when SAB_EXPECT=UNREACHED

  [MECH-REACH] THE WITNESS'S REACH -- a row whose detector is a construct
  declares that the construct still reaches the sabotaged site AT HEAD:
    SAB_REACH            a command run on the CLEAN tree BEFORE the sabotage.
                         $PCREC = clean binary, $TREE = clean root,
                         $REACH_TMP = its cwd and scratch dir.
    SAB_REACH_EXPECT     one required literal substring PER LINE; all must
                         appear in the probe's output. Normally the EXACT
                         diagnostic each witness produces at the sabotaged
                         site. REQUIRED with SAB_REACH.
    SAB_REACH_POP        `FILE|EREGEX|MIN` lines (one per line): FILE must
                         hold >= MIN lines matching EREGEX. The count is
                         printed on pass and on fail. The regex is everything
                         between the first and last `|`, so an ERE
                         alternation inside it needs no escaping.
    SAB_REQUIRE          instrument requirements, closed vocabulary: `asan`.
                         Unsatisfiable => ANOMALY, never UNDETECTED.
    SAB_FAMILY           OPTIONAL: the kit CPU family (a family the kit
                         lists: memfn/src/targets.def's MF_FAMILY rows) whose
                         host alone can run the row's DETECTORS. On a host of
                         ANOTHER family the row's reach probe STILL runs (a
                         probe that reads host-independent text holds the
                         witness on every host; r229 F1), and then the row
                         reads SKIPPED-other-family, counted in the trailer,
                         never UNDETECTED (R-48's design note §8.3; r224
                         CHECK-5). The host's family is the kit's own
                         (`pcrec --list-cpu-targets`' `host` row); an empty
                         or unknown host family is a FATAL, not a skip.
    SAB_REACH_FAMILY     OPTIONAL, needs SAB_FAMILY with the SAME family: the
                         row's REACH witness is itself host-bound (S4505's
                         needs-suffice cell iterates the host family's
                         levels). On another family's host the reach does not
                         run either: SKIPPED-other-family, counted, in both
                         modes. Do not set it for a text probe.

  Failing a reach check is the verdict UNREACHED: the row does NOT build or
  run its sabotaged tree, the headline counts it, and it is RED unless the
  row declares SAB_EXPECT=UNREACHED with a reason.
USAGE
    exit 0
    ;;
esac

# THE BOX LOCK ([runkit], scripts/boxlock). A matrix, and a single row too,
# builds trees and runs suites at the box's width: the heavy run the one-at-a-
# time rule is about. Re-exec under the lock (waiting, naming the holder)
# unless already inside the holder's tree (a battery, a chainrun heavy stage)
# or PCREC_BOXLOCK=0. VALIDATE_ONLY builds nothing and takes nothing.
# The requested ids are validated BEFORE the lock is taken, so a typo FATALs
# at once instead of after a long wait for the box (same rule as the later
# selection loop, which stays: it builds the run list).
for id in ${IDS[@]+"${IDS[@]}"}; do
    idhit=""
    for f in "$SAB_DIR"/S*.sh; do
        [ -e "$f" ] || continue
        base=${f##*/}    # no fork: one per definition per id cost 46 s on 15 ids
        if [[ "$base" == "$id"_* || "$base" == "$id" ]]; then idhit=1; break; fi
    done
    if [ -z "$idhit" ]; then
        echo "FATAL: requested id '$id' matches no sabotage definition under $SCRIPT_DIR/sabotages/ (every requested id must run; nothing was measured)" >&2
        exit 2
    fi
done
if [ "$VALIDATE_ONLY" != "1" ] && ! bash "$ROOT_DIR/scripts/boxlock" held; then
    exec bash "$ROOT_DIR/scripts/boxlock" run --label "mech${ONLY:+:$ONLY}" -- bash "$SCRIPT_DIR/run_sabotage_matrix.sh" ${IDS[@]+"${IDS[@]}"}
fi

MADE_SCRATCH=0
if [ -z "${MECH_SCRATCH:-}" ]; then
    MECH_SCRATCH="$(mktemp -d "${TMPDIR:-/tmp}/pcrec-mech-sabotage.XXXXXX")"
    MADE_SCRATCH=1
fi
mkdir -p "$MECH_SCRATCH"

# ---- identify the tree we are about to measure -----------------------

if ! SHA="$(git -C "$ROOT_DIR" rev-parse HEAD 2>/dev/null)"; then
    echo "FATAL: $ROOT_DIR is not a git repository (git archive HEAD needs one)" >&2
    exit 2
fi
DIRTY_NOTE=""
if ! git -C "$ROOT_DIR" diff --quiet -- 2>/dev/null || \
   ! git -C "$ROOT_DIR" diff --cached --quiet -- 2>/dev/null; then
    DIRTY_NOTE=" (working tree has UNCOMMITTED changes not reflected below — this matrix measures committed HEAD only, per MECH-2: sabotage trees are 'git archive HEAD', never a copy of a dirty working tree)"
fi

echo "== pcrec sabotage detection matrix (MECH-1) =="
echo "tree SHA measured: $SHA$DIRTY_NOTE"
echo "scratch root: $MECH_SCRATCH"
echo

# ---- collect the sabotages to run -------------------------------------

# THE SELECTOR MATCHES AT THE ID BOUNDARY, not by bare prefix, and [M6.4.2] is
# why. The old rule was `[[ "$base" != "$ONLY"* ]]` — a plain prefix match on
# the basename — which is exactly the hazard R31 C4 named when it caught a
# proposed `S87` colliding with the shipped `S87_kreset_trail_uncharged.sh`:
# "the driver's ID-prefix match would have selected two `S87-` rows".
#
# [M6.4.2] took the numbering past two digits and made the same hazard REAL for
# the first time: with `S100_lift_accepts_nullable.sh` on disk,
# `run_sabotage_matrix.sh S10` selected BOTH it and
# `S10_casefold_one_direction.sh` — two unrelated rows, one intended, and a
# figure attributed to whichever finished last. Measured on this tree before
# the fix.
#
# A basename is `S<id>_<name>.sh`, so the boundary is the underscore. `S10` now
# selects `S10_*` and nothing else; `S1` selects nothing, which is right — it
# is not an id. A prefix selecting a RANGE was never a supported thing to want.
sab_files=()
matched_ids=" "
for f in "$SAB_DIR"/S*.sh; do
    [ -e "$f" ] || continue
    base=${f##*/}    # no fork, as in the per-id loop above
    if [ "${#IDS[@]}" -gt 0 ]; then
        hit=""
        for id in "${IDS[@]}"; do
            if [[ "$base" == "$id"_* || "$base" == "$id" ]]; then
                hit=1
                matched_ids="$matched_ids$id "
            fi
        done
        [ -n "$hit" ] || continue
    fi
    sab_files+=("$f")
done

for id in ${IDS[@]+"${IDS[@]}"}; do
    if [[ "$matched_ids" != *" $id "* ]]; then
        echo "FATAL: requested id '$id' matches no sabotage definition under $SCRIPT_DIR/sabotages/ (every requested id must run; nothing was measured)" >&2
        exit 2
    fi
done
if [ "${#sab_files[@]}" -eq 0 ]; then
    echo "FATAL: no sabotage definitions matched '${ONLY:-*}' under $SCRIPT_DIR/sabotages/" >&2
    exit 2
fi

# ---- [MECH-REACH] the CLEAN REFERENCE TREE, built at most once per run ----
#
# The reach check must ask its question of the tree WITHOUT the sabotage, and
# it must ask it of the SAME tree the rows measure -- committed HEAD via
# `git archive`, never the working tree (the [MECH-2] rule, and the reason a
# dirty working tree gets the banner above rather than a measurement).
#
# ONE tree for the whole run, extracted and built before any row forks, then
# read-only for every row including in PROCS>1 mode. Rows never write into it:
# a witness probe runs with its cwd in its OWN scratch dir and reaches the tree
# through `$TREE`/`$PCREC`, so a probe that emits an output file cannot touch
# it. Cost, measured by this file's own header on a 12-core box: `git archive`
# 0.04s + `make all -j12` 0.75s, i.e. one build against a matrix that measures
# in the tens of minutes.
#
# NOTE THE ONE ASYMMETRY WITH THE ROWS, deliberately: run_one re-reads `git
# archive HEAD` per row (see the header's "A SWEEP OVER N COMMITS MEASURES N
# TREES"), while this is read ONCE at the start. Under the standing rule for
# this script -- commit before you start, commit nothing during the run --
# they are the same tree; under a violation of it the reach check reports the
# tree the run BEGAN on, which is the honest half of a run that is already
# unsound.
#
# BUILT IN EVERY MODE BUT VALIDATE_ONLY (K225): an arm that a plant turns red is
# run on this tree before the red counts (clean_verdict below), so any row may
# ask for it.
CLEAN_TREE=""
needs_clean=1
[ "$VALIDATE_ONLY" = "1" ] && needs_clean=0
CLEAN_REUSED=0
if [ "$needs_clean" -eq 1 ]; then
    CLEAN_TREE="$MECH_SCRATCH/_clean/tree"
    # REUSE, KEYED ON THE SHA, and it exists for how these rows are actually
    # run: D69's targeted tier is one row PER INVOCATION, so a 21-row sweep
    # would otherwise pay 21 clean builds for one tree. The key is the commit
    # this run is measuring plus a usable binary -- a stamp naming a different
    # SHA, or a tree whose build/pcrec is gone, rebuilds from scratch. Only
    # reachable when the CALLER supplied MECH_SCRATCH; a mktemp'd root is
    # fresh by construction and takes the build every time. The stamp also names
    # what a cached clean run was measured under: another CC or wall measures again.
    clean_stamp="$SHA CC=$CC wall=${MECH_ARM_WALL:-14400} g2pwall=${MECH_G2P_REC_WALL:-}"
    if [ "$MADE_SCRATCH" != "1" ] \
       && [ -x "$CLEAN_TREE/build/pcrec" ] \
       && [ "$(cat "$MECH_SCRATCH/_clean/SHA" 2>/dev/null || true)" = "$clean_stamp" ]; then
        CLEAN_REUSED=1
        echo "reach reference: REUSING the clean tree already built at $SHA ($CLEAN_TREE)"
        echo
    fi
fi
if [ "$needs_clean" -eq 1 ] && [ "$CLEAN_REUSED" -eq 0 ]; then
    rm -rf "$MECH_SCRATCH/_clean"
    mkdir -p "$CLEAN_TREE"
    if ! git -C "$ROOT_DIR" archive HEAD | tar -x -C "$CLEAN_TREE" \
            2>"$MECH_SCRATCH/_clean/archive.log"; then
        echo "FATAL: could not extract the clean reference tree for the reach checks (see $MECH_SCRATCH/_clean/archive.log)" >&2
        exit 2
    fi
    # A CLEAN TREE THAT DOES NOT BUILD IS A FATAL FOR THE WHOLE RUN, not a
    # per-row anomaly: every verdict below is stated relative to it, and if
    # HEAD does not build there is nothing for any row to mean.
    clean_j="$ncpu"; [ "$REACH_ONLY" = "1" ] && clean_j="$JOBS"
    if ! make -C "$CLEAN_TREE" -j"$clean_j" all CC="$CC" \
            > "$MECH_SCRATCH/_clean/build.log" 2>&1; then
        echo "FATAL: the CLEAN reference tree does not build at $SHA (see $MECH_SCRATCH/_clean/build.log)" >&2
        exit 2
    fi
    # THE STAMP IS WRITTEN ONLY AFTER A SUCCESSFUL BUILD, so a run killed
    # mid-build leaves no stamp and the next run rebuilds rather than reusing
    # half a tree.
    printf '%s\n' "$clean_stamp" > "$MECH_SCRATCH/_clean/SHA"
    echo "reach reference: clean tree built at $SHA ($CLEAN_TREE)"
    echo
fi

# The two FAKE COMPILER trees (lib/reach_fake.sh), built once before any row
# forks, beside the clean tree and removed with it.
if [ "$needs_clean" -eq 1 ] && grep -qE '^[[:space:]]*SAB_REACH=.' "${sab_files[@]}"; then
    reach_fake_tree "$CLEAN_TREE" "$MECH_SCRATCH/_clean/fake/true" 0 &&
        reach_fake_tree "$CLEAN_TREE" "$MECH_SCRATCH/_clean/fake/false" 1 ||
        { echo "FATAL: could not build the fake-compiler trees under $MECH_SCRATCH/_clean/fake" >&2; exit 2; }
fi

# ---- THE HOST FAMILY, for SAB_FAMILY rows (R-48 unit N3, its note §8.3) ------
# Read ONCE, from the kit's own answer (`--list-cpu-targets`, the family row
# marked `host`: r224 SLOT-4's one probe, spelled for a shell with only a
# pcrec binary), and only when some selected row declares SAB_FAMILY. The
# clean tree's binary first, else the checkout's; neither is a FATAL (a row
# that cannot be placed must never read as a skip).
#
# THE VOCABULARY (the family names a row may declare) is read from the kit's
# own table, memfn/src/targets.def's MF_FAMILY rows, in EVERY mode: it needs no
# binary, so VALIDATE_ONLY (the mode documented as "NO tree built") can check
# SAB_FAMILY / SAB_REACH_FAMILY on an unbuilt checkout. Only the HOST needs the
# binary, and VALIDATE_ONLY does not read it (r229 F3). An EMPTY host family, or
# one outside the vocabulary, is a FATAL: it would otherwise skip every family
# row silently, rc 0 (r229 F2a).
MECH_HOST_FAMILY=""
MECH_FAMILIES=""
for f in "${sab_files[@]}"; do
    if ( SAB_FAMILY=""; SAB_REACH_FAMILY=""; source "$f" >/dev/null 2>&1; [ -n "$SAB_FAMILY$SAB_REACH_FAMILY" ] ); then
        MECH_FAMILIES=" $(sed -n 's/^MF_FAMILY([A-Z0-9_]*, *"\([^"]*\)".*/\1/p' "$ROOT_DIR/memfn/src/targets.def" | tr '\n' ' ')"
        [ "$MECH_FAMILIES" != " " ] || { echo "FATAL: no MF_FAMILY row read from memfn/src/targets.def (the family vocabulary for SAB_FAMILY / SAB_REACH_FAMILY)" >&2; exit 2; }
        if [ "$VALIDATE_ONLY" != "1" ]; then
            fam_bin="${CLEAN_TREE:+$CLEAN_TREE/build/pcrec}"
            [ -n "$fam_bin" ] && [ -x "$fam_bin" ] || fam_bin="$ROOT_DIR/build/pcrec"
            [ -x "$fam_bin" ] || { echo "FATAL: a selected row declares SAB_FAMILY and no built pcrec says this host's family (make first)" >&2; exit 2; }
            MECH_HOST_FAMILY="$("$fam_bin" --list-cpu-targets | awk -F'\t' '$1 == "family" && $4 == "host" { print $2 }')"
            case "$MECH_FAMILIES" in
            *" $MECH_HOST_FAMILY "*) [ -n "$MECH_HOST_FAMILY" ] || MECH_HOST_FAMILY="" ;;
            *) MECH_HOST_FAMILY="" ;;
            esac
            [ -n "$MECH_HOST_FAMILY" ] || { echo "FATAL: $fam_bin --list-cpu-targets names no host family among the kit's (${MECH_FAMILIES# }): every family row would read SKIPPED-other-family (nothing was measured)" >&2; exit 2; }
            echo "host family (kit): $MECH_HOST_FAMILY; families:$MECH_FAMILIES"
        fi
        break
    fi
done

# ---- THE CLEAN TREE AS EVERY ARM'S CONTROL (K225; K171, chkgaps before it) --
#
# A plant's red is a detection only where the clean tree, unpacked the same way,
# passes. The arms used to score an ABSOLUTE failure count, so an arm that was
# red on every plant tree (`codegen`, 2026-11-24 to 2026-12-23) read DETECTED
# whatever the plant did. Now `score_arm` asks `clean_verdict` about every
# failing arm, and `clean_verdict` runs THE SAME ARM (`run_arm`) on the clean
# tree. Nothing extra runs for an arm the plant leaves green.
#
# `clean_baseline KEY CMD...` is the one home of a clean-tree run: CMD once per
# matrix run per KEY, its output in $MECH_SCRATCH/_clean/baseline/KEY.log (the
# printed path), its wall in KEY.log.done. The _clean directory is stamped with
# the commit and wiped on a mismatch (above), so a reused log was measured on the
# tree it is compared with. Rows may run concurrently (PROCS>1): one measures, the
# rest wait. The lock is a hard link to a file holding the holder's pid, so it is
# never seen without one; locks are numbered and never removed, and a waiter that
# finds holder N dead tries for lock N+1. rc 1, with the reason printed instead of
# a path: the lock, the log or the mark cannot be written, or the holder still
# runs after CLEAN_WAIT seconds.
clean_baseline() {
    local key="$1" dir log me holder n=0 t0=$SECONDS
    shift
    dir="$MECH_SCRATCH/_clean/baseline"
    log="$dir/$key.log"
    { mkdir -p "$dir" && me="$(mktemp "$dir/pid.XXXXXX")" &&
        sh -c 'echo "$PPID" > "$1"' sh "$me"; } 2>/dev/null || { echo "no-lock-file"; return 1; }
    while [ ! -e "$log.done" ]; do
        if ln "$me" "$log.lock.$n" 2>/dev/null; then
            [ ! -e "$log.done" ] || break     # the dead holder had finished
            { : > "$log"; } 2>/dev/null || { echo "log-not-writable"; return 1; }
            t0=$SECONDS
            "$@" > "$log" 2>&1
            { printf '%d\n' "$((SECONDS - t0))" > "$log.wall.$n" && mv "$log.wall.$n" "$log.done"; } 2>/dev/null ||
                { echo "mark-not-writable"; return 1; }
        elif ! holder="$(cat "$log.lock.$n" 2>/dev/null)"; then
            echo "no-lock"; return 1
        elif ! kill -0 "$holder" 2>/dev/null; then
            n=$((n + 1))
        elif [ $((SECONDS - t0)) -ge "$CLEAN_WAIT" ]; then
            echo "waited-$((SECONDS - t0))s-for-pid-$holder"; return 1
        else
            sleep 0.5
        fi
    done
    printf '%s\n' "$log"
}

# arm_groups ARM: the groups SAB_GROUPS names for ARM, blank-separated.
arm_groups() {
    local w
    for w in ${SAB_GROUPS:-}; do
        [ "${w%%:*}" != "$1" ] || { w="${w#*:}"; echo "${w//,/ }"; }
    done
}

# compound_count LOG: the failure count of a test-compound run, "" where it gave no verdict. Only the
# exact verdict line counts: a selected run prints other `test-compound:` lines before it (r446 F1).
compound_count() {
    local n
    case "$(grep -E '^test-compound: (PASS|FAIL)$' "$1" | tail -1)" in
        "test-compound: PASS") echo 0 ;;
        "test-compound: FAIL") n="$(grep -cE '^FAIL' "$1")"; [ "$n" -gt 0 ] || n=1; echo "$n" ;;
    esac
}

# clean_key: the current arm's KEY. `harness` runs what its row asks for, so its
# target and flags are part of it.
clean_key() {
    if [ "$suite" = harness ]; then
        printf 'arm-harness-%s' "$(printf '%s|%s' "$SAB_HARNESS_TARGET" \
            "${SAB_HARNESS_RXTFLAGS:-${RXTFLAGS:-}}" | cksum | tr -c '0-9\n' '-')"
    elif [ -n "$(arm_groups "$suite")" ]; then
        printf 'arm-%s-%s' "$suite" "$(arm_groups "$suite" | cksum | tr -c '0-9\n' '-')"
    else
        printf 'arm-%s' "$suite"
    fi
}

# clean_arm_run: the current row's arm `$suite` on the CLEAN tree, by the same
# run_arm that ran it on the plant. score_arm, seeing CLEAN_RUN, writes one
# `arm<TAB>NAME<TAB>COUNT` record instead of scoring. Behind the records: the whole
# log for `harness` (its case keys are compared), else a red arm's first FAIL lines.
# The arm's own logs go to a directory of this run's own, _clean/arm/SUITE.XXXXXX.
clean_arm_run() (
    CLEAN_RUN=1
    tree="$CLEAN_TREE"
    pcrec="$tree/build/pcrec"
    lib="$tree/build/libpcrec.a"
    mkdir -p "$MECH_SCRATCH/_clean/arm"
    work="$(mktemp -d "$MECH_SCRATCH/_clean/arm/$suite.XXXXXX")" || exit 1
    arm_run
    if [ "$suite" = harness ]; then
        cat "$work/harness.log"
    else
        grep -hE '^[[:space:]]*FAIL' "$work"/*.log | head -5
    fi
)

# clean_verdict NAME LOG COUNT: what the COUNT failures of the plant's arm mean,
# as one line `WORD NOTE`:
#   new NOTE   the clean tree does not fail so: a detection
#   base NOTE  the clean tree fails all the same ones: this arm saw nothing
#   red NOTE   the clean tree fails this arm: it measured nothing
#   err NOTE   the clean run gave no count: nothing can be said
# Two rules: `harness`, a corpus arm whose standing reds are known failures,
# compares case keys; every other arm's clean count must be 0.
clean_verdict() {
    local name="$1" log="$2" blog cf t0=$SECONDS rc=0
    blog="$(clean_baseline "$(clean_key)" clean_arm_run)" || rc=1
    # the row's own seconds leave this out (run_one_timed)
    [ -z "${row_spent:-}" ] || echo "$((SECONDS - t0))" >> "$row_spent"
    if [ "$rc" -ne 0 ]; then
        echo "err (clean-tree:$blog)"
        return 0
    fi
    cf="$(awk -F'\t' -v n="$name" '$1 == "arm" && $2 == n { c = $3 } END { print c }' "$blog")"
    if [ "$cf" = timeout ]; then
        echo "err (clean-tree:TIMEOUT $TIMEOUT_PHRASE)"
    elif ! [ "$cf" -ge 0 ] 2>/dev/null; then
        echo "err (clean-tree:no-count)"
    elif [ "$suite" = harness ] && ! grep -qE '^cases (passed|failed): [1-9]' "$blog"; then
        echo "err (clean-tree:no-case-ran)"
    elif [ "$cf" -eq 0 ]; then
        echo "new"
    elif [ "$suite" = harness ]; then
        harness_new_fails "$log" "$tree" "$blog" "$CLEAN_TREE"
    else
        echo "red (clean-tree-red:$cf)"
    fi
}

# ---- THE `harness` ARM'S FINER COMPARISON ([K171]) --------------------------
#
# On a clean tree that fails some cases, a detection is a failing CASE KEY
# (`file:line`, or `file:lost` for a worker that left no summary) the clean run
# of the row's WHOLE TARGET does not have. A count difference would let a plant
# mask one base failure and add another; a clean run of one file alone is another
# measurement (an included file may fail only when run by itself, r314 F1).
#
#   harness_keys LOG ROOT  -> the failing case keys of a harness log, relative
#
# The root is stripped in each spelling the harness prints: as given, and with its
# symlinks resolved (an included file's path). A key ends at the FIRST `:N: ` (a
# message may quote a second path) and holds no blank (VERBOSE=1's `PASS path:N:`).
harness_keys() {
    awk -v a="$2/" -v b="$(cd "$2" && pwd)/" -v c="$(cd "$2" && pwd -P)/" '
        { l = $0
          if (index(l, a) == 1) l = substr(l, length(a) + 1)
          else if (index(l, b) == 1) l = substr(l, length(b) + 1)
          else if (index(l, c) == 1) l = substr(l, length(c) + 1)
          if (match(l, /^[^: ]+\.rxt[a-z]*:[0-9]+: /)) print substr(l, 1, RLENGTH - 2)
          else if (match(l, /^[^: ]+\.rxt[a-z]*: HARNESS FAILURE: worker /)) print substr(l, 1, index(l, ":")) "lost"
        }' "$1" | LC_ALL=C sort -u
}

# harness_new_fails LOG ROOT CLEANLOG CLEANROOT -> clean_verdict's line.
harness_new_fails() {
    local keys ckeys all new
    keys="$(harness_keys "$1" "$2")"
    ckeys="$(harness_keys "$3" "$4")"
    if [ -z "$keys" ] || [ -z "$ckeys" ]; then
        echo "err (clean-tree:no-case-key-parsed)"
        return 0
    fi
    all="$(printf '%s\n' "$keys" | grep -c .)"
    new="$(LC_ALL=C comm -23 <(printf '%s\n' "$keys") <(printf '%s\n' "$ckeys") | grep -c .)"
    if [ "$new" -gt 0 ]; then
        echo "new (clean-tree-fails:$((all - new)))"
    else
        echo "base (clean-tree-fails-the-same:$all)"
    fi
}

# [DD-13b.W1.1 r46chk finding 2 / chk 2, FIXED] THE UNESCAPED-BACKTICK
# CHECK, rebuilt as a QUOTE-STATE MACHINE over the JOINED source text
# rather than a per-line scan. The per-line form only ever looked at ONE
# `$0` per `SAB_X="` match, so a double-quoted field that does not close
# on the line it opens was invisible to it however unescaped its
# backtick was -- MEASURED: 43 of this directory's own SAB_BEFORE/
# SAB_AFTER/etc. fields are multi-line double-quoted strings today, and a
# synthetic multi-line plant with an unescaped backtick produced NO
# output from the old check (see the self-test right below, which is
# exactly that plant, kept permanently rather than run once and
# discarded).
#
# Defined ONCE, as data (an awk program held in a shell variable) rather
# than as an inline literal at the one call site, so the self-test run at
# script start and the real per-row check further inside `run_one` are
# THE SAME RULE — a control that shared no source with what it controls
# would be two copies of this awk program silently drifting apart, which
# is this project's own most-recorded check-design failure
# (docs/dev/learnings.md §3).
#
# THE STATE MACHINE: `in_field` is 1 while positioned inside an OPEN
# double-quoted `SAB_NAME="..."` value (across as many embedded newlines
# as the field actually has); `at_bol` is 1 only immediately after a
# newline (or at the very start of the file), because an opening token is
# only recognised at the START OF A LINE — exactly as the old per-line
# form required `^SAB_[A-Z_0-9]+="` — so an incidental "SAB_" substring
# inside some other field's text can never be misread as a second
# opener. Escaping (`\\` then any character) is honoured inside a field
# exactly as bash's own double-quote parsing honours it, which is what
# lets `\\\`` stay the safe, literal spelling most rows already use.
SAB_BT_AWK='
BEGIN {
    file = ARGV[1]
    text = ""
    while ((getline line < file) > 0) text = text line "\n"
    close(file)
    n = length(text)
    in_field = 0; esc = 0; cur_line = 1; at_bol = 1; i = 1
    while (i <= n) {
        c = substr(text, i, 1)
        if (!in_field) {
            if (at_bol) {
                rest = substr(text, i)
                if (match(rest, /^SAB_[A-Z_0-9]+="/)) {
                    field_line = cur_line
                    i += RLENGTH
                    in_field = 1; esc = 0; at_bol = 0
                    continue
                }
            }
            if (c == "\n") { cur_line++; at_bol = 1 } else { at_bol = 0 }
            i++
            continue
        }
        if (c == "\n") { cur_line++; i++; continue }
        if (esc) { esc = 0; i++; continue }
        if (c == "\\") { esc = 1; i++; continue }
        if (c == "\"") { in_field = 0; i++; continue }
        if (c == "`") {
            print cur_line ": unescaped backtick (field opened at line " field_line ")"
            i++; continue
        }
        i++
    }
}'

# THE SELF-TEST: a PLANTED-GOOD and a PLANTED-BAD file, both multi-line,
# run through the identical `SAB_BT_AWK` this script uses for real. Ran
# ONCE, before any sabotage row, so a future edit to the awk program that
# reintroduces the per-line blindness (or any other regression) is caught
# before eighty minutes of a real matrix run rather than never, which is
# what "closes a defect no anchor check can see" has to mean for the
# check's OWN correctness and not only for the rows it protects.
_sab_bt_selftest() {
    local good bad out
    good="$(mktemp "$TMPDIR/tmp.XXXXXXXXXX")"; bad="$(mktemp "$TMPDIR/tmp.XXXXXXXXXX")"
    trap 'rm -f "$good" "$bad"' RETURN
    cat > "$good" <<'SELFTEST_GOOD'
SAB_DESC="a multi-line field whose backtick is ESCAPED
right here: \` -- safe, must NOT be flagged"
SELFTEST_GOOD
    cat > "$bad" <<'SELFTEST_BAD'
SAB_DESC="a multi-line field whose backtick is UNESCAPED
right here: ` -- dangerous, MUST be flagged"
SELFTEST_BAD
    out="$(LC_ALL=C awk "$SAB_BT_AWK" "$good")"
    if [ -n "$out" ]; then
        echo "FATAL: the backtick checker's self-test PLANTED-GOOD file was" \
             "flagged (a false positive on an escaped, multi-line backtick):" >&2
        echo "$out" >&2
        exit 2
    fi
    out="$(LC_ALL=C awk "$SAB_BT_AWK" "$bad")"
    if [ -z "$out" ]; then
        echo "FATAL: the backtick checker's self-test PLANTED-BAD file was" \
             "NOT flagged -- the multi-line quote-state machine is broken" \
             "(this is exactly the shape that let S196/S197/S202 land)" >&2
        exit 2
    fi
}
_sab_bt_selftest

# ---- score one suite arm's scraped counts ---------------------------------
#
# THE ONE PLACE A SUITE ARM'S FAILURE COUNT BECOMES A VERDICT BIT (lane
# mechfix, 2026-09-17; the defect is dialimpl_report.md's "pre-existing
# across every arm" finding). Every arm scrapes `p`/`f` out of its own log
# and used to score with `[ "${f:-1}" -gt 0 ] && any_fail=1` -- so a MISSING
# suite log, or one the scrape pulled no number from, DEFAULTED the failure
# count to 1 and the row scored DETECTED as if the plant had been caught.
# The distinguishing evidence (the `ERRfail/?pass`-shaped cell) was printed
# on every such row and nothing read it; S249's first run is the incident
# (its SAB_DOC_FIGURE carries the superseded false-DETECTED reading). A
# detection helper that defaults on missing input fails in the SILENT
# direction: the absence of a count is the ABSENCE OF A MEASUREMENT, and
# the vocabulary for that already exists -- `any_unmeasured` (Frank's S155
# ruling), which the verdict block renders as ANOMALY, with a real
# `any_fail` from another arm still outranking it. A count is synthesized
# in NEITHER direction: a missing log must not read UNDETECTED either,
# which scoring `f=0` would.
#
#   score_arm LOGFILE FCOUNT CELL
#
#   LOGFILE  the arm's own suite log. Missing or EMPTY means the suite left
#            no evidence it ran at all -> cell `NAME:NO-LOG(<file>)`,
#            unmeasured.
#   FCOUNT   the scraped failure count. Non-numeric (usually empty: the log
#            exists but holds no total -- e.g. the suite script itself was
#            absent from the archived tree and bash's error text is the
#            whole log, the S249 incident's exact shape) -> the CELL still
#            renders its documented `ERRfail/?pass` reading, unmeasured.
#   CELL     the pre-rendered results cell (`NAME:...`), pushed verbatim on
#            the healthy path so no arm's cell format moved; NAME (the text
#            before the first `:`) is what `unmeasured_arms` reports.
#
# A FAILURE THE CLEAN TREE SHOWS TOO IS NOT A CATCH (K225): a count above 0 goes
# to clean_verdict, and an arm that is red on the clean tree, or gives no count
# there, is UNMEASURED, named (`NAME(clean-tree-red:N)`), so a row with no other
# catch reads ANOMALY, red.
#
# Called inside run_one's subshell, so the flag/array writes land on that
# row's own copies exactly as the inline spellings did.
#
# A COMPILE FAILURE IS NOT A CATCH (review 2026-10-24 r1 subst, CHK-1). The
# sabotaged compiler itself built (BUILD-FAILED is scored before any arm), so
# a C compiler error in an arm's log is code the arm COMPILED -- an emitted
# artifact or a driver -- failing under the arm's -Werror: S1354 and S1374
# scored DETECTED at "driver build" without one cell running. A failing arm
# whose log carries one (`NOCOMPILE_ERE`, gcc's and clang's `file:L:C: error:`)
# marks the row `any_nocompile`, which the verdict block renders as ANOMALY
# ahead of DETECTED: the plant must compile before its witness can count. A compile
# failure the clean tree's harness run has too is not the plant's.
NOCOMPILE_ERE='[A-Za-z0-9_./-]+\.(c|h|inc):[0-9]+:[0-9]+: (fatal )?error: '

# A RUNNER THAT STOPPED EARLY HAS NO ZERO (K259). A runner that dies part-way (a
# check that no longer builds, a crash, the wall) may leave a sub-check's own
# `checks failed: 0` as the last such line, so a count of 0 is a measurement only
# where the runner ended with status 0. The status is taken where every arm
# already passes: `"${ARMT[@]}"`, which scripts/check_matrix_arm_bounds.py
# requires of each suite an arm runs, so an arm added later cannot miss it.
# `arm_run` empties the record; score_arm reads it. A count above 0 is unchanged:
# the failures were printed.
# A SUITE'S OR THE ARM'S LIMIT THAT FIRED says so in the arm's log with this
# phrase, and score_arm scores such a log unmeasured unless it also holds a
# failure that is not a timeout.
TIMEOUT_PHRASE='(not a verdict on the code)'
arm_bounded() {
    local t0=$SECONDS wall="${MECH_ARM_WALL:-14400}"
    "$TIMEOUT_BIN" "$wall" "$@"
    local rc=$?
    if [ "$rc" -eq 124 ] && [ $((SECONDS - t0)) -ge "${wall%.*}" ]; then
        echo "FAIL: TIMEOUT after $wall s $TIMEOUT_PHRASE: the arm's limit (MECH_ARM_WALL) killed it"
    fi
    [ "$rc" -eq 0 ] || echo "$rc" >> "$work/arm_rc"
    return "$rc"
}
ARMT=(arm_bounded)
arm_run() { : > "$work/arm_rc"; run_arm; }

# timeout_only LOG: LOG says a limit fired and holds no other failing line.
timeout_only() {
    grep -qF "$TIMEOUT_PHRASE" "$1" && ! grep -E '^[[:space:]]*FAIL' "$1" | grep -qvF "$TIMEOUT_PHRASE"
}

# limit_killed LOG: a command of this arm ended with a limit's status (`timeout`'s
# 124; the watchdog's 124 wall, 123 CPU, 122 memory) and LOG holds no failing line
# of its own, so its count says nothing about the code. For every arm: a runner
# need not print TIMEOUT_PHRASE for its own limit to be read as one (r456 F1).
limit_killed() {
    grep -qxE '12[234]' "$work/arm_rc" 2>/dev/null &&
        ! grep -E '^[[:space:]]*FAIL' "$1" | grep -qvF "$TIMEOUT_PHRASE"
}

# arm_stopped: prints `rcN` for the first status of this arm that is not excused.
# The excused ones, each a status the suite gives by design with nothing failed:
#   pc4:1          run on an empty population, whose pinned-size checks always fail
#   framebuffer:3  no ASan: its sections that need none did run and count
arm_stopped() {
    local rc
    [ -s "$work/arm_rc" ] || return 1
    while read -r rc; do
        case "$suite:$rc" in pc4:1|framebuffer:3) continue ;; esac
        echo "rc$rc"
        return 0
    done < "$work/arm_rc"
    return 1
}

score_arm() {
    local log="$1" fc="$2" cell="$3" name="${3%%:*}" cv note stop
    if [ -n "$CLEAN_RUN" ]; then      # clean_arm_run: record, never score
        [ -s "$log" ] || fc="no-count"
        [ "$fc" != 0 ] || ! arm_stopped > /dev/null || fc="no-count"
        ! { [ -s "$log" ] && { timeout_only "$log" || limit_killed "$log"; }; } || fc="timeout"
        printf 'arm\t%s\t%s\n' "$name" "$fc"
        return 0
    fi
    # MECH_FAILS_OUT=DIR keeps each red arm's FAIL lines, each under the last
    # `== ` group header printed before it. Observation only.
    if [ -n "${MECH_FAILS_OUT:-}" ] && [ -n "${SAB_ID:-}" ] && [ -s "$log" ]; then
        awk '/^== /{h=$0} /^[[:space:]]*FAIL/{print h " || " substr($0, 1, 300); if (++n == 3000) exit}' \
            "$log" > "$MECH_FAILS_OUT/$SAB_ID.$name"
    fi
    # ...and the run's own log names the first two, so a row's catch can be read
    # from a run whose files are gone (the cloud's)
    if [ -n "${SAB_ID:-}" ] && [ -s "$log" ]; then
        awk -v p="fail-line ${SAB_ID%%-*} $name:" '/^== /{h=$0} /^[[:space:]]*FAIL/{l=h " || " $0; gsub(/\t/, " ", l); print p, substr(l, 1, 240); if (++n == 2) exit}' \
            "$log" >&2
    fi
    if [ ! -s "$log" ]; then
        suite_bits+=("$name:NO-LOG(${log##*/})")
        any_unmeasured=1
        unmeasured_arms+=("$name:no-log:${log##*/}")
        return 0
    fi
    if timeout_only "$log" || limit_killed "$log"; then
        stop="$(grep -m1 -oE "TIMEOUT after [0-9.]+ s" "$log")"
        stop="${stop:-TIMEOUT, rc$(grep -m1 -xE '12[234]' "$work/arm_rc")} $TIMEOUT_PHRASE"
        suite_bits+=("$cell($stop)")
        any_unmeasured=1
        unmeasured_arms+=("$name:$stop:${log##*/}")
        return 0
    fi
    if ! [ "$fc" -ge 0 ] 2>/dev/null; then
        suite_bits+=("$cell")
        any_unmeasured=1
        unmeasured_arms+=("$name:no-count-scraped:${log##*/}")
        return 0
    fi
    if [ "$fc" -eq 0 ] && stop="$(arm_stopped)"; then
        suite_bits+=("$cell(stopped-$stop)")
        any_unmeasured=1
        unmeasured_arms+=("$name:stopped-$stop:${log##*/}")
        return 0
    fi
    if [ "$fc" -gt 0 ]; then
        # K225: a red counts only where the clean tree passes this arm
        cv="$(clean_verdict "$name" "$log" "$fc")"
        note="${cv#* }"
        [ "$note" = "$cv" ] || cell="$cell$note"
        case "$cv" in
        new*)  any_fail=1 ;;
        base*) fc=0 ;;
        *)     suite_bits+=("$cell")
               any_unmeasured=1
               unmeasured_arms+=("$name$note:${log##*/}")
               red_arms+=("$name$note")
               return 0 ;;
        esac
    fi
    suite_bits+=("$cell")
    # an arm with nothing to show is listed in the summary, whatever the row's verdict (r446 F3)
    [ "$fc" -ne 0 ] || zero_arms+=("$name")
    if [ "$fc" -gt 0 ] && grep -qE "$NOCOMPILE_ERE" "$log" &&
       ! { [ "$suite" = harness ] && grep -qE "$NOCOMPILE_ERE" "$MECH_SCRATCH/_clean/baseline/$(clean_key).log"; }; then
        any_nocompile=1
        nocompile_arms+=("$name:$(grep -m1 -oE "$NOCOMPILE_ERE.{0,60}" "$log")")
    fi
    any_ran=1
}
CLEAN_RUN=""
# Self-tests, every run: the control moves no verdict on a green base, so nothing
# else would notice it going blind. A stub arm runs on a stub plant tree and a stub
# clean tree. It takes its count from a file under each of `$tree`, `$pcrec` and
# `$lib` (three that differ = no count) and prints the tree's `log`, where @T@ is
# the tree as spelled and @P@ with its symlink resolved. The log comes from a stub
# suite run through `"${ARMT[@]}"`, which then runs the tree's `rc` line (how that suite ends).
#   scored SUITE PLANT-COUNT PLANT-LOG CLEAN-COUNT CLEAN-LOG WANT LABEL [PLANT-END [CLEAN-END]]
# WANT: fail, ran, unmeasured, does-not-compile, arms named as not passing.
_clean_arm_selftest() (
    d="$(mktemp -d "$MECH_SCRATCH/armsel.XXXXXX")" || exit 1
    mkdir "$d/real" && ln -s "$d/real" "$d/lnk" || exit 1
    MECH_SCRATCH="$d/lnk" bad=0 SAB_HARNESS_TARGET="" SAB_HARNESS_RXTFLAGS=""
    tree="$MECH_SCRATCH/plant" work="$MECH_SCRATCH/w" CLEAN_TREE="$MECH_SCRATCH/clean"
    pcrec="$tree/build/pcrec" lib="$tree/build/libpcrec.a"
    TIMEOUT_BIN="${TIMEOUT_BIN:-timeout}"
    mkdir -p "$work" "$tree/build" "$CLEAN_TREE/build"
    run_arm() {
        local n
        n="$(cat "$tree/n" "$pcrec" "$lib" | LC_ALL=C sort -u)"
        case "$n" in *$'\n'*) n=mixed ;; esac
        "${ARMT[@]}" bash -c 'sed -e "s|@T@|$1|g" -e "s|@P@|$(cd "$1" && pwd -P)|g" "$1/log"
            . "$1/rc"' stub "$tree" > "$work/harness.log"
        score_arm "$work/harness.log" "$n" "stub:${n}fail"
    }
    stub_tree() {      # ROOT COUNT LOG RC
        printf '%s\n' "$4" > "$1/rc"
        printf '%s\n' "$2" | tee "$1/n" "$1/build/pcrec" > "$1/build/libpcrec.a"
        printf '%b' "$3" > "$1/log"
    }
    check() {          # GOT WANT LABEL
        [ "$1" = "$2" ] && return 0
        echo "FATAL: the clean-tree scoring self-test read '$1', not '$2': $3" >&2
        bad=1
    }
    scored() {
        suite="$1"
        stub_tree "$tree" "$2" "$3" "${8:-exit 0}"
        stub_tree "$CLEAN_TREE" "$4" "$5" "${9:-exit 0}"
        suite_bits=(); unmeasured_arms=(); nocompile_arms=(); red_arms=(); zero_arms=()
        any_fail=0 any_ran=0 any_unmeasured=0 any_nocompile=0
        rm -rf "$MECH_SCRATCH/_clean"
        arm_run
        check "$any_fail$any_ran$any_unmeasured$any_nocompile${#red_arms[@]}" "$6" "$7"
    }
    F='FAIL: stub\n'
    scored plain 2 "$F" 0 "ok\n" 11000 "the clean tree passes the arm"
    check "${zero_arms[*]:-none}" none "an arm that caught is not listed as catching nothing"
    scored plain 0 "ok\n" 0 "ok\n" 01000 "an arm with no failure ran"
    check "${zero_arms[*]:-none}" stub "an arm that caught nothing is listed (r446 F3)"
    scored plain 2 "$F" 1 "$F"    00101 "the clean tree fails the arm less"
    scored plain 2 "$F" 2 "$F"    00101 "the clean tree fails the arm as often"
    scored plain 2 "$F" "" "$F"   00101 "the clean run has no count"
    scored plain 2 "$F" 0 ""      00101 "the clean run left an empty log"
    scored encoding 2 "$F" 1 "$F" 00101 "encoding is an arm like any other"
    scored plain 0 "ok\n" 1 "$F"  01000 "a green arm asks nothing"
    Z='checks failed: 0\n'
    scored plain 0 "$Z" 0 "$Z"     00100 "K259: \`checks failed: 0\` from a suite that exits 1 is not measured" "exit 1"
    scored plain 0 "$Z" 0 "$Z"     01000 "the next arm does not inherit that status"
    scored plain 0 "$Z" 0 "$Z"     00100 "killed by its bound" "exit 124"
    MECH_ARM_WALL=0.2
    scored plain 0 "$Z" 0 "$Z"     00100 "really killed by its bound" "sleep 5"
    T='FAIL: TIMEOUT after 9 s (not a verdict on the code)\n'
    scored plain 1 "$T" 0 "$Z"     00100 "[K292] a red that is only a timeout is not a detection" "exit 1"
    scored plain 2 "$T$F" 0 "$Z"   11000 "[K292] a real failure beside a timeout is one" "exit 1"
    MECH_ARM_WALL=60
    C1='checks failed: 1\n'
    scored plain 1 "$C1" 0 "$Z"    00100 "[K292] a runner's own limit with no phrase is not a detection (r456 F1)" "exit 124"
    scored plain 1 "$C1" 0 "$Z"    00100 "[K292] nor is a watchdog memory kill" "exit 122"
    scored plain 2 "$F" 0 "$Z"     11000 "[K292] a failing line beside a limit status is a detection" "exit 124"
    scored plain 2 "$F" 0 "$Z"     11000 "failures counted before a non-zero end stay a detection" "exit 1"
    scored plain 2 "$F" 0 "$Z"     00101 "the clean run stopped early" "exit 1" "exit 1"
    scored pc4 0 "$Z" 0 "$Z"       01000 "pc4 ends 1 by design" "exit 1"
    scored pc4 0 "$Z" 0 "$Z"       00100 "pc4 excuses no other status" "exit 139"
    scored framebuffer 0 "$Z" 0 "$Z" 01000 "framebuffer ends 3 without ASan" "exit 3"
    A='@T@/t/a.rxt' R='cases passed: 3\ncases failed: 1\n' G='cases passed: 4\ncases failed: 0\n'
    C='x.c:1:2: error: no'
    scored harness 1 "$A:5: x\n$R" 0 "$G" 11000 "harness: the whole target is clean (an included file's failure too)"
    scored harness 1 "$A:5: x\n$R" 0 "cases passed: 0\ncases failed: 0\n" 00101 "harness: the clean run ran no case"
    scored harness 1 "$A:5: x\n$R" "" "" 00101 "harness: the clean run has no summary"
    scored harness 1 "$A:5: x\n$R" 1 "$A:5: y\n$R" 01000 "harness: the same case"
    scored harness 2 "$A:5: x\n$A:9: x\n$R" 1 "$A:5: y\n$R" 11000 "harness: one case more"
    scored harness 1 "$A:9: x\n$R" 1 "$A:5: y\n$R" 11000 "harness: another case"
    scored harness 1 "$A:5: x\n$R" 1 "$A:55: y\n$R" 11000 "harness: a key is not a prefix"
    scored harness 1 "$A:5: x\n$R" 1 "@T@/t/b.rxt:5: y\n$R" 11000 "harness: another file"
    L='@T@/t/a.rxt: HARNESS FAILURE: worker produced no summary\n'
    scored harness 1 "$L$R" 1 "$L$R" 01000 "harness: the same lost worker"
    scored harness 1 "$L$R" 1 "$A:5: y\n$R" 11000 "harness: a lost worker is new"
    scored harness 1 "noise\n$R" 1 "$A:5: y\n$R" 00101 "harness: no key in the plant's log"
    scored harness 1 "$A:5: x\n$R" 1 "noise\n$R" 00101 "harness: no key in the clean log"
    scored harness 1 "$A:1: x: $A:1: y\n$R" 1 "$A:1: x: $A:1: y\n$R" 01000 "harness: a line that quotes a second path"
    scored harness 1 "@P@/t/i.rxtin:4: x\n$R" 1 "@P@/t/i.rxtin:4: x\n$R" 01000 "harness: a path with its symlinks resolved"
    scored harness 1 "PASS $A:3: p\n$A:5: x\n$R" 1 "PASS $A:3: p\n$A:5: x\n$R" 01000 "harness: VERBOSE=1's PASS lines"
    scored harness 2 "$A:5: $C\n$A:9: x\n$R" 1 "$A:5: $C\n$R" 11000 "harness: the clean tree has the compile failure too"
    scored harness 2 "$A:5: $C\n$A:9: x\n$R" 1 "$A:9: x\n$R" 11010 "harness: a compile failure of the plant's own"

    suite=harness SAB_HARNESS_TARGET=t; k="$(clean_key)"
    SAB_HARNESS_RXTFLAGS=-x; [ "$(clean_key)" != "$k" ] || check same differ "harness: the flags are part of the key"
    SAB_HARNESS_RXTFLAGS="" SAB_HARNESS_TARGET=u; [ "$(clean_key)" != "$k" ] || check same differ "harness: the target is part of the key"
    suite=resource SAB_GROUPS=""; k="$(clean_key)"
    SAB_GROUPS="resource:k7"; [ "$(clean_key)" != "$k" ] || check same differ "the groups are part of the key"
    check "$(SAB_GROUPS="compound:G2,lever resource:k7" arm_groups compound)" "G2 lever" "an arm reads its own groups"
    # a group name that is no group FAILS each script that takes the selector
    check "$(COMPOUND_ONLY=nosuch bash "$SCRIPT_DIR/../compound/run_compound_unit.sh" 2>/dev/null | tail -1)" \
        "test-compound: FAIL" "compound refuses an unknown group"
    check "$(RESOURCE_ONLY=nosuch PCREC=/bin/true bash "$SCRIPT_DIR/../resource/run_resource_tests.sh" 2>/dev/null | tail -1)" \
        "checks failed: 1" "resource refuses an unknown group"
    SAB_GROUPS=""
    # what a selected compound run prints at its end, through the reader the arm uses (r446 F1)
    . "$SCRIPT_DIR/../compound/verdict_lines.sh"
    { echo "FAIL: one"; echo "FAIL: two"; compound_verdict_lines "k184 declines" 2 1; } > "$d/sel.log"
    check "$(compound_count "$d/sel.log")" 2 "a selected compound run's failures are read"
    compound_verdict_lines "k184" 1 0 > "$d/sel.log"
    check "$(compound_count "$d/sel.log")" 0 "a selected compound run's pass is read"

    # clean_baseline: one run per key, whoever asks; the dead are taken over; rc 1
    # and a reason where it cannot run or cannot say so.
    base="$MECH_SCRATCH/_clean/baseline"
    once() { echo ran >> "$d/ran.$1"; sleep 0.3; }
    ask() { : >> "$d/ran.$1"; got="$(clean_baseline "$1" once "$1")"; got="$?:${got##*/}:$(grep -c . "$d/ran.$1")"; }
    clean_baseline k once k > "$d/first" & clean_baseline k once k > "$d/second" & wait
    ask k;   check "$got" "0:k.log:1" "three callers, one run"
    sh -c 'echo $$' > "$base/dead.log.lock.0"
    ask dead; check "$got" "0:dead.log:1" "a dead holder is taken over"
    echo "$$" > "$base/live.log.lock.0"
    CLEAN_WAIT=0; ask live; check "${got%%-*}:${got##*:}" "1:waited:0" "the wait for a live holder is bounded"
    mkdir "$base/nolog.log"
    ask nolog; check "$got" "1:log-not-writable:0" "the log cannot be written"
    mkdir "$base/nomark.log.wall.0"
    ask nomark; check "$got" "1:mark-not-writable:1" "the mark cannot be written"
    MECH_SCRATCH="$d/ran.k"
    ask k;   check "$got" "1:no-lock-file:1" "the lock cannot be written"
    check "$(clean_verdict stub "$work/harness.log" 1)" "err (clean-tree:no-lock-file)" "the reason reaches the cell"
    rm -rf "$d"
    exit "$bad"
)

# THE G2PRES ARMS' SCORER (lane s3061fix, 2026-12-15). run_g2_pres.sh's recording driver can SPIN
# under a plant (S3061's wrapped floor did, on the Linux box's passes: no cells line, no summary, the arm
# killed at MECH_ARM_WALL), so the arms bound it (G2P_REC_WALL, default MECH_G2P_REC_WALL=180) and the
# runner NAMES a kill (`RECORDER-WALL:` line). A wall hit is NEVER a detection (a timeout reading as one
# is a weak control, docs/dev/learnings.md §3): the count scored is the driver's own ANSWER fails (the
# `FAIL <tag> site ...` lines it flushed before the wall; none = the arm is UNMEASURED, an ANOMALY).
# Without a wall hit this is score_arm on the runner's summary counts, unchanged.
score_g2pres() {
    local log="$1" name="$2" f p af
    p="$(grep -m1 '^checks passed:' "$log" 2>/dev/null | grep -oE '[0-9]+')"
    f="$(grep -m1 '^checks failed:' "$log" 2>/dev/null | grep -oE '[0-9]+')"
    if [ -s "$log" ] && grep -q '^RECORDER-WALL: ' "$log"; then
        af="$(grep -c '^FAIL [^:]' "$log")"
        if [ "$af" -gt 0 ]; then
            score_arm "$log" "$af" "$name:${af}answerfail/recwall($(grep -c '^RECORDER-WALL: ' "$log"))"
        else
            suite_bits+=("$name:REC-WALL-NO-ANSWER")
            any_unmeasured=1
            unmeasured_arms+=("$name:recorder-wall-no-answer:${log##*/}")
        fi
        return 0
    fi
    score_arm "$log" "$f" "$name:${f:-ERR}fail/${p:-?}pass"
}
# [r181 MATRIX-1] THE ONE WAY AN ARM DECLINES TO RUN. `skip_arm NAME CLASS`
# records the arm, its CLASS and the row cell token `NAME:SKIPPED-CLASS`, so
# the verdict text and the run trailer are built from what actually skipped
# (before this, the git-history arms set `any_skip` without naming
# themselves and the verdict printed an empty "no libpcre2 oracle: " list).
# A skip never calls score_arm: it is no evidence in either direction.
# CLASS is one of:
#   no-oracle       libpcre2 (or its oracle) absent -- the environment
#   no-git-history  the tree has no .git (a mech plant tree is `git archive
#                   | tar -x`) and the gate needs history -- the environment
#   retired         the gate is RETIRED (tests/lib/retired_gate.sh, a
#                   `RETIRED:` banner, exit 3) -- the TREE; it can never run
#                   on this subject, so it is never a detection either
skip_arm() {
    local name="$1" class="$2"
    suite_bits+=("$name:SKIPPED-$class")
    any_skip=1
    skipped_arms+=("$name")
    skipped_cells+=("SKIPPED-$class:$name")
}

# ---- run one sabotage: fresh tree, verify-apply, build, run suites ----

run_one() {
    local sab_path="$1"
    (
        # subshell: SAB_* variables from this sabotage never leak to the next
        SAB_COUNT=1
        SAB_HARNESS_TARGET=""
        SAB_HARNESS_RXTFLAGS=""
        SAB_GROUPS=""
        SAB_DOC_FIGURE=""
        # [DD-14 wave B+C] THE EXPECTATION, CHECKED. Absent means DETECTED --
        # the overwhelmingly common case, and the one a new row should have to
        # do nothing to get. A row that sets UNDETECTED is claiming its
        # sabotage is real and its population cannot see it yet; see this
        # directory's CLAUDE.md, "SAB_EXPECT".
        SAB_EXPECT=""
        # [M6.5.2-FIX] THE OPTIONAL SECOND SITE. Reset here with the rest, so
        # a two-site row cannot leak its extra site into the next row's
        # subshell -- the same reason SAB_COUNT is reset rather than defaulted.
        SAB_FILE2=""
        SAB_BEFORE2=""
        SAB_AFTER2=""
        SAB_COUNT2=1
        # [MECH-REACH 2026-08-25] THE WITNESS'S OWN REACH. See the header
        # block "SAB_REACH / SAB_REACH_POP / SAB_REQUIRE" for the doctrine;
        # reset here with the rest so one row's reach claim cannot leak into
        # the next row's subshell.
        SAB_REACH=""
        SAB_REACH_EXPECT=""
        SAB_REACH_POP=""
        SAB_REQUIRE=""
        SAB_REFUSAL_RE=""
        SAB_EXPECT_REASON=""
        SAB_CATCH_OPTIONAL=""
        SAB_FAMILY=""
        SAB_REACH_FAMILY=""
        # shellcheck disable=SC1090
        source "$sab_path"
        for v in SAB_ID SAB_FILE SAB_SUITES SAB_DESC SAB_BEFORE SAB_AFTER; do
            if [ -z "${!v+x}" ]; then
                echo "FATAL[$(basename "$sab_path")]: $v not set" >&2
                exit 2
            fi
        done
        for w in $SAB_GROUPS; do
            case "$w" in
                compound:?*|resource:?*) case " $SAB_SUITES " in *" ${w%%:*} "*) continue ;; esac ;;
            esac
            echo "FATAL[$(basename "$sab_path")]: SAB_GROUPS word '$w' is not ARM:GROUP,.. for a compound or resource arm in SAB_SUITES" >&2
            exit 2
        done
        # a renamed group or corpus file is refused here, not found by the next run of the row (r446 F5)
        for w in $SAB_GROUPS; do
            gs=tests/compound/run_compound_unit.sh
            [ "${w%%:*}" = compound ] || gs=tests/resource/run_resource_tests.sh
            declared=" $(sed -n 's/^GROUPS_ALL="\(.*\)"$/\1/p' "$ROOT_DIR/$gs") "
            for g in $(SAB_GROUPS="$w" arm_groups "${w%%:*}"); do
                case "$declared" in *" $g "*) continue ;; esac
                echo "FATAL[$(basename "$sab_path")]: SAB_GROUPS names '$g', which is not in GROUPS_ALL of $gs" >&2
                exit 2
            done
        done
        for w in $SAB_HARNESS_TARGET; do
            [ -e "$ROOT_DIR/$w" ] && continue
            echo "FATAL[$(basename "$sab_path")]: SAB_HARNESS_TARGET names '$w', which is not in the tree" >&2
            exit 2
        done
        # A TYPO MUST NOT READ AS "DETECTED". `SAB_EXPECT=UNDETECED` silently
        # falling back to the default would turn a checked claim back into an
        # unchecked one -- which is the exact failure this field exists to fix.
        case "${SAB_EXPECT:-DETECTED}" in
            DETECTED|UNDETECTED|UNREACHED|BUILD-REFUSED|COMPILE-CATCH) ;;
            *)  echo "FATAL[$(basename "$sab_path")]: SAB_EXPECT must be" \
                     "DETECTED, UNDETECTED, UNREACHED, BUILD-REFUSED or COMPILE-CATCH (got '$SAB_EXPECT')" >&2
                exit 2 ;;
        esac
        # [r245 F13] A BUILD-REFUSED row names WHICH guard refuses: the build
        # log must match SAB_REFUSAL_RE (an ERE), else a plant refused by some
        # OTHER error (an implicit declaration, a compiler-version warning
        # turned error) would read DETECTED while its own guard is dead.
        if [ "${SAB_EXPECT:-DETECTED}" = "BUILD-REFUSED" ] && [ -z "$SAB_REFUSAL_RE" ]; then
            echo "FATAL[$(basename "$sab_path")]: SAB_EXPECT=BUILD-REFUSED needs SAB_REFUSAL_RE" \
                 "(the build-log ERE naming the guard that must refuse)" >&2
            exit 2
        fi
        if [ "${SAB_EXPECT:-DETECTED}" != "BUILD-REFUSED" ] && [ -n "$SAB_REFUSAL_RE" ]; then
            echo "FATAL[$(basename "$sab_path")]: SAB_REFUSAL_RE is set but SAB_EXPECT is not BUILD-REFUSED" >&2
            exit 2
        fi
        # ---- [MECH-REACH] THE REACH FIELDS, VALIDATED BEFORE ANYTHING RUNS --
        # Same rule the suite vocabulary and SAB_EXPECT already hold: a field
        # that is half-written must be a FATAL, never a silent fall-back,
        # because falling back turns a checked claim into an unchecked one.
        if [ -n "$SAB_REACH" ] && [ -z "${SAB_REACH_EXPECT//[[:space:]]/}" ]; then
            echo "FATAL[$(basename "$sab_path")]: SAB_REACH set with a blank" \
                 "SAB_REACH_EXPECT -- a reach probe that asserts nothing is" \
                 "not a reach check (tests/reject's blank-expectation rule)" >&2
            exit 2
        fi
        # A probe that cannot fail: it prints, on a miss, a line that holds the
        # expect (matched as a substring). One definition, tests/mech/lib/
        # reach_shape.py, which make test-codegen reads over all rows.
        if [ -n "$SAB_REACH" ] && ! _shape="$(python3 -I "$SCRIPT_DIR/lib/reach_shape.py" --row "$SAB_REACH" "$SAB_REACH_EXPECT")"; then
            echo "FATAL[$(basename "$sab_path")]: a reach probe that cannot fail: ${_shape:-reach_shape.py did not run}" >&2
            exit 2
        fi
        if [ -z "$SAB_REACH" ] && [ -n "$SAB_REACH_EXPECT" ]; then
            echo "FATAL[$(basename "$sab_path")]: SAB_REACH_EXPECT set with no" \
                 "SAB_REACH to produce it" >&2
            exit 2
        fi
        while IFS= read -r popline; do
            [ -n "${popline//[[:space:]]/}" ] || continue
            case "$popline" in
                *"|"*"|"*) ;;
                *)  echo "FATAL[$(basename "$sab_path")]: SAB_REACH_POP entry" \
                         "'$popline' is not FILE|EREGEX|MIN" >&2; exit 2 ;;
            esac
            popmin="${popline##*|}"
            case "$popmin" in
                ''|*[!0-9]*) echo "FATAL[$(basename "$sab_path")]:" \
                    "SAB_REACH_POP entry '$popline' has a non-numeric MIN" >&2
                    exit 2 ;;
            esac
        done <<< "$SAB_REACH_POP"
        # THE INSTRUMENT VOCABULARY IS CLOSED, for the reason the SUITE
        # vocabulary is (R31 C11): a row naming an instrument this driver does
        # not know would be scored as if it had declared nothing, which is the
        # silent version of the thing the field exists to make loud.
        for req in $SAB_REQUIRE; do
            case "$req" in
                asan) ;;
                *)  echo "FATAL[$(basename "$sab_path")]: SAB_REQUIRE names" \
                         "an unknown instrument '$req' (known: asan)" >&2
                    exit 2 ;;
            esac
        done
        if [ "${SAB_EXPECT:-DETECTED}" = "UNREACHED" ]; then
            if [ -z "${SAB_EXPECT_REASON//[[:space:]]/}" ]; then
                echo "FATAL[$(basename "$sab_path")]: SAB_EXPECT=UNREACHED" \
                     "requires a non-blank SAB_EXPECT_REASON -- an expected" \
                     "UNREACHED is a claim, and an unexplained one is the" \
                     "parking space this field exists to refuse" >&2
                exit 2
            fi
            if [ -z "$SAB_REACH" ] && [ -z "${SAB_REACH_POP//[[:space:]]/}" ]; then
                echo "FATAL[$(basename "$sab_path")]: SAB_EXPECT=UNREACHED" \
                     "with no SAB_REACH/SAB_REACH_POP -- nothing in this row" \
                     "can produce that verdict, so the expectation could" \
                     "never be checked" >&2
                exit 2
            fi
        fi

        # [DD-13b.W1.1] AN UNESCAPED BACKTICK IN A DOUBLE-QUOTED FIELD
        # EXECUTES AT SOURCE TIME, and this directory's CLAUDE.md has
        # called that "a defect no anchor check can see" since [M6.5.2].
        # It can now: this IS the check.
        #
        # IT SCANS THE FILE'S TEXT, NOT THE SOURCED VALUE, and that is the
        # whole reason it works. By the time the field is a shell
        # variable, an unescaped backtick has ALREADY been consumed by
        # command substitution and its span REPLACED BY THE OUTPUT — so a
        # value that still contains a backtick is proof the backtick was
        # ESCAPED and therefore safe, and a value that lost one shows
        # nothing at all. The evidence is destroyed by the defect. (A
        # first version of this check tested the value, passed everything
        # that was broken, and flagged six rows that were correct.)
        #
        # The two failure modes differ and only one is loud: if the
        # backticked text is not a command the row DIES and the matrix's
        # "0 rows arrived" FATAL catches it; if it merely prints nothing
        # the row LOADS with that span silently deleted, so a description
        # loses the exact identifier it is about and every verdict still
        # reads normal. Three rows landed that way in this step alone
        # (S196/S197/S202, each losing the one word naming what it
        # sabotages).
        #
        # ONLY UNESCAPED ONES: `\\\`` inside a double-quoted string is a
        # literal backtick and is perfectly safe, which is how most of
        # this directory already writes it.
        #
        # [r46chk finding 2 / chk 2] `SAB_BT_AWK` (defined once, above
        # `run_one`, with its own self-test) IS this check — a
        # quote-state machine over the file's JOINED text, so a field
        # that does not close on the line it opens is no longer invisible
        # to it.
        _sab_bt="$(LC_ALL=C awk "$SAB_BT_AWK" "$sab_path")"
        if [ -n "$_sab_bt" ]; then
            echo "FATAL[$(basename "$sab_path")]: an UNESCAPED backtick in a" \
                 "double-quoted field. In a double-quoted string that is" \
                 "command substitution: it RUNS at source time and the" \
                 "backticked span is replaced by its output — silently" \
                 "deleting it from the field when the command prints" \
                 "nothing, which is how a description loses the very" \
                 "identifier it is about. Use a single quote, or escape it" \
                 "as a backslash-backtick if a literal one is meant." >&2
            echo "$_sab_bt" >&2
            exit 2
        fi
        unset _sab_bt

        # [MECH-REACH] VALIDATE_ONLY: every FATAL above has now been
        # evaluated for this definition. Nothing below this line is a field
        # check, so this is the whole of what the mode can honestly assert --
        # and it says so in the cell rather than printing a verdict-shaped
        # word a reader could mistake for a measurement.
        # [r229 F3] the family vocabulary is a FIELD check: judged here, ahead
        # of the VALIDATE_ONLY exit (MECH_FAMILIES needs no binary).
        for _famv in SAB_FAMILY SAB_REACH_FAMILY; do
            if [ -n "${!_famv}" ]; then
                case "$MECH_FAMILIES" in
                *" ${!_famv} "*) ;;
                *) echo "FATAL[$(basename "$sab_path")]: $_famv '${!_famv}' is no kit family (${MECH_FAMILIES# })" >&2
                   exit 2 ;;
                esac
            fi
        done
        if [ -n "$SAB_REACH_FAMILY" ] && [ "$SAB_REACH_FAMILY" != "$SAB_FAMILY" ]; then
            echo "FATAL[$(basename "$sab_path")]: SAB_REACH_FAMILY '$SAB_REACH_FAMILY' needs SAB_FAMILY to name the same family (got '${SAB_FAMILY}')" >&2
            exit 2
        fi
        if [ "$VALIDATE_ONLY" = "1" ]; then
            printf '%s\t%s\t%s\tNOTHING RUN\tfields-only\tFIELDS OK (definition parses and every field validation passes; NO tree built, NO suite run, NOTHING measured)\n' \
                "$SAB_ID" "$SAB_FILE" "$SAB_DESC"
            exit 0
        fi

        # [N3] THE OTHER-FAMILY SKIP (R-48's note §8.3; r229 F1). The family gate
        # decides DETECTION runs only: a reach probe that reads host-independent
        # text (S4500-S4504's compile of the family's text) runs on EVERY host, in
        # both modes, so a recurring run on another family's host still holds those witnesses. A row
        # whose reach witness is ITSELF host-bound declares SAB_REACH_FAMILY (S4505's
        # needs-suffice cell iterates the host family's levels): only that row's
        # reach is family-gated, and it reads SKIPPED-other-family on another
        # family's host, counted. An unknown family is a FATAL (above).
        fam_skip=0
        if [ -n "$SAB_FAMILY" ] && [ "$SAB_FAMILY" != "$MECH_HOST_FAMILY" ]; then
            fam_skip=1
        fi
        if [ -n "$SAB_REACH_FAMILY" ] && [ "$SAB_REACH_FAMILY" != "$MECH_HOST_FAMILY" ]; then
            printf '%s\t%s\t%s\tNOT-RUN (family)\t%s\tSKIPPED-other-family:%s (host-bound reach witness, row family %s, host %s)\n' \
                "$SAB_ID" "$SAB_FILE" "$SAB_DESC" "family-skip" "$SAB_ID" "$SAB_REACH_FAMILY" "$MECH_HOST_FAMILY"
            exit 0
        fi

        # [MECH-REACHONLY] a row with no probe has nothing to evaluate.
        if [ "$REACH_ONLY" = "1" ] && [ -z "$SAB_REACH" ] \
           && [ -z "${SAB_REACH_POP//[[:space:]]/}" ]; then
            printf '%s\t%s\t%s\tREACH-ONLY\tno-probe\tNO-PROBE (row declares no SAB_REACH/SAB_REACH_POP)\n' \
                "$SAB_ID" "$SAB_FILE" "$SAB_DESC"
            exit 0
        fi

        work="$MECH_SCRATCH/$SAB_ID"
        rm -rf "$work"
        mkdir -p "$work"
        tree="$work/tree"
        mkdir -p "$tree"

        # ===== [MECH-REACH] BEFORE THE SABOTAGE: DOES THE WITNESS REACH? =====
        #
        # Everything in this block runs on the CLEAN tree and BEFORE the
        # sabotage exists, which is the whole point: a row's detector is a
        # WITNESS reaching the sabotaged site, and a witness that stopped
        # reaching it certifies nothing while still scoring `DETECTED` or
        # `UNDETECTED` as if it had measured something. S70 is the worked
        # case -- four escape witnesses expired by BEING IMPLEMENTED and the
        # row went blind from [M6.5.2] until a full matrix scored it
        # UNDETECTED two milestones later, because the "expired claim"
        # doctrine only ever watched UNDETECTED->DETECTED.
        #
        # A row that fails here does NOT build or run its sabotaged tree: the
        # verdict is already known and the minutes are not worth spending on a
        # measurement whose instrument is absent.
        reach_bits=()
        reach_ok=1
        reach_why=""

        # NOTE THE WORDING OF THE ANOMALY SENTENCE BELOW: it must not contain
        # the token `UNDETECTED`. The headline's `undetected` counter is a
        # `grep -c UNDETECTED` over the ROW TEXT, so a verdict that says "never
        # UNDETECTED" counts itself as one -- measured on validation (c),
        # 2026-08-25, which printed `undetected: 1` for a row that was never
        # measured at all. A checker whose subject is its own text is this
        # tree's oldest shape, and it found a new place to live.
        #
        # [b2fix, 2026-09-23] THE SAME TRAP HAS A SECOND SITE: `SAB_DESC`
        # ITSELF, since the trailer's `unreached`/`unexpected`/`anomalies`/
        # `oracle_skipped` counters below are ALSO a `grep -c` over the WHOLE
        # ROW LINE (id/file/edit/suites/results/verdict, tab-joined), not just
        # the verdict column -- found live on S268, whose own `SAB_DESC`
        # prose used the word "UNREACHED" to explain WHY its plant's witness
        # was chosen (a corpus-reachable general form, in place of a
        # bespoke one that would have needed a witness nothing in the tree
        # supplies), which alone inflated the trailer's `unreached` count to
        # 1 on a row whose real verdict was DETECTED with no anomaly. Fixed
        # at S268's own `SAB_DESC` wording rather than at the extraction
        # (the established convention here, this comment's own precedent);
        # any future `SAB_DESC`/`SAB_DOC_FIGURE` must avoid `UNEXPECTED`,
        # `UNDETECTED`, `ANOMALY`, `APPLY-FAILED`, `BUILD-FAILED`, `FATAL`,
        # `SKIPPED-no-oracle`, `UNREACHED` and `NOW REACHED` as prose for the
        # identical reason -- a ROBUST fix would anchor each `grep -c` on the
        # verdict column alone. [admin1007] BUILT: every trailer counter now
        # reads the verdict column only (`vcount`/`vrows` at the trailer), so
        # the prose caution above is no longer load-bearing for the counters;
        # `SELFCHECK_VERDICT_COLUMN=1` proves it with a fake row per verdict
        # word. The wording discipline stays harmless and is kept.
        #
        # (i) THE INSTRUMENT REQUIREMENT, first, because an unsatisfiable
        # instrument makes the reach question moot: nothing measurable follows
        # either way. Frank's ruling 2026-08-25 -- when the run cannot satisfy
        # a declared instrument the verdict is ANOMALY, never UNDETECTED,
        # which would be a claim about the CODE and a false one.
        for req in $SAB_REQUIRE; do
            case "$req" in
            asan)
                [ "$REACH_ONLY" = "1" ] && continue   # reach is independent of the instrument
                printf 'int main(void){return 0;}\n' > "$work/asan_probe.c"
                if "$CC" -O0 -fsanitize=address,undefined \
                        -o "$work/asan_probe" "$work/asan_probe.c" \
                        > "$work/asan_probe.log" 2>&1 \
                   && "$work/asan_probe" >> "$work/asan_probe.log" 2>&1; then
                    reach_bits+=("require:asan-ok")
                else
                    printf '%s\t%s\t%s\tNOT-RUN (instrument absent)\trequire:asan-UNAVAILABLE\tANOMALY (this row DECLARES SAB_REQUIRE=asan and %s cannot build or run -fsanitize=address,undefined -- an absent instrument is the absence of a measurement, never a finding about the code; see %s)\n' \
                        "$SAB_ID" "$SAB_FILE" "$SAB_DESC" "$CC" "$work/asan_probe.log"
                    [ "$KEEP" = "1" ] || rm -rf "$work"
                    exit 0
                fi
                ;;
            esac
        done

        # (ii) THE POPULATION FLOOR. "the target file still holds >= N cells
        # matching REGEX", counted on the CLEAN tree and PRINTED whether it
        # passes or fails (learnings.md SS3: every population-deriving check
        # prints its population count). S155's shape: SAB_HARNESS_TARGET
        # pointed at leftrec.rxt, which had held ZERO `gu` cells since
        # [DD-14.EMPTY] -- a witness FILE whose relevant population went to
        # zero, with nothing anywhere saying so.
        while IFS= read -r popline; do
            [ -n "${popline//[[:space:]]/}" ] || continue
            popmin="${popline##*|}"
            poprest="${popline%|*}"
            popfile="${poprest%%|*}"
            popre="${poprest#*|}"
            if [ ! -f "$CLEAN_TREE/$popfile" ]; then
                reach_bits+=("pop:$popfile:/$popre/=NOFILE(want>=$popmin)")
                reach_ok=0
                reach_why="$reach_why; SAB_REACH_POP names $popfile, which does not exist at HEAD"
                continue
            fi
            popn="$(grep -cE -- "$popre" "$CLEAN_TREE/$popfile" || true)"
            # THE BIT NAMES THE REGEX, not only the file: a row with two
            # floors on ONE file (S70's two witness rows) would otherwise
            # print two identical cells and the reader could not tell which
            # population had moved.
            reach_bits+=("pop:$popfile:/$popre/=$popn(want>=$popmin)")
            if [ "$popn" -lt "$popmin" ]; then
                reach_ok=0
                reach_why="$reach_why; $popfile holds $popn cell(s) matching /$popre/, below the floor of $popmin this row's detector needs"
            fi
        done <<< "$SAB_REACH_POP"

        # (iii) THE WITNESS PROBE. Run in a per-row TEMP DIRECTORY with the
        # clean tree exported as $TREE and its binary as $PCREC, so a probe
        # that writes an output file (`-o out.c`, the reject rows' own shape)
        # cannot write into the shared clean tree -- enforcement by
        # construction rather than by a rule in a comment. stdout AND stderr
        # are captured: every diagnostic in this compiler goes to stderr.
        reach_vacuous=0
        if [ -n "$SAB_REACH" ]; then
            # K37: the probe is the ONE executor of every row's SAB_REACH
            # string, so the bound lives HERE, once, not in 21 row files.
            # 120 s is generous for one or two clean-tree compiles plus a
            # filter; a probe that runs out is exit 124 and scores
            # UNREACHED with "exited 124" in the reason, never a hang
            # (S159's shape: a compiler that loops on a witness pattern
            # would otherwise take the whole matrix with it).
            reach_rc=0
            reach_probe_run "$CLEAN_TREE" "$work/reach" "$work/reach.log" \
                "${SAB_REACH_TIMEOUT:-120}" "$SAB_REACH" || reach_rc=$?
            # ONE REQUIRED STRING PER LINE, and ALL of them must appear.
            # A row's detector is often several witnesses at ONE site (S70:
            # `\Q` and `\R` both reach the escape doorway's epilogue), and
            # asserting one of them would leave the others free to expire
            # exactly the way the four this row started with did.
            reach_expect_check "$work/reach.log" "$SAB_REACH_EXPECT"
            if [ "$reach_missing" -eq 0 ]; then
                reach_bits+=("reach:ok($reach_want/$reach_want)")
                # CAN IT FAIL? the same probe with the two fake compilers
                # (lib/reach_fake.sh). Passing under both is a refusal.
                reach_fake_check "$MECH_SCRATCH/_clean/fake" "$work/fake" \
                    "${SAB_REACH_TIMEOUT:-120}" "$SAB_REACH" "$SAB_REACH_EXPECT"
                case "$fake_verdict" in
                    vacuous) reach_vacuous=1; reach_bits+=("fake:PASSES-BOTH") ;;
                    one) reach_bits+=("fake:note(true=$fake_true,false=$fake_false)") ;;
                    unreached) reach_bits+=("fake:not-reached") ;;
                esac
            else
                reach_bits+=("reach:MISSING($reach_missing/$reach_want)")
                reach_ok=0
                reach_why="$reach_why; the witness probe exited $reach_rc and $reach_missing of its $reach_want expected strings are absent from its output, the first being '$reach_first_missing' -- see $work/reach.log"
            fi
        fi

        # THE SCORING, in both directions, exactly as SAB_EXPECT scores
        # DETECTED/UNDETECTED: an expectation a human maintains in prose is a
        # claim, one the runner checks is a contract. A row that DECLARES its
        # witness dead and is then found to reach is `NOW REACHED` -- the
        # expiry doctrine pointing the other way.
        reach_joined="$(IFS=,; echo "${reach_bits[*]}")"
        # [MECH-REACHONLY] the probes above are all REACH_ONLY wants. Verdict
        # words are chosen so no vcount ERE (UNREACHED|NOW REACHED, UNEXPECTED)
        # reads them: this mode has its own counters at the trailer.
        # A PROBE THAT PASSES WITH A COMPILER THAT COMPILES NOTHING is refused,
        # in every mode: the row is not built or run. An ANOMALY by the
        # trailer's count (unmeasured), with its own verdict word.
        if [ "$reach_vacuous" = 1 ]; then
            printf '%s\t%s\t%s\tNOT-RUN (vacuous probe)\t%s\tVACUOUS-PROBE ANOMALY (the reach probe also passes with a compiler that prints nothing and exits 0, and with one that exits 1, so it never says its witness expired: expect a line only a real compile gives)\n' \
                "$SAB_ID" "$SAB_FILE" "$SAB_DESC" "$reach_joined"
            [ "$KEEP" = "1" ] || rm -rf "$work"
            exit 0
        fi
        if [ "$REACH_ONLY" = "1" ]; then
            if [ "$reach_ok" -eq 0 ]; then
                if [ "${SAB_EXPECT:-DETECTED}" = "UNREACHED" ]; then
                    rv="declared-UNREACHED (${SAB_EXPECT_REASON})"
                else
                    rv="UNREACHED${reach_why}"
                fi
            elif [ "${SAB_EXPECT:-DETECTED}" = "UNREACHED" ]; then
                rv="NOW-REACHED (row declares UNREACHED but the probe is live; flip SAB_EXPECT)"
            else
                rv="REACHED"
            fi
            printf '%s\t%s\t%s\tREACH-ONLY\t%s\t%s\n' \
                "$SAB_ID" "$SAB_FILE" "$SAB_DESC" "$reach_joined" "$rv"
            [ "$KEEP" = "1" ] || rm -rf "$work"
            exit 0
        fi
        if [ "$reach_ok" -eq 0 ]; then
            if [ "${SAB_EXPECT:-DETECTED}" = "UNREACHED" ]; then
                rverdict="UNREACHED (EXPECTED -- $SAB_EXPECT_REASON)"
            else
                rverdict="UNREACHED -- this row's witness no longer reaches the sabotaged site, so it certifies NOTHING until it is re-pointed${reach_why} ***UNEXPECTED***"
            fi
            printf '%s\t%s\t%s\tNOT-RUN (unreached)\t%s\t%s\n' \
                "$SAB_ID" "$SAB_FILE" "$SAB_DESC" "$reach_joined" "$rverdict"
            [ "$KEEP" = "1" ] || rm -rf "$work"
            exit 0
        fi
        if [ "${SAB_EXPECT:-DETECTED}" = "UNREACHED" ]; then
            printf '%s\t%s\t%s\tNOT-RUN (reach re-measured)\t%s\tNOW REACHED -- the witness this row declares dead is live again; re-measure and flip SAB_EXPECT ***UNEXPECTED***\n' \
                "$SAB_ID" "$SAB_FILE" "$SAB_DESC" "$reach_joined"
            [ "$KEEP" = "1" ] || rm -rf "$work"
            exit 0
        fi
        # ===================== end of the reach block ========================

        # [N3] the detection half of the family gate: the reach above has held
        # (a failure there printed UNREACHED and exited); this host cannot run the
        # row's detectors, so the row is a counted SKIP, never UNDETECTED.
        if [ "$fam_skip" = "1" ]; then
            printf '%s\t%s\t%s\tNOT-RUN (family)\t%s\tSKIPPED-other-family:%s (row family %s, host %s; reach probed here)\n' \
                "$SAB_ID" "$SAB_FILE" "$SAB_DESC" "${reach_joined:-family-skip}" "$SAB_ID" "$SAB_FAMILY" "$MECH_HOST_FAMILY"
            [ "$KEEP" = "1" ] || rm -rf "$work"
            exit 0
        fi

        if ! git -C "$ROOT_DIR" archive HEAD | tar -x -C "$tree" 2>"$work/archive.log"; then
            printf '%s\tFATAL\t%s\tgit archive failed, see %s\tNONE\tANOMALY\n' \
                "$SAB_ID" "$SAB_FILE" "$work/archive.log"
            exit 3
        fi

        printf '%s' "$SAB_BEFORE" > "$work/before.txt"
        printf '%s' "$SAB_AFTER"  > "$work/after.txt"
        if ! python3 "$SCRIPT_DIR/lib/replace.py" \
                "$tree/$SAB_FILE" "$work/before.txt" "$work/after.txt" "$SAB_COUNT" \
                > "$work/apply.log" 2>&1; then
            printf '%s\t%s\tAPPLY-FAILED\t-\t-\tANOMALY (anchor drifted from HEAD -- see %s)\n' \
                "$SAB_ID" "$SAB_FILE" "$work/apply.log"
            [ "$KEEP" = "1" ] || rm -rf "$work"
            exit 0
        fi

        # [M6.5.2-FIX] THE OPTIONAL SECOND SITE, and it exists because a
        # ONE-HUNK MUTATION CANNOT FALSIFY A DEFENCE-IN-DEPTH PAIR. S108 is the
        # case that forced it: `rd_shape` declining a backreference body and
        # `pcrec_uniq_iteration`'s Glushkov model declining the same body are
        # INDEPENDENT gates on the same input, so removing either one changes
        # no emitted byte and the row scored UNDETECTED against correct code.
        # Removing BOTH reaches the wall the row was written to test.
        #
        # OPTIONAL BY CONSTRUCTION: 117 of 118 rows set no SAB_FILE2 and take
        # the branch below zero times, so this cannot change what a one-site
        # row means. It is deliberately not a general N-site list -- a row
        # needing three coordinated edits is describing a refactor, not a
        # plausible mistake, and should be several rows or none.
        #
        # SAME APPLIER, SAME LOUDNESS: the second site goes through replace.py
        # like the first, so a drifted second anchor is an ANOMALY rather than
        # a silent no-op, and scripts/m6read_check_sab_anchors.py checks BOTH
        # sites (it reports SITES as well as rows, so a second site that no
        # instrument reads is impossible by construction).
        if [ -n "$SAB_FILE2" ]; then
            for v in SAB_BEFORE2 SAB_AFTER2; do
                if [ -z "${!v}" ]; then
                    printf '%s\t%s\tAPPLY-FAILED\t-\t-\tANOMALY (SAB_FILE2 set but %s empty)\n' \
                        "$SAB_ID" "$SAB_FILE2" "$v"
                    [ "$KEEP" = "1" ] || rm -rf "$work"
                    exit 0
                fi
            done
            printf '%s' "$SAB_BEFORE2" > "$work/before2.txt"
            printf '%s' "$SAB_AFTER2"  > "$work/after2.txt"
            if ! python3 "$SCRIPT_DIR/lib/replace.py" \
                    "$tree/$SAB_FILE2" "$work/before2.txt" "$work/after2.txt" \
                    "$SAB_COUNT2" > "$work/apply2.log" 2>&1; then
                printf '%s\t%s\tAPPLY-FAILED\t-\t-\tANOMALY (second-site anchor drifted from HEAD -- see %s)\n' \
                    "$SAB_ID" "$SAB_FILE2" "$work/apply2.log"
                [ "$KEEP" = "1" ] || rm -rf "$work"
                exit 0
            fi
        fi

        if ! make -C "$tree" -j"$JOBS" all CC="$CC" > "$work/build.log" 2>&1; then
            # [admin1007] SAB_EXPECT=BUILD-REFUSED: the build failing IS the
            # detection (a sabotage that must be refused at compile/link
            # time). Any other expectation keeps the ANOMALY reading -- an
            # unbuildable tree measures nothing.
            if [ "${SAB_EXPECT:-DETECTED}" = "BUILD-REFUSED" ]; then
                if ! grep -Eq -- "$SAB_REFUSAL_RE" "$work/build.log"; then
                    printf '%s\t%s\t%s\t%s\tbuild-refused-other\t**UNDETECTED -- THE BUILD FAILED BUT NOT WITH THE DECLARED GUARD (SAB_REFUSAL_RE=%s; see %s)** ***UNEXPECTED***\n' \
                        "$SAB_ID" "$SAB_FILE" "$SAB_DESC" "$SAB_SUITES" "$SAB_REFUSAL_RE" "$work/build.log"
                    [ "$KEEP" = "1" ] || rm -rf "$work"
                    exit 0
                fi
                printf '%s\t%s\t%s\t%s\tbuild-refused\tDETECTED (build refused by the declared guard, EXPECTED -- see %s)\n' \
                    "$SAB_ID" "$SAB_FILE" "$SAB_DESC" "$SAB_SUITES" "$work/build.log"
                [ "$KEEP" = "1" ] || rm -rf "$work"
                exit 0
            fi
            printf '%s\t%s\t%s\tBUILD-FAILED\t-\tANOMALY (see %s)\n' \
                "$SAB_ID" "$SAB_FILE" "$SAB_DESC" "$work/build.log"
            [ "$KEEP" = "1" ] || rm -rf "$work"
            exit 0
        fi
        if [ "${SAB_EXPECT:-DETECTED}" = "BUILD-REFUSED" ]; then
            # The sabotaged tree BUILT: the refusal this row demands did not
            # happen, so nothing guards the plant. No suite is run -- the
            # row's claim is about the build, not the suites.
            printf '%s\t%s\t%s\t%s\tbuild-ok\t**UNDETECTED -- THE SABOTAGED TREE BUILT (SAB_EXPECT=BUILD-REFUSED wanted a build failure)** ***UNEXPECTED***\n' \
                "$SAB_ID" "$SAB_FILE" "$SAB_DESC" "$SAB_SUITES"
            [ "$KEEP" = "1" ] || rm -rf "$work"
            exit 0
        fi

        pcrec="$tree/build/pcrec"
        lib="$tree/build/libpcrec.a"
        # [MECH-REACH] THE REACH LINE RIDES THE RESULTS CELL. A retrofitted
        # row prints what its witness proved on EVERY run, not only on the
        # run where it fails -- a population count nobody reads on the green
        # runs is how S155's zero went unnoticed for a whole milestone.
        suite_bits=()
        if [ "${#reach_bits[@]}" -gt 0 ]; then
            suite_bits=("${reach_bits[@]}")
        fi
        any_fail=0
        any_ran=0
        any_skip=0      # an assigned suite could not run for want of an ORACLE
        skipped_arms=() # ...and WHICH ones, so the verdict can name them
        skipped_cells=() # ...and their CLASS (skip_arm), `SKIPPED-<class>:<arm>`
        any_anom=0      # a check binary would not build in the sabotaged tree
        # [srMech 2026-08-25, Frank's ruling on S155] AN ARM THAT COULD NOT
        # PERFORM ITS MEASUREMENT, as distinct from one that measured and saw
        # nothing. `any_skip` above is the ORACLE version of this (libpcre2
        # absent); this is the INSTRUMENT version, and it exists because
        # S155's only detector is an ASan build. Where an arm sets this, "zero
        # checks failed" is the ABSENCE of a result and must never be printed
        # as `UNDETECTED` -- which would be a claim about the CODE, and a
        # false one. Set by an arm, read once in the verdict block below;
        # nothing else in this file sets it today, so no existing row's
        # verdict moves.
        any_unmeasured=0
        unmeasured_arms=()  # ...and WHICH, so the verdict can name them
        any_nocompile=0     # an arm's log shows compiled code failing (CHK-1)
        nocompile_arms=()
        red_arms=()         # arms the CLEAN tree does not pass (K225), for the verdict
        zero_arms=()        # arms that ran and caught nothing, for the summary (r446 F3)

        # run_arm: the arm `$suite` on the tree `$tree` (`$pcrec`, `$lib`), its logs in
        # `$work`; clean_arm_run runs the same text on the clean tree, so an arm
        # reads those names and never a row's own path. (The indentation is read:
        # scripts/m6read_check_sab_anchors.py ARM_BLOCK.)
        run_arm() {
            case "$suite" in
            codegen)
                PCREC="$pcrec" CC="$CC" "${ARMT[@]}" bash "$tree/tests/codegen/run_codegen_tests.sh" \
                    > "$work/codegen.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/codegen.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/codegen.log" | grep -oE '[0-9]+')"
                score_arm "$work/codegen.log" "$f" "codegen:${f:-ERR}fail/${p:-?}pass"
                ;;
            offsetskip)
                # [OPT-K] tests/codegen/run_offset_skip.sh — the offset-k
                # candidate-start skip held to the ARTIFACT. Its own arm rather
                # than `codegen`, for `vmidentity`'s reason one directory over:
                # what it guards (the form is SELECTED on the patterns it was
                # measured on, and NOT on the ones it was measured not to pay
                # for) is orthogonal to every optimization-present check in
                # run_codegen_tests.sh, and a sabotage of one should not be
                # reported as a sabotage of the other.
                #
                # ITS `corpus` ARM IS EXPECTED GREEN ON ONE OF ITS OWN ROWS.
                # S187 stops the selection firing and every answer in the tree
                # stays right — that is the failure mode the arm exists for,
                # so a row scoring `offsetskip:Nfail` with `corpus:0fail` is
                # this arm working, not a half-detection.
                PCREC="$pcrec" CC="$CC" "${ARMT[@]}" bash "$tree/tests/codegen/run_offset_skip.sh" \
                    > "$work/offsetskip.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/offsetskip.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/offsetskip.log" | grep -oE '[0-9]+')"
                score_arm "$work/offsetskip.log" "$f" "offsetskip:${f:-ERR}fail/${p:-?}pass"
                ;;
            clsfold)
                # [FORM-CHAR] tests/codegen/run_cls_fold_agreement.sh — the
                # VM class-fold shape (emit_vm.c's vm_cls_shape/vm_cls_test)
                # tied to src/core/fold.c's real table. Its own arm for
                # `offsetskip`'s reason: what it guards (the emitted FOLD
                # compare's own constant, and the recognizer's population
                # against fold.c) is orthogonal to every check in
                # run_codegen_tests.sh and to tests/base/cls_fold.rxt's own
                # S228 detector, which reaches only the RECOGNIZER's
                # conjuncts and never the emitted compare's own constant.
                PCREC="$pcrec" CC="$CC" "${ARMT[@]}" bash "$tree/tests/codegen/run_cls_fold_agreement.sh" \
                    > "$work/clsfold.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/clsfold.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/clsfold.log" | grep -oE '[0-9]+')"
                score_arm "$work/clsfold.log" "$f" "clsfold:${f:-ERR}fail/${p:-?}pass"
                ;;
            anchoredmatch)
                # [ENG-ABS] tests/codegen/run_anchored_match.sh — the anchored
                # match-here FORM held to the artifact. Its own arm for the
                # reason `offsetskip` gives one line up.
                PCREC="$pcrec" CC="$CC" PROCS="$INNER_PROCS" "${ARMT[@]}" bash "$tree/tests/codegen/run_anchored_match.sh" \
                    > "$work/anchoredmatch.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/anchoredmatch.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/anchoredmatch.log" | grep -oE '[0-9]+')"
                score_arm "$work/anchoredmatch.log" "$f" "anchoredmatch:${f:-ERR}fail/${p:-?}pass"
                ;;
            searchpinned)
                # [OPT-5] STEP 2 tests/codegen/run_search_pinned.sh — the
                # START-PINNED SEARCH held to the artifact AND its two
                # behavioural claims. Its own arm for `offsetskip`'s reason
                # two arms up, and with the same consequence: A ROW ON THIS
                # ARM MAY LEGITIMATELY SCORE `corpus:0fail`. The corpus drives
                # `<prefix>_search` at startpos 0 almost everywhere, so the
                # absolute-offset trap (writing 0 instead of search_from) is
                # invisible to it — that is what §10's own driver, which
                # sweeps every startpos and reads caps[0][0] explicitly,
                # exists for. A row scoring `searchpinned:Nfail` with
                # `corpus:0fail` is this arm working, not a half-detection.
                PCREC="$pcrec" CC="$CC" PROCS="$INNER_PROCS" "${ARMT[@]}" bash "$tree/tests/codegen/run_search_pinned.sh" \
                    > "$work/searchpinned.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/searchpinned.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/searchpinned.log" | grep -oE '[0-9]+')"
                score_arm "$work/searchpinned.log" "$f" "searchpinned:${f:-ERR}fail/${p:-?}pass"
                ;;
            tunedial)
                # [OPT-DIAL] tests/codegen/run_tune_dial.sh — the dial's
                # MECHANISM-STATE CROSS-CHECK, plus the stamp, the position-0
                # no-op, the nesting and K59. ITS OWN ARM rather than
                # `codegen`, for the reason `searchpinned` and `vmframeless`
                # are split from each other and from it: what it guards is a
                # POLICY TABLE, which is orthogonal to every emitter property
                # those two check. REGISTERED BEFORE THE ROWS THAT NAME IT
                # (S249-S251), per R31 C11.
                #
                # A ROW ON THIS ARM SCORES `corpus:0fail` BY CONSTRUCTION, and
                # that is the arm working rather than a half-detection. Every
                # switch the dial moves is independently answer-preserving —
                # that is the allowlist's whole point — so a miswired policy
                # table changes no answer anywhere in the tree, at any
                # position, ever. If a row here ever DOES move the corpus, the
                # dial has stopped being answer-identical and that is a
                # different and larger finding than the row was written for.
                PCREC="$pcrec" CC="$CC" "${ARMT[@]}" bash "$tree/tests/codegen/run_tune_dial.sh" \
                    > "$work/tunedial.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/tunedial.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/tunedial.log" | grep -oE '[0-9]+')"
                score_arm "$work/tunedial.log" "$f" "tunedial:${f:-ERR}fail/${p:-?}pass"
                ;;
            tieredentry)
                # [OPT-1] tests/codegen/run_tiered_entry.sh — the two-tier
                # default entry: each tiered entry's shape against the
                # stamps, and where the fast tier gives up.
                PCREC="$pcrec" CC="$CC" "${ARMT[@]}" bash "$tree/tests/codegen/run_tiered_entry.sh" \
                    > "$work/tieredentry.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/tieredentry.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/tieredentry.log" | grep -oE '[0-9]+')"
                score_arm "$work/tieredentry.log" "$f" "tieredentry:${f:-ERR}fail/${p:-?}pass"
                ;;
            prechecks)
                # [OPTLOOP.1] batch 1 (D119)
                # tests/codegen/run_prechecks.sh — the three WHOLE-WINDOW
                # PRE-CHECKS (`<PREFIX>_VM_START`, `<PREFIX>_END_WINDOW`,
                # `<PREFIX>_REQ_BYTE`) held to the emitted text rather than to
                # the predicates that wrote them — plus, since
                # [OPT-REQPOS] tier 2b and [OPT-PRECHECK-ADMIT],
                # `<PREFIX>_REQ_RUN` and `<PREFIX>_REQ_WHY`. ITS OWN ARM rather than
                # `codegen`, for `vmframeless`'s reason: what it guards is one
                # ANALYSIS above both engines, orthogonal to every emitter
                # property the other arms check.
                #
                # A ROW ON THIS ARM MAY LEGITIMATELY SCORE `corpus:0fail`, and
                # for TWO of the three mechanisms it MUST. [OPT-ANCHOR-VM]'s
                # bound removes only attempts the artifact would have run and
                # FAILED, so a plant that emits the unbounded form changes run
                # TIME and no answer anywhere; [OPT-REQBYTE]'s pre-check, left
                # in its sound sense, likewise. This arm is their only
                # detector, which is stated in each row's own SAB_DESC rather
                # than inferred from a green corpus. [OPT-ENDWIN] is the
                # exception and is answer-detectable as well.
                #
                # [OPT-PRECHECK-ADMIT]'s TWO ROWS (S269, S270) MAKE THAT
                # STRONGER RATHER THAN REPEATING IT: their plants remove an
                # ADMISSION rule, so the compiler they produce is CORRECT and
                # merely slower on a population the bench measured. There is no
                # plant of either rule that any corpus can see in either
                # direction, so `corpus:0fail` is not a tolerated outcome there
                # but the PREDICTED one, and this arm is the whole detector.
                #
                # REGISTERED BEFORE THE ROWS THAT NAME IT (R31 C11): this
                # vocabulary is CLOSED, and a row naming a word that does not
                # exist yet scores UNKNOWN-SUITE rather than "not detected".
                PCREC="$pcrec" CC="$CC" "${ARMT[@]}" bash "$tree/tests/codegen/run_prechecks.sh" \
                    > "$work/prechecks.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/prechecks.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/prechecks.log" | grep -oE '[0-9]+')"
                score_arm "$work/prechecks.log" "$f" "prechecks:${f:-ERR}fail/${p:-?}pass"
                ;;
            vars)
                # [VAR] M10 — module `vars`' own arm:
                # tests/vars/run_vars_tests.sh, which is the corpus AND the
                # quotemeta-splice oracle in one section.
                #
                # ITS OWN ARM rather than `harness`, and for `prechecks`'
                # reason one construct over: what it guards is a MODULE's
                # whole surface (the emit arm, the two seam entries, the
                # once-per-call resolution, the five operators) and the
                # ORACLE beside it, not an emitter property the other arms
                # already cover. The `harness` arm would run the corpus and
                # silently skip the oracle, which is the half that says the
                # corpus's own expectations are right.
                #
                # REGISTERED BEFORE THE ROWS THAT NAME IT (R31 C11): this
                # vocabulary is CLOSED, and a row naming a word that does
                # not exist yet scores UNKNOWN-SUITE rather than "not
                # detected".
                PCREC="$pcrec" CC="$CC" "${ARMT[@]}" bash "$tree/tests/vars/run_vars_tests.sh" \
                    > "$work/vars.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/vars.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/vars.log" | grep -oE '[0-9]+')"
                score_arm "$work/vars.log" "$f" "vars:${f:-ERR}fail/${p:-?}pass"
                ;;
            definitions)
                # r308 F3: tests/definitions/run_definitions_tests.sh.
                PCREC="$pcrec" CC="$CC" "${ARMT[@]}" bash "$tree/tests/definitions/run_definitions_tests.sh" \
                    > "$work/definitions.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/definitions.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/definitions.log" | grep -oE '[0-9]+')"
                score_arm "$work/definitions.log" "$f" "definitions:${f:-ERR}fail/${p:-?}pass"
                ;;
            boolops)
                # [CHECKERS] U7b — tests/bool_ops/run_bool_ops_tests.sh.
                PCREC="$pcrec" CC="$CC" "${ARMT[@]}" bash "$tree/tests/bool_ops/run_bool_ops_tests.sh" \
                    > "$work/boolops.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/boolops.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/boolops.log" | grep -oE '[0-9]+')"
                # [r300 F5] no libpcre2: the families were not compared, so
                # "nothing failed" is no verdict; a red from the parts that
                # need no oracle still is one, so the clean run records its count.
                if [ "$f" = 0 ] && [ -z "$CLEAN_RUN" ] && grep -q '^SKIP:' "$work/boolops.log"; then
                    skip_arm boolops no-oracle
                else
                    score_arm "$work/boolops.log" "$f" "boolops:${f:-ERR}fail/${p:-?}pass"
                fi
                ;;
            mixed)
                # [FEATURE-MIX] tests/mixed/run_mixed_tests.sh.
                PCREC="$pcrec" CC="$CC" "${ARMT[@]}" bash "$tree/tests/mixed/run_mixed_tests.sh" \
                    > "$work/mixed.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/mixed.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/mixed.log" | grep -oE '[0-9]+')"
                score_arm "$work/mixed.log" "$f" "mixed:${f:-ERR}fail/${p:-?}pass"
                ;;
            factproof)
                # [FACT-PROOF] tests/factproof/run_fact_proof.sh.
                PCREC="$pcrec" CC="$CC" "${ARMT[@]}" bash "$tree/tests/factproof/run_fact_proof.sh" \
                    > "$work/factproof.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/factproof.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/factproof.log" | grep -oE '[0-9]+')"
                score_arm "$work/factproof.log" "$f" "factproof:${f:-ERR}fail/${p:-?}pass"
                ;;
            callouts)
                # [INLINE-C] stage 1b — module `callouts`' own arm:
                # tests/callouts/run_callouts_tests.sh (the corpus, its
                # libpcre2 oracle, the generated differential, the driver
                # checks, the class table, the refusals), `vars`' shape. The
                # generated population is cut to 300 (floor 250) here: one
                # run per row, and a row's witness is a named check, not the
                # population's tail.
                CALLOUT_GEN_N=300 CALLOUT_GEN_FLOOR=250 \
                PCREC="$pcrec" CC="$CC" "${ARMT[@]}" bash "$tree/tests/callouts/run_callouts_tests.sh" \
                    > "$work/callouts.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/callouts.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/callouts.log" | grep -oE '[0-9]+')"
                score_arm "$work/callouts.log" "$f" "callouts:${f:-ERR}fail/${p:-?}pass"
                ;;
            landwalk)
                # [LANDWALK] stage 1 tests/codegen/run_landmark_walk.sh — see
                # the vocabulary entry above.
                PCREC="$pcrec" CC="$CC" TMPDIR="$work" \
                    "${ARMT[@]}" bash "$tree/tests/codegen/run_landmark_walk.sh" > "$work/landwalk.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/landwalk.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/landwalk.log" | grep -oE '[0-9]+')"
                score_arm "$work/landwalk.log" "$f" "landwalk:${f:-ERR}fail/${p:-?}pass"
                ;;
            code)
                # [INLINE-C] stage 2 — module `code-c`'s own arm:
                # tests/code/run_code_tests.sh, `callouts`' shape.
                PCREC="$pcrec" CC="$CC" "${ARMT[@]}" bash "$tree/tests/code/run_code_tests.sh" \
                    > "$work/code.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/code.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/code.log" | grep -oE '[0-9]+')"
                score_arm "$work/code.log" "$f" "code:${f:-ERR}fail/${p:-?}pass"
                ;;
            vmframeless)
                # [OPT-VMFL] STEP 0 (r51fix item 3)
                # tests/codegen/run_vm_frameless.sh — `<PREFIX>_VM_FRAMELESS`
                # held to the VM program's own `goto *` count rather than to
                # the bool that wrote it. ITS OWN ARM rather than
                # `searchpinned` or `codegen`, for the same reason those two
                # are split from each other: what it guards (the stamp
                # agreeing with the emitted dispatch) is orthogonal to both.
                # REGISTERED BEFORE THE ROWS THAT NAME IT (S224-S226), per
                # R31 C11. A ROW ON THIS ARM MAY LEGITIMATELY SCORE
                # `corpus:0fail`: the stamp is a fact a bench or a dlopen
                # consumer reads, not a verdict `<prefix>_search` returns, so
                # a red `vmframeless` beside a green corpus is this arm
                # working, `searchpinned`'s own S222 shape one construct over.
                #
                # REGISTERED BEFORE THE ROWS THAT NAME IT (R31 C11): this
                # vocabulary is CLOSED, and a row naming a word that does not
                # exist yet scores UNKNOWN-SUITE rather than "not detected".
                PCREC="$pcrec" PROCS="$INNER_PROCS" "${ARMT[@]}" bash "$tree/tests/codegen/run_vm_frameless.sh" \
                    > "$work/vmframeless.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/vmframeless.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/vmframeless.log" | grep -oE '[0-9]+')"
                score_arm "$work/vmframeless.log" "$f" "vmframeless:${f:-ERR}fail/${p:-?}pass"
                ;;
            scanedge)
                # [OPT-EDGE] STEP 1.1
                # tests/codegen/run_scan_edge_census.sh — precondition (8)'s
                # population, and the loop's ONE PER-SEARCH entry dispatch.
                # ITS OWN ARM rather than `codegen`, for `vmframeless`'s
                # reason one row up: what it guards is the emitted ENTRY TEST
                # agreeing with the pass's decision about which states are
                # heads, which is orthogonal to every stamp check in that
                # group.
                #
                # A ROW ON THIS ARM SCORES `corpus:Nfail` TOO, and that is the
                # difference from `vmframeless`: the entry dispatch is not an
                # observability fact, it is where the walk goes, so a defect
                # here is a LOST MATCH. A row scoring `scanedge:Nfail` beside
                # `corpus:0fail` means the corpus has no subject that seeds
                # onto a head at a position a match can start at — which is
                # true of the `\b\w+\b` family and false of `foo\B`, and is
                # exactly why this arm exists rather than trusting the corpus.
                #
                # REGISTERED BEFORE THE ROW THAT NAMES IT (S227), per R31 C11:
                # this vocabulary is CLOSED, and a row naming a word that does
                # not exist yet scores UNKNOWN-SUITE rather than "not
                # detected".
                PCREC="$pcrec" "${ARMT[@]}" bash "$tree/tests/codegen/run_scan_edge_census.sh" \
                    > "$work/scanedge.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/scanedge.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/scanedge.log" | grep -oE '[0-9]+')"
                score_arm "$work/scanedge.log" "$f" "scanedge:${f:-ERR}fail/${p:-?}pass"
                ;;
            anchdiff)
                # [ENG-ABS] tests/anchored/run_anchored_diff.sh — the ANSWER
                # half, and the arm whose absence would make an entire class of
                # defect invisible. MEASURED at S189: nothing else in this tree
                # goes red when `<prefix>_match` reports the wrong LENGTH,
                # because the corpus drives `<prefix>_search` and every
                # structural check reads the artifact's shape.
                #
                # ITS `harness` AND `anchoredmatch` ARMS ARE EXPECTED GREEN ON
                # ITS OWN ROW. A row scoring `anchdiff:Nfail` with
                # `corpus:0fail` is this arm working, not a half-detection.
                PCREC="$pcrec" CC="$CC" PROCS="$INNER_PROCS" "${ARMT[@]}" bash "$tree/tests/anchored/run_anchored_diff.sh" \
                    > "$work/anchdiff.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/anchdiff.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/anchdiff.log" | grep -oE '[0-9]+')"
                score_arm "$work/anchdiff.log" "$f" "anchdiff:${f:-ERR}fail/${p:-?}pass"
                ;;
            matchhere)
                # [K243] tests/anchored/run_match_here.sh, its generated
                # splits only: match-here at every position against libpcre2.
                # `anchdiff` reads the unwrapped form alone; this arm reads
                # the split compound's entries and the search-filter's.
                PCREC="$pcrec" CC="$CC" JOBS="$INNER_PROCS" ONLY=splits "${ARMT[@]}" \
                    bash "$tree/tests/anchored/run_match_here.sh" > "$work/matchhere.log" 2>&1
                case "$(grep -m1 -E '^(PASS|FAIL): match-here at every position: ' "$work/matchhere.log")" in
                    PASS:*) f=0 ;;
                    FAIL:*) f="$(grep -c '^FAIL: match-here: ' "$work/matchhere.log")"
                            [ "$f" -gt 0 ] || f=1 ;;
                    *) f="" ;;
                esac
                score_arm "$work/matchhere.log" "$f" "matchhere:${f:-ERR}fail"
                ;;
            sizeterm)
                # [ART-SIZE] tests/codegen/run_size_term.sh — the size term's
                # structural check, and the ONLY instrument in this tree that
                # can be red for a WRONG K. `K` is the counter rung's chunking
                # factor and nothing else, so an artifact built at the wrong K
                # answers every subject correctly: no oracle, no differential
                # and no identity gate anywhere can see a selection defect.
                # Its own arm rather than `codegen`, for the reason
                # `offsetskip` gives above and with the same consequence —
                # A ROW ON THIS ARM IS EXPECTED TO SCORE `corpus:0fail`
                # (S191, S192). That is the arm working, not a half-detection.
                #
                # §5 of the script BUILDS A SECOND COMPILER with lowered
                # constants, because `cap-rescue`'s natural population is zero
                # and the CLI overrides are raise-only; that cell is the only
                # witness in the tree to the materiality bar declining at all
                # (S192). It costs one -O1 build of src/ per invocation.
                PCREC="$pcrec" CC="$CC" "${ARMT[@]}" bash "$tree/tests/codegen/run_size_term.sh" \
                    > "$work/sizeterm.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/sizeterm.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/sizeterm.log" | grep -oE '[0-9]+')"
                score_arm "$work/sizeterm.log" "$f" "sizeterm:${f:-ERR}fail/${p:-?}pass"
                ;;
            pfcollapse)
                # [OPT-4]/[OPT-4.1] tests/codegen/run_prefilter_collapse.sh —
                # the count-collapsed hybrid prefilter and the nullability
                # gate on its rescue, held to the ARTIFACT.
                #
                # ITS OWN ARM, for `sizeterm`'s reason in its strongest form:
                # the axis is ANSWER-IDENTITY-PRESERVING BY CONSTRUCTION (D46
                # — the prefilter is a FILTER, and a superset filter changes
                # no answer), so the whole `.rxt` corpus, both oracles, every
                # differential and `make test-axes` are green whether the
                # collapse fires, does not fire, or fires where pcrec-bench
                # MEASURED it costing 1.2-9.9x. **A ROW ON THIS ARM IS
                # EXPECTED TO SCORE `corpus:0fail`**; that is the arm working.
                #
                # THE SCRAPE IS THIS SCRIPT'S OWN TRAILER FORMAT, not the
                # `^checks passed:` shape every arm above uses — it prints
                # `prefilter-collapse: N passed, M failed`. Reading it with the
                # common pattern would leave both numbers empty and score
                # `ERRfail/?pass`, which is an ANOMALY the row's author would
                # have to diagnose from a log.
                PCREC="$pcrec" CC="$CC" "${ARMT[@]}" bash "$tree/tests/codegen/run_prefilter_collapse.sh" \
                    > "$work/pfcollapse.log" 2>&1
                p="$(grep -m1 '^prefilter-collapse:' "$work/pfcollapse.log" | grep -oE '[0-9]+ passed' | grep -oE '[0-9]+')"
                f="$(grep -m1 '^prefilter-collapse:' "$work/pfcollapse.log" | grep -oE '[0-9]+ failed' | grep -oE '[0-9]+')"
                score_arm "$work/pfcollapse.log" "$f" "pfcollapse:${f:-ERR}fail/${p:-?}pass"
                ;;
            resource)
                # [M4.7b]/[ART-SIZE] tests/resource/run_resource_tests.sh —
                # the K7 budget pins AND (§1b) the emitted-size caps' REFUSAL
                # contract. Not foldable into `harness` for the reason the
                # script's own header gives: its assertions are about what
                # compiling a pattern COSTS and whether it is REFUSED, which no
                # `.rxt` block can express — to the harness a SIGKILL and a
                # `perr` are indistinguishable. It is the only arm that asserts
                # the cap's TRUE side (an over-cap pattern refused, and
                # re-accepted when the raise-only override is raised past it),
                # which is what S193 scores against.
                PCREC="$pcrec" RESOURCE_ONLY="$(arm_groups resource)" \
                    "${ARMT[@]}" bash "$tree/tests/resource/run_resource_tests.sh" \
                    > "$work/resource.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/resource.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/resource.log" | grep -oE '[0-9]+')"
                score_arm "$work/resource.log" "$f" "resource:${f:-ERR}fail/${p:-?}pass"
                ;;
            trie)
                PCREC="$pcrec" CC="$CC" "${ARMT[@]}" bash "$tree/tests/codegen/run_trie_identity.sh" \
                    > "$work/trie.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/trie.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/trie.log" | grep -oE '[0-9]+')"
                score_arm "$work/trie.log" "$f" "trie:${f:-ERR}fail/${p:-?}pass"
                ;;
            vmidentity)
                # [M4.5b] the §5.4 zero-regression gate. A separate arm from
                # `codegen` on purpose: the property it guards (a capture-free
                # pattern's emitted bytes do not move) is orthogonal to every
                # optimization-present check in that script, and a sabotage of
                # one should not be reported as coverage by the other.
                PCREC="$pcrec" "${ARMT[@]}" bash "$tree/tests/codegen/run_vm_identity.sh" \
                    > "$work/vmidentity.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/vmidentity.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/vmidentity.log" | grep -oE '[0-9]+')"
                score_arm "$work/vmidentity.log" "$f" "vmid:${f:-ERR}fail/${p:-?}pass"
                ;;
            endvaridentity)
                # [M6.2 wave A] the `\z`-free byte-identity gate. Its own arm
                # rather than `codegen` or `trie`, for the reason vmidentity is
                # its own: what it guards — that adding a THIRD closure view
                # moved no byte of any pattern that does not use it — is
                # orthogonal to every optimization-present check in
                # run_codegen_tests.sh and to the trie's own equivalence, and a
                # sabotage of one must not be reported as coverage by another.
                PCREC="$pcrec" CC="$CC" "${ARMT[@]}" bash "$tree/tests/codegen/run_endvar_identity.sh" \
                    > "$work/endvaridentity.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/endvaridentity.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/endvaridentity.log" | grep -oE '[0-9]+')"
                score_arm "$work/endvaridentity.log" "$f" "endvarid:${f:-ERR}fail/${p:-?}pass"
                ;;
            wordctxidentity)
                # [M6.2 wave B] the `\b`-free byte-identity gate. Its own arm
                # rather than `endvaridentity`, for exactly the reason that one
                # is not `codegen`: the two guard DIFFERENT constructions (a
                # third POSITION view against `\z`, a CLASS view plus an
                # alphabet refinement plus three start states against `\b`),
                # they use different reference knobs, and a sabotage of one
                # must not be reported as coverage by the other.
                PCREC="$pcrec" CC="$CC" "${ARMT[@]}" bash "$tree/tests/codegen/run_wordctx_identity.sh" \
                    > "$work/wordctxidentity.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/wordctxidentity.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/wordctxidentity.log" | grep -oE '[0-9]+')"
                score_arm "$work/wordctxidentity.log" "$f" "wordctxid:${f:-ERR}fail/${p:-?}pass"
                ;;
            mlinediff)
                # [M6.2 wave C] the `(?m)$`-family differential against
                # libpcre2 and python3 `re`. Its own arm because it is the only
                # instrument in the tree that sweeps a generated subject space
                # over patterns with a LIVE prefilter and LIVE skip states —
                # the population §3.6.1 names as the one the scan-avoidance
                # cure can actually break, and the one D11's own 53-divergence
                # history is about. A `.rxt` corpus pins chosen cells; this
                # sweeps.
                PCREC="$pcrec" CC="$CC" "${ARMT[@]}" bash "$tree/tests/assertions/run_mline_diff.sh" \
                    > "$work/mlinediff.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/mlinediff.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/mlinediff.log" | grep -oE '[0-9]+')"
                score_arm "$work/mlinediff.log" "$f" "mlinediff:${f:-ERR}fail/${p:-?}pass"
                ;;
            gstartidentity)
                # [M6.2 wave D] the `\G`-free byte-identity gate. Its own arm
                # rather than any of the three above, on the rule those three
                # already apply to each other: they guard DIFFERENT
                # constructions against DIFFERENT reference knobs. Wave D's is
                # the one that has to survive a FOURTH branch being inserted
                # ahead of the ENG_ATTEMPT start dispatch's existing three, and
                # a sabotage of one must not be reported as coverage by
                # another.
                PCREC="$pcrec" CC="$CC" "${ARMT[@]}" bash "$tree/tests/codegen/run_gstart_identity.sh" \
                    > "$work/gstartidentity.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/gstartidentity.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/gstartidentity.log" | grep -oE '[0-9]+')"
                score_arm "$work/gstartidentity.log" "$f" "gstartid:${f:-ERR}fail/${p:-?}pass"
                ;;
            gstartdiff)
                # [M6.2 wave D] `\G`'s behavioural instrument. Its own arm
                # because it is the only one in the tree that drives
                # docs/spec/match_api.md §3.1's FIND-ALL LOOP against libpcre2
                # driven through the same loop, and the only one that compares
                # the two ENTRIES of one artifact — neither of which any `.rxt`
                # corpus or byte-identity gate can express.
                PCREC="$pcrec" CC="$CC" "${ARMT[@]}" bash "$tree/tests/assertions/run_gstart_diff.sh" \
                    > "$work/gstartdiff.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/gstartdiff.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/gstartdiff.log" | grep -oE '[0-9]+')"
                score_arm "$work/gstartdiff.log" "$f" "gstartdiff:${f:-ERR}fail/${p:-?}pass"
                ;;
            atomicdiff)
                # [M6.4.2] module `atomic-groups`' behavioural instrument, and
                # the ONLY arm that can score four of the module's rows. Three
                # of its four sections exist because nothing else in the tree
                # asks their question: the ENGINE differential (default hybrid
                # vs `--engine=vm`) is where §4's ceiling hazard lives — 114
                # cells of silent match loss were measured on the emitted
                # prefilter — the `--harness=no-possessify` arm is the only place S92
                # can be red, and the DISCHARGE differential is the only thing
                # that checks "changes no answer" for a rewrite that changes
                # which ENGINE a pattern gets.
                PCREC="$pcrec" CC="$CC" "${ARMT[@]}" bash "$tree/tests/atomic_groups/run_atomic_diff.sh" \
                    > "$work/atomicdiff.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/atomicdiff.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/atomicdiff.log" | grep -oE '[0-9]+')"
                score_arm "$work/atomicdiff.log" "$f" "atomicdiff:${f:-ERR}fail/${p:-?}pass"
                ;;
            atomicidentity)
                # [M6.4.2] the byte-identity gate, and the one arm in this
                # matrix whose reference is a PINNED COMMIT rather than a `-D`
                # knob on this tree's own sources. That matters HERE more than
                # anywhere: tests/mech/CLAUDE.md's own finding is that a
                # knob-built reference is sabotaged TOO, so an edit outside the
                # knob's gated region CANCELS and the sweep reports 100%
                # identical under a live sabotage. This reference is built from
                # `git archive` of a pre-module commit, so no sabotage of this
                # tree can reach it.
                PCREC="$pcrec" CC="$CC" "${ARMT[@]}" bash "$tree/tests/codegen/run_atomic_identity.sh" \
                    > "$work/atomicidentity.log" 2>&1
                # [gitfree2 R-1] no .git in the plant tree: the gate prints
                # `SKIP:` (tests/lib/skip_without_git.sh), scored like
                # `recidentity`, never the generic FAIL that read as DETECTED.
                if grep -q '^RETIRED:' "$work/atomicidentity.log"; then
                    skip_arm atomicidentity retired      # [r181 RETIRED-1] a retired gate is never a detection
                elif grep -q '^SKIP:' "$work/atomicidentity.log"; then
                    skip_arm atomicidentity no-git-history
                else
                    p="$(grep -m1 '^checks passed:' "$work/atomicidentity.log" | grep -oE '[0-9]+')"
                    f="$(grep -m1 '^checks failed:' "$work/atomicidentity.log" | grep -oE '[0-9]+')"
                    score_arm "$work/atomicidentity.log" "$f" "atomicidentity:${f:-ERR}fail/${p:-?}pass"
                fi
                ;;
            brefdiff)
                # [M6.5.2] module `backrefs`' behavioural instrument, and the
                # only arm that can score most of that module's rows. Three of
                # its eight sections exist because nothing else in the tree
                # asks their question: the RE-ENTRY arm is where
                # publish-at-close is observable AND NOWHERE ELSE (R32 E1's
                # 5,808-cell sweep found a backref-FREE control population 0/0
                # in BOTH publication disciplines, so no other suite can see
                # the difference); the `--no-captures` arm is the only place
                # §6.3's "keeps internal slots, reports none" ruling is
                # exercised; and the SPAN-DIVERGENCE section exists for exactly
                # one sabotage, because a prefilter planted on a backref
                # pattern is invisible on any subject where the true span and
                # the erased one agree.
                PCREC="$pcrec" CC="$CC" "${ARMT[@]}" bash "$tree/tests/backrefs/run_backref_diff.sh" \
                    > "$work/brefdiff.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/brefdiff.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/brefdiff.log" | grep -oE '[0-9]+')"
                score_arm "$work/brefdiff.log" "$f" "brefdiff:${f:-ERR}fail/${p:-?}pass"
                ;;
            dupnamesdiff)
                # [M6.5.2] §8.3's RESOLUTION RULE, swept rather than sampled.
                # Its own arm rather than `brefdiff`'s because it asks a
                # different KIND of question: it carries an INDEPENDENTLY
                # WRITTEN model of the rule and checks that model against
                # libpcre2 as well as checking pcrec against libpcre2, so a
                # sabotage of the rule and a sabotage of the emitted chain
                # score differently here — which is the whole reason S114 and
                # S115 are separate rows.
                PCREC="$pcrec" CC="$CC" "${ARMT[@]}" bash "$tree/tests/backrefs/run_dupnames_diff.sh" \
                    > "$work/dupnamesdiff.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/dupnamesdiff.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/dupnamesdiff.log" | grep -oE '[0-9]+')"
                score_arm "$work/dupnamesdiff.log" "$f" "dupnamesdiff:${f:-ERR}fail/${p:-?}pass"
                ;;
            brefidentity)
                # [M6.5.2] the byte-identity gate, pinned-commit reference like
                # `atomicidentity`'s and for that arm's reason. Its THIRD axis
                # is this module's own: under `--no-captures` the parser now
                # builds an `A_CAP` for every numbered group and deletes the
                # unreferenced ones at end of parse, so "a backref-free
                # pattern's tree is what it always was" is a claim about a
                # DELETION rather than about code that never ran.
                PCREC="$pcrec" CC="$CC" "${ARMT[@]}" bash "$tree/tests/codegen/run_backref_identity.sh" \
                    > "$work/brefidentity.log" 2>&1
                # [gitfree2 R-1] no .git in the plant tree: the gate prints
                # `SKIP:` (tests/lib/skip_without_git.sh), scored like
                # `recidentity`, never the generic FAIL that read as DETECTED.
                if grep -q '^RETIRED:' "$work/brefidentity.log"; then
                    skip_arm brefidentity retired      # [r181 RETIRED-1] a retired gate is never a detection
                elif grep -q '^SKIP:' "$work/brefidentity.log"; then
                    skip_arm brefidentity no-git-history
                else
                    p="$(grep -m1 '^checks passed:' "$work/brefidentity.log" | grep -oE '[0-9]+')"
                    f="$(grep -m1 '^checks failed:' "$work/brefidentity.log" | grep -oE '[0-9]+')"
                    score_arm "$work/brefidentity.log" "$f" "brefidentity:${f:-ERR}fail/${p:-?}pass"
                fi
                ;;
            recidentity)
                # [VAR] M6 the seam-rename named-exception bucket
                # (`bref_rename_rewrite` in the script itself). TWO
                # from-source reference builds per run (the pre-module pin
                # AND the current abi's file pin), so this is the single
                # most expensive arm in this vocabulary — assign it only
                # where the signal really is this gate's own admission rule.
                #
                # [recidfix->varland] THE SCRATCH TREE HAS NO `.git`
                # (MECH-2's own `git archive HEAD | tar -x`), so
                # `run_recursion_identity.sh`'s own two pinned-commit builds
                # cannot resolve — a FACT ABOUT THIS ENVIRONMENT, not about
                # the sabotage, `pc3`/`laexpand`'s own "a skip is not a
                # pass" shape one identity gate over. The script's own
                # header now detects the no-`.git`-at-all case and prints a
                # `SKIP:` banner (never the loud `bad()`/FAIL that case used
                # to fall into by accident, which read as an unconditional
                # false DETECTED regardless of any plant — the worst kind of
                # control, `docs/dev/learnings.md` §3). Read it the same way
                # `laexpand`/`pc3` are read.
                PCREC="$pcrec" CC="$CC" "${ARMT[@]}" bash "$tree/tests/codegen/run_recursion_identity.sh" \
                    > "$work/recidentity.log" 2>&1
                if grep -q '^SKIP:' "$work/recidentity.log"; then
                    skip_arm recidentity no-git-history
                else
                    p="$(grep -m1 '^checks passed:' "$work/recidentity.log" | grep -oE '[0-9]+')"
                    f="$(grep -m1 '^checks failed:' "$work/recidentity.log" | grep -oE '[0-9]+')"
                    score_arm "$work/recidentity.log" "$f" "recidentity:${f:-ERR}fail/${p:-?}pass"
                fi
                ;;
            lookaround)
                # [M6.6.2 wave B+C] module `lookaround`'s behavioural
                # instrument, and it is wired HERE rather than at wave F where
                # the design first placed it (R33 C2-7) because two of this
                # wave's own rows cannot be scored without it.
                #
                # S131 (`.atomic` ignored) is observable ONLY through
                # `nonatomic_ahead.rxt`'s cells, and this arm's §2 sees it in
                # a way no corpus file can: it asserts the EXACT NUMBER of
                # cells on which `(?=` and `(?*` DISAGREE, so a compiler that
                # cut both spellings — or neither — reports agreement where 13
                # disagreements are required. An arm that only checked each
                # spelling against libpcre2 would go green on both S122 and
                # S131, which is the shape this whole directory exists to
                # find. §1 additionally re-drives every `# pcre2-only` cell in
                # the corpus against libpcre2, which is the only oracle those
                # cells have (python has no `(?*` at all).
                #
                # SKIP-IS-NOT-A-PASS is exercised in the failing direction, as
                # `pc3` was: the script prints `SKIP:` lines and `checks
                # passed: 0 / checks failed: 0` when libpcre2 is absent, so
                # the scrape below reports `0fail/0pass` and `any_fail` stays
                # clear — a skipped arm contributes no evidence rather than
                # false evidence. Validated by pointing the oracle import at a
                # nonexistent module: the row's cell reads
                # `laround:0fail/0pass` and the verdict is carried by whatever
                # else ran, never by this.
                PCREC="$pcrec" CC="$CC" "${ARMT[@]}" bash "$tree/tests/lookaround/run_lookaround_diff.sh" \
                    > "$work/lookaround.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/lookaround.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/lookaround.log" | grep -oE '[0-9]+')"
                score_arm "$work/lookaround.log" "$f" "laround:${f:-ERR}fail/${p:-?}pass"
                ;;
            recursion)
                # [DD-14] wave B+C: module `recursion`'s behavioural
                # instrument, `tests/recursion/run_recursion_diff.sh`, and it
                # is wired at THIS wave rather than at the module's close for
                # the reason the `lookaround` arm above was: two of this wave's
                # own rows cannot be scored without it.
                #
                # S158 (`pcrec_bref_mark` stops marking `u.call.target`) is
                # observable ONLY on the `--no-captures` axis, and **there is
                # no `.rxt` directive for that flag anywhere in this tree** —
                # the corpus is structurally blind to it, which the corpus's
                # own CLAUDE.md records as an owed gap. This arm's §1 compiles
                # under the flag and reads the ARTIFACT (the slot legend) as
                # well as the answer, because the answer alone can be right by
                # accident on a subject the callee's own text happens to match.
                #
                # S154 (a halved `2*|W|` trail charge) changes NO ANSWER until
                # the trail is exhausted, and a corpus cell has to pick a
                # subject LENGTH in advance. §2 BISECTS for the artifact's own
                # ceiling instead and asserts that one step past it the answer
                # is a TYPED GIVE-UP rather than a wrong `nomatch` — a property
                # that holds at whatever the ceiling is.
                #
                # SKIP-IS-NOT-A-PASS, AND THIS ARM SKIPS ONLY PARTLY, which is
                # a different shape from `laexpand`'s and is why the scrape
                # below does not need `laexpand`'s SKIP-banner special case.
                # §3 (the libpcre2 subject sweep) needs the oracle; §1, §2 and
                # §4 do not and RUN regardless, so on a box with no libpcre2
                # the script still prints a real `checks passed:` count and a
                # real `checks failed:` — never `0/0`, which is the reading
                # that would let a row be called UNDETECTED by an arm that
                # never ran. Validated by pointing the oracle import at a
                # nonexistent module: the cell reads `recdiff:0fail/Npass` with
                # N > 0 and the SKIP line names §3 by number.
                PCREC="$pcrec" CC="$CC" "${ARMT[@]}" bash "$tree/tests/recursion/run_recursion_diff.sh" \
                    > "$work/recursion.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/recursion.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/recursion.log" | grep -oE '[0-9]+')"
                score_arm "$work/recursion.log" "$f" "recdiff:${f:-ERR}fail/${p:-?}pass"
                ;;
            framebuffer)
                # [DD-14.FB] tests/recursion/run_frame_buffer.sh — the caller
                # buffer's two instruments that a corpus cell cannot be: the
                # NULL descriptor compared BYTE FOR BYTE against the un-suffixed
                # entry over a 12-pattern spread, and spec §10.6's mmap'd
                # MAP_NORESERVE reservation driven to its ceiling.
                #
                # SKIP-IS-NOT-A-PASS: section 2 declines (NOTE, not a check) on
                # a machine that will not give it a 2 x 64 MB MAP_NORESERVE
                # reservation, and section 1 runs regardless — so the script
                # still prints a real non-zero `checks passed:` and this cell
                # can never read as 0fail/0pass, which is the reading that would
                # let a row be called UNDETECTED by an arm that never ran.
                # REQUIRE_ASAN=1 -- [srMech 2026-08-25, Frank's ruling on
                # S155] SKIP-IS-NOT-A-PASS APPLIED TO AN INSTRUMENT RATHER
                # THAN AN ORACLE. §2's exact-fit driver is the only thing in
                # this tree that can see an out-of-bounds WRITE, and S155 is
                # a row that changes a write and no answer.
                #
                # MEASURED, NOT ASSUMED -- and the first version of this
                # comment assumed and was WRONG. On this box a sabotaged S155
                # build fails §2 WITHOUT the sanitizer too: the one-frame
                # overrun corrupts the heap and glibc aborts the driver
                # ("double free or corruption (!prev)", exit 134), which §2's
                # own `exact_rc -ne 0` branch scores as a failure. But
                # detection-by-abort is a property of the ALLOCATOR, not of
                # the test -- a write one element past a heap region is UB,
                # and on a box where it lands in slack the three verdicts read
                # 1/-3/-3 and §2 PASSES. This flag is the guard for exactly
                # that box: the script exits 3 on a failed preflight and the
                # row then reads ANOMALY (not measured) rather than
                # UNDETECTED. The opt-in `make test-frame-buffer` route passes
                # no such flag and is unchanged.
                PCREC="$pcrec" CC="$CC" REQUIRE_ASAN=1 \
                    "${ARMT[@]}" bash "$tree/tests/recursion/run_frame_buffer.sh" \
                    > "$work/framebuffer.log" 2>&1
                fb_rc=$?
                p="$(grep -m1 '^checks passed:' "$work/framebuffer.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/framebuffer.log" | grep -oE '[0-9]+')"
                # THE TOTALS ARE READ FIRST AND THE EXIT STATUS SECOND, on
                # purpose: a red §1 or §3 is a real catch and must stay one
                # even on a box with no sanitizer. Only `exit 3` with nothing
                # failing means "the instrument was missing". A NON-NUMERIC f
                # (nothing scraped) falls through: to UNMEASURED-no-asan when
                # the preflight said so, else to score_arm's own
                # missing-count handling -- it must never read as a catch.
                # (The clean run records its count in every case: the sections that
                # need no sanitizer are what a red here is compared with.)
                if [ "$fb_rc" -eq 3 ] && [ -z "$CLEAN_RUN" ] && ! [ "$f" -gt 0 ] 2>/dev/null; then
                    suite_bits+=("framebuf:UNMEASURED-no-asan")
                    any_unmeasured=1
                    unmeasured_arms+=("framebuffer")
                else
                    score_arm "$work/framebuffer.log" "$f" "framebuf:${f:-ERR}fail/${p:-?}pass"
                fi
                ;;
            stackdepth)
                # [DD-14.FB]/[TS-4] tests/thread/run_stackdepth_tests.sh — the
                # emitted matcher on a musl-default 128 KB thread stack. Its own
                # arm rather than `harness`, for the reason `vmidentity` is not
                # `codegen`: what it guards is whether one call FITS, which no
                # answer-checking cell anywhere in the tree asks.
                #
                # ITS `KNOWN:` LINE IS NOT SCRAPED, deliberately. Arm A
                # reproduces K33 and is a PINNED state rather than a pass; the
                # totals below count only real checks, so a row cannot be
                # credited with detection by a pin, nor excused by one.
                PCREC="$pcrec" CC="$CC" "${ARMT[@]}" bash "$tree/tests/thread/run_stackdepth_tests.sh" \
                    > "$work/stackdepth.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/stackdepth.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/stackdepth.log" | grep -oE '[0-9]+')"
                score_arm "$work/stackdepth.log" "$f" "stackdep:${f:-ERR}fail/${p:-?}pass"
                ;;
            compilestack)
                # [DD-10] tests/thread/run_compile_stack.sh — the COMPILER on a
                # thread of limits.md §3.10's budget (vocabulary entry above).
                LIBPCREC="$tree/build/libpcrec.a" PCREC="$tree/build/pcrec" \
                    CC="$CC" TMPDIR="$work" \
                    "${ARMT[@]}" bash "$tree/tests/thread/run_compile_stack.sh" \
                    > "$work/compilestack.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/compilestack.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/compilestack.log" | grep -oE '[0-9]+')"
                score_arm "$work/compilestack.log" "$f" "compstack:${f:-ERR}fail/${p:-?}pass"
                ;;
            laexpand)
                # [M6.6.2 wave E2] THE SUBSTITUTION DRIVER (design §6.3),
                # `tests/lookaround/run_expansion_diff.sh`. A DIFFERENT KIND OF
                # NET from the `lookaround` arm above, and the difference is
                # what decides which rows it is assigned to: that one runs the
                # module's own ~175-block corpus, and this one runs 8,260
                # libpcre2-verified cells that belong to a module which already
                # ships (`tests/assertions/`), textually re-expressed as
                # lookarounds. BREADTH there, DEPTH here — over exactly the
                # body shapes the assertion family uses, which is one class or
                # one literal.
                #
                # SO IT SEES A NARROWER SET OF ROWS THAN ITS POPULATION SIZE
                # SUGGESTS, and the rows it is NOT assigned to are as much a
                # result as the ones it is. Every expansion in §6.1's table is
                # an ATOMIC lookaround with a FIXED-WIDTH body, so a sabotage
                # of the non-atomic flag (S131) or of the width rule (S136) is
                # INVISIBLE here however many cells run — those two are scored
                # by the `lookaround` and `harness` arms, on the module corpus
                # that contains `(?*` and the variable-width refusals. Assigning
                # this arm to them would have bought a bigger denominator and no
                # evidence. The per-row measurement is in tests/mech/CLAUDE.md.
                #
                # SKIP-IS-NOT-A-PASS, exercised in the failing direction as
                # `pc3` was. The script prints `SKIP:` and `checks passed: 0 /
                # checks failed: 0` when libpcre2 is absent, and a bare scrape
                # of those two numbers reads `0fail/0pass` — which the verdict
                # block would then be free to call UNDETECTED, i.e. a FINDING,
                # from an arm that never ran. So the `SKIP:` banner is detected
                # FIRST and the row is marked skipped instead. Validated by
                # pointing the oracle import at a nonexistent module: the cell
                # reads `laexpand:SKIPPED-no-oracle` and the verdict carries
                # `(laexpand SKIPPED -- no oracle)` — see tests/mech/CLAUDE.md.
                #
                # PROCS is passed EXPLICITLY (the [TT-8 FIX] rule): this script
                # reads PROCS from its own environment to pick a worker count,
                # so the outer row-concurrency PROCS would otherwise leak in
                # undivided.
                PCREC="$pcrec" CC="$CC" PROCS="$INNER_PROCS" \
                    "${ARMT[@]}" bash "$tree/tests/lookaround/run_expansion_diff.sh" \
                    > "$work/laexpand.log" 2>&1
                if grep -q '^SKIP:' "$work/laexpand.log"; then
                    skip_arm laexpand no-oracle
                else
                    p="$(grep -m1 '^checks passed:' "$work/laexpand.log" | grep -oE '[0-9]+')"
                    f="$(grep -m1 '^checks failed:' "$work/laexpand.log" | grep -oE '[0-9]+')"
                    score_arm "$work/laexpand.log" "$f" "laexpand:${f:-ERR}fail/${p:-?}pass"
                fi
                ;;
            kresetdiff)
                # [M6.2 wave E] `\K`'s behavioural instrument. Its own arm for
                # the reason every sibling above has one, plus a wave-E
                # specific: it is the only instrument in the tree that asks
                # libpcre2 the MATCH-HERE question (through `\G(?:pat)` at the
                # same startpos), so it is the only thing that can see the two
                # halves of assertions_design.md §6.3 rule 3 — the filter and
                # the consumed-length return. Wave E ships NO byte-identity
                # gate of its own, deliberately, so this arm and `codegen`
                # carry that wave's whole failing-direction load between them.
                PCREC="$pcrec" CC="$CC" "${ARMT[@]}" bash "$tree/tests/assertions/run_kreset_diff.sh" \
                    > "$work/kresetdiff.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/kresetdiff.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/kresetdiff.log" | grep -oE '[0-9]+')"
                score_arm "$work/kresetdiff.log" "$f" "kresetdiff:${f:-ERR}fail/${p:-?}pass"
                ;;
            assertions)
                # [M6.2 wave A] module `assertions`' own structural checks:
                # the libpcre2 re-verification of its corpus, the module
                # gate's two refusals, and the D47.5 exemption read off the
                # artifact's STRATS stamp in both directions.
                PCREC="$pcrec" CC="$CC" "${ARMT[@]}" bash "$tree/tests/assertions/run_assertions_tests.sh" \
                    > "$work/assertions.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/assertions.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/assertions.log" | grep -oE '[0-9]+')"
                score_arm "$work/assertions.log" "$f" "asrt:${f:-ERR}fail/${p:-?}pass"
                ;;
            encoding)
                # [M5.0] STAGE 2 tests/codegen/run_encoding_checks.sh — the
                # encoding BACKEND's structural + differential acceptance
                # (the §8.5 ASCII-corpus differential, the two
                # DD12a(i)/(ii) structural checks, the K49
                # advance-agreement check/S229's own detector, S-U8's
                # clamp-stride probe). [ENCCHK-DD12A]'s own charter: neither
                # existed until this row, so a sabotage of the encoding seam
                # whose only real detector is THIS script — S229's own
                # header already said so — scored on `harness`/`codegen`
                # alone, which is coverage by a different net. Its own arm
                # rather than folded into `codegen`, for the reason every
                # other structural-check arm here is separate: what this
                # script guards is orthogonal to run_codegen_tests.sh's
                # optimization-present checks. ENC_MAX_BLOCKS is left at the
                # script's own default (250) — a mech row's detector, not
                # the ~6,600-compile full sweep the Linux slot runs.
                PCREC="$pcrec" CC="$CC" \
                    "${ARMT[@]}" bash "$tree/tests/codegen/run_encoding_checks.sh" \
                    > "$work/encoding.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/encoding.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/encoding.log" | grep -oE '[0-9]+')"
                score_arm "$work/encoding.log" "$f" "encoding:${f:-ERR}fail/${p:-?}pass"
                ;;
            gentimeout)
                # [M4.5c fix] D45's own checks. Its own arm because what it
                # guards is a property of the TEST INFRASTRUCTURE, which no
                # other arm can see.
                PCREC="$pcrec" CC="$CC" "${ARMT[@]}" bash "$tree/tests/lib/run_gen_timeout_tests.sh" \
                    > "$work/gentimeout.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/gentimeout.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/gentimeout.log" | grep -oE '[0-9]+')"
                score_arm "$work/gentimeout.log" "$f" "gentmo:${f:-ERR}fail/${p:-?}pass"
                ;;
            irlisting)
                # [M4.5c] DD-8's program listing held to the artifact it
                # describes. Its own arm rather than `codegen`, for the same
                # reason vmidentity is: the property is orthogonal to every
                # optimization-present check in that script, and a sabotage of
                # one must not be reported as coverage by the other.
                PCREC="$pcrec" CC="$CC" "${ARMT[@]}" bash "$tree/tests/codegen/run_ir_listing.sh" \
                    > "$work/irlisting.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/irlisting.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/irlisting.log" | grep -oE '[0-9]+')"
                score_arm "$work/irlisting.log" "$f" "irlist:${f:-ERR}fail/${p:-?}pass"
                ;;
            vm)
                # [M4.5b] the VM engine section: the two bounds, the stamps,
                # and the oracle+differential sweep. The sweep dominates the
                # runtime, which is why this arm is assigned only to sabotages
                # whose signal is a WRONG SPAN — a bounds sabotage gets the
                # arm too, but the arm is never assigned "just in case".
                PCREC="$pcrec" CC="$CC" JOBS="${JOBS:-4}" \
                    "${ARMT[@]}" bash "$tree/tests/vm/run_vm_tests.sh" > "$work/vm.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/vm.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/vm.log" | grep -oE '[0-9]+')"
                score_arm "$work/vm.log" "$f" "vm:${f:-ERR}fail/${p:-?}pass"
                ;;
            possdiff)
                # [ENG-BREP] the possessification differential. The arm exists
                # because it is the ONLY suite that can see a wrong
                # possessification verdict: a quantifier the analysis admits
                # unsoundly still matches correctly on most subjects, so the
                # signal is a divergence between the possessified build and
                # the `--harness=no-possessify` one, not a corpus failure.
                PCREC="$pcrec" CC="$CC" \
                    "${ARMT[@]}" bash "$tree/tests/possessify/run_possdiff.sh" \
                    > "$work/possdiff.log" 2>&1
                p="$(grep -m1 '^possdiff: [0-9]* patterns agreed' "$work/possdiff.log" | grep -oE '[0-9]+' | head -1)"
                f="$(grep -m1 '^possdiff: [0-9]* patterns agreed' "$work/possdiff.log" | grep -oE '[0-9]+' | sed -n 2p)"
                score_arm "$work/possdiff.log" "$f" "possdiff:${f:-ERR}fail/${p:-?}pass"
                ;;
            possessify)
                # tests/possessify/run_possessify_tests.sh: the pass's exact
                # mark counts and arm stamps, its self-checks, the gate model
                # check. A verdict that is only LOST moves no answer, so
                # `possdiff` above is green on it (r299 F5: two rows named
                # this script and ran the other one).
                PCREC="$pcrec" CC="$CC" \
                    "${ARMT[@]}" bash "$tree/tests/possessify/run_possessify_tests.sh" \
                    > "$work/possessify.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/possessify.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/possessify.log" | grep -oE '[0-9]+')"
                score_arm "$work/possessify.log" "$f" "possessify:${f:-ERR}fail/${p:-?}pass"
                ;;
            refempty)
                # tests/possessify/run_refempty.sh (K265): a loop before a
                # group and a reference that are empty together, every short
                # text against libpcre2. A missing libpcre2 prints no totals.
                PCREC="$pcrec" CC="$CC" PROCS="$INNER_PROCS" \
                    "${ARMT[@]}" bash "$tree/tests/possessify/run_refempty.sh" \
                    > "$work/refempty.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/refempty.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/refempty.log" | grep -oE '[0-9]+')"
                score_arm "$work/refempty.log" "$f" "refempty:${f:-ERR}fail/${p:-?}pass"
                ;;
            rungdiff)
                # [ENG-BREP] the REVERSE-DETERMINISTIC rung's differential, and
                # the arm exists for the same reason possdiff's does, one rung
                # down: a rung selected on an unsound condition still matches
                # correctly on most subjects, so the signal is a divergence
                # between the rung build and the `--harness=no-revdet` (replication,
                # i.e. ground truth) one rather than a corpus failure.
                PCREC="$pcrec" CC="$CC" \
                    "${ARMT[@]}" bash "$tree/tests/rungselect/run_rungdiff.sh" \
                    > "$work/rungdiff.log" 2>&1
                p="$(grep -m1 '^rungdiff: [0-9]* patterns agreed' "$work/rungdiff.log" | grep -oE '[0-9]+' | head -1)"
                f="$(grep -m1 '^rungdiff: [0-9]* patterns agreed' "$work/rungdiff.log" | grep -oE '[0-9]+' | sed -n 2p)"
                score_arm "$work/rungdiff.log" "$f" "rungdiff:${f:-ERR}fail/${p:-?}pass"
                ;;
            counterk)
                # [K214] the counter rung's own checks: boundary counts by hand,
                # the cut of an atomic or possessive count, the K32 cost pin.
                # A cut missing from every rung alike is invisible to the
                # differential below, whose reference build has it missing too.
                PCREC="$pcrec" CC="$CC" \
                    "${ARMT[@]}" bash "$tree/tests/counterk/run_counterk_tests.sh" \
                    > "$work/counterk.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/counterk.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/counterk.log" | grep -oE '[0-9]+')"
                score_arm "$work/counterk.log" "$f" "counterk:${f:-ERR}fail/${p:-?}pass"
                ;;
            counterkdiff)
                # [ENG-BREP] the COUNTER rung's differential, the third arm of
                # the same shape and for the same reason: a rung whose boundary
                # arithmetic is off still matches correctly on most subjects, so
                # the signal is a divergence against the `--harness=no-counter`
                # (replication = ground truth) build rather than a corpus
                # failure. Its population carries RESIDUE and STRIDE axes,
                # without which a sabotage like S54 (residue tail deleted) is
                # invisible at every count that happens to be a multiple of K.
                PCREC="$pcrec" CC="$CC" \
                    "${ARMT[@]}" bash "$tree/tests/counterk/run_counterkdiff.sh" \
                    > "$work/counterkdiff.log" 2>&1
                p="$(grep -m1 '^counterkdiff: [0-9]* patterns agreed' "$work/counterkdiff.log" | grep -oE '[0-9]+' | head -1)"
                f="$(grep -m1 '^counterkdiff: [0-9]* patterns agreed' "$work/counterkdiff.log" | grep -oE '[0-9]+' | sed -n 2p)"
                score_arm "$work/counterkdiff.log" "$f" "counterkdiff:${f:-ERR}fail/${p:-?}pass"
                ;;
            mrldiff)
                # [M4.6d] MRL pruning's differential, the fourth arm of the
                # same shape. The signal for a WRONG BOUND is a divergence
                # against the `--harness=no-length-prune` build, not a corpus failure:
                # an over-estimating bound still matches correctly on every
                # subject with slack, and only a subject at or near the
                # pattern's own minimum can tell. Its population carries the
                # STRIDE axis R26 E1 proved a differential is blind without,
                # and it sweeps BOTH ceilings.
                #
                # IT CANNOT SEE AN UNDER-ESTIMATE, and that is a property of
                # the mechanism rather than of this arm: under-estimating
                # prunes LESS, so both arms answer identically and the sweep
                # is silent by construction. S58 is the row that measures
                # that, and the `mrl` arm below is what catches it.
                PCREC="$pcrec" CC="$CC" \
                    "${ARMT[@]}" bash "$tree/tests/mrl/run_mrldiff.sh" \
                    > "$work/mrldiff.log" 2>&1
                p="$(grep -m1 '^mrldiff: [0-9]* pattern-engine pairs agreed' "$work/mrldiff.log" | grep -oE '[0-9]+' | head -1)"
                f="$(grep -m1 '^mrldiff: [0-9]* pattern-engine pairs agreed' "$work/mrldiff.log" | grep -oE '[0-9]+' | sed -n 2p)"
                score_arm "$work/mrldiff.log" "$f" "mrldiff:${f:-ERR}fail/${p:-?}pass"
                ;;
            mrl)
                # [M4.6d] MRL's STRUCTURAL checks and acceptance cells. This
                # arm exists because the differential above is structurally
                # blind to the direction that makes the fix a fix: a bound
                # that vanishes, or under-reports, changes NO answer and is
                # invisible to any pcrec-vs-pcrec comparison. What it changes
                # is the STEP COUNT, and the acceptance cells are what read
                # that (the K23 exemplar inside eight steps, the counter
                # rung's own cell, the suffix residual, D51 ruling 2's three
                # obligations against the emitted C).
                PCREC="$pcrec" CC="$CC" \
                    "${ARMT[@]}" bash "$tree/tests/mrl/run_mrl_tests.sh" \
                    > "$work/mrl.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/mrl.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/mrl.log" | grep -oE '[0-9]+')"
                score_arm "$work/mrl.log" "$f" "mrl:${f:-ERR}fail/${p:-?}pass"
                ;;
            prefilter)
                # [M4.6f] the D46 close-out for the PREFILTER axis: the stamp
                # (RX_VM_PREFILTER) and the -fprefilter/-fno-prefilter force
                # pair. Its own arm rather than riding `vm` or `mrl`, for the
                # reason every other structural-check arm here is separate:
                # what it guards (the stamp agreeing with the actual emitted
                # _prefilter() machinery, the do-or-die refusal, the
                # rx_info.flags mask) is orthogonal to what those arms check,
                # and a sabotage of one must not be reported as coverage by
                # another.
                PCREC="$pcrec" CC="$CC" \
                    "${ARMT[@]}" bash "$tree/tests/prefilter/run_prefilter_tests.sh" \
                    > "$work/prefilter.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/prefilter.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/prefilter.log" | grep -oE '[0-9]+')"
                score_arm "$work/prefilter.log" "$f" "prefilter:${f:-ERR}fail/${p:-?}pass"
                ;;
            altdiff)
                # [OPT-ALTCLS] the pass's PRIMARY validation instrument: the
                # merged/factored build against `-fno-altcls-merge
                # -fno-altcls-factor` (the unmerged/unfactored ground truth),
                # linked via the SHARED tests/possessify/possdiff_driver.c and
                # swept for span/capture/failure-surface agreement. Its own
                # arm rather than riding `possdiff`, for the reason every
                # other differential arm here is separate: a sabotage of one
                # pass's rewrite must not be reported as coverage by another.
                PCREC="$pcrec" CC="$CC" \
                    "${ARMT[@]}" bash "$tree/tests/altcls/run_altdiff.sh" \
                    > "$work/altdiff.log" 2>&1
                p="$(grep -m1 '^altdiff: [0-9]* patterns agreed' "$work/altdiff.log" | grep -oE '[0-9]+' | head -1)"
                f="$(grep -m1 '^altdiff: [0-9]* patterns agreed' "$work/altdiff.log" | grep -oE '[0-9]+' | sed -n 2p)"
                score_arm "$work/altdiff.log" "$f" "altdiff:${f:-ERR}fail/${p:-?}pass"
                ;;
            altcls)
                # [OPT-ALTCLS] the pass's STRUCTURAL checks: the D46 stamp
                # matches what actually merged/factored, denial leaves no
                # trace (0/0, and unchanged rx_info.flags), the two stages
                # are independently controllable, and a verdict-free pattern
                # is byte-identical with the pass on and off.
                PCREC="$pcrec" CC="$CC" \
                    "${ARMT[@]}" bash "$tree/tests/altcls/run_altcls_tests.sh" \
                    > "$work/altcls.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/altcls.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/altcls.log" | grep -oE '[0-9]+')"
                score_arm "$work/altcls.log" "$f" "altcls:${f:-ERR}fail/${p:-?}pass"
                ;;
            reject)
                # [TT-8 FIX] PROCS explicit, never inherited: see INNER_PROCS
                # above. run_reject_tests.sh reads PROCS itself to size its
                # REJECT_SHARD_TOTAL dispatch.
                PCREC="$pcrec" PROCS="$INNER_PROCS" \
                    "${ARMT[@]}" bash "$tree/tests/reject/run_reject_tests.sh" \
                    > "$work/reject.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/reject.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/reject.log" | grep -oE '[0-9]+')"
                score_arm "$work/reject.log" "$f" "reject:${f:-ERR}fail/${p:-?}pass"
                ;;
            harness)
                local target_arg=() t
                for t in $SAB_HARNESS_TARGET; do target_arg+=("$tree/$t"); done
                # [TT-8 FIX] PROCS explicit, never inherited: see INNER_PROCS
                # above. run.sh reads PROCS itself to size its per-file
                # worker dispatch. RXTVM=1 asks for the VM re-run that `make
                # test-corpus` has (K289): one run holds the ordinary cases and
                # the re-run's, so a plant in VM code is seen on a pattern the
                # DFA takes by default, on the plant side and the clean side alike.
                PCREC="$pcrec" CC="$CC" PROCS="$INNER_PROCS" RXTVM=1 \
                    RXTFLAGS="${SAB_HARNESS_RXTFLAGS:-${RXTFLAGS:-}}" \
                    "${ARMT[@]}" bash "$tree/tests/harness/run.sh" "${target_arg[@]}" \
                    > "$work/harness.log" 2>&1
                p="$(grep -m1 '^cases passed:' "$work/harness.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^cases failed:' "$work/harness.log" | grep -oE '[0-9]+')"
                [ "${p:-0}" != 0 ] || [ "${f:-0}" != 0 ] || f=""    # no case ran: unmeasured
                score_arm "$work/harness.log" "$f" "corpus:${f:-ERR}fail/${p:-?}pass"
                ;;
            registry)
                # tests/registry/ MINUS its libpcre2 half: registry_check.c
                # (the table against the parser, in one process) plus the two
                # compliance_section.py checks (the table against
                # docs/pcre2_compliance.md, via `--list-syntax`). This is the
                # pcrec-reading-pcrec net; `pc3` below is the external one, and
                # they are separate arms because a sabotage's interesting
                # answer is usually WHICH of the two sees it. Neither arm runs
                # run_registry_tests.sh itself: that wrapper's coverage guards
                # fire on a changed PASS COUNT, so a sabotage that made a check
                # legitimately fail would also trip "coverage changed" and the
                # cell could not distinguish detection from a count moving.
                if ! "$CC" -O1 -g -Wall -Wextra -std=gnu11 \
                        -I"$tree/lib" -I"$tree/src" -o "$work/registry_check" \
                        "$tree/tests/registry/registry_check.c" "$lib" \
                        > "$work/registry_build.log" 2>&1; then
                    suite_bits+=("registry:CHECK-BUILD-FAILED")
                    any_anom=1
                else
                    "${ARMT[@]}" "$work/registry_check" > "$work/registry.log" 2>&1
                    p="$(grep -m1 '^checks passed:' "$work/registry.log" | grep -oE '[0-9]+')"
                    f="$(grep -m1 '^checks failed:' "$work/registry.log" | grep -oE '[0-9]+')"
                    # a checker killed at the wall (124) said nothing: no count of its own
                    cf=0 wall=0
                    PCREC="$pcrec" "${ARMT[@]}" python3 "$tree/tests/registry/compliance_section.py" --check \
                        >> "$work/registry.log" 2>&1
                    case $? in 0) ;; 124) wall=1 ;; *) cf=1 ;; esac
                    PCREC="$pcrec" "${ARMT[@]}" python3 "$tree/tests/registry/compliance_section.py" --names \
                        >> "$work/registry.log" 2>&1
                    case $? in 0) ;; 124) wall=1 ;; *) cf=1 ;; esac
                    if [ "$cf" = "1" ]; then
                        # one more failure, whether or not registry_check's own
                        # totals scraped
                        score_arm "$work/registry.log" "$((${f:-0} + 1))" "registry:${f:-ERR}fail/${p:-?}pass+compliance-FAIL"
                    elif [ "$wall" = "1" ] && ! [ "$f" -gt 0 ] 2>/dev/null; then
                        score_arm "$work/registry.log" "" "registry:${f:-ERR}fail/${p:-?}pass+compliance-WALL"
                    else
                        score_arm "$work/registry.log" "$f" "registry:${f:-ERR}fail/${p:-?}pass"
                    fi
                fi
                ;;
            pc3)
                # The EXTERNAL check: the same table against libpcre2. It
                # dlopens the oracle at run time and SKIPS LOUDLY when it is
                # absent, and this arm reproduces that skip AS A VISIBLE CELL
                # rather than as a pass. A row whose only assigned net skipped
                # has measured nothing, and "0 failures because the oracle was
                # missing" is the exact shape of a green run that means nothing
                # — see the verdict block below, which refuses to call that
                # UNDETECTED.
                #
                # [ORACLE-LINK] D98: pcre2_check.c direct-links libpcre2 now
                # (via pcre2_abi.h's `#include <pcre2.h>`), so it needs
                # $PCRE2_CFLAGS/$PCRE2_LIBS from resolve_pcre2.sh rather than
                # the old dlopen-era bare `-ldl` -- missed at the D98 landing.
                # An unavailable oracle is a SKIP, not a build defect, so it
                # is checked before the build is attempted rather than left
                # to surface as CHECK-BUILD-FAILED/anomaly.
                if [ "$PCRE2_AVAILABLE" != "1" ]; then
                    skip_arm pc3 no-oracle
                elif ! "$CC" -O2 -g -Wall -Wextra -std=gnu11 \
                        -I"$tree/lib" -I"$tree/src" $PCRE2_CFLAGS -o "$work/pcre2_check" \
                        "$tree/tests/registry/pcre2_check.c" "$lib" $PCRE2_LIBS \
                        > "$work/pc3_build.log" 2>&1; then
                    suite_bits+=("pc3:CHECK-BUILD-FAILED")
                    any_anom=1
                else
                    "${ARMT[@]}" "$work/pcre2_check" > "$work/pc3.log" 2>&1
                    if grep -q '^SKIP:' "$work/pc3.log"; then
                        skip_arm pc3 no-oracle
                    else
                        p="$(grep -m1 '^checks passed:' "$work/pc3.log" | grep -oE '[0-9]+')"
                        f="$(grep -m1 '^checks failed:' "$work/pc3.log" | grep -oE '[0-9]+')"
                        score_arm "$work/pc3.log" "$f" "pc3:${f:-ERR}fail/${p:-?}pass"
                    fi
                fi
                ;;
            pc4)
                # [mechreach, 2026-09-09] tests/registry/pc4_check.c's
                # STANDING 1:n FOLD CHECK (`check_1n_fold`, S-U11's own
                # detector) -- registered per this file's own long-standing
                # note that PC-4 is "deliberately NOT wired... add it the
                # day one is, with the sabotage that needs it": S-U11 is
                # that day, and it is the row's ONLY possible detector (the
                # SR-1 `registry` arm above builds registry_check.c, never
                # pc4_check.c).
                #
                # THIS IS NOT THE FULL PC-4 DIFFERENTIAL. run_pc4.sh's own
                # sweep needs a generated pattern space, a per-pattern gcc
                # compile and a driver run -- infrastructure this matrix has
                # no other reason to carry, and check_1n_fold()'s own
                # doc-comment says it "has no dependency on any pcrec code
                # and could (and should) have run from stage 1." pc4_check.c
                # runs `check_1n_fold()` UNCONDITIONALLY, before it ever
                # opens its patterns.tsv argument (main()'s own order:
                # argc check -> abi load -> check_1n_fold() -> printf its
                # summary -> THEN fopen(argv[1])) -- so pointing argv[1] at
                # /dev/null (opens, reads as immediate EOF) is sufficient to
                # exercise the fold check in full while the population loop
                # after it never executes.
                #
                # THAT EMPTY-INPUT SHAPE ALSO MEANS pc4_check's OWN
                # exact-population assertions (273 patterns / 41 refusal
                # agreements / 232 accepted / N cells) FIRE UNCONDITIONALLY
                # here -- they are not this arm's signal and are NEVER
                # scored: the fail count below is scoped to lines this
                # program's OWN fold-check `fail()` calls print
                # ("1:n fold: cell ..." / "1:n fold: N assertions, 22
                # owed..."), never to a bare failure total, which would
                # read every synthetic-empty-input run as failing.
                #
                # No pcrec headers/library needed -- pc4_check.c only pulls
                # in pcre2_abi.h and its own subject header, same build line
                # run_pc4.sh itself uses.
                #
                # [ORACLE-LINK] D98: pcre2_abi.h direct-links libpcre2 now
                # (`#include <pcre2.h>`), so this needs $PCRE2_CFLAGS/
                # $PCRE2_LIBS from resolve_pcre2.sh rather than the old
                # dlopen-era bare `-ldl` -- missed at the D98 landing, and the
                # same class of gap `pc3` above had. An unavailable oracle is
                # a SKIP, not a build defect.
                if [ "$PCRE2_AVAILABLE" != "1" ]; then
                    skip_arm pc4 no-oracle
                elif ! "$CC" -O1 -g -Wall -Wextra -std=gnu11 \
                        -I"$tree/tests/fuzz" -I"$tree/tests/registry" $PCRE2_CFLAGS \
                        -o "$work/pc4_check" \
                        "$tree/tests/registry/pc4_check.c" $PCRE2_LIBS \
                        > "$work/pc4_build.log" 2>&1; then
                    suite_bits+=("pc4:CHECK-BUILD-FAILED")
                    any_anom=1
                else
                    "${ARMT[@]}" "$work/pc4_check" /dev/null "$work" > "$work/pc4.log" 2>&1
                    if grep -q '^SKIP:' "$work/pc4.log"; then
                        skip_arm pc4 no-oracle
                    else
                        f="$(grep -c '^FAIL: pc4: 1:n fold' "$work/pc4.log" || true)"
                        score_arm "$work/pc4.log" "$f" "pc4:${f:-ERR}fail/1n-fold-only"
                    fi
                fi
                ;;
            cli)
                # tests/cli/run_cli_tests.sh — the CLI surface and library API.
                # NOTE the scrape: this script counts `cases`, not `checks`,
                # like the corpus harness and unlike every other arm here.
                PCREC="$pcrec" CC="$CC" "${ARMT[@]}" bash "$tree/tests/cli/run_cli_tests.sh" \
                    > "$work/cli.log" 2>&1
                p="$(grep -m1 '^cases passed:' "$work/cli.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^cases failed:' "$work/cli.log" | grep -oE '[0-9]+')"
                score_arm "$work/cli.log" "$f" "cli:${f:-ERR}fail/${p:-?}pass"
                ;;
            vmrerun)
                # (K289) tests/harness/vm_rerun_check.sh.
                PCREC="$pcrec" CC="$CC" "${ARMT[@]}" bash "$tree/tests/harness/vm_rerun_check.sh" \
                    > "$work/vmrerun.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/vmrerun.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/vmrerun.log" | grep -oE '[0-9]+')"
                score_arm "$work/vmrerun.log" "$f" "vmrerun:${f:-ERR}fail/${p:-?}pass"
                ;;
            rxtsource)
                # [DD-13b.W1.1] tests/rxtsource/run_rxtsource_tests.sh —
                # INV-COMPAT: that growing the `.rxt` format changed no
                # existing corpus file's meaning. ITS OWN ARM rather than
                # `harness`, and the distinction is the whole reason the
                # section exists: `harness` asks whether the corpus still
                # gets the right ANSWERS, and this asks whether the three
                # parsers of the format still AGREE ABOUT WHAT THE FILES
                # SAY. Those come apart in both directions — a parser can
                # mis-read a directive that changes no answer (S-C3's
                # shape), and a routing change can move answers while
                # every parser reads the file identically (S-C5's) — so a
                # sabotage of one must not be reported as a sabotage of
                # the other.
                #
                # REGISTERED BEFORE THE ROWS THAT NAME IT (R31 C11): this
                # vocabulary is CLOSED, and a row naming a word that does
                # not exist yet scores UNKNOWN-SUITE, which is "not
                # measured" rather than "not detected".
                PCREC="$pcrec" CC="$CC" "${ARMT[@]}" bash "$tree/tests/rxtsource/run_rxtsource_tests.sh" \
                    > "$work/rxtsource.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/rxtsource.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/rxtsource.log" | grep -oE '[0-9]+')"
                score_arm "$work/rxtsource.log" "$f" "rxtsource:${f:-ERR}fail/${p:-?}pass"
                ;;
            startbnd)
                # [K50] tests/utf8/run_startbnd_diff.sh — the caller-startpos
                # boundary axis's differential AND the cross-engine check that
                # every position the ENGINE generates is a character boundary.
                #
                # ITS OWN ARM RATHER THAN `harness`, and the reason is the one
                # that makes K50 the bug it was: for the whole of the corpus's
                # existence BOTH ENGINES ANSWERED THE SAME WRONG THING, so no
                # cross-engine comparison could see it, and every `.rxt` cell
                # in the tree starts at offset 0 where the caller guard passes
                # trivially. `harness` asks whether the corpus still gets the
                # answers it recorded; this asks two questions the corpus
                # cannot pose — where the two ARMS of a non-answer-identical
                # axis diverge, and whether the engine's own invented
                # positions agree with libpcre2 rather than with each other.
                #
                # THE §5 CELLS ARE PINNED TO THE REFERENCE ORACLE, not to the
                # other engine, which is what makes them able to fail when
                # both engines are wrong together — the exact failure mode
                # that hid K50 for a milestone.
                #
                # REGISTERED BEFORE THE ROWS THAT NAME IT (R31 C11): this
                # vocabulary is CLOSED, and a row naming a word that does not
                # exist yet scores UNKNOWN-SUITE, which is "not measured"
                # rather than "not detected".
                PCREC="$pcrec" CC="$CC" "${ARMT[@]}" bash "$tree/tests/utf8/run_startbnd_diff.sh" \
                    > "$work/startbnd.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/startbnd.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/startbnd.log" | grep -oE '[0-9]+')"
                score_arm "$work/startbnd.log" "$f" "startbnd:${f:-ERR}fail/${p:-?}pass"
                ;;
            compound)
                # [COMPOUND] tests/compound/run_compound_unit.sh -- `make
                # test-compound`, from the SABOTAGED tree (vocabulary note):
                # its unit drive links the tree's own libpcrec.a, every check
                # reads the tree's build/pcrec and build/pcrec-harness.
                PCREC="$tree/build/pcrec" PCREC_HARNESS="$tree/build/pcrec-harness" \
                    CC="$CC" TMPDIR="$work" EVERY=8 COMPOUND_ONLY="$(arm_groups compound)" \
                    "${ARMT[@]}" bash "$tree/tests/compound/run_compound_unit.sh" > "$work/compound.log" 2>&1
                f="$(compound_count "$work/compound.log")"
                score_arm "$work/compound.log" "$f" "compound:${f:-ERR}fail"
                ;;
            kitproof)
                # [KIT-VERIFY] tests/kitproof/run_cover.sh -- `make
                # test-kitproof`, from the SABOTAGED tree (vocabulary note):
                # every artifact is compiled by the tree's own
                # build/pcrec-harness through the `cover` lever, the facts by
                # its build/pcrec; the expectations are the tree's committed
                # answers.tsv.
                PCREC="$tree/build/pcrec" PCREC_HARNESS="$tree/build/pcrec-harness" \
                    CC="$CC" TMPDIR="$work" \
                    "${ARMT[@]}" bash "$tree/tests/kitproof/run_cover.sh" "$tree" > "$work/kitproof.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/kitproof.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/kitproof.log" | grep -oE '[0-9]+')"
                score_arm "$work/kitproof.log" "$f" "kitproof:${f:-ERR}fail/${p:-?}pass"
                ;;
            spechistory)
                # tests/spec_history/run_spec_history.sh -- reads docs/spec/*.md
                # text for build history; no binary involved (vocabulary note).
                ROOT_DIR="$tree" "${ARMT[@]}" bash "$tree/tests/spec_history/run_spec_history.sh" \
                    > "$work/spechistory.log" 2>&1
                # the runner prints TWO totals (the checker's, then the hook
                # self-test's) and none over both: their sum (review r362 F5)
                p="$(awk '/^checks passed: /{s+=$3;n++} END{if(n)print s}' "$work/spechistory.log")"
                f="$(awk '/^checks failed: /{s+=$3;n++} END{if(n)print s}' "$work/spechistory.log")"
                score_arm "$work/spechistory.log" "$f" "spechistory:${f:-ERR}fail/${p:-?}pass"
                ;;
            prodemit)
                # [CHECKERS] U2e-2 gate item 3a: tests/lookaround/run_product_emit.sh
                # on the tree's harness binary (the levers are harness-only).
                PCREC="$tree/build/pcrec-harness" CC="$CC" \
                    "${ARMT[@]}" bash "$tree/tests/lookaround/run_product_emit.sh" \
                    > "$work/prodemit.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/prodemit.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/prodemit.log" | grep -oE '[0-9]+')"
                score_arm "$work/prodemit.log" "$f" "prodemit:${f:-ERR}fail/${p:-?}pass"
                ;;
            declinepins)
                # [CHECKERS] U3 step 3 (D206): tests/lookaround/run_decline_pins.py,
                # the size policy's binding pins (the tree's harness against the
                # tree's default; the policy lives behind the harness-only lever).
                PCREC="$tree/build/pcrec" PCREC_HARNESS="$tree/build/pcrec-harness" \
                    TMPDIR="$work" "${ARMT[@]}" python3 -I "$tree/tests/lookaround/run_decline_pins.py" \
                    > "$work/declinepins.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/declinepins.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/declinepins.log" | grep -oE '[0-9]+')"
                score_arm "$work/declinepins.log" "$f" "declinepins:${f:-ERR}fail/${p:-?}pass"
                ;;
            partlayout)
                # [ENTRY-TABLE] E1 tests/partlayout/run_partlayout_tests.sh --
                # the part-layout controls' checks (the independent evaluator
                # on the real object, the hand fixtures, the census, I5). ITS
                # OWN ARM: no corpus compile sets a part-layout control, so a
                # defect in the tables leaves `harness` green by construction.
                PCREC="$pcrec" CC="$CC" "${ARMT[@]}" bash "$tree/tests/partlayout/run_partlayout_tests.sh" \
                    > "$work/partlayout.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/partlayout.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/partlayout.log" | grep -oE '[0-9]+')"
                score_arm "$work/partlayout.log" "$f" "partlayout:${f:-ERR}fail/${p:-?}pass"
                ;;
            utfcheck)
                # [UTF-VALID] tests/utfcheck/run_utfcheck.sh — `-futf-check`
                # and `-fstartpos-guard=align` against libpcre2 10.46's
                # committed answers, per config, with python's strict decoder
                # as a second oracle. ITS OWN ARM for `startbnd`'s reason: the
                # corpus never compiles `-futf-check` (no directive does), so
                # a defect in the check, its order, its LB step-back or the
                # alignment leaves `harness` green by construction. Registered
                # with the arm and before S409-S413, which name it (R31 C11).
                PCREC="$pcrec" CC="$CC" "${ARMT[@]}" bash "$tree/tests/utfcheck/run_utfcheck.sh" \
                    > "$work/utfcheck.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/utfcheck.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/utfcheck.log" | grep -oE '[0-9]+')"
                score_arm "$work/utfcheck.log" "$f" "utfcheck:${f:-ERR}fail/${p:-?}pass"
                ;;
            limits)
                # [LIM-1] tests/registry/limits_check.sh — the numeric-limits
                # table (D90) against docs/spec/limits.md §3/§8 (forward) and
                # against the TREE, for a bare policy-shaped #define/enum
                # member outside src/core/limits.def. ITS OWN ARM rather than
                # `registry`, for `rxtsource`'s reason above: `registry`'s own
                # comment explains it deliberately does NOT run any wrapper
                # whose coverage guard fires on a changed PASS COUNT (a
                # sabotage-caused failure would also read "coverage changed"
                # and the cell could not distinguish the two) — and this
                # script IS such a wrapper (its own count check, part 1, is
                # itself a coverage guard by manifest). Folding it into
                # `registry` would make every S208/S209-shaped row
                # unscoreable by that arm's own stated rule.
                #
                # REGISTERED BEFORE THE ROWS THAT NAME IT (R31 C11): this
                # vocabulary is CLOSED, and a row naming a word that does not
                # exist yet scores UNKNOWN-SUITE, which is "not measured"
                # rather than "not detected".
                PCREC="$pcrec" "${ARMT[@]}" bash "$tree/tests/registry/limits_check.sh" \
                    > "$work/limits.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/limits.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/limits.log" | grep -oE '[0-9]+')"
                score_arm "$work/limits.log" "$f" "limits:${f:-ERR}fail/${p:-?}pass"
                ;;
            startset)
                # [START-SET] stage 1 (D148) tests/startset/run_startset_checks.sh —
                # the `start_set` fact's C-SS* (every forward DFA's emitted start
                # bytes a subset of the fact), NULLABLE => start_set.nullable and
                # the option witnesses. A planted WALK defect moves no answer
                # until a hat reads the fact (stage 2/3), so this arm is a walk
                # row's stage-1 detector. Registered before S501/S502.
                PCREC="$pcrec" "${ARMT[@]}" bash "$tree/tests/startset/run_startset_checks.sh" \
                    > "$work/startset.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/startset.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/startset.log" | grep -oE '[0-9]+')"
                score_arm "$work/startset.log" "$f" "startset:${f:-ERR}fail/${p:-?}pass"
                ;;
            vmhat)
                # [START-SET] stage 2 (D148) tests/startset/run_vmhat_checks.sh —
                # the VM hat: the fixtures through the harness, the stamp's
                # IFF and route/anchor/handoff, the deny arm is today's
                # emitter, table == fact, the mover manifest by ID, and the
                # every-startpos differential with the start-byte oracle.
                # Registered before the stage-2 rows that name it.
                PCREC="$pcrec" "${ARMT[@]}" bash "$tree/tests/startset/run_vmhat_checks.sh" \
                    > "$work/vmhat.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/vmhat.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/vmhat.log" | grep -oE '[0-9]+')"
                score_arm "$work/vmhat.log" "$f" "vmhat:${f:-ERR}fail/${p:-?}pass"
                ;;
            dfahat)
                # [START-SET] stage 3 (D148) tests/startset/run_dfahat_checks.sh's
                # ANSWER part (DFAHAT_PART=answers; the ss3 D6 panel's checks-M1
                # split): the DFA hat's fixtures through the harness, as written
                # and under -fprefilter-collapse, and the every-startpos
                # differential (HAT=dfa) with the start-byte oracle. No text pin
                # on the re-seed line lives here, so a re-seed plant on this arm
                # is seen by an answer or not at all.
                DFAHAT_PART=answers PCREC="$pcrec" "${ARMT[@]}" bash "$tree/tests/startset/run_dfahat_checks.sh" \
                    > "$work/dfahat.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/dfahat.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/dfahat.log" | grep -oE '[0-9]+')"
                score_arm "$work/dfahat.log" "$f" "dfahat:${f:-ERR}fail/${p:-?}pass"
                ;;
            dfahatstruct)
                # [START-SET] stage 3 (D148) run_dfahat_checks.sh's STRUCTURAL
                # part (DFAHAT_PART=struct, the checks-M1 split): the stamp's
                # IFF, route, conditional re-seed text, T == S ⊊ E, the deny arm
                # is today's emitter, the mover manifest by ID, witnesses, and
                # the compile-only arm (deny compiles => default compiles).
                # Registered before the rows that name it.
                DFAHAT_PART=struct PCREC="$pcrec" "${ARMT[@]}" bash "$tree/tests/startset/run_dfahat_checks.sh" \
                    > "$work/dfahatstruct.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/dfahatstruct.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/dfahatstruct.log" | grep -oE '[0-9]+')"
                score_arm "$work/dfahatstruct.log" "$f" "dfahatstruct:${f:-ERR}fail/${p:-?}pass"
                ;;
            memfnrows)
                # tests/memfn/run_rows.sh (see the vocabulary entry above).
                CC="$CC" TMPDIR="$work" "${ARMT[@]}" bash "$tree/tests/memfn/run_rows.sh" \
                    > "$work/memfnrows.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/memfnrows.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/memfnrows.log" | grep -oE '[0-9]+')"
                score_arm "$work/memfnrows.log" "$f" "memfnrows:${f:-ERR}fail/${p:-?}pass"
                ;;
            mfclass)
                # tests/memfn/run_class_population.sh (see the vocabulary entry above).
                PCREC="$pcrec" "${ARMT[@]}" bash "$tree/tests/memfn/run_class_population.sh" \
                    > "$work/mfclass.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/mfclass.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/mfclass.log" | grep -oE '[0-9]+')"
                score_arm "$work/mfclass.log" "$f" "mfclass:${f:-ERR}fail/${p:-?}pass"
                ;;
            candrows)
                # [START-SET] (D148) tests/codegen/run_cand_rows.sh — the
                # candidate table's structural checks: no comparison reads a
                # `dfa_pfs[]` row NAME (K84, stage 0; `cand_rows[]`'s NEXT and
                # RECOVER rows since [START-TABLE] C3) and, from stage 1, every
                # `DfaSel`/`CandSel` initializer names its route. ITS OWN ARM: both are
                # facts about the SOURCE that move no answer, so a row on this
                # arm scores `corpus:0fail` by design. Registered before S495.
                PCREC="$pcrec" "${ARMT[@]}" bash "$tree/tests/codegen/run_cand_rows.sh" "$tree" \
                    > "$work/candrows.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/candrows.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/candrows.log" | grep -oE '[0-9]+')"
                score_arm "$work/candrows.log" "$f" "candrows:${f:-ERR}fail/${p:-?}pass"
                ;;
            facts)
                # [PATFACTS] step 3.0 (D126) tests/codegen/run_facts_checks.sh —
                # the pattern-facts record's own checks: WHO may reach a
                # derivation (the include graph against the owner list
                # generated from src/facts/facts.def, and the link-symbol join
                # that catches a hand `extern`), and the `--emit-facts`
                # listing's completeness, why-truthfulness and decisions=stamps
                # checks (design §11.6). ITS OWN ARM: what it guards is the
                # record's STRUCTURE and its inspection surface, and none of it
                # can move an answer, so a row on this arm scores
                # `corpus:0fail` BY DESIGN and this arm is its whole detector.
                #
                # It reads the sabotaged tree's own OBJECTS (`$tree/build/obj`,
                # through PCREC's directory) — the link assertion is about what
                # the plant compiled into.
                #
                # REGISTERED BEFORE THE ROWS THAT NAME IT (R31 C11): this
                # vocabulary is CLOSED, and a row naming a word that does not
                # exist yet scores UNKNOWN-SUITE rather than "not detected".
                PCREC="$pcrec" "${ARMT[@]}" bash "$tree/tests/codegen/run_facts_checks.sh" \
                    > "$work/facts.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/facts.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/facts.log" | grep -oE '[0-9]+')"
                score_arm "$work/facts.log" "$f" "facts:${f:-ERR}fail/${p:-?}pass"
                ;;
            findings)
                # [FINDINGS] B1 tests/findings/run_findings_tests.sh — the
                # findings seam's own checks: the embedded default's VALUES
                # against RUNEST's pinned dump and an independent python
                # normalization, the store's TEXT against its committed source,
                # the PRE-PARSED table against the library reader's own parse,
                # the `<PREFIX>_FINDINGS` stamp and its rx_info mirror, and the
                # STRUCTURAL rule that no reader tests a rate (design §6.3,
                # §11.7). ITS OWN ARM: a reader-local NONE branch that spells
                # the primitive's own answer moves nothing a corpus can see, so
                # a row on this arm scores `corpus:0fail` BY DESIGN.
                #
                # REGISTERED BEFORE THE ROWS THAT NAME IT (R31 C11): this
                # vocabulary is CLOSED, and a row naming a word that does not
                # exist yet scores UNKNOWN-SUITE rather than "not detected".
                PCREC="$pcrec" LIBPCREC="$(dirname "$pcrec")/libpcrec.a" \
                    ANALYZE="$(dirname "$pcrec")/pcrec-analyze" \
                    "${ARMT[@]}" bash "$tree/tests/findings/run_findings_tests.sh" \
                    > "$work/findings.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/findings.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/findings.log" | grep -oE '[0-9]+')"
                score_arm "$work/findings.log" "$f" "findings:${f:-ERR}fail/${p:-?}pass"
                ;;
            knowledge)
                # [KNOW-SRC] K3 tests/knowledge/run_knowledge_tests.sh — the
                # analysis kind's ROUND-TRIP IDENTITY (measure_sets.md §9.6):
                # R1 the item digest across load->list->load, R2 the canonical
                # view a fixed point, R3 the canonical view and the original
                # one document to analyze/'s independent reader, R5 pcrec's
                # decoded view = that reader's decode, and the loader's refusal
                # of a derived view fed back. ITS OWN ARM: a canonical writer
                # that drops data the item digest does not cover, consistently,
                # moves no artifact and no other suite (S961, S984 — R3 is the
                # only detector, by design).
                #
                # REGISTERED BEFORE THE ROWS THAT NAME IT (R31 C11): this
                # vocabulary is CLOSED, and a row naming a word that does not
                # exist yet scores UNKNOWN-SUITE rather than "not detected".
                PCREC="$pcrec" ANALYZE="$(dirname "$pcrec")/pcrec-analyze" \
                    "${ARMT[@]}" bash "$tree/tests/knowledge/run_knowledge_tests.sh" \
                    > "$work/knowledge.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/knowledge.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/knowledge.log" | grep -oE '[0-9]+')"
                score_arm "$work/knowledge.log" "$f" "knowledge:${f:-ERR}fail/${p:-?}pass"
                ;;
            ctxnode)
                # [UCP] U2 tests/ucp/run_ctxnode_tests.sh — the context-node
                # corpus default AND under `--harness=no-ctx-node` (the GEN-4-shaped
                # half no other arm runs), plus the route manifest. See the
                # vocabulary entry above.
                PCREC="$pcrec" CC="$CC" PROCS="$INNER_PROCS" \
                    "${ARMT[@]}" bash "$tree/tests/ucp/run_ctxnode_tests.sh" \
                    > "$work/ctxnode.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/ctxnode.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/ctxnode.log" | grep -oE '[0-9]+')"
                score_arm "$work/ctxnode.log" "$f" "ctxnode:${f:-ERR}fail/${p:-?}pass"
                ;;
            charstep)
                # [UCP] U3 tests/ucp/run_charstep_tests.sh — see the
                # vocabulary entry above.
                PCREC="$pcrec" CC="$CC" PROCS="$INNER_PROCS" \
                    "${ARMT[@]}" bash "$tree/tests/ucp/run_charstep_tests.sh" \
                    > "$work/charstep.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/charstep.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/charstep.log" | grep -oE '[0-9]+')"
                score_arm "$work/charstep.log" "$f" "charstep:${f:-ERR}fail/${p:-?}pass"
                ;;
            clskit)
                # [CLS-TREE] S1 tests/clskit/run_clskit_tests.sh — see the
                # vocabulary entry above. Links the sabotaged tree's own
                # libpcrec.a (LIBPCREC), and reads the study from the
                # archived tree, which `git archive HEAD` carries.
                LIBPCREC="$tree/build/libpcrec.a" PROCS="$INNER_PROCS" CC="$CC" \
                    "${ARMT[@]}" bash "$tree/tests/clskit/run_clskit_tests.sh" \
                    > "$work/clskit.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/clskit.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/clskit.log" | grep -oE '[0-9]+')"
                score_arm "$work/clskit.log" "$f" "clskit:${f:-ERR}fail/${p:-?}pass"
                ;;
            clspack)
                # [OPT-CLSPACK] tests/codegen/run_clspack.sh — see the
                # vocabulary entry above. Compiles with the sabotaged tree's
                # own build/pcrec and reads its own corpus witnesses.
                PCREC="$pcrec" "${ARMT[@]}" bash "$tree/tests/codegen/run_clspack.sh" \
                    > "$work/clspack.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/clspack.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/clspack.log" | grep -oE '[0-9]+')"
                score_arm "$work/clspack.log" "$f" "clspack:${f:-ERR}fail/${p:-?}pass"
                ;;
            island)
                # [ENG-ISL] tests/island/run_island_tests.sh — see the
                # vocabulary entry above. Compiles with the sabotaged tree's
                # own build/pcrec; its totals line is its own shape.
                PCREC="$pcrec" "${ARMT[@]}" bash "$tree/tests/island/run_island_tests.sh" \
                    > "$work/island.log" 2>&1
                p="$(grep -m1 '^island structural checks:' "$work/island.log" | grep -oE '[0-9]+ passed' | grep -oE '[0-9]+')"
                f="$(grep -m1 '^island structural checks:' "$work/island.log" | grep -oE '[0-9]+ failed' | grep -oE '[0-9]+')"
                score_arm "$work/island.log" "$f" "island:${f:-ERR}fail/${p:-?}pass"
                ;;
            wclass)
                # [CLS-TREE] S3 tests/codegen/run_wclass_census.sh — see the
                # vocabulary entry above. Reads the sabotaged tree's own src/
                # (the census) and compiles with its own build/pcrec.
                PCREC="$pcrec" "${ARMT[@]}" bash "$tree/tests/codegen/run_wclass_census.sh" \
                    > "$work/wclass.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/wclass.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/wclass.log" | grep -oE '[0-9]+')"
                score_arm "$work/wclass.log" "$f" "wclass:${f:-ERR}fail/${p:-?}pass"
                ;;
            prefixinv)
                # K79 tests/codegen/run_prefix_invariance.sh — see the
                # vocabulary entry above. Compiles with the sabotaged tree's
                # own build/pcrec and reads the tree's own corpus slice.
                PCREC="$pcrec" "${ARMT[@]}" bash "$tree/tests/codegen/run_prefix_invariance.sh" \
                    > "$work/prefixinv.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/prefixinv.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/prefixinv.log" | grep -oE '[0-9]+')"
                score_arm "$work/prefixinv.log" "$f" "prefixinv:${f:-ERR}fail/${p:-?}pass"
                ;;
            fixedcaps)
                # [ENG-TDFA] U4c tests/captures/run_fixed_captures.sh -- see
                # the vocabulary entry above.
                PCREC="$pcrec" PROCS="$INNER_PROCS" TMPDIR="$work" \
                    "${ARMT[@]}" bash "$tree/tests/captures/run_fixed_captures.sh" > "$work/fixedcaps.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/fixedcaps.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/fixedcaps.log" | grep -oE '[0-9]+')"
                score_arm "$work/fixedcaps.log" "$f" "fixedcaps:${f:-ERR}fail/${p:-?}pass"
                ;;
            vmfree)
                # [ENG-TDFA] U4d tests/captures/run_split.sh -- see the
                # vocabulary entry above.
                PCREC="$pcrec" PROCS="$INNER_PROCS" TMPDIR="$work" \
                    "${ARMT[@]}" bash "$tree/tests/captures/run_split.sh" > "$work/vmfree.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/vmfree.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/vmfree.log" | grep -oE '[0-9]+')"
                score_arm "$work/vmfree.log" "$f" "vmfree:${f:-ERR}fail/${p:-?}pass"
                ;;
            spanstore)
                # [ENG-TDFA] tests/captures/run_span_store.sh -- see the
                # vocabulary entry above.
                PCREC="$pcrec" PROCS="$INNER_PROCS" TMPDIR="$work" \
                    "${ARMT[@]}" bash "$tree/tests/captures/run_span_store.sh" > "$work/spanstore.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/spanstore.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/spanstore.log" | grep -oE '[0-9]+')"
                score_arm "$work/spanstore.log" "$f" "spanstore:${f:-ERR}fail/${p:-?}pass"
                ;;
            finish)
                # [ENG-TDFA] tests/captures/run_finish.sh -- see the
                # vocabulary entry above.
                PCREC="$pcrec" PROCS="$INNER_PROCS" TMPDIR="$work" POPS="named declined fields big" ARTIFACTS= \
                    "${ARMT[@]}" bash "$tree/tests/captures/run_finish.sh" > "$work/finish.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/finish.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/finish.log" | grep -oE '[0-9]+')"
                score_arm "$work/finish.log" "$f" "finish:${f:-ERR}fail/${p:-?}pass"
                ;;
            moving)
                # [ENG-TDFA] step T2: the artifacts that hold a finish -- see
                # the vocabulary entry above. A plant in the generator that drops
                # a read leaves a register set and not read: here that is a
                # warning, so the row is judged by its answers. The suite's own
                # run keeps it an error (S5912, S5926, 2026-12-29).
                GENCFLAGS="-O1 -std=gnu11 -Wall -Wextra -Werror -Wno-error=unused-but-set-variable" \
                PCREC="$pcrec" PROCS="$INNER_PROCS" TMPDIR="$work" POPS= ARTIFACTS="guard declined named" \
                    "${ARMT[@]}" bash "$tree/tests/captures/run_finish.sh" > "$work/moving.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/moving.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/moving.log" | grep -oE '[0-9]+')"
                score_arm "$work/moving.log" "$f" "moving:${f:-ERR}fail/${p:-?}pass"
                ;;
            nomatchcaps)
                # K78 tests/codegen/run_nomatch_caps.sh — see the vocabulary
                # entry above. Compiles with the sabotaged tree's own
                # build/pcrec and reads the tree's own corpus slice.
                PCREC="$pcrec" "${ARMT[@]}" bash "$tree/tests/codegen/run_nomatch_caps.sh" \
                    > "$work/nomatchcaps.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/nomatchcaps.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/nomatchcaps.log" | grep -oE '[0-9]+')"
                score_arm "$work/nomatchcaps.log" "$f" "nomatchcaps:${f:-ERR}fail/${p:-?}pass"
                ;;
            dfastamps)
                # [OPT-REVEND] L2 tests/codegen/run_dfa_stamps.sh — see the
                # vocabulary entry above.
                PCREC="$pcrec" PROCS="$INNER_PROCS" TMPDIR="$work" \
                    "${ARMT[@]}" bash "$tree/tests/codegen/run_dfa_stamps.sh" > "$work/dfastamps.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/dfastamps.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/dfastamps.log" | grep -oE '[0-9]+')"
                score_arm "$work/dfastamps.log" "$f" "dfastamps:${f:-ERR}fail/${p:-?}pass"
                ;;
            revend)
                # [OPT-REVEND] L2 tests/codegen/run_rev_end.sh — see the
                # vocabulary entry above.
                PCREC="$pcrec" PROCS="$INNER_PROCS" TMPDIR="$work" \
                    "${ARMT[@]}" bash "$tree/tests/codegen/run_rev_end.sh" > "$work/revend.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/revend.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/revend.log" | grep -oE '[0-9]+')"
                score_arm "$work/revend.log" "$f" "revend:${f:-ERR}fail/${p:-?}pass"
                ;;
            endmark)
                # D164 B3 tests/endmark/run_b3_checks.sh — see the vocabulary
                # entry above.
                PCREC="$pcrec" PROCS="$INNER_PROCS" TMPDIR="$work" \
                    "${ARMT[@]}" bash "$tree/tests/endmark/run_b3_checks.sh" > "$work/endmark.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/endmark.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/endmark.log" | grep -oE '[0-9]+')"
                score_arm "$work/endmark.log" "$f" "endmark:${f:-ERR}fail/${p:-?}pass"
                ;;
            revtwin)
                # [OPT-REVEND] L2 tests/revend/run_window_twin.sh — see the
                # vocabulary entry above; SKIPS (not scored) without libpcre2.
                PCREC="$pcrec" TMPDIR="$work" \
                    "${ARMT[@]}" bash "$tree/tests/revend/run_window_twin.sh" > "$work/revtwin.log" 2>&1
                if grep -q '^SKIP:' "$work/revtwin.log"; then
                    skip_arm revtwin no-oracle
                else
                    p="$(grep -m1 '^checks passed:' "$work/revtwin.log" | grep -oE '[0-9]+')"
                    f="$(grep -m1 '^checks failed:' "$work/revtwin.log" | grep -oE '[0-9]+')"
                    score_arm "$work/revtwin.log" "$f" "revtwin:${f:-ERR}fail/${p:-?}pass"
                fi
                ;;
            casespell)
                # [FLAG-SPELL] tests/codegen/run_case_spelling_identity.sh —
                # see the vocabulary entry above. Its summary line is
                # `== case-spelling identity: P passed, F failed (...)`.
                PCREC="$pcrec" CC="$CC" TMPDIR="$work" \
                    "${ARMT[@]}" bash "$tree/tests/codegen/run_case_spelling_identity.sh" > "$work/casespell.log" 2>&1
                p="$(grep -m1 '^== case-spelling identity:' "$work/casespell.log" | sed -n 's/.*: \([0-9]*\) passed.*/\1/p')"
                f="$(grep -m1 '^== case-spelling identity:' "$work/casespell.log" | sed -n 's/.* \([0-9]*\) failed.*/\1/p')"
                score_arm "$work/casespell.log" "$f" "casespell:${f:-ERR}fail/${p:-?}pass"
                ;;
            startlanding)
                # [START-LANDING] tests/codegen/run_start_landing.sh — see the
                # vocabulary entry above.
                PCREC="$pcrec" PROCS="$INNER_PROCS" TMPDIR="$work" \
                    "${ARMT[@]}" bash "$tree/tests/codegen/run_start_landing.sh" > "$work/startlanding.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/startlanding.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/startlanding.log" | grep -oE '[0-9]+')"
                score_arm "$work/startlanding.log" "$f" "startlanding:${f:-ERR}fail/${p:-?}pass"
                ;;
            findall)
                # [FINDALL-NEXT] tests/findall/run_findall_tests.sh — see the
                # vocabulary entry above. SKIPS (not scored) without libpcre2.
                PCREC="$pcrec" PROCS="$INNER_PROCS" TMPDIR="$work" \
                    "${ARMT[@]}" bash "$tree/tests/findall/run_findall_tests.sh" > "$work/findall.log" 2>&1
                if grep -q '^SKIP: findall' "$work/findall.log"; then
                    skip_arm findall no-oracle
                else
                    p="$(grep '^checks passed:' "$work/findall.log" | tail -1 | grep -oE '[0-9]+')"
                    f="$(grep '^checks failed:' "$work/findall.log" | tail -1 | grep -oE '[0-9]+')"
                    score_arm "$work/findall.log" "$f" "findall:${f:-ERR}fail/${p:-?}pass"
                fi
                ;;
            subst)
                # [M4-SUBST] tests/subst/run_subst_tests.sh — see the
                # vocabulary entry above. Its last two lines are the totals.
                PCREC="$pcrec" TMPDIR="$work" \
                    "${ARMT[@]}" bash "$tree/tests/subst/run_subst_tests.sh" > "$work/subst.log" 2>&1
                p="$(grep '^checks passed:' "$work/subst.log" | tail -1 | grep -oE '[0-9]+')"
                f="$(grep '^checks failed:' "$work/subst.log" | tail -1 | grep -oE '[0-9]+')"
                score_arm "$work/subst.log" "$f" "subst:${f:-ERR}fail/${p:-?}pass"
                ;;
            twins)
                # [FINDALL-NEXT] tests/codegen/run_residual_twins.sh — see the
                # vocabulary entry above.
                PCREC="$pcrec" TMPDIR="$work" \
                    "${ARMT[@]}" bash "$tree/tests/codegen/run_residual_twins.sh" > "$work/twins.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/twins.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/twins.log" | grep -oE '[0-9]+')"
                score_arm "$work/twins.log" "$f" "twins:${f:-ERR}fail/${p:-?}pass"
                ;;
            memfnmanifest)
                # [MEMFN] C17 tests/memfn/run_site_manifest.sh — see the
                # vocabulary entry above. Reads the sabotaged tree's own src/
                # and manifest; needs neither PCREC nor LIBPCREC.
                "${ARMT[@]}" bash "$tree/tests/memfn/run_site_manifest.sh" "$tree" \
                    > "$work/memfnmanifest.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/memfnmanifest.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/memfnmanifest.log" | grep -oE '[0-9]+')"
                score_arm "$work/memfnmanifest.log" "$f" "memfnmanifest:${f:-ERR}fail/${p:-?}pass"
                ;;
            memfnarms)
                # [MEMFN] C5 tests/memfn/run_arm_pins.sh — see the vocabulary
                # entry above. Builds its fixture driver against the
                # sabotaged tree's own build/libpcrec.a.
                LIB="$tree/build/libpcrec.a" CC="$CC" TMPDIR="$work" \
                    "${ARMT[@]}" bash "$tree/tests/memfn/run_arm_pins.sh" \
                    > "$work/memfnarms.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/memfnarms.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/memfnarms.log" | grep -oE '[0-9]+')"
                score_arm "$work/memfnarms.log" "$f" "memfnarms:${f:-ERR}fail/${p:-?}pass"
                ;;
            memfnfinder)
                # [MEMFN] R17-b' B1 tests/memfn/run_finder.sh — see the
                # vocabulary entry above. Links the sabotaged tree's own
                # build/libpcrec.a and traces its own kit sources.
                LIB="$tree/build/libpcrec.a" CC="$CC" TMPDIR="$work" \
                    "${ARMT[@]}" bash "$tree/tests/memfn/run_finder.sh" \
                    > "$work/memfnfinder.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/memfnfinder.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/memfnfinder.log" | grep -oE '[0-9]+')"
                score_arm "$work/memfnfinder.log" "$f" "memfnfinder:${f:-ERR}fail/${p:-?}pass"
                ;;
            g2gate)
                # [MEMFN] R-15 memfn/tests/run_g2_gate.sh — see the
                # vocabulary entry above. Links the sabotaged tree's own
                # build/libpcrec.a (and builds its libpcrec_mftrace.a).
                CC="$CC" TMPDIR="$work" "${ARMT[@]}" bash "$tree/memfn/tests/run_g2_gate.sh" \
                    > "$work/g2gate.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/g2gate.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/g2gate.log" | grep -oE '[0-9]+')"
                score_arm "$work/g2gate.log" "$f" "g2gate:${f:-ERR}fail/${p:-?}pass"
                ;;
            g2pres)
                # [MEMFN] R-38 K38-2a memfn/tests/run_g2_pres.sh — see the
                # vocabulary entry above. Links the sabotaged tree's own
                # build/libpcrec.a; no ASan build (no row plants a read).
                LIB="$tree/build/libpcrec.a" CC="$CC" TMPDIR="$work" G2P_NOASAN=1 \
                    G2P_REC_WALL="${MECH_G2P_REC_WALL:-180}" \
                    "${ARMT[@]}" bash "$tree/memfn/tests/run_g2_pres.sh" > "$work/g2pres.log" 2>&1
                score_g2pres "$work/g2pres.log" g2pres
                ;;
            g2win)
                # [MEMFN] memfn/tests/run_g2_win.sh — see the vocabulary
                # entry above. Links the sabotaged tree's own build/libpcrec.a.
                LIB="$tree/build/libpcrec.a" CC="$CC" TMPDIR="$work" G2W_NOASAN=1 \
                    "${ARMT[@]}" bash "$tree/memfn/tests/run_g2_win.sh" > "$work/g2win.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/g2win.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/g2win.log" | grep -oE '[0-9]+')"
                score_arm "$work/g2win.log" "$f" "g2win:${f:-ERR}fail/${p:-?}pass"
                ;;
            g2pres-asan)
                # [MEMFN] R-38 K38-3 memfn/tests/run_g2_pres.sh WITH the
                # ASan+UBSan build (layout A, W-K4b) — see the vocabulary
                # entry above. Links the sabotaged tree's own build/libpcrec.a.
                LIB="$tree/build/libpcrec.a" CC="$CC" TMPDIR="$work" \
                    G2P_REC_WALL="${MECH_G2P_REC_WALL:-180}" \
                    "${ARMT[@]}" bash "$tree/memfn/tests/run_g2_pres.sh" > "$work/g2presasan.log" 2>&1
                score_g2pres "$work/g2presasan.log" g2pres-asan
                ;;
            g2v)
                # [MEMFN] R-47 U4 memfn/tests/run_g2_win.sh --v (G2-V) — see
                # the vocabulary entry above. Links the sabotaged tree's own
                # build/libpcrec.a and runs its build/pcrec.
                LIB="$tree/build/libpcrec.a" CC="$CC" TMPDIR="$work" \
                    "${ARMT[@]}" bash "$tree/memfn/tests/run_g2_win.sh" --v > "$work/g2v.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/g2v.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/g2v.log" | grep -oE '[0-9]+')"
                score_arm "$work/g2v.log" "$f" "g2v:${f:-ERR}fail/${p:-?}pass"
                ;;
            g2wv)
                # [MEMFN] R-64 U3 memfn/tests/run_g2_win.sh --wv (G2-WV) — see
                # the vocabulary entry above. Runs the sabotaged tree's own
                # build/pcrec.
                CC="$CC" TMPDIR="$work" \
                    "${ARMT[@]}" bash "$tree/memfn/tests/run_g2_win.sh" --wv > "$work/g2wv.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/g2wv.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/g2wv.log" | grep -oE '[0-9]+')"
                score_arm "$work/g2wv.log" "$f" "g2wv:${f:-ERR}fail/${p:-?}pass"
                ;;
            g2n)
                # [MEMFN] R-48 N3 memfn/tests/g2n/run_g2n.sh (G2-N) — see the
                # vocabulary entry above. Runs the sabotaged tree's own
                # build/pcrec. Its trailer is `g2n: DONE rc=N ...
                # failing_patterns=K`: the failure count is K, or 1 for a red
                # rc with K 0 (a floor or a missing result); no trailer scrapes
                # to nothing and scores unmeasured.
                PCREC_TMPDIR="$work" TMPDIR="$work" \
                    "${ARMT[@]}" bash "$tree/memfn/tests/g2n/run_g2n.sh" > "$work/g2n.log" 2>&1
                f="$(grep -m1 '^g2n: DONE ' "$work/g2n.log" | sed -n 's/.* rc=\([0-9]*\).*/\1/p')"
                k="$(grep -m1 '^g2n: DONE ' "$work/g2n.log" | sed -n 's/.* failing_patterns=\([0-9]*\).*/\1/p')"
                # [r229 F9] AN ENVIRONMENT FAULT IS NEVER A DETECTION: a missing tool
                # (`g2n: FAIL missing tools:`, rc 1 with patterns=0) or the host SKIP
                # (`g2n: SKIP`, skipped=1) is the absence of a measurement; skip_arm
                # names it, and a row whose every arm skipped reads INCONCLUSIVE.
                if grep -q '^g2n: FAIL missing tools:' "$work/g2n.log"; then
                    skip_arm g2n tool-missing
                elif grep -q '^g2n: SKIP ' "$work/g2n.log" || grep -q '^g2n: DONE .* skipped=1' "$work/g2n.log"; then
                    skip_arm g2n host-skip
                else
                    if [ -n "$f" ] && [ "$f" != 0 ]; then f="${k:-0}"; [ "$f" -gt 0 ] || f=1; fi
                    score_arm "$work/g2n.log" "$f" "g2n:${f:-ERR}fail"
                fi
                ;;
            memfnd27frame)
                # [MEMFN] span_pick 3.0b tests/memfn/d27_frame/run.sh — see
                # the vocabulary entry above. Links the sabotaged tree's own
                # build/libpcrec.a and the libpcrec_mftrace.a built here.
                if "$TIMEOUT_BIN" 900 make -C "$tree" build/libpcrec_mftrace.a > "$work/memfnd27frame.log" 2>&1; then
                    D27_OUT="$work/d27frame" D27_QUICK=1 TMPDIR="$work" \
                        "${ARMT[@]}" bash "$tree/tests/memfn/d27_frame/run.sh" >> "$work/memfnd27frame.log" 2>&1
                fi
                p="$(sed -n 's/^checks passed: //p' "$work/memfnd27frame.log" | tail -1)"
                f="$(sed -n 's/^checks failed: //p' "$work/memfnd27frame.log" | tail -1)"
                # A BROKEN FLOOR is a check that ran and failed, which run.sh does
                # not count (its `bad` flag): one failure. Any other non-zero end
                # with 0 failed (a driver that did not build or gave no verdict)
                # keeps its 0, which score_arm reads as stopped (review r362 F6).
                if [ "${f:-x}" = 0 ] && grep -q '^d27: .*, floors BROKEN' "$work/memfnd27frame.log"; then
                    f=1
                fi
                score_arm "$work/memfnd27frame.log" "$f" "memfnd27frame:${f:-ERR}fail/${p:-?}pass"
                ;;
            memfndeleg)
                # [MEMFN] C10 tests/memfn/run_deleg_sites.sh — see the
                # vocabulary entry above. Probes the sabotaged tree's own
                # build/libpcrec.a.
                LIB="$tree/build/libpcrec.a" CC="$CC" TMPDIR="$work" \
                    "${ARMT[@]}" bash "$tree/tests/memfn/run_deleg_sites.sh" \
                    > "$work/memfndeleg.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/memfndeleg.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/memfndeleg.log" | grep -oE '[0-9]+')"
                score_arm "$work/memfndeleg.log" "$f" "memfndeleg:${f:-ERR}fail/${p:-?}pass"
                ;;
            n2sample)
                # [MEMFN-ROWCON] N2 tests/memfn/run_n2_sample.sh — see the
                # vocabulary entry above. Builds its own -DMF_TRACE pcrec
                # from the sabotaged tree (N2_TREE = the tree, never git's).
                CC="$CC" TMPDIR="$work" JOBS="$JOBS" \
                    "${ARMT[@]}" bash "$tree/tests/memfn/run_n2_sample.sh" "$tree" \
                    > "$work/n2sample.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/n2sample.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/n2sample.log" | grep -oE '[0-9]+')"
                score_arm "$work/n2sample.log" "$f" "n2sample:${f:-ERR}fail/${p:-?}pass"
                ;;
            memfnnomem)
                # K222 tests/memfn/run_nomem.sh — see the vocabulary entry
                # above. It prints one trailer per build: the counts are summed.
                CC="$CC" TMPDIR="$work" "${ARMT[@]}" bash "$tree/tests/memfn/run_nomem.sh" \
                    > "$work/memfnnomem.log" 2>&1
                p="$(awk '/^checks passed:/ { n += $3; k++ } END { if (k) print n }' "$work/memfnnomem.log")"
                f="$(awk '/^checks failed:/ { n += $3; k++ } END { if (k == 2) print n }' "$work/memfnnomem.log")"
                score_arm "$work/memfnnomem.log" "$f" "memfnnomem:${f:-ERR}fail/${p:-?}pass"
                ;;
            memfnarch)
                # [MEMFN] C4 tests/memfn/run_arch_blind.sh — see the
                # vocabulary entry above. Reads the sabotaged tree's own
                # files; plants come from $CC.
                CC="$CC" TMPDIR="$work" "${ARMT[@]}" bash "$tree/tests/memfn/run_arch_blind.sh" "$tree" \
                    > "$work/memfnarch.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/memfnarch.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/memfnarch.log" | grep -oE '[0-9]+')"
                score_arm "$work/memfnarch.log" "$f" "memfnarch:${f:-ERR}fail/${p:-?}pass"
                ;;
            memfnforms)
                # [MEMFN] C12/C13/C14 tests/memfn/run_form_checks.sh — see the
                # vocabulary entry above.
                CC="$CC" TMPDIR="$work" "${ARMT[@]}" bash "$tree/tests/memfn/run_form_checks.sh" "$tree" \
                    > "$work/memfnforms.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/memfnforms.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/memfnforms.log" | grep -oE '[0-9]+')"
                score_arm "$work/memfnforms.log" "$f" "memfnforms:${f:-ERR}fail/${p:-?}pass"
                ;;
            memfnreach)
                # [MEMFN] tests/memfn/run_handoff_reach.sh — see the vocabulary
                # entry above. Compiles with the sabotaged tree's own pcrec.
                PCREC="$pcrec" TMPDIR="$work" "${ARMT[@]}" bash "$tree/tests/memfn/run_handoff_reach.sh" "$tree" \
                    > "$work/memfnreach.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/memfnreach.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/memfnreach.log" | grep -oE '[0-9]+')"
                score_arm "$work/memfnreach.log" "$f" "memfnreach:${f:-ERR}fail/${p:-?}pass"
                ;;
            memfntargets)
                # [XARCH-DEV] K0 tests/memfn/run_targets.sh — see the
                # vocabulary entry above. Links the sabotaged tree's own
                # build/libpcrec.a and reads its own memfn/src/targets.def.
                LIBPCREC="$tree/build/libpcrec.a" CC="$CC" TMPDIR="$work" \
                    "${ARMT[@]}" bash "$tree/tests/memfn/run_targets.sh" \
                    > "$work/memfntargets.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/memfntargets.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/memfntargets.log" | grep -oE '[0-9]+')"
                score_arm "$work/memfntargets.log" "$f" "memfntargets:${f:-ERR}fail/${p:-?}pass"
                ;;
            simdfloor)
                # [MEMFN] R-13 tests/memfn/run_simd_floor.sh -- see the
                # vocabulary entry above. The sabotaged tree's own pcrec.
                PCREC="$pcrec" CC="$CC" TMPDIR="$work" "${ARMT[@]}" bash "$tree/tests/memfn/run_simd_floor.sh" "$tree" \
                    > "$work/simdfloor.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/simdfloor.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/simdfloor.log" | grep -oE '[0-9]+')"
                score_arm "$work/simdfloor.log" "$f" "simdfloor:${f:-ERR}fail/${p:-?}pass"
                ;;
            g2simd)
                # [MEMFN] R-13 memfn/tests/run_g2_simd.py --quick -- see the
                # vocabulary entry above. Links "$tree/build/libpcrec.a".
                TMPDIR="$work" "${ARMT[@]}" python3 "$tree/memfn/tests/run_g2_simd.py" --root "$tree" --quick \
                    > "$work/g2simd.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/g2simd.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/g2simd.log" | grep -oE '[0-9]+')"
                score_arm "$work/g2simd.log" "$f" "g2simd:${f:-ERR}fail/${p:-?}pass"
                ;;
            simdguarded)
                # [MEMFN] RQ-3 tests/memfn/run_simd_guarded.sh — see the
                # vocabulary entry above. Builds the witness compiler from
                # "$tree"; the plain side is the sabotaged tree's own pcrec.
                PCREC="$pcrec" CC="$CC" TMPDIR="$work" "${ARMT[@]}" bash "$tree/tests/memfn/run_simd_guarded.sh" "$tree" --every 40 \
                    > "$work/simdguarded.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/simdguarded.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/simdguarded.log" | grep -oE '[0-9]+')"
                score_arm "$work/simdguarded.log" "$f" "simdguarded:${f:-ERR}fail/${p:-?}pass"
                ;;
            rank)
                # [MEMFN] RQ-2 tests/memfn/run_rank.sh — see the vocabulary
                # entry above. Builds the probe compiler from "$tree".
                CC="$CC" TMPDIR="$work" "${ARMT[@]}" bash "$tree/tests/memfn/run_rank.sh" "$tree" \
                    > "$work/rank.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/rank.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/rank.log" | grep -oE '[0-9]+')"
                score_arm "$work/rank.log" "$f" "rank:${f:-ERR}fail/${p:-?}pass"
                ;;
            memfnstamps)
                # [MEMFN] C11 tests/memfn/run_libc_census.sh --quick — see the
                # vocabulary entry above. Reads the sabotaged tree's own
                # build/pcrec and compiles with $CC.
                CC="$CC" "${ARMT[@]}" bash "$tree/tests/memfn/run_libc_census.sh" "$tree" --quick \
                    > "$work/memfnstamps.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/memfnstamps.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/memfnstamps.log" | grep -oE '[0-9]+')"
                score_arm "$work/memfnstamps.log" "$f" "memfnstamps:${f:-ERR}fail/${p:-?}pass"
                ;;
            candoracle)
                # [START-TABLE] C2 — see the vocabulary entry above. The
                # script builds its own two trace compilers from "$tree".
                CC="$CC" TMPDIR="$work" "${ARMT[@]}" bash "$tree/tests/codegen/run_cand_oracle.sh" "$tree" \
                    > "$work/candoracle.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/candoracle.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/candoracle.log" | grep -oE '[0-9]+')"
                score_arm "$work/candoracle.log" "$f" "candoracle:${f:-ERR}fail/${p:-?}pass"
                ;;
            precommit)
                TMPDIR="$work" "${ARMT[@]}" bash "$tree/scripts/tests/pre_commit_gates.test" \
                    > "$work/precommit.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/precommit.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/precommit.log" | grep -oE '[0-9]+')"
                score_arm "$work/precommit.log" "$f" "precommit:${f:-ERR}fail/${p:-?}pass"
                ;;
            emitsweep)
                # [START-TABLE] C0 — see the vocabulary entry above. Both
                # self-tests print `checks passed:`/`checks failed:`; the arm
                # sums them, and a missing count is the documented ERR cell.
                { PCREC="$tree/build/pcrec" TMPDIR="$work" \
                      "${ARMT[@]}" bash "$tree/scripts/tests/emit_sweep.py.test"
                  TMPDIR="$work" "${ARMT[@]}" bash "$tree/scripts/tests/trace_diff.py.test"; } \
                    > "$work/emitsweep.log" 2>&1
                p="$(grep '^checks passed:' "$work/emitsweep.log" | grep -oE '[0-9]+' | awk '{s+=$1; n++} END {if (n == 2) print s}')"
                f="$(grep '^checks failed:' "$work/emitsweep.log" | grep -oE '[0-9]+' | awk '{s+=$1; n++} END {if (n == 2) print s}')"
                score_arm "$work/emitsweep.log" "$f" "emitsweep:${f:-ERR}fail/${p:-?}pass"
                ;;
            axesreg)
                # [CHK-2] tests/registry/axes_registry_check.sh -- see the
                # vocabulary entry above. The sabotaged tree's own binaries.
                PCREC="$tree/build/pcrec" PCREC_HARNESS="$tree/build/pcrec-harness" \
                    TMPDIR="$work" \
                    "${ARMT[@]}" bash "$tree/tests/registry/axes_registry_check.sh" \
                    > "$work/axesreg.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/axesreg.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/axesreg.log" | grep -oE '[0-9]+')"
                score_arm "$work/axesreg.log" "$f" "axesreg:${f:-ERR}fail/${p:-?}pass"
                ;;
            axesmemfn)
                # [RUNAXES] see the vocabulary entry above.
                PCREC="$tree/build/pcrec" TMPDIR="$work" SKIP_ORACLE=1 \
                    MEMFN_REACH_ONLY=1 MEMFN_EVERY=40 AXES="--memfn" \
                    "${ARMT[@]}" bash "$tree/tests/axes/run_axes.sh" \
                    > "$work/axesmemfn.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/axesmemfn.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/axesmemfn.log" | grep -oE '[0-9]+')"
                score_arm "$work/axesmemfn.log" "$f" "axesmemfn:${f:-ERR}fail/${p:-?}pass"
                ;;
            fallbacktable)
                # [decfb B0] see the vocabulary entry above. The script builds
                # three reference compilers from "$tree"'s sources into its
                # own workdir (TMPDIR=$work) and reads $tree/build/pcrec.
                CC="$CC" PCREC="$tree/build/pcrec" TMPDIR="$work" \
                    "${ARMT[@]}" bash "$tree/tests/codegen/run_fallback_table.sh" \
                    > "$work/fallbacktable.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/fallbacktable.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/fallbacktable.log" | grep -oE '[0-9]+')"
                score_arm "$work/fallbacktable.log" "$f" "fallbacktable:${f:-ERR}fail/${p:-?}pass"
                ;;
            casemap)
                # [SUBST-CASE] see the vocabulary entry above.
                "${ARMT[@]}" python3 -I "$tree/tests/oracle/case_map_check.py" \
                    > "$work/casemap.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/casemap.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/casemap.log" | grep -oE '[0-9]+')"
                score_arm "$work/casemap.log" "$f" "casemap:${f:-ERR}fail/${p:-?}pass"
                ;;
            core)
                # [REVW.U L5-R0/R2] tests/core/run_core_tests.sh — the unit
                # tier for a helper that belongs to no single feature. Its
                # first (and today only) check is the saturating-arithmetic
                # agreement (pcrec_sat_add/pcrec_vm_fadd and their _mul
                # siblings; pcrec_sat_add/pcrec_sat_mul is the primitive
                # src/opt/mrl.c and src/opt/callgraph.c both call since
                # [PATFACTS] step 3.6 unified them) — ITS OWN ARM rather than
                # `mrl`/`vm`/anything emitter-side, because what it guards
                # spans two files in two directories and belongs to none of
                # their existing arms. Needs no `pcrec` CLI at all — it links
                # the sabotaged tree's own `libpcrec.a` directly and calls
                # the shipped functions in-process, so `LIBPCREC` (not
                # `PCREC`) is what points it at the tree under test.
                #
                # A ROW ON THIS ARM SCORES `corpus:0fail`/every other arm
                # green BY DESIGN on at least one of its four sabotage
                # stories (lens 5's own list): an under-estimating boundary
                # slip in `pcrec_sat_mul` is the SAFE direction (saturation
                # under-estimates on purpose), so it changes no answer
                # anywhere in the tree — this arm is the only net that can
                # see it at all.
                #
                # REGISTERED BEFORE THE ROWS THAT NAME IT (R31 C11): this
                # vocabulary is CLOSED, and a row naming a word that does not
                # exist yet scores UNKNOWN-SUITE, which is "not measured"
                # rather than "not detected".
                LIBPCREC="$tree/build/libpcrec.a" "${ARMT[@]}" bash "$tree/tests/core/run_core_tests.sh" \
                    > "$work/core.log" 2>&1
                # The LAST summary pair, not the first: run_core_tests.sh
                # tees its sub-binaries' own `checks passed:/failed:` blocks
                # (sat_arith_check, alloc_check, ...) before printing its
                # own total, so `grep -m1` scored the first sub-binary's
                # 0 failures and was blind to every check the runner
                # itself ran after it (S792, [FLAG-ACCESS] triage 2026-10-10).
                p="$(grep '^checks passed:' "$work/core.log" | tail -1 | grep -oE '[0-9]+')"
                f="$(grep '^checks failed:' "$work/core.log" | tail -1 | grep -oE '[0-9]+')"
                score_arm "$work/core.log" "$f" "core:${f:-ERR}fail/${p:-?}pass"
                ;;
            trailcompact)
                # [K134] tests/vm/run_trail_compact.sh -- see the vocabulary
                # entry above.
                PCREC="$pcrec" CC="$CC" TMPDIR="$work" \
                    "${ARMT[@]}" bash "$tree/tests/vm/run_trail_compact.sh" > "$work/trailcompact.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/trailcompact.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/trailcompact.log" | grep -oE '[0-9]+')"
                score_arm "$work/trailcompact.log" "$f" "trailcompact:${f:-ERR}fail/${p:-?}pass"
                ;;
            ceiling)
                # [K236] tests/vm/run_subject_ceiling.sh -- see the vocabulary
                # entry above.
                PCREC="$pcrec" CC="$CC" TMPDIR="$work" \
                    "${ARMT[@]}" bash "$tree/tests/vm/run_subject_ceiling.sh" > "$work/ceiling.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/ceiling.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/ceiling.log" | grep -oE '[0-9]+')"
                score_arm "$work/ceiling.log" "$f" "ceiling:${f:-ERR}fail/${p:-?}pass"
                ;;
            skippins)
                # tests/codegen/run_skip_pins.sh -- see the vocabulary entry above.
                PCREC="$pcrec" "${ARMT[@]}" bash "$tree/tests/codegen/run_skip_pins.sh" > "$work/skippins.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/skippins.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/skippins.log" | grep -oE '[0-9]+')"
                score_arm "$work/skippins.log" "$f" "skippins:${f:-ERR}fail/${p:-?}pass"
                ;;
            ctextascii)
                # [EMIT-BIDI] tests/codegen/run_ctext_ascii.sh -- see the
                # vocabulary entry above.
                PCREC="$pcrec" CC="$CC" TMPDIR="$work" \
                    "${ARMT[@]}" bash "$tree/tests/codegen/run_ctext_ascii.sh" > "$work/ctextascii.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/ctextascii.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/ctextascii.log" | grep -oE '[0-9]+')"
                score_arm "$work/ctextascii.log" "$f" "ctextascii:${f:-ERR}fail/${p:-?}pass"
                ;;
            stmtwriter)
                # [VMREC] tests/codegen/run_stmt_writer.sh -- see the
                # vocabulary entry above. Static: reads the planted tree.
                "${ARMT[@]}" bash "$tree/tests/codegen/run_stmt_writer.sh" > "$work/stmtwriter.log" 2>&1
                p="$(grep -m1 '^checks passed:' "$work/stmtwriter.log" | grep -oE '[0-9]+')"
                f="$(grep -m1 '^checks failed:' "$work/stmtwriter.log" | grep -oE '[0-9]+')"
                score_arm "$work/stmtwriter.log" "$f" "stmtwriter:${f:-ERR}fail/${p:-?}pass"
                ;;
            *)
                suite_bits+=("UNKNOWN-SUITE:$suite")
                ;;
            esac
        }
        for suite in $SAB_SUITES; do arm_run; done

        # THE SKIP MUST NEVER READ AS A PASS. TWO arms can decline to run —
        # `pc3` and, since [M6.6.2] wave E2, `laexpand`; both need libpcre2 —
        # and a skipped oracle contributes no evidence in either direction. So a row whose ONLY nets skipped is
        # INCONCLUSIVE, never UNDETECTED (which is a finding, and would be a
        # false one), and a row that did run something still carries the skip
        # visibly in its verdict, because "caught by nothing" means something
        # different when one of the nets was not in the water.
        verdict="DETECTED"
        if [ "$any_nocompile" -eq 1 ] && [ "${SAB_EXPECT:-DETECTED}" = "COMPILE-CATCH" ]; then
            verdict="DETECTED-BUILD (the designed compile-time catch fired: $(IFS=' '; echo "${nocompile_arms[*]}"))"
        elif [ "$any_nocompile" -eq 1 ]; then
            verdict="ANOMALY (the plant does not compile: $(IFS=' '; echo "${nocompile_arms[*]}") -- a compile failure is not a catch; make the plant warning-clean)"
        elif [ "$any_ran" -eq 0 ] && [ "$any_skip" -eq 1 ]; then
            verdict="INCONCLUSIVE -- every assigned suite SKIPPED ($(IFS=' '; echo "${skipped_cells[*]}"))"
        elif [ "$any_ran" -eq 0 ] && [ "$any_anom" -eq 1 ]; then
            verdict="ANOMALY (every assigned check binary failed to build)"
        elif [ "$any_ran" -eq 0 ] && [ "$any_unmeasured" -eq 1 ]; then
            # score_arm's outcome when EVERY assigned arm was unmeasured:
            # name the arms (each token carries no-log/no-count-scraped plus
            # the log file), never fall through to the bare "no suite ran".
            verdict="ANOMALY (no assigned arm produced a measurement: $(IFS=' '; echo "${unmeasured_arms[*]}"))"
        elif [ "$any_ran" -eq 0 ]; then
            verdict="ANOMALY (no suite ran)"
        elif [ "$any_fail" -eq 0 ] && [ "$any_unmeasured" -eq 1 ]; then
            # [srMech 2026-08-25, Frank's ruling on S155] AN INSTRUMENT THE
            # ROW DEPENDS ON DID NOT RUN, so ZERO CHECKS FAILED is the absence
            # of a measurement rather than a finding -- exactly the reading
            # the `any_skip` branch above refuses for a missing ORACLE, and
            # refused here for a missing SANITIZER. Placed BEFORE the
            # UNDETECTED branch and AFTER nothing else, so a row whose other
            # arms DID catch the edit still reads DETECTED: `any_fail`
            # outranks this, which is why it is the guard on this branch.
            verdict="ANOMALY (an assigned arm could not perform its measurement: $(IFS=' '; echo "${unmeasured_arms[*]}") -- see its log)"
        elif [ "$any_fail" -eq 0 ]; then
            verdict="**UNDETECTED -- ZERO CHECKS FAILED**"
        fi
        # ---- SCORE THE VERDICT AGAINST THE ROW'S EXPECTATION ----
        # [DD-14 wave B+C] S19's lesson applied as a MECHANISM. The finding is
        # no longer "this row was caught by nothing" -- which is only a finding
        # when nobody expected it -- but "this row did not do what its
        # definition SAYS it does". The two directions are both findings and
        # both fail the run:
        #
        #   expect DETECTED, got UNDETECTED -- a guard regressed, or the row's
        #       population was never adequate. The original finding, unchanged.
        #   expect UNDETECTED, got DETECTED -- the row's claim has EXPIRED: a
        #       later wave grew the population that closes it. The expectation
        #       is now a lie and must be re-measured and flipped. This is the
        #       known_fail ratchet's "now passing" shape, and it is why an
        #       expected-UNDETECTED row is not a place to park a dead sabotage.
        #
        # INCONCLUSIVE and ANOMALY are scored against NEITHER: they are the
        # absence of a measurement, and an absent measurement must never
        # satisfy an expectation (the same reason a SKIP is not a PASS above).
        expect="${SAB_EXPECT:-DETECTED}"
        case "$verdict" in
            DETECTED)              actual="DETECTED"   ;;
            DETECTED-BUILD*)       actual="DETECTED-BUILD" ;;
            \*\*UNDETECTED*)        actual="UNDETECTED" ;;
            *)                     actual="OTHER"      ;;
        esac
        if [ "$actual" = "UNDETECTED" ] && [ "$expect" = "UNDETECTED" ]; then
            verdict="UNDETECTED (EXPECTED -- see this row's SAB_DOC_FIGURE for what would close it)"
        elif [ "$actual" = "DETECTED" ] && [ "$expect" = "UNDETECTED" ]; then
            verdict="NOW DETECTED -- re-measure and flip the expectation ***UNEXPECTED***"
        elif [ "$actual" = "UNDETECTED" ] && [ "$expect" = "DETECTED" ]; then
            verdict="$verdict ***UNEXPECTED***"
        elif [ "$expect" = "COMPILE-CATCH" ] && [ "$actual" = "DETECTED" ] && [ "$SAB_CATCH_OPTIONAL" = "1" ]; then
            verdict="DETECTED (by the checks; the declared compile-time catch is environment-dependent and did not fire here)"
        elif [ "$expect" = "COMPILE-CATCH" ] && { [ "$actual" = "DETECTED" ] || [ "$actual" = "UNDETECTED" ]; }; then
            # the declared compile-time catch did not fire: no arm's artifact
            # failed to compile, whatever else did or did not fail
            verdict="**UNDETECTED -- NO ARM'S ARTIFACT FAILED TO COMPILE (SAB_EXPECT=COMPILE-CATCH wanted one)** ***UNEXPECTED***"
        fi

        # The suffix NAMES the arms that skipped rather than assuming `pc3`:
        # with one skipped arm it renders exactly as it always did.
        [ "$any_ran" -gt 0 ] && [ "$any_skip" -eq 1 ] && \
            verdict="$verdict ($(IFS=' '; echo "${skipped_cells[*]}"))"
        [ "$any_ran" -gt 0 ] && [ "$any_anom" -eq 1 ] && \
            verdict="$verdict + ANOMALY (a check binary failed to build)"

        [ "$any_fail" -eq 1 ] && [ "${#red_arms[@]}" -gt 0 ] && \
            verdict="$verdict (not by ${red_arms[*]}: the clean tree does not pass there)"

        [ "${#zero_arms[@]}" -eq 0 ] || case "$verdict" in DETECTED*)
            printf '%s\t%s\n' "$SAB_ID" "$(IFS=' '; echo "${zero_arms[*]}")" >> "$results_file.zero" ;;
        esac
        bits_joined="$(IFS=,; echo "${suite_bits[*]}")"
        printf '%s\t%s\t%s\t%s\t%s\t%s\n' \
            "$SAB_ID" "$SAB_FILE" "$SAB_DESC" "$SAB_SUITES" "$bits_joined" "$verdict"

        if [ "$KEEP" = "1" ]; then
            echo "KEEP=1: $SAB_ID tree + logs kept at $work" >&2
        else
            rm -rf "$work"
        fi
    )
}

_clean_arm_selftest || exit 2

# ---- run all requested sabotages ------------------------------------------
#
# Serial by default (PROCS=1): a correct, diffable matrix first. PROCS>1 runs
# sabotages concurrently — safe because run_one is already fully isolated per
# sabotage — with rows merged in sabotages/ listing order so the matrix output
# is byte-identical to a serial run's.

results_file="$(mktemp "$MECH_SCRATCH/results.XXXXXX")"
: > "$results_file"

# MECH_TIMES_OUT=FILE appends `ID<TAB>SECONDS` per finished row (ID = the S-id, as the id arguments spell it): the
# per-row wall the cloud shard tables are weighted by (tests/ci/cloud_mech_shard.sh, tests/ci/cloud_units_plan.py mech).
# Clean-tree runs and the waits for them are left out: they belong to the run, not to the row that asked first.
# Observation only: the row's stdout and verdict are run_one's own.
run_one_timed() {
    local f=$1 t0=$SECONDS b row_spent spent
    b=$(basename "$f" .sh)
    row_spent="$MECH_SCRATCH/_clean/spent.$$.$b"
    run_one "$f"
    if [ -n "${MECH_TIMES_OUT:-}" ]; then
        spent=$(cat "$row_spent" 2>/dev/null | awk '{ s += $1 } END { print s + 0 }')
        printf '%s\t%d\n' "${b%%_*}" $((SECONDS - t0 - spent)) >> "$MECH_TIMES_OUT"
    fi
}

if [ "$PROCS" -gt 1 ] && [ "${#sab_files[@]}" -gt 1 ]; then
    rowdir="$(mktemp -d "$MECH_SCRATCH/rows.XXXXXX")"
    # [TT-MECHPAR] a SLOT POOL, not a FIFO: launch the next row the moment ANY
    # running row exits. The old throttle waited on the OLDEST row's pid, so
    # one slow row at the head of the list (S159's 12-minute recursion suite)
    # held every slot closed once its three companions had finished -- one
    # process busy on a 16-core box (docs/dev/lanes/mechpar_profile.md).
    # `jobs -pr` (running jobs only) is bash 3.2-safe, where `wait -n` (4.3+)
    # silently no-ops (the [MACPORT] gap); a short poll replaces the blocking
    # wait, at 0.2 s against rows that run for tens of seconds to minutes.
    for f in "${sab_files[@]}"; do
        while [ "$(jobs -pr | wc -l)" -ge "$PROCS" ]; do
            sleep 0.2
        done
        echo "-- running $(basename "$f") --" >&2
        run_one_timed "$f" > "$rowdir/$(basename "$f").row" &
    done
    wait
    for f in "${sab_files[@]}"; do
        cat "$rowdir/$(basename "$f").row" >> "$results_file" 2>/dev/null || true
    done
    cat "$results_file" >&2
else
    for f in "${sab_files[@]}"; do
        echo "-- running $(basename "$f") --" >&2
        run_one_timed "$f" | tee -a "$results_file" >&2
    done
fi
# run_one's stdout IS the tsv row; tee above sent it to stderr for a progress
# view too, so re-extract just the tab-separated rows for the table below
# [MACPORT] was `grep -P '^\S+\t'` — BSD grep has no -P, so on this box the
# row filter emitted a usage error and ZERO rows, which the completeness
# check below then (correctly) treated as lost measurements. Same selection,
# ERE + bash ANSI-C quoting for the tab.
grep -E $'^[^[:space:]]+\t' "$results_file" > "$results_file.rows" || true

echo
echo "== detection matrix =="
{
    printf 'id\tfile\tedit\tsuites run\tresults\tverdict\n'
    cat "$results_file.rows"
} | column -t -s "$(printf '\t')"

if [ "$REACH_ONLY" = "1" ]; then
    # [MECH-REACHONLY] own summary + the TOOL: DONE rc=N trailer
    # (scripts/CLAUDE.md "THE COMPLETION CONVENTION"). Counters read the
    # verdict column's first word only (a description may say anything).
    ro_count() { awk -F'\t' -v re="$1" '$NF ~ re {n++} END {print n + 0}' "$results_file.rows"; }
    ro_reached="$(ro_count '^REACHED')"
    ro_unreached="$(ro_count '^UNREACHED')"
    ro_declared="$(ro_count '^declared-UNREACHED')"
    ro_now="$(ro_count '^NOW-REACHED')"
    ro_noprobe="$(ro_count '^NO-PROBE')"
    ro_vacuous="$(ro_count '^VACUOUS-PROBE')"
    ro_famskip="$(ro_count '^SKIPPED-other-family')"
    # `total` is otherwise set below this block (after the verdict counters),
    # which this mode exits before reaching: under `set -u` the unset read
    # killed the run before its DONE trailer.
    total="$(wc -l < "$results_file.rows" | tr -d ' ')"
    echo
    if [ "$total" -ne "${#sab_files[@]}" ]; then
        echo "*** FATAL: ${#sab_files[@]} row(s) requested but only $total arrived. ***"
        echo "mech-reach-only: DONE rc=2 rows=$total (incomplete) at $SHA"
        exit 2
    fi
    if [ "$ro_unreached" -gt 0 ]; then
        echo "*** $ro_unreached row(s) NOT declared UNREACHED read unreached: ***"
        awk -F'\t' '$NF ~ /^UNREACHED/ {print "    - " $1 "\t" $5}' "$results_file.rows"
    fi
    if [ "$ro_now" -gt 0 ]; then
        echo "*** $ro_now row(s) declare UNREACHED but now reach (not a failure; flip SAB_EXPECT): ***"
        awk -F'\t' '$NF ~ /^NOW-REACHED/ {print "    - " $1}' "$results_file.rows"
    fi
    if [ "$ro_vacuous" -gt 0 ]; then
        echo "*** $ro_vacuous row(s) have a probe that passes under both fake compilers: ***"
        awk -F'\t' '$NF ~ /^VACUOUS-PROBE/ {print "    - " $1}' "$results_file.rows"
    fi
    ro_rc=0; [ "$((ro_unreached + ro_vacuous))" -gt 0 ] && ro_rc=1
    rm -f "$results_file" "$results_file.rows"
    if [ "$KEEP" != "1" ]; then
        [ -n "${rowdir:-}" ] && rm -rf "$rowdir"
        [ -n "$CLEAN_TREE" ] && [ "$MADE_SCRATCH" = "1" ] && rm -rf "$MECH_SCRATCH/_clean"
        [ "$MADE_SCRATCH" = "1" ] && rmdir "$MECH_SCRATCH" 2>/dev/null
    fi
    echo "mech-reach-only: DONE rc=$ro_rc rows=$total reached=$ro_reached unreached=$ro_unreached declared-unreached=$ro_declared now-reached=$ro_now no-probe=$ro_noprobe other-family-skipped=$ro_famskip vacuous=$ro_vacuous at $SHA"
    exit "$ro_rc"
fi

# [MECH-NOCOMPILE] ceiling on the run's anomalies; 0 = every row measured.
# Every designed compile-time catch is declared (COMPILE-CATCH), so the
# expected count is 0.
ANOMALY_CEILING_PIN=0
ANOMALY_CEILING="${MECH_ANOMALY_CEILING:-$ANOMALY_CEILING_PIN}"

# K225: what the clean-tree runs cost, and any arm the clean tree fails.
for d in "$MECH_SCRATCH"/_clean/baseline/*.log.done; do
    [ -e "$d" ] || continue
    l="${d%.done}"
    b="${l##*/}"
    echo "clean-tree run: ${b%.log} $(cat "$d") s"
    # no record at all is an arm that gave no count
    if ! awk -F'\t' '$1 == "arm" { n++; if ($3 "" != "0") r = 1 } END { exit !(n && !r) }' "$l"; then
        echo "*** THE CLEAN TREE DOES NOT PASS THIS ARM (no plant's red on it counts; on harness, only a case the clean tree passes): ***"
        head -12 "$l" | sed 's/^/    /'
    fi
done
echo
# [admin1007] EVERY counter below reads the VERDICT COLUMN (the last tab
# field) ONLY, via `vcount`/`vrows` (defined with the argument parsing, where
# SELFCHECK_VERDICT_COLUMN=1 proves them).
unexpected="$(vcount 'UNEXPECTED')"
undetected="$(vcount 'UNDETECTED')"
anomalies="$(vcount 'ANOMALY|APPLY-FAILED|BUILD-FAILED|FATAL')"
oracle_skipped="$(vcount 'SKIPPED-no-oracle')"
# [r181 MATRIX-1] the other skip classes, counted from the same verdict text
# (skip_arm's `SKIPPED-<class>:<arm>` tokens), never folded into oracle_skipped.
git_skipped="$(vcount 'SKIPPED-no-git-history')"
retired_skipped="$(vcount 'SKIPPED-retired')"
other_skipped="$(vcount 'SKIPPED-other-family')"
# [MECH-REACH] counted BESIDE undetected/anomalies rather than folded into
# either: an UNREACHED row is neither "the guards saw it" nor "the guards
# missed it" -- it is "the witness was not there to look", which is a third
# thing and the one this mechanism exists to make countable.
unreached="$(vcount 'UNREACHED|NOW REACHED')"
total="$(wc -l < "$results_file.rows" | tr -d ' ')"

# The denominator guard: `total` above is derived from the rows that ARRIVED,
# which is the same source as the numerators — a sabotage that produced no row
# (a definition failing validation, or a lost parallel worker) would silently
# shrink the matrix and 19/19 would read as 20/20. Count the DEMAND side from
# the sabotages/ listing instead and refuse the mismatch loudly.
if [ "$total" -ne "${#sab_files[@]}" ]; then
    echo "*** FATAL: ${#sab_files[@]} sabotage(s) requested but only $total row(s) arrived. ***"
    echo "*** A sabotage that vanishes is a lost measurement, never a smaller matrix. ***"
    for f in "${sab_files[@]}"; do
        id="$(basename "$f" | sed -E 's/^(S[0-9]+)[-_].*/\1/')"
        grep -q "^$id	" "$results_file.rows" || echo "    - missing: $(basename "$f")"
    done
    rm -f "$results_file" "$results_file.rows"
    exit 2
fi

if [ "${unexpected:-0}" -gt 0 ]; then
    echo "*** $unexpected of $total sabotage(s) did NOT match the expectation their definition states. ***"
    echo "*** That is not a bug in this script -- it is the finding it exists to surface. ***"
    echo "*** A row reading 'NOW DETECTED' has an EXPIRED claim: some later wave grew the      ***"
    echo "*** population that closes it. Re-MEASURE it, then flip its SAB_EXPECT -- do not     ***"
    echo "*** simply delete the row, and do not leave the stale expectation standing.          ***"
    vrows 'UNEXPECTED' | cut -f1,6 | sed 's/^/    - /'
fi
if [ "${anomalies:-0}" -gt 0 ]; then
    echo "*** $anomalies sabotage(s) hit an ANOMALY (anchor drift, build failure, or archive failure) and were NOT measured. ***"
    vrows 'ANOMALY|APPLY-FAILED|BUILD-FAILED|FATAL' | cut -f1 | sed 's/^/    - /'
fi
if [ "${unreached:-0}" -gt 0 ]; then
    echo "*** $unreached row(s) reported UNREACHED: the row's own WITNESS does not reach the      ***"
    echo "*** sabotaged site on the CLEAN tree, so the row certifies nothing. It was NOT built    ***"
    echo "*** or run. Re-POINT the witness at a live one (and say so in the row's header) --      ***"
    echo "*** do not delete the row, and do not read a DETECTED/UNDETECTED verdict off a row      ***"
    echo "*** whose witness has expired. 'NOW REACHED' is the other direction: a row that         ***"
    echo "*** DECLARES its witness dead and was found live. Re-measure, then flip SAB_EXPECT.     ***"
    vrows 'UNREACHED|NOW REACHED' | cut -f1,5,6 | sed 's/^/    - /'
fi
if [ "${oracle_skipped:-0}" -gt 0 ]; then
    echo "*** $oracle_skipped row(s) ran with an ORACLE-DEPENDENT arm SKIPPED (pc3 and/or       ***"
    echo "*** laexpand): libpcre2-8-0 is absent, so the EXTERNAL oracle contributed nothing to   ***"
    echo "*** those verdicts. Read them accordingly — for the rows whose only external answer is ***"
    echo "*** one of those two, this run did not measure them. The row cell names which arm.     ***"
    vrows 'SKIPPED-no-oracle' | cut -f1 | sed 's/^/    - /'
fi

if [ "${git_skipped:-0}" -gt 0 ]; then
    echo "*** $git_skipped row(s) ran with a GIT-HISTORY arm SKIPPED (no .git in the plant tree):  ***"
    echo "*** those gates contributed nothing to the verdict. The row cell names which arm.        ***"
    vrows 'SKIPPED-no-git-history' | cut -f1 | sed 's/^/    - /'
fi
if [ "${other_skipped:-0}" -gt 0 ]; then
    echo "*** $other_skipped row(s) SKIPPED as OTHER-FAMILY (SAB_FAMILY names a CPU family this host  ***"
    echo "*** is not): not measured here, counted, never undetected; run them on a host of the family. ***"
    vrows 'SKIPPED-other-family' | cut -f1,6 | sed 's/^/    - /'
fi
if [ "${retired_skipped:-0}" -gt 0 ]; then
    echo "*** $retired_skipped row(s) name a RETIRED gate (RETIRED: banner): it can never run on this ***"
    echo "*** subject, so it contributed nothing; the row's other arms (if any) carry it.        ***"
    vrows 'SKIPPED-retired' | cut -f1 | sed 's/^/    - /'
fi

if [ -s "$results_file.zero" ]; then
    echo
    echo "*** $(wc -l < "$results_file.zero" | tr -d ' ') DETECTED row(s) with an arm that caught nothing (row: arms): ***"
    LC_ALL=C sort "$results_file.zero" | sed 's/^\([^\t]*\)\t/    - \1: /'
fi
rm -f "$results_file" "$results_file.rows" "$results_file.zero"
if [ "$KEEP" != "1" ]; then
    [ -n "${rowdir:-}" ] && rm -rf "$rowdir"
    # KEPT when the caller supplied MECH_SCRATCH -- that is exactly what the
    # SHA-keyed reuse above reads on the next invocation. A mktemp'd root is
    # removed with everything else below.
    [ -n "$CLEAN_TREE" ] && [ "$MADE_SCRATCH" = "1" ] && rm -rf "$MECH_SCRATCH/_clean"
    # remove the scratch root only if this run created it (and it is empty)
    [ "$MADE_SCRATCH" = "1" ] && rmdir "$MECH_SCRATCH" 2>/dev/null
fi

# COMPLETION TRAILER. The one line a watcher may poll for. Never check
# whether this script is still running with `pgrep -f "make mech"` (or any
# pattern naming this script): the session harness wraps every polling
# command in a shell whose OWN command line contains that pattern, so the
# poll matches itself and answers RUNNING forever — a control sharing a
# source with its subject, measured 2026-08-12: a finished run was reported
# alive 51 minutes after completion, twice. Completion is a fact about the
# LOG, not about a process listing: grep the log for this trailer (or for
# FATAL, the only early exit that skips it).
#
# AND READ THE THIRD OUTCOME: a run with NO TRAILER AND NO `FATAL` WAS
# KILLED, NOT FAILED — treat its output as damage rather than data. The
# MECH-2 row-count guard below cannot see that case and is not meant to: it
# counts arrived rows INSIDE this script, so a SIGTERM'd run never reaches
# it, and the log simply stops. Measured 2026-08-19 ([M6.2] wave C), when a
# `pkill -f run_sabotage_matrix` aimed at a duplicate run took out a live
# sibling's child — the pattern is over the whole command line, so two
# legitimate concurrent runs are indistinguishable under it. Kill a run by
# its PROCESS GROUP or its recorded PID, never by a name pattern; it is the
# same root as the no-`pgrep -f` rule above, which is that a command line is
# not an identity.
echo
if [ "$VALIDATE_ONLY" = "1" ]; then
    # DELIBERATELY NOT the `mech run COMPLETE` trailer. That line is what a
    # watcher polls to learn a MATRIX finished, and a field-validation pass
    # answering it would be a green nobody asked for -- this run measured
    # nothing and must not be pollable as though it had.
    echo "== mech FIELD VALIDATION COMPLETE: $total definition(s) valid, 0 rows measured, mode=VALIDATE_ONLY =="
    exit 0
fi
echo "== mech run COMPLETE: $total rows (unexpected: ${unexpected:-0}, undetected: ${undetected:-0}, unreached: ${unreached:-0}, anomalies: ${anomalies:-0}, oracle-skipped: ${oracle_skipped:-0}, git-skipped: ${git_skipped:-0}, retired-skipped: ${retired_skipped:-0}, other-family-skipped: ${other_skipped:-0}) at $SHA =="

# A MISMATCHED EXPECTATION FAILS THE RUN. Before this field the script exited
# 0 with the finding printed, because an UNDETECTED row was a fact to read
# rather than a contract to enforce; now that every row STATES its outcome,
# a row that disagrees with its own definition is a broken contract and the
# caller must see it in the exit status, not only in the log.
[ "${unexpected:-0}" -gt 0 ] && exit 1

# THE ANOMALY CEILING ([MECH-NOCOMPILE]): an anomaly is a row that was NOT
# MEASURED, so a count above the pin is red even though no row mismatched.
# The pin is the measured count of undeclared unmeasured rows; lowering it is
# the goal, raising it needs the row named in the plan row.
if [ "${anomalies:-0}" -gt "$ANOMALY_CEILING" ]; then
    echo "*** mech: anomalies ${anomalies:-0} exceed the ceiling $ANOMALY_CEILING: unmeasured rows cannot leave mech green. ***"
    exit 1
fi

exit 0
