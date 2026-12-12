# Lane tdfaarch3 report: [ENG-TDFA] architecture note, revision 3 (review r227 fixes)

Lane tdfaarch3 (opus), 2026-12-12. I am a fresh architect; I did not write the note. Branch lane/tdfaarch3 was cut
by the manager from lane/tdfaarch2 at 460f2275f. NO BUILD GO: this lane did architecture text only.

The note is `docs/design/dfa_engine/tdfa_arch.md`. Its STATUS is now "DRAFT rev 3 (r227 fixes)", and it has an
inline "Review r227 outcome" block beside r226's. T stays bc98f6507: src, cli, lib, memfn and tests in this worktree
equal T's (`git diff --stat bc98f6507 HEAD -- src cli lib memfn tests` is empty).

Premise test: `git log -1 --format=%h -- docs/design/dfa_engine/tdfa_arch.md` printed eaf9f6ddd, not 460f2275f.
- eaf9f6ddd is tdfaarch2's WIP commit of rev 2.
- 460f2275f, the branch head the brief names, adds only the tdfaarch2 report and the lane-index line. The diff
  eaf9f6ddd..460f2275f touches those two files only.
- So the note at HEAD is rev 2 as the brief intends. The records do not contradict the brief.

**Method.** I followed the REVISION self-check: before any record a finding cites went into the note, I re-read or
re-ran it at T.
- The code lines: `git show T:`. Every line range r227 cites was checked; all held.
- The counts: C-53..C-58, each with its command.
- The register rows (3, 8, 19, 22, 46, 47) and the roadmap trigger lines: from `git show T:` copies.
- The decision-log sections: D1, D19, D44, D67, D119, D163, D186, D195, D206.
- ARCH-STEP's speed gate, building_blocks.md §8 item 8 and §10.1, eng_compose rev 3.2's line on
  `vm-guest-under-restriction`, and the PR-C/PR-D/PR-K rows.
- The TODAY lines: `build/pcrec` from the tdfaarch2 worktree (src at T), plus python `re` for Q1's example.
- Every remodel's binding list: main's `scripts/anchor_map.py` (b6c37d3ad), run with `--tree` set to this worktree
  (C-52).

Scratch is in `$PCREC_TMPDIR/scratch/tdfaarch3/`.

## Findings applied

One line per r227 id, plus the two r226 PARTLY items, each with the section of the note it landed in.

**Aggregation**
- AGG-1: new site 33, covering:
  - the entry table (`entry_rows[]` and its shapes);
  - `PcrecFinForm`, a narrowed copy of the FINISH acts, mapped by `dfa_match_form`'s ternary and re-derived for
    `match_own`;
  - `comb_finish_at`;
  - the `_match_caps` delegate, which returns a length only.

  Its class is CHAIN->TABLE, handled by RF-7 (the form becomes a FINISH-row datum), plus ROW for the entry rows.
  A-ENTRY was re-read against the entry table. Sections: Site map, Remodels (RF-7), Register (A-ENTRY), Design step.
