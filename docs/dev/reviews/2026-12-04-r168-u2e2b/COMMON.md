# COMMON brief: critic round u2e2b (DESIGN RE-CHECK), review r168

You are ONE read-only critic in an adversarial DESIGN re-check on pcrec (an ahead-of-time PCRE-to-C regex compiler).
R=/var/tmp/pcrec-pcrec/scratch/crit-u2e2b. Read this file fully, then your brief `$R/<lens>/brief.md`.

## 1. Scope mandate and box rules (binding)

- Touch ONLY the pcrec repo (/home/pcrec/projects/pcrec) and pcrec-bench (not needed here). NO edits to either repo:
  no Write/Edit/sed -i/git command that changes any file, index, branch or worktree there. You are READ-ONLY there.
  Nothing anywhere else on the machine except your own scratch dir below.
- Scratch ONLY under your own `$R/<lens>/` (make `$R/<lens>/tmp`; `export TMPDIR=$R/<lens>/tmp
  PCREC_TMPDIR=$R/<lens>/tmp LENS=<lens>` before running anything; the kits read LENS). Never /tmp. Never another
  lens's dir. Never write into $R/kit, $R/u2kit, $R/nodecline*, $R/R (copy what you want to change into your dir).
- NO `make`, no test suites (`make test`, `tests/**/run_*.sh`, mech, `scripts/emit_sweep.py` over a population,
  cloudrun), no `scripts/boxlock`/`boxqueue`/queue files or logs. You MAY run the prebuilt binaries and the kits;
  `gcc` on single emitted files and HAND-EDITED copies of them in your dir; a single gcc build of a MODIFIED COPY of
  tests/core/product_check.c (kit/mkpc.sh has the flags) against a prebuilt libpcrec.a; a MODIFIED COPY of ONE src/
  file compiled into your dir (flags: `gcc -O2 -g -std=gnu11 -Ilib -Isrc -c`, from the tree root as include base)
  and swapped into a COPY of libpcrec.a with `ar r`, then linked into a harness copy (`gcc -O2 -g -std=gnu11 -Ilib
  -Isrc -DPCREC_HARNESS -o X cli/main.c LIBCOPY`); `perf stat -e instructions:u`; `/usr/bin/time`.
- The OWNER USES THIS BOX: EVERY process under `nice -n 19` (the kits do this), builds included. Any compile or
  product_check run of a GENERATED or growth family runs under
  `/home/pcrec/projects/pcrec/scripts/watchdog -s 120 -m 4g -S <lens> -- ...` (a bare number after -m is BYTES),
  never bare `timeout`, never detached (`&`, setsid, nohup). ONE process at a time. Probes on SINGLE patterns.
- Pass patterns in SINGLE quotes or via a file; check the `Pattern:` header of every emitted file you cite.
- Never `pkill -f`/`pgrep -f`.

## 2. The subject

