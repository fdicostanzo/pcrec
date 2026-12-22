# r295: the nested-loop closure check (K204), code round

STATUS: RULED by main, 2026-12-22. SUBJECT: lane/loopctx 812263eb5 (code fe1efc762). BASE: lane/subsetwide.
One opus critic, four questions in one brief (is the claim behind the change true for every NFA builder; identity;
what is still superlinear; can the checks fail): the change is one function. Findings in full: 2026-12-22-r295-loopctx-code/findings.md.

## Verdict

No wrong answer and no moved byte: 13,000 random patterns and 758 looped-group corpus patterns in two modes. The new
check also ends every closure by itself; under plant S3815 BASE timed out on 92 of 250 patterns, SUBJECT on none.

## Rulings (main, 2026-12-22)

| id | what | ruling |
|---|---|---|
| L1 | the proof beside `lctx_top` omits `pcrec_nfa_mark_distances`, which renumbers every state | FIX-NOW: the true reason there, and one line at `em_tails`' repeat arm (a tail admitted inside a repeat breaks the order) |
| L2 | with a broken premise a lazy loop could reach ACCEPT before the check runs | FIX-NOW: read the top once at the arrival and assert there; no byte may move. BASE refused such a machine, so the change may not be weaker |
| L3 | still superlinear: the walk of (state, context) steps, x11 to x14 per doubling | K204 stays OPEN for this residue, its text says what was fixed; K200's class (work no limit sees) |
| L4 | `gk_link` in src/opt/possessify.c grows the same way, on main too | filed as K206; main reproduced it (0.20 / 2.52 / 38.3 G at n = 30 / 60 / 120) |
| L5 | K61's text and src/ir/CLAUDE.md name the old function and "both" checks | FIX-NOW |

Lands after a small fix lane (loopctx2); main reads that diff, no further round.

## Lesson

A proof that rests on the ORDER in which states are numbered lists every pass that renumbers them.
