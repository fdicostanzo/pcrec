# COMMON brief — critic round r255 `memfn-lc0` (CODE mode)

Read this whole file first, then your lens brief. Round dir (relative paths below are from it):
/var/tmp/pcrec-claude/scratch/crit-memfn-lc0/

## Scope mandate (binding)
- This is the Mac (aarch64, M1 Max). Touch ONLY the pcrec repo (/Users/claude/pcrec) and pcrec-bench
  (/Users/claude/pcrec-bench), both READ-ONLY. No edits, no commits, no `make`, no test suites, no
  `git checkout`/`worktree`/`stash`/`reset` in either repo. Never write /tmp, $HOME, ~/.claude, /Users/fdicostanzo,
  another worktree, or the main tree.
- Scratch ONLY under YOUR lens dir `<round>/<lens>/`. Before running anything:
  `export TMPDIR=<round>/<lens>/tmp PCREC_TMPDIR=<round>/<lens>/tmp; mkdir -p $TMPDIR`.
- `gcc-16` is GNU gcc (plain `gcc` is clang). Bare `timeout` is GNU. Every pcrec compile runs under `timeout 60` (the
  kit does it); a generated/growth family under `/Users/claude/pcrec/scripts/watchdog -s 120 -m 4g -S <lens> -- ...`.
  Mac timings are directional only.
- You never run `make` or a suite. The COORDINATOR holds the Mac suite lock (worktrees/.mac-suite.lock) for the round;
  never touch it. If you need a suite run (G2, mech, a tests/ script), APPEND a request to
  `<round>/<lens>/REQUEST.md` (the exact command and why); the coordinator polls it, runs the command and writes the
  result beside it (`<lens>/REQUEST.result`). Do not wait idle more than 30 min for it: note it in your file and go on.
- A hook blocks `cd worktrees/...` chained with other commands: use absolute paths, `git -C`, or a `( cd X && ... )`
  subshell. In zsh a variable holding several words does not word-split: use `bash -c` or arrays.
- COMPILE BUDGET (pcrec compiles + gcc builds of emitted C or probes), for the WHOLE round: 1,400. Per lens:
  ident 600, checks 500, readers 150, house 150. A `rk cmpc` is 2 compiles. A matrix you plan states its PRODUCT next
  to your cap before you run it (e.g. `20 patterns x 3 flag sets x 2 trees = 120; cap 600`). The coordinator runs the
  corpus-wide identity sweeps itself (below); do not repeat them.
- Pass patterns in single quotes or via a file; check the `Pattern:` header of every emitted file you cite. Compare two
  compilers' C under the SAME basename in two dirs (the kit does: every output is `m.c`).

## Subject (frozen)
- Branch `lane/lc0` at **SUBJECT a4485c62e** (`git rev-parse` it yourself). **BASE b35bbf85c** = the lane's parent (also
  the tip of the kit branch it was cut from). Use b35bbf85c as BASE, NOT a merge-base with main.
- What it claims to be: unit **LC-0** of the kit's R-55 design, a BYTE-IDENTICAL refactor in memfn/src: the presence
  entries' accessors (`kit_pres_member_term`, by-value `kit_pres_run_span`, `kit_pres_ctx`, `kit_pres_head`,
  `kit_pres_landmark`), `kit_back_bound`, `set_at` through `wf_at` (declaration moved window.h -> kit.h), and the FUNC
  define split into `ofs_fn_decide` / `ofs_fn_render` (`fn_plan`), with `precheck_define` calling decide BEFORE
  `run_comment` and render after; re-anchored mech rows S691, S692, S695, S1097, S458, S1107, S3111 (+ the S3111 twin in
  memfn/tests/run_g2_pres.sh); two new rows S4650 `pctx-head-is-landmark` (DETECTED) and S4651 `pctx-split-order`
  (declared UNDETECTED); cloud mech shards regenerated; memfn/src/CLAUDE.md lines.
- The diff (ALWAYS with these excludes):
  `git -C /Users/claude/pcrec diff b35bbf85c a4485c62e -- . ':!docs/dev/lanes/lc0*' ':!memfn/docs/journal.md' ':!memfn/docs/responses.md' ':!memfn/docs/wake.md'`
  The code is in memfn/src (compose.c, finder.c, generic.c, kit.h, ofsskip.c, precheck.c, presence.c, window.h,
  window_parts.c); tests/mech/sabotages/ (9 files); memfn/tests/run_g2_pres.sh; tests/ci/cloud_mech_shards.tsv.
- REVIEW TREE (built, gcc-16, 0 warnings): /Users/claude/pcrec/worktrees/crit-memfn-lc0 at SUBJECT (its copy of the
  lane report was deleted; do not look for it). BASE build: <round>/base/ (a `git archive` of b35bbf85c, built).

