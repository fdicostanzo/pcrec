# Fixed-place captures filled from the match span (stage 1 of DFA captures, no extra pass)

## The owner's page

**What it is.** In `foo(bar)` the group always sits 3 to 6 characters after the match starts. Today a search finds the
match with the fast engine (the DFA) and then runs the backtracking engine over it, only to write down that constant.
This step drops that last run: when every group sits at a fixed distance from the match's start or end, the search fills
the groups by addition. `foo(bar)`, `x([a-z]*)`, `^(\d+)$` and `(a)+b` qualify. `(GET|POST) (\S+)` does not (the word has
two lengths), nor does `(a)|b` (the group is not always set); those stay exactly as they are. Only search and find-all
change; "does it match HERE?" keeps today's code. Two kinds of pattern that would otherwise qualify are also left alone,
because changing them could change "match HERE?" or take away what the caller asked for: one whose backtracking program
counts repetitions in a loop (none found in our sets), and a compile that names the backtracking engine itself.

**Who it reaches.** Of the 877 patterns in our test and bench sets that use the backtracking engine only because of a
group, 471 change. The other 406 stay as they are.

**What gets slower, and when** (instructions counted, NOT time; new against today):

- The patterns that lose are mostly ones of fixed width made of character classes, **one class included**. The new search
  tests every position where today's takes one step per byte. They lose when the text holds no match, or the match comes
  late. Of 46 ordinary patterns written by a reviewer, 14 are worse by more than 4.4 % in some search case (12 of the 26
  that take this kind of search; one is barely over the line; one is the long-line case below).

  | pattern | when it is slower (4 KB of text) | by | when the match is at hand |
  |---|---|---|---|
  | `([^a-z ])` | no match in plain prose | x1.66 | x0.35 |
  | `\b(\d{4})\b` | no match, or a late one | x1.42 | x0.22 |
  | `([+-])\d` | a match after 4,000 `-` bytes; dense find-all | x1.94; x1.31 | x0.64 (and x0.06 in prose with no `+` or `-`) |

  In our own sets 6 patterns do this, x1.5 to x2.3.
- **A match late on one long line** was far worse for patterns such as `(?i)error: (.*)`: x2 to x24. The cause is in
  today's compiler too (the same pattern without its group already searches this way). It is repaired first, for both,
  by a small change of its own.

**What gets better** (the 471 patterns, "worse" means by more than 4.4 %):

| | average | middle pattern | patterns that get worse |
|---|---|---|---|
| size of the compiled matcher | 47 % smaller (all together 4.9 MB -> 3.3 MB) | 45 % smaller | none |
| search, on the matching text alone | 49 % fewer | 47 % fewer | 5, by at most 14 % (2 to 8 instructions) |
| find-all, on the matching text alone | 36 % fewer | 34 % fewer | 11, by at most 15 % |
| find-all over dense matches, 4 KB | 46 % fewer | 43 % fewer | 3, by at most 31 % (`(b\|c)`) |
| search through 4 KB with no match | 27 % fewer | 9 % fewer | **6, up to x2.3** |
| "does it match HERE?" | 3 % fewer | no change | none; on a 300-character run, 2 by at most 9 % |

On 44 ordinary short patterns chosen by an earlier reviewer (`foo(bar)`, `^(\d+)$`, `"([^"]*)"`) search takes half the
instructions and match-here is unchanged. The five `--tune` positions agree but for one row: at +1 and +2, search on the
match alone is worse for 7 patterns, by at most 29 %. Outside our sets a matcher CAN grow: x1.7, x2.7, x5.3 on three odd ones.

**The switch.** `-fno-vm-free-search` turns off one thing: the search that runs without the backtracking engine. With it
the patterns above search as they do today. It does not stop groups at fixed places being written from the match where
there is no backtracking engine at all (below, "What it opens").

**What it opens.** Some patterns pcrec REFUSED compile now: a group beside `&` (`(a+)b&a*b`), and a group beside a
Unicode word boundary (`(*UCP)\b(ab)\b`). That part is already landed. For the predicate work this is groundwork more
than result: of 52 predicate-shaped patterns looked at, NONE has all its groups at fixed places.

**Where it stands, and what is open.** You said yes to building it (`captures-build-go`). The first three of the four
steps are landed. The rest is built in four small pieces: the long-line repair; groundwork that changes no matcher; the
new search built but switched off; the switching on, which alone waits for a timing run of 2 to 4 hours in one night.

1. `long-line-repair`: the repair changes searches that exist today, so it waits for your word. May it be built? My
   recommendation: yes.
2. `class-string-search`: you answered this on a count of six patterns; the count is wider (above, one single class is
   enough). Your rule is that no kind of use gets slower. May these still switch on, if the timing confirms them, with the
   switch above to restore today's code? The other side: leaving them out needs a rule about search choice inside the
   capture code. My recommendation: yes, and mend the search choice for both kinds later. The switching on waits for
   your answer.

---

STATUS: BUILD GO for U4a to U4d (the owner, 2026-12-24, D208 add. 7). U4a, U4b, U4c are on main. U4d is four units (section
9) and READY: main re-checked this revision on 2026-12-25; it repairs what r365 found (docs/dev/reviews/2026-12-25-r365-capdesign4-design.md;
lane capdesign5; evidence `docs/dev/lanes/capdesign5_evidence/`): the owner's page, 0, 4.1, 4.2, 4.5, 4.7, 5, 6, 9. Its first
unit also waits for the owner's word, and its last for his answer on the wider count. Earlier revisions: r359
(`2026-12-24-r359-capu4a-code.md`; lane capdesign4), r354 and r356 (same directory; lanes capdesign2, capdesign3). U1, U2, U3 are on main. Earlier reviews: r228, r230,
r231, r233, r240.
SCOPE (D208 add. 6, the owner): "the capture optimization that doesn't require an extra pass of any kind". No finish
pass, no tag in any machine, no backreference on the DFA. Evidence: `docs/dev/lanes/capdesign4_evidence/` (the edge from
search to match-here, the readers), `docs/dev/lanes/capdesign3_evidence/` (where the split
is decided, what a declined one leaves, the timing rule), `docs/dev/lanes/capdesign2_evidence/` (the split),
`docs/dev/lanes/capdesign_evidence/` (the full move, the recount), `dfa_captures/fixcap_*` (the model and its oracle).

WORDS: TODAY is main's compiler. The SPLIT is this proposal: search and find-all end at the DFA's span, match-here stays on
the VM. The FULL MOVE is the previous text's proposal: the whole artifact on the DFA. It survives where there is no VM or
the caller asked for the DFA (4.6).

## 0. Goals

| # | goal | who benefits | measurable form |
|---|---|---|---|
| G1 | a search never runs the VM only to write constants | callers of search and find-all | 471 census patterns; section 6 shows no class of patterns slower than its floor in any timed regime |
| G2 | match-here does not lose | callers of match-here | its C text equals today's on every split artifact (463 of 463 in the trial; the census could not show the counted-loop case, 4.1) |
| G3 | every other artifact is untouched, one whose split was tried and declined included | everyone | the identity gate's movers equal the manifest exactly (one declared new stamp aside) |
| G4 | programs refused today only for a fixed group compile | predicate track, `bool-ops`, UCP users | section 3.3's witnesses compile and answer right |
| G5 | one engine-neutral per-group record, read by every consumer | the later tagged stage, group 0, predicate labels | no second derivation (grep at review) |

Priority on conflict: G3 > G2 > G1 > G4 > G5. Non-goals: groups at varying places; a change to any scan (but U4d-i's reverse floor, section 9, which is no part of the split); a new
`RX_ENGINE` value; making match-here cheaper than today.

## 1. Today

A captures pattern compiles to a VM hybrid: the DFA's forward walk finds E, its reverse walk finds S, then the VM runs
over [S, E] only to write group slots. Match-here runs the VM alone. `(a){0}b` (a dead group) is already a DFA artifact
with `RX_NCAPS 2`.

WHERE THE ENGINE OF AN ENTRY IS DECIDED. `pcrec_select_engine` writes one value per artifact, `EngineFit.chosen`. The
emitters do not read it entry by entry: they read the FINISH route, `cand_finish_of(cx)` (`src/gen/emit_dfa.c`): a DFA
route where `chosen` is the DFA, else `CAND_ROUTE_VM`. The FINISH table already distinguishes its ASKER, the search body
(`CAND_ASK_BODY`) or the caller at a position (`CAND_ASK_CALLER`), and on a DFA artifact `RX_DFA_MATCH` reports the
caller's answer. So a different finish for search and match-here is a value this seam can already express.

| site | today |
|---|---|
| override and `island_refuse` re-tests | read `caps_verdict` (U1) |
| the success writers | one, `pcrec_emit_dfa_success`; `emit_group0` is the only group-0 write in the DFA emitters (U2) |
| the fact | built, `src/facts/groups.c`, with arms for the `&` operand node and the wide-class node |
| `sr_captures` (select_engine.c) | a refusal row of `&`; calls `forces_captures` (3.3) |
| character-stepped DFA | refuses captures through the same row (3.3) |
| free public option bits | 26 |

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
empty the fact for the listing too); the lever is the public flag of 4.5. The tree now derives widths in four places;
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
| - split by section 4.1's rule | - | **471** (439 plain and bench, 5 byte, 27 utf8) |
| - resolved, no exact prefilter (nullable), stays as today | - | 32 |
| some group tracked, stays VM | 364 | 374 (`unset-path` first 211, `width` 163; 38 have group 1 resolved) |
| captures AND another reason, stays VM | 914 | 921 |

