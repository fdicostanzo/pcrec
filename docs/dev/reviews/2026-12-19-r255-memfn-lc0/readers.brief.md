# CRITIC readers (sonnet): memfn-lc0 — read <round>/COMMON.md FIRST.

ONE QUESTION: Does the subject route EVERY reader the design names through the new accessors and helpers, and edit
ONLY the sites the S24 addendum authorizes?

Method, in this order:
1. BEFORE reading the subject's diff or the design's lists, re-derive by `git grep` at SUBJECT (a4485c62e, memfn/src
   only, with COMMON's excludes) every reader of: (i) a presence MEMBER entry's own term (`pspans[...].term[...]`, a
   `const mf_pred *` that is a presence span reading `->term[0]`); (ii) the RUN span's positions
   (`pspans[...].alts[0].spans[0]`, `kit_pres_run_span`); (iii) the HEAD question (a loop over `pres[i].verify` and
   `order == 0`); (iv) a context (an entry's terms before its own, a run span's negative start); (v) the candidate
   index spelling (`cand + %d`, `subject[cand`, `wf_at`, generic.c `at`). Do the same at BASE (b35bbf85c). COMMIT both
   lists to your file under a heading "Census" before step 2.
2. Map them against the design's sentences (landctx_design.md "The readers raised": "The 10 reads go through it",
   "It is the ONE reader of a context", "pres_layout_check reads kit_pres_head and nothing else for its head", "Every
   reader of the run's positions reads them here" (kit.h comment), "every reader in (3) through them" (Units LC-0 row;
   find "(3)" in "Answers to R-55's Asked items")). Every reader left direct, every accessor with a reader the design
   does not give it, and every count that differs from a stated count is a finding.
3. Diff the subject's touched FUNCTIONS (not files) against the S24 addendum's LC-0 row (flipcand_arch.md, "Addendum
   2026-12-19"): every function edited or added that the row does not name, and every named site left unedited, is a
   finding unless the design text names it (cite where).
Sub-part (ruling check): for each ruling the subject relies on (requests.md "RULINGS ON R-55's design"; D191 addendum
2; D77; D146/D147/D207 as memfn/CLAUDE.md states them; Q-7's register row; Q-10's addendum) — does the code agree?

Your lens dir: <round>/readers/ (findings.md pre-created; deliver.txt). Budget 150 compiles (you should need few).
Append each finding the moment you have it. End with CRITIC COMPLETE + lanecheck (COMMON).
