# CRITIC CHECK: r221 movecode

## Findings

### CHECK-1 CONFIRMED (answer/maintenance, the pilot itself): one-level SOURCE globs inside test scripts are no reader class and no gate runs them
Plant (live in the tree, hit by the pilot memfn/src window/ move): `tests/memfn/mk_mftrace_lib.sh:19` and `tests/memfn/run_finder.sh:31`
`for s in "$root"/memfn/src/*.c`; `run_finder.sh:201` and `tests/memfn/run_purity_reach.sh:55` `cp memfn/src/*.c *.h *.def`;
`tests/memfn/decider_census.py:17` backstop grep over `memfn/src/*.{c,h,def}`; `tests/codegen/run_ctext_ascii.sh:134`
`EMITTERS=(src/gen/*.c src/gen/*.h src/enc/*.c ...)` with a floor of only 10 (gen has 26 files today).
Repro: `grep -rnE 'memfn/src/\*\.c|src/gen/\*\.c' tests/` in the export tree. None is the Makefile (the §2 row names only
LIBSRCS/KITSRCS and the comment at Makefile:2073), none is a full-path spelling the verify pass greps (a glob is not
`memfn/src/window_ask.c`), and G1/G2 never run them; G6 runs only for a TEST-tree move; tests/memfn suites are in no gate.
Result: after the pilot, the mftrace lib silently LOSES the 20 window objects (link red only at owed make test), the
copy-trees lack window/ (red later), decider_census and litscan SILENTLY SHRINK their population (green). No gate is red.
Also §2's "Makefile:2073" glob is a comment; the real one-level/two-level test-runner patterns live in
`tests/codegen/run_codegen_tests.sh:3680` (TT-9 case arms `tests/*/run_*.sh|tests/*/*/run_*.sh`), i.e. inside G3.
Design should say: a GLOB class over EVERY tracked script (shell glob words, python glob/rglob, find -maxdepth) whose
literal prefix is an ancestor of a moved entry; each is expanded before/after in the clone and a member-set loss is
rc 4 (listed with the widen fix); the self-test plants a `for s in DIR/*.c` script. Effort: S-M. Blast: every src/memfn
move (pilot first). §2 rows 1 and 3, §3 G6.

### CHECK-2 CONFIRMED (answer: certifies nothing): G4 runs anchor_map "over every moved src file", but the anchors a move breaks live in UNMOVED files
Plants (live): `tests/mech/sabotages/S3588_wall_makefile_include.sh:7,13` SAB_FILE="Makefile",
SAB_BEFORE='GEN_TABLES := src/parse/ucd_tables.inc src/core/fold_tables.inc \' : the move's own Makefile exact-token rewrite
(§2 row 1) changes that line when fold_tables.inc moves, so the anchor dies. `S296_...sh:17,23` SAB_FILE=src/gen/emit_vm.c,
SAB_BEFORE='#include "enc/enc.h"' : the include rewrite (§2 row 2) changes the includer's text when enc.h moves.
8 rows quote a rooted `#include "dir/..."` in BEFORE/AFTER (`grep -lE '#include *"(core|parse|ir|facts|opt|gen|enc|dump)/'
tests/mech/sabotages/*.sh` -> 8). Neither file is a MOVED file, so `anchor_map.py FILE` (scripts/anchor_map.py:3-13: TARGET
filters by anchor location) over moved files never lists them; §2 row 5 rewrites only SAB_FILE*/HARNESS_TARGET/REACH/DESC, not
SAB_BEFORE/AFTER. `m6read_check_sab_anchors.py` (whole tree, the real control) is named in §2 as "second verdict" but is NOT in
the G4 list (§3 line 83-84). Also: a SAB_FILE left at the OLD path (missed rewrite) is a row anchor_map-over-new-files never
selects either. And S296's SAB_AFTER plants `#include "facts/facts_derive.h"`: if that header moves, the planted line fails to
COMPILE, which mech reads as DETECTED: a row green for the wrong reason (SUSPECTED for that half: confirm by how mech's
verdict treats a build failure of the planted tree).
Design should say: G4 = `anchor_map.py` with NO target (every row) in the clone, before and after, and any row whose count
goes from >=1 to 0/-1 is rc 2, plus `m6read_check_sab_anchors.py` whole-tree; SAB_BEFORE/AFTER text that contains a
rewritten spelling is rewritten by the SAME substitution as the file it anchors in (or refused rc 4). Self-test: a row
anchored in an unmoved includer. Effort: S. Blast: every src move.

