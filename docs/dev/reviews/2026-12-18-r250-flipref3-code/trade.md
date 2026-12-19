# CRITIC trade: flipref3-code (r250)

## Findings

### TRADE-1 (CONFIRMED, doc/maintenance, effort trivial, blast radius: pin provenance only)
tests/memfn/d3_floor.tsv: the repin rewrote all four rows' provenance column to the bare `repin pinregen v0.2.0-beta-13231-g17e3c292e 2026-12-18`.
BASE's byte/c-default and utf8/c-default rows carried the explanation of why census_floor/records sit where they do
(`[CHECKERS] U3 flip: 101 -> 89, records 577 -> 550: 12 lookaround patterns left the VM part-term census ... c-vm unchanged; r232 F6`, and the utf8 twin 145 -> 132 / 731 -> 677).
SUBJECT drops both. The numbers on those rows did not move (89/550, 132/677 held), so nothing is wrong, but the only record of why those two floors are
lower than c-vm's is gone. Evidence: `git diff f45805433 8b2faf12d -- tests/memfn/d3_floor.tsv`. Fix: restore the two annotations (append the 2d note after them).

### TRADE-2 (SUSPECTED, doc, effort trivial)
The records +1 on the two c-vm cells (1563->1564, 1686->1687) and none on c-default is not recorded anywhere: no provenance names the added pattern
`ab(?:c|){2}de` (spanarms.rxt:684/693) or says why it yields a run_part_terms record only under --engine=vm. Count arithmetic is consistent with exactly one new unique
corpus pattern (compiles +1 in all 4 cells, census_floor and d3_census.tsv members unchanged, failed unchanged), and I confirmed the emitted C for that pattern is
byte-identical BASE vs SUBJECT in default/vm x byte/utf8 (4 pairs). I could NOT re-derive the record count itself: it needs the MF_TRACE probe build (a make), which the brief forbids.
Confirm by the lane's own `make test-memfn-d3floor` verdict (not rerun here).

## PROBED-AND-HELD

- mech shard table: regenerated body equals the committed body EXACTLY. I ran `python3 -I tests/ci/cloud_units_plan.py mech --measured tests/ci/measured_mech.tsv --shards 90` (no --write, stdout only) in the review tree: row diff empty; header differs only in setup (70 vs 35 s: I did not pass the setup option). So 886 rows changing shard is the LPT re-pack the generator always does (prior reweigh commits ae894f6e8 / 2351fe819 moved 885 / 884 lines likewise), not a hand edit.
- Membership: BASE 1757 rows, SUBJECT 1758; no duplicates in either; set difference is exactly `S4640` (shard 54, 95.8 ESTIMATE, same as other unmeasured rows). Every pre-existing row's weight and weight_source unchanged (1757/1757, LC_ALL=C join). 90 shards both; total 168262 -> 168357 = +95.75 (one estimate row); min 1854.2->1855, max 2550.8 unchanged; header `523->524 unmeasured` matches.
- Startset manifests: stripping file:line, BASE-vs-SUBJECT row multisets differ ONLY by the new `ab(?:c|){2}de` hex 6162283f3a637c297b327d6465: auto +1 (vm, line 693), forced +2 (default 684, vm 693) = auto 909->910, forced 5416->5418. The pinregen header lines (+59/-58 and +113/-111, `0 lost`) are numerically right (the -58/-111 are re-keyed line numbers). All 6037 line-keyed rows in SUBJECT resolve to a `pattern` line whose hex equals the row (0 mismatches; 291 non-file:line rows skipped).
- rxtsource pins: CENSUS_BLOCKS +2 (2 new blocks), CENSUS_LINES +10 (the awk counts m/n/ms/.. case lines: 5+5), RUNSH_* same +2/+10, C3_PASS and C3_VERIFIABLE +10 (python re spans verified by me for all five cases: abccde 0-6, abcde 0-5, abde 0-4, xxabcdexx 2-7, abxde none), SKIP pins untouched. Fully explained by spanarms.rxt's two new blocks; nothing else moved.
- d3: census_floor (89/267/132/342) and d3_census.tsv members unchanged (file diff is the provenance line only); compiles +1, records +1(vm only) as TRADE-2. failed unchanged.
- run_facts_checks.sh: no numeric pin changed (nrw is a runtime counter, only checked non-zero). Five new rows; factsdiff.sh BASE vs SUBJECT IDENTICAL on all five (x(?:ab){1,2}(?:y|zz); ab(?:c|){2}de default, -e utf8, --engine=vm; [ab](?<=(?:a{0})*b)x restore=empty; xy(?:\b)*zw restore=zero; xy(?:a{0})*zw restore=rep) = 7 pairs, 14 compiles. These are new rows, no pre-existing pattern's expectation changed (the diff is comment + 5 `+` rows, no `-` row).
- Who judged: pinregen/census provenance comments in the manifests and rxtsource name the 2026-12-18 pinregen; the shard table is generator output; the d3 provenance names the pinregen build. No human trade ruling is recorded for any of these and none was needed: each move is the pure corpus add. Total compiles used: ~26 of 1500. Shortest witness: patterns of 13-21 chars.

## End
CRITIC COMPLETE
