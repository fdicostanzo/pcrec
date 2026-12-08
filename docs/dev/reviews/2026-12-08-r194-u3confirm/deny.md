# CRITIC deny (opus): u3confirm (r194)

## Findings

### DENY-1 [EDIT] S<next> (the deny's own sabotage row) has no assertion in its named witness suite that a dead deny can redden
CONFIRMED (read). R/subject 1337. Severity: maintenance/check (a binding that cannot fail). Effort: small. Blast radius: step 2 (and 4a's re-aim).
The text says the witness suite is "run_core_tests.sh's lever leg" and that "this row is the deny's only binding". At e6fe3332e that leg
(tests/core/run_core_tests.sh:448-475 lever-row table, :483-511 attempt-look, :585-592 lever-off) has NO lever+deny compile (the deny does
not exist yet), and step 2's re-aim rule rewrites only TWO-ARM "lever vs default" checks into "lever vs lever + deny", which agree with a dead
deny (the text says so itself). The one-arm lever-row table compiles under the lever alone. So with S<next> planted (deny test skipped for row
2) every leg of the suite stays green; the matrix's SAB_REACH probe runs on the CLEAN tree (run_sabotage_matrix.sh:44, :967) and kills
nothing. The row would be reported SURVIVED (or the builder invents the assertion).
TEXT FIX: step 2 adds, to run_core_tests.sh's lever leg, one row stated from the design: `(?<=ab)c` under `--harness=product <deny>` ->
`RX_ENGINE "vm"` with today's fallback WHY `(\?<=...) at pattern offset 0` (the existing lever-off check, :585-592, re-stated under lever +
deny), and names it as S<next>'s kill; at 4a the same row without the lever.

### DENY-2 [EDIT] The yield's plant (row 2's `yields_to` ignored) has no witness suite at step 2
CONFIRMED (grep). R/subject 1343 (binding list), 1306 (plants). Severity: check. Effort: small. Blast radius: step 2.
The plant's stated witness is "`(?<=ab)c -fprefilter` under the lever refuses" (R11-1: rev11_arms.tsv `pf` arm: D rc 0 vm, L rc 1
"-fprefilter requires the VM engine..."). No `make test` suite compiles lever + `-fprefilter` today: of the 68 `harness=product` reader files,
only run_axes.sh, cloud_axes_shards.tsv and run_registry_tests.sh also contain `-fprefilter`, and none composes the two (run_axes.sh:1861-1895
runs `--harness=product` as its own job; it is `make test-axes`, not `make test`). The step-3 pins carry the `-fprefilter` arm but land one
step LATER, and emit_sweep is a landing gate, not a SAB_SUITES suite. So at step 2 the plant has nothing to redden.
TEXT FIX: step 2 adds the yield's witness row to the same lever leg: `(?<=ab)c` under `--harness=product -fprefilter` -> rc 0 and the artifact
`cmp`-equal to `build/pcrec -fprefilter`'s (today's VM artifact); the yield's plant names that row as its kill and its suite.

