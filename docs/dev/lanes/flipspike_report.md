# flipspike report: [FLIP-LOSSES] pre-check spike of the four fix ideas

Lane flipspike (opus), 2026-12-15. Spike only: no `src/`, `cli/`, `lib/` or `memfn/src` edits. All four ideas
(plus one found on the way, E) were simulated by mechanical text edits of the EMITTED C of the census's own
artifacts (`$PCREC_TMPDIR/scratch/fliploss1/m_all/`, pcrec at d912cdd98, abi 116). Evidence (scripts and
result tables): `docs/dev/lanes/flipspike_evidence/` (the scripts carry absolute scratch paths; they are a
record, not a tool).

## Summary

- **(b) pre-verify: VALIDATED, with one soundness condition.** The general form is a table derived from the
  emitted seed tables, not a lookaround special case. It recovers about half of the K3 dense loss in cycles and
  two thirds in instructions. Over 111 patterns it gives the same answers. No default win flips. The
  condition: the one-byte rule is WRONG when the handoff seeds k > 0 bytes before the landmark. It gave a
  wrong answer on `(?<=ab)c?d`. The design must cover the whole k+1-byte window.
- **(a) one entry per run of candidates: REFUTED as tried.** Walking short gaps instead of re-priming was
  slower on every cell. Only its "peek" half (test the byte at the scan position before calling memchr) earns
  anything, as part of E.
- **(c) memchr2/3: WEAK.** It applies to only 3 of the 25 K1 patterns. On the rare subject it recovers 45-61%
  of the loss in cycles. Scalar SWAR cannot reach the deny, which uses glibc memchr on its required byte.
- **(d) resumable byte search: REFUTED in scalar form (D210).** It recovers 15-20% on dense subjects and costs
  x1.14-x1.5 on rare ones, the controls included. On the four jitloss S-dfa cells it is slower everywhere
  (x1.04-x1.60). This is the 8-byte SWAR mask-kept-between-calls shape the closed walk-vs-V1 record already
  refuted.
- **NEW, E: skip from every seed state, not only state 0.** The biggest K1 movers (x10-x25) are not a
  per-candidate cost. The walk never returns to state 0, so it table-walks the whole subject. E recovers
  100% of that loss (rare x9.7-x14.4 becomes x0.8-x0.9 of the deny) with the same answers. On dense subjects
  it costs 3-8 default wins (all still faster than the deny).

## Prior attempts

Searched: plan.md and plan_completed.md rows (by `scripts/entry`), decisions.md, known_issues.md, the
docs/dev/lanes reports, memfn/docs/ideas.md, the walk-vs-V1 record and the [OPT-3] measurement. Plan rows
are cited by tag.

