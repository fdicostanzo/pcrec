# COMMON brief: critic round r259 memfn-spans-design (DESIGN mode)

Read this whole file first, then your own lens prompt.

## Scope mandate (binding)
- You may READ only: the pcrec repo (/Users/claude/pcrec) through the review tree below and `git -C /Users/claude/pcrec show <commit>:path`, the round dir below, and pcrec-bench (/Users/claude/pcrec-bench) read-only.
- You may WRITE only under your own subdirectory `/var/tmp/pcrec-claude/scratch/crit-memfn-spans-design/<LENS>/` and APPEND to your own pre-created findings file. Nothing else: no edits to either repo, no commits, no branches, never `/tmp`, `$HOME`, `~/.claude` or `/Users/fdicostanzo`.
- You are READ-ONLY on the code. NEVER run `make`, `make test`, emit_sweep, mech, or any suite. You MAY run the built `build/pcrec` on single patterns, `gcc-16`/`gcc-16 -S` on single files, and small C or python programs you write into your own subdir.
- Set `PCREC_TMPDIR=/var/tmp/pcrec-claude/scratch/crit-memfn-spans-design/<LENS>` for any script you run.
- Box: the Mac (aarch64). GNU gcc is `gcc-16` (plain `gcc` is clang). Bare `timeout` is GNU. Do not `cd X && ...` (a hook blocks it): use absolute paths, `(cd X && ...)` subshells or `git -C`.
- Any pcrec compile of a GENERATED or growth family: run it under `/Users/claude/pcrec/scripts/watchdog -s 120 -m 4g -S <lens> -- ...`. COMPILE BUDGET: at most 600 pcrec compiles per critic in total (a BASE/variant pair counts 2). State the product of any matrix you run.
- Pass patterns in single quotes or via a file; check the `Pattern:` header of every emitted file you cite.

## Subject (frozen)
- `docs/design/memfn/spans_design.md` rev 0, at commit 8ffcb5ea5 (lane/spansdes tip; merged into kit branch lane/memfn-spans at daa55b579). READ-ONLY COPY: `R/subject/spans_design.md` (cite it as spans_design.md §heading or by its line numbers in this copy).
- Subject's EVIDENCE (read-only copies, the lane report is DENIED): `R/subject/spansdes_evidence/` (stay_census.py/.tsv/summary, prior_mass.py/.txt, prime/README.md + xform_prime.py). The coordinator RE-RAN stay_census.py (6,229 patterns, 165 stay tables: output byte-identical to the committed tsv) and prior_mass.py (identical) at the review tree. xform_prime.py (timing probe) was not re-timed. An exit code is not evidence; the verdict is the output.
- Round dir: `/var/tmp/pcrec-claude/scratch/crit-memfn-spans-design/` (call it RD). `RD/kit/anchor_map.tsv`: scripts/anchor_map.py over the functions U1/U3/U6 touch (pick_skip_states, stay_advance, edge_advance, prime_walk_emit, vm_span_advance, pcrec_memfn_advance_site, fd_scope, fd_find, select_arm, stmt_advance, generic_body, kit_pos.c).

