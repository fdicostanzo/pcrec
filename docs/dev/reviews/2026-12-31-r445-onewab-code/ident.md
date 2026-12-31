# Findings of the critic ident, round onewab-code

## Findings

### IDENT-1 CONFIRMED, speed (compile time only; no byte moves), effort XS, blast radius: state_code.c only
A line of steps entered at many places costs up to 4.5 times BASE's instructions for the WHOLE compile.
- Where: src/gen/state_code.c:567 `t = ask(w, last.to, &w->next);` in `write_run` (558), with `ask` (150). Every step of every run clears two arrays of ncls + 1 ways and builds the whole record (the ways, the byte sets, the ends).
- Bound: E entries into a line of L steps ask E*L records (up to n*n/2), each O(ncls * (ways + 32) + ncls * sizeof(CodeWay)). BASE's `one_way` walked the same E*L steps, each O(ncls) reads with no clearing and no set. So BASE was already quadratic; the factor on it is this change's.
- Input: `^(?:(a{N})|[^\n]{N})(b*)ALTS-`, ALTS = `(?:\x80\x81|\x81\x88|..)?` with k two-byte ways (`X[i] X[(7i+1)%k]`). Each `a{i}` state jumps into the middle of the `[^\n]` line. Command: `python3 R/ident/c3.py` (perf stat -e instructions:u, whole compile, `--features all --engine=dfa`, default limits). Both trees give the same stdout artifact and the same exit code.

| k | N | exit | BASE Minstr | SUBJECT Minstr | ratio | user s |
|---|---|---|---|---|---|---|
| 0 | 120 | 0 | 30 | 39 | 1.29 | 0.00 -> 0.00 |
| 0 | 480 | 0 | 132 | 257 | 1.95 | 0.00 -> 0.01 |
| 0 | 960 | 0 | 325 | 813 | 2.50 | 0.01 -> 0.04 |
| 30 | 960 | 0 | 1193 | 4272 | 3.58 | 0.06 -> 0.19 |
| 120 | 240 | 0 | 492 | 1193 | 2.43 | 0.02 -> 0.05 |
| 120 | 960 | 1, size limit | 18550 | 72926 | 3.93 | 0.98 -> 3.24 |
| 120 | 1920 | 1, size limit | 12218 | 55484 | 4.54 | 0.64 -> 2.43 |

  The worst wall cost is a pattern that is refused in the end. The largest ACCEPTED one under default limits measured here gains 0.13 s, small beside gcc on its 860 KB artifact.
- Profile (k=30, N=800, instructions): SUBJECT pcrec_code_add 48%, state_record 17%, step_go 16%, memset 6%; BASE pcrec_emit_finish 41%, writes 24%.
- Peak RSS: equal within 0.3 MB in every row.
- Fix: keep `plain`'s answer by state in the writer (known, plain, end, go), so a record is asked at most twice a state. TRIED, plant `ident-memo` (edits R/ident/memo.json): 0 movers against BASE on 12,000 patterns (5,210 with a group step), and cheaper than BASE: k=30 N=960 440 Minstr (BASE 1193), k=120 N=960 5126 (BASE 18550). The runs themselves are still walked E*L times, at a few instructions a step.

### IDENT-2 CONFIRMED by reading, not reachable in any probe; maintenance, one line, effort XS
The start's ways are the ONE decision whose logic changed. BASE emit_finish.c:445 `add_move(w, m, &n, start[k], op[k], c)` merged starts, and compared the "at 0" case, by the RAW list. SUBJECT emit_finish.c:151,158 use `list_of(w, op[..])`, the list without registers nobody reads. Two starts to one state by different lists that write only unread registers would be a test in BASE and one jump in SUBJECT (same answer, fewer bytes). Section PROBED says why no pattern is known to get there. No code change asked; the "moves no byte" claim rests on that invariant and nothing states or checks it.

## PROBED-AND-HELD