| prior | what was tried, outcome | why closed / failed | resembles | does the reason apply here? |
|---|---|---|---|---|
| walk vs V1 / M64 / flatten / adaptive (CLOSED, Frank 2026-10-21) — docs/design/memfn/walk_vs_v1_record.md:75-81 | V1 = an 8-byte SWAR set search with the mask kept between calls, `ctz` per stop. On real text (E8) it won 46 cells and lost 35 (+2..+41%). M64 came out -7.1% overall. The adaptive twin (adatwin) came out -2.2%, and +13.5% with the mode carried across calls (docs/dev/lanes/adatwin_report.md:20) | the losses are dense, predictable stops, where per-stop bookkeeping costs more than the skip saves; the record says "V1 (or any 8-byte SWAR) as the default for unknown subjects: refuted on real text" (:77) and "An adaptive switch INSIDE the kit's candidate producer: its walk mode is not the walk" (:79) | (d) directly; (a)'s switching form | YES for (d): today's measurement repeats it against glibc memchr (rare cells lose x1.14-x1.5, controls too). For (a): the switching form is BOONIES ([MEMFN-SKIPSWITCH], "adaptive methods haven't proved their worth") |
| [OPT-3-RUNEND] (a), a run-end skip generalised from state 0 to every self-looping state | priced at ~4 c/B, minus one data-dependent exit branch per run (every 2-6 bytes, ~19 c per mispredict) = a net LOSS on non-periodic text (docs/dev/opt3_dfa_scan_measurement.md §7, :306) | short runs make the exit branch dominate | E (skipping from states other than 0) | PARTLY: E's gain is on long runs (the K1 rare subject, gaps of ~256) and its cost shows on dense subjects, the same tension. E differs in mechanism: it re-primes at the next landmark, it does not scan a stay-set |
| u3slow class A/B (docs/dev/lanes/u3slow_report.md:11, :64-67, :107-121) | SYNC-PRIME (start the prime at the last synchronizing byte) and the primed re-seed at a landmark ("handoff-reentry with a primed reseed") | not closed: both shapes are in today's emitted code (the `rx_prime_fwd_sync` walk and the `landmark_position` re-entry) | the baseline (a) and (b) start from | the per-candidate cost measured today is what is left AFTER those landed |
| K88 / START-DENSE first-position peel (docs/dev/known_issues.md:788, :790; [K88-HANDOFF-DENSE], [START-DENSE]) | a seek whose expected skip is ~0 still pays its call (+14..+17 ns/call VM hat, +0.4..+3.9 DFA hat); candidate fix "a first-position check before the first seek", NOT designed | filed, D77 (no measured trigger) | (a)'s peek half (variant P) | the shape is the same. P measured here: alone it adds little; inside E it halves E's dense cost |
| [OPT-HYB-RESEED-FORM] A2 (docs/dev/plan_completed.md:5074) | a call-free re-seed step loop, forms picked by an x86 bake-off | DROPPED: no form cleared both compilers | (a)'s re-entry cost | no: a different site (the VM hybrid's retry), and a compiler-form question |
| [OPT-A] memchr2/3, rare-byte pick (plan row; docs/dev/lanes/jitloss_report.md:63) | never built; evidence only | not scheduled (owner: stay on plan) | (c); and the byte-PICK movers found below | open: (c) is measured here for the first time |
| [ADAPTIVE-ARM] T2 (plan row, selflip 2026-10-26) | run the attempt, fall back to the req-byte memchr after ~n/53 | filed, not built (Frank 2026-10-21 adaptive-methods caveat) | none of the four directly | — |
| memfn/docs/ideas.md:919 (Frank 2026-12-15) | the resumable memchr idea itself; no measurement | new | (d) | measured here: scalar form refuted |
| pre-verify of lookbehind bytes | NO prior attempt found. The census's own early-reject class (fliploss1_report.md "CLASS 2") is a different shape (O(1) reject below position W) and was STOP | — | (b) | — |

## Ideas tested

The edits apply to the emitted DFA-hosted handoff loop: memchr the landmark byte, prime the W bytes before
it, seed, step, and at state 0 memchr again. 118 of the 555 census patterns have that exact shape; the
scripts parse their tables.

- **A — (a) one entry per run:** before the in-loop memchr, test `subject[scan] == landmark` ("peek", P). When
  the next landmark is at most W bytes ahead, walk the gap from the real state instead of re-priming. **G:**
  the same walk with a 16-byte gap and no peek.
- **B — (b) pre-verify:** a table `pv[256]`, computed from the emitted prime/seed/next tables. pv[b] is set
  when the landmark step leaves {0, dead} from SOME prime row consistent with b as the last byte. It is
  checked on `subject[p-1]` before priming at a landmark p (and at the entry handoff). A rejected p means
  memchr from p+1. It is general: a seed fact read off the tables, with nothing lookaround-specific.
- **C — (c) memchr2/3:** the state-0 `rx_can_begin_match` table loop becomes a scalar SWAR search for its 2-3
  member bytes.
- **D — (d) resumable byte search, inside the handoff:** a scalar SWAR search for the landmark byte. It keeps
  its 8-byte block's exact match mask across candidates within one search call.
- **R — (d) generic:** every emitted `memchr(` becomes the same resumable SWAR search, pointer-keyed. Used
  for the jitloss cells, whose searches are not the handoff shape.
- **E — new:** the skip fires in every SEED-IMAGE state (a value of `rx_forward_primed_seed_state`,
  non-accepting) instead of only state 0. A seed state holds only look-behind context, no partial match. So
  jumping to the next landmark and re-priming there is exact by the same argument that makes the state-0
  jump exact. Combinations: BD, BE, EP, EG, BEP, BDEP.

Measurement: `perf stat -r 5 -e instructions:u,cycles:u`, `taskset -c 7`, the census driver (whole-subject
find-all, 3 internal reps), under `scripts/boxlock run`. Every variant's answer (match count plus a
checksum over all spans) is compared with the unedited default on every subject.

Subjects: the census's own 200 KB rare and dense subjects, plus a new "lit" subject. The census generator
strips the look-behind's letters out of the dense alphabet (its regex eats `(?<=abc` whole). So the census
dense subject for `(?<=abc)z` is only `z` and space: every candidate fails the look-behind, which flatters
(b). "lit" draws uniformly from ALL the pattern's literal letters plus space.

