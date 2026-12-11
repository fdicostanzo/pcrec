# REACH findings — round r219 rd27code

## Findings

### REACH-1 — CONFIRMED. 3d-B's admitted primed restart: run-pinned rows never reached; the moved primed reseed runs on 16 cases from 8 of 15 handoff patterns, and on no case for either K<0 pattern
Severity: answer-coverage (design). Effort: S (add about 5 case lines; the corpus's "do not edit" rule means a new file or a ruling). Blast radius: the lever arm's claim to test 3d-B.
Where: tests/lookaround/d27_restart/*.rxt (generator: tools/sweep.py `curated_block`); site list from checkers.md 3d-B ("five landing kinds on three rows (`run-pinned-bounded`, `run-pinned`, `handoff-reentry`)") and restart_theory.md §1.6.
Census (stamps read from the emitted C, 68 distinct patterns x {W,M} x {default, lever}, 272 compiles): on M's lever arm, 24 artifacts are primed (`rx_prime_fwd`) and 15 of them take NEXT `handoff`. On W's lever arm none take it: the same 15 sit on the PARKED rows memchr, byte-class, memchr-bounded and byte-class-bounded, and W lever differs from M lever on exactly these 15. Primed `run-pinned` and `run-pinned-bounded`: 0 patterns in every arm on both trees (`run-pinned` appears once, in the default arm's VM-hybrid erased prefilter, `a{2}(?<=aa)b`, which is outside the theory's scope).
Case reach is EXACT, from gcov on M's lever artifacts compiled with --coverage, counting the moved-landing statement `forward_state = scan_position ? rx_forward_primed_seed_state[rx_prime_fwd(subject, subject_length, scan_position) ...`, which sits inside `if (landmark_position - scan_position > 0)`. One run per corpus case. Result: 16 cases reach it, an ms/mc pair on one subject for each of 8 patterns: (?<=ab)c, (?<!ab)c, (?<=aa)b, (?<!a|bc)c, b(?<=ab)c, b(?<!ab)c, (?<=a)(?<!ba)b, (?<=aaa)b. 7 patterns reach it on 0 cases: (?<=a|bc)c, (?<=b)a+(?<=ba)c (K=-1), b?(?<=ab)c (K=1), (?<=aa)a(?=a), (?<=ab)(?=c) (K=-2), (?<=ab)c(?=ab), (?<!aa)a(?=a). Both K<0 patterns are among them, and K<0 on a primed machine is the admission 3d-B adds that is new.
Short cases that DO reach it (each one reseed execution on M lever, answer = python re, checked): `ms 0 "cac" 2 3` for (?<=a|bc)c; `ms 0 "baabac" 4 6` for (?<=b)a+(?<=ba)c (K=-1); `ms 0 "cabc" 2 4` for b?(?<=ab)c; `ms 0 "cabcab" 3 4` for (?<=ab)c(?=ab). For (?<=aa)a(?=a), (?<=ab)(?=c) and (?<!aa)a(?=a), an exhaustive search of every subject over {a,b,c} up to length 7, at every start offset, found no case that reaches the statement: (?<=aa)a(?=a) reaches it (first at `aabbaa`) but never at a landing where the answer could differ, and the other two never reach it. Probably their verified run is exact, so the entry lands on a match; that is SUSPECTED, not proved. So for K=-2 the corpus cannot reach the site, and the only reachable K<0 instance is the K=-1 case named above.

### REACH-2 — CONFIRMED. 6 of the 16 cases that reach the primed reseed cannot tell a STALE landing from a correct one, and the author's CTRL control cannot see landings at all
Severity: answer-coverage. Effort: S. Blast radius: the negative-lookbehind half of REACH-1's reach.
The model, stated: a moved landing L that skips the reseed leaves state s0 there, which is the empty-past search of s[L..] (restart_theory Lemma S0, row STALE, r201 B-8). Theorem 1 says a landing is wrong-detectable only if the true search from L and the empty-past search from L end at different places. F-4's hazard is a 1-byte-only seed on a 2-byte window, modelled the same way with 1 byte of past. Each model was evaluated at every position in (o, answer start]; this is an upper bound on what any landing could reveal.
Result: the 3 negative-lookbehind reaching pairs, (?<!ab)c `abcbcac`, (?<!a|bc)c `acbcc` and b(?<!ab)c `abcbc`, have their one NEXT landing (at 4, 3 and 3) where the empty-past search and the true search agree. So a reseed-deleted mutant gives the same answer on all 6 cases. Under the 1-byte model, only (?<=aa)b `abaab` and the long (?<=ab)c / (?<=aaa)b subjects can tell.
Short cases that reach AND are sensitive (gcov-confirmed one reseed execution, M lever answers correct): `ns 0 "abcabc"` for (?<!ab)c (landing 5; sensitive to both the empty past and the 1-byte past); `ns 0 "acac"` for (?<!a|bc)c; `ns 0 "abcabc"` for b(?<!ab)c (plus `mc ... 0` on each).
sweep.py's CTRL (`m = rx.search(s[o:])`, sweep.py about line 270) blinds the oracle at the START OFFSET only. A NEXT-row restart fires INSIDE a scan from any offset, including 0, so CTRL is a control that cannot fail on the restart hazard this corpus is named for. A landing-aware control (empty-past or 1-byte-past search at each landmark hit minus K) is the general form; see REACH-5.

### REACH-3 — CONFIRMED. The start-offset choice: 13 patterns that read before the start have no case a start-blind oracle gets wrong, and 24 of the 25 end-of-subject cases are vacuous
Severity: answer-coverage. Effort: S. Blast radius: about a fifth of the corpus's cases.
Measured over all 305 cases (all 305 expectations re-derived by python re: 0 mismatches). For search cases, compare the start-blind answer `re.search(s[o:])`, shifted back by o, with the expected answer. For mc, run the same blind search in each step of the find-all loop. Results: 50 of 220 search cases (135 with o>0) and 13 of 85 mc cases disagree with the blind oracle, so 63 of 305 cases can fail a pcrec that forgets the past. By pattern class:
- lookahead-only: 16 patterns, 74 cases, 0 can tell by construction (a W=0 machine, whose restarts are sound by Theorem 4);
- negative-lookbehind-only: 14 patterns, 54 cases, 8 can tell;
- positive lookbehind: 38 patterns, 177 cases, 55 can tell.
The cause is in `curated_block`: the offsets it picks are 0, the first match's start (67 cases), start+1 (58) and len(s) when there is no match. At the first match's start, a negative lookbehind is also satisfied by an empty past, so the blind oracle agrees by construction. At len(s), 24 of the 25 cases are patterns that cannot match there anyway. Also, for every non-lookbehind group and for each `(?<!` / `(?<=[` / `(?<=^` / `(?<=\b` ... prefix, it uses only `subs[:1]`.
The 13 patterns that read before the start but have 0 cases that can tell, each with one short case checked on M default AND M lever (python re's expected answer = pcrec's in all 26 runs; the blind answer differs in every one): `ns 1 "ac"` (?<![ab])c; `ns 1 "ba"` (?<!\bb)a; `ns 1 "ab"` (?<!a)b; `ns 1 "ab"` (?<!a)b(?!c); `ns 2 "abc"` (?<!ab)c; `ms 2 "bab" 2 3` (?<=a)(?<=ba)b; `ms 1 "abc" 1 2` (?<=a)b(?=c); `ms 1 "bac" 1 3` (?<=b)a+(?<=ba)c; `ms 1 "bac" 1 3` [ab]+(?<=ba)c; `ns 1 "bc"` a*(?<!b)c; `ns 1 "aab"` a+(?<!aa)b; `ns 1 "abc"` b(?<!ab)c; `ns 1 "ab"` (?<!(?<!a)a)b. Four more (a(?<=a)b, a{2}(?<=aa)b, (?:ab)+(?<=ab)c, and (?:ab)+(?<=bb), which never matches) cannot read before their start: no finding.

### REACH-4 — CONFIRMED. run_lever.sh is a second lever runner beside run_product_emit.sh, without its reach assertion, and it re-runs half the corpus on byte-identical artifacts
Severity: maintenance/design. Effort: S. Blast radius: make test-lookaround's runtime and its verdict.
Byte-identity: the emitted .c and .h were compared after normalizing the prefix-named include. Default vs lever are identical for 35 of the 68 distinct patterns (39 of 76 blocks, 151 of 305 cases), on both W and M. So about half of run_lever's 305 "PASS" cases test nothing the default arm (test-corpus) has not already tested.
The sibling: tests/lookaround/run_product_emit.sh, rows 2-3 of its header ("an answer-only file is green on the VM if a lever misses"), runs the same `PCREC=build/pcrec-harness RXTFLAGS=--harness=product` mechanism through a FILES table `file|table`. That table asserts each block is `RX_ENGINE "dfa"` and carries the site's own text. run_lever.sh checks answers only, so if the lever stopped reaching (every block back on the VM or on the PARKED rows, as on W), it would stay green. The whole-corpus product arm also already exists in tests/axes/run_axes.sh (`INTERNAL_ARMS+=("--harness=product")`, opt-in test-axes), and this corpus joins it automatically.
So run_lever.sh is a parallel mechanism, not the family's shape. The family's shape is a row in run_product_emit's table, with an arm-flags column (its FILES rows force `--engine=dfa`, and this corpus deliberately does not) and a reach anchor, for example `rx_prime_fwd(subject, subject_length, scan_position)` on M, which 15 blocks carry.

### REACH-5 — CONFIRMED (doc/coverage). Named restart sites with ZERO reaching patterns, and the general form with its unlocks
Severity: doc (coverage statement), design. Effort: S to state in CLAUDE.md/AUTHOR_REPORT.md; M for the general form.
Site x arm table, as distinct-pattern counts (W default = M default exactly; lever columns given as W/M where they differ). P = primed DFA, U = unprimed DFA, H = VM hybrid (erased).
- NEXT handoff: default H7; lever U2 + P0/P15.
- NEXT offset-set: default H4; lever U1.
- NEXT offset-set-bounded: U2 / U2.
- NEXT run-pinned: default H1; lever 0.
- NEXT run-pinned-bounded: 0 everywhere.
- NEXT first-class-bounded: default H1; lever 0.
- NEXT first-memchr-bounded: 0 everywhere.
- PARKED rows: memchr H22 / H8 + P11/P6; memchr-bounded U3+H1 / U5 + P5/P1; byte-class H2 / P4/P0; byte-class-bounded U2+H1 / U4 + P2/P1.
- FIRST handoff entry: K>=0 default H9, lever U2+P13; K<0 default U2+H2, lever U2+P2.
- LOCATE: cover 11/12, unanchored 53/53, landmark-walk 2/2, empty 0/1, rev-end 0, char-step 0.
- RECOVER: attempt-start 11/13, end-minus-width 39/39, reverse-pass 16/16, pinned 0, landing 0.
- VM reseed: adaptive 21/6, adaptive-dense 8/0, clamped 10/2.
- ITER_RETRY: retry 9/11, retry-budgeted 2/0.
ZERO reach in every arm and tree: NEXT run-pinned-bounded and first-memchr-bounded; primed run-pinned (3d-B's admitted row); NEXT first-class (CR_VM); pred-memchr; LOCATE rev-end and char-step; RECOVER pinned and landing; START0 SEEK (no `-e utf8` block); end-window clamp (every artifact `RX_END_WINDOW "none"`, since no pattern is end-anchored); reverse priming (no `rx_prime_rev`); the primed K<0 NEXT reseed at the case level (REACH-1).
GENERAL FORM: the population x site reach matrix. Rows are restart_theory's own site anchors (`restart/rssites.py` already enumerates them by grep). Columns are a corpus's blocks x arms. A cell is an exact case-level reach count, from gcov of the anchored statement as done here (no plant needed). Each admitted ADMIT row gets a floor of >= 1 SENSITIVE reaching case, judged by the landing-aware control of REACH-2.
UNLOCKS, each with its trigger:
(a) Turns "this corpus tests restart" into a checkable statement per site. Trigger: any new or changed ADMIT row, for example 3d-D un-deferred or a primed run-pinned row becoming reachable.
(b) Inverts or retires the lever arm. Trigger: U3 step 4's default flip, after which the lever's primed artifacts become the default arm's and run_lever.sh is 100% redundant. The useful arm then becomes `-fno-long-lookaround-dfa` (the VM twin).
(c) A landing-aware CTRL in sweep.py, which fails on the stale and 1-byte reseed. Trigger: the next change to `pf_emit_ofs_reseed` or `pf_moved_reseed_of`.

## PROBED-AND-HELD
- All 305 case expectations were re-derived with python re (re.search(s, pos); find-all per match_api §3.1, sweep.py's py_findall): 0 mismatches. The 76 blocks are 68 distinct patterns (8 are repeated in long.rxt).
- Default arm W vs M: emitted .c and .h byte-identical, after normalizing the include line, for all 68 patterns. 3d-B moves lever artifacts only, as checkers.md says. Lever arm W vs M: exactly 15 differ, all of them PARKED -> `handoff` on a primed machine, which is 3d-B's declared mover shape.
- Scope column (RS-2): 0 of 68 lever artifacts are `vm` AND primed on either tree. The 8 lever VM artifacts are the \b / ^ / nested / unbounded-lookahead patterns.
- Every gcov-reaching case gave the expected answer on M lever (16 corpus cases + 8 named witnesses). The 13 REACH-3 witnesses are correct on M default and M lever (26 runs). No wrong answer was found.
- The 3 VM-hybrid default artifacts with a moved seeded reseed (`(?<=aa)b|(?<!a)c`, `(?<=a)(?<=ba)b`, `(?<=a)(?<!ba)b`) reach it on 3, 2 and 2 corpus cases (gcov). This is the erased scope, outside ADMIT, and held.
- Compiles: 272 census (68 x 2 trees x 2 arms) + 26 witness = 298 pcrec compiles, under the 600 budget. Coverage runs: about 9,000 gcov'd executions of existing artifacts (no pcrec compile, no plant; my own --coverage build of emitted C in scratch).
- Witness lengths: the minimum named witness is 2 bytes (`ac`, `ab`, `ba`, `bc`) and the maximum named witness is 6 (`baabac`, `cabcab`, `abcabc`). The exhaustive reach search covered every subject over {a,b,c} of length 1..7 at every offset, for the 7 non-reaching patterns. Corpus subjects run from 2 to 603 bytes.

## End
CRITIC COMPLETE
