# U1 prototype notes (r260 memfn-spans-design2)

## Status

Built items 1-3 in full and item 4 partly (arm_fixtures + g2_gen). `make -j8 CC=gcc-16 build/pcrec build/pcrec-harness`
is clean (no warnings after the `nx` fix, OC-5). The diff touches 12 files (u1.patch, 1178 lines).
- KIT: memfn.h (MF_SITE_ABI 32, enum mf_walker {UNSTATED, DFA_STAY, DFA_EDGE, VM_SPAN, __COUNT}, mf_site.walker LAST,
  mf_walker_name); compose.c (walker_name[] + accessor, walker_check in site_check, THE STAY ASK in ask_sel before
  select_arm, MF_TRACE FD_STAY_ASK record in mf_ask, the STEP-define refusal in define_sel); kit.h (fd_admission,
  FD_STAY_QUIET/ASK, fd_admit); finder.c (FD_STAY slot, fd_slot_name[], the `admit` column after `link`,
  SF_WK_DFA_STAY/SF_STAY_UNIFORM, ct_s192/ct_sstep, rows S192 and S-step APPENDED after P9, fd_scope as the
  fd_scope_rows[] table, fd_admit, the listing labels the slot by fd_slot_name and prints SKIP/STEP as the STAY pick).
- PCREC: PcrecAdvance.walker; stay_advance (DFA_STAY, `more` derived inside), edge_advance (DFA_EDGE), vm_span_advance
  (VM_SPAN); pick_skip_states(const DfaForm *, int, int out[PCREC_STAY_SKIP_CAP]) sorts (count desc, index asc), asks
  per state on ONE reusable site, stops at the cap, rc -1 -> pcrec_ctx_fail; `bestcnt = 191` and the bare 4s gone;
  DfaForm.skip[PCREC_STAY_SKIP_CAP]; PCREC_STAY_SKIP_CAP 4 in internal.h.
- RIDE-ALONG: pcrec_dfa_edge_stays inline in internal.h (OC-4); scanedge.c :459/:505/:586 routed (OC-5); comment cites
  re-pointed (OC-6).
- TESTS: arm_fixtures.c (adv_site states DFA_EDGE, stride_site VM_SPAN, tgt[] gains a walker column: stay rows DFA_STAY,
  edge rows DFA_EDGE, vmspan rows VM_SPAN); g2_gen.c (fill_site states walker, st_ref_base, the three "named:
  ADVANCE-without-*" NCASEs and the fold_kind ADVANCE case state DFA_EDGE, new walker refusal cases and the
  191/192/193 admission api check; OC-20).

## Open choices and text-vs-code gaps

- OC-1 (TEXT-VS-CODE) "REFUSALS": "`VM_SPAN` with `nterm != stride`". The kit has NO stride fact separate from
  `pred.nterm`: pcrec's `pcrec_memfn_advance_site` writes `s->pred.nterm = a->stride` (src/gen/memfn_sites.c:1085)
  and the gate's `cl_stride` reads `stride` AS `pred.nterm` (memfn/src/gate.c:527-533). The refusal is a tautology
  (never fires) and has no G2 witness possible. Implemented as NOTHING (comment in site_check); a critic should ask
  what fact "stride" names here.
- OC-2 (AMBIGUOUS) "REFUSALS": "`DFA_STAY` ... with `count` stated". `count` is an `mf_hooks` field (a define hook),
  which `site_check(const mf_site *)` cannot see (memfn/src/compose.c:887). Most literal site-side reading:
  `count_by_caller != 0` (the site fact pcrec sets iff it names `count`, src/gen/memfn_sites.c:1084). Implemented that way.
  A site with the `count` hook stated and `count_by_caller` 0 is legal per memfn.h (kit-declared counter) and is NOT refused.
- OC-3 (TEXT-VS-CODE) "The ask, pcrec's side": "`PCREC_STAY_SKIP_CAP` ... placed in internal.h before `DfaForm`".
  `DfaForm` is NOT in internal.h; it is a file-local struct in src/gen/emit_dfa.c (`typedef struct DfaForm DfaForm;`
  emit_dfa.c:4170, body with `skip[4]` at emit_dfa.c:6414). Placed the macro in src/core/internal.h beside
  `pcrec_scan_has` (internal.h:~3439). limits_check.sh allowlist NOT edited (scripts/ outside the diff scope; skipped).
  Also: internal.h's neighbouring limit PCREC_MAX_SCAN_EDGES is a `limits.def` row (D90, internal.h comment just below
  pcrec_scan_has); the text puts the new cap on limits_check.sh's allowlist instead. A critic may ask which home D90 wants.