### DENY-3 [EDIT, conditional on `deny-tier` = INTERNAL] The INTERNAL branch's cross-attempt deny is mis-stated against the map it cites
CONFIRMED (read docs/design/flag_demote_map.md at e6fe3332e). R/subject 1301 (cross-attempt DENY), 1326 (step 1, deny home), 1333-1335
(step 2, S3953/arm retirement). Severity: answer under INTERNAL if built literally; doc otherwise. Effort: small. Blast radius: steps 2-3
under INTERNAL only.
(a) 1301 says under INTERNAL "`sets.flags_or` must be able to carry" the tagged key, and the retry reads it through
`pcrec_opt_has(cx->opt, r->deny)` (ctxnode.c:260). The map's mechanism is different and already defined: internal keys live in a
SEPARATE word `xdeny`; `FitSets` gains `xflags_or`, applied as `xdeny |= w->xflags_or` beside `defo.flags |= w->flags_or` (map §1.3 item 3);
the walker's test becomes `pcrec_cx_has` (map §1.2 table, the `ctxnode.c` row); and `flag_access_check.py` gains a rule that
`pcrec_opt_has` on a `PCREC_X_` token is a finding (map §1.1). Built as 1301 reads, `defo.flags |= (PCREC_XTAG | PCREC_BIT(n))` sets bit 63
AND public bit n in the caller's word, i.e. silently denies whatever PUBLIC axis owns bit n on the retry (an answer-free but byte-moving
retry: not "today's artifact"). Step 1 (1326) already names `pcrec_cx_has`, so the two hunks disagree.
(b) Step 2 retires axes_registry_check.sh's `harness-only:*` arm and S3953 unconditionally ("NO population from here"). Under INTERNAL the
deny has no axes.def row and its caller spelling is a harness lever (map §1.3 item 1, `--harness=no-<axis>`), so row 2's `cli_flag` stays a
`harness-only:` cell and the arm keeps its population.
TEXT FIX: 1301: "under INTERNAL the row's deny is the tagged key `PCREC_X_NO_...`, carried by `sets.xflags_or` (map §1.3 item 3, landed by
C1) and read by `look_row_admits` through `pcrec_cx_has` (map §1.2), never `flags_or`/`pcrec_opt_has`"; and step 2's retirement bullet
gains "(under PUBLIC; under INTERNAL the cell stays `harness-only:` and the arm and S3953 stay, re-anchored)".

### DENY-4 [EDIT] Step 2's rewrite of the lever cell meets the lever fence and a dropped spec reader
CONFIRMED (grep/read) for the readers; SUSPECTED for the red (it depends on the rewritten cell's wording, which the text does not give).
R/subject 1335. Severity: check/doc (D80). Effort: small. Blast radius: step 2's `make test`.
(i) tests/compound/run_lever_fence.sh (c) (:44-48; run by `make test` through run_compound_unit.sh:85) FAILS on any docs/spec line naming
`--harness=` without the `harness-only` marker. tuning.md:753 (§2.32 row 2) carries `--harness=product` twice and the marker ONLY inside
the clause step 2 rewrites ("`--list-axes` lists it as `harness-only:--harness=product`"). Until 4a the row is still lever-gated, so the
rewritten cell still names `--harness=product`; dropping the clause without keeping the marker reddens the fence. Same rule for registry.md
§6's rewritten `cli_flag` row and step 3's limits.md §3.3 text if it spells `--harness=lookaround-dfa-cells=`.
(ii) Retiring axes_registry_check.sh's `harness-only:*` arm leaves registry.md §7¶5 ("a `harness-only:` spelling is RUN against
`build/pcrec-harness`, which must accept it, and `build/pcrec`, which must refuse it") describing a removed check, and §6's `cli_flag`
value set still lists `harness-only:` with no population; run_lever_fence.sh:16-17's comment ("enforced by axes_registry_check.sh") goes
stale. The text names only §6's definition row and tuning.md §2.32's lever cell.
TEXT FIX: step 2: "every rewritten docs/spec line that still names `--harness=` keeps the `harness-only` marker (run_lever_fence.sh (c));
registry.md §7¶5's harness-only sentence and §6's `harness-only:` value are retired with the arm (or kept as a value with no population,
stated), in the same commit".

### DENY-5 [EDIT] Step 2 declares a stream-5 row on a surface that does not exist: `--list-flags`
CONFIRMED: `build/pcrec --list-flags` and `build/pcrec-harness --list-flags` both print "unknown option '--list-flags'"; no `list-flags`
anywhere under cli/ src/ tests/ scripts/ Makefile; cli/main.c:877-894's option table has no such surface. R/subject 1333 ("plus
`--list-flags` if public [r193 F11]"; carried from rev 10.1:1338). Severity: doc. Effort: trivial. Blast radius: step 2's declared list.
The public deny's caller-visible listing is `--list-axes` (row 2's cells, already declared); `--help` enumerates no `-f` axis.
TEXT FIX: strike "plus `--list-flags` if public"; or name the actual surface if one is meant.

