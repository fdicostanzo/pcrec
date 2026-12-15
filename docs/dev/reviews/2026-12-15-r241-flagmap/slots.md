# CRITIC slots: flagmap (r241)

## Findings

### SLOTS-1 CONFIRMED (code + 2 compiles) -- severity: answer/contract (goal 2 broken) -- effort S -- blast: every artifact compiled with a public bit that a tagged key's low part aliases
The tagged key `PCREC_XTAG | PCREC_BIT(n)`, n in 0..22 (map 1.1), puts its LOW bit on a position the PUBLIC word still uses: bits 0 `PCREC_CASELESS`, 1 `PCREC_EMIT_MAIN`, 2 `PCREC_NO_CAPTURES`, 3 `PCREC_TRACE` (lib/pcrec.h:76-87) and the surviving axis bits 8-11, 13, 14, 16, 18-21. Every reader that ORs `axes.def` keys into a MASK and applies it to the public word picks up that alias. The concrete one is `emit_info_def`'s `axis_bits` (`$W/src/gen/emit_dfa.c:3527-3533`: `| (uint64_t)(dm) | (uint64_t)(fm)` over every row, then `strategy_denials = ... (axis_bits & ~kept)`, then `.flags = pcrec_flags_without(cx->opt->flags, strategy_denials)`). The map's fix (1.4: "filter `& ~PCREC_XTAG` there so the intent is explicit") is the WRONG filter: it removes bit 63 and KEEPS bit n. So the alias stays in the mask.
Repro of today's value: `$W/build/pcrec -p rx -i --pattern 'abc' -o ci.c` gives `.flags = 1ULL` (ci.c:334, abi 116 header); without `-i` it gives `.flags = 0ULL`. If any internal key gets n=0 (the map's own range starts there), the `-i` artifact prints `.flags = 0ULL`: a default artifact's bytes move (goal 2, the top-ranked goal) and rx_info loses a SEMANTIC bit. n=1 hits every `--emit-main` artifact (the .rxt driver); n=2 hits `--no-captures`.
Fix shape: tagged rows contribute NOTHING to a public-word mask (`((uint64_t)(dm) & PCREC_XTAG) ? 0 : (uint64_t)(dm)`), never `& ~XTAG`. The same rule binds every OR-of-keys mask (the FIT_TRACE mask, `pf_deny`'s `pcrec_flags_masked`, any future one), so it belongs in the FLAG-ACCESS block as ONE helper (e.g. `pcrec_pub_bits(key)`), not as a rule repeated per site. The map should also say WHICH n each key takes (it gives none). The low-part aliasing is the one cost of tagged keys the map's "Why tagged keys" paragraph does not weigh.
Section: map 1.1, 1.4; $W/src/gen/emit_dfa.c:3523-3534.

### SLOTS-2 CONFIRMED (code read) -- severity: answer (silent no-op lever) + contract (shipped binary accepts a lever and writes the public word) -- effort S -- blast: all 20 levers, both binaries
`cli_axis_apply` (`$W/cli/main.c:1171-1182`) is an UNGUARDED X-macro over `axes.def`: `if ((dm) && (df)[0] && !strcmp(a, (df))) { *flags |= (dm); return 1; }`. It is called at `:1503`, BEFORE the `--harness=` arm at `:1643` and outside any `#ifdef PCREC_HARNESS`. Map 2 re-spells a row's `df` to `"--harness=no-possessify"` with `dm = PCREC_X_NO_POSSESSIFY`. Then:
 (a) on BOTH binaries, `--harness=no-possessify` matches `cli_axis_apply` first and ORs the tagged key into `opt.flags`, the PUBLIC word. Bit 63 and freed bit 4 get set, `harness.xdeny` stays 0, and `pcrec_cx_has` answers "not denied". The lever is a silent no-op. The answer-identity sweep then compares default with default and passes, which is the learnings §3 silent-no-op shape.
 (b) the SHIPPED `build/pcrec` ACCEPTS a `--harness=` spelling. That contradicts the fence's premise that the lever path exists only under `-DPCREC_HARNESS`. It also sets bit 63 of the public word, which is reserved "for the tag forever" (map 1.1).
Map 2 says only that the shipped build must not accept `-fno-X`. That holds only because the cell is overwritten. It never says the existing loop must SKIP tagged rows. Its "either gets the harness pointer or its own fallback after `harness_lever_arg` returns -1" leaves the order open, while the code's order already decides it the wrong way.
Fix: the `cli_axis_apply` row macro skips `(dm) & PCREC_XTAG`, and the harness AXIS kind (Q1) is the only path that reads a tagged row. The registry check (map 2) should assert that the shipped binary rejects the NEW spelling too, not only the old `-fno-X`. Today `$W/build/pcrec --harness=no-compound` is an unknown option, and the demotion must keep it that way.
Section: map 2 bullet 1; $W/cli/main.c:1171-1182, 1503, 1643-1648.

### SLOTS-3 CONFIRMED (code read) -- severity: maintenance/check (goal 3's own mechanism) -- effort S-M -- blast: --list-axes for all 20 rows, run_axes.sh pairing, registry pins, bench list_axes.tsv
Map 1.4 and "Why tagged keys" claim `axes_dump.c` keeps working ("`deny_cols` prints `deny_macro` from `#macro` (works)"; "the `cli_flag` column carries the harness spelling ... no schema change"). The code says otherwise. `axis_cli_flag` (`$W/src/dump/axes_dump.c:220-240`) and `deny_cols` (`:257-273`) both LOOP THE 64 SINGLE BITS and match each one against a row with `(uint64_t)(dm) == bit`. A two-bit tagged key never equals a single bit, so for every demoted row:
- `axis_cli_flag` returns "" (`cli_flag` cell EMPTY, at `:313`, `:343`, `:445`);
- `deny_cols` prints `0x10|0x8000000000000000` in deny_macro (two hex "bit with no row" fallbacks, list rows `:312`, `:342`);
- `bit_of` (`:245-250`, single rows `:443`) prints `63`, not "63 and n" as the map says.
An empty `cli_flag` is exactly what run_axes.sh's "every derived bit macro has a spelling" guard must catch. The map nonetheless relies on that same column to carry the harness spelling with "no schema change". So goal 3's mechanism, as the map states it, does not hold. The repair is a key-aware lookup (match `dm` against the key, or strip the tag only after testing it), and it applies to the three helpers, not "~5 lines" of `deny_bit`. `fd_deny_flag` (`facts_dump.c:67-75`) matches the WHOLE key and works only if `PfWhy.deny` stores the tagged key unmasked; the map should state that.
Section: map 1.1 "Why tagged keys", 1.4 bullets 3-4.

### SLOTS-4 CONFIRMED (code read) -- severity: build (C1 does not compile as written) -- effort XS
`$W/src/core/compile.c:117-123` `_Static_assert(((uint64_t)(dm) & ((uint64_t)(dm) - 1)) == 0, "axes.def deny key is not a single bit")` runs over EVERY axes.def row. A tagged key has two bits, so re-keying any row to `PCREC_X_*` fails this assert. Map 1.1 cites this assert as the existing one to stand a new no-mix assert BESIDE. It never says the existing assert must change to `((dm) & ~PCREC_XTAG)`. The single-bit fact is what lets `pcrec_flags_has` read a key as one axis (the comment at `:113-116`), so the new assert must ALSO forbid a tagged key whose untagged part is not one bit. That is one rewritten assert, not an added one.
Section: map 1.1 bullet 3.

### SLOTS-5 SUSPECTED (code read; confirm by the C1 diff) -- severity: design/maintenance (two homes for one spelling; first-match hazard) -- effort S
Q1 rules ONE lever row KIND `AXIS` with "spelling `no-<axis>`, resolved against `axes.def`'s tagged rows". Map 2's example row puts the WHOLE spelling in `axes.def`: `PCREC_AXIS(PCREC_X_NO_POSSESSIFY, "--harness=no-possessify", ...)`. So the text `no-` gets two homes: 20 `axes.def` cells and the AXIS row's spelling. The text `--harness=` also gets two: the 20 cells and the arm literal at `$W/cli/main.c:1643`. If a cell is mistyped (say `"--harness=possessify"`), which home does the parser believe? The map does not say. Two hazards follow:
 (a) First-match order. `harness_lever_arg` (`$W/cli/main.c:704-719`) returns on the first row that matches. The BIT rows `no-compound` and `no-min-width` (`$W/src/core/harness_levers.def:17,21`) share the `no-` prefix. If an AXIS row placed before them claims `no-` and returns -1 when no axis has that name, `--harness=no-compound` becomes unsettable. Check clause (3) today tests only VALUE-row prefixes (`harness_levers_check.py`, the `endswith('=')` test), so it would not see this.
 (b) A future demotion whose axis name equals a BIT lever's name (`min-width`: [FIND-MINW]'s row) gives one spelling two meanings.
