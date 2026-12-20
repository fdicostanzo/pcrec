# Lane spansdes4 — spans_design.md rev 3 (review r262 fixes)

Branch `lane/spansdes4`, cut at bee68378c. This lane changed design text only: no kit or pcrec code landed. The
prototypes live in `/var/tmp/pcrec-claude/scratch/spansdes4/` (they are not committed). Their diff and small outputs
are in `spansdes4_evidence/`.

## Summary

`docs/design/memfn/spans_design.md` is now rev 3. It answers every FIX-NOW of r262 as the manager ruled it: F61-F65,
F67, F69-F74, F76, F78-F81 and F83. It also covers the DOC items F68, F75, F82 and F31's nits. F66 is noted as
SUSPECTED, and its check is booked.

Neither stop-rule item was impossible:
- **F64** is met by the renderable set. PAIR-r has its own pick, `FF_PAIR_SHOT`, which keys the new pair renderer
  rows. `SF_WINDOW_STOP` is withdrawn, the PAIR row is unchanged, and no Departure is needed.
- **F76** is met by DIS-3's home: one named constant labelled UNMEASURED, plus a cited `LIMIT_ALLOWLIST` entry. There
  is no limits.def row and no limits.md hunk.

U3's text was re-prototyped on top of r262's text prototype, adding the F62 admission:
- 116 movers (20 c-default + 96 c-vm), all answer-identical.
- All 116 compile STANDALONE (`gcc-16 -c`, no driver) at both BASE and the prototype.
- The deny `--memfn=no-fd-scope-vmspan` equals BASE at the byte base: 0 movers on every artifact stream. The one
  difference is the dumps `--list-axes` row (the declared new deny row).
- utf8 base: also 0 movers on every artifact stream, with the same one dumps difference.

U1 is NOT cleared. Main has ruled that the owner's go re-attaches once r263 confirms F40-F46 and F76.

## Premise test

Both premises were run first, and both REPRODUCED:
- **F76** (`spansdes4_evidence/premise/f76_premise.out`): rev 2's cap paragraph and its DIS-3 table row called the cap
  "a `limits.def` ROW" with a limits.md hunk. DIS-3 (D211) says it is a named constant with an allowlist entry, not a
  caller-listed `limits.def` row. The two contradict each other.
- **F61** (`spansdes4_evidence/premise/f61_premise.out`):
  - rev 2's lane prototype emits `memchr` in VM span artifacts with no `#include <string.h>`, and `gcc-16 -c`
    STANDALONE fails (implicit declaration).
  - The rev 2 driver hid this because it included headers ahead of the artifact.
  - r262's text prototype, which records the art fact and has the prologue writer, compiles standalone.

## Finding map F61-F83 and rulings

Each entry gives the finding, then where rev 3 answers it.

**F61** (FIX-NOW): every libc-calling arm records its art facts.
- U3 (renderer rows, the KIT block) names pcrec's VM-path include writer: OC-13's prologue line in
  `pcrec_emit_prologue`.
- U5 names the DFA-path writer: the target-headers mark `pcrec_memfn_target_headers`, with `pcrec_memfn_art_end`'s
  assertion re-stated.
- Measurement plan §2: every mover is compiled standalone.

**F62** (FIX-NOW, RULED; Q-9 RULED): KS2's K-vmspan admits only a site that states no counter and none of
`result_decl`, `on_miss`, `note` or `moved`.
- The paragraph "THE ADMISSION OF A SITE THAT STATES A COUNTER" quotes the ruling. Its mechanism is `fd_scope(s, def)`.
  On ADVANCE, count, result_decl and on_miss become MF_PH_DEFINE. This is a meaning step folded into MF_SITE_ABI 34,
  with its readers listed by grep (0 literal pins).
- The G2 admission-refusal witnesses are set out per hook.
- Prototyped in `u3/f62_unit.out`:
  - count=1 walks `generic` (`k_++`);
  - count=0 renders `memchr`;
  - the hook-ignored plant refuses.

**F63** (FIX-NOW): U4's regime fact calls `mass_facts(q, rate, X)` on both branches, with the composer's rate
`kit_byte_rate`. It has a PAIR-r reach witness (`"[^"\n]*"` at `--engine=vm --analysis`) and a PAIR_NEVER-shaped
control.

**F64** (FIX-NOW, RULED): PAIR is narrowed by the renderable set.
- `FF_PAIR_SHOT` keys `RB_ADV_PAIR`/`RB_ST_PAIR`. `SF_WINDOW_STOP` is withdrawn. The PAIR row and its denylessness are
  unchanged.
