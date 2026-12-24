# soundness

## Findings

**SOUND-1 — CONFIRMED — severity: answer.** Section 4, "Readers to teach", row kset.c; src/facts/kset.c:630-631.
The one-character landing walk (`land_char_from`) steps the NFA PER BYTE: `if (cls_has(st.cls, b)) seeds = st.t1`. Neither the
table ("successors and width edges: many successors") nor the prototype teaches it, though the text says the list is what the
prototype needed. In the prototype `t1` is the piece's EXIT, so the first byte of a character counts as the whole character,
the walk calls the path accepting, and the fact `land_char` is granted where it is false. The reverse pass is then
dropped and the span is wrong.
Input: `[^é\x00-\x7f]|é\d`, `-e utf8`, subject `éé1`. Observed: wide (0,5). Expected: (2,5) (tree and libpcre2). Same with
`--engine=dfa`, and with `é\d\d\d` on `é12é123`: wide (0,9), expected (4,9).
No sharing of a class is needed: a wide class and a literal character with the same lead byte are enough.
The design should say: this walk needs the successor FOR ONE BYTE, not the set of successors. List it on its own line, give all
per-byte readers (this one and dfa.c:3763) one `step(state, byte)` accessor, and leave no meaningful `t1` on the new kind, so
that a reader not taught fails loudly instead of reading the exit.

**SOUND-2 — CONFIRMED by reading (the prototype avoids it, the text does not) — severity: answer / memory.** Section 4: "kept in
the compile's arena" together with "src/opt/dfamemo.c: sameness compares the automaton".
A compile that retries (size ladder, dropped machines, engine fallback) is several attempts, and each attempt's arena is freed:
`job_cleanup` ends in `pcrec_arena_free(&cx->arena)` (src/core/compile.c:609), and `cx.arena` is the only arena a pass has.
The machine memo outlives the attempts (`dmemo`, compile.c:3175; its own arena). So a memo key that copies the state copies a
pointer to a freed automaton. Compared by pointer, it either never hits, so the memo is lost exactly for the dear classes,
or it hits because a DIFFERENT class's automaton got the same address and number, which restores the wrong machine; compared by
content it reads freed memory. dfamemo.c:495-506 states this very hazard as the reason the island and checker builds bypass the memo.
wide.patch does not show it: its cache is a process-wide `static DetFrag *det_cache` of malloc'ed blocks, never freed.
The design should say: the automata live in storage with the memo's lifetime (one cache per compile, beside `dmemo`, freed with it),
found by content (sequences and direction); then equal pointers mean equal automata and the memo keeps working.

