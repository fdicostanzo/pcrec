# Lane looklocdes: the [LOOK-LOCATE] + [UTF8-RATE] design

## Summary

`docs/design/memfn/look_locate.md` rev 1 (PROPOSED) designs three units inside the accepted architecture note.

- **RM**, the remodel: the run is chosen in the facts layer from two whole candidates, by a declared table. A prototype
  compiles 7,396 patterns to the same C and the same facts under ten settings.
- **TABLE**: a generated `freq` block for `-e utf8` in `src/findings/default.rxt`, with the public switch
  `-fno-default-rate`. 936 corpus patterns move. No answer differs on the 928 that could be compared with libpcre2.
- **SPAN**: rows inserted into RM's table, with the public switch `-fno-lookbehind-scan`. 55 patterns move in byte mode,
  53 under utf8 with the table, 0 without a table and 0 with the switch. No answer differs, no re-entry is lost, no
  search turns quadratic.

The premise test holds. One owner question, `dense-in-new-byte`. Nothing in `src`, `cli`, `lib`, `memfn` or `tests` was
changed; prototypes are diffs in `docs/dev/lanes/looklocdes_evidence/`.

## Decisions by item

The note's twelve items are answered by number in the design, section "The note's twelve items". In short:

1. Eleven rows, first match; "machine built" means the forward machine has states; an earlier ask is an internal error.
2. The derived facts keep asking `req_whole_run`, so they follow.
3. Refined census: the first searched byte changes on 30 patterns (byte) and 27 (utf8 with the table).
4. Cost row `landmark-out` keeps today's run; no rate comparison there.
5. Class-led lookbehinds under utf8: argued, and checked on 156 patterns against libpcre2.
6. Nothing lost against unit 4's filter: argued from the code, not counted.
7. The table is generated from the UCD by one constant share, so its numbers can be swapped later. Two never-used bits.
8. Tests reach no-rate through the table's switch. The list is partial (Open points).
9. Regimes and a verdict table drilled on 11 constructed outcomes.
10. Growth at n, 2n, 4n: no moved pattern turns quadratic; the instrument is shown able to fail.
11. Spec hunks per unit.
12. The pre-scan's guard is never reached by a wide run on a hybrid.

**Corrections to the accepted note, for the manager to record there:**
- "The format needs no code" is wrong: the schema allows one `freq` per bundle. One word changes.
- SPAN keeps the option prediction and the carried judgement, which the note lists as deleted.

**Rulings.** R-1 was withdrawn by R-4 before any edit, so the note is untouched. R-2 is met by the row `no-rate`; the
routes that reach it are listed there, and the x71 and x11 patterns are its tests. R-4's evidence for the row
`nothing-rarer` is in SPAN's section; it has no margin and none was measured.

## Checks run

On M = main d90a67e4c + lane/k192fix f76ec83b9 (which contains lane/u4merge bdb3c77eb), 2026-12-21:

| check | result |
|---|---|
| RM identity, ten settings (`ident.py`) | 0 differences |
| SPAN with its switch; without rates; forced VM; `-fno-req-handoff` (`cen.py`) | 0 movers each |
| SPAN answers and growth: byte 55, utf8 with the table 53, hybrids 6, plus 156 chosen patterns (`ans.py`) | 0 differences, 0 growing |
| TABLE answers and growth, 936 movers (`ans.py`) | 0 differences; 1 reading above the bar, linear when re-read at 8 to 32 KiB |
| TABLE with its switch against M, utf8 (`ident.py`) | 0 differences |
| suites on a stand-in build with the table | test-findings and test-prechecks red as listed; test-registry green |
| the same two suites on M | green |
| `verdict_drill.py` | 11 outcomes, 0 wrong |

`make -s test-plan-lint`, `test-doc-lint`, `test-spec-history`, `test-claudemd-size` in the worktree: all four pass.

## Open points

- **The list of checks that lose their no-rate case is partial.** The stand-in run hit its time limit inside test-codegen.
  Not reached: the rest of it, test-rxtsource, test-encseam, test-lookaround, test-startset, all sabotage rows. The
  design gives the command.
- **Two SPAN cells may fail the 5% bar on common text:** `(?<=ab)c` and six like it read +6 to 8% in instructions on
  English-like text, and `(?<=ab)(?i:cdef)` x3.8 on a sentence that has a `b` and no `f`.
- **Row `nothing-rarer` gives up a real gain** on two run-pinned shapes (x0.27 and x0.35 on near-miss text).
- pcrec's pick and the kit's pick can differ; the row reads pcrec's. How often they differ was not counted.
- The table's numbers wait on the bench's six-table run; its outbox holds no result.
- Not checked: the harness's restored walk arms against RM; artifact sizes; anything timed by clock.

## STATE AT HANDOFF

STATE: done. Design PROPOSED rev 1, unreviewed, no build go. Last ruling applied: R-4. Nothing is running. Scratch is
`/var/tmp/pcrec-pcrec/scratch/looklocdes/` (four trees; can be removed once the evidence directory is accepted).

OWED: none
