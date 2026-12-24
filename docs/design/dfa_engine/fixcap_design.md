# Fixed-place captures reported by the DFA (stage 1 of DFA captures, no extra pass)

## The owner's page

**What it is.** In `foo(bar)` the group always sits 3 to 6 characters after the match starts. pcrec runs a third pass
(the backtracking engine) over the match only to write down that constant. This step stops doing so: when every group
sits at a fixed distance from the match's start or end, the DFA finds the match and the groups are filled by addition.
`foo(bar)`, `x([a-z]*)`, `^(\d+)$` and `(a)+b` qualify. `(GET|POST) (\S+)` does not (the word has two lengths), nor
does `(a)|b` (the group is not always set); those stay exactly as they are.

**Who it reaches.** Of the 877 patterns in our test and bench sets that use the backtracking engine only because of a
group, 458 move. The other 419 stay as they are.

**What it gives and what it costs** (instructions counted, not time; the 458 patterns, new against today):

| | change, typical | patterns that get worse |
|---|---|---|
| size of the compiled matcher | 58 % smaller (all together 3.6 MB -> 1.8 MB) | 4, two of them by 80 to 90 KB (`(\p{L}+)$`) |
| search that finds the match | 49 % fewer instructions | 5, by at most 14 % |
| find-all over dense matches | 48 % fewer | 3, by at most 29 % |
| search through 4 KB with no match | 28 % fewer | 6, two of them x2.3 (long strings of character classes) |
| "does it match HERE?" (no search) | **18 % more** | **304 of 458**: typically 28 more instructions on about 80; on a long run of one character up to x4 |

The last row is the real cost. The backtracking engine tests the bytes directly; the DFA looks each byte up in a table.
Every pattern WITHOUT a group already pays this today: the new matcher is, byte for byte, the one the same pattern gets
without its group, plus the lines that fill the groups.

**What it opens.** Some patterns pcrec REFUSES today would compile: a group beside `&` (`(a+)b&a*b`), and a group
beside a Unicode word boundary (`(*UCP)\b(ab)\b`). Seven `&` patterns were checked on 32,450 texts: no wrong answer.
For the predicate work this is groundwork more than result: of 52 predicate-shaped patterns looked at, NONE has all
its groups at fixed places (a JSON field sits after other fields of varying length). Those need the later step, which
builds on this one.

**Questions**

1. `captures-build-go`: may this be built? Four steps, each landing alone: groundwork that changes no matcher; a way to
   list the groups of a composed pattern; the patterns refused today; then the 458, which land only after a timing run
   of 2 to 5 hours in one night. My recommendation: yes.
2. `match-here-cost`: your rule is that no kind of use may get slower, and "does it match HERE?" does. Is that loss
   accepted for these patterns, given the other rows? My recommendation: yes, up to a stated line (35 % on average;
   above it the timing brings it back to you). There is a cure: for a pattern of one fixed length, test the bytes
   directly. Written by hand for `foo(bar)` it takes 70 instructions, against 165 for the table and 74 today. It would
   also help about 1,080 patterns without groups, so I would make it its own later item, outside this build.
3. `group-zero-reach` (for the step after this one, `(?<0>...)`; nothing here waits for it): with `\d(?<0>\d)` on
   `123`, the first match reports the `2`. May the next match use that `2` as its leading digit and report `3`?
   PCRE2 has both behaviours: `\d\K\d` says no (reports `2`), `(?<=\d)\d` says yes (`2`, `3`). My recommendation: no,
   like `\K`; it is what a plain scan from the end of the last report does. One result to know, the same under both:
   `"(?<0>[^"]*)"` on `"a" "b"` reports `a`, then the SPACE between the strings, then `b`, because the closing quote
   was not reported and may open the next match.

---

STATUS: DESIGN, PROPOSED, for review; NO BUILD GO for section 9's U4 (lane capdesign, 2026-12-24, at main e9732fa00).
U1, U2, U3 are on main. This text replaces revisions 1-3; the reviews that shaped them are r228, r230, r231, r233, r240.
SCOPE (D208 add. 6, the owner): "the capture optimization that doesn't require an extra pass of any kind". No finish
pass, no tag in any machine, no backreference on the DFA. Evidence: `docs/dev/lanes/capdesign_evidence/` (this
revision), `dfa_captures/fixcap_*` (the model, its oracle and the older census).

## 0. Goals

| # | goal | who benefits | measurable form |
|---|---|---|---|
| G1 | a pattern whose groups are all fixed functions of the match span leaves the VM hybrid | its callers | 458 census patterns become `RX_ENGINE "dfa"`; section 6 shows no search or find-all cell slower than its floor |
| G2 | one engine-neutral per-group record, read by every consumer | the later tagged stage, group 0, predicate labels | no second derivation (grep at review); a new source of a group's place is one row of 4.3's table |
| G3 | every other artifact is untouched | everyone | the identity gate's movers equal the manifest exactly |
| G4 | programs refused today only for a fixed group compile | predicate track, `bool-ops`, UCP users | section 3.3's witnesses compile and answer right |