- Its costs: `ff_name`, `wf_wsearch`, `wf_support` and the REN_PICK assert. It is not an MF_SITE_ABI event, and it adds
  one finder_history line.
- "Departures" has a KEPT bullet saying no Departure is argued.
- Re-swept; numbers below.

**F65** (FIX-NOW): PAIR's nofact `SF_REVERSE` is dropped, and rev 2's F29 prototype line is withdrawn. U6c's plant now
witnesses the real reverse hazard: a forward form (D1 or PAIR-r) on a reverse site.

**F66** (SUSPECTED): the ARM IDENTITY bullet at `find_pair_arm` is corrected. Its check is booked at U4's GATE:
- (a) Table E is unchanged with and without `--analysis`;
- (b) the arm pin.

**F67** (FIX-NOW): `word_mask_text` generalises only `mfind_mask`'s SWAR branch, leaving the SIMD branch untouched.
- "No second spelling" is scoped to the SWAR mask.
- The lever is `pcrec-harness --harness=mfind`, and there is no `--memfn-lever=mfind`.
- Three hashes are named.

**F68** (DOC): the support rows are in the table's shape. The ADVANCE reading is stated once.

**F69** (FIX-NOW): U3 PLANTS (1)-(14). Each has a net that can fail: MEMFN_CLASS DIFFER, a two-sided G2 pin, two new G2
refusal cases, the deny sweep, G2/oracle, `adv-bound`, standalone compile plus the art_end assertion, or counted G2
cases. Plant 11 is dropped as an equivalent mutant.

**F70** (FIX-NOW): U3 PCREC:
- `n` at stride 1 only;
- `MF_INC_STDLIB_H` plus its includes_c.def row are booked (Q-5);
- the evidence rests on r262's TEXT prototype plus F62, not on rev 2's lane prototype (N9 restated).

**F71** (FIX-NOW): U4 CELLS: qs is the one timed cell. slp and at are NO CELL REACHED (slp's EXIT is 250 bytes, at's is
6 bytes), and no composer cells are named.

**F72** (FIX-NOW): U3 short-regime cells are named with their engines: `(?m)^.*$` at the default engine and `[^\n]*\n`
at `--engine=vm` (`u3/short_cells.out`). The Measurement plan's REGIMES line is updated to match.

**F73** (FIX-NOW): Measurement plan, "THE REDUCER CONTRACT":
- one run count: five runs, two metric rows each, keyed by (cell, metric);
- the import is `cell_outcome`, behind a new `__main__` guard (there is no `rule1`);
- `--answers` is read and mandatory;
- drill rows d1-d6.

**F74** (FIX-NOW): U4 PLANTS: the uniform-mass plant's witness is byte mode at `--engine=vm` with no `--analysis`
(`"[^"\n]*"` or `[^@ ]+@x`, counted by MF_TRACE). The `-e utf8` witness is withdrawn.

**F75** (DOC): `S-seed` is inserted between S192 and S-step, both in the slot STAY intro and in U2.

**F76** (FIX-NOW, RULED, U1-blocking):
- The cap is ONE `#define PCREC_STAY_SKIP_CAP 4` in emit_dfa.c, labelled UNMEASURED, with a cited `LIMIT_ALLOWLIST`
  entry in `limits_check.sh`.
- No limits.def row, no limits.md hunk, nothing in `--list-limits`, and no D80 spec hunk.
- DIS-3 is quoted in full. The U1 block, U1 GATE, the DIS-3 rulings row and standing question 3 are all fixed.

**F77** (RULED; settled by main, kit d3e03226d): H9 and U6b. U6b's OFF arm is the two-tree arm A. The reason is quoted
from memfn/CLAUDE.md's new deny rule (D195's caller-effect rule). Rev 2's "each is today" was false for U6b and is
replaced.

**F78** (FIX-NOW; U6c stays NOT READY):
- U6c: D1 widens into PRIME BY SHAPE on reverse priming's forward sync. Its reach is SUSPECTED until U6a's census, so
  "V1-r only" is false.
- `fd-scope-prime` is CALLER-FACING where (i) reaches.
- K-stayfwd and K-prime get their columns. KS2 lists what each key turns off.

**F79** (FIX-NOW): Register row 49 is NOT CARRIED and NOT MET.

**F80** (FIX-NOW): SP-1 is "one stop predicate for every state with an in-loop action". SP-3 is "one find describer for
set terms". Both are PROPOSED, OPEN and NOT MET. H3 states SP-1's trigger as the note's.