- DESIGN subject: `docs/design/checkers.md` REVISION 6 on branch `lane/u2e2rev` (frozen at
  900d98a15a0314608bd8d8cdcea83e28f9970162; the doc's commit fae4bb4e591f60a16827d8aca010ad3ac2581897).
  READ-ONLY COPY: `$R/R/subject/checkers.md`. Scope: the REVISION 6 header (line 10-12), the section
  "## U2e-2: the emitter (REVISION 6 ...)" (lines 788-1068), and the carried-table rows the revision rewrote
  (PROJECTION-NONMONOTONE, NESTED-LOOP-GROWTH, PRIME-WALK-WIDTH, U2e-2; around lines 763-787). Changes are marked
  `[r167 <ID>]`.
- THIS IS A RE-CHECK. The previous round r167 reviewed REVISION 5: its draft + Manager rulings (the rulings WIN over
  the draft) are `$R/R/subject/r167-u2e2.md` (rulings at lines 180-187), its critic texts and verifier in
  `$R/R/subject/r167/`. REVISION 5 is `$R/R/subject/checkers_rev5.md`; the rev5 -> rev6 diff is
  `$R/R/subject/rev5_to_rev6.diff` (456 lines): scope by the diff, read the section for context.
- Also on the branch: K174 in docs/dev/known_issues.md (`$R/R/subject/known_issues_K174.diff`; full file
  `$R/R/subject/known_issues.md`).
- BUILD TREE (where a build would land): main HEAD 28f0736c83245e662ca1d11f1373d13dc1106b4c. src/cli/lib/tests are
  byte-identical to 300be5e28 (the design's "REVISION 6's runs are at 300be5e28") and to b8bc11baf. Every cite must
  hold at main HEAD. K172's fix (lane/k172fix, lane/k172fix2) is NOT on main at the freeze.
- Review tree (built): W=/home/pcrec/projects/pcrec/worktrees/crit-u2e2b (build/{pcrec,pcrec-harness,libpcrec.a,
  product_check}). Read code there with absolute paths, or `git -C /home/pcrec/projects/pcrec show 28f0736c8:path`.
- SCRATCH TREES (git archives of main HEAD, outside the repo, prebuilt; READ-ONLY for you):
  - `$R/nodecline`: main HEAD minus ONE line, the `product-unemitted` row of `analyses[]`
    (src/opt/select_engine.c:525): under the lever, product machines reach TODAY's emitter (E-1: wrong answers).
  - `$R/nodecline_u1`: nodecline PLUS the design's U1 conjunct in src/opt/scanedge.c `same_shape`
    (`&& d->st[t].twin == d->st[s].twin`), the lane's prototype tree (E-8). `diff $R/nodecline/src/opt/scanedge.c
    $R/nodecline_u1/src/opt/scanedge.c` shows it.
- THE LEVER: `pcrec-harness --harness=product` (build/pcrec refuses it). Lever-off compiles are today's default.

## 3. Rulings in force

- RULINGS FILES as of the freeze: `$R/R/subject/{decisions,plan,known_issues}.md`; never the live tree.
- r167's "Manager rulings" ($R/R/subject/r167-u2e2.md:180-187), quoted in short: verdict NOT READY, a revision applies
  every FIX-NOW (U1-U3, D1-D8, D10, D11 if confirmed, C1-C6), then this re-check before any build go. D1:
  "projection-first: ACCEPTED" is WITHDRAWN; R1 leaves U2e-2 (may land later as an answer-free simplification, a
  carried row with that reason, never as the projection fix); PROJECTION-NONMONOTONE returns to the carried table with
  cause (2) as its design question, trigger "before any lever-admitted family must build in the DFA rather than refuse
  to the VM, and in any case before a default flip"; gate item 5 rewritten (refuses to the VM; G1 holds; the pin
  carries `charged` beside `interned`); NESTED-LOOP-GROWTH / PRIME-WALK-WIDTH do not close with it. D2: the `erased`
  conjunct reads only the bits that make the marked build LESS exact than what it replaces, one home in
  `revend_build_one`; the default witnesses `(?<=ab)c\s*$`, `(?>a\n|a)$` join the identity gate's crafted pairs.
  C6: K174 filed naming BOTH causes, still the build's first binding check. D9 was PLAN/DOC; N1/N2 DOC/NOTED.
- Also in force: r158 (compile/emit cost within 1% on default builds), r164 R-3/R-5/R-7/R-14/R-15, r165 R-4/R-11
  (files `$R/R/subject/2026-12-04-r16{4,5,6}-*.md`). Owner rules: "decisions are declared first-match tables, one
  table per slot"; "general mechanisms, not special cases"; "a flag follows its caller effect: wrongness-risk changes
  get a TEST-ONLY lever"; the owner's code-review item "o(n2) algorithms". House rules: docs/dev/guide/{coding,style,
  architecture,critics}.md and the owning dirs' CLAUDE.md.
- The FIXIND lens alone verifies any owner quote word for word; others cite without re-checking.

## 4. Run kits (all prebuilt; sanity-run by the coordinator at the freeze)

TREE names: main | nodecline | u1, and mainp | nodeclinep | u1p with the lever. FEATS env var sets `--features`
(default `lookaround,assertions`; `FEATS=all` for everything; `\d`/`\s` need `classes`, `(?>` needs `atomic-groups`).
- `kit/cc.sh TREE OUTDIR 'PAT' [flags]`: one compile -> OUTDIR/gen.c (+gen.h); prints rc, wall, RX_ENGINE(_WHY).
  Add `--emit-main` if you link it yourself.
- `kit/run.sh TREE OUTDIR 'PAT' 'SUBJECT' [START]`: compile + bref_batch.c link + ONE `_search` cell + libpcre2's
  answer. Sanity: `nodeclinep '(?<=ab)c' abcabc 0` -> pcrec `5 6`, pcre2 `2 3`; `mainp '(?<=ab)c'` -> vm, WHY
  product-unemitted; FEATS=...,classes `nodeclinep '(?<=a\d{5})c+' a12345c 3` -> nomatch vs `6 7` (r167 U1).
- `kit/pc.sh TREE ['PAT' 'ALPHABET']` (TREE main|nodecline|u1): that tree's product_check; `PCREC_DFA_BUILD_TRACE=1`
  for build lines. `kit/mkpc.sh TREE_ROOT`: product_check's exact gcc line (use on a COPY in your dir).
- `kit/pcre2_oracle 'PAT' SUBJECTFILE START`: libpcre2 10.46, byte mode.
- `u2kit/` = THE DESIGN'S OWN PROTOTYPE KIT (the lane's scratch kit, copied, repointed to `$R/$LENS/u2w/`):
  `u2kit/sp.sh NAME 'PAT' DUMPALPHA DRIVEALPHA MAXLEN [plants...] -- [extra subjects]` compiles PAT with the u1p tree
  (`--emit-main`), dumps every machine with `u2kit/pcdump` (a product_check copy built against nodecline_u1), applies
  `u2kit/splice.py` (the design's sketches (a)-(d) with real machine values) and drives `u2kit/drv.c`: every subject
  over DRIVEALPHA to MAXLEN plus the extras, `_search` and `_match` at every start, find-all via `rx_next`, vs libpcre2.
  Prints `RESULT PAT cells N bad K` and DIFF lines. Plants (args): noprime short noresolve nodecode lastwins
  edgeplain swbase norevprime u8cell skiprev stale. Sanity at the freeze: `sp.sh lb '(?<=ab)c' abcx abcx 5 -- abcabc
  xabc` -> 0 bad / 16,865; with `noprime` -> 318 bad; `FEATS=lookaround,assertions,classes sp.sh tw
  '(?<=a\d{5})c+' a1c a1c 6 -- a12345c a12345cc` -> 0 bad / 15,345. The splicer is the lane's: it can differ from
  the design TEXT; a divergence between splice.py and the section's text is itself a finding (read splice.py). To
  vary it, COPY u2kit into your dir and edit the copy.
- `pcrec-harness --list-axes` prints the axes dump. `--emit-facts` prints to stdout and takes no `-o`.

COMPILE BUDGET (stated once): about 1,500 runs for the round: fixind 500, ready 600, idcost 400. A CLI compile, a
product_check run, an sp.sh call, a gcc link, a perf stat run each count as one (an sp.sh call is ~3). A probe matrix
states its PRODUCT beside the cap. STATE THE MIN AND MAX WITNESS LENGTH your pool reached in PROBED-AND-HELD.

## 5. Drill topics: each assigned to ONE lens (do not duplicate another's)

- fixind: per r167 FIX-NOW id, closure as ruled + new faults; re-running r167's answer-level repros (U1, U2, U3)
  against the revision's prototypes; the D1 withdrawal sweep (every term of projection-first/R1 over the WHOLE
  subject); owner-quote verification; the standing questions (sibling of a family; general form + unlocks).
- ready: per build unit, can a lane implement it from the text (every site, table, decode, plant, gate named with
  file and reader; cites hold at main HEAD); the reproduction of E-7..E-10 with u2kit; ALL PLANTS (splice.py plants,
  gate item 7, (i)'s deletion plants, REACH stamps); unit ORDER answer-identical by default; K172/K174 dependencies.
- idcost: default byte identity of every item and remodel (incl. D2's `erased` conjunct in `revend_build_one`, and
  the U1 `same_shape` conjunct on default machines), whether the named gate would SEE a default byte move (construct
  witnesses); default compile/emit cost within 1% (r158); complexity of every new or changed walk.

## 6. Denylist (do not read, grep or diff; exclude from EVERY git diff/grep)

- `docs/dev/lanes/u2e2rev*` and `docs/dev/lanes/u2e2design*` (lane reports, deliver and rulings files; ALSO on the
  branches: never `git show lane/u2e2rev:docs/dev/lanes/...`); the lanes' scratch dirs
  `/var/tmp/pcrec-pcrec/scratch/u2e2rev/` and `/var/tmp/pcrec-pcrec/scratch/u2e2design/` (use $R/u2kit and
  $R/nodecline_u1, the copies); r167's round dir `/var/tmp/pcrec-pcrec/scratch/crit-u2e2/` (use $R/R/subject/r167);
  every worktree except `worktrees/crit-u2e2b`; every other round dir under /var/tmp/pcrec-pcrec/scratch; `$R/.coord/`
  and other lenses' dirs in $R; `git log` message BODIES (subject lines OK); job logs, the box queue and its logs.
- Git pathspec excludes: `':!docs/dev/lanes/u2e2rev*' ':!docs/dev/lanes/u2e2design*'`. Plain grep:
  `--exclude='u2e2rev*' --exclude='u2e2design*' --exclude-dir=.coord`.
- Your deliver file and findings file are YOURS to append to; deliver/lanes files elsewhere are inputs, never written.

## 7. Output (findings file ALREADY CREATED with its headings: APPEND to it)

- Append with Edit or a shell `>>`; NEVER overwrite it with Write (a subagent's whole-file Write is refused). Append
  each finding THE MOMENT you have it, one append per finding. Write a one-line "started" note under `## Findings`
  within your first 10 minutes.
- Each finding under `## Findings` (ABOVE `## PROBED-AND-HELD`): id `<LENS>-n` (FIXIND-n, READY-n, IDCOST-n);
  CONFIRMED (repro: input, exact command, observed vs expected) or SUSPECTED (what would confirm it); severity
  (answer / speed / size / maintenance / doc / design); effort; blast radius; checkers.md line, code file:line; and
  the r167 id it relates to, if any. An answer finding means "a build of the design AS WRITTEN would answer wrong"
  (say: under the lever only, or by default). A finding against a ruled item cites the ruling and argues, or drops.
- `## PROBED-AND-HELD`: what held, WITH CASE COUNTS, min/max witness length. For fixind: a per-id closure table.
- Last: under `## End` write the line `CRITIC COMPLETE`. Then run
  `/home/pcrec/projects/pcrec/scripts/lanecheck --dir $R --deliver $R/<lens>/deliver.txt <lens>` and end only after
  it prints `lanecheck: DONE rc=0` (it prints `DONE rc=1` on a failure: fix what it names).
- Final reply at most 150 words. A failed final reply is EXPECTED for a nested agent and needs no escalation: the
  CRITIC COMPLETE line in the findings file is the delivery. If a harness rule refuses your findings-file append, do
  not route around it: return the findings as your final text.
