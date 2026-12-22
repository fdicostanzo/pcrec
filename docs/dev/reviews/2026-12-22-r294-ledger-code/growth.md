# Critic growth, round ledger-code (r294)

## Findings
Read: COMMON, kit, src.diff, spec limits.md 8.1/8.4/8a, known_issues K151/K196-K198, compile.c and emit_vm.c of the subject. Pool scripts: R/growth/p1.py to p14.py (families in fam.py, file route in file.py). `b4` = `(?:[5ehiopquy][168dfkvxz][48cipstux][34acegptz]|[367bhquwy])`; `nest(b,q,d)` = d levels of `(?:...)q`.

### GROWTH-1 CONFIRMED, severity memory: island analysis is outside every stop, so claim (4) is false at DEFAULT limits; not a regression
- Input: `(?:(?:(?:(?:[a-t][a-t][a-t]|z)){41}){41}){41}` (45 bytes). Observed SUBJECT: rc 0, K=1, 3,009 MB, 4.5 s (d=4, 53 bytes: 3,428 MB, 8.3 s). BASE d=3: over the 4 GB watchdog.
- `nest(b4,'{41}',d)`: d=1/2/3/4 = 19 / 176 / 1,846 / 3,820 MB. BASE 31 / 344 / 3,692 / over 4 GB. `--unroll=1` takes 24 MB at d=4. One refused K=8 attempt alone (`--unroll=8`) is 3,820 MB, and it reports "at least 1500011 bytes".
- Without any repeat: `b4` x n, default flags: n=160/320/640 = 663 / 1,323 / 2,643 MB (ratio 2.00), n=1280 (76,800 bytes) over 4 GB. BASE the same.
- Expected (limits.md 8.1p5, "the memory of a refused attempt follows the limits and not the pattern"; K196's fix text): bounded by the limits.
- Cause: massif (--pages-as-heap, 3-class nest) puts the memory in `vm_isl_build` / `vm_isl_words` (emit_vm.c:4495, 4234). They enumerate up to VM_ISL_MAX_WORDS = 8,192 words and a trie into the attempt's arena, about 4 MB a call here, and never give them back, a DECLINED island included. Callers: `vm_cost_alt_island` (2809), the count (3561), `vm_alt_island` (4957), the last once per EMITTED copy. A declined island emits a short chain, so the byte stop comes after ~1,000 copies.
- `vm_count_copies` fixed the count's share; emission's share stays.
- Effort small: a `Scope` (arena mark and release; pcrec_scope_open is used in opt/minimize.c, gen/part_layout.c) around each call, or a cached verdict per A_ALT node, since every copy has the same answer. Moves no byte; peak becomes one island. Blast radius: `VmIsl` pointers must be dead at the close (they are read by the emission in vm_alt_island).
- General form: scratch of a per-node analysis lives in the attempt's arena. Same class as K196's vm_stmt records.

### GROWTH-2 CONFIRMED, severity size: counts 2 to 7 never reach the ladder, so the node and byte stops still refuse what K=1 fits; not a regression
- `nest('ab|c','{7}',5)` (39 bytes): rc 1, "at least 1500032 bytes". The LARGER `{8}` at the same depth: rc 0, 23 MB, K=1. d=6: `{7}` refused, `--unroll=1` rc 0, 23 MB; `{8}` rc 0. Both trees refuse `{7}`.
- Cause: `size_term_applies` (compile.c:2356) and `size_same_nodes_can_help` (compile.c:65) ask whether a counter loop is live AT K=8 (`vm_rungs & 0x10`, set at emit_vm.c:11026). `vm_counter_fits` (emit_vm.c:1396) needs a count >= K, so for counts 2..7 the rung appears only at a smaller K.
- The spec does not say it: 8.4-1c (new on the branch) promises the rows "on a program with a counted repeat, where a smaller unroll factor may fit"; the refusal's own advice, `--unroll=1`, works.
- Effort small to medium: ask "would some ladder K make a counter live" (a repeat with a count >= 2 that would replicate), recorded by the count pass. Asked only after a refusal or a stop it moves no artifact that ships today; asked on the threshold path it would.

### GROWTH-3 CONFIRMED, severity size: PCREC_MAX_VM_REPLICATION_PRODUCT still refuses outright
- `nest('ab|c','{7}',7)` (53 bytes): rc 1, "would replicate a body 823543 times in total (limit 131072)"; `--unroll=1`: rc 0, 23 MB. d=10 the same. BASE the same.
- emit_vm.c:3357 calls `pcrec_ctx_fail` with no size label, so `fit_labels` gives FIT_L_OTHER and only `refuse` answers. Its value IS PCREC_MAX_VM_NODES (limits.def) and it stands in for the node limit, which this change made a size refusal: the same limit now has two behaviours.
- Fix: route it through `pcrec_size_stop_nodes`' label, with GROWTH-2's gate (without that gate the ladder does not run). The capacities are not published at that point, so `size_term_capacity_holds` needs them or a rule. Trigger: same change as GROWTH-2.

### GROWTH-4 CONFIRMED, severity speed: with raised limits a refused compile is up to 20 times slower than at BASE (claim 5 is false there)
- `C` = `(?:(?:a[^x]*y|bc)z?){9}`, `C` x 18,000 + `needle` (414,006 bytes), both --max-emit options 4e9: BASE rc 1, 2.23 s, 1 VM attempt; SUBJECT rc 1, 43.9 s. Without `needle`: 1.69 s to 26.6 s. As `(?:...)?needle` under --engine=vm: 1.52 s to 41.3 s. Single runs.
- Attempts counted with the trace builds: `size-term-trial` 15, `drop-handoff` 1, `drop-islands` 1, `refuse` 1, that is 3 ladder runs of 7 = 21 VM attempts, plus the sel1 rows. Each costs a whole front end and up to 131,072 nodes. The table's bound (`fit_attempt_bound`) allows 5 ladder runs, 35.
- Two parts are certain waste. (a) `size_same_nodes_can_help` returns true for any program with a counter, but its own comment's reason (a smaller K failed on BYTES) is false when every rung stopped at the NODE limit; `drop-handoff` then buys 7 attempts that must fail. (b) when every rung failed, the FINAL attempt re-emits the default K, already known to stop.
- Effort small: keep one flag, "some rung of this ladder run failed on bytes", and test it in place of the counter bit. A stopped attempt still always runs its ladder, so the ruling stands; the consequence it did not name is the repeated runs after it.
- At the DEFAULT limits there is no such loss: the ladder already ran at BASE. `C` x 500/1000/2000: 2.02 / 3.38 / 4.06 s against 1.78 / 2.46 / 4.23 s (minima of 3).

### GROWTH-5 CONFIRMED, severity doc: "at up to 2.4 GB" (limits.md 8.1p5, K196's text) is not a maximum
- `nest('a|b','{41}',6)` with both limits at 4e9: SUBJECT 2,562 MB (BASE 4,097 MB). And "bounded by the node limit alone" is false for islands (GROWTH-1), at default limits too. Fix the sentences, or fix GROWTH-1 and re-measure.

### GROWTH-6 CONFIRMED, severity speed, pre-existing: a chain or cycle of n calls costs n squared CPU before the refusal
- `(?(DEFINE)(b(?2))(b(?3))...(zz|y))(?1)`, n=1000/2000/4000/8000: SUBJECT 0.30 / 1.06 / 4.81 / 19.5 s (ratio about 4). BASE 0.28 / 1.06 / 4.05 / 18.3 s. n=16,000 (164,908 bytes) took 95 s at BASE; n=32,000 passed the 120 s wall at BASE. A cycle: 0.30 / 1.08 / 4.40 s. Memory stays linear (9 MB at 4,000).
- perf at n=4000, both trees: `first_eval`, `fst_leaf` (opt/possessify.c:737), `cc_widen`, `cc_join`: the first-set fold. It runs before the first stop. I found no K entry that names it for call chains. Class: K198 (work no limit sees).
- The subject's own new walk, `vm_build_region_saves` going on in count-only mode (emit_vm.c:8223) where BASE stopped at the first excess, is n squared in the code (one `vm_reach` a region), but the time difference is inside the noise here.

### General form (GEN-1)
The stop is the general mechanism for ONE stage, the text of the VM program. Stages that build first and refuse later: island analysis (GROWTH-1), the first-set fold (GROWTH-6), and K197 and K198 (open, the entry says so). An arena byte budget per attempt, which K197's fix shape names, would bound the memory of all of them; trigger: the next memory finding of this class, or GROWTH-1 if the scope fix is refused. Of 9 `"pattern too large` sites in src, 3 carry the size label (compile.c:103, 118, 155). Of the other 6, one is the DFA overflow's own (dfa.c:355), two are the pattern's own text (compile.c:173, 178: no K helps), one is the splice count, one is the per-repeat copies limit (emit_vm.c:11010: I found no way a smaller K changes it at K <= 8), and one should be a size refusal (GROWTH-3).

## PROBED-AND-HELD
- About 250 compiles, both trees, no NEW-REFUSE seen. Largest pattern: 440,006 bytes completed, 483,908 at BASE only (wall). Answers were not checked here.
- Held, SUBJECT peak: nested `{41}` over `a|b`, d = 3/6/12/24: 143 / 41 / 43 / 17 MB; rings of 60 to 480 calls at most 9 MB; optional nest d = 2 to 8 at most 128 MB, 0.91 s; `{15}` nests d = 4 to 12: 23 MB, 0.09 s (BASE refused or over 4 GB); chains of 50 to 3,200 calls at most 15 MB.
- No slowdown beyond noise at default limits (file or argv route, n doubled): `(?:a|bc)` sequences, captured literal alternations (400 to 3,200), lookahead sequences (1,000 to 4,000), lookarounds inside `{12}` (250 to 1,000), optional literal sequences (2,000 to 8,000), class sequences (2,000, 4,000). Largest adverse pairs, minima of 3: 2.80 to 3.33 s (lookarounds inside `{12}`, n=1000) and 1.99 to 2.22 s (literals, n=8000), on a box at load 10; smaller n of the same families went the other way.
- Stops were reached in most families; the class sequences and the small literal cases were refused by the finished check or accepted.
- NOT probed: --emit-ir listing memory, the compound shell, `.rxt` composition, 5 ladder runs on one compile (3 seen).

## End
CRITIC COMPLETE
