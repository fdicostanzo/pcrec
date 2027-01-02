# Changelog

All notable changes to pcrec are recorded here. Format loosely follows
[Keep a Changelog](https://keepachangelog.com/). Tags are `v<version>`
(the first is `v0.1.0-beta`). 0.1.1-beta is a patch of 0.1.0-beta, published
after 0.2.0-beta.

`PCREC_VERSION` (`lib/pcrec.h`) is the product version this file tracks —
independent of `abi` (`docs/spec/match_api.md` §6), the emitted-artifact
scaffolding version, which changes far more often than a release does. See
`docs/dev/decisions.md` D115 for the ruling.

## [Unreleased]

### Added

- **Two conditions on one piece of text: `A&B` and `A&~B`** (module
  `bool-ops`; `docs/spec/pattern_language.md` §7.13, and the guide chapter
  `docs/guide/matching-two-conditions.md`). `A&B` matches what `A` matches,
  only where `B` matches exactly the same text; `A&~B` only where it does
  not. `\b(?:\w+&~(?:if|else|while))\b` is a word that is not one of three.
  PCRE2 has neither operator, so the module is off by default and is not part
  of `all`: ask for it with `--features all,bool-ops`. Without it `&` and `~`
  are ordinary characters. Such a pattern runs on the DFA only, so one that
  grows past a limit is refused. It reports capture groups only where each
  one sits at a fixed place, as in `(a+)b&a*b`, or can never be set; any
  other is refused unless you pass `--no-captures`.

- **Searches of many patterns with capture groups no longer run the
  backtracking engine** (`docs/spec/tuning.md` §2.63). Where every group sits
  at a fixed distance from the match's start or end, as in
  `(\d{4})-(\d{2})`, and the pattern cannot match the empty text,
  `<prefix>_search` and the find-all iterator take the groups from the DFA's
  answer. The matches and groups are the same, and the compiled matcher is
  usually smaller. Such a search never gives up, but not every such pattern
  gets it (§2.63 lists the conditions): drop the handling of a give-up from a
  search only where the generated `<PREFIX>_VM_SEARCH` reads `"dfa"`, or
  `<PREFIX>_ENGINE` does. `([a-z]*)` keeps the old search. `<prefix>_match` and
  `<prefix>_match_caps` are unchanged and can still give up, except in a
  pattern that can never match, such as `((?=abc)z)`, which now gets a DFA
  matcher whole.
  `-fno-vm-free-search` brings the old search back; it can be faster for a
  few patterns, such as `\b(\w\w)\b`, or `([+-])\d` where matches are many
  (§2.63 names them). The new
  macro `<PREFIX>_VM_SEARCH`, on every VM artifact, says which engine finishes
  a search, `"dfa"` or `"vm"` (`docs/spec/match_api.md` §6.3.5). Its line is
  26 bytes of the emitted code, so a pattern within 26 bytes of a size cap can
  now be refused, or take a smaller form.

- **Substitution templates** (`--subst`, `--subst-file`, `--emit-support`;
  `docs/spec/subst_api.md`): a replacement such as `${1}/$2` compiles to C
  that any matcher with enough groups can be bound to when the program runs.
- **Callouts and C code inside a pattern** (modules `callouts` and `code-c`;
  `docs/spec/match_api.md` §11, `docs/guide/embedded-code.md`).
  `(?C1)` and `(?C"name")` call a function you write. ``(?C`c: ...`)``
  compiles the code into the matcher, and only with `--allow-code=c` (library:
  `allow_code`).
- **Lookbehind of varying but bounded length**, such as `(?<=a{1,3})X`. An
  unbounded one, such as `(?<=a+)x`, is still refused.
- **`(*UTF)` and `(*UTF8)`** at the start of a pattern, under `-e utf8`.
- **Two more limits can be raised for a compile**:
  `--max-lookaround-dfa-cells` and `--max-attempt-dfa-cells`
  (`docs/spec/limits.md`). The second is a limit of its own on the DFA of a
  pattern that begins with `^`: where you raise `--max-emit-code-bytes` and
  `--max-emit-bytes` to get such a DFA, as for `^(?:a|b)*a(?:a|b){11}c`,
  raise this one too.
- **More control over the generated code**: `--memfn=OPTS` and
  `-fmemfn-simd` for the search code (vector code stays off by default;
  `--list-cpu-targets` lists the targets), `--part-layout` and its two
  companions for how repeated pieces are linked, and `--measures` with
  `--list-measurements` for the machine costs a compile reads
  (`docs/spec/cli.md`, `docs/spec/measures.md`).

### Changed

- **More lookarounds run on the DFA.** A bounded lookaround with no capture,
  anchor or backreference in its body, such as `(?<=ab)c+`, no longer needs
  the backtracking engine (`docs/spec/tuning.md` §2.32);
  `-fno-long-lookaround-dfa` brings the previous code back. No answer
  changes.
- **`\K` is its own module, `match-start-reset`.** `--features assertions` no
  longer enables it; `all` contains both.
- **Some patterns anchored on one branch and not another**, such as
  `(?:^a|b$)`, compile to one artifact with two parts behind the usual calls;
  `<PREFIX>_COMPOUND` says so (`docs/spec/match_api.md` §3.7).
- **`rx_info.abi` 55 → 121.** Regenerate every artifact that shares a
  translation unit with a new one. `docs/dev/history/abi_changelog.md` has
  each step.

- **A pattern with `^` on only some branches is searched in one pass**
  (`docs/spec/tuning.md` §2.64): `(?:^|,)[a-c]+\d` is read forward to where a
  match ends, then back to its start, instead of being tried at one position
  after another. About 0.4 of the time on ordinary text, and no longer a time
  that grows with the square of the text on some. Texts that lie mostly inside
  matches, and "does it match exactly here?" where the answer is usually no,
  can be several times slower; the guide (`docs/guide/tuning-and-limits.md`)
  says which, and the new `-fno-one-pass-caret` (`PCREC_NO_ONE_PASS_CARET`,
  bit 60) brings the previous search back for a pattern. The generated code of
  such a pattern is larger, 12 to 19% for a typical one. A lookbehind of more
  than one character beside such a `^` no longer needs the VM. No answer
  changes.
- **What to look for is picked by its price in processor cycles**, so a
  search for either of two bytes costs more than one for a single byte
  (`docs/spec/tuning.md` §2.60). `(ab|cd)e` now looks for `e`, not for `a` or
  `c`. A few patterns with a letter in both cases or a two-way class change,
  about 40% less work on average and up to x2.5 more on the three texts
  counted (x4.4 on another log), where the single byte is much commoner in
  the text. `--memfn=no-pair-price` gives the previous choice. No answer
  changes.
- **After a hit, the literal text is tested before the byte in front of it**
  and before the classes beside it (`docs/spec/tuning.md` §2.61): `[ab]/user`
  tests `user` first. About 9% less work where it applies;
  `--memfn=no-text-first` gives the previous order. No answer changes.
- **A search that jumps to its fixed text finds the match's start without
  reading the skipped text again** (`docs/spec/tuning.md` §2.62). One match
  of `\bkey=[a-z]+[^#]*d\b` at the end of 256 KiB takes 25,000 instructions
  instead of 4.5 million. On texts dense in matches 13 of 236 patterns of the
  test corpus cost over 5% more, 16% at worst. No answer changes.
- **A search answers no match, not a give-up, where the rest of the text lacks
  something every match contains** (`docs/spec/limits.md` §2). It asks when it
  is about to give up, so a search that ends normally costs what it did.
  `^(?=([a-z]+)+@)a(?=(@))` on thirty `a`s used to return `PCREC_ERR_STEPS`.
- **`rx_info.subject_ceiling` is a promise now** (`docs/spec/match_api.md`
  §6): with a figure over 1, no search gives up for want of frames on a text
  of at most that many bytes, on the default storage. It used to leave out
  work that consumes no byte (a repeat that matches empty, a call, a
  lookaround's body), so some patterns gave up below it: `(?:(a)?){4000}x`
  said 768 and gave up on one byte. About one in four of the test corpus's
  patterns with a limit says a lower figure, some of them 1; none says a
  higher one. No answer changes.
- **`pcrec-analyze` refuses what the compiler would refuse, and `--merge`
  needs no digest.** Every part names its whole file by size and sha256, so
  `--shard` and `--merge` write a loadable analysis on their own; parts must be
  counted again with this version. A missing or repeated part is refused, and
  the encoding class no longer depends on the order of the parts. Names,
  empty or two-line values, `--fidelity` without `--adaptation`, missing
  option values and unknown options end with exit code 2.
- **`pcrec-analyze` now counts bytes only by default** (`--scan freq`). Its
  old default also wrote a byte-pair block that `pcrec --analysis` refuses,
  so the output of a plain run could not be used. `--scan bigram` still
  writes it when named. The tool has a `--help` text now, and the guide has
  a chapter on analyses (`docs/guide/analyses.md`).

- **A byte every match needs is looked for first, unless the search already
  proves it** (`docs/spec/tuning.md` §2.59). Some patterns skipped that look
  because of byte rates alone, and a text without the byte was then searched
  to its end: `(?<=key=)[a-z ]*,` on text with no comma takes about 160 times
  less work now. The price is one more `memchr` a search: about x1.1 where
  matches are dense, at most x2. `--memfn=no-lone-byte` gives the previous
  code. No answer changes.
- **Twenty test-only denials leave the public flags** ([FLAG-DEMOTE],
  D195): `-fno-possessify`, `-fno-revdet`, `-fno-counter`,
  `-fno-length-prune`, `-fno-atomic-discharge`, `-fno-premul-table`,
  `-fno-anchored-dfa`, `-fno-start-pinned`, `-fno-alt-island`,
  `-fno-cls-fold`, `-fno-vm-anchor-bound`, `-fno-end-window`,
  `-fno-ctx-node`, `-fno-view-edge`, `-fno-run-overlap`,
  `-fno-poss-ctx-follow`, `-fno-poss-bref-first`, `-fno-start-width`,
  `-fno-start-landing` and `-fno-rev-end-onewalk`, with their `PCREC_NO_*`
  macros, are gone from `pcrec` and `lib/pcrec.h` (pre-1.0, no alias). Each
  was answer-identical; they remain as internal test levers. The retired
  `-fno-req-set-lead` alias (bit 45) is also gone: use
  `--memfn=no-pres-set-lead`. A library caller's undefined `flags` bit is
  ignored (`docs/spec/tuning.md` §4). No default artifact byte moves.
- **`--fast-or-fail` is renamed `--size-cap=refuse|degrade`** (default
  `degrade`, today's behaviour). The old spelling is retired with no alias
  (pre-1.0); the library bit 41 is `PCREC_SIZE_CAP_REFUSE`. The scope is
  the size-cap ladder only (`docs/spec/cli.md` §1, `limits.md` §8). No
  artifact byte moves.
- The literal-run compare is one emitter with a row table ([OPT-LITSCAN] S4
  C1, abi 58): an exact run of length 3, 5-7 or 9-15 is compared as two
  overlapping word loads instead of a `memcmp`, on both engines.
  pcrec-harness's `--harness=no-run-overlap` lever (test-only) restores the `memcmp`; `<PREFIX>_RUN_WORDS` counts the
  word compares (`docs/spec/tuning.md` §2.38).
- The necessary-run pre-check understands caseless words ([OPT-LITSCAN] S4
  C3, abi 59): a run position may be a two-member cube such as `[Ss]`, runs
  are ranked by information, an alternation's common affixes are the cube
  hull of its branches (`frank|fred` → `fr[ae]`), and a masked run is
  compared masked and scanned on both members of its scan position, so
  `(?i)union.*?select.*?from` gains a whole-window pre-check.
  `<PREFIX>_REQ_RUN` carries a `/mask` suffix on a masked run;
  `-fno-req-run-fold` (bit 44) restores the exact-only analysis
  (`docs/spec/tuning.md` §2.28, §2.39).

### Fixed

Wrong answers in 0.2.0-beta:

- A repeat after a lookbehind or `\b` could lose a match in progress:
  `(?<!b)XYZ(?:bXYZ)*c` found nothing in `XYZbXYZc`.
- A quantifier inside a group that is also called as a subroutine could give
  up too little: `(a+)b(?1)a` found nothing in `abaa`.
- A loop whose body can match empty in two ways could be made possessive:
  `(?:b(?:|())k){2}\1` found nothing in `bkbk`.
- An atomic or possessive exact count could give characters back:
  `(?>(a|ab){9})c` matched where PCRE2 does not.
- A lazy repeat with a minimum of 8 or more could stop too early:
  `(?>a){8,}?c`.
- A group set by an empty pass of a repeat stayed set: `(?:()|a)+?b` on `ab`.
- `(?U)` made possessive quantifiers lazy (`(?U)a*+`).
- A caseless backreference under `--ucp` with the byte encoding folded ASCII
  only.
- `-e utf8`: `(?x)` did not skip Unicode pattern white space, and `(?m)^`
  could match inside a character of ill-formed text.
- The generated matcher could read outside its tables, for example
  `(?:\W{0,2}\b\w)+` under `--engine=dfa`.

Legal patterns refused, and other faults:

- Non-ASCII group names under `-e utf8`, spaces inside `\x{ 41 }`, `\400` to
  `\777` under `-e utf8`, and a lookbehind such as `(?<=(?:ab|cd))x` (an
  internal error) now compile. A lookbehind that re-enters itself through a
  subroutine call is now refused, as PCRE2 refuses it.
- A search could give up with `PCREC_ERR_FRAMES` on a text it has room for,
  with a lazy counted loop around captures.
- Many patterns that took minutes or gigabytes to compile now finish in
  reasonable time, or are refused before the work is done.
- `.rxt` files: a missing `lib` file, a wrong `include` pin, a library read
  twice under two spellings and a listing that could not be written are now
  reported.
- **A compile that runs out of memory while choosing its search code says
  so.** It used to say `internal error: the memfn kit refused ...`. It failed
  before and fails now; only the message changes.
- **The same large class written many times no longer costs about 1 MB a
  copy of memory** before the pattern is refused for size: 10,000 copies of
  `[\p{L}]` need 574 MB instead of 10 GB. No artifact changes.
- **A pattern with many large character classes compiles in steady time.**
  The finished code was read again from every class it uses, so 4,000
  different classes took 2.6 times the work they take now, and a compiler
  built with AddressSanitizer needed over five minutes for `[\p{L}\p{N}]`
  written 131,069 times (11 seconds now). A long ring of groups that call
  each other is no longer quadratic either in the common case. No artifact
  changes.
## [0.2.0-beta] — 2026-10-03

The second beta. Roughly 1,100 commits since `v0.1.0-beta`: two new feature
modules (`vars`, `ucp`), a UTF-8 validity contract, a findings-driven
rate-table mechanism, a composed class-matcher kit that makes the large
Unicode classes small, and a run of optimizations that each remove work a
search would have thrown away. `rx_info.abi` moved 28 → 55 across the
interval — every step is recorded in `docs/dev/history/abi_changelog.md`; the
version below is the TOOL's, independent of it (D115). Still beta, still
pre-1.0; streaming input (M3) is not implemented.

### Added — new modules and capabilities

- **Module `vars`: caller variables in a pattern** ([VAR], abi 32;
  `docs/spec/vars.md`). `^${prefix}-[0-9]+$` compiles once and the caller
  supplies `prefix`'s bytes per call; a variable's bytes always match as
  themselves, never as pattern syntax. Enable with `--features vars`; the
  five `${name op word}` operators; `rx_search` takes `vars`/`nvars`.
- **Module `ucp`: Unicode semantics for `\d \s \w` and the POSIX classes**
  ([UCP] U0–U2; `docs/spec/cli.md`). `--ucp`, `(*UCP)`, `(*UTF)`/`(*UTF8)`
  and the `u` flag; implied by `-e utf8`, and Latin-1 under `byte`. `\b`/`\B`
  are now a context node, so UCP `\b` stays on the DFA where it can. `(?a…)`
  is real.
- **UTF-8 validity contract** ([UTF-VALID], abi 50). `-futf-check` (the
  `whole` contract PCRE2_UTF has; `=extent` as the alternative), the typed
  error `PCREC_ERR_UTF` (-9), a `<prefix>_valid_upto` entry in every artifact
  built on one validator, and `-fstartpos-guard=align`. The default start now
  skips leading continuation bytes the way libpcre2 does (K73).
- **Findings: pcrec reads measured facts about your subjects** ([FINDINGS],
  `docs/spec/findings.md`). `analysis` bundles in `.rxt` files, `--analysis=NAME`
  (fill-only), `--list-analyses`, `--list-analysis`, the shipped `log` and
  `weblog` bundles, `cpfreq` code-point frequencies, and `build/pcrec-analyze`,
  a separate zero-dependency binary that counts an exemplar file into a bundle.
  Findings change speed only — never an answer, never a give-up.
- **`--emit-facts`**: prints the pattern-facts record (necessary byte/run/set,
  start anchor, end window — each fact's status and why a pass asked for it)
  as TAB-separated sections (`docs/spec/facts_listing.md`); `src/facts/`
  computes each fact once, lazily, behind one accessor ([PATFACTS]).
- **`--fast-or-fail`** (bit 41): refuse an artifact over a size limit rather
  than ship a slower one that fits — denies every size-cap retry that costs
  run time ([OPT-DIAL]/[PFDROP], `docs/spec/limits.md`).
- **Large classes compile, and compile small** ([CLS-TREE] S1–S4,
  [OPT-CLSPACK]). Code-point classes are composed per section from a kit of
  representations chosen by one first-match table, on both engines; a shared
  atom table serves artifacts with many byte classes. The VM refusals for
  large classes (K53-family, K55) are retired. `-fno-cls-kit`, `-fno-cls-pack`.
- **The size-cap ladder gained a last rung** ([PFDROP], D135): dropping the VM
  hybrid's prefilter, so patterns such as `(\p{Xwd})` under `-e utf8` now
  compile. The ladder is one first-match table.
- `PCREC_BIT(n)` in `lib/pcrec.h`; the option-flag constants are spelled
  through it. Bits 28–41 are new axes (below).

### Added — optimizations (each its own `-f`/`-fno-` axis, `docs/spec/tuning.md`)

None changes an answer. Each removes work a search would have done and
discarded, or narrows the start positions it must try.

- Whole-subject pre-checks ([OPTLOOP.1]): `-fno-vm-anchor-bound` (a VM pattern
  that can only match at one start stops after one attempt), `-fno-end-window`
  (a pattern anchored at the end scans only the tail), `-fno-req-byte` (a
  subject lacking a byte every match must contain is rejected in one `memchr`
  pass) and `-fno-req-run` (the same at run grain). The byte chosen is the one a
  subject is least likely to contain, by a shipped byte-frequency prior;
  admission and give-up behaviour were corrected along the way (K64–K66).
- `-fno-lit-run` — a VM literal run becomes one compare ([OPT-LITSCAN] S2a);
  `-fno-run-prefilter` — the run-pinned prefilter rows ([OPT-LITSCAN] S1).
- `-fno-hyb-reseed` — the VM hybrid re-seeds from its prefilter per call, chosen
  by one first-match table ([OPT-HYB-RESEED]), aimed at lookaround-erased
  prefilters that left the VM stepping every position on large subjects.
- `-fno-ctx-node` — the context-node form of `\b`/`\B` ([UCP] U2).
- Compile time: `\p{L}+` under `-e utf8` went from ~78 s to ~0.4 s CPU (K67:
  a clustered hash, loops on no epsilon cycle opening no context, and
  build+minimize memoized across retry attempts).

### Changed

- `rx_info.abi` 28 → 55. Every artifact's scaffolding moved (new stamps, the
  pre-check and class-form emitters, the `<prefix>_valid_upto` entry); no
  caller-visible answer moved except where a fix below says so.
- Generated output no longer depends on the length of `-p`: the emitters see a
  placeholder prefix that is rendered onto the finished text, so no
  size-predicated selection reads it (K79). The shared ABI block's include
  guard carries the abi, and a translation unit mixing artifacts of different
  abi gets an `#error` instead of silently using the first block (K80).
- The find-all protocol resumes after a non-empty match at
  `next_pos(end - 1)` — a protocol and contract change, no emitter change
  (K75, `docs/spec/match_api.md` §3.1).
- `rx_info.flags` no longer keeps the deny bits for the three pre-check axes
  set on every artifact (K68).
- A DFA artifact with dead groups leaves `caps` untouched on a no-match; the
  `PCREC_UNSET` fill moved to each success path (K78).

### Fixed

- K64–K66: pre-check choices decided whether a no-DFA-front VM call answered
  or gave up.
- K69: call nullability disagreed between two definitions on `A_CALL`.
- K70: `(?r)` was a silent no-op under `-e utf8`; now refused.
- K72: `\h`/`\v` under `-e utf8` are PCRE2_UTF's lists, not the byte sets.
- K73, K75: ill-formed UTF-8 at the start of a search and in the find-all loop.
- K76: a `.rxt` file whose first block is `pattern-esc` was read as head-bearing.
- K34: closed — the necessary-run pre-check proves the `(a|(?1)a)` family.

### Known gaps

- Streaming input (milestone M3) is not implemented.
- K74 (open): `$` and `\B` at an ill-formed subject end diverge from libpcre2
  10.46 under `-e utf8`.
- K71 (open, diagnostic text only): `RX_ENGINE_WHY` can name one construct's
  kind at another's offset.
- Compatibility against PCRE2 stays tiered (`docs/dev/decisions.md` D26,
  `docs/pcre2_compliance.md`).

## [0.1.1-beta] — 2026-12-23

A patch release for one fault in generated matchers. **Matchers generated by
0.1.0-beta must be generated again with 0.1.1-beta and recompiled**:
rebuilding the old `.c` files, or only upgrading `pcrec`, does not remove the
fault. 0.2.0-beta has the same fault, and this release does not fix it there.

### Fixed

- A generated matcher could read outside its own tables when a repeat with an
  upper limit (`?` or `{m,n}`) had taken all it may and nothing could follow
  it. It usually crashed; it could also report a match that is not there.
  Examples: `a{0,3}[^a]?` searching `aaaaa`, and `<prefix>_match` of `"?[^"]+`
  on four `"`. Which patterns are affected is not easy to tell by eye, so
  generate every matcher again. Default options are affected, and so are both
  `<prefix>_search` and `<prefix>_match`.

Nothing else changed: apart from this fault no pattern matches differently,
and the interface of the generated code is the same.

### Known fault, not fixed here

- A search can miss a match when `\b` stands before a word and a repeated
  group that begins with a word character: `\bab(?:cab)*d` does not find
  `abcabd`. 0.1.0-beta and 0.2.0-beta have it too.

## [0.1.0-beta] — 2026-09-22

The first tagged milestone. An ahead-of-time PCRE-to-C compiler: an
input pattern compiles to specialized, self-contained gcc-dialect C source
that matches exactly that pattern, with no runtime interpreter and no
dependency on pcrec in the generated code.

### Added

- Two generation engines selected automatically per pattern: a table-driven
  DFA (forward + reverse pass) for cut-constructible patterns, and a
  backtracking VM (computed-goto) for everything else, with a DFA-prefilter
  hybrid where the VM is used.
- Captures, delivered through the VM engine (milestone M4).
- UTF-8 subject and pattern-text encoding, alongside the default 8-bit-clean
  `byte` encoding (milestone M5).
- The PCRE feature-module set: named groups, assertions (`\A \Z \z \b \B
  (?m) \G \K`), atomic groups and possessive quantifiers, backreferences
  (by number and by name, `(?J)`/DUPNAMES), lookaround (lookahead and
  lookbehind, including non-atomic lookahead), and subroutine calls /
  recursion (milestone M6).
- An optimization pass with a two-dozen-odd `-f`/`-fno-` tuning axes
  (possessification, reverse-determinism, counted-repeat unrolling,
  prefiltering, alternation-to-class normalization, scan-edge dispatch,
  and more — `docs/spec/tuning.md`), a `--tune=` speed-vs-size dial, and a
  `--engine=` override.
- A `pcrec` CLI in a gcc-shaped grammar ([REL-1.10]): a positional operand
  is an input `.rxt` FILE (one or more, pooled), `--pattern 'X'` compiles a
  literal pattern, `-I`/`--lib-path` resolves library references, seven
  registry/listing surfaces (`--list-syntax` and siblings), a VM program
  listing (`--emit-ir`), and diagnostic query flags (`--explain`,
  `--probe-ask`, `--count-groups`).
- An `examples/makefile/` worked example ([REL-1.10]) showing the CLI as a
  Makefile build step: `.rxt` sources compile to a static library a small
  `main.c` links against.
- A small public library surface (`lib/pcrec.h`): `pcrec_compile()`,
  `pcrec_output_free()`, `pcrec_default_options()`, `pcrec_limits_tsv()`.
- `pcrec_options.features` ([REL-1.11]): the CLI's `--features` module-gate
  lever, promoted to the library and applied per `pcrec_compile()` call
  with no shared state to race across concurrent calls.
- `pcrec --version`, printing the tool's own version (this file's own
  addition, [REL-1.4]).
- Resource-bound contracts and caller-provided-buffer entries for
  deployment on bounded stacks/heaps (`docs/spec/limits.md`), including
  raise-only overrides for every compile-time or emit-time cap.

### Known gaps

- Streaming input (milestone M3) is not implemented.
- Compatibility against PCRE2 is tiered by distance from the core (see
  `docs/dev/decisions.md` D26 and `docs/pcre2_compliance.md`): what a
  pattern matches and whether a construct is real are exact; some
  diagnostic wording is not matched.