One-home shape: the `axes.def` cell IS the spelling (it is what `--list-axes` prints and what run_axes/registry read), and the AXIS lever row carries NO spelling of its own (it is a join row: "tagged axes.def rows are levers into `xdeny`"). The AXIS arm matches by exact `strcmp(a, df)`, after every BIT/VALUE row and before the unknown-option return. `harness_levers_check.py` then compares the `axes.def` tagged spellings with every lever row's spelling (Q1 already asks for "distinct").
Section: Q1 ruling; map 2 bullets 1-2.

### SLOTS-6 CONFIRMED (grep + 2 runs) -- severity: doc/contract (stale public spelling printed by listings after the demotion) -- effort XS-S
Besides `axes.def`, five pcrec `src/` STRING LITERALS hand-spell a demoted flag. Each is printed by a listing:
- `$W/src/gen/emit_vm.c:10037` `"DENIED (-fno-possessify): the pass did not run..."` (`--emit-ir` row `possessify`);
- `$W/src/gen/emit_vm.c:10095` `"-fno-length-prune"`, the explanation cell of `--emit-ir`'s `prune-ceiling none` (an ir_listing.md §3.1.2 contract cell);
- `$W/src/gen/emit_dfa.c:15633` `revend_forms[]` row `denied`'s description `"-fno-rev-end-onewalk: ..."`;
- `$W/src/dump/axes_dump.c:132` (`scan-body fold` description `"... -fno-cls-fold denies it"`);
- `$W/src/parse/ctxnode.c:195` (`"... unless \`-fno-ctx-node\` denies it"`).
(`emit_dfa.c:11809` and kit `memfn/src/options.def:78` name the RETIRED `-fno-req-set-lead` as history and may stay.)
Command: `grep -rn '"[^"]*-fno-(the 21)' src cli memfn/src | grep -v axes.def`, plus `$W/build/pcrec --emit-ir --pattern 'a(b|c)+d'` (rows 22, 32).
None of the five is in map 3's reader column. The map's closing grep gate ("`grep -rn "PCREC_NO_<20 names>" lib/ docs/spec README.md docs/guide` empty") checks MACRO names outside `src/`, so all five survive the build and keep telling a reader to type a spelling the shipped binary rejects. One-home fix: derive the text from the row (the `fd_deny_flag` lookup, `facts_dump.c:67`, already does key -> `df`), or word it spelling-free. Extend the closing gate to the 21 SPELLINGS over `src cli`.
Section: map 3 table, map 6 "Last".

