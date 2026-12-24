# Lane stampabi: three small faults in emitted text, one abi event (K36, K209, K233)

## Summary

K36, K209 and K233 are fixed as classes, in one abi event, 117 -> 118 (the number is yours to assign).
No answer moves. The only program text that moves is K36's test, on call-bearing VM artifacts.

- **K36.** A region exit tests `run->call_top` once, ahead of the restores that read through it. The
  return block's copy is gone.
- **K209.** A floor of 1. `subject_ceiling` 0 now means "no ceiling" and nothing else.
- **K233.** The table stamp folds over the machines whose tables the scan reads, and every compile compares
  the stamped value with the tables the writers recorded.

Four faults of the same classes were found and fixed on the way:

- A fixed need over the capacity also stamped 0: `--backtrack-frames=2` with `(a|ab)(c|cd)(e|ef)(g|gh)x`
  gives up on `acegx` and said "no ceiling".
- When one array held less than a byte's worth, its limit was dropped and the other array's figure was stamped, too
  high: `(?:(?:(((((((((a)))))))))|(b)){1,300}){1,20}c` stamped 3, and now stamps 1.
- `_DFA_UNIFORM_FOLDS` counted folds on a character walk, whose tables are always written in full:
  `(*UCP)(?:x\B)?` at `-e utf8` said 1.
- A compound's part was stamped for an anchored machine it does not hold. `^x|a$(?=\n)`: part `RX__Q` said "mixed",
  1 fold, over one indexed table. Two corpus patterns had a wrong part `_DFA_SCAN_EDGE` the same way.

## What was built

**Why a floor of 1 and not a separate value.** Every reader takes 0 (or less) as "no limit" and a positive value as
bytes: the size term's `cap_or_inf`, the listing, the spec row. A value such as -1 would be read as infinity by the
size term and would break a caller that tests `> 0`. The cost of the floor: 1 is also what an artifact stamps that
may run out inside its first byte. match_api.md section 6 field 11 says so.

**K36's class count.** Grep of every emitted `trail[` and `resume_stack[` read: the region exit was the only one tested
after the read. The four macros, the fail label, the rewind and the compaction test or loop on their own depth.

**K233's guard.** The two table writers record the encoding on the Job; `dfa_table_stamp_check` compares it with the
stamped string at the artifact's end and refuses the compile on a difference. It found the compound-part fault
by itself on its first corpus sweep.

**Checks.** `tests/codegen/table_stamp_check.py`, run by run_dfa_stamps.sh: six witnesses (two at `-e utf8`, two compound
parts) and the 113 `(*UCP)` corpus patterns at `-e utf8`. It derives the value from the declarations alone. On the
unfixed compiler it reports 32 disagreements. `[K36]` in run_codegen_tests.sh, three `[K209]` cells in run_vm_tests.sh.

**Rows.** S5256 (K36), S5257 and S5258 (K209), S5259 and S5260 (K233). S146, S168 and S693 re-aimed.

**Pins.** The recursion file pin is a self-pin (re-pin at the merge; the call-free pin is untouched). Twelve
size rows of m5_stage1_stamps.tsv: -10 bytes each for the shorter `rx_info` comment, -14 on `(a(?1)?b)`. Four twin
hashes in run_core_tests.sh: that comment is the one line that moved.

**Left, not built.**

- The find-all retry machine can be indexed while the stamp says "premultiplied". The contract does not compose it;
  match_api.md section 6.3.4p8 now says so.
- An internal error raised inside a compound part is not loud: the pattern loses its compound form and compiles as the
  plain one (src/core/compound.c). So on a part the new guard shows as a lost compound, not as a refusal. It is the
  mechanism K228 describes for "out of memory", reached by a second kind of failure.
- Other fields read for a doubled 0 or -1 (frame_capacity, the budgets, resume_frames, the counts): each has one
  meaning by the spec text. That survey was a reading of match_api.md, not a run.

## Checks run

All at the final compiler (src of 2ba894806) unless said.

| check | result |
|---|---|
| Sweep: 6,434 corpus patterns, byte and utf8, default and `--engine=vm`, against 8ff9a5217, abi digits and the `rx_info` comment normalised | no exit code moved; the movers are below |
| Oracle: libpcre2 on every pattern whose code moved (120 patterns x 4 cells = 480; 456 accepted by libpcre2, 187 subjects each, 85,272 answers) at c339d319a, whose emitted text is the same | 453 cells agree; 3 differ, all `(?:b(?R)a\|a+)`, which is upstream issue U18 (libpcre2's possessification); the unmodified build answers as this one does. libpcre2 gave up on 12,492 of the answers, not compared |
| Stamp against the text over the whole corpus, 3 cells (default, `-e utf8`, `--no-captures`) | 15,039 scans, 0 disagree |
| `make strict` | clean |
| test-codegen, run_vm_tests.sh | green (62 VM checks) |
| test-registry, test-core, test-resource, test-cpset-structure | green (each was red once: see below) |
| test-compound, test-partlayout, test-startset, test-rxtsource, test-doc-lint, test-plan-lint, test-spec-history, test-claudemd-size, test-cloud-population, test-premul-table, test-recursion | green, at a compiler that differs from the final one only in where the guard reads the stamp |

Sweep movers, per cell: 120 call-bearing patterns (the K36 test, 49 of them with a ceiling 0 -> 1 or higher), 1 ceiling alone, 25 character walks
at utf8 (table), 4 compounds' part stamps, and byte figures inside `_VM_PROGRAM_BYTES`, one `_ENGINE_WHY` / size stamp and
stderr size warnings, which follow the shorter comment. The 24 cells libpcre2 refuses are lookbehinds it does not accept.

Reds met and fixed: the flag bits had to be written as shifts (registry); the new check needed a time bound (codegen);
the size and twin pins (above); and test-resource's allocation pin W6, because the guard first derived the stamp a second
time (32 more allocations per compound part). It now compares the stamped string and the pin holds unchanged.

Each of the five new rows was applied to a scratch copy and its witness moved. That was the plant and the check's
own command, not the matrix: the matrix verdicts are the cloud `mechrows` run's.

## STATE AT HANDOFF

- Branch lane/stampabi, off main 8ff9a5217. Rulings file: empty, none applied.
- For the landing: assign the abi number (118 here); re-pin FILEPIN in run_recursion_identity.sh to the merge.
- Pending, not read by this lane: cloud `test`, `recidentity`, `asan`, `ubsan`, and `mechrows` on S5256 to S5260, S145, S146, S168, S693.
- lane/armbase carries its own stamp check: when both land, table_stamp_check.py and that one overlap on `_DFA_TABLE`.
