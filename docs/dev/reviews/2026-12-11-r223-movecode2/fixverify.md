# CRITIC fixverify: r223 movecode2

## Findings

### FIXVERIFY-1 CONFIRMED (design; ruling Q-g3b-sample contradicted in 8 sentences)
Ruling (COMMON, manager 2026-12-11): "Q-g3b-sample: NO SAMPLE. G3b is the FULL-corpus identity sweep (scripts/emit_sweep.py,
BASE vs moved binaries; about 4 minutes measured today), at --apply only, for every move, tests-only moves included."
Sentences of R/subject/design_move_code.md that contradict it:
- :181 G3b row "Runs on dry runs too (under a minute for 75 patterns)." -> apply-only, ~4 min, no 75-pattern sample.
- :197 "A fixed-size sample (75 patterns, taken by pattern-TEXT hash from the corpus ...)" -> NO SAMPLE.
- :201 "A scratch rehearsal measured the diff itself at under a minute." -> cost ruled ~4 min (whole corpus).
- :64-68 dry-run rc contract: "a dry run runs everything but G3, prints `DRY RUN: G3 NOT RUN ...`; its rc is the apply rc
  for every refusal except a G3 failure" -> G3b is now ALSO apply-only, so the contract must exempt a G3b failure and the
  printed sentence must name G3b; as written the contract is false for every G3b red. Same in Appendix C case 14 (:398)
  which tests only "G3 NOT RUN".
- :173 "Ordered, cheapest first" with G3b placed between G2 and G4 (table :178-185): a 4-minute apply-only gate is not
  cheap and cannot sit inside the dry-run sequence; it belongs with G3 at the apply tail.
- :292-293 §11 Q-g3b-sample still listed OPEN ("the 75-pattern sample ... it is a minute"); it is ruled.
- :305 §12 unlock "emit_sweep as the byte witness ... trigger: the FIRST move under `src/gen/`" -> the ruling makes it NOW, for
  every move; the row must close (or move to "NOW" like the resolver row :302). Appendix A :318 maps EMIT-2/GENERAL-18(d) to
  this unlock.
- :396-397 case 13 ("G3b: a fixture ... one-byte move is detected") is fine in itself but :394-395 case 12 runs "gate failure
  ... at G3b" without saying it is under --apply (a dry-run G3b fixture would now test a path the ruling removed).
Severity design/doc; effort small (text); blast: §1, §6, §6.1, §11, §12, App C.

### FIXVERIFY-2 CONFIRMED (design, fix-induced: the ruled G3b instrument does not do what §6.1 and §7 claim G3b does)
Under the ruling G3b IS scripts/emit_sweep.py. At tree/:
- --help is NOT compared: emit_sweep.py:1054-1066 runs `--help` once per binary only to PROBE capability. Design :198 and
  §7 tier 2 (:222) rely on G3b to byte-compare `--help` (EMIT-8: cli/main.c:517 prints `tests/spec_mod0`).
- `--list-*` coverage is 7 surfaces, emit_sweep.py:1716-1718 DUMP_SURFACES = --list-syntax/-definitions/-verbs/-families/
  -axes/-limits/-schema. The CLI has more: `grep -oE '"--list-[a-z-]+' tree/cli/main.c | sort -u` adds --list-analyses,
  --list-analysis, --list-callouts, --list-cpu-targets, --list-measurements. --list-analyses is EMIT-3's route (the
  embedded findings `bytes` column), the very route the EMBED-SOURCE class (:135) says the rehearsal guards. Design :198
  "every `--list-*` listing" is therefore false for the ruled instrument.
