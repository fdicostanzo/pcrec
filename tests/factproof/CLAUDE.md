# tests/factproof/ — the facts pcrec states, proved for every text

[FACT-PROOF]. Method: `docs/dev/devmethods/intersection_in_tests.md` section 1. Mech arm `factproof`.

## Files

- `fact_proof.py` — the claims (one writer a kind, its false twin from the same writer), the proof, the shortest text of a WRONG
  and its judge (libpcre2, else python). Its header says what it cannot judge.
- `floors.tsv` — floors by kind, for the twins and for the shared set; the known reasons a pattern is not asked. `--pin` prints it.
- `run_fact_proof.sh` — `make test-factproof`. `ONLY=tests/shown/ JOBS=2` runs a part (no floors). Trailer `checks passed:` / `checks failed:`.

## Editing here

- A new fact with a value a filter can say gets a writer, a claim, a floor and a planted bug in the same change.
- A WRONG is a finding about `src/facts/` until its judge line says the claim is written wrongly; never lower a floor to pass one.
