# COMMON brief: critic round r260 memfn-spans-design2 (design, RE-CHECK of rev 1)

Read this whole file first. `$R` below = /var/tmp/pcrec-claude/scratch/crit-memfn-spans-design2 (spell it out absolutely in every command; there is no env var).

## Scope mandate (binding)

- You are a READ-ONLY critic. The pcrec repo (/Users/claude/pcrec) and pcrec-bench are read-only to you: never edit, create, commit or delete there. Never run `make`, `make test` or any suite.
- You write ONLY: your pre-created findings file `$R/<LENS>.md` (APPEND), and scratch under your own `$R/<LENS>/` directory. Never touch /Users/fdicostanzo, ~/.claude, $HOME or /tmp.
- A hook blocks `cd X && ...` chains: use `(cd X && ...)` subshells or absolute paths.
- Box: the Mac (aarch64). GNU C is `gcc-16`; plain `gcc` is CLANG. Bare `timeout` is GNU. Any pcrec compile of a GENERATED or growth family runs under `/Users/claude/pcrec/scripts/watchdog -s 120 -m 4g -S <LENS> -- ...`. A claim that only Linux can settle is SUSPECTED, with the exact Linux command that would confirm it.
- Budget: at most 1,500 pcrec compiles per lens in total (a base/proto compare pair counts 2); state any matrix's product next to the cap.

## The subject and the trees

