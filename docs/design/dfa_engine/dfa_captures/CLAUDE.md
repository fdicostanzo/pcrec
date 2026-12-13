# docs/design/dfa_engine/dfa_captures/ — census instruments for dfa_captures_research.md

Compile-side COUNTS only (no subject matched, nothing timed), lane `dfacap`
2026-11-12. Reads pcrec-bench read-only; writes nothing outside where its
stdout is redirected. Never built or run by `make`.

## Files

- `census.py` — population (tests/**/*.rxt via `pcrec --list-source`, plus
  pcrec-bench patterns) and two compiles per capture-forced row: the shipped
  default and `--no-captures`, reading `--emit-facts` stamps. Output TSV on stdout.
- `classify.py` — the cause split (memo §3.1) over census.py's TSV; output
  committed as `classify_out.txt`.
- `shape.py` — TEXT-heuristic shape counts over the captures-only rows (memo
  §3.2); output `shape_out.txt`.
- `capture_forced.tsv` — the 1,557 capture-forced rows of the 2026-11-12 run
  (commit 61dffa16a) with their `--no-captures` answers. The full census TSV
  (5,769 rows) is not committed; regenerate it with census.py.
- `eval_pcensus.py` — lane tdfaeval (2026-12-12): census.py's population and compiles, parallel (J workers).
- `eval_census.py` — per captures-only pattern, the spike's anchored finish machine: fixed-offset class, Moore split cost, per-iteration ops, scan-shaped states; output `eval_census_out.tsv`.
- `eval_sum.py` — summary of eval_census output; output `eval_sum_out.txt`.
- `eval_proto.py` — PROTOTYPE of the shared-sentinel tagged finish (Moore form, top-range tag states) differenced against libpcre2; outputs `eval_proto_cases.txt`, `eval_proto_rows.txt` (input `eval_proto_rows_input.tsv`), controls `eval_proto_sabotage.txt`.
- `eval_stopcount.py` — which machines of today's `--no-captures` artifacts emit `is_stop`; output `eval_stopcount_out.txt`.
- `fixcap_fact.py` — lane fixcap (2026-12-12): a MODEL of the per-group fixed-offset fact over the capspike AST, and its libpcre2 oracle check; outputs `fixcap_census_out.tsv`, `fixcap_summary.txt` (with the residual layers, R3-R5); rev 2 (lane fixcap2, r228): parser-read spellings, per-node caseless bit, PCRE2-loop and anchored oracle loops, per-arm mutants (`PROTO_SAB`).
- `fixcap_pred.py` — lane fixcap, rulings R6/R7: the predicate-shaped population (E-JSONL rows with added field captures, predblow1/predgraph2 families), pcrec's and the spike's untagged state/cell counts; output `fixcap_pred_out.txt`.
- `fixcap_hand.tsv` — the fact worked by hand for the captures-only rows the capspike parser cannot read (read by fixcap_fact.py); re-derived from the design's 2.1 text in canonical spelling (lane fixcap2, r228 E1/E3).
- `fixcap_selftest.tsv` — lane fixcap2 (r228 E2/E3): the model's regression rows (`fixcap_fact.py selftest`, 0 FAIL required).
- `fixcap_witness.tsv` — lane fixcap2 (r228 E7): one libpcre2 witness per `tracked` reason (`fixcap_fact.py witness`).
- `fixcap_regimes.py` — lane fixcap2 (r228 M3): per-regime populations of the admitted set (empty-matching, unbounded, anchored, prefilter today).
- `fixcap_gatearm_out.tsv` — lane fixcap2 (r228 S3): the manifest's identity-gate arm, the census rows re-walked at the gate's default options (`fixcap_fact.py gatearm`).
