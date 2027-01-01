# general

## Findings

### GENERAL-1 CONFIRMED. Severity: answer + memory. OLD (not introduced by the subject, NOT fixed by it)
**The same defect stands in the two default DFA search bodies: the necessary-text pre-check runs ahead of the range test.**
For a start within a few bytes of SIZE_MAX the pre-check's own loop test `pos + K < n` wraps, so it reads before the buffer;
on the attempt body its hit then replaces the start, and the call reports a MATCH.
- Answer, DEFAULT flags: pattern `(?m)^foo`, subject "foo" (n 3), `rx_search(s, 3, SIZE_MAX-1, caps)` returns **1**; match_api.md 3.1 par. 6 says 0.
  Same at SIZE_MAX, for `rx_search_in`, and for caps NULL. Also `(?m)^foobar`, `(?m)^foo$`, `\Gfoo|foo`, `\G.foo|.foo`, each under 5 flag sets: 25 artifacts.
- Memory, DEFAULT flags: pattern `\w+foo\w*`, subject "foo" on the heap, start SIZE_MAX-1: ASan heap-buffer-overflow, memchr from 1 byte before the buffer
  (SIZE_MAX-2: 2 bytes before). Also `[a-z]+foo`, `a.*foobar`, `^foo|bar`, `(?i)\w+foo`, `\w+(?:foo|fob)`, and the intersection `\w+foo&a.*`.
- Emitted text, `(?m)^foo` (r3/d0/x.c:91-122): `size_t handoff_position = rx_reqrun(subject, subject_length, search_from); ...
  const size_t start_max = subject_length; for (start = handoff_position; start <= start_max; ...)`. No line tests `search_from`.
- Where: src/gen/emit_dfa.c `attempt_entry` (17933 head, 17960ff clamp / width / pre-check) and `emit_unanchored` (16373 head, pre-check ~16400;
  its range line comes later, from the seed writers 7559 / 7570 / 7819). The wrap is in the kit's `while (pos + K < n)` (memfn/src/ofsskip.c:424, 442, 476),
  whose contract is a position inside the subject; the caller breaks it.
- The change's comment ("The loop's own test sees to that where the bound is the subject's end or offset 0") is FALSE for the `all` row: the loop starts
  at `handoff_position`, not at the caller's start. So is emit_dfa.c:1076's "leaves it to the entry's own range guard": a pre-check stands between.
