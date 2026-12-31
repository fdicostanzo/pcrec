# r68design: R-68's design and its draft timing rule

Lane r68design (opus), 2026-12-30, branch lane/memfn-r68 off origin/main 129b49c1d. Design and prototypes only; no kit
code. Deliverables: `docs/design/memfn/hop_limits.md` rev 1, `docs/dev/lanes/r68time_rule.md` (DRAFT), evidence in
`docs/dev/lanes/r68design_evidence/`.

## Summary

R-68 (D251) corrects two untested limits. R-68's own text was not on origin/main at any checkpoint (10:31, 10:50, before
the commit), so main's words in the brief stood for it.
- **(a) D-hors's shortest window** becomes a test of the EXPECTED SHIFT E[sh] (the sum of rate(b) x sh[b] over the shift
  table D-hors already builds, under the byte-rate its mass test already reads), at least `HORS_ESH_MIN`, PROVISIONAL 2.0.
  Not a length: `[^\n]{32}` has 32 positions and E[sh] 1.31. hex8 reads 6.01 and keeps the jump. Corpus movers: 21 of 59
  D-hors sites, `\b(\w\w)\b` (1.19) among them.
- **(b) the compare floor** wants different values by everything known: gcc on R-67's one loop 4 (cure: 4 compares 8,031
  against 4,038 cycles with a table; 3 compares even), clang on today's loop 6 (loopmend's clang cells at 3-4 compares up to
  1.99 slower with the table). This is the case R-68 says to bring back: question `r68-floor-split`, recommend a floor PAIR
  chosen by R-67's `#if`.
- [TABLE-FLOOR]'s byte-loop half is folded in. ONE landing with two separable rows. Rule: a DRAFT on a frozen generated
  population (224 rows) that excludes every earlier timing list.

## The design in one page

See `hop_limits.md` §0. In short: (a) a third fact `SF_HORS_SHIFT` in `hors_facts`, read from `hors_table`'s own output (one
writer) by a new `kit_shift_mean` beside `kit_mass`, constant `HORS_ESH_MIN` in plan_cost.def; deny `skip-floor`. (b)
`walk_table_holds` reads a floor pair; at 4-5 compares R-67's gcc arm reads `<H>st[*<H>p]` with the table defined inside
that arm, and the `#else` arm stays today's tokens; R-67's five-compare exclusion lifts where the table renders; deny
`byte-table-low`. Both denies caller-facing (D195). No abi; (B) re-pinned; spec: a new tuning.md section for (a), a §2.65
hunk for (b), registry.md §6 rows. Sabotage S6001-S6009. Units U1 (kit build, Mac, provisional values, the job) and U2
(main's box: census, axes, the rule's verdict lines).

## Evidence

All Mac counts (gcc-16 16.2 arm64, Apple clang 21 arm64 and x86-64), never times. Built at 129b49c1d, `make -j4 CC=gcc-16`.
- `hors_census.py` -> `hors_sites.tsv`: 6,523 byte corpus patterns, with and without groups; 59 D-hors sites over 30
  patterns. E[sh] bands: below 2: 21; 2-4: 2; 4-8: 14; 8+: 22. Gap 1.31 to 2.61.
- `esh_by_analysis.py` -> `.txt`: E[sh] under default, log, weblog and the flat NONE row: no site crosses 2 between them; at
  4, `log` would flip `\w{17}` (3.43).
- `hop.py` -> `hop.txt`: hop and declined walk hot loops; `\b(\w\w)\b` hop 13 instructions (gcc-16) for 1.19 bytes against
  the declined table walk's 6-7 for one byte. A count cannot price the hop's two dependent loads; that is the rule's job.
- `kern.py` -> `kern.txt`: compares against table on both loops, nine classes, three compilers; the table maker checked
  byte-equal to the kit's own text at 6+ (header include aside). Static counts do NOT explain clang's 1.99 cells (the table's
  loop is shorter there and lost), so that cause is owed (D233) and the rule lists such cells.
- `gen_pop.py` -> `r68_pop.tsv` (sha256 e7b41987...): 84 (a) rows (12 per E[sh] band), 140 (b) rows (30 at 3/4/5/6, 20 at 2);
  3,258 patterns and 2,060 search texts excluded.
- `rate.txt`: the default byte-rate as `pcrec --list-analysis default --view=decoded` gives it.

## The timing rule

`r68time_rule.md`, DRAFT: loopmend's marks A-F word for word per band and cell; the null (H2/C2) per text, 5 %, printed
beside every figure; VOID and INCOMPLETE (r424 MEASURE-5: completeness read from the census's judged rows and the bundle's
texts, band floors 10/12, 25/30, 16/20); verdict lines `VERDICT a|b <compiler> LAND AT v|DROP|VOID`, gcc and clang on x86
deciding, the Mac a veto only. Seven open choices, each with a recommendation. The job (U1) is named by shape only.

## Open questions

1. `r68-floor-split` (gcc 4, clang 6 by forecast): recommend the pair chosen by R-67's `#if`, per compiler by the rule.
2. `r68-hop-split`: if clang's (a) verdict differs from gcc's: none designed; bring back.
3. `r68-w-unit`: "`\w` takes four" is four ranges; `\w` is seven written compares and already reads the table at 6.
   Recommend the unit stays written compares.
4. `r68-one-landing`: recommend one landing, two separable rows (one critic r429).
5. `r68-pop-r67`: R-67's timing list should exclude `r68_pop.tsv` (or the R-68 job drops the overlap, as the rule says).

## Checks run

- `make -s test-plan-lint`: checks failed 0.
- `make -s test-spec-history`: first run red on two cites of sections that do not exist yet (§2.67, a "§2.4" read as
  limits.md); reworded; re-run: checks failed 0 in both parts.
- No product file moved, so no `make test`.

## OWED

- Nothing of this lane. The rule's freeze and every timing are main's (U2); the build is U1 after a go.

## STATE AT HANDOFF

- OWED: none
- STATE: delivered. Rulings file: empty at every checkpoint (none applied). R-68 not yet on origin/main at handoff.
- Branch lane/memfn-r68, pushed; no jobs queued; no borrowed trees; the Mac suite lock was not taken (no run over a minute:
  the corpus census took 28 s, the population 40 s).
