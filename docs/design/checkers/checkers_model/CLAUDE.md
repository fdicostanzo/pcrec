# docs/design/checkers/checkers_model/ — literal model of checkers.md Part 3 (evidence, not built code)

The rules of `../checkers.md` Part 3 (the checker product, the obligation tables, priming, the reverse
pass) executed literally in Python and compared against libpcre2 10.46. Written by r126's SIMULATE critic;
extended by lane graphdesign2 for rev 1 (see `gfmodel.py`'s header) and by lane graphdesign3 for rev 2 (`gfmin.py`). Never built or run by `make`.

## Files

- `gfmodel.py` — the model (parser, Thompson NFA, minimized checker DFAs, forward pruning machine,
  prune-off reverse machine, `model_search`). Readings are `Opts` parameters.
- `run.py` — exhaustive pool driver: `BORACLE=<path> python3 -I run.py POOL MAXLEN k=v ...`.
- `one.py` — one case: `python3 -I one.py PAT SUBJ FROM k=v ...`.
- `cnt1.py` — forward state counts under the literal, rev 1 and no-subsumption rules.
- `gfmin.py` — rev 2: imports `gfmodel.py` unchanged, interns the forward and the joint ADMIT+RESOLVE reverse
  machines into explicit DFAs, Moore-minimizes them (the twin a labelled transition `SW`) and answers from the
  minimized tables only; plants `twin=rep`, `switch=all`, `fkey=truth`; `count=1` for growth sweeps.
  `BORACLE=<path> python3 -I gfmin.py POOL MAXLEN k=v ...` (header lists the options).
- `seeds.py` — rev 3 (adopted from r133's SEEDS critic, lane graphdesign4): drives the machine-entry sites the
  pool drivers never reach: `site=adfa` (match-here, `PCRE2_ANCHORED`), `site=nedfa` (find-all retry,
  `ANCHORED|NOTEMPTY_ATSTART`), `site=search` (+ rev 3's `cover=`/`revend=` decline forms), `site=whole`
  (`(?:P)\z`, `ANCHORED|ENDANCHORED`); plants `ne=zero`, `deadgate=s0`, `cover=plant|primed`,
  `revend=plant|primed`, `whole=post` (header lists them). `gen=exh` every from, or `gen=rand n= len= seed=`.
  `BORACLE2=<path> python3 -I -B seeds.py POOL site=.. k=v ...` plus gfmodel's rule options.
- `proj.py` — rev 3 (adopted unchanged from r133's SEEDS critic): 3.2 item 4's projection and 3.6's priming rows
  built literally at the three PRIME sites; `BORACLE2=<path> python3 -I -B proj.py POOL site=.. proj=exact|off1|noany`.
- `cnt3.py` — rev 3 (adopted from r133's BOUNDS critic's `cnt.py`): BUILT (pre-minimization) and minimized state counts,
  priming rows and charged entries; `python3 -I -B cnt3.py fwd|rev|both [switch=tent|all] PAT...` (3.11's [P] figures).
- `predmodel.py` — rev 4 (adopted from r136's `design_rev3.py`, lane graphdesign5): the PREDICATE-level model (a thread
  simulation of the text's `&`/`~` SPAN rules against pgraph, `docs/dev/lanes/predgraph1_evidence/pgraph.py`); arms in
  the environment (`PEEK_MODE`, `PEEK_LIFE`, `PEEK_READ`, `RES_MODE`, ...); `PEEK_LIFE=scope` is rev 4's K1 rule, `keep`
  its plant; since r137 J1/J2 (lane gfu1) the innermost span claims a host `^` and the defaults ARE rev 4's rule
  (`member`/`scope`). Drivers `pred_hostcaret.py` (96 host-`^` programs: 90 + r137's 6 nested/sequential),
  `pred_peeklife.py` (state counts), `pred_witnesses.py` (r125/r130/r134/r136 witnesses), each ending on one `VERDICT`
  line (r137 J3): `PTREE=<tree> python3 -I -B pred_<x>.py`; outputs `out/u1/`.
- `boracle2.c` — `boracle.c` plus option letters (A anchored, N notempty-at-start, E end-anchored); build it into
  your scratch dir like `boracle.c`, never here. Rev 3's runs: the `BORACLE2`/`BORACLE` env vars point at them.
- `boracle.c` — the batch libpcre2 oracle; build it into your scratch dir
  (`gcc -O1 -o $PCREC_TMPDIR/scratch/<lane>/boracle boracle.c -lpcre2-8`), never here.
- `*.txt` — the pattern pools (r126's: all1 named+constructed, wide, all2 the 97-pattern pool, rand1
  gen.py seed 7, unb unbounded bodies; rev 2's: a1 r129 REVSIM's 7 twin witnesses, growth the RESOLVE
  growth families for `count=1`; rev 3's: w1 r133's SEEDS-1 witnesses, long r133's long-reach pool, w_seeds2,
  w_whole, w_sites the rev 3 fix witnesses).
- `out/` — the runs checkers.md rev 1 cites (option sets in each file's TOTAL line) and rev 2's (`*_rev2.out`,
  `*_plant_*.out`, `a1_unminimized.out`, `growth_switch_*.out`; commands in rev 2's REVISION 2 block); `out/rev3/` rev 3's (`rev3_*` the fixed rules
  at every site, `plant_*`/`premise_*` the plants and premise runs, `fix_*`/`witness_*` the witness pools,
  `m1_*` r134's own model under its `PEEK_MODE` arms, `ctl_gfmin_*` the gfmodel-patch control, `bounds6_sep.out` the switch-plant counts; commands in
  checkers.md's REVISION 3 block); `out/rev4/` rev 4's (`premise_k1_*`, `rev4_k1_*` the predicate model's K1 runs,
  `rerun_rev3_m3_1.cmp` the byte-identity of rev 3's M3-1 re-run; commands in the REVISION 4 block).
- `span/` — the exact-span row (`../span_row.md`; lanes u7design, u7rev, u7rev2, u7rev3, 2026-12-21). `run_all.sh OUTDIR [JOBS]` reproduces rev 2's evidence and
  exits 1 on a mismatch or a silent plant.
  - `spanmodel.py`: the definition, the machine and the libpcre2 callout arm; `PLANT=` values in its source. The first two share an author: only libpcre2 is independent.
  - `run_span.py named|pins|flat|core|ctx|anch|loop|nest|nl|call|split [JOBS]` (`P2=0` skips libpcre2), `count_span.py` (state counts, small alphabet).
  - `cells.py`: the same machine over pcrec's byte classes; `stacks`, `calib PCREC`, `check|census census_family.txt` (FROZEN; run: `out/rev3/`), `tally FILE`, `programs census_programs.tsv` (the
    census's reach list: verdict, refusal row, package pattern, printed answer).
  - `r266/`: review r266's instruments as their critics wrote them (paths in `extract.py`/`trial.py` became arguments): `my.py`/`my2.py` + `fuzz*.py`
    (a second machine; `my2.py` holds anchors as span members), `opt.py` (needs `studies/andspike`), the census trial, the C prototype (`proto_*`, diffs of nfa.c/dfa.c).
  - `out/named.txt`, `out/runs.txt` rev 0's runs; `out/rev1/` rev 1's; `out/rev2/` rev 2's (current for the model); `out/rev3/` the census: size half (`calib`, `census`, `tally`) and `programs`.
- `restart_theory.md` — lane rstheory (2026-12-09): when a DFA scan restart (a NEXT row's skip and reseed, the entry
  handoff, 3d-B/3d-D) keeps the answer: the model (a state is its residual; `s0` = the empty-past search of the rest),
  the theorem (exact per subject: true and empty-past searches from the restart point end alike), the compile-time
  predicate (ADMIT, the machine fact EN), the known defects as clause violations, and the bounded check's counts.
- `restart/` — its instruments: `rsoracle.c` (libpcre2 side; build into your scratch dir, never here), `rscheck.py`
  (reads pcrec's emitted forward tables, applies every restart, three verdicts), `rsgen.py` (the population),
  `rsrun.py` (pool driver, `JOBS=1` the serial control), `rssum.py` (the summary, order-free), `rsmin.py` (minimality of the emitted forward and priming tables, R-1;
  args: restart dir, scratch dir holding sweep7.out and bin/); `out/` the run's summaries (rev 0 and rev 1, the control pair).
  `RSBIN=<dir with pcrec, pcrec-harness, rsoracle> RSWORK=<scratch> python3 -I restart/rsrun.py POOL N JOBS OUT`.
  Rev 2 (lane rsrev2, r202): rssum.py EXITS 1 on a red condition (`--plants GATE_OUT THM_OUT` adds the plant
  controls; rscheck reads `RSPLANT`/`RSGATE`); `rsmut.py` (the verdict's failing direction: mutants C3/T7/G1/A1 must go
  red); `rsexec.py` + `rsexec_drv.c` + `rsexec_oracle.c` (the executed-C verdict, four configurations; build the
  oracle into scratch, never here; `RSEXEC_CTLPAT` is its control); `rssites.py TREE` (the grep-generated site census,
  exits 1 on an unmapped row or stale anchor); `out/rev2/` rev 2's outputs (written by job `300-main-rsrev2-check`).

## Rules

- Keep the critic's rules as written; add readings as new `Opts` members, never change a default.
- Outputs are evidence for one revision; a later revision re-runs and writes new files.
