# flipdes1 report: flipcand_design.md rev 1 (applies D211)

## Summary
docs/design/dfa_engine/flipcand_design.md is now rev 1, status PROPOSED. The OPEN seam table (DIS-1..DIS-5) is replaced by the readings D211 ruled, and every sentence that waited on them is rewritten. Everything D211 does not touch is unchanged. No src/, cli/, lib/ or memfn/ edit. KR-1 and KR-2 are request text inside the design.

## Premise test
- `grep -c 'DIS-'` at rev 0: 19 (expected > 10): holds.
- `grep -n 'bestcnt = 191' src/gen/emit_dfa.c`: 1 hit, line 5511, in `pick_skip_states`: holds.

## Changes by D211 item
- DIS-1: reading B. pcrec states the STAY set once; EXIT, its count and any short list are the kit's derivations. Written "pending the owner's confirm `exit-set-form`" (header and (E)).
- DIS-2: reading C. A per-state skip-or-step verdict through the PURE `mf_ask`. Facts down are eligible-only, with no order key. The 192 rule leaves pcrec.
- DIS-3: `pick_skip_states` kept as eligibility + order + cap. The 4 becomes one named UNMEASURED constant with a cited allowlist entry. Census C-E1 gains the ">4 kit-accepted states per machine" trigger count.
- DIS-4: the round-trip column is closed. The frame change waits on A-PLAN's step; this unit states facts only.
- DIS-5: unit (reading B: walker kind rides RM-1, the bound rides its first reader) and carrier (reading B: own fields on the ADVANCE site, every ADVANCE builder; a SEAM event at RM-1), answered separately.
- DIS-6: no `reads_table` reply; trigger is the first kit form that does not read `stay<K>`.
- ORDER and units: RM-5 before RM-1 (register row 52 read literally). The summary's order item, the refactor list, unit 3 and unit 6 are updated. The H-item disposition says H12 is decided.

## Kit notes applied
1. The (A) row's "none new" was the one-call door. flipcand_arch rev 3 meant "no NEW call", consistent with readings B and C. The one-call-door reading is dropped.
2. DIS-5 was two questions (unit and carrier). They are now stated separately.

## KR-1 and KR-2 drafts
- KR-1 (context span on the PRE entry): unchanged in substance, since D211 does not touch it.
- KR-2 (R-54 amendment) is redrafted to the ruled shape, with no bracketed open parts: set-only STAY (DIS-1), per-state `mf_ask` verdict (DIS-2), walker kind as RM-1's scoping fact on the ADVANCE site (DIS-5), no `reads_table` until a form needs it (DIS-6), cap stays pcrec's (DIS-3). The manager files both in memfn/docs/requests.md.

## Open questions
None blocking. D211 does not contradict the accepted arch note beyond what text carries. The owner's confirm `exit-set-form` remains open, and DIS-1 is written as pending it.

## STATE AT HANDOFF
Rulings file flipdes1_rulings.md was empty at launch and at the last re-read: no R-n applied (none). The design edit is committed on lane/flipdes1. No runs owed.
OWED: none
