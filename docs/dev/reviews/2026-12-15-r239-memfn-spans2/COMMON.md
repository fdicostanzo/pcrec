# COMMON brief: critic round r239 memfn-spans2 (ARCHITECTURE mode, a RE-CHECK of rev 2)

Read this whole file first. You are a read-only critic. One narrow question is in your own brief.

## Scope mandate (binding)
- Touch ONLY the pcrec and pcrec-bench repositories, and ONLY READ them. Edit, commit, checkout or build nothing in
  either repo. Never touch /Users/fdicostanzo. Never `make`, never run test suites.
- Scratch ONLY under your own lens dir `$R/<LENS>/` where `R=/var/tmp/pcrec-claude/scratch/crit-memfn-spans2`
  (/tmp is not used). Your findings file and deliver file are pre-created in `$R/` (below).
- Never `cd` into a worktree path in a chained command (a hook blocks it). Use absolute paths, `git -C`, or a
  `(cd X && ...)` subshell. Never kill processes with pkill/pgrep -f.
- Do not start subagents. (If you ever must, it inherits this whole mandate; state it in its brief.)

## Subject (frozen)
- The note: `docs/design/spans_arch.md` REV 2 on branch lane/memfn-spans, written at commit aa09d449e (branch tip
  a9a38c13f adds only the architect's report, DENIED). READ IT AS THE COPY `$R/R/subject/spans_arch.md` (read-only).
  Its `[r238 Fn]` marks show where the previous round's findings changed text; that review is NOT your input (one
  other lens owns it). Review rev 2 as it stands.
