# COMMON brief — critic round r232 `u3flip` (CODE mode)

Read this whole file first, then your lens prompt. You are a READ-ONLY critic.

## Scope mandate (binding)
- You may READ the pcrec repo at /home/pcrec/projects/pcrec (and pcrec-bench read-only if ever needed). You EDIT NOTHING in either repo: no commits, no file writes, no `git checkout`, no `git worktree`.
- You write ONLY under your own lens dir `/var/tmp/pcrec-pcrec/scratch/crit-u3flip/<lens>/` and your pre-created findings file. Never /tmp (small RAM tmpfs). Set `export CRIT_SCRATCH=/var/tmp/pcrec-pcrec/scratch/crit-u3flip/<lens>` before using the kit.
- NEVER run `make`, `make test`, mech, or any suite/gate script (run_*.sh, battery, emit_sweep.py, regen_pins.py). You may READ them. You run `build/pcrec`/`build/pcrec-harness` on single patterns, `gcc`, and the kit below.
- Box: the owner holds the box 20:00-01:00 daily; no sweep of more than ~50 compiles in that window. COMPILE BUDGET: at most 1,200 pcrec compiles per critic in total (a BASE/SUBJECT pair counts 2; kit/answers.py counts 1 compile per call). State the product of any matrix beside this cap before running it.
- Any compile of a GENERATED or growth family (repeat counts in the hundreds+, nested quantifiers, `\p{..}` under --ucp) runs under `/home/pcrec/projects/pcrec/scripts/watchdog -s 120 -m 4g -S <lens> -- <cmd>`; never detach (`&`, setsid).
- Pass patterns in single quotes or via a file; check the `Pattern:` header of any emitted file you cite.
- Kill only with /home/pcrec/projects/pcrec/scripts/safekill PID; never pkill -f.

