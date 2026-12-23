# CRITIC CPLX: possquadfix (r302)

## Findings

Patterns named below are in R/CPLX/p/ (generators R/CPLX/gen*.py), logs in R/CPLX/{run,run2,every}.txt and cg*. All compiles `--features all`; "pass share" is callgrind inclusive of `pcrec_possessify` / `pcrec_poss_survey`. No finding is a regression: on every family measured the subject costs no more instructions than reviewed or BASE (largest excess +0.07%, T_240, against reviewed; +0.09% on one 3.4 M everyday compile).

**CPLX-1 CONFIRMED, speed (constant, not a slope), and a false comment.** possessify.c:1109 `gk_link`: "An item with no position links nothing and pays nothing (r299 F1)". It pays a 32-byte `bs_next` scan, about 345 instructions a call, and that is most of the pass on the family F1 was about.
- Input Z_12500: `(z)(?:q` + `(?:\b` x240 + `^` x12,500 + `a` + `)?` x240 + `){0}b`. Callgrind: compile 2,712 M, pass 1,519 M (56%), `gk_link` self/inclusive 1,051 M = 69% of the pass, for about 3.05 M calls that link nothing. With `)?+` (ZP_12500): `gk_link` 3,148 M of a 5,737 M compile.
- Slope is linear in n: Z 25,000 / 50,000 / 100,000 = 5.16 / 10.24 / 20.41 G (reviewed 11.3 / 22.5 / 44.9; no-possessify 2.15 / 4.25 / 8.47). So up to 12 G of pass work on a 101 KB pattern, 119 K instructions per pattern character: body nodes x 240 levels, the residue K206 states.
- Fix tried in a copy (R/CPLX/fixtree): `memcmp(lasts, zeros, 32) == 0` as the first test. Whole compile Z_12500 2,613 -> 1,664 M, ZP_12500 5,638 -> 2,794 M, steps identical. Output identity of the copy was NOT checked.
- `steps` does not see it (a call that links nothing charges 0). Effort: one line plus the comment. Blast radius: none expected (same predicate). BASE: other code, dearer (Z_25000 6.02 G); reviewed: dearer.

**CPLX-2 CONFIRMED, maintenance (the check cannot see it): the survey and shadow walks are not in the trace.** `WALKWORK possess` is printed only by `pcrec_possessify` (:2775) and holds only the marking walk's counters. `pcrec_poss_survey` (:2732), run by the free discharge (atomic.c:555) and callout.c:338, and `pss_shadow` (:2658) count into records nobody prints.
- Input ZP_12500 (`)?+`, 240 levels): the survey costs 3,025 M, the traced marking walk 1,519 M. The survey is exactly 2x because `pss_atomic` asks two verdicts per level (:2404-2407), each building the automaton. Trace: one record, 3.17 M steps, about the same as the `)?` twin's 3.14 M.
- Consequence: a per-level regression confined to the survey-only path passes tests/resource section 1h. The section's `atomic` cell does not cover it: only the marking walk is counted there. SUSPECTED until a plant in the `P->fn` branch is run against 1h (I ran none).
- Also: `--harness=no-possessify` does not deny the survey, so on a pattern with cuts "subject minus no-possessify" understates the pass by the whole survey (ZP_50000: 22.2 against 16.2 G).
- Fix: emit the record from the end of `pss_run` with a walk name, or add up. Effort small; every reader of the record (1h) counts differently after. BASE has no trace; reviewed same.

