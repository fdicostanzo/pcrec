# Lane graphdesign: the graph form's first units, design rev 0 (report)

Deliverable: `docs/design/graph_form.md` (STATUS: PROPOSED rev 0), on branch lane/graphdesign, base 2930c53ba. Also: `docs/design/CLAUDE.md`'s file line for it; the history index entry (`docs/dev/history/claude_md/docs__dev__lanes.md`).

## STATE AT HANDOFF

- STATE: done (design only; no file under `src/`, `cli/`, `lib/`, `memfn/src/`, `tests/` edited).
- Rulings file `docs/dev/lanes/graphdesign_rulings.md`: empty at every re-read (start, before the WIP commit, before this report). Last R-n applied: none.
- Premise test: `git grep -n 'A_LOOK' -- src/core/internal.h` prints the kind (`A_LOOK,` internal.h:1282); `git diff --stat 7f65af6f6 HEAD -- src cli lib memfn/src | wc -l` -> 0 (and from f90cb23b7 -> 0): no cited code moved.
- Binary: `build/pcrec` built once at B in the worktree (`timeout 900 nice make -j2`, rc 0) after `scripts/boxlock status` read "free" (it was HELD by `mincensus-b` when the lane started, so the first draft cited the note's runs; the R-1..R-3 runs in the design were made after).
- Owed runs: none. Commits: a WIP commit of the design, then the delivery commit.

## DESIGN SUMMARY

1. **The family node.** `A_LOOK` stays the zero-width member and LOWERS INTO the family's checker rows; it does not become a general kind. A written `&`/difference is a second kind (`A_BOOL`, placeholder) with a host and checker operands, added with its first writer (the predicate front end): by D62 and lookaround_design.md §3.1(a), a zero-width one-child node and a consuming two-operand node are different STRUCTURES, and folding SPAN into `A_LOOK` would leave all 76 `case A_LOOK` arms silently wrong. The unification is at the evaluation: one table, one checker builder, one state-identity widening. `A_LOOK` gains one field in U1, `row` (index + 1, zero = UNDECIDED, read loudly).
2. **The lowering table** (`pcrec_look_rows[]`) gains an action record (the fallback's construction moves into its row), an evidence struct, per-host columns (DFA host, VM host), an erase column per engine, an engine-mask column and a reach column (S36); rows `ctx-node`, `end-mark` (REQ-OPEN e2-placement), `product`, `lookaround`, later `vm-checker` and `tagged-product`. The engine verdict becomes one first-match table `engine_answer_rows[]` (splice, look-row, ctx-unstamped, island, discharged), retiring the `CALL_SPLICE` hand test. Row `product`'s admission reads no post-resolution fact, so the walk stays at the parse-time port and PR-2 does NOT fire for [ENG-LOOK]'s first move.
3. **One checker mechanism in dfa.c**, symmetric under direction: a checker reading CONSUMED text (lookbehind forward, lookahead in reverse) is a per-STATE component (`gchk`, a tuple of checker states in the key, primed from the bytes before the scan); a checker reading UPCOMING text (lookahead forward, lookbehind in reverse) is a per-THREAD obligation in an interned payload; a thread reaching ACCEPT with obligations pending holds a TENTATIVE accept with a distance and keeps its lower-priority shadow until it resolves; the accept value is widened (D164 B3's value-keyed accept, carried to the forward machine). Closure and resolution rules are two declared tables; the END view resolves leftovers; payloads canonicalize (set semantics plus a subsumption rule), which is the merge GFF §4.3 says a loop needs. Checkers are construction-local minimized DFAs from one builder (no Job field, no S1M entry); only the VM-host row stores a checker (an S1M entry). A_CTX is the width-1 instance and stays the context home.
4. **Tags** join the same payload (`tags` member reserved in U2), add a transition operation-list column and a final-ops accept member in U5; the refinement's input takes per-transition op lists (S10/PR-1); PR-4 fires on transition ops. The tagged checker (first-path rule, shadow set) and unbounded-lookahead tentative ends (a tag register) are U6.
5. **The case mark**: `CaseMark` with UNRECORDED = 0; on `A_CLASS` with an as-written set, and beside (not merged with) `caseless` on `A_BREF`/`A_VAR`; one as-written accessor over `u.ctx.written` and `u.cls.written`; the generic copies checked (altcls merges refuse across marks only inside a closure region, so pcrec text is byte-identical). No pcrec mover found that needs it before the front end. The place's closure is a FIELD on the family node applied in the product as a joint step over case orbits (design only; U9).
6. **[ENG-LOOK]**: moves capture-free lookarounds with regular, bounded, un-nested, context-free bodies, both directions, both polarities; unbounded lookaheads, capture bodies and nested bodies stay VM with named triggers. Units: U1 (table record, byte-identical) -> U2 (the mechanism dark behind a test-only lever, oracle-checked) -> U3 (the engine move: D193 re-count first, byte identity for non-movers, three-way oracle, timing, abi bump, spec hunks, deny internal unless a moved cell is slower).
7. **e2-placement, both sides**: E2's DFA half is this mechanism's path-final case, so under either answer it is not built twice; as a ROW (leaning) its VM column is E1's `A_ENDMARK` rewrite, which alone gives VM artifacts an exact prefilter, natural captures in Y and a longer necessary run.

## OPEN QUESTIONS

### For the owner

1. **e2-placement** — D164's forward trailing-lookahead lowering (E2) is ruled and designed but not built; the lookaround product would move the same patterns. TODAY (R-1 at B): `bar(?=baz)` and `item(?= done)` compile to the VM ("(\?=...) at pattern offset 3", "... offset 4"). EXAMPLE (R-2 at B): `bar(?=baz)` searched in `barbaz` reports `match 0 3`, the answer both lowerings must keep. What this design adds: in the DFA, E2's machine is the product's path-final case (a thread that accepts with the lookahead still pending, then reports its end three bytes back once `baz` is read), so the DFA side is built ONCE whichever way you rule. The question is only whether E2 survives as a ROW for what the product cannot do: inside VM artifacts (patterns that stay on the VM for another reason, such as a capture or a backreference elsewhere) it rewrites a path-final lookahead into consumption, which makes their prefilter exact, lets captures inside the lookahead report naturally, and lengthens the required literal (`item` becomes `item done`). LEANING: keep it as a row (your manager's lean), built after the product with E1's node; superseding it drops those three VM-side gains. Reply either way.
2. **vm-fallback-regex-text** (CONFIRM) — unchanged from the architecture note: at the state cap a regex-text pattern declines silently to the VM under the default engine and `--engine=dfa` refuses. TODAY (R-1 at B): `(?:a|b)*a(?:a|b){20}` is `"vm"`, "dfa overflowed: >32000 states at pattern offset 0". EXAMPLE: a lookaround whose product overflows after [ENG-LOOK] would do the same, falling back to today's VM code with the same answers. LEANING: confirm; this design adds no rung and no cap on that answer. Reply either way.

(compare-means is not touched by this design's units; the tool's interface in §7.4 holds under both answers.)

### For main

1. **PR-2 does not fire for the first move.** ARCH's dependency row says "[ENG-LOOK] needs ... PR-2 (its trigger fires)". The design's `product` row reads only parse-local facts (it declines `A_CALL` and `A_CAP` bodies), so the decision stays at today's port and PR-2 fires later (the first row admitting a spliced call or a `--no-captures`-stripped capture). Accept the narrower first move, or widen row 3 at U3 and take PR-2 with it?
2. **U2's lever and the abi number.** U2 lands the mechanism dark behind a test-only `--harness=` arm; under the lever, new emitted text (priming, start index, distance table) appears. The design puts the abi bump at U3 (the first DEFAULT compile whose bytes move). Is a lever-only text change an abi event (D76/D94)?
3. **The `A_BOOL` name** is a placeholder (D174 binds caller-facing names only; this kind is internal).
4. **U1 before need.** U1 is a no-mover that only pays at U3 (D77). It is listed as its own unit for reviewability; main may fold it into U2.
5. **The re-count's classifier** (6.2) must not reuse row 3's `applies`; a small independent text classifier over `docs/design/dfa_captures/classify.py`'s output is proposed. Who builds it (a measurement lane before U3)?

## READINGS TO TEST

Claims made by reading, not by running (for the critic round):
1. D62 + lookaround_design.md §3.1(a) imply two kinds for zero-width vs consuming nodes (the design's argument, 1.1).
2. All 76 `case A_LOOK` arms assume zero width over `.l` (stated as the hazard of a SPAN value in A_LOOK; not checked arm by arm).
3. `A_BOOL`'s kindrow row: PATH TRANSPARENT through the host is sound for the 13 S19 arms (a subset language read as its host's superset), and NEVER BODY is a conservative miss (1.3).
4. Row 3's admission reads no post-resolution fact (2.2): `pcrec_cwmax` over a call-free, capture-free body at the port equals what it would read later.
5. `pcrec_discharge_atomic` and the other pre-verdict passes read `A_LOOK` the same whatever its recorded row (2.2, from ARCH PR-2's per-pass list).
6. D67's revisit trigger is not met: the atomic discharge is answer-preserving on both engines, so an overflowing product needs no un-discharge (2.3).
7. A byte-level suffix checker over a UTF-8 body is correct at character boundaries (self-synchronization), so row 3 needs no byte-expressibility conjunct (2.1).
8. The first-certain-accept rule with tentative accepts and shadows keeps today's invariant that a later recorded accept comes from a higher-or-equal-priority thread (3.4): the load-bearing claim; U2's oracle is its control.
9. The payload subsumption rule (drop a lower (s, P2) when a higher (s, P1) has P1's obligations a subset of P2's and no conflicting tentative distance) is sound and keeps the payload table finite with bounded bodies (3.4).
10. The END view's resolution (leftover positive obligations fail, negative ones hold) needs no new view (3.4).
11. dfamemo.c's whole-struct copies can share the arena-owned payload and vector tables (3.2).
12. A construction-local checker is consistent with FAMILY-3 / arev.md §2.4 (`xprio` precedent): it needs no S1M entry (3.3).
13. Priming generalizes the previous-byte start selection, and with every reach <= 1 the emitted text is unchanged (3.6).
14. `pcrec_dfa_accepts_nowhere` is exact on product machines because they are reachable by construction (3.8).
15. E2's forward machine and the product's path-final case are language- and end-equivalent (6.4).
16. Under the closure (5.4), the joint step over case orbits reproduces r121 F2's witness (`[a-z]x & [A-Z]x` matches nothing under the place's `i`).
17. altcls's merge refusing across marks only inside a closure region keeps pcrec text byte-identical (5.2).
18. A forward machine with an unbounded lookahead dropped reports a wrong end under leftmost-first (`a(?=b+c)|ab` on `abd`: today `0 2` by R-2; the dropped form's `0 1` is hand-worked).
19. The existing caps bound the product's compile time no worse than today's patterns (3.7).
20. The `caseless` readers on `A_BREF`/`A_VAR` are the VM's and possessify's, so keeping the mark beside them moves no reader (5.1).

## SELF-CHECK

- GOALS first (four, each with who, a measurable form and a priority order; non-goals listed); the three standing questions answered, each with its relevance.
- Inside the site map: every unit names its S-rows; no site was added; the one dependency that differs from ARCH (PR-2 not needed for U3) is reported above, not silently changed.
- Checklist: every item of ARCH "What the design step must decide" has a row in the design's checklist table, answered or marked OUT OF SCOPE with its owning unit.
- Units in dependency order with gate, binding checks and deletions (U1-U9 plus the placed `vm-checker`).
- REQ-OPEN: e2-placement designed both sides; vm-fallback-regex-text designed on the confirm side with the other side named; size-policy's outcomes and their sites listed; and-edge-mark, minus-i-over-result, case-relation-beyond-ascii, ahead-placement marked at their sites.
- No ids taken: new sabotage rows and the abi bump are "the next number at landing"; no D or K number.
- Counts from lists are floors and say so; every "today" sentence carries a C-n, an R-n run at B or a grep given inline, or is listed above as a reading.
- Citations: plan rows by tag, spec by section, no file-colon-line cite of a spec or plan file.
- No file under `src/`, `cli/`, `lib/`, `memfn/src/`, `tests/` edited (`git diff --stat 2930c53ba HEAD -- src cli lib memfn/src tests` empty at delivery).
