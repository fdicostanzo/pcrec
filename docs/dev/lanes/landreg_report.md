# landreg report

## Edits
- docs/dev/guide/architecture.md: new register row 56 (Q-7: the kit's below-candidate CORE bound and signed-offset index, one writer each; text from landctx rev 3.1 Q-7, r252 F15, r253 PFX-5). Row 46 ([ARV-8-REACH-TABLES]) re-counted per Q-9: "where" = the 5 `*_row_contract`s, "deletes" = 5 enumerators plus the four tables the hand list never walks; ANSWERED, NOT TAKEN at LC-1b, with TAKEN condition (i)/(ii)/(iii).
- docs/dev/plan.md: [ARV-8-REACH-TABLES] title/trigger/new ruling line carry the same re-count and condition (line caps of PL03/PL10 forced the table list into a `ruling:` line); [FLIP-LOSSES] status (2026-12-19) now states unit 3 design READY, owner flip-deny-public: A, kit builds LC-0/1a/1b next (the older 2026-12-18 status was compressed to fit the 300-char cap).
- docs/design/dfa_engine/flipcand_arch.md: "Addendum 2026-12-19" after the RM-7 addendum: S24 changes from named-not-edited to edited by LC-0 (17 sites), LC-1a (10), LC-1b (15), function granularity, with the note's counts.
- Verified: note's count command against flipcand_arch.md and spans_arch.md (taken from origin/lane/memfn-spans, as local lane/memfn-spans does not exist): `MF_SITE_ABI` 2 hits in flipcand_arch, `fn_define` 5 and `options.def` 1 in spans_arch, `landmark` 10 in flipcand_arch (pcrec's sites), every other named function 0 in both. Matches the note.
- `make -s test-plan-lint` PASS. No architecture register check script exists (none in scripts/ references architecture.md).

## STATE AT HANDOFF
Last ruling applied: none (rulings file empty). Docs only, committed on lane/landreg; nothing owed.
OWED: none