### CHECK-3 CONFIRMED (answer): G4's `check_sab_reach_arms.py --selftest` checks the CHECKER, not the moved tree
`scripts/check_sab_reach_arms.py:20,117-145`: `--selftest` runs two inline synthetic rows in a scratch copy; "(none) lint the
tree" is the mode that reads real rows. A stale `SAB_REACH_POP` script path (a moved tests/ runner) is therefore never linted by
G4. Design should say: G4 runs `check_sab_reach_arms.py` (no flag) on the clone, base and after, and compares. Effort: XS.

### CHECK-4 CONFIRMED (answer, test-tree moves): `--gates build` drops G3 for a tests-only move on the premise "an emitted byte cannot move", but G3 is ALSO the home of the test-tree structural checks
`make test-codegen` (Makefile:747-772) runs `tests/codegen/run_codegen_tests.sh`, which holds [TT-9] (lines 3602-3723: every
tests/**/run_*.sh is in san_scripts.txt XOR san_excluded.txt; a stale exclusion path is `VACUOUS ... (no such script)`, line
3679; a runner deeper than `tests/*/*/` is VACUOUS by shape, line 3680), [K35] (`sort` in tests/**/run_*.sh, 3363) and [K37]
(bare compiler calls in tests/**/*.sh, 3428, with floors). Plants for a tests/ move: a `san_excluded.txt` line left at the old
path (§2 row 3 names both .txt lists); a runner moved to depth 4 (`tests/lookaround/vlb/x/run_y.sh`). With `--gates build`
nothing in G1/G2/G4/G5/G6 reads san_excluded.txt (cloud_san_check.sh:12 reads only san_scripts.txt and checks those exist,
line 23), so the stale exclusion is green until owed make test. The quoted ruling Q-gates-cost ("G3 at --apply only; dry runs
skip it and say so") is about dry runs and is not contested; this is about the §3 G3 `--gates build` removal at --apply.
Design should say: G3 is never removable at --apply; or the test-tree structural checks (TT-9/K35/K37) are pulled out as their
own cheap gate that runs for every tests/ move. Effort: XS (text) / S (split). Blast: every tests/ move (third pilot onward).

### CHECK-5 CONFIRMED (answer, incremental builds only): a missed rewrite of an object TARGET in a per-object prerequisite rule goes red in no gate; G1 builds a FRESH clone
Plant: leave `$(BUILD_DIR)/obj/gen/known.o` (Makefile:270) or `$(BUILD_DIR)/obj/core/findings.o: $(FIND_INCS)` (Makefile:382)
or `$(BUILD_DIR)/obj/memfn/targets.o: memfn/src/targets.def ...` (Makefile:249) at the old object path after the .c moves. The
rule becomes a dead target (make never builds it, no error); a fresh build in the rehearsal clone is byte-identical, so G1/G2/G3
stay green. The cost is exactly the precedent the Makefile itself records at lines 259-265 (emit_vm.c / known.c omitted from
this list: `*** stack smashing detected ***` and a kit-proof decline "in an incremental build only"). The verify pass catches it
only if spellings() emits the `obj/...o` form correctly for that file; the SAME function drove the rewrite (see CHECK-7), so a
wrong object spelling is missed by both. (By contrast a header PREREQUISITE left at the old path, e.g. FACTS_HDRS'
src/core/findings.h, Makefile:233-237, fails G1 with "No rule to make target": held.)
Separately, `ar t` prints BASENAMES only (probed: `ar rcs lib.a a/x.o b/x.o; ar t` -> `x.o x.o`), so §3 G1's "with only the
intended path renames" is unobservable there; the comparison is a basename MULTISET (no basename duplicates today:
`ls src/*/*.c memfn/src/*.c shared/*.c | xargs -n1 basename | sort | uniq -d` -> empty), and must be multiset, not set.
Design should say: G1 adds a dead-target check (every explicit `$(BUILD_DIR)/obj/...o` target in `make -pn` output is a member of
LIBOBJS/KITOBJS/SHAREDOBJS), and the object check compares `ar t` as a sorted multiset. Self-test: a fixture rule
`obj/x/old.o: hdr.h` left stale must refuse. Effort: S. Blast: every src/ and memfn/src move that has a per-object rule.

