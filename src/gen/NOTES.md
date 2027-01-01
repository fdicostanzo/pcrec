# NOTES — history, lessons and rationale for this directory

Not auto-injected. CLAUDE.md is the orientation guide; text moved here verbatim from it (2026-10-22, size limit) lives below.

## DFA emitter organization: layers, derivation readers, hazards, wave gates

- Layer 1: the form is a VALUE. Per axis with >= 2 real forms there is a `static const` list in PREFERENCE order, first applicable wins: A `dfa_reprs`, B prefilter (`cand_rows[]` NEXT rows via `cand_select`), C `dfa_views`, D `dfa_seeds`, E `dfa_accs`, F `dfa_dir_forward`/`_reverse`, G `dfa_matches` (entry form, ENG-ABS), H/I scan edge (OPT-5), J start-pinned search. Rules: (1) every list's LAST entry always applies (`cand_always`); (2) the chosen object's `c.name` IS the stamp value (never re-derive a stamp from a predicate); (3) a `-fno-*` deny is the object's `c.deny` field, a FILTER on the list, never a clause in the emitter body; (4) only axes with >= 2 real forms get a list (facts stay booleans, D75 addendum). A new candidate needs no edit to the read-only axis accessors (`pcrec_dfa_axis_*_cands`, used by `--list-axes`).
- Layer 2: the emitted state is an OPAQUE TOKEN (typedef + accessors per machine at file scope via `repr->emit_token`); `emit_scan_loop` and `emit_machine_tables` are written once and called with forward and reverse `DfaForm`. A new table representation = one `dfa_reprs` entry + one `emit_token`. `<M>_row` MUST NOT be hoisted (a divide under pre-multiplied tables). Emitted state constants are scaled at EMIT time by `repr->cell_of`.
- ONE derivation, N readers (never restate a condition at a second site): `attempt_cand`, `unanch_start`, `dfa_engine_is_empty`, `dfa_match_of`, `req_admit`, `dfa_search_start_of`, `vm_marked`, `vm_cursor_fits`, `vm_cuts`/`vm_lifts`, `under_atomic` (threaded, never stored). The start-decision table is `cand_rows[]` ([START-TABLE], `docs/design/start_table.md`, D148): readers ask `cand_select`/`cand_read` (a slot's predicate asks another slot's row, never restates it), `CandNode.reads[]`/`kask` declare every read; `tests/codegen/run_cand_rows.sh` and `run_cand_oracle.sh` check.
- `emit_unanchored` handles EOL and non-EOL machines in ONE function (M2.12: a forked `$` copy lost the prefilter/skip loops). Under EOL every skip is bounded at n-1 and scan avoidance runs BEFORE the accept/EOL evaluation (D11). `views = eol || endv` is what every former `eol` site reads. `emit_view_select` is one branch that reproduces the old string (byte-identity discipline); `endvar == -1` = same as EOL view. The start dispatch order is load-bearing (`start == 0`, then `== startpos`, then above). `pick_skip_states` declines states whose accept varies by class. The `last_accept_position == (size_t)-1` gate is load-bearing. A reference knob for an identity gate goes at the emitter AND at the analysis action (`#ifndef` in `src/ir/dfa.c`) - a knob inside the sabotaged source cancels (wave D finding).
- Cost/soundness hazards: `vm_cost` must charge every trailed write (`A_ATOMIC` mark, `\K` one trail entry per emitted `\K`) or the artifact refuses subjects it can match; `A_CAP` publish-at-close for groups some `A_BREF` names (suppression covers both halves of the pending+pair publication); an atomic group's follow is zeroed at the BOUNDARY (`vm_atomic`) and restored after the cut; `vm_cut` is reused unchanged; the lookaround/callee follow is scoped to 0; slots 0 and 1 are never members of a call's `W`; `call_top` is on every frame and both reset functions set `call_top = CALL_TOP_NONE`; the callee region has its OWN exit; the `goto *` is written out inline per region; all call bytes gated on `Vm.has_calls`; `<prefix>_search_in` delegates to the un-suffixed entries never the reverse ([DD-14.FB]).
- Wave knobs/gates: `tests/codegen/run_endvar_identity.sh` (S69), `run_wordctx_identity.sh` (S71), `run_mlinectx_identity.sh` (S76), `run_gstart_identity.sh` (S83), `[M6.2-WORDB]`/`[M6.2-KRESET]`/`[DD-14-RECURSION]` blocks in `run_codegen_tests.sh`, `tests/assertions/run_mline_diff.sh`/`run_kreset_diff.sh`, `tests/codegen/run_dfa_stamps.sh` (stamp == loop), `run_vm_identity.sh` (DFA-only output byte-identical to pre-VM), `run_object_neutrality.sh`, `run_vm_frameless.sh`, `run_dfa_uniform_fold.sh`, `tests/utfcheck/`, `tests/kitproof/`, `tests/partlayout/`, `tests/compound/`.
- Stamp-scope rule: a stamp belongs to the mechanism it names, not the artifact kind that usually carries it (a hybrid stamps the scan it inlines through `pcrec_emit_dfa_scan_stamps`, gated on `fit.prefilter` only; `pcrec_artifact_has_dfa_scan`). `rx_info` mirror fields call the same derivations as the macros.
- `--emit-ir` is table-contract TSV ([DD-8], D106/D108; contract `docs/spec/ir_listing.md`, read before changing it): named `#section` blocks, cells literal or arena fragments, an empty population is a ROW with empty cells, never a `#` remark.
- `emit_state_legend` allocates from the arena; after a change run the witnesses in D105 notes (`x[0-9]{500}y`, `(?i)a{2,40}Z`, `((a)|b){0,4000}c`, `[a-z]{0,16384}`).
- Entry linkage is decided in `entries.c` only (EXPORTED / STATIC / OMITTED, derived edges from `entry_rows[]`); a request it cannot honour is an internal error. Attribute text comes only from `attr_text.c` (`pcrec_attr_text`). Part layout decisions only in `part_layout.c`'s declared first-match tables.

