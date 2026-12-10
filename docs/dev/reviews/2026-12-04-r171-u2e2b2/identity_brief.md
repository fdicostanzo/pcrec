# CRITIC identity (opus): u2e2b2 — DEFAULT BYTE IDENTITY, THE SWEEP RULE CHANGE, AND COST

Read $R/COMMON.md first (R=/var/tmp/pcrec-pcrec/scratch/crit-u2e2b2). Your dir: $R/identity. Budget: 800 runs.
You run NO plants.

THE ONE QUESTION: Is every DEFAULT compile byte-identical BASE vs SUBJECT apart from the one declared `--list-axes`
delta, and does the subject's change to the identity gate itself (scripts/emit_sweep.py's `--dumps-declared-new`
KEY@ORDER renumbering) still catch every real mover?

(a) IDENTITY + EMITTED vs REPLACED. The coordinator's sweeps (COMMON §3) cover the corpus populations; do not repeat
them: READ their summaries when `$R/sweeps/DONE` exists (poll every 10 min, up to 2 h, while you work on the rest)
and classify every DIFF / ERR-A / ERR-B row of the DEFAULT sweeps (a default DIFF is a finding). Your own probes are
the paths the populations may miss: `seed_emit_seeded` now prints through `seed_init_line` (is every byte the same on
every seeded form: forward, reverse, anchored, landmark, lmverify, the `seed_cond`/`seed_byte` variants, premultiplied
vs indexed, `-e utf8`); the `seedhead` test changed from `f->seed->table` to `f->seed->emit_table`; `prime_pool_emit`
now calls `pcrec_tbl_emit` on EVERY byte-path artifact before either entry branch: what does that do to an artifact
whose pool is non-empty for another reason (the island tables `isl_pool`/`isl_helpers`, a compound artifact, anything
else that asks `pcrec_tbl_ref`)? does an island artifact still emit its tables in the same place, and can a later ask
now hit `pcrec_tbl_done`'s internal error? Find every `pcrec_tbl_ref`/`pcrec_tbl_emit` caller by grep and drive each
on both trees (kit/pair.sh: C, header, stderr, rc). Also `--list-axes` and every other dump: only the declared rows
may move.
For the LEVER arm (`$R/sweeps/look_lever_c`), report which lever artifacts moved and whether any lever compile that
succeeded on basepe now FAILS (ERR-B) on subjectpe.
(b) THE SWEEP RULE. Read emit_sweep.py's `dumps_declared_delta` at SUBJECT (the new block after the `gone` rule)
and the `gone` rule it mirrors. Import the function in python and feed it CRAFTED dumps: does the renumbering hide
a real mover? (a declared new row PLUS an undeclared reorder of the later rows; a later row's TEXT changed; a row of
ANOTHER key renumbered; two declared new rows of one key; a new row declared at an ORDER that is not where it was
inserted; an ORDER field that is not the second column). Each crafted dump that passes but should fail is a finding.
(c) COST. Compile time (`taskset -c 7 perf stat -e instructions:u -r 5`, BASE vs SUBJECT) on default heavy rows
(`a{1,4200}`, `(?<=ab)c\s*$`, `(?:[a-z]{2,8}\d){12}x\b`, a 2,000-word alternation) — within 1% expected since `primed`
never applies by default; and under the LEVERS (subjectpe vs basepe) on a priming-heavy NESTED-LOOP family: the k=3
family `(?<=[^a]{n})a|(?<=[^b]{n})b|(?<=[^c]{n})c|d` at n = 4, 8, 16, 32 (checkers.md "(a) PRIME" Cost: n=16 is
4,505 rows, about 104 KB) and `(?<=a{n})c`, `(?<=[ab]{n})c` at n, 2n, 4n: state the bound of `seed_table_primed`'s
loop and `prime_pool_names` from the code (file:line), MEASURE compile instructions and emitted bytes at n, 2n, 4n,
quote the ratio per doubling, and check every cell is charged to an existing cap (the design says rows x classes is
charged at the build, bytes to the emitted-size caps): drive one family past the cap on both trees (same rc and
message?). Every growth compile under watchdog.
Output: $R/identity/findings.md (exists; append). Deliver file $R/identity/deliver.txt.
