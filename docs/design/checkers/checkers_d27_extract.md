# checkers_d27_extract.md — the [CHECKERS] blinded author's extract

Cut from `docs/design/checkers/checkers.md` (Goals; "In one page"; 3.6-3.8; Part 6, 6.1's admission table; the
U2e-2 section's gates), `docs/spec/tuning.md` §2.32 (row 2), `docs/spec/registry.md` §6¶3b and
`docs/spec/match_api.md` §3.1, §6.3.3, §6.3.4, by lane u2fextract, 2026-12-06, at main `31fb0ea54`.
Where the design note and the spec disagree on a caller-visible fact the spec wins; none was found.
Never edit this file on its own: re-cut it from the note (docs/design/CLAUDE.md). P11's quoted
refusal re-cut from `docs/spec/tuning.md` §2.32 row 2 by lane u3s3 ([CHECKERS] U3 step 3c,
`island-wording` (b)).

The blinded author (D27) gets THIS FILE (plus the spec files named in "How to drive it"). It states
the PROMISE: which patterns are hosted as checker products under the test-only `product` lever,
what they match, what is refused, and how to run them. It says nothing about how pcrec computes any
of it, and you must not need that. A pcrec message quoted below is quoted exactly; its WORDING is
not promised (D26), only that the refusal happens, at the stated place.

**Marks.** Every worked example carries one of two marks.
- **RUN**: observed today on main `31fb0ea54`'s build, with the commands of section 1 (the answer of
  the build under the lever, the build without it, and libpcre2 10.46 through the system
  libpcre2-8, all three printed). The cell's engine is `RX_ENGINE` of the emitted source.
- **PROMISED**: not observed; write the cell from the promise.

Subject offsets are BYTE offsets; a match is `[start, end)`. "libpcre2" is 10.46 and is the answer
gate. "The lever" is `--harness=product`.

## 1. How to drive it

Only the internal driver `build/pcrec-harness` accepts the lever; `build/pcrec` refuses it
(`pcrec: unknown option '--harness=product' in the command line ...`, exit 1). Both binaries are
built by `make` in the repository root. The lookaround syntax needs `--features all` (or
`--features lookaround`) on every compile below; without it the compile refuses with
`(?<...) requires module 'lookaround'`.

Compile, under the lever (add `-e utf8`, `--ucp`, `-i`, `--engine=dfa|vm|auto` as a cell needs):

    build/pcrec-harness -p rx --features all --harness=product -o gen.c --pattern 'PATTERN'

and for contrast the same compile without the lever (the DEFAULT):

    build/pcrec-harness -p rx --features all -o gen.c --pattern 'PATTERN'

(`build/pcrec --features all -p rx -o gen.c --pattern 'PATTERN'` gives the same artifact as the
default harness compile, byte for byte but for the `#include "gen.h"` line's file name.)

Match, whole subject searched from 0 (`--emit-main` adds a `main`):

    build/pcrec-harness -p rx --features all --harness=product --emit-main -o gen.c --pattern 'a(?=bc)'
    gcc -O1 -o m gen.c && ./m xabcx        # prints "match 1 2" (exit 0) or "nomatch" (exit 1)

Match from a start offset: compile WITHOUT `--emit-main` and link this driver (the public search
entry, `docs/spec/match_api.md` §3.1: `rx_search(subject, length, search_from, spans)`; the match
may start at or after `search_from` and a lookbehind may read text before it):

    #include <stdio.h>
    #include <stdlib.h>
    #include <string.h>
    #include "gen.h"
    int main(int argc, char **argv) {
        ptrdiff_t caps[RX_NCAPS][2] = {{0}};
        size_t from = argc > 2 ? strtoul(argv[2], 0, 10) : 0;
        int rc = rx_search((const unsigned char *)argv[1], strlen(argv[1]), from, caps);
        if (rc == 1) { printf("match %td %td\n", caps[0][0], caps[0][1]); return 0; }
        if (rc == 0) { printf("nomatch\n"); return 1; }
        printf("giveup %d\n", rc); return 3;
    }
    gcc -O1 -o m driver.c gen.c && ./m abc 2

The engine: `grep -n 'define RX_ENGINE' gen.c` prints `#define RX_ENGINE "dfa"` or `"vm"`, and for
a VM artifact `#define RX_ENGINE_WHY "..."` (`docs/spec/match_api.md` §6.3.3). A lookaround is
"hosted" exactly when the artifact's engine is `dfa` BECAUSE of it (the same pattern's default
compile says `vm`, with `RX_ENGINE_WHY` naming the lookaround).