### DENY-6 [EDIT] "FLAG-DERIVED STAMPS, checked" misdescribes the mask and names no check
CONFIRMED (read). R/subject 1301. Severity: doc/maintenance. Effort: trivial.
The text says `rx_info.flags` "masks every axes.def deny/force bit outside its CONTRACT set". At emit_dfa.c:3415-3426 the unmasked set
`kept` is the CONTRACT bits PLUS the three ENGINE-SELECTING denials (`-fno-atomic-discharge`, `-fno-splice-calls`, `-fno-poss-ctx-follow`),
kept because "denied, a construct stays in the tree and `--engine=dfa` plus the denial REFUSES" (emit_dfa.c:3405-3408) - which is exactly
what the new deny does. The conclusion holds (the bit is masked by default: `axis_bits` is derived from axes.def, emit_dfa.c:3418-3424,
and `-fno-ctx-node` is the engine-moving-but-masked precedent, axes.def:140-144), and run_prechecks.sh [6b] (:2224-2262) sweeps every
`--list-axes` `-f` spelling and fails a moved `.flags` unless it is in its own KEPT list - so the new spelling is held automatically.
TEXT FIX: "the new bit is MASKED: not a `kept` bit (as `-fno-ctx-node`, axes.def:140-144, an engine-moving deny masked out); run_prechecks.sh
[6b] sweeps its spelling from `--list-axes` and holds `.flags` at the baseline; neither emitter's `kept` nor [6b]'s KEPT_ALWAYS gains it".