### SLOTS-7 CONFIRMED (code read) -- severity: design (a write shape narrowed; a pending ruling made inexpressible) -- effort S
The three internal WRITERS of a denial get three different shapes:
- the ladder: `FitSets` keeps `flags_or` AND gains `xflags_or` (both words; map 1.3 item 3);
- the dial: `PcrecTuneRow.deny_flags` (`$W/src/core/internal.h:8748`) is RETYPED to the internal word only (map 1.3 item 2: "every public cell is 0, so retype the column");
- the lever: `PcrecHarnessOptions.xdeny`, internal only.
The dial retype NARROWS a slot: after it, no tune position can deny a PUBLIC bit. That is exactly the proposal D206 addendum 2 leaves pending: "after the bench window I-181 reports, the manager brings a dial-table proposal (deny at the size end and/or the budget moved per rung)" for `-fno-long-lookaround-dfa`, bit 58, PUBLIC by D206 (2). A composite column (one key mixing tagged and untagged bits) is forbidden by map 1.1, so the dial would then need a second column, added after the fact.
One-home shape: ONE deny-write record `{ uint64_t flags_or, xdeny_or; }` shared by `FitSets` and `PcrecTuneRow` (the dial keeps `deny_flags` and gains the `x` half, as the ladder does), with ONE apply site per attempt for both: `defo.flags |= ...; xdeny |= ...;` (today `compile.c:2220` for the dial and `:2912` for the ladder, written separately). The lever is that record's `x` half from the harness. This is also the general form behind the map's per-attempt assembly (1.3: "three sources, OR-ed"): a source is a deny-write record, and the attempt ORs every live record.
Trigger for the second half: D206 add. 2's dial proposal (pending now) or [FLIP-LOSSES]' "a mechanism still slower after the discussion waits for [FLAG-DEMOTE]" (a later public bit the dial may want).
Section: map 1.3 items 2-3.

