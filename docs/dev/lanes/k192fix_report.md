# Lane k192fix: a re-entry's byte gate keeps its last hit (K192)

Base 69f024fb4, branch lane/k192fix, abi 117 unchanged.

## Summary

- K192 is fixed. Where the forward scan re-enters the pre-check and a necessary byte lies outside the run, that byte's last found position is kept in a local and asked again only once the scan has passed it. One search now reads the subject at most once per such byte.
- `(?<=ab)ab[a-z]*q` on 1 MiB of `abab ` ending in `q`: 10,373 M instructions on the base, 53.7 M now.
- In the corpus, 7 byte-mode and 4 utf8 artifacts change (2 of the patterns are this lane's own corpus file). Every other artifact is byte-identical.
- One cost to know about: on very short subjects (one call per line of text) the movers pay up to 1.5% more instructions, because the entry stores the position (Checks).
- K101 is already fixed on the base; confirmed by counts and closed.
- One sibling is NOT fixed: a VM hybrid that re-runs its prefilter after every failed attempt is quadratic. It is a different mechanism and needs its own entry (Sibling sites).

## Cause

The engine loop's re-entry (`emit_req_reentry_use`) asked the whole pre-check again each time the scan passed the run's last hit. The run's own position was remembered (`landmark_position`), but the byte's was not, so its `memchr` ran again to wherever the byte next occurs, often the end of the text: O(run hits x n) in one search.

## Sibling sites

Found by grepping the callers of the pre-check's use, of `emit_req_landmark_move` and of `req_scan_reentered`, by surveying every corpus pattern's emitted re-entry, and by growth runs. n is the subject's length.

| site | asked again at | bound | state |
|---|---|---|---|
| DFA re-entry, head byte beside a run | each run hit | was O(hits x n) | FIXED; 5 byte and 3 utf8 patterns in the base corpus |
| the same inside a VM hybrid's inlined prefilter | each run hit | was O(hits x n) | FIXED (`(a\|bc)[a-z]{8}.q`) |
| DFA re-entry, further necessary bytes (reached under `--memfn=no-fd-pres-pick`) | each landmark hit | was O(hits x n) | FIXED by the same code; `(x)(y)?(z)` over `z z .. x`, loads at 4/8/16 KiB: base 4.2 / 16.8 / 67.2 M, fix 16,385 / 32,769 / 65,537 |
| DFA re-entry, byte landmark alone | once passed | O(n) | its kept hit is already the memory |
| run search, exact or set run | once passed | O(n) | same |
| run search, two-stream caseless run | once passed, and per find-all call | O(n) | bounded look-ahead windows; K101, see below |
| VM attempt loop (`handoff-attempts` rows) | each failed attempt | O(n) | the row applies only where every part is a byte the run holds; otherwise the check is at the entry only |
| find-all, per call | each call | O(n) for a gate byte the match consumes | the next hit lies no further than the next match's end; no memory across calls needed |
| hybrid prefilter re-run after a failed VM attempt | each failed attempt | O(attempts x n) | NOT FIXED, a different class, below |

**K101.** Its text describes both case streams restarting at every find-all call. Lane s3fix (e7b54ae53) bounded each stream by the other. Counted loads of a find-all over lowercase text at 64/128/256 KiB: `(?i)cat[0-9]*` 834,970 / 1,670,503 / 3,341,722; `(?i)error[0-9]+` 382,992 / 766,290 / 1,532,886. Its entry now reads FIXED, and the first is a cell of the growth check. The timing ratios in K101 were not re-measured.

**Proposed new entry: the hybrid re-runs its prefilter.** After a failed VM attempt the hybrid runs the prefilter machine again, forward and reverse, so patterns whose prefilter accepts what the VM rejects are quadratic. Instructions at 16/32/64 KiB:

| pattern | default | `-fno-prefilter` |
|---|---|---|
| `(?>a\|ab)*c` | 882.6 / 3,522 / 14,074 M | 2.5 / 4.7 / 9.1 M |
| `(?>a*?)b` | 12.9 / 46.4 / 176.7 M | 2.0 / 3.7 / 7.0 M |

`[^b]*+c` and `a+(?=(?<!a))` are quadratic with and without the prefilter, so there the VM itself is the cause. The growth survey flagged 12 such corpus patterns. A kept gate does not bound them, since the machine still runs.

## Fix

All in `src/gen/emit_dfa.c`; the kit is unchanged and gets facts only.

- `req_gates_kept` decides: the forward scan re-enters, and some part of the pre-check is a byte the run's verified extent does not hold.
- There, the landmark is stated to the kit alone and each other part becomes a one-byte site of its own (`req_gate_add`), written by `emit_req_gates`.
- The entry declares `gate_<byte>_position`; the re-entry asks again only where that position is behind the scan. In the hybrid's inlined prefilter the local starts at the call's own start.
- Two internal errors guard it: a gate byte the statement does not hold, and a run decision that differs once the run is stated alone.

Interface, stamps and scaffolding do not move, so no abi step (D207). `docs/spec/tuning.md` 2.41 and `docs/spec/registry.md` (the `precheck-assign-byte` row) describe the new behaviour.

## Growth numbers

Instructions, one search, 256 KiB / 512 KiB / 1 MiB:

| pattern | base | fix |
|---|---|---|
| `(?<=ab)ab[a-z]*q` | 660.8 / 2,609.8 / 10,373.2 M | 13.7 / 27.0 / 53.7 M |
| `(?i:select)\d+x` | 416.8 / 1,638.5 / 6,497.9 M | 12.0 / 23.8 / 47.2 M |
| `(?:ab\|cd\|aqr\|cst){8}z` | 662.7 / 2,613.5 / 10,380.7 M | 15.6 / 31.0 / 61.6 M |
| `(a\|bc)[a-z]{8}.q` | 280.2 / 1,096.9 / 4,340.9 M | 10.2 / 20.2 / 40.0 M |
| `(?i:cat)[a-z]*7` | 825.3 / 3,260.9 / 12,963.8 M | 15.5 / 30.7 / 61.1 M |

The fix column was measured on the first build of the fix. Later edits changed only an emitted comment and the statement for a gate the start byte proves; the committed growth check covers the final code.

## Tests

- `tests/litscan/gate_growth.py`, run by `make test-memfn-reach`: counts the bytes an artifact loads at n, 2n and 4n (4 KiB up), 13 cells in under a second. The nine `linear` cells with a K192 or control pattern and three `stop` cells were run on the base and the fix: base 10 of 12 red, seven of them on growth itself and three only because no kept gate is present; fix 0 red. The K101 cell was added after that run and is linear on both.
- `tests/litscan/gates.rxt` with its generator: 9 patterns, 745 harness cases, expectations from libpcre2 10.46. Gate byte before, inside and after the hits, every start position, find-all counts, byte and utf8, DFA and hybrid. Also run under the kit's presence deny.
- `gate_growth.py --fuzz 6000 1` (opt-in): 511 generated patterns with a kept gate, 0 answer differences from libpcre2, all linear.
- A test-side growth sweep of 3,000 more generated patterns, with and without a gate: none superlinear.

| row | plant | result |
|---|---|---|
| S4765 | memory dropped, asked at every hit | DETECTED (growth) |
| S4766 | stale position believed, answers no match | DETECTED (334 wrong cases in `gates.rxt`) |
| S4767 | never asked again | DETECTED (`stop` cells; no answer moves) |
| S4768 | the split never applies | DETECTED (growth) |
| S4769 | a byte outside the run counted as held | DETECTED (growth) |

S4766 is the wrong-answer row. S4767 is stale in the harmless direction: a kept hit can only let the scan go on, so only the counts see it.

Existing checks that had to follow the new text: S3074's anchor; the reach witnesses of S457, S460 and S1108 (moved to the VM route, where the plant still acts); the lead reader of `run_prechecks.sh` 5.11; and one fixture of `c10_presence.tsv`, re-aimed from `x.{3}abcde` to `.{2,4}abcde` because the old pattern now has two pre-check sites. My first hand-written value for that fixture was wrong (run context 1 where the file's own rule gives 0); I corrected it after the check went red, so it is not an independent prediction.