- SUBJECT: `docs/design/memfn/spans_design.md` REV 1 at commit 544a03436 (kit branch lane/memfn-spans, merged at 6ad97ca86). Read the frozen copy: `$R/R/subject/spans_design_rev1.md`. Rev 0 (reviewed by r259): `$R/R/subject/spans_design_rev0.md`. THE DIFF rev 0 -> rev 1: `$R/R/subject/rev0_to_rev1.diff`.
- THE PREVIOUS ROUND r259 (on rev 0), ALLOWED: `$R/R/subject/r259/review.md` (findings F1-F27 + "Manager's ruling" section, which is BINDING) and its critic texts `$R/R/subject/r259/{FORMS,SOUNDU1,RULING,PREMISE,CHECKS,COMMON}.md`.
- ACCEPTED ARCHITECTURE NOTE: `docs/design/spans_arch.md` rev 3 (r238, r239), copy `$R/R/subject/spans_arch_rev3.md`. (It exists on the kit branch only, not on main.)
- BUILD TREE (code to read, binaries to run): `$R/base` = a `git archive` of kit commit 6ad97ca86, whose src/ cli/ lib/ memfn/src tests/ are byte-identical to main feb75f7a4. Binaries: `$R/base/build/pcrec`, `$R/base/build/pcrec-harness` (gcc-16). Read code there with grep -rn / sed -n; cite `file:line` in that tree.
- U1 PROTOTYPE (coordinator-built FROM REV 1's TEXT, by a separate builder agent, not the design's author): `$R/proto/tree` with `build/pcrec`, `build/pcrec-harness`; the diff `$R/proto/u1.patch`; the builder's notes `$R/proto/NOTES.md` (Status, OC-1..OC-20 "open choices and text-vs-code gaps", Smoke, Skipped). The OCs are the builder's readings, NOT verified findings: a lens that rests a finding on one re-checks it in the code and cites both. A choice the TEXT leaves open is itself a finding against the text (say which OC).
- IDENTITY SWEEP (coordinator's job, BASE vs proto, `scripts/emit_sweep.py --ref-bin base --bin proto`, byte and `-e utf8` bases): its verdict and mover list are in `$R/R/status/SWEEP.md` (read it; if it says RUNNING, carry on and re-read later; the coordinator updates it as the job lands).
- Emitting: `$R/base/build/pcrec -p rx -o OUT.c --pattern 'PAT'` (single quotes or a file; check the `Pattern:` header of every emitted file you cite). `\b` and lookaround need `--features all` (or the named module). `--emit-main` adds a main(). `--engine=vm|dfa`. `--emit-facts` prints to stdout and takes no `-o`. A base/proto compare writes to two dirs under the SAME basename and `cmp`s. Helper: `$R/kit/cmp.sh LENSDIR NAME 'PAT' [pcrec args...]` (prints IDENT/DIFFER and the paths).

## Evidence (FREEZE NOTE)

Rev 1's evidence `docs/dev/lanes/spansdes2_evidence/` and rev 0's `docs/dev/lanes/spansdes_evidence/` sit under the DENIED prefix `docs/dev/lanes/spansdes*`. Read ONLY the read-only copies: `$R/R/subject/evidence2/` (forms/forms.c+out, premise/, splice/, u1/order_sim.py+out, u1/stays.py+out, linux/verdict_reduce.py + drill out) and `$R/R/subject/evidence0/` (stay_census.py/.tsv/summary, prior_mass, prime/). To run one, copy it into your own `$R/<LENS>/` dir first. The coordinator RE-RAN them at the build tree before briefing (a model's exit code is not evidence; these are the LAST LINES):
- forms.c (gcc-16 -O2, 38 s): `VERDICT: PASS (admitted forms failing: 0; recorded forms failing: 0; negative controls NOT failing: 0)`, output byte-identical to the committed forms.out.
- premise/f1_rev0.c: identical; `VERDICT: rev 0's reverse haszero+clz form is WRONG (F1 reproduces)`.
- premise/f3_view.sh: data identical; NOTE the committed f3_view.out's VERDICT line is NOT printed by the script.
- u1/order_sim.py: identical; `VERDICT: rev 1 order == today (S192) and == greedy-over-accepted (any verdict)`.
- u1/stays.py on N2 and on the product witness: rows identical.
- linux/verdict_reduce.py --drill: identical; `VERDICT: drill PASS`.
- splice/run_splice.sh: identical; `VERDICT: PASS (...)`.

## Rulings

Read ruling files from the frozen trees: `git -C /Users/claude/pcrec show feb75f7a4:docs/dev/decisions.md` (main at the freeze; the base copy is identical), `git -C /Users/claude/pcrec show feb75f7a4:docs/dev/plan.md`, `$R/base/docs/dev/architecture.md` (register), `$R/base/memfn/docs/requests.md` (R-53, R-54 + Amendment 1, R-55). Never the live tree. In force: D1, D144 (item 4), D169 + addendum, D176, D186 (+ add. 2), D195 (+ add. 1), D197, D207, D210, D211 (DIS-1..6) + add. 1, D212 (add. 1, add. 3).

Rulings whose ONLY record is in a denied or gitignored file (verbatim; take them as given):
- Main, 2026-12-20 (to the kit; given to the rev 1 lane as R1): "Q-M1: census-first STANDS. [PRIME-SPAN] was scheduled by the owner as 'general case + census first, as filed'. Rev 1 writing the census as U6's first step satisfies that, as long as the census reports before any wiring builds."
- Main, 2026-12-20 (R2): "Q-M2: Q-2 and Q-4 (the pcrec halves) are HELD under D212 add. 1. Only [PRIME-SPAN] is excepted, by the owner's prime-span-in-unit ruling. Rev 1 names them as pcrec rows with triggers. If a kit unit cannot land without one of them, say so in rev 1, and main takes that exception to the owner."
- Main, 2026-12-20 (R3): "F22 accepted. Main files the plan row tying emit_sweep's IDENT_MEMFN hand list to options.def; it's ours."
Owner rulings as quoted in the launch (their records are in the frozen trees; the RULING lens ALONE verifies each word for word against its record, and the other lenses cite them without re-checking):
- Owner, 2026-12-15: "the R53 item has a suggested approach of looking at the negative class but consider it a suggestion."
- Owner, prime-span-in-unit: "The spirit of the hold is to avoid structural optimizations that need predicate examples. This is not that. Proceed with what is needed to complete."
- Owner, kit-design-under-hold: "The kit work is not held by optimization hold as its stuff is not structural in that way."
- exit-set-form (D211 add. 1), owner: "confirm. Sending only the exit bytes presumes an implementation".
- flip-flag-budget (RULED, 63aae94f0): "no public bit at design time; a mechanism still slower after the discussion waits for [FLAG-DEMOTE] first".

## Denylist (D27 applied to review)

Never open, grep or diff: `docs/dev/lanes/spansdes*` in the repo or any tree (use the R/subject copies); `memfn/docs/journal.md`; `memfn/docs/responses.md`; `memfn/docs/wake.md`; `$R/.coord/`; other lenses' `$R/<LENS>/` dirs and findings files; anything under /Users/claude/pcrec/worktrees/ (read `$R/base` instead); any D27 author cell; git log bodies beyond subject lines; the box queue and job logs. In every git diff/grep over the repo add `':!docs/dev/lanes/spansdes*' ':!memfn/docs/journal.md' ':!memfn/docs/responses.md' ':!memfn/docs/wake.md'`; for plain grep -r over a tree add `--exclude-dir='spansdes*' --exclude=journal.md --exclude=responses.md --exclude=wake.md`. ($R/base has the denied files removed already.)

## r259 per-id status (REQUIRED)

Your findings file has a section `## Status of r259 findings`. Write ONE line for EACH id your lens OWNS (table below): `F<n>: FIXED | PARTLY | OPEN | ARGUED-accepted | ARGUED-rejected — <evidence: rev 1 section/line, a run, a grep>`. ARGUED = rev 1 declines the ruled fix with an argument; say whether the argument holds against the Manager's ruling. You MAY add a line for an id you do not own when you have direct evidence; do not re-derive other lenses' ids.

| lens | owns |
|---|---|
| FORMS | F1, F2, F3, F26, and F14's byte-order/target half |
| SOUNDU1 | F4, F5, F6, F7, F8, F9, F10 |
| FIXIND | F11, F13 (the mechanism: slot FIND widened to ADVANCE), F14's kit_pos-readers half |
| RULING | F12, F13 (conformance to the ADOPTED ruling), F15 (census/ruling half), F16, F21, F22, F23, F24, F25, F27 |
| MEASURE | F15 (U6b plants (a)-(d) half), F17, F18, F19, F20 |

Drill topics are assigned by ROOT CONCEPT to ONE lens each: the bound and entry precondition, word tests, splices (FORMS); the admission, the ask, ask order, the cap, the U1 define path, U1's readers/writers and plants (SOUNDU1); slot FIND widened to ADVANCE, the bound hooks' seam meaning, gate `serves[]`, renderer rows, new arms, D1w/R7w re-key, the `adv-bound` lever's mechanism (FIXIND); rulings, owner quotes, register rows, departures from the note, the two standing questions (RULING); the measurement plan, reducer fidelity, timing job spec, U2-U6 plants and their nets (MEASURE).

## Output format

- Your findings file `$R/<LENS>.md` ALREADY EXISTS (pre-created with headings). APPEND to it (Edit, or a shell `>>`); NEVER overwrite it with Write (the harness refuses a subagent's whole-file Write and the file stays empty). Append each finding THE MOMENT you have it, one append per finding.
- Each finding: id `<LENS>-n`; CONFIRMED (with a repro: input, command, observed vs expected) or SUSPECTED (what would confirm it); severity (answer / speed / size / maintenance / doc / design); effort; blast radius; rev 1 § (section name) and code file:line. A finding against a ruled D-row cites it and argues, or drops.
- Findings go under `## Findings`, ABOVE `## PROBED-AND-HELD` (what you probed that held, with case counts). STATE THE MINIMUM WITNESS LENGTH your pool reached where you ran pools.
- When done: append under `## End` the line `CRITIC COMPLETE <LENS>`, then run `/Users/claude/pcrec/scripts/lanecheck --dir $R --deliver $R/<LENS>.deliver <LENS>` and fix until it prints `lanecheck: DONE rc=0` (it PASSES only on rc=0). The deliver file is an INPUT, never edit it.
- Your final reply: at most 150 words. A nested agent's final reply is often lost: that is EXPECTED and needs no escalation; the CRITIC COMPLETE line in your file is the delivery. If the harness refuses your findings-file append, SendMessage your findings to "crit-memfn-spans-design2" at once, marked relayed.