## Emitted text: discovered-by-emitting facts, masked flags, noclone

- Emission is DISCOVERED-BY-EMITTING for some facts (`Job.enc_mask`, class pool, cursor local, `has_push`): the prologue is written AFTER the program body; `job->enc_mask` is copied before use per the timing rule in `enc/CLAUDE.md`.
- Strategy-denial and force-pair flags are masked out of `rx_info.flags` (`emit_info_def`; mask DERIVED from `src/core/axes.def` minus the `kept` set, [FLAGBITS]): an axis that changes no answer must not make behaviorally identical artifacts differ; the activity record is `<PREFIX>_VM_STRATS` etc.
- `<prefix>_search` carries `__attribute__((noclone))` ([K24]): do NOT delete as decoration or replace with `hot`/`cold`; the lever must live in emitted text. One site serves both engines (`emit_search_head`). Reasoning: docs/dev/known_issues.md K24, docs/design/backtracking_vm/k24bisect_impl/k24_fix_note.md.

## [FINDALL-NEXT] lane iterland: additions carried from lane/itertri (verbatim)

- **emit_iter.c** — [FINDALL-NEXT] I1 + I4: the find-all iterator's text (`<prefix>_next`, `<prefix>_next_n`, the one body `<p>__one` both inline, its bind/step parts, the shared block's `rx_iter`, and setters); the section below.


## [FINDALL-NEXT] I1 — the find-all iterator (lane i1build, 2026-10-21; abi 82 -> 83)

`docs/design/findall_iterator/findall_iter.md` rev 3 as cut by the I1 rulings (§12 there);
`docs/spec/match_api.md` §3.8 is the contract.

- **emit_iter.c** (new) writes the iterator: the shared block's `rx_iter`,
  its states and setters (`pcrec_emit_iter_abi_types`), the header's
  `<prefix>_iter_buffers` and `_next` declaration, and the iterator's text
  (`pcrec_emit_iterate`, the `iterate` combinator of `entry_rows[]`):
  `<p>__bind_checks` (the caller-position prologue `<prefix>_search` runs,
  via `pcrec_emit_startpos_guard`, run once at bind), `<p>__enter` (the state
  machine and the setters' normalization), `<p>__step` (the retry, the
  search, PCRE2's advance; commits only on a match), the VM's
  `<p>__step_own` (the storage binding `<prefix>_search` makes, tiered or
  frameless) and `<prefix>_next`. The engine emitters supply the search body
  `<p>__find` and the retry `<p>__retry` and say the step's shape
  (`PcrecIterText`).
- **The split** (iterfix2: only where it buys something). Where the search
  entry's caller-position prologue writes anything
  (`pcrec_startpos_prologue_on`: a UTF check, or an encoding start guard
  that is on) and an iterator is requested, emit_dfa.c's `<prefix>_search`
  is a wrapper (`pcrec_emit_search_wrapper`) over `<p>__find`, which
  `emit_search_head` writes as an EF_BODY row (entries.c);
  `find_body_shared` makes it `noinline` on the attempt route's body (a copy
  in each caller saves under half a cycle) and `always_inline` elsewhere; emit_vm.c's search loop is `<p>__find`
  and `<searchfn>_run` is the range test then the guard over it
  (`vm_emit_search_run_prologue`). Elsewhere nothing splits: the entries
  are their pre-iterator text (EMIT-1: instruction-identical) and the step
  calls the search entry itself.
