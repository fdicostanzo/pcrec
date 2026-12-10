# CRITIC checks (opus): u2ecode — CHECK ADEQUACY

Read $R/COMMON.md first (R=/var/tmp/pcrec-pcrec/scratch/crit-u2ecode). Your dir: $R/checks. Budget: 900 runs.
You are the ONLY lens that runs plants.

THE ONE QUESTION: Can each new or changed check of this subject go red on the defect it names, and does each fact
it guards have a check at all?

(a) THE ROWS: for each of S3884..S3898 and the re-anchored S126 (tests/mech/sabotages/, read each row's text): run
its plant (`plant:S<ID>`) through its declared witness (product_check via kit/pc.sh; the lever-row section of
run_core_tests.sh as a standalone COPY in your dir run against the plant's pcrec-harness; for S126 its own declared
witness) and classify LOUD (rc != 0 / a named red line) / SILENT-MOVE / SAME, deleting old outputs before each
compare. Check the row's SAB_REACH_POP names a population that actually reaches the planted line. Is each check's
EXPECTATION independent of the code it checks (does product_check's decline-row check compute the expected fact from
its own statement, or call `pcrec_dfa_site_declines` / read `decline_rows[]` — a control sharing its source)? A
"single source" claim (one decline table; ONE admission home `pcrec_look_product_body_ok`; ONE `product-unemitted`
row) needs a DELETION plant as well as the "row answers wrong" plant: build, in your dir, a copy of libpcrec.a with
one READER CALL deleted (e.g. the `pcrec_dfa_site_declines` call at one emit_dfa.c / known.c site, the `cand_select`
reseed clause, the ADMISSION-COPY assert in dfamemo.c, the `analyses[]` row) and say whether ANY check in the tree
(not only the subject's) can see it. A reader that no check can see because no emitter reads a product machine yet
is still a finding if the subject claims it is checked; say which claims are made where (code comments, checkers.md
As-built, CLAUDE.md lines).
(b) ACCEPT-UNIFORM and the UTF-8 gate: is ACCEPT-UNIFORM truly witness-less today (no default or product_check
machine where `accept` agrees across views while `adist`/EDGE differs)? If a witness exists anywhere
(product_check's machines included), is it checked? Does the CK_UTF8 block's population cover the gate's failure
mode (S3893 reverting to the COMPILE gate): what is the minimum witness for a gated-vs-ungated difference, and do
the four cases contain one?

Findings file: $R/checks/findings.md (exists; APPEND). Deliver: $R/checks/deliver.txt; lanecheck name `checks`.