### CHECK-6 CONFIRMED (answer, delayed red): an include MIS-rewritten in a C file outside G1/G2's compile set goes red in no gate
G1 (`make` = `all`, Makefile:153-154) and G2 (`strict`, Makefile:2030-2036) compile LIBSRCS, KITSRCS, SHAREDSRCS, cli/main.c,
scripts/ksgen.c, analyze/*. 29 tracked C files under tests/ include rooted src headers and are compiled only by their own test
sections (`grep -rlE '#include *"(core|parse|ir|facts|opt|gen|enc|dump)/' tests --include='*.c' --include='*.h' | wc -l` -> 29;
e.g. tests/core/scope_check.c, tests/registry/pcre2_check.c, tests/memfn-side helpers); 24 more under studies/ and docs/
probes are never built at all. The verify pass is a control for a MISSED rewrite only (it greps the old spelling); a WRONG
rewrite (wrong family segment, a file-relative `../` miscounted, the rooted form written into a kit-style file) leaves no old
spelling and compiles nowhere in the rehearsal. Red at owed make test, after the commit; never red for studies/docs probes.
Design should say: G1 adds a syntax pass, `gcc -fsyntax-only` with the file's own flag set (-Isrc -Ilib, or KITFLAGS for
memfn) over EVERY tracked C file the move rewrote or moved, and a self-test case plants a wrong rewrite in a tests/*.c the
Makefile never builds. Effort: S. Blast: every src/ move with a header entry.

### CHECK-7 CONFIRMED (design: the control shares its source): the verify pass's "independent re-derivation" re-derives the FILE LIST, not the SPELLINGS
§1 (lines 39-43) claims the verify pass "re-derives the spellings from the post-move tree by `git ls-files`, not from the plan".
Today's `check()` (R/subject/design_move:810-842) re-reads `git ls-files` for the list of files to SCAN, but its patterns are
`build_rewriters(plan)` (line 832), the very regexes the rewrite used; and an OLD spelling cannot be derived from the post-move
tree at all (the old path no longer exists): it comes from the plan or MOVES.tsv. So in code mode a form that spellings()
does not produce is missed by the rewrite AND by the verify, by construction (learnings §3 first bullet). Live forms outside
the four tokens {path, include, object, basename-in-guide}: python split joins
`os.path.join(TREE, 'memfn', 'src', 'vrun.c')` (tests/memfn/simd_guarded_check.py:267), `os.path.join(ROOT, "src", "gen",
"attr_text.c")` (tests/partlayout/run_partlayout.py:407), tests/codegen/cand_rows_check.py:105,
tests/assertions/ctxfn_table_check.py:131, tests/oracle/case_map_check.py:37 (5 live sites; the docs mode had its a2/a3 split
rewriters for exactly this, design_move:216-238); and the kit's bare same-dir spelling `"window.h"` (19 includers). None of
these scripts runs in G1-G5. Plant: move src/gen/attr_text.c; run_partlayout.py:407 keeps the split old path; verify green,
gates green, red at owed make test.
Design should say: the verify pass's control is spelling-FREE: for each moved BASENAME, every occurrence in a tracked
non-history file whose surrounding token (quoted string, split join, include, path word) resolves to an existing file
(from the repo root, -Isrc, the file's own dir, or the join's components) passes; one that resolves to NOTHING is rc 2. That
needs no spellings() and catches forms nobody enumerated. Plus a split-join class in §2. Self-test: a split-join reader the
rewrite does not know. Effort: M. Blast: every move.

### CHECK-8 CONFIRMED (doc/maintenance, the one real reader class of today's moves): WRAPPED paths have no class, no verify spelling and no self-test case
Practice: every real hand edit of the five docs moves was a path wrapped across a line (dirmove2_report.md:6 compile.c:4056,
:7 upstream_issues.md:1018; dirmove3_report.md:7 decisions.md:4369 and lib/pcrec.h:1801, :8 ph3_reassessment:184). The
design's §0 item 2 names this ("the real wrapped paths hid in noise") and then §2 rules "only a spelling of the OLD PATH ... is
a candidate" and "a class never goes to a free-text hand list": the existing wrapped-path detector (design_move:534-537) has
no successor in the table. Live code-tree instances: src/core/internal.h:4115-4116 `(src/gen/` + ` * part_layout.c;`, :4134,
:4395; src/opt/mrl.c:635-636 `(src/facts/` + ` * endwin.c, startanch.c)`; tests/registry/axes_registry_check.sh:8,41,203,580.
Count: lines ending in a src/memfn/tests dir prefix in non-history files -> 407 (`grep -rnE
'(src/(core|gen|parse|opt|ir|facts|enc|dump)|memfn/src|tests/[a-z_0-9]+)/[ \t]*\\?$'`, history dirs excluded). Plant: move
src/gen/part_layout.c; internal.h:4115 stays `src/gen/` + `part_layout.c`; the rewrite misses it, the verify (full-path
spelling) misses it, every gate is green, and the text is now false. Not abi (a comment), but it is the exact miss the docs
moves taught.
Design should say: a WRAPPED class: a line ending in an ancestor dir prefix of an entry, followed (after comment leaders)
by the entry's remainder, is rewritten exactly like the joined path (it is a recognized shape, not a hand item); the
spelling-free verify of CHECK-7 catches what remains. Self-test case 13: a wrapped C-comment path and a wrapped Makefile
comment. Effort: S. Blast: every move.

### CHECK-9 CONFIRMED by design text (answer: fail-open; process: fail-closed): BASE-RED vs move-induced separation fails both ways
§3 lines 99-101: "G1 to G3 are run once on the unmoved clone first, so a red-at-base generator or build is reported as
'BASE RED: not this move' instead of refusing". (a) FAIL-OPEN: the comparison is by gate, so when G3 is red at base (one
codegen group red for an unrelated cause) and the move ALSO breaks a different check inside G3 (e.g. CHECK-4's TT-9
VACUOUS line, or a codegen anchor in tests/codegen/cand_rows_check.py:105), the move's red hides under "BASE RED". The verdict
must compare the FAILING ITEMS (compile error file:line set for G1/G2, the `FAIL:`/`bad` lines and `*** [..test-` sections
for G3), not the gate's rc. (b) FAIL-CLOSED where the lesson lives: the cited doc_census lesson was a GENERATOR plus a
check in G5 (`doc_census --check`, line 85); G4/G5 and the GENERATED re-runs are NOT run at base, so a doc_census red on
main (dirmove1_report.md:20, dirmove3_report.md:17) still refuses the move as rc 7, the exact refusal the paragraph says it
prevents. (c) The base run is a SECOND full G1-G3 in the clone; with the quoted ruling (G3 at --apply only) a dry run has
no base G3 at all, so a dry run cannot predict the apply's BASE-RED verdict; say so in the dry-run report.
Design should say: every gate AND every generator runs at base; each yields a set of failure keys; the move is refused iff
after-keys minus base-keys is non-empty; a base-red gate is reported with its keys. Self-test: base red in G5 (not only a
generator), and base red + a new move-induced key in the SAME gate must still refuse rc 7. Effort: S. Blast: every move
while main has any red.

### CHECK-10 CONFIRMED (answer, delayed red): the depth SELF-CHECK cannot observe a root for ~95% of depth scripts
§2 row 4: "resolve its computed root with a stub (`bash -n`, `python3 -I -c compile`, plus the script's `--help`/`--selftest`
when it has one) and compare to the repo root". `bash -n` and `compile` resolve nothing; they parse. Of the tracked tests/
.sh/.py files (fixtures excluded) 216 carry a `dirname(...)/../..` / `parents[N]` / `"/../.."` chain, and 11 of those 216 have
a `--selftest` (find + grep in the export tree), and a --selftest need not print or even use the root. Plant: move
tests/lookaround/vlb_one.sh to tests/lookaround/vlb/ with its `../..` chain NOT shifted (or shifted twice): the computed root
is tests/ (or the parent of the repo), which EXISTS, so a "does the root exist" stub also passes; bash -n green; no
--selftest; G6's "cheapest verdict ... found from the Makefile line that names it" runs only scripts a Makefile line names.
Red only at owed make test (or never, for a helper only another script sources).
Design should say: the self-check SOURCES the moved script's root-computing prefix (the lines up to and including the
recognized chain, for python the assignment) with `$0`/`__file__` set to the new path, prints the computed root, and requires
it to equal the repo root AND contain `Makefile` + `.git`; a script whose chain cannot be isolated is rc 4. Self-test: an
unshifted chain whose wrong root exists must refuse. Effort: S. Blast: every tests/ move.

### CHECK-11 CONFIRMED (answer, after the move): a reader of the OLD path ADDED after the move (a lane landing) goes red nowhere; `--check` is not a standing check
§3's live-lane precondition (line 101-102) diffs lane branches over the ENTRY paths only. A lane that adds or edits a READER
(a new sabotage row with `SAB_FILE="memfn/src/window_ask.c"`, a Makefile prerequisite, a test script's `cp memfn/src/*.c`)
touches no entry, passes the precondition, and merges cleanly after the move. Nothing re-runs the verify: `grep -rn
'design_move\|MOVES.tsv' Makefile scripts/hooks .githooks` -> no hits; MOVES.tsv (35 lines today) is read by scripts/entry
only. The new row is APPLY-FAILED at the next mech (CHECK-2's whole-tree anchor check would catch it only if it were
standing). Today's docs moves had the same exposure, but the code trees are where the kit and checker lanes live (map risk 7).
Design should say: a standing `design_move --check-all` reads every MOVES.tsv and greps tracked non-history files for any
OLD path (the spelling-free form of CHECK-7), run in `make test` (seconds) and at landing; the precondition also lists lanes
whose diff adds an old-path SPELLING, not only entry paths. Effort: S. Blast: every move made while lanes run.

### CHECK-12 CONFIRMED (doc/maintenance): a DROPPED guide bullet goes red nowhere
§2 row 9 moves bullets to FAMILY/CLAUDE.md via the generalised `split_bullets`. Today's verify (`check()`, design_move:820-828)
asserts only that FAMILY/CLAUDE.md exists and that the parent has NO bullet for the entry; it never asserts the family guide
HAS one. No repo check asserts that a directory's files are named in its CLAUDE.md (scripts/ has check_claudemd_size.sh and
check_docs_subdir.sh only; the latter judges new docs/ files' location, scripts/check_docs_subdir.sh:2-22). Plant: a
split_bullets bug (e.g. a multi-line bullet, or a bullet naming two entries `a.c`/`b.c` on one line, common in src guides)
writes one entry's bullet to neither guide: verify green, size check green (smaller). Also the parent's ONE pointer line is
checked by no gate.
Design should say: the verify asserts, per moved entry, exactly one bullet in FAMILY/CLAUDE.md naming it and none in the
parent, plus the parent pointer line; self-test: a two-entry bullet line and a wrapped bullet. Effort: XS. Blast: every move.

### CHECK-13 CONFIRMED by design text (answer, self-test adequacy): several §5 cases cannot fail on a plausible wrong implementation
Per case (§5 lines 139-154), the wrong implementation that passes it:
- 11 (gates) is FAULT-injected only (`DESIGN_MOVE_TEST_FAULT=gate-build|gate-codegen`). Today's pattern puts the fault in the
  SAME condition as the real rc (design_move:738 `if r.returncode or FAULT == "generator"`), so a mutant that drops
  `r.returncode` survives case 11; for the generator it is killed only because a REAL failing generator case also exists
  (design_move.test:162-166). No such real case is listed for G1-G6. Need: the miniature Makefile has real failing targets
  (`test-codegen: ; @exit 1` behind a fixture switch, a .c that does not compile) so each gate's rc path is exercised for real,
  and the fixture really runs gcc so G1 is a control for case 2's include spellings at all.
- 1 (object set) "a move that drops one object is rc 7" also kills a COUNT compare, so it does not prove the SET compare the
  design (and map risk 1) asks for: add a swap (one object lost, one stray .c picked up by the widened `DIR/*/*.c`).
- 4 (sabotage) covers SAB_FILE/SAB_FILE2/SAB_REACH; the live population also has SAB_HARNESS_TARGET (358 rows),
  SAB_REACH_POP whose path is the first `|` field (300 rows), single- and double-quoted values (390 single), and anchors in
  UNMOVED files (CHECK-2). A regex keyed on `SAB_FILE2?="` passes case 4 and misses 390 rows.
