# COMMON brief: critic round r172 u2e2b3c (CODE mode)

Read this whole file first, then your own lens prompt. You are a READ-ONLY critic.

## Scope mandate (binding)

- You may touch ONLY: the pcrec repository /home/pcrec/projects/pcrec (READ ONLY) and your own scratch dir
  `/var/tmp/pcrec-pcrec/scratch/crit-u2e2b3c/<lens>/` (write ONLY there; your findings file lives in the round dir,
  named in your prompt). Never /tmp (set `export TMPDIR=/var/tmp/pcrec-pcrec/scratch/crit-u2e2b3c/<lens>/tmp`
  and `mkdir -p` it first). No other directory, no home-directory or system config, no other repo.
- Never edit, commit, branch, stash or check out anything in the repo or in any worktree. Never run `make` (any
  target) and never run a whole suite (`make test`, mech, a battery). Critics probe with the prebuilt binaries below.
  The ONE suite runners you may run are the kit's `core.sh` and `prodemit.sh` wrappers (each a single test script).
- EVERYTHING you run is under `nice -n 19` (the kit's wrappers already are). Any pcrec compile of a GENERATED or
  growth family runs under `/home/pcrec/projects/pcrec/scripts/watchdog -s 120 -m 4g -S <lens> -- ...` (the kit's
  `cc.sh` already does); never detach (`setsid`, `&`, daemons).
- Kill only your own processes, by PID, with `/home/pcrec/projects/pcrec/scripts/safekill PID`. Never `pkill -f`.
- Markers you add to emitted C use `_exit(N)` (after `#include <unistd.h>`), NEVER `__builtin_trap`/`abort`
  (apport writes crash files outside the scope).
- Pass patterns in SINGLE quotes or via a file; before citing an emitted file, check its `Pattern:`/`RX_...`
  header lines are the pattern you meant (shell quoting has eaten `\b` before).

## Subject (frozen)

- SUBJECT: branch `lane/u2e2b3c` = `7b3383abeb76063c4207eeb25c761b441ea6ae33`.
- BASE: `40dc6f97768d0e1fe055865e39283fb56a9a076c` (lane/u2e2b3: main + U2e-2 step 2 (a) PRIME + K176 + S4063 header;
  the lane's parent). main HEAD at the freeze: `08621a211` (an ancestor of both).
- The subject ALSO merges lane/srfix (`e59b62ec4`, a tests-only census row in tests/core/start_readers.tsv). That merge
  is NOT the lane's work; review it only where it touches your question.
- What the subject claims to be: `docs/design/checkers.md` (read it at the subject: `git show
  7b3383abe:docs/design/checkers.md`; the subject does not change it), section "U2e-2: the emitter (REVISION 7)",
  item **(c) The accept VALUE** (`1 + adist` in the accept cell, every record and decode site in one census, R6
  `acc_value_kinds[]`), PLUS one fix to step (a): the priming tables are pooled only where their walk is emitted,
  read off the emitters' own predicates (`prime_machine_walked`). Also carried into (c) by the manager's rulings:
  - r171 CHECKS-4 (`docs/dev/reviews/2026-12-04-r171-u2e2b2.md`, "CHECKS-4" and "Manager rulings" 1: PLAN to (c)'s
    commit): reverse priming window-short and window-direction plants witnessed by `(?=ab)|a` on `abab` (find-all from 0).
  - Gate item 7's sentence (checkers.md "The gate a build lane must pass", item 7): "(c)'s commit re-reads RECOVER's
    dead entry: with the accept value built it should be unreachable on the DEADSTART hosts, so (c) either proves it
    (a marked-copy count of 0 over that population) or says why not". And (a)'s paragraph: "Once (c) makes the forward
    accept the real one on the DEADSTART hosts, the same fact drops their test, so the DEADSTART cells' REACH turns red
    at (c) BY DESIGN: (c)'s commit moves them to DEADCOST (gate item 7's unreachability check is that move)."
  - r171c NOTE-1 (`docs/dev/reviews/2026-12-04-closure_r171c.md`, "NOTE-1" and "Manager rulings" 4): "(c) either gives
    each clause [the `e == n` clause and the constant-seed clause of `dfa_seeded_entry_can_be_dead`] a witness or
    proves it unreachable, and K176's text names both."
  - `emit_attempt`'s 11th record (the design's census says TEN `last_accept_position = scan_position;` writes plus one
    wide-table read).