## Checks

All local, on the dev box, before 20:00.

- **Movers.** Whole corpus, byte and utf8 (11,448 of 12,526 compiles succeed on both builds, none lost): 7 byte and 4 utf8 artifacts change by default. Under other settings: `--memfn=no-fd-pres-pick` 63, `--memfn=no-fd-pres-g1` 11, `-fmemfn-simd` 11, `--engine=dfa` 9, `--engine=vm` 0, `--memfn=no-pres-set-lead` 0. Every listed mover carries the re-entered pre-check.
- **Cost on ordinary text**, instructions, fix / base, for nine pattern and encoding pairs whose C moves. The texts are 2 MiB of this repository's journal and of its C source:

| use | range | pairs above 1.000 |
|---|---|---|
| one find-all over the text | 0.528 to 1.014 | `(?<=ab)ab[a-z]*q` 1.014 and 1.004 |
| one search per line (28,988 and 38,401 lines) | 0.995 to 1.015 | `(?i:select)\d+x` utf8 1.012 and 1.015, byte 1.006 and 1.007; `(?<=ab)ab[a-z]*q` 1.008 and 1.008; `(?i:the)[a-z ]*7` 1.007 on code; `z[ac]?(?=cde)` 1.001 and 1.001 |

  The per-line cost is about 1 to 3 instructions a call: the entry turns `memchr`'s answer into a position. It falls only on patterns that had the problem. These are instruction counts, not times.
