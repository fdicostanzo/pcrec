# timing

## Findings

### TIMING-1 (CONFIRMED; design; effort S; blast: the population R-4 asked for) -- the corpus-mover census omits the groups-off x -i arms
`movers.py` ARMS = byte, utf8, ncbyte, ncutf8, icbyte, icutf8: no `--no-captures -i` (byte or utf8) arm. So pop.tsv's
"EVERY corpus mover of the per-arm census" (rule l.25) is every mover of SIX of the EIGHT arms. Three of the 14 themselves are
groups-off -i movers (units14.tsv J07a3295ff, J38fc82ad1, J390d3cd64: set nocap, icase 1). Repro (6 compiles):
`kit/run.sh subject|deny DIR --features all -p rx --no-captures -i --pattern '(?<=\w)\s*?a'` (also `(?:a+)+b`, `(a|\b)+(?1)b`):
subject holds the rotated line once, deny differs -- movers, of an arm movers.py never enumerates. R-4: "the rule's
population covers the -i movers". Expected: movers.py adds ('ncicbyte','nocap','byte',1),('ncicutf8','nocap','utf8',1) and
pop.tsv is re-made before the freeze (or the rule states the omission). The corpus groups-off -i movers beyond the 3 are
uncounted (SUSPECTED tens; ~30k compiles to count, over budget). The coordinator's identity sweep arms list
(no-captures x2) may also lack nc -i; not mine to judge. rule l.25, movers.py:10.

### TIMING-2 (CONFIRMED; design/doc; effort S; blast: freeze Open item 1) -- the FRESH draw is not reproducible at the subject (or freeze) commit
gen_pop.py's UNSEEN filter is `git -C REPO grep -F HEAD` excluding ONLY the output file's own path. At 02ea6bf6a every kept
fresh pattern is now in OTHER tracked files the lane committed (units_fresh.tsv, time/pop.tsv, answers.mac.tsv,
jumps_fresh.mac.tsv). Repro: for each fresh.tsv row, `git -C REVIEW grep -F -l -e PAT HEAD -- . ':!docs/dev/lanes/r70_evidence/fresh.tsv'`:
F824392bfaf, Fa190e9e742, F199edac41a ... hit those four files (backslash rows hit under the doubled form gen_pop also tries).
So re-running `gen_pop.py PCREC <review tree> fresh.tsv` rejects them all and draws a DIFFERENT population; the rule's Open
item 1 ("gen_pop.py and movers.py are deterministic", re-make against the frozen build) is false as worded, and no file
names the REPO commit the draw ran against (the only way to reproduce: REPO = a checkout at that commit). Also R-4 says
"by hash": the draw is a seeded Mersenne-Twister walk (random.Random(SEED)), deterministic, ids hashed -- acceptable but not
what the rule's l.23 "seed" vs R-4 "hash" wording makes explicit. Fix: name the draw commit in the rule/fresh.tsv header, or
exclude `docs/dev/lanes/r70_evidence/` in seen(); rule Open 1 says "re-made" only under that condition. gen_pop.py:41.

### TIMING-3 (CONFIRMED; design -- the job cannot run as queued; effort S; blast: both legs, tonight's slot) -- the job finds its tree, its leg and its compiler from `$0`, and boxqueue runs a COPY
r70time-gcc.job l.9-10: `H=$(cd "$(dirname "$0")" ...)`, `T=$H/../../../../..`, `LEG=$(basename "$0" .job)`. scripts/boxqueue
`add` copies the script to `$Q/.incoming/NAME.PID` and runs THAT with --dry-run (l.1047-1048), and runs the job as
`$Q/running/NAME/job` (l.562, l.1266). Repro (no queue touched): copy the job to `timing/q/.incoming/50-kit-r70time-clang.123`
and `timing/q/running/50-kit-r70time-gcc/job`, run each `--dry-run` under `bash -x`: LEG=CC=`50-kit-r70time-clang.123` resp.
`job`; T=`/var/tmp/pcrec-claude` resp. `/var/tmp/pcrec-claude/scratch`; checks() says "the rule is not FROZEN" (head of a
missing file). So `boxqueue add` REFUSES both legs (the dry-run fails); were that bypassed, `--ready` calls
`$T/scripts/loadshame` (missing -> rc 127 -> "box not quiet", exit 75 forever) and the leg dir/CC would be `job`. The clang
symlink is moot: cp follows it, so its name never reaches the job. loopstep's jobs (the model) hard-code M=/home/pcrec/...
absolute paths for exactly this reason. The rule's l.92 "one file; the leg is its name" is not a mechanism the queue keeps.
Expected: absolute tree path pinned in the job (as loopstep), and LEG from a literal per file (two files, or `BQ_JOB`).
Note: R-5's Mac `--dry-run` claim could not have exercised the queue path; the selftest does not touch the shell at all.

