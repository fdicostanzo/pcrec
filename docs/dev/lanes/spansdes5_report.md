# Lane spansdes5 — spans_design.md rev 4 (review r263 fixes)

Branch `lane/spansdes5`, cut from the kit branch lane/memfn-spans at e541f8452. DESIGN TEXT ONLY: no kit or pcrec code
landed. The throwaway prototypes live in `/var/tmp/pcrec-claude/scratch/spansdes5/` (not committed); their delta
patches, scripts and small outputs are in `spansdes5_evidence/` (its README has the rebuild commands for r264).

## Summary

`docs/design/memfn/spans_design.md` is now rev 4. It answers every r263 FIX-NOW as the kit manager ruled it (F84,
F89-F100, F102, F104) and every DOC item (F85-F87, F101, F103, F105). Rulings file entry applied: main's 2026-12-20
entry (records exist at origin/main 8dacf2778; U7 confirmed kit-exempt; F96 reading agreed; the U1-only re-check is
r264).

Neither stop-rule item fired:
- **Shape (iii)** needs no gate change: K-vmspan's predicate reads the hook set `def` names; fields.def is untouched.
- **F96's answering test** needs no new analysis-object field beyond Q-13's bit: pcrec sets `named` in
  `find_derive_byte_rate_status` from the ANSWERING block's identity (not one of the store's `default` blocks).