- The design's commit order is (a), (c), (b), (d). **(b) RESOLVE and (d) EDGE are NOT built.** A lever cell whose
  right answer needs (b) or (d) is out of scope ONLY if the design says it needs (b)/(d) (gate item 3a's "after (b)" /
  "after (d)" file lists; the (b) and (d) sections; E-10). Interim wrongness the design ACCEPTS for this stage: lever
  cells whose answers need (b)'s RESOLVE (a lookbehind asked from a start above its window: e.g. `(?<=ab)c+` from 2) or
  (d)'s EDGE ACCEPT at subject position 0 (`(?<!ab)c+` on `c`), and the levers' VM fallback never fires because
  `--engine=dfa` forces the DFA. Default compiles must not move (GE1): no `product` row is admitted without the levers.
- Diff to read: `git -C /home/pcrec/projects/pcrec diff 40dc6f977 7b3383abe -- . ':!docs/dev/lanes/u2e2b3c_*'
  ':!docs/dev/lanes/u2e2b3_*' ':!docs/dev/lanes/srfix_*'` (emit_dfa.c +302/-120; 9 new sabotage rows S4085-S4093; 5
  re-anchored rows S4001, S881, S887, S4063, S4080; tests/lookaround/product_value.rxt + its generator;
  run_product_emit.sh; K176's "SINCE (c)" paragraph in docs/dev/known_issues.md; census pins).

## Rulings (frozen; read with `git show <commit>:path`, never the live tree)

- decisions.md at `111992e5a`, plan.md at `08621a211` (main). Earlier reviews r168, r169, r170, r171, closure r170b,
  r171b, r171c (`docs/dev/reviews/2026-12-04-*`) and their "Manager rulings" sections are INPUTS (rulings in force).
  Lane reports `docs/dev/lanes/u2e2b1*`, `u2e2b2*` are INPUTS too.
- The owner's directions for this round, VERBATIM (the identity/structure lens alone checks them against the code;
  the others cite them without re-checking): "I'd rather not have custom gotos everywhere"; "If you're putting another
  setjmp path be sure the memory management is solid."
- House rules: `docs/dev/guide/` (coding.md, style.md, architecture.md, critics.md, addenda/), `src/gen/CLAUDE.md`.

## DENYLIST (do not open, grep, diff or list these)

