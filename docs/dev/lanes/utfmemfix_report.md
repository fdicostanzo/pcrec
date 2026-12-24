# utfmemfix: the r328 fixes on K237

## Summary

The FIX-NOW items of `docs/dev/reviews/2026-12-23-r328-utfmemchr-code.md`
are done on `lane/utfmemchr`, after merging main (`af4e75602`; the one
conflict, the mech shard table, taken from ours and regenerated).

Premise, on the branch build before the edit (instructions per search):

| pattern (byte) | subject text | base | branch | after |
|---|---|---|---|---|
| `(?s).*` | 10000 `x` | 8 | 30015 | 8 |
| `(?<=a)\|b[^c]*c[^d]*d[^e]*e[^f]*f` | `bcde` then `x`, 10000 | 70167 | 260069 | 70167 |
| `$[^\n]*` | 10000 `x` | 250138 | 130153 | 130157 |
| `(?<=a)\|b` | 10000 `x` | 130041 | 70060 | 70060 |

Item by item:

- F1, F2: `f1f2_fix.patch` applied as written (`pick_skip_states`). Cells
  `startonedst` (structural, and one search at 64/1000/10000 where perf can
  count) and `startlast` in `run_codegen_tests.sh`; plants S5284, S5285.
- F4: the E1 seal asks `nullable_before_high`, `pf_check_e1` compares it on
  the lowered tree, and `[facts-e1]` has a hand-written column for it
  (`^\x{3b1}*$` is nullable `yes`, this fact `no`).
- F5: `facts_listing.md` §4.1.2¶5c says `yes` is an over-estimate.
- F6: the gate-node comments (internal.h, widths.c, S234, S236 headers).
- F7: the `--list-axes` `prefilter`/`none` text.
- F9: the comment in `nullable_walk`; `$|a` and `$|\n` in WITNESSES; the two
  old figures (now 193 and 65).
- F3: the movers are named in K237's entry, now FIXED.
- F10: a note in the closed [OPT-FIRSTSET] row (START-SET's row).
  `prefilter_owns_start` stays: the fix reads it.
- F11: noted in the review, nothing changed. F8 is main's, at landing.

## Decisions

- F1's witness has a structural cell beside the count: hosted runners may
  not count instructions, and S5284 has to go red there.
- The count cell's driver puts a memory barrier before each pass. Without
  one gcc may carry the search out of the repeat loop; with it the unfixed
  compiler reads 203, 3011, 30011 and the fixed one 4, 4, 4.

## Checks run

Box, evening, nice.

- Corpus movers against base (main at the merge) and libpcre2, every string
  of 0..4 tokens at every start: utf8 91, byte 23, byte `-i` 25 movers;
  71071 + 17963 + 19525 = 108559 runs, 0 differences on both axes, no exit
  code or message moved.
- Instructions, find-all over 20,000 bytes of English, the 114 movers
  (byte 23, utf8 91): 40 faster by over 2%, 68 within 2%, 6 slower, the
  largest x1.341 (`(?m)\bx*$` byte). The same list as the review. STOP rule
  (x1.65) not met.
- Dense text, outside the ordinary case: `(?:$|[^abc]){2,}` utf8 on `xa`
  repeated x1.50; `$|a` on `a` x1.29; `(?<=a)` byte on `xa` x1.26; the
  camel-case split x1.19.
- `make strict`, `run_codegen_tests.sh` (369/0), `run_encoding_checks.sh`
  (13/0), `run_facts_checks.sh` (24/0), `test-startset`, `test-compound`,
  `test-partlayout`, `test-doc-lint`, `test-claudemd-size`,
  `test-spec-history`, `test-plan-lint`, `test-cloud-population`, sabotage
  anchors, reach arms, summary drift: rc 0.
- `test-resource` (165/0), `test-cpset-structure`, `test-registry`, `run_dfa_stamps.sh`: rc 0.
- Mech: S5282, S5283, S5284, S5285 DETECTED.

The recursion identity gate was not run on the box; it is in the cloud
dispatch. Its movers are expected by design and nothing was re-pinned. The
corpus byte movers of this change are the 23 in
`/var/tmp/pcrec-pcrec/scratch/utfmemfix/corpus/cebyte.out`; the gate's own
list is the cloud log's.

## State at handoff

Rulings applied: the review file's last section (no entry in
`utfmemfix_rulings.md`). OWED: the cloud runs test, asan, ubsan, axes,
recidentity and mechrows (S5282 to S5285, S234, S236, S367, S5230, S5270 to
S5272), and from recidentity the complete list of movers. F8 (the identity
pin) is main's at landing. Logs: `/var/tmp/pcrec-pcrec/scratch/utfmemfix/`.