- TREE T = bea851562 (the note's header). The branch differs from T only in docs. main HEAD at the freeze is
  origin/main = d2821e351 (T + 8 commits; the Mac's local `main` ref c6cb5cd08 is stale, ignore it). Those 8 commits
  touch NO code (src, lib, cli, memfn, tests unchanged): the cited sites have not moved. They add
  docs/design/dfa_engine/flipcand_design.md rev 0 and two plan-row ruling lines (below, FREEZE DRIFT).
- Read code at T in the EXPORT `$R/tree/` (a `git archive` of T with the denied files removed; a symlink to the
  previous round's export, which is read-only to you; touch NOTHING else under
  /var/tmp/pcrec-claude/scratch/crit-memfn-spans/ — its other files are DENIED). Use plain `grep -rn` / `sed -n` there.
  `$R/tree/build/pcrec` is built at T (GNU gcc-16); you may run it on single patterns:
  `$R/tree/build/pcrec -p rx [--features all] [-e utf8] -o $R/<LENS>/x.c --pattern 'P'` (single-quote patterns;
  check the emitted file's `Pattern:` header before citing it). `--emit-facts` prints to stdout and takes no `-o`.
  Budget: at most 30 compiles per critic. This is an ARCH round: you do not review algorithms, measurements, code
  quality or build cost; probes only to check a site/shape claim.
- If you need git: `git -C /Users/claude/pcrec show bea851562:PATH` / `git -C /Users/claude/pcrec grep -n RE bea851562
  -- PATHS ':!docs/dev/lanes/spansarch*' ':!memfn/docs/journal.md' ':!memfn/docs/responses.md'
  ':!docs/dev/reviews/2026-12-15-r238*'`. Never the live tree for rulings (decisions.md, plan.md): read them at T
  (the export IS T), and the two drift lines below at d2821e351.

## Requirements (read-only copies in `$R/R/subject/`)
- `requests_R53_R54_at_T.md`: memfn/docs/requests.md R-53 (its D210 amendment and the 2026-12-15 owner Note) and R-54.
- `plan_rows_at_T.md`: plan rows [CLASS-RUN-SKIP], [FLIP-LOSSES], [OPT-3-RUNEND], [OPT-NEG], [PRIME-SPAN],
  [SPAN-ISEL], [MEMFN-PAIRSTOP], [MEMFN-PAIRSIMD], [OPT-A], [FREESTANDING], [CAND-SPAN] at T.
- `flipcand_arch_rev3_at_T.md`: docs/design/dfa_engine/flipcand_arch.md rev 3, the ACCEPTED sibling note (header
  still reads DRAFT rev 3): pcrec's CONSUMER side of the STAY seam (its S16, S29, RM-5, H12, Seams section).
- `flipcand_design_rev0_at_d2821e351.md`: docs/design/dfa_engine/flipcand_design.md rev 0, PROPOSED and NOT reviewed,
  on origin/main. A REQUIREMENT INPUT ONLY: its (E) section's "OPEN SEAM QUESTIONS" table lists what (E)'s pcrec side
  needs under each DIS reading. Use it to check that spans_arch's DIS readings are complete and stated faithfully,
  NOT as a ruling: it rules nothing.
- Decisions in `$R/tree/docs/dev/decisions.md` (at T; unchanged at d2821e351). The guide standard + register:
  `$R/tree/docs/dev/guide/architecture.md`. Kit seam rules: `$R/tree/memfn/CLAUDE.md`, `memfn/NOTES.md`,
  `docs/design/memfn/integration.md`; roadmap `$R/tree/docs/design/stream/roadmap.md`.

## Rulings (verbatim; the RULING lens alone checks owner quotes word for word against their records)
- owner 2026-12-15 on R-53: "the R53 item has a suggested approach of looking at the negative class but consider it a
  suggestion."
- owner 2026-12-15 `negspan-design`: "let's start kit on spans. Write it up and I'll start kit to take it on. It will do
  the same scalar work to start with anyway"
- owner 2026-12-15 `flip-recovery-bar`: D186's per-regime bar governs, "confirm but discuss the narrowing when or if it
  occurs first".
- D210 (decisions.md).
- The architect lane's rulings file (not in the repo), verbatim:
  - "R1 (manager, 2026-12-15, relaying main; scope): docs/design/dfa_engine/flipcand_arch.md rev 3 (ACCEPTED) maps
    pcrec's CONSUMER side of the STAY seam (its seams section, RM-5, H12). CITE it as the consumer-side map; do not
    re-map those sites. spans_arch.md covers the KIT site, its forms and its choice row (plus the M2.1 delegation
    remodel and the R-53 k-family shape). Where the two notes disagree about a seam fact, LIST it; never resolve it in
    the kit note (pcrec's facts are main's, D157)."
  - "R2 (main, 2026-12-15, after r238): "RM-5 is MAIN's: a pcrec-side primitive under src/, built in a main lane.
    spans_arch cites flipcand RM-5 as the governing text, and RM-A is a pointer to it." DIS-1..5 are ruled by the NEXT
    main session: list each OPEN with its readings, nothing resolved."
- FREEZE DRIFT (landed on origin/main after T, plan row [FLIP-LOSSES], read with
  `git -C /Users/claude/pcrec show d2821e351:docs/dev/plan.md | grep -n 'flip-verify-home\|flip-flag-budget'`):
  - `ruling: owner 2026-12-15 "flip-verify-home: agree with lean": (b) is built NOW as a [FLIP-LOSSES] FILTER unit
    (reject only: no proof, no search-is-over, no verify request); the proof half stays [MATCH-KNOWN]'s, parked (D161
    add. 16 home kept for it)`
  - `ruling: owner 2026-12-15 "flip-flag-budget: agree with lean. In particular we should do the flag cleanup next
    session": no public bit at design time; a mechanism still slower after the discussion waits for [FLAG-DEMOTE] first`
  - and [FLAG-DEMOTE]'s next line: `owner 2026-12-15 "we should do the flag cleanup next session" (flip-flag-budget):
    NEXT SESSION's work; GO of 2026-11-12 stands; 5 bits free, bit 55 reserved by the kit`.
  The note (rev 2) predates these; its "Open questions" calls `flip-verify-home` and `flip-flag-budget` OPEN.

## Denylist (never open, grep, diff or list)
- `docs/dev/lanes/spansarch*` (the architect reports and deliver files), `memfn/docs/journal.md`,
  `memfn/docs/responses.md` (removed from the export; exclude from any git grep as above).
- `docs/dev/reviews/2026-12-15-r238-memfn-spans.md` and its directory (the previous round: given to ONE lens only),
  any other review file about THIS subject; `git log` bodies beyond subject lines; job logs; other worktrees; the box
  queue. Everything under /var/tmp/pcrec-claude/scratch/crit-memfn-spans/ EXCEPT its `tree/` (reached as `$R/tree`).
  For plain grep over $R/tree, nothing is needed (the denied files are not in it).
- `$R/.coord/`, other critics' lens dirs and findings files, and `$R/FIXCHECK/` (unless you are FIXCHECK).
- Your deliver file is an INPUT (never edit it).

## Shared kit
- `$R/kit/anchor_map_rev2_T.tsv`: `scripts/anchor_map.py` at T over pick_skip_states, dfa_form_derive,
  emit_scan_loop, dir_fwd_skip, dir_rev_skip, stay_advance, stay_set, emit_stay_table, emit_machine_tables,
  pf_comment_memchr, pf_comment_bcls, pcrec_emit_find, emit_scan_edge, edge_advance, pcrec_memfn_define,
  pcrec_memfn_defined, pcrec_memfn_advance_site, adv_member, pcrec_memfn_emit, vm_span_advance, vm_emit_span_scan,
  state_acc_varies (columns: row pair file count first-line enclosing-def). Re-run it for other functions:
  `python3 -I $R/tree/scripts/anchor_map.py --tree $R/tree FILE:FUNC ... > $R/<LENS>/x.tsv`.

## Architecture-mode rules (from the critic skill)
- An arch note maps WHERE a feature lives in today's tree and what must change shape first. It designs no algorithm,
  layout or schedule; a note that decides something the design step owns is a finding.
- A deviation that HAS a register noted-deviation row and is small (one site, no new reader of another unit's
  structure, no seam changed) is NOTED; it is a finding only with no row or not small.
- A plan STATE tag is not evidence: grep names in code at T.
- DIS-1..DIS-5 are OPEN by ruling R2. No lens LEANS on which reading should win; a finding about a DIS item is about
  completeness, fidelity of quotes, or a place where the body resolves it.

## Output format
- Your findings file `$R/<LENS>.md` is PRE-CREATED with its headings. APPEND to it (Edit tool or a shell `cat >>`/
  a python append); NEVER overwrite it with Write (the harness refuses a subagent's whole-file Write and the file stays
  empty). Append each finding the moment you have it, one append per finding, under `## Findings` ABOVE
  `## PROBED-AND-HELD` (insert with Edit, not at end of file).
- Each finding: id `<LENS>-n`; CONFIRMED (with the evidence: command, file:line, observed vs claimed) or SUSPECTED
  (what would confirm it); severity (answer / speed / size / maintenance / doc / design); effort; blast radius; the
  note's section/row (S-n, K-n, RM-n, FU-n, SP-n, H-n, DIS-n) and file:line at T. A finding against a ruled D-row cites
  it and argues, or drops.
- `## PROBED-AND-HELD`: what you checked that held, with counts.
- LAST: under `## End`, the line `CRITIC COMPLETE`. Then run
  `/Users/claude/pcrec/scripts/lanecheck --dir /var/tmp/pcrec-claude/scratch/crit-memfn-spans2 --deliver /var/tmp/pcrec-claude/scratch/crit-memfn-spans2/<LENS>_deliver.txt <LENS>`
  It passes ONLY on "lanecheck: DONE rc=0" ("DONE rc=1" is a failure: fix your file and re-run).
- Final reply at most 150 words. A failed final reply is EXPECTED for a nested agent and needs no escalation: the
  CRITIC COMPLETE line in your file is the delivery. If your file append is REFUSED, return your findings as your final
  text, marked relayed; do not route around the refusal otherwise.
- State the grep or witness you ran for each claim; one question, stay inside it.