- **The retry** is THE RETRY TABLE (emit_iter.c): the first row that applies
  names the stamp value and what the build needs (`PCREC_ITER_NEEDS_*`;
  compile.c builds `Job.nedfa` only on NEEDS_NEDFA). DFA:
  `pcrec_emit_dfa_retry` is one anchored attempt of `Job.nedfa` at `q`
  (`dfa_dir_anchored` with `^`/`\A` false past 0, through
  `pcrec_dfa_start_from_context`). VM: `vm_emit_retry` runs
  `<p>__match_notempty`, a textual copy of the matcher
  (`vm_emit_guarded_matcher`) whose accept carries
  `if (scan_position == ctx->pos) goto <p>_fail;`, so no existing entry
  carries the guard.
- **The residual twins** (src/enc/enc.c): every out-of-line residual entry
  is a static `<p>__<name>`; the exported name is a one-line forwarder.
  Every reference writes the twin's second `_` through
  `pcrec_enc_twin_mark`, a scaffold byte, so a renamed call is the length it
  was. Checked by tests/codegen/run_residual_twins.sh (no PLT call in a
  -fPIC object).
- **THE SCAFFOLD BRACKET** (`pcrec_sb_scaffold_open`/`_close`/`_putc`,
  src/core/sb.c): every byte of the iterator, the split's new heads and the
  twins' forwarders is excluded from every length decision, the RQ-3 SIMD
  bracket's rules with its own count. Measured on a sample of DFA, VM,
  hybrid, utf8, `-futf-check`, var-bearing and compound artifacts: the
  counted size moves only where the DFA notempty root is built (a machine,
  counted like one) and by one byte on a compound shell's `__next_pos`
  reference. A new iterator line goes inside the bracket.
- **`rx_info.next`** (`emit_info_def`) points at `<prefix>_next`; `rx_nextfn`
  is declared on the tag `struct rx_iter` ahead of `struct rx_info`.

## [FINDALL-NEXT] I4 — `<prefix>_next_n` (lane i2build, 2026-10-21; abi 83 -> 84)

`docs/design/findall_iterator/findall_iter_i2.md` rev 2; `docs/spec/match_api.md` §3.8.1-§3.8.2.

- **One body, two controllers** (emit_iter.c `emit_one`, `emit_controllers`):
  I1's `_next` body is the static `always_inline` `<p>__one`; `_next` is
  `return <p>__one(...)` and `_next_n` a loop of it up to `k`. Each is its
  own `PcrecEntry` (NEXT, NEXT_N; iterfix2) with its own linkage; NEXT_N's
  parts include NEXT (a NULL `capture_spans` goes through
  `<p>__one_local` -> `_next`), so `.next` is set wherever `.next_n` is.
- **The shared block** gains `rx_nextnfn` (beside `rx_nextfn`, emit_dfa.c)
  (scaffold). `RX_FOREACH` was dropped before landing (D175).
- **`_next`'s OBJECT is not I1's** (the TU gains a second caller of the shared
  statics); its body TEXT is, checked by `tests/findall/run_one_body.sh`
  (ruling R1, `docs/dev/lanes/i2build_report.md`).
- **Lane iteropt (2026-10-22, folded into abi 84):** a NULL `capture_spans`
  goes to the `noinline` `<p>__one_local`, the one function owning the
  NCAPS-pair stack buffer, so neither controller carries the
  `-fstack-protector-strong` canary; `rx_iter_init` writes every field, so
  `<p>__enter` stores only the header (plus the bind checks) and is
  `static inline`. `docs/dev/lanes/iteropt_report.md` has the instruction
  counts.
