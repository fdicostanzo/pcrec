# reachprobe: every reach probe is now put to two fake compilers

## Answer
- Of 1,110 probes, **2 passed under both fakes** before mending (S248, S3532; stop rule is 15). After mending: 0.
- **18 pass under one** (note only). **114 are not reached** by a fake (never run a compiler it can replace).
- **0 timed out. 0 fail on the clean tree** in a live row. 14 fail where the row declares UNREACHED or is another family's.
- Digit-only expects (50 rows by this count, not 51): 49 pass under the whole-line match, 1 is declared UNREACHED. No mend needed (S74 S200 S5191 S5193 pass).

Numbers: `tests/mech/reach_fake_all.sh` at this branch, table at `$PCREC_TMPDIR/scratch/reachprobe/all2/table.tsv`.

## What was built
- `tests/mech/lib/reach_fake.sh`: probe runner, expect match, fake trees, classification. One definition for the runner and the all-rows script.
- Runner: after a probe passes, it runs twice more (limit min(row's, 60 s)). Both pass and a fake ran: `VACUOUS-PROBE ANOMALY`, row not built (REACH_ONLY: counted `vacuous=`, rc 1). One pass: `fake:note(..)` in the results column.
- A fake is a COPY of the clean tree (docs/ and studies/ symlinked) whose `build/pcrec*` do what true/false do and leave a mark. Not `/usr/bin/true` itself: the mark tells "passes whatever the compiler says" from "never ran it", and `$TREE/build/pcrec` probes (90) and scripts under `$TREE` are reached too.
- `reach_shape.py`: a digits-only expect is exempt from the substring rule.
- K37 allowlist: the two selftests' probe strings.
- Mended: S248 (count printed only if the dump shows the `analysis` row), S3532 (WINS/LOSES only if an artifact came out), S510 (prints only after a compile). S510 was not reached rather than vacuous (a source grep).

## Passing under one (18)
S1028 S1031 S110 S318 S332 S334 S335 S336 S338 S339 S340 S3815 S3822 S4132 S4931 S5249 S5412 S5416

## Not reached (114)
- 84: a C program or kit G2 harness linked with `build/libpcrec.a` (the fake does not replace the library).
- 20: a tests/ or memfn/ script that reads the tree (scans, manifests).
- 9: grep of source or corpus text. 1: S4505 (memfn target check).
These are not refused. A probe of this kind that cannot fail is still unseen.

## Cost
Summed over all probes: real 1,203 s, the two fakes 2,107 s; about 13 min wall for all 1,110 at 8 rows. In a mech run that is about 35 s more per cloud shard (90 shards) plus two tree copies.

## Checks
- `make -s strict` 0; `test-gentimeout` 27/0; `test-codegen` whole green (first run red on K37, fixed); plan, doc and claudemd lints; cloud population.
- `reach_shape_selftest.sh` (both-fakes, one, honest, unreached, `1` vs `10`) and `reach_only_selftest.sh` (runner wiring, 20 ok) green.
- Not run on the Mac.

## Owed
- cloud mechrows S248,S3532,S510 (name reachprobe-rows) and cloud test (name reachprobe), both at the final tip.

## Slips
- One command of mine wrote `/tmp/x` (a probe dump). I moved it into my scratch folder at once.

## After the review (main)
r440: a fake tree is now built apart and published as a link in one step (runs sharing a scratch directory could undo one another's fake); three selftest cases added. Same verdicts.
