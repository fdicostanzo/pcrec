# bugset3fix: the repairs of review r345 on lane/bugset3 (K255, K248)

## Summary

- **F1.** A line resolves from the real path of its directory only where that path leads to the directory
  (`usable_real`, src/parse/rxt_source.c); else the spelling stays. Both repros of the review build again.
- **F2, the class.** One cutter, shared/message_fit.{h,c}: a message that fits is `snprintf`'s; one that does not gives up
  its advice, then the middle of its longest quoted texts, never its own words, a line number, a digest or half a character.
- **F3.** `pcrec_code_segments` places all blocks in segment order; the emitter and the listing both read it.
- **F4.** Each of the six plants turns a test red; rows S5372 to S5377.
- **F5.** The advice goes first. The code, cli and rxtsource rows match file names where a long temp root cuts the path.
- **F6.** match_api.md §11.9¶4b (when `#line` is absolute), limits.md §3.5¶5 (how a message is cut), cli.md §1.1.2¶1a,
  rxt_format.md (the `lib` row, §1.1.1¶2).

Places that put a path or a caller's value into the 256-byte message, all through the cutter now:

| file | what |
|---|---|
| src/parse/rxt_source.c | `rxt_fail` (every refusal of the reader: no readable file, dup, pin mismatch, does not parse, cycles), `lib_unread` |
| src/core/ksrc.c | `ks_fail`, `pcrec_ks_unread` |
| src/core/ks_measures.c, src/core/measures.c | `mfail`, `meas_fail` |
| src/parse/rxt_find.c, src/parse/ks_analysis.c, src/dump/findings_dump.c | `find_fail` and the include cycle; the size refusal; two refusals |
| src/core/compile.c, src/parse/ext.c | `pcrec_ctx_fail`, the `code-header` refusal; `pcrec_ext_msgf`, so every REFUSE, the code gate of mod_code.c included |
| src/parse/enabled.c | three refusals that quote a caller's module or language |
| src/parse/mod_backrefs.c, src/parse/mod_recursion.c | names went through buffers of 32 to 160 bytes first; now the arena |

Not through it: the kit's own texts (memfn/src/targets.c, memfn/src/options.c) and src/gen/memfn_targets.c, which passes them
on (what is wrong comes first there; the kit's files are not mine); cli/ (its buffer holds 8,192 bytes); copies of a finished message.

## Decisions

- **A quoted refusal is cut word by word** (`PCREC_MESSAGE_SAID`). My first form cut the middle of the whole quoted text, and
  "does not parse: ..." lost the inner "names no readable file"; the new test of a linked library's missing `include` found it.
- src/core/ksrc.c may now use a second leaf of shared/. The dependency rule (S989) says so in its check, the header, the
  notes and measure_sets.md §9.2; `pcrec-measure` would link shared/message_fit.c too.
- `codepos` counts bytes read; the spaces moved to a trace of their own, `codepad`. S5355 reaches that one.
- S5339 and S5357 are re-aimed at the new code; S5357 now plants the cutter, which also covers the "'x' dup" plant.
- S5376 (F1) has no witness when the tests run as root: the cli rows need a directory that refuses.

## Checks run

| check | result |
|---|---|
| strict, core, cli, code, rxtsource, callouts, resource, parse, knowledge, findings, reject, registry, gentimeout | green |
| cli, code, rxtsource, callouts under a 63-byte PCREC_TMPDIR (TMPDIR alone is overridden by scripts/tmpdir.sh) | green |
| scripts/emit_sweep.py against 692a9f076 | 0 movers in every stream, stderr included (8,341 patterns, 504 files) |
| cloud population, plan, doc and summary lints, spec history, anchors, reach arms | green |
| sabotage S5372, S5373, S5374, S5375, S5376, S5377, S5339, S5357 at ec40675cb | each DETECTED |
| sabotage S5355 at 0aeace11b | DETECTED |

Alternating blocks and calls, M instructions at n = 1,000 / 2,000 / 4,000:

| | 692a9f076 | now |
|---|---|---|
| `--list-callouts` | 1,737 / 3,881 / 9,434 | 1,557 / 3,153 / 6,487 |
| compile | 1,523 / 3,085 / 6,349 | the same |
| listing less compile | 214 / 797 / 3,084 | 34 / 68 / 137 |

The listing's text is the same byte for byte at all three sizes. The growth test (tests/resource, Section 1f) counts bytes read, compile and
listing: 9,864 and 19,864 for 500 and 1,000 blocks. It is red on the build of 692a9f076 (the listing places its blocks
uncounted) and on a build that takes the blocks in site order (1.0 M and 4.1 M).

## State at handoff

Branch lane/bugset3, committed, not merged. Not run: the full suite, asan and ubsan, make alloc, macOS.
The abi number is untouched; no emitted byte moves.