libpcre2: compile with `PCRE2_UTF` for `-e utf8`, `PCRE2_UCP` for `--ucp`, `PCRE2_CASELESS` for
`-i`, and match from the offset; compare `[start, end)`.

## 2. The promises

**P1. The lever is test-only.** `--harness=product` is accepted only by `build/pcrec-harness`. No
`lib/pcrec.h` field reaches it and `build/pcrec` refuses it. Without the lever nothing about any
compile differs from before: the engine, the answers and the artifact are the default's (P12).

**P2. Admission: which lookarounds are hosted.** Under the lever a lookaround is hosted (the
artifact's engine is `dfa`, provided nothing ELSE in the pattern needs the VM) when its body
- has no capture group, no lookaround nested in it, and no assertion in it (`^`, `$`, `\b`, `\B`,
  `\A`, `\z`, `\G`);
- has no atomic group or possessive quantifier, no backreference, no subroutine call, no callout,
  no variable and no `\K`;
- has every repeat bounded (`{n,m}`, `?`; no `*`, `+`, `{n,}`);
- and the lookaround is positive or negative, ahead or behind, in the spellings `(?=` `(?!` `(?<=`
  `(?<!` (the alpha and non-atomic spellings behave alike).

A body that is just one single-character set (`(?<=a)`, `(?=a|b)`, `(?<=[ab])`) is NOT changed by
the lever: it was already on the `dfa` engine without it, with the same answers.

**P3. What a hosted pattern matches.** Exactly what libpcre2 10.46 matches: same `[start, end)`
for every subject and every start offset, positive and negative, ahead and behind, and any number
of lookarounds in the pattern, in sequence, in alternatives, inside groups and under repeats of the
host. This holds for patterns that are NOT hosted too (they run as before).

**P4. A pattern with an inadmissible lookaround.** It keeps the engine the default gives it
(`vm`), and it answers as libpcre2 does. The lever neither refuses it nor changes its answer.

**P5. An admitted lookaround beside another reason for the VM.** The pattern stays `vm` (the other
reason is named in `RX_ENGINE_WHY`) and answers as libpcre2 does.

**P6. Start offsets.** With `search_from = n`, the match is the leftmost one starting at or after
`n`; a hosted lookbehind reads the subject BEFORE `n` (`(?<=ab)c` on `abc` from 2 matches `[2,3)`),
a lookahead reads to the end of the subject. A subject with no match answers `nomatch`.

**P7. UTF.** Under `-e utf8` a hosted lookaround counts and reads CHARACTERS, not bytes, and
offsets in the answer are byte offsets: `(?<=..)x` on `éx` is `nomatch` (one character before `x`)
and, without `-e utf8`, `[2,3)` (two bytes). The case and word-set options compose (`-i`, `--ucp`).
Ill-formed subjects are not promised here.

**P8. Never-match.** A pattern whose lookaround makes a match impossible (`ab(?<=cb)`,
`(?=ab)ac`) is hosted, answers `nomatch` for every subject and start offset, and under the lever
`build/pcrec-harness ... --emit-facts --pattern 'ab(?<=cb)'` lists the fact `never_matches` with
value `empty-machine` (`docs/spec/facts_listing.md` §4.1.2¶12; the default lists `no`). The
artifact's `RX_DFA_SCAN` reads `"empty"` (`docs/spec/match_api.md` §6.3.4).

**P9. Size.** A hosted pattern is charged to the existing caps; there is no new limit
(`docs/spec/limits.md` §3.3.3¶1, §3.3.4¶3, §8.4, §8.5¶3b). Two caps can stop a large hosted
pattern, and each has an `--engine=auto` outcome and an `--engine=dfa` outcome:
- **The DFA state cap (32000 states).** Over it with `--engine=auto` (the default engine choice) the
  compile does not fail: the artifact is `vm`, `RX_ENGINE_WHY` is
  `dfa overflowed: >32000 states at pattern offset 0`, and the answers are libpcre2's. Over it with
  `--engine=dfa` the compile is refused (exit 1):
  `pcrec: pattern too complex for the DFA engine (>32000 states; try --engine=vm) (pattern offset 0)`.
- **The emitted-size cap (1,000,000 bytes of emitted C source by default).** A pattern under the
  state cap whose DFA artifact is still over this cap, after pcrec has dropped what it can drop
  without changing an answer: with `--engine=auto` the compile does not fail; the DFA is declined
  and the artifact is `vm` (`RX_ENGINE_SEL` `size-cap-retry`, `RX_VM_PREFILTER` `none`), and
  `RX_ENGINE_WHY` has the form `dfa over the emitted-size cap: N bytes (limit CAP) at pattern offset 0`,
  N being the declined artifact's size in bytes (a variable part) and CAP the cap (1000000 here).
  With `--engine=dfa` the compile is refused (exit 1) with the emitted-size refusal, whose form is
  `pcrec: pattern too large: N bytes of emitted C source (limit CAP, ...) ... (pattern offset 0)`
  (the advice text between is not promised). The VM artifact of the auto decline answers as
  libpcre2 does for every subject it answers; it may give up (a typed error return) on a subject the
  DFA would have answered, and never answers wrongly (`limits.md` §8.4¶4a), so a cell on such an
  artifact accepts a give-up but not a wrong answer.
- Under both caps a hosted pattern can still be large: a size warning on stderr
  (`pcrec: warning: large artifact: ...`) and `note:` lines about what was dropped, with exit 0 and
  engine `dfa`, are not a failure.
- The bands are ordered by pattern size: under both caps the engine is `dfa` for both engine
  choices; over the size cap and under the state cap the size-cap rows; over the state cap the
  state-cap rows. Section 3.6 gives N values that land in each band.

**P10. Excluding shape A: a start anchor beside a hosted LOOKBEHIND.** A pattern whose start is
anchored (`^`, `\A`, `\G`, `(?m)^`, outside every lookaround body) and which has a lookbehind the
lever would host compiles with engine `vm` (answers as libpcre2). `RX_ENGINE_WHY` names the
EARLIEST DFA-excluding or product node of the pattern (`docs/spec/tuning.md` §2.32 row 2: "naming
the earliest DFA-excluding or product node"): the form is `(\?<=...) at pattern offset N` when that
node is a lookbehind, N being that node's pattern offset. When a lookaround EARLIER in the pattern is
itself such a node, that one is named, with its own spelling and offset (for `^(?=ab)(?<=ab)a` the
name is `(\?=...) at pattern offset 1`, the lookahead, not the lookbehind). `--engine=dfa` is refused
with the same naming: `pcrec: (?<=...) requires the VM engine, which --engine=dfa excludes (pattern
offset N)`, with `(?=...)` in place of `(?<=...)` where the earliest node is a lookahead. The anchor
itself is not the named node. A start anchor beside a hosted LOOKAHEAD ALONE does not exclude it
(`^(?=ab)a` is `dfa`).

**P11. Excluding shape B: a hosted lookaround beside a Unicode word boundary.** Under
`-e utf8 --ucp` (the Unicode word set) a pattern that has a hosted lookaround AND a `\b` or `\B`
outside lookarounds is refused (exit 1, no output file):
`pcrec: a lookaround beside a word boundary over the Unicode word set is not supported yet; restrict the word set with (?aW) (pattern offset N)`,
N the offset of the hosted lookaround. Restricting the word set (`(?aW)` before the `\b`, or at the
pattern's start) or dropping `--ucp` makes the same pattern compile, hosted, with libpcre2's
answers. The refusal applies only to this combination under the lever.

**P12. The default (no lever) is unchanged.** Every compile without the lever gives the engine,
the answers, the messages and the artifact it gave before the lever existed; in particular a
lookaround of P2 is `vm` (`RX_ENGINE_WHY` `(\?=...) at pattern offset N`), and
`--engine=dfa` without the lever on such a pattern is refused with the P10 message form. Its
answers equal the lever's and libpcre2's.

## 3. Worked examples

Each row: pattern (subject, from, flags) -> engine under the lever; the answer under the lever,
under the default, and libpcre2's (all identical in every row). Engine under the default is `vm`
unless the row says `dfa`. All RUN.

### 3.1 Hosted (P2, P3, P6)

| pattern | subject (from) | lever engine | answer |
|---|---|---|---|
| `a(?=bc)` | `xabcx` | dfa | `[1,2)` |
| `a(?=bc)` | `xabx` | dfa | nomatch |
| `a(?!bc)` | `abc` | dfa | nomatch |
| `a(?!bc)` | `abcad` | dfa | `[3,4)` |
| `(?<=ab)c` | `zabc` | dfa | `[3,4)` |
| `(?<=ab)c` | `zac` | dfa | nomatch |
| `(?<!ab)c` | `abc` | dfa | nomatch |
| `(?<!ab)c` | `zbc` | dfa | `[2,3)` |
| `(?<=ab\|cde)f` | `xcdef` | dfa | `[4,5)` |
| `(?<=ab\|a)c` | `ac` | dfa | `[1,2)` |
| `(?=a{1,3}b)a` | `aaab` | dfa | `[0,1)` |
| `(?=a{1,3}b)a` | `aaaab` | dfa | `[1,2)` |
| `(?<=a{2,3})b` | `aab` / `ab` | dfa | `[2,3)` / nomatch |
| `(?<![a-c]{2})d` | `abd` / `ad` | dfa | nomatch / `[1,2)` |
| `(?<=\d{2})x` | `12x` | dfa | `[2,3)` |
| `(?<=a.)c` | `a\nc` (newline) | dfa | nomatch |
| `(?s)(?<=a.)c` | `a\nc` | dfa | `[2,3)` |
| `a(?=b)(?=bc)` | `abc` | dfa | `[0,1)` |
| `a(?=b)(?!bd)` | `abc` | dfa | `[0,1)` |
| `(?<=a)(?<=ba)c` | `bac` | dfa | `[2,3)` |
| `(?<=ab)c\|(?<=de)f` | `def` | dfa | `[2,3)` |
| `x(?=ab)\|y(?<=ay)` | `zay` | dfa | `[2,3)` |
| `a(?=bc)\|d(?<=cd)` | `cd` | dfa | `[1,2)` |
| `x*(?<=ab)c` | `abxc` | dfa | nomatch |
| `(?<=ab)c*` | `zabcc` | dfa | `[3,5)` |
| `(?<=ab){2}c` | `abc` | dfa | `[2,3)` |
| `(?<=ab)\bc` (the `\b` is outside the lookaround) | `ab c` | dfa | nomatch |
| `(?<=ab)` | `ab` | dfa | `[2,2)` |
| `(?<!ab)` | `ab` | dfa | `[0,0)` |
| `(?=ab)` | `xab` | dfa | `[1,1)` |
| `(?!ab)` | `ab` | dfa | `[1,1)` |
| `(?<=ab)c\b` with `-e utf8` | `abc` / `abcd` | dfa | `[2,3)` / nomatch |
| `(?i)(?<=AB)c` | `abc` | dfa | `[2,3)` |
| `(?<=ab)c` with `-i` | `ABC` | dfa | `[2,3)` |
| `(?<=ab)c` with `-e utf8 --ucp` | `abc` | dfa | `[2,3)` |

### 3.2 Start offsets (P6)

| pattern | subject | from | lever engine | answer |
|---|---|---|---|---|
| `(?<=ab)c` | `abc` | 2 | dfa | `[2,3)` |
| `(?<=ab)c` | `abc` | 3 | dfa | nomatch |
| `(?<=ab)c` | `zabc` | 1 | dfa | `[3,4)` |
| `(?<=ab)c` | `abcabc` | 3 | dfa | `[5,6)` |
| `(?<!ab)c` | `abc` | 2 | dfa | nomatch |
| `(?!ab)` | `abab` | 1 | dfa | `[1,1)` |
| `(?<=a)(?=b)` | `ab` | 1 | dfa (default also dfa) | `[1,1)` |

### 3.3 UTF (P7); subjects are UTF-8, offsets in bytes

| pattern, flags | subject (from) | lever engine | answer |
|---|---|---|---|
| `(?<=é)x`, `-e utf8` | `éx` | dfa | `[2,3)` |
| `(?<=é)x`, `-e utf8` | `ex` | dfa | nomatch |
| `(?<=é)x`, `-e utf8` | `éx` (2) | dfa | `[2,3)` |
| `(?<=é)x`, no `-e` (the pattern's é is two literal bytes, matched as two units; RUN: libpcre2 10.46 and build/pcrec agree) | `éx` | dfa | `[2,3)` |
| `(?<=\x{e9}\|ab)x`, `-e utf8` | `éx` | dfa | `[2,3)` |
| `(?<=.)x`, `-e utf8` | `éx` | dfa | `[2,3)` |
| `(?<=..)x`, `-e utf8` | `éx` | dfa | nomatch |
| `(?<=..)x`, no `-e` | `éx` | dfa | `[2,3)` |
| `(?<!é)x`, `-e utf8` | `éx` | dfa | nomatch |
| `a(?=é)`, `-e utf8` | `aé` | dfa | `[0,1)` |
| `a(?!é)`, `-e utf8` | `aéa` | dfa | `[3,4)` |
| `a(?=\x{20ac})`, `-e utf8` | `a€` | dfa | `[0,1)` |
| `(?<=\x{20ac}{1,2})x`, `-e utf8` | `€€x` | dfa | `[6,7)` |
| `(?<=\x{1F600})x`, `-e utf8` | `😀x` | dfa | `[4,5)` |
| `(?<=[^a]{2})b`, `-e utf8` | `éb` / `ééb` | dfa | nomatch / `[4,5)` |
| `(?<=[é])x`, `-e utf8` | `éx` | dfa | `[2,3)` |
| `(?<=[^é]{2})x`, `-e utf8` | `aéx` | dfa | nomatch |
| `(?i:(?<=É))x`, `-e utf8` | `éx` | dfa | `[2,3)` |
| `(?aW)(?<=ab)c\b`, `-e utf8 --ucp` | `abc é` | dfa | `[2,3)` |

### 3.4 Not hosted, same answers (P4, P5): engine `vm` under the lever AND the default

| pattern | subject | answer | why not hosted |
|---|---|---|---|
| `(?=(a))a` | `a` | `[0,1)` | capture in body |
| `(?=a+b)a` | `aab` | `[0,1)` | unbounded repeat |
| `a(?=.*b)` | `axxb` | `[0,1)` | unbounded repeat |
| `(?<=a(?=b))b` | `ab` | `[1,2)` | nested lookaround |
| `(?<=(?<=a)b)c` | `abc` | `[2,3)` | nested lookaround |
| `(?=(?=a)a)a` | `a` | `[0,1)` | nested lookaround |
| `(?<=a(?!b))c` | `ac` | `[1,2)` | nested lookaround |
| `(?!(?<=a)b)b` | `ab` | nomatch | nested lookaround |
| `(?>a(?=b))b` | `ab` | `[0,2)` | atomic group |
| `(?*a(?=b))ab`, `(*napla:a(?=b))ab` | `ab` | `[0,2)` | non-captured nested lookahead |
| `(a)(?<=\1)b` | `aab` | `[1,3)` | backreference |
| `a(?=b$)` | `ab` / `ab\n` | `[0,1)` / `[0,1)` | assertion in body |
| `a(?=b\b)` | `ab` | `[0,1)` | assertion in body |
| `(?<=\Aab)c` | `abc` | `[2,3)` | assertion in body |
| `(?<=^a)b` | `ab` | `[1,2)` | assertion in body |
| `(a)(?=b)` | `ab` | `[0,1)` | capture OUTSIDE (P5; `RX_ENGINE_WHY` is `capture group at pattern offset 0`) |

### 3.5 Never-match (P8)

| pattern | subject | answer |
|---|---|---|
| `ab(?<=cb)` | `ab` | nomatch (lever `dfa`, default `vm`) |
| `(?=ab)ac` | `ac` | nomatch (lever `dfa`, default `vm`) |
| `a(?!a)(?=a)` | `aa` | nomatch (`dfa` both) |

The `--emit-facts` row for `ab(?<=cb)` under the lever, columns `fact, grain, epoch, status, used,
value, why`: `never_matches	pattern	E2	derived	no	empty-machine`; without the lever the
`value` column reads `no`. RUN.

### 3.6 Size (P9)

`(?<=[^a]{N})a|(?<=[^b]{N})b|(?<=[^c]{N})c|d` under the lever, RUN at main `168ac86f2`
(`--features all`; the byte figures are of the declined or refused artifact against the default cap
1000000):

| N | `--engine=auto` | `--engine=dfa` |
|---|---|---|
| 8 | `dfa` (91304 bytes) | `dfa` |
| 16 | `dfa`, with the stderr size warning, exit 0 | `dfa`, same warning |
| 20 | `dfa`, warning and `note:` lines, exit 0 (802319 bytes) | `dfa`, same |
| 21 | `dfa`, warning and `note:` lines, exit 0 (930519 bytes) | not run |
| 22 | `vm`, `RX_ENGINE_WHY` `dfa over the emitted-size cap: 1100484 bytes (limit 1000000) at pattern offset 0` | refused, exit 1: `pcrec: pattern too large: 1100476 bytes of emitted C source (limit 1000000, ~182 KB .o). Lower a repeat count, try --unroll=1, or raise --max-emit-bytes; ... (pattern offset 0)` |
| 24 | `vm`, `RX_ENGINE_WHY` `dfa over the emitted-size cap: 1452059 bytes (limit 1000000) at pattern offset 0` | refused, exit 1, `pattern too large: 1452051 bytes of emitted C source (limit 1000000, ...)` |
| 28 | `vm`, `... 2347495 bytes (limit 1000000) ...` | refused, `... 2347487 bytes ...` |
| 31 | `vm`, `... 3209829 bytes (limit 1000000) ...` | refused, `... 3209821 bytes ...` |
| 32 | `vm`, `RX_ENGINE_WHY` `dfa overflowed: >32000 states at pattern offset 0` | refused, exit 1: `pcrec: pattern too complex for the DFA engine (>32000 states; try --engine=vm) (pattern offset 0)` |
| 33 | `vm`, `dfa overflowed: >32000 states at pattern offset 0` | refused, same state-cap message |

So on this pattern the bands are: N <= 21 `dfa`; N = 22..31 the emitted-size cap; N >= 32 the state
cap. (The byte figures are measured, not promised; the engine, the why FORM and the refusal FORM
are.) The N = 24 auto artifact stamps `RX_ENGINE_SEL` `size-cap-retry` and `RX_VM_PREFILTER` `none`.

With N = 32, a subject of 33 `x` followed by `b` answers `[33,34)`, and 31 `x` followed by `bd`
answers `[32,33)`, under the lever, the default, and libpcre2. RUN. With N = 24 (size-cap band),
25 `x` followed by `b` answers `[25,26)` and 23 `x` followed by `bd` answers `[24,25)`, under the
lever with `--engine=auto` (engine `vm`), the default (`vm`) and libpcre2. RUN.

### 3.7 Excluding shapes (P10, P11)

RUN, under the lever unless noted:

| command | result |
|---|---|
| `--pattern '(?<=ab)c\|^d'` | `vm`; `RX_ENGINE_WHY` `(\?<=...) at pattern offset 0`. Answers: `abc` -> `[2,3)`, `dc` -> `[0,1)`, `zd` -> nomatch |
| same with `--engine=dfa` | refused: `pcrec: (?<=...) requires the VM engine, which --engine=dfa excludes (pattern offset 0)` |
| `--pattern '\Gab(?<=cb)'` | `vm`; `RX_ENGINE_WHY` names `(\?<=...) at pattern offset 4`; `ab` -> nomatch |
| `--pattern '(?m)^(?<=a\n)b'` | `vm`; `a\nb` -> `[2,3)` |
| `--pattern '^(?=ab)(?<=ab)a'` | `vm`; `RX_ENGINE_WHY` `(\?=...) at pattern offset 1` (the earliest node, the lookahead, not the lookbehind at offset 7) |
| same with `--engine=dfa` | refused, exit 1: `pcrec: (?=...) requires the VM engine, which --engine=dfa excludes (pattern offset 1)` |
| same WITHOUT the lever, `--engine=auto` and `--engine=dfa` | the same two results (`vm`, why `(\?=...) at pattern offset 1`; refusal naming `(?=...)`, offset 1, exit 1) |
| `--pattern '^(?<=ab)c' --engine=dfa` | refused with the same message form, `(pattern offset 1)` |
| `--pattern '^(?=ab)a'` (lookahead) | `dfa`, also under `--engine=dfa` |
| `--pattern '^(?<=a)b\|c'` (one-character body) | `dfa` (not a hosted lookaround) |
| `-e utf8 --ucp --pattern '\b(?<=ab)c'` | refused, the P11 message, `(pattern offset 2)` |
| `-e utf8 --ucp --pattern '(?<=ab)c\b'` | refused, the P11 message, `(pattern offset 0)` |
| `-e utf8 --ucp --pattern '(?<=ab)c\B'` | refused, the P11 message, `(pattern offset 0)` |
| `-e utf8 --ucp --pattern 'a(?=bc)\b'` | refused, the P11 message, `(pattern offset 1)` |
| `-e utf8 --ucp --pattern '(?<=ab)c\|\Bd'` | refused, the P11 message, `(pattern offset 0)` |
| `-e utf8 --pattern '(?<=ab)c\b'` (no `--ucp`) | compiles, `dfa`; `abc` -> `[2,3)` |
| `-e utf8 --ucp --pattern '(?aW)(?<=ab)c\b'`, and `'(?<=ab)c(?aW)\b'` | compiles, `dfa` |
| `--ucp --pattern '(?<=ab)c\b'` (byte subjects) | compiles, `dfa` |
| `-e utf8 --ucp --pattern 'a(?=bc)\w'` | compiles, `dfa` (no word boundary) |
| `-e utf8 --ucp --pattern '\bx(?<=\bx)'` | refused, with a message naming the word boundary and the lookbehind (the body holds `\b`, so it is not a hosted lookaround; this is the same message the compile gives without the lever) |
| `-e utf8 --ucp --pattern '(?<=ab)c\b'` WITHOUT the lever | refused: `pcrec: a word boundary over the Unicode word set needs the character-stepped DFA, and (?<=...) at pattern offset 0 needs the VM engine, which cannot read that word set yet; restrict the word set with (?aW) (pattern offset 8)` |

### 3.8 The default (P12)

RUN: without the lever, `a(?=bc)` is `vm` with `RX_ENGINE_WHY` `(\?=...) at pattern offset 1`;
`--engine=dfa --pattern '(?<=ab)c'` is refused `pcrec: (?<=...) requires the VM engine, which
--engine=dfa excludes (pattern offset 0)`; with the lever the same command compiles to `dfa`.
`(?<=a)b`, `(?=a|b)a`, `(?:a(?=b))+b`, `(?<=a)b?c` and `a(?=b)b|a(?!b)c` are `dfa` with and
without the lever (one-character bodies).

## 4. Refusals that the lever does not change

The lever changes no refusal except P11 and creates none beyond it. These hold with and without
it (RUN; pcrec's sentence quoted, libpcre2's own refusal code beside):

| pattern | pcrec | libpcre2 |
|---|---|---|
| `(?<=a+)b` | `pcrec: every alternative of a lookbehind must have a bounded length (this one is unbounded) (pattern offset 0)` | error 125 |
| `(?<=a{1,300})b` | `pcrec: every alternative of a lookbehind must match at most 255 characters once any alternative's length varies (this one can match up to 300) (pattern offset 0)` | error 200 |
| `(?=a\K)a` | `pcrec: \K is not allowed inside a lookaround (pattern offset 0)` | error 199 |

## 5. Stated divergence from libpcre2 10.46

**S1. A zero-count section vanishes inside a lookbehind** (the owner's ruling of 2026-12-02,
`zero-count-accept: width`). A repeat counted `{0}` inside a lookbehind contributes nothing to its
length, so pcrec ACCEPTS lookbehinds libpcre2 refuses. RUN, with and without the lever, engine
`vm` (the body holds an unbounded repeat so it is not hosted):
`(?<=(?:a+){0}x)y` on `xy` answers `[1,2)`; libpcre2 refuses the pattern (error 125). The bounded
variant `(?<=(?:a{1,300}){0}x|b{1,2})y` on `by` answers `[1,2)` in both, engine `dfa` under the
lever. Cells where pcrec accepts and libpcre2 refuses are exempt from the answer gate; no other
exemption exists.

**S2. Diagnostic wording** (D26): none of pcrec's sentences above is promised to equal PCRE2's.
Only that a refusal happens where stated, with exit 1 and no artifact.

## 6. What this extract does not promise

Ill-formed UTF subjects; speed; the size of artifacts other than P9's caps; behaviour of consuming
conditions (`&`) or capture-bearing lookaround bodies (not hosted, P2); anything about
`build/pcrec`'s own flags beyond P1.
