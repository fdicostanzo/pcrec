# AHEAD, critic round bool7c (r300)

## Findings

No wrong emitted answer, crash or machine assert was found. The findings are gaps in U7d's list, one size cost, and one general form.

### AHEAD-1 CONFIRMED (test coverage; severity: maintenance, could hide an answer bug; effort small; blast radius tests/bool_ops)
**"The emitted C against span_check's families" does not reach four emitter paths that `&` programs take.** span_row.md, U7d row, names those
families as the end-to-end population. Sampled: up to 10 programs from part 3 of each of the 11 families (stride 13), 82 programs, 79 compiled by the
open tree (R/AHEAD/fam.sh, o_fam.txt). Their stamps: `DFA_SCAN` 41 unanchored, 18 cover, 11 empty, 9 attempt; **0 rev-end, 0 landmark-walk**;
`COMPOUND` 79 none. In my own 56-program list q4 the same stamps are 12 rev-end, 5 landmark-walk, 1 compound.
- rev-end: `(?:[ab]+&~.*ab.*)$`, `(?:.*&~.*ab.*)$`; it needs an outer `$`/`\z`. Emitting span_check's WHOLE form `(?:P)\z` too should reach it.
- landmark-walk: `\w+@(?:\w+&~.*ar.*)`; it needs a class outside the prefix's alphabet. No family has one, by design of their letters.
- compound: `^c|(?:[ab]+&~.*ab.*)$`. Of 16 programs `^x|..&..` only this one splits (`COMPOUND "split"`), so a `split` family can pass without one.
- the size retries (AHEAD-3's witness): no family program is large.
span_check cannot see these either (table below). All four answer right today (PROBED-AND-HELD). Fault: missing from the design's U7d list. Proposed: U7d counts the
emitted stamps of its end-to-end run and fails on 0 for `rev-end`, `cover`, `landmark-walk`, `compound`, `ITER_RETRY "retry"` and a size drop.
It is a sample: a full-family stamp count would settle the zeros.

### AHEAD-2 CONFIRMED (doc/design; effort small; blast radius spec + tests)
**Removing row 14 makes these false or red, and the U7d row names none of them.**
- docs/spec/pattern_language.md (§7.13¶1): "in this build every pattern that uses one of its operators is refused", and :608, the `'&' is not built yet` row. The "Pages"
  paragraph gives pattern_language.md to U7e. The house rule (D80) wants the spec hunk in the change that alters behaviour, so in U7d.
- limits.md §3.3.3, §3.3.4a, §3.9, §8.4 ("an overflow falls back to the VM") are also given to U7e, but U7d makes them reachable and writes the messages.
- tests/bool_ops/span_check.c:259-260 compiles every program without the hook and demands ROW14. Run on the open tree: `span_check.open named` prints
  `FAIL: named: \d+&^\d$ on a12 1: 0:1,2:1,2;2,3;4,5 without the hook: compiled`. The machines' answers are still right; every family would go red.
  tests/bool_ops/CLAUDE.md names refusals.tsv's `14` lines and resolver_check.c for U7d, not this. S4951 (row 14 gone) loses its anchor too.

### AHEAD-3 CONFIRMED (size; pre-existing rule met by a new case; effort small; blast radius: `&` programs with a nullable left operand)
**A nullable left operand emits a mandatory find-all retry machine that can never report anything.** `ITER_RETRY` asks `pcrec_fact_reports_empty` (src/facts/facts.c:714;
src/gen/emit_iter.c), which reads the left operand alone. If one `&` filter rejects the empty text no empty match exists. Same language, two spellings:

| program | ITER_RETRY | emitted .c | object text |
|---|---|---|---|
| `.*&.*alpha.*&.*bravo.*&.*charlie.*&.*echo.*&~.*delta.*` | retry | 178,631 bytes | 49,493 |
| `.+&` the same filters | none | 135,347 bytes | 37,244 |

+32% source, +33% object. The machine is MANDATORY (5,520 more cells here), so the size ladder cannot drop it, and `.*&..` is the ordinary way to write a filter stack. The
design accepts left-operand facts for the first build, so this is a cost to record, not a wrong answer. Cheap fix: `reports_empty` alone may answer "no" when an `&` filter is not nullable
or an `&~` filter is; it need not touch `nullable`, whose single source the UTF-8 start gate relies on [F28].

### AHEAD-4 CONFIRMED (design/size; effort: none in U7c, a test choice in U7d)
**In UTF-8, ordinary stacks cross the state limit that their byte form is far from.** Build trace, `interned` states of the search machine:

| program | byte | utf8 |
|---|---|---|
| `.{8,20}&.*\d.*&.*[A-Z].*` | 525 | 8,909 |
| the same and `&.*[a-z].*` (design table: "builds") | 7,863 | refused, past 32,000 |
| `.*&` alpha, bravo, charlie, not delta, not echo | 6,571 | refused, past 32,000 |
| `.*&` error, timeout, not debug | 191 | 610 |

"Size and limits" shows one UTF-8 stack, at 2.3 times byte (448 against 192); the first line here is 17 times. D219 keeps the limits, so this argues for no other limit: it asks that U7d's limit tests hold a UTF-8 witness and that
the design's table say so. `[a-z0-9 ]*` in place of `.*` would avoid the multi-byte partial states and is advice a message could give (SUSPECTED, not measured in UTF-8).

### AHEAD-5 CONFIRMED (doc; low; effort small)
**One size text is missing from the ladder table's list of VM advice**: the `--warn-emit-bytes` warning, src/core/compile.c:4098. On `.{8,20}&.*\d.*&.*[A-Z].*&.*[a-z].*` it prints
`pcrec: warning: large artifact: 407130 bytes of emitted C source (16019 of code), over --warn-emit-bytes=250000. Unroll factor K=8 (default); prefilter language n/a (no VM prefilter)...`.
The unroll factor is a VM lever and cannot help an `&`. Older code: it says this for every DFA artifact. It is a warning, not a refusal, so U7d's `--unroll=1` plant would not see it.

### AHEAD-6 CONFIRMED (doc; nit; older code, U7b)
`--explain '&'` and `--explain '~'` answer `no construct matches '&' — it is either base syntax or not a construct pcrec knows`, with the package on, while `--list-syntax` has both rows. Every
bare-character row behaves so (`.` and `?` too). Belongs to U7e.

### AHEAD-7 (design; standing questions)
**Siblings.** Three new things, all in existing families. (1) `chk_resolve`'s span line is a third key on the one resolution table: right place. (2) `Prod.spans` and `pay_spans` (dfa.c) are siblings of
`Prod.upcoming` and `pay_pending`. (3) `CHK_SPAN` is a third checker side, and what a side means is spelled at each reader: 9 side tests outside `clo_walk`'s switch in dfa.c (1515, 1629, 1781, 1782, 1783, 1933, 1941, 2144, 3973), 2 in dfamemo.c (335, 357).
The design's "which code asks the wrong question" table exists because two of these were two-way tests. Only the switch is found by the compiler when a side is added.
**General form.** One row per side: {has a `gchk` slot, asks for the end view, resolves at an accept, wrapped as a suffix, admitted by a lookaround row}, read by those 11 sites.
**Unlocks and triggers.** The partial-anchor unit (a `^` member read without being discharged), checkers.md §7.5's PEEK, and `h: S` with START and TEST at a label each become a row instead of a grep. Trigger: the FIRST
of these three to be built. Not now: with three sides the sites are right, and no user gains today. Severity maintenance, effort small, blast radius two files, answer-identical.

### What the driver does that span_check does not
Read from span_check.c `lowered`/`build_all` against compile.c. "Listed" = in span_row.md's U7d row or its ladder table.

| path | span_check | in the driver | run here | listed |
|---|---|---|---|---|
| callout sites, engine selection | skipped | run, before the call graph's readers | yes | refusals, yes |
| E2/E3 fact seals: required byte/run, first set, end window, start anchor | skipped | feed prefilters and pre-checks | yes | no |
| retry and match-here builds | always, match-here first | retry only if `reports_empty`, and first | yes | no |
| scan-edge pass | "state not written" always | asks `pcrec_dfa_scan_state_written` | yes | no |
| end-marked, landmark builds | none | built or declined through `erased` | yes | mechanism only |
| rev-end, cover, start recovery (width, landing, pinned, reverse) | none | chosen per artifact | all but `landing` | no |
| compound split, `--part-layout` | derives by hook only | each part its own compile | yes | no |
| retry ladder, memo bypass | none | up to 4 attempts seen | yes | yes |
| `-i`, `--ucp`, `--tune`, denies, levers | defaults | read at each decision | yes | no |
| `A_LOOK`-only reads of an owner (`owner->u.look`) | - | none left in src: the only owner reads are `reg_at` and `u.span->n` | by grep | - |

## PROBED-AND-HELD

Oracle: R/AHEAD/orc.py, a PCRE-order enumeration written for this lens, sharing nothing with pcrec, the model or span_answers.py; an early version cached by a reused
object id and gave 39 false differences in set `r`, all on program 104; the hand check (its filters `c.*` and `a.*` cannot both hold) sided with pcrec, the cache was fixed, and a new
119-program set gave 0. Each cell is search from 0, find-all, anchored match and search from EVERY start.

| set | programs | options | cells | wrong |
|---|---|---|---|---|
| directed (rev-end, cover, landmark, compound, edges, lookarounds, empties) | 64 | default; `--tune=2 --engine=dfa`; `--tune=-2`; `--tune=-1 -fno-req-run -fno-landmark-walk`; `-i` | 8,320 each | 0 |
| same | 64 | `-e utf8` (1 refused, states) | 8,190 | 0 |
| same | 64 | scan-edge, altcls, start-set, offset-skip, startpos-guard denied | 8,320 | 0 |
| same | 64 | rev-end, landmark, req, run-prefilter, long-lookaround denied (3 refused, row 10) | 7,930 | 0 |
| same, `pcrec-harness` | 64 | three lever sets: no anchored DFA/compound/premul/end-window; kit-proof and no start recovery, one-walk, view edge; mfind, run-choice, run-tie-left, no min-width, atomic discharge, ctx-node | 8,320 each | 0 |
| non-ASCII | 20 | utf8; `-futf-check -fstartpos-guard=align --ucp` | 2,040 each | 0 |
| random | 119 | default; `--tune=-2 -fno-req-byte` | 15,470 each | 0 |
| second directed list | 56 | byte; utf8 `--tune=-1` | 8,792 each | 0 |
| `^x\|..&..` | 16 | default; shared parts `--tune=2` (1 refused, row 10) | 2,355 each | 0 |
| large stacks, up to 6 filters, 844,808 bytes | 37 in 5 lists | default, some `-e utf8`, `--engine=dfa`, `--tune=-2` | 693 or fewer each | 0 |

- **Size retry**: `@(?:[a-z0-9 ]*&` alpha .. hotel, 7 filters `)`: attempt 0 over the source limit, attempt 1 drops match-here and compiles (815,206 bytes, `DFA_MATCH "search-filter"`), 0 wrong; no `memo=hit` in any trace. `[a-zA-Z0-9]{8,30}&..` walks three size attempts, each a full rebuild (the memo is bypassed), then the known VM fallthrough.
- **Limits, accepted interim**: every overflow under auto ends in `internal error: no engine can compile this pattern (pattern offset 0)`, and `--engine=dfa` says `try --engine=vm`. A lookbehind beside a large `&` ends in row 10's words; with `--max-lookaround-dfa-cells` raised it compiles and answers right. All in the design's ladder table.
- `--emit-facts` on 203 programs: no error. `--count-groups`, `--emit-ir` (row 12), `--trace`, `--emit-main`, `-fprefilter-collapse`, five `--part-layout` values: clean.
- `.rxt` definitions called BESIDE an `&` (3 callers, one with an operand's `^`): right. Calls to groups beside it, `{0}`, `??`, `(?!)`, never-classes, `\p{..}`: compile, no gcc warning; answers not compared.
- Longest program 89 characters, longest subject 102 bytes. About 1,520 compiles through emitrun (set `r` ran twice by mistake, so slightly over the 1,500 budget) and about 110 direct pcrec calls; span_check used for one `named` run only.
- NOT run: the SIMD layer (off by default), `landing` recovery (never chosen), alloc failure injection, arm64.

## End

CRITIC COMPLETE
