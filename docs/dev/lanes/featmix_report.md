# Lane featmix: a shared set of patterns that mix the features, and the facts proved ([FEATURE-MIX], [FACT-PROOF])

2026-12-31, opus. Branch lane/featmix from 08efc6f6a. Two commits, each able to land alone: 914801cc9 (unit 1), dcfb1dd74 (unit 2);
this report is a third. Tests and scripts only: nothing under src/, cli/, lib/ or memfn/.

## Summary

- One set of 94 real-looking patterns now mixes the features; 61 hold the operator `&`. libpcre2 gave every answer. pcrec
  answered all 380 cases as libpcre2 does.
- The sweep that compares two compilers read `&` as a plain character until today. It now compiles such a row with the operator.
- A new check runs each reader of the set and is red when a kind of pattern no longer reaches it.
- Another new check proves what pcrec states about patterns, for every text: 11,799 statements on 2,508 patterns, none wrong,
  in 26 seconds. It catches the two fact bugs that three older suites miss.
- No wrong answer and no wrong fact was found in the compiler.

## The shared set

`tests/mixed/mixed_set.py` holds the rows (name, pattern, options, texts); five `.rxt` files are generated from it. libpcre2 10.46 has
no `&`, so each filter runs as a callout that asks libpcre2 about the captured text. pcrec is asked for no answer. The 23 patterns
of the paper are the start; added are window, landmark and from-the-end searches, fixed and moving groups, one-byte and longer
lookarounds, `^` walkers, counted repeats, `(*UCP)`, utf8 and patterns that never match. Three rows are refused by pcrec and are
held as refusals at their offset. There are 34 kinds, computed from the pattern's text and from pcrec's own listing.

A `.rxt` block cannot say `--engine=dfa`: rows with that option run on the VM in the corpus and on the DFA under that axis.

## Its readers

| reader | rows | dropped, and why |
|---|---|---|
| the corpus run | 94 | none |
| the axes sweep, `--engine=dfa` | 92 | `balanced`, `double-letter`: pcrec refuses recursion and a backreference there |
| `emit_sweep.py` | 94 | its facts stream asks for utf8 too and drops three, printed: two are too large there, one is refused |
| the list (`mixed_set.py --list KIND..`) | 94 | none |

- `floors.tsv` holds each kind for each reader, with and without `&`; red at 0 and under the floor.
- `emit_sweep.py`: a row whose `features` line names a module that `all` leaves out is compiled with its own line. 83 of 9,727 corpus
  rows are such rows. Where one side does not know the module, the row falls back to `all`, and a log line says so.
- Still reading `&` as a character: tools that build their own `--features all` command, the D3 census (`tests/memfn/d3_floor.tsv`) among them.

## The fact proof

`tests/factproof/fact_proof.py` puts each stated fact as a filter and asks whether `A&~CLAIM` can match anything.

| fact | proved | wrong | too large | cannot be said |
|---|---|---|---|---|
| a needed byte | 3,695 | 0 | 0 | 324 |
| its distance | 2,722 | 0 | 2 | 599 |
| a needed run | 905 | 0 | 0 | 180 |
| the length | 2,044 | 0 | 2 | 926 |
| first bytes | 1,996 | 0 | 0 | 988 |
| places of groups | 437 | 0 | 0 | 196 |

- Population: 8,788 patterns. 2,508 have a statement that was answered, 46 of them from the shared set. The others are counted by reason; the largest
  are a lookaround or `\b` (2,954), a VM construct (823) and patterns pcrec itself refuses (609).
- "Cannot be said" is mostly utf8, where facts count bytes and a filter counts characters.
- Each proved statement is also asked in a false form. If the false forms stop being caught, the check is red.
- What it cannot judge (its header says so): the proof is made by pcrec's own parser and DFA builder, so a bug there can answer
  its own question; a fact that is true but weak; the statement that a group is never set.

## Planted bugs

Each was put into a scratch copy, built, and the new check run on it. All eight are caught by the message meant for them.

