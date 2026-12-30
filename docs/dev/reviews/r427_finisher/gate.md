# Critic gate, round finisher-design

## Findings

### GATE-1 The `lowboth` gate row does not run as written: the sweep's variant takes `--tree-rev`, not `--bin`
CONFIRMED (by reading scripts/emit_sweep.py:4529-4534 at af1d06e55: `--variant` errors out unless `--ref` and `--tree-rev`) | severity: doc | section 8, "`--ref <the unit's base> --bin build/pcrec --no-differ-floor`" plus row "limits lowered as in the sweep's variant `lowboth`" | no command is given for that row (runs.txt shows only `== f2: --streams c-default,stderr`, i.e. binaries built by hand) | effort: one line | fix: write the command (`--variant lowboth --ref BASE --tree-rev TIP`, committed tip; VARIANT_STREAMS only) and the `--engine=dfa` twin.

### GATE-2 A settle of `why_pos` can be dropped and every arm stays green: the `-fprefilter` refusal of a DFA-finished pattern moves its offset
CONFIRMED (plant D: trial's `if (fit.chosen == ENGM_DFA) why_pos = fit.why_pos = 0;` removed) | severity: refusal or text (G1 breaks unseen) | section 8, "The gate is `scripts/emit_sweep.py`" + "about seven and a half minutes ... 0 movers"; section 4, "none ... the undoing in S12 did nothing else" (S12 also zeroed `why_pos`, which `prefilter_decision(cx,&fit,why_pos)` prints) | select_engine.c:1598-1607 and :1619/1682 at af1d06e55
Command: `pcrec -p rx --features all -fprefilter --engine=dfa -o o.c --pattern 'x(a)'`: base "(pattern offset 0)", plant "(pattern offset 1)"; also `-e utf8 --ucp -fprefilter --pattern '\bx(a)'` offset 0 -> 3. Build rc=0. Sweeps: all 11 streams at default options 0 movers / 0 asymmetric (9,633); `--extra=--engine=dfa` c-default,stderr 0/0. Cause: the only `-fprefilter` compile in the gate is `emit-ir-auto[-fprefilter]` at default engine and byte encoding, where no DFA-by-`addition` pattern exists. Standing suites: by reading, none sees it (tests/prefilter/run_prefilter_tests.sh:126 greps only the word 'prefilter'; tests/axes matches the phrase; no reject row pins this offset). Effort: two arms or two reject rows | fix: add `--extra="-fprefilter --engine=dfa"` (and `-fprefilter` with `-e utf8 --ucp`) c-default,stderr arms, or a reject row pinning the offset.

### GATE-3 Rows 1 and 2 can be swapped and every arm stays green: no arm has `&` and a UCP boundary together
CONFIRMED (plant B: `boundary-refused` moved above `and-refused`) | severity: refusal or text | section 2, "Rows 1 and 2 come first because their texts win today" and section 8's `&` row (`--extra="--features all,bool-ops"`, three engines, no `-e utf8 --ucp`; the ucp arms run `--features all`, so `&` is not an operator there) | select_engine.c:1608-1610 at af1d06e55
`pcrec -p rx --features all,bool-ops --engine=vm --ucp -e utf8 -o o.c --pattern '\b(?:a&a)'`: base "--engine=vm needs the VM engine, which cannot run '&'", plant "a word boundary over the Unicode word set needs the character-stepped DFA, which --engine=vm excludes...". Build rc=0; `&` arm on 370 patterns x {auto, dfa, vm}: 0 movers / 0 asymmetric (reach 195/194/3). Ucp arm not swept for B (by reading: `&` is literal/refused without the feature, so it cannot see it). A standing suite DOES see it: tests/bool_ops/refusals.tsv:91 (`--engine=vm --ucp -e utf8`, compared byte for byte). Fix: add `&` arm with `-e utf8 --ucp` (and +`--engine=vm`), patterns including refusals.tsv's ucp rows.

### GATE-4 The `&` arm names no pattern file, has no floor, and a run that reaches no `&` row passes
CONFIRMED | severity: doc / design | section 8, "patterns with `&` (`--no-corpus --patterns-file`, ...)" | scripts/emit_sweep.py:4554 (`full_population = not (args.no_corpus ...)` turns every floor off)
(a) The file is not named in the design and is not in the tree; plants.txt says "312: bool_ops_d27/cases.tsv, bool_ops/refusals.tsv", i.e. a hand extraction of TSV columns (my extraction of the same two files gives 370; andcmp.py's 722/18 option sets is not part of the gate). (b) Dropping the `--extra="--features all,bool-ops"` on my 370-line file: `&` becomes a literal, 369 compile, 0 movers, "emit_sweep: DONE rc=0", nothing says no `&` row was reached. With `--engine=vm` the c-default reach is 3 of 370 and also green. (c) The table row is not in runs.txt; plants.txt says its `&` sweep predates the last edit of the trial. Effort small | fix: commit the pattern file (or a generator), write the whole command, and require a reach number / a CANDTRACE `finisher .. and-refused` count for the arm.
Same observation for `--extra` runs with no REACH_FLOORS row (ucp, collapse, -fno-vm-free-search): they are held only to half the corpus (says so on stdout); that is noticed only for a gross loss.

### GATE-5 Option sets that change who finishes and have no `.c` arm (names only, for critic `table`)
CONFIRMED by reading the arms against the readers | severity: design | section 8 table
No c-default compile at: `-fprefilter` (only emit-ir-auto at default engine/encoding); `-fno-prefilter` (same); `-fno-prefilter-collapse` (same); `-fprefilter` x `--engine=dfa` / `-e utf8 --ucp`; `--no-captures`; `--tune=...` (the size-retry path that restarts the strike, S5987's neighbourhood); `-e utf8` without `--ucp`; lowered limits with `-e utf8`; `&` with `-e utf8 --ucp`; `--emit-ir` x `&` (row `option`'s want_ir). Covered, contrary to a first reading: `--engine=vm` with ucp and with collapse, through the `stderr` stream (it compiles auto AND vm at each --extra).
Note also: "--streams c-default,stderr with every --extra" would not catch a lost `!PCREC_FORCE_PREFILTER` in row 4; only the first row's `emit-ir-auto[-fprefilter]` does (plant C: c-default+stderr 0 movers, emit-ir-auto[-fprefilter] 23). The "one-minute loop" sentence should say that the first row must be run with ALL streams.

### GATE-6 Some conditions and orders in the C shape are dead: no gate or test can tell the mutant from the table
SUSPECTED (by reading; E and F also swept 0 on all 11 default streams) | severity: maintenance / design | section 2, "Row 3 stands above row 4, so a VM that was asked for is never replaced"; "When row 4 moves match-here to the DFA the settle also clears `fit.prefilter`"
(a) Row 3 above/below row 4 and the settle walking all rows instead of rows above the standing one: `empty` needs a prefilter (none under --engine=vm unless -fprefilter, which `empty` excludes) or `group-step` (needs --engine=dfa), so the order protects nothing. (b) Settle not clearing `prefilter` (plant E, build rc=0): every reader I found also tests `chosen != ENGM_DFA` or is VM-only (compile.c:1544, :1743, :4988). (c) `ir_needs_vm`'s `tracked` half: reached only with `node_why`, which already means hosts lacks the DFA. (d) `addition`/`split`/`dfa-refused` neighbour swaps: match-here by `addition` leaves no prefilter, so `split` cannot apply. (e) captures-row threshold `>= CAPV_DEAD` for `>= CAPV_FIXED` (plant F): the DEAD answer carries no `why`, so nothing changes. Fix: say which orders/terms are load-bearing; drop or mark the rest.

### GATE-7 Not decided: `fit.dfa_over_limit` (the term `&& !node_fired` / the whole fact) and `group-step` without `caps == MOVING`
SUSPECTED, not swept (sweep budget spent) | severity: refusal or text | section 6, "`pd_*` take the fit"
ways_back.txt shows ONE corpus pattern on `group-step` + `decline-product` under --engine=dfa, so the population of `pd_search_limit` at shipped limits is at most about one; whether plant I (`dfa_over_limit = false`, patch /var/tmp/pcrec-pcrec/scratch/crit-finisher-design/gate/patches/I.diff) moves any arm needs one `--extra=--engine=dfa` sweep, plus one with lowboth. Plant H (/var/tmp/pcrec-pcrec/scratch/crit-finisher-design/gate/patches/H.diff) likewise (LIVE verdicts would reach `group-step` and be declined by the finish instead of `dfa-refused`, probably with the same text). Plant G (drop `!node_why` in the `groups` island row) I expect the ucp arm to see (by reading; not run).

## PROBED-AND-HELD

Plants (patches /var/tmp/pcrec-pcrec/scratch/crit-finisher-design/gate/patches/*.diff on top of trial.diff; every build rc=0; script /var/tmp/pcrec-pcrec/scratch/crit-finisher-design/gate/sweep.sh NAME BIN [--extra=..]; logs /var/tmp/pcrec-pcrec/scratch/crit-finisher-design/gate/sw_*.log):
- A `vm-asked` above `boundary-refused`: SEEN. `--extra="-e utf8 --ucp"` c-default 0/0, stderr movers=841 asym=0 (base clean refusal, plant "internal error"). S3035's reject row also covers its fourth island row.
- B rows 1/2 swapped: NOT SEEN (GATE-3).
- C row 4 without `!FORCE_PREFILTER`: SEEN only by emit-ir-auto[-fprefilter] (23 movers); c-default+stderr 0/0.
- D `why_pos` zeroing removed: NOT SEEN (GATE-2).
- E settle keeps `prefilter`: 0/0 on all streams (GATE-6b, equivalent by reading).
- F captures `>= CAPV_DEAD`: 0/0 on all streams (GATE-6e, equivalent).
- G, H, I: written, not swept (GATE-7).
Sweeps used: 14 (four of them the 370-pattern `&` runs of a few seconds) plus one refused command line (bad stream name, ran nothing).
Counts: the seconds and movers of section 8's table match runs.txt for every row except the `&` row (GATE-4c); 32/2,697+8/143 match plants.txt; the sum is 439 s.

## End
CRITIC COMPLETE
