# The byte loop's table form: a row above B-walk

**Status: PROPOSED (lane loopmend, 2026-12-26).** Go: D238. Request: `memfn/docs/requests.md` R-62. Built only if `docs/dev/lanes/loopmend_rule.md` says so;
"four" below is the number that run judges. No code yet.

## Goals
1. A caller whose pattern looks for one of several kinds of byte (`[A-Za-z0-9]`) gets a faster search: at most 0.85 of today on text without a match, 0.95 on natural text.
2. No kind of text gets slower: means at most 1.03, no natural text over 1.20 for any pattern.
3. The next kit worker finds the choice in the table of rows, with its condition and its measured basis, not in an `if` in a loop writer.
In a conflict 2 beats 1 beats size. **Not goals:** SIMD (D210), the choice of the byte loop itself, K249, a table offered by pcrec, any other loop.

## The row
In `ren_search[]` (`memfn/src/window_ren.c`), `RB_WALK_TABLE`, first above `RB_WALK`; `RB_WALK` does not change.

| column | value |
|---|---|
| key | E-find, `REN_PICK(FF_WALK)`, id `B-walk-table` |
| predicate | `walk_table_holds`: the site offers no table for the stop (`w->table[stop_ix] == 0`), the stop's test has 4 written compares or more, and `byte-table` is not denied |
| find | `wf_b_walk_table`, the text below; head, skip, libc (0) as B-walk's |
| define | new column on search rows: the table, at file scope (the stream row has such a column for the skip table) |
| basis | the loopmend run: its verdict line and date |

**The count is the writer's.** It counts the compares WRITTEN, not the ones gcc makes (gcc folds a range into one and merges further). `kit_set_test`
(`memfn/src/generic.c`) writes the ranges and knows each one's written compares (1 at an edge or for one byte, else 2). Its loop
gets one more output, that sum, and may be asked without a text. The predicate reads it from there. No second walk over ranges is written, so the count cannot drift from
the text. The 4 is a named constant with its label (D149: measured, regime = this run).

**An offered table** keeps today's text (B-walk, C-table): the condition fails. That text has the shared step too; it was not timed here and is left.

## How the frame's rows come to take a predicate
Today `ren_find` is asked twice on E-find: over the SITE before any plan exists (`wf_renders`, may this frame render this pick?) and over the PLAN (`wf_find_decide`, passing no
subject). `wf_tables_check` therefore refuses a predicate there, and names the fix: one context type. So:
1. `ren_x { const mf_site *s; const wf_bx *b; }` is what every predicate of the search and fused tables reads. `b` is NULL when only the site is known. The two E-stmt
   predicates read `x->s`, `b_fn_holds` and the new one `x->b`. `ren_find(..., NULL)` for E-find goes.
2. A predicate over the plan answers 0 when `b` is NULL. The renderable set stays right because of 3.
3. The check's refusal becomes a rule: an E-find search row with a predicate must have, below it, a row with the same keys and none. So the pick is always rendered, whichever
   way the predicate goes, and the two askers cannot disagree. A predicated row without that row under it is refused when the art begins.

## The text (what the run times; the kit's must equal it, names included)
File scope: `static const unsigned char H_st[256] = { 1, 0, .. };` with 1 for a stop byte, one line, in the skip table's layout. In the loop's head, for a stop at offset d:

    { size_t H_k = H_c; while (H_k + d < H_n && !H_st[H_s[H_k + d]]) H_k++; H_c = H_k; }

`H` is `<prefix>_mf<handle>_`. The own cursor `H_k` keeps gcc from joining this step with the step after a failed window (findwhy: 3 jumps a byte become 1). The bound, the
window's test, the resume and the proof that the stop's test may be dropped are B-walk's. `loopmend_evidence/arms.py` writes the timed text; the build checks the kit against it on the 150 patterns.

**One table a site, no sharing.** Asked for: sites of one artifact with the same set share a table. Counted (`sites.py`, 7,637 patterns, with and without groups): no artifact
has two byte loops at all. A register of tables would be code no artifact reaches, so it is not built. Trigger: the first artifact with two such sites.