- Starts n+1 .. n+7 are clean in every artifact; only starts that wrap fail. A caller reaches one with `(size_t)-1` / `(size_t)-2`.
- OLD: base b7e963b89 fails ASan on 9 of the 24 (pattern, flag set) pairs re-run there. That the WRONG ANSWER is on base too is by reading the diff (only the
  gstart row's text changes); it was not run on base.
- Count over my hand-picked sets (not a corpus rate): 128 artifacts bad (66 attempt body, 62 unanchored body). With `-fno-req-run` or `-fno-req-byte`: 0 of 56.
- Cause checked by changing one thing: `if (search_from > subject_length) return 0;` added as the first line of the emitted search body makes
  128 of 128 clean (no wrong answer, no ASan report) at starts n+1, n+2, n+7, SIZE_MAX-1, SIZE_MAX.
- Repro: `general/ask.py` (driver), inputs r1.in r2.in r3.in, results r1.tsv r2.tsv r3.tsv; `general/fixc.py` (answers without ASan, and the one-line test).
Effort: small. Blast radius: every attempt artifact gains one line, every unanchored-scan artifact has its line move up; pins move; the abi bump this lane already makes covers it.
**Recommendation: same fix, same landing** (see GENERAL-3).

### GENERAL-2 CONFIRMED. Severity: maintenance (test gap). NEW rows, old gap
The 8 new blocks in tests/base/startpos.rxt ask only starts up to n+7, and only on bodies with no pre-check. Their control block `\Ga|b` is described as
bounded by "the subject's end", but it has no necessary text, so it cannot see GENERAL-1. Wanted rows: `(?m)^foo`, `\Gfoo|foo`, `\w+foo\w*`, `[a-z]+foo`,
`\w+foo&a.*` at SIZE_MAX-1 and SIZE_MAX, answer 0 (source: match_api.md 3.1 par. 6). If the .rxt start field cannot carry those values
(not checked), a small C driver under ASan is needed. S6120 / S6121 plant only at the gstart branch.

### GENERAL-3 (the general form) Severity: maintenance
The range line has many homes. Emitted `if (search_from > subject_length) return 0;` is spelled as its own literal 9 times: emit_dfa.c 11347 (the forward direction's
`range_guard`, used by three seed writers and now by the gstart branch), 16950 cover, 17229 char-step, 17381 rev-end, 17587 landmark-walk;
emit_compound.c 97; emit_vm.c 13892, 13961, 14695. Variants: emit_dfa.c 11421 (-1), emit_compound.c 111 (`lower`) and 148, emit_vm.c 15248 and 15307
(`ctx->pos`), emit_iter.c 275 (`lo`), enc_utf8.c 499.
Where should the test live?
| choice | emitted bytes moved | verdict |
|---|---|---|
| one branch on the gstart row (the subject) | gstart artifacts only | leaves GENERAL-1 |
| the row's own data, beside `start_max` | same | same hole: the test is about the caller's position, not about the bound, and the pre-check runs before the bound is read |
| the shared front `attempt_entry`, straight after the head; and in `emit_unanchored` ahead of clamp, width and pre-check | +1 line on each attempt artifact; the line moves up on each unanchored-scan artifact | **do now**; removes the branch this change adds |
| one shared entry step that writes head, offset-0 rule and range test for all bodies | the order of two lines on cover / char-step / rev-end / landmark-walk unless kept as is | later row; trigger: the next new LOCATE row or the next body that takes a caller's position |
House rule it follows: emit_dfa.c 7549-7558 already states it for one reader ("THE RANGE GUARD MOVES ABOVE THE INITIALIZER", the K27 class: test before the first
read that depends on the position). The pre-check is a second such reader. coding.md has no numbered rule for it; I found none to cite.
Family: yes, it is one member of "facts about the caller's position, established once at the entry" (start-position guard, subject check, offset-0 rule, range test).
What a shared step unlocks: one place to plant a sabotage for every body; the kit's "position is inside the subject" contract true by construction at every entry site.

### GENERAL-4 CONFIRMED by reading. Severity: doc. OLD
match_api.md 3.1.1 par. 4-5 promise `<prefix>_next_pos` returns `pos + 1` for pos > n and always more than `pos`; at SIZE_MAX it returns 0 under byte
(enc_byte.c 54) and restarts from 0 under utf8 (enc_utf8.c 63). No out-of-range read. One clause in the spec ("pos < SIZE_MAX") is enough.

### Sibling table (a): who takes a caller's position, and which line tests it
| emitted function | range test | promised? |
|---|---|---|
| search, attempt body, gstart bound | emit_dfa.c 18252 (new) | 3.1 par. 6, holds |
| search, attempt body, other bounds | loop test only, AFTER the pre-check | 3.1 par. 6, **BROKEN (GENERAL-1)** |
| search, unanchored body | seed writers, AFTER the pre-check | 3.1 par. 6, **BROKEN (GENERAL-1)** |
| search, cover / char-step / rev-end / landmark-walk | 16950 / 17229 / 17381 / 17587, before any read | holds |
| search, empty bodies | none needed: answer 0 always. On the attempt route the shared front runs first, so a pre-check there would have the same hole (by reading; not reached) | holds where run |
| search, VM (own loop, split prologue, vm-free) | emit_vm.c 14695 / 13892 / 13961, first line | holds |
| search, compound controller | emit_compound.c 97, `lower` at 111 | by reading only |
| `_match`, `_match_caps`, DFA unwrapped | 11421, answers -1 | 3.2 par. 2, holds |
| `_match`, `_match_caps`, DFA search-filter | none of its own: through the search, then `caps[0][0] != pos` | answer held; the read of GENERAL-1 is inherited |
| `_match`, `_match_caps`, VM | emit_vm.c 15248 / 15307 | holds |
| `_match` of an artifact that matches nothing | none needed, -1 | holds |
| `_match`, `_match_caps`, compound | emit_compound.c 148 | by reading only |
| the `_in` forms | through the same bodies | as their body |
| `rx_next`, `rx_next_n` (and `rx_iter_at`, which only stores) | emit_iter.c 275, before any search | holds, also where `_search` fails |
| `__retry` (DFA, char-step, VM) | DFA has one; the other two none, reached only behind emit_iter.c 275 | holds |
| `__bind_checks`, the start-position guard, align | the guard's `pos >= n` clause | 9.2 par. 4, holds |
| `rx_valid_upto` | enc_utf8.c 499 | 3.1.2, holds |
| `rx_next_pos` | none needed below SIZE_MAX | GENERAL-4 |
Counted as rows: 18 rows, 2 broken bodies, 1 wrap in `next_pos`. Substitution output: no emitter there takes a start position (by grep of emit_subst.c).

## Patterns for the suite
`(?m)^foo`, `(?m)^foobar`, `(?m)^foo$`, `\Gfoo|foo`, `\G.foo|.foo` on "foo" / "foobar" at SIZE_MAX-1 and SIZE_MAX: 0. `\w+foo\w*`, `[a-z]+foo`, `a.*foobar`,
`^foo|bar`, `(?i)\w+foo`, `\w+foo&a.*` at SIZE_MAX-2, SIZE_MAX-1: 0 with no read outside the buffer. Source: match_api.md 3.1 par. 6.

## PROBED-AND-HELD
Asked at starts n+1, n+2, n+7, SIZE_MAX-1, SIZE_MAX; n 0 (also NULL subject), 1, 3, 6, 40; three texts; search (caps and NULL), match, match_caps, their
`_in` forms, next, next_n, valid_upto, next_pos; ASan + UBSan. Distinct artifacts that held, subject tree:
- gstart bound: 150 of 150 (no-captures, utf8, align, utf check, guard off, both tunes, lookbehind, captures, `&` under `\G`).
- cover 64, rev-end 40, landmark-walk 22, empty 10, unanchored 156 with no run pre-check that wrapped, attempt 46 on other bounds.
- VM 273 of 273, of which 36 carry a variable (`${name}`).
Not reached: a compound controller split (0 artifacts; its rows above are by reading); a char-step (island) artifact was not identified in the counts.
35 compiles were refused by the compiler (`&` under --engine=vm, `&` with captures, `(*COMMIT)`).
Process: I made about 990 pcrec compiles, over the 900 cap in COMMON.md (I counted after the third batch). No compile was made after that.

## End
CRITIC COMPLETE
