# COMMON brief: critic round r224 memfn-neonn2 (CODE mode)

Read this whole file first, then your own lens brief.

## Scope mandate (binding)
- Touch ONLY the pcrec repository (/Users/claude/pcrec) and pcrec-bench. You are READ-ONLY on both: no edits,
  no commits, no `git checkout`/`stash`/`fetch`, no worktree changes.
- Write ONLY under your own lens directory in the round dir:
  `/var/tmp/pcrec-claude/scratch/crit-memfn-neonn2/<lens>/` (never /tmp; export `PCREC_TMPDIR` to that dir for
  anything you run).
- NEVER run `make`, `make test`, a suite, a battery or the mech matrix. You run `build/pcrec` on single patterns,
  `gcc-16`/`clang -S`/`-c` on single files, the round kit below, greps, and (check lens only, see its brief) a
  single check script against a binary.
- Never `cd worktrees/... && ...` (a hook blocks it): use absolute paths, `git -C`, or a `( cd X && ... )` subshell.
  zsh is the shell: a variable holding `git -C path` does not word-split; use a function `g(){ git -C /Users/claude/pcrec "$@"; }`.
- Put GNU `timeout` (bare `timeout` on this Mac) on every uncertain command. Kill only via
  `/Users/claude/pcrec/scripts/safekill PID`, never pkill.
- Pass patterns in SINGLE quotes or via a file, and check the `Pattern:` line (line 1) of every emitted file you
  cite before making an identity or route claim.

## The box
The Mac (aarch64, Apple M1 Max). `gcc-16` is GNU gcc (the house compiler); plain `gcc`/`clang` is Apple clang.
The Linux dev box is NOT reachable: a question only Linux/x86 execution can answer is a PLAN item naming the
command, not a finding you guess at. (x86 TEXT can be emitted and diffed here; x86 code cannot run here.)

