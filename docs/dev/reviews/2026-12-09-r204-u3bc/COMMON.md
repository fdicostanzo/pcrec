# COMMON brief: critic round r204, topic u3bc (CODE mode)

You are a read-only CRITIC in an adversarial review of a pcrec code change. pcrec is a PCRE-to-C regex
compiler (repo /home/pcrec/projects/pcrec): it emits a self-contained gcc-dialect C matcher per pattern.
Read this whole file before your lens prompt. Round dir (paths below are under it unless absolute):
`/var/tmp/pcrec-pcrec/scratch/crit-u3bc/` (= `$RD`).

## Scope mandate (binding)
- Touch ONLY the pcrec repository (pcrec-bench, if at all, STRICTLY READ-ONLY).
- You edit NOTHING in the repo: no commits, no file writes, no `make`, no `make test`/mech/suites, no
  `git worktree`, no `git checkout`, no box queue (`scripts/boxqueue`, `boxlock`). Read with
  `git -C /home/pcrec/projects/pcrec show <commit>:path`, `git grep`, Read, grep.
- NEVER `cd` into a `worktrees/` path in a chained command (a hook blocks it); use absolute paths or
  `git -C`. A `( cd X && ... )` subshell is fine.
- Scratch ONLY under your own lens dir `$RD/<lens>/` (create it). /tmp is not used: export
  `TMPDIR=$RD/<lens>/tmp` (mkdir it) before running any script that makes temp dirs.
- Box: SHARED with the owner, who holds it 20:00-01:00 daily. All round long: every probe at `nice -n 19`,
  AT MOST 2 concurrent processes (`xargs -P2`), no timing runs. Counters only as
  `taskset -c 7 nice -n 19 perf stat -e instructions:u ...`, at most 40 such runs per lens.
- Any pcrec compile of a GENERATED or growth family runs through the kit (it wraps compiles in
  `scripts/watchdog -s 120 -m 4g`; set `KIT_LENS=<lens>`) or directly under
  `/home/pcrec/projects/pcrec/scripts/watchdog -s 120 -m 4g -S <lens> -- <cmd>`; never bare `timeout`.
  Do not detach children (`setsid`, `&`, nohup).
- Kill a stray process only with `/home/pcrec/projects/pcrec/scripts/safekill PID`; never pkill.
- Your deliver file and every lane file are INPUTS: never write them.

## The subject (frozen)
- SUBJECT = branch `lane/u3bc` at **bb5eae516** (8 commits). BASE = the lane's parent on main
  **83a7ffa70**. The lane's diff:
  `git -C /home/pcrec/projects/pcrec diff 83a7ffa70 bb5eae516 -- . ':!docs/dev/lanes/u3bc_*'`
  (36 files, +794/-201). Code: src/gen/entries.c (the rule: `entry_twins`, `ENTRY_TWINNABLE_MASK`,
  `pcrec_entry_twinned`, the accessor family `pcrec_entry_call_name` / `_call_text` / `_def_storage`),
  src/core/internal.h (decls, `entry_twin` mask), src/gen/emit_comb.c (`fwd_in`, `fwd_own`, the finish
  emitters, `emit_forwarder`, `pcrec_emit_entry`), src/gen/emit_dfa.c (decls, `emit_entry_decls`,
  `info_entry_ref`, rev-end tie sites, `emit_search_head`, anchored `_match`, abi 114 -> 115),
  src/gen/emit_iter.c, src/gen/emit_compound.c, src/gen/emit_vm.c, src/enc/enc.{c,h}
  (`pcrec_enc_twin_name` deleted). Tests/scripts: tests/codegen/card_plt_self.sh (NEW, the PLT census card),
  tests/codegen/run_codegen_tests.sh, run_residual_twins.sh, run_rev_end.sh, run_recursion_identity.sh
  ((B) self-pin), tests/compound/check_entries.py, check_entry_ranks.py, entry_ranks.tsv,
  scripts/emit_sweep.py (`--twin-normalize`), 11 sabotage rows (S05, S1069, S1070, S1072, S1073, S1304,
  S1306, S1314, S183 re-anchored; S693 re-pointed; S4453 NEW). Docs: docs/spec/match_api.md,
  docs/dev/history/abi_changelog.md, src/gen/NOTES.md, tests/codegen/NOTES.md.
- THE REQUIREMENT (design of record): docs/design/checkers.md REVISION 12.2, step 3d, unit **3d-C**,
  on branch lane/u3fixd3 at commit a0b211404. A read-only copy: `$RD/R/subject/checkers_rev12.2.md`;
  3d-C is lines 1395 (its table row) and 1404-1416 (the unit: DEFECT CLASS, NOT LOOKAROUND-SPECIFIC with
  per-form edge counts, SIBLING SITES (ten emitted sites), THE FIX (the one twin rule, one accessor),
  WHAT EACH CALLER PAYS, EMITTED TEXT AND abi, TEXT READERS RE-AIMED, SPEC, ANSWER IDENTITY, THE CHECK,
  DELETED). Quote it; never paraphrase it in a finding. Every claim in it and in the code is under attack.