## The documents of record (read in the REVIEW TREE; cite file + section/line of that copy)
- docs/design/memfn/landctx_design.md (rev 3.1): THE SPECIFICATION is section "### The readers raised (unit LC-0,
  before the seam, byte-identical)" (lines ~509-590) and "THE FUNC DEFINE'S TWO HALVES" through the [r254 FIXIND-4]
  paragraph (lines ~652-692) inside "### The landmark, the order and the decision". THE GATE OF RECORD is the
  "### Units, in order, with their triggers" table, row LC-0 (line ~1252). The two rows' definitions: section
  "### G2 tests and sabotage rows (ids at the go)", the `pctx-head-is-landmark` and `pctx-split-order` bullets
  (lines ~1173-1179). "### What moves bytes, abi and spec": "LC-0: nothing".
- docs/design/dfa_engine/flipcand_arch.md: row S24 and its "## Addendum 2026-12-19: S24 edited by R-55's units
  LC-0..LC-1b" (line ~897) — THE SITE LIST OF RECORD, at FUNCTION granularity ("a site-map row authorizes an edit to
  the sites it names; a file-level hit authorizes no kit edit"). LC-0's row lists 17 sites.
- memfn/docs/requests.md: "## RULINGS ON R-55's design (main, 2026-12-19 ...)" (line ~1189): BUILD GO for LC-0 ("a
  small byte-identical refactor (D191 addendum 2)"), Q-1/Q-7/Q-10 etc.
- The guide: docs/dev/guide/ (README.md, coding.md, style.md, architecture.md, critics.md); memfn/CLAUDE.md,
  memfn/NOTES.md, memfn/src/CLAUDE.md (+ its NOTES.md if present); docs/dev/learnings.md §3.
- Earlier DESIGN rounds on this design (allowed; they are not reviews of this code):
  docs/dev/reviews/2026-12-19-r25{1,2,3,4}-memfn-landctx*-design.md (+ dirs), in the review tree.
- decisions.md / plan.md: read via `git -C /Users/claude/pcrec show 2f218a41d:docs/dev/decisions.md` and
  `git -C /Users/claude/pcrec show 22234cd43:docs/dev/plan.md` (the freeze commits), never the live tree.
- Also allowed: memfn/include/memfn.h, memfn/docs/trace_format.md, docs/design/memfn/*.md, tests/, memfn/tests/,
  scripts/ (read only), tests/mech/run_sabotage_matrix.sh's header (row format, SAB_EXPECT kinds, ANOMALY).

## Interim facts the subject relies on (do not rediscover as findings; DO attack them if the code contradicts them)
- Before LC-1a no entry states a context: the composer (compose.c `kit_presence_check`) refuses a member with more than
  one term or a nonzero term offset, and the run's context; so `kit_pres_ctx` reads w 0 on every admitted entry. LC-0 is
  claimed byte-identical on that premise. "No parameter ahead of its reader" (D77): `ofs_fn_decide` lands WITHOUT
  `ask`; `kit_pres_landmark` has no production reader until LC-1b (the design puts its definition at LC-0, ruled; the
  plant S4650 uses it). No abi, no spec hunk, no `MF_SITE_ABI` change at LC-0.
- G2 and test-codegen have Mac-host reds that ALSO exist at BASE: a red you see on the Mac is the subject's only if it is
  absent at BASE.

## Run kit (kit/ — READ-ONLY; copy what you modify into your lens dir)
- `kit/rk` — header documents it. TREE selector: `subject` (default), `base`, `trace-subject`, `trace-base` (both built
  `-DMF_TRACE -DPCREC_CAND_TRACE`: `PCREC_CAND_TRACE=1 PCREC_MF_ROUTE_TRACE=1` print CANDTRACE/MFTRACE on stderr; see
  memfn/docs/trace_format.md), `trip`, `plant:<ROW>`, `base-plant:<ROW>`.
  e.g. `TREE=plant:S4651 kit/rk cmpc '(?<=item )done' <lensdir>/x -fcomments` -> SAME/DIFF vs base.
  `kit/rk emit 'P' DIR [flags]`, `kit/rk cmp 'P' DIR SUBJFILE` (vs libpcre2), `kit/rk oracle 'P' SUBJFILE`.
  Flags after DIR: `-fcomments`, `-e utf8`, `--engine=vm`, `-fmemfn-simd=x86-64` (emit-only SIMD level, compiles on the
  Mac as text), `--memfn=no-<row>`. Default flags are `--features all -p rx`.
- PLANTS (plants/<ROW>/tree, built from a SUBJECT `git archive` + the review tree's build/, the row's SAB_BEFORE ->
  SAB_AFTER applied with an EXACT SAB_COUNT match, build/pcrec + pcrec-harness rebuilt): every mech row whose anchor
  lies in a function or header the subject touches (42 rows; `kit/anchor_map_subject.tsv`), plus BASE-side plants
  `base-<ROW>` of the 7 re-aimed rows built from BASE's version of each row (`plants/base-<ROW>/`). Each plant dir holds
  `apply.log` and `build.log`; `kit/PLANTS.md` lists build status. A plant whose build failed has no binary.
- TRIP tree (trip/tree, `TREE=trip`): SUBJECT plus coordinator tripwires (`.coord`-free description: it LOGS, never
  aborts, to the file named by `$LC0_TRIP`, one line per reach) at: `kit_pres_run_span` when the raw run span has
  start != 0, core_lo != 0, core_len != len or a context; `kit_pres_member_term` when nterm != 1 or term 0's offset
  != 0; `set_index` (ofsskip.c) when d < 0; `kit_back_bound` every call (FL arm marked); `precheck_define` when the
  decide half fails. The coordinator runs the corpus + G2 through it; results land in kit/STATUS.md.
- Anchor maps: `kit/anchor_map_subject.tsv` (rows anchored in touched functions), `kit/anchor_map_all_subject.tsv`
  (all rows at SUBJECT), `kit/anchor_map_base_vs_subject.diff` (rows whose enclosing function changed).
  `kit/m6read_subject.txt`: `scripts/m6read_check_sab_anchors.py` at SUBJECT.
- kit/STATUS.md: the coordinator's running results (identity sweeps SUBJECT vs BASE on 5 arms: plain byte with
  emit-ir/composition/facts, plain utf8, `-fcomments` byte and utf8, `-fcomments -fmemfn-simd=x86-64`; TRIP vs BASE on
  3 arms; plant S4651 vs SUBJECT under `-fcomments`; G2 pres/win against the TRIP library; MFTRACE witness compare).
  Re-read it before you conclude a claim the sweeps settle; if a verdict you need is missing, ask via REQUEST.md.

## DENYLIST (never open, grep, diff or list; exclude from EVERY grep and git diff)
- docs/dev/lanes/lc0* (the lane's report, deliver, rulings files and the whole docs/dev/lanes/lc0_evidence/ directory,
  which IS in the subject's commits: exclude it from every `git diff`/`git show`/`git grep`).
- memfn/docs/journal.md, memfn/docs/responses.md, memfn/docs/wake.md (memfn/docs/requests.md is ALLOWED).
- `git log` bodies beyond subject lines; job logs; the box queue; OTHER worktrees under /Users/claude/pcrec/worktrees/
  (above all `lc0`, `landctx*`) except the review tree; the lane's scratch /var/tmp/pcrec-claude/scratch/lc0/; earlier
  rounds' scratch dirs (/var/tmp/pcrec-claude/scratch/crit-*) other than THIS round's; this round's `.coord/`.
- SAB_DOC_FIGURE lines and comments in rows S4650/S4651 cite the lane report: do not follow the citation.
Ready excludes: `git grep ... -- ':!docs/dev/lanes/lc0*' ':!memfn/docs/journal.md' ':!memfn/docs/responses.md' ':!memfn/docs/wake.md'`;
plain grep: `--exclude='lc0*' --exclude-dir='lc0*' --exclude=journal.md --exclude=responses.md --exclude=wake.md
--exclude-dir=worktrees --exclude-dir=.coord`.
Your `deliver.txt` is an INPUT: never edit it.

## Output format (binding)
- Your findings file `<lens>/findings.md` is PRE-CREATED with its headings: APPEND to it (Edit, or `cat >>`); NEVER
  overwrite it with Write (the harness refuses a subagent's whole-file Write and the file stays empty). Append each
  finding THE MOMENT you have it, one append per finding.
- Each finding: id `<LENS>-n` (IDENT-n, CHECK-n, READERS-n, HOUSE-n); CONFIRMED (with repro: input, command, observed vs
  expected) or SUSPECTED (what would confirm it); severity (answer / speed / size / maintenance / doc / design); effort;
  blast radius; file:line at SUBJECT and the design's section. A finding against a ruled D-row or a ruling of record
  cites it and argues, or is dropped.
- Findings go under `## Findings`, ABOVE `## PROBED-AND-HELD`. PROBED-AND-HELD lists what you checked that held, with
  case counts. State the minimum/maximum witness size your probes reached.
- LAST: append `CRITIC COMPLETE` under `## End`, then run
  `/Users/claude/pcrec/scripts/lanecheck --dir /var/tmp/pcrec-claude/scratch/crit-memfn-lc0 --deliver /var/tmp/pcrec-claude/scratch/crit-memfn-lc0/<lens>/deliver.txt <lens>`
  It PASSES only on "lanecheck: DONE rc=0" ("DONE rc=1" is a failure: fix the form and re-run).
- Final reply: at most 150 words. A failed final reply is EXPECTED for a nested agent and needs no escalation: the
  CRITIC COMPLETE line in your file is the delivery. If your findings-file append is REFUSED, return your findings as
  your final text at once, marked "relayed" (do not route around the refusal).