### SLOTS-8 CONFIRMED (code read) -- severity: maintenance (a second mechanism for one job; goal 3's "no hand list" already broken nearby) -- effort S
Map 2 says run_axes.sh's pairing awk "skips a `cli_flag` that starts with `--`; the `--harness=` rows need their own branch: collect them into a second map and run those arms with `build/pcrec-harness`." That branch already exists. `$W/tests/axes/run_axes.sh:1828-1900` is THE INTERNAL ARMS path: `INTERNAL_ARMS=("--harness=no-compound")`, the `restore=` arms DERIVED from `walk_arms.def`, `--harness=no-min-width`, `--harness=mfind`, `HARNESS_BIN=...pcrec-harness`, `job_bin[...]="$HARNESS_BIN"`, and a FATAL when the binary is missing. The map neither cites it nor reuses it, so a build to the map's words yields two harness-arm runners in one script.
It is also the FAMILY this design is the third member of. `no-compound` (`compile.c:3883`) and `no-min-width` (`emit_dfa.c:11534`) are ALREADY test-only DENIALS of a mechanism, each with its own `PcrecHarnessOptions` bit member read by `pcrec_harness_lever_on`, and each HAND-LISTED in INTERNAL_ARMS (`:1870`, `:1874`). After the build, a test-only denial has two homes: a BIT lever member (2 rows) or a tagged key in `xdeny` (20 rows).
General form: every test-only denial of a mechanism is a tagged key with an `axes.def` row. `no-compound`/`no-min-width` become `PCREC_X_NO_COMPOUND`/`PCREC_X_NO_MIN_WIDTH` read through `pcrec_cx_has`, and run_axes derives EVERY harness arm from the `.def` files (tagged `axes.def` rows + VALUE rows' own tables), with no hand list.
Unlocks: `--list-axes` rows and a registry entry for the two (today "no axis -- no flags bit, no `--list-axes` row", run_axes `:1829`), and one fewer `PcrecHarnessOptions` member kind.
Triggers: the next test-only deny lever, or C1 itself (the cheapest moment, while the AXIS kind and the run_axes re-aim are open). At minimum the map should send the 20 arms through the EXISTING INTERNAL_ARMS runner, not a second branch.
Section: map 2 bullet 4 (`run_axes.sh`), Q1.

### SLOTS-9 CONFIRMED (grep) -- severity: check (a cited control does not exist) -- effort XS -- pairs with SLOTS-2
Map 2 (registry bullet) cites the fence's comment: "this registry check is what 'refuses the lever on build/pcrec' for `harness-only` spec lines" (`$W/tests/compound/run_lever_fence.sh:17-18`). `grep -n harness $W/tests/registry/axes_registry_check.sh` finds only line 88, an unrelated comment. No check today drives `build/pcrec` with a `--harness=` spelling and expects a refusal, so the comment names a control that does not exist. That matters here because SLOTS-2's failure (the shipped binary accepting `--harness=no-X` through `cli_axis_apply`) is exactly what such a control would catch. The new registry assertion map 2 proposes (shipped binary REJECTS the old `-fno-X`) should also assert that the shipped binary rejects each NEW `--harness=no-X`, and the fence comment should name the real check.
Section: map 2 bullet 4.

### SLOTS-10 CONFIRMED (record read) -- severity: design/doc (record disagrees with the map; which governs) -- ABI EVENT and the HARNESS-SPELLING COLUMN
The record says the opposite of the map on two points:
- D195 Consequences (decisions.md:10254): "an abi event where rx_info's kept-flag set changes". The plan row [FLAG-DEMOTE] "First step:" line says the same: "rx_info KEPT-set change (abi event)" and "the axes table gets a harness-spelling column".
- The map: "NO abi bump is expected" (section 0) and "abi number unchanged" (goal 2). The `cli_flag` column carries the harness spelling ("no schema change", 1.4).
- The manager's rulings (Q1-Q7) rule NEITHER point. Q7 re-states only the bit counts.
Which governs:
- abi: D207 (Frank 2026-12-09, verbatim "abi-interface: yes", decisions.md:10417-10426), later than D195. It steps `abi` for "entries, symbols, `rx_info` layout and members, stamp macro names and their value sets, and the file's scaffolding" and NOT for a change to which program a pattern gets. The KEPT change alters no layout, member or stamp name. It only stops a bit no caller can set any more from appearing in `.flags`. So under D207 no step is owed, and the map's conclusion stands, but on D207's ground, which the map never cites. Its own ground ("a default artifact's `.flags` never carries bits 12 or 50") is a byte argument, and D207 retired the byte reading of abi. What follows: D195's sentence is superseded and needs a D195 addendum naming D207 (as Q7 does for the counts). The plan "First step:" line must be re-worded in the same landing, or the build lane reads two instructions. The map's stop rule ("if the identity gate moves, stop and bump per D94") is also stale under D207: a moved (B) pin with no interface change is a RE-PIN at the same abi (D207 "D76 unchanged" item). Note too SLOTS-1: with an aliased low bit the gate WOULD move, and the D94 stop rule would then bump abi for a bug.
- The harness-spelling column: the map's reuse of `cli_flag` is the one-home choice (a row has ONE spelling at a time, public or lever). The plan's separate column would be a second home. The map governs here as the later, more specific text. The plan line is 2026-11-12 prose written before the map, and the R1-R5 acceptance NOTE never mentions a column. The landing should strike "the axes table gets a harness-spelling column" from the plan row. The column only works once SLOTS-3 is fixed.
Section: map 0 bullet 1, GOALS 2, 1.4; rulings section.

### SLOTS-11 CONFIRMED (record read) -- severity: design (a live claim on a bit the map releases) -- BIT 55
The map releases bit 55: "Bit 55: no macro, no reader ... Release = delete that comment sentence" (section 3; GOALS: "releasing bit 55 -> 26"; C6 "bit 55's comment"). Q7's ruling repeats "26 with bit 55 released" as a FIGURE, not as a decision to release.
The current record keeps it:
- the plan row's own "next:" line, dated 2026-12-15 (today), reads "5 bits free, bit 55 reserved by the kit";
- `lib/pcrec.h:1206-1207` reads "Bit 55 is the kit's (`-fno-kit-size-drop`, R17-b)";
- the LIVE [FLIP-LOSSES] architecture uses bit 55 as the precedent for a kit-side deny bit: `docs/design/dfa_engine/flipcand_arch.md:384,412,717,758,762`: "a kit-side deny for R-54's row would be a kit bit (bit 55's precedent, row 47)", "bit 55 is RESERVED for the kit ... so FIVE are free".
- The plan status line (2026-11-12) makes the release CONDITIONAL: "released if nothing reads it". The map tests only "reads" (no macro, no reader). The kit is the bit's owner, and its claim is a reservation, not a reader.
Which governs: the 2026-12-15 plan text and the live FLIP-LOSSES design both postdate the 11-12 conditional, and neither the owner nor the kit has released the bit. The map's release is UNRULED. What follows: either the manager rules the release after asking the kit (the kit is the owner, the same channel as Q6's ARV-10 question), or C6 drops "bit 55's comment" and the counts read "25 with the tag, bit 55 still the kit's". Release is also NOT a pure no-op: flipcand_arch's branch E may want exactly that kit bit.
Section: map 3 "Bit 55", GOALS 1, C6, Q7.

