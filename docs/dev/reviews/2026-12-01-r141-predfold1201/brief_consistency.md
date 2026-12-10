# CRITIC consistency (opus): r141 predfold1201
Read /var/tmp/pcrec-pcrec/scratch/crit-predfold1201/COMMON.md first.

Root concept: ONE SPELLING PER MEANING, and one NAME per piece, across all seven files (core.md, core_details.md,
library.md, library_details.md, parked.md, parked_details.md, building_blocks.md) after the respell.

ONE question, two parts:
(a) CENSUS: for each mark, key word and name the 2026-12-01 rulings changed (`:=` `=` `->` `<-` `{}` `[]` `()`
    `;` `#` `...` `..` `_` `$1` `@1` `$0` `@h[k]` `range(...)` `warn.*` `options.*` `pcrec` `math.*` the case marks
    fixed/free/weak and the renamed or removed pieces, e.g. peek, sorted, the `==` operator, `options.strict`),
    classify EVERY occurrence's meaning over every code span in the seven files (your own regexes, written before you
    read the lane's census.py; then diff yours against census.py and its census_reasons.tsv). Report any mark with two
    meanings, any old spelling outside a quote of his words or a dated history line, and every kept old spelling
    whose stated reason does not hold. The details files were deliberately NOT respelled ("the reasoning record"):
    judge, line by line for a sample of at least 40 live (non-quote, non-history) details lines, whether a reader can
    tell a current statement from a historical one, and whether any details line states a CURRENT rule in an old
    spelling or under an old name.
(b) CROSS-REFERENCES: every piece id, `needs:`/`see:` target, building block row and evidence check that names a
    piece renamed, merged or removed in the fold, or misses a piece the fold added (e.g. building_blocks.md and its
    evidence blocks.tsv / blocks_check.py; the successor declarations `*_succ_decl.tsv` of both lanes: is each declared
    red a fact the lane may declare, by the predecessor model's own rule?).
Your output: /var/tmp/pcrec-pcrec/scratch/crit-predfold1201/consistency.md ; scratch dir .../consistency/ .
