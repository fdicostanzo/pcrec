CRITIC house (sonnet): memfn-lc1a (r256)

Read /var/tmp/pcrec-claude/scratch/crit-memfn-lc1a/COMMON.md first (scope mandate, denylist, kit, output format).
Your lens dir: <round>/house/. Findings file: house/findings.md (pre-created; insert findings under `## Findings` with
Edit, above `## PROBED-AND-HELD`; never Write the whole file). Ids HOUSE-n. Budget 100 compiles.

THE ONE QUESTION (house rules). Does the subject's C and its documentation edits follow docs/dev/guide/coding.md and
style.md, memfn/CLAUDE.md and memfn/NOTES.md (and memfn/src/CLAUDE.md + NOTES.md): duplication (name the shared
abstraction, e.g. the presence-fact field list now spelled in three clear sites with three messages), altitude, tables
used as if-chains, side effects in predicates, integer types and shifts (`ctx_exact >> w` with w up to MF_MAX_BACK,
`-w->start`), comments that state the code's facts truly, error texts that name their field?
Sub-part (a), D94 for the kit's number: find by GREP every reader of `MF_SITE_ABI`'s number in the tree at SUBJECT
(the literal 30 / 31 near MF_SITE_ABI in memfn/, src/, tests/, docs/, scripts/, generated pins, test expectations):
did every reader move to 31, and does any text still state 30 as current?
Sub-part (b), the general form and unlocks: is the widened entry the general form of a context fact, or a special case
of something the kit already does generally (the window statement's `start >= -MF_MAX_BACK` spans, window_check.c
line ~67; `pred_kinds`' offset bound)? Name what it unlocks and the trigger of each (design "## General form and
unlocks" is the subject's own answer: check it against the code).
Read-only, no plants (the checks lens owns plants).
