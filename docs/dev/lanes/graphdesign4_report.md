# graphdesign4 report: [GRAPH-FORM] design rev 3 (`docs/design/graph_form.md`)

Lane graphdesign4 (opus), 2026-12-01, branch `lane/graphdesign4` cut from main a000b71e8. Design only: no edit
under `src/`, `cli/`, `lib/`, `memfn/src/`, `tests/`. Inputs: r133 (`docs/dev/reviews/2026-12-01-r133-graphform3.md`,
its "Manager rulings" win over the draft) and r134 (`docs/dev/reviews/2026-12-01-r134-gfdesign-pred3.md`, as ruled).

## STATE AT HANDOFF

OWED: none

STATE: done. `docs/design/graph_form.md` rev 3 committed (REVISION 3 block above REVISION 2; changes marked inline
`[r133 <ID>]` / `[r134 <ID>]`). The model directory `docs/design/graph_form_model/` adopts r133's drivers
(`seeds.py`, `proj.py`, `boracle2.c`) and BOUNDS counter (`cnt3.py`), extends them for every rev 3 fix, patches
`gfmodel.py` (`Machine(..., anchored=)`, a `\z` node; no default changes; control below), adds the pools
`w1`/`long`/`w_seeds2`/`w_whole`/`w_sites`, and writes rev 3's runs to `out/rev3/`. Its CLAUDE.md lists them.
Rulings file `docs/dev/lanes/graphdesign4_rulings.md`: empty at every read (before each commit and before this
report). Last R-n applied: none. Neither STOP RULE fired. Every answer-level fix reaches 0 wrong at its site. M3's
WHOLE build is today's `(?:P)\z` artifact through the product's one mechanism, with no new seam.

Numbers. Each carries its command, and the full commands are in REVISION 3. Setup:
- `boracle`/`boracle2` are built in `$PCREC_TMPDIR/scratch/graphdesign4/` against libpcre2 10.46.
- `M=docs/design/graph_form_model` and `O="rev1=True rev_scan=min rev_accept=min rev_lower=past"`.

- PREMISE TEST (all three reproduce as wrong before the fix):

  | id | run | before the fix | after the fix |
  |---|---|---|---|
  | SEEDS-1 | `seeds.py w1.txt site=nedfa ne=zero` | 142 wrong; `(?=ab)|a` on `ab` from 0 gives `(0,0)`, libpcre2 `0 1` | `ne=nonew`: 0 of 27,221 |
  | M3 | `w_whole.txt site=whole whole=post` | 133 wrong of 8,020; `a|ab` on `ab` gives nomatch, libpcre2 A+E `0 2` | `whole=inside`: 0 |
  | SEEDS-2 | `w_seeds2.txt site=adfa deadgate=s0` | 102 out-of-range reads | `deadgate=col`: 0 |

- Rev 3 rules over the 5 pools (a1/all1/wide/all2/rand1: 547,881 cases per site). 0 wrong at each site:
  - search with `cover=fix revend=fix`;
  - adfa;
  - nedfa;
  - whole;
  - `proj.py` at search, adfa and nedfa.

  Long reach (`long.txt`, random length 18, 39,833 per site), 0 wrong at each of search, adfa, nedfa and whole.
  Total 3,994,499 cases, 0 wrong.