### SLOTS-12 CONFIRMED (record + grep) -- severity: design (sibling family; a pending kit change can re-publish a demoted deny) -- effort: a ruling
The SIBLING FAMILY of public deny options with the same shape is the kit's `--memfn=no-<row>`. `$W/memfn/src/options.def` declares 15 `MF_OPT_DENY` rows (`grep -c '^MF_OPT("[^"]*", MF_OPT_DENY'`: vrun-w32, vrun-w16, vrun-kb, vrun-trim, vrun-pad, precheck-assign-byte, fd-d1, fd-pres-g1, fd-pres-pick, pres-set-lead, window-search, window-skip, run-verify-wide, span-vector, span-vector-q16). The help text calls them caller-facing ("`--memfn=OPTS` ... no-NAME denies a kit row"). The audit put `--memfn=` OUT of scope (flag_audit line 24: "`--tune`, `--vm-entry-shape`, `--part-*`, `--memfn=`, ..." are not -f options), so D195's rule was never applied to them. Two consequences inside this map:
 (a) The DROP's own replacement: the inbox item says "`-fno-req-set-lead` is removed (use `--memfn=no-pres-set-lead`)". So the drop keeps a PUBLIC deny for that mechanism under the kit's spelling, and nobody has classed it.
 (b) [ARV-10-ONE-DENY] (Q6), per `memfn/docs/arch_review_2026-11.md:595-606`: "If the replacement is an `options.def` row, it is CALLER-OBSERVABLE: a new `--memfn=no-<name>` spelling, a registry §6 section row and floor, and a test-axes arm". The mechanism is run-overlap, bit 43, one of the 20 D195 demotes as wrongness-risk. Taken with an options row, ARV-10 RE-PUBLISHES the deny [FLAG-DEMOTE] just made test-only, under a second spelling. That gives two spellings for one deny: `--harness=no-run-overlap` and `--memfn=no-<name>`.