- **Local gates, green on the final code:** `make strict`, `test-codegen`, `test-memfn-deleg`, `test-prechecks`, `test-memfn-finder`, `test-encoding-checks`, `test-memfn-rank`, `test-memfn-simdfloor`. Green on the first full version, before the test-side follow-ups: `test-rxtsource`, `test-startset`, `test-memfn-reach`, `test-memfn-forms`, `test-resource`, `test-compound`, `test-partlayout`, `test-cpset-structure`, `test-cloud-population`, `test-doc-lint`, `test-claudemd-size`, `test-spec`, `test-memfn-manifest`, `test-memfn-stamps`, `test-memfn-arms`, `test-prefilter`, `test-memfn-rows`. No source file changed between the two.
- **`tests/axes/run_axes.sh` on `gates.rxt` alone, `--engine=dfa` and `--engine=vm`:** 0 mismatches, 0 undocumented refusals. The script itself exits red, because its population floors are for the whole corpus.
- **Pins.** `regen_pins.py`: 1 file and 9 blocks gained. A second run reported 4 lines lost; those were four starts inside a character that I had removed from my own uncommitted draft, and I set the two line counts by hand.
- **Identity gate.** (A) and (B) are self-pinned to a143e0136, this lane's last source commit. `make test-recursion-identity` is INCOMPLETE: green with 0 differing at three of its four settings (default, vm, noprefilter); my one-hour watchdog stopped it during the fourth (nocaptures), which has no verdict. Since the pin is this lane's own source, a green here says the later commits moved nothing, not that the movers are right.

## Cloud runs

Dispatched on bb377c05f, the last commit before this section was filled in (only this report changed after it): `make test`, and 14 sabotage rows (S4765-S4769, the four re-anchored or re-witnessed rows, and five neighbours on the same code). No verdict yet.

```
$ git ls-remote origin 'refs/heads/cloud/main/*/k192fix*'
bb377c05f267fe808bdba4cc33eab69a4131fcef	refs/heads/cloud/main/mechrows/k192fix.rows.S4765_S4766_S4767_S4768_S4769_S3074_S457_S458_S459_S460_S1102_S1108_S4650_S4710
bb377c05f267fe808bdba4cc33eab69a4131fcef	refs/heads/cloud/main/test/k192fix
```

## STATE AT HANDOFF

OWED: none

- Last ruling applied: R-1 (2026-12-21): nothing of this lane's runs on the box from 01:00 to 03:00. No job is left queued on the box.
- Everything is committed on lane/k192fix; nothing is merged. Cloud verdicts were not waited for.
- For the merge: re-pin (A)/(B) in `tests/codegen/run_recursion_identity.sh` to the merge commit; K192's entry says "pending merge".
- For the manager to decide: file the hybrid prefilter re-run as a new entry (Sibling sites).
- Not run to the end: the identity gate's nocaptures setting (Checks). The brief did not ask for it; the landing's re-pin runs it anyway if the manager runs that gate.
- Sabotage ids S4770-S4776 are unused.