Representatives:
- K3: `(?<=abc)z`, `(?<=aaaa)x`, `(?<=ab)c+`, `(?<=a[bc])x`, `x(?<=ax)`, `(?<=ab)(?<=b)c`.
- K1: `(?<!.)x`, `(?<!(?i)[a-z])x`, `(?<![^a])x`, `(?<![\x{0}-\x{10FFFF}])x`, `(?<=ab)c\b`,
  `(?<=a)(?<!ba)b`; for C, `a*(?<!aa)b`, `(?<=(?:a{1,300}){0}x|b{1,2})y`, `(?=ab|ac)a|b`.
- Controls (default wins): `(?<=ab|cd)x`, `(?<!ab)c`, `(?<=a{32})b`; for C, `.+(?<=a|bc)\b` and
  `(?=a|bc)\w`.
- Jitloss S-dfa cells, built with the fliploss1 worktree's build/pcrec, on the bench's syntax
  `t-256k.bin` and `t-lka-dense-256k.bin` (read-only): lkb-pos `(?<=item )done`, lka-pos `item(?= done)`,
  anc-m-dollar `(?m)done$`, cls-v `item\v+done`.

Population check (the wins question): all 118 handoff-shaped census patterns, 5 failing the transform
(counter-fold or offset primes), so 113. Variants B, E, EP, BEP. instructions:u on rare/dense/lit, with
answers compared.

## Results

### Mechanism counters first: K1 is mostly NOT the per-candidate cost

Counters were added to the default matchers of all 62 movers (in-loop memchr calls, table steps, primes;
scratch `movers.txt`). For the K1 class (25 patterns) they read:

- **Walk-stuck (8): the largest movers, x7.6-x14.4 cycles.** No memchr, and the table steps equal the
  subject length (199,544-200,000 steps on a 200 KB subject). Members: `(?<!.)x`, `(?<!(?i)[a-z])x`,
  `(?<![\x{0}-\x{10FFFF}])x`, `(?<![^a])x`, `\w*(?<=\w\w)\b`, and the three `(?<=ab)z|\bw` alternations.
  - The state that carries "the previous byte was X" is never state 0, so the state-0-only skip never fires
    again after the entry.
  - This is the census's "7 lost skips" plus the four negative look-behinds it counted as per-candidate.
- **Byte pick (4).** The default memchrs a byte that is dense in the subject, while the deny searches a
  rarer one. Examples: `.m(?<=jm)k` (default `j`, the deny's offset-set `k`) and `(?<=ab)(?<=b)c` (default
  `c`, deny `b`; x49 on dense).
  - Both depend on which letters the subject generator left in. This is [OPT-A]'s rare-byte pick, not a
    hosted-DFA cost.
- **Two-byte begin set with a table loop (3):** `a*(?<!aa)b`, `(?<=(?:a{1,300}){0}x|b{1,2})y`,
  `(?=ab|ac)a|b`.
- **Real per-candidate re-entry (about 4, all x1.1-x1.5):** `(?<=ab)c\b`, `(?<=ab)(?:cd|ce)`,
  `(?<=a)(?<!ba)b`, `(?<=a)b(?<=ab)`.
- The rest are other shapes (lookahead or bounded forms).

K3 is uniformly the per-candidate re-entry: one memchr call per candidate (about 100k per 200 KB on the
census dense subject) plus a prime and seed on half of them.

### Representatives (cycles: variant / deny, 5 repeats; r = share of the default's loss recovered)