Q6 orders the two but does not rule this. What follows: before C5, the ruling to the kit should add "ARV-10 takes the lever channel (harness-only, D195), not an options row". The arch review already lists levers as in-or-out scope (§8 H5).
General form: a deny's TIER (public | test-only) is ONE column of the ONE row that declares the mechanism. pcrec's tagged/untagged key is that column for `axes.def`. `options.def` has no such column, so every kit deny is public.
Unlock: one rule and one audit across both tables, so a kit-crossing deny cannot change tier by changing tables.
Triggers: ARV-10's opening (= [FLAG-DEMOTE]'s, per the plan row) or the next `MF_OPT_DENY` row.
Section: map 4 inbox item, Q6; plan [ARV-10-ONE-DENY].

### SLOTS-13 CONFIRMED (record + code) -- severity: doc/contract (map body contradicts Q2; the shipped listing publishes the spellings Q2 keeps out of the spec)
Q2 (manager, 2026-12-15): "Spec prose stays SPELLING-FREE for harness levers: the spec names the internal key and says 'a test-only lever', never `--harness=` text". The map BODY still instructs the opposite in three places:
- section 0 bullet 2: "the spec hunks print a spelling only on a line carrying `harness-only`";
- the R1 row: "Spec hunks print a spelling only on a `harness-only` line";
- section 6's last paragraph: "Prose in spec prints a harness spelling only on a line carrying `harness-only` (the fence's rule), else says 'a test-only lever'", plus "`registry.md` (... `cli_flag` may carry a lever)".
Q2 governs: it is the later ruling, homed in the subject. Since the build lane reads the body, the body lines must be struck or marked superseded.
Q2 then collides with the map's own `--list-axes` choice:
- The SHIPPED `build/pcrec --list-axes` would print `--harness=no-possessify` and the other 19 in its `cli_flag` cell (map 1.4, "the `cli_flag` column carries the harness spelling").
- That is a caller-facing surface. registry.md is its contract, and the bench archives it per pin.
- The lever fence exists to guard "what a caller can learn of the lever" (`run_lever_fence.sh:19-21`).
- The precedent lever deliberately has "no axis -- no flags bit, no `--list-axes` row" (`run_axes.sh:1829`, compound.md §A.11).
So a spelling-free SPEC would document a column whose shipped VALUES are lever spellings. Pick ONE:
 (i) The shipped binary blanks `cli_flag` for tagged rows, or prints the rows only under `-DPCREC_HARNESS`. That costs SLOTS-8's derivation a source, and run_axes must then read the HARNESS binary's listing.
 (ii) Q2 is restated as "the spec names no spelling; the listing may".
