# r212 memfn-neonvd2 — coordinator process record

Times (EST, 2026-12-10): setup 17:17-17:29; critics launched 17:29 (5 opus, background, unnamed); all five files
CRITIC COMPLETE by ~17:42 (9.2-13.0 min each: n34 9.2, n0enum 9.8, p1 10.4, n1 12.1, n2 13.0); verifier (sonnet)
17:45-17:52; hand-back drift check 17:50; draft 17:55.

| agent | model | final state | findings | notes |
|---|---|---|---|---|
| n0enum | opus | complete, lanecheck rc 0 | 12 (N0E-1..12) + site table E1-E17 | 16 of 300 compiles; ran check_targets.sh in proto-row/base copies, C18 legs via its own functions, cell_checks on synthetic input |
| p1 | opus | complete | 8 | used proto-p1reach / rowreach as the control pair (the round's sharpest instrument) |
| n1 | opus | complete | 10 | 10 compiles; C4 repro in a tree copy |
| n2 | opus | complete | 7 | hand-spliced §3.3 into proto-p1reach artifacts, 18 builds x 3 compilers, guard pages |
| n34 | opus | complete | 12 | imported C6's real decider from a cards.py copy; constructed-outcome drills A-H; spin probe |
| verifier | sonnet | VERIFY COMPLETE | 17 items: all HOLDS (some PARTLY on scope: V5 synthetic cells line, V6 green-after-N2 argued, V11 red argued) | |

Overlaps: N0E-6 = P1-3 (independent); N0E-7 = P1-1; N2-7 = N34-7 (+ N0E-12); N2-2 = P1-7. Despite single-owner
assignments in COMMON, C18's site list was reached from both the enumerating side and the P1 check half: the
assignment split the CHECK (enumerating vs P1's two sites) but C18 is both. Acceptable duplication (it confirmed
independently).

Brief confusions / defects:
- COMMON told critics `lanecheck --dir RD --deliver <lens>/DELIVER`; lanecheck resolves the DELIVER path against
  CWD, so from anywhere but RD it fails rc 65 "cannot use the DELIVER file". Re-run by the coordinator with absolute
  paths: all five DONE rc=0. Fix the COMMON template: absolute DELIVER path.
- Verifier prompt named g2_vspan.py/cards.py under tests/memfn; they live under memfn/tests. The verifier found them.
- Launcher cited two commits not yet on origin (da8226139, 99120056b); both appeared mid-round (origin moved to
  a520a93b8). Messaged the launcher once; proceeded on the described lens and window_split.md §R2.3.

Blinding: no leak noticed. The coordinator did not read neonvd2_rulings.md (does not exist on the branch) or any
lane report. The prototypes carry no lane text.

Evidence re-runs (coordinator, .coord/ev): items 4, 6, 7, 8, 9, §1 artifact facts: all REPRODUCED.
P1 sweep (.coord/p1sweep): 12,670 pairs, 0 diffs (under the Mac suite lock, ~1 min).

## Process observations
- The prototypes (proto-row, proto-rowreach, proto-p1reach) built from the design TEXT in ~4 min were the round's
  highest-yield kit item: they turned "would this check go red" questions into runs (N0E-6/7/8, P1-1..5, N2-1/4/7).
- The single-owner split by unit left one shared object (C18) reached by two lenses; a lens table keyed by CHECK
  (not by unit) for the check amendments would have avoided it, at the cost of a sixth critic.
- Folding measurement into N3+N4 worked: the constructed-outcome drill found the round's three N4 blockers.
- A repo-wide `scripts/anchor_map.py` landed on origin/main during the round (a5beb9922); the round used its own
  RD/kit/anchor_map.py. Next round: use the repo's.

## Proposed changes
1. Skill §5 (design mode): "When the subject ADDS A ROW to an enumerated table, the coordinator builds at setup (a)
   a ROW prototype (the row + the facts it implies + any ruled mask) and (b) a REACH prototype (the one fact the new
   path needs set on the art), with and without any separate unit the path depends on, and names them in COMMON"
   (r212: 3 of 5 lenses' main instrument; ~4 min).
2. COMMON template: lanecheck's `--deliver` path ABSOLUTE (r212: rc 65 for every critic from a non-RD cwd).
3. learnings §3 / guide critics.md: "a check that shells out reads the tool's rc; a box-dependent tool is resolved
   (timeout_bin.sh's shape)" (r212 N0E-6/P1-3: C18 fail-open on the Mac).
4. Simulate/measurement lens: "a clause keyed on a RE-TIME names what schedules the re-time; drill the design's own
   predicted outcome through the rule's real decider" (r212 N34-1).

## Framework notes
- The coordinator pattern again kept the launcher blind and cheap: one hand-back message for a 5-critic round.
- Prototype-from-text is the coordinator's highest-leverage setup act for design-mode READINESS rounds: it converts
  a design's "would X happen" into a run critics share; it fits any design that adds a row/level/target.