| pattern | subj | default/deny | A | B | D | E | BD | BEP |
|---|---|---|---|---|---|---|---|---|
| `(?<=abc)z` K3 | dense | x4.74 | x4.97 | x2.85 r51% | x4.02 r19% | x4.73 | x2.37 r63% | x2.85 r50% |
| `(?<=abc)z` | lit | x1.93 | x2.23 | x1.25 r73% | x2.10 | x1.87 | x1.43 r53% | x1.28 r70% |
| `(?<=abc)z` | rare | x0.87 | x0.87 | x0.79 | x1.14 | x0.87 | x1.08 | x0.81 |
| `(?<=aaaa)x` K3 | dense | x5.53 | x6.03 | x3.34 r48% | x4.73 r18% | x5.52 | x2.83 r60% | x3.34 r48% |
| `(?<=aaaa)x` | lit | x4.24 | x4.81 | x3.58 r20% | x4.09 | x4.14 | x3.45 r24% | x3.68 r18% |
| `(?<=ab)c+` K3 | dense | x5.32 | x5.28 | x2.92 r56% | x4.47 r20% | x5.56 | x2.40 r68% | x2.84 r57% |
| `(?<=a[bc])x` K3 | dense | x3.60 | x3.52 | x3.56 r2% | x3.61 | x3.50 | x3.49 | — |
| `x(?<=ax)` K3 | dense | x1.10 | x1.12 | x0.67 (beats deny) | x0.92 | x1.10 | x0.56 | — |
| `(?<=ab)(?<=b)c` (pick) | dense | x49.05 | x49.62 | x29.06 r42% | x39.59 | x48.52 | x24.22 | — |
| `(?<=ab)c\b` K1 | dense | x4.66 | x4.76 | x2.85 r50% | x4.08 | x4.75 | x2.40 r62% | — |
| `(?<!.)x` K1 | rare | x9.71 | x9.55 | x9.56 | x9.54 | x0.81 r102% | x9.53 | x0.82 r102% |
| `(?<!.)x` | dense | x0.27 | x0.26 | x0.27 | x0.26 | x0.69 | x0.26 | x0.62 |
| `(?<!(?i)[a-z])x` K1 | rare | x14.38 | x14.10 | x14.10 | x14.23 | x0.90 r101% | x14.07 | x0.90 r101% |
| `(?<!(?i)[a-z])x` | dense | x0.59 | x0.60 | x0.59 | x0.59 | x0.48 | x0.60 | x0.49 |
| `(?<![^a])x` K1 | rare | x7.58 | x7.46 | x7.44 | x7.60 | x0.90 r102% | x7.60 | — |
| `(?<![\x{0}-\x{10FFFF}])x` K1 | rare | x10.29 | x10.12 | x10.13 | x10.12 | x0.82 r102% | x10.11 | — |
| `(?<![\x{0}-\x{10FFFF}])x` | dense | x0.25 | x0.24 | x0.25 | x0.25 | x0.64 | x0.24 | — |
| `(?<=a)(?<!ba)b` K1 | rare | x1.10 | x1.10 | x1.04 r53% | x1.47 | x1.12 | x1.53 | — |
| control `(?<=ab\|cd)x` | dense | x0.38 | x0.44 | x0.31 | x0.40 | x0.37 | x0.33 | x0.32 |
| control `(?<=ab\|cd)x` | rare | x0.90 | x0.91 | x0.87 | x1.38 | x0.88 | x1.32 | x0.87 |
| control `(?<!ab)c` | dense | x0.72 | x0.73 | x0.78 | x0.76 | x0.80 | x0.79 | x0.86 |
| control `(?<=a{32})b` | dense | x0.63 | x0.73 | x0.38 | x0.54 | x0.63 | x0.32 | x0.38 |
| control `(?<=a{32})b` | rare | x0.82 | x0.90 | x0.74 | x1.07 | x0.82 | x1.01 | x0.76 |

Reading the table:
- Instructions recover more than cycles. For B on K3 dense, instructions recover 64-75% (BD 82-94%) where
  cycles recover 48-57%.
- The default's remaining K3 cost is IPC: B runs about 43 instructions per candidate at IPC 2.3, against the
  deny's 30 at IPC 4.5.
- `(?<!ab)c` dense cycles vary up to 20% between batches (x0.72 / x0.88 across two runs); instructions do
  not.

Gap and peek variants of E (eg.tsv):

| pattern | subj | E | EG | EP | G |
|---|---|---|---|---|---|
| `(?<!.)x` | dense | x0.69 | x0.89 | x0.54 | x0.27 |
| `(?<![\x{0}-\x{10FFFF}])x` | dense | x0.64 | x0.83 | x0.50 | x0.26 |
| `(?<=abc)z` | dense | x4.73 | x6.10 | x3.88 r23% | x6.39 |

- A 16-byte gap walk (G, EG) is worse everywhere.
- The peek (EP) halves E's dense cost and keeps E's rare recovery (r101-102%).

### (c) memchr2 (cr.tsv; cycles / deny)

| pattern | rare | dense | lit |
|---|---|---|---|
| `a*(?<!aa)b`: default / C | x3.13 / x2.17 r45% | x0.65 / x0.71 | x0.65 / x0.71 |
| `(?<=(?:a{1,300}){0}x\|b{1,2})y` | x2.83 / x1.71 r61% | x0.43 / x0.41 | x0.44 / x0.40 |
| `(?=ab\|ac)a\|b` | x0.95 / x0.60 | x0.67 / x0.60 | x0.66 / x0.60 |
| control `.+(?<=a\|bc)\b` | (the deny gives up, -2 step budget, a known limits case) | x1.69 / x1.70 | x1.96 / x1.99 |
| control `(?=a\|bc)\w` | x0.06 / x0.04 | x0.42 / x0.35 | x0.58 / x0.52 |

