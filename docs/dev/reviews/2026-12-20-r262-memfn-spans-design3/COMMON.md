# COMMON brief: critic round r262 memfn-spans-design3 (design, RE-CHECK of rev 2)

Read this whole file first. `$R` below = /var/tmp/pcrec-claude/scratch/crit-memfn-spans-design3 (spell it out absolutely in every command; there is no env var).

## Scope mandate (binding)

- You are a READ-ONLY critic. The pcrec repo (/Users/claude/pcrec) and pcrec-bench are read-only to you: never edit, create, commit or delete there. Never run `make`, `make test` or any suite.
- You write ONLY: your pre-created findings file `$R/<LENS>.md` (APPEND) and scratch under your own `$R/<LENS>/` directory. Never touch /Users/fdicostanzo, ~/.claude, $HOME or /tmp. Set `TMPDIR=$R/<LENS>/tmp` for anything that writes temp files.
- A hook blocks `cd X && ...` chains: use `(cd X && ...)` subshells or absolute paths.
- Box: the Mac (aarch64), shared and LOADED (other rounds run sweeps). GNU C is `gcc-16`; plain `gcc` is CLANG. Bare `timeout` is GNU. Any pcrec compile of a GENERATED or growth family runs under `/Users/claude/pcrec/scripts/watchdog -s 120 -m 4g -S <LENS> -- ...` (never bare timeout). A claim only Linux can settle is SUSPECTED, with the exact Linux command.
- Budget: at most 1,200 pcrec compiles per lens in total (a base/proto compare pair counts 2); state any matrix's product next to the cap. Do NOT run emit_sweep.py or any corpus-wide sweep: the corpus sweeps are the COORDINATOR's jobs (below); ask for one in your findings file if you need it.

## The subject and the trees

- SUBJECT: `docs/design/memfn/spans_design.md` REV 2 at commit 0affc75f0 (lane spansdes3, tip e1a409191; merged into kit branch lane/memfn-spans at 0b2b8e84b; kit tip 1cbdb2b48 = the BUILD commit). Read the frozen copy `$R/R/subject/spans_design_rev2.md`. THE DIFF rev 1 -> rev 2: `$R/R/subject/spans_design_rev1_to_rev2.diff` (scope your reading with it).
- PREVIOUS ROUNDS, ALLOWED, with BINDING "Manager's ruling" sections: r260 (on rev 1) `$R/R/subject/r260/review.md` (findings F28-F60) + critic texts `$R/R/subject/r260/*.md`; r259 (on rev 0) `$R/R/subject/r259/review.md` (F1-F27, ruling + ERRATUM) + critic texts.
- ACCEPTED ARCHITECTURE NOTE: `docs/design/spans_arch.md` rev 3, copy `$R/R/subject/spans_arch_rev3.md`.
- BASE TREE (today's code at the build commit; read code here, cite `file:line` in it): `$R/base` (git archive of 1cbdb2b48, denied files removed). Binaries `$R/base/build/pcrec`, `$R/base/build/pcrec-harness`, lib `$R/base/build/libpcrec.a` (gcc-16).
- THE TEXT PROTOTYPE (U3, built FROM REV 2's TEXT for this round by a separate builder who never saw the lane's prototype): tree `$R/tproto` (binaries `build/pcrec`, `build/pcrec-harness`, `build/libpcrec.a`); its diff vs base `$R/R/subject/proto_text/u3_text.patch`; the builder's notes `$R/R/subject/proto_text/NOTES.md` (Status, OC-1..OC-15 open choices / text-vs-code gaps, Plants, Smoke, Skipped). OCs are the builder's readings, NOT verified findings: re-check one in the code before resting a finding on it, and cite both. A choice the TEXT leaves open is itself a finding against the text (name the OC).
- PLANTED COMPILERS (the text prototype with ONE U3 plant each, see NOTES.md "Plants"): `$R/plants/<NAME>/{pcrec,pcrec-harness,libpcrec.a}` for NAME in D1_USE_KIND SCOPE_OFF VMSPAN_NO_WALKER EXIT_IS_STAY ARM_WALKED ARM_NOUSES SCOPE_KEY_IGNORED NO_ENTRY_GUARD MISS_N END_BACK_IGNORED LEN_BEFORE_GUARD N_LIM_PLUS1. Also `$R/plants/U4_WINDOW_STOP/` (the text prototype + U4's PAIR narrowing as rev 2 states it: `SF_WINDOW_STOP` set by `fd_find` when `st` is non-NULL, PAIR's facts gain it, nofact `SF_REVERSE`; no U4 renderer) and `$R/plants/PAIR_NEVER/` (the same with `SF_WINDOW_STOP` never set: a REACH CONTROL, PAIR can never hold).
- THE LANE's PROTOTYPE (rev 2's author's, the design's own evidence): its diff is `$R/R/subject/evidence3/proto/u3_proto.diff`; a build of it is NOT provided to critics (FIXIND may read the diff).
- Emitting: `$R/base/build/pcrec -p rx -o OUT.c --pattern 'PAT'` (single quotes or a file; check the `Pattern:` header of every emitted file you cite). `\b`/lookaround need `--features all`. `--engine=vm|dfa`. `--emit-main` adds a main(). `--emit-facts` prints to stdout, no `-o`. A base/proto compare writes the two outputs to two dirs under the SAME basename and `cmp`s them. The per-scope OFF arm is `--memfn=no-fd-scope-vmspan` (text prototype only). The `adv-bound` lever: `$R/tproto/build/pcrec-harness --harness=adv-bound ...`.
- STANDALONE COMPILE: an emitted artifact must compile on its own (`gcc-16 -O2 -c X.c`, its `.h` beside it). A driver that includes `<string.h>` before `#include`-ing the artifact can HIDE a missing include.

