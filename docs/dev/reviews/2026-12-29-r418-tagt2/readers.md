# READERS: findings, round tagt2 (r418)

## Findings

(Read so far: COMMON, brief, diff of docs/spec, src/opt, src/core, src/gen; every CAPV_ reader.)

### READERS-1 The spec says the group refusals are decided before any automaton exists; two of the three kinds are decided after the search's machines are built
CONFIRMED. doc. Effort: one sentence in each of two files. Blast radius: spec only.
docs/spec/cli.md:267 (1.13¶1): "These refusals are decided from the pattern's AST before any automaton exists, except ¶1a's last." docs/spec/tuning.md 2.11¶3 (unchanged): "Every other refusal is decided from the pattern before an automaton is built."
The code reads the lookaround and `\G` rows from the finish's NFA (src/opt/mark_finish.c:69-74, `nfa_declines`, run in `finish_body`), and `pcrec_mark_finish_attach` is called in compile.c after the search's machines exist.
Seen: `--engine=dfa '\G(?:(a)|b)*a(?:a|b){20}'` answers `pattern too complex for the DFA engine (>10000 states; try --engine=vm)`. If the `\G` refusal came from the AST it would have answered `\G needs the VM where groups move`.
Fix: say that ¶1a's refusals come after the search is built (all of them), and amend tuning 2.11¶3 likewise.

### READERS-2 A pattern refused only because of its groups' walk is not always told so: the emitted-size refusal is missing from the table of reasons and gives no `--no-captures` advice
CONFIRMED. doc (table) and wrong advice. Effort: a table row, or the group refusal at that exit. Blast radius: `--engine=dfa` with movers in counted repeats.
`--engine=dfa '((a)|ab){0,2047}c'` answers `pattern too large: 1131347 bytes of emitted code (limit 500000), which gcc cannot compile in reasonable time. Repeat counts MULTIPLY through nesting -- lower a count, or raise --max-emit-code-bytes and --max-emit-bytes (pattern offset 0)`.
With `--no-captures` the same pattern compiles, 15,860 bytes of code. So the walk alone is what is too large (1.13 MB of code), and the two ways out that cost nothing (`--no-captures`, drop `--engine=dfa`) are not named.
docs/spec/cli.md:269 (1.13¶1a) lists what `--engine=dfa` refuses for its groups, "`REASON` is one of", without this case; 1.13¶1b covers only a pattern "whose search is over such a ceiling", and here the search is not. limits.md 8.4¶1g says no rung drops the walk but not that this refuses.

