# sweep findings

## Findings

(Stub compilers, logs and scripts: R/sweep/w/. Lines are the subject tree's.)

### SWEEP-1 CONFIRMED: a compiler that CRASHES on a proof question leaves test-factproof green
severity: answer (a check that hides a crash); effort: small; blast radius: tests/factproof only
where: tests/factproof/fact_proof.py:49 (ask1), :211 (one), :245-248 (main), :235 (reason)
input: w/crash3.sh = pcrec, but SIGSEGV on every question whose pattern holds `foobar` and `&`.
command: `PCREC=w/crash3.sh FACTS_PCREC=S/build/pcrec JOBS=2 bash S/tests/factproof/run_fact_proof.sh`
observed: rc=0, `checks failed: 0`, no line on stderr; 10 patterns moved into "`&` refuses something else" (141 -> 151).
  With more patterns hit (w/crash1.sh, w/crash2.sh) it is red, but only by floors, which say "pcrec states less"; no line says a compiler died.
expected: red, naming the pattern and the signal. The tree's rule (K187): only pcrec's own refusal drops a cell, a kill or crash raises.
cause: every nonzero exit is a refusal. At :211 a crash while stating the facts reads "the pattern itself is refused" (by reading, same shape).
smallest fix: judge both exits with emit_sweep.compile_verdict (already loaded through startset_lib) and make 'failure' a FAIL line.

### SWEEP-2 CONFIRMED: "a refusal reason with no line there is red" can hardly ever fire
severity: maintenance; effort: small; blast radius: tests/factproof
where: fact_proof.py:231-235, :270-271, floors.tsv `reason` lines, header :13-14
observed: reason() sends every unlisted `refused` text to "`&` refuses something else", which IS a line of floors.tsv. So a new refusal of `&`
  is a known reason. The only reason text the code can produce that the table lacks is "a plain `&` or `~` this reader does not escape". The
  numbers in the lines are compared with nothing. SWEEP-1's crash went through this door.
what the catch-all holds today (w/other.py): 133 `(*VERB) not recognized or malformed`, 6 missing `)`, 2 nested too deeply. The 133 are one
  cause: the question is wrapped as `^(?:(?:(*UCP)..)&..)`, which moves a leading verb off the pattern's start. Nobody was told.
also: a refusal at CLAIM level (the `refused` column, 0 for all six kinds today) is counted and never red.
smallest fix: choose one. (a) drop the catch-all: an unmatched refusal keeps its own text, so it is red; name the verb reason; red if any claim is
  `refused`. (b) delete the check: 11 `reason` lines, :270-271, the pin branch :259; the floors on proved counts stay.

### SWEEP-3 CONFIRMED: a crash in the sweep's feature probe downgrades all 83 `&` rows to `all`, and the sweep only logs it
severity: answer (the sweep silently compares the wrong programs, the very state this change removes); effort: tiny; blast radius: emit_sweep.py
where: scripts/emit_sweep.py:1361-1362 (with_known_features)
input: w/crashprobe.sh = pcrec, but SIGSEGV whenever `bool-ops` is in its arguments, as the WORKING side; corpus w/mini (mixed + pages.rxt)
observed: "rows compiled with their own features: 0; 83 more under `all` alone ..: a side does not know all,bool-ops"; then 116/116 both_ok,
  0 asymmetric, no failed cell. (That run's rc=1 is the small corpus's reach floors and nothing else.)
expected: a failed cell or an exit. Any nonzero exit of the probe reads as "does not know the module".
smallest fix, which also deletes the probe compile: ask the listing the script already reads, which raises on a failure:
  `unknown = {f for f in lists for b in bins if not by_name_modules(b, timeout) & set(f.split(','))}`

### SWEEP-4 CONFIRMED: two-compiler scripts outside emit_sweep.py do not get the "older reference" treatment
severity: maintenance; effort: tiny; blast radius: tests/memfn/span_vector_identity.py, tests/memfn/stamp_mover_census.py
where: span_vector_identity.py:206-208 and :326; stamp_mover_census.py:165 and :194-196 (by reading)
observed: with a reference that refuses `bool-ops` (w/oldref.sh), span_vector_identity's one() reports 81 of the 83 own-feature rows as
  not the reference's (w/old.py). On BASE these rows compiled under `all` on both sides. stamp_mover_census would count them ASYMMETRIC.
when: only for a reference from before 2026-12-22 (e3619ec86). Both are delivery steps whose reference is normally the parent, so low urgency.
smallest fix: pass the rows through es.with_known_features(rows, (ref, bin), timeout) in both.

### SWEEP-5 CONFIRMED (design, for the ruling): most corpus readers still compile the set's `&` rows as plain characters
severity: design; effort: medium if wanted; blast radius: those scripts and their pins
observed: 15 test/kit scripts take enumerate_corpus and hard-code `--features all` (grep): g1_span_vector, simd_guarded_check, simd_floor_check,
  reach_equal, rank_check, libc_census, check_admitted, check_lever, landing_census, match_here, lever_mover_check, lever_ierr_census,
  opt_werror_sweep, cards.py; memgate passes "all" by hand. The d3 pins moved by 88 rows and say so ("`&` read as a character here").
  Not a regression: BASE did the same with pages.rxt. But the owner asked for `&` "in example patterns that we use to test optimizations",
  and docs/testing.md's list of readers does not say that these see no `&`.
smallest fix: one sentence in docs/testing.md / tests/mixed/CLAUDE.md. Converting a script is `es.features_of(p)` in place of 'all' plus a re-pin.

### SWEEP-6 CONFIRMED: what can be deleted
severity: maintenance; effort: small
| what | lines | what is lost |
|---|---|---|
| mixed_check.py:132 (`--list` prints other kinds than it filters by): both sides are M.kinds of the same arguments | 1, and 94 serial compiles (0.25 s) | nothing but a fault in the print itself |
| floors.tsv columns `corpus` and `axis`, and their entries in `options`: a kind there is recomputed by M.kinds from the listing, never seen in the reader. Once "N of 94 rows reach it" holds they are a function of the list column's rows and the options | about 4 of code, 70 cells | a floor on route kinds under the reader's options (`list` and `corpus` differ in 4 kinds only: engine-vm, groups-moving-dfa, search-landmark, search-plain). The arrival checks, which S6052 and S6053 trip, stay |
| FACTS_PCREC (fact_proof.py:23,34,210,261, run_fact_proof.sh): no caller in the tree; S6054 and S6055 plant one compiler for both roles | about 3 | the by-hand way to judge a planted compiler with a clean one |
| fact_proof.py:125-143 groups(): its own bracket stack beside M.close_of and M.class_end | about 6 | nothing: w/groups.py's shorter form differs on 13 of 8,788 patterns; the 8 printed are syntax errors pcrec refuses |
| `reason` lines and their check | 14 | see SWEEP-2 |
Second mechanism: ask/ask1/shortest (fact_proof.py:43-74) repeat docs/dev/lanes/interuse_evidence/ask.py, the tool the method paper tells people
to run. The copies already differ: ask.py stops when a question is refused, fact_proof's `has` reads a refusal as "no", so a too-large question
bends the search (SUSPECTED: would print a text that is not shortest or does not match; no such case met). Keep one, in tests/, and point the paper at it.

### SWEEP-7 CONFIRMED: density that hides a verdict
severity: maintenance; effort: tiny
fact_proof.py:49 puts "any nonzero exit is a refusal" and the message surgery on one line, and :245 then tells refusals apart by the first LETTER of that
string (`a[0] == 'r'`, `a[0] == 'c'`), :247 cuts it by a counted offset (`a[16:]`). That is where SWEEP-1 sits. Returning (verdict, text) removes all three.

## PROBED-AND-HELD

- Population: BASE 9,633 rows / 7,386 distinct, SUBJECT 9,727 / 7,474; 83 own-feature rows (61 mixed, 22 pages.rxt), all `all,bool-ops`. No pattern
  stands both with and without its features, so nothing is double-counted or merged; __eq__/__hash__ guard a case the corpus does not hold today.
- BASE and SUBJECT sweeps on w/mini (116 rows + 2 of a --patterns-file): same population in every stream. c-default 118 -> 116 compiled, c-vm and
  emit-ir-vm 118 -> 37 (the VM refuses `&`, on both sides), facts 118 -> 113; the emit-ir-auto and stderr streams 118. 0 movers, 0 asymmetric.
- A reference that does not know the module: said in the log, all 83 rows under `all` on both sides, 0 asymmetric.
- --patterns-file rows stay plain `all` on both trees. The file cannot name features, so a mover among `&` rows cannot be replayed from one.
- OwnFeatures cannot be unpickled (TypeError); no user of emit_sweep has a process pool or pickle, so harmless.
- scripts/tests/emit_sweep.py.test on the subject: 49 passed, 0 failed.
- Parallel = serial: coordrun JOBS=4 and JOBS=1 stdout equal for both suites. My failing runs at JOBS=1 and 2:
  false widths over tests/shown/ (44 FAIL lines, stdout and stderr identical); mixed with a crash (identical); mixed with a wrong answer: stderr
  differs in one line only, the harness's own `parallel: 5 of 5 file workers reported`.
- A hang: fact_proof stops after its fixed 120 s with a traceback that names the command, rc=1, no trailer (ONLY=tests/mixed/). A crash in mixed: rc=1,
  traceback naming the pattern and signal 11.
- Pool: os.sched_getaffinity in both. Cost (coordinator): mixed 12 s at 4 jobs, 28 s at 1; factproof 25 s at 4, small beside `make test`.

Not done: no source plants, no full-corpus sweep, --extra and the arms/data-census families judged by reading only.
Budget note: emit_sweep.py.test ran its default pool (up to 6 sweeps x 4 jobs, 15:41:34 to 15:43:47), over the 2-process limit.
Timings taken by others then may be off. My first run (JOBS=2, from about 15:37:10) also began before SETUP DONE, so the
coordinator's 100 s for factproof at JOBS=1 may read high.

## End

CRITIC COMPLETE