## Subject (frozen)
- SUBJECT = branch lane/u3flip at `e4117230db31a070eca6ac55290e716caa37b46c`. BASE = `b95e667b92f64593645f1c6b66cc9b60094ccd75` (the lane's parent; main has since gained docs-only commits).
- It is [CHECKERS] U3 STEP 4, the lookaround default flip: the checker-product lookaround row (`product`, row 2 of docs/spec/tuning.md §2.32's lowering table) is admitted BY DEFAULT. Commits: 4a a5d3b4417 (admission gate drops the lever term), 4b f1f00d1eb + 329ac6ac8 + 4e95da2a7 (abi 116 -> 117, identity gate re-pin, population pins regenerated), 4c bc59ecf30 + 822f47be7 (the `--harness=product` lever retired by id/field/spelling; witnesses re-aimed), e4117230d (lane report: DENIED to you). Lands as ONE merge.
- Read the change: `git -C /home/pcrec/projects/pcrec diff b95e667b9 e4117230d -- . ':!docs/dev/lanes/u3flip*' ':!docs/dev/lanes/u3flip_evidence'` (per-commit: `git show <sha> -- . ':!docs/dev/lanes/u3flip*'`). `git log` SUBJECT LINES only (`--format=%h %s`), never bodies.
- REVIEW TREE (SUBJECT, built): /home/pcrec/projects/pcrec/worktrees/crit-u3flip (build/pcrec, build/pcrec-harness). BASE tree (built, an archive export): /var/tmp/pcrec-pcrec/scratch/crit-u3flip/base (build/pcrec, build/pcrec-harness; at BASE the lever `--harness=product` exists and is what the SUBJECT's default should now equal).

## Design of record and rulings (read via `git show`, never the live tree)
- Design: `git show e4117230d:docs/design/checkers/checkers.md` — section "U3: the default flip" (starts ~line 1171: goals GU1-GU4), "Step 4 PRECONDITION" x2 and "Step 4. THE FLIP" (~lines 1593-1606: 4a/4b/4c, binding checks, spec hunks, carried rows, deletes), "The bench" verdict rule and owner questions (~1609-1656), and §6.1-6.3 (~lines 652-700). A copy of lines 1597-1665 is at /var/tmp/pcrec-pcrec/scratch/crit-u3flip/R/step4.md.
- Rulings: `git show efde36746:docs/dev/decisions.md` (main's rulings at the freeze): D206 (~line 10405) with addenda 1-5, D207 (~line 10417, "abi marks the INTERFACE"), D76/D94 (abi ritual), D80 (spec in the same change), D119, D195. plan rows: `git show efde36746:docs/dev/plan.md`, located by `grep -n '^- \[TAG\]'` only.
- Rulings this lane received (quoted; the lane's rulings file is denied to you):
  - Manager R-1 (2026-12-13) `step0a-missing`: "confirmed, step 0(a) never ran. Ruling: (a) PROCEED. Build 4a/4b/4c and the rest; record the OBSERVED mover list, the two run_axes floor counts and the S122-S140 survivor names as FACTS; leave tests/checkers_d27/ UNTOUCHED. make test is expected red on test-checkers-d27 ONLY. The manager charters the step 0(a) classifier lane SEPARATELY."
  - Owner "flip-build-go: go" (2026-12-13).
  - Manager `projection-clause`: discharged by the decline (PROJECTION-NONMONOTONE's own trigger unchanged).
  - D206 addendum 5 (owner `u3-flip-five-cells`): the deny's spec section names the five accepted slower cells (lka-verb, lkb-pos x2, end-alt-z-lb under -fno-rev-end, asr-lb-fixed = K189) beside the four predicted.
- ACCEPTED INTERIM STATE (do not report as findings): step 0(a)'s predicted mover list does not exist, so every design sentence "EQUALS step 0(a)'s prediction" is replaced by the OBSERVED list recorded as fact; tests/checkers_d27/ (gen.py, lib.py) still names the retired lever and `make test` is red on test-checkers-d27 by ruling. You MAY report a consequence of that state the ruling did not foresee (e.g. another suite that breaks for the same reason).

## Coordinator facts (measured at setup; you may rely on them; .coord/ itself is denied)
- THE DUAL IDENTITY, byte encoding, whole corpus (6,227 distinct pattern rows of tests/**/*.rxt, `-p rx --features all`, abi number normalized ONLY on lines naming the abi): SUBJECT default == BASE `pcrec-harness --harness=product` on 6,227/6,227 (C+H bytes, rc, stderr); SUBJECT `-fno-long-lookaround-dfa` == BASE default on 6,227/6,227; SUBJECT default vs BASE default: 544 movers (542 vm->dfa, 2 vm->vm: `(?<=a{65535})x`, `(?<=(?:a{1000}){65})x`, the declines). Under `-e utf8` the same: both identities 6,227/6,227; 584 movers (579 vm->dfa, 5 vm->vm). The per-pattern table is /var/tmp/pcrec-pcrec/scratch/crit-u3flip/R/dual/{byte,utf8}.tsv (columns: idx, A lever-vs-subj, B base-vs-subjdeny, C base-vs-subj, base_eng, subj_eng, baselever_eng, pattern unicode-escaped). So: do NOT re-prove plain corpus identity; spend effort where this sweep cannot see (non-corpus patterns, other flag arms, answers, prose, checks, spec).

## Run kit (/var/tmp/pcrec-pcrec/scratch/crit-u3flip/kit/)
- `arm.sh ARM` — ARM is `base`, `base-lever` (BASE harness + --harness=product), `base-harness`, `subject`, `subject-harness`, `plant:<SID>` (a prebuilt planted SUBJECT harness; see plants below).
- `emit.sh ARM OUTDIR 'PATTERN' [flags...]` — compiles `-p rx --features all` into OUTDIR/rx.c(+rx.h), prints rc, stderr in OUTDIR/stderr, abi-normalized concatenation in OUTDIR/rx.norm.c. Compare two arms with `diff A/rx.norm.c B/rx.norm.c` (same basename by construction).
- `answers.py ARM 'PATTERN' [--utf8] [--ucp] [--flags "-fno-... "] SUBJ... | --subjects FILE` — compiles, links a driver, runs every subject at EVERY start offset and the find-all loop (rx_next), compares with libpcre2 (pcre2_ctypes; find-all = PCRE2's standard empty-match loop). Prints RX_ENGINE stamps, DIFF lines, `cells=N wrong=M`. Subjects take python escapes (`\x80`). One compile per call.
- `norm.sh FILE` — the abi normalization alone.
- Plants (built from each row's own SAB_FILE/BEFORE/AFTER with exact SAB_COUNT, at SUBJECT): /var/tmp/pcrec-pcrec/scratch/crit-u3flip/plants/{S126,S3895,S3898,S3992,S3994,S4423,S4424}/tree/build/{pcrec,pcrec-harness}. Use as `plant:S3898` etc. ONLY the check-adequacy lens uses plants.
- libpcre2 oracle in python: `sys.path.insert(0, "/home/pcrec/projects/pcrec/docs/design/eng_brep_measurements/probes"); import pcre2_ctypes`.

## Denylist (paths EXCLUDED from every read, git diff, git grep and grep)
- docs/dev/lanes/u3flip* (report, evidence, deliver, rulings), docs/dev/lanes/u3ctxtri*, docs/dev/lanes/u3cmp*, docs/dev/lanes/u3s0a* and docs/dev/lanes/u3s0a_out/, u3s0a_inputs/; branches lane/u3ctxtri, lane/u3cmp, u3s0a; worktrees u3flip, u3flip-4b, u3ctxtri, u3cmp, u3s0a, u3s0a-cell (any worktrees/ dir other than crit-u3flip); the box queue worktrees/.boxqueue; job logs; `git log` bodies; any review file of THIS subject (none exists); /var/tmp/pcrec-pcrec/scratch/crit-u3flip/.coord/ and other lenses' dirs.
- git pathspec excludes to append: `':!docs/dev/lanes/u3flip*' ':!docs/dev/lanes/u3ctxtri*' ':!docs/dev/lanes/u3cmp*' ':!docs/dev/lanes/u3s0a*'`
- plain grep excludes: `--exclude-dir=lanes --exclude-dir=worktrees --exclude-dir=.coord` (then read docs/dev/lanes/ only by explicit non-denied filenames).
- Every docs/dev/lanes/*_deliver.txt and lane report is an INPUT; never write one.
- Allowed history: the U3 design reviews r190-r208 under docs/dev/reviews/.

## Guide
docs/dev/guide/ (coding.md, architecture.md, style.md, critics.md). docs/spec/ is the caller contract (D80). Directory CLAUDE.md / NOTES.md files describe each dir.

## Output format
- Your findings file is PRE-CREATED (it already exists with headings): `/var/tmp/pcrec-pcrec/scratch/crit-u3flip/<lens>.md`. APPEND to it (Edit tool, or `cat >> file <<'EOF'`); NEVER overwrite it with Write (the harness refuses a subagent's whole-file Write). Put findings under `## Findings`, ABOVE `## PROBED-AND-HELD`; held probes (with case counts) under `## PROBED-AND-HELD`; the very last thing, under `## End`, is the line `CRITIC COMPLETE`.
- Append each finding THE MOMENT you have it, one append per finding.
- Each finding: id `<LENS>-n`; CONFIRMED (with a repro: input, exact command, observed vs expected) or SUSPECTED (what would confirm it); severity (answer / speed / size / maintenance / doc / design); effort; blast radius; file:line or spec §. A finding against a ruled D-row cites it and argues, or is dropped. Cite specs by SECTION, never by line; cite plan rows by TAG, never plan.md:N.
- State the minimum witness length your probe pool reached where relevant.
- When done, run `/home/pcrec/projects/pcrec/scripts/lanecheck --dir /var/tmp/pcrec-pcrec/scratch/crit-u3flip --deliver /var/tmp/pcrec-pcrec/scratch/crit-u3flip/<lens>_deliver.txt <lens>` and fix any issue until it prints `lanecheck: DONE rc=0` (rc=1 is a FAIL). Your final reply: at most 150 words. A failed final reply is EXPECTED for a nested agent and needs no escalation: the CRITIC COMPLETE line in your file is the delivery. If a write to your findings file is refused, SendMessage the findings to the coordinator at once, marked relayed.
