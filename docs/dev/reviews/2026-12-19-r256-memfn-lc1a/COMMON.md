# COMMON brief — critic round r256 `memfn-lc1a` (CODE mode)

Read this whole file first, then your lens brief. Round dir (relative paths below are from it):
/var/tmp/pcrec-claude/scratch/crit-memfn-lc1a/

## Scope mandate (binding)
- This is the Mac (aarch64, M1 Max). Touch ONLY the pcrec repo (/Users/claude/pcrec) and pcrec-bench
  (/Users/claude/pcrec-bench), both READ-ONLY. No edits, no commits, no `make`, no test suites, no `git fetch`,
  `checkout`, `worktree`, `stash` or `reset` in either repo. Never write /tmp, $HOME, ~/.claude, /Users/fdicostanzo,
  another worktree, or the main tree. The review tree is read-only too.
- Scratch ONLY under YOUR lens dir `<round>/<lens>/`. Before running anything:
  `export TMPDIR=<round>/<lens>/tmp PCREC_TMPDIR=<round>/<lens>/tmp; mkdir -p $TMPDIR`.
- `gcc-16` is GNU gcc (plain `gcc` is clang). Bare `timeout` is GNU. Every pcrec compile runs under `timeout 60` (the
  kit does it); a generated/growth family under `/Users/claude/pcrec/scripts/watchdog -s 120 -m 4g -S <lens> -- ...`.
  Mac timings are directional only.
- You never run `make` or a suite. The COORDINATOR holds the Mac suite lock for the round; never touch
  worktrees/.mac-suite.lock. If you need a suite run (G2, mech, a tests/ script) on a tree, APPEND a request to
  `<round>/<lens>/REQUEST.md` (the exact command, tree, and why); the coordinator polls it and writes the result to
  `<lens>/REQUEST.result`. Do not wait idle more than 30 min for it: note it in your file and go on.
- A hook blocks `cd worktrees/...` chained with other commands: use absolute paths, `git -C`, or a `( cd X && ... )`
  subshell. In zsh a variable holding several words does not word-split: use `bash -c` or arrays.
- COMPILE BUDGET (pcrec compiles + gcc builds of emitted C, kit drivers or probes), for the WHOLE round: 1,000. Per lens:
  statement 350, readers 150, checks 400, house 100. A `rk cmpc` is 2 compiles; a `kd` build is 1. A matrix you plan
  states its PRODUCT next to your cap before you run it (e.g. `20 patterns x 3 flag sets x 2 trees = 120; cap 350`).
  The coordinator runs the corpus-wide identity sweeps and every plant's G2 run itself (below); do not repeat them.
- Pass patterns in single quotes or via a file; check the `Pattern:` header of every emitted file you cite.

## Subject (frozen)
- Branch `lane/lc1a` at **SUBJECT 9ace1f22d** (`git rev-parse` it yourself). **BASE 9a57d395d** = the lane's parent,
  the tip of the kit branch `lane/memfn-lc0` it was cut from. Use 9a57d395d as BASE, NOT a merge-base with main.
