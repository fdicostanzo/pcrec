# CRITIC checks (sonnet): fixu1 — read COMMON.md first

Your file: /var/tmp/pcrec-pcrec/scratch/crit-fixu1/checks.md (pre-created; APPEND only). Scratch: .../crit-fixu1/checks/.
Deliver: .../crit-fixu1/checks.deliver (lanecheck NAME = checks). You OWN the plants (kit/PLANTS.txt); no other lens
runs them.

THE ONE QUESTION (check adequacy, learnings §3): for each of the subject's five "RF-2" rows in
tests/core/run_core_tests.sh, and for each of the three readers of the verdict (the `--emit-ir` refusal, the
`--engine=dfa` override's captures branch, `island_refuse`'s captures text) plus its writer, WHICH check in the tree
goes red when that code is wrong?
 (a) Run `kit/run.sh rows plant:<ID>` for every plant (7 plants x 5 rows = 35 compiles) and `rows base`, `rows subject`.
     For every plant the rows do NOT catch, search the rest of the tree for a witness that would (grep tests/ for the
     refusal text substrings, `tests/ucp/`, `tests/axes/run_axes.sh`'s `REFUSAL_PATTERN`/`REFUSAL_FLOOR`, `.rxt` files with
     `--engine=dfa` or `--emit-ir` rows, sabotage rows S3035 and S40 named by the design as RF-2's neighbours) and run
     that witness's single command by hand against the plant and against `subject` (a witness that prints the same on
     both does not catch it). Report each surviving plant with the code it leaves unguarded; say whether it is the
     manager-ruled unreachable divergence (COMMON "Rulings": no harness for that, D77) or a reachable behaviour.
 (b) Row quality: can each row fail for the reason its label gives (e.g. does the "dead group beside a node exclusion"
     row discriminate the verdict at all, or would BASE's spelling pass it too)? Does any sabotage row anchor the
     moved lines (`kit/anchor_map.tsv`)? The fixcap_design.md §9 U1 gate also names "`REFUSAL_PATTERN` re-read": read
     run_axes.sh's `--engine=dfa` entry and say whether the subject's text moves leave it correct.