- **Lane iteropt2 (2026-10-22, folded into abi 84): the cursor.** `<p>__step`
  and `<p>__one` take the subject, `*lop` and (with the retry) `*flp` instead
  of `rx_iter` fields (`cursor_params`/`cursor_args`); `<p>__one` no longer
  binds. `<p>__one_call` (`_next`'s body, also `<p>__one_local`'s) binds and
  passes the iterator's own `&it->lo`/`&it->flags`; `_next_n` binds once,
  holds `s`/`n`/`lo`/`flags` in locals across its loop and stores them once.
  `run_one_body.sh` was re-pinned to this `<p>__one`.
  `docs/dev/lanes/iteropt2_report.md` has the instruction counts.


## [M4-SUBST] emit_subst.c — the subst artifact (lanes substb2/substext; moved here by lane substland, 2026-10-24)

[M4-SUBST] the subst artifact (`docs/spec/subst_api.md`): the prefix-independent subst types block (`PCREC_SUBST_H`: codes, flags, pieces, the map, the record, the `static inline` check and context setup), the per-template element `<prefix>_render` writing pieces, `<prefix>_subst_info` and its stamps; and the SUPPORT UNIT (`pcrec_emit_support`, `pcrec --emit-support`: `pcrec_subst_group_run`, the by-name helper, `pcrec_subst_flatten`, `pcrec_subst_replace_all`, `pcrec_subst_case_utf8` over the generated case map, abi-suffixed names, the FNV-1a content id over its own text). Module subst-extended: conditionals (padded pieces), and the CASE REGION (`<prefix>_region`/`_match`, a sizing then a writing pass) whose state tables come from the declared rule table `case_rules` (§2¶13). Changing the subst block's or the support unit's text is NOT an rx abi event (neither is ever in an rx artifact) but their `#error` guard ties them to `PCREC_RX_ABI_H`.

## More pointers (moved from CLAUDE.md by lane p1build, 2026-10-29, for its size limit)

`docs/design/assertions_design.md`, `subroutines_design.md`, `engine_m4.md`, `cls_tree_design.md`.

## Deleted files

- `runcmp.c` — DELETED ([MEMFN] M1b; the run compare is the kit's `memfn/src/runcmp.c`).

## memfn_targets.c ([XARCH-DEV] P1, U3; lane u3tgt 2026-11-08)
P1: the CPU target set (kit-parsed opaque tokens, `simd_rows`). U3: its one
member is the art's target (`pcrec_memfn_target`, stated on every art through
`mf_art_target`), the `<PREFIX>_TARGETS` value (`pcrec_memfn_targets_stamp`),
and the placement of the kit's family guard (ahead of every `#include`) and the
target region (open before the first function, close after `rx_info`, before
`main`), all counted as guarded bytes; a compound part writes none of them.
Lane u3crit (review 2026-11-08-r5-xarch): the target is DERIVED ONCE per
attempt onto `Ctx.cpu_target` (`pcrec_memfn_target_derive`, compile.c; its one
failure point) and the readers read it (HOUSE-4); the set compares targets
and families by token, never by address (X-6); the region's close has one
caller, `pcrec_emit_artifact_end` (emit_dfa.c, both engines), and the
attempt's end refuses a region left open (HOUSE-5); the region holds no
`#include` (X-1, X-2): the TARGET HEADERS mark sits ahead of its open and the
finishing pass (memfn_stamps.c `target_headers_render`) writes there the
headers a part's text needs (since lane u3d27: its held lines) and, with the kit's
includes fact, the intrinsic headers; guarded bytes, so no decision reads
them and a default artifact is byte-identical.

