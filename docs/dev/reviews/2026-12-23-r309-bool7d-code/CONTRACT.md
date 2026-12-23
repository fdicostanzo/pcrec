# CRITIC CONTRACT: bool7d (r309)

## Findings

### CONTRACT-1 CONFIRMED: the reworded `--warn-emit-bytes` note is false on every start-anchored DFA artifact, with the package off too (severity: doc/user text; effort: one line + the spec sentence; blast radius: stderr only; src/core/compile.c, the `emit_tot > defo.warn_emit_bytes` block; docs/spec/limits.md 8.7¶2)

The note now says "Most of it is DFA tables" for every artifact with `fit.chosen == ENGM_DFA`. The computed-goto attempt machine (a `^` first) is DFA too, and it is CODE. The note's own figures contradict its sentence.

| pattern (`--features all`, no `&`, no other option) | bytes | of code | code share |
|---|---|---|---|
| `^a{1500}` (written as 1,500 letters) | 376,253 | 261,425 | 69% |
| `^(?:(?:a|b)*a(?:a|b){10}c)|^x` | 574,666 | 351,023 | 61% |
| `^(?:(?:a|b)*a(?:a|b){9})|x`, `--engine=dfa` | 305,583 | 204,740 | 67% |

Expected (limits.md 8.7¶2): "The second sentence says what the size comes from." Table-machine artifacts (300-word alternation: 532,003 / 17,009) are described rightly. Second, smaller point: a user without the package is told about "'&' filters", where `&` is an ordinary character for them.
Smallest fix: "Most of it is the DFA, which grows with ...", true of both forms (or choose on `emit_code * 2 > emit_tot`); name '&' only when `cx.span`. Sibling sites: 1 emitter, 1 spec example, 1 spec sentence.
Pre-existing, for the record: BASE and SUBJECT both print the note once per ACCEPTED ATTEMPT, so the third row prints two lines, the first with figures of an artifact that is not shipped (322,774); 8.7¶1 says "one line".

### CONTRACT-2 CONFIRMED: with a Unicode `\b` in the pattern AND in a definition, the refusal names the definition's, against 7.13¶5 (severity: answer of a diagnostic / spec breach; effort: one predicate; blast radius: row 13's text; src/opt/select_engine.c `sr_island`, src/ir/nfa.c:1405)

