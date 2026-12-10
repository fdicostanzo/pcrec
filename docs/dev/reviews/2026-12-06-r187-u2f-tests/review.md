# Review r187 — u2f-tests (code, LIGHT) — DRAFT with PROPOSED dispositions

## Subject
- Branch `u2fd27` at SUBJECT 08cc6ed532ce0fd79ab3634d218984c03cb7a8ae; lane BASE (the lane's parent) 37d630cd5; the branch merges
  main 1087f49cc, so the lane's own change is `git diff 1087f49cc 08cc6ed53` (tests/checkers_d27/*, Makefile section + TEST_SECTIONS,
  tests/ci/cloud_test_shards.tsv row, .gitignore, tests/CLAUDE.md, docs/testing.md).
- Review tree built unlocked at SUBJECT (rc 0); libpcre2 10.46. Rulings frozen at 1087f49cc; no drift at hand-back.
- FREEZE NOTE: the launcher's brief listed `tests/ci/measured_test.tsv` as wired; the diff does not touch it (the shard row is an
  honestly-labelled ESTIMATE). Not a finding.
- FREEZE NOTE: the "ruled 2026-12-06, ~1-4 min, TEST_SECTIONS member" ruling has its only in-tree record in the Makefile comment.

## Lenses as run
| lens | model | question | why chosen | time |
|---|---|---|---|---|
| check adequacy (+ all plants) | opus | can each check gen.py/lib.py makes fail when pcrec is wrong in the way it claims; is the oracle call matched | subject IS a check; "can it fail" is the round's first question | 9.6 min |
| wiring + parallelism (+ standing questions) | sonnet | as a make section and CI shard: prompt, bounded, deterministic, loud, writes only where allowed | new TEST_SECTIONS member + CI shard; owner's parallelism item; sibling D27 corpora exist | 13.5 min |
| extract fidelity | sonnet | does the cell set exercise each extract promise in its stated mode, and does each expectation follow the extract text | D27 corpus: the tests' contract is the extract | 5.3 min |

All three files complete; all nested final replies undelivered (expected). Kit: `kit/run_gen.sh` + `kit/mkplant.sh` (fake build dir:
real binary + transform of emitted C / stderr / exit code), so plants needed no rebuilds.

## Which lens caught what
- Unpromised refusal / broken compile passes on '?' cells: all three (CHECK-1, WIRE-6, EXTRACT-2).
- Default engine of hosted patterns ungated: check adequacy + extract (CHECK-3, EXTRACT-1).
- P1 identity rows compare stale files: check adequacy + extract (CHECK-4, EXTRACT-7 last bullet).
- Harness crash handling: check adequacy + wiring (CHECK-7, WIRE-4).
- Wiring/TT-9/.PHONY/version/paths: wiring only. Extract-text defect and coverage gaps: extract only.

## Findings (consolidated) with PROPOSED dispositions

### F1 = CHECK-1 + WIRE-6 + EXTRACT-2 — any non-zero compile on a '?'/None cell holds, and its answer cells silently vanish (answer) — FIX-NOW
gen.py:77-119: `ok` starts True; for want in ('?', None) a refusal only sets a note (gen.py:112-113), and `if refused ... continue`
(gen.py:119) drops every answer cell. `refused = (c.rc != 0)` folds rc 1 (refusal), 99 (emitted C fails gcc, lib.py:104-107),
124 (compile timeout, lib.py:84-86) and signal deaths together. 70 of 871 cases are '?' in both modes (P7-byte/ucp/ci, P6-empty,
R-edge, P11), default mode '?' on ~548 more.
Verified (coordinator re-run): plant `refuseprop` (lever refuses every `\p{`/`{..255}` pattern, exit 1 + offset) -> `--only R` 433
cells, 0 not holding, 4 planted refusals in cells.tsv. Critic plants: `gccfail` (`#error` in every --ucp byte artifact) SILENT over
P7; `crashdef` (default-mode compile exits 139) -> P2/P3 34438 -> 17410 cells, still 0 not holding in P2/P3.
Fix shape: "broken" (rc not in {0,1}, missing artifact on rc 0, gcc failure, timeout) never holds; a refusal on a '?' cell whose
pattern libpcre2 accepts is red unless on an explicit allow-list (today: `(?<=\R)x` P7-ucp, `\b(?aW)(?<=ab)c` P11); plus a
per-promise cell-count floor from the committed summary.txt so a vanished population is red (learnings §3, K35).
NOTE for the ruling: setting new expectations on '?' rows touches the D27 rule "expectations change only via a re-cut extract and a
blinded re-derivation". The harness part (broken never holds; refusal-where-libpcre2-accepts is red) is harness code, not an
expectation; the allow-list and the floor are the manager's call on whether they need a blinded author.

