---
name: pcrec-critic
description: Run an adversarial critic round on a pcrec (or memfn kit) DESIGN document, CODE change, or both, or on an ARCHITECTURE note (the pcrec-architect skill's output). The manager launches one opus COORDINATOR agent that freezes the subject, picks lenses, launches blinded read-only critics, verifies their findings and drafts the review with PROPOSED dispositions; the manager rules them, files the review and launches the fixes. Use before the design step (architecture), before a build go (design) or before landing (code). Args: arch|design|code|both, the subject (doc path, branch or commit), a topic name.
---

# pcrec critic round

A critic round reviews a DESIGN document, a CODE change, or both, or an
ARCHITECTURE note (mode `arch`, written by the `pcrec-architect` skill), against the
living guide `docs/dev/guide/` (coding, architecture, style, critics, addenda).
The guide holds the rules critics review against; this skill holds the
procedure. When the two disagree, the guide wins and you fix the skill.

This file is what every round needs. The rest sits in files beside it, read only
when a row below sends you there. Rules there carry ids (`SC-4`, `SIM-2`): cite
the id in a brief, a draft or a process note.

| when | read | before |
|---|---|---|
| you are the coordinator, any mode | `briefs.md` | writing COMMON (section 5) |
| mode `code` or `both` | `setup_code.md` | building anything (section 3) |
| mode `design` or `both` | `setup_design.md` | re-running evidence or briefing (section 3) |
| mode `arch` | `arch_mode.md`, whole | the freeze (section 3) |
| you picked a lens from the table in section 4 | that lens's heading in the file its row names | writing that critic's brief |
| the subject is under docs/design/predicates/ or docs/dev/pred/ (design mode) | `predicate_rounds.md` | picking lenses |
| you want the incident behind a rule, or mean to change or drop one | `provenance.md` | editing the rule |

`R` below is the round dir, `$PCREC_TMPDIR/scratch/crit-<topic>/`.
No `rm` on a path holding a variable, a glob or `$(...)`, `$R` included (D216): use fresh directories. The coordinator puts this line in every critic's and verifier's brief.

## 1. Roles

| role | who | does | never |
|---|---|---|---|
| **launcher** | the manager | names subject, mode and topic; launches the coordinator; rules every disposition; launches fix lanes; accepts or declines proposed skill/guide changes | tells the coordinator any known finding (it must stay blind) |
| **coordinator** | ONE opus agent, background | sections 3-8: freeze, profile, lenses, briefs, launch, monitor, verify, draft, meta-monitor | rules dispositions; edits code; commits; merges |
| **critics** | 2-5 agents launched BY the coordinator | one narrow question each, read-only, findings to a file | run `make` or suites; edit either repo |
| **verifier** | one agent launched by the coordinator, or the coordinator itself (section 6.2) | re-runs every CONFIRMED finding that would change code or a design | trusts a critic's consequence claim |

A fresh coordinator is cheaper per turn than the manager's large context and is
blind by construction. Subagents can launch subagents, but a nested agent's final
reply may NOT reach its parent: everything that matters travels as FILES, and a
missing file gets one SendMessage asking for it.

## 2. Launch (manager)

1. **Topic.** Unique per DAY across main and the kit (the kit's start `memfn-`). A design round's topic differs from its arch round's: `<topic>-design`.
2. **Number.** The LAUNCHER assigns the review number N in the launch prompt; a coordinator never negotiates it, and never SendMessages an ended agent for a non-essential question (it resumes that agent's whole context).
3. **Fetch.** Run `git fetch origin` before launch.
4. **Launch one agent**: `model: opus`, background, name `crit-<topic>`, prompt = "COORDINATOR critic round <topic> (<mode>). Read /home/pcrec/projects/pcrec/.claude/skills/pcrec-critic/SKILL.md sections 3-8 and follow them as the coordinator." plus: mode, subject, topic, N, the scope mandate (only the pcrec and pcrec-bench repos; scratch only under `R`; no edits to either repo), and the denylist paths the coordinator cannot know (lane report names, earlier reviews of this subject).
5. **Denylist wording.** Name the lane's REPORT files, and state whether its evidence directory is denied too. When the denylist covers a file the subject cites as a REQUIREMENT, say so and QUOTE the cited lines. An architect lane's `NAME_rulings.md` is the manager's ruling TO the lane, not its output: leave it off the denylist, or quote its entries.
6. Say NOTHING about known results. Then go about other work; the coordinator hands back one message when the draft is ready.
7. A timing instrument queued to decide a landing: HOLD its job until the round's FIX-NOW items land.
8. A round sized down to ONE critic still runs the bug-fix general-form lens, and on a new test section or script the launcher runs `make test-codegen` on the subject before landing (CHECK-19).

## 3. Freeze and profile (coordinator)

1. **Round dir.** Check that `R` is EMPTY or absent; if not, stop and ask the launcher for a new topic.
2. **Subject.**
   - code: `git rev-parse` the branch yourself (never a hash from prose); record `SUBJECT` and `BASE=$(git merge-base main SUBJECT)`. When the branch carries commits beyond the lane (an earlier unit, a merge of main), BASE is the LANE'S PARENT commit instead.
   - design: the document path AND the commit that holds it (`git log -1 --format=%H -- <doc>` on its branch); critics read that version. ALSO record the commit a BUILD would land on (normally main HEAD), build the review tree THERE and tell critics both; cited code that moved between the two is a finding.
   - arch: `arch_mode.md` AR-1.
   - When the launch says X lands before or after Y, run `git merge-base --is-ancestor` BOTH ways first; a premise the tree contradicts goes back to the launcher and into the draft.
3. **Frozen until the round compiles** (learnings §6). Record main HEAD and `origin/main` at the freeze and again at the end of setup, with the commits landed between. Copy plan rows and rulings with `git show <freeze>:path` (or `scripts/entry KEY --rev <freeze>`), never from the live tree.
4. **Rulings.** Freeze them too: main's decisions.md and plan.md commit. Locate each in-force ruling's RECORD at the freeze; one relied on with no record is a FREEZE NOTE in the draft. Re-diff them at EACH critic return and at hand-back, and report every change as FREEZE DRIFT. A ruling that lands mid-round: homed in the subject, its section gets a FRESH critic; not yet homed, it gets a HAND MAPPING under FREEZE DRIFT (what it settles, what it reopens, per finding).
5. **Trees.** Every tree of the round (review, BASE, per-commit, plants) is borrowed (D230), never a hand-made `git archive` export and never a worktree: `timeout 900 scripts/borrowtree --lane crit-<topic> --ref SHA --paths ':!DENYLISTED' --build --keep base` prints its path (under `R`); a plant is `--patch FILE` with the command after `--` and is gone when that ends. Build each ONCE yourself, UNLOCKED. Give every kept tree back before you hand the round back: `scripts/borrowtree --return crit-<topic> WORD` (`--list crit-<topic>` shows them). NEVER under `scripts/boxlock` (a waiter yields to every queue job). Critics run `build/pcrec` and `gcc -S` on single patterns, never `make`. Launch a probe lens only once its `build/pcrec` exists; a critic without a binary waits for it (poll every 10 min, up to 4 h) rather than ending source-only.
6. **Denylist** (D27 applied to review), in every brief: the lane's reports (`docs/dev/lanes/<lane>*`), review files on this subject, `git log` bodies beyond the subject lines, job logs, other worktrees, the box queue, `R/.coord/`, commit subjects later than the freeze in the git-status header a session shows, plus the launcher's list. How COMMON states it: BR-9 to BR-12.
7. **Setup by mode**: `setup_code.md`, `setup_design.md` or `arch_mode.md`. Check the RESULT of every setup command before launching: a hook-blocked pre-create silently skips the file.
8. **Profile**: what does the subject touch? Several can apply:
   - design: a new mechanism or table; a measured quantity, check or data file; a caller-facing contract; a build proposal (cost, scope); rulings it rests on
   - code: emitted C; a decision table, selector or row; a caller-facing contract; a performance claim, floor or re-pin; checks, pins or sabotage rows; plain C structure; rulings relied on
   - arch: every note has a site map, register rows and remodels-first units; also a planner / kit / back-end seam; rulings relied on
   - merge (a commit uniting two lanes' branches): also `setup_code.md` "Merge subjects".

## 4. Pick lenses (coordinator)

Lenses are chosen per subject; no set is standard because an earlier round used
it. First match per profile item, union the results; 2-5 critics; never a lens
with nothing in scope. Each lens is ONE question: narrow briefs beat wide ones.
Subject column: D = design document, C = code diff, A = architecture note.

The question below is the short form. Under the lens's heading in its file are
its drills, each with the shape that triggers it: brief the ones the subject has.
Files: **D** = `lenses_design.md`, **C** = `lenses_code.md`, **A** = `arch_mode.md`.

| subject | profile item | lens | its one question | model | file |
|---|---|---|---|---|---|
| D C A | always | **goals** (fold into another lens if needed) | Does the design state ranked, checkable goals (architecture.md), and does the subject serve them in that order? | strong | D |
| D | a THEORY over a family of emitted sites | **site census** | Which emitted site falls in no case of the theory? | sonnet | D |
| D | the owner has stated benefit criteria | **owner criteria** | Does each claim serve his criteria in force at the FREEZE, in his order, or argue something he ranked as a constraint? | strong | D |
| D | a new mechanism or table | **premise** | Which assumption the design rests on is false when tested? | strong | D |
| D C | a trust boundary (opt-in, gate, untrusted input becomes code or a file read) | **adversary** | Which path from an untrusted input's bytes bypasses the gate? | strong | C |
| D | a table, rule or selection | **simulate** | Run over the real corpus or data, does the rule pick what the design claims, and where does it mispick? | sonnet+ | D |
| D | a grammar or notation | **census** | Which mark or key word has two meanings? | opus | D |
| D | a claim of answer identity BY PROOF (a rewrite, an elision, a dropped record) | **soundness** | Applied as written to the emitter's real output, does the rule move any answer? | opus | D |
| D | a RE-CHECK of a revised design | **fix-induced** | What did each claimed fix add (a read, a hand, a row, a check), and what does that break? | opus | D |
| D | the LAST re-check before a build go | **readiness** | Per build unit: do its cites hold at the build tree, can its witness fail, is it separable, is it complete? | opus | D |
| D | a definition or model replacing a foundation | **mode closure** | Does every operator hold in EVERY mode the language has? | opus | D |
| D | a revision that changes how names resolve | **name grid** | For each spelling x occurrence count x read kind, which setting does it reach, and which sentence decides it? | opus | D |
| D | a change table against a client design doc (a fold) | **change-table completeness** | Which client site that the folded rulings touch does no row cover? | sonnet | D |
| D | a FINDINGS document handed to main | **main's reader** | Does it match today's code and the rulings main will read first? | opus | D |
| D | a build proposal | **cost and overlap** | What does it cost, what does it buy, what measurement triggers it (D77), and does it overlap an in-flight refactor (D153)? | sonnet+ | D |
| D C | a tool or change that MOVES or RENAMES files | **enumerators** | Which enumerator would silently drop or keep a moved file? | sonnet | C |
| D C | a table, slot or mechanism | **slot tracing** | Is any slot duplicated, narrowed or unreachable from the table the design names for it? | strong | C |
| D C A | rulings relied on | **ruling check** (fold into slot tracing when that runs) | Does each ruling agree with the design and the guide, and what are its CONSEQUENCES? | strong | C |
| D C | a measured quantity, check or data file; in C also a written-before-data rule record, a card or a gate | **measurement** | What is the regime, what is the independent control, and what moves when the data is regenerated? | sonnet+ | C |
| D C | a loop, walk, fixpoint or search over a size the USER controls | **complexity** | What is each loop's bound in that size, measured at n, 2n, 4n? | strong | C |
| D C | a caller-facing contract | **contract** | Does it do exactly what the spec says for every admitted input class? | strong | C |
| D C A | a planner / kit / back-end seam | **seam round trip** (manifesto principle 9) | Could what crosses this seam be written to text and read back by another process? | strong | C |
| D C | a measurement harness (timed loops, cells, a run record) | **harness fidelity** | Is the thing TIMED the thing GATED, KEYED and RECORDED? | opus | C |
| D C | a bug fix (a K entry, wrong answer, leak, crash or red) | **general form (bug fix)** | Is this a special case of something the tree already does generally, and where else does the defect occur? | sonnet | C |
| C | a test runner, check, sweep or gate that runs REPEATEDLY or LONG | **parallelism** | Does it use the box's cores, with output identical to a serial run? | sonnet | C |
| C | emitted C | **emitted vs replaced** | What does the new path do worse than, or differently from, the path it replaces? | strong | C |
| C | a performance claim or re-pin | **trade audit** | What did each moved pin, floor or count give up, and who judged that trade? | sonnet+ | C |
| C | checks, pins, sabotage rows, flags | **check adequacy** | What input makes each check fail, and does a witness reach the site? | sonnet+ | C |
| C | plain C structure | **house rules** | Does it follow coding.md and style.md? | sonnet | C |
| A | always | **aggregation** | Would building as the note says add a branch, a second mechanism or a private copy at any site? | opus | A |
| A | always | **site-map completeness** | Which site does a fresh grep find that the note lacks or classes wrongly? | sonnet | A |
| A | always | **register** | Is every ride-along register row on a touched site cited and disposed? | sonnet | A |
| A | remodels listed to land first | **first-unit identity** | Is each remodel unit really answer-identical and separable? | opus | A |

**Staffing.**
- A "strong" lens gets opus; with both in scope, at least one strong critic on behaviour (emitted code or simulation) and one on design. A subject that moves more than about 5 sabotage rows gets an opus check-adequacy critic, one row per sabotage.
- Always add the two standing questions to one lens, and say which: **sibling of a family** and **general form + unlocks** (with triggers).
- One question, one owner: where several lenses would reach the same root concept, drill, census, plant set or quote check, COMMON gives it to ONE lens and the others cite its answer (BR-6).
- On a re-check, assign every prior finding id to exactly one lens.
- A D27 spec-first test author (tests written from the promise, denied src/ and tests/, in a `scripts/mk_d27_cell.sh` cell) is not a critic: for a design with a contract, RECOMMEND one in the draft; the launcher decides.

## 5. Brief and launch the critics (coordinator)

1. Write ONE brief file `R/COMMON.md` from `briefs.md`: scope mandate, read-only rules, subject and paths, the guide files, design docs and spec sections the subject cites, the denylist, the run kit, the budget, the output format.
2. Then one short prompt per lens: title `CRITIC <lens> (<model>): <topic>`, "read COMMON first", the ONE question with at most two sub-parts, the output file path.
3. Write the shared run kit BEFORE briefing (`setup_code.md`, `setup_design.md`). Every evidence file COMMON promises is in place before launch.
4. Launch all critics in one message, background, UNNAMED (a teammate cannot name agents). The launch call may block until all have ended: start your own long jobs in the turn BEFORE it, so critics have their verdicts (r322).
5. No addenda to a running critic; a missed input goes to a fresh critic.

## 6. Monitor, verify, draft (coordinator)

1. **Monitor.** Critics may return in the launch turn even when backgrounded; then read the files at once. Otherwise run `scripts/lanewatch --dir R NAME...` instead of waiting for replies. A critic without its file gets ONE SendMessage asking for it; one idle on its own background probes gets one nudge; one still without findings 20 min after its resend is replaced by a fresh, narrower critic. Stop each critic (TaskStop) once its file is complete. Post each long job's verdict into the critics' STATUS file AS IT LANDS, from the job script.
2. **Verify** every CONFIRMED finding that would change code or a design: answers against the oracle (libpcre2 / python `re`), speed with `perf stat -e instructions:u` pinned `taskset -c 7` and repeats, size with `size`, structural claims by quoting the cited lines, design claims by the simulation or grep they name. A test of a candidate fix reports how many of its patterns the fix MOVED; 0 moved is no evidence (r297).
   - Verify INLINE, recording the calls, when every such finding is a quote claim or a one-call repro. Otherwise launch ONE verifier: sonnet, or opus when the findings are interlocking semantic claims.
   - It gets a DELIVER block like a critic's: file `verify.md`, one section per finding id, written INCREMENTALLY, HOLDS / REFUTED / PARTLY / not verified (why), closing `VERIFY COMPLETE`.
   - Same-root findings go to it as ONE item, and so do two findings that CONTRADICT each other.
   - A REFUTED verdict quotes the exact call it ran; re-run yourself every REFUTED that rests on a crafted input. A plant claim records the plant compiler's exit code beside the byte verdict.
   - A SUSPECTED coverage claim (an unplanted decision point) is settled by a plant you build with the round's plant builder, not handed to a verifier. A plant is declared undetected only after EVERY net (suite, mech, memgate levers, alloc).
   - Re-run a critic's speed number on a second text and at n, 2n, 4n before drafting it as a constant.
   - When a blocker's fix is a few lines, build it on a private tree and test it (answers, growth, movers) before drafting, so the disposition rests on a run (r277 F1, r278 F1).
   - A design's growth cells cover each row AND each kind of scan it can reach (ordinary, attempt, VM, hybrid) (r277 F1).
3. **Draft** `R/review.md` in the `docs/dev/reviews/` shape: subject; lenses as run (lens, model, question, why chosen); which lens caught what; findings by id with a PROPOSED disposition (FIX-NOW | PLAN | DOC | REJECTED | NOTED) and a one-line reason; PROBED-AND-HELD; by-id completeness; lessons for the guide. Consolidate overlapping findings, naming every lens that found each. Copy critic texts and `verify.md` beside it in `R/review/`.
4. **Clean up.** Stop the verifier. If the round did make a worktree, remove it: `scripts/wtprune --apply --force --quiet-min 1 crit-<topic>` (the default 120-minute quiet gate keeps a fresh tree).

## 7. Meta-monitor the round (coordinator)

Keep `R/.coord/process.md` AS YOU GO: per agent, launch and end time, model, final state (file complete / resent / nudged / stalled); brief confusions; delivery failures; blinding leaks; per lens, findings raised / verified / severity / overlaps; time to draft. At the end add:
- **Process observations:** what slowed or confused the round, what the lens table missed or over-staffed.
- **Proposed changes:** each as a general rule, with the rule id or section it changes and the observation behind it; for this skill, `docs/dev/guide/critics.md` or the COMMON template.
- **Framework notes:** what this round says about the coordinator pattern itself (one coordinator that runs a fan-out, verifies and drafts for a ruling), and where else it might fit, with the evidence.

## 8. Hand back (coordinator)

1. Never go idle on your OWN background job: poll it to its end, or write `R/.coord/HANDBACK-PENDING` (what you wait for) and hand back with the placeholder named. The launcher reads the round dir at each heartbeat while a round is open.
2. Last freeze check: re-diff the rulings, main HEAD and `origin/main`; in design mode also SD-2.
3. One SendMessage to the launcher, at most 15 lines: the draft path, the answer-level and speed-level findings, proposed FIX-NOW ids, the top proposed process change. Then END.

## 9. Rule and close (manager)

1. Read the draft and `process.md`; rule each disposition (overrule with a reason).
2. **File** it as `docs/dev/reviews/YYYY-MM-DD-rN-<topic>.md` plus a sibling dir of critic texts, with one line appended to `docs/dev/reviews/INDEX.md` (never its CLAUDE.md). Cite a plan row by its TAG and a spec by its SECTION, never by line: `grep -rnE 'plan\.md:[0-9]' <review>.md <review dir>` must find nothing. Before committing run `make -s test-plan-lint` (not bare `scripts/plan_lint.sh`, whose staged mode skips the tree scan) and `make -s test-spec-history` (the pre-commit hook has missed line cites).
   The round's scratch folder `crit-<topic>` goes by `scripts/scratchprune` once the review `rN-<topic>` of exactly that topic is on main and indexed, and the lane it reviewed is merged and its worktree gone (a review filed as `rN-foo-code` wants the folder `crit-foo-code`): copy what the review cites into its directory first, and never remove the folder by hand (D226).
3. FIX-NOW items go to fix lanes on the subject branch (fresh agents, the review as brief source). The round closes when every finding has a disposition and every FIX-NOW is landed or ruled. In arch mode the fix lane is a FRESH architect (`pcrec-architect`, never the note's writer), and at close the manager sets the note's STATUS to ACCEPTED.
4. Accept or decline each proposed process change. An accepted RULE goes into the file of this skill that owns its subject, as one imperative sentence with an id (merged into an existing rule where one says the same); its STORY goes to `provenance.md` under that id; what a critic should review against goes to `docs/dev/guide/critics.md`; all in the review's commit. SKILL.md itself stays under 30 KB. Framework notes go to `docs/dev/meta/coordinator_framework.md` (append, dated, with evidence).
5. Report to the owner in plain words: what was reviewed, which lenses ran and why, what each found, what is being fixed, whether the subject may proceed.