**CPLX-3 CONFIRMED, speed / doc: the gate read per quantifier is gates x |LAST|, and `steps` charges gates only.** :1903 calls `a1_pmask` (:1879) per gate, which loops all of the body's positions (up to 256) and sweeps the class of each LAST one (`cls_polarity`, uncharged). :2213 charges `ks->g->len`.
- Input L_Q_4096: Q captures of `(?:\x01\x01|...)+` (119 two-byte branches, |LAST| 119) before 4,096 different `(?<=[..])`, all in `(?:q...){0}`. Q = 8 / 32: pass 222 / 858 M, of which `ps_eval` 208 / 832 M (94-97%) and `a1_pmask` 207 / 830 M; 26 M per quantifier, 6,300 per gate. `steps` for the whole pass: 65,778 / 198,570, so 4,300 instructions a step at Q = 32. The one-LAST twin L1_128_4096: 59 M for 128 quantifiers.
- Caps bind (4,096 gates, 256 positions), so it is linear in Q: at the cap about 26 M per 370 pattern characters. Whole compile, Q = 32: 2.17 G, against 2.57 reviewed and 20.4 BASE.
- limits.def:174 says of the limit "this bounds a read the pattern controls": true of the count, silent on the factor of up to 256.
- Fix: charge `len x npos`; or value the gate against the UNION of the LAST classes, built once per quantifier (the mask of a union is the union of the masks, so the verdict is the same). Effort small. Blast radius: `ps_eval` / `item_first` only.

**CPLX-4 CONFIRMED, speed, pre-existing (BASE, reviewed and subject alike): `ds_has` is quadratic.** atomic.c:425 searches the discharge list linearly, once per A_ATOMIC (:525).
- Input C_n = `(z)(?:q` + `(a++c)` x n + `){0}b`, n = 1,000 / 2,000 / 4,000: `dis_walk` 13.4 / 51.8 / 203.6 M, x3.87, x3.93 per doubling. No cap binds; at the last it is 7.7% of a 2.64 G compile (24 KB pattern). By that slope it is about 5 G at n = 20,000 (EXTRAPOLATED, not run). The whole compile hides it (x1.95, x1.99).
- Fix: a mark on the node, or the `KeyMap` this fix-up already added. Effort small; blast radius atomic.c only.

**CPLX-5 CONFIRMED, speed, pre-existing: a reference to a duplicate name reads every member, once per reference.** :898 on, the `refs:` loop. The union for one `refs[]` is the same for all n references; `NodeRec` keeps it per reference node, not per member list.
- Input J_n = `(?J)(z)(?:q` + `(?<a>x)` x n + `(?:\k<a>c)` x n + `){0}b`. Pass share at n = 500 / 1,000: 50.5 / 198.0 M, x3.92; steps 1.02 / 4.03 / 16.07 M at 1,000 / 2,000 / 4,000. No cap met.
- NOT the owner of this family's whole-compile slope: with the pass denied it is 5.47 / 35.1 / 526 G at 1,000 / 2,000 / 4,000 (34 / 68 KB is n = 2,000 / 4,000). Some other pass costs x6 and x15 per doubling there, in BASE too (550.9 G). I did not profile which. That is worth its own K entry.
- Fix: memo per member list. Effort small.

### (a) Bounds, by site (n nodes, d nesting, N chars; subject possessify.c)
READ = from the code only; otherwise the family that tested it.
| site | bound | cap | tested by |
|---|---|---|---|
| `km_at` :247 | O(1) amortized, old tables stay in the arena (geometric) | none | C, Z: linear |
| `pg_intern` :1600 | set size + hash chain; no collision family built | none | P, L |
| `cap_index` :379 | n, two walks per run; recursion on right children | depth 250 | READ |
| `first_eval` :806, position | n once per walk (`NodeRec`) | - | R, Z |
| same, TEXT reading | n x d: not kept, nested captures each referenced | depth 250; ref depth 64 | T |
| same, `refs:` | references x members | none | J, CPLX-5 |
| `bref_fold` :523 | one fold per reference node, about 110 K instructions with utf8 + ucp | none | R: 80% of the compile, linear |
| `gk_build` / `gk_link` :1186 / :1109 | n x d builds; links 256 positions per merge | 256 positions, depth 250, `hard` | Z, N1, N10, N11 |
| `ps_or` :1622 | up to 4,096 marks + 4,096 adds per link or node | 4,096 gates | P, M |
| `ps_node` / `ps_fold` :1698 / :1713 | n once per walk | - | P |
| `ps_chain` :1813 | each link once | - | M, P |
| `ps_eval` :1890 | gates x positions per quantifier | 4,096 x 256 | L, CPLX-3 |
| `cc_*`, `cc_solve` :2002-2107 | captures + calls | none | H |
| `pss_walk` :2450 | n per walk | depth 250 | all |
| walks per compile | one survey if there is a cut, then per selection attempt one marking walk and up to 2 shadows, each doubled by a context walk when there is a call | 3 marking walks was the most seen | dsn_5000 |
| `ds_has` atomic.c:425 | atomics squared | none | C, CPLX-4 |
| `co_seal_same` callout.c:309 | a survey per site under `--emit-ir` | none | READ; accepted at the site |