Next reason of the 921: `\1` 267, `(?<=` 153, `\k<name>` 82, `(?=` 74, `(?1)` 40, `\g{-1}` 39, `(?>` 33, `\2` 29, `(?!` 25,
possessive 22, the rest under 20 each. Of the 57 patterns new to the population most come from the lookaround and
possessify suites, whose lookarounds and possessives now run on the DFA. Three patterns differ from the Python model,
which read `\10`, `\12` before the groups as backreferences; PCRE2 and pcrec read them as octal there. The C fact is right.

### 3.2 What the split does NOT move

`RX_ENGINE_WHY` keeps its text everywhere: the `captures` row still answers "VM" for a split artifact and still names the first
group. The full move would have changed it on 110 of the 921. The only `RX_ENGINE` movers are the 8 never-matching patterns
of 4.5.

AN ARTIFACT THAT IS NOT SPLIT is today's, byte for byte, the new stamp `RX_VM_SEARCH "vm"` aside. That holds where a split was
tried and declined too (4.2): no other stamp says so. No mover is allowed by name.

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

## 4. The split

### 4.1 The rule

A pattern is split when all of these hold; else its artifact is today's:

1. the only reason it is on the VM is its captures (the `captures` row alone excludes the DFA);
2. every group is dead or fixed (the fact of section 2);
3. its artifact has a prefilter;
4. that prefilter's language is the pattern's own (not count-collapsed);
5. the caller did not name the VM (`--engine=vm`);
6. no earlier attempt of this compile was a split that failed (4.2, "A split that fails");
7. and, asked of the attempt's own VM program once it is emitted: the size term does not apply to it (it has no live
   counter loop whose unroll factor the size term may set; 4.2).

Condition 5 is there for `--engine=vm -fprefilter`, which meets 1 to 4 (r365 F4: `(a)b` moved). `vm` is do-or-die
(cli.md §1.13¶1) and tuning.md §2.5¶1 names that very pair as the way to ask for a VM behind a prefilter; eleven test files
name both flags on one line.

Condition 7 keeps match-here (G2). The size term picks `RX_UNROLL_K` from the size of the WHOLE artifact, and the split changes
that size (r365 F1). Two witnesses, re-run in lane capdesign5:

| pattern (`R` = `(?:[a-c]x\|[b-d]y)`; nine times `[a-c][b-d]`) | dial | `RX_UNROLL_K` today -> split | what moves |
|---|---|---|---|
| `(a)x*foo` + nine + `(?:R{2,30}R{2,8}){1,2}` | `--tune=-1` | 8 -> 1 | match-here x3.4 on a 176-byte match; 87 trail entries for 10, so a caller's `_match_in` buffer that answers today gives up (D158) |
| `(a)x*foo` + nine + `(?:R{2,30}R{2,30}){1,3}` | default | 1 -> 8 | code text 49,018 -> 121,579 bytes, object 44 -> 77 KB |

