# VERIFY: graph_form (r120)

## Items


### V1 (AGGREGATION-1 + FIRSTUNIT-1 + FIRSTUNIT-2): HOLDS
- `grep -n 'pcrec_parse(\|bref_resolve(\|pcrec_callout_sites(\|altcls\|pcrec_discharge_atomic(\|pcrec_callgraph_build(\|pcrec_select_engine(\|pcrec_postresolve(' tree/src/core/compile.c` -> 2867 parse, 2914 callout_sites, 2916 altcls, 2932 discharge_atomic, 2951 callgraph_build, 2988 select_engine, 3006 postresolve. `grep -rn 'pcrec_bref_resolve(' tree/src` -> sole caller parse.c:2365 (inside pcrec_parse). Order as claimed; postresolve is AFTER selection.
- compile.c:2925-2928 comment read verbatim: "the CALL GRAPH must run after every pass that REBUILDS a node (this is the last one), and ENGINE SELECTION must run after the CALL GRAPH".
- Flags exist: axes.def:106 `-fno-atomic-discharge`, :110 `-fno-poss-ctx-follow`.
- Probes (`timeout 30 tree/build/pcrec -p rx --features all [FLAG] -o verify/v1*.c --pattern '(?>a+)(?=b)'`, Pattern: header checked): default `RX_ENGINE "dfa"`; `-fno-poss-ctx-follow` -> `"vm"`, WHY `"(\?>...) at pattern offset 0"`; `-fno-atomic-discharge` -> same vm line. Also `(?<=f)bar` -> `"dfa"` (AGGREGATION-1's C-30 premise).
- possessify.c:565-566 `case A_LOOK: return fst_row(a);` (conservative); :658 `case A_CTX:` switches on `pcrec_ctx_class(a)` (exact arms). Differ as claimed.
- select_engine.c:246 `if (a->k == A_CALL && a->u.call.link == CALL_SPLICE) return;` is the first line of `earliest_dfa_excluding`'s loop (:210); comment :228-236 "A CALL CANNOT BE DELETED THE SAME WAY ... closed by the LINKAGE instead". forces_registry (:339) calls it. Unstamped = ANY_ENGINE (:169-172). FIRSTUNIT-2's per-arm list not re-read arm by arm (only the DIFFER arm, confirmed above); anf_head arm stays SUSPECTED as the critic says.

### V2 (AGGREGATION-2 + REGISTER-3): HOLDS
- `sed -n 2683,2700p tree/src/core/internal.h`: doc comment from :2687, definition at :2694; body has exactly two hand branches: `if (a->k == A_CALLOUT && a->u.callout.consume) r.text = KTEXT_ANY;` and `if (a->k == A_LOOK && a->u.look.neg) r.never = KNEVER_NO;`.
- `grep -rn 'pcrec_ast_row(' tree/src --include=*.c --include=*.h | grep -v ':\s*/\?\*'` -> 16 lines = 1 definition + 15 callers in 8 files (derive 4, mrl 1, atomic 1, nfa 2, possessify 3, desc 1, startset 1, req 2). Matches the critic's count (a name-grep floor).
- nfa.c:634 `const KindRow row = pcrec_ast_row(a);` (frag_row) then :637 and :641 `b->nfa->erased |= row.erase;`; nfa.c:842 `b->nfa->erased |= pcrec_ast_row(a).erase;` (nfa_erase_by_row). Per-node OR of the erase bit already exists, as claimed.

### V3 (AGGREGATION-3): HOLDS
- `sed -n 3738,3747p tree/src/core/internal.h`: "D164 B3 the machines NOT live: the lowered set ... (one lowering per artifact, D164 add. 4)" over `Nfa xnfa, xrnfa; Dfa xdfa, xrdfa, xadfa, xprio;` (6 fields).
- `sed -n 565,596p tree/src/core/compile.c`: `revend_choose_form` swaps nfa/rnfa/dfa/rdfa and (if `anchored_ok`) adfa with the x-fields on `RF_TAGGED` (:587-592). x-field readers: `grep -rn 'xnfa\|xdfa\|xadfa\|xprio\|xrdfa\|xrnfa' tree/src --include=*.c` -> 36 lines, all compile.c.
- `grep -n 'drop-end-mark' compile.c` -> :1380 `{ .name = "drop-end-mark", ...}` inside `static const FitRung fit_rungs[] = {` (:1329).
- freeze decisions.md ~:9693-9697: "D164 addendum 4 — one lowering per artifact ..." with "an artifact whose rev-end walk uses the mark lowers `$` in its forward (and anchored) machines too, so every machine answering "where does the match end" reads one lowering". Quoted sentence present.
- Note grep `grep -n 'xnfa\|swap\|drop-end-mark\|add\. 4\|addendum 4' R/subject/graph_form_arch.md` -> 2 hits (note:61 lists the names; note:94 the composer's scope swap), as claimed.

### V4 (AGGREGATION-4): HOLDS
- `sed -n 741,800p tree/src/parse/parse.c`: `FoldRow.pred` is `bool (*pred)(const Ctx *cx, ClsContrib k)`; row predicates read `cx->mods->caseless` (fr_caseful), `k == CLS_PROPERTY`, `k == CLS_UCP_SET_INERT`, `k == CLS_NAMED_BYTES`, `cx->mods->ucp` + encoding max_cp (fr_latin1), always. Six rows (none/property/inert/ascii-named/latin1/encoding).
- `grep -n` -> parse.c:679 `static void cls_casefold`, :768 `static const FoldRow fold_rows[]`, :779 `static const PcrecFold *cls_fold_select`, :788 `static void cls_fold`. No caller of `cls_fold_select`/`fold_rows` outside parse.c (`grep -rn ... tree/src | grep -v parse.c` -> only an unrelated `meas_fold_rows` in ks_measures.c).
- `ClsContrib` at internal.h:5512-5518 (5 kinds). mod_lookaround.c:529 `ParseMods saved_mods = *cx->mods;` (restored :537) confirms `cx->mods` is live parse state.
- fold.c:1-10 confirms the caseless-backreference residual as an existing second consumer of the fold ("the fold has to exist a second time"); tests/backrefs/fold_agreement_check.c exists.

### V5 (AGGREGATION-5 + AGGREGATION-6): HOLDS (one path slip: ctxnode.c is src/parse/ctxnode.c, not src/ir)
- `grep -n 'pcrec_island_needed\|forces_island\|"island"' tree/src/ir/nfa.c tree/src/opt/select_engine.c` -> nfa.c:1242 `pcrec_island_needed` (visitor :1233-1238 keeps an A_CTX with `iv[i].hi > v->e->onebyte_max`); select_engine.c:424 `forces_island`, comment :410-414 "has ONE route, the character-stepped DFA (the island)"; :468 `{ "island", forces_island, true },`.
- `sed -n 26,37p tree/src/parse/ctxnode.c`: "THE BYTE-EXPRESSIBILITY CONJUNCT IS U2's ... sends a non-byte-expressible context set to the island (U3) or the VM decode (U4). Neither exists in U2 ... U3/U4 drop the conjunct." `t3_ctx_applies` :102 calls `pcrec_enc_set_bytes` :107; row at :122. (Whether U3 "exists at T" in the sense of the header is inferred from forces_island being built; not probed.)
- Note family list `sed -n 220-227p R/subject/graph_form_arch.md`: 7 members, no island; `grep -o '.{60}island.{60}'` -> island appears only at note:90, 102, 163, 169, 285 (builder variant / record field / minimization / alphabet), as claimed.
- dfa.c: `grep -n '^static ... (refine_by|ctx_atoms|island_atoms)('` -> :122 refine_by, :381 ctx_atoms, :504 island_atoms; `grep -n 'refine_by('` -> three call sites :352 (`nfa->st[i].cls`), :355 (`d->ctx[k].bits`), :362 (`hi`). Matches.

### V6 (AGGREGATION-7 + SITEMAP-1): HOLDS (AGGREGATION-7's population count is low; substance unchanged)
- `grep -rn 'CALL_SPLICE' tree/src --include=*.c --include=*.h | grep -v ':\s*/\?\*'` -> 14 lines in 8 files (select_engine:246; nfa.c:905 `nfa_splice` "/* CALL_SPLICE with a body */", :1167; callgraph.c:468, :613, :629; atomic.c:968; axes_dump.c:904; stamp_kinds.c:123; internal.h:1456 enum; emit_vm.c:3022, :3461, :9601, :11792). The critic's "11 lines in 6 files" omits emit_vm.c and the enum: a floor, as COMMON allows; the linkage (callgraph decides, nfa_splice inlines) is as claimed.
- select_engine.c:228-236 comment read (see V1): "A CALL CANNOT BE DELETED THE SAME WAY. Deleting it means copying the callee's subtree ... duplicates the callee's `A_CAP` nodes ... So the gap is closed by the LINKAGE instead".
- mod_vars.c:1-2 "module `vars` ([VAR]): `${name}` in a PATTERN, whose bytes the CALLER supplies per call."; :50 "The `${...}` row: `RK_BARE`, selector `$`, tail `{`"; kindrow.def:94 `KIND_ROW(A_VAR, ANY, OPAQUE, NONE, 0, NO)`; select_engine.c:264-265 "the `${...}` registry row is VM_ONLY".
- `grep -n 'A_VAR\|mod_vars\|\${' R/subject/graph_form_arch.md` -> only note:212 and note:312 (both the `${/x(?!ab)../}` predicate spelling); A_VAR / mod_vars never named. Holds.

### V7 (AGGREGATION-8 + RULING-5): HOLDS
- `grep -v '^\s*/\?\*' tree/src/core/ctxfn.def | grep CTXFN_ROW` -> 10 rows (BOUNDARY 0x0AA `0,1,0, 1,0,1, 0,1,0`; NONBOUNDARY; PREV; NOT_PREV; NEXT; NOT_NEXT; MLINE_BOL; MLINE_EOL; SUBJECT_START; SUBJECT_END), each 9 cells (3x3 prev/next absent/in/out). internal.h:1055-1056 `\b A_CTX(W, prev XOR next)`, `\B A_CTX(W, prev XNOR next)`.
- internal.h:1071-1073: "Since part 2 the function reads an ABSENT side too (9 cells, src/core/ctxfn.def), and since P2e (D168 addendum 3) `^`/`\A` and `\z` are rows of it with an empty set: SUBJECT_START and SUBJECT_END".
- freeze decisions.md:9851 add. 1 header ("the text-substitution route is RETIRED"); :9853 "Every entry reaches the compiler as a NODE built by the parser: ... `\b`/`\B` and single-character lookarounds as A_CTX since U2"; :9866 add. 3 "`\A`/`\z` become `A_CTX` rows of the 9-cell table, and the table gains a CLASS column ... DERIVED from each row's grid". Quotes exact.
- freeze plan.md [ENG-LOOK] (:965ff): "it becomes an INSTANCE, then gets DELETED once DD-11 rebinds \b/(?m)^/(?m)$/\Z to their lookaround definitions and the identity gate proves the product's artifact byte- identical" and "NO one-character fold ships anywhere — Frank's ruling: it is the duplicate path." [CLASS-SETOPS] (:1804ff): "sets of CHARACTERS, closed, evaluated in the parser into one class node". All present verbatim.
- (Prose judgments about what the note should say were not verified, per brief.)

### V8 (AGGREGATION-11): HOLDS
- `sed -n 5406,5418p tree/src/core/internal.h`: `typedef struct { const char *name; uint64_t deny; const char *applies_desc; bool (*applies)(Ctx *cx, const Ast *body, PcrecCpSet *set); bool ctx; } PcrecLookRow;` (comment: "and whether the row builds the context node"). The action column is the single `bool ctx`.
- `sed -n 129,142p tree/src/parse/ctxnode.c` (`pcrec_look_t3`): `if (!r->ctx) return NULL; return pcrec_ast_ctx(...)`; comment "or NULL when the row that fired is `lookaround` (the caller builds its A_LOOK)".
- `sed -n 560,590p tree/src/parse/mod_lookaround.c`: caller at :566 `Ast *cn = pcrec_look_t3(...)`; on NULL it falls through to `Ast *a = pcrec_ast_node(cx, A_LOOK);` (:590) and builds the A_LOOK itself. As claimed.

### V9 (SITEMAP-3 + RULING-2): HOLDS
- `grep -rn 'pcrec_build_nfa_marked' tree/src --include=*.c --include=*.h | grep -v ':\s*/\?\*'` -> definition nfa.c:1270, decl internal.h:8055, and the only callers compile.c:489/:493, both in `revend_build_marked` with `EolLower lo = { em->tail, em->ntails, em->body }` (:484). internal.h:8043-8045: "THE END MARK's LOWERING ... the tail `$`/`\Z` nodes (`tails[0..ntails)`, the `end_mark` fact's)". No X(?=Y) lowering at T.
- Probes (`timeout 30 tree/build/pcrec -p rx --features all -o verify/v9_N.c --pattern P`, Pattern: headers checked): `bar(?=baz)` -> vm, WHY "(\?=...) at pattern offset 3"; `item(?= done)` -> vm, WHY "(\?=...) at pattern offset 4"; `foo(?=(bar))` -> vm, WHY "capture group at pattern offset 6".
- freeze decisions.md: add. 1 header :9677; :9679 "It is applied first where it pays: rev-end (B3), the VM, and the forward DFA for trailing lookaheads" and "Captures inside a trailing lookahead are allowed and lower naturally (`foo(?=(bar))` -> `foo END_MARK (bar)`)"; add. 3 (:9689) :9693 "the forward DFA for bounded trailing lookaheads (VM -> DFA)". Quotes present.

### V10 (SITEMAP-2): HOLDS (existence and positions; the class judgment is prose, not verified)
- `ls tree/src/core/compound.c tree/src/opt/derive.c tree/src/gen/emit_compound.c` -> all three exist at T.
- compound.c:1-6: "[COMPOUND] THE COMPOUND TOOL'S PARTS ... A PART is the unchanged pipeline run on a derived input and rendered as `<prefix>__<role>` inside a compound's one artifact". derive.c:1-4: "DERIVATIONS: tree rewrites that make a compound's PART ... runs at the composer hook's position (`compile_driver`'s tree-hook list: after `pcrec_parse`, before `pcrec_altcls`)".
- `pcrec_compile_part`: compound.c:100 definition, internal.h:9099 declaration.
- Note: `grep -c compound` -> 2 (note:156, :197, the parked lookahead-as-check only); `grep -c tree-hook` -> 0; derive.c appears only as an A_LOOK-arm / copy-site count (note:81, :97, :129). As claimed.

### V11 (SITEMAP-6 + REGISTER-10 emptiness + AGGREGATION-9 U-a): HOLDS
- tree/src/facts/kset.c:621-633 `pcrec_never_matches`: `if (j->fit.chosen != ENGM_DFA && !j->fit.prefilter) return PF_NEVER_NO;` then `pcrec_dfa_accepts_nowhere(&j->dfa)` or `pcrec_dfa_pair_matches_nothing(&j->dfa, &j->rdfa)` (reads the Job's machines, gated on fit.chosen/prefilter).
- compile.c:3319 "[NEVER-MATCH] A VM HYBRID WHOSE MACHINES ADMIT NO MATCH IS THE DFA ENGINE'S EMPTY ARTIFACT" present. kindrow.def:8 header has the NEVER column; :92 `KIND_ROW(A_LOOK, ZERO, GATE, NONE, NFA_ERASED_LOOK, BODY)`.
- dfa.c:2085-2091 `pcrec_dfa_accepts_nowhere`: `for (s = 0; s < d->n; s++) for (u ...) if (d->st[s].up[u].accept) return false;` -> scans EVERY state, no reachability test; an unreachable accepting state answers non-empty (holds as code reading; whether today's builders ever leave unreachable states was not checked).
- Probes. NOTE: the critics' form `--emit-facts -o X.c` is refused at T ("pcrec: --emit-facts takes no -o (it prints the listing, not C)", rc 1); re-run as `timeout 30 tree/build/pcrec -p rx --features all --emit-facts --pattern P` plus a separate `-o verify/v11_N.c` compile for the engine:
  - `a(?<=b)`: `never_matches ... derived no empty-machine`; RX_ENGINE "dfa".
  - `ab(?<=cb)`: `never_matches ... derived yes no`; RX_ENGINE "vm", WHY "(\?<=...) at pattern offset 2".
  - `(?=ab)ac`: `never_matches ... derived yes no`; RX_ENGINE "vm", WHY "(\?=...) at pattern offset 0".
  Matches AGGREGATION-9 U-a's values.

### V12 (FIRSTUNIT-4): HOLDS
- `grep -n '^SAB_' tree/tests/mech/sabotages/S3595_*.sh`: `SAB_FILE="src/core/arena.c"`, `SAB_REACH_POP="src/opt/minimize.c|pcrec_scope_open\\(|1"` (minimize.c named only via REACH_POP). S3599_*.sh: `SAB_FILE="src/opt/minimize.c"`, BEFORE `pcrec_scope_close(&sc);`. `grep -ln 'SAB_FILE2\?="\?src/opt/minimize.c' tree/tests/mech/sabotages/*.sh` -> only S3599: exactly one minimize.c anchor.
- `sed -n 29,40p tree/scripts/m6read_check_sab_anchors.py` (`read_row`): sources the row and prints FILE, BEFORE, COUNT, FILE2, BEFORE2, COUNT2, AFTER, AFTER2, SUITES only; no SAB_REACH_* field is read.
- dfa.c anchors (`awk` over kit/anchor_map.tsv): 12 rows — pcrec_build_dfa x2 (:1983, :1871), sides_of, cr_ctx_reads (:174), make_state x3, clo_open, isl_set_index, ctx_vec_of_byte (:374), clo_walk, ctx_collect (:307). Function boundaries (`grep -n '^[a-z].*(' dfa.c`): refine_by :122-172, eqclasses :345-369; no anchor falls in either range (ctx_vec_of_byte starts :370; cr_ctx_reads :173). Holds.
- tests/codegen/run_codegen_tests.sh:145 `# ---- DFA minimization (src/opt/minimize.c) ----`. Holds.

### V13 (FIRSTUNIT-5 + FIRSTUNIT-6): HOLDS
- tree/tests/codegen/run_lookaround_identity.sh:22-23 "the reference is built by `git archive` from a PINNED PRE-REFACTOR COMMIT and shares no sources with the subject"; :227 section header the same. `ls tree/tests/codegen/run_*_identity.sh | wc -l` -> 11.
- tree/scripts/emit_sweep.py exists; :20-21 "A REFERENCE pcrec (built from `git archive REF`, a revision that never moves under you) against a WORKING pcrec".
- tree/src/opt/minimize.c: :185 "renumber classes by first occurrence"; :192 `if (seq[part[i]] < 0) seq[part[i]] = next++;`; :47 `sig[k++] = (t < 0) ? -1 : part[t];` (-1 as its own signature value); :212 rebuild keeps -1. END column: :79-82 `has_end` scan and `int siglen = d->ncls + 2 + (has_end ? 1 : 0);` (omitted when no state has an endvar); cost comment :59 "28% over tests/resource/'s CPU budget". eolvar/endvar -1 meanings at :8, :49, :61.

### V14 (SITEMAP-4): HOLDS
- `grep -rn 'case A_LOOK' tree/src | wc -l` -> 76; files -> 28 (C-6 matches). Per-file counts (`grep -rc`): S19's files sum 13 (req 1, widths 2, startset 1, startanch 1, endwin 2, desc 1, mrl 4, lmwalk 1); S20's sum 37 (possessify 7, atomic 10, altnf 2, altcls 1, derive 3, callout 6, revdet 5, lower_enc 3); plus emit_vm 10, nfa 1, select_engine 1, ctxnode 1 = 63. Remaining 13: internal.h 3 (:1256, :1974 inside comments; :6024 the `pcrec_ast_visit` arm), callgraph.c 1, definitions.c 2, mod_backrefs.c 1, mod_lookaround.c 1, mod_vars.c 1, parse.c 1, rxt_compose.c 3. Matches the critic. (Some of these files are named elsewhere in the note, e.g. callgraph.c note:70, mod_lookaround.c note:70/83/113, rxt_compose.c note:94, but not for their A_LOOK arm in S19/S20; definitions.c, mod_backrefs.c, mod_vars.c are not named at all.)
- `pcrec_ast_visit` defined internal.h:6005 (static inline); `grep -rn 'pcrec_ast_visit(' tree/src | grep -v comments` -> 31 lines, 29 outside internal.h (the critic's ~29 holds). Note `grep -c 'ast_visit'` -> 0.

### V15 (REGISTER-4 + REGISTER-6): HOLDS (REGISTER-4); REGISTER-6's arithmetic HOLDS, free-bit count settled at 6
- tree/docs/dev/guide/architecture.md:601 "KINDS OF ROW. ... A NOTED DEVIATION row (rows 29-32 and 49-51 today; ...)". Row 6c (:618) col 2 begins "NOTED DEVIATION: the emitters write facts back that the driver reads to re-plan ..."; status cell "noted deviation, open"; the row text contains `fit_rungs[]` (`sed -n 618p | grep -o 'fit_rungs\[\]'` -> 1 hit). awk over register rows whose text or status says NOTED/noted -> 6c, 29, 30, 31, 32, 49, 50, 51 (8 rows; 6c the only one outside the :601 number list). Holds.
- Row 8 (:621): "[IFACE-PUSH] (hard trigger: at most 4 free flag bits; 6 today)".
- Free bits in tree/lib/pcrec.h: `grep -oE 'PCREC_BIT\(([0-9]+)\)' | sort -u` -> defined bits 0-54, 56, 57 (31 enum entries `= PCREC_BIT` plus #defines; bit 31 appears twice only because a comment at :845 names it). Bit 55 is undefined but reserved by comment (:1204 "Bit 55 is the kit's (`-fno-kit-size-drop`, R17-b)"); no definition of it anywhere in tree/src, lib, memfn. So FREE = 58-63 = 6 (7 if the kit's reservation of 55 were dropped). Register's "6 today" is correct. Two new deny bits (S23) would leave 4 = the hard trigger, as REGISTER-6 says (whether S23's denies need public bits is a D195 judgment, not verified).

### V16 (AGGREGATION-10): HOLDS
- `grep -rn '\.written\b' tree/src --include=*.c --include=*.h | grep -v ':\s*/\?\*'` -> 3 lines: writer mod_lookaround.c:580 `cn->u.ctx.written = w;` (inside the T3 branch, :572-579 builds the as-written A_LOOK "for `pcrec_callout_sites`' `once` rule"); readers callout.c:128 `const Ast *wr = a->u.ctx.written;` (comment :126-127 "keeps the construct as written: the rule reads the pattern, not the rewrite") and altnf.c:471 `a->u.ctx.written || b->u.ctx.written ||` (merge guard).
- `grep -n 'written' R/subject/graph_form_arch.md` -> 13 hits, none names `u.ctx.written`, callout.c's rule or altnf.c's guard (hits are "every co[mmand]...", "as-written set", "evaluated where written", etc.). Not named. `pcrec_callout_sites` runs at compile.c:2914 (V1).

### V17 (RULING-15): HOLDS
- tree/src/CLAUDE.md:5-8 "## The layer order ... lib → core(base) → enc → parse → ir → facts → opt → gen → driver → dump → cli", and :11 "A file may depend on anything to its LEFT". parse is left of (below) ir. (Whether the predicate front end must call into ir is a design judgment, not verified.)

## Summary
17 items: 17 HOLD on their code/probe claims. Corrections recorded: AGGREGATION-7's CALL_SPLICE count is 14 lines in 8 files, not 11 in 6 (a floor; substance unchanged); ctxnode.c lives in src/parse/, not src/ir/ (AGGREGATION-5's path); the `--emit-facts -o X.c` form the critics quote is refused at T (--emit-facts takes no -o), the facts were re-probed without -o and match; free flag bits at T = 6 (58-63), bit 55 reserved for the kit by comment only.

VERIFY COMPLETE
