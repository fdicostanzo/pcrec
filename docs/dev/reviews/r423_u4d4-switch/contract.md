# findings, lens contract, round u4d4-switch

All commands: `P = subject/build/pcrec -p rx --features all -o -`. Every finding is a document that the new default made false; no answer, stamp or
flag of the compiler was found wrong.

## Findings

### CONTRACT-1 tuning.md 3.1's shown command prints something else now
CONFIRMED. severity doc; effort one line; blast radius one example; docs/spec/tuning.md 3.1 paragraph 1 (code block, "RX_DFA_SCAN").
Input: the document's own command, `build/pcrec -p rx -o - --pattern 'a(b|c)+d' | grep -E '^#define RX_(ENGINE |VM_PREFILTER |DFA_)'`.
Observed (subject): `RX_DFA_SCAN "landmark-walk"`. Document and base: `"unanchored"`. The unit corrected the same example in match_api.md 6.3.4 paragraph 1
and missed this copy; the sentence above it, "runs it ahead of the program", is also untrue of this pattern now (CONTRACT-4).
Fix: write "landmark-walk" and say that this pattern's search ends at the scan (2.63).

### CONTRACT-2 tuning.md 2.63 paragraphs 4 and 5 do not know the patterns that become DFA artifacts
CONFIRMED. severity doc (the new contract section is false for an admitted class); effort 2 sentences; blast radius the 8 to 10 accepted patterns; docs/spec/tuning.md 2.63 paragraphs 2, 4, 5 and the 2.63 row of the section 2 table.
Input: `P --pattern '((?=abc)z)'` with and without `-fno-vm-free-search`.
Observed: default `RX_ENGINE "dfa"`, `RX_DFA_SCAN "empty"`, no `RX_VM_SEARCH`; denied `RX_ENGINE "vm"`, `RX_VM_SEARCH "vm"`.
Document: "`<PREFIX>_ENGINE` reads "vm" either way" (4); "the match-here entries are unchanged" (5), "run the same code either way" (2); the table lists `_VM_SEARCH` as
the only stamp that shows the axis and calls it answer-identical, where row 2.64 says "engine-moving". The move itself is accepted as designed; the design has it as
the EXCEPTION of 4.5, and the spec hunk for that exception was never written. A caller who reads a per-artifact `rx_info.engine` sees the flag change it.
Fix: one sentence in paragraph 4 with this pattern as its example, and "engine-moving where the pattern can never match" in the table.

### CONTRACT-3 "every group at a fixed distance" is stated without its exceptions in the CHANGELOG, README and cli.md
CONFIRMED. severity doc; effort one clause each; CHANGELOG.md (Unreleased, "Searches of many patterns..."), README.md "Choose an engine" row, docs/spec/cli.md 1.13 paragraph 1.
Input: `P --pattern '([a-z]*)'`, also `(a*)`, `(\d*)`. Group 1 is at the match's own two ends.
Observed: `RX_VM_SEARCH "vm"`, `RX_VM_PREFILTER "none"`, `RX_ENGINE_SEL "declined-nullable-default"`, search returns give-ups as before.
Documents: "Where every group sits at a fixed distance from the match's start or end ... take the groups from the DFA's answer ... such a search never gives up"; README "are found by the
DFA's search"; cli.md "whose searches the DFA still finishes where every group is at a fixed place". A caller who drops the -2/-3 handling on that word is wrong for
every pattern that can match empty (32 of the 503 resolved, design 4.1). pattern_language.md 4.5 has the right word, "in most such patterns".
CHANGELOG also says "`_match` and `_match_caps` are unchanged", which CONTRACT-2's class breaks.
Fix: "and the pattern cannot match the empty text" in the CHANGELOG; "in most such patterns" in the other two.

### CONTRACT-4 statements that a hybrid's scan never gives the answer, and that every un-suffixed entry has the two-tier storage
CONFIRMED. severity doc (contract); effort about 8 short edits; none of these files' paragraphs was touched by the unit:
- docs/spec/tuning.md 2.19 paragraph 5: a hybrid "consumes the span as a bound (`attempt_position = window[0][0]`), never as the answer". On `a(b|c)+d` the span IS the answer and the quoted text is not in the search.
- docs/spec/tuning.md 2.5 paragraph 1, 3.1 paragraphs 1 and 3: the scan "runs ahead of the VM program and hands it candidate windows".
- docs/spec/match_api.md 10.9 paragraph 1, limits.md 3.2 paragraph 3 and 5 paragraph 1, tuning.md 2.12 paragraph 1: "each un-suffixed entry runs the match on a page-sized buffer ... re-runs". Input `(foo)(?:a|ab)*c`, a
  tiered artifact (RX_FAST_FRAMES 63, RX_RESUME_FRAMES 2048): the denied build has `rx_search_deep` (98,432 bytes of stack) and `rx__search` 3,184; the default has neither, `rx_search` 8 bytes.
  So the small-stack advice sends a caller of `_search` to `_search_in` for nothing on a split pattern.
