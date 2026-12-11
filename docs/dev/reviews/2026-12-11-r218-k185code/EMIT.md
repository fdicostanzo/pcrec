# EMIT findings — r218 k185code

## Findings

### EMIT-1 — the spec still quotes the removed entry text (CONFIRMED; doc/contract; effort trivial; blast: one spec paragraph)
`docs/spec/tuning.md §2.18` ([2.18¶3]) at SUBJECT spells the seeded entry verbatim as
`if (<m>_is_stop(state) && !<m>_is_dead(state)) goto <prefix>_forward_scan_edge;`. SUBJECT emits
`if (<m>_is_stop(state)) goto ...` (every one of the 25 changed artifacts below). The subject diff has no `docs/spec` hunk
(`git diff 26540ef98 0377f0d38 --stat -- docs/spec` is empty). D80: the spec is the contract and is updated in the same change;
the paragraph also says "dead or a head" for the per-iteration test, which stays true of the loop body — only the entry sentence is stale.
Repro: `sed -n 446p docs/spec/tuning.md | grep -o 'if (<m>_is_stop.*scan_edge;'` vs `grep 'seeded straight' EMIT/subj/m7.c`.
Fix: rewrite the quoted entry and say why it has no dead conjunct (the dead entry left through `f->dead` above it).

### EMIT-2 — three in-tree comments still name the entry test `is_stop && !is_dead` (CONFIRMED; maintenance; effort trivial)
- `src/gen/emit_dfa.c:14915` — emit_scan_loop's OWN header comment: "The entry test is the loop's OWN stop test (`is_stop && !is_dead`)",
  directly above the body whose K185 comment says the conjunct is gone ("NO DEAD TEST HERE").
- `src/opt/scanedge.c:158` and `:535` — the precondition-(8) rationale says the entry dispatch asks "`is_stop && !is_dead`, the loop's own test".
The same grep (`grep -rn 'is_stop && !is_dead'`) also finds dev_journal/plan_completed/known_issues (historical, fine) and the new
run_opt_werror.sh:8 (describes the old shape on purpose, fine). These three are live descriptions of current code, and read against the new
"NO DEAD TEST HERE" paragraph they contradict it. A later reader "restoring" the conjunct from the header comment brings K185 back.

### EMIT-3 — "one that cannot never holds the sentinel" is a RUNTIME claim on the narrowed RECOVER arm; the program TEXT still writes the sentinel there (CONFIRMED textual; SUSPECTED as a future -Werror; maintenance; effort small; blast: RECOVER walks where `dfa_seeded_entry_can_be_dead` narrows)
On the `seeder` arm (`dfa_seeded_entry_can_be_dead`, emit_dfa.c ~4577) the dead statement is dropped because no FORWARD ACCEPT can put
the walk on a dead cell, but the initializer still contains the sentinel: seed-table cells (65535 / -1) and, where `rd->s0 < 0`, the
constant arm itself. Witness `(?<=a)(foo)(?=b)` under `kit/pc subject harness -p rx --features all --harness=product
-fno-rev-end -fno-start-width -fno-start-landing` (EMIT/run/X5cda8b.subject/a.c:322-323):
`reverse_state = match_end_position < subject_length ? rx_reverse_seed_state[...] : -1;` then `if (rx_reverse_is_stop(reverse_state)) goto rx_reverse_scan_edge;`
with NO `is_dead` statement above it. Textually: -1 -> is_stop true -> edge (`reverse_state == 2` false) -> views ->
`rx_reverse_accepts_class(accepting, -1, cls)`, i.e. the exact K185 shape (sentinel reaching an accept read), guarded only by a fact gcc
cannot see (a forward accept never lands at n for this pattern). Same for `(foo)(?=b)`, `(foo)(?!q)`, `(fooo)(?=[0-9])`, `(f|g)oo(?=x)`,
`(foo)(?=\n)`, `(foo)\B(?=d)` (seed tables with dead cells, no dead statement; byte arm with the three deny flags).
NOT a regression: BASE's `&& !is_dead` false arm fell to the loop top and reached the SAME accept read, so SUBJECT routes the textual
sentinel to an equivalent read (asm-equal class). Not an answer bug: ASan+UBSan + libpcre2 differential clean on all of them (below).
Not a -Werror today: `kit/werr` -O2 and -O3 rc=0 on X5cda8b / X1f8630 / X83268a, BASE and SUBJECT. The point is that the new comment's
argument ("never holds the sentinel") is stronger than the emitted program, and `opt_werror_witnesses.txt` has no row from this
population, so the K185 class can come back on the narrowed arm (a gcc whose VRP folds the `: -1` arm, or a table it can index-fold)
without the new check seeing it. Suggest: word the comment as "cannot be dead AT RUN TIME (on the seeder arm: no forward accept places
it there; the text may still hold the sentinel)", and add one narrowed-RECOVER witness to the opt_werror manifest so its population covers the arm.

