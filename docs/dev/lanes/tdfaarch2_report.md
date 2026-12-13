# Lane tdfaarch2 report: [ENG-TDFA] architecture note, revision 2 (review r226 fixes)

Lane tdfaarch2 (opus), 2026-12-12. A fresh architect, not the note's writer. Branch lane/tdfaarch2, cut by the
manager from lane/tdfaarch 921b5eab8. NO BUILD GO: this lane did architecture only. The note is
`docs/design/dfa_engine/tdfa_arch.md`, now STATUS "DRAFT rev 2 (r226 fixes)" with an inline "Review r226 outcome"
block. T stays bc98f6507: after T, main moved only plan.md and review files, and src/cli/lib/memfn in this worktree
equal T's.

Method (the pcrec-architect skill's REVISION self-check). Before any record a finding cites went into the note, I
re-ran or re-read it at T:
- the greps, at T, with `git grep`;
- the code lines, by `git show T:`;
- the sabotage rows, by reading each cited file's `SAB_FILE`/`SAB_BEFORE`, and by anchor location with
  `scripts/anchor_map.py` over line ranges (command C-51);
- the decision-log entries and owner quotes;
- the probes, on a `build/pcrec` built in this worktree (`make -j16` under `scripts/boxlock run`, rc 0).

The census (C-38) was not re-run: it is carried from rev 1, and r226 reproduced every C-n count. Scratch work is in
`$PCREC_TMPDIR/scratch/tdfaarch2/`.

## Findings applied

One line per r226 id, with where it landed in the note.

**Site map**
- SITEMAP-1 + AGG-8: site 14 widened to include emit_comb.c's `emit_anchored_match_caps_def` fill and the
  `_match_caps` copies (C-44). RF-3 now covers that fill.
- SITEMAP-6 (SUSPECTED): new site 25, compound. AS-IS CONDITIONAL, by code read: the pad and the coverage check read
  part `ncaps`, and `a1_attempt_all`'s `fit.chosen == ENGM_DFA` is the conjunct. One witness goes to the design step.
- AGG-3 + SITEMAP-2: new site 26, the lowering ternary chain in compile.c, classed CHAIN->TABLE. It is a proposed
  register row (the lowering choice as declared rows) and a design item, "who selects the tagged lowering".
- SITEMAP-3: site 6's commands now take the union of switch and test spellings (new C-8c, 22 hits); known.c and
  lmwalk.c are named.
- AGG-4 + SITEMAP-5: new site 28 gives homes in limits.def, axes.def / harness_levers.def and facts.def (`tag_shape`).
  The lever is CONDITIONAL on the gate CONFIRM. D46 decides that a stamp and a lever exist.
- AGG-1: new site 29 covers `site_kinds[]`, the bool `finish_vm` narrowing and `pcrec_cand_finisher_dfa` with its
  readers (C-47). The Seams kit row is restated: a VALUE moves, no new fact, and the DELEG_STAY/EDGE sites are named
  at site 12. The appendix grep was re-run over emit_dfa.c (C-40: 50 lines).
- AGG-1 (second half) + SITEMAP-7: new "Stage 1's route" paragraph under Requirements. It takes route (B), a DFA
  artifact with a tagged FINISH, from D208 add. 1, the vm-guest answer and D185. Site 17 lists all ten `Dfa` fields
  and the 13 build sites, with `adfa` as the precedent.
- AGG-2: new site 30, the hand vocabulary, AS-IS. The general form is reworded so that CAPTURES is FINISH output, not
  a hand.
- AGG-5: new site 31 (`clo_accept`'s CERTAIN arm, `acc_admit[]`, `adist`) and new first unit RF-5, payload members as
  declared rows, CONDITIONAL on site 9's payload branch.
- AGG-7: new site 27 counts the `fit.chosen` readers (C-41: 41 lines, 23 code). 16 are classed as holding and 7 as
  reading "no live captures", and each of the 7 is mapped to a site. The `--emit-ir` refusal joins RF-2, and register
  row 2 is re-argued.
- AGG-6: the Seams text round trip for NFA->DFA is now "NO at T", confirmed by probe. The other rows say "no listing
  today", and the listing is an unlock with a trigger.
- SITEMAP-4: new site 32, the TESTS row (C-50: 19 files; floor j feeds the timing gate).

**Register**
- REGISTER-1: rows 30, 6a and PR-I are disposed naming emit_dfa.c:8849. RF-1 converts only the read and keeps the
  `req_handoff_vm` write.
- REGISTER-2: a full NOTED sweep (6c, 29-32, 49-51). Row 6c is disposed.
- REGISTER-3: rows 5, 6b, 9, 10, 21 and 46 each get a verdict line.
- REGISTER-4: checkers_arch PR-1, PR-2 and PR-3 (PR-3 flagged CONDITIONAL, the likeliest to fire) and eng_compose
  PR-B, PR-E, PR-F and PR-I get verdicts.
- REGISTER-5: a new roadmap table covers A-VERDICT, A-SEAM, A-DFATOP, A-ENTRY, A-REV (FLAGGED for the manager:
  "any DFA-walk change"), A-ISL (HELD), H-LADDER, H-FLAGS and H-ABI.
- REGISTER-6 + FIRSTUNIT-5: RF-1 and register row 1 are now CONDITIONAL on design question 3 choosing a FINISH row.
- REGISTER-7: the trie row is withdrawn and folded into site 4 (a WIDEN; D9's addendum is a decision-log matter). The
  stay row is CONDITIONAL, and a status column is added.
- REGISTER-8: NOTED (a confirmation); the row-1 drift line also names the off-function C-21 lines.

**Remodels**
- FIRSTUNIT-1: RF-1 lists its binding rows by anchor location, with each row file re-read. The `cand_rows[]` count is
  25, re-run (C-51). The same-function rows are listed as re-run.
- FIRSTUNIT-2: RF-3 adds S3031, S1135, S1144 and S221.
- FIRSTUNIT-3: RF-3 states the three byte shapes and takes the parameterised writer (byte identity). The order is RF-3
  before RF-1 (both edit :1921). This is corrected for D207: a normalising writer is a program-only byte move, not an
  abi bump.
- FIRSTUNIT-4: RF-2 states the liveness divergence and is now a diagnostic mover, with a spec hunk and a
  `REFUSAL_PATTERN` re-read. The witness is a PLAN item in the design list.
- FIRSTUNIT-6: RF-4 has its own rows at T: 11 inside the four copier ranges (C-51), and per-file counts of dfamemo.c 8,
  minimize.c 8, scanedge.c 15 and emit_dfa.c 281. PR-4's dfamemo.c sentence is flagged for correction.

**Rulings**
- RULING-1 + RULING-9: owner question 2 is now a CONFIRM in D186/D206 shape. It quotes the speed-gate words verbatim,
  from ARCH-STEP.md's 2026-11-17 record.
- RULING-2: the free bits are 5 (C-42: 59-63, with 55 the kit's), in the D195 line, register row 15 and question 2.
- RULING-3: the D-row list is re-glossed: D46 decides row 7a, D158 binds sites 17/18/28, D185 is cited for the stamp,
  D186 for the bar and D206 as the precedent.
- RULING-4: the D208 line quotes the third sentence. Sites 3/5/23 and the general form name both tag-set writers, and
  [GROUP-DEMAND] is added as a sibling.
- RULING-5: a new rev 3.2 mapping table (S16, S35, S7, S22, P-66, questions 3, 8 and 11). PR-C and PR-D are marked as
  departures.
- RULING-6 + RULING-7: the two questions are merged into one CONFIRM `dfa-reports-captures`, citing D75, D185, D208
  add. 1 and vm-guest. The §10.1 predicate half is stated.
- RULING-8: a SCOPE header sentence. label-tags-runtime is OUT for PCRE captures, with the dependency stated and D193
  addendum 6.
- RULING-10: D193 (and its unlock), D75 and D163 addenda 2-3 are added or re-classed as CROSSED.

## Owner questions as reshaped

1. `dfa-reports-captures` (CONFIRM; merges rev 1's `captures-in-dfa-target` and `dfa-reports-captures`).
   - The question: a captures-only pattern gets a DFA artifact that reports its captures (`RX_ENGINE "dfa"`,
     `RX_NCAPS` > 1), and `--engine=dfa` compiles it where tags are admitted.
   - Records quoted: D208 addendum 1, verbatim; the vm-guest-under-restriction answer, verbatim. Records cited: D75
     (precedent) and D185 (the derived stamp).
   - TODAY, run at T: `(a|b)c` is `vm`; under `--engine=dfa` it is refused; `(a){0}b` is `dfa` with `RX_NCAPS 2`.
   - EXAMPLE: hand-worked.
   - LEANING: confirm.
2. `tagged-admission-gate` (CONFIRM in D186/D206 shape).
   - The question: admitted patterns take the tagged DFA by default, as a D186 choice row; a losing regime narrows the
     row; a public deny comes only if a slower class cannot be narrowed (D206 shape), otherwise a test lever; an owner
     exception comes only for a loss the row cannot narrow.
   - Records: the owner's speed-gate words, verbatim; D186 and its addendum A1; D206; vm-guest.
   - Free bits: 5 at bc98f6507. A public deny would leave 4, which is [IFACE-PUSH]'s hard trigger.
   - TODAY, run at T: `x(a|b)+y` is `vm` hybrid. EXAMPLE: hand-worked.
   - LEANING: confirm.

## Not applied

None of the r226 findings was false when re-run at T. Three are applied with a stated difference:

- FIRSTUNIT-3's "abi bump + identity re-pin (D76/D94)" for a normalising success writer is superseded by D207
  (2026-12-09). Under D207 an abi step marks the interface, not the program text, so the note reads it as a
  program-only byte move with a (B) re-pin. Command: `git show bc98f6507:docs/dev/decisions.md | sed -n '/^## D207/,/^## D208/p'`.
- FIRSTUNIT-6's "13 rows inside the four copier functions": my re-run of the same ranges prints 11 rows (S215, S3599,
  S3797, S3844, S3864, S3865, S3870, S3872, S3905, S3934, S4480). Command: `python3 -I scripts/anchor_map.py --tree
  <wt> src/ir/dfa.c:2890-2999 src/opt/minimize.c:135-247 src/opt/scanedge.c:657-901 src/opt/dfamemo.c:186-208
  src/opt/dfamemo.c:457-596 | cut -f1 | sort -u | wc -l` gives 11. The note uses 11. On whole-file counts, minimize.c
  has 8 files naming the path (`git grep -l src/opt/minimize.c bc98f6507 -- tests/mech/sabotages | wc -l`), where the
  finding says 7, and emit_dfa.c has 281 where it says 264. The finding counted SAB_FILE-first files; I counted files
  naming the path. The note states its own command.
- AGG-1's "49 hits" for emit_dfa.c: my C-40 (`DELEG_[A-Z_]+|MF_H_|MF_SK_`) gives 50. The note states its own pattern
  and count.

## Observation for the manager (not this feature's)

`build/pcrec -p rx --emit-ir --pattern 'abc'`, run at T, is refused with "... compiles to the DFA engine because every
capture slot it promises is permanently UNSET (a zero-count repeat, reached only through a call)". `abc` promises no
capture slot, so the explanation is wrong for every capture-free DFA pattern. Its source is compile.c:3582-3598. This
is wording tier under D26. RF-2 moves this text anyway (the note's site 27); it is reported here in case the manager
wants it as a K row.

## STATE AT HANDOFF

- T = bc98f65072a31d2ec4bcd9e09cb3574f0ba28e5b (unchanged).
- Branch lane/tdfaarch2. The note's WIP commit is eaf9f6ddd; the report and index line are in the delivery commit that
  follows it.
- Rulings file: empty at every checkpoint, so the last R-n applied is none.
- `make -s test-plan-lint` was run in the worktree before committing.
- No jobs queued.
- OWED: none.
