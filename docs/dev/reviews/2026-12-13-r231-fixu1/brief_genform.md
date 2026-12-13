# CRITIC genform (sonnet): fixu1 — read COMMON.md first

Your file: /var/tmp/pcrec-pcrec/scratch/crit-fixu1/genform.md (pre-created; APPEND only). Scratch: .../crit-fixu1/genform/.
Deliver: .../crit-fixu1/genform.deliver (lanecheck NAME = genform). You do NOT use the plants.

THE ONE QUESTION (general form, bug fix; D203): K188 is a diagnostic that named an ASSUMED cause instead of reading the
recorded one, and RF-2 replaces re-spelled copies of a row's question with the row's recorded answer. Is the subject's
fix a special case of something the tree already does generally (a house rule, a mechanism, a declared table such as
`analyses[]`/`EngineAnalysis` and its columns), and WHERE ELSE does the same defect class occur?
 (a) Class census by grep (state each grep and its count): other refusal/diagnostic texts that state a fixed cause for a
     route or decision instead of reading the recorded one (start in src/core/compile.c and src/opt/select_engine.c,
     then all of src/); other places that re-test a row's predicate (`want_caps`, `ncap`, `PF_KIND_LIVE_CAPTURE`,
     `fit.chosen` read as "no live captures") beside the row instead of reading its result. For each hit: same class
     (a finding, or a NOTE if the design already places it in a later unit: fixcap_design.md §4.2 sites, tdfa_arch.md site
     map) or not, with a reason.
 (b) Grep docs/spec, docs/design, docs/guide and live code comments for every string and spelling the fix changes or
     retires ("permanently UNSET", "reached only through a call", the old `want_caps && ... ncap > 0` spelling as a
     description of a reader, "requires captures") and report each stale copy.
Also carry the two STANDING QUESTIONS: SIBLING OF A FAMILY (the analysis loop in `pcrec_select_engine` now tests a row's
identity by function pointer in two places; is the recorded verdict a column/hook of the row table, and is this the
second or third member of a family the guide's "Decisions are declared tables" / "one table per slot" rules name?) and
GENERAL FORM + UNLOCKS (name the general form and what it unlocks, each with its TRIGGER).
