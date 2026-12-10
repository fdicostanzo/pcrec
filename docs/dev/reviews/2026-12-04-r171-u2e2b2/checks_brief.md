# CRITIC checks (opus): u2e2b2 — DOES EACH NEW CHECK FAIL WHEN ITS SITE BREAKS?

Read $R/COMMON.md first (R=/var/tmp/pcrec-pcrec/scratch/crit-u2e2b2). Your dir: $R/checks. Budget: 500 runs.
You OWN the round's plants (plant:S4030, plant:S4031, plant:S4032) and any plant you build yourself (a COPY of the
SUBJECT archive under your dir, one edited src/ file compiled and swapped into a copy of libpcrec.a with `ar`, then
`gcc ... cli/main.c -DPCREC_HARNESS` for a harness: copy the gcc lines from the Makefile, never run make).

THE ONE QUESTION: For each new or changed check — S4030/S4031/S4032 + the mech arm `prodemit`,
tests/lookaround/run_product_emit.sh (its FILES/REACH rows and its `_match` cells), product_prime.rxt (its expectations
and the "python-verifiable" / libpcre2-generated claims), p2gen.py's `mg` counting, the start-readers census
(tests/core/start_readers.tsv + start_readers_check.py's new `prime` FIELD), the rxtsource pins and the startset
manifest edit — what input makes it fail, does its witness REACH its site, and which plausible defect of (a) does
NO check catch?

(a) Rows and runner. Coordinator's results (re-run any you doubt): REACH on the unplanted SUBJECT prints each row's
SAB_REACH_EXPECT lines; run_product_emit.sh on SUBJECT 3 passed/0 failed; on plant:S4030 16 failed, plant:S4031 6
failed, plant:S4032 4 failed. Your job is what they do NOT cover. Plant the plausible defects of (a) no row names,
and run each through run_product_emit.sh (from the plant tree's root, PCREC=its harness) AND kit/pc.sh: the REVERSE
window short or long by one (S4031 is forward only), the reverse window's walk direction reversed, `before == -1`'s
arm wrong (forward low end not 0, reverse high end not `subject_length`), the row stride (`row * ncls`) using the
priming class count instead of the machine's, the context byte read at the wrong position, `prime_at` NULL on the
reverse direction, `seed_table_primed` writing `dead_cell` for a live state, `prime_pool_emit` skipping the emit
(the `pcrec_tbl_emit` call), the `_match` (`Job.adfa`) column dropped or the `nedfa` role dropped from
`dfa_prime_of`'s map (S4032 drops only `rdfa`). A plant no check catches is a finding (name the check that should).
Does the `primed_seed_state` REACH grep (a substring) distinguish the forward, anchored and reverse columns: would a
file whose `_match` column vanished still pass REACH? Is the reverse block REALLY answer-neutral as the .rxt header
says (plant the reverse column wrong and see), and if so what witness would make it red?
(b) The census and the expectations. Plant (git-initialised copy, static-checker rule in COMMON §1) a NEW reader of
`nfa->prime` / `d->nprime` in an emitter function not in start_readers.tsv, an invented tsv row, and a deleted tsv
row; each must go red. Does the FIELD regex `(?:->|\.)\s*(...|prime)\b` also match unrelated members named `prime`
(false rows) or miss a reader through a local alias? Re-derive 15+ of product_prime.rxt's `m`/`ms`/`mg` lines and the
10 `_match` cells with kit/oracle2 (A / g); is every `mg` count the find-all count libpcre2 gives (p2gen's
`mg_count` restarts at each match's end with no NOTEMPTY retry: does any block have an empty match where that
differs?). Is the file's "every one python-verifiable" (rxtsource pin comment) true of a file with `mg` lines and
lookbehinds?
Output: $R/checks/findings.md (exists; append). Deliver file $R/checks/deliver.txt.
