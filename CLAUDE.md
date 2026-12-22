# pcrec — PCRE-to-C regex compiler

> This file is the maintainers' internal working agreement with their AI
> tooling (process, lanes, box rules). Contributors: read README.md and
> CONTRIBUTING.md; nothing below is required of you.

## MANDATE: repository scope

Work in this project touches ONLY the two mandated repositories: pcrec
(and its git remote github.com/fdicostanzo/pcrec) and its sibling
pcrec-bench (the comparative-benchmark project, added by Frank 2026-08-17;
see its APPROACH.md — dependencies live THERE, never here). Their paths
per box: the Linux dev box (pcrec@192.168.1.17, since 2026-10-07)
/home/pcrec/projects/{pcrec,pcrec-bench}; ubuntubudu
/home/duxevents/{pcrec,pcrec-bench}; the Mac
/Users/claude/{pcrec,pcrec-bench} (Frank 2026-12-12: all session work on the Mac stays in the `claude` user's home; /Users/fdicostanzo is his own, untouched). The ONE allowed place outside them is the temp root
`$PCREC_TMPDIR` (default `/var/tmp/pcrec-<user>`, scripts/tmpdir.sh; Frank
2026-10-28: /tmp is a small RAM tmpfs and is not used). Do not create, modify,
or delete files anywhere else on this machine — no other directories, no
home-directory or system config, no other repos. Session-temporary files
go under the temp root (`scratch/<lane>/`), never committed. Subagents inherit this mandate; state it in their task briefs.

Ahead-of-time compiler: takes a PCRE pattern, emits specialized, self-contained
gcc-dialect C source that matches exactly that pattern (no runtime interpreter,
no dependency on pcrec in the generated code). Design: APPROACH.md.

## Build & test

    make            # builds build/pcrec (CLI) and build/libpcrec.a (library)
    make test       # .rxt corpus + CLI tests + reject table + registry checks
                    # (including PC-3, the registry against libpcre2 — SKIPS
                    # loudly if libpcre2-8-0 is absent) + codegen structural
                    # checks + the known-fail ratchet (see docs/testing.md)
    make strict     # warnings-as-errors check (opt-in, writes nothing)
    make ubsan      # -fsanitize=undefined, compiler AND compilee axes (opt-in)
    make asan       # AddressSanitizer + LeakSanitizer, both axes (opt-in)
    make lint       # static analysis survey (opt-in; gcc -fanalyzer today)
    make test-axes  # opt-in: every optimization-axis deny/force flag + the
                    # engine axis, answer-identical to default over the
                    # whole corpus; the form census's floors/synthetic
                    # witnesses (see docs/testing.md "Answer-identity sweep")
    build/pcrec -p rx --emit-main -o out.c --pattern 'a(b|c)+d'   # try it

Plain GNU make on purpose (docs/dev/decisions.md D2). gcc is the target compiler;
generated code uses computed goto and other GNU C extensions.

`.github/workflows/ci.yml` ([REL-1.6]) runs `make`/`make strict`/`make test`
(the per-PR/per-push tier only, never the full gate) on every PR and push to
`main`; see docs/testing.md "CI" for what it does and does not cover.

`-Werror` is deliberately NOT the default (R5-Q1, answered 2026-08-10): a
stranger's `make` must not fail on a newer gcc's new opinion. `make strict` is
the opt-in gate, it writes nothing, and it is safe to run alongside `make test`.

`make ubsan`/`make asan`/`make lint` (SAN-1, docs/dev/plan_completed.md) are the same
opt-in shape: they build a SEPARATE output tree (`build-ubsan/`,
`build-asan/`, gitignored) so `build/` and a plain `make`/`make test` are
never touched, and they instrument BOTH axes — the compiler itself and every
generated matcher the suite compiles (the `GENCFLAGS`/`LINTGEN` hooks in
tests/harness and friends). `make test LINTGEN=1` is the complementary
opt-in flag that rides `make test`'s own generated-code compile pass with
`gcc -fanalyzer`, rather than requiring a separate lint-only run. Full
runtimes, tool survey, exclusions and sabotage validation: docs/testing.md,
"Sanitizer + lint battery".

## Situation index — when you are about to X, read Y FIRST

Pointers, not prose (Frank, 2026-08-25): the knowledge lives in the
file; this table is the trigger. Add a row when a lesson is re-learned;
never expand a row into a paragraph.

| about to… | do / read |
|---|---|
| remove a delivered lane worktree or branch | `scripts/wtprune` (dry run) then `--apply` — gated on merged/clean/quiet/no-cwd/no-lock/not-pinned; never raw `git worktree remove` or `rm -rf`; dirty/unmerged/nested targets by name via `--apply --force NAME..`; then its branch via `scripts/branchprune` (dry run, `--apply`; unmerged only `--archive NAME..`); scripts/CLAUDE.md |
| kill any process | `scripts/safekill PID` (kills group + tree, audit line). NEVER `pkill -f`/`pgrep -f` — its header says why (two collateral kills, 2026-08-19) |
| delete a file | never `rm` a path holding a variable, a glob or `$(...)` (each one stops the owner with a danger prompt); write to a fresh `mktemp -d` instead, or one literal absolute path alone in its command, after listing it (D216) |
| bound a command's run time | GNU timeout, resolved per box (Mac dev box: bare `timeout` IS GNU; ubuntubudu: `gnutimeout`, its bare `timeout` is uutils ~105 ms/call — docs/testing.md "The boxes" + "The `timeout` binary itself"). In test scripts: `tests/lib/timeout_bin.sh` → `"$TIMEOUT_BIN"` |
| run something that can hang OR runaway-allocate (compiler on a hostile pattern, generated matcher, a battery, a lane's long run) | `scripts/watchdog -s WALL -m MEM -c CPU -S label -- cmd` (`-m` takes a k/m/g suffix; a BARE number is BYTES; wall + tree-RSS + CPU kill, GNU exit codes, one log line). Per-call overhead → not inside per-case loops (the harness's ~23k calls use `$TIMEOUT_BIN`; `gen_run` already wraps the compile/run path). scripts/CLAUDE.md has the flags |
| poll a lane or background run for liveness | `scripts/watchrun TREE\|LOGDIR\|--log F` (one line on an actionable state, then exits) and `scripts/verdict LOG`; artifacts, never process greps — docs/dev/learnings.md §6 |
| start or queue anything heavy (make test, mech, san, a lane's -j build, a sweep over 50 compiles) | `scripts/boxlock status`, then `scripts/boxqueue add`/`batch` (jobs with `--dry-run`; the queue orders the box), `scripts/chainrun` (heavy stages take the box lock) or `scripts/boxlock run`; memory `pcrec-box-concurrency`; the pcrec-bench window handshake (memory `pcrec-bench-status`) |
| write or change C under `src/`, `cli/`, `lib/` | `docs/dev/guide/README.md` + `coding.md` FIRST — the house disciplines, the taught primitives in their CURRENT state, the emitted-text/anchor-column rules, the altitude rubric and the do-nots, from the 2026-09-17 code review |
| write or review a CHECK (a gate, a sweep, a sabotage row) | docs/dev/learnings.md §3 + memory `pcrec-check-design-lessons` — controls that share a source with what they control, populations nobody counts (K35), witnesses that stopped reaching their site ([MECH-REACH]) |
| propose a fix for a bug (to the owner, in a brief, or in a K entry's fix shape) | name the defect CLASS, the house rule or mechanism it breaks (the owning dir's CLAUDE.md), and a grep count of sibling sites; check the fix against the mechanism it relies on; bugs are not plan items: no close-out / 90% / one-pass sizing (D203) |
| match a PCRE2 diagnostic's wording | docs/dev/decisions.md D26 — it is probably the wrong tier |
| add a special case, a parallel mechanism, or a `recursion`-only clause for a general fact | memory `pcrec-general-mechanisms-not-special-cases`; D75 addendum is the worked example |
| build something ahead of a measured need | D77 / memory `pcrec-build-under-measurement`: wait, name the measurement that would trigger it |
| change emitted scaffolding (comments, declarations, layout) | it IS an `abi` bump + identity-gate re-pin in the same change — D76/D94. The site list is EVERY READER OF THE NUMBER, FOUND BY GREP (grep the tree for the current abi number's readers: the `.abi` stamp, test expectations, every spec sentence, the gate's (B) pin) — a hand-enumerated "four sites" list missed a fifth reader in match_api.md (D94, 2026-09-01); run `make test-codegen` before delivering; then RUN THE SUITES THAT COUNT (registry, codegen, rxtsource) — a reader that never cites the number still moves with it (D94 addendum, 2026-09-19) |
| change anything a caller can observe (an entry, a flag, a stamp, a limit, a diagnostic tier, a module's behaviour) | update `docs/spec/` in the SAME change — it is the contract (D80); a reviewer rejects a contract change without its spec hunk. `docs/guide/` is the human use-case tier; it points at the spec, never restates it |
| merge a lane branch | run `git merge` ALONE in its own command and read its result — a conflicted merge leaves MERGE_HEAD, and any later `git add -A && git commit` in the same chain commits the CONFLICT MARKERS as the merge (it happened: 40d9f79, fixed c52c9d9). Resolve, `make strict`, then commit |
| brief a lane | the Conventions below + `.claude/skills/pcrec-manager` §3 (scope mandate, worktree/cell, async validation, WIP commits, `gnutimeout` on every uncertain command) |
| look up a ruling, plan row, bug or script, choose work, or search tracker content (`scripts/INDEX.md` says which script a situation calls for) | `scripts/entry ID\|slug\|script-name` (one item; `-l 0/1/2` = the line / + working fields / whole row); `scripts/entry --work` (every not-started and blocked row at level 1); `scripts/entry -g WORD -in 2` (content search); format: docs/dev/doc_format.md ([DOC-INDEX], D192) |
| wake up, or rule anything that touches pcrec-bench | read `pcrec-bench/docs/dev/outbox_to_pcrec.md` (its durable messages to us; the sibling checkout's path per box is in the MANDATE); WRITE durable rulings/priorities/pins to `.../inbox_from_pcrec.md` there as a single-file `[inbox]` commit — the ONLY file we write in that repo (one writer each way; live coordination stays interprocess; D78). Use absolute paths / `git -C` — a `cd` in a compound command persists to its tail (the manager committed into the wrong repo once) |
| add or remove a line in `docs/dev/decisions.md` | run `python3 -I scripts/doc_census.py --emit` and commit `docs/dev/doc_index/decisions_owners.tsv` in the SAME commit (CI `test-doc-lint` went red twice: 93638daa2, e2b0a8d53) |
| end or pause a session | rewrite docs/dev/wake.md from scratch (skill §6) |
| complete a milestone or close a row | grep plan.md for rows naming it as a TRIGGER or gate (DD-2/M4-CALLOUTS/M4-SUBST/DD-6/DD-11 sat months behind shipped M4/M6/M6.6 — backlog_triage_2026-09-22.md) |
| read a gate/suite log | the verdict is make's `*** [test-X] Error` lines, never "sections ran" and never a grep for FAIL: (learnings §3, 2026-09-22). GNU make on Linux prints `*** [Makefile:646: test-X] Error 1` — grep `'\*\*\* \[(Makefile:[0-9]+: )?test-'` (-E), never `'\*\*\* \[test-'` alone (that form read a red Linux run as clean, 2026-10-06) |
| read PCRE2 source, or need a fact only its code has | ONLY via a `pcre2-reader` subagent (one named question; its prose note, checked by `scripts/check_pcre2_note.sh`, lands in `docs/dev/pcre2_notes/`); never open or copy the ref copy yourself; code leaning heavily on a note cites it + `[PCRE2src]` in a comment — D181, that dir's CLAUDE.md |
| change search/scan emission or a kit kernel | `memfn/CLAUDE.md` + D146/D147 (delegated sites are the kit's; both layers read; a kit byte move lands with its pins in the same commit; it is an abi event only when it changes interface or scaffolding bytes, D207) |

## Compatibility standard (D26)

PCRE2 is the SOURCE OF TRUTH for syntax and semantics, not a build to reproduce
byte for byte. Effort is tiered by distance from the core: what a pattern
MATCHES and whether a construct is REAL (and which module owns it) are exact;
the WORDING of a diagnostic for something pcrec does not implement is not.
"Requires module 'X'" discharges that obligation in full. Read D26 before
spending effort on matching a PCRE2 error message — it is probably the wrong
tier, and PCRE2 is a moving target with no specification.

## Where things are

- `APPROACH.md` — the approved architecture (two engines, modular components,
  optimization pass, encodings). Read this first.
- `docs/dev/plan.md` — milestone/step tracker. Step states are grep'able:
  `grep -n "STATE:started" docs/dev/plan.md` (format documented at top of file).
- `docs/dev/dev_journal.md` — append-only dated journal. **Append an entry after
  every significant work session** (accomplishments, issues, next steps); it is
  the restart/status-recovery record.
- `docs/dev/decisions.md` — ADR-lite decision log (D1..).
- `docs/spec/rxt_format.md` — .rxt test format and driver protocol (the
  contract). `docs/testing.md` — harness process record (runtimes, battery
  composition, sanitizer findings).
- `lib/pcrec.h` — the only public header. `src/` is internal (core/, parse/,
  ir/, opt/, gen/), `cli/` the command-line tool, `tests/` per-module .rxt corpora.
- `analyze/` — `pcrec-analyze` ([FINDINGS] B6, `docs/design/findings/
  design.md` §10.1's end-state row): a SEPARATE, zero-dependency binary
  (`build/pcrec-analyze`) that counts an exemplar file into an `analysis`
  bundle — links neither `libpcrec` nor anything under `src/`/`cli/`/`lib/`.
  See analyze/CLAUDE.md.
- `shared/` — dependency-free LEAF sources compiled separately into more
  than one binary (today the one SHA-256, for `pcrec-analyze` and the
  `include`/`lib` pins in libpcrec). See shared/CLAUDE.md.
- `memfn/` — pcrec-memory-functions, the in-tree search-code kit ([MEMFN];
  D146 delegation, D147 layers, Q36): pcrec describes a search site, the
  kit returns its C text. Own CLAUDE.md, journal, request ledger
  (`memfn/docs/requests.md` / `responses.md`), 0BSD. No code yet (first
  code at R4a). Design: `docs/design/memfn/integration.md`.
- `examples/` — buildable, TESTED examples of using pcrec (own section
  under `tests/examples/`, part of `make test`) — unlike `studies/`, never
  merely illustrative. `examples/makefile/` is [REL-1.10]/D118's own test
  case: `.rxt` sources compiled by a plain Makefile build step. See
  examples/CLAUDE.md.
- `studies/` — adopted exploratory work (reference material, own Makefiles,
  never built or tested by pcrec's make). See studies/CLAUDE.md.
- `tools/` — repo-owned developer/review tooling (analyzes the tree
  itself; never built or run by `make`). `tools/review/` carries the
  code-review metric artifacts (function census, clone candidates,
  literal census, include graph, churn hotspots) chartered by
  `docs/dev/reviews/code_review_criteria_draft.md`. See tools/CLAUDE.md.
- `third_party/` — VENDORED OUTSIDE DATA, and the shape it lives in
  ([M5.0] stage 3, Frank's ASK 2 ruling): one directory per source with the
  version in its name, a `PROVENANCE.md` naming **what derives from** it, and
  a `generate.py` beside the data. The general rule is *a data source
  compiles to generated tables* — `make gen-tables` iterates
  `third_party/*/generate.py` and names no source. Nothing here reaches a
  generated artifact. See its own README.md and CLAUDE.md.
- `REFERENCES.md` — the repository's reference list for cited external
  publications. Cite a paper by its key (`[Author##]`); add a new paper's
  entry there in the same change that first cites it.
- `measure_store/` — the COMMITTED measurement sets ([MEASURE-SET] M0,
  `docs/spec/measures.md` §8): `<id>/<rev>/set.tsv` with its
  `PROVENANCE.md`, the class defaults `DEFAULTS` and their log, embedded
  into libpcrec by `make gen-measures`. See its own CLAUDE.md.
- `oracle_store/` — the COMMITTED reference-oracle answer store
  (`docs/design/oracle_interface.md`, lane `orstore`, 2026-09-10): one
  directory per `OracleId`, one self-checking TSV per question kind,
  `third_party/`'s own top-level/PROVENANCE shape applied to data derived
  by RUNNING a reference library rather than by vendoring a file. The
  implementation (adapters, the store format, the uprops instance that
  populates it) is `tests/oracle/`; see both directories' own CLAUDE.md.

## Conventions

- Every directory has a CLAUDE.md describing its purpose and files; update it
  when files are added/removed or change roles. CLAUDE.md is an ORIENTATION
  guide (12 KB limit, 20 KB for this root, `scripts/check_claudemd_size.sh`):
  history, lessons, rationale and session notes go in that directory's
  NOTES.md (created on first need, not auto-injected), which CLAUDE.md points to.
  Shape (D209): purpose (1-2 lines), ONE LINE PER FILE (what it is), a
  pointer to NOTES.md, and "editing here: read NOTES.md first" when
  directory-wide rules bind edits. A rule about ONE file goes in that file's
  header comment, a directory-wide rule in NOTES.md.
- Update the STATE tag in docs/dev/plan.md when starting/finishing a step; expand a
  milestone into substeps only when work on it begins.
- New regex features are drop-in modules: parser hook + lowering + tests in
  their own tests/<module>/ dir; unsupported constructs must fail with a clean
  "requires module 'X'" error, never miscompile.
- Test expectations must be oracle-verified (python3 `re` for the base tier;
  libpcre2 differential once M7 lands).
- **Subagents are used AS NEEDED — no per-occasion approval** (D5, affirmed by
  Frank 2026-08-11), and a lower model is the default choice wherever the work
  fits one. Tiering (Frank, 2026-08-14, for subscription-token
  preservation): sonnet wherever it fits, opus for the genuinely
  difficult lanes (engine code, hard design); the manager session's own
  model is not used for lanes. Fact-gathering (measure a binary, sweep an input space, read a
  document) delegates; architectural judgement stays in the main session. The
  D6 critic panels are subagent work by definition. Every brief restates the
  scope mandate above, and critics work read-only and never run `make`.
  **A subagent that WRITES works in a git worktree under `worktrees/`**
  (gitignored; inside the repo, so the scope mandate holds by construction —
  Frank, 2026-08-11 seventh session) and delivers a diff the main session
  reviews and merges; read-only critics keep working in the main tree.
  **A D27-blinded author additionally gets a CELL** (Frank, 2026-08-11
  eighth session): `scripts/mk_d27_cell.sh NAME` creates the worktree AND a
  parallel non-git, allowlist-filtered copy (`worktrees/NAME-cell/`) the
  author works in — no denied files to auto-inject, no .git to query; the
  main session diffs the cell back into the worktree for review-then-merge.
  Briefs keep the disclosure requirement for the residual spawn-time
  injections (session-root CLAUDE.md, memory index).
  **Subagents run long validation (make test, mech, batteries)
  ASYNCHRONOUSLY** (Frank, 2026-08-12): background task + poll the output
  artifact (log tail; mech's completion trailer) — never a blocking
  foreground call, which leaves the agent unreachable for its whole
  duration and is where every lane death to date has occurred.
- **Some tests are written from the GOAL, by an author denied `src/` and
  `tests/`** (D27). The panel reviews the implementation; a spec-first writer
  tests the promise. Measured on 2026-08-10: it found a tier-1 miscompile that
  four adversarial critics with source access, 1.24M generated patterns and the
  fuzzer had all missed, because tests derived from the code inherit the code
  author's alphabet.
