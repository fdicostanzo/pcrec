# CRITIC genform (opus): r142 predfold1202b
Read /var/tmp/pcrec-pcrec/scratch/crit-predfold1202b/COMMON.md FIRST (scope mandate, denylist, output format).
ONE question: what else in the documents does the general `?:` (record entry "optional-general: (a), refined":
absent parts may be any value their group could match, decided once at compile time) reach, and is each consequence
stated and right?
 (a) CONSEQUENCES: the `!` identities (`!(h ?: S)` = `(h: ~S)`, `!(h: S)` = `(h ?: ~S)`, now only where the group meets
     S / its complement), defaults (`(h = "0": ...)`, the explicit-default fallback, the default sentences that defined
     `?:` before), group questions (`some`/`every`/counts over a looped label with absent passes), capture requests, and
     the ABSENT-vs-EMPTY distinction for a label over an optional (`[a = rx.digit?]` vs `[a = rx.digit]?`). For each:
     quote the subject's sentence, build a witness, run it in WHOLE / SEARCHED / FIND-ALL with libpcre2 (labels via a
     per-pass marker), and say whether the documents state it. Include the DOMAIN drill: a complement set, a dead branch,
     a lookbehind-restricted group, two spellings of one pattern (e.g. `\d` vs `[0-9]`, an alternation vs a class) —
     must "decided once at compile time" give the same answer for both? And a NULLABLE loop / a label looped at two
     depths read from outside with an absent pass in SECOND place at min >= 2.
 (b) GENERAL FORM + UNLOCKS (the round's two standing questions: sibling of a family, general form + unlocks with
     triggers): is `?:`'s "range over the group's values" the same mechanism as some existing one (defaults,
     `pcrec.test.never`, the can-never-hold warning, set intersection), so one statement could replace several? Name
     each unlock with its trigger.
Not yours: word-for-word quotes (RULING) and re-running the fold's own printed lines (EXAMPLES; note a hit in one line).
Output file: /var/tmp/pcrec-pcrec/scratch/crit-predfold1202b/genform/findings.md (append; ids GENFORM-n).