### READERS-3 The two "over a limit" reasons do not name the limit, though one of them can be raised
CONFIRMED. doc, small code. Effort: a few lines (carry the crossed limit's text into `declined`). Blast radius: the two limit refusals.
docs/spec/limits.md 3.3.1¶1 promises that crossing a ceiling "makes the compile FAIL cleanly, naming the ceiling". `'^' + ','.join(256 of '(.*)') + '$'` under `--engine=dfa` answers only `building the machine that finds them is over a limit; pass --no-captures ..., or omit --engine=dfa`. With `--max-subset-elems=4000000000` it compiles (217 KB, 1.1 s). The message names neither the limit nor that option, and cli.md 1.13¶1a says only "crosses a ceiling of limits.md §3.3".
`((a)|ab){0,4000}c` answers `the machine that finds them is over a limit`; raising `--max-nfa-states`, `--max-dfa-states-goto` and `--max-subset-elems`, alone and together, does not help, and the caller cannot learn that from the text. Every other DFA limit message names its number and its option (or `--engine=vm`). Code: src/opt/mark_finish.c:105 and :145.

### READERS-4 facts_listing.md still says the DFA takes only patterns with no `tracked` group, and counts three readers of the fact
CONFIRMED. doc. Effort: one sentence. docs/spec/facts_listing.md 4.1.2¶5b, unchanged: "Besides this listing it has three readers: ... the engine selection, which lets the DFA take a pattern with no `tracked` group (`cli.md` §1.13¶1); and the DFA artifact that then writes the groups at these places."
Under `--engine=dfa` the DFA now takes `(\w+)=(\d+)` (both groups tracked), selection now also reads the REASON of a tracked group (`pcrec_mark_finish_unserved`, src/opt/select_engine.c:180), and the walk's builder reads which groups are tracked (src/opt/mark_finish.c).

### READERS-5 A REASON the caller can get is not in the table of cli.md 1.13¶1a: "a subroutine call delivers a group"
CONFIRMED. doc. Effort: one row. Blast radius: `.rxt` compositions with a delivering call.
Input (`readers/w/a.rxt`): `pattern ^(?&s=piece)$`, with `pattern (?<kept>a)(?<other>b+)`, `name piece`, `export kept, other`. Command `pcrec --features all --engine=dfa -o DIR/ --target fixed a.rxt`:
`--engine=dfa cannot report this pattern's groups: a subroutine call delivers a group; pass --no-captures ..., or omit --engine=dfa (pattern offset 1)`. Also `^(?:(?&s=piece)|x)$` (offset 4).
The spec says "`REASON` is one of" four texts and this is a fifth. Source: `PF_GR_DELIVERED` in src/opt/mark_finish.c:27, given to the user at src/opt/select_engine.c:1900. It also breaks 1.13¶1a's scope sentence in spirit: the user is refused for a call, at the call's offset, not at a group.
The other four `names[]` entries and the rows `a construct the DFA only approximates`, `the DFA of its search is over a limit`: I found no pattern that shows them to a user (see PROBED-AND-HELD).

### READERS-6 "Under `--engine=auto` each of these patterns compiles as if the option did not exist" is false for the patterns the sentence before it names
CONFIRMED. doc. Effort: one clause. docs/spec/cli.md 1.13¶1b.
The paragraph names three kinds, among them "a word boundary over the Unicode word set under `-e utf8`". `pcrec --features all -e utf8 --ucp --pattern '(\w+)=(\d+)\b'` WITHOUT `--engine` is refused: `a word boundary over the Unicode word set needs the character-stepped DFA, which reports a group only at a fixed place; pass --no-captures, or restrict the word set with (?aW)`.

### READERS-7 cli.md 1.13¶1 now says `auto` gives the DFA to patterns it refuses
CONFIRMED. doc. Effort: restore three words. The old sentence read "gives a pattern with a group AT A FIXED PLACE the VM, unless only the DFA can run it (an `&` ...; a word boundary over the Unicode word set ...), and then the DFA". The new one reads "a pattern with a group A MATCH CAN SET".
For a group that moves the exception is a refusal, not the DFA: `(a+)(b)?&.*a` (features bool-ops) answers `captures need the VM engine, which cannot run '&'; pass --no-captures`, and `(\w+)=(\d+)\b` above.

### READERS-8 pattern_language.md 7.13¶3a says `--engine=dfa` "reports such groups in every other pattern"
CONFIRMED. doc. Effort: "in most other patterns (`cli.md` §1.13¶1a)". `--engine=dfa '(?:(a+)(?=bc)|(a+))'` has no `&` and is refused for its groups; so are the `\G`, Unicode-boundary and delivering-call patterns above.

### READERS-9 The find-all iterator with a NULL array runs the group walk on every match; the spec says such a call makes none
CONFIRMED. speed and doc. Effort: small (`__one_local` could ask for the span alone, `__span` and a retry without the fill) or one spec sentence. Blast radius: `<p>_next` / `<p>_next_n` with NULL caps on artifacts with moving groups; the default does not move.
docs/spec/match_api.md 5¶3a: "A failed call, a call with `caps` `NULL` and `<prefix>_match` ... make no such pass."
`rx_next(it, NULL)` goes to `rx__one_local`, which hands `rx__next` a real local array (src/gen/emit_iter.c:422, `ptrdiff_t local[RX_NCAPS][2]`), so `rx__find` sees a non-NULL array and calls `rx__groups`. Counting calls of `__groups` (readers/cnt.py, 16 pattern/option pairs, 8 subjects, every start): search with NULL 0, `_match` 0, failed calls 0, but NULL iteration as many as iteration with an array (for `(a)|b` 38 over the `_next` and `_next_n` loops, 19 each).
Cost, `gcc -O2 -o b e.c`, 4,000,000 bytes, 20,000 matches of 200 bytes, `rx_next(&it, 0)`, `perf stat -e instructions:u`: `(?:(a)|b)+c` 212,062,616 with groups against 170,366,766 with `--no-captures` (+24%, 2,085 instructions a match); `(\w+)=(\d+)` 180,835,136 against 165,258,856 (+9%; its walk ends early). Counting matches is the call a NULL array exists for.

### READERS-10 "pass --no-captures" does not always work
CONFIRMED. maintenance (advice). Effort: small, or accept. `--engine=dfa '(?:^|,)(?:(a)|b)*a[ab]{12}c'` answers `cannot report this pattern's groups: building the machine that finds them is over a limit; pass --no-captures for an artifact without groups, or omit --engine=dfa`. With `--no-captures --engine=dfa` it is refused too: `pattern too large: 1372394 bytes of emitted code (limit 500000)`. So cli.md 1.13¶1b, "a pattern whose search is over such a ceiling is refused with that ceiling's message", does not hold when the ceiling is an emitted-size one: the walk is built, and refused, before the size is known. "omit --engine=dfa" is right. The same source as READERS-1 and -2: the walk's refusal and the search's size refusal come in the other order than the spec tells.

### READERS-11 A refused pattern can first print a size warning about an artifact it does not get
CONFIRMED. maintenance, nit; the cause (a compound's part prints its own warning) is older than the change, the refusal after it is new. `--engine=dfa --warn-emit-bytes=2000 '(?:\G(a)|(b))+c'` prints `warning: large artifact: 9904 bytes of emitted C source ...` and then the `\G` refusal. cli.md 1.15¶4: "writes one stderr line when an accepted artifact exceeds N". BASE printed the refusal alone, being decided first.

### READERS-12 The new refusal texts do not fit pattern_language.md 2.4's table of refusal shapes
CONFIRMED. doc. Effort: one cell or row. 2.4¶1 says "Every refusal names an offset ... The shapes, by the marker the diagnostic carries". Shape 6 (a compile-time budget) is "a sentence naming the budget and its raise flag": READERS-3's two texts name neither. Shape 4 (engine) carries `requires the VM engine, which --engine=dfa excludes`: `cannot report this pattern's groups: ...` does not carry it. The old captures text had no row either, so the second half is older than the change; the first half is new.

### READERS-13 mark_finish.c says each decline text is shown to the user; several cannot be
SUSPECTED (a proof of reachability, one pattern, would refute it). maintenance, nit. src/opt/mark_finish.c:49-50: "Each text is shown to the user (`pcrec_refuse_groups`)". By the callers, a pattern with `&` and a character-stepped one are refused earlier (`span_refuse`, `island_refuse`), "no moving group" never reaches the attach, and `\K`, callouts, backreferences and groups in lookarounds are refused by the construct's name. For `PCREC_FIN_NO_SEARCH` at src/opt/select_engine.c:1901 I tried seven patterns whose lookaround is too large for the DFA; all are answered by the lookaround's name. If it can never be said there, an internal error is the honest text (no silent default); if it can, it is one more REASON missing from cli.md 1.13¶1a. Either way the comment should say which rows are for the listing only.

## PROBED-AND-HELD

- Default and forced VM do not move (goal 2): SUBJECT against BASE, 15 patterns (moving admitted, moving declined by lookaround and by `\G`, fixed, dead, none, only-the-VM, never-matching, two compounds, named) times 32 option sets (every `--tune`, `--size-cap=refuse`, `-fprefilter`, `-fno-prefilter`, `-fno-vm-free-search`, `-fno-long-lookaround-dfa`, layouts, `--trace`, `--emit-ir`, `--emit-facts`, SIMD, utf8/ucp, ...), rc, messages, `.c`: 480 of 480 equal under the default, 480 of 480 under `--engine=vm`. The coordinator's sweep (R/jobs/sweep.log) says the same of 9,549 corpus rows without the flag, 0 movers.
- `--engine=dfa`, 1,100 random distinct corpus patterns with a `(`: 602 compile on both sides and are byte-identical (fixed, dead, none), 404 refused with the same text, 90 newly admitted, 4 refused with another text (each looked at), 0 that BASE compiled and SUBJECT refuses, no internal error.
- Every option above on the admitted movers under `--engine=dfa`: compiles, or refuses for a true reason (`-fprefilter`, `--emit-ir`, whose text is cli.md 2.10¶1's).
- Answers through the forms the readers choose: 12 moving patterns times 12 option sets, 150 subjects of up to 9 characters each, every start, `_search`, `_match`, `_match_caps`, `_next`, `_next_n` against the forced VM artifact: 132 artifacts, 19,800 artifact-subject pairs, no difference. (12 more artifacts under `-futf-check` were built and run but not compared: the VM side had no check.) Two of the patterns ship after size rungs dropped the anchored machine or the landmark walk, so limits.md 8.4¶1g's "the DFA rungs apply" holds.
- match_api.md 5¶3a: no walk on a failed call, on `_search` with NULL, on `_match`; at most one walk per success (16 pattern/option pairs, compounds and retries included). The iterator is READERS-9.
- Stamps: `RX_ENGINE_SEL "forced"`, `NCAPS`, `rx_info.ncaps`, `_DFA_TABLE`/`_DFA_UNIFORM_FOLDS` stay true, since the walk is code and holds no table. No emitted byte of an artifact BASE could make moves, so I see no reason for an abi step (121).
- Offsets: each group refusal seen points at the first tracked group or delivering call; a refusal inside a `.rxt` target names the target.
- `.rxt` route: a definition with a plain call compiles with movers; four targets of one file tried.
- `&` and Unicode-boundary patterns with movers are refused under all three engines, before the walk.

## Not reached

- Budget: my option matrix ran twice (the first run compared files of two names and was useless), so this lens made about 9,000 pcrec compiles, over the 5,000 of COMMON.md; about 170 gcc runs. I stopped there.
- Substitution templates over a moving artifact, variables and callouts beside movers (both are VM-only constructs, refused by name), and the library entry `pcrec_compile` itself: read only.
- limits.md 3.3.3¶2b's growth claim was not measured; the emitted lens has growth.

## End
CRITIC COMPLETE
