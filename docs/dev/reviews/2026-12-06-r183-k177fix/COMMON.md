# COMMON brief — critic round r183 `k177` (CODE mode), read this first

## Scope mandate (binding)
You may touch ONLY: the pcrec repo /home/pcrec/projects/pcrec (READ-ONLY for you) and the temp root
/var/tmp/pcrec-pcrec, where you write ONLY under your own lens dir `/var/tmp/pcrec-pcrec/scratch/crit-k177/<lens>/`
(plus appending to your pre-created findings file). Nothing else on this machine: no home/system config, no other
repo, no /tmp. You are READ-ONLY on both repos: never edit, commit, `make`, run suites, take `scripts/boxlock`, or
queue jobs. Never `pkill`/`pgrep -f`. Any pcrec compile of a generated or growth family goes through the kit
(it wraps `scripts/watchdog -s 120 -m 4g`); never detach (`&`, setsid, nohup). Run everything `nice -n 19`.
Budget: at most 600 pcrec compiles in total for your lens (a kit/cmp pair = 2, kit/ans = 1 + a gcc).

## Subject
Branch `lane/k177fix` frozen at SUBJECT = e9e9ec5ee3aab5c2feb666d770e7b21e8bc488e6; BASE (lane parent) =
390c57f49ab63946ace5c83994c724564a9cbf04. Review tree (built, DO NOT build in it):
/home/pcrec/projects/pcrec/worktrees/crit-k177 (build/pcrec, build/pcrec-harness).
Read code there, or `git -C /home/pcrec/projects/pcrec show e9e9ec5ee:PATH`. The change:
`git -C /home/pcrec/projects/pcrec diff 390c57f49 e9e9ec5ee -- src docs/spec docs/design tests docs/dev/known_issues.md`
(NEVER include docs/dev/lanes or docs/dev/history in a diff or grep: add `':!docs/dev/lanes' ':!docs/dev/history'`.)

What it does (from the subject's own text; verify, do not trust): known issue K177 (docs/dev/known_issues.md, the K177
entry) — under `--engine=auto` a DFA artifact over the emitted-size caps was REFUSED instead of falling back. The fix is
ONE new row `decline-dfa-size` in `fit_rungs[]` (src/core/compile.c ~1476-1490; predicate `fit_decline_dfa_applies`
~1328, built on `fit_sel1_eligible` ~1312), act `FIT_DECLINE_DFA`, sets `dfa_disabled`, carries the refused size into
ENGINE_WHY (`FIT_CARRY_SIZEWHY`, ~2787), stamps ENGINE_SEL `size-cap-retry`, degrading (so `--size-cap=refuse` denies
it), `COMPILE_MAX_ATTEMPTS` +1 (~719), new `fit_seq_legal` pairs (~1956), `Ctx.dfa_size_declined` (internal.h ~4825),
and `esel_of`'s premise check changed (src/opt/select_engine.c ~1545). Spec hunks: docs/spec/limits.md §3.3.4¶3,
§8.4 (table row 4b, ¶2, ¶3), §8.5 (¶3b, ¶5, ¶6); docs/spec/match_api.md §6.3.3 (¶2 and the ENGINE_SEL table);
docs/spec/tuning.md §2.11¶3. Tests: tests/size/size_decline_dfa.rxt, tests/codegen/run_fallback_table.sh (seq-decl*,
att-scdecl, note-decl), tests/resource/run_resource_tests.sh size_moved row 1, sabotage rows
tests/mech/sabotages/S4390_decline_dfa_size_row_deleted.sh (new) and S238_size_drop_unstamped.sh (re-aimed 6->7).

Owner rulings in force (quoted verbatim; the CONTRACT lens alone checks quotes against the record):
- size-decline (2026-12-06), record docs/dev/plan.md row `[SIZE-ISLANDS]` "filed:" line (find it with
  `git -C /home/pcrec/projects/pcrec show 0df3a79eb:docs/dev/plan.md | grep -n '^- \[SIZE-ISLANDS\]'` and the line after
  it only): "as an interim solution I agree. However, this should also be pursued as a partial vm/dfa hybrid. A vm with
  dfa islands. Then we convert strategic chunks of the dfa graph into vm until we pass threshold."
- setjmp-memory (2026-12-03), record docs/dev/decisions.md D-row addendum (r163) and docs/testing.md "The setjmp-memory
  gate": "If you're putting another setjmp path be sure the memory management is solid."