- What it claims to be: unit **LC-1a** of the kit's R-55 design: a kit SEAM event, `MF_SITE_ABI` 30 -> 31 (NOT a pcrec
  `abi` event, D207); the widened presence entries (a MEMBER's w context terms before its own; THE RUN's span starting
  at -w with its OWN length L = `len` + `start`); `mf_pred.ctx_exact` and its clear sites; new refusals; the re-based
  run-length rule; memfn.h contract re-wordings (incl. `mf_run_reply`); a PCTX trace record FORMAT
  (memfn/docs/trace_format.md); new mech rows S4660-S4663 and G2 additions (g2_pres_gen.c ctx_table / ctx_twin,
  g2_win_gen.c's three window refusals, run_g2_pres.sh/run_g2_win.sh tables, floors and REACH tokens); cloud mech
  shards regenerated. It also carries review r255's F10, ruled to this unit: "The composer refuses a context deeper
  than MF_MAX_BACK, and G2 gets a refusal case at w = MF_MAX_BACK + 1; the accessor never clamps silently once contexts
  are admitted" (docs/dev/reviews/2026-12-19-r255-memfn-lc0.md, F10 and "Manager's ruling").
- Nothing in pcrec states a context yet (that is main's later unit 4): on pcrec's corpus every entry is unwidened.
- The diff (ALWAYS with these excludes):
  `git -C /Users/claude/pcrec diff 9a57d395d 9ace1f22d -- . ':!docs/dev/lanes/lc1a*' ':!memfn/docs/journal.md' ':!memfn/docs/responses.md' ':!memfn/docs/wake.md'`
  Code: memfn/include/memfn.h, memfn/src/{compose.c,kit.h,presence.c,window_check.c}; tests: memfn/tests/g2/
  {g2_pres_gen.c,g2_win_gen.c}, memfn/tests/run_g2_{pres,win}.sh, tests/mech/sabotages/S466[0-3]_*.sh,
  tests/ci/cloud_mech_shards.tsv; docs: docs/design/memfn/{integration.md,landctx_design.md},
  docs/dev/guide/architecture.md (row 47), memfn/NOTES.md, memfn/docs/trace_format.md.
- REVIEW TREE (built, gcc-16, 0 warnings): /Users/claude/pcrec/worktrees/crit-memfn-lc1a at SUBJECT (its copy of the
  lane report was deleted; do not look for it). BASE build: <round>/base/ (a `git archive` of 9a57d395d, built).

## The documents of record (read in the REVIEW TREE; cite file + section/line of that copy)
- docs/design/memfn/landctx_design.md (rev 3.1, as at SUBJECT): THE SPECIFICATION is section
  "### The statement (unit LC-1a, the seam event, `MF_SITE_ABI` 31)" (lines ~455-507). THE GATE OF RECORD is
  "### Units, in order, with their triggers", row LC-1a (line ~1253). Also: "### The readers raised" (~509-590),
  "### What moves bytes, abi and spec" (~926-966, its LC-1a bullet and the integration.md §14 bullet),
  "### G2 tests and sabotage rows (ids at the go)" (~1011-), "### The CHOICE table `pc`" (~791-826, PCTX format).
- docs/design/dfa_engine/flipcand_arch.md: row S24 and "## Addendum 2026-12-19: S24 edited by R-55's units LC-0..LC-1b"
  (line ~897) — THE SITE LIST OF RECORD, at FUNCTION granularity ("a site-map row authorizes an edit to the sites it
  names; a file-level hit authorizes no kit edit"). Its LC-1a row lists 10 sites.
- memfn/docs/requests.md: "## RULINGS ON R-55's design (main, 2026-12-19 ...)" (line 1189): BUILD GO for LC-1a, Q-2
  ("[ARV-10-ONE-DENY]'s trigger fires at LC-1a: considered, NOT bundled, trigger kept"), Q-1 etc.
- docs/dev/reviews/2026-12-19-r255-memfn-lc0.md (review of the PREVIOUS unit LC-0, which is BASE): F10, "Manager's
  ruling". Earlier DESIGN rounds r251-r254 (docs/dev/reviews/2026-12-19-r25{1,2,3,4}-*) are allowed.
- The guide: docs/dev/guide/ (README.md, coding.md, style.md, architecture.md, critics.md); memfn/CLAUDE.md,
  memfn/NOTES.md, memfn/src/CLAUDE.md (+ its NOTES.md if present); docs/dev/learnings.md §3.
- decisions.md / plan.md: read at the RULINGS FREEZE `origin/main` = 0065bc7e6
  (`git -C /Users/claude/pcrec show 0065bc7e6:docs/dev/decisions.md`), never the live tree. NOTE: the local `main`
  ref (6c2473822) is STALE; main's R-55 ruling commits (D212 add. 3, the S24 addendum) are on origin/main and in the
  subject's history.
- Also allowed: memfn/include/memfn.h, memfn/docs/trace_format.md, docs/design/memfn/*.md, tests/, memfn/tests/,
  scripts/ (read only), tests/mech/run_sabotage_matrix.sh's header (row format, SAB_EXPECT kinds).

## Interim facts the subject relies on (do not rediscover as findings; DO attack them if the code contradicts them)
- "No kit row reads a stated context before LC-1b: every stated context is PC2" (design). A context is a FILTER fact,
  proven nothing. `kit_ctx.exact` has no reader until LC-1b. The PCTX record's WRITER lands at LC-1b (the subject's
  trace_format.md text); whether LC-1a's gate asked for a writer is a question for the house/rulings lens only.
- `kit_pres_landmark` and `ofs_fn_decide`'s `ask` have no production reader until LC-1b (ruled at LC-0, D77).
- G2 and test-codegen have Mac-host reds that ALSO exist at BASE: a red you see on the Mac is the subject's only if it is
  absent at BASE. kit/STATUS.md reports G2 at both.

## Run kit (kit/ — READ-ONLY; copy what you modify into your lens dir)
- `kit/rk` — header documents it. TREE selector: `subject` (default), `base`, `trace-subject`, `trace-base` (both built
  `-DMF_TRACE -DPCREC_CAND_TRACE`; `PCREC_CAND_TRACE=1 PCREC_MF_ROUTE_TRACE=1` print CANDTRACE/MFTRACE on stderr; see
  memfn/docs/trace_format.md), `plant:<NAME>` (plants/<NAME>/tree/build/pcrec). (Ignore the header's `base-plant`.)
  e.g. `kit/rk cmpc '(?<=abc)z' <lensdir>/x -fcomments` -> SAME/DIFF vs base.
  `kit/rk emit 'P' DIR [flags]`, `kit/rk cmp 'P' DIR SUBJFILE` (vs libpcre2), `kit/rk oracle 'P' SUBJFILE`.
  Flags after DIR: `-fcomments`, `-e utf8`, `--engine=vm`, `-fmemfn-simd=x86-64`, `--memfn=no-<row>`. Default flags:
  `--features all -p rx`.
- `kit/kd` — builds a KIT-LEVEL C driver (your own .c calling mf_pres_ports / mf_define / mf_emit / mf_use on hand-built
  `mf_site`s) against a tree's memfn/include + memfn/src headers and its build/libpcrec.a, with ASan+UBSan:
  `TREE=subject|base|plant:<NAME> kit/kd driver.c <lensdir>/bin`. Templates for building sites by hand:
  memfn/tests/g2/g2_pres_gen.c `ctx_base`, `c_mem`, `c_run`, `ctx_admit`, `ctx_refuse`, `art_of`, `site_base`
  (presence sites), and g2_win_gen.c's control block near the `G2WCTX` lines (window sites).
- PLANTS (plants/<NAME>/tree: a SUBJECT `git archive` + the review tree's build/, the edit applied with an EXACT count
  match, build/pcrec, pcrec-harness and libpcrec.a rebuilt; `apply.log`, `build.log` per plant). Names:
  - the subject's own mech rows: `S4660`, `S4661`, `S4662`, `S4663` (each row's SAB_BEFORE -> SAB_AFTER);
  - coordinator arm plants V01..V15 (the edit of each is in its apply.log; one per distinct clause of the new rules):
    V01 pres_pred_clear without ctx_exact; V02 pres_span0_clear without ctx_exact; V03..V09 pres_member_ctx's depth,
    kind, offset, need, table_ref, empty-set and ctx_exact-bits clauses each disabled; V10 pres_run_check's ctx_exact
    bits clause disabled; V11/V12 wf_old_fields without `omin` / without `member_order`; V13 pres_run_check's
    `start > 0` clause disabled; V14 kit_presence_check reads term[0] as the member's own term; V15 the MF_WSPAN_POS
    cap moved from `len` to L.
  The COORDINATOR runs G2 (pres or win, per the plant's site) on every plant, and on SUBJECT and BASE; verdicts land in
  kit/STATUS.md as they finish. Do not rerun them; read STATUS.md.
- `kit/anchor_map_subject.tsv`, `kit/anchor_map_base.tsv`: mech rows anchored in the touched functions/headers.
  `kit/m6read_subject.txt`: scripts/m6read_check_sab_anchors.py at SUBJECT (rc=0).
  `kit/cloud_population_subject.txt`: tests/ci/cloud_population.sh at SUBJECT (rc=0).
- kit/STATUS.md: the coordinator's running results (identity sweeps SUBJECT vs BASE: plain byte with
  emit-ir/composition/facts, plain utf8, `-fcomments` byte and utf8, `-fcomments -fmemfn-simd=x86-64`, the trace
  family; the whole-ledger plant COMPILE census at BASE and SUBJECT; G2 per tree). Re-read it before you conclude a
  claim the sweeps settle; if a verdict you need is missing, ask via REQUEST.md.

## DENYLIST (never open, grep, diff or list; exclude from EVERY grep and git diff)
- docs/dev/lanes/lc1a* (the lane's report, deliver and rulings files) — exclude from every `git diff`/`git show`/
  `git grep`.
- memfn/docs/journal.md, memfn/docs/responses.md, memfn/docs/wake.md (memfn/docs/requests.md is ALLOWED).
- `git log` bodies beyond subject lines; job logs; the box queue; OTHER worktrees under /Users/claude/pcrec/worktrees/
  (above all `lc1a`, `lc0*`, `landctx*`, `memfn*`) except the review tree; the lane's scratch
  /var/tmp/pcrec-claude/scratch/lc1a/; earlier rounds' scratch dirs (/var/tmp/pcrec-claude/scratch/crit-*) other than
  THIS round's; this round's `.coord/`; other lenses' dirs.
- The SAB_DOC_FIGURE lines of S4660-S4663 cite the lane report: do not follow the citation.
Ready excludes: `git grep ... -- ':!docs/dev/lanes/lc1a*' ':!memfn/docs/journal.md' ':!memfn/docs/responses.md' ':!memfn/docs/wake.md'`;
plain grep: `--exclude='lc1a*' --exclude-dir='lc1a*' --exclude=journal.md --exclude=responses.md --exclude=wake.md
--exclude-dir=worktrees --exclude-dir=.coord`.
Your `deliver.txt` is an INPUT: never edit it.

## Output format (binding)
- Your findings file `<lens>/findings.md` is PRE-CREATED with its headings: APPEND to it (Edit, or `cat >>`); NEVER
  overwrite it with Write (the harness refuses a subagent's whole-file Write and the file stays empty). Append each
  finding THE MOMENT you have it, one append per finding.
- Each finding: id `<LENS>-n` (STMT-n, READERS-n, CHECK-n, HOUSE-n); CONFIRMED (with repro: input, command, observed vs
  expected) or SUSPECTED (what would confirm it); severity (answer / speed / size / maintenance / doc / design); effort;
  blast radius; file:line at SUBJECT and the design's section. A finding against a ruled D-row or a ruling of record
  cites it and argues, or is dropped.
- Findings go under `## Findings`, ABOVE `## PROBED-AND-HELD`. PROBED-AND-HELD lists what you checked that held, with
  case counts. State the minimum/maximum witness size (w, L, nterm) your probes reached.
- LAST: append `CRITIC COMPLETE` under `## End`, then run
  `/Users/claude/pcrec/scripts/lanecheck --dir /var/tmp/pcrec-claude/scratch/crit-memfn-lc1a --deliver /var/tmp/pcrec-claude/scratch/crit-memfn-lc1a/<lens>/deliver.txt <lens>`
  It PASSES only on "lanecheck: DONE rc=0" ("DONE rc=1" is a failure: fix the form and re-run).
- Final reply: at most 150 words. A failed final reply is EXPECTED for a nested agent and needs no escalation: the
  CRITIC COMPLETE line in your file is the delivery. If your findings-file append is REFUSED, return your findings as
  your final text at once, marked "relayed" (do not route around the refusal).