- No allowed-delta interface: the usage block (emit_sweep.py:150-245) has identity-required streams and floors, no per-line
  or per-literal allow list (only `--only-emit-ir-reach` and the dumps' declared/gone/new ROW keys, :1861). Design :199
  ("Allowed delta: exactly the lines a ruled `--r1` names") and §7(d) :234-235 ("`--check` verifies ... G3b's allowed delta
  equals exactly these sites") have no mechanism. Consequence: every src/facts move (facts.def's 20 owner literals print on
  60 of 75 `--emit-facts` listings, EMIT-8; emit_sweep stream 6 is "Identity-required", :42-46) is a G3b red (rc 7) that a
  ruled `--r1` cannot clear; same for --list-limits (limits.def 24 literals) through stream 5.
Design should say: G3b = emit_sweep.py PLUS a --help and remaining-`--list-*` compare the tool runs itself, and either an
emit_sweep extension (a declared-delta file built from MOVE_R1.tsv, a build-unit-2 item with its own test) or a statement
that a tier-2 literal move is refused until that extension exists. Severity design (answer-adjacent: a promised witness
missing); effort small-moderate; blast: every move under src/facts, src/core (limits.def), src/dump, cli.

### FIXVERIFY-3 CONFIRMED (design; ruling Q-prov contradicted, and the ruled refusal makes the PILOT unmovable as sequenced)
Ruling: "Q-prov: YES. A licence/provenance record is never rewritten by any tool; the move refuses naming its owner, and the
kit rules memfn/PROVENANCE.md's spelling."
- :141 "the kit rules the new spelling and the tool takes it as `--r1`-style data." -> "takes it as data" means the TOOL then
  writes the kit's spelling into the record, i.e. a tool rewrite of a provenance record, which the ruling forbids. Drop the
  clause: the tool refuses rc 5 naming the owner, full stop.
- :141 "(open question Q-prov in section 11.)" and :287-288 §11 item 1 still OPEN; it is ruled.
- Fix-induced (sequencing): `grep -c 'src/window' tree/memfn/PROVENANCE.md` = 20 rows (:57-76) = the whole pilot family
  (§9 :265). Under the ruling the pilot is refused rc 5 by construction, and the design never says how it ever proceeds.
  Both orders fail inside the design's own checks: (a) kit edits PROVENANCE FIRST: the rows then name `src/window/X.c`,
  which does not exist yet; (b) kit edits AFTER: the move's own spelling-free verify (§5 item 1, :150-155: a token holding
  a moved basename with a separator that resolves "relative to the file" to nothing is rc 2) reads `src/window_ask.c`
  relative to memfn/ = memfn/src/window_ask.c, gone, so the move is rc 2; and the standing `test-moves` (:162-164) goes
  red on main until the kit lands its edit. Neither the PROVENANCE class row nor §5 exempts an owner-refused record from the
  verify, and §9 does not name the kit edit as a pilot step.
Design should say: an owner-refused record (provenance) is (i) listed in the refusal, (ii) EXCLUDED from the §5 verify and
`test-moves` as a LEFT-FOR-OWNER class until its owner edits it, and (iii) the pilot order: tool move (refused-row listed,
move proceeds with an `--owner-pending` acknowledgement or equivalent) then a kit commit on the kit branch; or the reverse
with the verify reading MOVES.tsv. Whichever: one sentence in §9 unit 3. Severity design (pilot blocked); effort small.

### FIXVERIFY-4 CONFIRMED (design; ruling Q-r1-table carried in §7 but left open in §11, and the new record is itself an unclassed old-path reader)
Ruling: "Q-r1-table: YES, docs/dev/design_dirs/MOVE_R1.tsv, manager-written, read and printed by the tool."
- §7 :230-236 carries it (reads the record, prints `R1 FILE:LINE ruled ID: <literal>`): HOLDS.
- :289-291 §11 item 2 still OPEN ("leaning yes ... Alternative: the literal in the commit message only"): contradicts the ruling.
- :261 §9 unit 2 lists "`--r1` and MOVE_R1.tsv" as TOOL CORE build content: say the lane builds the READER only; the file is
  manager-written (otherwise a lane authors the ruling record the check trusts: a control sharing a source).