- D26 (PCRE2 is the source of truth for answers), D80 (spec in the same change), D158 ("Optimizations never reduce any
  pattern's ability to complete"), D203 (bugs: name the class, sibling count). Read rulings via
  `git show 0df3a79eb:docs/dev/decisions.md` (the freeze), never the live tree.
Guide: docs/dev/guide/README.md, coding.md, architecture.md (at SUBJECT).

Caps are RAISE-ONLY (`--max-emit-bytes=N`, `--max-emit-code-bytes=N`; shipped 1,000,000 total bytes). The witness
`[ab]*a[ab]{N}c?d?e?f?` (N=13 is the subject's) sits near the cap; vary N, the suffix, raise a cap, add `-i`, `-e utf8`,
captures/`--no-captures`, etc., to walk the boundary. The `product` lever is test-only: `HARNESS=1 kit/... --harness=product
--features lookaround` with a lookaround in the pattern (e.g. `(?<=a)...`).

## Run kit (shared, read its headers): /var/tmp/pcrec-pcrec/scratch/crit-k177/kit/
- `kit/pc TREE ARGS...` run pcrec of TREE under watchdog. TREE = base | subject | asan (ASan+LSan, -DPCREC_ARENA_POISON
  build of SUBJECT's pcrec; exit 99 = sanitizer report) | plant:S4390 | plant:S238 (SUBJECT with that sabotage row's
  edit applied, built). `HARNESS=1` selects the tree's pcrec-harness (not for asan).
- `kit/stamps TREE 'PAT' [flags]` rc, stderr notes, engine/prefilter/DFA stamps (writes $OUT, default ./out — run it
  from inside YOUR lens dir, e.g. `(cd /var/tmp/pcrec-pcrec/scratch/crit-k177/<lens> && ../kit/stamps ...)`).
- `kit/cmp 'PAT' [flags]` BASE vs SUBJECT, same basename, SAME / DIFF / RC base=.. subject=..
- `kit/ans TREE 'PAT' SUBJECTFILE [flags]` compiled matcher vs libpcre2 10.46 (first-match span), one subject per line.
- `kit/oracle 'PAT' [-u] SUBJECT...` libpcre2 directly.
Pass patterns in SINGLE quotes or via a file; check the `Pattern:` header of any emitted file you cite.
The hook blocks `cd X && ...` in a plain command: use a `( cd X && ... )` subshell or absolute paths.

## Denylist (do not open, grep or diff)
docs/dev/lanes/ (the lane's report and deliver files above all), docs/dev/history/, docs/dev/reviews/ files on this
subject, `git log` bodies beyond subject lines, job logs, other worktrees under worktrees/ (except crit-k177),
the box queue (scripts/boxqueue, queue dirs), and `/var/tmp/pcrec-pcrec/scratch/crit-k177/.coord/`. For plain grep use
`--exclude-dir=lanes --exclude-dir=history --exclude-dir=.coord`. Your deliver file and findings file are INPUTS
pre-created for you: never overwrite or empty them.

## Output
Your findings file is PRE-CREATED (path in your prompt). APPEND to it (Edit or `cat >> file <<'EOF'`), NEVER Write the
whole file (the harness refuses it). Append each finding THE MOMENT you have it, one append per finding, under
`## Findings` (above `## PROBED-AND-HELD`; insert with Edit). Finding shape: id `<LENS>-n`; CONFIRMED (repro: input,
command, observed vs expected) or SUSPECTED (what would confirm); severity (answer / speed / size / maintenance / doc /
design); effort; blast radius; file:line or spec §. A finding against a ruled D-row cites it and argues, or drops.
Fill `## PROBED-AND-HELD` with what you probed that held, with case counts, and state the MINIMUM witness length / size
your probes reached. Last, under `## End`, write the line `CRITIC COMPLETE`. Then run
`/home/pcrec/projects/pcrec/scripts/lanecheck --dir /var/tmp/pcrec-pcrec/scratch/crit-k177 --deliver <your deliver file> <lens>`
until it prints `lanecheck: DONE rc=0` (rc=1 is a failure: fix your file). A failed final reply is EXPECTED for a nested
agent: the CRITIC COMPLETE line is the delivery. Final reply at most 150 words.