| row | bug | what the check says |
|---|---|---|
| S6050 | the sweep reads `&` as a character | names the rows "compiled with `&` as a plain character" |
| S6051 | the only `\G` beside `&` loses its `\G` | "0 rows of kind from-start-G with `&`, floor 1", each reader |
| S6052 | the corpus run leaves the set out | "the ordinary run leaves out filters.rxt .." |
| S6053 | an axis option never arrives | "0 rows dropped, not the ones pcrec refuses" |
| S6054 | distance one short for repeats up to 6 or 7 | 4 WRONG, `a{3,6}b` by `aaaaaab` among them |
| S6055 | shortest length 10 where it is 9 | 13 WRONG, `true=true\|false=false` by `true=true` among them |
| S6056 | a claim that says too much | WRONG lines ending "the claim is written wrongly" |
| S6057 | a claim that says too little | "twin distance, reads some: 893, floor 2638" |

S6051 and S6056 first ended my checks with a crash instead of a verdict (a stale set; libpcre2 giving up on one pattern). Both are
closed and the plants were run again. S6050, S6052, S6053, S6055 and S6057 ran on earlier states of the same two commits; what changed after
is the pins, the crash fixes and how a WRONG line is made. The cloud's mechrows run takes all eight on the final commit.

## Run times

- `make test-mixed`: about 13 s at 4 jobs. `make test-factproof`: 26 s at 4 jobs, 99 s at one job; the two outputs are identical.

## Tests

All on the box today, at 4 jobs, except where said.

- On the final two commits: `run_mixed_tests.sh` 12 passed, 0 failed; `run_fact_proof.sh` 11,799 passed, 0 failed; `run_dfa_stamps.sh` 45
  passed, 0 failed; `scripts/tests/emit_sweep.py.test` 49 passed, 0 failed.
- Before the last pin: `make test-codegen` 22 of 23 scripts, the red one being `run_dfa_stamps.sh`, whose list of never-matching patterns
  lacked one of mine. I added it and ran that script again, not the whole suite.
- `make test-rxtsource` 348 passed, 0 failed; the admitted population 0 failures; `test-ci-shards`, `test-cloud-population`,
  `test-claudemd-size` and `test-doc-lint` green; every sabotage row's probe reads REACHED.
- `run_axes.sh` with `--engine=dfa` and `--engine=vm` on the five files: 0 mismatches, 0 undocumented refusals. The script ends FAILED on such a
  part of the corpus, because its floors on refusals (4,000 and 8,640) are for the whole of it.
- Not run on the box: the whole `make test`, the whole axes sweep, the sabotage matrix itself. The cloud has them.

## For the landing

- Pins moved by the new corpus files, in the first commit: the rxtsource counts, three start-set manifests, the D3 census, the
  list of never-matching patterns in `run_dfa_stamps.sh`. One accepted loss, named in the commit: D3 utf8/c-vm failed compiles
  539 to 540, which is `ucp-boundary-and`, refused by design under `--engine=vm`.
- In `d3_floor.tsv` the older [RE-READ] marks on the two default cells (from U4d-iv) are not mine and still stand.
- `cloud_mech_shards.tsv` is regenerated in both commits: on a conflict, run `make cloud-reweight KIND=mech` again.
- `docs/summary/testing.md` reads as drifted, because `docs/testing.md` and the matrix runner changed. Its text is still right.
- Main's to change: the two plan rows; a few patterns to the bench by its inbox.
- main has moved past the branch point (lane growth). Not merged here.

## STATE AT HANDOFF

- Last rulings entry applied: R-L of `featmix_rulings.md`. My last box run ended at 14:52, before the window of R-1.
- OWED: none on the box.
- Six empty or small temporary directories of one `run_axes.sh` trial with KEEP=1 stand in the temp root (`tmp.HNtguQ5uTs`, `tmp.GIjTgZQuiZ`,
  `tmp.L0ATumqx8L`, `tmp.ZgjK9P3d4q`, `tmp.kI2ZpUCm8y`, `pcrec-axes.xn2Kn9`); not needed, left to `scratchprune`.
- Cloud, owner main, dispatched on b44206d6f and not waited for; only this section changed after it. From
  `git ls-remote origin 'refs/heads/cloud/*/*/featmix*'`:

      b44206d6f6148d62ed6d733d6062d5b855bdb352 refs/heads/cloud/main/axes/featmix
      b44206d6f6148d62ed6d733d6062d5b855bdb352 refs/heads/cloud/main/mechrows/featmix-rows.rows.S6050_S6051_S6052_S6053_S6054_S6055_S6056_S6057
      b44206d6f6148d62ed6d733d6062d5b855bdb352 refs/heads/cloud/main/test/featmix
