# COMMON brief — critic round r129 "graphform2" (DESIGN mode, RE-CHECK of rev 1)

You are one READ-ONLY critic in an adversarial design review. Read this whole file first, then your one question in your own prompt. Round dir: `RD=/var/tmp/pcrec-pcrec/scratch/crit-graphform2`.

## Scope mandate (binding)
- Touch ONLY the pcrec repo (/home/pcrec/projects/pcrec) and pcrec-bench (/home/pcrec/projects/pcrec-bench), and only to READ. Write ONLY under your own lens dir `$RD/<lens>/` (scratch, scripts, outputs). Nothing anywhere else on the machine; /tmp is not used.
- Never edit, commit, stage or check out anything in either repo. Never run `make`, `scripts/boxlock`, `scripts/boxqueue`, any test suite or battery. Single `build/pcrec` compiles and single `gcc` compiles of emitted C are fine (budget below).
- Never `cd` into worktrees/ in a compound command; use absolute paths (a `( cd X && ... )` subshell is fine). Never `rm` over a glob. Never kill processes you did not start.
- Python: `python3 -I -B` (the model dir is read-only; -B stops it writing __pycache__).
- EVERY generated family, model run or sweep runs under `/home/pcrec/projects/pcrec/scripts/watchdog -s SECS -m 4g -- CMD` (a bare number to -m is BYTES; use the `g` suffix). Never bare `timeout` for these (a previous review run reached 27.6 GB). One model/sweep process at a time per lens.

## The subject
- SUBJECT: `$RD/R/subject/graph_form_rev1.md` = `docs/design/graph_form.md` "PROPOSED rev 1" at commit e846ed6ae (merged to main at 29ea9b08a; byte-identical on main HEAD dca7fb066). Read its "REVISION 1" block first. Every change is marked inline `[r126 <ID>]` / `[r125 <ID>]`.
- Rev 0 (the reviewed revision): `$RD/R/subject/graph_form_rev0.md` (commit c6b5f7a1b). The full diff rev 0 -> rev 1: `$RD/R/subject/rev0_to_rev1.diff`.
- The reviews rev 1 answers, which you MAY read (this is a re-check of their dispositions): `$RD/R/subject/r126.md` (main's round; its "Manager rulings" section is in force) and `$RD/R/subject/r125.md` (predicate manager's round; its "Dispositions RULED").
- The ACCEPTED architecture note it must stay inside: `$RD/R/subject/graph_form_arch.md` ("ARCH", rev 2: site rows S1..S36, proposed register rows PR-1..PR-4, "Dependencies, not an order").
- Client design in force at the freeze: `$RD/R/subject/min_fast_rev0.md` ([DFA-MIN-FAST] design rev 0, PROPOSED, merged at 98710d1f0 while the subject lane ran; its own review r128 is running and is NOT your input). U3 depends on its minimizer.
- Cite the subject as `graph_form.md §Part.n` / table names; line numbers fine in working notes only.
- Other frozen inputs (`$RD/R/rulings/`, file name = path with `/` -> `_`, taken at the freeze dca7fb066): decisions.md, guide architecture/coding/critics/style, GFF (`docs_dev_pred_graph_form_findings.md`), BB, dfa_captures_research, eng_look_census, lookaround_design, stream_arev, endmark, COND-FAMILY plan row body, spec tuning.md; plan rows `plan_GRAPH-FORM.txt`, `plan_ENG-LOOK.txt`, `plan_DFA-MIN-FAST.txt`. Read rulings ONLY there or via `git -C /home/pcrec/projects/pcrec show dca7fb066:PATH`, never the live tree.