### TIMING-4 (CONFIRMED; answer-of-the-verdict; effort S; blast: every judged cell) -- completeness is read from keys PRESENT, never from pop.tsv x texts x arms
r70t_read.py read_leg() takes rows from whatever `*/args.json` exist (l.29-34) and cells from whatever times.tsv lines
exist; cell() returns None (DROPPED, l.47, l.70) when an arm has no figures or the arms' layout counts differ; `rows %d` is
printed, never compared to 314; pop.tsv is never opened. Drill (`timing/scripts/drill.py`, constructed legs):
`missing_row` (1 of 2 rows removed) -> HOLDS; `lossy_cell_tn_missing1` (a cell losing 0.5 c/B = 50 %, ONE tn layout line
deleted) -> the cell vanishes, `cells 1`, HOLDS; `lossy_cell_all_tn_gone` -> HOLDS. Expected: STOP naming the missing
(row, text, arm, layout) keys, the expected set = pop.tsv rows x the texts text_set() gives that row (fill/words) x
{ta,tb,tn} x 16. The rule l.29 "No row leaves the list and no cell is excluded" and l.83 "a leg dir with no times" are
not enforced below the whole-leg level. (The job's build rc does stop a leg whose build failed a row, but the reader is
the gate the rule names and the r429 lesson is exactly this.) Also cell() pairs arms by POSITION in the sorted layout list
(l.46-48): a layout missing in one arm and another in a second shifts the 4 groups silently.

### TIMING-5 (CONFIRMED; design/doc; effort S-M; blast: mark 1) -- "3 of 4 placement groups" WEAKENS R-70's DONE WHEN while the rule calls the LOSS "word for word"
Rule l.66-68 / reader l.53: a cell over its noise AND 0.10 AND 5 % at the median, holding in only 2 groups, is `placement`,
and the gcc verdict counts only LOSS (reader l.81). Drill `loss_2_of_4`: tn 1.275 vs ta 1.000 (27.5 %, noise 0), groups
1.5/1.5/1.05/1.05 -> `placement`, VERDICT gcc HOLDS. DONE WHEN: "no cell loses more than its program's own noise AND 0.10
cycles a byte AND 5 % on gcc" -- that cell does. The clause is loopstep_rule.md l.32's (a precedent main has seen), and the
noise definition (max |B-B2| over the 4 groups, l.64-65) is loopstep l.29's "Noise of a program on a text", which is the
referent of R-70's "its program's own noise" -- that part I HOLD. But the 3-of-4 clause is an added exemption not in the
request, and the rule states the opposite ("word for word", l.66; mark 1 quotes DONE WHEN, l.71). Expected: either a gcc
`placement` cell FAILS mark 1 (DONE WHEN literally), or the rule says plainly "this adds loopstep's 3-of-4 clause, which
can HOLD a cell DONE WHEN alone would fail" and the kit/main accept it at the freeze.

