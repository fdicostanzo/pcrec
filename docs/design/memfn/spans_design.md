# R-54 [CLASS-RUN-SKIP] with R-53 at k = 1: the class-run skip and the one-set find (the kit's design)

STATUS: PROPOSED rev 1 (lane spansdes2, opus, 2026-12-20; a FRESH author, from review r259's ruled findings).
Rev 0 (lane spansdes, 2026-12-20) was reviewed by r259 (docs/dev/reviews/2026-12-20-r259-memfn-spans-design.md):
NOT READY. Not yet reviewed at rev 1 (review number from main). NO BUILD GO: this note designs; nothing here is
built. Branch lane/spansdes2, cut from the kit branch lane/memfn-spans at 1022bd6ed.
ARCHITECTURE NOTE OF RECORD: docs/design/spans_arch.md rev 3 (ACCEPTED after r238, r239). This design stays inside its
site map (S1-S17, KS1-KS8). Where r259 F13's ADOPTED general form departs from the note's slot layout, the section
"Departures from the accepted note" names every note section it supersedes, for main.
RULINGS READ (verbatim where short; full text in docs/dev/decisions.md): D1; D144 (item 4); D169 and its addendum;
D176; D186 (+ add. 2); D195 (+ add. 1); D197; D207; D210; D211 (DIS-1 B, DIS-2 C, DIS-3 pcrec's cap, DIS-4 (c), DIS-5
(i) B / (ii) B, DIS-6 A for now, register row 52 literal) and its addendum 1; D212 (add. 1, add. 3); R-53, R-54 (+
Amendment 1), R-55 (memfn/docs/requests.md); r259's Manager's ruling (binding); this lane's rulings file R1-R3
(main, 2026-12-20: R1 [PRIME-SPAN]'s census-first STANDS; R2 Q-2/Q-4 HELD, only [PRIME-SPAN] excepted; R3 the
IDENT_MEMFN check is main's plan row). Owner, quoted where they bind: R-53 ("the R53 item has a suggested approach of
looking at the negative class but consider it a suggestion"); `prime-span-in-unit` ("The spirit of the hold is to
avoid structural optimizations that need predicate examples. This is not that. Proceed with what is needed to
complete."); `kit-design-under-hold` ("The kit work is not held by optimization hold as its stuff is not structural
in that way"); `exit-set-form` ("confirm. Sending only the exit bytes presumes an implementation"); `flip-flag-budget`
("no public bit at design time; a mechanism still slower after the discussion waits for [FLAG-DEMOTE] first").
EVIDENCE: this lane's docs/dev/lanes/spansdes2_evidence/ (the premise test, the forms prototype, the splices, the U1
order and stay counts, the verdict reducer); rev 0's docs/dev/lanes/spansdes_evidence/ (the stay census, the prior's
masses, the priming probe); the precheck spike (docs/dev/lanes/spanspike_report.md; `A` = Mac, `B` = Linux); flipcen's
C-E1. Mac numbers are directional (D144 add. 1); verdicts are Linux's.

## REVISION 1 (what changed from rev 0, in one place)

