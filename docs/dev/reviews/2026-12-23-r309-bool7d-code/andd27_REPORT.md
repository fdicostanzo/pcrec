# andd27: spec-first tests of `&` and `&~`

Files, all in `/home/pcrec/projects/pcrec/worktrees/andd27-cell/tests/bool_ops_d27/`:
- `cases.tsv`: 302 patterns, 1626 cases.
- `run_bool_ops_d27.sh`: the runner.
- `make_cases.py`: an extra file. It holds the two judges and writes `cases.tsv`; the runner does not need it.

Result: 294 patterns pass and 8 fail, with exit code 1. JOBS=1 and JOBS=3 print the same bytes.
Every answer pcrec gave was the expected one. The failures are one crash (3 patterns), one refusal the page
does not list (4) and one message out of order (1).

## Failures

1. **The generated program reads outside its tables and crashes. The `&` is not needed.**
   - Shortest form, default options: `[^a]aa?$` on `aaaa` gives SIGSEGV (`[^a]a{0,2}$` is the case kept).
     Expected: no match. `\D\d{0,2}$` on `1111` crashes too.
   - With `&`: `(?:[^a]a{0,2}&~x)\z` and the same with `$`, on `aaaa`.
   - Seen with `$`, `\Z` and `\z`; `[^a]a?$` and `[^a]a{0,2}` without the end anchor are fine. It stays under
     `--engine=dfa`, `-fno-memfn-simd`, `--tune=min-size` and `--tune=max-speed`.
   - In the generated C (`RX_DFA_SCAN "rev-end"`): the backwards scan's fold of a counted run sets
     `reverse_state = 65535` (dead) when the run is full, then does `goto rx_revend_scan_views`. That label uses
     the state as a table index without testing for dead. AddressSanitizer and UBSan report the read.
   - Random patterns over `a b c` ending in `$` or `\z`, subjects up to 5 characters: 37 of 2206 without `&` crash,
     and 30 of 2193 with it.
2. **An `&` inside a lookaround is refused**: `(?=a&a)a` gives "(?=...) needs the VM engine, which cannot run '&'".
   Four cases, one for each kind of lookaround.
   - 7.4p1 names the bodies that need the VM (a capture, assertion, cut, reference or unbounded repeat) and says
     the DFA runs "every other body". 7.13p4 has no row for this. It is a clean refusal, not a wrong answer.
   - If the refusal is intended, 7.13p4 needs a row for it and 7.4p1 an exception.
3. **Two faults in one pattern: not the first message of the table.** `a~&` has an empty operand (row 1) and a
   misplaced `~` (row 2). The message is row 2's; 7.13p4 says "the first of these messages that applies".
   `&a~` gives row 1, so the leftmost fault seems to win.

## UNDECIDED

- `a&(?:~b)` and `a&(?:~b&~c)` compile, with the right answers.
  - Reading 1: refused, because "at least one operand must be without `~`" (7.13p2) and "only complements" (7.13p4).
  - Reading 2: `A&(?:B&C)` is one chain and `A` is positive. `neither` in core.md needs this reading.
  - The two cases accept either outcome. `a&x(?:~b)` and `a&(?:b|~c)` are refused, as both readings say.
- `^(?:P&~Q)` where Q alone is over 32,000 states: the message is the table machine's, not the "behind a start
  anchor" one. The page does not say which machine a filter is. The case kept is `^(?:P&.*)`, which gives the
  anchor message.
- `a&~(b)` without `--no-captures`: can a match set a group inside a complement? pcrec refuses. No case.
- `(?-i)a&b`: is an option that changes nothing "in force"? pcrec compiles it. No case.
- `a$\n?&.*`: `$` is at the edge or before the final newline on every path. pcrec compiles it. No case.

## Sentences that were unclear

- 4.3p1, "an iteration that matches the empty string ends the repetition", does not hold for a repeat with a maximum.
  `(?:|aa|b|a){0,2}?(?:(?<=aab)|(?<=xa))` on `xaab` is `[1,2)` in libpcre2 and in pcrec; by the sentence it is
  `[1,4)`. 1.2p1 makes libpcre2's answer the right one, so the sentence needs "without a maximum".
- 7.13p4, "the offset of the construct it is about": for an empty operand, an inline option in force and an `&` inside
  a filter, the page does not say which character that is. Those cases check the message only.

## What was tested

- Search, search from 1, find-all and match-at-0. Whole value is a pattern written `(?:P)\z` or `\A(?:P)\z`.
- The driver also requires `_search` with NULL caps, `_match_caps` and `_next_n` to agree with the main entries.
- Every topic of the brief's list, including core.md's worked lines that are plain regex.
- Limits: table states, states behind `^`, NFA states, and a lookaround over the cells budget beside an `&`, with the
  same lookaround without an `&` as the control.
- Expected answers: judge 1 enumerates the ways to match in 4.2's order. Judge 2 is libpcre2 with a callout after
  the operand that takes the text, plus `re.fullmatch` for the filters. 1394 of 1523 answers have both. The rest
  are mostly patterns with an anchor in that operand, and rest on judge 1 alone. I read through the find-all
  answers by eye. Two answers (6000-character lookbehind) and all refusals are by hand.
- Beyond the suite: 8700 random patterns with an `&`, 228,200 cases, in `tmp/fuzz`. One crash (failure 1) and no wrong
  answer. The one mismatch was judge 1 following 4.3p1 by the letter; the judge was then changed.
- The runner exits 1 on a wrong expected value, an empty or missing cases file, a failing CC, a missing pcrec, a
  pcrec that writes nothing, and a worker that dies. The suite was also run under ASan and UBSan: the same 8 fail.

Not tested: 7.13p5 (`.rxt` definitions; `rxt_format.md` is not in the cell), the subset-element, context-set and
emitted-size rows of limits 3.3.3p3, ill-formed UTF-8, and the library entry.

## Disclosure

- Injected at start and not used for expectations: the repository's root CLAUDE.md, the user's CLAUDE.md, the memory
  index, five commit subjects, and the list of agent names.
- After the first expectations were written, I corrected cases that asked for more than the page promises (a
  five-filter pattern with `.{1,40}`, `RX_ENGINE_SEL "selected"`, `-o` with `--emit-ir`, the two UNDECIDED items above
  that have cases). No expected match answer was taken from pcrec.
- For failure 1 I read the C that pcrec generated, not pcrec's source. I opened nothing in src/, tests/ or docs/ of the
  repository, or its git history.