The proof was built from rev 4's TEXT on top of r263's two blind text prototypes (R4P), on the Mac:
- **U1**: whole corpus, every stream, BASE vs R4P-U1: 0 movers and 0 asymmetric on every stream at the byte base AND at the utf8 base. U1's own
  plant (the STAY rows' `body` served by no class) is RED: 1,728 c-default movers.
- **U3 on shape (iii)**: 20 c-default + 96 c-vm movers. All 116 are answer-identical to BASE. All 116 compile
  STANDALONE for both compilers (`gcc-16 -O1 -c`, also with `-Werror=implicit-function-declaration`). The deny
  `--memfn=no-fd-scope-vmspan` vs BASE: 0 movers on every artifact stream, dumps 1 (the key's `--list-axes` row) (byte), the same, 0 movers, dumps 1 (utf8).
- **F64 narrowing**: 0 movers on every artifact stream; the one dumps mover is the new `--list-axes` row (`fd-pair-r`). Both controls were checked against their last known counts BEFORE reading the 0:
  - reach: 143 c-default + 143 facts, equal to the last known 143.
  - hazard: 325 (+44 asym) / 971 (+0) / 249 (+44) for c-default / c-vm / facts. That is 369 / 971 / 293 rows touched,
    the same rows as r263's 299 (+70) / 594 (+377) / 222 (+71). Only the split moved: U3's one include writer turns
    r263's include-assertion refusals into compiles.

U1 is NOT cleared. Main has ruled that the owner's go re-attaches on r264 (0 movers at both bases, plant red).

## Premise test

Both premises REPRODUCED, exactly (`spansdes5_evidence/premise/`; `emit_sweep --bases byte --streams c-default,c-vm`,
8,091 argv rows):
- **F84**: U1 built from rev 3's text (r263's u1_text.patch with `-DPROTO_TEXT_SERVES_STAY_LITERAL`) moves 1,728
  c-default rows (0 c-vm, 0 asymmetric). Its mover SET equals r263's `u1lit_byte`, and it equals the set of the plant
  "FD_SERVES_COMMON alone" (rev 4's plant build moves the identical 1,728).
- **F89**: U3 built from rev 3's text (u3u4_text.patch, fields.def phase change in) moves 2,026 c-default + 3,015 c-vm
  rows (the text claimed 20 + 96). Its mover SET equals r263's `u3_default`.

## Finding map F84-F105 and rulings

| id | ruling | where in rev 4 | evidence |
|---|---|---|---|
| F84 | FIX-NOW | "Slot STAY": THE STAY ROWS' GATE CONTRACT is the house `FD_CT(..., use_none, KD_ALL, NEED_ALL, MF_ANY, LY_ALL)` line. It carries a phase table checked against fields.def, and USE hooks are not listed. U1 bullet: contract + plant re-stated | R4P-U1 0 movers at byte and utf8; plant 1,728 |
| F85 | DOC | KS2 "THE STEP's READERS, BY GREP": 67 lines (57 outside journal/responses). TWO live readers of 31 (memfn.h:39, memfn/NOTES.md); the rest are history. The grep is re-run per step; Q-5 | `git grep` at e541f8452 |
| F86 | DOC | U1 GATE: `--extra=-fno-scan-edge --no-differ-floor`, c-default hand-pinned DIFFER_PINS cell, c-vm ASSERT_ZERO | r263 READYU1-3 |
| F87 | DOC | (a) MFSTAY has no `row=` field; the mfstay_count.py join supplies it. (b) section M reads row_map.tsv + ROW_MAP_PIN. (c) the cap goes "ahead of `struct DfaForm`". (d) `.*=.*` default is the prefilter-s0 plant's witness | text |
| F89 | FIX-NOW, Q-9 RE-RULED shape (iii) | KS2 admission paragraph; U3 KIT; Q-5; Q-9; Departures (KS6). "gain MF_PH_DEFINE" is withdrawn everywhere | premise 5,041; R4P-U3 116 |
| F90 | FIX-NOW | Every U3/U4 number names its build (R4P-U3/R4P-U4, BASE); N9 and PROTOTYPE RESULTS are re-run on shape (iii) | u3/, u4/ |
| F91 | FIX-NOW | G2 witness: `moved` dropped (the walk refuses it at BASE); two-call mode; G2 is plant (14)'s only net | u3/f62_matrix.out |
| F92 | FIX-NOW | U3 plants: (9)/(10) do NOT move corpus bytes; (7)'s net is green unplanted on shape (iii); (13)'s standalone net names `-Werror=implicit-function-declaration` | u3/probe.out |
| F93 | FIX-NOW | short cell `(?m)^(.*)$` (default engine, `--features all`): reached; deny = BASE | u3/probe.out |
| F94 | FIX-NOW | U3 PCREC: ONE include writer for both engines (the mark records, the assertion is re-stated). U3's prologue line is withdrawn and U5 has no writer of its own. Q-12 is recorded RULED; Q-11 is stated unused | R4P-U3 sweep + standalone |
| F95 | FIX-NOW | Measurement plan: committed `cells.tsv` input, NO CELL REACHED definition, "n of m cells reached", same-bundle BASE | text |
| F96 | FIX-NOW (ruled; agreed by main) | THE NAMED-REGIME FACT: `named` is set by the answering block's identity; plant "named from the chain"; net = `--analysis=default` and a utf8-only bundle, each = blind | u4/f96_probe.out |
| F97 | FIX-NOW | uniform-mass plant DROPPED (equivalent mutant under the named gate) | text |
| F98 | FIX-NOW | narrowing gate: controls compared with last known before the 0; run on shape (iii) | u4/ |
| F99 | FIX-NOW | `find_pair_arm`'s contract stated (⊇ `pf_memchr_arm`'s serves on the translated frame). `[ab]` vm is the named witness: rc 0 + standalone with the one writer; the frame half is checked by (a) | u4/f96_probe.out (ab_onehot) |
| F100 | FIX-NOW | `KIT_COST_SPARSE_MAX` = 20,000 ppm, basis below the Mac crossover band floor. A threshold-free kit unit case is the "`named` ignored" net | text |
| F101 | DOC | FF__COUNT's three asserted readers; `wf_support` not one; window_ren.c comment re-worded at U4 | code read |
| F102 | FIX-NOW | Departures: ADDED SITES (the mark's record + assertion, `MF_INC_STDLIB_H`, the named bit's setter, copy and layout) with register dispositions; "NOT LEFT" withdrawn; header corrected | text |
| F103 | DOC | U7 kit-exempt, CONFIRMED by main (D210 applies); U6c's bound statement HELD by main's word | rulings file |
| F104 | FIX-NOW | "WHY A SECOND PICK ... IS NOT A SECOND HOME": F64 amends F12 for PAIR-r. General form: a pick is a renderer key. U-e's sibling check | text |
| F105 | DOC | header: D186 add. 3, D212 add. 4 (origin/main 8dacf2778, c206fff4e), Q-9 as re-ruled, Q-13, d3e03226d, r263's ruling, main's Q-12 | rulings file |

## Text prototype re-run

The builds (Mac, gcc-16; trees are archives of e541f8452):
- R4P-U1 = r263's u1_text.patch + `u1/rev4_delta_u1.patch`.
- R4P-U3/U4 = r263's u3u4_text.patch + `u3/rev4_delta_u3.patch`. The delta reverts the fields.def hunk, moves the
  prologue line under an off-by-default define, adds the mark's record, re-states the art-end assertion, and sets
  `named` by the answering block.

Results, all sweeps 8,091 argv rows:

| run | ref vs bin | base | result |
|---|---|---|---|
| U1 identity | BASE vs R4P-U1, every stream | byte | 0 movers, 0 asymmetric, every stream (dumps included), rc 0 |
| U1 identity | same | utf8 | the same: 0 movers, rc 0 |
| U1 plant (`body` no class) | BASE vs plant, c-default,c-vm | byte | 1,728 / 0 movers: RED |
| U1 smoke | 15 patterns x 2 engines | - | R4P-U1 0 differ; plant (`body`), plant (`need`), rev 3 literal: 11 differ each |
| U3 movers | BASE vs R4P-U3, c-default,c-vm | byte | 20 / 96, 0 asym; set = r263 `u3oc_default` |
| U3 answers | 116 movers, drv.c {a,x,\n,y,0x80} len <= 6 | - | 116/116 same; standalone BASE 116, R4P 116; with -Werror=ifd 116/116 both |
| U3 deny | BASE vs R4P-U3 + `--memfn=no-fd-scope-vmspan`, every stream | byte | 0 movers on every artifact stream, dumps 1 (the key's `--list-axes` row) |
| U3 deny | same | utf8 | the same, 0 movers, dumps 1 |
| F62 unit | r263 FIXIND driver on R4P-U3 / plant (14) | - | count/rd/om/note walk (`generic`) one- and two-call; plant: all four REFUSE; `moved` refused both |
| (13) | art facts dropped | - | `[^\n]*` vm: stamp "none", no include, standalone -Werror=ifd rc 1 |
| (13b) re-stated | mark record dropped | - | `[^\n]*` vm: rc 1, the re-stated assertion |
| narrowing | R4P-U3 vs R4P-U4, every stream | byte | 0 movers on every artifact stream; the one dumps mover is the new `--list-axes` row (`fd-pair-r`) |
| reach control | R4P-U4 vs PAIR_NEVER | byte | 143 c-default, 0 c-vm, 143 facts (last known 143: EQUAL) |
| hazard control | R4P-U4 vs HAZARD | byte | 325+44 / 971+0 / 249+44 (touched 369/971/293 = r263's) |
| F96 | qs vm: blind, `--analysis=default`, utf8-only bundle, onehot-e | - | R4P-U4: the first three = blind, onehot moves. Plant: default and utf8-only MOVE |
| F99 witness | `[ab]` vm onehot-e | - | R4P-U4 rc 0, standalone ok (r263's U4 build: rc 1) |

## What changed in the design

The REVISION 4 block at the top of the note lists it. In short:
- **U1**: the STAY contract is the house line, with a phase table; the plant is "a stated DEFINE field served
  narrower"; the doc fixes for F85-F87.
- **U3**: shape (iii); one include writer (the mark) for both engines; the plants re-texted; the short cell
  `(?m)^(.*)$`.
- **U4**: `named` by the answering block, with its plant and net; the threshold and its basis; the uniform-mass plant
  dropped; `find_pair_arm`'s contract and the `[ab]` witness; FF_PAIR_SHOT vs F12/F19; the control comparison rule.
- **Rulings**: the header and rulings rows (records at 8dacf2778); Departures (the KS6 departure, the added sites).
  Questions: Q-12 RULED, Q-14 answered, Q-15 asked, Q-16 confirmed, Q-17 FYI.
- **Measurement**: `cells.tsv`.

## Questions for main and the owner

- Q-15 (main): rev 4 lands Q-12's writer (the target-headers mark + the re-stated art-end assertion) at U3, as the
  ONE writer for both engines, instead of at U5. It is the same code inside the same add. 4 exception. Confirm the move.
- Q-17 (main, FYI): one named-fact edge is the kit's own reading. A `-I` file called `default.rxt`, picked up by
  `--analysis=default`, is the caller's data, and its answering block sets `named`. Object if the test should also
  compare the bundle NAME.
- Answered or confirmed during the lane: Q-14 (the records), Q-16 (U7 kit-exempt), F96's reading.

## Charter-vs-committed checklist

| charter item | committed |
|---|---|
| rev 4 answers FIX-NOW F84, F89-F100, F102, F104 | yes, see the map |
| rev 4 answers DOC F85-F87, F101, F103, F105 | yes |
| premise test F84 + F89 reproduce | yes, both exact (premise/) |
| U1: whole-corpus identity, 0 movers at byte and utf8, plant RED | 0 / 0 movers; plant 1,728 |
| U3 shape (iii): 116-mover answer check with standalone compiles | 116/116, standalone 116/116 (+ -Werror=ifd) |
| U3: per-scope deny = BASE at both bases | 0 movers on every artifact stream, dumps 1 (the key's `--list-axes` row) / the same, 0 movers, dumps 1 |
| F64 narrowing re-run with BOTH controls compared to last known first | reach 143 = 143; hazard touched = r263's; narrow 0 movers on every artifact stream; the one dumps mover is the new `--list-axes` row (`fd-pair-r`) |
| evidence under spansdes5_evidence/, small text | yes (delta patches, summaries, scripts) |
| lanes/CLAUDE.md + history index updated | yes |
| no kit or pcrec code landed | yes (only the design doc, report, evidence, CLAUDE.md, history index) |

## STATE AT HANDOFF

- Branch lane/spansdes5, tip at the report commit (named in the handback message).
- Last rulings-file entry applied: main's 2026-12-20 entry ("the records now exist. origin/main 8dacf2778 ...").
- Validation COMPLETE (all sweeps above finished; numbers inline). Box lock released.
- 8dacf2778 and c206fff4e are cited on main's word. They are not objects in this checkout (not fetched); the lane did
  not fetch.
- Nothing owed.