- AGG-2: site 24 is re-classed as a SIBLING, not a namesake. B3's distance set carries a position through the
  subset construction. Disposition: a PROPOSED noted-deviation row; an unlock ("the end mark re-expressed as group
  0's end tag"); and the invariant becomes three-way, which is a design item. Sections: Site map, Goals (traded),
  Register (proposed rows), General form, Design step.
- AGG-3 (with RULING-5(c)'s decline face): new site 34, D206's `decline-product` rung and its `look-declined` row,
  carry, cell and latch (C-56: 33 lines). Classed SHARED, handled by RF-9 (CONDITIONAL on a build-outcome decline).
  Site 18 now points at it, and PR-C was re-read against this precedent. Sections: Site map, Remodels (RF-9),
  Register (PR-C), rev 3.2 table.
- AGG-4: site 17 names the private machine lists: `prime_pool_emit`'s `machines[]`, `dfa_prime_of`'s role chain,
  and `job_cleanup`. The tagged NFA's home is a design item. RF-8 is CONDITIONAL on the design adding a machine.
  Sections: Site map (17), Remodels (RF-8), Design step.
- AGG-5: site 17 names `CandRow.needs[].mach` (the `CAND_M*` bits, C-55: 33 lines), `cand_path_of`'s built-set
  chain and `always_built[]`. It also says that widening `adfa` changes what `CAND_MA` and `anchored_ok` mean.
  Sections: Site map (17), RF-8, Appendix A.
- AGG-6: D75's elision is named as the zero-tag member of the general form. Site 14 gains a hazard: the fill's gate
  rests on D75's "all dead" premise, which a tagged artifact breaks. A fold unlock with its trigger is added, and the
  tag set's link to the live-capture fact is a design item. Sections: Site map (14), General form, What is deleted,
  Design step.
- AGG-7: new Seams row "DFA build -> engine selection". Its facts up are the declined move and its WHY, sent over
  the existing retry-with-carry channel. If admission is decided before the build, it becomes a fact down.
  Section: Seams.

**Register**
- REGISTER-1: row 19 now has a verdict per walker:
  - `dfa_select` and `pcrec_revend_form`: JOIN on the first emit_dfa.c unit;
  - `fit_walk`: JOINS on the first compile.c unit;
  - entries.c's walker: JOINS with site 33;
  - `iter_retry_rows`: JOINS on site 19;
  - findings.c and req.c: NOT CARRIED.

  Row 46 follows row 19. Section: Register.
- REGISTER-2 (a): A-VERDICT is disposed against its real trigger line. It is CONDITIONAL on [IFACE-PUSH], which
  fires only with a public deny; otherwise NOT CARRIED. Section: Register (roadmap).
- REGISTER-2 (b), closing r226 REGISTER-5 (PARTLY): A-REV is disposed against its real trigger line (roadmap
  §A-REV, "Ride-along triggers"), not the §1 table cell. Verdict: NOT CARRIED (no longer "FLAGGED").
  Section: Register (roadmap).
- REGISTER-3: verdict lines added for:
  - A-KIND: NOT CARRIED (a value move only);
  - A-SKIP: NOT CARRIED;
  - A-FACTS: NOT CARRIED (capture erasure is not an `Nfa.erased` bit at T);
  - A-REC: NOT CARRIED;
  - H-SITES: NOT CARRIED;
  - H-COUNTS: JOINS, by its last clause.

  Section: Register (roadmap).
- REGISTER-4: new or extended verdict lines:
  - row 3: the `--emit-ir` arm in `compile_driver`, NOT CARRIED;
  - row 8: CONDITIONAL, RIDES only with a public deny; a dial does not spend a bit;
  - row 22: NOT CARRIED;
  - row 47: NOT CARRIED unless the design adds a second `MF_D_*` bit;
  - PR-K: NOT CARRIED, with a constraint.

  Section: Register.
- REGISTER-5, closing r226 AGG-3 + SITEMAP-2 (PARTLY): the lowering choice is now RF-6, a remodel that lands first
  (binding row S4481 at compile.c:3315). It is CONDITIONAL only on a design that adds no lowering record. The rev 2
  proposed register row is withdrawn. Sections: Site map (26), Remodels (RF-6), Register (proposed rows).

**Rulings and owner questions**
- RULING-1: D44 item 6 is CROSSED in its first half and RELIED ON in its second (never silently downgrade). It now
  appears in RF-2's kept invariants, Q1, "What is deleted" and the site-20 list. Sections: Requirements read, RF-2,
  Q1, What is deleted.
- RULING-2: D67 Contract (1) is quoted. RF-2 keeps the `!node_why` precedence as an invariant. The unlock is
  reworded to "the captures row's applies NARROWED; `forces_captures` does not retire". Sections: Requirements read,
  RF-2, General form (unlocks).
- RULING-3: D1 is CROSSED in its "VM for captures" part, which D185 and D208 add. 1 already supersede.
  Sections: Requirements read, Q1.
- RULING-4: D195's rule is BACKGROUND in Q2, quoted rather than asked. Sections: Requirements read, Q2.
- RULING-5: Q2 is restated whole: the speed gate's three allowances, main's qualification on
  `vm-guest-under-restriction`, all four D206 rulings with addenda 1, 2 and 4, D186's bar and its EXCEPTION. The
  open parts are (a) `tag-default`, (b) `tag-loss-bar` and (c) `tag-cap-dial`. Section: Open questions (Q2).
- RULING-6: Q1 gives §10.1's slug and piece as recorded, quotes the owner's 2026-11-30 proposal (§8 item 8), and
  makes "what remains" site 20's full list. Section: Q1.
- RULING-7: D163 client 7's (2)-(3) is CROSSED beside addenda 2-3, and is added to the spec-hunk list and "What is
  deleted". Sections: Requirements read, What is deleted, Q1.
- RULING-8: D19 is relied on (registers are stack-local or caller-provided; a design item on site 13). D119's
  addendum is relied on (the timing check is class-pure). Sections: Requirements read, Q2, Standing question 1,
  Design step.
- RULING-9: Q1 and the A-VERDICT row say that route (B) is compatible with the open 2026-11-05 frame (its conditions
  (a) and (b) hold) and does not answer it. Sections: Q1, Register (A-VERDICT).

**Coordinator**
- COORD-1: RF-3's binding list adds S190 (emit_comb.c:533, inside `emit_anchored_match_caps_def`), and S235 and S82
  (inside `emit_attempt`). All were found by anchor_map over RF-3's seven functions. I re-ran every other remodel's
  list:
  - RF-4: 11 of 11;
  - RF-5: 2 of 2;
  - RF-1's `cand_rows[]` range: 25;
  - new units: RF-6 1, RF-7 2, RF-8 4, RF-9 11.

  Sections: Remodels, Commands (C-52).

## Owner questions final text

These are verbatim from the note's "Open questions for the owner".

1. **`dfa-reports-captures`** (CONFIRM; merges rev 1's `captures-in-dfa-target` and `dfa-reports-captures`, r226
   RULING-6, -7; rev 3 adds the records r227 RULING-1, -3, -6, -9 name). The records already answer it; asked to
   confirm. The question: a pattern whose only reason for the VM is its capture groups gets a DFA artifact that
   reports the captures: `RX_ENGINE` stays "dfa" (no third engine value), `RX_NCAPS` > 1, and `--engine=dfa` compiles
   it where tags are admitted (and still refuses it where they are not). The owner's words, verbatim, D208 addendum 1
   (2026-12-10): "So for dfa captures, that wouldn't include backreferences unless the same could be proved? It's a
   slightly different take. It's declared a capture, but because it's able to be described in dfa states, it doesn't
   cause a drop to vm". His answer to `vm-guest-under-restriction` (eng_compose rev 3.2, 2026-12-10), verbatim:
   "Wouldn't we do this anyway? Always try and prove dfa and use it? I see this as just setting a "dfa or fail"
   option, no?" (recorded there: under `--engine=dfa` "a piece with a proved DFA route compiles and one without is
   refused", tag reporting named among the proofs). The predicate side's record of the same target:
   building_blocks.md §10.1's row "the captures-in-DFA target (proposed 2026-11-30, not ruled)", piece
   core/labels/labels-vs-captures, blocks tag-edges and tagged-dfa-registers; the proposal it records, his words
   verbatim (building_blocks.md §8 item 8): "Design it with captures in dfa as a target. Then build/prove captures in
   dfa is in fact buildable". Precedents: D75 (owner-CONFIRMED 2026-08-25) already moved D42.2 for dead groups: "the
   dead group stays DECLARED ... only the engine choice moves"; D185 derives the stamp: `RX_ENGINE "dfa"` iff no
   choice-family record other than ACCEPT and no barrier is reachable, "a later value change is a D80 event". D1's
   "VM for captures" is the part this crosses (APPROACH.md already reads "VM (or tagged-DFA later)"); D44 item 6 is
   the origin of today's refusal: its first half ("REFUSES cleanly", naming `--no-captures`) moves for admitted
   patterns, its second half (never silently downgrade) stays. TODAY (run at T, build/pcrec with src at T):
   `(a|b)c` -> `RX_ENGINE "vm"`, `RX_NCAPS 2`, why "capture group at pattern offset 0"; `(a|b)c --engine=dfa` is
   refused ("this pattern requires captures (on by default); pass --no-captures for a DFA-only artifact, or omit
   --engine=dfa (pattern offset 0)"); `(a){0}b` -> `RX_ENGINE "dfa"`, `RX_NCAPS 2` (D75). 820 of 6,508 patterns go to
   the VM only for their captures (C-38). EXAMPLE (hand-worked, nothing built; the answer checked with python `re`):
   after the feature, `(a|b)c` on "xbc" -> `RX_ENGINE "dfa"`, `RX_NCAPS 2`, match 1..3, group 1 = 1..2, the answer
   PCRE2 gives; `(a|b)c --engine=dfa` compiles. What remains to write (site 20's list): D42.2's sentence and its
   check `tests/codegen/run_vm_identity.sh`; match_api §3.3 and §5; lib/pcrec.h's NCAPS comment; D44 item 6's
   refusal text and `tests/axes/run_axes.sh`'s refusal pattern; D163 addenda 2-3 and client 7's (2)-(3). This
   answers the §10.1 target for PCRE captures; its LABEL half stays the predicate side's (label-tags-runtime). It
   does not answer the open A-VERDICT frame (2026-11-05, "not ruled": every artifact the general matcher, a DFA
   stretch an optimization section); route (B) is compatible with that frame's conditions (a) and (b) (Register,
   A-VERDICT row). LEANING: confirm; the spec hunk says "the engine does not change what is reported".
2. **`tagged-admission-gate`** (restated whole, r227 RULING-4, -5 and the manager's ruling; three OPEN parts, each
   with its own slug: `tag-default`, `tag-loss-bar`, `tag-cap-dial`). The question in plain words: when a captures
   pattern can use the tagged DFA, does it get it by default, by which speed bar is that judged, and does the tag cap
   get a public size dial?
   BACKGROUND (ruled; cited, not asked):
   - D195, the owner's rule of 2026-10-29: "a public deny flag only for a mechanism that can be SLOWER on real input;
     a work-removing change whose risk is a wrong answer gets a test-only lever". So a public `-fno-...` deny only if
     the timing check leaves a slower class; otherwise a test-only lever and no option bit.
   - D186 (TRIAL): a choice change is "a ROW in the declared choice table ... Bar: no regime loses beyond noise; a
     losing regime narrows the row's condition. A trade that cannot be made loss-free is an explicit EXCEPTION the
     owner approves"; addendum 1 A1: "No cost-based departure ships until the cards are measured" (so "only where a
     price says faster" is not open).
   - The speed gate, his words verbatim (2026-11-17, `speed-gate`): "It's closer to "no existing regex should get
     slower" with the caveat that in practice a few percentage on rare forms was ok and a turn off option was
     allowed. Plus, it was fully acceptable if default off". Recorded with three allowances: a few percent on rare
     forms; a turn-off option; default off.
   - The `vm-guest-under-restriction` answer ("Always try and prove dfa and use it?") gives the default's direction;
     the same record carries main's qualification (not his words): "under the default, the run-wide cost choice
     (general form item 8) may still pick the VM where it is cheaper; under the restriction it may not".
   - D206, the shape precedent (U3 moved a population from the VM to a product DFA): (1) one cells budget, every
     overflow declining to today's artifact; (2) a PUBLIC deny `-fno-long-lookaround-dfa`; (3) "The cells budget gets
     a PUBLIC size dial now"; addendum 1 "raise only"; addendum 2 "decide after bench" (no `--tune` cell yet);
     addendum 4 "b": SLOWER also needs the ratio above the bench's same-program noise (p95, about 1.04), the verdict
     rule frozen before the data.
   - D119's addendum: the timing check is class-pure (the tagged capturing artifact against today's capturing VM
     hybrid, never against the `--no-captures` DFA). D158: a declined pattern keeps today's VM hybrid.
   - FREE BITS: 5 public option bits are free at bc98f6507 (59-63; C-42); a public tagged deny would leave 4,
     [IFACE-PUSH]'s hard trigger (register row 8 then rides). A dial is an options field and a CLI option, not a bit.
   OPEN:
   - (a) `tag-default`: default ON (a D186 choice row, the `vm-guest` direction) or default OFF (the speed gate's
     "fully acceptable if default off")? LEANING: on, gated by the timing check; off only if the check finds a loss
     the row cannot narrow and he prefers no exception.
   - (b) `tag-loss-bar`: D186's "no regime loses beyond noise" (with D206 addendum 4's frozen noise floor) or the
     speed gate's "a few percentage on rare forms was ok"? LEANING: D186's bar with the noise floor, frozen before the
     data; a rare-form loss the row cannot narrow comes to him as a D186 EXCEPTION (the speed gate's allowance used
     through that door, not as a standing bar).
   - (c) `tag-cap-dial`: does the tag cap get a PUBLIC raise-only size dial now, as D206 (3) and addendum 1 gave the
     cells budget, or no dial? LEANING: yes, raise-only, mirroring D206 (its `--tune` cell after the bench, as
     addendum 2); no dial if the design's cap turns out structural rather than a size a caller can usefully raise.
   TODAY (run at T, build/pcrec with src at T): `x(a|b)+y` -> `RX_ENGINE "vm"`, `RX_VM_PREFILTER "hybrid"`, why
   "capture group at pattern offset 1"; 714 of the 820 captures-only patterns run the VM with the hybrid prefilter
   (C-38). No tag cap, lever, dial or fact exists (`tag_shape` 0 hits, C-46); D206's dial does
   (`max_lookaround_dfa_cells` in lib/pcrec.h's options, `raise_only_limits[]` in cli/main.c, git grep at T).
   EXAMPLE (hand-worked, nothing built), under the leanings: `x(a|b)+y` gets the tagged DFA by default (`RX_ENGINE
   "dfa"`, `RX_NCAPS 2`). The timing check compares it, class-pure, with today's capturing VM hybrid over the
   captures-only population. No regime slower beyond the noise floor: a test-only lever returns it to today's
   artifact and no option bit is spent. A regime slower that the row cannot narrow: the row narrows, or he approves
   an exception, or a public `-fno-...` deny ships (one of the 5 free bits, leaving 4 and firing [IFACE-PUSH]). A
   pattern whose tag cost exceeds the cap declines to today's VM hybrid with its WHY stamped (D158, site 34); a
   caller raises the cap with the dial (its spelling a design item). LEANING: (a) on, (b) D186's bar with the noise
   floor, (c) a raise-only dial.

## Not applied

None. Every r227 finding held when re-read at T, so the STOP RULE did not trigger. Two small differences from the
critic texts, both applied as corrected:
- AGG-6 cites emit_comb.c:541-551 for the copied fill loop. At T the loop is :534-545; the note cites :534-545.
- RF-9's "meets FIRST" text is the comment at compile.c:1385-1388; the rung row itself is :1396-1403.

## STATE AT HANDOFF

- T: bc98f6507 (unchanged).
- Note: `docs/design/dfa_engine/tdfa_arch.md`, rev 3, on lane/tdfaarch3. The commit is the one that adds this
  report; WIP commits ef09d5666 and b697bb5bd precede it.
- Rulings file `docs/dev/lanes/tdfaarch3_rulings.md`: empty at every checkpoint. Last R-n applied: none.
- Validation: `make -s test-plan-lint` was run before the commit, and `scripts/lanecheck` was run.
- For the manager: the diff-check against r227's table is the next step, then ACCEPTED. The register proposals in
  the note are:
  - the stay-predicate row (site 12, unchanged);
  - one NEW noted-deviation row (B3's end mark, site 24).

  The rev 2 lowering row is withdrawn (it is now RF-6).
- OWED: none.
