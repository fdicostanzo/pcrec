# checks

## Findings

"Standing tests of this change" below = walker_ends.rxt at the default, --tune=-2 and --engine=dfa (tests/harness/run.sh), plus state_code_check.py. Plants are `plant:checks-NAME` (edit files: checks/e.NAME.json). "Movers" = corpus patterns (corpus_walker.jsonl, 578) whose text the plant changes; 0 movers means no corpus pattern can show it. All are gaps in this change's tests; no answer of SUBJECT itself was found wrong.

- CHECKS-1, CONFIRMED, maintenance (test), effort S, blast: rows S6104 and S6105. **The witness in the header is not what goes red.**
  - S6105 names `(x+)(?:abc(y+)?|(a)|(ab))`. Its 38 red cases are `^(?<!a)a*\b` (22), `^a*\B` (13), `^(?:ab|(?m)a(?:$|\Z))` (3), all three of them the walker (logs/S6105.harness.log). The named witness's `__groups` text holds no `switch` at all, and `answers --a subj --b plant:S6105 --engine=dfa` gives 0 differences on it over 22,807 calls. So no red line comes from a `switch` of the group step, which is what the header claims.
  - S6104 names `(?:(a)$|(a))(\n|b)`. Its 4 red cases are all `(?:(a+)$|(a+)\b|(a+))`. The named pattern would show it (`answers` differs on "a\n\n"), but walker_ends.gen.py gives it four letters `abc\n`, so its short texts stop at 2 bytes and no text has "a\n" with something behind it.
  - S6097, S6098, S6103, S6104, S6105 (and S6101, S6102) have no SAB_REACH; that is why this drift is silent.
  - Fix: add "a\nb" and "a\n\n" to the subjects of `(?:(a)$|(a))(\n|b)`; correct S6105's header or give it a group pattern whose text has a `switch` with writes; add a SAB_REACH on the named pattern to S6097, S6098, S6103 to S6105.

- CHECKS-2, CONFIRMED, answer class (test gap), effort S, blast: walker_ends.gen.py. **Four wrong walkers or writers pass the standing tests of this change.** Each was green in all four runs; each witness below differs from SUBJECT and from libpcre2.
  | plant | what it does | corpus movers | witness to add |
  |---|---|---|---|
  | end-eolfirst | walk_state: `endv >= 0 ? endv : eol >= 0 ? eol : s` asks EOL before END | 0 (default, -e utf8, --engine=dfa) | `^a(?:\z\|$\n)` on "a": (0,1), plant none |
  | nl-plain | `walk_end(w, eol, w->newline, 1)` reads UPC_PLAIN | 1, `^x\|a$(?=\n)`, caught only by tests/compound/split.rxt (2 cases) | `^a(?m:$)\Z` on "a\n": (0,1), plant none |
  | match-count | `kit_matcher` shares by the number of intervals, no memcmp | 5, at --tune=-2 only | `^(?:[acegikm]+1\|[bdfhjln]+2)` at --tune=-2 on "bb2": (0,3), plant none; "ba2a": none, plant (0,3) |
  | widen-hi | `intervals()` widens the last one to 255 though 255 is in `no` | 0 (default, utf8, tune -2, dfa) | `^[^\xff]+` on "b\xff": (0,1), plant (0,2) |
  And cls-255 (`class_table` leaves byte 255 in class 0): 0 movers at default, --tune=-2, --engine=dfa; 57 at -e utf8, not run there. Witness `^(?:\xffa|a|bb)$` on "\xffa": (0,2), plant none.
  walker_ends.gen.py has subjects above 0x7f only for SET, and none where byte 255 decides. S6098 covers a matcher keyed on `yes` alone, not one keyed on the count.
  - Also: walk_state's comment gives `(?m)a(?:$|\Z)` as the pattern that "needs both" (EOL view, accept read for a newline). It does not: the nl-plain plant answers it right (2,983 calls). `^a(?m:$)\Z` is one that does. (doc)

- CHECKS-3, CONFIRMED, answer class / out-of-bounds read (test gap), effort S, blast: pcrec_code_start. Plant start-collapse drops the clause `c[n - 1].nway == 1` from `while (n > 1 && c[n - 2].nway == 1 && c[n - 1].nway == 1 &&`. The case "at 0" is then dropped in front of one that reads `subject[at - 1]`, and the artifact reads subject[-1]. 11 corpus movers, 449 of 4,000 in gen1. Green in all four runs, although walker_ends.rxt holds a mover (`(?<=b)\G`); tests/possessify/composition_d27.rxt, which holds movers too, is green (9,002 cases). `answers --asan` reports a heap-buffer-overflow read on 11 of 11; without asan only `\Ga*\b` on "" differed. So `make test` cannot see it; I did not run `make asan`, which should. Fix: a start case in state_code_check.c with one way at zero equal to the first way of a later case that asks the byte before, held by text (no `subject[at - 1]` without an `at == 0` test in front) or by a canary byte before the text. No sabotage row plants any clause of that loop.

