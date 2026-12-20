CRITIC checks (opus): memfn-lc1a (r256)

Read /var/tmp/pcrec-claude/scratch/crit-memfn-lc1a/COMMON.md first (scope mandate, denylist, kit, output format).
Your lens dir: <round>/checks/. Findings file: checks/findings.md (pre-created; insert findings under `## Findings`
with Edit, above `## PROBED-AND-HELD`; never Write the whole file). Ids CHECK-n. Budget 400 compiles.
YOU OWN THE ROUND'S PLANTS (the S466x rows and V01..V15 in plants/; kit/STATUS.md reports each plant's G2 verdict as
the coordinator's runs finish — re-read it; G2 takes ~5 min per run, 3 at a time). If you need a plant the round lacks,
write its exact edit (file, BEFORE, AFTER, which G2 family) to checks/REQUEST.md; the coordinator builds and runs it.

THE ONE QUESTION (check adequacy, learnings §3). For each NEW or CHANGED check the subject adds — mech rows S4660,
S4661, S4662, S4663; G2-P's ctx table (`CTX_TABLE="cases:31 admitted:8"`, held by equality), the ctx twin and its
floors (`FLOOR_CTX`), the census line `G2PCTX`; G2-W's three `G2WCTX` refusals (held 3 of 3); the REACH tokens
`REACH-G2P-CTX-TABLE`, `REACH-G2P-CTX-TWIN`, `REACH-G2W-CTX-OLDFIELDS` — what input makes it fail, does its witness
reach the site it names, is its population counted, and does it share a source with what it checks?
Specifically:
- Per plant (S466x and V01..V15): DETECTED or not (STATUS.md); for each one left green, is that clause bound by
  NO standing check (a finding unless the design declares it unchecked until a named unit)? Classify each S466x plant's
  catch as LOUD (refused/rc) or an equality/floor note.
- THE TWIN is the seam's identity check ("no kit row reads a context before LC-1b"). Is it a real control: does
  anything in it differ between the plain and widened statement on ANY site (a reach control), and would it go red if a
  reader DID read the context? Design the plant that answers this (e.g. a reader of a member's `term[0]` that would now
  see a context term; the run view's set pointer not advanced) and REQUEST it if no V-plant covers it.
- Does each REACH token's grep match ONLY the success shape it claims (e.g. does `grep -q 'presence fact'` also match
  the FAILURE message `"... a presence fact not refused by wf_old_fields"`)? Run each token's grep against BOTH the
  unplanted and the planted G2 logs (paths in STATUS.md) and report what each prints.
- The floors in FLOOR_CTX were "measured by lane lc1a on the Mac ... the least less about 10 %": do they hold on
  the Linux box's pass list (x86-64-v3 x86-64 generic, no armv8-a), i.e. are they per-pass counts whose population
  depends on the host's target list? Read run_g2_pres.sh's `floor` and `cv` and the generator's counters.
- tests/ci/cloud_mech_shards.tsv was regenerated (about 1,800 changed lines for 4 new rows): is a whole re-weight what
  the shard tooling requires for adding rows, and does it move rows of other suites between shards?
The design's own G2 section ("### G2 tests and sabotage rows") names further rows (`pctx-*`): only those whose unit is
LC-1a are owed here; say which, if any, are missing.
