# Lane shown6: the hunt's give-up patterns and the newly shown patterns are tests

## Summary

Tests only; `src/` untouched. No pattern answers wrongly on this build.

- `tests/rungselect/k276_lazy_trail.gen.py`: 11 more of lane hunt2's patterns (the list `MORE`); `.rxt` regenerated
  (existing lines unchanged).
- `tests/vm/need_check.py`: new `FIXED_SWITCHED` list, the three witnesses that gave up only under switches
  (`--unroll=1`, twice; `--no-captures --unroll=1`, once; `--engine=vm` is the check's own). No arm held them before.
- `tests/shown/recent_shapes.gen.py` / `.rxt`: 8 patterns, byte and utf8: `(?:^|x)\p{Lu}{1,34}\p{N}*,`, `<(\w+)>`,
  `"[^"]*"`, `(\w+)=(\w+)`, `(\1.*|\w){3,}+`, `((\2.|\w){3,}+)`, the recursion pattern, `(ab){3,7}`.
  Expectations are libpcre2 10.46's; `p2probe` never JIT-compiles, so U33 does not reach them.

## Notes

- `\w{2,3}((?:((?:\3))|(\w(?1)))+)[^a](?:\2)` matches no text: group 3 recurses into the group that needs group 3.
  An exhaustive search of `{a,b,!}` up to length 10 found none. Its rows are no-match only.
- Skipped, the suite already holds the whole pattern: `(?:\s+(\w+)=(["']?)\w+\2)*`, `(?:(k??)\1(?:|c)){0,3}b+\1`
  (possessify/refempty), `(?m)^a+b` (possessify), `$|a`, `(a)(b)?(c)?` (findall/global), `foo\d+`
  (shown/literals_alt), `(?>a+?)`, `(?:a|aa)++b` (atomic_groups), `(?=(a+)b)a+b` (lookaround), `a?b?c` (mrl),
  `(?:a+|\b)+x` (possessify/composition_d27), `((?!a)z)` (lookaround/d27).
- `scripts/mentioned_patterns.py` over the session since 2026-12-27 21:00: `(ab){3,7}` added; `{1,2}`, `{0,1}`,
  `\1*` are fragments, not patterns, and are left.

## Checks run

- harness on the two corpora: 622 passed, 0 failed.
- `run_subject_ceiling.sh` (ceiling and need checks): 2 passed, 0 failed.
- `run_axes.sh` `--engine=dfa`: 0 mismatches, 0 undocumented refusals; floor FAIL lines are file-subset noise.
- `regen_pins.py --note shown6`: lost=0, problems=0. `check_admitted.py`: PASS. `make` test-rxtsource,
  test-startset, test-plan-lint, strict, test-claudemd-size, test-spec-history: all exit 0.

## State at handoff

Committed on `lane/shown6`. Nothing owed. Rulings file: no entries. Logs: `/var/tmp/pcrec-pcrec/scratch/shown6/`.
