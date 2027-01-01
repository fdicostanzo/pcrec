# Setup of a CODE-mode round

Read by the coordinator before building anything. SKILL.md section 3 comes first. `R` = the round dir.

## Trees

- **SC-1** Borrow SUBJECT, BASE and any per-commit tree (`scripts/borrowtree --keep WORD`, SKILL.md "Trees"), every denylisted path left out by `--paths ':!PATH'`, and build each CLEAN (`--build`): a `build/` seeded from another tree outlives the archive's mtimes and silently yields that tree's binary. Only plant trees made from the SUBJECT are seeded. A tool that finds its repository by its own location may have a detached worktree, read only (r320).
- **SC-2** Before running a checker that asks git for the tree's files (`scripts/m6read_check_sab_anchors.py`), run `git init -q` and `git add -A` in the export: without that it reports runner rows as NOT READ. The same before a whole suite runs in an export (r322). A borrowed copy with a repository in it is not removed (borrowtree says so); name it in the hand-back.
- **SC-3** Harness-only subject (`src/`, `lib/`, `cli/` byte-identical BASE vs SUBJECT): share the build tree and reuse the previous round's plants instead of rebuilding.
- **SC-4** Fix-up round (the subject fixes a reviewed tree): also build the previously REVIEWED tree clean and give the kit a `reviewed` selector, so a fix's move is told from the original change's.
- **SC-5** Test-only subject whose tested behaviour main has CHANGED since BASE: also build a main-HEAD tree with the subject's tests overlaid and run them there.
- **SC-6** The promise includes trace records, or a touched trace sits behind a guard: grep the guard (`PCREC_KS_TRACE`, `PCREC_CAND_TRACE`, whatever the `#if` names) and build BASE and SUBJECT trace binaries for it ONCE, before briefing. For MFTRACE REACH equality build the MF_TRACE pair with `tests/memfn/mk_mftrace_lib.sh` plus one gcc link.
- **SC-7** Allocation-injector subject (alloc_check, mg-peak, a fail-at-N harness): build the BASE and SUBJECT injected libs with the SUBJECT's injector header, so both count the same sites. List the libc calls that can return ENOMEM and that the injector does not fail (r318 F3: `stat`, `readdir`).
- **SC-8** The subject touches a limit or a retry ladder: also build BASE and SUBJECT with the limits compiled down, and a third with the new margin at its tightest.

## Jobs the coordinator runs itself at setup

