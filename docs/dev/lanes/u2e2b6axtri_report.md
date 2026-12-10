# u2e2b6axtri report

STATE: done (R-1 applied the re-pin)

## Premise test
Run 47528482152, shard 1/20 (job 145700275816), fetched via `gh api repos/fdicostanzo/pcrec/actions/jobs/145700275816/logs` (`gh run view --log` refuses while the run is in progress). The only failing section is the LAST step of `make test-axes`, D3-FLOOR. Quoted:
- `D3-FLOOR byte/c-default compiles=5545 ... census=100 floor=98 ... RED: population: 5545 compiles counted, above 5509+0: corpus grew; population: 552 records counted, above 546+0; census rose: 100 above 98+0; census members GAINED (2): '(?<!ab)c+\\d{4}', '(?<=ab)\\d{4,8}c'; census changed: re-pin with D3FLOOR_REPIN=1 bash tests/memfn/run_d3floor.sh`
- the same RED on byte/c-vm (5 gained: also `(?<=a\\d{5})c+`, `(?m)(?<=\\n[ab])$[ab]+?`, `[a-z]+@(?=x\\n)x$`), utf8/c-default (2 gained) and utf8/c-vm (5 gained); `D3-FLOOR cells=4 failed_cells=4`, `checks failed: 1`.
- The axes proper (answer-identity sweep, form census: `checks passed: 1 / failed: 0`) were green in this shard. Other shards: 4, 18, 19 green; the rest still running at my last look (no other red yet).

## Diagnosis
Not a lever/axis-arm problem: `product-emit` is named by no failing line. The gate counts populations against `tests/memfn/d3_floor.tsv` / `d3_census.tsv`; step 6 grew the corpus (~36 compiles per cell, new product rows, product_edge.rxt) and moved five lookbehind/lookahead patterns into the census (all gained, none lost). No wrong answer is involved: the answer sweep is green. The pin is simply stale for the step-6 tree.

## Defect class
A gate that is deliberately OUTSIDE `make test` (run_d3floor.sh header: ~120 s, last step of `make test-axes`) pins populations that every corpus- or lowering-moving landing changes, so it goes stale silently and is found only by the cloud axes run. Owning rule: tests/memfn CLAUDE.md / the BOILERPLATE "re-pin every manifest your change moves". Sibling count: `git log --since=14.days -- tests/memfn/d3_floor.tsv` shows 4 commits touching the pin (a243b8f30 L3 12-22, 07eacbe06 12-01, 9812c9cb5 12-02, e62dc5d8f 12-03), i.e. three re-pins in the last 14 days; this would be the fourth.

## Fix
R-1 (main) ruled: apply (growth by design, lost=0; not accretion). APPLIED: D3FLOOR_REPIN=1 run_d3floor.sh; floors byte/c-default 100, byte/c-vm 264, utf8/c-default 144, utf8/c-vm 339; no member lost. (Earlier text:) The brief's stop rule says to stop before a third patch to the same pin in 14 days and report the scope defect. Mechanical fix when ruled: `D3FLOOR_REPIN=1 bash tests/memfn/run_d3floor.sh` on the step-6 head (the gained members need the kit's OK per BOILERPLATE, "a kit-owned floor still needs the kit's OK first"), then re-dispatch axes. Class-level shape for the manager to rule: either make the d3floor re-pin part of every landing that moves the corpus (a make-test-visible cheap pin-staleness probe, e.g. compare the corpus compile count to the pin, so the staleness shows at landing) or accept the cloud-axes catch and re-pin once per landing batch.

## Drill
Red before: the cloud log above. Green after: check mode on the repinned tree, 'd3floor: 60 plants ok of 60, checks passed: 1 failed: 0', all four cells ok. Earlier note: red state is the cloud log quoted above; not reproduced locally (a local axes run hit its 2.5 h cap; the d3floor alone is ~60 min on the cloud shard).

## STATE AT HANDOFF
Branch lane/u2e2b6axtri at the step-6 head plus this report only. Last ruling applied: none (rulings file empty). Owed: none from me; the decision is the manager's (re-pin on step-6 head with kit OK, or class fix). Cloud run 47528482152 still had shards in progress; re-read their verdicts before closing the triage.

Update: last ruling applied R-1. Cloud axes re-dispatched on the head (see handback); verdict not awaited.

OWED: none (cloud axes dispatched on 35e7e8491 as cloud/main/axes/u2e2b6axtri-axes; verdict via queuewatch, owned by main)
