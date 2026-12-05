# srfix report

## Premise test
`python3 tests/core/start_readers_check.py` on the unmodified branch (6a39ef3ca) printed the FAIL: `dfa_seeded_entry_can_be_dead` reads a start state directly and is not in the census.

## Fix
No src change (emitted C byte-identical by construction). The function reads `rd->s0` twice, which no accessor answers (the accessors cover the column, not s0), and reads the column through `pcrec_dfa_seed_rows` + `pcrec_dfa_seed_of`. Added census row to tests/core/start_readers.tsv: role EMPTY (it proves "dead entry"), READS `s0 +pcrec_dfa_seed_rows +pcrec_dfa_seed_of`. No new role needed.

## Siblings
Diff of src vs main 08621a211: the only new direct start reads are in `dfa_seeded_entry_can_be_dead` (fixed) and `dfa_prime_of` / `prime_pool_emit` (already census rows). Count of other unrowed readers: 0 (the checker passes: 47 functions).

## Gates
make, make strict, make test-core, make test-codegen, make test-lookaround: all green locally (log in scratch/srfix/gates.log, no make Error lines).

## Cloud runs
land1204b-test2 on the committed HEAD pushed 5e56f644f as cloud/main/test/land1204b-test2 (ls-remote confirmed); verdict via queuewatch.

## STATE AT HANDOFF
Branch lane/srfix, one commit (census row + report). Last ruling applied: none (rulings file empty).
OWED: none
