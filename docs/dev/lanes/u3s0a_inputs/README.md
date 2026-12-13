# u3s0a_inputs: the input bundle for [CHECKERS] U3 step 0(a)'s blinded re-count

Built by lane u3s0aprep at base d9b356fc1 (today's default build: `make` in
the lane worktree, `build/pcrec`; nothing compiled under `pcrec-harness` or a
lever). Data only: no classification, no prediction, no prose about which
patterns move. Every file is a TSV with a header row. Every compile ran with
`-p rx --features all -o -` and a 30 s timeout and a 2 GB address-space limit
(no compile hit either: 0 `timeout`/`unrunnable` rows).

PATTERN ESCAPING (lossless, byte-exact): the `--list-source` vocabulary,
`emit_sweep.py`'s `encode_escape`: `\` -> `\\`, TAB -> `\t`, LF -> `\n`,
CR -> `\r`, every byte outside printable ASCII -> `\xNN`; decoding is
`emit_sweep.py`'s `decode_escape`. (`census.tsv`'s `pattern_esc` column is `census.py`'s own python `unicode_escape` of the latin-1 view of the bytes: also byte-exact; decode with `codecs.escape_decode`.)

## tuples.tsv (49,816 rows = 6,227 distinct patterns x 2 bases x 4 flag sets)

