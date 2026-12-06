# pinregenfix3 report (r179c fixes on scripts/regen_pins.py)

## Summary
One code commit 661cdaf8e on lane/pinregenfix3 (from 9dc3d52ec): H1, H2, H3, H4a, H4b fixed; H4c noted, untouched.
Every repro gives the ruled verdict; all pinregenfix2 plants pass (plants.py G3 retargeted to the ruled semantics);
`--check` no diff rc 0; make strict, test-plan-lint, test-rxtsource green.

## Fixes by finding id
- H1: apply_d3: a moved failed-compile count is `lost.append("<cell> failed compiles A -> B")`; the `healthbad` path is gone, so the
  existing `lost and not accept` restore path refuses it (exit 1) and --accept-loss writes it, listed in the accepted losses.
  docs/testing.md:1869 reworded (C3_CRASHED_HEADBEARING stays health; failed move and records fall are LOSSES).
- H4a: gone with H1 (a refused d3 run no longer prints a records fall under ACCEPTED LOSSES while restoring).
- H4b: dead `stale` branch removed (`drop = set(gone)`, comment ", kept" dropped).
- H3: tests/rxtsource/run_rxtsource_tests.sh measure-block comment: "stays a control" replaced by the RECON_OK-comparison wording.
- H2: rxt_names: a deleted .rxt with removed pattern lines, none of them LOST, is reported "~ f (every pattern line re-added
  elsewhere: moved, not lost)"; a truly deleted file stays "LOST file".

## Repros (verbatim; scratch /var/tmp/pcrec-pcrec/scratch/pinregenfix3/)
g3.py (rows, accept = "-" / "accept"):
- failup+newpat - : ret=(['d3: byte/c-default failed compiles 579 -> 580', 'd3: byte/c-vm failed compiles 578 -> 579'], 0) restored=True
- failup+newpat accept : ret=(same two losses, 0) restored=False  (written, named)
- recfall - : ret=(['d3: byte/c-default records 552 -> 540'], 0) restored=True ; recfall accept restored=False
- growth: ret=([], 0) both.   (a non-empty losses list is what main() turns into exit 1 without --accept-loss)
g/c1 (`mv a.rxt b.rxt`, untracked): `([], 0)` ... `~ tests/x/a.rxt (every pattern line re-added elsewhere: moved, not lost)` rc=0
g/c7 (a.rxt gone, patterns in untracked b.rxt and c.rxt): `([], 0)` ... same `~` line, rc=0
H2 mv through real regen (clone, plain mv of tests/base/literals.rxt): `~ tests/base/literals.rxt (every pattern line re-added elsewhere: moved, not lost)`,
`SUMMARY: lost=0, problems=0 ...` `REGEN rc=0`; plain delete of the same file: `LOST file tests/base/literals.rxt` + 7 pattern names,
`SUMMARY: lost=14 ... -> a human must read this` `REGEN rc=1`.

## Validation
- plants.py (G1-G4): G1 PASS G2 PASS G3 PASS G4 PASS rc 0 (G3 plant edited to: failed move with accept = loss written, without = refused).
- chain (out/*.out, chain.log): --check CHECK rc=0, no diff, `SUMMARY: lost=0, problems=0`; runF5 REGEN rc=0 RXTSOURCE rc=0;
  runC refuse+accept (`lost=8 (accepted)`, REGEN rc=0, suite PASS); runB `lost=3 (accepted)` rc=0 suite PASS; f7 NEW rc=2 usage;
  f3 rc=130, leftover none; f6c rename `~`, lost 0 rc 0; committed deletion LOST file REGEN rc=1 (default base and HEAD~1); bad base problems=1 REGEN rc=1;
  f7's OLD leg could not run (old script path absent in this scratch): only the NEW rc matters.
- make strict rc 0; make -s test-plan-lint rc 0 (checks passed 2, failed 0); make test-rxtsource rc 0 (351 files / 7943 blocks).
- Process check before END: see lane reply.

## STATE AT HANDOFF
Rulings file empty (no R-n). Branch lane/pinregenfix3 at 661cdaf8e + this report commit; nothing owed. The worktree's build/ is a real build now.
OWED: none
