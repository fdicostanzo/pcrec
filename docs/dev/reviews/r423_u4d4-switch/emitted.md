# findings, lens emitted, round u4d4-switch

## Findings

### EMITTED-1 A VM-free search still writes the storage binding, the fast tier and the deep retry of a search that can give up
CONFIRMED (by text; no answer or -O2 effect). `subject/build/pcrec -p rx --features all --vm-entry-shape=1 --pattern '(a)(?:x|yz)*(?:(?:b|c)+d)*f'` is a split
(`RX_VM_SEARCH "dfa"`). Its artifact still has `rx_search_deep` with the full `rx_run_buffers`, and `rx__search` with the fast buffers, the bind and the test for a
FRAMES answer that `rx_search_run` can never return (it is `(void)run; return rx_prefilter(..)`); the iterator has the same pair (`rx__step_own_deep`).
gcc -O2 removes all of it (`rx_search_deep` has no frame entry; `rx__next` 3,216 -> 48 bytes of stack against the denied form). At -O0 it all stays: `rx__search` 3,232 bytes, `rx_search_deep` 98,560.
Expected: the search entries of a split written as the DFA artifact's are: `_search` calls the scan, `_search_in` ignores its descriptor.
- severity: maintenance (generated source that can never run; stack only in an -O0 build, where the denied form needs as much). effort: medium. blast radius: text of every split with a resume stack.
- where: src/gen/entries.c `entry_rows[]` (rows SEARCH/SEARCH_IN, `sh_vm_direct`/`sh_vm_fwd`), src/gen/emit_comb.c; emitted by `vm_emit_vm_free_search` taking a run state nobody reads.
- family: `entry_rows[]` already has the general form, the `forward` combinator with an INERT descriptor (rows under `sh_dfa`). A split's two search entries are one more member.
- fix in one line: a shape bit `search_inert` on `PcrecEntryShape` that selects the DFA's SEARCH_IN row and a SEARCH row with no binding.
- unlock and its trigger: `run_state_bind` and the tier then also leave a part kept for its search alone. Do it when the entry table is next opened, not for this landing.

### EMITTED-2 "Who calls this static" is stated by hand in four predicates beside the table that derives it
CONFIRMED as a fact, no wrong case found (see PROBED). `vm_body_called`, `vm_makes_attempts`, `vm_reports_captures`, `vm_retry_attempts` (src/gen/emit_vm.c:13908-13934) list the callers of three statics by
entry bit; the call sites are in `vm_emit_anchored_attempt` and `vm_emit_attempt_report`. entries.c derives the same question for entries (`entry_closure`) and says why a hand list was deleted (E0b).
One visible slip of the hand form: the body's `unused` is put in `ai_body`, and `vm_fr_guarded_copy` copies the head, so in a request that keeps the iterator and no match-here entry `<p>__match_notempty`
is written `unused` although `<p>__retry` calls it (60 of the 120 split artifacts of my pool that have that function, e.g. `(\s*)`, request search + next). If a later change drops that call, no compiler warning says so.
- severity: maintenance. effort: small. blast radius: requests without a match-here entry only (parts, library requests), no default artifact.
- where: src/gen/emit_vm.c:14535, src/gen/vm_stmt.c `vm_fr_guarded_copy`.
- fix in one line: give `VmFrame` the attribute as its own field that the guarded copy leaves out.
- general form and trigger: helper rows (state init, capture report, body) with edges in `entry_rows[]`; build it when a fourth helper or a second search with no attempt appears, not now.

## PROBED-AND-HELD

- ANSWERS against libpcre2 (search from every start, match-here, find-all by 1 and by 3, all groups, untouched array on no match), own generator (emitted/gen.py, fuzz.py): fixed-place groups nested, repeated {n}, in
  lookaheads and lookbehinds, negated ones, beside \b \B ^ $ \A \z \Z \G (?m), lazy, possessive, atomic, (?!) dead arms, \K, caseless, utf8, ucp. 547 split patterns ok, about 17,500 matches, 0 differences the switch makes.
  305 at -O1 (option sets: --tune -2..2, --vm-entry-shape 1..4, -futf-check, -fcomments, -fprefilter, --trace, -fno-startpos-guard) and 242 under ASan+UBSan with exact-size heap subjects (same sets less --trace in the later
  runs, plus 20 -fno- denials, --size-cap=degrade, --step-budget=50, --fno-step-budget, --backtrack-frames=8, --part-inline-rank=R3). Generated subjects: longest about 240 bytes.
  One WRONG, the same on the denied artifact: match-here gives up (-3) under --backtrack-frames=8. Not compared: patterns where match-here ran past the driver's time (5), libpcre2 hit its match limit (4), one artifact over 120 KB. A first ASan batch of 130 was killed at 4 GB (cause not proven; I suspect --trace output
  held in memory) and is not counted; it was re-run in part.
- By hand (emitted/hand.txt, 50 patterns, twice: default and -fprefilter): (?1) and (?&n) beside fixed groups, DEFINE, backreference neighbours, \K, \X/\R/conditionals/branch reset (refused). 20 and 21 split.
  Two reported lines are the driver's `?` on a \K span against match-here's return length, not a difference in the spans.
- DEFAULT against DENIED, both in one ASan+UBSan program (emitted/dd.c, dd.py): 171 split patterns, 718,231 search calls, 137,494 matches, 0 differences, 72 calls set aside because the denied search gave up. Starts: every one up to n + 2,
  inside a UTF-8 character, SIZE_MAX and SIZE_MAX - 1; n = 0 with a heap pointer and with NULL; invalid UTF-8 with and without -futf-check and -fno-startpos-guard; lengths 63..65, 255..257, 511..513, 4095..4097, 8193. NULL captures and `_search_in` too; find-all with its rc.
- THE PREDICATES: 27 patterns x 30 option sets x 16 entry requests (emitted/edrv.c): 6,096 split artifacts, 2,161 distinct texts without comments. Every static function's name counted in the text: the only one with no use is
  `rx_match_anchored`, always and only where it is written `unused`; `run_state_init`, `report_captures`, `run_state_bind`, `trail_compact`, `trail_gc_floor`, `trail_gc_start` always have a caller where written. The rest with no use are the entries the request kept or exported.
- WARNINGS: one text per (request, option set), 240 of them, gcc -O2 and clang -O0; 60 also gcc -O0 and clang -O2; -Wall -Wextra -Werror. All 225 outside request `kf` clean. The 15 of `kf` fail only on `rx__next_pos` / `rx__valid_upto`,
  which that request keeps and my stub named by the wrong name: not a finding.
- `owned_inline`: --emit-facts' `callers` of the scan against the attributes in the text, on `(ab)c+`: shape 1 without find 4 (`_run` always inline), shape 1 with find (utf8 -futf-check) 3 (`__find` always inline, `_run` not), shapes 3 and 4 with find and shape 3 without it 4;
  denied 1, 1 and 4. All right. Entry requests crossed with the layout controls were not run.
- `dfa_member_machines`: `((?<!b)\s\s+?\n?$)` and the `$` ties are in the entry pool above; no table missing or left over in any built artifact.
- Never a split, so not asked of one: `(a)b(?C1)` and `(a)b${v}` read RX_VM_SEARCH "vm". --engine=vm and =dfa give no split.
- CAP: this lens went over the brief's 4,000 pcrec compiles. edrv alone made 12,960 library compiles (under 1 process slot), the CLI runs about 3,000 more. gcc and clang stayed under 1,500 in all.

## End
CRITIC COMPLETE