**No emitted byte, answer or refusal moved in any probe.** Most sweeps ran BASE against plant `ident-probe` = SUBJECT plus a stderr line whenever `list_of` meets a list that lost ANY write, or a byte class is empty; so one sweep shows a moved byte, a moved diagnostic and a dropped write. Positive control `ident-probectl` (even registers marked unread): 355 of 531 artifacts with a group step move.
- SUBJECT against the probe: corpus byte 420 artifacts with a group step, corpus utf8 427, gen.jsonl 2,168: 0 movers.
- BASE against the probe: 12,000 patterns of my generator (nullable loops with groups, `(?|`, `(?m:^)`, `\b`, lookbehinds, last newline; 5,210 with a step), and 3,000 of them each under `--emit-main`, `--tune=2`, `--tune=-2`, `-i`, `-e utf8 -futf-check`, `--harness=finish-listing`; the corpus under `--emit-main`; 3,000 of gen2 each under `-fno-cls-kit`, `--harness=no-cls-fold`, `--harness=finish-listing`, `-fno-start-set -fno-scan-edge`: 0 movers, stderr and exit code included.
- The text limits: 57 patterns of IDENT-1's family over N = 100..1900 and k = 0, 30, 120 (R/ident/edge.jsonl), 26 accepted and 31 refused at the default limits: 0 movers, the refusal's text included.
- VOID, not evidence: my sweeps with a lowered `--max-emit-code-bytes`; the option is raise-only and both trees refuse it.
- Shape census (R/ident/shapes.py, byte, utf8, --emit-main): 10,272 artifacts with a step, of them retry family 6,720, `at == 0` case 9,255, start by the byte before 5,904, start by `switch` 2,508, last newline 1,491, loop with writes 2,031, a run 238: 0 movers. A second count over every third pattern (byte only) found 121 real compounds (`.scan = "compound"`) among 1,141 steps, 0 movers.
- `.rxt` sources: 289 files with `--engine=dfa` and again with the default engine (163 with a step, all under dfa): 0 artifact movers; the one listed difference is a refusal (exit 1 on both) that asks for a directory. That file into a directory, and a three-target source of mine with a step in each target: same.
- NOT covered: `-O` is no option of this compiler (refused by both); `-fno-findall` neither. `&` programs never get a group step (mark_finish.c pattern_declines[], "a program with '&'").

**By reading, decision by decision (same unless said):**
- Ways of a state: both use the normalized list, walk classes in order, first of the largest wins ties, the newline falls to the last newline's cell where it has no step.
- `own` (last newline): raw lists compared in both, then written without unread registers in both.
- `one_way` -> `plain`: settled states have no way, so no run; a loop is a non-empty `stay`; `!nend_way && !has_end_nl` is exactly BASE's "all ends read alike", because `end_record` always adds a way otherwise; the last newline is compared by normalized list in both. The run's end, bound and stop conditions agree.
- `end_is_the_way` cannot fire for this customer (a way always goes to a state); `after-writes` prints BASE's three lines; `writes` is always 0.
- BASE's cell loop also covered an island's cells; a finish never has an island (`pd_island`).
- `case` lists: BASE tested the first byte of a class, SUBJECT any byte. They differ only for an empty class: 0 seen.
- STAYS -> stays_by: same terms. scanedge.c: p and s are unchanged between the old load and the new test, and `t < 0` cannot equal a state's number; the chain test `t == s` (from `cur`) was rightly left alone.
- IDENT-2's invariant: a register is made only for a LIVE slot (find_live, from the readings back), and a separate tied set is fed by one set of the state before (`account`, `canon`), so what a start writes is read or copied until a reading. The one hole is mark_regs.c:630, which blanks a group's register when its other mark is statically unset. That needs a path to the accept through one parenthesis of a group and not the other; `(*ACCEPT)` would be one and is refused (module 'verbs'). This is an argument plus 0 hits, not a proof.

**Cost elsewhere:** one state with k ways, k = 30, 60, 120, 220 (`(b*)(?:..)*-`): instructions x1.01 to x1.02, RSS within 0.2 MB. The class table loop is ncls * 256 once a machine; `case` lists are ways * ncls * 32 a state.

## End
CRITIC COMPLETE