- `docs/dev/lanes/u2e2b3c_*`, `docs/dev/lanes/u2e2b3_*`, `docs/dev/lanes/srfix_*` (the lanes' own reports: they hold
  the lane's claims; derive everything yourself). In git commands exclude them with
  `':!docs/dev/lanes/u2e2b3c_*' ':!docs/dev/lanes/u2e2b3_*' ':!docs/dev/lanes/srfix_*'`; in plain grep use
  `--exclude='u2e2b3c_*' --exclude='u2e2b3_*' --exclude='srfix_*'`. (They are deleted from the review tree and BASE
  copy already; `git show 7b3383abe:...` would still print them: don't.) run_product_emit.sh's header cites
  "u2e2b3c's report, 'Dead-start proof'": that proof is DENIED; the committed claim is K176's "SINCE (c)" paragraph.
- Scratch dirs `/var/tmp/pcrec-pcrec/scratch/u2e2b3c/`, `.../u2e2b3/`, `.../srfix/`; any other `crit-*` dir's files
  EXCEPT the kit copy below; this round's `.coord/` dir; other critics' lens dirs and findings files.
- Review files on THIS subject (r172: none exist yet), `git log` message BODIES beyond the subject lines, job logs, the
  box queue, other worktrees (`/home/pcrec/projects/pcrec/worktrees/*` except `crit-u2e2b3c`).
- Your `*_deliver.txt` file and the lanes/deliver files in the repo are INPUTS: never write them.

## Trees and binaries (prebuilt; never rebuild)

- SUBJECT review tree: `/home/pcrec/projects/pcrec/worktrees/crit-u2e2b3c` (build/pcrec, build/pcrec-harness,
  build/libpcrec.a, build/product_check). BASE: `/var/tmp/pcrec-pcrec/scratch/crit-u2e2b3c/base` (clean git-archive
  build of 40dc6f977; same binaries).
- PLANTS: `/var/tmp/pcrec-pcrec/scratch/crit-u2e2b3c/plants/<ID>/tree` (SUBJECT + that sabotage row's edits applied
  with an exact SAB_COUNT, compiler + harness + product_check rebuilt; `plant.log` lists the edits) for S4001, S4063,
  S4080, S4085-S4093, S881, S887. Plants are the CHECKS lens's (one lens plants; others do not).
- The levers: the product emitter runs only under `pcrec-harness --harness=product --harness=product-emit`, and
  `--engine=dfa` forces the DFA (refuses rather than falls back to the VM). Without the levers every lookaround
  compiles as today (the VM or the default DFA).

## The run kit: `/var/tmp/pcrec-pcrec/scratch/crit-u2e2b3c/kit/` (read each script's header)

- Tree names: `base`, `subject`, `plant:S<ID>`; `basepe` / `subjectpe` = that tree's harness WITH both levers.
  For a plant's harness with levers use `HARN=1` and pass `--harness=product --harness=product-emit` yourself, or
  `kit/pe.sh plant:S<ID> ...` (direct call).
- `cc.sh TREE OUTDIR 'PAT' [flags]` -> OUTDIR/rx.c (same basename `rx` on every tree: compare BASE/SUBJECT in two
  OUTDIRs). `pair.sh OUTDIR 'PAT' [flags]` -> base vs subject IDENTICAL/DIFFER (default binaries, no levers).
- `drv.sh TREE OUTDIR 'PAT' SUBJFILE START search|match|all [flags]` compiles, links kit/drv.c, runs `rx_search`
  from START, `rx_match` anchored at START, or find-all `rx_next` from 0 (through `__retry`). Output format = oracle2's.
  `SAN=1 drv.sh ...` builds the artifact + driver with `-fsanitize=address,undefined -fno-sanitize-recover=all`.
  For lever artifacts: `drv.sh subjectpe ... --features all --engine=dfa` (or `basepe`).
- `oracle2 FLAGS 'PAT' SUBJFILE [START]`: libpcre2-8 10.46. FLAGS: `-` none, `A` anchored (the `_match` entry), `g`
  find-all from START (pcre2test /g semantics), `u` UTF, `U` UCP, `i`, `m`. Compare its lines with drv.sh's.
- `sweep.sh TREE_A TREE_B c|facts POPFILE OUTDIR [route flags]`: emitted-C (or facts) identity over a population
  (`population_unique.q.tsv` 6,554 rows; `population_look.q.tsv` 1,650 rows; each row's own flags/encoding/engine
  applied; 2 compiles per row). Run it under watchdog with a generous wall (`-s 7200`).
- `pc.sh TREE [PATTERN ALPHABET]`: the tree's product_check (machine-level control; no args = whole case list).
- `facts.sh TREE 'PAT'`: `--emit-facts` rows (stdout; takes no `-o`).
- `core.sh TREE` / `prodemit.sh TREE`: that tree's own tests/core/run_core_tests.sh / tests/lookaround/
  run_product_emit.sh (the `prodemit` suite the new sabotage rows name). TMPDIR must be your lens dir. 1 run each.
- Default compile of a lookaround: `--features all` (or the block's features). Prefix is `rx` throughout.
- The anchor-quoting check: `python3 -I /home/pcrec/projects/pcrec/worktrees/crit-u2e2b3c/scripts/m6read_check_sab_anchors.py`
  (run from the review tree root via `bash -c 'cd /home/pcrec/projects/pcrec/worktrees/crit-u2e2b3c && ...'`).

## Output format (binding)

- Your findings file is PRE-CREATED by the coordinator with these headings (`## Findings`, `## PROBED-AND-HELD`,
  `## End`). APPEND to it (Edit inserting under the right heading, or a careful shell edit) one finding at a time, the
  moment you have it. NEVER overwrite it with a whole-file Write (the harness refuses a subagent's whole-file Write and
  the file stays empty). Findings go under `## Findings`, ABOVE `## PROBED-AND-HELD`. If a harness rule refuses your
  edit, SendMessage the findings to the coordinator (`crit-u2e2b3c`) at once, marked relayed.
- Each finding: id `<LENS>-n`; CONFIRMED (with a repro: input, exact command, observed vs expected) or SUSPECTED (what
  would confirm it); severity (answer / speed / size / maintenance / doc / design); effort; blast radius; file:line or
  §. A finding against a ruled D-row or manager ruling cites it and argues, or drops.
- PROBED-AND-HELD: what you tried that held, WITH case counts; state the MINIMUM/MAXIMUM witness length your subject
  pool reached (a 0-wrong below a witness's length is not evidence).
- Last, under `## End`, write the line `CRITIC COMPLETE`.
- Then run `/home/pcrec/projects/pcrec/scripts/lanecheck --dir /var/tmp/pcrec-pcrec/scratch/crit-u2e2b3c --deliver
  /var/tmp/pcrec-pcrec/scratch/crit-u2e2b3c/<lens>_deliver.txt <lens>` and end only when it prints
  `lanecheck: DONE rc=0` (it prints `DONE rc=1` on a failure: fix and re-run).
- Final reply at most 150 words. A nested agent's final reply often fails to arrive: that is EXPECTED and needs no
  escalation; the `CRITIC COMPLETE` line in your file is the delivery.
- One question per lens. Stay on yours; note anything else in one line under PROBED-AND-HELD as "OUT OF LENS".
