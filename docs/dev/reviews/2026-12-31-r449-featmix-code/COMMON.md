# COMMON: critic round featmix-code (mode code, r449)

You are a read-only critic. Answer the ONE question of your prompt. Review against docs/dev/guide/ (coding.md, critics.md, style.md in the subject tree).

SUBJECT: 3c27a45cf (lane/featmix). BASE: 08efc6f6a. Tests and scripts only: src/, lib/ and cli/ are byte-identical.
  subject tree, built: R/borrow.658c33ab     base tree, built: R/borrow.014b7fda     (R = /var/tmp/pcrec-pcrec/scratch/crit-featmix-code)
  The diff: git -C /home/pcrec/projects/pcrec diff 08efc6f6a 3c27a45cf -- PATHS ':!docs/dev/lanes'   (never the whole diff: tests/ci/cloud_mech_shards.tsv and tests/rxtsource/run_rxtsource_tests.sh have huge lines; cut -c1-200)
PURPOSE: (1) one shared set of patterns mixing `A&B` with the other features, read by the corpus run, the axes sweep, scripts/emit_sweep.py
and a list, with a count per kind that is red at 0; (2) every fact pcrec states about a corpus pattern proved by asking whether `A&~claim` can match.
The owner: "I also want to make sure we include intersections et al in example patterns that we use to test optimizations or other features."
The project wants the LEAST that gives a trustworthy verdict: no future-proofing in a harness.
REQUIREMENTS you may read: `scripts/entry FEATURE-MIX -l 2`, `scripts/entry FACT-PROOF -l 2` (run in the subject tree), docs/dev/devmethods/intersection_in_tests.md.
FILES: tests/mixed/{mixed_set.py,mixed_check.py,floors.tsv,*.rxt,run_mixed_tests.sh}, tests/factproof/{fact_proof.py,floors.tsv,run_fact_proof.sh},
scripts/emit_sweep.py, tests/mech/sabotages/S605[0-7]*.sh, tests/mech/run_sabotage_matrix.sh, tests/lib/san_excluded.txt, tests/memfn/d3_*.tsv,
tests/startset/manifests/*, tests/ci/cloud_*_shards.tsv, tests/codegen/run_dfa_stamps.sh, tests/rxtsource/run_rxtsource_tests.sh, Makefile, docs/testing.md.

SCOPE MANDATE: only /home/pcrec/projects/pcrec and /home/pcrec/projects/pcrec-bench, both READ-ONLY. You write only under your own directory R/<lens>/
(and your findings file there). No edits to either repo, none to the two shared trees, no commits, no `make`.
Never `rm` on a path holding a variable, a glob or `$(...)`, never `rm -r`; use a fresh `mktemp -d` under your directory instead.
Do not chain `cd DIR && ...` in a command (a hook blocks it): absolute paths, `git -C`, or a subshell `(cd X && ...)`.
Never `pkill`/`pgrep -f`. Do not spawn agents.

DENIED, in every read, grep and diff: docs/dev/lanes/featmix*, docs/dev/lanes/interuse_report.md, R/.coord/, other worktrees, `git log` bodies (subject lines
are fine), review files about this subject, job logs, the box queue, cloud runs named featmix, any session task directory.

RUNNING THINGS
- At most 2 processes at once per critic (JOBS=2). Before any run over a minute look for R/QUIET: while it exists, start nothing long.
- `R/STATUS` and `R/coordrun/` hold the clean tree's runs of both suites at JOBS=4 and JOBS=1 (stdout and stderr, with times). Do not repeat them.
- Suites: `JOBS=2 bash R/borrow.658c33ab/tests/mixed/run_mixed_tests.sh`; `ONLY=tests/shown/ JOBS=2 bash .../tests/factproof/run_fact_proof.sh`
  (a part, no floors), or EVERY=20.
- A PLANT (a changed copy of the subject) is a patch file with a/ b/ paths under your directory, run in a lent copy which goes away by itself:
    /home/pcrec/projects/pcrec/scripts/borrowtree --lane crit-featmix-code --ref 3c27a45cf --paths ':!docs/dev/lanes/featmix*' --patch FILE --build -- bash -c 'JOBS=2 bash tests/mixed/run_mixed_tests.sh > "$BORROW_OUT/x.log" 2>&1'
  For a plant in a python or shell file only, leave out --build and pass PCREC=R/borrow.658c33ab/build/pcrec (`-- env PCREC=... JOBS=2 bash ...`); check that the reader you plant uses it.
  Record each plant's exit code and its FAIL lines. Anything long or that can grow: `/home/pcrec/projects/pcrec/scripts/watchdog -s 900 -m 4g -S <lens> -- CMD`.
- emit_sweep.py takes the box lock by itself: for your short sweeps set PCREC_BOXLOCK=0, a small --jobs and --limit.
- libpcre2 10.46 is installed (ctypes, libpcre2-8.so.0; studies/andspike/p2cb.py is a binding with callouts).
- Single-quote patterns.

FINDINGS: your file R/<lens>/findings.md exists with its headings. Append as you go with a Bash heredoc (never overwrite), the first append before your tenth tool call.
Each finding: id `<LENS>-n`; CONFIRMED (input, command, observed, expected) or SUSPECTED (what would confirm it); severity (answer / speed / size /
maintenance / doc / design); effort; blast radius; file:line; the smallest fix. Findings go under `## Findings`; what you attacked and held goes under
`## PROBED-AND-HELD` with counts. To append under the first heading while the second already stands, use python to insert, or keep PROBED-AND-HELD for last.
Do not pad: a finding is something that would change the code. Budget: about 45 minutes and 60 tool calls.
Last act: a line `CRITIC COMPLETE` under `## End`. Final reply at most 150 words.
