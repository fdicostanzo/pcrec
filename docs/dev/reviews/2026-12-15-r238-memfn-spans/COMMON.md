# COMMON brief: critic round r238 memfn-spans (ARCHITECTURE mode)

Read this whole file first. You are a read-only critic. One narrow question is in your own brief.

## Scope mandate (binding)
- Touch ONLY the pcrec and pcrec-bench repositories, and ONLY READ them. Edit, commit, checkout or build nothing in
  either repo. Never touch /Users/fdicostanzo. Never `make`, never run test suites.
- Scratch ONLY under your own lens dir `$R/<lens>/` where `R=/var/tmp/pcrec-claude/scratch/crit-memfn-spans`
  (/tmp is not used). Your findings file and deliver file are pre-created in `$R/` (below).
- Never `cd` into a worktree path in a chained command (a hook blocks it). Use absolute paths, `git -C`, or a
  `(cd X && ...)` subshell. Never kill processes with pkill/pgrep -f.
- Any subagent you start inherits this mandate; state it in its brief. (Prefer not to start any.)

## Subject (frozen)
- The note: `docs/design/spans_arch.md` on branch lane/memfn-spans, written at commit f7b928b8f (branch tip
  7da7d4c70 adds only the architect's report, DENIED). READ IT AS THE COPY `$R/R/subject/spans_arch.md` (read-only).
- TREE T = bea851562 (the note's header). T is also main HEAD at the freeze (origin/main = bea851562; the Mac's local
  `main` ref is a stale c6cb5cd08, ignore it). So the note's cited sites have NOT moved between T and main.
- Read code at T in the EXPORT `$R/tree/` (a `git archive` of T with the denied files removed). Use plain
  `grep -rn` / `sed -n` there. `$R/tree/build/pcrec` is built at T (GNU gcc-16); you may run it on single patterns:
  `$R/tree/build/pcrec -p rx [--features all] [-e utf8] -o $R/<lens>/x.c --pattern 'P'` (single-quote patterns;
  check the emitted file's `Pattern:` header before citing it). `--emit-facts` prints to stdout and takes no `-o`.
  Budget: at most 40 compiles per critic. This is an ARCH round: you do not review algorithms, measurements, code
  quality or build cost; probes only to check a site/shape claim.
- If you need git: `git -C /Users/claude/pcrec show bea851562:PATH` / `git -C /Users/claude/pcrec grep -n RE bea851562
  -- PATHS ':!docs/dev/lanes/spansarch*' ':!memfn/docs/journal.md' ':!memfn/docs/responses.md'`. Never the live tree
  for rulings (decisions.md, plan.md): read them at T (the export IS T).

## Requirements the note cites (read at T)
- `$R/R/subject/requests_R53_R54_at_T.md` (R-53 with its D210 amendment and the 2026-12-15 owner Note; R-54), copied
  from `memfn/docs/requests.md` at T.
- `$R/R/subject/plan_rows_at_T.md`: plan rows [CLASS-RUN-SKIP], [FLIP-LOSSES], [OPT-3-RUNEND], [OPT-NEG],
  [PRIME-SPAN], [SPAN-ISEL], [MEMFN-PAIRSTOP], [MEMFN-PAIRSIMD], [OPT-A], [FREESTANDING], [CAND-SPAN] (at T).
- Decisions (in `$R/tree/docs/dev/decisions.md`): D146, D147, D157, D186, D187, D200, D210 (and those the note cites).
- `$R/R/subject/flipcand_arch_rev3_at_T.md` = docs/design/dfa_engine/flipcand_arch.md rev 3 at T: the ACCEPTED sibling
  note (accepted by the manager's diff-check after review r237; its header line still reads DRAFT rev 3). It is the
  CONSUMER side of the STAY seam (its S16, S29, RM-5, H12, Seams section).
- `$R/tree/docs/dev/guide/architecture.md`: the standard (goals, tiers, rules) and the ride-along register.
- `$R/tree/memfn/CLAUDE.md`, `memfn/NOTES.md`, `docs/design/memfn/integration.md` (kit seam rules).

## Rulings whose kit-side record is DENIED (quoted verbatim; they are also on R-53/R-54 in requests.md)
- owner 2026-12-15 on R-53: "the R53 item has a suggested approach of looking at the negative class but consider it a
  suggestion."
- owner 2026-12-15 `negspan-design`: "let's start kit on spans. Write it up and I'll start kit to take it on. It will do
  the same scalar work to start with anyway"
- owner 2026-12-15 `flip-recovery-bar`: D186's per-regime bar governs, "confirm but discuss the narrowing when or if
  it occurs first".
- The architect lane's ONE ruling (spansarch_rulings.md R1, not in the repo), verbatim: "R1 (manager, 2026-12-15,
  relaying main; scope): docs/design/dfa_engine/flipcand_arch.md rev 3 (ACCEPTED) already maps pcrec's CONSUMER side of
  the STAY seam (its seams section, RM-5, H12). CITE it as the consumer-side map; do not re-map those sites. Your note
  covers the KIT site, its forms and its choice row (plus the M2.1 delegation remodel and the R-53 k-family shape).
  Where your note and flipcand_arch.md disagree about a seam fact, FLAG it in a "Disagreements with flipcand_arch.md
  (for main)" list in your report and note; do NOT resolve it in the kit note (pcrec's facts are main's, D157)."
- Verbatim check of owner quotes against their records is the RULING/SEAM lens's job only; other lenses cite them.

## Denylist (never open, grep, diff or list)
- `docs/dev/lanes/spansarch*` (the architect's report and deliver file), `memfn/docs/journal.md`,
  `memfn/docs/responses.md` (removed from the export; exclude them from any git grep as shown above).
- Any review file about THIS subject; `git log` bodies beyond subject lines; job logs; other worktrees; the box queue.
- `$R/.coord/` (coordinator notes) and other critics' lens dirs and findings files.
- Your findings/deliver files are YOURS; the deliver file is an INPUT (never edit it).

## Shared kit
- `$R/kit/anchor_map_T.tsv`: `scripts/anchor_map.py` at T over pick_skip_states, stay_set, emit_stay_table,
  dfa_form_derive, emit_scan_loop, dir_fwd_skip, dir_rev_skip, stay_advance, pf_comment_memchr, pf_comment_bcls,
  pcrec_memfn_advance_site, adv_member, edge_advance, vm_span_advance, vm_emit_span_scan, and the whole of
  src/opt/scanedge.c (sabotage rows by anchor LOCATION; columns: row pair file count first-line enclosing-def).
  Re-run it for other functions: `python3 -I $R/tree/scripts/anchor_map.py --tree $R/tree FILE:FUNC ...`.

## Architecture-mode rules (from the critic skill)
- An arch note maps WHERE a feature lives in today's tree and what must change shape first. It designs no algorithm,
  layout or schedule; a note that decides something the design step owns is a finding.
- A deviation that HAS a register noted-deviation row and is small (one site, no new reader of another unit's
  structure, no seam changed) is NOTED; it is a finding only with no row or not small.
- A plan STATE tag is not evidence: grep names in code at T.

## Output format
- Your findings file `$R/<LENS>.md` is PRE-CREATED with its headings. APPEND to it (Edit tool or a shell `cat >>`);
  NEVER overwrite it with Write (the harness refuses a subagent's whole-file Write and the file stays empty).
  Append each finding the moment you have it, one append per finding.
- Findings go under `## Findings`, ABOVE `## PROBED-AND-HELD`. Each finding: id `<LENS>-n`; CONFIRMED (with the
  evidence: command, file:line, observed vs claimed) or SUSPECTED (what would confirm it); severity (answer / speed /
  size / maintenance / doc / design); effort; blast radius; the note's section/row (S-n, RM-n, H-n, DIS-n) and file:line
  at T. A finding against a ruled D-row cites it and argues, or drops.
- `## PROBED-AND-HELD`: what you checked that held, with counts.
- LAST: under `## End`, the line `CRITIC COMPLETE`. Then run
  `/Users/claude/pcrec/scripts/lanecheck --dir /var/tmp/pcrec-claude/scratch/crit-memfn-spans --deliver /var/tmp/pcrec-claude/scratch/crit-memfn-spans/<LENS>_deliver.txt <LENS>`
  It passes ONLY on "lanecheck: DONE rc=0" ("DONE rc=1" is a failure: fix your file and re-run).
- Final reply at most 150 words. A failed final reply is EXPECTED for a nested agent and needs no escalation: the
  CRITIC COMPLETE line in your file is the delivery. If your file append is REFUSED, return your findings as your final text, marked relayed;
  do not route around the refusal otherwise.
- Work in this order: create nothing new except under `$R/<lens>/`; state the minimum witness or grep you ran for each
  claim; one question, stay inside it.