## PROBED-AND-HELD

(a) SOUNDNESS of "the state cannot be dead at this line", arm by arm (code read at SUBJECT emit_dfa.c 14920-14990, 4533-4598, 15121, 15340, 15760, 15823, 16346, 16519):
- `f->entry_set` (rev-end one-seed / tagged form W): EXACT. `entry_dead = sn<0 || snl<0` (resp. `sn<0`) is computed from the same `sn`/`snl`
  whose cells are the only two constants the caller writes into the state; held by construction. No mover found on this arm in 9 probes
  (rev-end shapes carried no scan edge), so held by reading only.
- `!entry_set && !seeder` (every forward / anchored / landmark / rev-end multi-seed walk): `dfa_entry_can_be_dead` = s0<0 || any emitted
  seed cell (incl. every primed column row via `pcrec_dfa_seedcol_has_dead`) is dead — the full set of values `emit_init` can write; held by construction.
- `seeder` (RECOVER): narrowed to cells a forward accept can reach (byte view, `e==n` -> s0, dist `moved`, island fallback). Probed hard
  (EMIT-3 is the textual caveat, not an unsoundness): 9 narrowed RECOVER artifacts whose seed table holds dead cells and that emit NO dead
  statement, byte arm and --harness=product, BASE and SUBJECT each, ASan+UBSan (-fno-sanitize-recover) + libpcre2 differential at EVERY
  start offset: `(foo)(?=b)`, `(foo)(?!q)`, `(fooo)(?=[0-9])`, `(f|g)oo(?=x)`, `(foo)(?=\n)`, `(foo)\B(?=d)`, product `(?<=a)(foo)(?=b)`
  (s0 itself dead, `: -1` arm), `(?<=\d)(boo)(?!\d)`, `(?<![a-z])(xoo)\B`; plus utf8 `(foo)(?!q)`. 0 mismatches, 0 sanitizer reports.
- Every `f->dead` value leaves the walk: dir dead_entry `return 0;`/`return -1;`, RECOVER `return 0;`, rev-end `break;` (inside `do{}while(0)`),
  multi-seed `continue;`, landmark `{ landmark_position++; continue; }`; reverse dir has dead_entry NULL and a NULL dead with a can-be-dead
  predicate is a loud ctx_fail (14944). The edge body is always guarded by `state == head` (emit_scan_edge 14329), so even an unsound
  predicate would make SUBJECT's dead entry a no-op edge then the same accept read BASE's fall-through hit (equivalent failure class).
(b) EMITTED VS REPLACED:
- Population: 170-pattern seeded sample of the 660 corpus patterns with \b/\B/lookbehind (+ quantifier), default arm: 6 movers (152 no
  seeded line, 12 reject EMITFAIL); plus 8 census-manifest patterns (4 move, 4 have no seeded line by default), 13 product-arm pairs
  (3 K185 witnesses + 10 movers), 6 deny-flag RECOVER pairs. BASE vs SUBJECT diffed on 27 pairs (14 default, 13 product) + r2: 26 changed
  pairs, EVERY changed line is the seeded entry (`is_stop && !is_dead` -> `is_stop`), 1 per machine (q1 `(?<=ab)c+` product: 2, forward +
  anchored); 5 pairs byte-identical (no seeded line). Nothing else moves.
- gcc -O2 -S BASE vs SUBJECT on 5 movers: `\b\w+\b` rx__search 160->148 insns, `\W*?\b\w` 198->171, `\b\K\w+` rx_prefilter 170->155,
  `(?<=a)oo+` identical asm, `(?<=ab)c+` product 292->292 (layout moves). No function grows; no lost folding seen.
- -Werror -O2: product K185 witnesses BASE rc=1 array-bounds -> SUBJECT rc=0 (3/3); 9 other product movers rc=0 both.
- Answers BASE vs SUBJECT vs libpcre2 (ASan+UBSan builds, every start offset, rx_search; rx_match too on the two anchored movers): 14 default
  movers + 3 product witnesses + 4 utf8 (UTF oracle WITHOUT UCP, which is pcrec -e utf8's \w), ~25.5k searches each, 0 mismatches,
  0 sanitizer reports; utf8 outputs byte-identical BASE vs SUBJECT (only mid-character offsets differ from the oracle, E-7 vs nomatch, both trees).
- Minimum witness length reached: subjects exhaustive to length 4 over a 7-symbol alphabet (pattern literals + a 0 space \n _ x, \x80/\xff or é)
  plus 1500 random of length 5-9, i.e. 4300 subjects per pattern, all offsets 0..n. Budget used: ~375 emits, ~120 gcc.


## End

CRITIC COMPLETE