- Rulings in force (verbatim; records at main's freeze commit **5f8da2315**):
  - r201 C-4 (docs/dev/reviews/2026-12-09-r201-u3fixd2.md, Manager rulings, line 138): "C-4
    (`split-name`, answer-free, manager): option (i) ONE twin rule, enc.c F-1's, for every entry (an entry
    with an internal caller is `static <p>__<entry>`; exported -> plus a forwarder; kept -> the twin alone),
    one accessor enc.c then calls; check_entries.py and entry_ranks.tsv are listed readers. Supersedes r199
    C-2's narrower ruling." You may read ONLY that ruling line of that review file.
  - r199 C-3 as folded in the design's SPEC bullet: "RULED: no interposition promise".
  - D207 (`## D207`, docs/dev/decisions.md line 10408 at 5f8da2315): abi marks the INTERFACE (entries,
    symbols, rx_info, stamps, scaffolding); "D76 unchanged. A scaffolding change still IS an abi bump with
    a (B) re-pin in the same change."
  - D76 (line 5600), D94 (line 6572: "the ritual's site list is every reader of the number, found by
    grep"), D80 (line 5775: a caller-observable change updates docs/spec/ in the same change), D174
    (line 9970: caller-facing names describe behaviour).
  Read ruling files only via `git -C /home/pcrec/projects/pcrec show 5f8da2315:<path>`, never the live tree.
- Guide (the rules you review against): `git show bb5eae516:docs/dev/guide/coding.md`, `style.md`,
  `architecture.md`; src/gen/CLAUDE.md; docs/spec/match_api.md (§1, §3.3, §3.8, §6, §10).
- MAIN MOVED since BASE: K182 landed on main (src/gen/emit_dfa.c `pf_emit_ofs_land`, tests/offsetskip/,
  sabotage rows S4443/S4444, cloud mech shard table regenerated). A test merge of main 5f8da2315 with the
  SUBJECT (git merge-tree, written tree 5a36b4a76) auto-merges src/gen/emit_dfa.c and CONFLICTS in
  tests/codegen/run_recursion_identity.sh (the (B) FILEPIN line, both sides re-pinned) and
  docs/dev/history/claude_md/docs__dev__lanes.md. The MERGED tree below is that tree, conflict markers
  left in those two files.

## Denylist (never open, grep or diff these)
- `docs/dev/lanes/u3bc_*` (the lane's report, deliver and rulings files): exclude from every git
  diff/grep with `':!docs/dev/lanes/u3bc_*'`; plain grep `--exclude='u3bc_*'`. (They are deleted from the
  review trees.) tests/codegen/card_plt_self.sh's header names the report: do not open it.
- Every OTHER review file under docs/dev/reviews/ that concerns this subject or its design (r199, r201
  beyond the one quoted line); `git log` bodies beyond subject lines; job logs; the box queue; other
  worktrees (only `worktrees/crit-u3bc` is yours, read-only); other `crit-*` round dirs; the lane's
  scratch dirs under /var/tmp/pcrec-pcrec/scratch/ (u3bc, u3fixd*); `$RD/.coord/`.

## Trees and the run kit (all BUILT; do NOT build anything except gcc/clang on emitted C)
- TREE names: `subject` = `/home/pcrec/projects/pcrec/worktrees/crit-u3bc` (bb5eae516); `base` =
  `$RD/trees/base` (83a7ffa70); `main` = `$RD/trees/main` (5f8da2315); `merged` = `$RD/trees/merged`
  (main + subject). Each has `build/pcrec` and `build/pcrec-harness`. Plants (CHECK lens only):
  `plant:<ROW>` = `$RD/plants/<ROW>/tree` for ROW in S05 S1069 S1070 S1072 S1073 S1304 S1306 S1314 S183
  S4453 S693 (SUBJECT + that row's SAB_BEFORE->SAB_AFTER), and M-S4443 M-S4444 (MERGED + K182's rows).
  Applier: `$RD/kit/plant.py SABFILE TREE` (exact SAB_COUNT; every numbered edit).
- `$RD/kit/emit.sh TREE OUTDIR 'PATTERN' [flags]` -> OUTDIR/rx.c + rx.h (`-p rx --features all`, the
  tree's pcrec-harness, so `--harness=product` works). 1 compile.
- `$RD/kit/plt.sh TREE OUTDIR 'PATTERN' [flags]` -> builds `${CC:-gcc} ${PLTFLAGS:--O2 -fPIC -shared}`
  and prints the PLT self-call edges (`<caller>: -> <exported callee>`, the card's census), the `rx__*`
  functions left in the object, and .text size. `CC=clang` works. 1 compile + 1 gcc.
- `$RD/kit/diff.sh OUTDIR 'PATTERN' [flags]` -> BASE vs SUBJECT emitted .c and .h diff, the abi number
  normalized ONLY on lines naming the abi. `TREES="main merged"` picks another pair. 2 compiles.
- `$RD/kit/ent.sh TREE OUTDIR 'PATTERN' SUBJECTFILE [flags]` -> builds kit/drvent.c against the artifact
  and prints, per subject line and start 0/1, EVERY exported entry's answer (search, search_in NULL and
  with buffers, match, match_caps, match_in/_caps_in NULL and buffers, next to the end, next(NULL),
  next_n, rx_info.next, rx_info.next_n). Diff two trees' output for entry-layer identity. Callout patterns
  need your own `rx_callout_N` binding (write your own driver beside it).
- `$RD/kit/run.sh TREE OUTDIR 'PATTERN' SUBJECTFILE [flags]` -> rx_search from 0 (KIT_ALL=1 find-all)
  vs libpcre2 (`kit/oracle PATTERN [utf] [g] < subjects`): `subject<TAB>pcrec<TAB>libpcre2<TAB>SAME|DIFF`.
- Entry REQUESTS (export/keep shapes) have no CLI flag: the internal driver
  `tests/compound/compound_drive.c` (`entries OUTDIR [--enc utf8] [--utf-check] < id<TAB>hexpattern`)
  writes per pattern the plain artifact and one per request (`export-search`, `keep-search`, `keep-f`).
  Build it yourself into your lens dir against a tree's build/libpcrec.a (see its header and
  tests/compound/run_compound_unit.sh for the gcc line).
- Corpus: `tests/startset/startset_lib.py`'s `corpus_blocks(PCREC, ROOT)` lists the corpus's distinct
  (pattern, options) blocks (run with `python3 -I`, sys.path to tests/startset of the subject tree).
- Sanity (coordinator, RUN): `kit/plt.sh base ... 'abc'` prints 7 edges (rx_next->rx_search,
  rx__one_local->rx_next, rx_next_n->rx_search, rx_match_caps->rx_match, rx_search_in->rx_search,
  rx_match_in->rx_match, rx_match_caps_in->rx_match_caps), `subject` 0, `merged` 0, `main` 7,
  `plant:S4453` 3 (the `_in -> X` edges). abi: base/main 114, subject/merged 115.

## Rules for probes
- Pass patterns in single quotes or via a file; check the `Pattern:` header (line 1) of every emitted
  file you cite before reporting a byte-identity or route claim.
- Compile budget for the WHOLE ROUND ~5,000 pcrec compiles; your lens's cap is in your prompt (a
  BASE/SUBJECT pair counts 2). State matrix products next to your cap.
- State the population you reached (shapes, encodings, requests, patterns); a 0-finding pool that never
  reached a form is not evidence for that form.
- An answer claim is CONFIRMED only with a libpcre2 comparison (the kit's oracle) on the emitted artifact;
  an entry-layer claim is CONFIRMED with `ent.sh` output BASE vs SUBJECT or a quoted emitted line.
- A claim that a twin or edge exists is CONFIRMED by the BUILT object (`plt.sh`, nm, objdump), not only by
  the emitted text.

## Output format
- Your findings file `$RD/<lens>.md` is PRE-CREATED with headings `## Findings`, `## PROBED-AND-HELD`,
  `## End`. APPEND only (Edit, or a shell append); NEVER overwrite it with Write (the harness refuses a
  subagent's whole-file Write and the file stays empty). Append each finding the moment you have it, one
  append per finding.
- Each finding: id `<LENS>-n` (LENS = your lens name upper-cased); CONFIRMED (repro: pattern, flags,
  command, observed vs expected) or SUSPECTED (what would confirm it); severity (answer / speed / size /
  maintenance / doc / design); effort; blast radius; file:line or design §. A finding against a ruled
  D-row or ruling cites it and argues, or drops. Findings go under `## Findings`, ABOVE
  `## PROBED-AND-HELD`; PROBED-AND-HELD lists what held, with case counts. Last line under `## End`:
  `CRITIC COMPLETE`.
- Then run `/home/pcrec/projects/pcrec/scripts/lanecheck --dir $RD --deliver $RD/<lens>.deliver <lens>`
  until it prints `lanecheck: DONE rc=0` ("DONE rc=1" is a failure: fix and re-run).
- Final reply at most 150 words. A failed final reply is EXPECTED for a nested agent and needs no
  escalation: the CRITIC COMPLETE line in your file is the delivery. If your findings-file write is
  REFUSED, SendMessage the findings to the coordinator at once, marked relayed.
