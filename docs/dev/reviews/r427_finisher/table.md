# Critic table, round finisher-design

## Findings

### TABLE-1 Section 4 says clearing the reason "did nothing else"; the same undoing also moves the offset printed in option refusals
CONFIRMED (text only, the trial is right) | severity: refusal or text | section 4: "DFA | none: the artifact has none today either, and the undoing in S12 did nothing else" | src/opt/select_engine.c:1855-1857 (why_pos = 0), read at :1927 -> :1349-1381 | effort: one sentence
Input `xx(a)`, `--engine=dfa -fprefilter`; `--engine=dfa -fprefilter -fno-prefilter`; `--engine=dfa -fprefilter-collapse -fno-prefilter-collapse`.
Observed at the base: all three refuse with "(pattern offset 0)"; the same option clash without --engine=dfa says "(pattern offset 2)". So the S12 block is the only thing that makes it 0 under --engine=dfa.
A builder who follows section 4 (the captures row keeps text, place and offset; only the WHY is dropped) prints 2. The trial has an extra `why_pos = fit.why_pos = 0` that the design never states. No arm of section 8 pairs --engine=dfa with -fprefilter, so the gate does not see it.
Fix: state "a DFA answer also sets the reason's place to 0, which the option refusals of `prefilter_decision` print", and add the arm.

### TABLE-2 The `ladder` cell of row 5 is false by default for every pattern no VM can run
CONFIRMED (text; the trial is right) | severity: doc | section 2, `back` table: "with `auto`, the retry list withdraws the DFA (...): hosts loses the DFA and row 10 answers. With `--engine=dfa`: refused" | src/core/compile.c:1800-1805 (`fit_sel1_eligible`: `!island_route && !span`) | effort: one clause
Inputs, engine auto, build-trace/pcrec, base and trial alike:
`--features all,bool-ops --pattern '[ab]*a[ab]{20}&.*b'` -> trace no-groups / no-groups, then `refuse`: "this pattern needs more than 32000 DFA states, and a pattern with '&' has no other engine".
`--features all -e utf8 --ucp --pattern '\b[ab]*a[ab]{20}\b'` -> no-groups / no-groups, then `refuse`: "pattern too complex for the DFA engine (>32000 states; restrict the word set with (?aW))".
By the text, hosts would lose the DFA and row 10 would answer; row 10 needs a VM in hosts, so following the text literally lands in "(no row): internal error".
Fix: "with `auto` AND a VM in hosts ...; otherwise refused".

### TABLE-3 "With `auto` the DFA is withdrawn only from `no-groups`" contradicts ways_back.txt
CONFIRMED | severity: doc | section 2: "Measured with lowered limits (`ways_back.txt`): with `auto` the DFA is withdrawn only from `no-groups`" | src/core/compile.c:1848-1859 (neither sel1 row tests who finishes), :3952 | effort: one sentence
ways_back.txt, default arm, lists ('vm','vm') `sel1-collapse` 36 and `sel1-drop` 11; both set `dfa_disabled`, so hosts loses the DFA there too.
Run: `--pattern '[ab]*a[ab]{20}(c)'` -> vm/split, `decline-split`, vm/vm, `sel1-collapse dd=1`, vm/vm. The finisher does not change, which is what the sentence should say.
Row 10's `back` = `refuse` ("the refusal stands") reads wrongly for the same 47 patterns, which compile after it.
Fix: "only from `no-groups` does withdrawing the DFA change who finishes".

### TABLE-4 K278's paragraph names a writer that does not exist
CONFIRMED (reading) | severity: doc | section 5: "it reads 'the VM finishes match-here' and 'there is a prefilter', both written by this table's one writer before any attempt can fail for size" | src/opt/select_engine.c:1496 | effort: a few words
`fit.prefilter` is written by `prefilter_decision` (from `pf_admits[]`), and section 2's `finisher_set` writes only `by[]`, `chosen` and `search`; the settle can clear `prefilter` once. The conclusion (K278 needs nothing) holds, since both facts are still set in selection.

No finding here would stop a build go. TABLE-1 should be folded into the text before unit C is built; the others are wording.

## PROBED-AND-HELD
No difference between base and trial in any run: 1,476 pattern-by-option pairs through kit/cmp.py (about 2,950 single compiles, over the brief's 2,000), 0 differ. Command: `python3 -I ../kit/cmp.py FILE OPTIONS`; files are in this directory.
- g60.txt (60 drawn, seed 7, from a grid of 1,974 prefix x group x suffix shapes, mk.py; the other 1,914 were not run), 16 option sets: none; -fprefilter; --engine=dfa -fprefilter; --engine=vm -fprefilter; -fno-prefilter; --no-captures, also with --engine=dfa; --tune=-2; --tune=2 -fprefilter-collapse; --engine=dfa --trace; -e utf8; -e utf8 -fprefilter -fprefilter-collapse; -fno-prefilter-collapse; --emit-ir --engine=dfa; --emit-facts=byte,utf8 with --engine=dfa and with --engine=vm -fprefilter. `--engine=dfa -fprefilter` and `--emit-ir --engine=dfa` refuse all 60, so they compare messages only.
- big.txt (24 patterns meant to pass a shipped limit), 5 sets: none, --engine=dfa, -fprefilter, --size-cap=refuse, --tune=-2. Two more sets with --max-lookaround-dfa-cells=1 refuse all 24 (the option only raises) and show nothing about a lowered limit.
- and.txt (20 with '&'), 7 sets; bnd.txt (16 boundaries over the Unicode word set), 7 sets with --ucp and 1 with -e utf8 alone; cp.txt (10, compounds among them), 8 sets, of which `--emit-main --trace` refuses all 10.
- NOT covered: limits lowered from the command line (the three size and state options I read in the help are raise-only, and I made no lowered build), --search/--entry style options, a direct trace of a part's own table walk.

By reading, base code against the table's text:
- Every cell of engine x G x hosts x '&' x character-stepped: rows 1 to 10 give today's finisher and today's refusal branch. Row 7's five declines equal the full-move test for moving groups (`!span`, others has DFA and VM).
- "Rows 1 and 2 also settle every case with no VM, so row 3 need not ask": holds; only the `span` and `island` rows remove the VM, and each has its own `--engine=vm` refusal (20 of 20 and 16 of 16 refuse).
- Row 4 above the standing row: `vm-asked` is never replaced; `(a)$b -fprefilter` stays vm / split; `(a+)$b --engine=dfa` is the empty DFA artifact on both sides.
- `product.dfa` true from selection instead of from compile.c:4487: its readers are the machine builds, the driver's check at :4653 and `decline-product`. No machine is built between the two points (grep of pcrec_build_nfa / _min_dfa callers), so no reader sees the difference unless the attempt fails in between.
- A failure between selection and the prefilter block would now strike the split first, one attempt more than today. The refusals I found there (postresolve.c, lower_enc.c) are internal errors or ill-formed UTF-8 text; I built no input that reaches one.
- The prefilter's language asked in selection: `kinds` and `nullable` are epoch 1 facts, sealed at compile.c:4209 before selection, so possessification and the encoding lowering cannot change the answer.
- RX_ENGINE_WHY: first reason in `analyses[]` order, the captures row counted when G is fixed, moving or live, equals today's `why`; a DFA artifact prints none.

## End
CRITIC COMPLETE