- OC-4 (TEXT-VS-CODE) RIDE-ALONG: "`dfa_edge_stays` to an inline beside `pcrec_scan_has` in src/core/internal.h".
  `dfa_edge_stays(const Dfa *d, int st, int cl)` takes the `Dfa`, but `pcrec_scan_has` sits at internal.h:3439, BEFORE
  `Dfa` is defined (internal.h:3669; DState ends 3436). An inline there cannot take `const Dfa *`. Chose:
  `static inline bool pcrec_dfa_edge_stays(const DState *st, int self, int cls) { return st->tr[cls] == self; }` beside
  pcrec_scan_has (renamed with the header's `pcrec_` prefix, as pcrec_scan_has has). The emit_dfa.c static and its
  forward declaration are deleted; its 3 callers (cand_from_escapes, pick_skip_states, stay_set) call the inline.
- OC-5 (AMBIGUOUS) RIDE-ALONG "scanedge.c's three spellings": the deleted emit_dfa.c comment listed them as
  "`nx == s`, `t == p`, `t == s` after a `tr[]` load". scanedge.c has FOUR such compares: :459 `t == p`, :505 `t == s`,
  :586 `nx == s`, and :604 `t == s` (t = tr[cur][cls], cur != s: an edge back INTO the head, not a stay). Routed :459,
  :505, :586; left :604 (it is the "edge INTO some other named state" the comment excludes). Routing :586 left
  `nx` unused (`int a = acc_of(d, s), nx = ...` -> -Wunused-variable), so `nx` was deleted: a ride-along the text does not
  mention.
- OC-6 (AMBIGUOUS) RIDE-ALONG "the three scanedge.c comment cites of `pick_skip_states` re-pointed ('orders and caps the
  kit's verdicts')"; "What is deleted": "the 'chooses' comment cites". None of the three cites (scanedge.c:72, :182,
  :227 in base) says "chooses". Re-worded all three to name the stay skips and add "(which orders and caps the kit's
  verdicts)"; :227's "spends four of" became "PCREC_STAY_SKIP_CAP of".
- OC-7 (TEXT SILENT) "Slot STAY": the STAY rows' GATE CONTRACTS. Every fd row walks the gate (kit_walk, compose.c:110;
  gate_check declines any stated DEFINE field a row does not serve). An ADVANCE site states hooks no FIND/PRES contract
  serves (`more`, `peek`, `step`, `cursor`, `count`, `indent`...; FD_SERVES_COMMON in finder.c lists none of them), so
  a STAY row built with FD_CT would DECLINE every STAY site and the slot would answer nothing. Chose: ct_s192 / ct_sstep
  with `use_none` and every DEFINE field served MF_ANY (FD_SERVES_STAY in finder.c). The text's "THE GATE'S CONTRACTS"
  paragraph is about the ARMS at U3, not the slot rows.
