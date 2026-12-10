# Lane predfind1: the graph-form findings document for main

Lane predfind1 (opus), 2026-11-30, branch `lane/predfind1` cut from `lane/pred-rev28`. This is step 1 of the
owner's ruling graph-form-order: "proceed with steps 1&2. i want a good finding doc for main to start from." The
deliverable is `docs/dev/pred/graph_form_findings.md`. It holds FINDINGS (requirements, evidence, open decisions).
It is not a design and not an architecture note.

## STATE AT HANDOFF

- STATE: done. The document, the new measurement and its output are committed. Nothing under `docs/design/` was
  edited. There was no build, and `make` ran only for the two lints.
- Rulings file `predfind1_rulings.md`: empty at launch and at every re-read (before each commit, before the full
  runs, before this report). Last R-n applied: none.
- PREMISE (re-run on this box today; logs in scratch `predfind1/premise/`):
  - predgraph1 `pgraph.py quick`: `RESULT: PASS`, rc 0.
  - predgraph2 `ptags.py quick`: `RESULT: PASS`, rc 0.
  - predblow1 `growth.py quick`: `RESULT: PASS`, rc 0, 186 s.
- OWED: none. No box jobs were queued.
- Time: about one and a half hours of the three.

## WHAT THE DOCUMENT SAYS

`docs/dev/pred/graph_form_findings.md` has ten sections, in the shape the brief gave.

Sections 1-3, the frame:

- purpose and who rules what;
- the owner's requirements, verbatim: the six properties, the shared form with captures-in-DFA as a target, "all
  dfa unless specified by user", "this is the main form. I expect regular intersections", and his growth question;
- the binding rulings (resolve-then-insert, its principle entry, one-scope-rule, case-flag-by-spelling,
  graph-form-order, left-decides), plus D193 and D185.

Section 4, the form the spikes built, stated as "a form that works":

- character edges with case marks; syntax nodes; boxes; automaton regions;
- resolve / evaluate / place, with one checker product;
- the two operations tags changed: B's checker as an ordered tagged thread list, and a lookahead obligation
  decided by its first path with a shadow set.

Section 5, what is proved, as a table with runs, oracles and mismatch counts (all 0), and what is not proved.

Section 6, costs:

- the trouble-form ranking;
- captures' cost;
- the manager's JSONL table (63..3,618);
- the new lockstep measurement;
- pcrec's caps, with the unconfirmed `a.{16,}` observation left for main to read in code.

Section 7, literature, comparing the form against RE#, .NET, Mamouras-Chattopadhyay, Sulzmann-van Steenhoven and
TDFA.

Section 8, the open decisions:

- OWNER: and-edge-mark, widened-labels, look-label-past-stretch, minus-i-over-result, right-labels-pass,
  size-policy, plus four carried items. Each has its witness and options and is marked NOT RULED.
- MAIN: placement against the stream and today's IR, product vs lockstep, lazy DFA, the cap before
  minimization, Unicode range sets, and tags as a seam now or later.

Section 9, defects, gaps and six contradictions or tensions between sources. Section 10, pointers and commands.

The document is 737 lines, over the 400-700 aim by about 5%. Most of it is tables and per-item lists.

## CLAIMS CHECKED

- **The manager's JSONL numbers.** Re-run identically (63, 150, 350, 786, 1,714, 3,618) by `lockstep.py` check
  PREMISE (`lockstep.out`).
- **The manager's Myhill-Nerode argument** (2^k is the language's). Consistent with a new observation. In all 16
  (family, k) cases the reachable product of minimal operand DFAs, with dead tuples merged, is already minimal
  (`lockstep.out`, REACH line). This is a measured corroboration, not a proof.
- **The pgraph `minimize` IndexError.** Reproduced: `(?s:.)*`, 2 states, all accepting, raises
  `IndexError list assignment index out of range`.
- **predblow1's k-fold "contains" counts** (4, 16, 256) against this lane's (5, 17, 257). Not a contradiction:
  `(?s:.)` there, `.` here (a dead state for `\n`). Recorded in the document's section 9.
- **Every REFERENCES.md key the document cites exists.** 19 keys, grep-checked.
- **Owner quotes.** Copied from the record entries named in each quote's lead-in.
- **Contradictions and tensions found** (document section 9.3), recorded and not resolved:
  1. cond_family.md C3's "deterministic checker" against predgraph2's ordered tagged B and predgraph1's rule (b);
  2. predgraph1's "B's labels lost" against predgraph2's exact B labels;
  3. the contains counts (explained above);
  4. the all-DFA goal against APPROACH.md's silent VM fallback;
  5. D193's build order (capture-free checker product first; [ENG-TDFA] unscheduled) against the owner's
     2026-11-30 design ordering;
  6. E-JSONL is a stand-in (a fixed date range; the `json` bodies were never written).