- Plants, red at their own sites (all1/all2/rand1):

  | id | plant | wrong |
  |---|---|---|
  | SEEDS-1 | `ne=zero` | 3,424/12,758/9,334 |
  | SEEDS-2 | `deadgate=s0`, adfa | 528/1,059/531 |
  | SEEDS-2 | `deadgate=s0`, nedfa | 528/1,446/918 |
  | BOUNDS-8 | `revend=plant` | 1,590/18,401/16,811 |
  | BOUNDS-8 | `revend=primed` (rev 2's fact) | 1,298/9,894/8,596 |
  | BOUNDS-9 | `cover=plant` | 10,248/22,928/12,680 |
  | BOUNDS-9 | `cover=primed` | 9,661/12,123/2,462 |
  | M3 | `whole=post` | 53/5,828/5,775 |

- r134's own model (`run_witnesses2.py`, `PEEK_MODE=span|exempt`): span fails the four `^a` lines and exempt gives
  pgraph's answers. Family-4 under both arms reproduces r134's 1,236 / 921 mismatches for the anchored-entry shape.
- Control: `gfmin.py` after the `gfmodel.py` patch gives a1 48,427 / 0 and all2 222,395 / 0, equal to rev 2's.
- BOUNDS-6 counts (`cnt3.py rev switch=tent|all`): interned 531 vs 583 at n=16, and 24,129 vs 24,505 at n=124.
  Minimized counts are identical, which is why the plant reads an interned-count trace (`bounds6_sep.out`).

## FINDINGS APPLIED

r133 ("where" = rev 3's section):

| id | disposition | what was done | where |
|---|---|---|---|
| SEEDS-1 | FIX-NOW | The notempty retry root is NO_NEW_ACCEPT, not `noacc`. Witness `(?=ab)|a` `ab` retry at 0 gives `0 1`, with a hang detector. | 3.9 sibling, 3.10 retry row, Part 8 accept-admission row, 6.3 plant; M3-0/M3-2 |
| SEEDS-2 | FIX-NOW | The four dead-start readers READ the start-index column on search/adfa/nedfa. Witness `(?<!ab)c` `_match` from 2 under asan/ubsan. | 3.10 new row and FACT paragraph, 6.3 plant, U2 |
| SEEDS-3 | RULED | The ENG_ATTEMPT/`\G` decline is `analyses[]`'s per-pattern `attempt-look` ADMISSION row, reading the routing's per-node predicate through one shared helper. Its stamps and messages are byte-identical to today's; witness three shapes x auto/dfa in U3's identity gate. | 3.10 paragraph, 6.1 row, 6.3 plant, open question 8 |
| SEEDS-4 | DOC | The RESEED withholding is pcrec's own `reseed` conjunct `!dfa_primed(d)`, the offer has one PARKED alternative, and there is no kit event. The binding check is kept. | 3.10 |
| SEEDS nit | DOC | `!u->views` (:8212) is an assertion; the placement rule covers it. | 3.10 hat paragraph |
| BOUNDS-1 | DOC | Binds-at comes from BUILT counts: k=3 n~21, k=2 n~102, chain reverse w~16,000. Builds-within twins added. | 3.11 |
| BOUNDS-2 | DOC | Both budgets are stated per row (auto first): N~565/660, K~3,873/4,900, RESOLVE n~562/657. Entries C(n+3,3). | 3.2, 3.9, 3.11 |
| BOUNDS-3 | FIX-NOW | Priming rows are charged at interning to 32,000 and TABLE_ENTRIES, with the cell type stated. New 3.11 rows family. | 3.1, 3.6, 3.11 |
| BOUNDS-4 | FIX-NOW | Checker builds are MANDATORY. New single-lookbehind exponential row, witness `(?<=a[ab]{16})x`. Plant. | 3.1, 3.3, 3.11, 6.3 |
| BOUNDS-5 | FIX-NOW | adfa is OPTIONAL with its own 4,096 cap; its next row is search-and-filter. U2 oracle overflow cell and `-fno-anchored-dfa` twin. | 3.1, 3.6, 3.10, 3.11, 6.3 |
| BOUNDS-6 | FIX-NOW | The switch plant reads the INTERNED count through a new `PCREC_DFA_BUILD_TRACE` (stderr, env-gated, no default byte). | 3.11, 6.3 |
| BOUNDS-7 | DOC | The projection pin is a COUNT pin of charged cells. A CPU pin only at a C-measured separation. | 3.11 |
| BOUNDS-8 | FIX-NOW | rev-end is declined at LOCATE `rev-end` (`locate_rev_end_applies`) through a new fact `resolves`. Witness `(?<=ab)c+$` `abcc` from 2 gives `2 4`. Model 0 vs plants. | 3.1, 3.10, 6.3 |
| BOUNDS-9 | FIX-NOW | Cover joins the adist reader table and declines through `dist_accepts` beside `cc_unmarked`. The general-form grep `\.accept\b\|kn_acc` is listed. Witness `bar(?=baz)`. | 3.2 item 5, 3.10, 6.3 |
| BOUNDS-10 | DOC | Counts 85→87 SAB_REACH rows and 11→12 fno-ctx-node files. AXIS_DESC third reader. Verbatim min_fast quote. utf8 "~4 characters" made a reading. | 3.6, 3.11, 6.3, U2/U3 |
| BOUNDS-11 | FIX-NOW | (a) the build-site table now has cap, mandatory/optional and outcome columns; (b) the machine-fact record `primed`/`resolves`/`dist_accepts`; (c) PLAN: U2 re-derives 3.11 from printed counts. | 3.1, 3.10, 3.11 |

r134:

| id | disposition | what was done | where |
|---|---|---|---|
| M1 | FIX-NOW | Dead span rows apply to TESTED span obligations only; a PEEK-read member's dead state is a verdict. Cell `/^a|b/ & /./` WHOLE `b`. 7.5's members are marked PEEK-read. | 1.3, 3.4, 7.5 |
| M2 | DOC | 7.2 query: "a NON-SPAN obligation"; host-anchor span members are not readers (reach 0). | 1.3, 7.2 |
| M3 | FIX-NOW | The final pattern's WHOLE is a WHOLE build `(?:P)\z`, one artifact per mode (as match_api.md §3.6). The SEARCHED build of a WHOLE-only program is refused. Model run. | 3.4, 7.2, 6.3 |
| M4 | DOC | "Sections are stages" is labelled the MANAGER'S READING, unchecked. The misattributed restriction-targets reading (3) is removed (it is the IDEA's). The refusal clause is labelled as resting on the IDEA's reading (2). restriction-per-definition is named open. | line-71 paragraph, 3.7, 7.6 |
| M5 | FIX-NOW | 7.6 reads ANY exact role, as 3.7. | 7.6 |
| M6 | DOC | Under a no-VM restriction the attempt-look row's answer is a refusal. Added as a PRIME trigger. | 3.10, 6.1 |
| M7 | NOTED | Carried with widened-labels. | REVISION 3 |

r134's other items:
- N1-N10 and r125 F2/F13 were accepted as tabled. Rev 2's text stands, with no change needed except:
  - N7, superseded by M3;
  - N2's gap, which is M1;
  - N4's residue, which is M4/M5.
- N5 stays REQ-OPEN.

## OPEN QUESTIONS

- Kept REQ-OPEN, unchanged: compare-means, vm-fallback-regex-text, r130 N5, and the D196 add. 2 MANAGER READING (stated
  as a reading).
- New, for the manager (graph_form.md standing open question 8): attempt-look keeps the declined lookbehind's
  recorded row `product` rather than r133's "stays a `lookaround`-row node". Recommendation: accept. If U3's gate shows
  a byte difference, move the answer to a `product` admission conjunct at PR-2.
- `PCREC_DFA_BUILD_TRACE` is a new env-gated trace at U2 (no default byte). Recommendation: accept as the
  count-pin carrier.

## READINGS TO TEST

- attempt-look's per-node helper: one predicate shared by `pcrec_nfa_has_bot`, walked over the AST at selection, gives
  the same verdict as the routing over the NFA (U2 confirms).
- A `product`-row node's VM artifact is byte-identical to a `lookaround`-row node's (U3's identity gate on the three
  witnesses).
- The PARKED-only window offer is exact on a primed machine (the skip runs only in `s0`; hand-worked, U2's hat witness).
- utf8 binding point of the self-overlapping lookahead family (per character, not bytes/4; measured at U2).
- The priming-rows family binds near n~32 (hand-derived ~n^3; U2 confirms by the printed count).
- `0`-condition PEEK member (7.5): dead checker is a verdict (hand-worked; `0` not modelled).
- r133's printed counts and today's-binary stamps were cited at f6dc74ad4 (`src cli lib memfn/src tests` identical to
  a000b71e8: `git diff --stat` empty), not re-run.

## SELF-CHECK

- Scope: only `docs/design/graph_form.md`, `docs/design/graph_form_model/**`, this report and the history index
  changed (`git diff --stat a000b71e8`). No `src/cli/lib/memfn/src/tests` edits. Scratch is under
  `$PCREC_TMPDIR/scratch/graphdesign4/`.
- Every finding id of both reviews has a line above. Markers: `grep -c '\[r133 '` = 49 and `'\[r134 '` = 17 in
  graph_form.md.
- STOP RULE: not fired. PREMISE TEST: three premises reproduced as wrong before the fix.
- Model control: `gfmodel.py` patch reproduces rev 2's committed outputs (a1, all2).
- No `cd` chains, no `git stash`, no `commit -a`. Commits name their paths.
