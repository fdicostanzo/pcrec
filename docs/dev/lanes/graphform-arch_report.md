# Lane graphform-arch report (opus, 2026-11-30)

## STATE AT HANDOFF

OWED: none

- Last R-n applied from the rulings file: R-1 (an input to test, not a ruling; tested in the note's "The readings R1-R8, tested", verdict below).
- Tree read: T = 4af8b6a7792acec4f93a3ed3c166b4a3dc3e8c6d (main 4af8b6a77). `build/pcrec` built at T in the worktree (rc 0) for the runs C-30, C-31 and the R4 example.
- Delivered: `docs/design/graph_form_arch.md` (STATUS: DRAFT, for a pcrec-critic ARCHITECTURE round) and one line in `docs/design/CLAUDE.md` (commit 8cfab27f5). Nothing under src/, cli/, lib/, tests/, scripts/, memfn/. No IDs filed; proposed register rows are P1-P3 by description.
- Citation note: the spec-cite pre-commit hook reads "findings §N" as a citation of `docs/spec/findings.md`; the note therefore cites `docs/dev/pred/graph_form_findings.md` as "GFF §N" (defined in the REQUIREMENTS line).
- Premise findings (STOP RULE, recorded, none blocking): P-1 the premise-test greps print 2 hits each (declaration + definition), premise holds; P-2 [VLOOKBEHIND] stage 2 is backreferences in a lookbehind, not a product mechanism; P-3 the tree already evaluates the case fold and width-1 lookarounds at parse; P-4 the A-REV overlap cond_family.md §5 names is on the machine table, the superset fact and the VM host, not on dfa.c's construction.

## NOTE

- R1 (AST widened, not a new tree): SUPPORTED. Both engines lower from the AST; 44 .c files read it; 0 hits for operator/hole/mark kinds (C-1..C-4, C-28).
- R2 (tree stays syntax; `&` evaluation a lowering choice): SUPPORTED with a qualification (the tree is not pure syntax today: D23 fold, T3's A_CTX) and two collisions: case closure over an evaluated result needs its own node/scope; "cannot be formed" errors must be judged at the definition (owner question unused-definition-error).
- R-1 (marks preserved to lowering dissolve R2's collision): dissolves the TIMING half only. Witness checked: GFF §4.2 predgraph1 `/(?i)${/x(?!ab)../ & /x.*/}/` holds on `xab`; hand-worked, preserved marks fold the lookahead body to `[aA][bB]` and refuse `xab`. Needs one more clause: the place-walk stops at an evaluated-where-written operator and records a case closure over it; then timing is free. and-edge-mark decides only later places' marks.
- R3 (toolkit lands first, separable, answer-identical, DFA-MIN-FAST first client): SUPPORTED with conditions (canonical renumbering for byte identity; B3 accept-value key and island exclusion kept; no second subset construction).
- R4 (Boolean nodes + XOR tool proves rewrites): PARTLY. The tool needs RM-1 + existing emptiness, not an AST kind; it proves language-preserving rewrites (altcls, trie, loop-in-loop) but cannot see possessify or atomic discharge (REFUTED for those); set equality differs from reported-match equality (`a|ab` vs `ab|a`: `0 1` vs `0 2`, run) - owner question compare-means.
- R5 (four lookaround mechanisms = variants of one product): PARTLY. [ENG-LOOK] and A-REV S3 are DFA-host and VM-host forms of one checker; REQ-LOOKAROUND L2 is a facts reader; VLOOKBEHIND stage 2 is outside the family; D164's end mark is a member the list missed. Proposed: one lookaround-lowering table, walked after resolution (RM-2).
- R6 (tags designed into the seam; TDFA after lookarounds): SUPPORTED for the seam (S9's key; D164 B3 already carries a distance tag in accept values and minimize keys on it); order not mine, dependencies stated.
- R7 (VM calls the same checker): SUPPORTED for regular capture-free bodies (arev.md §2.3 host, cond_family C4); capturing/backreference bodies stay VM code.
- R8 (case marks/holes no pcrec client; byte-identical): SUPPORTED with the D23 fold STAYING at parse: mark + as-written set as a WIDEN beside the folded set; moving the fold is not answer-free.

## FORM AND TRIGGER

FULL form. Trigger: at least 11 existing decision sites touched (a floor: S5, S6, S7, S8, S9, S10, S14, S21, S22, S23, S25), mechanisms added: operator and hole kinds, a widened class leaf, a toolkit layer, a checker component in the DFA state identity, a VM checker call, an equivalence tool. Remodels that land first: RM-1 (toolkit core with one partition refinement; DFA-MIN-FAST client) and RM-2 (lookaround-lowering table decided after resolution). Register rows: 5 rides per pass, 4 joins, 12 (A-REV S1M, A-FACTS) rides, 3 conditional, 8 joins IFACE-PUSH; proposed P1 (one closure walk), P2 (one NFA-build entry), P3 (interim machine field, noted deviation).

## OPEN QUESTIONS

1. lookaround-pause-lift. TODAY: VLOOKBEHIND, REQ-LOOKAROUND and STREAM's A-REV chain all wait on this note. EXAMPLE (run at T): `(a)(?<=\1)b` is refused today; stage 2 would accept it, and no checker automaton can serve a backreference body. LEANING: lift for VLB stage 2, REQ-LOOKAROUND L2 and A-REV S1/S1M/S2; keep S3 held until the design states the one checker table. Records: owner 2026-11-30 "lookaround-pause: yes"; vlookbehind.md §6.2; arev.md §4.1.
2. compare-means. TODAY: no tool; the never-match test exists. EXAMPLE (run at T): `a|ab` and `ab|a` accept the same strings but report `0 1` vs `0 2` on `ab`. LEANING: equivalence means the same reported matches; same-string-set is a weaker second answer. Records: D196 add. 2, D196 item 1.
3. unused-definition-error. TODAY: no predicate front end. EXAMPLE (hand-worked): `B := /(a)\1/ & /a+/`, never used. LEANING: a compile error at the definition. Records: one-scope-rule, resolve-then-insert line 4, conservative-first, GFF §4.2.
4. vm-fallback-per-front-end (CONFIRM). TODAY (run at T): `(?<=foo)bar` goes to the VM under auto, refused under `--engine=dfa`. EXAMPLE: the same lookaround inside a predicate program refuses unless the program opts into the VM. LEANING: confirm. Records: GFF §9.3 item 4, first-build-engine (b), all-dfa (stated), lib/builtin/import, size-policy.
5. when-means-scope (CONFIRM). TODAY: no operators. EXAMPLE (run by predgraph1, GFF §4.2): `/(?i)${/x(?!ab)../ & /x.*/}/` holds on `xab`. LEANING: confirm that "evaluated where written" rules which set `i` widens, not build timing. Records: case-flag-by-spelling, meaning-not-spelling, rulings file R-1.

## SELF-CHECK

- Every site-map row carries a command (C-1..C-31) re-run at T, a class and a goal/rule; zero-hit vocabulary (C-28) mapped to new shapes.
- Every CHAIN->TABLE/SHARED/WIDEN row lands in a remodel (RM-1, RM-2), a matched register row, a proposed row (P1-P3), "already satisfied", or is CONDITIONAL with its trigger named.
- No algorithm, schedule or order; "Dependencies, not an order" states needs only.
- Name-list counts stated as floors; plan rows by tag; spec by §; GFF cites spelled to pass the spec-cite hook.
- Lints: `make -s test-doc-lint` and `make -s test-plan-lint` run in the worktree before this report's commit (results in the lanecheck record).