## What says so
- **Trace:** `FDROUTE .. row=R7w ren=B-walk-table`. Rows: `tests/memfn/renderer_rows.tsv` gains (R7w, B-walk-table, E-find), witness `[A-Za-z0-9]`.
- **Stamps:** none. `MEMFN_FORMS` names SIMD forms, `MEMFN_LIBC` libc calls; neither moves. The reader of an artifact sees `_st[256]` and the option below.
- **Deny lever, public:** `--memfn=no-byte-table`, a row of `memfn/src/options.def`, no bit in `lib/pcrec.h`. Public because a caller can see the row slower (findwhy: up to 1.10 on a
  natural text, 1.23 on a made one; a table also costs a call that finds it out of cache). Denied, the text is today's, byte for byte.
- **Spec:** `registry.md` §6 (the option and the floor on their number), `tuning.md` (its own section, and that it costs about 400 bytes at four written compares).
- **Card** (D176): `kit-grid.tsv`, next version, `walk_table`: form, pattern, text, compiler; the method is `loopmend_evidence/bundle` as it stands.

## What moves, what does not
- **Moves:** the program text of patterns whose window search has a byte loop of 4 written compares or more: 342 of 7,637 patterns of the corpus and this lane's list. Pins in the same commit: the (B)
  identity pin, the size rungs, the `.rxt` census if it counts text, `purity_rows.tsv` and `decider_census.py` (they quote rows of `ren_search[]`), the axes shard list (one more deny).
- **Readers of the row id or of the stop's test kind, to move with it:** `memfn/tests/g2/g2_win_gen.c`, `memfn/tests/run_g2_win.sh` (its counts for B-walk),
  `tests/memfn/d27_frame/d27_frame.c` (the `MF_WSEARCH_WALK` stop check, line 1018) and sabotage S2992. The row is keyed by WALK, so D1w sites reach it too (one member,
  one compare: never picked).
- **abi: no step** (D207). Matcher program only: no entry, stamp name, `rx_info` member or scaffolding changes.
- **Does not move:** which search is chosen, which byte it stops on, its price (`kit_find_cost`), `MF_SITE_ABI`, `MF_CLASS_V`, SIMD text, any answer.

## The writer's other callers: out
| caller | why |
|---|---|
| `wf_member_of` for the window's own test, and `set_at` in `ofsskip.c` | run once a candidate, not once a byte; a table there is another question |
| `formhash.c` | writes the compare form in order to time it |
| `generic.c`, `member_test` in the forward and backward loops | a byte loop, and it may lose the same way, but a different one (the whole predicate is its test, the backward one counts down). Read, neither counted nor timed. Trigger: a loss traced to one of them |

## Tests
- **Answers:** `tests/shown/` holds the patterns findwhy named; the corpus runs with and without the option (`make test-axes`); `memfn/tests` G2 gets window cases at 3, 4 and 5 written compares, stop at offset 0,
  above 0 and below 0 (behind a lookbehind), the stop on the last byte, and no stop at all.
- **Choice:** at 3 and at 4 written compares the row does and does not fire; with an offered table it does not; `[^a]` (2) does not.
- **Sabotage rows** (ids at the build): the table inverted; the cursor not handed back; the bound `<=`; the threshold one off either way; the offered-table condition dropped; the check
  of a predicated row without its unconditioned row deleted; the option unread.

## The standing questions
1. **Regime:** throughput and short calls, stops rare to one byte in two; Zen 4 with gcc 15.2 decides; clang here, and the Mac's compilers, can veto. A different regime could flip it: a table out of cache on
   short calls (mark E), and compilers, gcc as well as clang, that already turn some written compares
   into a bit test (they gain less or nothing).
2. **Control:** answers of every program equal on every text, against today's text, which the corpus holds to libpcre2; the list of patterns is new, halved by hash; the number of patterns at each count is
   in the rule. A text of the same program run twice gives the noise.
3. **Regeneration:** re-running the measurement may move the 4, hence program text and the pins above; no abi step. The table's bytes come from the pattern, not from data.