The census cannot show it: of the 105 split byte patterns with a `{`, none has a live counter loop (r365; utf8 not counted,
U4d-iii's manifest counts it). The general cure, settling `K` on the unsplit attempt first, is named and NOT built.

Condition 1 needs a value the selection loop does not keep (r359 REC-3): do the OTHER rows allow the DFA. `mask` is the AND over
all rows, so it says "no" for the captures row's own sake; `node_why` speaks only for node-derived rows, and the overflow and
declined-lookaround rows are not. The loop HAS that second AND since U4c (`others`, over every row whose record is not the
captures one), but as a local; U4d keeps it in `EngineFit`.

Conditions 3 and 4 are two decisions of today, read, not repeated, and they are made at DIFFERENT places:

| fact | decided by | when |
|---|---|---|
| 3, there is a prefilter | T2, `pf_admits[]` | in `pcrec_select_engine` |
| 4, its language is exact | T3, `pflw_rows[]` (`pflw_walk`, `compile.c`), from the retry state (`collapse_reason`), `-fprefilter-collapse` and the pattern's counted repeats | later, where the machines are built |

A pattern that can match the empty text has no prefilter by default, `--engine=vm` and `-fno-prefilter` have none; an
overflow or a size cap gives a collapsed one or none, `-fprefilter-collapse` a collapsed one where there is a counted
repeat. All stay as they are with no row of their own. Of the 503 resolved patterns 32 are nullable and 471 are split.

### 4.2 It is one value, at the seam that exists

`EngineFit` gains the search entry's finish engine beside `chosen`. `pcrec_select_engine` records whether conditions 1 to 3
and 5 hold. The value itself is written ONCE, at T3 in `compile_driver`, the place where the last fact it needs exists:

- T3's walk moves up, above the choice of the exact NFA's lowering. All its inputs exist there (`chosen`, two option bits, the
  repeat bit, the nullable fact, the retry state); only the recorded NFA size waits for the build, and stays where it is.
- The next statement writes the search's engine: the DFA where conditions 1 to 6 hold. The one after it picks the lowering from
  that value. Between the decision and its use there is no other step, so the two cannot disagree on any input.
- `Ctx.product.dfa` (the latch "this attempt's lookarounds run on the DFA", set in `pcrec_select_engine` when `chosen` is the
  DFA) is set here too for a split (its comment in `select_engine.c` says "here and only here": U4d rewrites it). Its readers (the cells budget in `dfa.c` and `dfamemo.c`, `decline-product`, the
  driver's checker test) all run after this point.
- [NEVER-MATCH] writes `chosen` once more, after the machines are built (`compile.c`). A split it turns into an empty DFA
  artifact answers as a DFA artifact for BOTH askers, so the caller's asker tests `chosen` and never "is it split"
  (`(a)\b(b)`, whose `match_form` must stay `"nomatch"`; the trial had this wrong once and the check below caught it).
- A pattern that can match the empty text is split only under `-fprefilter`, which gives it an exact prefilter; 4.5 says what
  its find-all keeps.

The previous text decided it in `pcrec_select_engine`, before T3, and left an assertion to catch the difference. User input
reached it (r356 F1): `(\p{L}{4})x`, `^(\p{L}{3})$`, `(\p{L}{3}\p{N}{3})`, `(\w{30})\p{L}{10}` in utf8 and `x([a-z]{3})y
-fprefilter-collapse` compile today and were refused.

A SPLIT THAT FAILS, OR HAS A COUNTER LOOP (condition 7). Both end the same way, a drop and a restart with the split denied.
The counter loop is asked of a COMPLETED split attempt, before the driver asks `size_term_applies` whether to run the unroll
ladder and before the attempt's figures are noted; a refused or stopped attempt has taken the drop below already. The test is
`size_term_applies` itself (`compile.c`), not the text-size threshold beside it: the split can carry the code text across that
threshold either way. An explicit `--unroll=K` or `-fno-size-term` makes it false, and the split stands.

A split attempt can cross a cap that today's hybrid does not: its machines carry the lookarounds, and its
text can be larger. The attempt is then DROPPED: the compile starts again with the split denied and with nothing else
changed, so the next attempt IS today's first attempt and everything after it is today's. Rules:
- It is asked first at the driver's recovery point, after the `FIT_L_BROKEN` block (an allocation failure, an internal error
  or an unread input is still the compile's answer; the comment there says a new landing goes below it) and BEFORE the refused attempt's figures are noted, the unroll ladder is entered or `fit_rungs[]` is
  walked. In the table it is a row `decline-split`, `once`, every state cell KEEP, no carry, no stamp cell, no drop note.
- Any refusal takes it, on a default attempt. A trial of the unroll ladder keeps its meaning ("this factor is out"): the default
  split has compiled by then.
- `COMPILE_MAX_ATTEMPTS` grows by one. So the ladder's own rows (`sel1-collapse`, `sel1-drop`, `decline-product`,
  `prefilter-collapse`, the drops) never see a refused split.
- The cost is one wasted attempt, only where a split is dropped: none of the 471 at the default dial, 2 at `--tune=+2`.
- `decline-split` is not a degrading row, so `--size-cap=refuse` does not deny it (4.5).

Checked on the trial, which had neither condition 5 nor condition 7 (`same3.py`): 0 patterns newly refused and 0 artifacts moved without being split, over
the census at the default dial and at `--tune=+2` and `-2` (6,740 patterns each), the 5,815 of them written for bytes read as
utf8 as well (the utf8 and UCP test files' wide classes are in both), and 60 patterns of the reviewer's kind under 53 options.
On 463 census patterns the split stands at the default dial; at `+2` two are declined and are today's artifacts (`(\p{Xwd})x`).
The same check on the previous trial finds 7 and 7 among the reviewer's patterns, so it can fail.

`cand_finish_of` takes the asker:

| asker | today | split |
|---|---|---|
| search body (`CAND_ASK_BODY`) | DFA route if `chosen` is the DFA, else VM | DFA route if the SEARCH's engine is the DFA, else VM |
| the landmark walk's seed (`CAND_ASK_SEED`) | the same | the search's: the search body makes the request and its own machine answers it |
| caller at a position (`CAND_ASK_CALLER`) | the same | DFA route if `chosen` is the DFA, else VM |

Everything below reads its own asker's route, as it does today. No second selection stands beside this one, which is review
r354's condition. WHICH ASKER each reader has, from U4a's code (`readers4.py`: 37 calls of `cand_finish_of` in 28 functions of
`emit_dfa.c`, 2 of `dfa_writes_entries`, 38 reads or writes of `chosen` itself in 24 functions). U4a's own gate cannot see a wrong
asker (section 9):

| asks about | readers |
|---|---|
| the CALLER at a position | `dfa_match_of` (hence `dfa_match_form`, `dfa_match_name`); `emit_info_def` (`match_form`); in `cand_path_of` the match-here root and the VM-program bit (reads `chosen`); `emit_iter.c`'s `retry_machine_applies` and `retry_matcher_applies` (read `chosen`) |
| BOTH, the union of the two answers | `pcrec_cand_finish_needs`: it decides whether the anchored machine is built, and on a split artifact the window search and the landmark walk need that machine though match-here does not |
| NEITHER: "does the DFA write the public entries?" (`dfa_writes_entries`) | `emit_search_head` (the start-position guard), `emit_orientation_block` (the comments); and in U4d-iii the two tie sites (THE EDGE, below). ITS OWN READER, new: on a split artifact the DFA body is a static behind the VM's entry, which already writes the guard. The trial asked the search's engine here and wrote the utf8 guard twice, once inside the body `_next` runs, which [FINDALL-NEXT] keeps free of it (`x(é+)y`) |
| the SEARCH | `site_kind_of`, `gf_none` (the group fill's own test; `emit_dead_group_fill` no longer asks), `pf_emit_handoff`, `pf_handoff_applies`, `req_reentered`, `pcrec_req_site_in_prefilter`, `pcrec_req_handoff_in_vm`, `cand_finish_ask_as` (it has an asker parameter already, and takes the route of that one), `req_pick_shadow`, `pcrec_cand_lang_exact`, `pcrec_cand_finisher_dfa`, `cand_recover_asker`, the search root of `cand_path_of`, `dfa_form_derive`, `empty_finish_ask`, `unanch_scan`, `emit_unanchored`, `dfa_search_calls_match`, `cand_project`, `emit_rev_end_tagged`, `emit_rev_end`, `attempt_entry`, `emit_attempt`, `req_route_one_attempt`, `req_handoff_applies` (these two since U4a); and `cc_finisher` (`known.c`), `lc_finisher` (`lmwalk.c`) through them |
| the SEARCH's hands on the VM's route, and match-here's | `pcrec_cand_finish_vm`, called by the VM emitter on every VM artifact (r359 COORD-1). It asks FINISH for three hands: the search's, NOMATCH, and match-here's AT. A split has no VM search, so there it asks AT alone and its check of the window ceiling (`mrl_win`) falls away with the other two. Asking all three writes no wrong byte, but the trace build's records would name rows the path does not hold. The search's CELLS are not asked here: they sit in `cand_path_of`, in the arm where the search's FINISH is the VM, so a split visits none (U4d-ii) |
| the memo keys | `lm_key_holds` and `cover_key_holds`, with the writes in `pcrec_lmwalk` and `pcrec_cover`: they key on `chosen` and must key on the search's engine too. U4d-ii |
| the SEARCH: the edge to the embedded scan | `PcrecEntryShape.prefilter_retry` (`pcrec_emit_vm`; its rank, `rk_prefilter` in `entries.c`): false on a split, which has no attempt loop to re-enter the scan from (r388 F2) |
| the ARTIFACT: right as they are (`size_term_applies` only because of condition 7) | `pfc_wanted` (it runs before the value exists and is one of its inputs), `pf_vm_start_applies`, `PcrecPartFacts.dfa`, `a1_attempt_all`, `size_term_applies`, `unroll_could_fit`, `size_raise_note`, `pcrec_job_has_forward_scan` (hence `pcrec_artifact_has_dfa_scan`: true on a split either way), `run_possessify`, `run_revdet` (they rewrite for match-here's VM program), `prefilter_decision`, `pf_choose_req_run`'s "is an engine chosen" test; in `compile_driver` the refusal's `own` test, the `&` test, the never-match test, the emitter dispatch, the `--emit-ir` test and the large-artifact warning; `fit_prefilter_applies`, `fit_collapse_applies`, `fit_premul_applies`, `fit_decline_dfa_applies`, `dfa_was_engine` (the retry ladder: it never sees a refused split, above) |

`dfa_walks` (r359 ASKERS-4) answered "is the anchored machine walked" with "or `_match` is finished `verify-at`". On a split
`_match` is the VM's, whose FINISH row has the same name, so it took the VM program for a walk of that machine, and
`RX_DFA_UNIFORM_FOLDS` counted folded tables that are not in the text (28 patterns moved in the earlier trial, 3 now). It reads
the path's members alone (U4d-ii): they hold the machine where the search runs it, and where the DFA route's `_match` is
`verify-at`, so the second half never decided (r373 F3).

THE EDGE FROM SEARCH TO MATCH-HERE (r359 ASKERS-1). The asker says which engine finishes; it does not say what the text calls.
27 places in `src/gen` write an entry's name (`readers4.py`). Sorted by what they are:

| places | what | on a split |
|---|---|---|
| 21 | the entries' own definitions, declarations and forwards, `_match_caps` over `_match`, the residual helpers | no search text |
| 4 | find-all or a search-filter match-here calling the search, `_next_n` calling `_next` | the other direction |
| **2** | the tie of `rev-end`, in `emit_rev_end_tagged` and `emit_rev_end`: `revend_len = <p>__match(&ctx)` | search text calling match-here |

(The VM's own search loop calls the attempt `<p>_match_anchored` without that accessor; a split does not emit the loop.)

The tie is right today because "the anchored DFA" and "the artifact's match-here" are the same function on a DFA artifact. A split
is the first artifact where they differ: the row chosen, `verify-at`, DECLARES the anchored machine, and the text runs the VM,
on its own small storage. So `_search_in` with large buffers, which answers today, gives up (-3). Passing the buffers on would
not do either: the search would still give up where they are too small, or the step budget runs out.

THE RULE: text written for the search runs only the machines its FINISH row declares. It names no match-here entry unless the DFA
writes that entry. Stated on the artifact: on a split, no function that a search entry reaches by calls takes an `rx_ctx`.
4.7 checks that on the emitted text, so it holds for the next writer too and is no list of patterns.

THE REPAIR: at the two tie sites, where the DFA does not write the entries, `verify-at` writes the anchored machine's scan
into the search body, from the walk's start. It is the landmark walk's own verify (`dfa_dir_lmverify`), with a second client; no new
method, no new row, no change of selection. The reverse walk has proved that a match begins at the walk's start, so a scan that
ends with no accept is an internal contradiction: it returns `PCREC_ERR_INTERNAL`, captures untouched. Where the DFA writes the entries the call stays, byte for byte. Where the anchored
machine was not built the row does not apply, as today, and the tie goes on to `search-from`.

| | A, the scan in the body (**chosen**) | B, a split does not take `verify-at` for a tie | today |
|---|---|---|---|
| wrong answers / search give-ups, the 56 patterns with the edge (A) and the 52 the trial compiles (B) | 0 / 0 | 0 / 0 | |
| object size, against today | 0.74 (worst 0.81) | 0.82 (worst 0.89) | 1 |
| search, short match | 0.43 (worst 0.60) | 0.56 (worst 0.73) | 1 |
| search, 4 KB match (25 patterns) | 0.32 (worst 0.65) | 0.48 (worst 0.91) | 1 |
| refused by the trial | 0 of 56 | 4 of 56 (`\b([ab])\w+(?:\n\|\n\n)?\Z`): the relocated scan starts in the middle of the text, at a state its form has no seed for. Curable, but work | |

(56 patterns whose split text has the edge: one of the census, the rest hand-written or generated. Instructions, geometric means
over the 52 both repairs compile; on 4 of them today's search gives up on the 4 KB text, so there "today" is the price of a
give-up.) A is smaller and faster than B on every one. Refuted: asking as the caller. It picks the VM's row, whose answer to a tie
is "the end of the text": `(a)(?:\n|\n\n)?$` on `a\n\n` gives 0..3 for 0..2.

| site | what | in the trial |
|---|---|---|
| `captures` row, `forces_captures` | BUILT (U4c): records the `caps_verdict` value FIXED (condition 2); still answers "VM" for the artifact | yes |
| the selection loop's per-row pointer tests | BUILT (U4a): register row 54, the analyses table's recorded-value column | bypassed |
| `EngineFit`, T3's place, `Ctx.product.dfa`, the row `decline-split`, `cand_finish_of` | above | yes (the row as a plain test) |
| the exact lowering (`compile.c`) | the PRODUCT lowering wherever the search's engine is the DFA (4.3) | yes |
| the success writer's group fill | BUILT (U4c): 4.4's table. The split needs no edit in it (r365, the trial ported onto U4c) | yes |
| VM search body (`emit_vm.c`) | returns the DFA search's answer; the VM's own pre-check and seek blocks are not emitted | yes |
| the selection loop's second AND; the per-hand need (4.5); the tie's scan; `pcrec_cand_finish_vm` | above | yes (capdesign4's copy) |
| the prime pool; the walk set's anchored member; the DFA_TABLE stamp check | each asks "is this a DFA artifact"; each must ask about its own asker. Found by running, not by reading: 2 internal errors in the trial | yes |
| `emit_iter.c`, lowering choice, `_match*` | AS-IS | yes |

The trial is `capdesign3_evidence/trial3.patch`. At the default dial its 463 split artifacts have the text of the earlier
trial's (`trial2.patch`), `match_form` aside, so sections 5 and 6's counts hold for it. It leaves one unused static,
`rx_reset_for_next_attempt`, in some artifacts (a gcc `-Wall` warning); the build must not emit it.

### 4.3 The scan must be exact

The hybrid's scan is allowed to accept too much, because the VM runs after it: its lowering ERASES lookarounds. With no VM
behind it the scan must accept the pattern's own language. A first trial kept the hybrid's own scan and gave 12 wrong rows
on two patterns, `((?:a(?*!q)|aq)(?:xy){0,4}q)` and `((?<!a|bc)z)`. So the search is the DFA ARTIFACT'S search, built by the
product lowering, as the pattern's `--no-captures` twin has it (3 of the 463 choose another scan form than the twin:
`(a+?c)` scans unanchored where the twin has the landmark walk). A split artifact whose scan is marked erased is an internal
error; since the lowering is picked from the decision itself (4.2) no input can reach it, and only the sabotage does.

It is also the cheaper form (471 patterns, mean against today): size 0.53 against 0.68 with the hybrid's own scan,
search 0.51 against 0.67, no match in 4 KB 0.73 against 0.90. The price: the hybrid's own scan loses in no search cell
(worst x1.00), the DFA artifact's loses in six (5.2).

### 4.4 The fill, as first-match tables

Per artifact and caller:

| row | applies | writes |
|---|---|---|
| `none` | the search fill, and no group is reported or the search's route is the VM | nothing |
| `unset-loop` | every group `dead`; or the artifact never matches; or the anchored caller with no group | today's loop, byte for byte, its comment block included |
| `per-group` | some group `fixed` | one pair of lines per group; no comment block |
| (none) | a tracked group on a reachable success path | internal error |

Per group: `dead` -> unset, unset; `fixed` -> the writer's start or end expression, plus or minus k. The later stage adds
a row whose source is a register; group 0 becomes a row too (section 7).

### 4.5 What a split artifact answers

Checked by comparing every `#define` and every `rx_info` field on the 463 (`stamps3.py`).

| question | answer |
|---|---|
| `RX_ENGINE`, `_ENGINE_WHY`, `_ENGINE_SEL` | unchanged: "vm", "capture group at pattern offset n". The spec defines "vm" as "a VM artifact, hybrids included" (match_api.md §6.3.3) |
| frame, trail, step and work-budget stamps, the other `RX_VM_*` stamps | unchanged; they now describe match-here ONLY. Search cannot give up, and `_search_in` ignores its buffers: 4.2's rule about the edge is what makes this true |
| `RX_DFA_SCAN`, `_START`, `_PREFILTER` and the other scan stamps | the DFA artifact's own values: they change on 163, 160 and 171 of the 463 (171, 168 and 179 of the 471) |
| `rx_info.match_form` | `NULL`, unchanged on 463 of 463: it describes match-here, which is the VM's (match_api.md §6¶11, tuning.md §3.1¶2). It needs the CALLER asker: the earlier trial read the search's engine here and wrote `"unwrapped"` or `"search-filter"` on all 463 |
| `RX_VM_RESEED`, `RX_VM_PRUNE_CEILING` | they describe the VM's SEARCH, which a split artifact does not run. RESEED reads `"exact"` on every split artifact (moves on 22); PRUNE_CEILING follows the exact prefilter (moves on 2, `"subject-end"` -> `"prefilter-window"`). The spec gets one sentence at each: "where `RX_VM_SEARCH` is `"dfa"` no VM search runs, and this value describes nothing the artifact does" |
| `RX_END_WINDOW` | the search's: it moves on 30 of the 463, to the group-free twin's value. Right only where its need is stated per hand (r359 ASKERS-2), below |
| `RX_REQ_WHY`, `_REQ_HANDOFF`, `_REQ_RUN`, `RX_MEMFN_LIBC`, `RX_DFA_UNIFORM_FOLDS`, `RX_RUN_WORDS` | follow the search and are right: they change on 58, 50, 20, 39, 3 and 7 of the 463. (the folds with `dfa_walks` corrected, 4.2) |
| `RX_VM_PREFILTER` | "hybrid", unchanged: about 35 test and script files read it |
| NEW `RX_VM_SEARCH`, on every VM artifact: `"dfa"` or `"vm"` | which engine finishes a search. Needed because the choice must be observable (D46) and nothing else shows it |
| `--engine=dfa` | 4.6 |
| `--engine=vm`, with or without `-fprefilter`; `-fno-prefilter` | today's artifact, not split (condition 5 for the pair) |
| `-fprefilter` (no `--engine=vm`) | compiles, and gives the split artifact; the 32 resolved patterns that can match empty are then split too, and 22 of the 463, all with a lookaround, are not (the flag makes the lookaround itself a reason for the VM: condition 1). (The full move broke it: exit 1 on `(a)b`, r354 F4) |
| `--emit-ir` | lists match-here's VM program, as today |

EXCEPTION, 8 patterns: contradictory lookarounds such as `((?=abc)z)`. The product lowering proves they never match, so they
become DFA artifacts with an empty scan, as their group-free twins are today.

THE NEED OF MATCH-HERE. `verify-at` and `search-from` declare one need per ROUTE (`needs[route]`): on the VM's, the cells its
SEARCH entry asks (window, presence, width, first, next, bound). On a split match-here is the only VM hand, and through that
need it brings in a window nobody emits: `(a)$` stamps `RX_END_WINDOW "2"` with no clamp in the text. RULED (r365 F7): the
search cells move OFF the row; they sit in `cand_path_of`, in the arm where the search's FINISH is the VM, which a split skips
whole (`pcrec_cand_finish_vm` selects and traces and holds no path; U4d-ii, r373). The row's VM need is the program alone. One writer, no new column. The trial did neither (a test on the hand):
with it all 463 stamps equal the group-free twin's, and with today's per-route need 30 are wrong (`stamps4.py`; r359 saw 9 of
62). No other byte moves, and an artifact that is not split does not move: 1,885 patterns compiled by U4a's compiler and by
the trial with the split off are equal. U4d-ii's identity gate is the check of the ruled form.

GIVE-UPS. A search that gave up now answers. One way only (D158). On one text match-here may still give up where search
answers; `match_api.md` says so in the same change. One step of find-all stays match-here's: after an EMPTY match `_next` asks "is there a
non-empty match right here", which on a VM artifact is one guarded attempt of the VM, documented as metered (`retry-budgeted`). Only a split
that can match empty has it (`-fprefilter`), it is today's text, and it may give up exactly where it does today.

THE DENY FLAG. Some searches can get slower (5.2), so D195 gives this choice a PUBLIC flag, as main ruled. NAME:
`-fno-vm-free-search`, ONE public bit. It says what goes, the search without the VM. RULED (main, 2026-12-25): forcing the
split ON while the default is off (U4d-iii) is a test-only harness lever (`src/core/harness_levers.def`), not a public
`-fvm-free-search`: once the switch is on the force has no use, and a public bit would have to stay. Rejected: `-fno-fixed-groups` (groups at fixed places are still written from the span under
`--engine=dfa` and beside `&`; D174) and `-fno-dfa-search` (reads as denying the DFA's scan, which a hybrid keeps as its
prefilter).
- It denies THE SPLIT ONLY, never the full move of 4.6: `-fno-vm-free-search --engine=dfa '(a)b'` is unchanged, and beside
  `&` it does nothing. The harness lever turns the switch on; it overrides none of 4.1's conditions.
- Off, an artifact is today's but for the stamp line. It joins the axes sweep and is section 6's timing twin.
- It is an `axes.def` row, so its bits are masked out of `rx_info.flags` (tuning.md §2¶3; neither is in the kept set), which
  4.7's two identity gates need. No `--tune` cell. `--list-axes` carries its row, with `deny_macro` and `cli_flag`. It
  takes one free bit.
- `--size-cap=refuse`: a split over a limit is dropped by `decline-split` (not degrading, so the switch does not deny it)
  and today's artifact ships, which is right by G3. `limits.md` §8.4 says so, and that `RX_VM_SEARCH "vm"` is the only trace.

### 4.6 The full move, where it stays

`--engine=dfa` asks for a DFA artifact, and `&` and a UCP boundary in utf8 cannot run on the VM. There the whole artifact is
the DFA's: `RX_ENGINE "dfa"`, `RX_NCAPS` above 1, no VM program, groups written on every success path by the same fill.
Checked on all 503: with the group lines and slot-count declarations taken out, the program IS the `--no-captures`
artifact's (`twin.py`). No admission rule applies: the caller asked, or there is no other engine. A pattern with a tracked
group is refused as today.

- `sr_captures` and the island row read the recorded verdict. The refusal beside `&` names the first TRACKED group:
  `(a)b&(c|a)b` must point at `(c|a)`, not at `(a)` (r354 F8).
- `--engine=dfa --emit-ir` gets a fourth refusal text: every slot is unset or derived from the span.
- MATCH-SPLIT parts with fixed groups are allowed: each part finds the whole match, so its span fills the groups (4
  patterns, 34 cells, all right). Witnesses under `--engine=dfa`: `(?:^|,)(ab)$`, `(?:^|b)a(c)\z`. By default these
  patterns are split and stay `RX_COMPOUND "none"`.

### 4.7 Checks and pins

THE MANIFEST is produced by the model and checked by libpcre2, never by the C fact; a disagreement is named. Arms:
census (each row's own options; regenerated for the 503, the three octal rows entered by hand), gate (the identity
gate's: byte, std1 modules) and today (dead-group and never-match artifacts, never movers). The gate arm accounts for
every row as ASSERTED (236 of 446, a floor), REFUSED (210, exact) or UNREAD (13, by name).

- MATCH-HERE IDENTITY, new and the check behind G2: on every split artifact the C text of the match-here functions equals the
  `-fno-vm-free-search` build's. In the trial: 463 of 463, the never-matching 8 aside. FLOOR: 463 census
  artifacts read `RX_VM_SEARCH "dfa"`, or the gate is red (it must not pass with nothing split). Its witnesses include both
  counted-loop patterns of 4.1 (dropped, so equal). Sabotage: the caller's asker reads
  the search's engine; `match_form` catches it too (`tests/codegen/run_anchored_match.sh` section 5).
- NOT-SPLIT IDENTITY, new and the check behind G3: every artifact with `RX_VM_SEARCH "vm"` equals the `-fno-vm-free-search`
  build's, over the corpus and over the DECLINED witnesses below, which no corpus pattern supplies. FLOOR: at least 406 census
  artifacts (877 captures-only less 471) and each declined witness by name.
- THE READERS OF "CAPTURES MEAN THE VM". Under the split most stay true, because `RX_ENGINE` does not move. What does:

| reader | moves because |
|---|---|
| `tests/codegen/run_anchored_match.sh` section 5 | must NOT move: `match_form` is `NULL` on a VM artifact |
| `tests/core/run_core_tests.sh` `rf2_chk "override: a live group..."` | `--engine=dfa '(a)b'` compiles (4.6); landed with U4c |
| `tests/codegen/run_vm_identity.sh` 4.7, `(a*)b` | the count of `_prefilter` lines (3 -> 2; 0 under the full move) |
| `tests/codegen/run_vm_identity.sh` check (3), `run_recursion_identity.sh` | the manifest; FILEPIN and ABASEPIN |
| `run_codegen_tests.sh` [M4.4], `run_nomatch_caps.sh`, `run_anchored_diff.sh` section 2, `run_dfa_stamps.sh` | "DFA with groups means dead groups" ends with 4.6; landed with U4c |
| `tests/prefilter/run_prefilter_tests.sh`, `tests/partlayout/run_partlayout.py`, `run_fallback_table.sh` `adm-default` | read `(a)b` as the default hybrid: expected unmoved; run them |
| match_api.md §6.3's WHY paragraph ("a capture request ... wins the stamp") | unmoved: an overflow still names the capture |

  U4d-iii's gate STARTS from a sweep of the tests' own pattern literals (r354's `lit.py`, extended from engine to all stamps), not
  from this list.
- THE EDGE (4.2), new and the check behind "search cannot give up": on every artifact with `RX_VM_SEARCH "dfa"`, over the corpus and the
  witnesses (FLOOR: the 463 census artifacts that read it), the functions reached by calls from `_search`, `_search_in` and `__find` include none that takes an `rx_ctx`
  (`edge4.py` is the prototype: 1,205 split patterns, 0 with the edge after the repair, 56 without it; the same at `--tune=+2` and
  `-2`, and 0 on the census read as utf8). `_next` and `_next_n` may reach one only through `__retry`.
  Answers: 1,205 split patterns against libpcre2, short texts and texts of 65 KB, with no buffers, 1-entry and 4,000,000-entry ones:
  9,923,038 calls, 0 wrong, 0 give-ups in a search; 646 of the patterns have a match of 50 KB or more. The same on the census read as
  utf8 (431 patterns) and on the 32 that can match empty under `-fprefilter`. 26 patterns matched on no text in any run, so they
  test only the refusals. The control, the trial without the repair on the 56: 34 give-ups.
  Sabotage: the tie calls the entry again (the check and the long texts both go red); FINISH's need stated per route again
  (`(a)$`'s `RX_END_WINDOW`).
- One-writer census (r233 F2): `[0][0] = (ptrdiff_t)` occurs in the DFA emitters only inside `emit_group0`, and the
  per-group spelling only inside the fill. Red on S1135's hand-written shape.
- WITNESSES, one per arm of the arithmetic: S-fixed, E-fixed, mixed, last iteration, fixed count, zero-width body
  (`a(?:())+b?`, under `--engine=dfa`), utf8 classes of 2, 3, 4 bytes, `x(.)y`, caseless, dead beside fixed; 4.3's two
  lookaround patterns; one per condition of 4.1 dropped; 3.3's programs; the delivered and zero-count calls.
  U4d-iii also has r356's: the five patterns of 4.2 (compile, and equal today's artifact), and for a split that is
  tried and declined `(foo)(?=.{0,20}bar)`, `(a)(?=.{100}b)`, `(a)(?<!q.{0,12}a)c`, utf8 `(\w)(?=.{0,20}é)`; `x(é+)y` in utf8
  (one start-position guard, none in the body `_next` runs). And r359's, on texts of 60 KB with no buffers, 1-entry and large ones:
  `(x)(?:(?:a|ab|b)*(?:\n|\n\n)?)$`, `(x)(?:(?:a+)+c|a+(?:\n|\n\n)?)$` (30 `a`: today -2), `(\s$){1,3}`, `(a)(?:\n|\n\n)?$` on `a\n\n`.
- VM STAMPS ON A SPLIT (r373 F6): `cand_path_of` leaves the VM route's cells unasked there, so U4d-iii's gate checks every `RX_VM_*` stamp that reads a VM cell against 4.5's table.
- READERS THE SWEEP DOES NOT COVER (r359 COVER). On a split, a reader with the wrong asker is seen only where the two answers
  lead to different text. For the 15 readers no answer sweep covered, `flip4.py` gave ONE call at a time the other asker: in the plain
  compiler over the 1,205 split patterns, and over 272 patterns under some 30 options; and over the 272 in a CHECK BUILD
  (`-DPCREC_CAND_TRACE -DPCREC_SIZE_FLOOR_CHECK`), whose records are compared too. 11 have a witness, 4 cannot have one:

  | reader | seen by | witness, or why there is none |
  |---|---|---|
  | `req_handoff_applies` | emitted code | `(?:\Gab\|x)(cat)dog`: `RX_REQ_HANDOFF` 1 -> none |
  | `emit_rev_end`, both calls | emitted code; the first is refused | `(\s$){1,3}` and `(a)(?:\n\|\n\n)?$` |
  | `req_route_one_attempt` | emitted code, with the harness lever `no-vm-anchor-bound` | `^(ab)`: `RX_REQ_WHY` one-attempt -> emitted. Without the lever both routes find the same bound |
  | `emit_orientation_block` | comments only | `(a)(b)` with `-fcomments` |
  | `pf_emit_handoff` | check build: internal error, the size floor's two answers differ | `(foo\|bar)` |
  | `pcrec_req_handoff_in_vm` | check build: records | `foo(bar)`. Its value is read at a size stop, and a refused split goes to `decline-split` first |
  | `site_kind_of`, `req_pick_shadow` | check build: the kit site's kind | `^(ab)`; `(a)(?<!xa)b`. The kit chose the same code for both kinds on every pattern tried |
  | `unanch_scan`, `emit_attempt`, `empty_finish_ask` | check build: the FINISH record is missing | `(a)[a-z]*foo`; `^(ab)`; `(a)$b` with `-fprefilter`. Each only guards an internal error |
  | `pcrec_cand_lang_exact`, `cand_project` | read, no witness | either answer gives the same value: condition 4 makes the prefilter exact, which is the other half of the test |
  | `pf_handoff_applies` | read, no witness | asked only after the `drop-handoff` rung fired, and a split never reaches that rung |
  | `dfa_search_calls_match` | read, no witness | asked only by the emitter of a DFA artifact |

  U4d-iii's gate runs the witness of each of the first eight rows in a check build, with a sabotage row for each of the first three, and
  quotes the last three rows.
- SABOTAGE owed: the span row writes unset; the flag ignored; the search built from the erased lowering (4.3); each condition
  of 4.1 dropped (condition 5: `--engine=vm -fprefilter '(a)b'` is not split; condition 7: the two patterns of 4.1); `decline-split` records its attempt (a stamp cell, or placed after the size figures are noted); the
  delivered set keyed on the callee's groups (caught by U4b's listing). Landed with U3: S4546-S4555.
- REACH: 471 patterns stop running the VM's windowed search, and a sabotage row that reaches it through a plain `(a)b` may go
  quiet. The switch unit runs `REACH_ONLY=1 bash tests/mech/run_sabotage_matrix.sh` and re-aims each moved witness.
- SPEC HUNKS found by grep (`NCAPS|forces the VM|cannot run captures|needs captures|captures is refused|refuses a pattern
  with captures` over docs/spec, docs/guide, lib, cli, README.md). For U4c: `match_api.md` §5¶3, §5.4¶3, §6¶3, §3.3¶1;
  `pattern_language.md` §4.5¶1 and §7.13¶3a-¶4; `cli.md` §1.13¶1; `lib/pcrec.h`'s NCAPS comment; addenda to D42 item 2 and
  D44 item 6. For U4d-iii (the default's sentence with U4d-iv): `match_api.md` §6.3.3 (`RX_VM_SEARCH`, what "hybrid" means, what the frame and budget stamps
  cover, the sentence at §6.3.5¶7 and §6.3.8¶7); `tuning.md` (the flag and its axis); `limits.md` §8.4 (4.5); the guide's and README's "captures need the VM";
  CHANGELOG.

## 5. Gains and losses

### 5.1 Why every split pattern, not only some

Review r354 found that the full move's match-here loss sits in the patterns whose VM needs no resume stack, and main ruled
the split for those, the others moving completely. Measured, that is the MIXED rule below. All three were built from one
trial compiler and run on the same texts (mean / median / patterns worse by more than 4.4 %; 471 patterns):

| | full move | MIXED: split without a resume stack, full move with one | **SPLIT everywhere (proposed)** |
|---|---|---|---|
| object size | 0.43 / 0.47 / 4 | 0.48 / 0.50 / 2 | 0.53 / 0.55 / **0** |
| total bytes (today 4,921,402) | 3,092,621 | 3,208,587 | 3,294,911 |
| search, the match alone | 0.51 / 0.53 / 5 | the same | the same |
| find-all, dense, 4 KB | 0.53 / 0.56 / 3 | 0.54 / 0.57 / 3 | 0.54 / 0.57 / 3 |
| match-here, at a match | 1.20 / 1.35 / **315** | 0.89 / 1.00 / 6 (worst 1.44) | 0.97 / 1.00 / **0** |
| match-here, a match after a prefix (`here-mid`) | 1.22 / 1.40 / **285** (worst 6.40) | 0.90 / 1.00 / 6 (worst 6.40) | 0.98 / 1.00 / **0** |
| match-here, wrong first byte | 1.07 / 1.29 / **305** | 0.87 / 1.00 / 1 (worst 4.16) | 0.96 / 1.00 / **0** |
| match-here, long match (82 patterns) | 0.88 / 0.89 / 38 | 0.73 / 1.00 / 11 | 1.00 / 1.00 / 2 (worst 1.09) |

SPLIT EVERYWHERE is proposed, a simplification of the ruling:
- It loses no match-here cell; MIXED loses six patterns, one x6.4.
- It is ONE rule. "Needs no resume stack" (`RX_VM_FRAMELESS`) is known only after the VM program is emitted, long after
  selection. The earlier estimate, `RX_RESUME_FRAMES` = 1, is also made inside VM planning, and disagrees on 13 patterns. MIXED
  would need a second compile attempt on every pattern with a resume stack; 4.1's condition 7 costs one only where a counter
  loop is live (no census pattern).
- It needs none of the full move's exceptions: K238's patterns (match-here as a search) and the nullable ones need no
  decline row, and none of the 471 grows (others can, 5.2). `(\p{L}+)$` goes 140 -> 139 KB instead of 219, `(\p{Xwd})` 115
  -> 112 instead of 207.
- What MIXED would add: on the 137 patterns with a resume stack, match-here at 0.69 instead of 0.91 and 86 KB. That can be a
  later row of the same value, if a reader of match-here asks for it.

### 5.2 The split, cell by cell (instructions, against today; every match and slot equal in every cell)

| cell | patterns | mean | median | p90 | worst | worse by > 4.4 % |
|---|---|---|---|---|---|---|
| object size | 471 | 0.53 | 0.55 | 0.81 | 1.02 | 0 |
| search, the match alone | 471 | 0.51 | 0.53 | 0.75 | 1.14 | 5 |
| find-all, the match alone | 471 | 0.64 | 0.66 | 0.85 | 1.15 | 11 |
| search, one match in 4 KB | 275 | 0.73 | 0.82 | 0.99 | 2.30 | 6 |
| search, no match, 4 KB | 464 | 0.73 | 0.91 | 1.00 | 2.33 | 6 |
| find-all, dense, 4 KB | 275 | 0.54 | 0.57 | 0.79 | 1.31 | 3 |
| search / find-all, long match | 82 | 0.43 / 0.44 | 0.47 / 0.48 | 0.82 | 0.97 | 0 |
| match-here, at a match | 471 | 0.97 | 1.00 | 1.00 | 1.01 | 0 |
| match-here, wrong first / last byte | 464 / 415 | 0.96 / 0.98 | 1.00 | 1.00 | 1.01 | 0 |
| match-here, long match | 82 | 1.00 | 1.00 | 1.00 | 1.09 | 2 |

(Mean = geometric. A cell is missing where the pattern has no such text.)

- SIZE OUTSIDE THE CENSUS. "None" is true of the 471, not of the rule (r356 F5; object bytes, today -> split):
  `(a[bc]{6})(?=(?:x|yz){1,40}q)` 9,260 -> 48,783 (x5.3), `(foo)(?=.{0,10}bar)(?!.{0,10}baz)` 5,541 -> 14,845 (x2.7),
  `([ab]*a[ab]{9})c` 18,091 -> 30,218 (x1.7). The exact lookaround machine and the landmark walk are the cause, and the
  group-free twins are larger still. No size rule is proposed: no user pattern is known to need one, and the flag undoes it.
- MATCH-HERE. Same C text; gcc allocates its registers differently once the rest of the file changes. That is the whole of
  the two worse cells, `(\p{L}+)$` 10,255 -> 11,155 and `(a+?)$` 18,995 -> 20,185 over a long run.
- SEARCH, no or rare match, x1.5 to x2.3: six patterns of one fixed length made of wide classes
  (`([aeiou])[bcdfg][hjklm]...`, `(?<g>\b\w)(?&g)*`, `(\w+?(?:\b|))`: four strings of classes, and two with a single wide
  class at a word edge). The window search tests every position where the hybrid's walk takes one step per byte. The
  group-free twin makes the same choice today, so this is a question about THAT choice, not about captures. Two more,
  outside the census (r354): `(\w)\b`, x1.41 on 16 bytes and x2.42 on 4 KB, and `(?:(\d+))px`, x1.33 on prose.
- THE CLASS IS WIDER THAN SIX (r365 F3): a pattern of fixed width made of classes, ONE CLASS INCLUDED. Of the reviewer's 46
  ordinary patterns (`cost.py`, `cost.txt`) 14 are worse by more than 4.4 % in some search regime: 12 of the 26 that take the
  window search, `([a-z]+)\d` (unanchored, x1.05) and `(?i)error: (.*)` (below). `([^a-z ])` x1.66, `([.!?])\s` x1.33 to x1.66,
  `\b(\d{4})\b` x1.42, `([+-])\d` x1.94 on a late match and x1.31 on dense find-all. All of these also gain, x0.2 to x0.75,
  with the match at hand.
- ONE MATCH LATE ON A LONG LINE (r365 F2), a slower class this table did not have: today the VM hands its pre-check's
  position to the scan as `search_from`, so the reverse walk stops there. In the split the scan holds `handoff_position`
  itself and its reverse walk still stops at `search_from`; with a tail like `.*` it reads the text back. One match after
  4,000 bytes, no newline: `(?i)error: (.*)` 1,212 -> 29,011 on dashes and 15,140 -> 42,862 on JSON; `"code":(.+)` 34,940 ->
  73,178; newlines every 115 bytes still x1.54. The `--no-captures` twin has the same cost today (main's time, one match at
  the end of a 60,000-byte line: 410 ns with captures, 11,982 ns without). U4d-i repairs both first: planted by hand in three
  artifacts it gives 1,002, 14,797 and 34,868, all at or under today. The table above was measured before it; it only lowers
  the split's cost.
- FIND-ALL pays 14 to 15 instructions more per call than the full move on short texts (`(.{3})cat` 102 -> 117): the VM
  iterator's call into the search. The cheapest patterns show it as a loss; 11 are over the line.

THE 44 ORDINARY PATTERNS of review r354 (`hand44.py`, its texts and driver): size 0.53, search 0.51, dense find-all 0.56,
no match in 4 KB 0.77 (3 worse, 2.42); match-here 1.00 with none worse in every cell. Under the full move match-here was
x1.40 at a match (39 worse; `foo(bar)` 63 -> 154, now 63) and x1.49 at a wrong first byte.

THE DIAL. All five `--tune` positions were run on both sets: 5 x 503 patterns, every answer equal. Size 0.53, search 0.51 to
0.52, dense find-all 0.54, no match 0.73 and match-here 0.97 at every position; no size loss at any. The worst
search on the match alone is x1.14 at -2 to 0 and x1.29 at +1 and +2 (7 worse instead of 5).

### 5.3 Correctness of the split

- r359's repair (4.2) changes the text of ONE of the 463 census patterns, `(\s$){1,3}`; 5.2's
  whole table was measured again with it on U4a's compiler (`capdesign4_evidence/results/sum4_0.txt`): the split reaches the same
  471, as many are worse in every cell, no mean or middle value moves by more than 2 points of a hundred, and none on the
  owner's page moves by one. Total 3,289,637 bytes (it was 3,294,911).
- Answers on long texts and in caller buffers: 4.7, THE EDGE.

- 503 census patterns, 7,764 rows at each of five tunes: every match and slot equal to today's.
- 3,600 generated patterns of the reviewer's grammar against libpcre2 10.46 (`fzsplit.py`; search, match-here and find-all;
  two seeds at the default dial, one each at `--tune=+2` and `-2`): 2,669,280 texts, 41,172,483 calls, 4,347,451 matches,
  0 wrong. 1,334 of the patterns matched on no text, so they test only the refusals.
- NOT covered: UCP patterns under the split; a sabotaged trial to show the generator would see an error (4.3's 12 wrong rows
  show that the census run does).

## 6. The timing rule (written before any data; gates U4d-iv only)

**What is compared.** This section judges ONLY the switch (U4d-iv), on landed code: U4d-iii's tree, on against off. SPLIT:
built with the harness lever that forces the split on (4.5), or, equal by U4d-iv's gate, the switched default. TWIN: the same tree and pattern without it (there the default is off, and U4d-iii's identity
gate has shown OFF is today's artifact but for the stamp). TWIN again as a third arm, in the same window (the null). All at
`--features all`, pinned tier, the dev box, quiet. One variable.
AMENDED before any data (main, 2026-12-29, lane capnight, R-1 and R-3): the rule runs on that lane's own programs, 16 code layouts each as the trials, in
place of the bench's pinned tier, because a one-build ratio cannot be told from code placement; every number of the rule stays. A cell whose run
decides nothing (row 0) and whose re-run reads SLOWER gets one confirming run more, as `rule3.py` models it. `docs/dev/lanes/capnight_report.md`.

**Classes, each judged by itself** (r354 F3: an average over all hid a class that loses). A class is the split's own search
form, `RX_DFA_SCAN`, because that is what replaces today's search:

| class | census | timed | instruction means of the class, S / N / F | of the timed 12 |
|---|---|---|---|---|
| start-anchored (`attempt`) | 93 | 12 | 0.47 / 0.55 / 0.61 | 0.46 / 0.59 / 0.56 |
| window search (`cover`) | 160 | 12 | 0.62 / 0.76 / 0.47 | 0.79 / 0.91 / 0.47 |
| reverse from the end (`rev-end`) | 64 | 12 | 0.53 / 0.70 / 0.67 | 0.51 / 0.69 / 0.66 |
| `unanchored` | 143 | 12 | 0.82 / 0.95 / 0.66 | 0.79 / 0.94 / 0.62 |
| the bench's own | 10 | 10 | 0.84 / 0.96 / 0.41 | all |

The class means are over byte corpus patterns without the guards (`timeset.py`). Each 12 are the lowest by sha256 of the
pattern text. The window class's 12 gain LESS than the class, so that cell errs towards finding a loss; the others are
within 0.05. `landmark-walk` (3 patterns) and `empty` (8) are too few to judge and are not timed. The bench's 10 are also
counted in their own classes: 93 + 160 + 64 + 143 + 3 + 8 = 471.

**Guards, 14, each judged alone in ONE regime.** No match: the two worst class strings, `(?<g>\b\w)(?&g)*`,
`(\w+?(?:\b|))`, `(\w)\b`, `([^a-z ])`, `\b(\d{4})\b`. One match at the end of one 4,000-byte line with no newline:
`(?i)error: (.*)`. Dense find-all: `(b|c)`, `(?i)(q)r`. One match in 4 KB: `(a)(?=b)`,
`((?:a(?!b)|ab)(?:cd){0,3}b)`. Match-here on a long run: `(a+?)$`, `(\p{L}+)$`.

72 patterns, listed by name with the manifest's hash in a file committed before the window. utf8 is timed in one guard only. The three added guards are r365's two regimes.

**Regimes: 3.** (S) search, one match near the end of 4 KB, or the match alone where the pattern allows no filler; (N)
search, no match, 4 KB; (F) find-all, dense short matches, 4 KB, or the match alone. Match-here is not a timed regime: 4.7's
identity gate shows its text is today's, and two guards time what gcc does with it.

**Cells.** 5 classes x 3 regimes = 15 cells, each the geometric mean over its patterns of SPLIT/TWIN ratios of medians (the
bench's O-129 answer to I-187). The FLOOR of a cell is measured, not borrowed: the same mean of TWIN2/TWIN1, resampled over
the patterns 10,000 times; the floor is the 95th percentile of its distance from 1, and never under 1 %.

| row | applies | verdict |
|---|---|---|
| 0 | the control fails: TWIN2's trial sums multiplied by 1.06 do not read SLOWER in a cell; or TWIN2 against TWIN1 reads SLOWER; or the cell's floor is above 3 % | that cell decides nothing; re-run it once, then the owner |
| 1 | a cell's mean above 1 + floor | SLOWER: the switch does not land as it is. The class is taken out of 4.1 by its search form, or goes to the owner |
| 2 | a guard: SPLIT median > TWIN median + TWIN's IQR AND ratio > 1.044, in the run and in one re-run | that pattern and its like go to the owner, UNLESS it is one of the seven no-match guards and the owner has said yes to `class-string-search` on the wider count |
| 3 | a pattern of a cell, whatever the cell's own verdict (row 0 included): SPLIT/TWIN above 1.2 in the run and in one re-run | that pattern and its like go to the owner: his rule is that no kind of use gets slower, and a mean hides it |
| 4 | otherwise | passes |

No line is chosen by hand any more: the earlier 1.35 for match-here is gone with the loss it allowed. The seven no-match guards
are EXPECTED to read slower (x1.4 to x2.4 in instructions); the long-line guard is expected EQUAL, U4d-i having landed. No timed pattern of the four
search forms counts above 1.044 in instructions (`timeset.py` keeps those out), so row 3 has no expected hit there. ALSO
REPORTED, never a verdict: each cell's floor, and the multiplied record at 1.08 and 1.10. Fifteen cells at 2.5 % each would false-alarm in
about a third of windows, so row 1 also needs the cell SLOWER in one re-run of that cell.

**What a cell can see** (`rule3.py`, the rule on made-up results, 12 patterns; "noise" is that of one pattern's ratio):

| made-up result | noise 0.5 % | noise 2 % | noise 4 % | noise 6 % |
|---|---|---|---|---|
| all equal | passes | passes | passes 89 %, undecided 11 % | undecided 72 % |
| class 3 % slower | SLOWER | SLOWER 98 % | SLOWER 32 %, passes 57 % | undecided 72 %, passes 25 % |
| class 5 % slower | SLOWER | SLOWER | SLOWER 81 %, passes 9 % | undecided 72 %, passes 12 % |
| one bad launch in either arm | passes | passes 99 % or more | never SLOWER above 2 % | undecided 72 % or more |
| one or two patterns x3, the rest 0.79 | to the owner | to the owner | to the owner | to the owner |

So a cell shows a class loss of 3 % only in a window quieter than about 2 % a pattern, and one of 5 % in most windows; the
report prints each floor beside the verdict. The earlier rule let one pattern at x3 among
eleven at 0.79 pass (r356 F6).

**Machine time.** The bench measured 0.5 to 1.1 minutes per pattern and arm for 2 to 3 regimes at `--trials 5 --budget 20`:
72 patterns, 3 arms = **1.8 to 4.0 hours, one night window**, plus the re-runs. A scratch-tier run of two patterns first
checks the estimate.

## 7. Group 0 at a fixed place: `(?<0>B)` (the next unit; not designed here)

`A(?<0>B)C` matches `ABC` and REPORTS only B (D193). In PCRE2 every spelling of a group named 0 is an error, so no valid
pattern changes meaning. When B's edges are fixed it needs no new mechanism.

**From U4, unchanged:** the fact's definition (group 0 asks the same question of the same walk), the writer's table and
start/end expressions, the split's rule, the flag, the listing, the identity manifest, the one-writer gate.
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
  differ only when the leading part could match text just reported. LIKE `\K` uses each byte once, and the next search is an
  ordinary scan from the reported end. LOOKBEHIND finds overlapping fields that `\K` misses (row 3: four reports against
  two), but must read before the resume point and needs another machine. RULED: LIKE `\K` (the owner, 2026-12-24, D193 add. 7).
- EMPTY REPORTED MATCH: `a(?<0>)b` moves on by itself, since the leading `a` lies after the resume point. With an empty
  leading part (`(?<0>)b` on `b`) the same match would be found again: that unit must state the advance rule.
  PCRE2's retry (not empty, at the same place) is the candidate.

**What U4 does now so nothing is rebuilt:**
1. The writer keeps two pairs apart: the MATCHED span (where S+k and E-k count from) and the REPORTED pair (slot 0),
   equal today. `emit_group0` is the one place that writes the second.
2. The per-group table is keyed by slot number, so slot 0 can be a row.
3. The find-all already resumes from the reported end (`emit_iter.c` reads slot 0's end). No U4 code may resume from the
   walk's accept position instead; a review item.

**What that unit must change, and U4 does not (r354 F6).** The writers are ready; three READERS still take slot 0 as the
MATCHED span: `emit_match_def` and `emit_match_caps_def` (`emit_comb.c`: `capture_spans[0][0] != ctx->pos` answers -1, and
the length they return) and `pcrec_emit_compound_match` (`emit_compound.c`). They are the search-then-check form of match-here,
which most `^` patterns use on a DFA artifact; with a reported start after the matched one it would refuse every match. And
`_match_caps` computes the end as `ctx->pos` plus the length `_match` returned, so `_match` must return the CONSUMED length,
as it does for `\K` (match_api.md §3.1¶19), not the reported one.

## 8. Predicate labels, and what the later tagged stage keeps

A label's start and end are two tags on the edges of B, the same as a capture group's (building block `tag-edges`).

| of U4 | in the tag-edge step |
|---|---|
| the record: per boundary, an anchor and a constant, or unresolved | KEPT. A label whose edges are fixed needs no tag at all; the tagged machine is built only for the set still to find |
| the per-group fill table | KEPT, one row more: the source is a register or a final-state table |
| the split's rule (4.1) | becomes a first-match list: resolved / tagged / VM |
| the search's engine as its own value, the recorded-verdict column, the flag, the listing, the one-writer gate, the manifest's method | KEPT |
| "a tracked group on a success path is an internal error" | REPLACED by the register row |
| `RX_VM_SEARCH` | KEPT. It is a new decision stamp, so it is itself the event register row 7a waits for (decisions listed from the Job): 7a rides with U4d-ii, not with the later stage. The full-DFA artifacts then have several routes that read "dfa" and need a stamp too |

No U4 code is thrown away. A label's own rules (reset on entering a branching, the last pass's value) do not conflict
with `fixed`: such a boundary is set on every path, by the last iteration. Left open for that step: the cap on tags, the
form of the finish pass, whether priority inside a window equals the whole pattern's choice, and tags to the right of a
k-fold `&`, which grow the machine as 2^(k+1).

The VM as a consumer (skip the saves of a resolved group; formerly U5; match-here is now its natural reader) stays DEFERRED:
no measurement isolates its cost (D77). Its count today: 48 of the 374 declined captures-only patterns have a resolved
group, and 76 of the 921 have all of them.

## 9. Build units, in order

U1 (recorded verdict), U2 (one success writer) and U3 (the fact) are on main.

| unit | what | size | gate | witnesses, sabotage | movers |
|---|---|---|---|---|---|
| **U4a** groundwork | register row 54: the analyses table's recorded-value column; `cand_finish_of` takes its asker, both answering as today; the one-writer census gate (r233 F2) | S-M | byte identity over the corpus (`scripts/emit_sweep.py`, comments on) | the gate red on S1135's shape; re-run the rows anchored in `pcrec_select_engine`, `emit_dead_group_fill` (S510), `emit_search_success` (S788), the fill's call and text (S190, S4538), S174, S739 | none |
| **U4b** the listing of a composition | section 12: `--emit-facts` takes a `.rxt` file and `--target` | S-M | CLI tests; `cli.md` and `facts_listing.md` hunks | `selfcall` (g4, g5 `read:delivered`), `zerocall` (all `dead`); sabotage: the delivered set keyed on the callee's groups | none in artifacts; a CLI refusal becomes output |
| **U4c** the full move where there is no VM or the caller asked (4.6) | the FIXED verdict, read by the `&` refusal row, the island row and the `--engine=dfa` override; 4.4's `per-group` rows; the `--emit-ir` text (reached by `--engine=dfa --emit-ir`); spec hunks | M | `--engine=dfa` over all 503 and the UCP boundary against libpcre2, `&` against the brute-force model; the identity gate shows no mover | 3.3's patterns, one per arithmetic arm; span row writes unset; `_match_caps` bypasses the writer | none: refused -> compiles |

U4d IS FOUR UNITS, each green on its own (r365):

| unit | what | size | gate | witnesses | sabotage | movers | abi step |
|---|---|---|---|---|---|---|---|
| **U4d-i** the reverse floor (BUILT, lane backfloor, 2026-12-25; D208 add. 10) | landed as U-F of `caret_scan_design.md`; U4d-iii requires it. `rev_floor_of` (`src/gen/emit_dfa.c`): the reverse pass stops where the forward scan started, asked of the position and never of which body runs, so the split's static DFA body takes it with no edit; `docs/spec/tuning.md` §2.62 | S | the level check that replaces this row's text check of the reverse bound: the `back` cells of `tests/litscan/gate_growth.py` (bytes read backwards, with the floor and without) | `tests/litscan/rev_floor.rxt`; U4d-iii's own gate asserts the floor in the split's static body: `(?i)error: (.*)` with the lever on | S5453 to S5457 | none left to U4d | none: program text only (D207) |
| **U4d-ii** groundwork | T3's walk moved up (4.2); the search cells moved off the FINISH row (4.5); `dfa_walks` reads the path's members alone; the two memo keys take the search's engine; register row 7a | S-M | byte identity over the corpus; make test | none new | the rows anchored in the moved code, re-run | none | none |
| **U4d-iii** the split, dark (BUILT, lane capu4d3, 2026-12-26: `docs/spec/tuning.md` §2.63, `tests/captures/run_split.sh`; 514 corpus patterns split under the lever) | the search's engine and `others` in `EngineFit`, `decline-split` and condition 7, condition 5, the "public entry" reader, the product lowering (4.3), the tie's scan, `pcrec_cand_finish_vm`, `RX_VM_SEARCH`, the public deny flag and the harness lever that forces the split on (4.5), default off, `limits.md` and spec hunks | M | make test; axes; with the switch forced on every gate of 4.7 (match-here and not-split identity with their floors, edge check, asker witnesses, literal sweep, `run_nomatch_caps.sh`); with it off, identity but for the stamp | one per condition of 4.1; 4.3's two; the long-text tie patterns of 4.7 | flag ignored; erased lowering; the caller reads the search's engine; each condition dropped; `decline-split` records its attempt; the tie calls the entry; the need per route again | the new stamp line on every VM artifact, nothing else | ONE, the next number at landing |
| **U4d-iv** the switch (BUILT, lane capu4d4, 2026-12-29: the default is `src/core/axes.def`'s state, the harness lever is retired, the manifest is the `movers` part of `tests/captures/run_split.sh`; the check counts a corpus pattern once per set of options: 566 split, which are 513 distinct patterns, and 10 that never match) | the default on; the manifest; re-pins; one spec sentence | S | section 6 GATES THE MERGE; the manifest equals the movers; REACH sweep (4.7); make test, axes | the 463 split census artifacts and the 8 never-matching | default back off (the manifest check reddens) | 471 census artifacts | none: selection only (D207) |

U4d-iv alone waited for section 6 and the owner's answer on the wider count. A bad class there costs one line of 4.1.

WHY THIS ORDER. U4c gives the writer's new rows a real client with no possible loss, so they are reviewed and in use before the
split, and the predicate and `&` work do not wait for a night window. U4b depends on neither U4a nor U4c and may go in
parallel; it must land before U4d-iv, whose manifest check reads the listing. U4c's own witnesses check routes, not the listing.

WHAT U4a's GATE CANNOT SEE (r356 F7): both askers answer alike in U4a, so a reader given the WRONG asker leaves every byte in
place and shows only in U4d-iii. The review of U4a therefore checks each reader against 4.2's table.

READY: the owner's go covers U4a to U4d (D208 add. 7). U4d-ii starts when main has re-checked this revision; U4d-i is
built (its row), and U4d-iii follows both.

LEFT OUT of U4a (r354 F7): folding `emit_compound.c`'s part-group fill into the writer (r233 F10). No artifact reaches that code
(sabotage S895 is declared UNREACHED), so no gate could fail on the change. It stays with S895 until a pattern reaches it.

ABI (D207): U4a, U4b and U4c are not steps: no artifact that compiles today changes, and `RX_ENGINE "dfa"` with `RX_NCAPS`
above 1 already exists (D75). Of U4d only U4d-iii is a step, at the next number at landing: it adds a stamp name.

Each unit gets its design check against this text and a code round before landing.

## 10. Standing questions (docs/design/CLAUDE.md)

1. **Measurement regime.** RELEVANT. Sections 3 and 5 are compile counts and user-space instruction counts (gcc -O2, dev
   box, libpcre2 10.46, warm single calls). Instructions are not time: table steps are dependent loads, direct tests are
   not, so a search may be better or worse in time than its count. A different regime could flip a small gain; section 6 times
   three regimes on this box only. Match-here runs today's text, so no regime can flip it beyond register allocation.
2. **Independent control.** RELEVANT. The fact: libpcre2 in three match loops. The split: libpcre2 on generated patterns, and
   today's artifact on the census. The movers: the model's manifest, not the
   C fact. `&`: a brute-force model from the spec text. The timing: a same-window null and a multiplied control that must
   read SLOWER. The population is counted by compiling, and the gate arm's three counts must sum to its rows.
3. **What moves on regeneration.** RELEVANT for the manifest only: regenerating it moves the gate's expected movers and
   section 6's list (its hash is in the frozen file), and no emitted byte. No table or constant is added; the one new stamp
   comes from the selection, not from data.

## 11. Reproduce

    # r365's witnesses, the 46-pattern cost table and the scan-form count: docs/dev/lanes/capdesign5_evidence/
    W=$PWD; E=$W/docs/dev/lanes/capdesign2_evidence; . scripts/tmpdir.sh; S=$PCREC_TMPDIR/scratch/capdesign2
    # the trial: a copy of src cli lib shared memfn Makefile under $S/trialb with $E/trial2.patch applied, then make.
    # One binary, four modes by the environment: CAPMODE unset (today), move, split (the hybrid's own scan), splitb (the split)
    export TRIAL=$S/trialb/build/pcrec SPIKE_DIR=$W/studies/dfacap_spike J=2
    # recount.tsv and prose.txt: made as in docs/dev/lanes/capdesign_evidence/ (recount.py; any English text of 27 KB)
    SCR=$S/run TUNE=0 python3 $E/split3.py recount.tsv prose.txt > split_0.tsv     # 5.1, 5.2
    python3 $E/sum3.py split_0.tsv ev_facts.json                                   # the means and the worst rows
    python3 $E/classes.py recount.tsv > classes.tsv; python3 $E/classsum.py classes.tsv split_0.tsv   # 4.5, 4.7
    python3 $E/timeset.py classes.tsv split_0.tsv                                  # 6
    SCR=$S/h44 python3 $E/hand44.py [--tune=N] > hand44.tsv; python3 $E/hand44.py --sum hand44.tsv    # the 44
    python3 $E/fzsplit.py $TRIAL SEED BATCHES OUTDIR                               # 5.3; EXTRA= for compiler flags

Section 4.2 and 4.5's checks and 6's table (`T` = capdesign3_evidence; trees are lent by `scripts/borrowtree --keep`, BASE
plain, TRIAL with `trial3.patch`, OLD with `trial2.patch`):

    BASE=.. TRIAL=.. TESTS=tests BENCH=../pcrec-bench/bench OUT=dir J=3 [X=--tune=2] python3 $T/same3.py > same3.tsv
    BASE=.. TRIAL=.. OLD=.. OUT=dir python3 $T/stamps3.py $E/results/classes.tsv.gz; python3 -I $T/rule3.py

4.2's edge and readers, 4.5's window stamp, 4.7's witnesses (`F` = capdesign4_evidence; the trial is `trial4.patch` on U4a's
commit 9aacaa7c4 in a borrowed copy, `CAPMODE=splitb` and `TIE=inline`, `reloc` or unset; `results/` holds the output):

    python3 $F/readers4.py src; python3 $F/pop4.py recount.tsv 2016 > pop.json
    TRIAL=.. python3 $F/edge4.py pop.json DIR > edge.tsv; TRIAL=.. python3 $F/ans4.py pop.json edge.tsv inline all DIR
    TRIAL=.. python3 $F/cost4.py pop.json edge.tsv DIR; BASE=.. TRIAL=.. python3 $F/stamps4.py pop.json DIR
    TRIAL=.. XS="|-fcomments|.." python3 $F/flip4.py popw.json DIR; TRACE=1 TRIAL=(trace build) python3 $F/flip4.py popw.json DIR

Raw output: `capdesign2_evidence/results/`, `capdesign3_evidence/`. The full move, the `&` model, group 0 and the fact's
oracle: `capdesign_evidence/`. The model, its selftest and the older census: `dfa_captures/fixcap_*`; `fixcap_fact.py
gatearm` makes the gate arm.

## 12. The listing of a composition (U4b)

`--emit-facts` takes a pattern only: a `.rxt` file operand is refused on every query surface. So the groups of a
composed pattern, where delivered groups and called definitions meet, cannot be seen, and U3's witnesses check routes
instead (`run_facts_checks.sh` [facts-groups] (c)).

- SURFACE: `pcrec --emit-facts[=ENC] FILE.rxt --target NAME` prints today's listing for that target's compile, with the
  file's own options. `--target` is required when the file declares more than one (the refusal lists them, as a compile
  does). No `-o`. Other query surfaces keep their refusal.
- MECHANISM: the file's ordinary compile path up to the record, then the existing renderer. No second renderer, and no
  new column: the group's number is its slot. A second listing that shows `piece.kept` beside `g4` waits for a reader.
- WHO READS IT: U4d-iv's manifest check; the sabotage row that keys the delivered set on the callee's groups, which
  moves no route and is invisible without it; and a person asking why a composed pattern is on the VM.