Either way, registry.md's `cli_flag` value set is a D80 hunk.
Section: map 0, 5 (R1), 6 (spec hunks), 1.4; Q2.

### SLOTS-14 CONFIRMED (record read) -- severity: design/process (a ride-along row whose event this is goes unaddressed)
`docs/dev/guide/architecture.md`'s ride-along register ("consulted at every feature") names [FLAG-DEMOTE] as the EVENT of three rows:
- row 3, "Refusal table / Refusals are a decision family" (`prefilter_decision` select_engine.c arms; `compile_driver`), event "[FLAG-DEMOTE] (GO given; opens after S1 and kit K38-2), or the next force flag", status "open" (`$W/docs/dev/guide/architecture.md:613`);
- row 15, the internal deny word, "riding [FLAG-DEMOTE]" (`:628`);
- row 47, ARV-10 (`:659`).
The map is row 15's design and handles row 47 through Q6, but never mentions row 3. The only refusal handling is "keep those refusal tests, now through the lever" for bits 12/50 (section 3 extras). The register's rule requires the feature that fires a row to carry it or to say why not ("event that carries it"; D77 waits for exactly this event). What follows: the map adds row 3 to its scope (the `--engine=dfa` + denial REFUSALS for 12/50 are exactly the arms that move), or records "row 3 not carried: <reason>; next event: the next force flag" and updates the register row. The kit's review carries row 3 WITH ARV-10 (arch_review_2026-11.md:675: "CARRIED by ARV-10: serialise with [FLAG-DEMOTE]"), which is one more reason Q6's kit question should name it. Row 15's own "where" cites "80 readers" while the map says 52 + 25 = 77; that count is PREMISE's drill and is not re-derived here.
Section: map 3 extras (12, 50), 6 C3; architecture.md register rows 3, 15, 47.

### SLOTS-15 CONFIRMED (code read) -- severity: design (the part carrier: pick the non-harness home; a dormant fourth carrier) -- effort XS
Map 1.3 item 4 leaves the part's EFFECTIVE-word carrier open: "a new `.xdeny` on `PcrecEmitIn`, or the walk builds a part-local harness copy with the OR". Only the first is a one-home answer:
- The ladder and dial write the effective word in SHIPPED compiles too (no harness at all; `part_compile` at `$W/src/core/compound.c:62-82` gets `harness` NULL from `pcrec_compile`).
- A "part-local harness copy" would make the test-only record carry a production fact in a library compile. Under K172's whole-record `harness_any` gate, that copy also looks like "a lever is set".
- `.harness` would then mean two things: the caller's levers, or the effective word.
So rule it: `PcrecEmitIn.xdeny` = the parent attempt's effective word. The part's driver ORs it with its own `harness->xdeny` (the lever, which reaches it already) and its own dial and ladder writes. Together with SLOTS-7, that gives four sources and one OR.
A fourth carrier of the same shape: `CompPart.flags_set` / `flags_clear` (`$W/src/core/internal.h:10308-10309`, applied at `compound.c:73`) forces PUBLIC option bits per part. Today only a test plant writes them (`tests/compound/compound_drive.c:580`), so it is dormant. After the demotion, though, a compound row can no longer force or deny any of the 20 mechanisms per part. If the build does not add an `x` half, record it as a known narrowing; the trigger is the first compound row that wants a per-part denial.
Section: map 1.3 item 4.

## PROBED-AND-HELD

