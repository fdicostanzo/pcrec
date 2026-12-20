# CRITIC house (sonnet): memfn-lc0 — read <round>/COMMON.md FIRST.

ONE QUESTION: Does the subject's C follow the house rules (docs/dev/guide/coding.md + style.md + README.md, memfn/
CLAUDE.md + memfn/NOTES.md, memfn/src/CLAUDE.md), and do its comments say exactly what its code does?

Read the memfn/src part of the diff. For each new or changed function and declaration: duplication (name the shared
abstraction), altitude, tables used as if-chains, side effects in predicates, error paths (out-of-memory, a misdirected
call: e.g. what `kit_pres_member_term` does on nterm 0, what `kit_pres_ctx` does on a context longer than
MF_MAX_BACK — silent fallback or kit_fail? which do the house rules want?), names describing behaviour (D174), and
EVERY comment the subject adds or edits (kit.h, presence.c, ofsskip.c, precheck.c, generic.c, memfn/src/CLAUDE.md):
is each sentence true of the code at SUBJECT? Quote the sentence and the contradicting line.
Also carry the two STANDING QUESTIONS: (1) SIBLING OF A FAMILY — `set_index`/`set_at` beside `wf_at`, generic.c `at`,
window_find.c/vrun.c one-offs and the membership choosers (`wf_member`, generic.c `member_test`); `kit_back_bound`
beside every other "cand >= ..." bound writer in memfn/src (grep): is each new helper the family's one writer the
design says, or a further member? (2) GENERAL FORM + UNLOCKS: what general form does LC-0's shape suggest, what would
it unlock, and what event triggers it (name it; D77: nothing built ahead of a measured need)?
Out of scope (other lenses): byte identity, sabotage rows, the reader census.

Your lens dir: <round>/house/ (findings.md pre-created; deliver.txt). Budget 150 compiles.
Append each finding the moment you have it. End with CRITIC COMPLETE + lanecheck (COMMON).