- Fix-induced: MOVE_R1.tsv's columns are (ID, file, literal AS RULED, tier) (:232), so by construction every row holds a
  moved path (the literal names the OLD path; the file column may be a moved file). The record is under docs/dev/design_dirs/,
  which design_move's history split does not cover (tree/scripts/design_move:89-90 HISTORY_PREFIXES = reviews/, history/,
  measurements/; HISTORY_FILES = dev_journal.md, docs/design/MOVES.tsv; :116-121 is_history), and §4's tracker/history row
  (:142) does not name it. So as designed: (a) the rewrite pass rewrites the manager's ruling record in the same move (the
  literal no longer equals "the literal as ruled", and the next run's (a)-check reads a record the tool edited); (b) the
  §5 spelling-free verify and the standing `test-moves` (:162-164) see an old-path token in it that resolves to nothing:
  rc 2 on the very move the record authorised. Design should say: MOVE_R1.tsv is HISTORY to the tool (never rewritten,
  excluded from §5 item 1 and test-moves), like every MOVES.tsv (:166-167). Severity design; effort trivial.

### FIXVERIFY-5 CONFIRMED (design; ruling `rekey-target` carried at :143 but contradicted at :137, and the "re-run" premise fails for cloud_measure.py, leaving a stale path row the design's own verify refuses)
Ruling (r221 RULING): "`rekey-target`: yes ... cloud_plan.py is keyed by section; the path tables come from its generators
(cloud_units_plan, cloud_measure), which are re-run, never hand-edited."
- :143 carries it (re-run, never hand-edited; a moved shard member is a REWEIGH, not rc 5): HOLDS as wording.
- :137 PATH-KEYED TABLE row, which :143 points at ("see PATH-KEYED TABLE"): "Else rc 5 BY OWNER (kit tables to the kit,
  `tests/ci` to CI)." -> for tests/ci this is the rc 5 refusal :143 says is DOWNGRADED. The two rows of one table give
  opposite actions for the same file (tests/ci/cloud_san_shards.tsv). Fix: :137 says "tests/ci: see :143 (reweigh)".
- Fix-induced premise: "RE-RUN" is not available for cloud_measure.py inside an offline rehearsal: tree/tests/ci/
  cloud_measure.py:10 "Runs come from `gh run list` (the Cloud workflow ...)" (network + CI artifacts, GENERAL-3(b)).
  Its outputs are path-keyed: `grep -c '^tests/' tree/tests/ci/measured_ubsan.tsv measured_asan.tsv` = 43 / 43 rows
  (cloud_san_shards.tsv 47, generated by cloud_units_plan.py, which IS offline). So after a tests/ move: measured_*.tsv keep
  the OLD path rows (not hand-edited, not re-runnable). §5 item 1 (:150-155) then finds a token with a moved basename and a
  separator that resolves to no file = rc 2, and the standing `test-moves` (:162-164) is red on main until the next CI
  measurement. So the move refuses (rc 2) exactly where :143 says it must not. :257 (§9 unit 1(c)) also says the prep lane
  "re-runs" cloud_measure.py, which it cannot do offline either (and should not: a CI measurement is not prep).
Design should say: measured_*.tsv are MEASUREMENT HISTORY to the tool (left; MOVES.tsv resolves; excluded from §5 item 1 and
test-moves), cloud_units_plan.py is re-run in the rehearsal (offline), and the reweigh is `make cloud-reweight` (Makefile:607).
Severity design (a refusal by construction on every tests/ move of a san-shard script); effort small.