## Subject (frozen)
- SUBJECT = `61e7aeafabd5a6802dadeb439d7668dcb9e92ec7` (branch `lane/memfn-neonv`, the kit's branch).
- BASE    = `acc98ced119ed57c124e652b67911c7ac08a492b` (the kit branch just before unit N2; NOT the merge-base
  with main). Review the diff `git -C /Users/claude/pcrec diff acc98ced1 61e7aeafa -- . <EXCLUDES>`.
  Commits in range: 7d6c6240e (N2 itself: "the q16 level row, span-vector@q16, deny span-vector-q16; abi 115 ->
  116"), 519c13cc5 (a merge of acc98ced1 into the lane; main-side content is acc98ced1's and out of scope),
  420569f04 + dcc289ca4 (identity gate (B) self-pin and its comment), a4292a9ae (cloud axes shard table
  regenerated), cf212cb8f (the follow-up fix: rows check F per-level CPU classes), 61e7aeafa (merge into the kit
  branch). Read `git log` SUBJECT LINES only (`--format=%h %s`), never commit bodies.
- What it is: unit N2 of the design of record `docs/design/memfn/neon_v.md` rev 2.2 (owner BUILD GO "NEON V: go",
  decisions.md D147 addendum 8.2): the NEON (arm64) level `q16` for the vector span form V, at
  `-fmemfn-simd=armv8-a`, with its own deny `--memfn=no-span-vector-q16`, plus the follow-up fix. Read the design
  as `git -C /Users/claude/pcrec show 61e7aeafa:docs/design/memfn/neon_v.md`: §11's **N2 row** is the unit's
  promise; it names §3 (the NEON form), §4 (where it lives; §4.2 the V level table, §4.7 vany SKIP, §4.8),
  §5 (the deny row), §6.1/§6.3 (card, rule), §7 (the abi package), §8.4 (the checks N2 turns red and each fix
  shape), §3.8 (P1's check half). The design's header still says "STATUS: PROPOSED, rev 2.2"; the build go on
  rev 2.2 is recorded in D147 add. 8.2.
- STAGED: N2 is one of N0..N4. The design PUTS ELSEWHERE, by name, so these are NOT findings against N2:
  G2-V at arm64 and G2-N (the D27 blinded author), the NEON sabotage rows (S4500-S4519 reserved), the needs-`""`
  mech row and P1's REACH row: all **N3**. cards.py's Darwin box path, the C6-N record fields, the failing-depth
  histogram, §6.3's clauses' drills and the P-core reference: **N4**. Timing: after N4. P1 (one line in
  src/gen/memfn_targets.c) is main's and landed before N2. An item the N2 row LISTS that is missing IS a finding.
- The house's abi ritual: "the manager re-pins to the landing merge" — the identity gate's (B) pin is a
  SELF-PIN to 519c13cc5 at this stage and is moved by the manager at landing (do not report the pin value
  itself as stale; do report a reader of the abi number that did not move).
- The rulings: read decisions.md and plan.md ONLY via `git -C /Users/claude/pcrec show 61e7aeafa:docs/dev/decisions.md`
  (identical to origin/main 69f1fdddc's at the freeze). The local branch `main` in this checkout is STALE
  (2026-11-24): never read rulings from `main`. Rulings in force for this unit: D144 item 4 (every optimization
  its own deny), D146/D147 (a kit byte move is a pcrec abi event; both layers), D147 add. 8.1 (Mac readings
  verdict-grade for NEON V's own cells, E-core refused) and 8.2 (Q-3; build go), D155 item 7, D174 (names and
  spec text describe what the caller sees), D76/D94 (abi bump = every reader of the number moves, found by
  grep), D80 (contract change = spec hunk in the same change), D207, D204 add. 1, R-48 in memfn/docs/requests.md.
- Main's two CONDITIONS on the names (stated by the launcher; the coordinator found no record of them in
  decisions.md, plan.md, requests.md or the design, so treat them as the launcher's words): "(a) the existing
  `span-vector` deny still denies every level including q16, and (b) a test cell shows it."

## Trees and the run kit
- Review tree (SUBJECT, built with gcc-16): `/Users/claude/pcrec/worktrees/crit-memfn-neonn2/` (`build/pcrec`,
  `build/pcrec-harness`, `build/libpcrec.a`). BASE tree (git archive, built clean):
  `/var/tmp/pcrec-claude/scratch/crit-memfn-neonn2/base/` (`build/pcrec`). Read source from either; never edit.
- Kit: `/var/tmp/pcrec-claude/scratch/crit-memfn-neonn2/kit/` (K below).
  - `K/tree.sh base|subject|plant:<ID>` prints that tree's pcrec binary.
  - `K/emit.sh TREE OUTDIR 'PATTERN' [pcrec flags]` writes OUTDIR/rx.c (+rx.h), basename fixed, so BASE and
    SUBJECT outputs live in two dirs under the SAME basename. Prints `pcrec rc=N`.
  - `K/abidiff.sh DIR_A DIR_B` diffs rx.c/rx.h with the abi number normalized ONLY on lines that name the abi
    (provenance comment, `PCREC_RX_ABI_H`, `.abi =`); prints SAME or DIFFER. A data value equal to 115 is NOT
    normalized: a DIFFER whose only hunk is a 115/116 DATA value is the abi bump leaking into data, report it.
  - `K/run.sh TREE WORKDIR 'PATTERN' SUBJECTS.hex [pcrec flags]`: emit, compile with `$CC` (default gcc-16;
    `CFLAGS` default `-O2`), run rx_search on every HEX-encoded subject line, diff against libpcre2
    (`K/oracle.py`, homebrew libpcre2-8). Prints ORACLE-SAME / ORACLE-DIFFER (+diff) / COMPILE-REFUSED /
    CC-FAILED. Use `CC=clang` for Apple clang.
  - `K/selftest/s.hex` is a 53-line example subject file (hex of the ASCII subjects).
- Flags that matter: `-fmemfn-simd=armv8-a` (the arm64 target; q16 renders here), `-fmemfn-simd=x86-64-v3`,
  `-fmemfn-simd=x86-64`, `-fmemfn-simd=generic`, default = `-fno-memfn-simd`; `--memfn=no-span-vector-q16` (the
  new deny), `--memfn=no-span-vector` (the old deny), `--features all`. Witness: `'[0-9a-f]{32}'` with
  `-fmemfn-simd=armv8-a` renders `span-vector@q16` (`RX_MEMFN_FORMS`). The V seed corpus is
  `tests/memfn/span_seed.rxt` (patterns listed by `build/pcrec --list-source FILE`).
- Kit check (run by the coordinator): BASE vs SUBJECT at default flags = SAME; at armv8-a = DIFFER; SUBJECT
  armv8-a + `--memfn=no-span-vector-q16` vs BASE armv8-a = SAME.
- COMPILE BUDGET: the round's total is 1,500 pcrec compiles (a BASE/SUBJECT pair counts 2). Per lens caps are
  inside it and stated in each brief; state your matrix's PRODUCT before you run it.

## Guide and rules to review against
`docs/dev/guide/` (README.md, coding.md, architecture.md, style.md, critics.md), the owning directories'
CLAUDE.md (memfn/CLAUDE.md, memfn/src/CLAUDE.md, memfn/tests/CLAUDE.md, tests/memfn/CLAUDE.md), the specs
`docs/spec/registry.md` §6, `docs/spec/tuning.md` §2.43, `docs/spec/limits.md` §8.3, `docs/spec/match_api.md`
§6.3.10 and §10.7. Read files at SUBJECT (`git show 61e7aeafa:path` or the review tree).

## DENYLIST (never open, grep or diff these; exclude them from EVERY git diff/grep)
- `docs/dev/lanes/neonn2_report.md`, `docs/dev/lanes/neonn2fix_report.md`, `docs/dev/lanes/neonn2*_rulings.md`,
  `docs/dev/lanes/neonn2*_deliver.txt`, any `docs/dev/lanes/neonn2*`
- `memfn/docs/journal.md`, `memfn/docs/responses.md`, `memfn/docs/wake.md`
- `docs/dev/reviews/*neonn2*` (earlier reviews of this subject, if any)
- `/var/tmp/pcrec-claude/scratch/neonn2/`, `/var/tmp/pcrec-claude/scratch/neonn2fix/`
- the worktrees `worktrees/neonn2`, `worktrees/neonn2fix`, `worktrees/memfn-r51`, and every other worktree
  except `worktrees/crit-memfn-neonn2`
- `git log` bodies (subject lines only), job logs, the box queue, `docs/dev/lanes/*` reports of OTHER lanes are
  allowed only for N0/N1 context and never for this subject
- the round's `.coord/` directory and other lenses' directories
- git pathspec excludes, paste into every git diff/grep:
  `':!docs/dev/lanes/neonn2*' ':!memfn/docs/journal.md' ':!memfn/docs/responses.md' ':!memfn/docs/wake.md' ':!docs/dev/reviews/*neonn2*'`
- plain grep -r excludes: `--exclude=journal.md --exclude=responses.md --exclude=wake.md --exclude='neonn2*' --exclude-dir=.coord`

## Output format
- Your findings file ALREADY EXISTS (the coordinator pre-created it with headings):
  `/var/tmp/pcrec-claude/scratch/crit-memfn-neonn2/<lens>/findings.md`. APPEND to it (Edit, or `cat >>`); never
  overwrite it with Write (the harness refuses a subagent's whole-file Write). Append each finding THE MOMENT you
  have it, one append per finding.
- Each finding: id `<LENS>-n`; CONFIRMED (with a repro: input, command, observed vs expected) or SUSPECTED (what
  would confirm it); severity (answer / speed / size / maintenance / doc / design); effort; blast radius;
  file:line or §. A finding against a ruled D-row cites it and argues, or drops.
- End with `## PROBED-AND-HELD` (what you probed that held, with case counts) and state the MINIMUM/MAXIMUM witness
  size your pool reached. Last line: `CRITIC COMPLETE`.
- Then run `/Users/claude/pcrec/scripts/lanecheck --dir /var/tmp/pcrec-claude/scratch/crit-memfn-neonn2 --deliver
  /var/tmp/pcrec-claude/scratch/crit-memfn-neonn2/<lens>/deliver.txt <lens>` until it prints DONE (rc=0).
- Final reply at most 150 words. A failed final reply is EXPECTED for a nested agent and needs no escalation:
  the CRITIC COMPLETE line in your file is the delivery. If a write to your findings file is REFUSED, put the findings in your final
  reply, marked relayed.
- Time: aim to finish in 45 minutes; append as you go.