### (b) Forward loops with no charge in `steps`
`gk_link` when nothing links (CPLX-1); `a1_pmask` / `cls_polarity` (CPLX-3); `bref_fold` (110 K a call) and class-bit loops, both named as uncounted in the 1h comment; `cap_index`; `km_at` rehash and `pg_intern` hash; `cc_solve`'s cells (its edges are charged); `gk_newpos`; the U1/U2 loops over `npos` in `body_admits_unique_iteration` (up to 512 per build); all survey and shadow work (CPLX-2). `cont_fold` / `item_first` (`--emit-ir`) charge only through FIRST.

## PROBED-AND-HELD

Subject instructions (M) and peak RSS (MB), whole compile. Vary column at n, 2n, 4n.
- **Everyday patterns, 34 drawn at random (seed 302) from the 2,480 `.rxt` patterns of 12-120 printable characters with a quantifier.** First 25 summed: subject -0.001% against reviewed, -0.012% against BASE. Per pattern over all 34: -0.08% to +0.09% against reviewed, -0.48% to +0.005% against BASE. RSS within about 5% either way, no direction.
- **Two 2,048-gate lists, 60 / 120 / 240 levels (P)**: 179 / 196 / 230; RSS 15 / 20 / 29. Reviewed 20,665 / 41,091 / 81,973 and 41 / 72 / 135. BASE at 60: 131,557 and 636. The memory is about 60 KB a level, capped by 4,096 gates and depth 250.
- **`ps_or` with its mark taken away between links (M: n items `(?:(a+)|g1|g2|)` before 3,000 gates)**, n = 500 / 1,000 / 2,000: 480 / 831 / 1,532, RSS 11 / 13 / 18. The long list IS marked again per item (6,000 steps an item, against 3,000 for the one-gate twin M0), which is the stated 4,096 per link; linear. BASE at 1,000: 561 G and 1.9 GB.
- **240 levels round 254 nullable different bytes (N1)**, d = 60 / 120 / 240: 584 / 1,103 / 2,152, linear in d. Reviewed 713 / 1,597 / 4,085, BASE 2,183 / 6,877 / 24,022. Four such nests in 11.8 KB (N1m_4): 8.5 G, against 16.2 and 95.3: linear in length, at both caps.
- **`\w` x 255 (N10) and x 300, past the position cap (N11)**: d = 240: 537 and 421; the pass is 177 and 2.
- **Caseless `\1`, utf8 ucp, flat (R)**, n = 1,000 / 2,000 / 4,000: 134 / 260 / 512; reviewed 356 / 704 / 1,400; BASE 468 / 928 / 1,847.
- **Nested captures each referenced (T)**, d = 60 / 120 / 240 over 4,000 nodes: pass 47 / 92 / 183, linear in d.
- **Chain of n calls (H)**, 2,000 / 4,000 / 8,000: 1,006 / 2,048 / 4,215; RSS 9.0 / 13.7 / 23.3.
- **Memory of `NodeRec` + `KeyMap`**: the dearest seen is C_4000, 17.3 MB against 15.4 reviewed and 14.8 BASE (+17%, about 125 bytes a node); linear. Not a finding.

NOT TESTED: `--emit-ir` slopes (accepted), hash collisions on purpose, many callout sites, families over 128 KB (one argument's limit), RSS inside the pass alone. Runs through R/CPLX/work1.sh are kit/work.sh without its inner `kit/p`, inside one slot held by the batch.

## End

CRITIC COMPLETE