### FIXVERIFY-6 CONFIRMED (answer, silent; group A answered PARTLY: three r221-named enumerators escape the census the design makes the guard's definition)
r221 named, among the enumerators: GENERAL-1 `tests/memfn/run_link_checks.sh:251` (`frames_of "$KITDIR"/src/*.c`, "frame census
silently loses 20 files"); SITEMAP-2 `tests/memfn/form_checks.py:41,80` and `site_manifest_check.py:55,206`
(`SCAN_DIRS=('src/gen','src/enc')`, `glob.glob(os.path.join(root, d, '*.[ch]'))`). None is in the §3 table (:82-90), and
none is found by any Appendix B command (:354-358). Repro at tree/: ran B1, B3, B5 to files, then
`grep -c FILE` per output: run_link_checks.sh B1 0 / B3 0 / B5 0; site_manifest_check.py 0/0/0; form_checks.py 0/0/0.
Why: the prefix is a VARIABLE (`$KITDIR`, `d` from a tuple), so neither the literal-dir regexes (B1, B3 need `src|memfn|tests`
on the same line) nor rule 1's "its LITERAL directory prefix is an ANCESTOR-OR-EQUAL" (:96-98) can nominate it. The four
`for s in "$src"/*.c` hits (run_proof.sh:107, run_g2_win.sh:362, run_g2_pres.sh:446) are caught only because the variable
happens to be NAMED `src` (B5's `(src|memfn|tests)` matches the variable name), a coincidence, not a shape.
Consequence: :112 "the census command (Appendix B) is the guard's definition" defines a guard that misses r221's own
instances; the prep lane (:256 "every census candidate") leaves run_link_checks.sh:251 one-level, and the pilot then shrinks
the frame census by the window family, green (the K35 shape the ruling `prep-scope` targets: "an enumerator that silently
loses a moved file is a prerequisite"). site_manifest_check/form_checks do the same for any src/gen move.
Design should say: candidates are found by the glob SHAPE alone (any `*`-word, glob(, listdir(, $(wildcard) in a tracked
script, whatever its prefix), then resolved by EXPANDING it in the rehearsal (rule 2) rather than by reading a literal prefix;
the three r221-named files are added to §3. Severity answer (silent shrink); effort small; blast: pilot + every src/gen move.

### FIXVERIFY-7 CONFIRMED (design/process; `prep-scope` carried but the owner sentence contradicts itself and the pilot gate is unsatisfiable by the prep lane)
Ruling `prep-scope`: the enumerators "JOIN the prep lane, ahead of the pilot: an enumerator that silently loses a moved file is a
prerequisite, fixed so it either recurses or fails on an empty/short match." r221 A also asked "Who owns the tests/memfn
edits, main or the kit?"
- :112-114 "The tests/memfn and memfn/tests edits are made by the prep lane as pcrec-side edits to the kit test scripts (they
  are pcrec's `tests/memfn`); `memfn/tests/run_g2_*.sh` are the kit's and are handed over as a kit request". The first clause
  puts memfn/tests edits in the (main) prep lane; the second says memfn/tests/run_g2_*.sh are the kit's. memfn/tests is the
  kit's tree (root CLAUDE.md "memfn/ ... Own CLAUDE.md"; §8 :240 "The kit owns `memfn/src`, `memfn/tests`"). Say: tests/memfn
  by the prep lane; memfn/tests (run_g2_win.sh:362, run_g2_pres.sh:446, both in the §3 table :86) by kit request.
- Consequence not stated: two of the §3 census candidates are then NOT fixed by the prep lane, yet :110 says "each candidate
  becomes recursive or floor-checked BEFORE the first move" and :256-259 makes (a)+(b) the pilot's prerequisite. §9 unit 3
  (:265) must say the pilot also waits on the kit's response to that request (else the ruling's prerequisite is unmet for
  exactly the pilot's kit objects).
- :104-107 "must not merely recurse: it fails loudly on a short match" is STRICTER than the ruling ("either recurses or fails")
  for denominator enumerators; fine as a choice, but the sentence at :110 ("recursive or floor-checked") and :256 restate the
  ruling's OR. Consistent enough; noted, not a finding.
Severity design/process; effort trivial (text).

### FIXVERIFY-8 CONFIRMED (design; the new cluster rule refuses the design's own THIRD pilot, and the pilot facts at :265-266 keep r221-refuted figures)
- :135 (new, answers SITEMAP-9/SITEMAP-11): "Entries that share a cluster (`.rxt` and `.gen.py` pairs ...) must move together: a
  partial cluster is rc 1". :267 keeps "third: `tests/lookaround/vlb/`". The map (tree/docs/dev/design_dirs/
  code_map_2026-12-11.md:142) defines vlb/ = vlb_accept.py, vlb_cells.py, vlb2_cells.py, vlb_one.sh,
  lookbehind_group_alt.gen.py, lookbehind_variable_witness.gen.py, and :139 puts their .rxt twins in corpus/. So pilot 3 as
  mapped is a partial cluster = rc 1 by the revision's own rule. SITEMAP-9 said exactly this ("the design's pilot 3 (vlb/)
  cannot be moved alone from the .rxt pair"); Appendix A :319 claims SITEMAP-9 answered, but §9 never applies it. Fix: pilot 3
  is the four vlb scripts only (the .gen.py pairs move with corpus/), or corpus/ and vlb/ move together.
- :265 "(20 files; the map's 58 readers, 57 sabotage plant paths and one Makefile line)" is r221-refuted: SITEMAP-3 :19 "the
  pilot's '58 readers ...' undercounts: real readers ... are 58 + the three plant-table scripts (+ memfn/PROVENANCE.md,
  + docs/design/memfn/window_split/*.py)". The revision added the classes but kept the old count in the pilot sentence.
  At tree/: window plant lines 33 in run_g2_win.sh + 5 in run_g2_pres.sh (`grep -oE "echo '[a-z_0-9]+\.[ch]@@"`), 20
  PROVENANCE rows (FIXVERIFY-3).
- :266 "The 20 objects are exactly the ones `mk_mftrace_lib.sh` would have silently left untraced": the family is 20 FILES =
  19 `.c` + window.h (`ls tree/memfn/src | grep ^window`); mk_mftrace_lib.sh:19 loops `memfn/src/*.c`, so 19 objects.
Severity design (pilot 3 refuses by construction) / doc; effort trivial.

### FIXVERIFY-9 CONFIRMED (doc/design; Appendix A rows that are answered only PARTLY)
- GENERAL-19 (App A :336 "6 preconditions (rc 1 vs rc 6 distinct classes, stated)"): GENERAL-19's point was that a STAY
  derived from reader count (rc 1) and a STAY in the STAY file (rc 6) are ONE class split over two codes. The revision keeps
  the split: :127 "a header with includers in two top directories STAYS unless `--shared-header`", App C case 3 :376
  "refuses (rc 1)", while :58 / :212 say "rc 6 = a STAY entry or a live lane ... rc 1 is a precondition (clean tree, box
  lock, plan shape)". A must-stay header is neither "plan shape" nor a precondition. Answer: make case 3 rc 6 (or say why
  not). PARTLY.
- CHECK-14 (App A :339 "Appendix C (...)"): CHECK-14 listed cases for which App C still has none: a malformed/missing
  MOVE_PROFILE refuses rc 1 and never falls back to a default (the no-silent-defaults rule); `--shared-header` ACCEPT path
  (case 3 tests only the refusal); an `include_within` violation (§1 :44, §4 :127 "checked on every rewritten include") has
  no case; `--r1 FILE:LINE` WITHOUT `=ID` (§7 makes the ID mandatory) has no case; the spec-text class (:138, D80 hunk) and
  the plain self-name rewrite (:140; case 9 covers only the CONTENT-PINNED exception) have none. PARTLY.
- SITEMAP-5 (App A :339 "4 depth row (join, cd, `#include "../.."`)"): SITEMAP-5 also named py literal path strings
  `os.path.join(here, '../../memfn/include/memfn.h')` (tests/memfn/site_census.py:473) and `sys.path` inserts `"../../lib"`
  (tests/recursion/d27/sr_features.py:38). The depth row :129 lists neither shape; they fall to "an unreadable chain is rc 4"
  only if the detector sees them at all (its shapes are the list). PARTLY.
- GENERAL-11's last point (G1/G2 = two cold builds per DRY run): :190 calls "G1, G2, G4, G5, every generator --check" the
  "same cheap gates" run at BASE; G1 is `make -j` of a fresh clone and G2 `make strict`, i.e. two full builds on BASE plus two
  after, per dry run. Not "cheap"; the design should state the dry-run cost (GENERAL-11 asked "whether BASE gates run at dry
  runs at all"). PARTLY.
Severity doc; effort trivial-small.

### FIXVERIFY-10 CONFIRMED (doc; Appendix B recount: two rows do not reproduce as written, one row's shape under-counts the class it sizes)
All commands run in tree/ (= 09c993a41); outputs saved under fixverify/ (b1.txt, b3.txt, b5.txt).
- Row "Makefile wildcards" (:360): `grep -nE '\$\(wildcard' Makefile` = 10 lines, not 9: the listed 117-121,135,150,347,365
  are 9, plus Makefile:95 `ifeq ($(wildcard $(CCACHE_MASQ_DIR)/gcc),)` (not a code dir; the count should be "10, of which 9
  over source/store dirs").
- Row "literal one-level globs" (:354): 41 lines / 28 files REPRODUCES; "about 12 are comments" -> 15 lines whose text starts
  with `#` (awk over b1.txt).
- Row "bare same-dir includes" (:362): 17 / 58 REPRODUCE with the stated shape `"[a-z_0-9]+\.h"`, but the shape drops
  `.def`/`.inc`: with `\.(h|def|inc)` it is src 27 / memfn/src 77. r221 (review :146, SITEMAP-11 :63) gave 77 for the kit;
  the design swaps 77 for 58 by narrowing the shape and says only "the first design's 24 did not reproduce". The .def/.inc
  bare includes are exactly SITEMAP-11's cluster case (`#include "findings_store.inc"`), which the `#include` row (:127,
  "bare same-dir includes become the -Isrc spelling") must rewrite. State the shape and use 27/77.
- Rows B2 (2), B3 (35 lines/26 files), B4 (66 files), B5 (9), B6 (28), san 47/136, depth 303 (`git -C ... grep -lE ... 09c993a41
  -- tests scripts memfn` = 303; tree grep = 303): REPRODUCE.
- B3/B5 caveat: they key on `src|memfn|tests` on the LINE, so they reproduce but miss variable-prefixed enumerators
  (FIXVERIFY-6).
Severity doc; effort trivial.

### FIXVERIFY-11 CONFIRMED (doc; the three counts copied from r221 at :364, recomputed)
(1) Joined path parts "157 lines in 102 files" (:364, cited by :130). Shape (EMIT-4, emit.md:122): `grep -rnE
  "[\"'](src|tests|memfn|cli|lib)[\"']\s*(,|/)\s*[\"'][A-Za-z0-9_.-]+[\"']" --include=*.py --include=*.sh --include=*.c .`
  over tree/ = 157 lines / 102 files: REPRODUCES. But by top dir: docs 58 (24 in docs/dev/lanes = history), studies 6,
  tests 62, memfn 13, scripts 9, third_party 6, tools 3: the population a LIVING-file rewrite class meets is 93 lines in 60
  files. The shape also only counts joins whose FIRST quoted part is a top dir; it does not count the second form :130 names
  (`join(HERE, "..", "src")`). The figure supports "many files" (the sentence it is hung on); it is not the class size.
(2) Wrapped paths "407 lines end in a directory prefix" (:132, :364). Shape (CHECK-8, check.md:111): `grep -rnE
  '(src/(core|gen|parse|opt|ir|facts|enc|dump)|memfn/src|tests/[a-z_0-9]+)/[ \t]*\\?$'`, "history dirs excluded". At tree/:
  430 with no exclusion; 414 excluding docs/dev/reviews; 357 excluding design_move's HISTORY_PREFIXES (design_move:89);
  256 also excluding docs/dev/lanes; 150 outside docs/. 407 does NOT reproduce under any history set I tried; the excluded
  set is unstated in CHECK-8. Probe (python, fixverify session): of the 430 candidate lines, 381 continue on the next line
  (after comment leaders) with a token that completes an EXISTING FILE, 213 of them in non-history files. So the figure
  UNDER-states nothing material: it supports the sentence "the wrapped-path detector is kept" strongly (real wrapped paths
  are ~90% of candidates, not noise), but the number itself should be replaced by the command + its exclusion set.
(3) Plant tables "39 plant lines in `run_g2_win.sh`" (:131, :364). Shape (SITEMAP-3, sitemap.md:18): `grep -cE "echo
  '[a-z_0-9]+\.[ch]@@"` = run_g2_win.sh 39 / run_g2_pres.sh 38 / tests/memfn/run_proof.sh 6: REPRODUCES. But it is one file
  of six carrying the shape (`grep -rlE "[a-z_0-9]+\.[ch]@@" --include=*.sh --include=*.py`: + tests/memfn/run_wreply.sh,
  tests/lookaround/run_product_emit.sh, scripts/m6read_check_sab_anchors.py); only 33 of the 39 name window_*.c. Quoting 39
  for the class row understates its population (83 lines in the three scripts SITEMAP-3 counted). Supports the sentence
  (the class exists) but should cite all files.
Severity doc; effort trivial.

### FIXVERIFY-12 SUSPECTED (design; GENERAL-12(b) answered at :174 but the status peek survives as a precondition at :207, and it refuses the queued run)
- :174 "Heavy gates (G1/G3 builds, G3b) run under `scripts/boxlock run`, not after a `status` peek." answers GENERAL-12(b).
- :207 keeps "Preconditions (rc 1 before anything): clean tree; `scripts/boxlock` free; ..." -> the time-of-check peek
  GENERAL-12(b) named, still in the design. Worse with the root guide's own route: heavy work is queued through
  `scripts/boxqueue`; the queue runner HOLDS the lock while its job runs (tree/scripts/boxlock:9-27: the runner's label starts
  `queue:`), so a move run as a queued job sees "boxlock not free" and exits rc 1 every time. tree/scripts/boxlock:34-37 has
  the right primitive: `boxlock held` = "exit 0 when the caller need not take the lock: it runs inside the holder's own tree
  (a valid PCREC_BOXLOCK_HELD)"; "An entry point re-execs itself under `run` when this says 1."
Design should say: drop "boxlock free" from the rc 1 list; the tool's heavy steps use `boxlock held || re-exec under boxlock
run`. Confirm: whether boxqueue exports PCREC_BOXLOCK_HELD to its job (then the queued case is the `held` = 0 path).
Severity design (a precondition that refuses the sanctioned route); effort trivial.

### FIXVERIFY-13 CONFIRMED (doc, nit; two cites that do not hold the claimed shape)
- :128 runner-globs row cites "one-level `tests/*/run_*_diff.sh` (Makefile:2073)": tree/Makefile:2073 is a COMMENT ("# structural
  check, which asserts every `tests/*/run_*_diff.sh` in the tree"); `grep -nE 'run_\*_diff' tree/Makefile` = that line only.
  CHECK-1 (check.md:15-16) already said so and named the live pattern, tests/codegen/run_codegen_tests.sh:3680 (`case "$path"
  in tests/*/run_*.sh|tests/*/*/run_*.sh|...`: a depth CAP, a runner at depth 4 is VACUOUS). The revision kept the comment
  cite and does not list :3680 (a `case` filter is not found by the Appendix B glob census either: B1 needs `tests/NAME/*.`).
- :55 "check() scanned with the same regexes the rewrite used (design_move:832)": tree/scripts/design_move:832 is `continue`;
  the call is :828 `a1, a2, a3, _ = build_rewriters(plan)` (def at :227). Substance holds; line drift of 4.
Severity doc; effort trivial.

## PROBED-AND-HELD

Appendix A coverage: every r221 id appears in an Appendix A row (SITEMAP-1..14, GENERAL-1..19, CHECK-1..14, EMIT-1..8 = 55,
checked id by id against :312-345); no orphan id. Rows answered FULLY by text I checked against tree/ (beyond the findings):
- EMIT-7 default-deny (:59-62; refusal tuple really is enumerated today, design_move:891 `if rc in (1, 2, 3, 5) or (rc == 4 and
  not a.allow_hand)`, :776 `if rc2 in (2, 3, 5)`); App C case 12 injects under --apply. HOLDS.
- Dry-run contract premise: design_move:41-42 ("its printed exit code is the one --apply would give"), design_move.test:129
  ("dry-run reports the apply rc 4") and :186. HOLDS (but see FIXVERIFY-1 for G3b).
- GENERAL-2/CHECK-2/CHECK-3: 11 SAB_BEFORE rows quote an #include (`grep -rlE 'SAB_BEFORE[0-9]*=.*#include'` = 11), S3588 anchors
  `GEN_TABLES :=`; anchor_map.py "No TARGET: every row" (anchor_map.py:6-7), count -1 = unreadable (:13);
  m6read_check_sab_anchors.py no-flag mode = both halves, grep-only, seconds (:5-17); check_sab_reach_arms.py "(none) lint the
  tree" (:20). HOLDS.
- EMIT-2 premise: 18 .ir baselines, 17 name `src/`; run_ir_listing.sh runs under test-vm (Makefile:989, comment :778). HOLDS.
- CHECK-4: run_codegen_tests.sh:3679 `VACUOUS $path (no such script)`. HOLDS.
- SITEMAP-10/GENERAL-5/CHECK-5: Makefile:249 (targets.o rule), :270 (known.o target list), :382 (findings.o: $(FIND_INCS)),
  :390 ($(filter-out $(BUILD_DIR)/obj/core/findings.o ...)), :259-265 the incremental-build precedent comment. HOLDS.
- CHECK-6: 29 tracked tests/*.c include rooted src headers (CHECK-6's grep). EMIT-1: 5 assert() sites in definitions.c +
  rxt_compose.c. HOLD.
- §3 floor precedent: tests/memfn/run_rows.sh:18 `export KIT_SRC_FLOOR=15`, enforced at rows_check.py:252. HOLDS.
- §3 table cites (each line read at tree/): mk_mftrace_lib.sh:19, run_finder.sh:31, run_ctext_ascii.sh:134, run_facts_checks.sh:146,
  findings/run_findings_tests.sh:536, run_finder.sh:201, run_purity_reach.sh:55, run_proof.sh:107, run_g2_win.sh:362,
  run_g2_pres.sh:446, finder_check.py:907, decider_census.py:288/338/378, scripts/anchor_map.py:76, check_sab_reach_arms.py:74,
  cloud_units_plan.py:277, run_recursion_diff.sh:498, run_codegen_tests.sh:2921/3311 (one-level), tests/harness/run.sh:324,
  site_census.py:130, rows_check.py:250 (recursive): ALL hold the claimed shape (24 of 24). Makefile:117-121,135,347
  wildcards hold. Omissions: FIXVERIFY-6.
- Fix-induced premises that HOLD: `make gen-findings` exists (static pattern gen-<store>, Makefile:403 `$(KS_STORES:%=gen-%): gen-%:`,
  comment :335); test-plan-lint (:1910), test-doc-lint (:1917), cloud-reweight (:607), cloud_population.sh (:596);
  `check_claudemd_size.sh --all` (:8, :44); doc_census `--check` (:23); regen_pins `--check` report mode (:24); tests/axes/
  run_axes.sh exists; `scripts/boxlock run` exists; scripts/CLAUDE.md = 4096 bytes = its limit (design_move:109-110);
  scripts/NOTES.md exists; scripts/ lint exempt rows are a doc_profiles.py field (`exempt`, :19, :72); plants.py joins
  `base + '/' + f` (tests/lib/plants.py:100-105), so a `window/NAME.c@@` plant row resolves; harness SAB_HARNESS_TARGET dirs
  recurse (tests/harness/run.sh:331-333 `find "$arg" -name '*.rxt'`), so SITEMAP-12's directory-target question is moot today.
- `test-moves` premise on today's tree: for all 34 old paths in docs/design/MOVES.tsv, `grep -rlF` finds 0 non-history files
  (history = design_move's set + docs/dev/lanes): the standing check would start green.
Counts (part b): B1 41/28 (comments 15, not ~12); B2 2; B3 35/26; B4 66; B5 9; B6 28; B7 10 not 9; san 47/136; bare includes
17/58 (.h) vs 27/77 (.h|.def|.inc); depth 303 (git grep at 09c993a41 = tree grep = 303; tests only 261); joined 157/102
(living 93/60); wrapped 430 tree-wide, 407 not reproducible, 381 of 430 complete a real file; plants 39/38/6.

## End

CRITIC COMPLETE