### F2 = CHECK-3 + EXTRACT-1 — the default engine of the P2/P3 hosted corpus is never gated (answer/coverage) — FIX-NOW (via blinded re-derivation)
cases.py:225 `add("P2/P3", h, dfl="?")` for all 191 hosted rows; the extract states the default outcome (P2 "the same pattern's default
compile says `vm`, with RX_ENGINE_WHY naming the lookaround"; §3.1 "Engine under the default is `vm` unless the row says `dfa`"; P12).
Only P12's few rows check it. Plant `leak` (harness without the lever behaves as with it): `--only P2` 40202 cells SILENT; red only
via 8 P1/P12 cells, so a narrower leak escapes. The cases.py comment "engines are gated by the P2/P3 rows" is circular.
Expectation change -> route through the D27 process (u2fcut/blinded author), since it follows directly from extract text.

### F3 = CHECK-2 — a false `never_matches=empty-machine` on a MATCHING pattern is never red (answer) — FIX-NOW
gen.py:179-181: probe-matching `nm` patterns become 'info' rows with holds=True unconditionally. Verified: plant `factall` (every
lever fact rewritten to empty-machine) -> `--only P8` 4868 cells, 0 not holding; `(?<=ab)b(?<!ab)` and `(?=a)(?<=b)` both read
`observed empty-machine Y` though both match. The dangerous direction (a consumer may skip matching). Fix: the info branch asserts
`vl != "empty-machine"` when the probes found a match (P8's converse, no new expectation).

### F4 = CHECK-4 (+ EXTRACT-7 bullet) — P1 identity rows compare stale files, ignore exit codes, skip the .h (answer) — FIX-NOW
gen.py:194-205 reuses p1h.c/p1p.c across six patterns, reads no return code, compares only .c. Verified: plant `p1stale` (both
binaries refuse `x(?<=a|bc)y -i` in default mode) -> `--only P1` 37359 cells, 0 not holding; row reads `identical identical Y`; that
pattern/flag pair is in no other case. Plant `p1hdr` (CLI .h differs) SILENT. Fix: unique names or delete before each run, require
rc 0 + both files, compare .h too.

### F5 = WIRE-5 — run_checkers_d27.sh is in neither san_scripts.txt nor san_excluded.txt: `make test-codegen` [TT-9] goes RED (answer/gate) — FIX-NOW
Verified: sourcing `tt9_audit` from tests/codegen/run_codegen_tests.sh and running it read-only on the review tree prints
`UNLISTED tests/checkers_d27/run_checkers_d27.sh`. The sibling has `tests/subst/run_d27.sh NO-C-RUN` (san_excluded.txt:133-134).
Fix: one row in tests/lib/san_excluded.txt (DEFER-PLAIN or NO-C-RUN with the reason: gen.py compiles matchers with plain
`gcc -O1 -w`, no GENCFLAGS, lib.py:102). Blocks the landing: the branch's make test and CI go red.

### F6 = WIRE-1 — `test-checkers-d27` missing from the Makefile `.PHONY` list its sibling is on (maintenance) — FIX-NOW
Makefile .PHONY block (~2409-2431) names test-subst-d27/test-alloc, not test-checkers-d27. A stray file of that name skips the
section silently. One token.

### F7 = CHECK-7 + WIRE-4 + WIRE-7 — a harness exception is a bare traceback that the wrapper labels "cells not holding"; WORK leaks; the pool does not stop promptly (maintenance/loudness) — FIX-NOW
gen.py:116 crashes on `None + str` when rc 0 leaves no artifact/RX_ENGINE (plant `noart`); p1_rows' unread rc surfaces as
FileNotFoundError (plant `nofile`); run_subjects/gcc/facts_of/p1 subprocess calls have `timeout=` but no `except TimeoutExpired`.
gen.py exits 1 for both "findings" and "crash"; run_checkers_d27.sh:44 says "1 = cells not holding", and with no findings.tsv nothing
else prints. WORK is not removed (no try/finally). ThreadPoolExecutor waits for every queued future after the first exception, naming
no case; a harness that hangs on every pattern is bounded only by the 3600 s wall (measured: one hung pattern cost 360 s for a 1.4 s
subset). Fix: per-unit try/except returning a failing row naming (promise, pattern, mode); exit 2 = harness error mapped by the
wrapper; try/finally cleanup; `cancel_futures=True` on abort.

### F8 = CHECK-6 — the matcher binary's exit status is never read (answer, low) — FIX-NOW
lib.py:111-122 keys only on line count; plant `exitcrash` (abort after the last answer) SILENT over P6. Mid-run crashes are red only
because stdout buffering loses the answers. Require returncode 0. One line.

### F9 = CHECK-5 — size-band VM that gives up on EVERY subject passes P9's answer cells (design) — PLAN
gen.py:270/283 accepts a give-up on every size-band subject; per-subject this is the letter of P9 ("accepts a give-up but not a wrong
answer"). Plant `p9giveup`: all 1020 size-band answer cells hold. A floor (or give-up counts in summary.txt) is a new expectation:
needs an extract statement first. PLAN: count give-ups into summary.txt now (harness, no expectation); a floor only if the extract owner
states one.

### F10 = WIRE-2 — the SKIP probe never reads the libpcre2 version (design/R5-Q1) — FIX-NOW
run_checkers_d27.sh:27 only loads the .so; lib.py declares pcre2_config_8 and never calls it. A stranger with 10.42 (macOS ships it)
runs 140k cells against the wrong oracle. SUSPECTED for an actual red (only 10.46 here); CONFIRMED that nothing reads the version.
Fix: probe PCRE2_CONFIG_VERSION; SKIP loudly when != 10.46 (or name it "oracle differs").

### F11 = WIRE-3 + WIRE-10 — the documented hand-run writes into the source tree and can scratch in /tmp (design/doc) — FIX-NOW
gen.py:20 default OUT = the script's dir: a hand run rewrites the COMMITTED findings.tsv/summary.txt. gen.py:25 hard-codes
`/var/tmp/pcrec-pcrec/scratch/u2fd27` (user-specific) and falls back to `tempfile.mkdtemp()` (/tmp when TMPDIR unset) — the mandate
forbids /tmp. The make path writes `tests/checkers_d27/__pycache__/` (gitignored, but contradicts "writes only under the temp root").
Fix: scratch/OUT default from PCREC_TMPDIR (scripts/tmpdir.sh's rule), committed record rewritten only by a deliberate flag,
`PYTHONDONTWRITEBYTECODE=1` in the wrapper.

### F12 = EXTRACT-5 — the extract's §3.3 row "`(?<=é)x`, no `-e`, `éx` -> nomatch" contradicts libpcre2, and no cell pins the extract's worked rows (doc/expectation) — PLAN (extract owner) + FIX-NOW part
Verified: libpcre2 10.46, pattern `(?<=é)x` as UTF-8 bytes, no PCRE2_UTF, subject `éx` -> rc 1, [2,3). pcrec agrees (P7-byte cells
hold). The extract row is wrong as spelled (likely meant `\xe9`, one byte). The corpus never transcribes the §3.x worked rows as
cells, so an extract/oracle disagreement is invisible. PLAN: extract fix via the u2fcut process; a pinned-example cell family
(transcribed rows, each cross-checked against libpcre2, loud on mismatch) by a blinded author.

### F13 = EXTRACT-3 — P2 sub-clauses with no cell: callouts/variables in the body; hosted alpha spellings (`(*pla:..)`, `(*plb:..)`, non-atomic `(?*..)`) "behave alike" (coverage) — PLAN (blinded author)

### F14 = EXTRACT-4 + CHECK-8 — P5's "other reason is named in RX_ENGINE_WHY" not asserted (24 P5 + 8 P4/P5-mixed cells); P11 refusals offset-only, `\bx(?<=\bx)` --ucp neither offset nor message (coverage, low) — PLAN
P11 wording is D26 territory (wording is not promised); the P5 naming sentence and the CHECK-8 sameness check (lever err == default
err, extract §4) need no new wording expectation.

### F15 = EXTRACT-6 — expectations beyond the extract text (P3-neighbour possessive/`\G`/DEFINE as `dfa`; P5 atomic/`\K`/subroutine
outside as `vm`; P8 inferred never-match rows; P4 'both error' allowance (fired in 0 cells); `--engine=dfa` refusals on P4 shapes) (expectation) — PLAN
Each is a plausible reading, none quoted from the extract. Route to the extract owner: either the extract states them, or the cells
drop to '?' (after F1, '?' still checks compile + answers). The P2-text vs §3.4 `(?>a(?=b))b` disagreement is an extract defect.

### F16 = EXTRACT-7 — summary.txt promise labels that test other promises (`(?<=^)a` in P2/P3 forced vm by a special case in add();
a P11 refusal under P11-ok; P4/P12 swapped rows; P8 'info' rows; P3-neighbour/R-edge not extract names) (doc) — DOC
Relabel; remove the `(?<=^)a` special case in `add()` (cases.py:12-13) by filing it under P4.

### F17 = WIRE-8 + WIRE-9 — docs/testing.md points at a (prunable) lane report for the runtime; CI weight 30 s is ~3x low for a 4-vCPU runner (doc/speed) — DOC
Measured here: ~280 CPU-s; -j 8 36 s, -j 4 70 s wall (load 12-17). Put the figures in docs/testing.md; set the weight ~90 until CI measures.

## PROBED-AND-HELD (from the critic files)
- Determinism: `--only P6` -j 1 / -j 8 / -j 8 byte-identical cells.tsv; full 140299-cell runs -j 8 twice + -j 4 once byte-identical.
- Wall bound: CHECKERS_D27_WALL=20 with a hanging plant -> rc 1 "exit 124", OUT removed, no stray processes.
- check_shards.sh with the Makefile's TEST_SECTIONS: 88 sections in exactly one of 18 shards, passed.
- Oracle call matches pcrec's flags (UTF/UCP/CASELESS from the same tokens), `from` converted chars->bytes once for both sides.
- RED plants (10): wrong match end, lookbehind blind before `from`, crash on some subjects, refusal without offset, wrong refusal offset,
  refusal exit 2, never_matches `no` on never-match patterns, RX_ENGINE_WHY offset wrong, engine swap (coordinator), lever leak (P1/P12 only).
- P9 bands/forms/caps, P10 why-offsets and refusal spelling, P11 36 refusals, P2 body exclusions (85 P4 patterns), S1 exemption scope,
  R 23 patterns (libpcre2 errors checked) — held.
- Full run on the review build: 140299 cells, 0 not holding; matches committed summary.txt.

## By-id completeness
CHECK-1 F1; CHECK-2 F3; CHECK-3 F2; CHECK-4 F4; CHECK-5 F9; CHECK-6 F8; CHECK-7 F7; CHECK-8 F14.
WIRE-1 F6; WIRE-2 F10; WIRE-3 F11; WIRE-4 F7; WIRE-5 F5; WIRE-6 F1; WIRE-7 F7; WIRE-8 F17; WIRE-9 F17; WIRE-10 F11.
EXTRACT-1 F2; EXTRACT-2 F1; EXTRACT-3 F13; EXTRACT-4 F14; EXTRACT-5 F12; EXTRACT-6 F15; EXTRACT-7 F16 (+ F4).
Standing questions (wiring file): sibling of a family YES (subst/d27, memfn d27_region/d27_frame each re-invent probe/SKIP/wall/OUT/
summary); general form = one `tests/lib/d27_run.sh` + a unit pool that names the failing unit; unlocks with triggers listed there
(cell-count floor and TT-9 class row when a 4th D27 corpus is wired; version SKIP at the first non-10.46 image). PROPOSED: PLAN row.

## Verification
Inline by the coordinator (every CONFIRMED finding had a seconds-long plant or a one-call check): re-ran `factall`, `refuseprop`,
`p1stale` (SILENT as claimed); ran `tt9_audit` read-only (UNLISTED, F5 HOLDS); libpcre2 call for F12 (HOLDS); quoted cases.py:225.
Not re-run: `leak`, `gccfail`, `crashdef`, `p9giveup`, `exitcrash`, `noart`, `nofile`, `p1hdr` (critic cells.tsv quotes stand).

## Lessons for the guide (proposed; full text in .coord/process.md)
1. Check adequacy on a new test section runs every tree-wide test-enumerating audit (TT-9 manifest, check_shards, .PHONY lists) read-only.
2. For harness-only subjects, the kit's fake-build plant wrapper replaces compiler plants (17 plants, 0 builds).
3. Plant the BROKEN outcome on every "not checked" ('?'/None/info) cell class and count the population that drops.