- OC-8 (TEXT-VS-CODE) S192's condition "`kit_pos_count(STAY)` >= 192": finder.c's ONE comparator is "lhs OP key, every
  threshold a set key" (finder.c ~:118, fd_cmp / cmp_eval). A literal 192 cannot be written in that column without a
  measurement-set key (`kit.*`), which no set carries. Chose: two new FACT bits (SF_WK_DFA_STAY 1<<19, SF_STAY_UNIFORM
  1<<20) computed in fd_admit with a named literal `FD_STAY_UNIFORM_MIN = 192` in finder.c; S192 states both facts.
  So the threshold is NOT a set key (the listing's keys column shows none for S192).
- OC-9 (TEXT VS ITSELF) "KS2 becomes a declared TABLE ... one row per (op, handoff, walker, direction, nterm, span)":
  those six columns cannot state today's scopes: FIND needs `form == STMT` (finder.c fd_scope, base :628), PRES needs
  `npspan && pspans`, and STAY needs `!count`. Chose: fd_scope_rows[] with columns op, form, handoff, walkers (mask),
  dirs, nterm, span_unbounded, no_count, pres (SC_ANY = not read). First match, one slot per site (as today's chain).
- OC-10 (TEXT SILENT/AHEAD) FD_STAY's scope is "walker in {DFA_STAY, DFA_SEED}"; DFA_SEED lands at U2 and has no value
  at U1, so the U1 scope row is DFA_STAY alone. At U1, S192's own `walker == DFA_STAY` test is therefore REDUNDANT with
  the scope (it only bites at U2); the plant "the walker test dropped from KS2's STAY row" is the meaningful one at U1.
- OC-11 (TEXT VS ITSELF) The function name: "decided by `fd_admit` (the slot's walk, quiet)" vs the trace record
  "`fd_stay(..., FD_STAY_ASK, ...)`". Chose ONE function `fd_admit(art, s, def, mode, &row)` with modes FD_STAY_QUIET /
  FD_STAY_ASK (kit.h); fd_admission (FA_NONE/FA_SKIP/FA_STEP) moved to kit.h because compose.c reads it.
- OC-12 (TEXT-VS-CODE) REFUSALS live "in `site_check` ... which runs for every op". A WINDOW site never reaches
  site_check: ask_sel returns from the `wplan` branch first (compose.c ask_sel, `if (wplan) {...}` before
  `site_check(s)`), define_sel sets `why = wplan ? NULL : site_check(s)`, and memfn.h's ctx_exact comment says so
  ("on a WINDOW site (which never reaches site_check)"; wf_old_fields refuses old fields there). So "a non-ADVANCE site
  with `walker` stated" is NOT refused on a window site. Not fixed (wf_old_fields untouched, per the text's own "NOT
  window_check.c's").
- OC-13 (TEXT SILENT) Name table placement: "the kit's one name table (`walker_name[]`, designated, beside the enum)".
  The enum is in the PUBLIC header memfn.h; a designated array "beside" it would be a static in a public header. Chose:
  `walker_name[]` in compose.c beside walker_check, the accessor `mf_walker_name(uint8_t)` declared in memfn.h (MF_NS'd),
  enum gains `MF_WK__COUNT` for the _Static_assert. Nothing in pcrec calls the accessor yet (MFSTAY skipped).
- OC-14 (TEXT SILENT) Where the STEP-define refusal sits: in define_sel (compose.c) after site_check and the denies
  check, BEFORE select_arm, skipped when a window plan routes. So on a DFA_STAY site under 192 whose hooks would ALSO be
  gate-declined, the refusal text is the STEP one, not the gate's field list. mf_emit inherits it (it calls define_sel).
- OC-15 (TEXT SILENT) "the ask ... builds the site with the define's own hooks": pick_skip_states needs the ART at
  derive time: `pcrec_memfn_art(cx)` is now called inside dfa_form_derive for every machine with an eligible state
  (base creates the art lazily at the first site builder). For a compile whose machines have eligible states but no
  admitted one and NO other memfn site, an art now exists where base had none (mf_art_end runs over it; harness levers
  register on it; MF_TRACE art numbering shifts). Smoke saw no byte move; the coordinator's corpus sweep is the test.
- OC-16 (TEXT-VS-CODE, minor) The text's "`more`'s text moves INTO `stay_advance` (forward: `scan_position <
  subject_length`, or `+ 1 <` under a view; reverse: `f->scan_more`)" is accurate (dir_fwd_skip hard-coded the literal
  `scan_position`, base emit_dfa.c:10605; dir->reverse holds exactly for the two dir_rev_skip directions, reverse and
  landmark, emit_dfa.c:10737/10821). Moved verbatim. The forward literal still ignores `f->dir->posv` and `f->bound`
  (all forward directions spell `scan_position`/`subject_length` today, so no byte moves).
- OC-17 (TEXT SILENT) Reusable site mechanics: `pcrec_memfn_advance_site` copies `*a` into an arena `own` whose `member`
  POINTER is kept, so re-pointing works by writing the caller's `member[0]` and re-filling the caller's `set` buffer
  then `pcrec_memfn_term_set(&site->pred.term[0], ...)`; implemented via a new `stay_advance_in(f, K, set, member)`
  (caller storage) beside `stay_advance(f, K)` (arena storage, the emit path). The EMIT path still builds its own site
  per emitted skip (<= CAP), as base. `mf_rows` is allocated per ask (proof_cap 0 on ADVANCE: only the struct).
- OC-18 (TEXT SILENT) Eligible-state storage: a `StayCand` array of d->n entries from the compile arena per machine
  (d->n up to 32,000 -> 256 KB arena per machine at the worst case, never freed), sorted with qsort. The text bounds
  asks and member text but not this.
- OC-19 (TEXT SILENT) PcrecAdvance gains `uint8_t walker` appended LAST (memfn_sites.h); `pcrec_memfn_advance_site`
  copies it to `s->walker`. A builder that forgets it gets 0 = UNSTATED = refused (loud), as intended.
- OC-20 (TEXT VS ITSELF, G2) "G2's ADVANCE family (DFA_STAY cases only over sets >= 192, plus NEW expected-refusal cases
  below 192)": G2's random generator (g2_gen.c fill_site) draws ADVANCE sites with arbitrary sets, spans and counters.
  Chose: a generated ADVANCE site is DFA_STAY iff it is in slot STAY's scope AND its set has >= 192 bytes, else
  VM_SPAN (strided) or DFA_EDGE (one term). So the generator's walker choice RESTATES S192's rule (a control sharing a
  source with what it controls; learnings §3). Added refusal cases (each refusal, both STEP-define witnesses at 191 and
  1 bytes) and an api check of mf_ask's `exists` at 191/192/193 against `cnt >= 192`. G2 floors NOT re-pinned (not run).

## Smoke

Proto `proto/tree/build/pcrec -p rx -o proto/smoke/X.c` vs base's binary into `proto/smoke_base/X.c`, `cmp` .c and .h:
- p1 `.*=.*`: IDENTICAL (.c and .h), stay tables 2/2 (proto/base).
- p2 `a[\x41-\xff]*\n` (the 191 neighbour, N7): IDENTICAL, 0/0 stay tables (S-step answered at the ask: exists 0).
- p3 `a[\x40-\xff]*\n` (192): IDENTICAL, 3/3.
- p4 `a[^\n]*b[^\n]*c[^\n]*d[^\n]*e[^\n]*f`: IDENTICAL, 12/12 (the cap-and-order witness).
- p5 `\W+x`: IDENTICAL, 3/3.
- p6 `a.*b\b`: needs `--features assertions` on BOTH binaries (without it both refuse: "\b requires module
  'assertions'"); with it IDENTICAL, 4/4.
Extra (same method): `[^\n]*x --engine=vm`, `.*=.* -fno-scan-edge`, `\W+x -fno-scan-edge`, `[a-z]{3,10}`,
`(?:ab)+c --engine=vm`, `x[a-z]{2,40}y`, `[0-9]{4}-[a-z]*q --engine=vm`, `(?<!x{300})c+ --features lookaround`,
`(?<=ab).*cd --features lookaround`, `.*=.* -e utf8`, `foo[^\n]*bar`: all IDENTICAL.
Fixtures: tests/memfn/arm_fixtures.c compiled (gcc-16 -Wall -Wextra -Werror) against proto's libpcrec.a and base's
against base's (binaries under proto/fx/); both rendered every fixture, rc 0, and every output part and the id list
are byte-identical (diff -r empty). memfn/tests/g2/g2_gen.c COMPILES against proto's libpcrec.a (one pre-existing
-Wmissing-field-initializers warning at g2_gen.c:204, not mine); NOT RUN. compose.c and finder.c compile with -DMF_TRACE.

## Skipped

- MFSTAY trace (PCREC_CAND_TRACE) and its "trace build asks EVERY eligible state" rule: not built.
- limits_check.sh LIMIT allowlist row for PCREC_STAY_SKIP_CAP (scripts/ is outside the diff scope).
- tests/memfn/d27_frame/d27_frame.c case 14 (a D27 author's file; the text says main confirms the line): NOT edited, so
  that fixture's ADVANCE case now states walker UNSTATED and will be refused.
- G2 not run; its ADVANCE floors not re-pinned; rows_check.py / finder_check.py (STAY_ROWS) / reach_equal --map /
  run_arm_pins / emit_sweep / sabotage re-runs / docs/spec and memfn docs (fields.def `walker` FIELD row, finder
  history log, CLAUDE.md file lines): not touched. No fields.def MF_FIELD for `walker` was added (the gate does not
  read it; the text does not ask for one).
- No `--memfn=` deny for S192 (text: none) and none for S-step.
- G2 refusal-case ordering: the walker refusal cases share s0's FIND hooks (as the base ADVANCE CASEs do), so some may
  be refused for a reason other than the walker; only the 191/192/193 api check uses clean ADVANCE hooks.

PROTO COMPLETE build=ok
