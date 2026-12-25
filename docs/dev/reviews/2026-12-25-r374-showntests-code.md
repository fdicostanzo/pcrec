# Review r374: lane/shownpat and lane/corpwalk, two test branches

RULINGS (main, 2026-12-25): F1 the pins are committed; the marks by the landing lane. F2 FIX-NOW by the landing lane (landstack10). F3 and F4 PLAN: F4's reason goes in with the stack; F3 waits for the next reader of the corpus that is not Python. Both land with the stack.

Subjects: main 3ad4072d1; lane/shownpat 779c1fbfd; lane/corpwalk 20fd00e9d.

## Verdicts
- shownpat: MAY LAND after F1 (F2 cheap, same pass). No wrong expectation found.
- corpwalk: MAY LAND. F3 is a limit of the new guard, not a regression.

## Findings (ranked)
F1 FIX-NOW shownpat: the d3 re-pin is not in the tip. worktrees/shownpat has tests/memfn/d3_census.tsv and d3_floor.tsv
   modified, uncommitted (job shownpat-pins2 green; shownpat-pins failed). Repro: `git -C worktrees/shownpat status --short`.
   Commit both, drop the four `[RE-READ: written at ...]` marks (the report's own OWED).
F2 FIX-NOW (small) shownpat: weak sets.
   a) No unset capture anywhere: `grep -E '^g [0-9]+ -1' tests/shown/*.rxt` = 0, so `(a)b(c|d)?` and `(a|ab)(c|bcd)?(d*)`
      are never asked with the optional group skipped. Each block's groups are asked on two copies of one fragment only.
   b) The "near miss" MATCHES, so no non-empty non-match exists: `(\w+)\s+\1`, `(?:^|b)[a-c]+\d`, `[\p{L}]`,
      `[^\p{L}]` (byte), `(*UCP)\bfoo` (byte), `\p{Lu}.{0,14}x` (byte), `[\p{L}\p{N}]` (byte), `[éèê]{3}` (byte),
      `(?:\p{L}+[ ,.]*){3,8}\?` (utf8).
   c) `([^a-z ])`: the frame "-- " itself matches, so no single-match case reaches a match in mid-text.
   Anchored patterns lacking mid-text/several cases are expected, not listed.
F3 PLAN corpwalk: corpus_readers_check.sh sees only `*.py` under scripts/ and tests/ with `"--list-source"` or
   `'--list-source'` as a whole literal. Planted in a copy, all GREEN: shell-string call ("pcrec --list-source f"),
   built flag, a .sh reader, a Makefile line, tools/*.py, a suffixless script. S5470 plants only the caught shape.
   Shell readers already exist (tests/lookaround/run_product_emit.sh:403; it goes red on zero blocks, K257 names it).
   Readers with their own .rxt parser are outside it too. Now: say the scope in the script header. Later: all files.
F4 PLAN shownpat: run_axes.sh:594 adds "bytes of emitted code (limit" to the dfa list with no comment, while the FIFTH-shape
   comment above says that substring is deliberately the other row's. Add the reason (size cap on the DFA code).
F5 REJECTED known_fail ratchet: per FILE. With one of the two req_lookahead blocks passing it stays "still failing",
   exit 0; both passing: "NOW PASSING", exit 1. Existing design, one cause for both blocks.

## Held
- Accounting (own reader over --list-source of main, shownpat, k261, k262, backfloor): 124 rows, 124 distinct;
  84 new / 32 on main / 7 branch-only / 1 `(a)&a` (bool_ops_d27, cases.tsv). Exact bytes after one unescape: nothing
  altered between out.tsv and the tests; no extra pattern in the new files.
- Oracle (own ctypes libpcre2, ALL expectations, not 200): 351 m, 342 n, 185 g, 181 mg, 10 perr, 0 mismatches.
- Suite 1067/0. Three planted expectations (group end, mg count, perr offset): 3 red, each for its reason.
  Compiler fault (`\d` loses '2' in cls_bits.inc): 106 red across 4 files.
- known_fail file fails with the VM step give-up on both blocks, the stated reason.
- dfa axis on long_text.rxt (the report had not re-run it): 16 documented refusals, 0 undocumented, 0 mismatches.
- corpwalk population: old and new corpus() on one tree give 4541 patterns / 70483 subjects, equal lists.
  A planted unlistable file: old silently unchanged, new exits naming it.
- Re-pin reason TRUE: utf8, DFA elems 3000: `[^c]{0,4}$` and `(?m)...` are vm + no-nullable-collapsed at 94c4a66d3~1,
  dfa at 94c4a66d3 and tip; witness `(?:ab){0,16000}` is vm with the tag. Variant job green.
- d3 +5 failed compiles per cell = the perr blocks and one declared utf8 vm refusal (floor note; read, not recounted).
- rxtsource pins move by the new files (blocks +170 = 168 shown + 2 known_fail). `git merge-tree` of the two branches: no conflict.

## Not verified
- The mining of out.tsv from the chat transcript (patterns lost or altered there; `"(GET) ` looks cut).
- make test / make strict (neither lane ran make test); startset manifests' re-pin; mech S5470 (job log only, green).
- The floor value 2 (carriers not recounted over the corpus); subjects' byte/utf8 adequacy beyond F2's classes.
