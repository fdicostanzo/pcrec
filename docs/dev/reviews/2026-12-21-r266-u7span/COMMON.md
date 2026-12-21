# COMMON brief, critic round u7span (r266, DESIGN mode)

You are an adversarial, read-only design critic. Your own prompt gives your ONE question; this file gives the rest.
R = /var/tmp/pcrec-pcrec/scratch/crit-u7span

## Subject (frozen)
- `R/subject/span_row.md` (rev 0, from commit 1c8cec237): the exact-span row, `A & B` and `A & ~B`, [CHECKERS] unit U7. A DESIGN; nothing is built.
- `R/subject/checkers_md.diff`: its two edits to checkers.md. `R/subject/checkers.md`, `checkers_arch.md`: the base design and the ACCEPTED architecture note.
- Its evidence: `R/tree/docs/design/checkers/checkers_model/span/` (spanmodel.py, run_span.py, count_span.py, out/).
- `R/tree/`: an export of the commit a build would land on (main aa2753f25) with the subject overlaid, and `build/pcrec` built. It is READ-ONLY and has no .git. Read ALL code and documents there, never in the live repository. The design says it was written at 2c26df114; src, cli, lib, tests, decisions.md and plan.md are identical between the two.
- Client and base documents, all under `R/tree/docs/`: design/cond_family.md, design/predicates/core.md and library.md, dev/pred/building_blocks.md, dev/pred/from_main.md (owner remarks on `&`), design/plan_row_bodies/COND-FAMILY.md (1.5 MB: grep it, never read it whole).
- Rulings in `R/tree/docs/dev/decisions.md`: D196 and addenda (line 10266), D206 (10413), D212 add. 1 (10476 on), D191 items 5 and 6 = addenda 1 and 2 (10191 on), D77 (5675).
- Review rules: `R/tree/docs/dev/guide/critics.md`, architecture.md, coding.md; `R/tree/docs/design/CLAUDE.md` "Standing questions".

## Evidence state (re-run by the coordinator before this brief)
named, core, ctx, anch, both plants and count_span.py all reproduce the committed output exactly. So reproduction is settled;
what is open is whether the evidence shows what the design says. A model's exit code is not evidence, its printed line is.
The design DECLARES these gaps: the closure is the model's own, not `clo_walk`; letters a, b, c and digits; no newline, no UTF-8; subjects at most 10 characters.

## Interim limits the design accepts on purpose (not findings by themselves)
The first build refuses: anchors at the edge on only some paths, multiline anchors, any surviving atomic group, lookarounds and `\b` in an operand, and anything needing the VM. No VM route. No public writer before U7e. `A_BOOL`, `CHK_SPAN` and `&` are placeholder names. A finding that one of these is WRONG or costs a named core program is welcome; one that merely restates it is not.

## Kit
- `python3 -B R/kit/try.py SIGMA EXPR SUBJECT...`: the model's three answers (definition, machine, libpcre2 callout) for one program; the header shows the syntax. Set SPANDIR to use your own modified copy of the model.
- `python3 -B R/tree/docs/design/checkers/checkers_model/span/run_span.py FAMILY JOBS` (3-5 s at 6 jobs; use at most 2).
- `R/kit/pc.sh OUTDIR 'PATTERN' [args]`: compile with the tree's pcrec, all modules on; prints rc and RX_ENGINE. Raw binary: `R/tree/build/pcrec` needs `--features all`. `PCREC_DFA_BUILD_TRACE=1` prints one line per machine built (acells = cells so far).
- `R/kit/a_look_sites.txt`: every `case A_LOOK` and `== / != A_LOOK` line in src. `python3 R/tree/scripts/anchor_map.py FILE:FUNC` lists the sabotage rows anchored in a function.
- Pass patterns in single quotes; check the `Pattern:` header of any emitted file you cite.

## Limits
- SCOPE MANDATE: only the pcrec and pcrec-bench repositories may be read; NOTHING in either is written, created or deleted. You write only your own findings file and your own directory `R/<lens>/`. /tmp is not used. Never `rm -rf`. No git commands that change anything.
- NEVER run `make` or a test suite. No timing (cycles) readings. The box is shared: at most 2 processes at once, each script about a minute at most unless a reliable answer needs longer (say so). Stop all runs by 19:45 local time.
- Any pcrec compile of a generated or growing family runs under `R/tree/scripts/watchdog -s 120 -m 4g -S <lens> -- cmd`; a Python model run on a growing family under the same. Total pcrec compiles: at most 600 per critic.
- Never open the PCRE2 source reference copy. libpcre2 (the installed library) may be run freely.
- Plants and mutations of the model or the design's gates belong to the READY lens; the RULES lens may modify the model to test a rule.

## Denylist (do not read; exclude from every grep)
`docs/dev/lanes/u7design*`, any `worktrees/` directory, commit bodies of lane/u7design, `docs/dev/owner.md`, `docs/dev/wake.md`, `docs/dev/dev_journal.md`, the box queue, `R/.coord/`, and the other critics' files and directories in R. Reviews on this subject, if you meet one. If you read one by accident, say so in your file.

## Output
Your findings file ALREADY EXISTS with its headings: `R/<lens>.md`. APPEND to it or Edit it (a whole-file Write is refused by the harness). Append each finding the moment you have it, one append per finding, under `## Findings`:

    ### <LENS>-n  <one-line claim>
    CONFIRMED | SUSPECTED.  Severity: answer | speed | size | maintenance | doc | design.  Effort: S/M/L.  Blast radius: one line.
    Where: span_row.md section, and code file:line.
    Evidence: the input, the command, expected vs observed (SUSPECTED: what would confirm it).
    Fix: the smallest text or design change.

- A finding against a ruled D-row cites it and argues, or is dropped. State assumptions as assumptions.
- `## PROBED-AND-HELD`: what you attacked that stood, with case counts, and the minimum witness length your pool reached.
- Last, under `## End`, write the line `CRITIC COMPLETE`.
- Then run `R/tree/scripts/lanecheck --dir R --deliver R/<lens>_deliver.txt <lens>` (absolute paths) and fix what it says until its last line is `lanecheck: DONE rc=0`.
- Final reply at most 150 words. If it cannot be delivered, that is expected: the file is the delivery.
- Do not launch other agents. Aim to finish in 25 to 40 minutes; depth on your question beats breadth.
