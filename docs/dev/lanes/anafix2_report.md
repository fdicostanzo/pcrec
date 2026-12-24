# Lane anafix2: the fixes of review r317 on the analyzer (K230's class, K231)

## Summary

Every form of `pcrec-analyze` that ends rc 0 and writes a bundle now writes one the compiler loads, or `--help`
names the case. A part names its whole file, so `--shard` and `--merge` need no digest from the user. The merged
encoding class no longer depends on the order of the parts. A table of forms joins the two programs.

Two things main should look at:

- The part format changed. A part's `bytes` is now the file's size, not the part's own, and a part carries the
  file's `sha256`. Parts counted by an older analyzer are refused with "count the part again".
- Shards do not make a `freq` count faster, before this change or after it: the digest is most of a scan
  (32 MB: whole scan 0.13 s, one shard of four 0.15 s, 0.02 s without the digest, and the old way needed a
  separate digest run of the same length). So the guide does not present shards; `--help` and the spec do.

## What was built

| finding | what |
|---|---|
| F1 | Each part carries the file's `bytes` and `sha256`, and `--shard K/N` on its `analyzer` line. `--merge` takes them when all parts agree and refuses otherwise. It also checks that each kind's joined counts cover the file once, so a missing shard, one given twice, or a part of another file is refused. `--bytes` and `--sha256` are only compared with the parts |
| F2, K231 | The class is a number, combined by taking the larger. `combine_encoding`, which handed back its argument's pointer, is gone |
| F3 | The name rule moved from `src/core/ksrc.c` to `shared/ks_name.h`, inline, read by both programs. Provenance rules are one function, `fields_refused`, used by the scan and the merge |
| F4 | Guide: what the built-in table models, `-e utf8` has no built-in table, the two scans with a catch, the name rule |
| F5, F6 | "missing value for --x"; an unknown single-dash option is refused; rc stays 2. A read error names the file |
| F7 | `tests/findings/analyzer_forms.py`, run by section 16: 39 forms that load, 5 named exceptions, 54 refusals, 12 names. The compiler runs under `-e byte` and `-e utf8`; the counts are pinned. Each analyzer run is repeated in a build under ASan and UBSan |
| F8 | The usage example has its `mkdir`; the empty input and the size limit are named in the usage text |

Also fixed, found on the way:

- A shard that lay wholly inside one UTF-8 character refused a valid file under `--scan cpfreq`, and a stray
  continuation byte at offset 0 was lost by the shards, so the merge said `ascii`. Both ends of a shard now come
  from one function (`cp_cut`).
- A bundle cut short by a full disk ended rc 0; it ends rc 2.

`ksrc.c` may call nothing outside libc, so the shared rule is a header with no `.c`;
`tests/core/ksrc_deps_check.sh` admits that one leaf.

## K231 witness

`k231.sh` on the unfixed merge under `-fsanitize=address` at `-O0` and `-O2`: `stack-use-after-scope`, `strncpy`
in `cmd_merge`, `analyze/main.c:293` of 97cea3613, in all six runs (a mixed file of two kinds in both orders, the
per-scan union in both orders). At `-O1` ASan reports nothing and the wrong classes show in the output. After the
fix: no report, the same class in both orders. 400 random files cut in 1 to 8 parts and joined in random order:
355 equal the whole file's scan byte for byte, and for the other 45 (not UTF-8, `cpfreq` asked) both the whole
scan and a shard refuse.

## Closing text (main places it)

K230: FIXED 2026-12-23 (lanes anafix, anafix2; S5241, S5248, S5249). The default scan is `freq`. Every form that
ends rc 0 and writes a bundle writes one that `pcrec --analysis` loads, or `--help` names the case (a `bigram`
block, nothing counted, over the size limits). Parts carry the file's size and digest; names and values the
compiler refuses are refused by the analyzer. Witness: tests/findings/analyzer_forms.py (section 16).

K231: FIXED 2026-12-23 (lane anafix2; S5247, S5250). The class is held by value and the largest wins, in any
order. Witness: the merge rows of tests/findings/analyzer_forms.py, each also run under ASan and UBSan.

## Checks run

Green on the box: `make strict`; `test-findings`, `test-core`, `test-knowledge`, `test-cli`, `test-registry`,
`test-codegen`, `test-doc-lint`, `test-spec-history`, `test-claudemd-size`, `test-cloud-population`;
`m6read_check_sab_anchors.py`, `check_sab_reach_arms.py --selftest`. Logs: /var/tmp/pcrec-pcrec/scratch/anafix2/.

Sabotage rows, each run once from a commit, reach ok, DETECTED: S5247 (10 checks fail), S5248 (24), S5249,
S5250 (58), and S5241 again (20). S5250 plants K231's class, a pointer to a stack block that has ended.
The cloud mech shard table was regenerated for the four new rows.

The old analyzer run through the new table fails every merge row and nearly every refusal row.

## STATE AT HANDOFF

Committed on lane/anafix2, main merged at 3be067f21. Rulings file: no entries.

- OWED, box queue: `300-anafix2-emitsweep`, the compare of emitted C over the corpus against main 3be067f21, default
  options (0 movers wanted). Log `emit-sweep.log` in the scratch directory; green prints `STEP-OK emit-sweep`. The
  compiler's only changes are where the name rule lives and two comments. It reads this worktree: keep it until then.
- OWED, cloud, at the branch head: `test`, `asan`, `ubsan`, `mechrows` (S5241, S5247 to S5250), name `anafix2`.
- The sanitizer suites do not run tests/findings; the ASan and UBSan runs of the analyzer are inside section 16.

Not fixed, for main (no numbers from this lane):

- `--scan ''` and `--scan ,` still write a bundle with no block, which loads and does nothing (r317 F8, NOTED).
- `--merge` drops `license-note` and `attribution` if someone wrote them into a part by hand; the analyzer never
  writes them.
