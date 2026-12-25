# jumptab: a small DFA as code jumps against tables: the timing is prepared and queued

Study, 2026-12-24, lane jumptab. No compiler code changed. Results: OWED (State at handoff).

## Summary

The question: for which small DFAs is a branch per state faster than today's table step, in time, and which fact known at compile time says so?
Everything needed is built, checked and queued for tonight. No answer yet.

- **34 ordinary patterns**, from the test corpus and the bench's lists, 2 to 65 forward states (`jumptab_evidence/pats.py`), five of them keyword lists.
- **Every form is today's own C with only its loops replaced**, so the first search, the length and needed-byte checks and the way the start is found are the same text.
  Replaced: the forward walk, the backward walk, and the match-here entry's walk.

| form | what it is |
|---|---|
| `today`, `again`, `today2` | today's C; the same function twice; the same C under another name (the two null pairs) |
| `code` | a label per state, its own loop, then a `switch` on the byte class |
| `rows` | the same steps with the state as a table row: against `code`, ONE thing changes |
| `flat`, `codenj` | rows without the inner loop; code without gcc's jump tables (reported, never chosen) |
| `vm` | `--engine=vm`, which by itself also takes the DFA filter away |

- **Texts**: prose, a log and C source (128 KB each); per pattern a predictable, a scrambled and a rarely matching text (128 KB), and the growth text (8, 16, 32 KB).
- **The VM keeps no resume stack on 20 of the 34** (`vm.tsv`), so there it is already straight code.
- RESULTS: OWED.

What is known without timing (`size.tsv`; whole object, search and match-here):

| form | bytes against today, median (range) | gcc seconds against today, median (worst) |
|---|---|---|
| `code` | 0.98 (0.57 to 1.83, `dot864`) | 1.16 (3.15, `sleep`) |
| `codenj` | 0.91 (0.58 to 1.83) | 1.18 (3.53) |
| `rows` | 1.00 (0.64 to 1.43) | 0.96 (1.17) |
| `flat` | 0.82 (0.54 to 1.01) | 0.86 (1.05) |
| `vm` | 1.00 (0.46 to 2.25, `ipv6`) | 1.66 (3.08, `ipv6`) |

## Decisions

1. The rule is `jumptab_evidence/VERDICT_RULE.md`, committed at d2a7a4203 before the run; `ana.py` carries it out.
   DISCLOSED: before it was written I had read a smoke run of four patterns (`lower`, `mail`, `kw5`, `quad`) taken at load 5. They are in the half used to choose, not the half that judges.
   A later one-round dry run was read only for its flags, exit codes and length.
2. Today's scan edge jumps over states by counting a run, so the tables of 14 patterns do not hold the whole machine. The generated forms start from `-fno-scan-edge`;
   the generator stops if that flag moves any stamp of the search, the needed bytes or the start. `today` keeps its edge.
3. A search cell counts only where the machine takes 0.05 steps a byte or more (169 do); elsewhere the first search does all the work and every form is equal.
4. **Growth texts are weak for some patterns.** `eqword`, `eqline` and `hex0x` have none: their needed byte is itself enough for a match. For `lower`, `nondig`, `dig8`
   the text never starts a match. For `wdig`, `abcd`, `mail5`, `quad3` and `isots` the needed run IS a match, so it is there only reversed and the needed-run check may end the search at once.
   The rule's "safe" therefore says little for these eleven; read the VM's growth on the others.
5. On `mail` and `abatc` at 32 KB the VM gives up at its own work limit. The rule counts that as a loss for the VM.

## Checks run

| check | result |
|---|---|
| 34 patterns, 400 short subjects each, every start, 8 forms, search and match-here, against today and libpcre2 | 4,272,440 calls, 0 differ |
| whole texts, all matches, every form against libpcre2 | 0 differ; the VM gives up on 2 (above) |
| planted fault (one live step cut) in the forward walk, the backward walk, match-here | red on 34 of 34, 28 of 28, 34 of 34 |
| the analysis on made-up data with a known answer (a line, always, none, slow on one natural text, noise, a wrong answer) | 6 of 6 as expected |
| one-round dry run of the timing script | 68 of 68 programs, no flag, under 2 minutes |

## State at handoff

- OWED: queue job `295-jumptab-time`, not before 01:03 on 2026-12-25, held while load is 3 or more; est 8 minutes, cap 35. Output `/var/tmp/pcrec-pcrec/scratch/jumptab/time.tsv`;
  done when the job log says `time.py COMPLETE cells 204`. Then `python3 -B docs/dev/lanes/jumptab_evidence/ana.py` prints every table and verdict.
- It runs programs in that scratch directory: keep it, and leave this worktree as it is, until the job has ended.
- To rebuild from nothing: `build.py texts prog answers plant` (about 3 minutes, one process).
- Rulings applied: R-1, R-2, R-3 and the box crash rule.
- Limits: one box (Zen 4), gcc 15.2 at -O2; byte mode; no pattern with an assertion or a capture; `today` against `code` also carries the generator's own differences, which `rows` against `today` shows.