- CHECKS-4, CONFIRMED, speed (test gap), effort S, blast: state_code_check.py. **The floor of the lever does not see loops lost for one class.** Plant nl-noloop: no class that holds '\n' may stay. Answers are the same, 29 corpus texts change, among them `^[^,]*$` and `(?s)^a.*`, whose whole class shares '\n'. All runs green: the lever still moves 24 of 61 texts (SUBJECT 28, floor 20). A plant that gives loops only to states without an EOL or END view moves 14 and is caught. Goal G4 rests on these loops. Fix: name the patterns that must move (at least `^[^,]*$`, `(?s)^a.*`, `(?m)^[^c]*`) instead of only a number.

- CHECKS-5, CONFIRMED, maintenance, effort S. Plant noevery (`.every_byte = false` in walk_write): all runs green, 0 movers. The field is read by the record check alone, so the walker's records are then no longer held to "no byte left out", and nothing says so. S6101 plants the check, not the customer's claim. Fix: print `every=1` in the STATERECORDS line and require it for `walk`.

- CHECKS-6, CONFIRMED that nothing tests it, SUSPECTED that it cannot fire; design, effort S. emit_dfa.c walk_state, `(!o->end.writes || (o->has_last_nl && !o->last_nl.writes))`: without the second half (plant sw-nolast) no text moves over corpus_walker (578) and gen1 (4,000). My argument, not proved: the EOL view accepts whatever the state accepts, so where `writes` is set `last_nl.writes` is too. To confirm: a proof, or an internal error on that branch run over the corpus. Fix: delete the half or say why it stays. The first half is held (sw-noend: 7 red).

- CHECKS-7, CONFIRMED, maintenance, effort S, blast: tests/anchored/match_here.py. **The form `next-byte` counts something else now.** Its regex `\n *if \(at \+ 1 == end .* last = ` is the line for the last newline, which a `$` tail gives. Over split_pool (1,126 patterns, 577 splits at the byte encoding): 408 have that line, and NONE has an end written on a way (`last = at - N` on any other line), the form for "an end the next byte decides". Of the 85 that read their accept by class in BASE, 24 no longer count. The floor rose from 160 to 700 and the old claim has no floor. Fix: call it `last-newline`, and add a split whose start part has an end on a way, with its own floor (or state that there is none).

- CHECKS-8, nit, maintenance. span_store_check.py `joins`: the new skip for `compound` hides every function whose name starts with rx_match or rx__match in the one compound witness `^|$`. At gcc -O2 that is one join each in rx_match_caps and rx_match_caps_in (BASE: none). A join the DFA writer itself caused there would now go unseen; `rx__search`, `rx__next` and `rx_next_n` stay checked. Fix: skip the two names, not the prefix.

## PROBED-AND-HELD

- 23 plants of my own. RED in the standing tests (red cases default / tune -2 / dfa; core = failed lines of state_code_check): sw-noend 7/7/7; end-noendv 86; gtbl-off (s1g's varies flag) 85, core 1; seed-off (pcrec_dfa_needs_seed ignored) 31; from-off-one (gseed off for CAND_ONE_FROM) 90, core 1; noguard (range guard for `gstart`) 27; steps-dead (`steps()`) 86, core 5; plain-lastnl 0/0/4; plain-writes core 1 only; plain-endw core 1 only; endalone-nolast 30/30/34, core 1; run-long 10; loops-off-writes core 1 (the floor); most-short 2, core 3. GREEN: the seven of CHECKS-2 to CHECKS-5 (cls-255 included) and sw-nolast. Not planted: order of the zero and from cases, `a_bot`, the negated matcher, the switch's default.
- Rows, read from logs/: S6039, S6082, S6090 to S6099, S6101, S6102, S6103, S4090, S4120, S5904, S5909 go red and, where the header names a witness, it is among the red (checked by pattern for S6090 to S6099 and S6103). gcc refusals are 2 patterns in S6090 and 1 in S6095; the other red lines there are answers. I ran S82 (gpos.rxt, 3 red, as its header says) and S6100 by hand (gcc -O2 on its pattern killed at 30 s, rc 124). S1114 and S1120: the plants build, their suite was NOT run. S693: read only, its anchor is the current number.
- REACH probes run on the CLEAN tree (run_sabotage_matrix.sh header), so they only prove that the text exists; that is their contract.
- Same detection twice: S6092 and S6094 share their first witness `^[^,]*$\n`, but S6094 is red on 7 patterns and S6092 on 2; two different clauses, both worth keeping. S6099, S4090 and S4120 differ (place, distance ignored on a way, distance ignored everywhere).
- Deleted rows S1112 and S1125: justified, by reading. Row P2, which both plant, is gone, and the only source of `uncopyable` was the walker's label table. The defect class stays visible: evaluator.py now reports any part gcc refuses to copy, and run_partlayout.py compiles always_inline on the prefilter of `^(a)b`. Not run by me.
- Respelled greps in tests/codegen/*.sh, read: none passes on empty text. §6c needs a non-empty figure; 5.12g and 5.12i need a positive match; wordctx's new bucket needs a mutant that differs; gstart_identity's old text `(start == startpos)` was already stale in BASE and is right now. I did not run these scripts.
- Read and no fault found: split_cases.tsv, start_readers.tsv, label_printers.tsv, moving_check.py (its clean run is rc 0).
- walker_ends.rxt clean: 0 failed at the three flag sets; state_code_check.py 74 PASS. Witness lengths: kit `answers` up to 4 letters (5 in a few), plus random longer ones.

## End

CRITIC COMPLETE
