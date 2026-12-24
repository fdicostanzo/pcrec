# r325 widearch: aggregation critic

## Read

- COMMON, D227, D134, plan rows, axes.def, tune.c, compile.c fit_rungs (before the note); table census over src/ and memfn/src.

## Findings

Line numbers are the export's (T). Probes: `kit/pc.sh`, default flags, unless stated.

### AGG-1. The compound (`split`) is a reader of the form, and the note says "no contact"
CONFIRMED (today's half by compile, the after half by code). Severity: speed. Effort: S (site map) / design. Blast: every utf8 `^..|..$` pattern with a wide class in its end-pinned arm.
- Note: appendix row "other decisions, no contact: ... src/core (compound, ...)". No S row names compound.c.
- Today: `pc.sh tree OUT '^a|\p{L}$'` gives `RX_COMPOUND "split"`, 942,837 bytes. The start anchor excludes P from char-step, but the part Q is a compile of its own (`walk_part`, compound.c:210-243) with P's floor anchors killed, so the preferred row applies to Q.
- Break 1: conjunct A5 (compound.c:294-297) needs Q never-matching or `end_seeded`, true only of the `rev-end` LOCATE row (emit_dfa.c:12045). `pc.sh tree OUT '\p{L}$'` = `rev-end`; `pc.sh forced OUT '\p{L}$'` = `char-step`, which is not end-seeded. A5 fails, the compound is dropped, and P ships its plain attempt loop, the form the compound exists to avoid.
- Break 2: conjunct A4 (compound.c:283-288) refuses a `degraded` part, and `degraded = fit_nseq != 0 || fit_fired != 0` (compile.c:4557). `fit_record` sets the `fit_fired` bit for any `once` row, even one whose cells all PASS. A Q whose char-step attempt declines through the new ladder row is therefore degraded although its retry IS today's compile. See AGG-2.
- Fix: add compound.c as a site; the form table must be told the part's need (or the part carries the key set), and A4 must read a declined optional form as not degraded.

### AGG-2. "Off means today's compile, whole" does not hold after a ladder decline: the leak list is incomplete
CONFIRMED by code. Severity: speed / design. Effort: S.
- Note, "The way back": "the retry carries nothing from the failed attempt; the ladder's first-overflow latches ... are what could leak". The three latches are the ones that do NOT leak on a `decline-product`-shaped row (its `latch` cell is false, `dd`/`cr` KEEP: compile.c row 2).
- What does survive the row: (i) `fit_fired` (compile.c `fit_record`), read by `degraded` at 4557, which moves a compound's A4 (AGG-1); (ii) `find_union` and `meas_union`, ORed from EVERY attempt, failed ones included, in `job_cleanup` (compile.c:552-554) and printed in the knowledge and `_MEASURES` stamps (memfn_stamps.c:268-291). (ii) moves bytes only if the char-step attempt asks a query the byte attempt does not (SUSPECTED not to happen; a compile with a findings file and a declining pattern settles it).
- Fix: list the survivors by reading every cross-attempt local at compile.c:2940-3082, and make "identical to the key set from the start" the row's test.

### AGG-3. One OR-only key cannot carry design item 5's first option
CONFIRMED by code. Severity: design. Effort: S (text).
- Note: "The way back is one key with three writers", and item 5 offers "the ladder also works the other way at `--tune=2` (the byte form crossed a limit, so take char-step)".
- `pcrec_deny_write_apply` (internal.h:939-944) "ORs, never assigns", for the dial and the ladder alike. At `--tune=2` the dial has already set the key; no `FitSets` cell can clear it. The option needs a second key, a force, or a new clearing cell: a second mechanism. `pc.sh tree OUT '\p{L}{2,30}@' -e utf8 --features all --engine=dfa --tune=2` is refused today (>20833 states), so the case is real.
- The set also does not record WHO wrote the key, so the ladder could not tell the dial's denial from a caller's, which it must never undo.
- Fix: say item 5's first option costs a second mechanism, or state the dial's preference as the form table's row condition (it reads the position, as clskit `ROWS` does) and keep the key for the ladder and the lever only.

### AGG-4. S5's row has no place to stand: at the moment the form is chosen, "the VM hybrid" is not yet an alternative
CONFIRMED. Severity: design. Effort: S to restate; blocks D134 item 2's disposition.
- Note: S5 "ROW in S1's table"; RM-2 asks the table once, after the mask, "given that the DFA runs this pattern"; item 2 cites PROBE 3 as the hybrid case.
- PROBE 3's hybrid is not chosen at selection. `pc.sh tree OUT '\p{L}{2,30}@'` stamps `RX_ENGINE_SEL "collapsed-prefilter"`: the DFA was chosen, its build overflowed, and ladder row `sel1-collapse` made the hybrid. Hybrids that ARE chosen at selection (captures, VM-only nodes) are exactly those the form cannot take. So a "char-step against hybrid" row in the form table can never see its alternative.
- Its negative answer is also ill-defined: turning `preferred` off gives a byte DFA attempt, not the VM.
- S1's own cell says the mask table cannot say "prefer", so S5's "S1's table" contradicts it if it means `analyses[]`.
- Fix: say which table, and that the row needs either a predictor of the byte overflow at selection or a statement that D227 settles the case (an owner matter, ruling lens).

### AGG-5. RM-1 puts `irr_island` on the wrong fact, which then creates a row S17 does not need
CONFIRMED. Severity: maintenance / answer text. Effort: XS.
- Note RM-1: "One field says the machine steps characters (readers: the driver, `irr_island`)"; S17: "`ir_refusals[]` needs its own row".
- `irr_island`'s text (compile.c:2625-2629) is about the OTHER fact: "which the VM cannot read yet. Restrict the word set with (?aW)". Forced build, `--emit-ir '\p{L}+'` prints that false text. Today's tree prints `irr_none`: "it promises no capture slots and nothing in it needs the VM. Pass --engine=vm for the VM program", which stays TRUE for a preferred pattern.
- Fix: `irr_island` reads "the VM cannot host this"; a preferred pattern then falls to `irr_none`, and no new row is needed (its words "the DFA engine" stay right).

### AGG-6. RM-1 misses a third reader with the same double meaning: `decline_arrival`'s route
CONFIRMED by code. Severity: maintenance. Effort: XS.
- dfa.c:449 `route = cx->span ? ROUTE_SPAN : island ? ROUTE_ISLAND : ROUTE_VM`, from `Dfa.island` (the FORM). Its column's meaning (dfa.c:281-285) is "What else could run the pattern", i.e. the VM exclusion. RM-1 lists only `Ctx.island_route`'s readers.
- Consequence 1: a preferred machine over a limit writes "restrict the word set with (?aW)" (forced, `\p{L}+` then eight different letters: that exact text). Harmless only while the ladder row always takes the arrival.
- Consequence 2: "[UCP] U4: only RM-1's second fact changes" is false; after U4 this route would still withhold "try --engine=vm".
- Fix: RM-1 routes the advice from the VM-exclusion fact; list the reader.

### AGG-7. The question RM-2 gives a table already has a home, `NfaLower`, and the driver keeps answering it beside the table
CONFIRMED by code. Severity: maintenance (two homes for one question). Effort: S.
- "In which form is this machine built" is today a record: `pcrec_nfa_lower_erase / _product / _island` (nfa.c:1345-1347, "THE ONE BUILDER: every lowering variant is a member of the record"). The driver picks it by ternary at compile.c:3948-3950 (`exact_lo`), 3962, 4086 and 4098-4099.
- The note never mentions `NfaLower` (grep: 0 hits), its census lists no home, and S11 is AS-IS "after RM-1". RM-2 as written leaves a form table saying `forced`/`bytes` and four ternaries turning that, plus the engine, into a record: product against erase stays decided outside the table.
- It also makes "[UCP-LOOKBUDGET] removes one row of `island_excls[]`" too small: the island record is `NFA_LOOK_ERASE`, and an invariant (dfa.c:4138) refuses a checker on an island machine.
- Fix: the table's rows carry the lowering record as their action cell; S11 becomes WIDEN (the driver reads the cell).

### AGG-8. S15's twin stamp cannot be added as a ROW: the attribution walk's first rule holds one row
CONFIRMED by code. Severity: design. Effort: S.
- Note S15 / S6: the model is `decline-product`, whose stamp is `ENGINE_SEL "declined-lookaround-dfa"`; "ROW in the engine-route list".
- That stamp works through the `attrib_first` cell, and `fit_tables_selfcheck` refuses a second one: `fit_check(cx, first <= 1, "more than one row's cells outrank the attribution walk")` (compile.c). Without the cell, any later ladder or admission value hides the decline (`fit_attrib_walk`, select_engine.c). Both declines can fire on one compile only if a pattern can carry both forms, which `ix_product` excludes today, so widening the check is safe but is a change of rule.
- The ladder row (S6) also owes, unnamed: `fit_seq_legal[]` pairs (17 for `decline-product`), `COMPILE_MAX_ATTEMPTS`' hand formula, two `FitAct` switches.
- Fix: S6/S15 name these; class S15 WIDEN if a stamp is wanted.

### AGG-9. The form silently decides the LOCATE slot: S13 omits `rev-end`, `cover` and `landmark-walk`
CONFIRMED. Severity: speed. Effort: S (site map), design for the answer.
- Note S13 lists only the missing pre-filter, start skip and window. `rev-end` appears nowhere in it except as `revend_forms[]` in the census.
- `cand_rows[]` puts `char-step` first because it is "alone on its population (T4 row 1: no all-byte form exists)" (emit_dfa.c:11996-11999). That premise ends with this feature: the row now also beats walks that apply.
- `\p{L}$`: tree `RX_DFA_SCAN "rev-end"` (walks back from the subject's end); forced `"char-step"` (a forward pass over the whole subject). The loss grows with the subject, not by a constant factor. The timing covers find-all; whether it has an end-pinned cell is not something this note states.
- Fix: S13 gains these rows; "What the design must decide" gains: does the preferred row yield where the byte form has a whole-answer LOCATE row?

### AGG-10. `island_excls[]` is not "the one list of what the form cannot take"
CONFIRMED by code. Severity: maintenance. Effort: S.
- RM-2: it "stays the one list of what the form cannot take, read by whichever row needs it". It holds two exclusions (start anchor, product). `&` is in `span_refusals[]`, the byte-level class in nfa.c, and the ENCODING in nothing: under `-e byte` the form has no decoder (emit_dfa.c:19086-19089) while a class can have 128 members above 0x7F. The timing patch had to add `encoding == UTF8` by hand; `ucp_design.md` T4 states the scope; the note does not.
- The `preferred` condition would therefore restate `&` and the encoding privately.
- Fix: RM-2 adds `&` and "encoding has no character decoder" as rows (no mover: `span_refuse` runs before `island_refuse`, select_engine.c:1789-1791), so both form rows read one list.

### NOTES
- N1. S4's WIDEN for `island_ascii_only` may be work on an unreachable path: forced `\p{L}+[\x80-\xff]`, `\p{L}+\xff`, `\p{L}+.` all compile; `\C` and `\R` are not implemented. SUSPECTED unreachable; ask for a witness before widening.
- N2. The limits table omits context sets/atoms (`DK_CTX_SETS`, `DK_CTX_ATOMS`), which an island machine does not merge across rows (dfa.c `ctx_same`). Same exit, so the ladder row answers them.
- N3. An allocation failure (row `nomem`) is no limit and rightly ends the compile; the note's "every limit" could say so.

## PROBED-AND-HELD

- The ladder half of the way back: every `decline_kinds[]` row (10) met by a mandatory island machine sets `dfa_overflowed`, and every emitted-size cap sets `size_cap_refused`, so a row on `FIT_L_OVERFLOW | FIT_L_SIZE` sees them all. The NFA cap too (it passes `island` false, its text is its own).
- `island_ascii_only` does arrive unlabelled (`FIT_L_OTHER`, refused), as S4 says.
- A `decline-product`-shaped row leaves `dfa_disabled`, `collapse_reason`, `size_drop_rung`, the overflow latch and `nfa_cap_arrival` untouched; the byte retry's own first overflow then latches as today. The machine memo cannot leak: island builds bypass it both ways (dfamemo.c:513).
- The late unroll ladder restores a saved `xdeny` (compile.c:3430); it arms only on a VM attempt, after any char-step decline, so the key survives.
- Order against `decline-product`: the two optional forms never meet on one attempt (`ix_product`).
- Key semantics: `forced` untouched at `--tune=2` (`\bab\p{L}+` `--ucp` compiles to char-step, as the note requires of the future key).
- "The form is decided after the engine mask": right; `--engine=vm`, captures and VM-only nodes are all settled by then. `-fprefilter` on `\p{L}+` refuses with the same text in both builds.
- S1, S6, S7, S8 classes; S9 AS-IS and "A shape to refuse"; S16, S18, S20: no private copy found. No existing fact for S10 (searched facts, clskit, cpset, lower_enc).
- Census: no other declared table answers the form question (AGG-7's home is a record family, not a table). memfn/src: none.
- Noted deviations: 6c only, correctly NOTED.
- Standing question 1 (siblings): the lookaround product is the right model; the missing sibling is the compound (AGG-1). Standing question 2 (general form, unlocks): each unlock has a trigger; the U4 and [UCP-LOOKBUDGET] "fits" are overstated (AGG-6, AGG-7).
- Compiles used: 31 of 60.

## End

CRITIC COMPLETE