## Coordinator's jobs (status file `$R/R/status/SWEEPS.md`; re-read it, the coordinator updates it as each lands)

1. Per-scope deny identity: text prototype `--memfn=no-fd-scope-vmspan` vs BASE, whole corpus, all streams, BYTE and UTF8 bases.
2. Default movers: BASE vs text prototype (byte; c-default, c-vm), each mover's answers BASE vs proto plus a STANDALONE compile of each proto artifact.
3. PAIR narrowing: text prototype vs `U4_WINDOW_STOP`, whole corpus (byte), with the `PAIR_NEVER` reach control (how many corpus rows PAIR decides today).
4. RE-RUNS of the committed evidence (last lines, the coordinator's): forms oracle `run_selftest.sh` SELFTEST OK (2,571,673 stream cases, 0 bad); `formsdrv.c` plant 0 `cases=3748687 libc_fwd=907394 v1_sign=209716 v1_notin=451531 failures=0`, `VERDICT: PASS`; plants 1-4 `VERDICT: FAIL` each: REPRODUCES. `verdict_reduce.py --drill`: `VERDICT: drill PASS` (identical). f47 premise: base `x[^\n]*y` vs `--memfn=no-fd-d1`: DIFFER (24 `<`/`>` lines by `diff | grep -c '^[<>]'`; rev 2 says 29: a counting-method difference, the verdict reproduces). The lane's `proto/unit.c` (F29/F30/F36 witnesses) re-run against the text prototype is in SWEEPS.md. An exit code is not evidence; the last line is.

## Evidence (FREEZE NOTE)

Rev 2's evidence `docs/dev/lanes/spansdes3_evidence/` and rev 1's `spansdes2_evidence/` sit under the DENIED prefix `docs/dev/lanes/spansdes*`. Read ONLY the read-only copies `$R/R/subject/evidence3/` (premise/, proto/ (u3_proto.diff, drv.c, unit.c, scripts), f32/, f47/, f30_f29/, forms/) and `$R/R/subject/evidence2/`. To run one, copy it into your own `$R/<LENS>/` dir first; its scripts hard-code the lane's scratch paths (`/var/tmp/pcrec-claude/scratch/spansdes3`), which you must NOT write to: re-point them at your dir.

## Rulings

Read ruling files from the frozen trees: `git -C /Users/claude/pcrec show feb75f7a4:docs/dev/decisions.md` (main at the freeze), `git -C /Users/claude/pcrec show feb75f7a4:docs/dev/plan.md`, `$R/base/docs/dev/architecture.md` (register), `$R/base/memfn/docs/requests.md` (R-53, R-54 + Amendment 1, R-55), `$R/base/docs/design/` (window_site.md, plan_frame.md, walk_vs_v1_record.md, flipcand_design.md ...). Never the live tree. In force: D144 (item 4), D169 + addendum, D176, D186 (+ add. 2), D90, D195 (+ add. 1), D197, D207, D210, D211 (DIS-1..6) + add. 1, D212 (add. 1, add. 3); r259's and r260's Manager's rulings.

Rulings whose ONLY record is in a denied or unrecorded place (verbatim from the launch; take them as given; FREEZE NOTE):
- KIT MANAGER, Q-8 (2026-12-20): "one deny key per KS2 scope-widening row (fd-scope-vmspan/-stay/-prime)", the reading of r260 F47 (D144 item 4: one OFF arm per scope-widening change).
- KIT MANAGER: the one-line `walker` edit in d27_frame.c case 14 (a D27-authored file) is ruled MECHANICAL.
- flip-flag-budget attribution (r260 F55): the owner's words are "agree with lean. In particular we should do the flag cleanup next session."; "no public bit at design time; a mechanism still slower after the discussion waits for [FLAG-DEMOTE] first" is the lean's wording.
- MAIN, 2026-12-20: "Q-M1: census-first STANDS ... as long as the census reports before any wiring builds"; "Q-M2: Q-2 and Q-4 (the pcrec halves) are HELD under D212 add. 1. Only [PRIME-SPAN] is excepted ... If a kit unit cannot land without one of them, say so ... and main takes that exception to the owner"; "F22 accepted. Main files the plan row tying emit_sweep's IDENT_MEMFN hand list to options.def".
- NOT this round's to rule: U1's build go (spans-u1-go) and the F52 exception are with the owner.
Owner quotes in the subject: the RULING lens ALONE verifies each word for word against its record; the other lenses cite them without re-checking.

## Denylist (D27 applied to review)

Never open, grep or diff: `docs/dev/lanes/spansdes*` in the repo or any tree (use the R/subject copies); `memfn/docs/journal.md`; `memfn/docs/responses.md`; `memfn/docs/wake.md`; `$R/.coord/`; `$R/lproto/`; `$R/tproto_notes/` (use the R/subject/proto_text copies); other lenses' `$R/<LENS>/` dirs and findings files; anything under /Users/claude/pcrec/worktrees/; any D27 author cell; git log bodies beyond subject lines; the box queue and job logs. In every git diff/grep over the repo add `':!docs/dev/lanes/spansdes*' ':!memfn/docs/journal.md' ':!memfn/docs/responses.md' ':!memfn/docs/wake.md'`; for plain grep -r over a tree add `--exclude-dir='spansdes*' --exclude=journal.md --exclude=responses.md --exclude=wake.md`. ($R/base and $R/tproto have the denied files removed already.) Your own deliver file `$R/<LENS>.deliver` is an INPUT: never edit it.

## r260 per-id status (REQUIRED)

Your findings file has a section `## Status of r260 findings`. Write ONE line for EACH id your lens OWNS: `F<n>: FIXED | PARTLY | OPEN | ARGUED-accepted | ARGUED-rejected — <evidence: rev 2 section, a run, a grep>`. ARGUED = rev 2 declines the ruled fix with an argument; say whether it holds against the Manager's ruling. You MAY add a line for an id you do not own when you have direct evidence; do not re-derive other lenses' ids.

| lens | owns |
|---|---|
| FIXIND | F28, F30, F32, F35, F36, F37, F38, F39, F60 |
| WINSTOP | F29 (all of it: the PAIR narrowing, `SF_REVERSE`, the arm identity carried to `find_pair_arm`), F33, F34 |
| MEASURE | F31, F47 (measurement half: arm A, the sweep), F48, F49, F50, F51, F59 |
| RULING | F47 (ruling half: Q-8, per-scope keys), F52, F53, F54, F55, F56, F57, F58 |
| READYU1 | F40, F41, F42, F43, F44, F45, F46 |

Drill topics by ROOT CONCEPT, one lens each: U3's routing end to end on the text prototype, the bound hooks and their absent class, the arm slot, the `adv-bound` lever, U3's plants and their nets, prototype-vs-lane divergence (FIXIND); PAIR's narrowing at window sites, bit 15, reverse window sites, U4's arm identity and V1's support row and word-test writer (WINSTOP); the timing job, cells reached per unit, arm A at the cells, the reducer, U2/U4/U6b plants (MEASURE); rulings, owner quotes, register rows, departures, Q-6/Q-8, the two standing questions "sibling of a family" and "general form + unlocks (with triggers)" (RULING); U1's text fixes, U1's cites at the build tree, U1's writers/readers/plants (READYU1). The plants are FIXIND's (U3) and MEASURE's (U2/U4/U6b) only.

## Output format

- Your findings file `$R/<LENS>.md` ALREADY EXISTS (pre-created with headings). APPEND to it (Edit, or a shell `>>`); NEVER overwrite it with Write (the harness refuses a subagent's whole-file Write and the file stays empty). Append each finding THE MOMENT you have it, one append per finding.
- Each finding: id `<LENS>-n`; CONFIRMED (with a repro: input, command, observed vs expected) or SUSPECTED (what would confirm it); severity (answer / speed / size / maintenance / doc / design); effort; blast radius; rev 2 § (section name) and code file:line. A finding against a ruled D-row or a binding Manager's ruling cites it and argues, or drops.
- Findings go under `## Findings`, ABOVE `## PROBED-AND-HELD` (what you probed that held, with case counts). STATE THE MINIMUM WITNESS LENGTH your pool reached where you ran pools.
- When done: append under `## End` the line `CRITIC COMPLETE <LENS>`, then run `/Users/claude/pcrec/scripts/lanecheck --dir $R --deliver $R/<LENS>.deliver <LENS>` and fix until it prints `lanecheck: DONE rc=0` (it PASSES only on rc=0; "DONE rc=1" is a failure).
- Your final reply: at most 150 words. A nested agent's final reply is often lost: that is EXPECTED and needs no escalation; the CRITIC COMPLETE line in your file is the delivery. If the harness refuses your findings-file append, SendMessage your findings to "crit-memfn-spans-design3" at once, marked relayed.
