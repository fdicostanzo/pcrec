# u3bdplan: U3 steps 3d-B and 3d-D re-planned on restart theory REVISION 2 (checkers.md REVISION 12.3)

Lane u3bdplan (opus, design only, no compiler code), 2026-12-10. Branch lane/u3bdplan, base main 48a6e374d.
Deliverable: `docs/design/checkers.md` REVISION 12.3 (header section, status line, step 3d's units table rows
for 3d-B and 3d-D, the 3d-B and 3d-D units rewritten, an open-questions block); evidence
`docs/dev/lanes/u3bdplan_evidence/` (README there). Rulings file `u3bdplan_rulings.md`: empty at every read
(launch, before each commit, before this report).

## Summary

- 3d-B: every restart 3d-B admits is ONE ADMIT row of restart theory REVISION 2, named per site in a census of
  every restart site and every reader of what a restart writes on today's main (the theory's own `rssites.py`,
  38 rows, GREEN on this tree, plus the 3d-B-specific sites by grep). Admitted: five landing kinds on three rows
  (`run-pinned-bounded`, `run-pinned`, `handoff-reentry`): KEEP at a no-move landing (`no move`); FRESH at a moved
  candidate landing, at the bounded fall-back and at the handoff re-entry's move, either sign of K (`move, FRESH,
  accept read` by EN, which `s0-fresh` implies); the NOMATCH misses (`NOMATCH landing`). Not admitted: the hat
  rows (HAT_RESEED keeps `primed`: a premise), the offset-set pair (unreachable: WINDOW_RESEED, a cost row).
  Parked rows unchanged and NOT gated (RS-1). Scope (RS-2): holds by the admission's own `primed` conjunct (the
  erased hybrid prefilter is never primed). `landing` precondition (RS-3): vacuous (RECOVER `landing` is
  declined on primed machines). K182 class: guarded structurally (K182's helper) AND by the fact (a no-move
  FRESH on an `s0-fresh` machine writes the state it replaces), so a primed K182 plant is answer-equivalent.
  Movers: NOT empty (the 1-in-400 smoke sample has 2 of 16; the six 3d-B bench cells all move to `handoff`,
  fact HOLDS); the full census C-1 is OWED (queued).
- 3d-D: RS-3's read set stated first (`landing_position` is initialised to the handoff position and the elided
  store would write the same value; later blocks untouched); ADMIT's elision row named; restricted to route-DFA
  scans (scope). Its one cell, `lka-pos` x1.32 -> x1.13, stays ABOVE the acceptance's floor x1.044 either way,
  so the leaning is DEFER (open question `3dD-defer`). Its drill F-8 and its census columns are OWED (queued).
- Drills RUN: F-7 (3d-B on today's tree, reseed through 3d-A's walk): named witnesses 0 wrong over 10,023 first
  matches and 5,680 moved landings; the red-on-defect control (fact-FAILS hazard rows, admission removed) red on
  every row (348 first-match, 449 find-all wrong). Seven open questions.

## 3d-B

The design text is checkers.md "3d-B" (REVISION 12.3). What changed against 12.2 (git 48a6e374d):
1. The rule of record is ADMIT (restart theory §3.3); 3d-B claims nothing ADMIT does not prove.
2. A site census table: every NEXT row, the entry, `pf_close`'s minw exit and landing store, the new replay,
   the VM attempt re-entry, the hybrid's prefilter handoff, the entry relocates; each with its line on today's
   main, what it writes or reads, 3d-B's verdict and its ADMIT row (or OUT/declined with the reason).
3. The scope column (RS-2): the admission's `primed` conjunct keeps 3d-B inside P0 (census C-1 checks: no `vm`
   artifact is primed, no non-primed artifact changes under the admission plant).
4. The `landing` precondition (RS-3): vacuous on 3d-B's population.
5. The K182 class guarded twice; the consequence for checks (primed K182 plant answer-equivalent; the answer
   witnesses stay seeded; primed instance held by the card's REACH and the text check).
6. Theorem 1 (b) with EN needs G only, not Dom: so K < 0 needs nothing beyond the row's own guarantee.
7. Plants keep 12.2's list, each now named by the ADMIT row it kills; one change: B-8's landing witness is
   served by `handoff`, not `run-pinned`, on today's tree, so S-NEW-13's witness must be found from C-1 or the
   row FAILS AS UNREACHED (`pinned-reach`).
8. Refactors first, each answer- and byte-identical (R-1 one predicate, R-2 the fact unread with product_check's
   letter, R-3 the replay helper, R-4 the reseed cell helper); the decline split is NOT a refactor.
9. Cost/benefit: six of sixteen SLOWER cells (largest x20), all six served by `handoff` after the admission (RUN).

Answer-identity claim: on every admitted artifact the scan's answer equals the plain scan's (ADMIT, PROVED in the
theory; its bounded check 0 admit-UNSOUND over 9.99 billion admitted instances and the executed-C verdict over
15,328 patterns, §5.11), checked at the build by the three-way oracle on the lever arm, `make test`,
`make test-axes`, the token fuzz on the bench's primed cells, and the reaching drill below.

## 3d-D

checkers.md "3d-D" (REVISION 12.3). Changes against 12.2: RS-3's read set first (what the block reads and writes,
four side effects; RECOVER `landing`'s read set and why the elided store is the held value); ADMIT's elision row
named, with the minw exit argued by premise (m); the CT_CAND restriction restated as cost, not soundness (theory
§3.4); the scope decision (route-DFA only; S-NEW-14 kills a dropped conjunct); cost/benefit in bench terms (the
one cell stays above the floor: DEFER proposed); refactor R-5 (one label site). Answer-identity claim: the
elision is a KEEP with three side effects each shown answer-free; checked by F-8 (OWED) and at the build by the
identity sweep's declared-list rule.

## ADMIT mapping

| site (today's main) | unit | ADMIT row | verdict |
|---|---|---|---|
| `run-pinned-bounded` candidate landing (`pf_emit_ofs_land`, emit_dfa.c:8629) | 3d-B | `no move` / `move, FRESH, accept read` (EN) | ADMITTED |
| `run-pinned-bounded` fall-back at n - 1 (8692-8695) | 3d-B | `move, FRESH, accept read` (EN) | ADMITTED |
| `run-pinned` landing and miss (8671) | 3d-B | `no move` / `move, FRESH, accept read`; `NOMATCH landing` | ADMITTED |
| `offset-set[-bounded]` (8671, 8691) | 3d-B | the same rows (shared text) | unreachable (WINDOW_RESEED) |
| `handoff-reentry` move and re-ask miss (`emit_req_landmark_move`, 8769) | 3d-B | `move, FRESH, accept read` (EN), K >= 0 and K < 0; `NOMATCH landing` | ADMITTED |
| DFA hat rows (11713, 11721) | 3d-B | - | declined (HAT_RESEED, a premise) |
| memchr / byte-class families (11737-11756) | 3d-B | `parked` | unchanged, not gated (RS-1) |
| the replayed top accept after a moved landing | 3d-B | "accept read" (Lemmas O1, O2) | new |
| `pf_close` minw exit (7466) | 3d-B, 3d-D | premise (m) | unchanged |
| `pf_close` landing store (7477) / RECOVER `landing` (init 15010) | 3d-B, 3d-D | precondition `landing` | 3d-B: vacuous; 3d-D: argued (held value) |
| VM attempt re-entry (8806, 8825), hybrid prefilter handoff (15219) | both | out of scope (erased) | unchanged; 3d-D excluded on hybrids |
| FIRST `handoff` entry (11619-11644) | 3d-D | `the entry`; `eliding a NEXT block (3d-D)` | ADMITTED (route DFA only) |

## Evidence

All under `docs/dev/lanes/u3bdplan_evidence/` (README). RUN in this lane:
- `rssites.py` on this tree: 38 rows, `== rssites VERDICT GREEN` (`sites_today.md`).
- `needs_seed_grep.txt`: 23 lines, the same four readers as 12.2 at today's lines.
- F-7 inline (`drillB_inline/`): gW 3 fact-HOLDS witnesses x 3 landing models: 0 wrong (10,023 first matches;
  5,680 moved landings; 530 fall-backs; 1,676 replays); controls red on 2 rows (33 wrong). gF (FORCE=1): red on
  every row (hand 4/4, pin 3/4, pinb 3/4; 348 first-match, 449 find-all wrong). Command:
  `drill4.sh OUT gW && FORCE=1 drill4.sh OUT gF` (N = 3000, nice 19).
- `cells_inline.tsv`: the six 3d-B cells' plain artifacts primed, fact HOLDS, NEXT -> `handoff`
  (K 0, -32, -2, 0, 0, 0); whole forms take `rev-end` (no handoff). `lka-pos` (3d-D's cell): `run-pinned-bounded`,
  not primed, unchanged by the plant.
- `census_smoke_1in400.tsv`: 16 patterns; 2 3d-B movers (`(?<!ab?)x`, `(?<=foo)bar`, fact HOLDS, K 0), 0
  fact-FAILS changes, 0 non-primed changes; 1 default 3d-D candidate (a `vm` hybrid, excluded by scope).
- `fresh_fact2.py` validated on today's tables: FAILS on c1, c2, w5 (F-4's hazards); HOLDS on f6 and
  `(?<=ab)c[de]f`.
QUEUED (OWED): `200-u3bdplan-census` (C-1, 6,156 patterns), `200-u3bdplan-drillB` (F-7's g5 + g4 + gW + gF and
`cells.sh`), `200-u3bdplan-drillD` (F-8, 47 rows x 2 arms + composed). Each figure is read by
`python3 -I docs/dev/lanes/u3bdplan_evidence/scripts/summarize.py $PCREC_TMPDIR/scratch/u3bdplan`; the pass rules
are fixed in checkers.md before the data. Standing questions (docs/design/CLAUDE.md) for this revision: unchanged
from 12.2's step-3d paragraph (measurement regime: the bench of record; independent control: libpcre2, the
red-on-defect controls, the census read against the plant and the fact walk, independent code; what moves: lever
artifacts only for 3d-B, a declared default list for 3d-D).

## Open questions

Seven, in checkers.md's block "3d-B / 3d-D: open questions for the manager (REVISION 12.3)", each with a leaning:
`3dD-defer` (defer 3d-D: its cell stays above the floor), `walk-short-move` (not now, sized by C-1), `pinned-reach`
(build the primed run-pinned path anyway, plant fails as unreached), `hybrid-3dD` (route-DFA only), `seeded-k-neg`
(a plan row, not U3), `refactors-first` (R-1..R-4 first), `recheck-size` (a light round after the figures).

## STATE AT HANDOFF

STATE: delivered, validation partly OWED. Design text complete; RUN evidence committed. OWED: the three queue jobs
`200-u3bdplan-census`, `200-u3bdplan-drillB`, `200-u3bdplan-drillD` (pending behind `200-main-s3909tri-test` at
handoff); completion lines `== census DONE 6156`, `== drillB DONE`, `== drillD DONE 47` in each job's log; outputs
in `$PCREC_TMPDIR/scratch/u3bdplan/` (`census.tsv`, `drillB/`, `cells.tsv`, `drillD/gD.out`). To finish: run
`summarize.py` on that directory, replace each "OWED (queue job ...)" phrase in checkers.md 3d-B/3d-D with the
figure its named line prints, copy the outputs into the evidence dir, and check the fixed rules (3d-B: 0 wrong on
fact-HOLDS rows, gF red on every row, no `vm` change; 3d-D: KEEP 0 wrong, SKIP red on a composed row). The
admission plant build lives in scratch (`plant/`, rebuilt by `mkplant.sh`). Last rulings entry applied: none (the
rulings file was empty).
