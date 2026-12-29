# stackd27: five branches in one landing stack

2026-12-27, lane stackd27 (sonnet), branch `lane/stackd27`, off main 139e7c06b. Nothing merged to main, nothing pushed.

## Summary

- Merged in order: `lane/landu1` (ad4864a50), `lane/caprepc` (29584a28a), `lane/k266` (a0fb28b59), `lane/shown4` (a560c9b2e), `lane/mactools` (9d3eb761d).
  No conflict in `src/`, `lib/`, `cli/` or `memfn/src`. Conflicts were in append-only documents (both sides kept), generated pin files (one side taken, then
  regenerated) and `tests/lib/p2gen.py` (the `nap` and `orc` lines, both kept at the merge, then R-1 B-2 removed `nap`).
- Known issues: K265 and K266 are FIXED in their branches' form, K267 to K270 FIXED in mactools' form; K271, K272 stay OPEN as main had them.
- R-1 done, one commit each: A-1 (`run_g2.sh` shows the SIMD units' skips; 0 checks prints SKIP), B-2 (`orc` only; `nap` and probe letter `a` deleted;
  three `(?J)` blocks of `refempty.rxt` carry `oracle none U32`; `twoways.rxt` regenerates unchanged in its answers), B-1 (`mentioned_patterns.py`),
  A-3 and B-4 one sentence each (B-4 is in the B-2 commit).
- K266's three `known_fail` loops are now `tests/shown/k266_empty_ways.{gen.py,rxt}`, 86 cases pass; `known_fail` holds two files, both still failing as expected.
- Regenerated once: corpus pins (`regen_pins.py`, 0 LOST), mech shard table (120 shards, setup 70, `--measured measured_mech.tsv`; without `--measured`
  it drops every weight), `FILEPIN` and `ABASEPIN` = 47fb6c8ef (the k266 merge, the stack's last commit that moves `src/`), four ledger lines added (the kit's branch wrote its own).
- Review r404 (K266) arrived while the checks ran. Its ruling gives F1, F2, F3, F5 and its "Patterns for the suite" to lane k266c ON TOP of this stack
  (R-2): nothing of it is applied here.

## Decisions

- The moved K266 loops went to `tests/shown`, as `known_fail/CLAUDE.md` said they would.
- `mentioned_patterns.py`: fences tagged as a code language (sh, c, python, diff, json, make) are skipped; untagged and text fences are read line by line.
  Its misses over the corpus patterns of at most 90 characters: before 549 of 6956 (486 with a metacharacter), after 127 (64). What is left is mostly text
  no heuristic can tell from prose (`(`, `.`, `*a`, unbalanced refusal rows).
- `run_g2.sh`: a unit that ran 0 checks is not counted in `checks passed`. On x86-64 nothing changes. `memfn/tests` is the kit's: main tells the kit.
- `d3_floor.tsv` was re-pinned by `regen_pins.py`; its four hand notes stay marked `[RE-READ]` (they were marked before this stack).
- `summary_lint.py --drift`: 5 summaries drift on the stack, the same 5 as on main today. The stack adds `tests/ci/cloud_kinds.tsv` to `testing.md`'s list
  (caprepc changed the `mech` recipe's waves and setup, which no sentence of that summary states). Not re-verified, not bumped.
- `capture_repairs.md`: its two "acceptance OPEN" sentences now say accepted, D245.

## Shown patterns that no test holds (R-1 B-1; main's transcript c05f4dea, against this branch; NOT added, a later lane does)

22 pieces, date first mentioned in brackets where not 12-27. Several are fragments, not whole patterns.

`/(\w)\1/` (12-25), `(a)&a` (12-25; held by tests/bool_ops_d27, see tests/shown/CLAUDE.md), `(?>…)` (12-25, a placeholder), `\1` (12-25, refused: no group),
`^\w+`, `(?:^|,)foo`, `(?:^|\W)foo`, `(?:b+|(?m:^))((?i:k)*+)\1`, `1*(?:a)?+1`, `1*`, `((?:a|\1*)b)`, `(a|\1?)x`, `(|^){0}b`, `(^){0}b`, `(?:a|^){0}b`,
`(|.*?k){0}b`, `<(\w*)>.*</\1>`, `(?<=ab)c|^d`, `t[a-z]+\d`, `.*=\d`, `q[^;]*;`, `foo(bar)+` (one of the tool's own selftest forms, if main wrote it as an example).

## Checks run

All local, `PCREC_BOXLOCK=0`, nice 19, on 50b11392f/9880770cd.

| check | result |
|---|---|
| `make strict` | clean |
| `test-codegen`, `test-possessify`, `test-registry`, `test-rxtsource`, `test-compound`, `test-plan-lint`, `test-doc-lint` | one `make -k` run, rc 0, no `*** [..test-` line; rxtsource 348/0 over 397 files, 9112 blocks; possessify sweep 4314/0; registry 236/0, PC-3 219/0 |
| `tests/captures/run_span_store.sh` | 5 passed, 0 failed, 0 skipped |
| `tests/known_fail/run_known_fail.sh` | 2 still failing, 0 passing |
| `run_recursion_identity.sh`, whole (at 50b11392f) | 15 passed, 0 failed |
| `tests/shown/k266_empty_ways.rxt` | 86 passed, 0 failed |
| `check_admitted.py` | 7031 patterns x 2 arms, 103 admitted (manifest 103), 0 failures |
| `cloud_population.sh`, `check_sab_reach_arms.py --selftest`, `m6read_check_sab_anchors.py` | green |
| `mentioned_patterns.py --selftest` | PASS |
| every `tests/shown/*.gen.py`, `refempty`, `twoways` | regenerate their `.rxt` from libpcre2 10.46 |

No whole `make test`, no cloud run, no `run_g2.sh` (its change was read and `bash -n`'d only), no Mac.

## State at handoff

- Rulings applied: R-2 (R-1 done in full; r404's fixes are lane k266c's).
- Owed by this lane: nothing. Owed to the landing: the cloud runs (main dispatches), lane k266c.
- Main moved while the stack was built (r404 and r406 filed, journal, K273): the landing merges main again; expect `known_issues.md` and the ledger.