Population: `emit_sweep.py`'s own corpus enumeration
(`enumerate_corpus` + `distinct_patterns`: every `pattern`/`pattern-esc` block of
every `tests/**/*.rxt` through `build/pcrec --list-source`, distinct pattern
bytes, sorted). The `--patterns-file` constructed witnesses and the
composition stream (`--source FILE`) are not in it. One row per
(pattern, base, flags): base `byte` = no option, `utf8` = `-e utf8`; flags
`` (empty: the default engine selection), `--engine=dfa`, `-fprefilter`,
`-fno-ctx-node` (the arms checkers.md r193 ruling 4's sweep names). The
argv is `build/pcrec -p rx --features all [-e utf8] [FLAG] -o - --pattern P`.
Columns: `pattern_esc`, `base`, `flags`, `rx_engine` (the artifact's
`#define RX_ENGINE`: `vm` or `dfa`; `refused` when the compile exits non-zero),
`rx_engine_sel` (the artifact's `RX_ENGINE_SEL` stamp, empty on a refusal),
`refusal_text` (stderr, newlines as ` | `, cut at 400 characters; empty unless refused).
Command: `python3 -I gen/tuples.py tuples.tsv` (run from a pcrec worktree with
`build/pcrec`; its paths are the lane worktree's).

Counts (today): default byte 2920 dfa / 2728 vm / 579 refused; default utf8
2931 / 2789 / 507; `--engine=dfa` byte 2901 / 0 / 3326, utf8 2912 / 0 / 3315;
`-fprefilter` byte 0 dfa / 1982 vm / 4245 refused, utf8 0 / 2036 / 4191;
`-fno-ctx-node` byte 2511 / 3137 / 579, utf8 2557 / 3162 / 508.
Command for any cell: `awk -F'\t' 'NR>1 && $2=="byte" && $3=="" {c[$4]++} END{for(k in c)print k,c[k]}' tuples.tsv`.

## census.tsv (6,508 rows)

[6.2]'s population: `docs/design/dfa_engine/dfa_captures/census.py` re-run
at this base: `PCREC=build/pcrec TESTS=tests BENCH=<pcrec-bench checkout>/bench
python3 -I docs/design/dfa_engine/dfa_captures/census.py > census_raw.tsv`
(8,242 compiles; 6,230 corpus + 278 bench patterns; the bench checkout is read
only). Its own columns (`src name enc flags ncaps engine why prefilter
engine_nc why_nc textscan pattern_esc`) plus two appended by `gen/cls.py`
(`python3 -I gen/cls.py census_raw.tsv census.tsv`), which imports
`classify.py`'s `cls` and `lookonly` functions unchanged: `group` (`dfa`,
`REFUSED`, `capture-forced` = vm with a capture-group `why`, `capture-free VM`)
and `class` (classify.py's cause split: for capture-free VM the class of `why`,
with `lookaround` split into `lookaround only` / `lookaround + other` by
`lookonly`; for capture-forced the class of `why_nc`).
`textscan` is census.py's TEXT heuristic column; `ncaps`, `engine`, `why`
are today's compiler stamps.
The "capture-FREE, lookaround only" class is **705** patterns (`group` =
`capture-free VM`, `class` = `lookaround only`: 694 corpus + 11 bench). Command:
`awk -F'\t' '$13=="capture-free VM" && $14=="lookaround only"' census.tsv | wc -l`,
cross-checked against `python3 -I classify.py census_raw.tsv` (its "all" scope
line `705 lookaround` under "capture-free VM 1122"). (394 at 61dffa16a, 5,769
rows; the population grew.) Other capture-free VM classes: atomic/possessive
204, `\K` 72, callout/var 46, call/recursion 44, lookaround + other 34, dfa size
cap 12, other emitted-size-cap 5.

## axes.tsv (8,109 rows)

The patterns and flags `tests/axes/run_axes.sh` compiles for the two counts
step 4 re-floors, as one row per `pattern` block (`--list-source`), compiled
with the block's own `-i` / `-e utf8` as `census.py` does. Group
`island-file` (21 blocks of `tests/utf8/island_illformed.rxt`) under axis flag
`-fno-ctx-node`; group `engine-dfa-corpus` (every block of every
`tests/**/*.rxt`, 8,088) under `--engine=dfa`. Columns: `axis_group file line
pattern_esc rxt_flags rxt_encoding rxt_engine_col axis_flag base_rx_engine
base_refusal axis_rx_engine axis_refusal`; `base_*` is the same compile with no
axis flag. Command: `python3 -I gen/coll2.py OUTDIR` (writes this file,
witnesses.tsv and island.tsv). These are block rows; run_axes.sh's floors count
harness CASES (a block carries several subject cases), so the two floor numbers
below come from running the script itself, default build, no lever:

* `REFUSAL_FLOOR["-fno-ctx-node"]` = **40** (value in the script today).
  Observed today on the island file alone:
  `AXES="-fno-ctx-node" SKIP_ORACLE=1 bash tests/axes/run_axes.sh tests/utf8/island_illformed.rxt`
  -> `refused=63 refused_doc=63 refused_undoc=0 agree=1262 keys=1325`.
* `REFUSAL_FLOOR["--engine=dfa"]` = **8000** (value in the script today).
  Observed today, whole corpus: `refused=41507 refused_doc=41507 refused_undoc=0 agree=69410 keys=110917` (`AXES="--engine=dfa" SKIP_ORACLE=1 bash tests/axes/run_axes.sh`, 333 s axis wall). The script's own `--engine=dfa` floor (8000) is far below it.

## witnesses.tsv (7,783 rows)

For each sabotage row S122, S123, S124, S125, S127, S129, S130, S131, S132,
S140 (`tests/mech/sabotages/S<n>_*.sh`): the pattern blocks of its
`SAB_HARNESS_TARGET` (a file, or a directory walked for `*.rxt`), because these
ten rows carry NO `SAB_REACH` field (they are detected by the harness arm and
the `lookaround`/`laexpand` arms, not by a REACH command: `grep -c SAB_REACH`
over the ten files = 0). Columns: `sab_row harness_target suites file line
pattern_esc rxt_flags rxt_encoding rxt_engine_col rx_engine refusal_text`;
`suites` is the row's `SAB_SUITES`; `rx_engine` is today's default-engine
compile of the block (the block's own `-i`/`-e utf8`, no other flag). Rows per
sabotage row: S122 28, S123/S124/S125/S129/S130 1,537 each (the whole
`tests/lookaround` directory), S127 23, S131 10, S132 28, S140 9. Pattern
text and flags only: no plant code, no SAB_BEFORE/SAB_AFTER text.
Command: `python3 -I gen/coll2.py OUTDIR`. Not enumerated: the `laexpand` arm's
8,260 generated cells (`tests/lookaround/run_expansion_diff.sh` builds them at
run time) and `run_lookaround_diff.sh`'s own §1/§2 inline patterns.

## island.tsv (3 rows)

`tests/core/run_core_tests.sh`'s R10 island legs (Unicode `\b` beside a
lookaround), compiled at today's default build with the legs' argv minus the
lever words (leg a, and leg b's pattern at the default; leg b itself adds
`-fno-long-lookaround-dfa`, a lever flag, not compiled; leg c is the
product-free control). Columns: `leg pattern_esc flags rc rx_engine rx_dfa_scan
output_text note` (`output_text` = stderr). Command: `python3 -I gen/coll2.py OUTDIR`.
The `--emit-ir` / `--engine=dfa` island rows at `run_core_tests.sh` :715 and :720
(`rf2_chk`) are not legs of the R10 island section and are not included.

## gen/

`tuples.py`, `coll2.py`, `cls.py`: the generators above, as run (their path
constants are this lane's worktree and `/var/tmp/pcrec-pcrec/scratch/u3s0aprep`;
`tuples.py` imports `scripts/emit_sweep.py` for its enumeration and escaping,
which reads no `src/`).