### TIMING-6 (CONFIRMED; design; effort S; blast: mark 1 / re-run policy) -- VOID outranks a LOSS in the reader; the rule says "A FAIL is never re-run" and never states the precedence
Reader l.80-82: `if void: VOID elif LOSS: FAILS`. Drill `gcc_loss_plus_void`: a 50 % LOSS on `prose` (not void) plus a
VOID on `none` -> `VERDICT r70 gcc VOID` -> the rule re-runs the whole gcc leg and does not pool the first file (l.80) -- a
seen LOSS is discarded and retried. The rule's l.79-81 says VOID "VOIDs the verdict" AND "A FAIL is never re-run"; with
both present these conflict and neither text nor code says which wins on a NON-void text. STOP-before-VOID: the code
(read_leg first; drill `stop_and_void`: void_layouts 1 + a 10 % null -> STOP) matches the rule's listing but the rule does
not state the order either. Expected: the rule states STOP > FAIL-on-a-non-void-text > VOID (or main's chosen order) and
the reader implements that sentence.

### TIMING-7 (CONFIRMED; design; effort S; blast: DONE WHEN clause 2) -- a STOP or VOID clang leg leaves the closing line HOLDS (exit 0), with no clang losses listed
Reader l.84-87 / exit l.129: the closing line and rc come from the gcc leg only. Drill `clang_stop_gcc_ok` (clang leg
bad 2) -> closing `VERDICT r70 gcc HOLDS`, rc 0; `void_clang_only` -> HOLDS. The selftest cases `nolegs` and `differ`
ASSERT this (want gcc HOLDS, l.114-115). DONE WHEN's second mark is "the clang losses listed": a STOPped clang leg lists
none, so DONE WHEN is unmet while the job reads HOLDS. Also the `differ` check is ORDER-dependent (l.67-69): drill
`differ_gcc_first` -> clang STOP, gcc HOLDS; `differ_clang_first` (same dirs reversed) -> gcc STOP. Legs whose shared
fields differ cannot both be the population; the rule (l.83) names no leg. Expected: closing line STOP (or "HOLDS,
clang unlisted: STOP clang") when any leg STOPs; differ STOPs every leg regardless of argv order.

### TIMING-8 (CONFIRMED; speed-of-verdict, low; effort XS) -- a loss exactly AT the 0.10 / 5 % bar counts as a LOSS (float)
`bars()` l.51 uses strict `>` (right for "loses more than"), but on doubles: drill `at_0.10` ta 1.000 tn 1.100 ->
1.1-1.0 = 0.10000000000000009 > 0.10 -> LOSS, FAILS 1; `at_5pct` ta 4.0 tn 4.2 -> LOSS. DONE WHEN "more than" says these
are not losses. Harsher than the request, never weaker; real figures (%.3f cycles / bytes) rarely land exactly on a bar.
Fix: compare with a 1e-9 margin, or round to the printed 3 decimals. The noise comparison (drill `at_noise`, tn-ta == noise
0.3) happens to fall the right way (UNDECIDED), by the same float luck.

### TIMING-9 (CONFIRMED; test-coverage; effort S; blast: the reader's gate) -- the selftest's stub is one constant per arm, so noise, groups, boundaries and missing keys are never exercised; its BAD case is a state the real job never reaches
Ran `python3 -I r70t_read.py --selftest timing/st` (writes only under DIR: texts3 -> DIR/t, build/stubtime -> DIR/<case>/{gcc-16,clang};
56 pcrec compiles): 7 of 7 ok, both leg dirs built and timed by the REAL writer (census ok, check.txt real, times.tsv 4
layouts x 9 texts x 3 arms) -- that part HOLDS. But R70T_STUB gives every layout and text the same figure per arm, so
noise is 0 in every case, all 4 groups are equal, and no case can reach `placement`, UNDECIDED, a bar boundary, or a
missing cell/row (TIMING-4, -5, -8 all pass the selftest). The `bad` case appends BAD to check.txt AFTER stubtime; in a
real leg a BAD makes build return not-ok and the job exits before `time`, so the reader sees "no times.tsv" (STOP that
names the wrong cause, against the rule l.84 "A STOP line names its cause"). And `nolegs`/`differ` assert gcc HOLDS
(TIMING-7). Expected: R70T_STUB accepting per-(arm, layout, text) figures, plus cases for 2-of-4, at-bar, a deleted row,
a deleted cell line, loss+VOID, and differ with argv reversed.

### TIMING-10 (CONFIRMED; maintenance, low; effort XS) -- the job shell's FROZEN test and s256 fallback do not do what they say
(a) `head -1 "$RULE" | grep -q FROZEN` (l.18) passes a first line reading "... NOT FROZEN" or "UNFROZEN": `printf '# r70time
(DRAFT, NOT FROZEN)' | head -1 | grep -q FROZEN` -> true. The draft's line 3 already says "NOT FROZEN"; a kit edit moving it
to line 1 would pass. The RULE_SHA pin (l.19) is the real gate, so no wrong run follows; use `grep -q '^\*\*FROZEN'`
or a whole-line token. (b) `s256() { sha256sum .. | cut .. || shasum .. }` (l.16): the pipeline's status is cut's (no
pipefail), so the shasum fallback never runs; with no sha256sum it returns "" and the sha checks refuse. Linux and this Mac
(/sbin/sha256sum) both have it, so harmless today.

## PROBED-AND-HELD
- Each arm called DIRECTLY: drv2.c (loopstep direct()) gives each arm its own noinline ta_/tb_/tn_ {ts,te,th} wrapper that
  calls P##_search by a direct call; the only indirect call is the per-unit dispatch TT[a][kind] (one per pass, distinct
  targets per arm), which is loopstep amendment 1's design. r70t driver() patches only the cycle read and the stub.
- Timed = answer-checked: check mode tests each arm's A[a].s/.m/.x against libpcre2 and then compares unit() sums (the
  same TT wrappers the time mode calls) across arms; same .o files in every layout; check runs on x0.
