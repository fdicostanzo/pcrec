# R-54 [CLASS-RUN-SKIP] with R-53 at k = 1: the class-run skip and the one-set find (the kit's design)

STATUS: PROPOSED rev 0 (lane spansdes, opus, 2026-12-20). Not yet reviewed (review number rNNN from main). NO BUILD GO:
this note designs; nothing here is built. Branch lane/spansdes, cut from the kit branch lane/memfn-spans at 6ea70daa5
(which merges lane/memfn-lc0, R-55 LC-0..LC-1b, `MF_SITE_ABI` 31).
ARCHITECTURE NOTE OF RECORD: docs/design/spans_arch.md rev 3 (ACCEPTED after r238, r239). This design answers its
"What the design step must decide" H1-H10 inside its site map (S1-S17, KS1-KS8) and lands its remodels first.
RULINGS READ (verbatim where short; full text in docs/dev/decisions.md): D211 (DIS-1 B, DIS-2 C, DIS-3 pcrec's cap,
DIS-4 (c), DIS-5 (i) B / (ii) B, DIS-6 A for now, register row 52 literal) and its addendum 1 (`exit-set-form`:
"confirm. Sending only the exit bytes presumes an implementation"); R-54 Amendment 1 (memfn/docs/requests.md); D210
(scalar first; SIMD last); D212 and its addenda 1 (`flip-build-go`, `kit-design-under-hold`: "The kit work is not held
by optimization hold as its stuff is not structural in that way") and 3 (`flip-deny-public`: a kit `--memfn=` options
row is not a public flag bit); D186 (+ add. 2), D187 (+ add. 1), D169 addendum, D207, D176; the owner to the kit,
2026-12-15, on R-53 ("the R53 item has a suggested approach of looking at the negative class but consider it a
suggestion"); `prime-span-in-unit`, owner via main 2026-12-15 ("The spirit of the hold is to avoid structural
optimizations that need predicate examples. This is not that. Proceed with what is needed to complete."); main
2026-12-20 (this design is the kit's priority; R-52 rev 3 waits until it goes to review).
EVIDENCE: the precheck spike (docs/dev/lanes/spanspike_report.md, its Mac and Linux tables, arch_compare_cells.txt and
arch_compare_xover.txt: `A` = Mac, `B` = Linux); this lane's docs/dev/lanes/spansdes_evidence/ (the corpus stay-table
census, the shipped prior's masses, the priming-walk probe); flipcen's C-E1 (docs/dev/lanes/flipcen_report.md).
Mac numbers are directional (D144 add. 1); verdicts are Linux's.

## Goals

Priority order for conflicts: G1 > G2 > G3 > G4. Each measurable on the box named in "Measurement plan".

- G1 NO REGIME SLOWER THAN TODAY (who: every pcrec user; the default artifact). Measured as flipcand's frozen VERDICT
  RULE (flipcand_design.md, "THE VERDICT RULE, ONE TABLE"): no regime LOSE at any unit; RM-1 by byte identity.
- G2 CLOSE THE C4 AND [FLIP-LOSSES] (E) LOSSES IN SCALAR (who: the bench's losing cells; D210). Measured: lossread
  C4's `logparse-atomic-removed` (x18.7 vs vectorscan at the 12-13 window) to at most x3 on the Linux bench subject;
  flipcand's E verdict PASS (B + E vs B) in at least one regime.
- G3 ONE HOME PER QUESTION (who: the kit and main's maintainers; the architecture note's Goal 1). Measured by grep at
  each unit's landing: the 192 rule appears once (a kit row), the complement of a stated set is taken in one kit place
  (kit_pos.c), every ADVANCE site states its walker kind in one field.
- G4 C1's TWO CELLS: CLOSE WHAT SCALAR CAN, REPORT THE REST (who: the bench; R-53's D210 amendment). Measured:
  `high-byte-run` and `quoted-delim-match` ratios vs their competitors after U4; a cell scalar cannot close is reported
  as such, never handed to SIMD.

NON-GOALS: a SIMD default (D210); k >= 2 (H4; R-53's C2 multi-position cells); the image form (D212 add. 2);
[OPT-3-RUNEND] (a)'s general self-loop admission (priced a loss; no unit here); a frame change on the STAY seam
(DIS-4 (c): it waits on A-PLAN's own step); a per-machine plan call (DIS-2: D's trigger is DIS-3's cap trigger).

## Premise test and today numbers

Every command ran on lane/spansdes at 6ea70daa5 (Mac, `W=/Users/claude/pcrec/worktrees/spansdes`).
- P1 `grep -n 'MF_SITE_ABI' $W/memfn/src/*.h` reads 31 in kit.h's comments (`entry's ctx_exact, MF_SITE_ABI 31`); the
  define itself is `memfn/include/memfn.h`: `#define MF_SITE_ABI 31` (`grep -rn 'define MF_SITE_ABI' $W/memfn`). HOLDS.
  `grep -rn 'ctx_exact' $W/memfn/src | head` finds R-55's seam: kit.h, window_check.c (the clear/refusal checks),
  presence.c (`out->exact = p->ctx_exact`), compose.c ("`ctx_exact` is a pspans entry's only"). HOLDS.
- P2 `grep -n 'dfa_edge_stays' $W/src/ir/*.c $W/src/gen/*.c` : five hits in src/gen/emit_dfa.c (the declaration, the
  definition `return d->st[st].tr[cl] == st;`, and its readers `cand_from_escapes`, `pick_skip_states`' count,
  `stay_set`). RM-5 (unit 2a) is on the branch. HOLDS. (Its home is emit_dfa.c, not src/ir/: as RM-5 built it.)
- P3 `grep -rn 'pcrec_memfn_term_set' $W/src` : `pcrec_memfn_advance_site` (memfn_sites.c) writes one term per stride
  position from `a->set`; `stay_advance` (emit_dfa.c) fills `set` from `stay_set(f->d, K, set)` and states
  `.stride = 1`. So the STAY site sends ONE 256-entry set per chosen state through `pcrec_memfn_term_set`. HOLDS.
- The rulings file docs/dev/lanes/spansdes_rulings.md was empty at every read (`wc -c` 0).

TODAY NUMBERS (each with its command; build: `make -C $W -j8 CC=gcc-16 build/pcrec`):
- N1 THE M2.1 POPULATION over the .rxt corpus: `python3 -I docs/dev/lanes/spansdes_evidence/stay_census.py
  build/pcrec . stay_census.tsv 8` (each distinct `--list-source` pattern, `-p rx --features all`, default engine):
  6,229 distinct patterns; 578 refuse under `--features all` alone; 82 patterns emit 165 `stay<K>` tables (anchored
  58, forward 56, reverse 38, retry 9, lmverify 4). |EXIT| per table: 0: 3, 1: 44, 2: 69, 3: 17, 4: 2, 5: 3, 7: 3,
  62: 1, 63: 18, 64: 5 (`stay_census_summary.txt`). So 130 of 165 tables have |EXIT| 1-3; 24 sit at stay 192-194
  (`\W`-shaped: EXIT = the 63 word bytes), 5 at exactly 192 (the threshold's edge: RM-1's plant witnesses).
- N2 THE CAP/TIE WITNESS `a[^\n]*b[^\n]*c[^\n]*d[^\n]*e[^\n]*f`: `build/pcrec -p rx -o w.c --pattern ...; grep -o
  'rx_[a-z]*_stay[0-9]*\[256\]' w.c | sort -u` : stay1..stay4 in each of forward, reverse, anchored (12 tables): the
  cap binds there today.
- N3 THE SHIPPED PRIOR'S MASSES: `python3 -I docs/dev/lanes/spansdes_evidence/prior_mass.py .` (src/findings/
  default.rxt, the `freq` block; AUTHORED, "a prior and not a promise", `byte` only): EXIT {\n} 9,969 ppm (expected run
  100); {",'} 4,569 (219); {f,n,t} 119,624 (8.4); {",\n} 13,292 (75); [0x80,0xff] 256 (3,906); whitespace6 137,857
  (7.3); {=} 3,323 (301).
- N4 THE PRIMING WITNESS (`spansdes_evidence/prime/README.md`): `(?<!x{300})c+`, Mac, 1 MiB synthetic: today's DFA
  x2.72 vs `--engine=vm`; the kit's reverse sync skip alone x0.911 of today; pcrec's row-walk jump alone x0.516; both
  x0.429 (x1.16 vs the VM).
- N5 E's POPULATION (flipcen, C-E1): 24 cells (7 machines) hold >= 5 % of their bytes in seed-entered runs longer
  than 6; 0 of 621 bench-subject cells do. DIS-3 proxy: no machine has more than 4 eligible seed states at stay >= 32;
  7 machines have 8 each at stay >= 1.

## The rulings re-read: where each changes the architecture note

| note's text | ruling | what changes here |
|---|---|---|
| DIS-1 readings A, A', B | D211 DIS-1 B; add. 1 CONFIRMED | pcrec states the STAY set ONCE. EXIT, |EXIT| and any short list are KS8 derivations in kit_pos.c. R-54's "table AND short list" and R-53's "table OR short list" are amended (KR-2). The general form's "stated in both shapes under reading A" is dead. |
| DIS-2 readings A-D; H1's carrier | DIS-2 C | One PURE `mf_ask` per ELIGIBLE state; the verdict is `mf_class.exists` (1 skip, 0 step: memfn.h already reads 0 as "a form that searches nothing (NONE)"). No order key. No define per state, so `mf_art_end`'s never-used-handle rule is not met. |
| DIS-3 readings (i)-(iii); RM-1's "THE 4 IN THE GATE" | DIS-3: pcrec's dispatch cost | `pick_skip_states` keeps eligibility, order (greedy by stay count, lowest index on a tie) and the cap over the states the kit answered skip. The 4 is one named constant, labelled UNMEASURED, on a cited limits_check.sh allowlist entry (no `limits.def` row, no `--list-limits` move). Trigger: a machine with more than 4 kit-accepted states (U2 counts it). |
| DIS-4 (a)-(c) | DIS-4 (c) | No unit here changes the frame. The STAY, EDGE, VMSPAN and PRIMESYNC sites keep hooks; H2's second branch (SKIP/ASSIGN through `PcrecFind`) is NOT taken. |
| DIS-5 (i)/(ii); H1's "scoping fact" candidates | DIS-5 B/B: "The walker kind IS the scoping fact" | H1's three candidates reduce to one: `mf_site.walker`, its own field on every ADVANCE site, at RM-1, NOT an `MF_SK_*` value (so roadmap A-KIND and SP-4 are not carried). The bound: R-54 Amendment 1 (3), "The bound IS the `more` hook per direction ... a form must stop by `more`, never by a bound it derives": see "The bound" for the one place this design states an END VALUE beside `more`. |
| DIS-6 A/B/C | DIS-6 A for now; trigger: the first form not reading `stay<K>` | No unit before U5 adds such a form on a STAY site, so no `reads_table` reply exists in U1-U4. U5 brings it as reading C (a class field). |
| register row 52 "else" | literal: RM-5 first | RM-5 is on the branch (P2). RM-A is closed. |
| H9 "no kit deny bit either" | D212 add. 3 (`flip-deny-public`: A) | CHANGED. A kit `--memfn=` options row (`MF_OPT_DENY`, options.def) is not a bit of the public flags word, and D195's caller-effect rule applies to it: each CHOICE form that can be slower gets one at its landing. RM-1's row gets none: it IS today. |
| Open question `prime-span-in-unit` (leaning: keep it unscheduled) | owner: "Proceed with what is needed to complete." | The priming walk IS in this design (unit U6): its sync scans as a walker kind of the ADVANCE site (R-51's two loops) AND, because N4 shows the search is 9 % of the loss, a note to main for pcrec's row-walk jump. |
| R-53 "scalar AND SIMD-layer forms" | D210, R-53 amendment | SIMD is optional (U7), measured against pcrec's own scalar artifact only. |

## The design

### The statement (facts down)

THE WALKER KIND (DIS-5; a kit SEAM event, the next `MF_SITE_ABI` at RM-1's landing). A new field appended LAST to
`mf_site`: `uint8_t walker` of a new enum `mf_walker`:

| value | stated by | first reader | lands at |
|---|---|---|---|
| `MF_WK_UNSTATED` (0) | every non-ADVANCE site (must stay 0) | the refusals | U1 |
| `MF_WK_DFA_STAY` | `stay_advance` (forward, reverse, anchored, retry, lmverify machines; direction from `reverse`) | slot STAY's scope (KS2) | U1 |
| `MF_WK_DFA_EDGE` | `edge_advance` | the scope (it keeps EDGE OUT) | U1 |
| `MF_WK_VM_SPAN` | `vm_span_advance` (VMSPAN and VMSTRIDE; `nterm` separates them) | the scope (keeps it out); U3's form row | U1 |
| `MF_WK_DFA_SEED` | `stay_advance` for a state in the primed or seeded start-index column (flipcand's membership meaning: q CAN be the entry at a re-entry) | row S-seed | U2 (E's wiring) |
| `MF_WK_PRIME` | the PRIMESYNC builder (both of R-51's loops) | slot STAY's PRIME rows | U6 |

The kit owns the one name table (`walker_name[]`, designated, beside `mf_walker`); pcrec's trace prints through the
kit's accessor, so no S13-style name copy is born. KR-2 asks the class of adding a VALUE: it is an `MF_SITE_ABI` step
(it changes the field's meaning: the kit's GATE rule, spans_arch FU-1), one per landing unit (U2, U6), each with its
refusal witness. Refusals (KS6, `absent` OBLIG): an ADVANCE site with `walker` UNSTATED; a non-ADVANCE site with it
stated; a value out of range; `MF_WK_DFA_SEED` or `MF_WK_DFA_STAY` with `nterm != 1` or a stated count.

THE SET (DIS-1 B). Unchanged: one SET term per stride position, `pcrec_memfn_term_set`, the STAY set. KS8: kit_pos.c
gains ONE complement reader, `kit_pos_exit(const uint8_t stay[32], uint8_t exit[32])`, and every kit reader of EXIT
(|EXIT| by `kit_pos_count`, its members by `kit_pos_first`/`kit_pos_two`, its shape by `kit_pos_shape`) reads that
output; no other file complements a stated set (G3; its grep is U1's gate). An EMPTY EXIT (N1: 3 tables) is legal
on an ADVANCE site: the run reaches `more`'s end.

THE BOUND. Today and through U2: the `more` hook, per direction, exactly R-54 Amendment 1 (3). A form that tests
8 bytes or calls `memchr` needs the end as a VALUE, which `more` (C text over the cursor) is not. So at the FIRST block
form's builder event (U3, VMSPAN; later U5, STAY; U6, PRIMESYNC) the builder states ONE more fact, `end`: a C
expression the kit may evaluate once at the skip's entry, with pcrec's stated invariant "`more` holds at cursor c iff c
+ W <= end" forward (W the stride; the view's n-1 rule folded in by pcrec, as in `more`) and "iff c > end" reverse.
The kit's text still stops where `more` stops: it never derives a bound, it reads a stated one. This is not
flipcand's ESTATE-4 "separate D11 fact" (which this design also does not add): it is the same bound in a second
spelling for a reader that cannot use the first, stated by its first reader's unit (D77). A RESOLVE machine's moving
floor is evaluated at entry, which is correct because the floor moves between skips, never inside one (U5 re-checks
this on `dir_rev_skip` before it admits a reverse block form). VMSPAN already states `.subject`; STAY and PRIMESYNC
state it at their block events (`.subject = "subject"`), retiring the implicit NULL.

"DESCRIPTIVE ONLY" RETIRES PER BUILDER, at the same events: from U3 the VMSPAN term set is a fact the kit may test
itself (the kit's form tests EXIT bytes, not pcrec's `vm_cls_test` member). The hooks stay for forms that read them
(DIS-4 (c)).

### The decision: slot STAY in KS1 (the per-state verdict)

KS2 (`fd_scope`) gains one member: slot `FD_STAY` iff `op == MF_OP_SKIP && handoff == MF_H_ADVANCE && nterm == 1 &&
walker in {DFA_STAY, DFA_SEED, PRIME}`, either direction. EDGE and VM_SPAN never enter it: the walker field IS the
scope (C28's hazard closed: `adv-edge-unbounded`'s 26-byte set never meets the 192 rule). Rows, first match
(`fd_rows[]` keeps one table, D190 "each piece is a table"):

| row | lands | condition (stated facts) | pick | basis | deny |
|---|---|---|---|---|---|
| `S192` | U1 | `walker == DFA_STAY` and the STAY set's mass under the UNIFORM rate (its count, `kit_pos_count`) >= 192 | `FF_WALK` (today's table loop, rendered by the generic ADVANCE arm) | `FB_UNMEASURED_DEFAULT`: "M2.1's alphabet-size threshold, set on one case (h, `.*=.*`, 2026-08-09); D13's live-fraction variant regressed the reverse machine 27 %" | none (it is today; D195) |
| `S-seed` | U2 | `walker == DFA_SEED` and the STAY set is non-empty | `FF_WALK` | `FB_UNMEASURED_DEFAULT` until E's verdict | `stay-seed` |
| `S-prime` | U6 | `walker == PRIME` | `FF_WALK` (byte-identical to the delegated hand loop's semantics) | `FB_DERIVED` (the delegation) | none |
| `S-prime-swar` | U6 | `walker == PRIME`, |STAY| <= 3 or |EXIT| <= 3 | `FF_SWAR_RUN` | `FB_UNMEASURED_DEFAULT` until U6's verdict | `prime-swar` |
| `S-step` | U1 | (default) | `FF_NONE`: `mf_class.exists` 0 | `FB_DERIVED` ("not admitted: step") | n/a |

The count rule is stated as MASS UNDER THE UNIFORM RATE on purpose: it is the kit's existing NONE answer for a mass
question (presence.c: "MASS is cardinality (the uniform rate's mass)"), so a later row that reads the byte-rate mass
(Q-1) changes the RATE it reads, not the question; and RM-1 stays byte-identical whatever analysis bundle a compile
names, because `S192` never reads `byte-rate`.

THE STEP PICK'S RENDER (KS4). `FF_NONE` on slot STAY renders NOTHING and is never defined: a define or emit of a
site whose slot-STAY pick is `FF_NONE` is a REFUSAL ("a step verdict is answered by `mf_ask` only; pcrec emits no
site for it"), with its G2 refusal witness. `wf_support[]`/`ren_stream[]` need no STEP row (spans_arch KS4's concern
is moot: no frame renders a step). `FF_WALK` on an ADVANCE site maps, through ONE new E-stmt renderer row `adv-walk`
(keyed on the pick and `handoff == ADVANCE`), to the generic arm, whose `stmt_advance` renders today's text: the same
arm that renders it today, so byte identity holds by construction. `wf_wsearch[]` is not touched (no window site).

`mf_ask` ON THE STAY SITE (pcrec's side, main's U1 hunk): in `pick_skip_states`, for each state passing the three
soundness declines (unchanged: `state_acc_varies`, `scan_span != 0`, the prefilter-owned `s0`) with a non-empty stay
set, pcrec builds the site `stay_advance` would build and asks `mf_ask` once; `exists == 1` admits the state to the
greedy pass. The `bestcnt = 191` literal goes; `bestcnt` starts at 0 (the greedy order and the strict `>` tie rule are
untouched). `PCREC_STAY_SKIP_CAP` (4) replaces the three bare literals (`out[...]`, `pass < ...`, `DfaForm.skip[...]`),
labelled UNMEASURED with its allowlist line citing D211 DIS-3. Byte identity is argued, not assumed: verdict(K) == 1
iff stay(K) >= 192 is exactly the old filter (`bestcnt` reset each pass), so the greedy pass sees the same candidates
in the same order (flipcand's ESTATE-3 simulation: 870 of 870 machines).

### The forms (scalar layer, D210)

Each form is the kit's (D146), keyed by facts the kit derives from the stated set; each carries its measurement card
(D176, memfn/data/cards/, one row per (owner, quantity, ver)) in the change that adds it; each has its plain-loop
reference (`mf_ref_skip_in_set`, `mf_ref_find_byte`, G2's oracle).

| form | pick | shape | text (scalar) | spike arm and verdict |
|---|---|---|---|---|
| table walk | `FF_WALK` | any | today's `while (more && member) step;` through pcrec's hooks | T (today) |
| SWAR-then-memchr, one byte | `FF_SWAR_MEMCHR` | |EXIT| == 1 (or a one-member FIND set) | 8-byte haszero(w ^ e*0x0101..) for the first 64 bytes, then `memchr` bounded by `end`, the lowest flagged byte by ctz (a little-endian target fact; the kit's target table refuses the form elsewhere) | WM: lar x0.047 (A) / x0.014 (B); pwd x0.749 / x0.814 |
| SWAR-then-composite, 2-3 bytes | `FF_SWAR_MEMCHR` | |EXIT| (or the FIND set) 2..3 | haszero OR'd per member for 64 bytes, then the bounded composite: one `memchr` per member per 256-byte chunk, each bounded by the best hit so far (portable: only ISO `memchr`, no glibc `memchr2`) | WM: qd x0.557 / x0.560 (t-1m), x0.187 / x0.125 (tail); js x0.997 / x1.130 (LOSS on B); qs x1.045 / x1.049 (LOSS) |
| sign SWAR | `FF_SWAR_RUN` | EXIT (or the FIND set) == [0x80, 0xff], or STAY == it | `(w & 0x8080..)` per 8 bytes (its complement for STAY) | W: hb x0.125 / x0.124 |
| SWAR not-in-small-STAY | `FF_SWAR_RUN` | |STAY| <= 3 (EXIT large) | haszero-complement: a byte NOT equal to any STAY member, per 8 bytes; reverse by clz | probe S (N4): x0.911 on the priming witness |

The SWAR word test has no false positive at its LOWEST flagged byte (a borrow only propagates upward), which is the
only byte read (highest by clz on a reverse form, where the per-byte test is exact: `w ^ pattern` non-zero bytes).
Every form reads only bytes inside [cursor, end) (memcpy loads within the stated end; a tail under 8 bytes takes the
byte loop), so the D11 n-1 rule, folded into `end` by pcrec, holds.

NEW PICKS: `FF_SWAR_MEMCHR` and `FF_SWAR_RUN` are new `fd_form` values (kit.h), each with its KS4 renderer row
(E-stmt and ADVANCE) and its `wf_wsearch[]` mapping (`MF_WSEARCH_NONE` until a window site reads it; the
`_Static_assert` on `FF__COUNT` moves with them).

CANDIDATE ARMS WEIGHED, NOT ADOPTED (each measured by the spike; the D169 addendum and the closed walk-vs-V1 record
bind):
- THE NEGATIVE CLASS (the owner's suggestion): adopted as the FACT that selects every form above (|EXIT| or |STAY|
  small, or one range: exactly the complement view), REFUTED as a loop body (arm N: `!=` chains, js x1.87, slp x3.41,
  qd x1.20 / x1.24); its range-compare body ties (hb x1.00). So no `!=`-chain form.
- PLAIN memchr (M) as the form: loses on short gaps (js x1.98 / x1.49; qs x1.38 / x1.08); WM dominates it.
- TABLE SWAR (WT, any set): loses every short cell (at x1.36, dw x1.26, slp x1.41); it is the closed V1 shape.
- THE RUN-LENGTH PEEL (R8/R16/R32): dominated by WM where |EXIT| <= 3; loses x1.11-1.16 where its skip half is WT.
- THE RESUMABLE memchr (ideas.md 2026-12-15): its scalar form is REFUTED (flipspike x1.14-1.47); its kit sibling is
  `mfind_text`'s MASK stream, a D197 measuring instrument; arch U-2's trigger (D197's timing run) stands.
- glibc's own composition (R-53: "say what a portable composition reaches first"): the 2-3 byte composite above IS
  that composition, portable (ISO `memchr` only); it reaches qd's x0.54 (B) and loses dense sets (js x1.49 (B)), which
  is why no row takes it by shape alone (below).

### The decision for the FORMS: what may choose a non-walk form

The closed walk-vs-V1 record (§6: "Choosing the form from the cover's term count alone: shape does not separate the
losers") and the D169 addendum ("a set-FIND site uses the WALK; V1 or a wider mask form is chosen only where a
measured or caller-stated regime says the stops are sparse") bind every form above whose set has more than one
member. The spike re-measured exactly that: js (|EXIT| 3) and qd (|EXIT| 2) have the same shape and opposite verdicts.
So:
- ONE MEMBER (|EXIT| == 1, or a one-member FIND set) is not the set-FIND ruling's domain: it is row D1's (one member:
  libc `memchr`, today; deny `fd-d1`). A one-member row may take `FF_SWAR_MEMCHR` by shape, under the
  per-regime verdict.
- 2-3 MEMBERS, OR A RANGE, take a non-walk form only on a STATED REGIME: the analysis object's `byte-rate` mass of
  the stop (EXIT) set at or below a threshold, the threshold the D186 verdict's measured crossover (the spike's in-situ
  crossover is a median run of 16-32 bytes, i.e. mass <= ~31,250-62,500 ppm; labelled UNMEASURED until U4's verdict).
  WHICH PROVENANCE COUNTS is Q-1: the shipped `default` prior is AUTHORED, not measured, and not the subject (N3: it
  says qs's {",\n} runs 75 bytes; in situ they run 9, and WM loses there); a named `--analysis` bundle is caller-stated.
  Under `-e utf8` the prior answers NONE (findings.md §2¶7), so the uniform mass reads and no 2-3 member row fires.

### The R-55 seam: where the k = 1 find reuses it, and where it does not

R-55 (landctx_design.md rev 3.1, `MF_SITE_ABI` 31) built R-53's per-offset statement: `mf_pred`'s conjunction of
`MF_T_SET` terms at offsets from the candidate, each REQUIRED or OPTIONAL, plus a pspans-only `ctx_exact` mark.
- REUSED: the k = 1 find IS that statement with one REQUIRED term at offset 0 (PF, MLINE, LMHIT: `find_site`, today,
  unchanged by this design), and the class-run skip states its STAY set in the same `mf_term` (`pcrec_memfn_term_set`).
  Every form above reads the term through kit_pos.c, the one membership home the R-55 readers also use. R-53's k >= 2
  is the same conjunction at offsets 0..k-1, and the check of offsets 1..k-1 after a k = 1 hit is the reader shape
  `kit_ctx_chain` already renders for offsets -w..-1 (H4).
- NOT REUSED, and why:
  - `ctx_exact` and the widened pspans entry: they are PRESENCE facts (`MF_OP_ALL_PRESENT`); a FIND or ADVANCE site
    stating `ctx_exact` is refused today (compose.c `pres_pred_clear`, window_check.c `wf_old_fields`), and this design
    keeps that refusal. A find's terms are filter terms verified after (R-53: "The site verifies after the find"), so
    the EXACT/HULL mark has no reader on a find.
  - OPTIONAL context terms on a FIND or ADVANCE site: not stated by any unit here (no reader; D77). A k = 1 find with a
    predecessor context is [CAND-SPAN]'s, at k >= 2's event.
  - The reverse direction: R-55's statement has no direction (a pspans entry is forward from its landmark); reverse
    class runs stay on the ADVANCE site's `reverse` (H2, H7).
  - `kit_pres_ctx` / `kit_ctx_chain` themselves: read only presence entries; no ADVANCE reader calls them.

## Design answers H1-H10

- H1 (the reply). Per-state `mf_ask`; verdict `mf_class.exists` (1 skip, 0 step); the carrier exists today; facts
  down: eligible states only (pcrec's three declines applied first, named in the trace), the STAY set once, the walker
  kind; NO order key (pcrec orders); NO budget or cost (the cap is pcrec's constant, DIS-3). "Equal statements give
  equal picks": the verdict reads the set, the walker and the direction only; no row in U1-U2 conditions on the layer
  or the kit's opts (R-54 Amendment 1 asks: it does NOT, so RM-1's gate needs no SIMD or opts arm; U3+ rows that read
  the target or a deny state are asked their arms in their own units). The scoping fact: `mf_site.walker`.
- H2 (range values; render path; reverse; walker kind's home). Widen ADVANCE (H2's FIRST branch): `end` and `subject`
  stated at each builder's first block form (U3 VMSPAN, U5 STAY, U6 PRIMESYNC); hooks kept (DIS-4 (c)). The render:
  a SECOND ADVANCE renderer beside `stmt_advance` in generic.c, chosen by the deciding row's pick (`generic_body`'s
  ADVANCE dispatch becomes a lookup of the pick: `FF_WALK` -> `stmt_advance`, `FF_SWAR_MEMCHR`/`FF_SWAR_RUN` ->
  `adv_search`), KS7. A reverse one-set search stays an ADVANCE site with `reverse` (PRIMESYNC is declared SKIP/ADVANCE;
  `PcrecFind` gains no direction). The walker kind's home: its own field and the kit's one name table (above). Unstated
  values: refused (OBLIG). `serves[]`: the generic arm's contract serves every walker value; `adv_search`'s contract
  serves only the values its rows admit, so the gate declines it elsewhere. Field names co-designed with [CAND-SPAN]:
  `end`/`subject` are the names `PcrecFind` already uses for the same facts (A-SKIP).
- H3 (SP-1's one stop predicate). Not at this design's units: the cap stays pcrec's compare-arm cost (DIS-3). H3
  wakes with SP-1's event or DIS-3's trigger, whichever first.
- H4 (k >= 2). Not designed (non-goal). Its shape, recorded: R-55's per-offset conjunction (REQUIRED terms at 1..k-1)
  after a k = 1 hit, checked in `kit_ctx_chain`'s reader shape; the facts from [CAND-SPAN] (main); KS2's widening to
  `nterm > 1`. Trigger: U4's verdict (C2's scan share is k = 1's first).
- H5 (SP-2, the PF 1/many split). Re-keyed at U4 only, and only as far as U4's forms make text false: the stamp value
  `"byte-class"` stays the caller-facing identity of "the start set has more than one member" (a NOTED DEVIATION row:
  the stamp names the set's shape, not the method; match_api.md's value text is re-worded in U4's spec hunk so it no
  longer names the table walk, D80); the two PF comments that claim the method (`pf_comment_memchr`,
  `pf_comment_bcls`) are re-worded to read the kit's form from the class. Pins: the codegen expectations that match
  those comments (grep at U4).
- H6 (kind and evidence). RM-1: refactor, byte identity, no timing. Every other unit: a CHOICE (D186), judged by
  flipcand's frozen VERDICT RULE table, verbatim (one rule for the kit and main: V1 INVALID, V2 OWNER, V3 PASS, V4
  STOP; floor x1.044; five runs, MED and IQR), scalar the bar, each form's card in its change (D176). The regimes, all
  of them for every verdict: LONG (hb, qd-tail, lar, pwd), SHORT (js, slp, at, dw), MID (qs: the measured loss), the
  five flipcand regimes (rare, dense, LIT, RANDOM-LIKE, 512-byte chunks), and the bench cells. The unknown-subject
  default stays the walk (D169 addendum).
- H7 (the reverse machine). No reverse BLOCK form is admitted on a DFA STAY site in this design (U5 is forward only;
  its reverse half needs the reverse machine measured first, D13 and the `pick_skip_states` comment). PRIMESYNC's
  reverse sync scan (U6) is not a DFA reverse machine: its walker is PRIME and its window is at most the priming bound
  (300 in the witness). No form uses `memrchr` (a GNU extension; the Mac's libc lacks it): reverse forms are SWAR.
- H8 (C1's limit). Scalar CAN close most of high-byte-run (sign SWAR x0.124 (B): x11.1 to about x1.4, an inference)
  and part of quoted-delim-match (composite x0.54 (B) on t-1m: jit x4.0 to about x2.2), but only on a stated regime
  (Q-1); quoted-delim's remainder is SIMD-shaped and is REPORTED as not closable by scalar (R-53's D210 amendment).
- H9 (flags, stamps, abi clause). No public flag bit (`flip-flag-budget`). Kit options rows (D212 add. 3; options.def
  `MF_OPT_DENY`, each with its cli.md and kit-spelling spec hunks): `stay-seed` (U2), `span-exit` (U3), `fd-set`
  (U4), `stay-exit` (U5), `prime-swar` (U6); none for `S192` or `S-prime` (each is today). No decision stamp: D81's
  candidate has no reader (D77); if one is ever added it is an interface event with register row 7a first. DIS-6's
  table-removal clause meets U5 only: a `stay<K>` table no longer emitted is PROGRAM bytes (D207's selection clause, a
  (B) re-pin at the same abi), because the table is a function-local `static const` that no caller names; match_api.md
  §6¶18's "a moved table" concerns the INTERFACE tables (`rx_info`, exported names), and U5's spec hunk says so in that
  paragraph (D80) so the two clauses cannot be read against each other.
- H10 (the trace). `MFSTAY`, one line per offered or declined state, in the `PCREC_CAND_TRACE` build: `machine
  direction state stay_count verdict|decline=<accept-varies|scan-edge|prefilter-s0|empty> row=<id> chosen=<0|1>
  order=<n>`; plus one line per machine `cap=<4> accepted=<n>` (the DIS-3 trigger's count, K35: a script counts it).

## Units, in order

Each unit: its kind, its gate, its plants (ids S-TBD from main), its deny, its Linux legs (Measurement plan).

- U0 RM-5 (main; LANDED, unit 2a): the one pure-stay primitive `dfa_edge_stays`. Premise P2.
- U1 RM-1, THE M2.1 DELEGATION (kit + pcrec, one landing; REFACTOR, BYTE-IDENTICAL, a mover is a STOP). Kit: the
  `walker` field and its refusals (the seam event, `MF_SITE_ABI` next); kit_pos.c `kit_pos_exit`; slot `FD_STAY` with
  `S192` and `S-step`; renderer row `adv-walk`; the STEP-define refusal. pcrec: every ADVANCE builder states `walker`;
  `pick_skip_states` asks `mf_ask`; `PCREC_STAY_SKIP_CAP` with its allowlist line; `MFSTAY`. GATE: emit_sweep both bases
  identical, plus the `-fno-scan-edge` arm with its `DIFFER_PINS` floor written as 0 differing patterns (the floor
  rev 3 found missing); run_arm_pins adv-stay-*, adv-edge-*, adv-vmspan* unchanged; run_codegen_tests.sh (the M2.10
  "skip-ineligible" assertion among them); start_readers_check.py; the cap/tie witness N2 (12 tables, and `MFSTAY`'s
  `accepted=6` on it: K35); G2: the slot's rows against the reference over generated sets, the refusals. PLANTS (by
  name): `S192` at 193 (the 5 tables at exactly 192, N1, move: byte identity catches); `fd_scope` without the walker
  test (EDGE and VMSPAN sites enter the slot: `adv-edge-unbounded`'s pin catches); pcrec reading `exists` inverted;
  the `prefilter_owns_start` decline removed (UNBOUND at T: the gate lane finds its witness through `MFSTAY`'s
  `decline=prefilter-s0` count, K35, before the plant is filed); `kit_pos_exit` returning the STAY set (G2's
  reference catches). The sabotage rows re-aimed: S01, S78 (`pick_skip_states`), S1079 (`fd_find`). No timing leg.
- U2 E's ADMISSION (kit side of [FLIP-LOSSES] unit 6; CHOICE). `MF_WK_DFA_SEED` (a value: `MF_SITE_ABI` step) stated by
  main's accessor at E's wiring; row `S-seed` (first form: every offered seed-column state, no threshold, flipcand's
  "conditions on none of them beyond stated"); deny `stay-seed`. VERDICT: flipcand's E verdict (arm A main at its
  unit 6; arm B + E), one verdict, not a second. GATE: its verdict PASS, `MFSTAY` `accepted > 4` counted over the flip
  population and the bench set (DIS-3's trigger: reported to main if met; the cap still keeps the 4 largest).
- U3 THE VM SPAN EXIT FORM (FU-1's VMSPAN event; [OPT-NEG]'s VM instance; lossread C4; CHOICE). pcrec: `vm_span_advance`
  states `end` (`lim_` or `subject_length`, per its `more`) and its term becomes a fact. Kit: slot `FD_SPAN` (walker
  VM_SPAN, stride 1, unbounded: `span_hi == MF_SPAN_UNBOUNDED`, `count` NULL) with row `V-exit1` (|EXIT| == 1 ->
  `FF_SWAR_MEMCHR`), `V-range` (EXIT a sign range -> `FF_SWAR_RUN`), default `FF_WALK`; `adv_search` renderer; deny
  `span-exit`. Counted spans ({n,m}) and VMSTRIDE stay on the walk. GATE: verdict per H6 on the C4 cells (lar, pwd)
  and the short-line regimes (512-byte chunks; a newline-dense LIT); answer identity over the corpus at
  `--engine=vm`; G2 over generated sets and ends.
- U4 R-53 k = 1 SET FORMS ON FIND SITES (CHOICE; CONDITIONAL on Q-1). KS1 FIND slot rows before `R7w`: `F-sign` (the
  set == [0x80, 0xff] -> `FF_SWAR_RUN`) and `F-set` (2..3 members -> `FF_SWAR_MEMCHR`, widening PAIR's two-stream
  form from window frames to E-stmt: KS4's renderer row), both conditioned on a stated regime (the stop set's byte-rate
  mass at or below the verdict's threshold, from a provenance Q-1 admits); deny `fd-set`; H5's spec and comment hunks.
  GATE: verdict per H6 on hb, qd (t-1m and tail), js (must stay the walk), slp; the `byte-class` stamp's tests.
- U5 THE STAY EXIT FORM (FU-1's STAY event; DIS-6's trigger; DEFERRED). Forward `stay_advance` states `end` and
  `subject`; rows `S-exit1` for |EXIT| == 1 on a forward DFA_STAY; DIS-6's reply as reading C: `mf_class` gains
  `reads_member` (1 iff the text reads the site's `member` hook, i.e. pcrec's `stay<K>`; an `MF_CLASS_V` step) and
  `emit_machine_tables` emits `stay<K>` only where it is 1. TRIGGER (D77): a measured cell where a forward STAY site
  with |EXIT| == 1 carries the cost (none today: the spike's STAY cells are qs (|EXIT| 2, a LOSS) and eq (null);
  run_bench.sh's THROUGHPUT (e) `=[^\n]*!` is the first candidate to measure).
- U6 THE PRIMING WALK (`prime-span-in-unit`; R-51's two loops; [PRIME-SPAN]). pcrec delegates both sync loops of
  `prime_walk_emit` through `pcrec_memfn_advance_site` (walker PRIME; forward priming's REVERSE skip, reverse priming's
  forward skip; `end` = `low`/`high`); the manifest row PRIMESYNC goes `delegated` and the C12 row is deleted (R-51's
  REPLACE). Kit: rows `S-prime` (the walk: the delegation, R-51's "no kit build" for the walk) and `S-prime-swar`
  (a CHOICE: |STAY| <= 3 or |EXIT| <= 3 -> `FF_SWAR_RUN`); deny `prime-swar`. THE REST IS PCREC'S, and N4 says it is the
  larger part: the row walk over the run (`for (; position < at; position++) row = next[...]`) is a dependent table
  chain, not a search; where every non-sync byte is ONE prime class, the row after L run bytes is a pure function of
  (the sync row, min(L, the chain's saturation)) and can be ONE lookup (probe J: x0.516 alone). That is the boundary
  transition, pcrec's (R-54: "The boundary transition stays pcrec's"): a note to main (Q-3), not a kit unit.
- U7 SIMD-LAYER FORMS (optional, last; D210). vany.c's `mf_kernel_find_any` as the SIMD form of `F-set`/`V-exit1`
  under `-fmemfn-simd`; reported against pcrec's own scalar artifact only; never decides a verdict.
- NOT SCHEDULED: [OPT-3-RUNEND] (a) (a below-192 self-loop admission: priced a loss); arch U-1 (the hybrid
  prefilter's `[^\n]` label state `rx_s53` has NO stay site today: Q-2); the VM bitmap-to-table member change (Tb: a
  pcrec T4 form, D139 item 2: Q-4).

FOLD / SUPERSEDE (R-53 asks): [MEMFN-PAIRSTOP] is FOLDED: its "any two-byte set at any window position" is row PAIR
(built) plus U4's `F-set` (the same k = 1 two-member find at the E-stmt frame, and three members); its plan row closes
when U4 lands. [MEMFN-PAIRSIMD] is SUPERSEDED by vany.c (K 2..3, built, unrouted) as U7's form; its row closes as
superseded now (PLAN, main's).

## Measurement plan

THE RULE: flipcand_design.md's VERDICT RULE table, verbatim (H6). Metric per cell kind as there: population cells
instructions:u; representative cells cycles:u (`taskset -c 7`, serial, under `scripts/boxlock run`, in a timing
window). Arm A = the tree the unit lands on with the unit's deny row (`--memfn=no-<row>`); arm B = the same binary
without it: one binary, one axis (V1 INVALID otherwise, checked by emit diff before any clock).

REGIMES (H6). Representative cells (the spike's ten, `spanspike_evidence/linux/cells.tsv`, on the bench's real
subjects and their synthetic twins) plus: U2 flipcand's E population; U3 lar on `t-hyb-logline-16k`, pwd on
`t-evil-match-60k`, and the `[^\n]` span on 512-byte chunks and on a 20-byte-line synthetic (the short-line regime
nobody has timed); U4 hb, qd (t-1m, tail), js, slp, and the `--analysis` arm per Q-1; U6 the priming witness on the
N4 subject and on the bench's lookflip subjects.

THE CARDS (D176): each of `FF_SWAR_MEMCHR` (one byte; 2-3 bytes), `FF_SWAR_RUN` (sign; not-in-STAY) adds its row to
memfn/data/cards/kit-kernels.tsv in its unit, measured by the spike's crossover kernel (`linux/xover.c`, both laws,
L = 1..8192) on the Linux box.

LINUX LEGS (exact commands; the unit's build lane writes the job file named; main queues; `NNN` is main's number):
- U1: none (byte identity).
- U2: flipcand's unit-6 E verdict job (main's; no second job).
- U3, U4, U6, each the same shape (`<u>` = u3 | u4 | u6, `<tip>` the unit's branch tip):

      cd /home/pcrec/projects/pcrec
      git fetch origin lane/spans-<u> && git worktree add worktrees/spans-<u> <tip>
      scripts/boxlock run -- make -C worktrees/spans-<u> -j16 build/pcrec
      git -C worktrees/spans-<u> show <tip>:docs/dev/lanes/spans_<u>_evidence/linux/NNN-kit-spans-<u>-timing > /dev/null
      scripts/boxqueue add --name NNN-kit-spans-<u>-timing worktrees/spans-<u>/docs/dev/lanes/spans_<u>_evidence/linux/NNN-kit-spans-<u>-timing
      # verdict: python3 -I worktrees/spans-<u>/docs/dev/lanes/spanspike_evidence/compare.py \
      #   <the unit's Mac cells tsv> worktrees/spans-<u>/build/spans-<u>/out/cells_linux.tsv

  The job file is spanspike's `150-kit-spanspike-timing` with its `xform.py` arms replaced by the built binary run
  twice (arm A `--memfn=no-<row>`, arm B default), keeping its answer check before any clock, `taskset -c 7`, `perf
  stat -e cycles:u,instructions:u`, and the declarations `TIMING; idle-ok; cap 3600; est 900; patience none`.
- The cards: `scripts/boxlock run -- python3 -I docs/dev/lanes/spanspike_evidence/linux/gen_xover.py` then the
  job's xover leg (spanspike's own), its rows appended by the unit lane.

## Questions for main and the owner

- Q-1 (OWNER; asked through main) MAY A FORM ROW READ THE SHIPPED PRIOR AS THE "STATED REGIME"? THE QUESTION: for a
  stop set of 2-3 bytes (or a byte range), the kit can search with memchr-style forms that win hugely when the bytes
  are rare and lose when they are common. Your walk ruling says "use the walk when the subject is not known". pcrec
  ships a hand-written byte-frequency table (the default analysis); a caller can also name a measured one
  (`--analysis`). Does the shipped table count as knowing the subject? RUN EXAMPLE: `(["'])(?:(?!\1)[^\\]|\\.)*\1`
  (quoted-delim) searches for `"` or `'`: the shipped table says 1 byte in 219, and the search form runs x0.54 of
  today on Linux; `\b(?:true|false|null)\b` searches for `f`, `n`, `t`: the table says 1 in 8.4, and the same form runs
  x1.13 (slower): the table separates them. But `"[^"\n]*"` (qs): the table says 1 in 75, the real runs are 9 long
  (inside quotes), and the form is x1.05 (slower). LEANING: NO for the shipped table (it is authored, not measured,
  and qs shows it misleads on structure); YES for a caller-named analysis. CONSEQUENCE of YES: U4's rows fire by
  default where the table's mass is low; C1's two cells close as far as scalar can; qs-shaped sites can lose about 5 %
  (that regime goes to you before any narrowing). CONSEQUENCE of NO (the leaning): by default those cells keep today's
  walk, so G4's two cells stay losses in the default artifact (reported, D210), and they close only under `--analysis`.
- Q-2 (MAIN) THE HYBRID's `[^\n]` LABEL STATE (arch U-1; lossread C4's first walk): `rx_s53` in logparse's hybrid
  prefilter steps `[^\n]` one byte at a time with no stay site at all (spanspike). Is giving the label representation
  a STAY site (so U1's slot and U3-style forms reach it) main's next pcrec unit, or does it wait? LEANING: main's, after
  U3's verdict on the VM span (which covers lar's other site). RUN: `build/pcrec -p rx --features all --pattern
  '^(?:(?:kern|user|mail|daemon|auth|syslog|cron)\.(?:emerg|alert|crit|err|warning|notice|info|debug)): (.*)$'`, grep
  `rx_s53`.
- Q-3 (MAIN) THE PRIMING ROW-WALK JUMP (U6's pcrec half): N4 measured it at x0.516 alone (the kit's sync skip x0.911).
  LEANING: main builds it with U6 (owner's "proceed with what is needed to complete"); its validity condition is
  pcrec's (every non-sync byte one prime class; the chain's saturation). CONSEQUENCE of not building it: U6 recovers
  about 9 % of `(?<!x{300})c+`'s x2.7. RUN: `spansdes_evidence/prime/README.md`.
- Q-4 (MAIN) THE VM CLASS TEST AS A TABLE (spanspike's Tb): the bitmap test `(bitmap[b >> 3] >> (b & 7)) & 1` as a
  256-byte table read, no skip, ran lar x0.491 (B), dw x0.872 (B), no regression (Mac x0.98-1.01 elsewhere). It is
  pcrec's T4 member text (D139 item 2), not a kit form. LEANING: main files it as its own row with this evidence.
- Q-5 (MAIN, FYI) `MF_SITE_ABI` steps: U1 (the field), U2 (DFA_SEED), U6 (PRIME). R-55's Asked (5) asked whether R-55's
  step is the same event as kit RM-1's: it was not (31 landed at LC-1a); U1 is the next number at its landing.

## Standing questions (docs/design/CLAUDE.md)

1. Measurement regime: RELEVANT. Every timed number names its box (Mac directional, Linux verdict), compiler (gcc-16
   on the Mac, gcc 15.2 on Linux), libc (macOS libc vs glibc AVX2 `memchr`: the spike's crossover moves from 32 (A) to
   1-2 (B) for memchr on non-periodic runs, so a Mac-only crossover never sets a threshold), regime (periodic vs
   geometric runs; hit vs miss; whole subject vs 512-byte chunks). The prior's masses (N3) are a compile-time fact, not
   a timing. A regime that flips a verdict is the row's condition, discussed with the owner first.
2. Independent control: RELEVANT. U1: today's emitted bytes (emit_sweep at both bases and the `-fno-scan-edge` arm)
   and the arm pins, written before any row exists; the EDGE/VMSPAN pins control the scope. Forms: G2 against the
   plain-loop references `mf_ref_*` (not sharing the form's text), over generated sets and ends; the answer check
   before every clock (match count and span hash vs arm A). The census populations are counted by scripts
   (stay_census.py, `MFSTAY`), never by name (K35). Each plant's witness is named above and must reach its site
   ([MECH-REACH]); the unbound `prefilter_owns_start` decline gets its witness before its plant.
3. What moves when data is regenerated: RELEVANT. `S192`'s 192 and every later threshold are labelled row data
   (`basis`, D149); a re-measured threshold moves PROGRAM bytes only (a (B) re-pin at the same abi, D207), never an
   interface. A new `MF_SITE_ABI` or `MF_CLASS_V` value is a kit seam event, not an artifact abi event. A regenerated
   `default` prior moves U4's picks only if Q-1 is answered YES (then emit_sweep sees it). The cards are append-only by
   version. `PCREC_STAY_SKIP_CAP` is an allowlist entry, not a registry row: no `--list-limits` byte moves.

## What is deleted

- U1: `bestcnt = 191`; the three bare 4s (one named constant replaces them); the scanedge.c and emit_dfa.c comment
  cites of `pick_skip_states` that say it "chooses" re-worded to "orders and caps the kit's verdicts".
- U3: VMSPAN's "descriptive only" clause. U5: STAY's, and the unconditional `stay<K>` loop. U6: the two hand sync
  loops and their C12 row.
- PREVENTED by the shape: a second finder for the class-run skip (slot STAY composes KS1); a pcrec `memchr2`/`memchr3`
  row or stamp; a second complement home; a per-consumer skip site for E, [OPT-NEG], [PRIME-SPAN]; a `!=`-chain form.