- docs/spec/match_api.md 5.3 paragraph 7: "`a(b|c)+d`'s entry frame is 208 bytes". gcc -O2 -fstack-usage: denied `rx__search` 208, default `rx_search` 8 over `rx_prefilter` 112.
- docs/spec/tuning.md 2.21 paragraph 1 ("six entries sit on three `_run` helpers over one matcher body"), match_api.md 6.3.8 paragraphs 10 and 11 ("inline: six bodies; all eight statics"): on the same artifact, stamped
  "inline", only the four match-here entries reach the body, and 7 statics carry always_inline (`rx_reset_for_next_attempt` is not emitted).
Fix: name `<PREFIX>_VM_SEARCH "dfa"` as the exception in each, as the unit did at 6.3.5 and 6.3.8 paragraph 19.

### CONTRACT-5 ir_listing.md 1 paragraph 3: the new sentence is false for a lookaround
CONFIRMED. severity doc; effort one line; docs/spec/ir_listing.md 1 paragraph 3.
Sentence: the `prefilter-span`, `prefilter-refuses`, `prune-ceiling` rows "describe the scan as they would beside a VM search".
Input: `--emit-ir --pattern '(foo)(?=bar)'`, default against `-fno-vm-free-search`. Observed: default `match`, `yes`, `prefilter-window`; beside a VM search (denied) `wider`, `no`, `subject-end`.
The listing is right (it describes the scan the artifact has, the product); the sentence is not. Held equal on 7 patterns without a hosted lookaround.
Fix: "describe the artifact's own scan".

### CONTRACT-6 "the search is the one the same pattern gets without its groups" has known exceptions
CONFIRMED. severity doc; effort one word; docs/spec/tuning.md 2.63 paragraph 2.
Input: `(a+?c)` and `(\p{Lowercase}+)(\p{Uppercase})`: default `RX_DFA_SCAN "unanchored"`, `--no-captures` `"landmark-walk"`. 2 distinct patterns of the 79 that split in a seeded sample of 453 corpus patterns with a group.
The design says so itself (4.3: "3 of the 463 choose another scan form than the twin"). A reader who times the `--no-captures` form to price the split measures another search.
Fix: "nearly always the one".

### CONTRACT-7 `--help` still promises that `--trace` prints as the matcher runs
CONFIRMED. severity doc; effort 2 lines; cli/main.c, the `--trace` help text (about line 363).
Input: `pcrec -p rx --trace --emit-main -o t.c --pattern 'a(b|c)+d'`, built, run on `xabcd`. Observed: the program prints only `match 1 5`, stderr empty; with `-fno-vm-free-search` it prints the four `[rx]` lines. The help text
("prints every resume-frame push/pop and capture write to stderr as it runs") is the same as the base's; cli.md 1.12 and lib/pcrec.h were corrected and point at `-fno-vm-free-search`, the help does not.
Fix: add "a search the DFA finishes prints nothing; -fno-vm-free-search" to the help.

Note, not this unit's: docs/guide/matching-two-conditions.md ("capture groups ..., which a pattern with `&` cannot have") has been false since `(a)b&a.*` compiles, on base too.

## PROBED-AND-HELD
- Run: 19 patterns x 12 option sets (byte, utf8, utf8+ucp, -i, --tune=-2/+2, --size-cap=refuse, -fprefilter, -futf-check, budgets and frames of 1, --unroll=1, -fcomments), default and denied, 19 texts, every start:
  223 of 228 split. `_search_in` with invalid buffer pointers, with zero capacities, and `_search` with caps NULL agree with `_search` everywhere: buffers are neither read nor written.
- "never gives up": 0 give-ups in a split's search on all 223, also with --step-budget=1 --work-budget=1 --backtrack-frames=1, where match-here gives up on all 19 patterns and the denied search on all 19. Longest text 29 bytes, so long texts rest on others.
- `rx_info.flags` is the same with the deny; `match_form` NULL; `rx_info.scan` equals its stamp on `a(b|c)+d`.
- "does nothing there" (2.63 paragraph 6): byte-identical with and without the deny under --engine=dfa (2 patterns), --engine=vm, --engine=vm -fprefilter, `&`, -fno-prefilter, and `(a*)`.
- `--trace`: a split's search and iterator print nothing, match-here prints, the denied build's search prints, as cli.md 1.12 says.
- `--emit-facts` `scan` column: `search` on a split, `prefilter` denied, 8 of 8. `--list-axes` row and its flag agree with 2.63 paragraph 3. A three-target .rxt splits per target, and the deny reaches all three.
- "usually smaller": 72 of 79 sampled splits emit less source than the denied build; 7 emit more (`e(\d+)y` 42,004 to 47,903). `a(b|c)+d` emits more source (41,995 to 47,899) but a smaller object (7,756 to 4,514 text). "Usually" holds.
- "26 bytes": the line for `"vm"` is 26; a split's is 27, and a split over a cap falls back to `"vm"`, so the sentence stands.
- match_api.md 3.5 paragraph 2's `(a|aa)+b` is not split, so its measured codes stand; 1,350 quoted strings of the spec, guide, README, CHANGELOG, examples, cli and pcrec.h were compiled to find those that are.
- Goals and rulings read literally: D208 add. 3 (on by default), add. 9 (built off first), D242 (the pattern is named in the spec as a loss), D195 (deny public, lever retired), D207 (abi stays 121), D245 (not re-checked here: the emitted stores are the emitted lens).
  G3, G2, G1 in that order: a not-split artifact was equal on the cases above; match-here changes only for the never-matching class (CONTRACT-2).

## End
CRITIC COMPLETE
