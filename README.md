# pcrec

[![CI](https://github.com/fdicostanzo/pcrec/actions/workflows/ci.yml/badge.svg)](https://github.com/fdicostanzo/pcrec/actions/workflows/ci.yml)

**An ahead-of-time regular-expression compiler.** pcrec takes a PCRE pattern
and emits specialized, self-contained C source that matches exactly that
pattern: no runtime regex engine, no interpreter, and no dependency on pcrec
in the generated code.

```sh
make
build/pcrec -p rx --emit-main -o matcher.c --pattern 'a(b|c)+d'
gcc -O2 -o matcher matcher.c
./matcher 'xxabcbdyy'        # -> match 2 7
```

## Purpose

Most programs that use regular expressions know their patterns when they are
built, yet they still ship a general-purpose engine that parses and
interprets those patterns at run time. pcrec moves that work to build time.
Each pattern becomes a small, specialized C function, compiled and optimized
by gcc like the rest of the program.

It suits fixed patterns on hot paths: log parsing, input validation, security
rules, protocol and data scanners, embedded systems, and anywhere a small
generated `.c`/`.h` pair is preferable to linking a regex library.

## Strengths

| | |
|---|---|
| **Fast** | Faster than the other engines in about 9 of 10 head-to-head cases, and in more than 8 of 10 against PCRE2 JIT, RE2, Rust regex and Vectorscan (see [Performance](#performance)). |
| **PCRE semantics** | Leftmost-first matching, as in PCRE2/Perl, with captures, lookaround, backreferences and recursion. This is not a reduced dialect. |
| **No catastrophic backtracking** | Patterns run as deterministic automata wherever possible, and the backtracking matcher has a step budget by default, so a hostile input cannot run without limit. |
| **Self-contained output** | The generated code is plain gcc-dialect C with no runtime library. You own it: the license puts no terms on generated code. |
| **Fails safe** | A construct pcrec does not support is refused with a clear `requires module 'X'` message. It is never miscompiled. |
| **Verified** | Every expectation is checked against an oracle (Python `re` and libpcre2), backed by differential testing, fuzzing, and sanitizer builds. |

## How it works

| Stage | What happens |
|---|---|
| Parse | PCRE syntax is parsed by drop-in modules, one per construct family. |
| Optimize | A pass rewrites the pattern (possessive conversion, literal and prefix extraction, required-substring pre-checks, reverse search from anchored ends, and more). |
| Choose an engine | a **DFA** (an automaton written as tables or as plain code) wherever the pattern allows one; a **DFA-prefiltered backtracking VM** only for constructs that need one (backreferences, recursion and similar). In most patterns whose every capture group sits at a fixed distance from either end of the match, as in `(\d{4})-(\d{2})`, the DFA's search finds the groups too; the generated macro `<PREFIX>_VM_SEARCH` then reads `"dfa"`. A pattern that can match the empty text, such as `([a-z]*)`, keeps the VM's search. Groups at no fixed place, as in `(a|bc)(\d+)`, come from the VM unless you ask for `--engine=dfa`. |
| Emit | Specialized C with the pattern's tables and control flow inlined, plus a header exposing a small, stable match API. |

## Abilities

### Pattern language

| Feature | Status |
|---|---|
| Literals, classes, alternation, quantifiers (greedy, lazy, possessive) | ✅ |
| Anchors and assertions (`^ $ \A \z \b`, multiline) | ✅ |
| Capturing, non-capturing and named groups | ✅ |
| Lookahead and lookbehind, including non-atomic | ✅ |
| Atomic groups | ✅ |
| Backreferences (numbered and named) | ✅ |
| Intersection and difference `A&B`, `A&~B` (not PCRE2; module `bool-ops`, off unless named) | ✅ |
| Recursion and subroutine calls | ✅ |
| Case-insensitive matching (ASCII, Latin-1, Unicode simple folding) | ✅ |
| UTF-8 subjects, Unicode properties `\p{..}`, `(*UCP)` | ✅ |
| `\K` match-start reset | ✅ |
| Callouts, including inline C callouts | ✅ |
| Conditionals `(?(1)..)`, branch reset `(?\|..)` | planned |
| Backtracking-control verbs `(*ACCEPT)`, `(*SKIP)`, … | planned |

The construct-by-construct answer, generated from the compiler itself, is in
[docs/pcre2_compliance.md](docs/pcre2_compliance.md).

### Tool and library

| Capability | Notes |
|---|---|
| Command-line compiler | One pattern, or many from `.rxt` source files; writes `.c` + `.h`. |
| C library (`libpcrec.a`) | The same compiler, callable from a program or build tool. |
| Match, find-all, captures | Simple generated API ([docs/spec/match_api.md](docs/spec/match_api.md)). |
| Substitution templates | `$1`, `${name}` and friends compiled to C ([docs/spec/subst_api.md](docs/spec/subst_api.md)). |
| Per-pattern encoding | Byte or UTF-8, chosen per pattern; both can share one binary. |
| Size and time limits | Size caps on generated code, and a step budget on backtracking. |
| Inspection | `--emit-ir` and `--emit-facts` show the program and what the optimizer proved. |
| Build integration | A plain Makefile rule compiles `.rxt` files ([examples/](examples/)). |

## Performance

On [pcrec-bench](https://github.com/fdicostanzo/pcrec-bench)'s realistic
pattern set (71 patterns over 142 pattern/input regimes, compared against six
engines: PCRE2 JIT and interpreter, RE2, Rust regex, Vectorscan, Oniguruma and
TRE), pcrec was **faster in 661 of 737 head-to-head cases (about 90%), with a
median speedup of 4.5×**. Against the like-for-like compiled engines alone (PCRE2 JIT, RE2, Rust regex, Vectorscan) it was faster in 331 of 399 cases (83%). It returned the correct answer on every pattern it
compiled (October 2026, AMD Ryzen 7 7700X). Match time is measured with compile
time reported separately, and only verified-correct answers count.

Full results, methodology, an interactive viewer and an honest list of where
pcrec loses: **[github.com/fdicostanzo/pcrec-bench](https://github.com/fdicostanzo/pcrec-bench)**.

## Engineering

| Practice | |
|---|---|
| Testing | Hundreds of per-module test corpora; expectations checked against Python `re` and libpcre2. |
| Differential and fuzz testing | Generated patterns cross-checked against libpcre2. |
| Sanitizers and static analysis | UBSan, ASan/LSan and `gcc -fanalyzer`, run on the compiler **and** on the code it generates. |
| Continuous integration | GitHub Actions builds, runs warnings-as-errors and runs the test suite on every push and PR. |
| Documented contract | Every caller-visible behaviour is specified under [docs/spec/](docs/spec/). |

## Status

**0.2.0-beta, pre-release.** The feature set is broad and heavily tested; the
interfaces may still change before 1.0. Streaming (chunked) input is the main
planned feature.

## Requirements

- gcc and GNU make (generated matchers use GNU C extensions such as computed goto)
- python3, for the test suite
- libpcre2, optional, adds the PCRE2 differential checks to `make test`

## Learn more

[Getting started](docs/guide/getting-started.md) ·
[User guide](docs/guide/) ·
[Specification](docs/spec/) ·
[Architecture](APPROACH.md) ·
[Contributing](CONTRIBUTING.md) ·
[License](LICENSE) (MIT; the C that pcrec generates is yours, under terms of your choice)