**F81** (FIX-NOW): UNLOCKS U-b, U-d and U-e are restated, along with Q-2/Q-4:
- the owner's exception is carried by main (Q-M2);
- U-e is triggered by a D197 WIN plus the owner's go.

**F82** (DOC): RULINGS READ: main's rulings are named Q-M1/Q-M2/R3, and every former R1/R2 cite is renamed. Q-8 is
marked RULED, and its F47 mis-cite is corrected.

**F83** (FIX-NOW): the denies are `fd-pair-r`/`fd-v1-r` (the rows table, "THE DENY NAMES", H9, Q-7 and U4).

**F31 nits** (DOC): U6b PLANTS:
- (a) is exact only under ASan;
- (b) is caught: 23 failing cases;
- (c) "the one pattern" holds only for r260's shape;
- (d) "off by one" means the bound's definition; a loop-test-only edit is not caught.

**r260's U1 fixes**, verified by this lane (not by a critic; r263 checks them first):

- **F40**, present: "THE STAY ROWS' GATE CONTRACT (r260 F40)". This is `FD_SERVES_STAY` = COMMON plus MF_ANY on the
  ADVANCE hooks, `use_none`.
- **F41**, present: REFUSALS in two homes (window sites skip `site_check`). The `nterm != stride` tautology is removed,
  and `count_by_caller` is a site fact.
- **F42**, present: reach_equal's `--map` cannot declare a born row, so the U1 GATE uses `--born`.
- **F44**, present: under the same REFUSALS paragraph, the writer list and the refusal order.
- **F45**, present: the RIDE-ALONG names the four sites. The emit_dfa.c test is LEFT with its reason (byte-identical).
- **F46**, present: MEMORY (F46) gives the figures and one `mf_rows` per machine.

## Text prototype re-run

The tree is r262's text prototype plus the F62 admission, and it builds clean (`nice make -j2 CC=gcc-16`). The diff
against r262's tproto is `spansdes4_evidence/rev3_proto_vs_r262_tproto.diff`; it also carries the U4 variants under
`#ifdef`.

**U3 movers**, emit_sweep BASE (r262 base) against the prototype (`u3/sweep_default.summary`, `u3/movers_default.txt`):
- byte base: c-default 20, c-vm 96, every other stream 0.
- `u3/movers_check.out`: movers=116, answered_same=116, standalone_ok base=116 p3=116. VERDICT PASS.
- This is the same mover set as r262's.

**Deny `--memfn=no-fd-scope-vmspan` against BASE:**
- byte base (`u3/sweep_deny_byte.summary`): 0 movers on all 9 argv streams and on composition. The dumps stream has 1
  mover, `--list-axes` adding the new `fd-scope-vmspan` row (declared; the rc=1 is that row).
- utf8 base (`u3/sweep_deny_utf8.summary`): the same result. 0 movers on all argv streams and on composition; the
  dumps stream has 1 mover, the same declared `--list-axes` row.

**F62 unit** (`u3/f62_unit.out`): see the F62 entry above.

**F72 cells** (`u3/short_cells.out`): `(?m)^.*$` moves at the default engine. `[^\n]*x`, `a[^\n]*b`, `[^\n]*\n`, `.*=.*`
and `^.*$` move only at `--engine=vm`. All p3 artifacts compile standalone (rc 0).