## MEASURED

`docs/dev/lanes/predfind1_evidence/lockstep.py` measures k-fold `&` on two families, k = 1..8, judged whole:
JSONL (rows 1-6 the manager's, rows 7-8 added) and predblow1's "contains". The line sets are seeded, 400 lines
each: JSONL seed 20261130, 58,109 bytes; CONTAINS seed 1130, 9,007 bytes. The output is `lockstep.out`, ending
`RESULT: PASS`.

| JSONL k | (a) product table (states x classes) | (b) lockstep tables (sum of states) | (c) lazy visited / reachable |
|---|---|---|---|
| 3 | 10,850 (350 x 31) | 4,470 (181) | 297 / 350 |
| 6 | 133,866 (3,618 x 37) | 8,362 (345) | 2,815 / 3,618 |
| 8 | 646,538 (17,474 x 37) | 11,224 (461) | 11,540 / 17,474 |

- Per-byte work is 1 step for the product and k steps for lockstep. Neither form stopped early on these lines.
- CONTAINS at k = 8: product 257 states / 2,570 entries; lockstep 24 states / 72 entries.
- ANSWERS: (a) = (b) = (c) = the python `re` spelling `\A(?=(?:row1)\Z)...` on all 6,400 (k, line) runs. 0
  mismatches.
- MIN-INDEP: this file's own product + Moore minimization equals pgraph's `&` + its minimizer on 14 of 14 pairs.
- POPULATION: every k >= 2 has lines failing only on operand k. For JSONL k = 2..8 that is 73, 69, 38, 29, 17,
  21 and 14.
- LAZY: the cache's visited set equals a replay through the explicit product.
- SABOTAGE: 5 of 5 plants turn their own check red.
- A first version's two plants MISSED: "not minimized" (the product is already minimal) and "month range
  0[1-6]" (the state count does not change). They were replaced, and the misses are stated in the script's
  docstring and in the document's section 6.4.

## OPEN

- **For the owner** (via the predicate manager; none ruled): and-edge-mark, widened-labels,
  look-label-past-stretch, minus-i-over-result, right-labels-pass (the B-labels rule; the pass count itself is
  implementation), size-policy (estimate / warning / budget / lazy / lockstep / VM opt-in / fix the construction).
- **For main:**
  - where the form sits against the stream and today's IR;
  - one product or lockstep (sizes measured, speeds not);
  - a lazy DFA against the "no runtime interpreter" artifact;
  - confirm in `src/` whether the 32,000 cap binds before minimization (`a.{16,}`);
  - Unicode range-set alphabets;
  - how much tagged state identity the first build carries.
- **Not measured:** emitted C or run time for product vs lockstep, a UTF-8 byte-level table, and the
  double-exponential and tower witnesses.
- **Proposed docs/design edits** were not made (none was in scope). The spikes' proposed edits to cond_family.md
  C3 and core/filters/and stand in their own reports.

## EVIDENCE AND COMMANDS

- `docs/dev/pred/graph_form_findings.md`: the deliverable.
- `docs/dev/lanes/predfind1_evidence/lockstep.py` and `lockstep.out`; `CLAUDE.md` there.
- Run from the worktree root: `timeout 1800 python3 -I -B docs/dev/lanes/predfind1_evidence/lockstep.py` (about
  1 min; last line `RESULT: PASS`; exit non-zero iff FAIL). `quick` covers k <= 4 with no plants; `nosab` is full
  size with no plants.
- One plant: `LOCKSTEP_SABOTAGE=dropop|easylines|nominprod|tsday|lazyskip python3 -I -B .../lockstep.py quick`.
- Premise commands (logs in scratch `predfind1/premise/`):
  - `python3 -I -B docs/dev/lanes/predgraph1_evidence/pgraph.py quick`
  - `python3 -I -B docs/dev/lanes/predgraph2_evidence/ptags.py quick`
  - `python3 -I -B docs/dev/lanes/predblow1_evidence/growth.py quick`
- Inputs, read-only: the three spikes' evidence directories, `studies/dfacap_spike/`, the record, the journal,
  and the manager's scratch scripts `predfind1/inputs/jsonl.py` and `g.py` (rows copied into `lockstep.py`).
- Lints: `make -s test-plan-lint` (checks passed 2, failed 0) and `make -s test-doc-lint` (checks passed 18, failed 0; one pre-existing L7 soft-cap WARN on parked.md, not this lane's).