- OWNER QUOTES, verified word for word against the record (decisions.md, plan.md). The owner's own channel files are denied to this lens.
  - "Let's do the 20 plus drop. Agree with plan": D195 Decision (decisions.md:10253) and the plan [FLAG-DEMOTE] filed line match each other and COMMON exactly.
  - "we should do the flag cleanup next session" (plan `next:`) is a verbatim substring of the [FLIP-LOSSES] ruling line "flip-flag-budget: agree with lean. In particular we should do the flag cleanup next session".
  - Map item 9's "a mechanism still slower after the discussion waits for [FLAG-DEMOTE] first" is the MANAGER's recorded lean, which the owner agreed to. The map attributes it to the row, not to the owner's words: held.
  - D206 "Deny tier: a public" and add. 5 "I say we accept the flip..." support Q3. Q3's "slower on named cells (D206 add. 5)" holds: the five cells are "named under the public deny's spec section".
  - The memory rule behind D195 (pcrec-flag-follows-caller-effect) reads "SLOWER on real input OFTEN ENOUGH TO MATTER". D195 and COMMON drop "often enough to matter". This is a paraphrase in both, the memory is not the owner's verbatim either, and nothing in the map turns on the qualifier.
  - D206 (12-08) also has the owner saying "there are plenty of option bits now". [IFACE-PUSH]'s hard trigger stands regardless.
- D195 itself: "20 confident ... and the retired alias dropped" matches map GOALS 1 and section 3 (20 + 1).
  - "3 medium and 6 unsure stay public": map Non-goals, held.
  - "size-cap ladder and tune dial get an internal deny word first": map C1 proving pair, held.
  - "after S1 and K38-2": Q5's ruling, held.
- [IFACE-PUSH] vs this change: the push's "one options push" rule is overridden by the owner's explicit GO in D195 (later, specific). The row's FLAG-ACCESS residue ("a representation change is a typed sweep") is avoided rather than violated: tagged keys keep `uint64_t` (map 1.1 rejected (c)). Held.
- D94/D76: no scaffolding byte moves in the map's plan. The emitted `.flags` initializer and the `abi 116` header line are untouched by design. D94's ritual applies only if a bump is owed, and SLOTS-10 says none is owed under D207. Held, given SLOTS-1 is fixed.
- D80: every caller-observable change has a spec hunk listed per batch (map 6). The CONTENT conflict is SLOTS-13.
- R1 fence premise: `run_lever_fence.sh` check (c) scans only docs/guide, README*, examples, lib and unmarked docs/spec (`:47-48`). tests/ is out of scope (control at `:98`). Q2's "discharged" holds as a fence fact.
- Key maps that are NOT spelling lists (one home each, the key token shared):
  - `DENY_FLAG[]` (clskit.c:853, key -> CLSD row; it mixes public `PCREC_NO_CLS_KIT` with a soon-tagged `CLS_FOLD`, which is fine per row with `pcrec_key_has`);
  - `deny_map[]` (memfn_sites.c:41, key -> MF_D);
  - `pf_deny` (facts.def column);
  - `fd_deny_flag` (derives `df` from axes.def by WHOLE-key match, so it works for tagged keys if `PfWhy.deny` is stored unmasked).
  None hand-spells a CLI string. run_axes' map is derived. The duplicated spellings are the SLOTS-6 literals and the SLOTS-5 `no-`/`--harness=` text.
- `pcrec_axis_on` (compile.c:90-112) matches `dm == deny` exactly and is safe for tagged keys.
- `pcrec_clskit_tabdeny_of` ORs two PUBLIC keys and is unaffected.
- `pcrec_memfn_deny_flags` (memfn_sites.c:57) ORs keys into a mask. With one row it is a single key. With ARV-10's second `MF_D_*` it could OR a tagged and an untagged key, which map 1.1 forbids. ARV-10 should keep it per-row (noted under SLOTS-12, not a separate finding).
- Map section 2's "`--engine=` already lives in that column" (cli_flag): confirmed (`--list-axes` rows `engine vm/dfa`, `engine-route forced`).
- Compiles used: 4 (budget 50): `-i` and plain `abc` (.flags 1/0), shipped `--harness=no-compound` (refused), one `--emit-ir`. Plus 3 `--list-axes` runs (queries).

## End

CRITIC COMPLETE