**F64 narrowing sweep** (byte base; `u4/`). The prototype is under `-DPROTO_U4_NEWPICK`: FF_PAIR_SHOT, with the new
RB_ST_PAIR row keyed on it.
- Narrowing, p3 against p4 (`u4/sweep_newpick.summary`): 0 movers on every stream (r262's result was also 0).
- Hazard control, p3 against p4h, the same row keyed `FF_PAIR` (= rev 2's un-narrowed shape), from
  `u4/sweep_hazard.summary`:
  - c-default: 241 movers, +26 asymmetric;
  - c-vm: 594 movers, +377 asymmetric (the stand-in arm refuses);
  - facts: 174 movers;
  - composition: 0.
  The narrowing sweep can therefore fail.
  `u4/smoke.out` already shows the hazard moving `[ab]cd`, `foo|bar` and `[Qq]uit` at vm, and refusing `ab|cd`.
- Reach control, p4 against p4n, where PAIR never holds: 143 movers on c-default and 143 on facts
  (`u4/sweep_reach_pairnever.summary`). This equals r262's 143, so the 0 above is not blind.

## What changed in the design

The design's own REVISION 3 block is the one-place list. The substantive changes are:
- **The cap's home** returns to DIS-3.
- **PAIR's narrowing** uses the renderable set (a new pick, not a stop fact).
- **K-vmspan's admission** is read from the site's DEFINE statement.
- **Include writers** are named on both engine paths.
- **U3 plants** are all bound to failing nets.
- **U6c's D1-by-shape widening** is named.
- **U6b** has a no-options-row OFF arm, under main's new deny rule.
- **The reducer contract** is made consistent.
- **The register** has SP-1 and SP-3 restored as PROPOSED/open.

## Questions for main and the owner

- **Q-1** (owner): CLOSED, (B) (D186 add. 3). **Q-6** (main): SETTLED by D212 add. 4 for U3-U5.
- **Q-9** (kit manager): F62's site fact. RULED 2026-12-20 as proposed; recorded in the design.
- **Q-10** (main): memfn/CLAUDE.md's deny rule. SETTLED 2026-12-20 (kit d3e03226d); nothing open.
- **Q-11** (main): r263. It is the re-check that main named for re-attaching the owner's U1 go. It must confirm F40-F46
  and F76 FIRST, with F62/F64 as the next most load-bearing.
- **Q-12** (main): U5's DFA-path include writer (the target-headers mark plus the art_end assertion restated) is
  pcrec code. It is booked in U5, inside D212 add. 4's exception, so that no builder chooses it. Main should confirm it as
  U5's pcrec hunk.
- **Q-13** (kit manager): the NAMED-REGIME FACT, the mechanism D186 add. 3 needs.
  - Today the kit cannot tell a caller-named bundle from the default prior. On a blind compile, findings.c links the
    `default` bundle, and mf_akind carries no source.
  - Rev 3 proposes a pcrec-stated `named` bit on the byte-rate kind, read only by `mass_facts`, with its plant and
    net. This is a layout step of the analysis object.
  - LEANING: the bit, rather than withholding byte-rate, which would blind the other choice rows.
- **U6c's pcrec bound statement** (main): D212 add. 4 names it NOT covered. Rev 2 had read it as inside
  [PRIME-SPAN]'s exception. It stays HELD until main takes it to the owner.

## Charter-vs-committed checklist

- [x] Every FIX-NOW of r262 answered in text, with a map line each.
- [x] DOC F68, F75, F82 and F31's nits answered.
- [x] F66 noted SUSPECTED, with its check.
- [x] F40-F42 and F44-F46 verified present, a line each.
- [x] F64: PAIR-r has its own renderer key, and SF_WINDOW_STOP / bit 15 is not re-born.
- [x] F62: the ruling quoted; G2's refusal witness.
- [x] F77: U6b two-tree arm A, with its reason.
- [x] F76: one constant labelled UNMEASURED plus the allowlist entry; no limits.def or limits.md; DIS-3 in full.
- [x] F78: U6c text fix; U6c stays NOT READY.
- [x] Q-8 RULED; d27_frame case 14 MECHANICAL; Q-M1/Q-M2 quoted.
- [x] flip-flag-budget: the LEAN is not quoted as the owner's.
- [x] U1 not described as cleared.
- [x] Premise test: F76 and F61 reproduced first.
- [x] Proof: 116 movers answer-identical, all standalone-compiling.
- [x] Proof: deny equal to BASE at byte and at utf8.
- [x] Proof: PAIR narrowing re-swept with hazard and reach controls.
- [x] No new sabotage ids and no D-numbers used.
- [x] No code landed.
- [x] Evidence committed is small text only (about 84 KB).

## Incident (disclosed)

`mkvar.sh` was first run under zsh. There, an unquoted `mkdir -p $O` built from a `set -- $v` that does not
word-split created three EMPTY directories in the MAIN checkout's root:
- `/Users/claude/pcrec/-DPROTO_PLANT_PAIR_NEVER`
- `/Users/claude/pcrec/-DPROTO_U4_HAZARD`
- `/Users/claude/pcrec/-DPROTO_U4_NEWPICK`

They were outside the lane's write scope. They were verified empty, removed with `rmdir` (not `rm`), and main's
`git status` is clean afterwards. The script was then run only under `bash`.

## STATE AT HANDOFF

- Branch `lane/spansdes4`, tip: see the final commit.
- The rulings file was re-read before each commit and before this report. It holds five entries, all applied:
  - F77 settled by main (kit d3e03226d);
  - the U1 go re-attaches after r263;
  - Q-9 RULED;
  - D212 add. 4 (hold exception through U5);
  - D186 add. 3 (Q-1 CLOSED, B).
  The last applied is the owner's "spans-rate-source: agree B" (D186 add. 3).
- Scratch prototypes are left in `/var/tmp/pcrec-claude/scratch/spansdes4/`.
- The Mac suite lock has been released.

OWED: none