- THE FORMS (r259 F1-F3, F12): every admitted form names its EXACT per-byte test; no form uses a borrow (`haszero`)
  test. The forms are EXISTING members: D1's libc `memchr` (one member, forward), PAIR's two-stream leapfrog (two
  members, forward), V1's one-shot word test (a sign cover term, or the complement of one byte; both directions).
  No new `fd_form` value. The SWAR head on shape-only one-member rows is DROPPED (D1's pure-libc form). Three-member
  sets and the reverse `|EXIT|` arm are not admitted (recorded, prototyped, D77/D197).
- THE BOUND (F3, F11, F14): stated in `PcrecFind`'s spelling through the kit's EXISTING hooks `s`, `n`, `floor` and
  field `end_back`; `c` may exceed the end at entry; every form opens with the bound's exit; `n - end_back` is formed
  only inside it. No new `end` fact.
- THE SLOTS (F13, ADOPTED): slot STAY carries only the ADMISSION (skip or step); the FORM question is slot FIND's one
  row set, its scope widened per walker to SKIP/ADVANCE and reverse. One deny per form row.
- U1 (F4-F10): the admission is answered by `mf_ask` through a new ask branch (`exists 0` for step); the define path
  of an admitted site is TODAY's (slot FIND does not see ADVANCE at U1), so no renderer row, no arm-identity reader
  and no routed-site reader moves; pcrec asks in sorted order and stops at the cap; register row 52's ride-along is
  CARRIED.
- U6 (F15, R1): split into the census (first; REPORTS before any wiring builds), the delegation (a byte-moving
  refactor), and the choice.
- The Linux legs (F18) are a job spec whose statistic is the verdict rule's, with a reducer prototyped and drilled.
- Q-1 rewritten with the owner's rate-source rulings (F21); Q-2/Q-4 are PCREC rows, HELD (F23, R2).

## Goals

Priority order for conflicts: G1 > G2 > G3 > G4. Each measurable on the box named in "Measurement plan".

- G1 NO REGIME SLOWER THAN TODAY (who: every pcrec user; the default artifact). Measured: flipcand's frozen VERDICT
  RULE (flipcand_design.md, "THE VERDICT RULE, ONE TABLE"), no regime LOSE at any unit; U1 and U6b by byte or answer
  identity; arm A of every timed unit restores TODAY's bytes (checked by the V1 emit diff before any clock).
- G2 CLOSE THE VM-SPAN HALF OF LOSSREAD C4 IN SCALAR (who: the bench's C4 cells; D210). Measured: U3's arm B vs arm A
  (`--memfn=no-fd-d1`) on lar (`t-hyb-logline-16k`) and pwd (`t-evil-match-60k`): regime PASS. The vectorscan ratio
  of `logparse-atomic-removed` (x18.7 today) is REPORTED, not targeted: the cell's other walk is the hybrid label state
  (F4, Q-2, HELD under D212 add. 1, R2), and lossread's instruction split leaves at least ~66 % of today's
  instructions with the VM span free (an instruction-count inference, on the order of x12 vs vectorscan). Closing C4 to
  x3 needs Q-2's site: that is pcrec's row, not this design's goal (r259 F17).
- G3 ONE HOME PER QUESTION (who: the kit and main's maintainers; the note's Goal 1). Measured by grep at each landing:
  the 192 rule appears once (row `S192`); the complement of a stated set is taken in one place (kit_pos.c
  `kit_pos_exit`); every ADVANCE site states its walker kind in one field; no `fd_form` value is added; one row set
  answers "which text finds the first byte of X".
- G4 C1's TWO CELLS: CLOSE WHAT SCALAR CAN UNDER A STATED REGIME, REPORT THE REST (who: the bench; R-53's D210
  amendment). Measured: `high-byte-run` and `quoted-delim-match` ratios vs their competitors under U4's regime rows; a
  cell scalar cannot close, or that only an `--analysis` compile closes, is reported as such, never handed to SIMD.

NON-GOALS: a SIMD default (D210); k >= 2 (H4); the image form (D212 add. 2); [OPT-3-RUNEND] (a)'s general self-loop
admission; a frame change on the STAY seam (DIS-4 (c)); a per-machine plan call (DIS-2); a one-member inline SWAR
finder (D197: FF_MFIND is an instrument, never a pick); a re-open of walk-vs-V1 §6 (nothing measured here argues for
one); pcrec's hybrid label-state site (Q-2) and the VM table member (Q-4), HELD (R2).

## Premise test and today numbers

THE PREMISE TEST (the brief's; both reproduce, so the review's answer findings stand):
- F1: `docs/dev/lanes/spansdes2_evidence/premise/f1_rev0.c` (rev 0's text: classic `haszero` + clz, reverse;
  `gcc-16 -O2`): minimal EXIT {'x'}, "aaaaaaxy", c = 8, end = 0: plain 7, form 8; exhaustive over every 9-byte
  subject on {x, y, 0x00, 0x80, 0xff}, every (c, end): 926,115 failures in 107,421,875 calls (`f1_rev0.out`).
- F3: `premise/f3_view.sh build/pcrec <scratch>` (`a.*b\b`, `--features all --emit-main`, a probe before the
  `rx_forward_stay1` loop): subject `abc` enters at `c=3 n=3 end=2`, rev 0's `memchr` length `end - c` =
  18446744073709551615 (`f3_view.out`).

TODAY NUMBERS (lane/spansdes2 at 1022bd6ed, built `make -j8 CC=gcc-16 build/pcrec`; `W` = the worktree):
- P1 `grep -n 'define MF_SITE_ABI' $W/memfn/include/memfn.h`: 31. Its readers: `git -C $W grep -c 'MF_SITE_ABI' --
  '*.c' '*.h' '*.py' '*.sh' | wc -l`: 78 files (memfn/src, memfn/tests/g2, src/gen/memfn_sites.c, lane probes).
- P2 `dfa_edge_stays` is `static` in src/gen/emit_dfa.c; scanedge.c spells the stay test inline three ways
  (`grep -n 'nx == s\|t == p\|t == s' $W/src/opt/scanedge.c`: lines 459, 505, 586, 604) (register row 52's ride-along).
- P3 the kit's bound hooks exist and are FIND's: `grep -n 'MF_FIELD(\(s\|n\|lo\|floor\|end_back\),'
  $W/memfn/src/fields.def`: `s`, `n` ("the read limit"), `floor` (EXEMPT: "rows that do not serve a STATED floor
  decline"), absent class HOOK; `end_back` OBLIG ("0 is hi = n"). `PcrecAdvance` (src/gen/memfn_sites.h) states
  `subject` (copied to hook `s` by `pcrec_memfn_advance_site`), no `n`, no `floor`, no `end_back`.
- P4 `fd_scope` (memfn/src/finder.c) admits FIND/STMT forward one-term sites to slot FIND and ALL_PRESENT spans to
  PRES; every ADVANCE site is outside it. `select_arm` (compose.c) walks `arms[]` when `fd_find` returns `FD_NO_ROW`;
  the walk ends at `generic` (the last row) for every ADVANCE site today.
- N1 THE STAY CENSUS (rev 0's `spansdes_evidence/stay_census.py`, its tsv re-counted): 6,229 patterns, 578 refused,
  165 `stay<K>` tables over 81 patterns (`awk -F'\t' 'NR>1 && $4!="" {print $2}' stay_census.tsv | sort -u | wc -l`;
  rev 0's 82 counted the header, r259 F27). |EXIT| 1: 44 tables (forward 7, anchored 19, retry 6, reverse 12); |EXIT|
  2: 69 (forward 32); 130 of 165 at |EXIT| 1-3. 24 tables at stay 192-194, 18 of them `\W`-shaped (|EXIT| 63); the 5
  tables at exactly 192 (4 patterns, tests/possessify/composition_d27.rxt) have |EXIT| 64.
- N2 THE CAP/TIE WITNESS `a[^\n]*b[^\n]*c[^\n]*d[^\n]*e[^\n]*f` (`spansdes2_evidence/u1/stays.py`, an INDEPENDENT
  count from the emitted transition tables): forward 7 states at stay >= 192 of which s0 is prefilter-owned (6
  eligible), reverse 5, anchored 5; 12 tables emitted (the cap binds on all three). The K35 line is per machine:
  6 / 5 / 5.
- N3 THE SHIPPED PRIOR'S MASSES (`spansdes_evidence/prior_mass.txt`): EXIT {\n} 9,969 ppm; {",'} 4,569; {f,n,t}
  119,624; {",\n} 13,292; [0x80,0xff] 256; {=} 3,323.
- N4 THE PRIMING WITNESS (`spansdes_evidence/prime/README.md`, Mac, 1 MiB): today x2.72 vs `--engine=vm`; the kit's
  reverse sync skip alone x0.911 of today (8.9 % of today's time, 14.1 % of the LOSS); pcrec's row-walk jump alone
  x0.516 (76.7 % of the loss); both x0.429 (r259 F27's arithmetic). The subject generator is in rev 0's lane report
  only (seed 7, sha256 prefix c43da2dd8cac7030); the census unit (U6a) commits its generator.
- N5 E's POPULATION (flipcen C-E1): 24 cells (7 machines) with >= 5 % of their bytes in seed-entered runs over 6;
  0 of 621 bench cells; no machine has more than 4 eligible seed states at stay >= 32; 7 machines have 8 at stay >= 1.
- N6 THE ASK COST (`spansdes2_evidence/u1/stays.py` on the product witness `A[^\n]*a|...|F[^\n]*f`): forward 5,869
  states, every one with a non-empty stay set, 3,913 at >= 192, 132 DISTINCT stay sets; in rev 1's order (count desc,
  index asc) the first 5 asks accept 5 (`asks_to_cap+1=5`). Today's mf_ask on a STAY-shaped site: 2,257 ns/ask (r259
  SOUNDU1-5, Mac, askbench).
- N7 THE 191/192 PAIR (`build/pcrec -p rx -o t.c --pattern ...; grep -o 'rx_[a-z]*_stay[0-9]*\[256\]' t.c`):
  `a[\x41-\xff]*\n` (stay 191) emits no stay table; `a[\x40-\xff]*\n` (stay 192) emits forward, anchored and lmverify
  `stay1`.
- N8 U5's |EXIT| 1 FORWARD WITNESS: `a(?:$|.)*` (tests/base/eol_scan_avoidance.rxt; census sha 01ec04e5faca6df3):
  `rx_forward_stay2` and `rx_anchored_stay2`, EXIT {\n}, both VIEW sites (`scan_position + 1 < subject_length`).
  run_bench.sh's (e) `=[^\n]*!` has |EXIT| 2 on every table (r259 F26) and is not a U5 witness.

## The rulings re-read: where each changes the architecture note

| note's text | ruling | what changes here |
|---|---|---|
| DIS-1 A, A', B | D211 DIS-1 B; add. 1 | pcrec states the STAY set ONCE; EXIT and its members are kit_pos.c's (`kit_pos_exit`, KS8), taken at the first reader (U3). |
| DIS-2 A-D | DIS-2 C | One PURE `mf_ask` per asked state; the verdict is `mf_class.exists` (1 skip, 0 step), answered by a NEW ask branch (no code answers `exists 0` for a decided step today: r259 F6). No order key. |
| DIS-3 (i)-(iii) | pcrec's cap | pcrec keeps eligibility, order (count desc, index asc) and the cap; `PCREC_STAY_SKIP_CAP` (4) is one named constant, UNMEASURED, on a cited limits_check.sh allowlist entry. Trigger: a machine with more than 4 kit-accepted states, counted in the trace build. |
| DIS-4 | (c) | No frame change; hooks kept. |
| DIS-5 (i)/(ii) | B/B | `mf_site.walker`, its own field, at U1. The bound per builder at its first reader, in `PcrecFind`'s spelling (below). |
| DIS-6 | A for now | Trigger: the first form not reading `stay<K>` on a STAY site: U5. |
| register row 52 "else" | literal: RM-5 first; RIDE-ALONG (r246 GENFORM-1) | RM-5 is on the branch. The ride-along ("at the next unit that touches ... kit RM-1's delegation (D211), move `dfa_edge_stays` to an inline beside `pcrec_scan_has` ... and route scanedge.c's three remaining spellings through it") is CARRIED by U1's pcrec hunk (r259 F10). |
| H9 "no kit deny bit either" | D212 add. 3 (`flip-deny-public: A`, R-55's row only); D144 item 4; D195 | UNCHANGED (r259 F22): no flags-word bit. Each byte-moving kit row owes its OFF-arm options row by D144 item 4 (options.def's header); whether it is CALLER-FACING is D195's rule as add. 3's Read-as sentence applies it, subject to main's [KIT-DENY-CLASS], whose trigger ("the next `MF_OPT_DENY` row") U2 FIRES. |
| D169 addendum ("a set-FIND site uses the WALK; V1 or a wider mask form is chosen only where a measured or caller-stated regime says the stops are sparse or irregular") | binds every multi-member and mask form | PAIR (two members) and V1 (a mask) on any site are regime-gated rows: [MEMFN-REGIME]'s first instance (its trigger: "a measured or caller-stated landing regime exists at the call"). |
| D1 / D169 base ("one-byte sites keep LIBC (D1)") | binds one-member forms | A one-member forward stop is D1's libc `memchr`, by shape, on ADVANCE sites too (r259 F12 ruling). |
| D197 (FF_MFIND "a measuring instrument only. It is never a pick") | binds every inline one-member finder | No inline one-member SWAR form is admitted anywhere; a reverse one-member stop takes the walk. |
| D186 add. 2 ("I'd say if no analysis is provided, use the default." "The default is by encoding as well.") | the rate a row reads | Q-1 is posed with it: leaning (B) NARROWS it for the regime rows; the owner decides. |
| D212 add. 1 item 3 (holds "[CLASS-RUN-SKIP]'s own units past RM-5, new opt rounds"); kit exempt | scope of the hold | U1: a byte-identical refactor (no optimization). U2: E's (flip units a census justifies proceed). U6: `prime-span-in-unit` (the one exception, R2). The kit halves of U3-U5, U7: kit-exempt. The PCREC fact hunks of U3-U5 (stating `n`/`end_back`/`floor`, H5's comment and spec hunks) exist only to feed kit forms: the kit READS them as kit work; main CONFIRMS that reading (Q-6). Q-2, Q-4: PCREC rows, HELD (R2). |
| `prime-span-in-unit` (leaning was: unscheduled) | owner: "Proceed with what is needed to complete."; R1 | U6, with [PRIME-SPAN]'s census FIRST: the census REPORTS before any wiring builds (U6's gate). |
| R-53 "scalar AND SIMD-layer forms" | D210 | SIMD optional (U7), against pcrec's own scalar only. |
| r259 F13 (ADOPTED) | binding | Slot STAY = admission only; slot FIND = the one form row set, scope widened. See "Departures". |

## The design

### The statement (facts down)

THE WALKER KIND (DIS-5; a kit SEAM event at U1: `mf_site` layout, the next `MF_SITE_ABI`). A field appended LAST to
`mf_site`: `uint8_t walker`, enum `mf_walker`, with the kit's one name table (`walker_name[]`, designated, beside the
enum); pcrec's trace prints through the kit's accessor. Values, each landing with its first reader:

| value | stated by | first reader | lands |
|---|---|---|---|
| `MF_WK_UNSTATED` (0) | every non-ADVANCE site | the refusals | U1 |
| `MF_WK_DFA_STAY` | `stay_advance` for every DFA machine reaching `pick_skip_states`: forward, reverse, anchored, retry, LANDMARK (`dfa_dir_landmark` -> `dir_rev_skip`: a reverse DFA STAY site, r259 F9/F27), lmverify | slot STAY's scope | U1 |
| `MF_WK_DFA_EDGE` | `edge_advance` | the refusals (EDGE is in no scope) | U1 |
| `MF_WK_VM_SPAN` | `vm_span_advance` (VMSPAN and VMSTRIDE; `nterm` separates them) | slot FIND's ADVANCE scope (U3) | U1 |
| `MF_WK_DFA_SEED` | `stay_advance` for a state in the primed/seeded start-index column (main's accessor at E's wiring) | row `S-seed` | U2 (`MF_SITE_ABI` step) |
| `MF_WK_PRIME` | the PRIMESYNC builder (both of R-51's sync loops) | slot FIND's ADVANCE scope (U6b) | U6b (`MF_SITE_ABI` step) |

REFUSALS (in `site_check`, compose.c, which runs for every op: NOT window_check.c's window-only `wf_old_fields`,
r259 F27): an ADVANCE site with `walker` UNSTATED; a non-ADVANCE site with it stated; a value out of range;
`DFA_STAY`, `DFA_SEED` or `PRIME` with `nterm != 1`, with `span_hi` finite, or with `count` stated (three facts, three
refusal witnesses: r259 CHECKS-7); `VM_SPAN` with `nterm != stride`. Each has its G2 refusal case.

THE SET (DIS-1 B). Unchanged: one SET term per stride position (`pcrec_memfn_term_set`). The complement is taken ONCE,
`kit_pos_exit(const uint8_t stay[32], uint8_t exit[32])` in kit_pos.c, at its FIRST READER (U3's `find_facts`, D77;
r259 F9 (b)); every EXIT reader (`set_facts`: `kit_pos_count`, `kit_pos_first`, `kit_pos_two`) reads its output. The
sign-range reader `kit_pos_sign` (1 for [0x80, 0xff], -1 for [0x00, 0x7f], 0 else) lands with U4's V1 row: `kit_pos_shape`
answers only one member / a two-member cube (r259 F14). An EMPTY EXIT (3 census tables) reaches the bound.

THE BOUND, IN `PcrecFind`'S SPELLING (r259 F3, F11, F14). No new fact: the ADVANCE builder states the kit's EXISTING
FIND hooks and field, at its first form's event (U3 VMSPAN, U5 STAY, U6b PRIMESYNC):
- forward: `s` (the subject), `n` (the read limit) and `end_back` (the D11 holdback, 0 or 1), with pcrec's stated
  invariant `more(c)` iff `c + end_back < n` (stride 1). VMSPAN: `n` = `lim_` or `subject_length` (its `more` is
  `cur + 1 <= n`), `end_back` 0. DFA forward: `n` = `subject_length`, `end_back` 1 on a view site (`c + 1 < n`), 0
  else. PRIMESYNC reverse priming's forward scan: `n` = `high`, `end_back` 0.
- reverse: `s` and `floor`, with `more(c)` iff `c > floor` (the byte read is `s[c - 1]`). DFA reverse: `floor` =
  `search_from` or the RESOLVE machine's `<m>_floor` (it moves between skips, never inside one: r259 FORMS held it);
  forward priming's reverse sync: `floor` = `low`.
- ENTRY: `c` MAY lie past the bound at entry (the forward view site is entered with `c = n = end + 1`, the premise
  test above). Every form's text OPENS with the bound's exit (`if (c + end_back < n)` forward, `if (c > floor)`
  reverse) and forms `n - end_back` only inside it, so nothing wraps; `lo > n is legal and means EMPTY` is already the
  kit's FIND contract (memfn.h, Q-G2-1). pcrec never spells a folded `n - 1`.
- ABSENT CLASS: the hooks' existing HOOK class: unstated is UNSTATED, and a row whose form reads them DECLINES on such a
  site (fields.def's rule for `floor`, extended to `n` on ADVANCE in the U3 kit hunk). So EDGE, VMSTRIDE, and every
  builder before its event, fall to the walk by rule, not by refusal (r259 F11: rev 0's "unstated: refused" would
  have refused every EDGE site).
- THE GATE'S CONTRACTS: every arm asked on an ADVANCE site (`generic` first) gains `serves[]` entries for `s`, `n`,
  `floor` and `end_back` on ADVANCE (KS6), or the gate would decline `generic` once they are stated and the deny arm
  would REFUSE instead of restoring today's text.
- THE CROSS-HOOK RELATION (`more` vs `n`/`end_back`/`floor`) is not refusable: the kit cannot compare two C texts.
  Its check is a test-only LEVER, `adv-bound` (mf_lever, never a shipped compile): under it the kit writes, before
  every form that reads the bound, `if (!(more) != !(<bound test>)) abort();` at the site's entry, and the U3/U5/U6b
  lanes run the corpus through `pcrec-harness` with the lever on (answer corpus at `--engine=vm` for U3, default for
  U5/U6b). Plants: `n` = `lim_ + 1`; `end_back` 0 on a view site; a forward `n` stated on a reverse site; `floor` off
  by one (each must abort on a corpus witness: `[^\n]*x` at `--engine=vm`; `a.*b\b`; `(?<!x{300})c+`).
- SEAM CLASS: stating `s`/`n`/`floor`/`end_back` on an ADVANCE site changes the MEANING of ADVANCE's range ("`more`
  IS the range", RULED Q-G2-5, fields.def) to "`more` and the bound hooks state one range": an `MF_SITE_ABI` MEANING
  step at U3 (no layout change: the hooks and the field exist). U5 and U6b state the same meaning: no further step.
  No hook is added, so register row 48 is NOT met; [CAND-SPAN]'s future span fact co-designs with these names (they
  ARE `PcrecFind`'s: `len` -> `n`, `holdback` -> `end_back`, `floor` -> `floor`; roadmap A-SKIP's next-step rule).

"DESCRIPTIVE ONLY" RETIRES PER BUILDER at the same events: from U3 the VMSPAN term set is a fact the kit's form tests
(EXIT bytes), not pcrec's `vm_cls_test` member; the hooks stay for the walk (DIS-4 (c)).

### Slot STAY: the ADMISSION only (r259 F13)

KS2 (`fd_scope`) becomes a declared TABLE (CHAIN->TABLE, the note's KS2 class): one row per (op, handoff, walker,
direction, nterm, span) admission into a slot. At U1 it gains slot `FD_STAY` for `op == MF_OP_SKIP && handoff ==
MF_H_ADVANCE && nterm == 1 && span_hi == MF_SPAN_UNBOUNDED && !count && walker in {DFA_STAY, DFA_SEED}`, either
direction. EDGE, VM_SPAN and PRIME never enter it (the walker IS the scope; C28's hazard closed). Slot STAY's rows
have NO pick: their column is the ADMISSION (`FA_SKIP` or `FA_STEP`), a new `fd_row` column beside `pick` (FIND) and
`link` (PRES). Rows, first match, APPENDED after the PRES rows (so `pres_row` indices do not move, r259 CHECKS-3):

| row | lands | condition (stated facts) | admission | basis | deny |
|---|---|---|---|---|---|
| `S192` | U1 | `walker == DFA_STAY` and `kit_pos_count(STAY)` >= 192 (the uniform rate's mass: presence.c, "MASS is cardinality") | SKIP | `FB_UNMEASURED_DEFAULT`: "M2.1's alphabet-size threshold, set on one case (h, `.*=.*`, 2026-08-09); D13's live-fraction variant regressed the reverse machine 27 %" | none (it is today; D195) |
| `S-seed` | U2 | `walker == DFA_SEED` and `kit_pos_count(STAY)` >= 32 | SKIP | `FB_UNMEASURED_DEFAULT`: flipcand's E population, "the primed machines with a non-`s0` seed state staying on 32-191 bytes" (flipcand C-T5), until E's verdict | `stay-seed` |
| `S-step` | U1 | (default) | STEP | `FB_DERIVED` ("not admitted: step") | n/a |

`S-seed`'s first form is NOT "every offered seed state": at stay >= 1 the design's own N5 predicts 7 machines with 8
accepted states, which fires D211 DIS-3's trigger, R-54 Amendment 1's and the note's SP-1 (r259 F16; rev 0
mis-attributed "conditions on none of them beyond stated", which is landctx_design.md's R-55 phrase). At >= 32 N5
predicts none above 4; U2's census counts it.

THE ASK BRANCH (kit, U1; r259 F6). `ask_sel` (compose.c) gains, beside the PRESENCE ASK and before `select_arm`: a
site in slot STAY's scope is decided by `fd_admit` (the slot's walk, quiet). STEP: the class `{ v, exists 0, every
proof all ones }`, rc 0 (the presence ask's shape). SKIP: fall through to `select_arm`, so the class is the one the
define will produce (`exists 1`). `mf_define`/`mf_emit` of a site whose admission is STEP is REFUSED ("a step verdict
is answered by `mf_ask` only; pcrec emits no site for it"), with `kit_class_same`'s self-check agreeing. In an MF_TRACE
build, `mf_ask` emits a slot-STAY ASK record (`fd_stay(..., FD_STAY_ASK, ...)`, the `fd_pres` ASK precedent), so
`S192` and `S-step` carry ` phase=ask` and an `asked=N` count (rows_check.py's "THE ASK" rule): a row decided only at
the ask is otherwise UNREACHED (r259 F7 (d)).

THE DEFINE PATH OF AN ADMITTED SITE IS TODAY'S (r259 F4, F5, traced). `select_arm` runs `fd_find`, whose slot FIND
scope does NOT include any ADVANCE site at U1, so `fd_find` returns `FD_NO_ROW`, `rid` stays NULL, `wf_stmt_row` is
never called, and `kit_walk` over `arms[]` reaches `generic` exactly as today (every earlier arm's `applies` needs
FUNC/FIND/VERIFY/MISMATCH/ON_MISS/ASSIGN: r259 SOUNDU1 held it). Consequences, each checked by reading: no renderer
row is added at U1, so `ren_search[]`'s first-match order is untouched (`RB_ST_WALK` cannot catch a STAY site);
`wf_arm_pick(&generic_arm)` stays `FF_UNSTATED` (no E-stmt row names `generic`), so no window reply flips; the site is
NOT ROUTED, so the arm-reach harness counter, `mf_reach_table`, `MFROUTED`'s row field and reach_equal's arms table
do not move (r259 F7 (a)-(c)). What DOES move is the fd table's ASK records (two rows), declared in U1's reach_equal
`--map`.

### The ask, pcrec's side (main's U1 hunk; r259 F6, F8)

- `pick_skip_states(const DfaForm *f, int exclude, int out[PCREC_STAY_SKIP_CAP])`: it already runs inside
  `dfa_form_derive` after `f->cx`, `f->d`, `f->dir`, `f->views` and `f->scan_more` are set, so it builds the site with
  the define's own hooks. `more`'s text moves INTO `stay_advance` (forward: `scan_position < subject_length`, or `+ 1 <`
  under a view; reverse: `f->scan_more`), so the ask and the define read ONE derivation; `dir_fwd_skip` passes nothing.
- ORDER: the eligible states (the three soundness declines unchanged: `state_acc_varies`, `scan_span != 0`, the
  prefilter-owned `s0`) with a non-empty stay set, sorted by (stay count desc, index asc), pcrec's own count. pcrec
  asks IN THAT ORDER and stops when `PCREC_STAY_SKIP_CAP` are accepted; the chosen list is the accepted states in ask
  order. BYTE IDENTITY, argued and simulated: today's passes pick, each pass, the highest count above 191 not yet
  taken, lowest index on a tie, which is the first CAP of the same sorted order filtered by `count >= 192`; S192 admits
  exactly `count >= 192`. `spansdes2_evidence/u1/order_sim.py`: 8,687,926 constructed machines (every n <= 6, counts
  from {0, 1, 190, 191, 192, 193, 255}, every decline mask; and every verdict mask at n <= 5): rev 1's order equals
  today's output under S192, and equals greedy-over-accepted under ANY verdict (so U2's non-monotone `S-seed` keeps
  pcrec's order), 0 failures.
- THE BOUND (the owner's standing item): asks per machine <= E (eligible, non-empty), stopping at CAP accepted; with
  S192 on the product witness, 5 asks to accept 5 (N6) where rev 0's text asked 5,869. WORST CASE: a machine with E
  states and none admitted asks E (<= `PCREC_MAX_DFA_STATES_TABLE`, 32,000): ~72 ms per machine at N6's Mac cost; no
  measured pattern reaches it, and the trigger for a cheaper rule is a compile-time measurement over the corpus showing
  it (D77). MEMORY: ONE reusable site per machine (built once; its term rewritten by `pcrec_memfn_term_set` and its
  member text re-pointed per state), so the arena grows by the member text (~30 bytes) per ask, not ~3.5 KB.
- THE TRACE BUILD (`PCREC_CAND_TRACE`) asks EVERY eligible state (no artifact byte depends on it: the chosen list is
  the same first CAP of the same order), so its counts are exact: `MFSTAY` per state `machine direction state
  stay_count verdict|decline=<accept-varies|scan-edge|prefilter-s0|empty> row=<id> chosen=<0|1> order=<n>`; per machine
  `cap=4 accepted=<n>`.
- rc -1 FROM `mf_ask` is an INTERNAL ERROR (`pcrec_ctx_fail`), never read as step (a silent step would drop a table
  the identity gate sees only where one existed).
- `bestcnt = 191` goes; `PCREC_STAY_SKIP_CAP` replaces the three bare 4s (`out[4]`, `pass < 4`, `DfaForm.skip[4]`),
  placed in internal.h before `DfaForm`, on limits_check.sh's LIMIT allowlist with its line citing D211 DIS-3.

### The FORM question: ONE row set in slot FIND (r259 F12, F13)

"Which text finds the first byte of X, direction stated", X = the stated set S on a FIND site, X = EXIT on an ADVANCE
site. It is slot FIND's existing first-match walk (`fd_find`, T-FIND), with:
- KS2's table admitting ADVANCE sites into slot FIND PER WALKER, each at its builder's event: `VM_SPAN` (stride 1,
  unbounded, no count) at U3; `DFA_STAY` FORWARD (not reverse, not landmark: H7) at U5; `PRIME` (both directions) at
  U6b. EDGE and VMSTRIDE never; reverse DFA machines not in this design.
- `find_facts` reading X: for an ADVANCE site, `set_facts` over `kit_pos_exit(term)`; a new fact `SF_REVERSE`.
- THE WALK IS NOT A DECISION ON AN ADVANCE SITE: rows `D1w` and `R7w` (pick FF_WALK) gain the condition `op ==
  MF_OP_FIND`, their documented domain ("the VM hat's seek"; "the default for every set FIND"); an ADVANCE site no form
  row admits gets `FD_NO_ROW` and walks `arms[]` to `generic`: TODAY's text and TODAY's route (unrouted), which is what
  every deny arm restores. finder_check.py's totality rule ("the last row of a slot reads no key") becomes per (slot,
  op) scope (r259 F4 traced: with no FF_WALK decision on ADVANCE, `RB_ST_WALK`'s `pf_walk` is never asked there).
- RENDERER ROWS (KS4) for each pick on ADVANCE, keyed `(E_STMT, pick, handoff == MF_H_ADVANCE)`, placed FIRST in
  `ren_search[]`, and the existing `RB_ST_*` rows' predicates conjoin `handoff != MF_H_ADVANCE` (so order cannot
  matter). Each names a NEW arm object (`adv_libc_arm`, `adv_pair_arm`, `adv_v1_arm`), appended to `arms[]` AFTER
  `generic`: the arm walk can never reach one (generic is total), only `select_arm`'s routed ask by index. ARM
  IDENTITY (r259 F5): `wf_arm_pick` maps each new arm to its pick; its window readers (window_ask.c `wf_frame_of` and
  the held reply) read it for a window site's legacy E-stmt arm, which is never an ADVANCE arm; `generic` stays unnamed.
- ROUTED ADVANCE sites (a form row admitted) DO move the reach instruments: a reach counter at the use, `MFROUTED`'s
  row, reach_equal's fd and arms tables, rows.tsv witnesses: each unit that routes names them in its gate.

THE ROWS (slot FIND, first match; existing rows keep their order; new rows sit before `R7w`):

| row | lands | condition | pick | X's form (text below) | basis | deny |
|---|---|---|---|---|---|---|
| `D1` (EXISTS) | widened at U3 (VM_SPAN), U5 (DFA_STAY fwd), U6b n/a | one member, not seek role, + new nofact `SF_REVERSE` | `FF_LIBC` | libc `memchr`, forward | D1 ("one-byte sites keep LIBC"), `FB_UNMEASURED_DEFAULT` | `fd-d1` (EXISTS; its reach widens: cli.md and tuning.md hunks) |
| `PAIR-r` | U4 (CONDITIONAL, Q-1) | two members, forward, AND the stop set's byte-rate mass at or below the regime threshold from a provenance Q-1 admits | `FF_PAIR` | PAIR's leapfrog, one shot | [MEMFN-REGIME]; `FB_UNMEASURED_DEFAULT` until U4's verdict | `fd-pair` |
| `V1-r` | U4 (CONDITIONAL, Q-1); scope gains PRIME at U6c | X a sign range, or X = the complement of one byte, AND the same regime condition | `FF_V1` | V1's word test, one shot, both directions | [MEMFN-REGIME]; `FB_UNMEASURED_DEFAULT` | `fd-v1` |

`PAIR` (window sites, EXISTS) is unchanged: its contract is narrowed to the E-find frame it renders today, so the new
E-stmt/ADVANCE renderers never let it fire by shape alone. No row admits three members, a reverse member set, or a
one-member inline finder.

### The forms: exact text and exact per-byte tests (r259 F1, F2, F3)

`c` the cursor hook's value, forward bound `(n, end_back)`, reverse `floor`. The word load is vrun.c's idiom: `memcpy`
then `if (__BYTE_ORDER__ != __ORDER_LITTLE_ENDIAN__) w = __builtin_bswap64(w);`, a folded constant (D155), so the
lowest address is the lowest byte on every target and no target fact or table refusal exists (r259 F14). The word
test's TEXT has ONE kit writer, vrun.c's (it already renders the exact zero test at `mfind_text`); the new forms call
it, never a second spelling (r259 RULING-4 (d)).

| form (pick) | X | direction | text | the exact per-byte test |
|---|---|---|---|---|
| LIBC (`FF_LIBC`) | one byte e | forward | `if (c + end_back < n) { const void *q_ = memchr(s + c, e, n - end_back - c); c = q_ ? (size_t)((const unsigned char *)q_ - s) : n - end_back; }` | libc's own (`memchr` returns the first byte equal to e) |
| PAIR (`FF_PAIR`) | two bytes a, b | forward | `if (c + end_back < n)`: ofsskip.c's `ofs_pair_text` with `at` = c, `n` = `n - end_back`, fresh frontiers `ha = hb = c`, widths PAIR_LOOKAHEAD, the miss = the end; `c` = the nearer hit | libc's own per stream; the leapfrog's "a hit that is still the lower frontier is the answer" |
| V1 sign (`FF_V1`) | [0x80, 0xff] (or STAY = it: X = [0x00, 0x7f]) | both | per 8-byte word inside the bound: `m = w & 0x8080..` (X = [0x80,0xff]) or `m = ~w & 0x8080..` (X = [0,0x7f]); forward lowest `ctz(m) >> 3`, reverse highest `(63 - clz(m)) >> 3`; the tail under 8 bytes by the byte loop | bit 7 of each byte: no carry or borrow crosses a byte, so the test is exact at EVERY byte (lowest and highest) |
| V1 not-in-one (`FF_V1`) | the complement of one byte x (STAY = {x}) | both | `d = w ^ (x * 0x0101..)`; forward `ctz(d) >> 3`, reverse `(63 - clz(d)) >> 3`; tail by the byte loop | a byte of d is non-zero iff it is not x: pure XOR, exact at every byte |

Every form OPENS with the bound's exit, reads only [c, n - end_back) forward or [floor, c) reverse, and leaves `c`
where the plain loop `while (more && member) step;` leaves it.

RECORDED, NOT ADMITTED (prototyped so the exact tests are on record; no row picks them): reverse X of 1-3 bytes by the
exact ZERO test `~(((v & 0x7f..) + 0x7f..) | v) & 0x80..` per member OR'd, highest by clz (a reverse inline few-member
finder: D197's domain; rev 0's |EXIT| arm of `S-prime-swar` is DROPPED, r259 F1/FORMS-4); not-in-STAY for |STAY| 2-3
by the exact NON-ZERO test `(((v & 0x7f..) + 0x7f..) | v) & 0x80..` per member AND'ed (no witness: D77). The
classic `(v - 0x01..) & ~v & 0x80..` ("haszero") is exact at the LOWEST flagged byte only, and its complement is
inexact at both: no form uses it.

THE PROTOTYPE (`spansdes2_evidence/forms/forms.c`, gcc-16 -O2, `forms.out`): every form above from this TEXT,
against the plain loop, each set's alphabet = each member, member ^ 1, 0x00, 0x80, 0xff (plus one STAY byte where
the set needs a run); EXHAUSTIVE over every subject of length 0..9 (0..8 / 0..7 for 6-7 letter alphabets), every
(c, n, end_back) forward with c up to n + 1 (c = end + 1 at end_back 0 and 1), every (c, floor) reverse with c from
floor - 1; then lengths 10..600 with one exit at the 8-byte, 64-byte, 128-byte (PAIR's look-ahead) and 256-byte edges
and the subject ends, plus random subjects; every read checked against the stated window. 3,199,251,564 form calls:
admitted forms 0 failures, 0 out-of-window reads (18 form x set rows: LIBC on {x}, {00}, {80}, {ff}; PAIR on
{",\n}, {00,01}, {7f,80}, {ff,00}; V1 sign both directions, both polarities; V1 not-in {x}, {00}, {ff}, {80} both
directions); recorded forms 0 failures; the four NEGATIVE CONTROLS (rev 0's text) all FAIL as they must: reverse
haszero 991,474; LIBC with no entry guard 71,535,620 (every one out of window, first at len 0, c 1); haszero-complement
forward 583,360 and reverse 477,210.

THE SPLICES (r259 FORMS.md method; `spansdes2_evidence/splice/`): `splice.py` replaces real emitted loops with the
form's text, a probe after each re-running the plain loop from the entry cursor and aborting on any difference;
`drv.c` runs every search_from of every subject. PAIR at the forward VIEW sites (`end_back` 1, entered at c = n) of
`a.*b\b` (three sites, EXIT {\n, b}) and `a.*x\b` (EXIT {\n, x}): every string of length <= 8 over {a, b, x, \n, c}
plus 20,000 random subjects to length 400, 8,288,031 answers each, hash identical to today's, no probe abort. V1
not-in-{x} REVERSE at the forward priming walk's sync scan of `(?<!x{300})c+` (`floor` = `low`): 4,000 subjects of
x-runs around the bound 300, 2,603,786 answers, identical, no abort (rev 0's reverse haszero form at this site read the
table out of bounds, r259 F1).

### The decision for the forms, against the closed record

- ONE MEMBER, FORWARD: D1's libc form by shape (D1, D169's base text, r259's ruling). D1w ("the VM hat's seek ... the
  table walk") does not govern a VM SPAN: its fact is the SEEK ROLE (`SF_SEEK_ROLE`, a VM_ATTEMPT site's span 0, re-
  entered after every failed attempt), which no ADVANCE site states; a span's distances are the subject's runs, and
  the short-run regime (a 20-byte-line synthetic, 512-byte chunks) is in U3's verdict regimes, where a loss goes to the
  owner (V2) with `fd-d1` restoring today.
- ONE MEMBER, REVERSE: the walk (no ISO libc reverse search; an inline finder is D197's).
- TWO MEMBERS, A RANGE, THE COMPLEMENT OF ONE: a regime-gated row only (D169 addendum, [MEMFN-REGIME]). The spike shows
  shape does not separate the outcome: qd ({",'}) and qs ({",\n}) have one shape and opposite verdicts.
- CANDIDATE ARMS, the spike's record PER BOX (r259 F19): THE NEGATIVE CLASS (the owner's suggestion) is adopted as the
  FACT that keys every row (X = EXIT is the complement view), not as a loop body: arm N (`!=` chains) js x1.87, slp
  x3.41 (A), qd x1.20 (A) / x1.24 (B); on qs, the MID regime, N x0.971 (A) / x0.980 (B). PLAIN memchr composite (M):
  js x1.98 (A) / x1.49 (B), qs x1.38 (A) / x1.08 (B), qd x0.542 (B). TABLE SWAR (WT): at x1.36 (A) but x0.964 (B); dw
  x1.26 (B), slp x1.51 (B). THE RUN-LENGTH PEEL: on qs R16 x0.975 (A) / x0.977 (B), R32 x0.990 / x0.979, where the
  rejected SWAR-then-composite (WM) LOSES (x1.045 / x1.049); R loses x1.11-1.16 (A) where its skip half is WT. So R16
  and N are the only measured non-losing forms on the MID regime; both are multi-member shape forms (D169 binds), kept
  as U4's MID-regime candidates, not built. THE RESUMABLE memchr: scalar form refuted (flipspike x1.14-1.47); its kit
  sibling is `mfind_text`'s MASK stream (D197). glibc's composition (R-53: "say what a portable composition of them
  reaches before a new kernel"): PAIR's two ISO `memchr` streams ARE that composition; no `memchr2`/`memchr3`.

### The R-55 seam: where the k = 1 find reuses it, and where it does not

- REUSED: the k = 1 find IS R-55's per-offset statement with one REQUIRED term at offset 0 (PF, MLINE, LMHIT:
  `find_site`, unchanged); the class-run skip states its STAY set in the same `mf_term`; every form reads the term
  through kit_pos.c. R-53's k >= 2 is the conjunction at offsets 0..k-1, the check after a k = 1 hit in
  `kit_ctx_chain`'s reader shape (H4).
- NOT REUSED: `ctx_exact` and the widened pspans entry (PRESENCE facts): a FIND or ADVANCE site stating `ctx_exact`
  is refused today by `pres_span0_clear` (the site's own pred) and `pres_pred_clear` (`preds[]`) through
  `kit_presence_check`, which `site_check` runs for every op (r259 F27; rev 0 cited window_check.c's window-only
  `wf_old_fields`); kept. OPTIONAL context terms on FIND/ADVANCE: no reader (D77). The reverse direction: ADVANCE's
  `reverse` (H2, H7). `kit_pres_ctx`/`kit_ctx_chain`: presence-only.

## Departures from the accepted note (F13, for main)

The note left the skip-or-step home OPEN under DIS-2 and wrote READING C's form as a STEP PICK in KS1. r259 F13
(ADOPTED) and this design depart as follows; each superseded text is named:
- SUPERSEDED: "The general form and its siblings", the sentence "UNDER DIS-2 READING C the skip-or-step choice is a
  per-site search-piece decision (pick `FF_NONE` = step) in KS1, rendered through KS4's frames once a STEP pick has
  `wf_support[]`/`ren_stream[]` rows". HERE: the admission is a slot-STAY row with an ADMISSION column, no pick;
  `FF_NONE` is not used; step is `exists 0` from the ask branch; no frame renders a step, so KS4's STEP-row concern
  (site map KS4, "a NONE (STEP) pick has no support row") is moot.
- SUPERSEDED: "What is deleted", PREVENTED, the clause "'A second kit selection table beside `fd_rows[]`' is PREVENTED
  only UNDER DIS-2 READING C, where the skip-or-step decision is a per-site row of KS1": the admission rows ARE rows of
  `fd_rows[]` (one table, one more slot); no second table.
- SUPERSEDED: KS7 and H2's render-path alternatives ("a second ADVANCE renderer beside `stmt_advance`" or `core()`'s
  `find_loop`). HERE: the ADVANCE forms render through KS4's `ren_search[]` rows (one per pick, keyed handoff ADVANCE)
  and their own arms; `generic_body`'s ADVANCE dispatch is untouched (it renders only the walk).
- SUPERSEDED: rev 0's per-walker slots (FD_STAY with form rows, FD_SPAN): one FIND row set serves every walker.
- KEPT: the site map rows S1-S17, KS1-KS8 (each touched row is the note's), the remodel order (RM-5 then RM-1), FU-1's
  per-builder events, DIS-6's booking to the STAY builder's event, PREVENTED's other entries (below).
- NOT LEFT: no site outside the note's map is touched (STOP rule checked).

## Design answers H1-H10

- H1 (the reply). Per-state `mf_ask` (ask branch); verdict `exists`; facts down: eligible states only (declines named
  in the trace), the STAY set once, the walker; no order key; no budget. "Equal statements give equal picks": the
  admission reads the set, the walker and the direction only (R-54 Amendment 1: no layer or opts arm; U1's gate needs
  no SIMD arm). The scoping fact: `mf_site.walker`.
- H2 (range values; render path; reverse; walker's home). Widen ADVANCE by the EXISTING FIND hooks (`s`, `n`,
  `end_back`, `floor`; "The bound"); the render path: KS4 renderer rows (Departures); a reverse one-set search stays
  an ADVANCE site with `reverse` (`PcrecFind` gains no direction); the walker: its own field, the kit's one name table.
  Unstated values: the walker is REFUSED on ADVANCE; the bound hooks DECLINE (HOOK class). `serves[]`: every arm asked
  on ADVANCE serves the bound hooks (KS6).
- H3 (SP-1). Not at these units: the cap stays pcrec's (DIS-3). U2's first form at >= 32 is predicted not to fire it.
- H4 (k >= 2). Not designed; shape recorded (R-55 conjunction after a k = 1 hit; KS2's table widened to `nterm > 1`).
  Trigger: U4's verdict.
- H5 (SP-2). Re-keyed at U4 only as far as U4's rows make text false: `"byte-class"` stays the caller-facing identity of
  "more than one member" (a NOTED DEVIATION row); match_api.md's value text re-worded in U4's spec hunk (D80); the two PF
  method comments (`pf_comment_memchr`, `pf_comment_bcls`) read the kit's form from the class.
- H6 (kind and evidence). U1: refactor, byte identity. U6b: refactor, answer identity + (B) re-pin. U2-U5, U6c: CHOICE
  (D186), flipcand's VERDICT RULE verbatim (reducer below), scalar the bar, cards in the change (D176). Unknown-subject
  default: the walk (D169 addendum) except D1's one member.
- H7 (the reverse machine). No form on a reverse DFA STAY site (reverse, landmark): D13 and `pick_skip_states`'s
  comment. PRIMESYNC's reverse sync is a PRIME walker (bounded by the priming window), V1 only under a regime (U6c). No
  `memrchr`.
- H8 (C1's limit). Scalar closes C1's cells only under a stated regime (V1 sign: hb W x0.124 (B), x11.1 to about x1.4,
  an inference; PAIR on quoted-delim: unmeasured, arm M's x0.542 (B) the nearest); by default (Q-1 leaning B) both stay
  losses, REPORTED (R-53's D210 amendment).
- H9 (flags, stamps, abi). UNCHANGED: no flags-word bit. OFF-arm options rows (D144 item 4), caller-facing per D195
  (each row's ground below), subject to [KIT-DENY-CLASS]: `stay-seed` (U2: seed states below 192 can be slower,
  [OPT-3-RUNEND]'s 2-6 byte runs priced a loss), `fd-pair` and `fd-v1` (U4: the spike's qs and js LOSSES), `fd-d1`
  (EXISTS; widened at U3/U5: memchr's call cost on short runs, the untimed 20-byte-line regime). None for `S192` or
  U6b (each is today). No decision stamp (D81's candidate has no reader; register row 7a NOT met). DIS-6 at U5: a
  dropped function-local `static const stay<K>` is PROGRAM bytes (D207's selection clause, (B) re-pin); match_api.md
  §6¶18's "a moved table" concerns interface tables, and U5's spec hunk says so in that paragraph (D80).
- H10 (the trace). `MFSTAY` (above), per state and per machine, counted by a SCRIPT (U1 writes
  `tests/memfn/mfstay_count.py`; K35), checked against an independent count from the emitted tables
  (`spansdes2_evidence/u1/stays.py`'s method): N2 6 / 5 / 5.

## Units, in order

Each: kind, gate, plants (ids S-TBD from main), deny, register rows met, Linux legs (Measurement plan).

- U0 RM-5 (main; LANDED). Premise P2.
- U1 RM-1, THE M2.1 DELEGATION (kit + pcrec, one landing; REFACTOR, BYTE-IDENTICAL, a mover is a STOP).
  KIT: the `walker` field, its enum, name table and refusals (`MF_SITE_ABI` 32, layout); KS2 as a table with slot
  `FD_STAY`; the ADMISSION column; rows `S192`, `S-step` APPENDED after PRES; a slot-name table `fd_slot_name[]` beside
  the slot enum (one home), read by `mf_finder_rows`' label (today any non-FIND row prints "PRES", r259 F7) and the
  admission printed for STAY rows; the ask branch; the STEP-define refusal; the MF_TRACE ASK record.
  PCREC: every ADVANCE builder states `walker`; `more` moves into `stay_advance`; `pick_skip_states(const DfaForm *, ...)`
  asks in order; `PCREC_STAY_SKIP_CAP`; `MFSTAY`; rc -1 fails the compile; RIDE-ALONG (register row 52): `dfa_edge_stays`
  to an inline beside `pcrec_scan_has` in src/core/internal.h, scanedge.c's three spellings routed through it
  (byte-identical); the three scanedge.c comment cites of `pick_skip_states` re-pointed ("orders and caps the kit's
  verdicts").
  WRITERS THAT MUST STATE `walker` (r259 F7 (e), the note's FU-1 list): `pcrec_memfn_advance_site` (`*own = *a`) and
  the builders' compound literals (`stay_advance`, `edge_advance`, `vm_span_advance`); tests/memfn/arm_fixtures.c
  `adv_site` and its R4h `tgt[]` rows (STAY fixtures DFA_STAY, their 255-byte sets pass S192; EDGE and VMSPAN fixtures
  their own values); tests/memfn/d27_frame/d27_frame.c case 14 (a D27 author's file: one field line, main confirms it
  is a mechanical seam update); memfn/tests/g2/g2_gen.c's ADVANCE family (DFA_STAY cases only over sets >= 192, plus
  NEW expected-refusal cases below 192, the STEP-define refusal's witness; G2's ADVANCE floors re-pinned).
  `MF_FINDER_MAX` 32 vs 17 rows after U1 (15 + 2): fits through U4 (+3).
  GATE: emit_sweep, both bases (byte, utf8), identical; the `-fno-scan-edge` arm (it MOVES bytes on the default engine:
  `.*=.*`, `\W+x`, r259 F9 (e)): its c-default `DIFFER_PINS` floor MEASURED by `emit_sweep --extra=-fno-scan-edge
  --emit-pins` with manifest `.*=.*`, c-vm in ASSERT_ZERO; run_arm_pins adv-stay-*, adv-edge-*, adv-vmspan* unchanged;
  run_codegen_tests.sh (the M2.10 "skip-ineligible" assertion); start_readers_check.py (a new reader of `s0` gets its
  row); finder_check.py with `STAY_ROWS` literals and per-(slot, op) totality; rows_check.py with S192/S-step witnesses
  and their ` phase=ask` counts; reach_equal.py with the two ASK rows declared (`--map`); site_manifest row STAY and
  run_deleg_sites.sh (C10); the anchored sabotage rows re-run: S01, S78 (`pick_skip_states`), S4130, S4252
  (`dfa_form_derive`), S4063, S227 (`emit_scan_loop`), S614 (`dir_fwd_skip`), S72 (`dir_rev_skip`), S615 (re-anchored
  if `.walker` lands on its initializer line); `m6read_check_sab_anchors.py`; the N2 witness (12 tables; `MFSTAY`
  `accepted` 6 / 5 / 5, counted by the script, against the independent count); G2: slot STAY's admission against a
  reference (`count >= 192` on DFA_STAY) over generated sets at 191/192/193, and every refusal.
  PLANTS (by name, each with its witness): `S192` at 193 (the 5 tables at 192, 4 patterns of composition_d27.rxt,
  move: emit_sweep); `S192` at 191 (the constructed `a[\x41-\xff]*\n`, N7, ADDED to the corpus as a .rxt row at U1 so
  the lower neighbour has a witness: its population pins re-run per BOILERPLATE); the walker test dropped from KS2's
  STAY row (EDGE/VMSPAN fixtures enter slot STAY, decide S-step and REFUSE: run_arm_pins check 1, "every fixture
  renders"); pcrec reading `exists` inverted (every table moves); pcrec reading rc -1 as step (a refusal witness via a
  plant in the kit returning -1: tables vanish); the sort key's tie flipped (index desc: N2's stay1..4 become other
  states); the stop one early (CAP - 1: N2's stay4 vanishes); the `prefilter_owns_start` decline removed (UNBOUND
  today: its witness found through `MFSTAY`'s `decline=prefilter-s0` count before the plant is filed); the ride-along
  inline returning `!=` (scanedge.c's pass moves: emit_sweep). Not at U1: `kit_pos_exit` (U3).
  REGISTER: row 47's second clause (the next `MF_SITE_ABI` layout event) is MET: NOT CARRIED (the kit's call;
  serialise with [FLAG-DEMOTE], as LC-1a did: considered, not bundled, trigger kept); row 52 CARRIED; row 33 NOT met
  (no arm added); A-PLAN (FIRES: DIS-2 C uses the existing `mf_ask`, NOT CARRIED); A-KIND/SP-4 NOT carried (DIS-5).
  No timing leg.
- U2 E's ADMISSION (kit side of [FLIP-LOSSES] unit 6; CHOICE). `MF_WK_DFA_SEED` (`MF_SITE_ABI` 33, value) stated by
  main's accessor; row `S-seed` (>= 32) appended; deny `stay-seed` (FIRES [KIT-DENY-CLASS]). VERDICT: flipcand's E
  verdict (arm A main at its unit 6; arm B + E), one verdict. GATE: verdict PASS; `MFSTAY` counted over the flip
  population and the bench set: machines with `accepted > 4` (N5 predicts none at >= 32; one found is DIS-3's trigger,
  reported to main; the cap still keeps the 4 largest). PLANTS: `S-seed`'s walker test dropped (S192 would then not
  shadow it: S192 tests DFA_STAY; the plant is S192's walker test dropped, which shadows S-seed for count >= 192 and
  removes `stay-seed`'s reach: witness MFSTAY `row=` on a flip-population machine); the threshold at 31/33.
- U3 THE VM SPAN EXIT FORM (FU-1's VMSPAN event; [OPT-NEG]'s VM instance; lossread C4's F3; CHOICE). PCREC:
  `vm_span_advance` states `s`, `n` (`lim_` or `subject_length`, per its `more`), `end_back` 0. KIT: KS2's VM_SPAN row
  into slot FIND (stride 1, unbounded, no count); `kit_pos_exit` and the ADVANCE branch of `find_facts`; `SF_REVERSE`;
  `D1w`/`R7w` keyed `op == FIND`; renderer row `RB_ADV_LIBC` and `adv_libc_arm`; `serves[]` for the bound hooks on
  every arm asked on ADVANCE; the `adv-bound` lever; `MF_SITE_ABI` 34 (MEANING). The form row is D1 (no new row; deny
  `fd-d1`, widened: cli.md/tuning.md hunks; NOT a new `MF_OPT_DENY` row). Counted spans and VMSTRIDE stay on the walk.
  GATE: verdict per H6 on lar, pwd and the short-line regimes (a 20-byte-line synthetic; 512-byte chunks), arm A =
  `--memfn=no-fd-d1`; answer identity over the corpus at `--engine=vm`; the `adv-bound` lever run; G2's ADVANCE LIBC
  family against `mf_ref_skip_in_set` with c = end + 1, end_back 0/1, borrow alphabets (the forms prototype's
  population: register row 50 is MET if G2 gains a reference function; the kit's call); emit_sweep's `--memfn=no-fd-d1`
  arm restores today's bytes. PLANTS: the entry guard dropped (c = end + 1: G2 and the `a.*b\b`-shaped VM witness); the
  miss written `n` instead of `n - end_back`; `end_back` ignored; `n - end_back - c` computed before the guard; the
  renderer row moved after `RB_ST_MEMCHR` (a refusal); `SF_REVERSE` dropped (no reverse VM_SPAN site exists: UNBOUND
  until U6b, filed then); `kit_pos_exit` returning STAY (G2); `R7w`'s `op == FIND` dropped (ADVANCE sites route to
  `pf_walk` and REFUSE). Sabotage rows touching the site: S680 (`vm_span_advance`'s `.span =` line, re-anchored),
  S706/S707/S710 (the lazy cap), S684 (VMSTRIDE's pinned render must not move). REGISTER: row 47 (a meaning step:
  not a layout event; NOT met); A-SKIP's [OPT-NEG] trigger FIRES: "the area's next step is NOT carryable yet: its
  prerequisites P-b and [VMREC] step (b) are unmet"; H-ABI/H-COUNTS FIRE (program bytes, (B) re-pin).
- U4 THE REGIME ROWS ([MEMFN-REGIME]'s first instance; CONDITIONAL on Q-1; CHOICE). `PAIR-r` and `V1-r` before
  `R7w`, their E-stmt and ADVANCE renderer rows (`adv_pair_arm`, `adv_v1_arm`, and the E-stmt pair for FIND sites);
  `kit_pos_sign`; PAIR's contract narrowed to E-find; the word-test writer shared from vrun.c; denies `fd-pair`,
  `fd-v1`. The two rows sit before `R7w`, BEFORE the PRES rows, so `pres_row` indices SHIFT: its readers re-pin in the
  change (src/gen/memfn_sites.c's `pres_row`/`pres_led`, memfn/tests/g2/g2_pres_gen.c, g2_win_gen.c,
  tests/memfn/d27_frame/d27_frame.c, tests/memfn/arm_fixtures.c; r259 CHECKS-3). H5's spec and comment hunks.
  GATE: verdict per H6 on hb (sign), qd (t-1m and tail), qs (MID: the measured loss of the nearest arms), slp, at, dw,
  and the `--analysis` arm per Q-1; js stays the walk (three members). PLANTS: the regime condition dropped (rows fire
  by shape: emit_sweep on the default compile moves); V1's ctz/clz swapped by direction; the sign polarity inverted;
  PAIR's lower-frontier rule `<=`/`<` swapped (G2's two-member family); a threshold read from the uniform mass (register
  rows 31/32's deviation: a NONE compile fires: witness `-e utf8` today). REGISTER: rows 31/32 NOT met (no row reads
  NONE's mass: the condition requires a stated rate; under Q-1 (A) the default prior is a stated rate, not NONE); H-SITES
  NOT met (no new site); [MEMFN-PAIRSTOP] (below).
- U5 THE STAY EXIT FORM (FU-1's STAY event; DIS-6's trigger; DEFERRED). PCREC: forward `stay_advance` states `s`, `n` =
  `subject_length`, `end_back` per the view; KS2's DFA_STAY-forward row into slot FIND; D1 then picks LIBC on |EXIT| 1.
  DIS-6 reading C: `mf_class.reads_member` (an `MF_CLASS_V` step), and `emit_machine_tables` emits `stay<K>` only where
  it is 1. TRIGGER (D77): a measured cell where a forward STAY site with |EXIT| 1 carries the cost. Population: 7
  forward + 19 anchored |EXIT| 1 tables (N1); witness `a(?:$|.)*` (N8, a VIEW site entered at c = n); no bench cell is
  named yet ([CLASS-RUN-SKIP]'s fail-fast census names one). READERS of a dropped table (the note's DIS-6 list):
  run_codegen_tests.sh's stay-table assertions, run_thread_tests.sh TS-2, run_bench.sh THROUGHPUT (e), site_manifest
  STAY, the mech `mlinediff` arm, the adv-stay-* pins.
- U6 THE PRIMING WALK ([PRIME-SPAN]; `prime-span-in-unit`; R-51's two loops). THREE STEPS, in order (r259 F15, R1):
  - U6a THE CENSUS (pcrec's, main's lane; FIRST; its report is U6's GATE: no wiring builds before it REPORTS). (1) THE
    GENERAL CASE, per the row body: which walks step a run of one byte class, and which this design covers: the
    forward and reverse/landing DFA scans (STAY sites: U1 admission; forward forms U5; reverse and landmark: none, H7);
    the VM's loops (VMSPAN: U3; VMSTRIDE, counted spans: the walk); the priming sync scans (U6b/U6c); the priming ROW
    WALK and the capped trailing-run counter (a table chain, not a search: pcrec's Q-3; a REVERSE CAPPED ADVANCE is
    not in the kit's vocabulary, its trigger the census showing one). (2) THE CENSUS: over the .rxt corpus (`--list-
    source`, `-p rx --features all`, default engine) and the bench roster's patterns: artifacts holding a priming walk
    (the two sync spellings, counted per artifact), and the run lengths real subjects reach in the sync scan and the row
    walk (an instrumented artifact, the splice probe's method; Linux, on the bench capability subjects, a job), with the
    N4 subject's generator committed. Instruments committed; populations counted by script (K35).
  - U6b THE DELEGATION (a BYTE-MOVING REFACTOR: answer identity + (B) re-pin). The PRIMESYNC builder delegates both
    sync loops through `pcrec_memfn_advance_site` (walker PRIME, `MF_SITE_ABI` step; forward priming's reverse skip
    with `floor` = `low`, reverse priming's forward skip with `n` = `high`, `end_back` 0); no form row admits PRIME
    until U6c, so the kit renders `generic`'s `while ((more) && (member)) {\n step;\n}` in place of today's one-line
    `while (position > low && !sync[subject[position - 1]]) position--;`: PROGRAM bytes move on every primed artifact.
    The manifest row PRIMESYNC `pending` -> `delegated` (site_manifest_check.py rule 2; C17_ROW_FLOOR stays 16);
    roadmap H-SITES' declared extension shape governs it (one `DELEG_SITE` row, one manifest row, one c4_allowlist row);
    the C12 row of tests/memfn/search_vocab.tsv is removed (R-51's REPLACE; rev 0 named the wrong file). GATE: answer
    identity over the lookaround corpus and product_walk.rxt; emit_sweep's (B) re-pin; a TIMING leg against TODAY (arm
    A = U6b's base tree, arm B = U6b; one binary per arm, the V1 emit diff naming only the sync loops). PLANTS (r259
    CHECKS-6): (a) the bound dropped on the delegated reverse sync (reads below `low`; the forward twin's size_t wrap);
    (b) STAY/EXIT swapped (stops at the first non-sync byte); (c) the direction reversed; (d) `floor` = `low` off by
    one; each witnessed on product_walk.rxt reaching `prime=sync` (S4463's REACH). The anchored rows S4031, S4466,
    S4091 (the `low`/`high` expressions), S4092 (the row walk), S4463 (the line after the scan), S4464/S4465: re-run,
    re-anchored where U6b moves their text.
  - U6c THE CHOICE: KS2's PRIME row admits walker PRIME to slot FIND; `V1-r`'s not-in-one form then serves forward
    priming's reverse sync where STAY is one byte AND a regime is stated (no PRIME-specific row; deny `fd-v1`). By
    default (Q-1 leaning B) it does not fire, and N4 says the kit's part is 14 % of the loss: the rest is pcrec's row
    walk (Q-3). CONDITIONAL on U4.
- U7 SIMD-LAYER FORMS (optional, last; D210). vany.c's `mf_kernel_find_any` as the SIMD form of PAIR under
  `-fmemfn-simd`; reported against pcrec's scalar artifact only; it ROUTES vany.c, so register row 51 is MET and closes
  with it, and [MEMFN-PAIRSIMD] closes with its scalar-beating measurement.
- NOT SCHEDULED: [OPT-3-RUNEND] (a); the pcrec rows Q-2 and Q-4 (HELD, R2).

FOLD / SUPERSEDE (R-53 asks; closing rows is main's) (r259 F24): [MEMFN-PAIRSTOP]: its charter ("ANY TWO-BYTE SET AT
ANY WINDOW POSITION", priced in the stop choice) is MET by PAIR at window sites (finder.c "any two bytes"); its open
half is D176's PRICING (the Q1/Q3 cards, [MEASURE-SET]), independent of U4. [MEMFN-PAIRSIMD]: SUPERSEDED INTO U7;
it closes when U7 routes vany.c with its measurement, not now.

## Register rows (the note's dispositions, carried per unit; r259 F25)

| row | the note's disposition | met at | here |
|---|---|---|---|
| 52 | RIDES with RM-5; ride-along at RM-1 | U1 | CARRIED (byte-identical) |
| 47 (second clause: next `MF_SITE_ABI` layout event) | NOT CARRIED unless the kit rides it | U1 (layout); U2, U6b (values) | NOT CARRIED; serialise with [FLAG-DEMOTE] (R-55 Asked (5)'s second half: Q-5) |
| 48 | NOT CARRIED unless a hook is added | none | NOT met: no hook added |
| 33 | NOT CARRIED (no arm added) | U3, U4 add ADVANCE arms (routed-only) | met at U3: the arms are appended routed-only; `select_arm`'s E_STMT hard-code is unchanged (the frame stays E-stmt), so the retiring trigger is NOT carried; the kit's call |
| 7a | CONDITIONAL on a decision stamp | none | NOT met |
| 8 | NOT MET (no public bit) | none | NOT met |
| 21 | CONDITIONAL on U-2 | none | NOT met |
| 31/32 | corrected first if a k = 1 form reads `cand_ppm_*` | U4 | NOT met (no row reads NONE's mass) |
| 49 | NOT CARRIED (a new entry id) | U3, U4 (cards' canonical instances add `entries[]` ids) | NOT CARRIED (its event is not a new entry) |
| 50 | met by a new G2 reference or re-link | U3/U4 (a reverse reference for V1) | MET where G2 gains a reference function; the kit's call |
| 51 | met by routing vany.c | U7 | MET and closed at U7 |
| roadmap A-SKIP | per trigger; next step not carryable | U3 ([OPT-NEG] fires), U5 | FIRES; NOT CARRIED (P-b, [VMREC] (b) unmet) |
| roadmap A-PLAN | FIRES; C NOT CARRIED | U1 | NOT CARRIED |
| roadmap A-KIND, SP-4 | not carried under DIS-5 | none | NOT carried |
| roadmap A-REV | NOT CARRIED; R28' must not rise | U1, U5, U6b | NOT CARRIED; no new walk spelling outside the kind's entry |
| roadmap A-DFATOP | fires at [OPT-3-RUNEND] (a) | none | NOT met |
| roadmap H-SITES | with S15's row when [PRIME-SPAN] is taken | U6b | MET: the declared extension shape (one DELEG row, one manifest row, one c4_allowlist row) |
| roadmap H-ABI, H-COUNTS | FIRE at each byte-moving landing | U2-U6 | FIRE ((B) re-pins under D207; no abi step: no interface or scaffolding byte moves) |

## Measurement plan

THE RULE: flipcand_design.md's VERDICT RULE table, verbatim (THE STATISTIC: five runs, MED = x[2], IQR = x[3] - x[1];
CELL OUTCOME 1-4 with the A/A pair and the single re-run; REGIME VERDICT; V1-V4). Its reducer is prototyped and
drilled: `spansdes2_evidence/linux/verdict_reduce.py` (nine constructed outcomes, flipcand's drill shape, each through
every rule to one verdict: `verdict_reduce_drill.out`, drill PASS). The job WRITES its raw rows in the reducer's input
format; `compare.py` (a Mac-vs-Linux tool) is not a verdict tool (r259 F18).

THE JOB SPEC (each timed unit's build lane writes the job file; main queues; `NNN` is main's number), from
spanspike's `150-kit-spanspike-timing` with these CHANGES:
- TREE and OUT: `TREE=${SPANS_TREE:?}` (no default: the queued copy names the unit's worktree), `OUT=$TREE/build/spans-
  <u>/out`, the binary `$TREE/build/pcrec` built in that worktree.
- ARMS: the built binary only (no `xform.py`): arm A = `--memfn=no-<row>` (U3 `fd-d1`; U4 `fd-pair`, `fd-v1`; U2
  `stay-seed`), arm A2 = arm A again, arm B = default; U6b's arms are TWO trees (its base and its tip). Before any
  clock: the V1 EMIT DIFF of arm B against arm A over every cell's pattern, written `<pattern-id>\t<named|outside>`
  (named = only the unit's sites moved), and the ANSWER CHECK (match count and span hash per subject, every arm
  against arm A); a mismatch is RED.
- THE STATISTIC: per (cell, arm) FIVE separate `perf stat -e cycles:u,instructions:u` runs, `taskset -c 7`, serial;
  population cells read instructions:u (one run), representative cells cycles:u (five). Rule 1's re-run: the job
  re-runs a cell whose A/A spread exceeds x1.044 ONCE (A, A2 and B together), as round 2.
- OUTPUT: `runs.tsv` (round, cell, regime, metric, arm, run, value[, layer]), `emit_diff.tsv`, the answer log; the
  verdict line: `python3 -I docs/dev/lanes/spansdes2_evidence/linux/verdict_reduce.py $OUT/runs.tsv --emit-diff
  $OUT/emit_diff.tsv`.
- Declarations kept: `TIMING; idle-ok; cap 3600; est 900; patience none`; under `scripts/boxlock run`, in a timing
  window.

REGIMES (H6): LONG (hb, qd-tail, lar, pwd), SHORT (js, slp, at, dw), MID (qs), flipcand's five (rare, dense, LIT,
RANDOM-LIKE, 512-byte chunks), the bench cells; per unit: U2 flipcand's E population; U3 lar on `t-hyb-logline-16k`,
pwd on `t-evil-match-60k`, `[^\n]` on 512-byte chunks and a 20-byte-line synthetic; U4 hb, qd (t-1m, tail), qs, js,
slp, at, dw, with and without `--analysis`; U6b the N4 subject and the bench's lookflip subjects.

VECTORSCAN (G2's report): the inference rule spanspike's "Scaled" paragraph used (pcrec ns x ratio / vectorscan ns,
from a named pcrec-bench capability run's cell), stated with its source run; no new bench run is owed by this design.

THE CARDS (D176): each NEW routed method adds its row to memfn/data/cards/kit-grid.tsv (the routed forms' cards;
NOT kit-kernels.tsv, the standalone kernels' file, r259 F18), measured under kit-grid's own protocol, each timed arm
the form's canonical instance rendered by formhash.c's entry table: PAIR on the ADVANCE frame ({",\n}, {",'}), V1 sign
and not-in-one (both directions), LIBC on the ADVANCE frame ({\n}). No spike kernel (`gen_xover.py` needs an OUT.h
argument and times three spike sets only).

LINUX LEGS (exact commands; `<u>` = u2 | u3 | u4 | u6b; `<tip>` the unit's tip):

      cd /home/pcrec/projects/pcrec
      git fetch origin lane/spans-<u> && git worktree add worktrees/spans-<u> <tip>
      scripts/boxlock run -- make -C worktrees/spans-<u> -j16 build/pcrec
      scripts/boxqueue add --name NNN-kit-spans-<u>-timing worktrees/spans-<u>/docs/dev/lanes/spans_<u>_evidence/linux/NNN-kit-spans-<u>-timing
      # its header sets SPANS_TREE=/home/pcrec/projects/pcrec/worktrees/spans-<u>; the verdict:
      python3 -I worktrees/spans-<u>/docs/dev/lanes/spansdes2_evidence/linux/verdict_reduce.py \
          worktrees/spans-<u>/build/spans-<u>/out/runs.tsv --emit-diff worktrees/spans-<u>/build/spans-<u>/out/emit_diff.tsv

U1: none (byte identity). U2: flipcand's unit-6 E job (main's), whose output feeds the same reducer.

## Questions for main and the owner

- Q-1 (OWNER; asked through main) WHICH RATE MAY A REGIME ROW READ? THE QUESTION: for a stop set of two bytes, or a
  byte range, the kit has search forms that win when the stops are rare and lose when they are common. Two of your
  rulings pull different ways. The walk ruling (D169 addendum): "V1 or a wider mask form is chosen only where a
  measured or caller-stated regime says the stops are sparse or irregular". The rate-source ruling (D186 add. 2):
  "I'd say if no analysis is provided, use the default", and "The default is by encoding as well"; and on UTF-8
  ([UTF8-RATE], `utf8-weighting`), structure reaches the kit "only through the frequency table". RUN EXAMPLE (holding
  the form fixed: the plain two-`memchr` composite, the spike's arm M, Linux): `(["'])(?:(?!\1)[^\\]|\\.)*\1`
  (quoted-delim) stops at `"` or `'`: the shipped table says 1 byte in 219; the form runs x0.542 of today. `"[^"\n]*"`
  (qs) stops at `"` or newline: the table says 1 in 75, the real runs (inside quotes) are about 9 bytes; the form runs
  x1.079 (slower). (PAIR's own leapfrog is unmeasured; U4 measures it.) OPTIONS: (A) the shipped default prior counts
  as the regime on a blind compile (D186 add. 2 as written); qs-shaped sites can lose and go to you first
  (`flip-recovery-bar`); C1's cells close by default as far as scalar can; under `-e utf8` today NONE answers and no row
  fires, which [UTF8-RATE]'s table changes when it ships (the first regeneration event that moves U4's picks). (B) only
  a caller-named `--analysis` bundle counts; this NARROWS D186 add. 2 for these rows; by default the walk stays and C1's
  two cells stay reported losses (D210), closing only under `--analysis`. LEANING: (B), because qs shows an authored
  table misleading on structure; but (A) is your later ruling as written, so the kit asks rather than narrows. The
  threshold itself: the spike's in-situ crossover (Mac only) is a median run of 16-32 bytes; under geometric gaps that
  is a mass of about 21,700-43,300 ppm (median = mean x ln 2; rev 0's 31,250-62,500 equated median and mean, r259
  F20); it is UNMEASURED and Mac-only, so U4's Linux verdict sets it, never this number.
- Q-2 (MAIN; PCREC ROW, HELD under D212 add. 1, R2) THE HYBRID's `[^\n]` LABEL STATE (arch U-1; lossread C4's F4):
  `rx_s53` in logparse's hybrid prefilter steps `[^\n]` with no stay site. A pcrec row: give the label representation a
  STAY site (so U1's admission and U5-style forms reach it). TRIGGER: U3's verdict (the cell's other site) and main's
  exception to the hold. No kit unit needs it to land; G2's vectorscan target does (G2 restated).
- Q-3 (MAIN) THE PRIMING ROW-WALK JUMP (U6's pcrec half; excepted with [PRIME-SPAN] by `prime-span-in-unit`): N4
  measured it at x0.516 alone (76.7 % of the loss). LEANING: main designs it AFTER U6a's census (R1), as its own axis
  (its own arm: not inside U6b's or U6c's deny).
- Q-4 (MAIN; PCREC ROW, HELD, R2) THE VM CLASS TEST AS A TABLE (spanspike's Tb): the clean witnesses are cells with no
  F4: dw t-1m:bench x0.875 (B), pwd x0.972 (B); lar's x0.491 (B) includes a NEW skip at F4 (xform.py inserts one for
  every arm but T and D), and on B slp Tb x1.036, eq x1.013 (r259 F27). A pcrec T4 member row (D139 item 2). TRIGGER:
  main's exception to the hold.
- Q-5 (MAIN, FYI) `MF_SITE_ABI` steps: U1 32 (layout: `walker`), U2 33 (value DFA_SEED), U3 34 (meaning: ADVANCE's
  bound hooks), U6b 35 (value PRIME); U5 an `MF_CLASS_V` step. Readers by grep (P1: 78 files). R-55 Asked (5)'s second
  half ("where does it sit against [FLAG-DEMOTE]"): U1's layout step is register row 47's event; the kit does NOT ride
  it, and asks main to serialise it with [FLAG-DEMOTE] as LC-1a's step was.
- Q-6 (MAIN) THE PCREC FACT HUNKS UNDER THE HOLD (r259 F23): U3 (`vm_span_advance` states `s`/`n`/`end_back`), U5
  (`stay_advance` the same, and the table loop made conditional), U4 (H5's PF comment and spec hunks) exist only to feed
  kit forms. LEANING: they are the kit's exempt work ("The kit work is not held ..."); main confirms or names them held.
- Q-7 (MAIN) THE IDENT_MEMFN CHECK: main's plan row (R3) tying emit_sweep.py's IDENT_MEMFN hand list to options.def;
  the new deny rows here (`stay-seed`, `fd-pair`, `fd-v1`) are added to the hand list by each unit until it lands.

## Standing questions (docs/design/CLAUDE.md)

1. Measurement regime: RELEVANT. Every timed number names its box (Mac directional, Linux verdict), compiler (gcc-16
   Mac, gcc 15.2 Linux), libc (macOS vs glibc AVX2 `memchr`: the spike's memchr crossover moves from 32 (A) to 1-2 (B)
   on non-periodic runs), regime (periodic vs geometric runs, hit vs miss, whole subject vs 512-byte chunks), and the
   statistic (five runs, MED, IQR, A/A). A Mac-only crossover never sets a threshold (Q-1's band is labelled so). The
   prior's masses and the stay counts are compile-time facts, not timings. A regime that flips a verdict goes to the
   owner (V2) before any narrowing.
2. Independent control: RELEVANT. U1: today's emitted bytes (emit_sweep at both bases and the measured `-fno-scan-
   edge` floor), the arm pins, the N2 counts from the emitted transition tables (u1/stays.py), the order equivalence
   simulated against today's own algorithm (u1/order_sim.py). Forms: the plain loops share no helper with the forms
   (forms.c); the window checker; the negative controls prove the harness fails; the splices compare against today's
   binary answers. The cross-hook bound: the `adv-bound` lever over the corpus. Populations counted by scripts
   (stay_census.py, mfstay_count.py, the U6a census; K35). Each plant names its witness ([MECH-REACH]); the two UNBOUND
   sites (`prefilter_owns_start`, U3's `SF_REVERSE`) get witnesses before their plants are filed.
3. What moves when data is regenerated: RELEVANT. `S192`'s 192, `S-seed`'s 32 and U4's threshold are labelled row
   data (`basis`, D149); a re-measured threshold moves PROGRAM bytes only ((B) re-pin, D207). `MF_SITE_ABI` and
   `MF_CLASS_V` steps are kit seam events, not artifact abi events. A regenerated `default` prior moves U4's picks only
   under Q-1 (A); [UTF8-RATE]'s table is the first such event. Cards are append-only by version. `PCREC_STAY_SKIP_CAP`
   is an allowlist entry, not a registry row: no `--list-limits` byte moves.

## What is deleted

- U1: `bestcnt = 191`; the three bare 4s; the second derivation of `more` (it moves into `stay_advance`); scanedge.c's
  three inline stay spellings (register row 52); the "chooses" comment cites of `pick_skip_states`.
- U3: VMSPAN's "descriptive only" clause. U5: STAY's, and the unconditional `stay<K>` loop. U6b: the two hand sync
  loops, PRIMESYNC's `pending` row, search_vocab.tsv's C12 row.
- PREVENTED by the shape (the note's entries, carried, r259 F12): a second finder for the class-run skip (the form is
  slot FIND's row set); a pcrec `memchr2`/`memchr3` row or stamp; a second complement home (kit_pos.c only); a second
  home for a two-member one-position find beside PAIR (F19); a second resumable-find form beside `mfind_text` (F20); a
  second one-member inline finder beside FF_MFIND (D197); a new `fd_form` value for a form an existing member already
  expresses; a per-consumer skip site for E, [OPT-NEG], [OPT-3-RUNEND] or [PRIME-SPAN]; a per-(form, slot) deny; a
  `!=`-chain form; a second writer of the 8-byte word test (vrun.c's).