- **SC-10** Any sweep that waits on `scripts/boxlock` is the coordinator's, launched at setup: a critic's turn ends first and the sweep dies with it. A SUBJECT-vs-BASE movers sweep of about a minute stays unlocked. `scripts/emit_sweep.py` re-execs under the box lock by itself: for a short sweep set `PCREC_BOXLOCK=0` and a small `--jobs`. Run it in the BACKGROUND, self-check included: a sweep without it is no evidence. A sweep of a SECOND or later tree of one round may pass `--no-self-check`; the first may not. `--no-real-run` runs the self-check only and compares nothing (r312). A chained setup script runs once on 5 patterns before the chain is left alone (r313).
- **SC-11** A subject that REPLACES an algorithm under an identity claim: build a DUAL tree (old beside new, abort on disagreement) and run the corpus through it.
- **SC-12** An INPUT-SWAP refactor (a walk now reads a shared rule where it decided inline, test-lever overrides kept): run the dual tree under EVERY test-lever arm, sweep an override-removed plant per arm, and give any arm with 0 corpus movers a hand witness that adds a second reader of the overridden value.
- **SC-13** A DEFAULT-FLIP whose design says "the deny restores the old bytes": run the DUAL identity sweep (SUBJECT default vs BASE lever, SUBJECT deny vs BASE default, every encoding). The check-adequacy brief then asks CHECK-15.
- **SC-14** The subject CLAIMS a site is unreachable: prebuild an abort-on-reach TRIPWIRE plant there and run the corpus through it. Count hits as an rc CENSUS (one compile per pattern, the trap's own exit code), never as an emit_sweep stream, which files every nonzero rc as both_refuse and so hides a trap on `--engine=dfa` arms.
- **SC-15** A row declared REACH-ONLY or UNDETECTED: run the tree-local censuses (`tests/core/start_readers_check.py` and the like) IN THE PLANT TREE, and a plant-vs-SUBJECT byte sweep; either can refute the declaration in minutes.
- **SC-16** The subject ADDS a sabotage row: run the cloud population checks (`make test-cloud-population` or its script); a row in no cloud shard turns make test red.
- **SC-17** The subject ADDS a kit table or row: run the full `make test-memfn-g2` and diff its failure list against BASE's; "families unchanged" is no excuse.
- **SC-18** The subject changes a DECLARATION (return type, signature) or SPLITS a function: run a whole-ledger plant COMPILE census (apply each row's edits, `gcc -fsyntax-only` the edited file, BASE and SUBJECT). An anchor map sees BEFORE texts only; an AFTER text can read the old shape. It also runs when the subject DELETES or renames a function: the anchor audit reads BEFORE texts only (r298).
- **SC-19** Every commit hash the subject ADDS (pins, K entries, comments) is reachable from a ref and holds the source it claims.
- **SC-20** A ruled fix of the form "X is refused before any reader asks": list every public API entry taking the object and, per entry, its first reader vs the refusal. A refusal table driven through ONE entry cannot see an earlier reader on another.
- **SC-21** The subject's code declares its own limits or omissions list: diff it against the design's staged list; each extra goes to ONE lens.
- **SC-22** Ask the REGISTER question in code mode too: which carried plan rows' triggers does the subject fire?

## Plants

- **SC-30** The subject adds or moves sabotage rows: prebuild ONE planted compiler per row at `R/plants/<ROW>/tree`, from the row's own BEFORE/AFTER, so critics test witnesses without make. Copy the SUBJECT archive plus the review tree's `build/`: the archive's commit-time mtimes make each plant an incremental build. A subject that ends in a deliberate refusal gets a second tree with that refusal opened, built at setup and named in COMMON (r298). Plants that change cost only run through the count cases, plants that change answers through the corpus, both before the check critic starts (r310).
- **SC-63** When the subject NARROWS what rows run (check groups, corpus targets), the coordinator runs every row with more than one arm and reads the narrowed arm's own count, single-arm rows being sampled, and one selection given to a family of rows needs one run per row (r446: four rows read DETECTED on another arm with their trimmed arm at 0).
- **SC-31** Apply EVERY edit the row declares (`SAB_FILE`/`SAB_BEFORE`/`SAB_AFTER` and each numbered set), demanding an EXACT `SAB_COUNT` match per pair. DELETE the copied `build/pcrec` and `build/pcrec-harness` before `make`, so an edit that did not take cannot pass as a plant. Build both targets: `build/pcrec build/pcrec-harness` (a REACH-using row needs the harness).
- **SC-32** Run each row's SAB_REACH against BOTH the plant and the unplanted compiler; a REACH that prints on both is flagged.
- **SC-33** Diff the evidence of every pair of NEW rows: equal output means one row adds no detection.
- **SC-34** RE-AIMED row: also plant the faithful OLD shape of the class it names, and run every plant through every net, an exact allocation pin included.
- **SC-35** Row whose only net is an opt-in LEVERED gate (memgate with MG_ENC/MG_ENG and a --bound): run the plant through that gate exactly as the row's command says and read the EXIT CODE.
- **SC-36** The subject MERGES several sites into one switch or parameterised writer: prebuild one plant PER ARM (remove or invert its distinct statement) and run the suites that bind each arm. The gap hides in an arm no existing row plants.
- **SC-37** A row plants a PRIMITIVE shared by several readers: also prebuild one plant PER READER. Run these before the row plants and launch the check lens after them; a per-reader plant can also be the fix (r313 F1).
- **SC-38** The design lists its plants "ids at the go": give the check lens a by-row table DELIVERED / RUNNER-ONLY / MISSING, with WHICH LAYER each plant edits.
- **SC-39** Under a box hold, plants become mutations of the EMITTED C, not rebuilds.
- **SC-46** Before the plant runs, run the section in ONE plant tree with NO edit applied and require green. A plant tree is a copy of the whole export, never a list of directories (r309: trees without `studies/` made every plant red).
- **SC-47** At hand-back, fetch and trial-merge main (`git merge-tree`): main can take code during a round whose launch text said documents only. Name the conflicts and the counts to retake (r313).
- **SC-48** A subject that deletes, moves or kills is reviewed only inside a sandbox where the real target cannot be seen (r320: bwrap, the machine read-only, a private directory mounted as /var/tmp). Prove the sandbox first with a canary of the SAME path outside it (r323).

## The run kit

- **SC-40** Write ONE shared kit into `R` before briefing: a driver that builds and runs a pattern on BASE and SUBJECT side by side, a libpcre2 oracle call, and a tree selector that takes base / subject / trace / `plant:<ROW>`. Name it in COMMON. The oracle call maps `-e utf8` to PCRE2_UTF alone and adds PCRE2_UCP only with `--ucp` (r293). A subject that accepts LARGER patterns gets an oracle on the 32-bit libpcre2: the 8-bit one refuses them as too large (r294). Its compile wrapper passes the corpus's feature set by default (r297). A kit compiler named after a test script's reference takes that script's build flags word for word. A pair command fails when BOTH sides exit with a usage error. The kit has ONE reader of pattern files, which undoes their escapes (r442: a private reader took the doubled backslashes raw and reported 0 moved for a live plant).
- **SC-41** The kit has a `source` command for `.rxt` files and a route for `--emit-facts` and `--emit-ir`, and maps pcrec's `-i` to PCRE2's flag in the oracle call. A corpus run that compiled PATTERNS only is not described as covering definitions.
- **SC-42** The subject bumps abi: normalize the abi number ONLY on lines that name the abi (the provenance comment, `PCREC_RX_ABI_H`, `.abi =`); the identity sweep uses that normalization or does not run; check it with one pattern whose DATA holds the old number.
- **SC-43** Derive a normalizer's line set from every OUTPUT SURFACE that prints the stamp (facts, emit-ir, dumps), not from the producing field's readers.
- **SC-44** For a single-file algorithm subject the kit carries a `relink.sh` (the modified source linked against the review tree's objects) so critics build variants in seconds. Its include path is the Makefile's own list (`-Ilib -Isrc`), never the source's directory (r318), above all not src/core, whose limits.h shadows the system's (r435).
- **SC-45** Enforce per-lens compile caps and serialisation IN the kit, not in brief text. The kit's cap wrapper is `scripts/watchdog`, never `timeout` (r446). The kit takes a process slot per command (`flock` on N slot files), setup jobs included, so a process cap holds without wording in the briefs (r298). Suites whose job count defaults to `nproc` get `JOBS=1`/`PROCS=1` from the kit (r302). The kit's `emit` counts compiles per lens and stops at the cap (r418). A tool that compiles outside the kit (a compound driver, a corpus pass) gets its own count in the brief (r423).

## Merge subjects

A commit uniting two lanes' branches.
- **SC-56** When main has changed a file the subject changes, build the trial merge at setup (`git merge-tree --write-tree`, exported), give the kit a `merged` selector and run main's new suites for that file on it. A merge without a conflict says nothing about a struct that gained a field on one side and an initialiser on the other (r302 F1). When BASE holds lanes that main lacks, compare the trial merge with merge(main, BASE), never with bare main (r442: 626 movers from the missing lanes).
- **SC-50** Build BOTH parents and the merge; the kit gets a `tri` command (parent A / parent B / merged, one pattern, three answers). Where the branch also flips a default, sweep merge-with-the-deny against main's parent and the merge against the branch's parent BEFORE briefing (r443: two sweeps answered most of the question in 3 minutes).
- **SC-51** Plant each row's pre-merge shape from EACH parent onto the merged tree. Where two rows now plant one line, check the rows are DISJOINT: each plant against the other row's witness.
- **SC-52** The structure lens lists every parameter of a function whose caller set the merge changed and checks each still carries a non-constant value. The prose sweep also greps the design docs for every symbol the merge deletes.
- **SC-53** A sweep counts TIMEOUTS in their own column, never as movers, and a paused sweep re-runs whatever timed out.
- **SC-54** A dual build for a new CACHE ignores the cache's size cap, so small corpus machines reach it (r289).
- **SC-55** A STATUS file is appended by the jobs only; nobody edits it in place (r299).
- **SC-57** No planted copy lies inside a tree while a suite runs in it: suites enumerate files, and the plant turns them red (r326).
- **SC-58** An injector subject: time ONE plant run before queueing the batch, and run only the mode the row's suite uses (r324: 6 to 7 minutes a plant against 2).
- **SC-59** Run the kit's sweep once on 5 patterns with EACH flag set the round will use before leaving its jobs alone (r328: three of six died on an argument).
- **SC-60** On the Mac, the coordinator's mech runs use `KEEP=1` and post each row's NEW FAIL lines (beyond the clean tree's) to STATUS: the clean tree's g2win arm is red there on host floors, so every g2win row reads ANOMALY and, without KEEP, the per-row logs that say WHICH check caught it are deleted. Also post the plant compile census in STATUS before critics launch, and queue the mech run for the plants a finding hinges on FIRST (kit r391, r397).
- **SC-61** More than about ten mutants go into ONE build, chosen by an environment variable; switch 0 must be green (r416: 75 mutants in one build). The check lens is launched when the plant runs are DONE; a survivor runs every suite that names its flag or text (grep) before it is called unseen.
- **SC-62** The subject will be TIMED on a frozen list: census that list itself at setup (each judged row compiled, its emitted arm read, the edge lengths run), not only the population the design used.
- **SC-63** A plant is a copy of `src/` and the objects with the edited files recompiled and relinked (seconds), not a copy of the tree, unless a suite must run inside it (r445: 94 mutants and the fix trial).