- 5 (depth) "moved script resolves its root in the self-check" passes with a fixture script that HAS --selftest; the real
  population mostly does not (CHECK-10): add an unshifted chain whose wrong root exists, no --selftest.
- 9 (BASE RED) is a generator only; add base red in G5 and a masked second red in the same gate (CHECK-9).
- 12 ("all 22 existing cases, byte-identical output"): design_move.test asserts rc and greps, never output bytes, so a
  docs-mode output change passes it. Need: a golden of the docs profile's dry-run and apply reports, captured at the BASE
  tool before the refactor, diffed after.
- The mutation drill (scripts/tests/design_move_adequacy.py:27-29) mutates ONE file, `SUBJECT = scripts/design_move`; after the
  §1 split into design_move_lib/, the reader-class code is outside SUBJECT; NOMATCH exits 1 (loud), but the drill must be
  re-targeted per file and its new mutant list is chosen by the same author as the cases ("who chose that input",
  learnings §3): require at least one mutant per §2 class row and per refusal code, listed in the drill.
Design should say: the above per-case additions, and "a gate is tested by a real failing fixture target, FAULT only for
the plumbing". Effort: M. Blast: the build's acceptance bar.

### CHECK-14 CONFIRMED by design text (answer/maintenance): missing self-test cases (one per uncovered class or refusal), and what the miniature fixture cannot reproduce from today's moves
Uncovered by §5's 12 cases (each is a design rule with no case that can see it broken):
- rc 4 Makefile line naming the old path inside a `$(...)` function (§2 row 1); live instance Makefile:390 `$(filter-out
  $(BUILD_DIR)/obj/core/findings.o ...)`.
