# Lane twincensus (sonnet): predicate-to-pcrec twin census (2026-12-04)

Branch lane/twincensus from main. Deliverable: `docs/dev/twin_census_2026-12-04.md`. Read-only census; nothing in src/cli/lib/tests/spec touched.

## Premise test

`docs/dev/pred/building_blocks.md` has a block table (section 3, lines 176-261) with 74 rows (33 category 1, 28 category 2, 13 category 3), including `label-tags-runtime`/`label-dag` (the label) and `match-time-read` (the `$x` read). Premise holds; row count 74.

## Method

Rows = the 74 blocks, pieces cross-checked against core.md/library.md/parked.md via blocks.tsv. Each row typed A (pattern piece, 47), B (mechanism, 11) or C (program-level, 16, no judgement). pcrec facts by RUN with the main tree's `build/pcrec --features all --emit-main` plus gcc (helper in scratch), rxt composition via a scratch defs/use pair; PCRE2 facts only from the box's libpcre2 through `tests/lib/p2probe.c` compiled in scratch (D181 respected, no source read). Scratch: `/var/tmp/pcrec-pcrec/scratch/twincensus/`. No make, no suites.

## Summary

74 rows: A 47 = 6 built, 14 partial, 27 none; B 11 = 2 yes, 1 partial, 8 no; C 16 listed without judgement. Notable runs: `(?<:x>` refused by both libpcre2 (error 162) and pcrec; `(?&site=w)` delivers group `site.word` (rxt) but `\k<site.word>` is refused; `&` is a literal in PCRE2; `(?(<x>)..)` and `(?|` are unbuilt in pcrec; `(*SKIP)` is refused by name; `${n}` holes in counts/names/classes have no pcrec twin (module `vars` is a match-time literal variable).

## No-twin list

12 items, in the memo's NO-TWIN LIST: `&`/`~`; the label as a thing and its reset rule; label arrays and group questions; label-text tests, conditions and `$0`; defaults/optional and tuples; macro parameters (and what depends on them); count/class/name/option holes; compile-time value computation (numerals, math, enumerate, lift, maps, metadata, single-value functions); computed comparison; `::` / `(*SKIP)`.

## STATE AT HANDOFF

Memo, CLAUDE.md file-list line and this report committed on lane/twincensus. Last ruling applied: none (rulings file was empty). Owed runs: none. Not verified by run: any twin the memo marks DOC (the predicate-side behaviours; macro-call parameters, hole positions inside pcrec's own pattern language beyond the three compiles shown).