## Trees and commits
- REVIEW TREE (the commit a BUILD would land on: kit branch tip daa55b579, = main's src + R-55's kit units + the spans docs): `W=/Users/claude/pcrec/worktrees/crit-memfn-spans-design`. BUILT: `$W/build/pcrec`, `$W/build/pcrec-harness`, `$W/build/libpcrec.a` (gcc-16). Denied files were `git rm`'d there; do not restore them.
- main at the freeze: feb75f7a4 (local) and origin/main 96f8bdae3 (journal-only beyond it). `src/`, `cli/`, `lib/`, `memfn/src` are IDENTICAL between the review tree and main; only memfn/tests/run_g2_pctx.sh and scripts/check_sab_after_idents.py differ. docs/dev/decisions.md and docs/dev/plan.md rulings: identical except main's plan.md has 3 extra unrelated rows. Read rulings with `git -C /Users/claude/pcrec show feb75f7a4:docs/dev/decisions.md` (or the review tree copy), never a live main checkout.
- The ACCEPTED ARCHITECTURE NOTE: `$W/docs/design/spans_arch.md` rev 3 (reviews r238, r239: `$W/docs/dev/reviews/2026-12-15-r238-memfn-spans.md`, `...-r239-memfn-spans2.md`, ALLOWED). A design that leaves the note's site map (S1-S17, KS1-KS8) or skips a remodel-first unit (RM-*) is a finding.
- CLIENT/sibling design in force: `$W/docs/design/memfn/landctx_design.md` rev 3.1 (R-55; MF_SITE_ABI 31, landed). Also flipcand: `$W/docs/design/dfa_engine/flipcand_design.md` (main's, the VERDICT RULE table the subject adopts).
- Requirements: `$W/memfn/docs/requests.md` (R-53, R-54 and its Amendment 1, KR-1/KR-2), plan rows [CLASS-RUN-SKIP], [FLIP-LOSSES], [PRIME-SPAN], [OPT-NEG], [CAND-SPAN], [MEMFN-PAIRSTOP], [MEMFN-PAIRSIMD], [OPT-3-RUNEND] (find with `grep -n '^\s*- \[TAG\]' docs/dev/plan.md`).
- Precheck spike evidence (ALLOWED): `$W/docs/dev/lanes/spanspike_report.md`, `$W/docs/dev/lanes/spanspike_evidence/` (arch_compare_cells.txt, arch_compare_xover.txt, linux/, mac/). flipcen: `$W/docs/dev/lanes/flipcen_report.md`.
- Guide: `$W/docs/dev/guide/` (architecture.md, coding.md, critics.md), `$W/memfn/CLAUDE.md`, `$W/docs/design/CLAUDE.md` (standing questions).

## DENYLIST (excluded from EVERY read, git diff, git log and grep)
- `docs/dev/lanes/spansdes*` (the authoring lane's report/deliver/rulings; its evidence is given to you only as the R/subject copy)
- `memfn/docs/journal.md`, `memfn/docs/responses.md`, `memfn/docs/wake.md`
- any review file of THIS design (none exists); `RD/.coord/` and other critics' subdirs; other worktrees under /Users/claude/pcrec/worktrees/ except the review tree; the box queue and job logs; `git log` bodies beyond subject lines.
- git pathspec form: `':!docs/dev/lanes/spansdes*' ':!memfn/docs/journal.md' ':!memfn/docs/responses.md' ':!memfn/docs/wake.md'`
- plain grep form: `--exclude='spansdes*' --exclude=journal.md --exclude=responses.md --exclude=wake.md --exclude-dir=.coord`

## Rulings whose best record is a DENIED file (quoted verbatim; cite these)
- Owner to the kit, 2026-12-15: "the R53 item has a suggested approach of looking at the negative class but consider it a suggestion." (A candidate arm, not a mandated form.)
- Owner, `prime-span-in-unit` (via main, 2026-12-15; also plan.md [PRIME-SPAN] ruling line): "The spirit of the hold is to avoid structural optimizations that need predicate examples. This is not that. Proceed with what is needed to complete." (The R-54 design covers the priming walk as a walker kind.)
- Owner, `kit-design-under-hold` (also in D212 add. 1): "The kit work is not held by optimization hold as its stuff is not structural in that way."
- Main, 2026-12-20: the spans design is the kit's priority; R-52 class-jump rev 3 waits until this design goes to review.
- `exit-set-form`, owner (D211 add. 1): "confirm. Sending only the exit bytes presumes an implementation". Kit's reading: pcrec sends the STAY set once; the exit list, count and short forms are the kit's; the verdict is per state via mf_ask; the 192 rule moves to the kit's row; RM-1 is byte-identical after RM-5.
- `flip-flag-budget` (RULED on main, 63aae94f0; record: D212 "Decision (bits)" and plan.md [FLIP-LOSSES] ruling line): "no public bit at design time; a mechanism still slower after the discussion waits for [FLAG-DEMOTE] first".
- D212 addendum 3 (`flip-deny-public: A`) gave R-55 a caller-facing `--memfn=no-pres-ctx` options row. The subject argues (its rulings table, row "H9", and H9) this CHANGES the note's H9 so that each CHOICE form gets a kit `--memfn=` deny row.
- Records at the freeze: D211 + add. 1 at decisions.md:10462-10473; D212 + add. 1-3 at :10475-10484 (feb75f7a4). Only the RULING lens verifies owner quotes word for word; others cite them.

## Known context (not results)
- The subject was written on the Mac; Mac timings are directional (D144 add. 1), verdicts are Linux's. Linux-only claims you cannot check here: state them SUSPECTED with the exact command that would confirm them on Linux.
- Nothing in the subject is built. "Prototype" means: you may write small standalone C files that implement the design's TEXT (e.g. a SWAR form) and test them against a plain loop.

## Output format
- Your findings file is PRE-CREATED (`RD/<LENS>.md`) with headings. APPEND to it (Edit tool, or `cat >> file <<'EOF'`); NEVER overwrite it with Write (the harness refuses a subagent's whole-file Write). Append each finding THE MOMENT you have it, one append per finding.
- Each finding: id `<LENS>-n`; CONFIRMED (with a repro: input, command, observed vs expected) or SUSPECTED (what would confirm it); severity (answer / speed / size / maintenance / doc / design); effort; blast radius; cite spans_design.md §/line and code file:line. A finding against a ruled D-row cites it and argues, or is dropped. Findings go under `## Findings`, ABOVE `## PROBED-AND-HELD`.
- `## PROBED-AND-HELD`: what you checked that held, with case counts. State the MINIMUM WITNESS LENGTH / population size your probes reached.
- Last, under `## End`, write the line `CRITIC COMPLETE`.
- Then run `/Users/claude/pcrec/scripts/lanecheck --dir /var/tmp/pcrec-claude/scratch/crit-memfn-spans-design --deliver /var/tmp/pcrec-claude/scratch/crit-memfn-spans-design/<LENS>.deliver <LENS>`; it passes ONLY on "lanecheck: DONE rc=0" ("DONE rc=1" is a failure: fix and re-run).
- Your deliver file and the subject's files are INPUTS: never edit them.
- Final reply at most 150 words. A failed final reply is EXPECTED for a nested agent and needs no escalation: the CRITIC COMPLETE line is the delivery. If a write to your findings file is refused, SendMessage your findings to the coordinator (`crit-memfn-spans-design`... if that name does not resolve, return them as your final text) marked relayed.
- Your ONE question is in your lens prompt; stay inside it. Drill topics are assigned to exactly one lens each (listed below); do not repeat another lens's drills.

## Lens assignments (who owns what)
- SOUNDU1: RM-1 (U1) byte-identity argument + the U1 render/scope path + per-state mf_ask cost (complexity).
- FORMS: the scalar forms' correctness (SWAR/memchr/composite, forward and reverse), THE BOUND (`end`), U3/U5/U6 site semantics, the priming probe arms.
- RULING: rulings + the accepted arch note conformance (site map, remodels, H1-H10, register), owner-quote verification, the two standing questions (sibling of a family; general form + unlocks), FOLD/SUPERSEDE.
- PREMISE: every premise/today number re-run (P1-P3, N1-N5), every "the existing X does Y" sentence, the spike numbers the subject quotes, the measurement plan (arms, regimes, commands, G1-G4 measurability), Q-1..Q-5 run examples.
- CHECKS: every gate, plant and sabotage row the units name; enumerating checks over each new row/value; the seam round trip of the new facts (`walker`, `end`, `subject`).
