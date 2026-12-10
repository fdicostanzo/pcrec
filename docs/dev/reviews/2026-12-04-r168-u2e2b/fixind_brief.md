# CRITIC fixind (opus): u2e2b (r168, design re-check) — FIX-INDUCED + CLOSURE

Read $R/COMMON.md first (R=/var/tmp/pcrec-pcrec/scratch/crit-u2e2b). Your dir: $R/fixind. LENS=fixind. Budget: 500 runs.

THE ONE QUESTION: For each r167 FIX-NOW id (U1, U2, U3, D1-D11, C1-C6; plus N1/N2 as text), is it CLOSED as the
Manager rulings rule it (r167-u2e2.md:180-187, which win over the draft's proposals), and did the fix INTRODUCE a new
fault: a second home, a new hand list, a goto or label, a default byte move, a sibling field left unstated, a witness
that cannot go red, a dropped exclusion when the revision restates rev 5?

(a) CLOSURE + REPROS. Build a per-id table (id | what was ruled | where rev 6 answers it, line | closed / partly /
open / new fault). Re-run each r167 ANSWER-LEVEL repro against the revision's prototypes where the design shows them:
U1 `(?<=a\d{5})c+` `a12345c` from 2..4 (u1p tree + u2kit, and the unfixed nodeclinep for contrast; also probe the
conjunct's general rule on other counted/alternating lookbehinds, e.g. `(?<=a\d{2,5})c+`, `(?<=[ab]\d{3})c*`,
`(?<!a\d{3})c+`, where twins might agree across a chain whose RESOLVE still differs); U2 the per-state tables in the
form's layout (premultiplied AND indexed forms, the dead sentinel, a > 255-state reverse machine e.g.
`(?<=ab{64})b*` if it builds); U3 `^(?:abcd\b|ab(?=cd))` on `abcde`/`abcd` and `^a(?=bc)` on `abc`: the splicer has
NO ENG_ATTEMPT splice, so hand-apply the ten `att_record` writes the text prescribes to a nodeclinep artifact of
those patterns (copy gen.c into your dir, edit, link with bref_batch.c or your own driver) and run against libpcre2.
(b) WITHDRAWALS AND RESTATEMENTS. Grep every term of the withdrawn rule (projection-first, R1, "node-keyed",
"content-keyed", "copies", "close with it", "first commit", cause (1)) over the WHOLE subject checkers.md (not only
the section) and list each unmarked reader still asserting the withdrawn premise; diff each rev-6 sentence that
restates a rev-5 decision (rev5_to_rev6.diff) for a dropped exclusion or conjunct. Also the two standing questions,
briefly: is any fix the third member of a family (name it), and what general form + unlock (with a trigger) does it
open? Verify any owner quote in the section word for word against decisions.md / the record it cites.

Findings file: $R/fixind/findings.md (exists; APPEND). Deliver: $R/fixind/deliver.txt; lanecheck name `fixind`.