Only 5 of the 555 census patterns have a state-0 begin set of 2-3 bytes with a table loop.

### (d) the resumable search, R generic (cycles; the jitloss cells against the DEFAULT, whose deny is the same or the VM)

| cell | t-256k default/deny | R / default | lka-dense default/deny | R / default |
|---|---|---|---|---|
| lkb-pos `(?<=item )done` | x1.05 | x1.18 | x1.15 | x1.19 |
| lka-pos `item(?= done)` | x1.05 | x1.13 | x1.23 | x1.13 |
| anc-m-dollar `(?m)done$` | x0.99 | x1.22 | x1.00 | x1.47 |
| cls-v `item\v+done` | x1.00 | x1.04 | x1.00 | x1.60 |

On the K3 representatives, R comes out at r0-15% on dense, x1.12-x2.31 on lit and x1.18-x1.49 on rare.

### Population check (pop.tsv; 113 handoff-shaped patterns x 3 subjects; instructions:u; k>0 offsets excluded from B)

| variant | answer diffs | dense: losses recovered >=50% | dense: wins shrunk >5% (flipped) | rare: wins shrunk >5% (flipped) |
|---|---|---|---|---|
| B | 0 (+1 on a k=1 handoff, see Verdict) | 20 of 23 (median 71%) | 11 of 85 (0) | 2 of 100 (0) |
| E | 0 | 0 of 23 (E is for K1; rare: 4 of 9, the walk-stuck four, at 101-103%) | 8 of 87 (0) | 0 |
| EP | 0 | 2 of 23 (median 34%) | 3 of 87 (0) | 0 |
| BEP | 0 | 22 of 23 (median 71%) | 21 of 85 (2 flip to ~x1.00) | 18 of 100 (4 reach x1.01-1.02) |

- B's shrunk wins are small: `(?<=.)x` x0.82 becomes x0.87, `(?<![^a])x` x0.32 becomes x0.36.
- E's worst: `(?<!.)x` dense x0.13 becomes x0.29 (EP x0.24) of the deny, still about 4x faster than the deny.
- Combining B with E costs more wins than either alone: the B check runs at every seed-state skip.

## Verdict per idea

- **(a) one entry per run of candidates: REFUTED.**
  - Both variants are slower than the unedited default on every K3 cell (A x4.97 against x4.74, G and EG worse
    still): walking short gaps, and skipping the re-prime when the next landmark is near.
  - Each main-loop iteration (accept test, state test, table step) costs more than the short prime it
    replaces.
  - Its switching form is the closed walk-vs-skip question (walk_vs_v1_record.md §6, [MEMFN-SKIPSWITCH]
    BOONIES). Do not pursue.
  - Its peek half (P, the K88/START-DENSE first-position peel) is worth carrying only inside E.
- **(b) inline pre-verify before entering the DFA: VALIDATED.**
  - K3 dense: 48-57% of the cycle loss and 64-75% of the instruction loss recovered on 5 of 6
    representatives. `x(?<=ax)` goes from x1.10 to x0.67 of the deny. On lit, 20-73%.
  - Population: 20 of 23 dense losses recover >=50% of instructions. No answer difference on 111 patterns.
    11 wins shrink slightly; none flips; the controls improve.
  - General: a seed fact, `pv[256]`, derived from the prime, seed and next tables. It applies to any primed
    hosted DFA, not to lookaround syntax.
  - **SOUNDNESS CONDITION for the design:** the one-byte form is only valid when the handoff seeds AT the
    landmark (k = 0). On `(?<=ab)c?d` the handoff seeds at landmark - 1 (`> 1` / `landmark_position - 1`).
    There the rule rejected true matches: 1,613 against 1,950 on the lit subject.
  - The general fact must be computed over the k+1-byte window [p-k-1, p]: 2 of 118 handoff-shaped
    patterns have k = 1.
  - Limits: it does not help `(?<=a[bc])x` in cycles (2%; instructions 44%). It does nothing for K1's
    walk-stuck class. The residual K3 loss after B is about x2.4-x2.9 cycles, IPC-bound.
