# checkers_d27_extract.md — the [CHECKERS] blinded author's extract (RE-CUT for the lookaround default flip)

RE-CUT by lane u3d27 (blinded; D27) FROM THE SPEC alone: `docs/spec/tuning.md` §2.32 (row 2 and ¶¶1-5) and §2.57,
`docs/spec/cli.md` §1.13¶1, `docs/spec/limits.md` §3.3.4a, `docs/spec/match_api.md` §6.3.3 (the engine stamps) and
§6.3.4, `docs/spec/facts_listing.md` §4.1.2¶12; the earlier cut (main `31fb0ea54`, observations under an internal
lever) supplies only the pattern/answer worked examples of section 3, whose answers are libpcre2's and do not move.
Every promise below that earlier said "under the lever" now says "by default"; "the deny" is
`-fno-long-lookaround-dfa` (tuning.md §2.57), which restores the VM-side behaviour. Each changed promise quotes the
spec sentence it stands on.

The blinded author (D27) gets THIS FILE (plus the spec files named in "How to drive it"). It states the PROMISE: which
patterns are hosted as checker products BY DEFAULT, what they match, what is refused, and how to run them. It says
nothing about how pcrec computes any of it. A pcrec message quoted below is quoted exactly; its WORDING is not promised
(D26), only that the refusal happens, at the stated place.

**Marks.** Worked examples carry **RUN** (observed on the earlier cut's build; the answers are libpcre2's and
engine-independent) or **PROMISED** (written from the spec). "libpcre2" is 10.46 and is the answer gate. "The
default" is a compile with no flag beyond the encoding/options a cell names; "the deny" adds
`-fno-long-lookaround-dfa`.

Subject offsets are BYTE offsets; a match is `[start, end)`.

## 1. How to drive it

Both `build/pcrec` and `build/pcrec-harness` take the same flags for these promises (both built by `make`); the cells
drive `build/pcrec-harness`. The lookaround syntax needs `--features all` (or `--features lookaround`) on every compile;
without it the compile refuses with `(?<...) requires module 'lookaround'`.

Compile (add `-e utf8`, `--ucp`, `-i`, `--engine=dfa|vm|auto`, `-fno-long-lookaround-dfa` as a cell needs):

    build/pcrec-harness -p rx --features all -o gen.c --pattern 'PATTERN'
    build/pcrec-harness -p rx --features all -fno-long-lookaround-dfa -o gen.c --pattern 'PATTERN'   # the deny

Match, whole subject searched from 0 (`--emit-main` adds a `main`):

    build/pcrec-harness -p rx --features all --emit-main -o gen.c --pattern 'a(?=bc)'
    gcc -O1 -o m gen.c && ./m xabcx        # prints "match 1 2" (exit 0) or "nomatch" (exit 1)

Match from a start offset: compile WITHOUT `--emit-main` and link this driver (the public search entry,
`docs/spec/match_api.md` §3.1: `rx_search(subject, length, search_from, spans)`; the match may start at or after
`search_from` and a lookbehind may read text before it):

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

The engine: `grep -n 'define RX_ENGINE' gen.c` prints `#define RX_ENGINE "dfa"` or `"vm"`; for a VM artifact
`#define RX_ENGINE_WHY "..."` and `RX_ENGINE_SEL "..."` (`docs/spec/match_api.md` §6.3.3). A lookaround is "hosted" exactly
when the artifact's engine is `dfa` BECAUSE of it (the same pattern under the deny says `vm`).

libpcre2: compile with `PCRE2_UTF` for `-e utf8`, `PCRE2_UCP` for `--ucp`, `PCRE2_CASELESS` for `-i`, and match from the
offset; compare `[start, end)`.

## 2. The promises