**SOUND-3 — CONFIRMED — severity: design (evidence).** Sections 4 ("artifacts are the same except where a size of the NFA or a
limit is read"), 8.1 and 10.2: byte identity plus 24 movers did not and could not find SOUND-1.
The sentence is false: in SOUND-1 the bytes move because a derived FACT changed, with no size or limit read. The populations miss it by
construction: `pops.py` (generated) and `small.py` draw from `a`, `b`, `X`, `[ab]`, `[^b]`, `\w`, `\p{L}` and assertions, and never a
non-ASCII literal beside a wide class. The 24 movers come from the generated population only. An independent alphabet found the
error with its first pattern.
Section 8's test list ("classes in loops, forward and reverse") would also stay green. Tests that can fail, by name:
(a) `[^é\x00-\x7f]|é\d` on `éé1` = (2,5) and `é\d\d\d` on `é12é123` = (4,9); (b) wide classes beside literals sharing the lead byte, and sharing
only the last byte; (c) a population of such mixes (class, literal character, narrow class with common bytes) compared with
libpcre2, not only with today's build; (d) for each taught reader a sabotage that makes it read the exit as the one successor;
(e) a retry-ladder compile holding two different wide classes, for SOUND-2.

**SOUND-2, evidence.** The memo does serve wide classes across attempts today: `(\p{L}{1,4}(ab|cd)){1,40}z -e utf8` under
`PCREC_DFA_BUILD_TRACE=1` (tree) makes 3 attempts, and the third prints `memo=hit` for both the search machine and the reverse machine (16.3 M
states walked, saved). This is the compile that would compare or read an automaton of a freed attempt.

**SOUND-4 — CONFIRMED by a count — severity: memory.** Section 4, kset.c row: it names many successors, not the buffers. `wadvance`/`wvisit` write
the frontier's successors to a scratch of `nfa->n` ints (kset.c:264, 529, "`next` scratch of `nfa->n`"), before any duplicate is dropped. Today one
state gives one entry, so it fits. With shared successors it need not: for `\p{L}` the 148 states at depth 2 step to 299 targets and the automaton has 298
states (it fits by 2 or 3 split and accept states); a class where 5 lead bytes share 5 second-level states has 25 targets at depth 1 against 11
automaton states, a write past the buffer. The prototype allocates `n * 70` and hides this.
The design should say: push each successor through the walk's seen-marks directly, no intermediate list (then `n` is again the bound).

**SOUND-5 — CONFIRMED — severity: doc.** Section 4: "The minimal machine and its numbering do not depend on the NFA". The byte classes do:
they are refined by the NFA's own byte sets (`eqclasses`, src/ir/dfa.c:618), and the new node refines by target. With
`-fno-altcls-merge`, `é(?i:ſ)*|1孩` goes from 24,218 to 24,001 bytes of C with a renumbered class map, and `[^é\x00-\x7f]{1,2}[^\x00-\x7f]` from 33,548 to
31,350. Answers agree (3 of 3 such movers; 0 differences on this axis). The new partition can only be equal or coarser, so tables do not grow.
The design should say that the class map may get coarser, and that the deny axis (`make test-axes`) is where bytes move, so an
identity gate run only at default options does not cover it.

**SOUND-6 — CONFIRMED by reading — severity: maintenance.** Readers of the NFA missing from the section 4 table, besides kset.c:630 (SOUND-1):
| reader | untaught, what goes wrong |
|---|---|
| src/opt/dfamemo.c:298 `checker_kind_ok` | a wide class in a lookaround body is refused as an internal error (loud). The prototype taught it; the table does not say so |
| src/ir/dfa.c:2354 `near_table` | edges found by `k == N_CLASS` or `eps_edge`; the new kind gets NO predecessor edge, silently, so checker distances are short |
| src/ir/nfa.c:1468 `pcrec_nfa_mark_distances` | re-aims only `t1`/`t2`; a state's own successors keep the numbers of the old NFA, silently |
The last two are kept safe only by the two exclusions (checkers in the product, marked tails), which the text states as a convenience ("until someone needs
them"). It should call them preconditions and have both functions refuse the new kind by an internal error.

## PROBED-AND-HELD

Runs: soundness/p1.tsv, p2.tsv, p3.tsv through fz.py and fz2.py (every start offset 0..n of about 90 subjects each, a third of them ill-formed
UTF-8; all groups compared tree to wide; the overall span compared with libpcre2 at character offsets of valid subjects). 139 patterns, 18 refused
alike by both builds, 121 compiled: 91,829 answers, 22,938 matches. fz.py's "MOVED" column in p1 is wrong (the file name was inside the text);
the counts here are from recount.py, which removes it.
- **Artifacts that moved: 14 of 121.** 10 are SOUND-1 (stamp `RX_DFA_START` from `reverse-pass` to `landing`); 9 of the 10 gave wrong spans on
  these subjects, 156 wrong answers in all; the tenth, `é(?!1)` as the second branch, holds the false fact but no subject showed it.
  3 are SOUND-5. 1 differs only in the number in `RX_ENGINE_WHY` (16426 / 16432 cells). The other 107 are the same bytes, so their answers prove
  nothing beyond identity.
- tree against libpcre2: 0 differences.
- Held, same bytes: captures round wide classes, greedy / lazy / possessive loops, overlapping wide branches with priority (`(\p{L}{1,2}|é1|ê)*?`),
  lookbehind and lookahead of both signs, (*UCP) with \b, `^ $ \A \z \Z (?m)`, nullable patterns (retry machine), \K, one recursion.
- "Disjoint, so order carries nothing": held. Every wide class comes from one splitter over a sorted disjoint code-point list (lower_enc.c:328-392),
  so caseless, negated, \N, `.` and set-valued classes arrive alike; the boxes are prefix-free forward, and in reverse too, as a lead byte ends every
  reversed sequence. Literal characters and one-box classes have no alternation and stay byte chains. Closure order is kept because a class's threads
  are contiguous in the list. Separate wide classes in one alternation do overlap; the design keeps their order (`nfa_alt`), and the runs agree.
- NFA size: smaller with the new node in all 5 classes counted, both directions (e.g. `\p{Lu}{1,100}q` 21,104 to 7,504 and 27,702 to 8,402); minimized counts equal.
- Other readers checked and fine: the VM emitter reads no NFA; known.c:324 and nfa.c:1711 ask only for assertion kinds; compile.c:4068 reads only the count (for a stamp).
- Not covered: \X (not implemented); `[A--B]` (refused in this syntax), so set operations were not run; callouts; ill-formed subjects against libpcre2.

## End
CRITIC COMPLETE