### DENY-7 [EDIT] The step-2 identity bindings name no one-sided invocation, and the `-fprefilter` half names a stream that compares no artifact
CONFIRMED (read scripts/emit_sweep.py). R/subject 1343. Severity: check. Effort: small. Blast radius: step 2 (and step 3's retry twin).
`--extra` is "appended to streams 1-4 on BOTH sides" (emit_sweep.py:173-177), and REF (`build/pcrec` at the base) refuses both
`--harness=` and the new deny; so "lever + deny == today's default" needs the WORKING side alone to carry `--harness=product <deny>` (a `--bin`
wrapper over the step's pcrec-harness), which the text does not say. The new half "lever + `-fprefilter` == today's `-fprefilter` ... stream
7's `-fprefilter` arm, `IR_AUTO_ARMS`" names stream 7 (emit-ir-auto, emit_sweep.py:728-775), which compares the `--emit-ir` listing + rc +
stderr only, never the `.c`; it does catch the refusal (rc), but "byte for byte" (1297, 1346) needs streams 1-2 under `--extra=-fprefilter`
on both sides plus the wrapper (and a DIFFER_PINS floor or `--no-differ-floor`, :175-177).
TEXT FIX: state the invocation once: REF = the step's base `build/pcrec`; `--bin` = a wrapper running the step's `build/pcrec-harness
--harness=product <deny>`; the `-fprefilter` half = the same pair with `--extra=-fprefilter` (streams 1-2 and 7), `--no-differ-floor` stated.

## PROBED-AND-HELD
- The deny mechanism at e6fe3332e: `PcrecLookRow.deny` is `uint64_t` (internal.h:6116-6132); `pcrec_opt_has` takes a `uint64_t` key
  (internal.h:761); `FitSets.flags_or` is `uint64_t` (compile.c:967); `PCREC_BIT(n)` is `1ull << n` (pcrec.h:73). Bits 0-54, 56, 57 are
  assigned, 55 is the kit's (pcrec.h:1203-1204), 58-63 free: bit 58 is the next free bit, as stated.
- `defo.flags |= w->flags_or` is at compile.c:2813; `cx.opt = &defo` per attempt (compile.c:2490); the parse/lowering (and so
  `look_row_admits`, ctxnode.c:257-262, its one call at :312) re-runs per attempt after the setjmp (`pcrec_parse_mods_init`), so the retry's
  port sees the OR'd bit. Precedents hold: drop-landmark-walk/drop-premul/drop-islands carry `PCREC_NO_LANDMARK_WALK`/`PCREC_NO_PREMUL_TABLE`/
  `PCREC_NO_ALT_ISLAND` in `flags_or` (compile.c:1448, :1469, :1525).
- `-fprefilter` reaches the port: `PCREC_FORCE_PREFILTER` (bit 9) is a caller bit in `defo.flags`; no driver path sets or clears it
  (grep `|= PCREC_FORCE`, none); `pcrec_opt_has(cx->opt, PCREC_FORCE_PREFILTER)` already read in selection (select_engine.c:1120).
- Every other reader of the flag word the OR'd bit could move (grep of `opt->flags`/`defo.flags` under src/gen, src/dump, compile.c): all
  are table-keyed deny lookups (cand_select, DFA_SELECT, clskit `DENY_FLAG[]`, memfn `deny_map[]`, facts `pf_deny`, fit_rung_denied with
  decline-product's `.deny` 0) - none matches a new bit; FIT_TRACE's `fo` masks two bits (trace only); `rx_info.flags` masked (DENY-6). No
  emitted or `--emit-facts` text prints the whole word (facts_dump prints `deny:<flag>` only for a fact whose deny bit fired).
- No second admission path: `LEVER_PRODUCT` is read only at ctxnode.c:164 and displayed at :196/axes_dump.c:897-899;
  `pcrec_look_product_body_ok` only from t3_product_applies; so `yields_to` beside the deny test makes the row transparent everywhere.
- `emit_kind_row` precedence (axes_dump.c:437-451): a row with deny bits prints the derived spelling, the literal lever text otherwise -
  the declared stream-5 replacement holds. run_axes.sh FATALs on a header bit with no `--list-axes` spelling (:364-372) and on a tuning.md
  `(bit N)` mismatch (:377-389): the deny's run_axes row, spec section and bit must land in one commit, as step 2 says.
- Cites hold: run_registry_tests.sh:737-741 (pin 249); axes_registry_check.sh:394-395 (`harness-only:*` arm); axes_dump.c:897-899; ctxnode.c:164,
  :196, :257-262, :260; tuning.md §2.56 is the last section (2.57 next); 68 `harness=product` reader files (46 sabotage rows); 170 lookaround
  REACH rows; cloud_axes_shards.tsv `--harness=product` weight 387; REFUSAL_FLOOR `-fprefilter` 12000, `--engine=dfa` 8000, `-fno-ctx-node`
  40 (run_axes.sh:660-666); harness_levers_check.py dead-lever arm (:101-102).
- Rev 11 order: step 1's deny-home bullet ("a RULING, NOT A COMMIT" under PUBLIC; the column filled at step 2) agrees with step 2 and with
  the decline row's "the deny lands FIRST, as step 2"; step 3b is struck with a pointer; 4a's stream-5 ("`applies` text ALONE; cli_flag and
  deny_* moved at step 2") agrees; 4a's `REFUSAL_FLOOR["-fprefilter"]` "does NOT move" agrees with the yield and with 0(a)'s count-0 class
  (by construction: the only admission decision is the walker's). The ruled order phrase is plan [CHECKERS]'s `next:` text at e6fe3332e.
- Per-commit green at step 2 (by reading): the default is unmoved (row 2 is lever-gated); `.flags` held by [6b]; registry pin re-pinned in
  the commit; no other `harness-only:` reader in tests/scripts beyond the arm, S3953 and the pin comment.
- The `sets.flags_or`-zeroed plant can fail: with ONCE `repeat`, the retry re-admits the product and decline-product cannot fire again.
- Compiles used: 0 of 100 (the coordinator's arm sweep and rev11_arms.tsv cover the small mover; my questions were answered by code reading).

## Verdict
- r193 F1 (`-fprefilter` as row 2's deny, the `yields_to` column): IMPLEMENTABLE-WITH-EDITS (DENY-2, DENY-7). The mechanism holds at
  e6fe3332e: one walker test, the flag visible at the port, no second admission path.
- r193 F5 (cross-attempt deny = `decline-product.sets.flags_or` = row 2's deny bit, landed at step 2): IMPLEMENTABLE-WITH-EDITS under PUBLIC
  (DENY-1, DENY-6); under INTERNAL the text contradicts the map it cites (DENY-3, an EDIT: the map already defines the mechanism).
- Step order / rev 11's new text in my hunks: IMPLEMENTABLE-WITH-EDITS (DENY-4, DENY-5). Nothing BLOCKING.

## End
CRITIC COMPLETE