Priority on conflict: G3 > G1 > G4 > G2. Non-goals: groups at varying places; a change to any scan; a new engine value;
making match-here cheaper (4.6).

## 1. Today, and what moved since the design was written

A captures pattern compiles to a VM hybrid: the DFA's forward walk finds E, its reverse walk finds S, then the VM runs
over [S, E] only to write group slots. `(a){0}b` (a dead group) is already a DFA artifact with `RX_NCAPS 2`.

Every site U4 names was looked up on today's tree. All still exist; what differs from the design's text:

| site | then | today |
|---|---|---|
| override and `island_refuse` re-tests | own walks | read `caps_verdict` (U1) |
| the success writers | four plus a loop | one, `pcrec_emit_dfa_success`; `emit_group0` is the only group-0 write in the DFA emitters (U2), so the one-writer census gate would be green now |
| the fact | planned | built, `src/facts/groups.c`, with arms for the `&` operand node and the wide-class node |
| `sr_captures` (select_engine.c) | did not exist | NEW reader: a refusal row of `&`; calls `forces_captures`, so U4's row changes it too (3.3) |
| character-stepped DFA | refused captures | still does, through the same row (3.3) |
| lookaround on the DFA | a design | landed; an admitted pattern with a group-free lookaround builds the checker product, as its `--no-captures` twin does |
| compound (match-split) | "decline a part with fixed groups" | the parts fill the groups through the one writer and answer right; the decline is DROPPED (4.2) |
| free public option bits | 5 | 26 |

## 2. The fact

### 2.1 Definition (per group, engine-neutral; built)

For each group g the first row that applies wins:

| value | when | a consumer |
|---|---|---|
| `tracked (read:delivered)` | g is a destination slot (`deliver_to[]`) of a delivering call the pruning walk REACHES. The callee's own exported groups are not destinations | today's tracking |
| `dead` | no emitted code sets g: every occurrence is under a zero-count repeat, or it has none | writes unset |
| `fixed (bs, ks)..(be, ke)` | g has one live occurrence; every node from the root to it is a concatenation, a group, an atomic group or a repeat with minimum >= 1 (so g is set on every accepting path, and in a repeat by the last iteration); and EACH endpoint, on its own, is a constant number of bytes from S or from E | writes `S + k` or `E - k` |
| `tracked (reason)` | else | today's tracking |

REASON ORDER, as built: `unset-path`, `lookaround`, `repeated`, `width`, `read`, `start-reset`, `callout`. The path reason
is the first met from the root, so the outer construct wins (`(?=(a)|b)x` lists `lookaround`). `verb` joins with its first
producer (pcrec refuses every backtracking verb today).

A pattern is RESOLVED when no group is `tracked`. The definition quantifies over every accepting path, so it holds for
any match: the leftmost-first match, the notempty retry's, and an anchored match at a caller's position. That is what
makes it engine-neutral, and why it leaves out patterns whose groups are fixed only by priority.

CANONICAL SPELLING, per endpoint: "S when S-fixed, else E".

REPEATS. A repeat ENCLOSING g adds `(count - 1) x body width` to g's S offset when both are fixed, and 0 when the body's
width is 0 whatever the count. A repeat BEFORE g adds `count x width` under the same conditions.

WIDTHS are bytes. In utf8 a class is fixed only when all members (folded members under caseless) encode to one length.
A spliced call has its callee's width; a linked call is not fixed. Zero-width nodes are 0. An `&` chain has its left
operand's widths; a group inside a filter operand is tracked. The walk is O(n).

Worked: `foo(bar)` S+3..S+6; `x([a-z]*)` S+1..E-0; `(a)+b` E-2..E-1; `(?:(a)b){3}` S+4..S+5; `(a|bc)d` S+0..E-1;
`(a|bc)(d|ef)` tracked (width) twice; `(a)|b` tracked (unset-path); `(?i)x(k)y` in utf8 S+1..E-1 (the Kelvin sign moves
neither end); `(?i)k(a)k` in utf8 tracked (width).

### 2.2 The general shape