Input: caller `aaaa\b(?&two)(?:a&a)`, definition two `\bz`, `--features all,bool-ops --ucp -e utf8`.
Observed: `definition 'two' (wbboth.rxt:6): '&' beside a word boundary ... (pattern offset 0)`.
Expected (pattern_language.md 7.13¶5): "Where the pattern and a definition each hold a construct that one row refuses, the message is about the pattern's", so offset 4 and no definition name.
Cause: `pcrec_island_needed` picks the leftmost `reg_at` over the whole tree, mixing offsets into two texts; `sr_island` then only looks up WHERE that node stands. Rows 9 and 10 pass a predicate to `pcrec_first_in_text`, which orders the pattern first; checked, they are right.
Fix: give `sr_island` the same predicate (a context node with an interval above `onebyte_max`) through `pcrec_first_in_text`. Siblings: 1 (`sr_option` also looks up a chosen node, but `cx->span` can only be the pattern's there, since a called definition with an `&` is refused by row 4). No test has both places for row 13 (`own_first` is row 9, `both_nested` row 3).

### CONTRACT-3 CONFIRMED: a called group over the splice budget is refused as "needs the VM engine", which is false, with no way out, and no spec page lists the limit (severity: useless/untrue message, goal 4; effort: small; blast radius: one message + one row of limits.md 3.3.3¶3; src/opt/select_engine.c row 10, `PCREC_MAX_SPLICE_NODES` 512 / `PCREC_MAX_SPLICE_TOTAL` 8,192 in limits.def)

| pattern, `--no-captures` | result |
|---|---|
| `(ab)(?1)(?:a&a)` | builds, dfa |
| `([ab]...[ab])(?1)(?:a&a)`, 510 written copies | builds, dfa |
| the same, 511 copies | `(?1) needs the VM engine, which cannot run '&'` (offset 2046) |
| the 511 written out where it is called | builds, dfa |
| `([ab]{511})(?1)(?:a&a)` | builds, dfa |
| `((?:a|b){9}x)` + `(?1)` x 3,000 + `(?:a&a)` (the TOTAL cap) | the same false message |

`(?1)` does not need the VM: a size budget was crossed. This is a limit "that would send another pattern to the VM" (7.13¶6), but 7.13¶6 cites only limits.md 3.3, 3.9 and 8, 3.3.3¶3 has no row for it, and its offset is the call's, not the promised 0. Without an `&` the pattern silently takes the VM, so only here does the author meet the budget. `-fno-splice-calls` gives the same text for `(ab)(?1)(?:a&a)`.
Fix: for a non-recursive call add row 4's "; write the group out where it is called" (it works, line 4 of the table), and one row in 3.3.3¶3. Siblings in the same class: `-fno-long-lookaround-dfa` with `(?<=ab)(?:a&a)` says `(?<=...) needs the VM engine`, though it builds without the flag (documented in tuning.md 2.32¶4, so the text only).

### CONTRACT-4 CONFIRMED: the states message blames the `&` and advises on filters where neither is the cause (severity: useless message, goal 4; effort: wording; blast radius: one text; src/ir/dfa.c `refuse_table_states`, limits.md 3.3.3¶3, span_row.md "Size and limits")

`refuse_table_states` tests only `cx->span`, so every table overflow of a program holding any `&` reads "this '&' needs more than 32000 DFA states; shorten a counted repeat or use fewer filters":
- `(?:a&a)|.*a.{15}`: the `&` needs two states; the other alternative needs the 32,000. Without the `&` it ships on the VM.
- `(?:a&a)` followed by 100,000 written `b`s: no counted repeat, one filter, and neither advice applies.
- Caveat in the other direction: `^(?:(?:a|b)*a(?:a|b){12}&.*)|^` + 249 written bytes, with the goto and size limits raised, says "more than 8000", right by the table.
The design fixes the words, so this is a request to amend them: "this pattern needs more than N DFA states, and '&' has no other engine; shorten a repeat, use fewer filters, or match the part without '&' in a pattern of its own". Sibling sites: 1 text, 6 pinned lines in limits.tsv.

### CONTRACT-5 CONFIRMED: facts_listing.md contradicts what `--emit-facts` now prints for an `&` (severity: doc, D80; effort: one clause each; blast radius: docs only; docs/spec/facts_listing.md 4.1.2¶5, ¶5a)

`--features all,bool-ops --emit-facts --pattern '.*&..'` and `'a*&~(?:)'` print `nullable yes`, `empty_admits yes`, `reports_empty no`, `start_set nullable`.
The page says `reports_empty` is yes for "a nullable pattern or one whose `\K`...", and `empty_admits` yes "when some way of matching the empty string" exists. Neither pattern can match empty (7.13¶7 says so). U7d changed the fact (widths.c, facts.c's invariant now exempts `nbools`) and wrote it in src/facts/NOTES.md, not in the spec.
Fix: one sentence: with an `&`, `nullable`, `empty_admits` and `start_set` describe the left operand; `reports_empty` reads the filters.

### CONTRACT-6 CONFIRMED: pages that still say the overflow always falls back (severity: doc, minor; effort: two clauses)

- docs/spec/cli.md 1.13¶2: "Under `auto` ... that overflow is a selection outcome: the compile falls back to the VM". tuning.md 2.11¶3 and limits.md 3.3.4¶1 got the `&` exception, this sibling did not.
- `pcrec --help`, `--max-auto-dfa-elems`: "over budget there, the DFA attempt is abandoned and the compile falls back to the VM" (cli/main.c).
No other page found by grep over docs/spec, docs/guide, docs/pcre2_compliance.md and --help for `bool-ops`, `not built`, `unbuilt`, `falls back to the VM`.

### CONTRACT-7 CONFIRMED: a definition's refusal can lose its advice to the 256-byte message buffer (severity: minor; effort: small; lib/pcrec.h `pcrec_error.msg[256]`, src/opt/span.c `pcrec_span_refuse`)

A `.rxt` file at a 138-character absolute path, definition `(?i)a&b`: the text ends "...not supported yet; write it on ea (pattern offset 5)". The CLI prints the path twice, once before "target" and once inside the message. U7d put this prefix on five more texts; the inline-flag one is the longest (about 140 characters), so paths over roughly 90 characters cut it.
Fix: name the file inside the message only when it differs from the target's file, or put the prefix after the text. The buffer size is an older limit.

## PROBED-AND-HELD

**Limits.** Every cap below was driven with an `&`; expected text from limits.md 3.3.3¶3 and span_row.md.
- States, table: `.*&.*a.{15}` under 8 option sets (auto, dfa, both size-cap modes, utf8, goto raised, both subset budgets raised, lookaround deny), after a `(?<=x)`, before `(?=q)`, behind `^`, in `{3}`: always the documented text at offset 0.
- States behind `^`: the advice works. 10,000 -> raise -> 20,000 -> raise -> code bytes (6,249,924) -> raise both -> ships on the DFA.
- Entries under a raised goto limit: the text drops the raise advice, rightly (8,000 and 10,000).
- Subset elements: auto text, `--engine=dfa` text, and with the named options raised `(?:a&a)` x 8,000 ships. NFA states, context sets (32), context atoms (16; one fewer builds) as documented; raising the NFA limit leads on to the subset text.
- Emitted size: `--size-cap=refuse` and `degrade`, `--unroll=1`, `--unroll=4`, `-fno-size-term`: no text names `--unroll`; `--max-emit-bytes` as advised ships.
- `decline_kinds[]`: context, states, states-goto, k7, auto and nfa rows reached with an `&`. The island rows were not reachable (row 13 refuses first), nor was the lookaround-cells row (`(?<=ab{120})(?:b*&~bb)` builds). The new `states-goto` row has no island cell; 21 base/subject runs with `^` or `\G` beside a Unicode `\b` never reach it, being refused earlier with the same text in both.
- No internal error and no non-DFA artifact in 1,482 option/program runs (13 programs, 57 options, byte and utf8; about 130 of those were refused by the option parser for my own misspelt options and test nothing).

**7.13¶6 and ¶7.** Frame and trail sizes are 0 and the engine `dfa` in `--emit-facts`; `ITER_RETRY "none"` for `a*&~(?:)` and `.*&..`; `(?:[a-z]+&~ab)*$` keeps `retry`.

**Definitions.** 25 caller/definition pairs: name, line and offset right for \K, possessive, atomic, lookaround, `\b`, variable, callout, inline flag, lone complement in a filter, `~`; the pattern's hit wins for `~` and the inline flag; an unused bad definition is not read. Only CONTRACT-2 and CONTRACT-7 failed.

**Library.** `pcrec_compile` direct, options zeroed (plus a prefix) and by `pcrec_default_options`: 16 calls; features NULL, "all" and "bool-ops" alone, bad name, offsets 1, 2, 3, 4, 8 and 0 right. On a 442,368-byte thread (limits.md 3.10) 12 nesting families at depth 248 to 250 compile or refuse; depth 251 is the ordinary refusal.

**Package off, beyond the corpus.** 420 random patterns heavy in `&` and `~` (1 to about 60 characters), 5 feature sets, 9 option sets, BASE against SUBJECT over C, stderr (the size note's changed sentence masked) and rc, plus `--emit-facts` or `--count-groups` on each: 0 differences; 120 of the 420 compiled, the rest were refused alike. `--list-axes`, `--list-limits`, `--list-definitions`, `--list-verbs`, `--list-schema`, `--list-cpu-targets`, `--help` identical; `--list-syntax`, `--list-families` and `--explain` differ only in unbuilt -> built.

**Goals, in order.** 1 exact answers: ANSWERS owns it. 2 nothing moves: held above, except the size note, whose new words are wrong for one class (CONTRACT-1). 3 representative programs: all 23 working programs of census_programs.tsv compile; the 18 with a printed answer give it (one of them "no match"). 4 a clean no: CONTRACT-2, 3, 4, 7 are its gaps. 5 one mechanism: no new emitted table or loop seen in the source diff.

Longest pattern 100,007 characters, shortest 3; longest subject 14. Not tried: definitions in a second included file; a raised NFA limit past the 4 GB guard (`(?:a{50000}){3}&.*` with `--max-subset-elems=9000000000` was killed there, a caller's own raise).

## End
CRITIC COMPLETE