Lane u3d27 (D27 region suite F1, ruling R2): every `#include` line of
pcrec's own that would land inside the region (a spliced part's `<string.h>`
and `--emit-main`'s two; a `--trace` VM's `<stdio.h>`, written after the open)
goes through `pcrec_emit_include_line` (memfn_targets.c): behind the held
mark `PCREC_HELD_HEADER_MARK` in its own bracket, so every length decision
reads the line as on the SIMD-off compile and none reads the mark.
`target_headers_render` collects the held lines, hands them to
`pcrec_memfn_target_headers` (which writes each header once, none the
prologue already has, then the kit's facts), and takes each mark out with its
line. That replaced `PcrecPartFacts.string_h`. The part's own guarded count
leaves the marks out (`pcrec_memfn_stamps_render`). A default or no-region
artifact is byte-identical.

## tblpool

`tblpool.c` — the artifact's TABLE POOL (review r4 ucpu3 EMIT-1): `pcrec_tbl_ref` returns the name of a content-identical table already asked for, else pools a new one; `pcrec_tbl_emit` writes the pending ones at file scope; `pcrec_tbl_done` refuses an artifact that pooled a table it never emitted. Today read by the character-stepped DFA's machines; the byte machines' duplicate tables are a separate abi event (report).

## Why ENG_UNANCH is table-driven (moved from CLAUDE.md, 2026-11-10)

Tables because gcc compile time on huge functions of states written as code is superlinear (R1 A-3).

## The one twin rule ([CHECKERS] U3 step 3d-C, lane u3bc, 2026-12-09, abi 115)

[FINDALL-NEXT] F-1's residual-twin shape, applied to every entry: an entry
another EMITTED function calls (MAIN excluded; `entries.c` `entry_twins`, read
off the derived edges of the LIVE set, so a request's closure decides it) is
written as `static <p>__<entry>`; an exported one also gets a one-line
forwarder `<p>_<entry>` (inside a scaffold bracket, after the body); a kept
one is the twin alone. Residual rows (`next_pos`, `valid_upto`, `var_valid`)
are always twinned, as before. ONE accessor names a call or a definition:
`pcrec_entry_call_name` (into a StrBuf), `pcrec_entry_call_text` (arena text,
for use inside an open bracket), `pcrec_entry_def_storage` (`static` as a
scaffold line or word); `pcrec_entry_twinned` is the predicate. Every byte the
rule adds is scaffold, so no length view or selection moves. A compound part
that keeps an entry its own entries call is refused (internal error): the
shell names part entries by their public name. Why: under gcc's default
semantic interposition an intra-artifact call to an exported name in a
`-fPIC -shared` object goes through the PLT (7/8/4/7 edges per form before;
0 after). Checks: `tests/codegen/run_residual_twins.sh` (mech arm `twins`,
S4453), `tests/codegen/card_plt_self.sh` (opt-in census of the built object).

## Moved from CLAUDE.md (debulk, 2026-12-11)

Moved verbatim from CLAUDE.md; the guide keeps a one-line pointer where a rule still binds edits.

- [M6-READ] full names for locally scoped identifiers (style of record `docs/design/m6read_samples/`). FROZEN: everything with linkage and every name in the shared `PCREC_RX_ABI_H` block (`rx_ctx`, `rx_matchfn`, `rx_group_entry`, `struct rx_info`, `PCREC_*`); `emit_rx_abi_types` is EXCLUDED from `scripts/m6read_rename_emitted.py`. Before renaming emitted names, grep BOTH the composed and the direct spelling (revdet `%s_rv%d_mk` vs `%s_mk`). A name can carry a property tests rely on (`RX_PRUNE_*`, grepped by tests/mrl): a rename must preserve it.

- `emit_rx_abi_types`: once per file under the prefix-independent `#ifndef PCREC_RX_ABI_H` guard whose VALUE is the abi (K80: `#error` on a mixed-abi TU); fixed-literal ABI types, never `<prefix>`-scoped; universal macros (give-up codes, `PCREC_UNSET`, `PCREC_ENGINE_*`, D46 bit constants) live there unprefixed with no aliases ([ABI-NS], D60). Its text must name no particular ENCODING or prefix (placeholders only).

- K79: emitters see the render PLACEHOLDER prefix (`\x01q`/`\x01Q`), not the caller's. Never pass prefix-derived text through an escaper; never transform the prefix other than by `pcrec_sb_upper` (derived once in `pcrec_gen_names`; do not re-derive an uppercase at a call site). User-derived text in emitted C (pattern, template, literal run) goes through `pcrec_sb_ctext` ONLY (core/sb.c; comment / quoted-comment / string frames; the string frame uses fixed 3-digit OCTAL, never `\xNN`); `pcrec_emit_c_string_literal` is its quote-wrapping caller. A new inline escape loop is a finding.

- Every stamp line is ONE helper call: `pcrec_sb_stampf`/`_stampwf`/`_stamp_str` with a literal NAME; a new hand-written `pcrec_sb_printf(c, "#define %s_...")` in either emitter is a finding (function-like macro bodies and the streamed `_DFA_PREFILTER_OFFSETS` are the exceptions). Unconditional stamps share one emitter (`pcrec_emit_engine_stamp`). Formatted fragments use the arena (`pcrec_sb_fragf`/`vm_rolef`/`dfa_fragf`), never fixed `char[]` buffers. No silent-degradation path: allocation failure refuses through the arena -> `pcrec_ctx_nomem` (D105).

- The encoding seam ([M5-SEAM], D58): no encoding conditional in the emitter. This directory only looks up the backend's residual text (`emit_residual_decls`, `emit_residual_defs`/`pcrec_emit_residual`, both masked by `Job.enc_mask`) and copies it; adding an encoding test here is a design stop. The VM's unanchored retry advance comes from `PcrecEnc.advance` via `pcrec_enc_advance` (K49). Backreference compares go through the seam entries (`caseless` picks the entry at emit time, never a runtime flag). See `enc/CLAUDE.md`.

- Any change to emitted scaffolding (comments, declarations, layout, a stamp line on every artifact, a struct member) is an abi bump + identity-gate re-pin in the same change (D76/D94): grep the tree for EVERY reader of the current number (`.abi` stamp, tests, spec sentences, the gate's (B) pin); run `make test-codegen`, then the suites that count (registry, codegen, rxtsource). A VALUE (new stamp token on an existing stamp, `declined-nullable`-style) is not scaffolding and needs no bump. Struct members are APPENDED at the end so no offset moves; the abi comment states the effect per artifact KIND (DFA and VM; `emit_info_def` is shared).

- Spec in the SAME change: `docs/spec/match_api.md` §6.3 (stamps: (a) selection facts unconditional on every artifact, (b) capacity/activity macros VM-only) and `docs/spec/tuning.md`.

- **Every whole-line comment site is BRACKETED** `pcrec_sb_cmt_open(buf, PCREC_CMT_NONESSENTIAL)` ... `pcrec_sb_cmt_close(buf)` ([EMIT-VERB], D112): a default artifact carries only essential comments (provenance line, `PCREC_RX_ABI_H` block doc-comments); the rest only under `-fcomments`. `PCREC_CMT_ESSENTIAL` has exactly two users in `emit_dfa.c`; a third needs D112's reasoning. An unbracketed site fails `tests/codegen/run_comments_axis.sh` arm 1; an open with no close silently truncates the buffer (`compile.c` checks balance). The separator blank line stays OUTSIDE the region (the comment-excluded size caps depend on it).

## Moved from CLAUDE.md (D209, 2026-12-11)

The whole former directory guide, verbatim (the guide is now purpose + one line per file; file-specific rules below stay in their entries).

# src/gen — C code generation

Emits self-contained gcc-dialect C from the DFA machines and the VM program; the generated code has zero dependency on pcrec at build or run time. Two DFA engines (D7): ENG_UNANCH (`$`-bearing patterns included, and those with `^` on only some branches unless `-fno-one-pass-caret`) = table-driven forward scan + reverse scan for the start, with a memchr/bitmap start prefilter; ENG_ATTEMPT (what the scan-choice table leaves it: `^` or `\G` on every branch, and its declined rows) = per-start attempt loop with EOL-variant states, the machine as code written by `state_code.c`. `emit_vm.c` is the backtracking-VM emitter (one function per pattern, computed goto, one `goto *` at the fail label plus one per shared callee body).

## Standing rules

### The memfn kit owns the search TEXT of delegated sites
- The text of the DELEG_SITES (PRE+SETREST, OFS, PF, MLINE, N7, STAY/EDGE/VMSPAN/VMSTRIDE, VMRUN, `cover`; list: `memfn_sites.def`) is the kit's (D146, `memfn/CLAUDE.md` "The boundary with pcrec"; D147 layers; `memfn/src/{precheck,ofsskip,pffind,mismatch,generic}.c`). Edit it in `memfn/`, not here: a change to what a delegated site EMITS is a kit change (own `--memfn=no-NAME` row, `tests/memfn/pins/arms.tsv` re-pin, same commit; abi only if interface, D207). A DECISION (admission, lead, runs, set, handoff, the description builders such as `req_site_define`, `find_site`) stays here. Read `memfn/CLAUDE.md` + D146/D147 before touching search/scan emission.
- Describe a site via `pcrec_emit_find` / `pcrec_memfn_emit` and let the kit write it; do not spell a find/skip loop locally. Generalize the shared description (`PcrecFind`, `PcrecAdvance`) rather than adding a parallel mechanism. Site description and the pcrec-side builders for one site come from ONE constructor each (`pf_site_of`, `mline_find_of`, ...).
- `memfn_sites.h` is the one pcrec header that includes the kit's (`memfn/include/memfn.h`). Checks: C10 `tests/memfn/run_deleg_sites.sh`, C5 `tests/memfn/run_arm_pins.sh`, C17 `tests/memfn/site_census.py`.
- pcrec -> kit carries FACTS only (D157); the kit's method is not presumed in fields or comments.
- Comments in the architecture-neutral emitter must stay ISA-neutral. A per-ISA SIMD form is reserved and ISA-NEUTRAL by ruling (R2): a form of the LOOP, never described as an x86 slot - the scalar loop is the portable baseline and stays the fallback forever. `tests/memfn/arch_blind_check.py` (C4, allowlist `tests/memfn/c4_allowlist.tsv`) counts architecture vocabulary in CLAUDE.md files: add none here.

### The `abi` number and emitted scaffolding
- `rx_info.abi` versions the emitted scaffolding as a whole (D76). Current value: `PCREC_ARTIFACT_ABI` (`emit_dfa.c`). The ONE canonical change log is `docs/dev/history/abi_changelog.md` (also spec `match_api.md` §6); `tests/codegen/run_codegen_tests.sh`'s transition string is a check message maintained FROM it, not a second home. Do not read an abi number in this file's history titles as the current one.
- Any change to emitted scaffolding is an abi bump + identity-gate re-pin in the same change (D76/D94): grep the tree for EVERY reader of the current number; run `make test-codegen`, then registry, codegen, rxtsource. Full text: NOTES.md.
- Spec in the SAME change: `docs/spec/match_api.md` §6.3 and `docs/spec/tuning.md`.

### Emitted text and comments
- **Every whole-line comment site is BRACKETED** `pcrec_sb_cmt_open`/`_close` ([EMIT-VERB], D112); an unbracketed site fails `tests/codegen/run_comments_axis.sh` arm 1. Detail: NOTES.md.
- Emitted text is ASCII-only, comments included (enforced by routing every echo through `pcrec_sb_ctext`; `tests/codegen/run_ctext_ascii.sh` checks it). Emitted code must stay warning-clean under `-Wall -Wextra -Werror` (the harness enforces).
- [M6-READ] full names for locally scoped identifiers; FROZEN: linkage names and the shared `PCREC_RX_ABI_H` block. Detail: NOTES.md "Moved from CLAUDE.md".
- `emit_rx_abi_types`: once per file under the `PCREC_RX_ABI_H` guard, fixed-literal ABI types, unprefixed universals ([ABI-NS]); names no encoding or prefix. Detail: NOTES.md.
- K79: emitters see the render PLACEHOLDER prefix; user-derived text in emitted C goes through `pcrec_sb_ctext` ONLY; a new inline escape loop is a finding. Detail: NOTES.md.
- Every stamp line is ONE helper call (`pcrec_sb_stampf`/`_stampwf`/`_stamp_str`); a new hand-written `#define %s_...` printf is a finding. Detail: NOTES.md.
- Emitted text: discovered-by-emitting facts, masked flags, noclone: moved verbatim to NOTES.md, the section of that title.
- The encoding seam ([M5-SEAM], D58): no encoding conditional in the emitter; adding one is a design stop. Detail: NOTES.md; `enc/CLAUDE.md`.
- Entry names come from `engine_entry_name()`/`derived_name()` only; file-scope names are per-prefix, locals are function-local (multi-engine naming surface, OS-0b), checked by the multi-engine block in `tests/codegen/run_codegen_tests.sh`.

### DFA emitter organization ([ENG-FORM], D82; note `docs/design/emitter_form.md`)
- Layer 1/Layer 2 form and token rules, ONE-derivation-N-readers, cost/soundness hazards, wave knobs/gates, stamp-scope rule, `--emit-ir`, `emit_state_legend`, entry linkage: moved verbatim to NOTES.md, section "DFA emitter organization: ...".

## Files

- `emit_dfa.c` — both DFA engine emitters (`emit_unanchored`, `emit_attempt`), the six+ axis lists and `cand_rows[]`, naming helpers, shared prologue/ABI types/`rx_info`/`main`/info emission, stamps, `pcrec_emit_find`, start-set/landing/cover rows, the pre-check admission (`req_*`), scan edge, `emit_state_legend`, residual decls/defs, `PCREC_ARTIFACT_ABI`. AXIS D `primed` (U2e-2 (a)): `prime_pool_emit`, `dfa_prime_of`; dead entries: K176.
- `tblpool.c` — the content-keyed TABLE POOL (`pcrec_tbl_ref`/`_emit`/`_done`); NOTES.md "tblpool".
- `emit_code.c` — module `code-c`'s tail (match_api §11.9): `#undef` block, `code-header` includes, per-segment macro set + `#line` + function.
- `emit_vm.c` — the backtracking VM emitter (rungs, MRL pruning, lookaround, atomic, backreferences, calls/splice, island, entry ladder, hybrid prefilter/re-seed, `--emit-ir` listing, VM stamps). Body text only via `vm_stmt`.
- `vm_stmt.c` / `.h` — [VMREC] the VM body as typed records: ONE renderer per kind (`vm_kind_rows[]`), tiling, respell, the matcher frame. The only `vmsb` writer (ST check).
- `emit_comb.c` — combinator emitters: every exported entry via `pcrec_emit_entry` (`forward`, `finish-at`, `locate-then-finish`, `first-nonzero`).
- `emit_compound.c` — compound artifact shell: parts' texts and the controller (`first-nonzero`).
- `callsite_rows.c` / `.h` — the ONE call-site return table (`part`, `matchfn` conventions): compound part calls and callout sites (`vm_callout`).
- `entries.c` — entry table, linkage closure, the ONE TWIN RULE (`pcrec_entry_call_name`, NOTES.md); checks `tests/compound/`.
- `part_layout.c` — [ENTRY-TABLE] part-layout tables (art/part/wrap/head rows), marks, render, listings; checks `tests/partlayout/`.
- `attr_text.c` — [ATTR-TABLE] the one value-to-guarded-text table for function-linkage attributes.
- `memfn_sites.c` / `memfn_sites.h` / `memfn_sites.def` — pcrec's side of the kit's sites: DELEG_SITES, the `mf_art`, sink, constructors, define/use wrappers, `PcrecFind`, analysis/measures builders, deny map.
- `memfn_targets.c` — [XARCH-DEV] P1/U3: CPU target set, art target, guard/region (NOTES.md).
- `memfn_stamps.c` — the kit's every-artifact stamps (`_MEMFN_FORMS`, `_MEMFN_LIBC`, `_SIMD_GUARDED_BYTES`) and pcrec's knowledge stamps (`_FINDINGS`, `_MEASURES`) rendered over marks after emission; check `tests/memfn/run_libc_census.sh`.
- `clskit.c` / `clskit.h` — [CLS-TREE] class-matcher kit: leaf forms, sectioning DP (each section priced by one step from the last, K212, S5026/S5027), `ROWS`/`TAB_ROWS` first-match tables, byte test spellings (VM and scan edge callers); reference `studies/cls_tree_study/`, tests `tests/clskit/`.
- `emit_subst.c` — [M4-SUBST] the subst artifact (`docs/spec/subst_api.md`): the subst types block, the element `<prefix>_render`, the record and stamps, the support unit (`--emit-support`), module subst-extended; sections in NOTES.md.
- `lmwalk.c` — [LANDWALK] the `landmark-walk` row's admission (`lmwalk_conj[]`, memo, build gate); emits nothing.
- `known.c` / `known.h` — [KIT-VERIFY] `cover` decision (`cover_conj[]`, `MkEnd`) and its REPORT site; routed by default since D172 S3 (C13 asks the kit; `--memfn=no-window-search` declines it); checks `tests/kitproof/`.
- `stamp_kinds.c` — [COMPOUND] the STAMP CATALOGUE (match_api.md §6.3): every stamp classified by what it is a fact about, deciding its value on a compound.

## Pointers

`APPROACH.md`; `docs/design/emitter_form.md` (D82); `docs/design/start_table.md`, `docs/design/startset.md` (D148); `docs/design/compound.md`, `compound_entries.md`; `docs/design/memfn/integration.md`; `docs/spec/match_api.md` §6 (stamps, abi), `docs/spec/tuning.md`, `docs/spec/ir_listing.md`; `docs/dev/history/abi_changelog.md`; `docs/dev/coding_guide.md`; `docs/dev/decisions.md` (D7, D11, D37, D44, D46, D58, D63, D75, D76, D82, D94, D105, D106, D112, D135, D146-D148); `src/core/CLAUDE.md`, `src/enc/CLAUDE.md`, `memfn/CLAUDE.md`.

History (long narrative, dated notes, measurements, per-lane records; not auto-injected): docs/dev/history/claude_md/src__gen.md

See also NOTES.md in this directory (history, lessons, rationale, moved detail).
- **emit_iter.c** — [FINDALL-NEXT] I1+I4: `<prefix>_next`, `_next_n`, residual twins, scaffold bracket; sections in NOTES.md.