Each boundary is `at (anchor, k)` or unresolved, over a declared anchor table: `match-start` (+k) and `match-end` (-k)
are produced and consumed; `boundary (h, start|end)` (another group's edge, or the end of a varying node) is declared
and belongs to the later stage. A later consumer reads two things off the record: the SET STILL TO FIND (demanded minus
resolved, per group) and, for an unresolved boundary, the nearest resolved anchors around it.

HOME: the `facts.def` row `group_offsets`, epoch E1, before engine selection, its first consumer. No fact deny (it would
empty the fact for the listing too); the lever is a harness row (4.4). The tree now derives widths in four places;
the register row for one width primitive with a unit column keeps its trigger, a second byte-width reader.

### 2.3 Its controls, and the kind bit it feeds (built)

- The E2 seal re-runs the walk on the LOWERED tree, where a multi-byte class is a tree of byte classes, and must get
  the same value; a difference is an internal error.
- `PF_KIND_LIVE_CAPTURE` is derived: some group is not `dead`. The fact and `pcrec_has_live_capture` share one per-node
  function, `pcrec_live_arm`, for every descent decision, so the two cannot differ. A delivering call under `{0}` is
  never reached: all its groups are `dead` (`tests/rxtsource/fixtures/deliver_zerocall.rxtin`).
- THE ORACLE is libpcre2, never the C walk. For this revision the C fact's own values for all 503 resolved
  captures-only patterns were checked on 1,461,904 texts, 1,600,059 matches, in three match loops: 0 mismatches; 16
  patterns matched on no text (contradictory lookarounds such as `((?=abc)z)`, and long `\10` forms).

## 3. Population, recounted on today's tree

### 3.1 The census (`recount.py`: pcrec's test corpus and pcrec-bench, 6,740 patterns)

| | then | today |
|---|---|---|
| on the VM only because of captures | 820 | **877** |
| every group resolved | 456 | **503** (461 plain, 5 byte, 27 utf8, 10 from the bench) |
| - admitted by section 5's rule | - | **458** (431 plain and bench, 5 byte, 22 utf8) |
| - resolved, declined by section 5's rule | - | 45 |
| some group tracked, stays VM | 364 | 374 (`unset-path` first 211, `width` 163; 38 have group 1 resolved) |
| captures AND another reason, stays VM | 914 | 921 |

Next reason of the 921: `\1` 267, `(?<=` 153, `\k<name>` 82, `(?=` 74, `(?1)` 40, `\g{-1}` 39, `(?>` 33, `\2` 29, `(?!` 25,
possessive 22, the rest under 20 each. Of the 57 patterns new to the population most come from the lookaround and
possessify suites, whose lookarounds and possessives now run on the DFA. Three patterns differ from the Python model,
which read `\10`, `\12` before the groups as backreferences; PCRE2 and pcrec read them as octal there. The C fact is right.

### 3.2 Movers in `RX_ENGINE_WHY`, no route change

Of the 921: 76 have every group resolved and take the next row's text; 34 have group 1 resolved and name the first
TRACKED group instead; 811 do not move. (U3 measured 105 / 26 / 783 of 914; pin the new numbers, by name, at the build.)
In the captures-only set the 38 declined patterns above move the same way, and an admitted pattern under
`--engine=vm` reads "--engine=vm".

### 3.3 Programs refused today that compile

These are not in the census: it counts what compiles. They have no VM twin, so nothing can get slower.

- `&` with fixed groups in the LEFT operand: refused today with "captures need the VM engine, which cannot run '&'".
  Seven patterns against a brute-force model of `pattern_language.md` §7.13¶1a: 32,450 texts, 0 differences
  (`refused_today.py`). A group inside a filter operand stays refused, with today's text.
- A fixed group beside a UCP word boundary in utf8: refused today with "needs the character-stepped DFA, which has no
  captures". `(*UCP)\b(ab)\b` and `(*UCP)\b(\w+)\b` compile and gave the right span on one text each. That is a smoke
  test, not proof: U4c owes the libpcre2 comparison.

### 3.4 Predicate-shaped patterns (the earlier count, unchanged)

Of 52 patterns (one-field JSON lines, k-fold conjunctions, the state-growth families) 0 are resolved: a field sits
after a varying prefix. With the `boundary` anchor (2.2) all 16 single-field rows would be. This is the population the
tagged stage is for, and the reason U4 is groundwork there.

## 4. The DFA consumer

### 4.1 What changes for an admitted pattern

`RX_ENGINE "dfa"`, `RX_NCAPS` = groups + 1 as today, no VM program, and on every success path the groups written from the
found span. Checked on all 503 trial artifacts: with the group lines and the slot-count declarations taken out, the
program IS the `--no-captures` artifact's (`twin.py`, 503 of 503).

- OVERFLOW: a pattern whose DFA is too large takes today's fallback to the VM, at today's size
  (`x([a-z]{20})y`, `(?:foo|bar).{0,40}(baz)`). Under `--engine=dfa` it is refused as today.
- GIVE-UPS: a DFA cannot give up, so a VM give-up on an admitted pattern becomes an answer. One way only (D158).
- `--engine=dfa`: every RESOLVED pattern compiles, section 5's declines included (the caller asked); one with a tracked
  group is refused as today.

### 4.2 Sites U4 touches

| site | what | how |
|---|---|---|
| `analyses[]` row `captures`, `forces_captures` | ROW | returns no constraint when the pattern is resolved and section 5 admits it; a new `caps_verdict` value, FIXED. Its WHY names the first TRACKED group |
| the selection loop's per-row pointer tests | REMODEL FIRST | architecture register row 54, whose trigger is exactly this new verdict: the analyses table gains a recorded-value column. Lands in U4a |
| `sr_captures` | reads the recorded verdict | "resolved", not section 5: no VM to decline to |
| `emit_dead_group_fill`, `emit_anchored_match_caps_def` | 4.3's table | the writer reads the fact |
| `emit_compound.c`'s part-group unset fill | folded into the writer (r233 F10) | a part with fewer groups than the whole. U4a |
| `a1_attempt_all` (match-split) | AS-IS | each part finds the whole match, so its span fills the groups: checked on 4 split patterns, 34 cells, all equal to today's answers. Witnesses: `(?:^\|,)(ab)$`, `(?:^\|b)a(c)\z` |
| `ir_refusals[]` (`--emit-ir`) | ROW | a fourth text: every slot is unset or derived from the span |
| the decline ladder | ROW | section 5's condition 3, beside the overflow row |
| `harness_levers.def` | ROW | 4.4 |
| lowering choice, [NEVER-MATCH], `emit_iter.c` | AS-IS | the values move, the code does not |

Not needed at this stage: a new finish act, a machine output field, a lowering record. Each returns with the tagged stage.

### 4.3 The fill, as first-match tables

Per artifact and caller:

| row | applies | writes |
|---|---|---|
| `none` | the search fill, and no group is reported or the route is the VM | nothing |
| `unset-loop` | every group `dead`; or the artifact never matches; or the anchored caller with no group | today's loop, byte for byte, its comment block included |
| `per-group` | some group `fixed` | one pair of lines per group; no comment block |
| (none) | a tracked group on a reachable success path | internal error |

Per group: `dead` -> unset, unset; `fixed` -> the writer's start or end expression, plus or minus k. The later stage adds
a row whose source is a register; group 0 becomes a row too (section 7).

### 4.4 Observable and forceable (D46)

`RX_ENGINE` with `RX_NCAPS` reports the choice; `--emit-facts` shows each group's place. No new stamp: with one route per
engine it would repeat `RX_ENGINE`. FORCEABLE by one test-only lever, `no-group-offsets`: the captures row then answers
today's question. It is the timing twin. No public flag: D195 admits one only for something that can be slower on
real input. IF the owner accepts `match-here-cost`, exactly that ships, so D195's condition is met: main rules whether
to spend one of the 26 bits; until then a caller has `--engine=vm`.

### 4.5 Checks and pins

THE MANIFEST is produced by the model and checked by libpcre2, never by the C fact; a disagreement is named. Arms:
census (each row's own options; regenerated for the 503, the three octal rows entered by hand), gate (the identity
gate's: byte, std1 modules) and today (dead-group and never-match artifacts, never movers). The gate arm accounts for
every row as ASSERTED (236 of 446, a floor), REFUSED (210, exact) or UNREAD (13, by name); re-measured today: unchanged.

- Identity: `run_vm_identity.sh` check (3) reads the manifest; `run_recursion_identity.sh` re-pins FILEPIN and ABASEPIN.
- Rewritten checks, each a reader of "DFA with groups means dead groups": `run_codegen_tests.sh` [M4.4];
  `run_nomatch_caps.sh` (count split into dead-only and span, each floored); `run_anchored_diff.sh` section 2 (admitted
  witnesses added); `run_dfa_stamps.sh` (never-match artifacts keep the unset loop, 9); four `run_ir_listing.sh`
  goldens; `floors.tsv` floor j; the 19 files naming "capture group at pattern offset", mover by mover.
- One-writer census (r233 F2): `[0][0] = (ptrdiff_t)` occurs in the DFA emitters only inside `emit_group0`, and the
  per-group spelling only inside the fill. Red on S1135's hand-written shape.
- WITNESSES, one per arm of the arithmetic: S-fixed, E-fixed, mixed, last iteration, fixed count, zero-width body
  (`a(?:())+b?`), utf8 classes of 2, 3, 4 bytes, `x(.)y`, caseless admit and decline, dead beside fixed, a group-free
  lookaround, `_match_caps`, find-all with an empty match (under `--engine=dfa`), one row per decline of section 5, the
  two compound patterns, 3.3's programs, the delivered and zero-count calls (listing and route).
- SABOTAGE still owed: the span row writing unset; `_match_caps` not using the writer; the lever ignored; the never-match
  clause dropped; the delivered set keyed on the callee's groups (caught by U4b's listing); each condition of section 5
  dropped. Landed with U3: S4546-S4555.
- SPEC HUNKS found by grep (`NCAPS|forces the VM|cannot run captures|needs captures|captures is refused|refuses a pattern
  with captures` over docs/spec, docs/guide, lib, cli, README.md). Substance: `match_api.md` §5¶3, §5.4¶3, §6¶3, §6.3.3,
  §3.3¶1; `pattern_language.md` §4.5¶1 and §7.13¶3a-¶4; `tuning.md`'s `--engine` row; `cli.md` §1.13¶1; `facts_listing.md`;
  `lib/pcrec.h`'s NCAPS comment; the guide's and README's "captures need the VM"; addenda to D42 item 2 and D44 item 6.

### 4.6 A cheaper match-here (not part of U4)

On a pattern of one fixed length the search already tests a candidate's bytes directly; match-here walks the table
instead. Replacing the walk by that test, by hand (`hand_here.py`; instructions VM / DFA / direct):

| pattern | match | mismatch at the last byte | mismatch at the first byte |
|---|---|---|---|
| `foo(bar)` | 74 / 165 / 70 | 65 / 147 / 58 | 56 / 90 / 56 |
| `(cat)xcat` | 72 / 180 / 69 | 62 / 162 / 58 | 55 / 84 / 56 |
| `(a\|b)[0-9]c` | 80 / 128 / 75 | 69 / 110 / 64 | 57 / 84 / 58 |

It is smaller too (`foo(bar)` 2,175 -> 1,698 bytes). Reach: 160 of the 458, and 1,077 of today's 3,816 group-free DFA
artifacts. It is a new optimization, so under the hold on new optimizations (D212 add. 1) it needs the owner's word and
its own row. It does nothing for the long-run loss (section 5.2).

## 5. Losses, and the rule that decides admission

### 5.1 The rule

A captures-only pattern moves to the DFA when all three hold; else it stays on the VM as today.

1. **Every group is dead or fixed** (the fact).
2. **The pattern cannot match the empty text** (the E1 fact `nullable`). Such a pattern has no DFA pre-check today, so
   there is no third pass to remove and the VM is often already cheap. 32 patterns. They gain on average (search 0.84)
   but 11 of 32 lose, `(a*)$` and `(a*)\z` x2.0 to x2.4 on a long match.
3. **Match-here is one bounded attempt.** When the artifact's match-here would be a SEARCH from the caller's position
   whose result is then checked, over a start that no anchor fixes, one call reads the rest of the text: `(^a|b)c`
   179 -> 82,024 instructions at 4 KB (known issue K238). 14 patterns (one also under 2): 9 with `^`, `\G` or `(?m)^` on
   only some branches, 5 whose anchored machine is over its cap. Known only after the machines are built, so it is a
   row of the decline ladder, like overflow. It goes away when K238 is cured; [ENG-ABS-CARET] and [WIDE-CLASS-STEP] do so.

Conditions 2 and 3 CHOOSE between two engines. They do not apply where there is no VM (`&`, the character-stepped DFA) or
under `--engine=dfa`.

BIG TABLES. No size threshold is proposed. The hybrid already carries the search tables; what a DFA artifact adds is
the anchored machine, capped at 4,096 states, against the VM program it drops. Four of 458 grow: `(\p{Xwd})` 115 ->
207 KB and `(\p{L}+)$` 140 -> 219 KB, the others by 5 and 7 %. The two large ones are exactly the class D227 rules out
("a big table for a small gain"). They go
to the character-stepped DFA when that rule is built; the test belongs there, on the class, not on captures. If U4d
lands first they move and stay large until then: its landing note names both. Constructed worst cases: `([a-z]{1,2000})@`
7.3 -> 40.5 KB (prose find-all 27,644 -> 765 instructions), `[ab]*a[ab]{10}(c)` 30 -> 52 KB; compile time stays under 0.06 s.

### 5.2 What the 458 gain and lose (instructions, trial against today; every match and slot equal in every cell)

| cell | patterns | mean ratio | worst | worse by > 4.4 % |
|---|---|---|---|---|
| object size | 458 | 0.42 | 1.79 | 4 |
| search, the match alone | 458 | 0.51 | 1.14 | 5 |
| find-all, the match alone | 458 | 0.62 | 1.13 | 6 |
| search, one match in 256 B / 4 KB | 267 | 0.59 / 0.72 | 1.93 / 2.30 | 6 / 6 |
| search, no match, 256 B / 4 KB | 451 | 0.70 / 0.72 | 2.23 / 2.33 | 6 / 6 |
| find-all, dense, 4 KB | 267 | 0.52 | 1.29 | 3 |
| search / find-all in prose, 4 KB | 267 | 0.75 / 0.77 | 2.05 | 5 / 5 |
| search / find-all, long match | 80 | 0.44 / 0.45 | 0.97 | 0 |
| **match-here, at a match** | 458 | **1.18** | 2.77 | **304** |
| **match-here, no match** | 451 | **1.05** | 2.00 | **295** |
| match-here, long match | 80 | 0.90 | 4.08 | 37 |

(Mean = geometric. A cell is missing where the pattern has no such text: no filler, no unbounded repeat.)

- MATCH-HERE. At a match the difference is +28 instructions at the median and +75 at the 90th percentile (today about
  80); at a mismatch +17 and +30. On a long run it is per byte: `(a+)$` 1,876 -> 5,216 over about 300 characters, because
  the VM has a tight loop for one repeated class and the DFA makes a table step (about 6 against 17 per byte). Table
  steps are DEPENDENT loads, so time may be worse than instructions: section 6 times it.
- SEARCH, no or rare match, x1.4 to x2.3: six patterns of one fixed length made of wide classes
  (`([aeiou])[bcdfg][hjklm]...`, `(?<g>\b\w)(?&g)*`, `(\w+?(?:\b|))`). The window search tests every position where the
  hybrid's DFA walk takes one step per byte. The group-free twin makes the same choice today, so this is a question
  about THAT choice, not about captures. They are timed one by one (section 6), not excluded beforehand.

## 6. The timing rule (written before any data; gates U4d only)

**What is compared.** MOVED: the default build. TWIN: the same tree and pattern with `--harness=no-group-offsets`, today's
artifact. TWIN again as a third arm, in the same window (the null). All at `--features all`, pinned tier, the dev box,
quiet. One variable. The lever's gate line proves beforehand that TWIN is today's artifact.

**Patterns: 58**, listed by name with the manifest's hash in a file committed before the window.
- THE SET, 50: the 10 admitted bench patterns, and 40 corpus byte patterns: the 10 lowest by sha256 of the pattern text in
  each of the four search forms (window search, unanchored, reverse-from-end, start-anchored).
- GUARDS, 8, each judged alone in ONE named regime. No match: the two worst class strings, `(?<g>\b\w)(?&g)*`,
  `(\w+?(?:\b|))`. Dense find-all: `(b|c)`, `(?i)(q)r`. One match in 4 KB: `(a)(?=b)`,
  `((?:a(?!b)|ab)(?:cd){0,3}b)` (the lookaround machine).
- utf8 is not timed: the writer and the walks are the same code, and no utf8 floor exists. Its instruction counts stand.

**Regimes: 4.** (S) search, one match near the end of 4 KB; (N) search, no match, 4 KB; (F) find-all, dense short matches,
4 KB; (H) match-here at a match. A pattern with no text for a regime is listed "empty".

**Cells.** Per regime, one cell: the geometric mean over the set of each pattern's MOVED/TWIN ratio of medians (the
bench's O-129 answer to I-187). The FLOOR of the cell is measured, not borrowed: the same mean of TWIN2/TWIN1,
resampled over the patterns 10,000 times; the floor is the 95th percentile of its distance from 1, and never under 1 %.

| row | applies | verdict |
|---|---|---|
| 0 | the control fails: TWIN2's trial sums multiplied by 1.06 do not read SLOWER in S, N or F; or TWIN2 against TWIN1 reads SLOWER | the cell decides nothing; re-run it once, then the owner |
| 1 | S, N or F: mean above 1 + floor | SLOWER: U4d does not land; the owner sees both sides |
| 2 | H: mean above **1.35** | the owner's `match-here-cost` answer does not cover it: back to him with the number |
| 3 | a guard: MOVED median > TWIN median + TWIN's IQR AND ratio > 1.044, in the run and in one re-run | that pattern and its class go to the owner before any narrowing (D212) |
| 4 | otherwise | passes |

ALSO REPORTED, never a verdict: every pattern above 1.2 in any regime, and the multiplied record at 1.08 and 1.10 (what
the window can see). WITHOUT a yes on `match-here-cost`, H is judged by row 1, and U4d will most likely not land as it is.
1.35 is a choice made now: the instruction mean is 1.18, and the margin is for the dependent loads. Guards: 8 cells at
the bench's measured 0.73 % chance rate give a false alarm in about 6 % of windows, and the re-run removes nearly all.

**Machine time.** The bench measured 0.5 to 1.1 minutes per pattern and arm for 2 to 3 regimes at `--trials 5 --budget 20`.
At four regimes about 0.75 to 1.65: 58 patterns, 3 arms = **2.2 to 4.8 hours, one night window**. (All 458 would be 17 to
38 hours; the bench's 11 to 25 hours for 456 patterns is at 2 to 3 regimes.) A scratch-tier run of two patterns first
checks the estimate.

## 7. Group 0 at a fixed place: `(?<0>B)` (the next unit; not designed here)

`A(?<0>B)C` matches `ABC` and REPORTS only B (D193). In PCRE2 every spelling of a group named 0 is an error, so no valid
pattern changes meaning. When B's edges are fixed it needs no new mechanism.

**From U4, unchanged:** the fact's definition (group 0 asks the same question of the same walk), the writer's table and
start/end expressions, the admission row, the lever pattern, the listing, the identity manifest, the one-writer gate.
`\d(?<0>\d)` is simply "group 0 = S+1..E-0".

**Its own:** the parse; the refusal of a second one on a path (sequence, repeat; alternation is a maximum), at the
second's offset; refusing `\K` in the same pattern (two rules for one start); a path without one reports the whole
match; what `_match` returns as its length; and the find-all rules below.

**The find-all, run on libpcre2 10.46** (`group0.py`). LIKE `\K`: `A\KB(?=C)`. LOOKBEHIND: `(?<=A)B(?=C)`. WHOLE: `A(B)C`,
the next search starting after all the text used.

| pattern, text | like `\K` | lookbehind | whole |
|---|---|---|---|
| `\d(?<0>\d)`, `123456` | 2 4 6 | 2 3 4 5 6 | 2 4 6 |
| `a(?<0>a)`, `aaaa` | 2 matches | 3 matches | 2 matches |
| `\w(?<0>\w)\w`, `abcdef` | b d | b c d e | b e |
| ` (?<0>\w+) `, ` one two three ` | one two three | one two three | one three |
| `"(?<0>[^"]*)"`, `"a" "b"` | a, space, b | a, space, b | a b |
| `,(?<0>[^,]*)`, `a,b,,c` | b, empty, c | the same | the same |
| `a(?<0>)b`, `abab` | 1-1, 3-3 | the same | the same |

- The owner ruled that the next match starts at the reported end (D193 add. 5), which excludes WHOLE. The first two
  differ only when the leading part could match text just reported. Recommended: LIKE `\K`. The next search is an ordinary
  scan from the reported end; the lookbehind reading must read before the resume point and needs another machine.
- EMPTY REPORTED MATCH: `a(?<0>)b` moves on by itself, since the leading `a` lies after the resume point. With an empty
  leading part (`(?<0>)b` on `b`) the same match would be found again: that unit must state the advance rule.
  PCRE2's retry (not empty, at the same place) is the candidate.

**What U4 does now so nothing is rebuilt:**
1. The writer keeps two pairs apart: the MATCHED span (where S+k and E-k count from) and the REPORTED pair (slot 0),
   equal today. `emit_group0` is the one place that writes the second.
2. The per-group table is keyed by slot number, so slot 0 can be a row.
3. The find-all already resumes from the reported end (`emit_iter.c` reads slot 0's end). No U4 code may resume from the
   walk's accept position instead; a review item.

## 8. Predicate labels, and what the later tagged stage keeps

A label's start and end are two tags on the edges of B, the same as a capture group's (building block `tag-edges`).

| of U4 | in the tag-edge step |
|---|---|
| the record: per boundary, an anchor and a constant, or unresolved | KEPT. A label whose edges are fixed needs no tag at all; the tagged machine is built only for the set still to find |
| the per-group fill table | KEPT, one row more: the source is a register or a final-state table |
| the admission row | becomes a first-match list: resolved / tagged / VM |
| the recorded-verdict column, the lever, the listing, the one-writer gate, the manifest's method | KEPT |
| "a tracked group on a success path is an internal error" | REPLACED by the register row |
| `RX_ENGINE` as the only report of the choice | REPLACED: several routes then read "dfa", so a stamp is needed (register row 7a) |

No U4 code is thrown away. A label's own rules (reset on entering a branching, the last pass's value) do not conflict
with `fixed`: such a boundary is set on every path, by the last iteration. Left open for that step: the cap on tags, the
form of the finish pass, whether priority inside a window equals the whole pattern's choice, and tags to the right of a
k-fold `&`, which grow the machine as 2^(k+1).

The VM as a consumer (skip the saves of a resolved group in a pattern that stays on the VM; formerly U5) stays DEFERRED:
no measurement isolates its cost (D77). Its count today: 48 of the 374 declined captures-only patterns have a resolved
group, and 76 of the 921 have all of them.

## 9. Build units, in order

U1 (recorded verdict), U2 (one success writer) and U3 (the fact) are on main.

| unit | what | size | gate | witnesses, sabotage | movers |
|---|---|---|---|---|---|
| **U4a** groundwork | register row 54: the analyses table's recorded-value column; the one-writer census gate (r233 F2); `emit_compound.c`'s fill through the writer (r233 F10) | S | byte identity over the corpus (`scripts/emit_sweep.py`, comments on) | the gate red on S1135's shape; re-run the rows anchored in `pcrec_select_engine`, `emit_dead_group_fill` (S510), `emit_search_success` (S788), S174 | none |
| **U4b** the listing of a composition | section 12: `--emit-facts` takes a `.rxt` file and `--target` | S-M | CLI tests; `cli.md` and `facts_listing.md` hunks | `selfcall` (g4, g5 `read:delivered`), `zerocall` (all `dead`); sabotage: the delivered set keyed on the callee's groups | none in artifacts; a CLI refusal becomes output |
| **U4c** programs refused today | 4.3's `per-group` rows; the FIXED verdict, read by the `&` refusal row and by the island; `--emit-ir` text; spec hunks for these programs | M | answers against libpcre2 (UCP boundary) and the brute-force model (`&`); the identity gate shows no other mover | 3.3's patterns, one per arithmetic arm; span row writes unset; `_match_caps` bypasses the writer | none: refused -> compiles |
| **U4d** the move | the captures row admits by section 5; the ladder row; the lever and its gate line; WHY names the first tracked group; the manifest, re-pins and remaining spec hunks of 4.5 | M | make test, axes, `run_anchored_diff.sh`, `run_nomatch_caps.sh`; movers = the manifest; SECTION 6 GATES THE MERGE | one per condition of section 5; lever ignored; never-match clause dropped | 458 census artifacts, the WHY movers of 3.2 |

WHY THIS ORDER. The earlier plan had one unit, M-L, all of it behind the timing. U4c gives the writer's new rows a real
client with no possible loss, so they are reviewed and in use before the move, and the predicate and `&` work do not wait
for a night window. U4d is then a selection change with its re-pins. U4b does not depend on U4a or U4c and may go in
parallel; it must land before U4d, whose manifest check reads the listing.

ABI (D207): none of the four is expected to be a step. U4a and U4b move no artifact byte. U4c and U4d change which program
a pattern gets; `RX_ENGINE "dfa"` with `RX_NCAPS` above 1 already exists (D75), no stamp name, layout or comment block is
added, and WHY is free text whose meaning does not change. Both re-pin the identity files at the same number. If the
review reads the per-group lines as scaffolding, U4c, which first emits them, is the step, at the next number at landing.

Each unit gets its design check against this text and a code round before landing.

## 10. Standing questions (docs/design/CLAUDE.md)

1. **Measurement regime.** RELEVANT. Sections 3 and 5 are compile counts and user-space instruction counts (gcc -O2, dev
   box, libpcre2 10.46, warm single calls). Instructions are not time: table steps are dependent loads, direct tests are
   not, so match-here may be worse in time and search may be better or worse. A different regime could flip match-here's
   size, not its sign; section 6 times it on this box only.
2. **Independent control.** RELEVANT. The fact: libpcre2 in three match loops. The movers: the model's manifest, not the
   C fact. `&`: a brute-force model from the spec text. The timing: a same-window null and a multiplied control that must
   read SLOWER. The population is counted by compiling, and the gate arm's three counts must sum to its rows.
3. **What moves on regeneration.** RELEVANT for the manifest only: regenerating it moves the gate's expected movers and
   section 6's list (its hash is in the frozen file), and no emitted byte. No table, constant or stamp is added.

## 11. Reproduce

    W=$PWD; E=$W/docs/dev/lanes/capdesign_evidence; . scripts/tmpdir.sh; S=$PCREC_TMPDIR/scratch/capdesign
    # the trial: a copy of src cli lib shared memfn Makefile under $S/trial with $E/trial.patch applied, then make
    export BASE=$W/build/pcrec TRIAL=$S/trial/build/pcrec SCR=$S/run J=3
    export TESTS=$W/tests BENCH=/home/pcrec/projects/pcrec-bench/bench SPIKE_DIR=$W/studies/dfacap_spike
    python3 $E/recount.py > $S/recount.tsv                          # section 3
    python3 $E/losses.py $S/recount.tsv $S/prose.txt > $S/losses.tsv  # section 5 (prose.txt: any English text of 27 KB)
    python3 $E/twin.py $S/recount.tsv                               # 4.1: equal to the group-free program
    python3 $E/hand_here.py; python3 $E/bigtable.py; python3 $E/refused_today.py; python3 $E/group0.py
    python3 $E/cfact_oracle.py $S/recount.tsv $S/cfact.tsv          # 2.3
    D=docs/design/dfa_engine/dfa_captures; python3 $D/fixcap_fact.py oracle $S/cfact.tsv $D/fixcap_hand.tsv

Raw output: `$E/results/`. The model, its selftest, the older census and its controls: `dfa_captures/fixcap_*`,
`fixcap_summary.txt`; `fixcap_fact.py gatearm` makes the gate arm.

## 12. The listing of a composition (U4b)

`--emit-facts` takes a pattern only: a `.rxt` file operand is refused on every query surface. So the groups of a
composed pattern, where delivered groups and called definitions meet, cannot be seen, and U3's witnesses check routes
instead (`run_facts_checks.sh` [facts-groups] (c)).

- SURFACE: `pcrec --emit-facts[=ENC] FILE.rxt --target NAME` prints today's listing for that target's compile, with the
  file's own options. `--target` is required when the file declares more than one (the refusal lists them, as a compile
  does). No `-o`. Other query surfaces keep their refusal.
- MECHANISM: the file's ordinary compile path up to the record, then the existing renderer. No second renderer, and no
  new column: the group's number is its slot. A second listing that shows `piece.kept` beside `g4` waits for a reader.
- WHO READS IT: U4c's and U4d's witnesses; the sabotage row that keys the delivered set on the callee's groups, which
  moves no route and is invisible without it; and a person asking why a composed pattern is on the VM.