- rc 1 kit boundary (§4: a rewrite that makes a kit file include outside memfn/), and the `include_style` switch
  (file-relative vs rooted) read from a profile FILE.
- rc 4 kit-owned path-keyed TSV pins (§4, d3_floor.tsv/row_floors.tsv/c12_ceilings.tsv) not in GENERATED.
- profile as data (the quoted ruling Q-profile-files: FILES, `<root>/MOVE_PROFILE`): a tree-shipped profile, a malformed
  one (refuse rc 1, never fall back to a default: memory no-silent-defaults), and the per-root MOVES.tsv (`memfn/MOVES.tsv`).
- `--shared-header` override (case 3 tests only the refusal).
- `--r1`: a FILE:LINE that is NOT the literal (stale line) must refuse; and the ruling-id requirement of the quoted ruling
  Q-r1 ("the tool prints it") has no case.
- self-name comment class (§2 row 11) and the spec class (§2 row 8, the "spec hunk" flag) have no case.
- dead object-target rule (CHECK-5), wrapped path (CHECK-8), split join (CHECK-7), wrong rewrite in an unbuilt tests/*.c
  (CHECK-6), script-level source glob (CHECK-1), dropped bullet / two-entry bullet line (CHECK-12), reader added after the move
  (CHECK-11).
- a NOISE-FLOOR case: §0 item 2's whole point is that the 130-145-item false-positive hand list must not return; no case
  asserts it. Fixture: `../..` in .out data, `core/x` inside regex text and a .rxt comment, a bare `x.c` prose citation;
  assert ZERO refusals/listings.
Today's five moves vs the fixture: C-string STOP (case 6: reproduced); generator red at base (case 9: reproduced, but the
real one was doc_census in G5 territory, CHECK-9); guide overflow (inherited case); WRAPPED paths, the only real hand edits
(dirmove2/3 reports: 5 of 5) are NOT reproduced; the brace glob in a guide (dirmove2_report.md:7, src/parse/CLAUDE.md:77)
has no code-mode case (case 7 is Makefile globs); gates run by hand after the move (dirmove2:11, dirmove3:11) is covered
only by FAULT injection (CHECK-13). The test-corpus load timeout (dirmove3tri) is owed-run noise, correctly out of scope.
Design should say: add cases 13-24 for the list above, each with the byte-identical-tree drill. Effort: M. Blast: acceptance.

## PROBED-AND-HELD
- Makefile header PREREQUISITE left at the old path (FACTS_HDRS Makefile:233-237, KITHDRS :140-141, the obj rule :241): a fresh
  build fails "No rule to make target" -> G1 red. Held (the dead object-TARGET case is CHECK-5).
- Include missed in a G1/G2-compiled file (LIBSRCS, KITSRCS, cli/main.c, scripts/ksgen.c): compile error -> G1 red; no bare
  include in src/ or memfn/src shadows a system header (`grep -rhoE '#include *"[a-z_0-9]+\.(h|def|inc)"'`: 23 names, none
  limits.h/stdio.h/...). Held.
- `tests/lib/san_scripts.txt` line left stale: tests/ci/cloud_san_check.sh:23 "MISSING on disk" via cloud_population (G4). Held
  (the san_excluded.txt half is only in G3's TT-9, CHECK-4).
- `tests/lib/lib_srcs.sh:36` enumerates by `find` (depth-proof), as the design says. Held.
- Object basenames: no duplicates across src/*/*.c, memfn/src/*.c, shared/*.c today; no nested source dirs today
  (`ls src/*/*/*.c memfn/src/*/*.c` empty), so the widening picks up nothing stray today. Held (multiset point in CHECK-5).
- Full-path spec / guide / SAB_DESC text left stale: the verify's old-path grep catches it (design_move check():830-840 scans
  every tracked non-history file, moved files included since ADEQ-6). Held for FULL spellings (non-full forms: CHECK-7/8).
- SAB_FILE3..9: 0 rows use them (anchor_map loops to 9); no live SAB_BEFORE quotes a moved file's own self-name line (2 rows
  carry a path in SAB_BEFORE: S3588 Makefile, S644 a C table row; neither a self-name). Held today; S3588 is CHECK-2.
- The test-corpus red of dirmove3tri (load timeout) is owed-run noise, correctly outside the tool.

## End
CRITIC COMPLETE