**P1. There is no lever; the deny is public.** The internal word `--harness=product` is refused by every binary as an
unknown option (exit 1, no output file). The deny `-fno-long-lookaround-dfa` is an ordinary flag of `build/pcrec` and
`build/pcrec-harness` (tuning.md §2.57: "`-fno-long-lookaround-dfa` ... Denies the DFA's checker product for a LONG
lookaround"). `build/pcrec` and `build/pcrec-harness` give the same artifact for the same default compile.

**P2. Admission: which lookarounds are hosted.** Spec: tuning.md §2.32¶1 row 2 `applies`: "the body is capture-free,
assertion-free, cut-free and reference-free, with every repeat bounded; a body row 1 admits takes row 1 first unless
`-fno-ctx-node` denies it", and `action`: "the lookaround (and the non-atomic and alpha spellings ...) hosted as a
checker product on the DFA ... and a compile selects the DFA unless another construct excludes it". BY DEFAULT a
lookaround is hosted (the artifact's engine is `dfa`, provided nothing ELSE in the pattern needs the VM) when its body
- has no capture group, no lookaround nested in it, and no assertion in it (`^`, `$`, `\b`, `\B`, `\A`, `\z`, `\G`);
- has no atomic group or possessive quantifier, no backreference, no subroutine call, no callout, no variable and no `\K`;
- has every repeat bounded (`{n,m}`, `?`; no `*`, `+`, `{n,}`);
- and the lookaround is positive or negative, ahead or behind, in the spellings `(?=` `(?!` `(?<=` `(?<!` (the alpha
  and non-atomic spellings behave alike).
The compile may DECLINE the lookaround DFA (limits.md §3.3.4a¶2, quoted in P9): then the artifact is the deny's. Which
patterns cross the cells budget is not stated for a given pattern except through P9's size bands; a cell that expects
`dfa` here therefore ALSO accepts the decline (engine `vm`, `RX_ENGINE_SEL` `declined-lookaround-dfa`), and the
answer must be libpcre2's either way.
A body that is just one single-character set (`(?<=a)`, `(?=a|b)`, `(?<=[ab])`) is not affected by the deny: tuning.md
§2.57¶1: "a one-character `(?<=a)b` stays on the DFA (row 1) until `-fno-ctx-node` also denies row 1".

**P3. What a hosted pattern matches.** Exactly what libpcre2 10.46 matches: same `[start, end)` for every subject and
start offset, positive and negative, ahead and behind, any number of lookarounds, in sequence, in alternatives, inside
groups and under repeats of the host. This holds for the deny's artifact and for patterns that are NOT hosted too.
tuning.md §2.57¶2: "ANSWER-IDENTICAL ... as answers, not as give-ups": a VM artifact may give up (a typed error return)
where the DFA answers; it never answers wrongly.

**P4. A pattern with an inadmissible lookaround.** It is `vm` by default and under the deny (row 2's `applies` is not
met), and answers as libpcre2 does. Default refusals of `--engine=dfa` name the offending construct (cli.md §1.13¶1).

**P5. An admitted lookaround beside another reason for the VM.** The pattern stays `vm` (the other reason is named in
`RX_ENGINE_WHY`) and answers as libpcre2 does. tuning.md §2.32 row 2: "A capture group a match can set, a recursion or a
call the compiler does not splice is such a construct by its own rule, unchanged by the row".

**P6. Start offsets.** With `search_from = n`, the match is the leftmost one starting at or after `n`; a hosted
lookbehind reads the subject BEFORE `n` (`(?<=ab)c` on `abc` from 2 matches `[2,3)`), a lookahead reads to the end of the
subject. A subject with no match answers `nomatch`.

**P7. UTF.** Under `-e utf8` a hosted lookaround counts and reads CHARACTERS, not bytes, and offsets in the answer are
byte offsets: `(?<=..)x` on `éx` is `nomatch` and, without `-e utf8`, `[2,3)`. tuning.md §2.32¶2: "Under `-e utf8` every
member must be ASCII ... so such a set takes row 2". The case and word-set options compose (`-i`, `--ucp`). Ill-formed
subjects are not promised here.

**P8. Never-match.** A pattern whose lookaround makes a match impossible (`ab(?<=cb)`, `(?=ab)ac`) answers `nomatch`
for every subject and start offset, and by default `--emit-facts` lists `never_matches` with value `empty-machine`
(facts_listing.md §4.1.2¶12: "`empty-machine` where the machines the compile built admit no match", "on a DFA artifact
and on a VM hybrid alike"; "a compile that built no machine (a VM artifact with no prefilter ...) reads `no`"). The
artifact's `RX_DFA_SCAN` reads `"empty"` (match_api.md §6.3.4). Under the deny the fact is `no`, or `empty-machine` if a
hybrid's prefilter machines show it: the spec does not say which, so the deny's value is accepted as either (AMBIGUOUS).
A pattern that CAN match never reads `empty-machine` (¶12: "`no` never means the pattern can match").

**P9. Size and the decline.** A hosted pattern is charged to the existing caps and to the cells budget (limits.md
§3.3.4a¶1: "`PCREC_MAX_LOOKAROUND_DFA_CELLS` (16,384) bounds a compile attempt whose lookaround the DFA hosts ... It is a
selection knee: crossing it never refuses a compile by itself"). limits.md §3.3.4a¶2: "Crossing either test, or any
other DFA-side limit of such an attempt (the state ceilings ..., the subset budgets ..., and the emitted-size caps of
§8), DECLINES the lookaround DFA: the compile is retried as under `-fno-long-lookaround-dfa` ..., and ships that
compile's artifact, which differs from it only in the stamps: `<PREFIX>_ENGINE_SEL "declined-lookaround-dfa"` and a
`<PREFIX>_ENGINE_WHY` naming the limit ... Under `--engine=dfa` the retry ends as that deny's compile ends, so where the
deny refuses the pattern, the decline refuses it with the same diagnostic." match_api.md §6.3.3: `RX_ENGINE_WHY` is one of
`lookaround DFA: lower bound <lb> cells > budget <limit>`, `lookaround DFA: <n> cells > budget <limit>`, `lookaround DFA: `
+ the crossed limit's own text (no `dfa overflowed: `), or `lookaround DFA: emitted size <bytes> > <limit> bytes`, each
followed by ` at pattern offset 0`; and "`declined-lookaround-dfa` OUTRANKS every later value" (tuning.md §2.17¶4), so
by default a hosted pattern past a size or state cap is NEVER stamped `size-cap-retry` or given a `dfa overflowed` WHY.
So, by default:
- **`--engine=auto`:** a decline is exit 0, engine `vm`, `RX_ENGINE_SEL` `declined-lookaround-dfa`, one of the four WHY
  texts. A pattern whose DFA artifact is over the 1,000,000-byte emitted-size cap, or over the 32000-state cap, IS
  declined (the size/state caps are DFA-side limits). Within both caps the spec does not say whether the cells budget is
  crossed: dfa and decline both hold (AMBIGUOUS).
- **`--engine=dfa`:** a decline is REFUSED, exit 1, no output, with the deny's diagnostic: `pcrec: (?<=...) requires the VM
  engine, which --engine=dfa excludes (pattern offset N)` (the pattern's first lookbehind or lookahead per P10's deny
  naming; `(pattern offset 0)` for section 3.6's pattern). Never `pattern too large` or `pattern too complex`.
- The VM artifact of a decline answers as libpcre2 does for every subject it answers; it may give up on a subject the DFA
  would have answered and never answers wrongly (tuning.md §2.57¶2; limits.md §8.4¶4a).
- Under both caps and the budget a hosted pattern can still be large: a size warning on stderr and `note:` lines with
  exit 0 and engine `dfa` are not a failure.

**P10. Excluding shape A: a start anchor beside a hosted LOOKBEHIND.** tuning.md §2.32 row 2: "a pattern that routes to
the attempt form (a start anchor `^`, `\A`, `\G` outside every lookaround body) beside a product LOOKBEHIND selects the
VM, naming the earliest node the DFA excludes, the product lookbehind itself when no earlier one does (`(?<=...) at
pattern offset N`; `--engine=dfa` refuses with `(?<=...) requires the VM engine, which --engine=dfa excludes`). A
lookaround the row hosts is never itself named as a reason". cli.md §1.13¶1: "it names the earliest the DFA excludes,
never a lookaround the DFA hosts". So BY DEFAULT: such a pattern is `vm` (answers as libpcre2); `RX_ENGINE_WHY` is
`(\?<=...) at pattern offset N` (or `(\?<!...)` for a negative one), N the offset of the product LOOKBEHIND, even
when a hosted LOOKAHEAD stands earlier (for `^(?=ab)(?<=ab)a` the name is the lookbehind at offset 7, NOT the lookahead at
offset 1: the lookahead is hosted); `--engine=dfa` is refused naming that lookbehind: `pcrec: (?<=...) requires the VM
engine, which --engine=dfa excludes (pattern offset N)`. The anchor itself is not named. A start anchor beside a hosted
LOOKAHEAD ALONE does not exclude it (`^(?=ab)a` is `dfa`). UNDER THE DENY every lookaround is a VM need, so the earliest
lookaround is named, ahead or behind (`^(?=ab)(?<=ab)a` names `(?=...)` at offset 1; refusal `(?=...) ... (pattern
offset 1)`): the earlier cut's naming.

**P11. Excluding shape B: a hosted lookaround beside a Unicode word boundary.** tuning.md §2.32 row 2: "a product
lookaround beside a word boundary over the Unicode word set (`-e utf8 --ucp`) is refused (`a lookaround beside a word
boundary over the Unicode word set is not supported yet; restrict the word set with (?aW)`)". By default, under
`-e utf8 --ucp` a pattern that has a hosted lookaround AND a `\b` or `\B` outside lookarounds is refused (exit 1, no
output file) with that message, `(pattern offset N)` N being the hosted lookaround's offset. Restricting the word set
(`(?aW)` before the `\b`, or at the start) or dropping `--ucp` makes the same pattern compile, hosted, with libpcre2's
answers. A one-character lookaround is the context node, not row 2 (tuning.md §2.32¶5 for the deny-only reach). Under the
DENY the same pattern is refused with the character-stepped message of section 3.7's last row (tuning.md §2.32¶5).

**P12. The deny restores the VM.** tuning.md §2.57¶1-2: "Denied, the walk passes row 2 and such a lookaround keeps its
VM sub-match (row 3), the program this compiler emitted before the checker product ... a pattern whose only
DFA-excluding construct is such a lookaround compiles to the DFA with the row and to the VM under the denial;
`--engine=dfa` with the denial refuses." So under the deny a lookaround of P2 is `vm` (`RX_ENGINE_WHY` `(\?=...) at
pattern offset N`) and `--engine=dfa` is refused with the P10 message form; its answers equal the default's and
libpcre2's. By default (no deny) the same patterns are `dfa` (or declined, P9).

## 3. Worked examples

Each row: pattern (subject, from, flags) -> engine BY DEFAULT; the answer by default, under the deny, and
libpcre2's (all identical in every row). Engine under the deny is `vm` unless the row says `dfa`. A row's `dfa`
default also accepts the cells-budget decline (P2). Answers RUN on the earlier cut; engines PROMISED from the spec.

### 3.1 Hosted (P2, P3, P6)

| pattern | subject (from) | default engine | answer |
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

| pattern | subject | from | default engine | answer |
|---|---|---|---|---|
| `(?<=ab)c` | `abc` | 2 | dfa | `[2,3)` |
| `(?<=ab)c` | `abc` | 3 | dfa | nomatch |
| `(?<=ab)c` | `zabc` | 1 | dfa | `[3,4)` |
| `(?<=ab)c` | `abcabc` | 3 | dfa | `[5,6)` |
| `(?<!ab)c` | `abc` | 2 | dfa | nomatch |
| `(?!ab)` | `abab` | 1 | dfa | `[1,1)` |
| `(?<=a)(?=b)` | `ab` | 1 | dfa (default also dfa) | `[1,1)` |

### 3.3 UTF (P7); subjects are UTF-8, offsets in bytes

| pattern, flags | subject (from) | default engine | answer |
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

### 3.4 Not hosted, same answers (P4, P5): engine `vm` by default AND under the deny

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
| `ab(?<=cb)` | `ab` | nomatch (default `dfa`, deny `vm`) |
| `(?=ab)ac` | `ac` | nomatch (default `dfa`, deny `vm`) |
| `a(?!a)(?=a)` | `aa` | nomatch (`dfa` both) |

The `--emit-facts` row for `ab(?<=cb)` BY DEFAULT, columns `fact, grain, epoch, status, used, value, why`:
`never_matches	pattern	E2	derived	no	empty-machine`; under the deny the `value` column reads `no` (or `empty-machine`,
P8: AMBIGUOUS).

### 3.6 Size (P9)

`(?<=[^a]{N})a|(?<=[^b]{N})b|(?<=[^c]{N})c|d`, `--features all`. The earlier cut measured the PRODUCT's DFA artifact at
N <= 21 under the emitted-size cap, N = 22..31 over it (1,100,484 bytes at N = 22) and N >= 32 over the 32000-state
cap. Those byte/state figures are of the product DFA and are not promised; what the spec promises (P9) is the decline
once ANY DFA-side limit is crossed:

| N | default `--engine=auto` | default `--engine=dfa` |
|---|---|---|
| 4..21 | `dfa`, OR the decline (the cells budget is not stated per pattern: AMBIGUOUS) | `dfa`, OR refused as the deny refuses |
| 22..40 | exit 0, `vm`, `RX_ENGINE_SEL` `declined-lookaround-dfa`, WHY `lookaround DFA: ... at pattern offset 0` (the DFA is past the emitted-size cap, then the state cap) | refused, exit 1: `pcrec: (?<=...) requires the VM engine, which --engine=dfa excludes (pattern offset 0)` |

The deny's compile (the VM) at any N answers as libpcre2 does. With N = 32, a subject of 33 `x` followed by `b` answers
`[33,34)`, and 31 `x` followed by `bd` answers `[32,33)`; with N = 24, 25 `x` + `b` answers `[25,26)` and 23 `x` + `bd`
answers `[24,25)`: by default (engine `vm`, declined), under the deny (`vm`) and libpcre2. A VM artifact may give up on a
subject; it never answers wrongly.

### 3.7 Excluding shapes (P10, P11)

By default unless noted (answers RUN on the earlier cut, engines and names PROMISED from tuning.md §2.32 row 2 and
cli.md §1.13¶1):

| command | result |
|---|---|
| `--pattern '(?<=ab)c\|^d'` | `vm`; `RX_ENGINE_WHY` `(\?<=...) at pattern offset 0`. Answers: `abc` -> `[2,3)`, `dc` -> `[0,1)`, `zd` -> nomatch |
| same with `--engine=dfa` | refused: `pcrec: (?<=...) requires the VM engine, which --engine=dfa excludes (pattern offset 0)` |
| `--pattern '\Gab(?<=cb)'` | `vm`; `RX_ENGINE_WHY` names `(\?<=...) at pattern offset 4`; `ab` -> nomatch |
| `--pattern '(?m)^(?<=a\n)b'` | `vm`; `a\nb` -> `[2,3)` |
| `--pattern '^(?=ab)(?<=ab)a'` | `vm`; `RX_ENGINE_WHY` `(\?<=...) at pattern offset 7`: the product LOOKBEHIND, never the hosted lookahead at offset 1 |
| same with `--engine=dfa` | refused, exit 1: `pcrec: (?<=...) requires the VM engine, which --engine=dfa excludes (pattern offset 7)` |
| same UNDER THE DENY, `--engine=auto` and `--engine=dfa` | `vm`, why `(\?=...) at pattern offset 1`; refusal naming `(?=...)`, offset 1, exit 1 (every lookaround is a VM need under the deny) |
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
| `-e utf8 --ucp --pattern 'a(?=bc)\w'` | compiles (`dfa`, or the decline: the budget is not stated), no word boundary |
| `-e utf8 --ucp --pattern '\bx(?<=\bx)'` | refused, a message naming the word boundary and the lookbehind (the body holds `\b`, so it is not hosted; default and deny alike) |
| `-e utf8 --ucp --pattern '(?<=ab)c\b'` UNDER THE DENY | refused: `pcrec: a word boundary over the Unicode word set needs the character-stepped DFA, and (?<=...) at pattern offset 0 needs the VM engine, which cannot read that word set yet; restrict the word set with (?aW) (pattern offset 8)` (tuning.md §2.32¶5) |

### 3.8 The deny restores the VM (P12)

Under the deny, `a(?=bc)` is `vm` with `RX_ENGINE_WHY` `(\?=...) at pattern offset 1`; `--engine=dfa --pattern '(?<=ab)c'`
is refused `pcrec: (?<=...) requires the VM engine, which --engine=dfa excludes (pattern offset 0)`; by default the same
commands compile to `dfa` (or decline, P9). `(?<=a)b`, `(?=a|b)a`, `(?:a(?=b))+b`, `(?<=a)b?c` and `a(?=b)b|a(?!b)c` are `dfa`
by default and under the deny (one-character bodies, row 1).

## 4. Refusals the flip does not change

The default flip changes no refusal except P11, P9's `--engine=dfa` decline and P10's naming. These hold by default and
under the deny (RUN; pcrec's sentence quoted, libpcre2's own refusal code beside):

| pattern | pcrec | libpcre2 |
|---|---|---|
| `(?<=a+)b` | `pcrec: every alternative of a lookbehind must have a bounded length (this one is unbounded) (pattern offset 0)` | error 125 |
| `(?<=a{1,300})b` | `pcrec: every alternative of a lookbehind must match at most 255 characters once any alternative's length varies (this one can match up to 300) (pattern offset 0)` | error 200 |
| `(?=a\K)a` | `pcrec: \K is not allowed inside a lookaround (pattern offset 0)` | error 199 |

## 5. Stated divergence from libpcre2 10.46

**S1. A zero-count section vanishes inside a lookbehind** (the owner's ruling of 2026-12-02,
`zero-count-accept: width`). A repeat counted `{0}` inside a lookbehind contributes nothing to its
length, so pcrec ACCEPTS lookbehinds libpcre2 refuses. RUN, by default and under the deny, engine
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
