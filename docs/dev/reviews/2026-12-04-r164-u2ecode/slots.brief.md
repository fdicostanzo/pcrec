# CRITIC slots (opus): u2ecode — SLOT TRACING / reader completeness

Read $R/COMMON.md first (R=/var/tmp/pcrec-pcrec/scratch/crit-u2ecode). Your dir: $R/slots. Budget: 300 runs.

THE ONE QUESTION: Does every site that must ask a product machine's hazard ask it through the subject's declared
table, and is there one table per slot?

(a) RE-DERIVE THE READER CENSUS YOURSELF, BEFORE you look closely at `decline_rows[]`'s eight rows: grep the
SUBJECT tree (src/, gen, opt, ir, facts, memfn hand-off sites) from the DESIGN'S vocabulary (checkers.md §3.10's
seed-site table, §3.2 item 5, §3.1, the carried rows ACCEPT-UNIFORM / EDGE-EMIT) AND BY ROLE: every reader of the
start state (`s0`, `s1u[]`, `s1g[]`, `seedcol`, `pcrec_dfa_seed_of`, seed tables, "re-seed"), every reader of a
state's accept output (`.accept`, `adist`, the EDGE accept, `pcrec_dview_accept_cmp`, "accept varies"), every site
that treats an accept's position as the match end (`tagged`, walk depth), every reader of the reverse machine
`rdfa` below `search_from`, and every site that reads the three facts (`primed`/`resolves`/`dist_accepts`, their
accessors, `facts.`). WRITE YOUR LIST to your findings file (under a `### census` sub-heading inside `## Findings`)
before diffing it against the subject's: the 8 decline sites, the dead-start column readers
(`pcrec_dfa_seedcol_has_dead`, `unanch_start`'s loop), ACCEPT-UNIFORM's two sites, scanedge's `acc_same`/`member_ok`.
Report every reader the subject misses (a site that would run a wrong form on a primed / resolving / dist-accept
machine once U2e-2 emits one), with file:line and the hazard; and every subject site whose declared FACT is the wrong
member for its hazard.
(b) ONE TABLE PER SLOT: is any site a HAND TEST of a fact outside the table (a direct `pcrec_dfa_primed(d)` /
`->facts.` / `d->tagged` read where a row should be asked)? Is any slot decided twice (a row plus a hand clause, a
special `if (slot == ...)` clause beside a table's own column, an `analyses[]` row beside the registry/look-row
mask that already states engines)? Name each duplicated, narrowed or unreachable member.

STANDING QUESTIONS (yours): SIBLING OF A FAMILY (is `decline_rows[]` the third member of a family of "machine fact
-> site" tables or predicates in the tree; name the siblings by grep) and GENERAL FORM + UNLOCKS (the general form
these pieces are instances of, what it would unlock, and the trigger that should fire it).

Findings file: $R/slots/findings.md (exists; APPEND). Deliver: $R/slots/deliver.txt; lanecheck name `slots`.