## The build tree (code to read and run)
- `T=/home/pcrec/projects/pcrec/worktrees/crit-graphform2` = main HEAD dca7fb066, detached, BUILT: `$T/build/pcrec`, `$T/build/pcrec-harness`. Read code there (`grep -rn ... $T/src`).
- The subject's base B' = c6b5f7a1b (rev 0's B = 2930c53ba). Coordinator checked: `git diff --stat c6b5f7a1b dca7fb066 -- src cli lib memfn/src tests scripts` is EMPTY, so every code cite in the subject must hold at T. A cite that does not hold is a finding.
- Engine stamp: `grep -E '^#define RX_ENGINE(_WHY)? ' X.c` on `$T/build/pcrec -p rx --features all -o X.c --pattern 'PAT'`. `--emit-facts` prints to stdout and takes no `-o`.

## The subject's evidence: the literal model (`$RD/R/model/`, read-only copy of docs/design/graph_form_model/ at the freeze)
- `gfmodel.py` (the model; readings are `Opts` members), `run.py POOL MAXLEN k=v...` (exhaustive pool driver vs libpcre2), `one.py PAT SUBJ FROM k=v...` (one case), `cnt1.py PAT` (forward state counts), pools `*.txt`, `out/` the committed runs. Rev 1's rule set is `rev1=True rev_scan=min rev_accept=min rev_lower=past`.
- The batch oracle is prebuilt: `export BORACLE=$RD/kit/boracle` (libpcre2 10.46; stdin lines `FROM<TAB>SUBJECT`, prints `s e` or `nomatch`).
- Coordinator RE-RAN it at the freeze (last lines read; an exit code is not evidence): all1 154,708 / wide 90,739 / all2 226,405 / rand1 120,300 / unb 19,138 cases, 0 wrong each under rev 1 (= 611,290, 0 wrong, as claimed); all1 under rev 0 literal 1,590 wrong (as claimed); all2 accept-first plant 101 wrong (as claimed); every M-3/M-4 one.py row of §3.9's plant table reproduces as tabled.
- What the model does NOT cover, by the subject's own list (§3.9 "Not modelled"): UTF-8 bodies (byte reach), `$`/EOL views and B3 tails, the seed sites (3.10), minimization and emission, the RESOLVE twin as STATES (the model applies a position flag over a state-free thread list). Pools use subject alphabets of the pattern's letters (<= 5) and lengths <= 5-6. Ask whether the model's switches can FAIL: a switch that reverses nothing carrying meaning guards nothing.

## Run kit (`$RD/kit/`, read-only for you; copy into your dir to modify)
- `tri.sh 'PATTERN' 'SUBJECT' [extra pcrec flags]` — three-way answer at T: pcrec default engine, pcrec `--engine=vm`, libpcre2 (whole-match start/end). Set `TRI_DIR=$RD/<lens>`. Each call = 2 compiles.
- `pcre2_oracle 'PATTERN' SUBJECTFILE [startpos]` — libpcre2 alone; `boracle` above for batches. No compile cost.
- `anchor_map.tsv` (+ `anchor_map.py TREE FILE...`) — every tests/mech sabotage row anchored in ctxnode.c, mod_lookaround.c, nfa.c, select_engine.c, dfa.c, dfamemo.c, minimize.c, internal.h, kindrow.def, kset.c, emit_dfa.c, emit_vm.c at T, with count, line and ENCLOSING FUNCTION. `python3 -I $T/scripts/m6read_check_sab_anchors.py` is the tree's own anchor checker.
- Pass patterns in SINGLE QUOTES or via a file; check the `Pattern:` header of any emitted file you cite.

## Rulings in force (records at the freeze)
- r126 "Manager rulings" (`$RD/R/subject/r126.md`) and r125 "Dispositions RULED" (`$RD/R/subject/r125.md`): what rev 1 had to apply.
- decisions.md (frozen copy): D164 (add. 1-6; add. 6 = e2-placement RULED a row), D196 (add. 2; the subject calls its use of it a MANAGER READING, D2 (b)), D193 add. 6 (main orders), D195 (public deny if slower), D153, D77, D67, D70, D26.
- COND-FAMILY 2026-12-01 owner entries (vm-scope, size-policy, unused-definition-error, restriction-targets): `grep -n '2026-12-01' $RD/R/rulings/docs_design_plan_row_bodies_COND-FAMILY.md`.
- A finding against a ruled D-row or a manager ruling cites it and argues, or drops.
- Owner quotes: ONLY the FIXIND lens verifies the subject's quotes of the owner and of rulings word for word; the others cite them.

## Denylist (never open, never grep into, exclude from every grep/diff)
- `docs/dev/lanes/graphdesign_*`, `docs/dev/lanes/graphdesign2_*` (the authors' reports and lane files; removed from T, still present in the MAIN tree), `docs/dev/reviews/*r129*`, `docs/dev/reviews/*r130*` (a parallel re-check), git log BODIES beyond subject lines, job logs, the box queue (`worktrees/.mgr/`, queue files), every worktree under worktrees/ except `crit-graphform2`, `$RD/.coord/`, the other lenses' dirs under `$RD`, and the previous round dir `/var/tmp/pcrec-pcrec/scratch/crit-graphform/` and `.../graphdesign2/`.
- git pathspec excludes: `':!docs/dev/lanes/graphdesign*' ':!docs/dev/reviews/*r129*' ':!docs/dev/reviews/*r130*'`. Plain grep: `--exclude='graphdesign*' --exclude='*r129*' --exclude='*r130*'`. Safest: grep `$T`.

## Budget
TOTAL `build/pcrec` compile cap for the round: 1,200. Per lens: REVSIM 200, SEEDSIM 300, READYU1 150, READYU2 200, READYU3 200, COMPLEXITY 100, FIXIND 50 (a tri.sh call = 2). State each probe matrix's PRODUCT against your cap before running it. Model runs are not compiles but run under watchdog (above). No timing runs (no perf window is cleared); instruction counts, state counts, CPU seconds of single compiles only.

## Drill topics: each assigned to ONE lens (do not do another lens's drill)
- FIXIND: every `[r126 ...]`/`[r125 ...]` change vs rev 0 and ARCH (does a fix break what rev 0 had right; RESTATED decisions diffed sentence by sentence; dropped exclusions; withdrawn rules' unmarked readers); the three named departures from ARCH (D2 a/b/c); rulings and owner quotes; the two standing questions (sibling of a family; general form + unlocks with triggers).
- REVSIM: §3.9 the reverse pass as its own case (accept value, scan rule, lower bound, RESOLVE-ONLY, END view, subsumption by direction, reverse priming; the RESOLVE twin as STATES). Nonzero start positions, UTF-8, adversarial lookbehind sets beyond the model's pools; hand-execution of the rules with every kept guard. Also §3.4's direction column as it bears on reverse.
- SEEDSIM: §3.10 the seed-site list (its completeness at T by your own grep, every site's PRIME/DECLINE column, whether DECLINE is a mechanism that exists today or a new branch, find-all/startpos/empty-match advance, the witness for the class) and forward priming (§3.6) AT those sites.
- READYU1 / READYU2 / READYU3: per-unit readiness of U1, U2, U3 respectively (cites hold at T, gate can fail, separable, complete reader lists, binding checks by anchor LOCATION, abi/spec events). The round's PLANTS and witness rows (sabotage rows, 6.3's plants, their re-aiming) belong to READYU3 ONLY; READYU1/READYU2 check code items and binding-check lists, not plants.
- COMPLEXITY: bounds of every new per-state column or table rev 1 introduced (the `adist` column, the RESOLVE twin and phase, priming over reachable `gchk` tuples, the payload table and the (state, payload) dedup, the projection's precomputed distances), in user-controlled sizes; measured at n, 2n, 4n.

## Output format
- Your findings file `$RD/<lens>/findings.md` ALREADY EXISTS (pre-created by the coordinator, headings in place). It is YOUR OUTPUT, not an input. APPEND to it (Edit tool, or a shell `cat >> ... <<'EOF'`); NEVER overwrite it with the Write tool (the harness refuses a subagent's whole-file Write and the file stays empty).
- Append each finding the moment you have it, one append per finding, under `## Findings` (ABOVE `## PROBED-AND-HELD`; never under the held heading — insert above it with Edit). Format:
  `### <LENS>-n: <title>` then lines: `status: CONFIRMED | SUSPECTED`; `severity: answer | speed | size | maintenance | doc | design`; `effort:`; `blast radius:`; `where:` (subject § / ARCH row / file:line at T); `repro:` (input, command, observed vs expected; for SUSPECTED: what would confirm it); `argument:` (short).
- `## PROBED-AND-HELD`: what you tested that held, with case counts, and the MINIMUM WITNESS LENGTH your pool reached (a 0/0/0 below a witness's length is not evidence).
- Last line of the file: `CRITIC COMPLETE <lens> <n findings>`.
- Your `$RD/<lens>/deliver.txt` is an INPUT; never write it. When done run, from /home/pcrec/projects/pcrec: `scripts/lanecheck --dir $RD --deliver $RD/<lens>/deliver.txt <lens>` and end only on `lanecheck: DONE rc=0` (it prints `DONE rc=1` on a failure; fix and re-run).
- If a harness rule REFUSES your findings-file write: SendMessage your findings to the coordinator `crit-graphform2` at once, marked relayed; do not route around the refusal otherwise.
- Final reply at most 150 words. A nested agent's final reply often fails to deliver: that is EXPECTED and needs no escalation to the manager; your findings file's CRITIC COMPLETE line is the delivery.
- Work incrementally; a critic with nothing in its file after ~25 minutes is presumed stuck.