- **(c) memchr2/memchr3 for a 2-3 byte begin set: WEAK.**
  - Recovers 45-61% on 2 of the 3 K1 patterns where it applies, out of 5 census patterns with that shape.
  - Dense: `a*(?<!aa)b` goes from x0.65 to x0.71 (a win shrinks 9%); the controls improve.
  - The scalar SWAR form cannot reach the deny, which memchrs one required byte with glibc. Not worth a row of
    its own: it belongs with [OPT-A]'s pick work.
- **(d) the resumable byte search, block mask kept across candidates (scalar SWAR): REFUTED.**
  - Dense K3: 15-20% in cycles.
  - Rare: x1.14-x1.47 SLOWER, the controls included (`(?<=ab|cd)x` rare goes from x0.90 to x1.38: a default
    win shrinks).
  - All four jitloss S-dfa cells: x1.04-x1.60 slower than today.
  - The scalar mask loop cannot compete with glibc's vector memchr once the gaps are longer than about one
    block. That is the closed record's finding (walk_vs_v1_record.md:77) repeated against glibc.
  - A SIMD form is D210's last lever and was not measured.
- **(e) NEW, the skip from every seed state: VALIDATED for K1's walk-stuck class, with a dense cost to
  settle in design.**
  - 100% recovery on the four walk-stuck representatives (rare x7.6-x14.4 becomes x0.8-x0.9 of the deny).
  - No answer difference on 113 patterns.
  - General: a seed-image fact read off the same table.
  - Cost: 8 of 87 dense wins shrink (worst x0.13 becomes x0.29 of the deny); with the peek (EP), 3 shrink
    (x0.13 becomes x0.24). None flips.
  - This is the walk-vs-skip tension in a new place. The design should state the rule (which states skip, and
    when to peek) as a declared row, and must not become a run-time adaptive switch (the owner's closed
    caveat).
- **Not an idea, a finding:** 4 of the 25 K1 movers, and the x49 dense `(?<=ab)(?<=b)c`, are a byte PICK. The
  default memchrs a byte that is dense in the census subject, while the deny searches a rarer one. That is
  [OPT-A]'s rare-byte pick, and it is sensitive to the census's subject generator.
- **Generality to jitloss:** none of the ideas helps the four jitloss S-dfa cells tested. (d) slows them;
  (b), (c) and (e) do not apply to their shapes, which use a single-byte memchr plus a run check. Their loss
  is glibc's per-call cost at 3.8% density against the JIT's inline search, outside a scalar fix.

## Checks run

- Answer identity: every variant's match count and span checksum equals the unedited default on every
  subject: 360 + 108 + 186 + 24 rows in main/eg/cr/jl.tsv and 2,039 rows in pop.tsv.
  - Exception 1: B (and BEP) on `(?<=ab)c?d` lit, the k = 1 soundness finding above.
  - Exception 2: the census's known deny give-up on `.+(?<=a|bc)\b` rare (-2, step budget; deny, not an
    edit).
- Timing: `perf stat -r 5 -e instructions:u,cycles:u`, `taskset -c 7`, under `scripts/boxlock run` (labels
  flipspike-perf, flipspike-pop). The box was otherwise idle (load 1.1-1.4). Cycle spread was mostly below
  2%. One control varied about 20% between batches; instructions repeat to 0.0%.
- Population run: instructions only (deterministic), 6 threads.
- Not run: a bench timing run, `make`, any suite (no code changed).
- Measurement ended about 15:15, well before the 19:45 stop.
- Limits:
  - Synthetic 200 KB subjects, one core, counter readings, not timing of record.
  - The census dense subject flatters B, so the lit subject is the fairer K3 reading.
  - The hand edits cover the handoff shape only (118 of 555). The other shapes (reqrun landmark, counter-fold
    prime, offset handoffs) were not edited.

## STATE AT HANDOFF

- Spike complete, all four ideas measured (plus E).
  - Recommendation for the architecture step: (b) pre-verify as a table-derived seed fact with the k+1 window
    condition, and (e) the seed-state skip, possibly with the peek, as the two general mechanisms.
  - Drop (a) and (d). Fold (c) and the byte-pick finding into [OPT-A].
- The census's K1 attribution ("18 of 25 per-candidate") should be corrected to the counter split above when
  the architect reads it.
- Branch lane/flipspike: this report, the evidence directory, and the history-index line.
- Rulings file `flipspike_rulings.md`: read at start and before the report; it was empty, so no entry was
  applied.
- Scratch under `$PCREC_TMPDIR/scratch/flipspike/` (safe to delete).
- OWED: none.
