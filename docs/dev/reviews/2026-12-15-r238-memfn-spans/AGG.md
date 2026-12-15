# AGG findings: r238 memfn-spans

## Findings

### AGG-1 (CONFIRMED; design; effort S in the note, M in the design; blast: every kit unit of R-54 and R-53 k = 1)
THE KIT'S ONE FINDER TABLE IS NOT MAPPED, SO THE "SKIP-OR-STEP CHOICE ROW" HAS NO NAMED HOME AND READS AS A NEW TABLE.
Note: Scope ("THE SHAPE AT T"), "Kit-side sites, named and NOT classed", RM-1, FU-1, H1, H2, the general form, the appendix
(census limited to 9 pcrec files, no memfn/src). R1 gives this note "the KIT site, its forms and its choice row".
Evidence (export at T): `memfn/src/finder.c:252` `fd_rows[]` is the kit's ONE declared first-match table for "which
form finds the next byte of ONE set" (slot FIND: D-hors, D1 = LIBC on one member, D1c, D1w, PAIR = two memchr streams,
R7w = WALK, the measured default), walked by `kit_walk` with per-row deny, contract and a `basis` column
(FB_MEASURED/DERIVED/UNMEASURED_DEFAULT); `compose.c:183-214` `select_arm` asks it (`fd_find`) BEFORE the `arms[]`
walk; `window_ren.c:137` `ren_search[]` maps (frame, pick) to a renderer/arm; `window_frame.c:94` `wf_erows[]` (Table
E) are the frames; `kit.h:725` `fd_form` already has `FF_NONE` (no search: `ofsskip.c:482` fn-every-pos, i.e. STEP).
Its scope is an if-pair: `finder.c:626-632` `fd_scope` admits only `MF_OP_FIND && STMT && !reverse && nterm == 1`
("Every other site (OFS, ADVANCE, ...) is outside this delivery"). D190 (search, stream, check; "each piece is a
table") is the ruled general form of exactly this composition. `grep -c` in the note: fd_rows 0, fd_scope/fd_find 0,
kit_walk 0, kit_table 0, `arms[` 0, ren_search 0, D190 0.
Why it is a finding: R-54 "COMPOSE it [R-53 k = 1], do not build a second finder" means the class-run skip is a T-FIND
decision over EXIT (pick NONE = step; LIBC/WALK/PAIR = skip forms), reached by widening `fd_scope` to SKIP/ADVANCE and
reverse and by a frame row for an in-loop site. The note instead says the kit "already holds both as one operation
family (... one find_loop)" (the generic RENDERER, not the decision) and leaves "the skip-or-step row" unplaced. Built
as written, the design can add a second kit selection table (or a branch in `fd_scope`/`select_arm`) beside
`fd_rows[]` (rules "One table per slot", "Decisions are declared tables": a new choice is a new row). Same omission
for the constant homes: `plan_cost.def` `MF_COST` (HORS_MIN precedent) / the row's `basis` for the 192 threshold RM-1
moves, and `fields.def` (`absent` HOOK/VALUE/OBLIG) for H2's "each new field's unstated value and its refusal".
Fix shape: add kit rows to the site map (fd_rows + fd_scope = HOME/CHAIN->ROW, ren_search/Table E = HOME for the
in-loop frame, fields.def = HOME for FU-1's facts, plan_cost.def = HOME for 192) and say in the general form that
skip-or-step is a T-FIND row (or slot) per D190, not a new table; RM-1's "kit's first row" names its table.

### AGG-2 (CONFIRMED; design/maintenance; effort M; blast: 6 cand_rows NEXT rows, the stamp values, cand_row_scan, pf_window_of)
S12 IS A NARROWED COPY OF THE KIT'S FORM DECISION, NOT "SHARED"; RM-2 (text only) does not reach it.
Note: S12 (class SHARED), RM-2, "What is deleted" ("PREVENTED ... a pcrec memchr2/memchr3 row"), [OPT-A] "FITS S10
unchanged". At T: `emit_dfa.c:4966-4969` enum `DFA_PF_ONE_BYTE` / `DFA_PF_BYTE_CLASS` (set at 5144 from
`cand.one_member`) keys six `cand_rows[]` NEXT rows in pairs (`memchr`/`byte-class`, `-bounded` twins,
`first-memchr-bounded`/`first-class-bounded`; 11930-11980) through `pf_memchr_applies`/`pf_bcls_applies` (7544-7555)
and a second two-value column `.u.pf.scan = PF_SCAN_BYTE | PF_SCAN_SET`; the two emitters differ ONLY in the comment
(`pf_emit_memchr` 8157 and `pf_emit_bcls` 8186 both call `pf_emit_skip`). Readers outside the kit act on the narrowed
value: `cand_row_scan` (9565, the invariant at 9593) holds "a one-byte proof only on a PF_SCAN_BYTE row" (`one-byte-off-memchr-row`
invariant: "`one_byte` is the memchr form's guard (G1's density)"); `pf_window_of` 7777 (`us->kind == DFA_PF_ONE_BYTE`).
The kit's own decision is `fd_rows[]` D1 (`SF_ONE_MEMBER` -> LIBC) vs R7w (WALK) plus PAIR (two members).
Why: architecture.md "One table per slot": "Narrowing the table counts as a copy: mapping it onto a smaller enum"; its
Why IS this case (S3 mapped FIND onto a two-value enum and lost the two-stream form). R-53 k = 1's first several-byte
form (memchr2/3, PAIR at E-stmt: today `ren_search` has no E-stmt PAIR row, window_ren.c:120 "on E-stmt PAIR and
HORS" no text) splits the kit's answer 1 / 2-3 / many while pcrec's rows, stamp values and the G1 guard stay 1 / many.
So [OPT-A] does not FIT unchanged (pcrec's describer does; pcrec's row split and the kit's E-stmt renderer set do not).
Fix shape: class S12 as a copy (rows keyed on the set fact, the method read from the reply: rule "Act through the
row"), with a register row or a remodel joined to R-53 k = 1's first multi-byte form; or argue the split is the
stamp's caller-facing identity and file a noted-deviation row. Either way RM-2 is not sufficient.

### AGG-3 (CONFIRMED; design/doc; effort S; blast: S15, U-3, [PRIME-SPAN], the reverse STAY site)
REVERSE FINDS ARE CLASSED "FITS S10", BUT S10 HAS NO DIRECTION AND A DECLARED TABLE ALREADY SPELLS THEM SKIP/ADVANCE.
Note: general form ("(before it, reversed)"), S15 ("through S10's describer (reverse) or S6's"), [PRIME-SPAN] "the
sync scan FITS S10 (a reverse one-set find)", U-3 "PRIMESYNC delegated through S10", S10 "already satisfied at k = 1".
At T: `src/gen/memfn_sites.h` `PcrecFind` (ends :349) has no direction field (only `offset` -1, MLINE's memchr form);
`PcrecAdvance` (:367-376) has `bool reverse`. The kit's finder scope refuses reverse (`finder.c:628` `!s->reverse`).
`tests/memfn/site_manifest.tsv` row PRIMESYNC declares the shape "SKIP/ADVANCE (one SET term, the priming table's
synchronizing bytes, bounded by the priming window, backward forward-direction / forward reverse-direction)", i.e.
S6's family; VALID likewise "SKIP/ADVANCE". The reverse STAY site (`dir_rev_skip`), once composed as FIND over EXIT,
needs the same missing direction.
Why: a FITS claim that is really a WIDEN hides a shape change (rule "A shape states the inputs it covers"), and two
spellings of one site (the manifest's SKIP/ADVANCE, the note's reverse FIND) are the start of two describers for
one question ("One question, one primitive"). Fix shape: class the reverse members WIDENS (PcrecFind gains a stated
direction, or they stay S6's), name the manifest row as the current declared shape, and put "which describer owns a
reverse one-set search" in H2 beside the ADVANCE-vs-SKIP/ASSIGN choice (it is the same question).

### AGG-4 (CONFIRMED; maintenance; effort S; blast: S13's conditional ROW, A-KIND/R06)
THE WALKER KIND AS AN MF_SK_* ROW LANDS IN FOUR COPIES OF ONE NAME TABLE AND AN IF-CHAIN, AND GROWS R06'S ENGINE TAXONOMY.
Note: S13 (ROW, CONDITIONAL), appendix (`pick_kind_name[]`, `routed_kind_name[]` classed READER), register row 12
A-KIND ("JOINS the kit's answer"). At T the `mf_site_kind` names live in: `emit_dfa.c:12635` `pick_kind_name[]`
(positional, 6 names, NO REPORT: a narrowed copy), `memfn_sites.c:791` `routed_kind_name[]` (7, designated);
kit-side `finder.c:420-429` an MF_SK -> CL_* switch, `finder.c:436-439` `kind_name` as a ternary chain, `gate.c:839`
`class_names[CL_N]`. The roadmap's A-KIND (roadmap.md:329-345) records R06 = "engine-named consumer kinds in the kit
ABI" as a parallel mechanism whose end state is kinds BY BEHAVIOUR; R-54's walker kinds are engine-named ("forward
DFA state, hosted-DFA seed state, VM class loop, priming walk").
Why: S13 built as written adds a branch to the ternary chain and a row to two pcrec private copies (rules "One table
per slot", "One question, one primitive"), and adds engine-named rows to the enum A-KIND exists to re-key (goal 4:
the remodel lands first, never skipped by building beside it). Fix shape: S13 names the copies as copies (one name
primitive, e.g. a kit-exported name, as the second-caller trigger) and states that a walker kind entering MF_SK_* is
behaviour-keyed or rides A-KIND's re-key first; if the kit answers "own fact", say it gets ONE name table.

### AGG-5 (CONFIRMED; design; effort S; blast: the k-family fold R-53 asks the kit to state)
SIBLING MIS-FIT: [MEMFN-PAIRSTOP] IS k = 1 OVER A TWO-MEMBER SET, WHOSE HOME IS THE EXISTING PAIR ROW, NOT k = 2.
Note: "IS k = 1 THE FIRST MEMBER" (iv): "[MEMFN-PAIRSTOP] (a two-byte set at any window position is k = 2's row
contract)"; planned rows "[CAND-SPAN], [MEMFN-PAIRSTOP], [MEMFN-PAIRSIMD]: k >= 2 (above; P-3)". At T the plan row
(plan_rows_at_T.md:56-62) reads "A Table B row-contract edit, not a new mechanism: from 'a one-bit case pair inside a
literal stretch' to any two-byte set at any position" (a SET of two bytes at ONE position: `[Ss]`); its home is
declared today: `finder.c` fd_rows PAIR ("two memchr streams, one per member of the stop's two bytes"),
`window_ren.c` `ren_search[RB_PAIR]` "B-pair", `ofsskip.c:483` fn_rows `fn-pair`; [MEMFN-PAIRSIMD]'s SIMD layer sits
over fn-pair (`vrun.c` PREFIX rows, "OVER: the BODY row ... is fn-pair").
Why: folding PAIRSTOP under P-3's k-term describer would build a second home for a two-member one-position find
beside the PAIR row (rule "Notice siblings"; "One table per slot"), and it moves PAIRSTOP's trigger onto
k >= 2's. Fix shape: list PAIRSTOP (and PAIRSIMD) as k = 1 members whose home is PAIR (fd_rows/ren_search/fn_rows),
WIDENED from window frames to the E-stmt frame when R-53 k = 1 takes two-member sets (ties to AGG-2); keep only the
genuinely multi-position cells (json-constant {t,f,n}{r,a,u}, `foo`) in the k >= 2 list.

### AGG-6 (CONFIRMED omission / SUSPECTED effect; design; effort S; blast: U-2, [FREESTANDING], R-53 k = 1's scalar form)
UNLOCKS AND SIBLINGS MISS THE KIT'S EXISTING INLINE ONE-MEMBER FINDER AND ITS RULED TRIGGER (D190, D197).
Note: U-2 ("the resumable find ... as a kit form of S10: REFUTED in scalar (flipspike); a SIMD-layer form is
untested. Trigger: the kit's SIMD stage"), [FREESTANDING] ("a kit scalar form of S10's sites; FITS"). At T:
`memfn/src/vrun.c:464-` "THE INLINE ONE-MEMBER FINDER": "D190's SEARCH piece whose STREAM is MASK ('continue through
the current block mask') ... no call per hit", ONE renderer `mfind_text`, forms swar (portable, libc-free), w16, w32
(`mfind_simd[]`), rows `fn-mfind` and PREFIX `mfind-w16/w32` in `ofsskip.c` fn_rows, `fd_form FF_MFIND`,
`formhash.c:344-346`; D197 rules it an UNPICKED MEASURING INSTRUMENT whose timing run decides ("a fused WIN triggers
building the ruled split shape, under its own owner go"); D190 rules the split shape (T-FIND row, search renderer,
mask stream). The note cites neither (grep D190/D197/mfind: 0).
Why: the resumable find and a libc-free scalar one-member form are not unbuilt possibilities but an existing kit
sibling with its own owner-ruled trigger; U-2's trigger ("the kit's SIMD stage") and [FREESTANDING]'s FITS bypass it,
which invites a second resumable-find form beside `mfind_text`. SUSPECTED part: whether D197's timing run has
reported (would confirm whether "SIMD-layer form untested" is false; read the kit's card memfn/data/cards/kit-grid.tsv
ver 6, which vrun.c:540 calls UNMEASURED). Fix shape: list mfind as a family member (k = 1, one member, MASK stream,
OFS frame only), make U-2's trigger D197's report, and say R-53 k = 1's scalar form is D190's split shape.

## PROBED-AND-HELD

- Census (AGG/census.txt, AGG/census_raw.txt): the note's C17 regex over ALL of src/ and memfn/src: 479 hits (the note
  censused 9 pcrec files); plus 8 `static const kit_table` declarations the array regex misses (arms, fd, fn, runcmp,
  wfM, wfE, wfS, wfA). Disclosure: I read the note's appendix before my census was complete (read-order slip); the
  findings above come from tables outside its 9 files, so the slip did not anchor them.
- The set column: one home (`pcrec_memfn_term_set`, `stay_set` under row 52/RM-A). HELD.
- The 4-state budget: a literal 4 in three places (emit_dfa.c 5505 `out[4]`, `pass < 4`; 6363 `skip[4]`); its
  sibling cap is the declared limits.def row `PCREC_MAX_SCAN_EDGES` (limits.def:397); H1's leaning (a limits.def row)
  names the existing home. HELD. (Not filed: RM-1 puts "at most 4" in the kit's first row while H1/DIS-3 lean to a
  pcrec-stated budget; DIS items are another lens's.)
- The reply: `mf_result` + the existing `pcrec_memfn_define`/`pcrec_memfn_defined` pair (memfn_sites.c:923/964; used
  at emit_dfa.c 1777, 7922, 8119, 15999). Note's A-PLAN reading names an existing mechanism. HELD.
- S3/P-1: `emit_scan_loop`'s per-state chain vs the [OPT-EDGE] stop predicate: the note already classes it
  CHAIN->TABLE with a proposed row (P-1) and a trigger. HELD.
- S8/S9: VMSPAN vs VMSTRIDE is `stride == 1 ? DELEG_VMSPAN : DELEG_VMSTRIDE` (emit_vm.c vm_emit_span_scan), a fact
  read, no cost choice. HELD (AS-IS/WIDEN as classed).
- DELEG_SITE rows: 12, as C4 (PRE OFS VMRUN PF STAY EDGE VMSPAN VMSTRIDE MLINE N7 COVER LMHIT). MF_OP_* 5, MF_H_* 7,
  MF_SK_* 7. HELD.
- pcrec-emitted search loops outside the kit (grep of emitted `while (` with ++/--): emit_dfa.c 7180/7185 (PRIMESYNC,
  S15), emit_dfa.c 960 (the K82 UTF-8 round-up, an encoding guard, not a set search), enc_utf8.c (VALID's family,
  S16), emit_code.c 100 (a literal compare). No unmapped class-run or one-set search site. HELD.
- No pcrec text spells `memchr(` (memfn_stamps.c:66-72 comment, "every one is a kit row's"). HELD.
- Goals CHECK lines: goal 2 (DfaForm.nskip/skip written and read only in emit_dfa.c, C3) HELD; goal 1's
  "grep for an existing answer" fails only where AGG-1/2/4 say.

## End
CRITIC COMPLETE