- Census: whole-line regex (^...$, re.M), N must hold the rotated line exactly once, B == N-with-plain under B's prefix;
  gen_pop uses whole-line list equality. No substring/prefix allowlist anywhere in writer, reader or gen_pop (the STUB's
  strstr on arm names "ta"/"tb"/"tn" cannot collide; `'BAD' in check.txt` cannot be hit by a text name).
- Bars strict `>` = "more than" (modulo TIMING-8); noise = max over 4 groups |med ta - med tb| = loopstep l.29, the
  referent of "its program's own noise"; UNDECIDED (within noise) correctly not a loss.
- VOID formula (95th pct of |log tb/ta| > log 1.03) matches rule l.79 in code l.73. STOP set (bad, void layouts, census,
  BAD) read before VOID, as listed.
- Population: pop.tsv sha256 0a017a45...c44 = the rule's pin; 314 rows = 14 + 64 + 64 + 172 (by src: corpus byte 1, utf8 2,
  ncbyte 5, ncutf8 4, icbyte 100, icutf8 60 after the 11 merges into the 14); all 14 of units14.tsv present once each, src
  `14`; 51 rows no words, 0 no fill, as stated. (Doc nit: rule l.25's per-arm counts 5/4/8/5/101/60 are of the 183
  movers.tsv rows, not the 172 pop rows the line heads.) The fresh draw is a seeded deterministic PRNG walk with
  hashed ids, unseen-filtered by `git grep -F` of the pattern and its backslash-doubled form, and excludes the 14.
- Leg minutes: 645 s / 314 rows = 2.05 s a row-leg on the Mac; loopstep 230 units x 2 legs in 600 s = 1.3 s; 314 x 1.3 = 408 s
  ~7 min, consistent; declared est 1200 / cap 3600 a leg is conservative.
- --ready: /proc/loadavg integer < 1 and loadshame --present (exit 0 = none present, per its header l.38-39) -- correct on
  Linux, given a correct $T (TIMING-3). CC=gcc on the Linux dev box is gcc 15.2 (docs/testing.md l.2707, l.4940); leg.txt
  records `--version` but the reader never checks it (no finding: the box is fixed).
- R70T_STUB refused both by the job's checks() and by timeit() for a real/wall tag.
- Probe sizes: drill 14 constructed leg sets (1-2 rows, 2 texts, 16 layouts); selftest 7 cases x 2 legs x 1 row;
  pcrec compiles used: 6 (TIMING-1) + 56 (selftest) = 62 of 600.

## End
CRITIC COMPLETE
