# The byte loop's vector form: the loop as its own function, SIMD rows as its bodies (R-64)

**Status: PROPOSED rev 2** (lane r64cut, 2026-12-26), cut to placement (A) by the owner's D240 and main's answers in `memfn/docs/requests.md` ("R-64: `vector-loop-placement` ANSWERED", "R-64 rev 1: the kit's five questions, by slug"). Go: D239 (design AND build); this is the design step only. Re-check: review r395. Order (main, 12-26 22:55): U1 (the shared relation, 0 bytes move), then the wrapper as its own landing with the DEFAULT output timed, then the vector rows. No code yet.
Evidence: rev 0's `docs/dev/lanes/r64des_evidence/`, rev 1's `docs/dev/lanes/r64des2_evidence/` (both re-used) and rev 2's `docs/dev/lanes/r64cut_evidence/` (new); every number names its command there or here.

**Changelog.**
- **rev 2** (r64cut): cut to (A). (B), (B') and (C) are one line each in §3.6. The function is stated byte for byte (§3.4): its `__body` holds today's loop text UNCHANGED, the parameters keep the site's names, and every level returns exactly what that loop leaves. The default move is re-counted for that text (§3.5): gcc-16 -O2 machine code moves on **52 of 143** census patterns, not rev 1's 139, whose splice had also rewritten the test. The wrapper takes no abi step (main, `vector-loop-wrapper-abi`; D207), the step comes with the vector rows. Units re-cut in main's order (§9), the pcrec hunks listed (§9.4), the wrapper's timing shape (§7), the answered questions recorded (§10).
- rev 1 (r64des2, 3213a13d5; answering r390): the homes H1-H5, four placements by bytes, vany's loop shape.
- rev 0 (r64des, 03c0d5a0f).

## 1. Goals

| # | goal | who benefits | measurable form |
|---|---|---|---|
| G1 | At a window site whose stop is found by a byte loop, a `-fmemfn-simd` artifact finds the stop faster than the yardstick | a caller who opts into SIMD (D210) and searches text where stops are rare | SIMD-on over yardstick, at most 0.70 on text without a match and 0.90 on natural text, pooled by pattern (PROPOSALS until the rule is frozen, main 19:05) |
| G2 | No regime gets much slower, R-64's two in particular: stops close together, and short calls | the same caller | no cell over 1.10 on natural text, no mean over 1.03 on packed near misses, and no short-call band (0-15, 16-63 bytes) over 1.05 (PROPOSALS) |
| G3 | The default artifact moves ONCE, by the wrapper (D240), and the move costs no caller time | every caller who does not opt in (D210) | the wrapper's movers manifest equals its census (§3.5, counted at the build), answers identical, and its timing (§7) shows no losing cell by the frozen rule; a pattern it slows goes to the owner through main (D240) |
| G4 | The step is ONE function the plan names and the emitter writes (D240's general rule; architecture.md row 61): scalar, table and vector are bodies of it, found in the homes that already exist | the next kit worker; E-stmt's walks later (§3.4.6) | one wrapper row and its level rows in `ren_search[]` and the (form, level) relation, one deny per level plus the wrapper's, `MEMFN_FORMS` tokens. No second loop writer and no second level table |

In a conflict G3 beats G2, G2 beats G1, and G4 beats size. **Not goals:** a SIMD default (D210); the choice of WALK itself (R7w); the scalar table row (R-62/D238, which keeps its own rule); E-stmt's walk arms (`vector-loop-groups`, answered: a follow-on, §8); K249; reopening the set-FIND default question (`walk_vs_v1_record.md`).

## 2. Why no form is taken today

**The premise test re-run at 7fa61bcd2** (`r64des_evidence/premise.sh WORKTREE OUTDIR`, build `make CC=gcc-16`, output `r64des2_evidence/premise_7fa61bcd2.out`): each of the six R-64 patterns, with groups and with `--no-captures`, at the default and at `-fmemfn-simd=x86-64`, `x86-64-v3` and `armv8-a`, with `--features all`. **48 of 48 artifacts stamp `MEMFN_FORMS "none"`.** The control is live: `\d{30}` stamps `span-vector@q16` at armv8-a and `span-vector@w32` at x86-64-v3 (`build/pcrec -p rx --features all --no-captures -fmemfn-simd=T -o OUT --pattern '\d{30}'`).

The cause is rev 0's, unchanged, and r390 held it (36 trace compiles):
1. The FIND has no SIMD row. fd row R7w picks WALK. On E-find the only renderer row keyed by WALK is B-walk (`window_ren.c` `ren_search[]` `RB_WALK`), whose text `wf_b_walk` (`window_find.c:88-94`) is scalar.
2. The byte-table instructions serve the CHECK only (the V span, `window_vform.c`).
3. At target `x86-64` there is no byte table (SSE2 only).

With groups, four of the six reach E-stmt's composer arms, not B-walk (rev 0 §2's table, held by r390). The row reaches 2 of the 6 as written and 5 of the 6 without groups.

## 3. ARCHITECTURE

### 3.1 The conflict, and how D240 settled it (r390 F1, F2, F12)

B-walk's text is a piece in the middle of ONE line. The kit writes the line: E-find's whole search is the statement expression `wf_find_expr` builds (`window_find.c:254-280`), inside the statement frame `wf_frame` (`window_text.c:262-303`). Between the SIMD-off text (OFF) and the SIMD-on text (ON), the contract admits whole bracketed lines plus two asides: the replaced call line, one `return <fn>__body(..);` per selector (`docs/spec/limits.md` §8.3¶1; C18 (c), `tests/memfn/simd_floor_check.py`), and the moved header line (`docs/spec/match_api.md` §6.3.10¶15). pcrec's StrBuf refuses a bracket opened or closed mid-line (`src/core/sb.c:248-272`).

So a vector step cannot sit in the line itself without a new kind of guarded text. The owner's rulings already prescribed the way out, and D240 made it the rule:
- D155 item 6's AMENDMENT: "The SIMD-off artifact routes through the helper too — a one-time, measured byte move and abi event — so the floor rule stays exact." (Its "abi event" predates D207; read through D207 the wrapper takes no step, §5.)
- D201 add. 2 ("the function goes inline so it's just code organization? If that's true I don't have a problem with that") and add. 5 ("Policy is inline wrappers where possible").
- **D240:** "vector loop placement: yes. this is what i thought we were doing." The loop moves into an always-inline function at every layer, SIMD off included, landing only after a timing of the default output; and, as a GENERAL RULE, each planned search step is written as its own function, an exception needing a measurement.

Under (A) the piece in the line becomes one plain call at every layer; the level choice is the selector's, at file scope, through the EXISTING replaced-call-line aside. No new guarded-text kind, no seam step, no StrBuf change.

**Pre-existing drift (r390 F12), filed by main as K264:** the replaced call line is not compensated in the quoted lengths today (`\d{30}` at 56149479f: 18966 bytes at OFF and x86-64, 18929 at armv8-a, 18931 at x86-64-v3), so limits.md §8.3¶1's last sentence does not hold. (A)'s vector unit adds replaced call lines of the same kind; its quoted lengths are exact once K264's repair is. K264 is main's and is not this design's to fix.

### 3.2 HOMES (r390 F8-F11, F16): decided before any unit

**H1, the loop writer: ONE, vany.c's kernel generalised (F8).** `mf_kernel_find_any` (`memfn/src/vany.c`) already has the vector bodies' contract: "the least i in [pos, n) with subject[i] a member, else n; reads only [pos, n)" (vany.c:33-35). Its text has the seam's shape: `<fn>__body`, one `<fn>__<stamp>` per admitted level, each falling to the next lower one, and a `kit_selector` selector (vany.c:24-35, :196-222). Its loop is the one this form needs (§4.3): the entry test first, whole blocks, ONE unmasked overlapped final block (vany.c:47-52).
- It differs from what this form needs in two columns: the BLOCK MASK (vany has eq-OR of K <= 3 members; this form needs bitmap at q16, truffle at w32, ranges at w16) and the OFFSET (vany's position is the call's argument; the walk's is the candidate plus the stop's offset d, §3.4.4).
- **Decision:** vany.c becomes THE set-find kernel: one loop writer with a mask-writer column (eq-OR, bitmap, truffle, ranges) and an offset column (d, 0 for vany's own entry). `mf_kernel_find_any` stays its stand-alone entry, byte-identical (checked by `memfn/tests/run_g2_any.py`, unchanged). This form's level bodies are that kernel rendered with the site's names. There is no second loop. R-53 (multi-position byte-set find, k = 1) and E-stmt's walks (§3.4.6) are the same kernel's next clients.

**H2, the level rows: the (form, level) -> writer relation, built first (F9).** neon_v.md §4.8 names the family of four spellings of "which levels does form F serve, by what writer": vany's `vany_levels`, vrun's and mfind's `mf_formdecl` rows, and V's level table. Its D77 trigger ("the first form OTHER than V that gains a second family's level ... or a fifth member of the family") fires by both clauses here. **Decision: build the general form first (unit U1).**
- The relation is `mf_formdecl` (`memfn/src/kit.h:1046-1064`: `opt, form, level, over, rungs, insn, reach, guarded_max, applies, render`), with `applies`/`render` over a form-typed input (`const void *`, as the renderer rows' predicates read `ren_x`) in place of ofsskip's `fn_in` alone.
- It has §4.8's one absent-row semantics: a level a form has no row for is not served, and the form renders its body.
- Its members move into it in U1, each byte-identical: vrun, mfind (signature only), vany (its `ops_of[]`/`vany_levels` become two rows), and V (its level table's rows).
- Spellings move to `levels_c.def`'s vocabulary cells (register row 44).
- The walk form joins in U3 with three rows, each carrying `insn` and `guarded_max`.

**H3, the selection walk: fn_rows' PREFIX, reused (F10).** "SIMD rows above a scalar row, the row below's text called by name" already exists as `fn_rows[]` BODY/PREFIX (`memfn/src/ofsskip.c:537-556`), walked by `prefix_holds` (ofsskip.c:525-535: REACH, OVER and APPLIES, plus `kit_walk`'s deny and gate tests). **Decision:** the walk form's level rows are PREFIX rows whose OVER is the scalar row the wrapper wraps (B-walk, or R-62's B-walk-table where it holds). They are walked by `prefix_holds`, generalised to the typed input in U1. `__body` is the OVER row's own text, so it cannot drift from that row.
- *B-fn (RF_FN) is the precedent, not the route.* B-fn already writes a whole E-find search as a file-scope function at EVERY layer (`ren_fused[RF_FN]`, `window_ren.c:207-214`; D155 per the `b_fn_holds` comment, `window_ren.c:77-85`). It replaces find, check and resume, and holds only where the plan IS the offset-skip function's predicate with a PAIR body. The wrapper replaces the FIND alone.

**H4, the finder's SIMD-layer axis: kept dead, with a register row (F11).** `fields.def:168-169` (L_W16, L_W32), the LINER templates and `fd_w64_built` (finder.c:46, :80) declare a layer axis for the FIND's PICK; both askers set `q.ff.layer = CL_L_OFF` (finder.c:715, :900), and it has no q16 class. This form does not change the pick: WALK stays WALK at every layer, and the function renders it at a level. **Decision:** the axis is not this form's key and stays dead. PROPOSED register row: "the finder's layer axis (L_W16/L_W32, LINER, `fd_w64_built`) is declared and unread; trigger: the first SIMD form that changes the PICK at a layer (W64), which must also add a q16 class" (`vector-loop-layer-axis`).

**H5, the set-to-table step: one source (F16).** The ranges writer (w16) and its covers() read the ranges `kit_set_test` (`memfn/src/generic.c`) writes, R-62's one range source (walk_table.md: "No second walk over ranges is written"). The bitmap and the truffle tables come from ONE shared function per algorithm, moved out of `vs_tbl_b`/`vs_nib_b` (`window_vform.c`) in U1, byte-identical for V. A C-table site (pcrec offers a table, `w->table[stop_ix] != 0`) is wrapped like any other (its `__body` names pcrec's file-scope table, as B-fn's function already does through `ofs_site_table_name`); whether a level row takes it is U3's count. The census population has none: 0 of 143 B-walk pieces index a table (`grep -l -E 'while \(rx_mf1_c( \+ [0-9]+)? < rx_mf1_n && !\(rx_[a-z0-9_]+\[' OUTDIR/*/p.c | wc -l` over `a1_census.py`'s OUTDIR).

### 3.3 Who writes the statement (r390 F3)

| text | writer (file:line) | sink path |
|---|---|---|
| E-find's statement expression (the B piece in it; under (A), the call) | the kit: `wf_find_expr` window_find.c:254-280, `wf_find_b` :124-132 | the USE sink pcrec passes, `pcrec_memfn_use` memfn_sites.c:999-1004 |
| the statement frame (`result = (...)`, the NOP guard, the on_miss test) | the kit: `wf_frame` window_text.c:262-303 | the same |
| file-scope text (under (A), the function, its level bodies, the selector, the tables) | the kit: E-find's define `wf_find_define` window_find.c:297-312 | the DEFINE sink |
| the brackets | pcrec: `pcrec_sb_simd_open/_close` sb.c:248-272, offered by both sinks (memfn_sites.c:474-475) | — |
| the cover host (the hooks `s`, `n`, `lo`, `result`) | pcrec: `pcrec_cover_site` known.c:738 | — |

There is no pcrec use writer. The kit writes the statement and the file-scope text. E-find's define already writes file-scope text into the artifact today: V's span functions (`rx_mf1_vs0__body`, `rx_mf1_vs0` at file scope in `build/pcrec -p rx --features all --no-captures -o OUT --pattern '\d{30}'`) and D-hors's shift table.

### 3.4 Placement (A), worked fully

#### 3.4.1 The function

One function per E-find site whose search row is a WALK row. `<H>` is the site's stem `<prefix>_mf<handle>_` (the names every E-find identifier takes, `window_find.c` header); `S`, `N`, `C` are the site's own subject, length and candidate names (`rx_mf1_s`, `rx_mf1_n`, `rx_mf1_c` at the first site of prefix `rx`).

| name | signature and attributes | text |
|---|---|---|
| `<H>wv__body` (`rx_mf1_wv__body`) | `static inline __attribute__((always_inline, unused)) size_t <H>wv__body(const unsigned char *S, size_t N, size_t C)` | the OVER row's find text, byte for byte, then `return C;` (§3.4.2) |
| `<H>wv__<stamp>` per admitted level (`__q16`, `__w16`, `__w32`), U3 only | `static inline __attribute__((always_inline)) size_t ...(const unsigned char *S, size_t N, size_t C)`, bracketed | H1's kernel at that level (§3.4.4, §4.3) |
| `<H>wv` (`rx_mf1_wv`), the selector | `static inline __attribute__((always_inline)) size_t <H>wv(const unsigned char *S, size_t N, size_t C)` | `    return <callee>(S, N, C);` by `kit_selector`, callee the top admitted level, else `__body` |

- The parameters keep the site's names, so the body's interior is the loop's own text (V's precedent: "The parameters keep the walk's own names, so the body's text is the walk's, unchanged", `window_vform.c` `wf_span_v_define`'s header). `__body` is `unused` so its head is one line at every layer (C18 (c)'s reading, as V's).
- One wrapper per site: an E-find statement holds one B piece (`splice.py`'s assertion over the 143, and walk_table.md's count: "no artifact has two byte loops at all" over 7,637 patterns).
- **Where it is emitted:** E-find's define (`wf_find_define`), at file scope, through the DEFINE sink, ahead of the matcher function, as V's span functions are today. The OVER row's own file-scope text (R-62's `<H>st[256]`, where that row is OVER) is written first.
- **Which kit file renders it:** `memfn/src/window_find.c` (the call, `wf_b_walk_fn`; the function pair, `wf_b_walk_fn_define`). The level bodies' text comes from vany.c's kernel (H1), the selector from `kit_selector` (`ofsskip.c:693`). The row lives in `window_ren.c`; `ren_search_row` gains a `define` column (the stream rows' column, `window.h` `ren_stream_row.define`, is the precedent), read by `wf_find_define` beside `w->strm->define`.
- **The call** replaces the piece in the statement at every layer: `C = <H>wv(S, N, C); ` (`rx_mf1_c = rx_mf1_wv(rx_mf1_s, rx_mf1_n, rx_mf1_c); `). It is the same at every layer, so the statement line never differs between OFF and ON.

#### 3.4.2 The OFF body, byte for byte against today's loop

Today (`wf_b_walk`, window_find.c:88-94) the piece is `while (P < N && !(T)) C++; `, P = `C` or `C + d` (`wf_at`), T the stop's member test (`wf_member`). Under (A):

    static inline __attribute__((always_inline, unused)) size_t rx_mf1_wv__body(const unsigned char *rx_mf1_s, size_t rx_mf1_n, size_t rx_mf1_c)
    {
        while (rx_mf1_c < rx_mf1_n && !(((rx_mf1_s[rx_mf1_c] >= 48 && rx_mf1_s[rx_mf1_c] <= 57)))) rx_mf1_c++; 
        return rx_mf1_c;
    }

(`\d{8}`, `--no-captures`, from `a1_census.py`'s splice; the piece's own trailing space kept.) The interior line is `wf_b_walk`'s output, unchanged: the kit renders the OVER row's `find` into the function with the same `wf_rc` names, so there is no second text to drift. **The brief's stop rule does not fire:** the OFF body IS byte-identical in the function's interior. Rev 1's splice (`r64des2_evidence/splice.py` a0) had rewritten the test to `s[i]` over positions; that text is not (A)'s, and §3.5 re-counts.

**The function's contract** is the loop's exactly: it returns the least C' >= C with P(C') < N and T(C'); else, where P(C) < N, the C' with P(C') = N (that is N - d); else C itself. Every level body returns that same value for every input (§3.4.4), so the selector's value never depends on the level.

**Answer identity of the call:** `C = <H>wv(S, N, C)` assigns what the loop left in C, so the statement's every later read of C is unchanged. The function reads only S, N, C and file-scope tables, nothing of the frame (no F, no bound, no hook).

#### 3.4.3 The row and its deny

- **The row:** `RB_WALK_FN`, id `B-walk-fn`, key (E-find, `REN_PICK(FF_WALK)`), FIRST among the WALK rows. Predicate `walk_fn_holds(x)`: a plan exists (`x->b` non-NULL), `walk-vector` is not denied, and a row below it with the same keys holds (its OVER: B-walk-table where R-62 has landed and holds, else B-walk). Find `wf_b_walk_fn` (the call); define `wf_b_walk_fn_define`; libc 0, head and skip as the OVER row's; basis "D240: the byte loop is its own function at every layer; timed (§7)".
- The predicate opening is R-62's, reused, not rebuilt (walk_table.md, "How the frame's rows come to take a predicate": `ren_x { const mf_site *s; const wf_bx *b; }`; a plan predicate answers 0 when `b` is NULL; `wf_ren_check`'s refusal becomes "a predicated E-find row has below it a row with the same keys and no predicate"). Unpredicated B-walk stays below, so `wf_renders` sees WALK renderable either way.
- **The deny:** `memfn/src/options.def` row `MF_OPT("walk-vector", MF_OPT_DENY, MF_B_ANY, MF_L_SCALAR, ...)`, `--memfn=no-walk-vector`. Layer scalar on `span-vector`'s precedent (options.def's `span-vector` row: "the deny is LIVE at both settings ... restores the bytes of the build before the vector span at every layer, level and target"). It is the wrapper's alpha OFF arm (D144 item 4, options.def's header), un-wraps the site at every layer and target, and so also denies every level row (they are PREFIX rows OVER the wrapper's body). Its doc line: "a window search's byte loop is a call of a function at every setting: its one body is the loop as before, or, where the SIMD layer admits a level the form serves, a block search of that level; denied, the loop is written in the statement as before, at every setting".
- **Trace:** `FDROUTE ... row=R7w ren=B-walk-fn`. **Stamps at OFF:** none. `MEMFN_FORMS` gains a token only where a level body is the selector's callee (U3), as `span-vector`'s wrapper stamped nothing at abi 110 (`docs/dev/history/abi_changelog.md`, R-47 unit U2).

#### 3.4.4 How each SIMD level supplies a body (U3)

A level body is H1's kernel at that level with the site's offset d in its offset column:

    static inline __attribute__((always_inline)) size_t <H>wv__q16(const unsigned char *S, size_t N, size_t C)
    {
        if (C + d >= N || N - (C + d) < VW) return <next level down, else <H>wv__body>(S, N, C);
        <the level's table vectors>
        size_t i = C + d;
        for (; N - i >= VW; i += VW) { m = BLOCK(S + i); if (m) return i + first(m) - d; }
        if (i == N) return N - d;
        m = BLOCK(S + (N - VW)); return m ? N - VW + first(m) - d : N - d;
    }

(`+ d`/`- d` dropped at d = 0, written `- k`/`+ k` at d = -k; RAISE has put C + d at or past 0 before the loop, window_find.c:24-27.) **Exactly the OFF value at every input:** where C + d >= N, or fewer than VW bytes remain, the call falls to the next level and finally to `__body`, which IS the OFF text. Past the entry test C + d < N, so the OFF exhaust value is N - d, which both miss returns give; a hit at position p returns p - d, the least such C'. So G2's reference compares exact return values, and the kernel's "else n" needs no "max" case.
- The selector's call line is the one that differs between OFF and ON: `return <H>wv__body(S, N, C);` at OFF, `return <H>wv__q16(S, N, C);` bracketed at ON. That is the EXISTING replaced-call-line aside (limits.md §8.3¶1, C18 (c)); no SIMD-only line enters a function body (D155 item 6; main's record under `vector-loop-body-line`).
- Levels and their mask writers are §4.2's rows; each falls to the next lower admitted level, the last to `__body` (vany's shape).

#### 3.4.5 With R-62 (the scalar table row, D238; not built, may land first)

- **R-62 landed first:** its row B-walk-table sits between B-walk-fn and B-walk. Where it holds, it is the wrapper's OVER, so `__body`'s interior is R-62's text byte for byte (`{ size_t H_k = H_c; while (H_k + d < H_n && !H_st[H_s[H_k + d]]) H_k++; H_c = H_k; }`, walk_table.md "The text") and its `<H>st[256]` table precedes the function. R-62's own cursor is then redundant inside the function but harmless, and is kept so the interior stays R-62's timed text.
- **R-62 not landed:** OVER is B-walk everywhere. If R-62 lands AFTER the wrapper, its row enters as a body of the same function, its text unchanged. Its frozen rule timed that text in the statement, not inside the function. Whether its verdict carries over is R-62's question (`vector-loop-r62-inside`, §10), not this design's.

#### 3.4.6 The function E-stmt's walks can call later (architecture.md row 61; r390 F8)

Architecture.md tier 2 under rule 3, row 61, is the noted deviation "search steps written as text inside another statement, not as their own function", known at `wf_b_walk` and at E-stmt's `pf_walk`, `pf_walk_bounded` (`memfn/src/pffind.c:296-320`: `while (lo[ + 1] < n && !T[s[lo]]) lo++;`). This design corrects the first. For the second it holds the function to a shape E-stmt can call later:
- the signature is frame-free (S, N, C in, the new C out) and the function reads nothing of E-find's frame;
- pf_walk's loop is this function's d = 0 case with a table test, and pf_walk_bounded's bound `lo + 1 < n` is the same loop over a length one shorter;
- the vector bodies are H1's kernel, the SHARED kernel (r390 F8), so an E-stmt instance renders the same kernel with its own names and set.

**Not designed here** (`vector-loop-groups`, answered): E-stmt's use is a follow-on, triggered when captures step 4 ([ENG-TDFA]) is switched on (main, Q-6: patterns whose groups sit at fixed places then take the DFA's search instead).

### 3.5 What the default move costs, counted (no timing)

`r64cut_evidence/a1_census.py PCREC SPLICE_PY STOPSETS_TSV OUTDIR WORKTREE` (run at 29e9a9b83 in this worktree, `make -s -j4 CC=gcc-16` first; `PCREC=build/pcrec`, `SPLICE_PY=docs/dev/lanes/r64des2_evidence/splice.py`, `STOPSETS_TSV=docs/dev/lanes/r64des_evidence/stopsets.tsv`; output `r64cut_evidence/a1_census.tsv`; summary `awk -F'\t' 'NR>1 && NF>=8 {n++; g+=$4; c+=$5; r+=$6; if($7=="ok")ok++} END{print n,g,c,r,ok}' r64cut_evidence/a1_census.tsv` prints `143 91 134 4 143`). It splices §3.4.2's text (`a1`) into each of rev 0's 143 byte-loop patterns at SIMD-off:
- **source:** +414 bytes a site, every site (the moved piece is the same bytes, so the delta is the two heads, the braces, `return`, and the call);
- **machine code moves (gcc-16 -O2, arm64, objdump of off against a1): 52 of 143** (91 the same). By offset: 44 at d = 0, 8 at d > 0 (all 8 of the d > 0 sites move);
- **machine code moves (Apple clang -O2): 9 of 143** (134 the same);
- **answers:** a1 equals off on prose, dense, gap24 and none, 143 of 143 (a check of the splice, not a soundness proof);
- **against rev 1's splice:** a1 and rev 1's a0 have the same gcc-16 machine code on only 4 of 143, so rev 1's "139 of 143" counted its rewritten test, not the wrapping. Main's "Machine code moving on 139 of 143 patterns is why the timing comes first" still holds as the REASON for the timing; the number is 52 at gcc-16 -O2 on arm64.
- **Main's hand test agrees** where the patterns meet: gcc moves on `\d{8}`, `\d{16}`, `([.!?])\s`, `([[:upper:]]{2})\b`, `\b(\d{4})\b` and not on `([^a-z ])`; clang moves on none of these six (`grep -F` of each pattern in `a1_census.tsv`). `[A-Za-z0-9]` and `[aeiou0-9_]{2}[A-Z]` are not in the 143.
- **The cause, read from `\d{8}`** (`r64cut_evidence/asm_d8/d8.off.dis` against `d8.a1.dis`, gcc-16 -O2): gcc no longer joins the walk with the candidate loop. A stepped byte costs 8 instructions (a1 0x14-0x30) in place of 11 (off 0x10-0x28 plus 0xc4-0xd0), rev 1's reading of `\d{8}` unchanged. That is R-62's "own cursor" effect (walk_table.md) wherever gcc moves, and a scalar change only a timing judges (D233; §7).

Rev 1's bytes census (`r64des2_evidence/bytes_per_call.py`, Tables 1-2 of `bytes_summary.txt`) stands for the vector bodies' reach: under (A) every trip is a function call, so (A) reaches 67.9 % of prose's stepped bytes, 69.8 % of C source's, 61.2 % of CSV's, 100 % of no-stop and gap24/gap100, and 0 % of dense, gap8 and the 0-15 band (trips shorter than one block). Those last regimes can only cost; §7 times them.

The census is of rev 0's 143 findwhy patterns, on the Mac. The wrapper unit's own census (U2, §9.2) counts the corpus and the bench patterns, per compiler and -O level, on both boxes.

### 3.6 Not taken (D240)

- **(B)** one replaced inline expression, mid-line: not taken, D240 ruled (A); it needed a mid-line guarded-text kind and a seam member.
- **(B')** the whole statement line rendered twice, OFF and ON: not taken, D240 ruled (A); it needed a replaced-line primitive in StrBuf and an `MF_SITE_ABI` step.
- **(C)** an ON-only pre-advance line in the frame: not taken, D240 ruled (A); it reached first trips only and left the default unwrapped, against D240's general rule.

### 3.7 Ride-along register and roadmap triggers (r390 F15)

| row | what | disposition under (A) |
|---|---|---|
| 44 | the per-level emission unit (spelling half, one selector writer) | **rides**: U1 builds it (H2). vany's and this form's spellings go to `levels_c.def`. Selectors stay `kit_selector` (one writer) |
| 47 | one deny mechanism at the seam (fires at the next `MF_SITE_ABI` event) | no event under (A): trigger kept |
| 48 | the renderer interface leaves the public structs | (A) touches no public struct: noted |
| 49 | formhash.c kept in libpcrec with no product caller | stands; U3 adds the form's hash entry |
| 56 | the membership family's choosers over `kit_set_test` | H5 reads `kit_set_test`'s ranges, so no fourth chooser. (A) does not edit `wf_frame`: trigger kept |
| 61 | search steps written as text inside another statement | **corrected at `wf_b_walk`** by U2; `pf_walk`/`pf_walk_bounded` stay open, with the follow-on's trigger (§3.4.6) |
| 6c, 7b, 13 | compile.c length readers; typed parts; string protocols | (A) adds none |
| 43 | KIT-WINSPLIT | stale: winsplit landed. No action |

Roadmap triggers:
- **[MEMFN-ENTRYSINK]**'s first clause is MET under (A) at ON: gcc-16 reloads the table (`ldr q28`) at each find inside E-find's `for (;;)` (§4.4). Its second clause (a measured gain from a hoisting hand twin) is U3's rule's: the hoisted arm uses the E-find search row's LOOP STATE column (`b_pair_state`'s precedent, window_find.c:116-121), no new sink.
- **[SIMD-SIZE-PARITY]**: depends on K264's replaced-line accounting; not met by this design.
- **[PILOT-SIMD]**: not met (its trigger is the pilot's verdicts).

PROPOSED rows (the register's owner adds them): (1) one description of the guarded text kinds (inserted line, replaced line, moved header) that C18, limits.md §8.3¶1 and StrBuf all read; (2) the near-copy StrBuf bracket pairs (simd/scaf open-close) as one bracket primitive; (3) H4's finder layer axis.

### 3.8 Seams and owners

| unit | kit | pcrec (main) | shared, landing with its reader |
|---|---|---|---|
| U1 | the relation, the kernel's columns, the shared tables, R-62's opening if absent | none | none (0 bytes) |
| U2 wrapper | the row, the function, the define column, the deny | the pins its bytes move and the spec hunks (§9.4); no abi step (`vector-loop-wrapper-abi`, answered) | the timing rule and job |
| U3 vector rows | the level rows, mask writers, level denies, stamps | the `rx_info.abi` ritual (new `MEMFN_FORMS` values), spec hunks | the rule, the cloud and Mac runs |

No `MF_SITE_ABI` step and no sink member at any unit.

## 4. The design of the vector bodies

### 4.1 The level bodies: H1's kernel at the site

`<H>wv__<stamp>` per served and admitted level, falling to the next lower one and finally to `__body` (§3.4.4). The kernel's contract inside the body is vany's: over positions [C + d, N), the least member position, else N, reading only [C + d, N). The body converts it to the candidate contract (`- d`), so each level returns the OFF value exactly. At OFF no level is admitted and the selector calls `__body`.

### 4.2 The stop-set classification and the level rows

Rev 0's census stands (`r64des_evidence/stopsets.py`, `stopsets.tsv`, 143 sets read back from the emitted B-walk line; `exact_selftest.py` 22,312 sets). As rows of the (form, level) relation (H2), first match widest first, each `mf_formdecl` with `insn` and `guarded_max`, OVER = the wrapper's body:

| row | level | mask writer (H1) | covers | deny | lands as |
|---|---|---|---|---|---|
| WV-w32 | `LV_X86_W32` | eq-OR where the set has at most 3 members (vany's), else truffle (`vs_nib_b`'s tables, shared, H5) | always | `walk-vector-w32` | CANDIDATE (D155 Q-R9-2) |
| WV-w16 | `LV_X86_W16` | eq-OR where at most 3 members, else ranges (`kit_set_test`'s ranges, H5) | eq-OR, or at most `WV_W16_RANGES` ranges (4, UNMEASURED, labelled; `vector-loop-sse2-row`) | `walk-vector-w16` | CANDIDATE |
| WV-q16 | `LV_A64_Q16` | bitmap (`vs_tbl_b`'s bitmap, shared, H5), the bit by `vshlq_u8` | always | `walk-vector-q16` | CANDIDATE, not ACCEPTED until D147 add. 8.2 (`vector-loop-mac-verdict`) (r390 F29) |

No row covers the set: the form is not served, and the selector calls `__body` (§4.8's absent-row semantics). **U3's op list for `levels_c.def` (r390 F18):**
- q16: the variable shift (`vshlq_u8`, the bit), `vshrn_n_u16` with its two reinterpret cells (`vreinterpretq_u16_u8`, `vreinterpret_u64_u8`), the 64-bit lane get, `vtstq_u8`, `vqtbl2q_u8` (exists for V).
- w16: `_mm_sub_epi8`, `_mm_min_epu8`, `_mm_cmpeq_epi8`, `_mm_set1_epi8` (exists), `_mm_movemask_epi8`.
- w32: the truffle cells V already has, plus `_mm256_movemask_epi8` and its 16-lane tail.
- Adding an op touches that file alone.

### 4.3 The loop: vany's shape, one guard (r390 F20, F22)

§3.4.4's text. In position terms (q = C + d):
- **One guard.** The entry test is the only bound. Below it, N - q >= VW, so at least one whole block ran and the final block's start N - VW >= q. The final block is UNMASKED: its lanes below i lie in the last whole block, which held no member (vany.c:47-52). Rev 0 had both a mask shift and a second condition, each making the other redundant (S5652 and S5650B were equivalent mutants, r390 F22); rev 2 keeps the entry test alone, and it is the one planted (S5650, §6).
- **Lead-in arm.** One scalar byte test before the entry test, so a stop at the very next byte returns at once (R-64's "stops close together"). A rule arm (§7), not built by default.
- **Stride:** the level's width. w32 renders 16-lane blocks for its tail half where N - i < 32 (`vs_nib_b`'s B = 16 inside the region).
- **First lane:** NEON `shrn` by 4 of the 0xFF lanes gives a 64-bit mask, then `ctz >> 2`. On x86, `movemask` (complemented for truffle's zero test), then `ctz`.
- **Checked (`r64des2_evidence/vfind2.c`, this shape in position terms, plant switches; r390 F21).** The subject sits between a `PROT_NONE` page directly before its first byte and one directly after its last; every byte below the entry position is a MEMBER. Every (set, text, n 0..3·VW+1, pos 0..n+1) cell, 400 sets of 1-4 ranges, 12 densities, 12,720,000 cells per level:

| level (how run) | base | PLANT 1 (entry `VW - 1`) | PLANT 2 (block bound `VW - 1`) | PLANT 3 (highest lane) | PLANT 4 (bit / range / flip) |
|---|---|---|---|---|---|
| q16 bitmap (gcc-16, native) | 0 mismatches | SIGBUS (guard page) | SIGBUS | 4,921,339 | 3,464,855 (`x >> 5`) |
| w16 ranges SSE2 (clang x86_64, Rosetta) | 0 | SIGBUS | SIGBUS | 4,921,339 | 5,136,467 (one range dropped) |
| w16 truffle SSSE3 (Rosetta) | 0 | SIGBUS | SIGBUS | 4,921,339 | 4,257,309 (0x80 flip dropped) |

  **Unchecked until G2 at U3 (r390 F21, DOC):** the w32 AVX2 loop and its 32-to-16 tail (Rosetta has no AVX), checked only on the amd64 cloud; and the candidate conversion (`- d`, the fall to `__body`), a G2 window case at d = 0, d > 0 and d < 0.

### 4.4 The loads and the short call, as gcc-16 emits them in the real loop (r390 F19, F20)

Read from `\d{8}` (`r64des2_evidence/asm_d8/`, rev 1's splices, gcc-16 -O2; and `r64cut_evidence/asm_d8/` for (A) at OFF). The loop named is **E-find's `for (;;)` in `rx__search`**.

| cost | OFF today | (A) at OFF | (A) at q16 |
|---|---|---|---|
| a stepped byte, scalar | 11 instructions (gcc joins the walk with the candidate loop: `d8.off.dis` 0x10-0x28, 0xc4-0xd0) | 8 (`__body`'s own loop, `r64cut_evidence/asm_d8/d8.a1.dis` 0x14-0x30) | 8 in `__body` (short trips) |
| 16 stepped bytes, vector | — | — | 13 instructions (`d8.b.dis` 0xc0-0xf0: 0.81 a byte) |
| per call of the function (a find) | — | the entry compare into the loop | **5 before any block** (`cmp, b.hs, sub, cmp, b.ls`; `d8.b.dis` 0xa0-0xb0), then on the long path `ldr q28` + `movi` (0xb4-0xb8) |
| per matcher call | — | — | 4 hoisted to the function entry (`movi` x2, `adrp`, `sub`; 0x88-0x94) |

- **F19:** the table load IS inside E-find's `for (;;)` at ON: `ldr q28` once per find on the long path. One L1 load per find, issued beside the block load it pairs with; timing decides. The hoist is U3's rule's hoisted arm ([MEMFN-ENTRYSINK]).
- **F20:** a call shorter than one block costs the entry test's 5 instructions and then `__body`, not "one compare". The table load and the broadcasts are never reached on a short call.
- **Regimes priced (instruction model, not timing):** on prose (A) at q16 saves about 4.5 M stepped bytes (67.9 % of 6.62 M) x (8 - 0.81) and costs 5 for each of about 0.38 M short later trips and each short first trip (Tables 1-2); on dense and gap8 it saves no bytes and costs 5 a find; on short 0-15 it costs 5 a call for nothing. These are the cells §7 judges for U3.

### 4.5 The hand-off after a near miss

A stop that fails the window's TEST resumes by today's stream row (S-restart, `C + 1`), and the loop head calls the function again. Nothing is carried between calls: no mask state and no stale positions (`walk_vs_v1_record.md` §6).

### 4.6 Deny rows, trace and stamps of the vector bodies (r390 F17)

- `memfn/src/options.def`: **one deny per (form, level)** (D155 item 7; vrun-w16/w32 and `span-vector-q16` are the precedent): `walk-vector-w32`, `walk-vector-w16`, `walk-vector-q16`, each `MF_L_SIMD`, inert at `-fno-memfn-simd`. Denied, the level row is skipped and the next one (or `__body`) is the selector's callee. `walk-vector` (U2, scalar) still denies every level.
- Stamp: `<P>_MEMFN_FORMS` gains `walk-vector@q16`, `@w16`, `@w32`: new stamp VALUES, so an `rx_info.abi` event at U3 (§5). `<P>_SIMD_GUARDED_BYTES` counts the level bodies, tables and bracketed call lines; each level row's `guarded_max` bounds them by construction (H2; limits.md §8.3¶2). `MEMFN_LIBC` does not move.
- Trace: `FDROUTE ... row=R7w ren=B-walk-fn`, the level named by the relation's trace line as V's is.

## 5. The standing questions

1. **Measurement regime: relevant.** Every number here is a count, a simulation or an assembly reading, no timing.
   - §3.5's census: gcc-16 -O2 and Apple clang -O2 on the M1 Max (arm64), objdump of whole objects. Another box (Zen 4, gcc 15.2), another -O level or another compiler moves the counts; the wrapper's own census counts each (§7, §9.2). Main's x86 hand test (gcc, 6 of 8 move) is the other box's first reading.
   - Tables 1-2 (rev 1) are per-trip byte counts on 64 KiB iterator texts and fresh short calls. §4.4 is gcc-16 -O2 for one pattern.
   - Regimes that could flip a decision: for U2, dense stops and short calls, where gcc's joined walk may have been the better code (R-62's FACT in `memfn/docs/requests.md`: where nearly every byte stops the loop, `(?m).$`, the joined form is the better one, 1.40); for U3, packed near misses and short calls (5 instructions a find). The rules time exactly these (§7).
2. **Independent control: relevant.**
   - *U2:* the wrapper's bytes against the PARENT build (the deny restores them; the reference is the parent binary's output, never the same binary's); its answers against the corpus's libpcre2-held expectations; G2's window cases against `g2_win_run.c`'s own decision.
   - *U3:* G2 compares each level's return value with the scalar walk's semantics written in the reference (`memfn/tests/g2/`, never another kit output), over a GENERATED space: stop sets by density, by range count (R_MAX and R_MAX + 1, with a counted floor of R_MAX + 1 sets: r390 F23), by member count (3 and 4, the eq-OR edge); offsets d = 0, > 0, < 0; subjects of 0..3·VW+1 bytes between two guard pages, every entry lane, the poison below the entry (the D27 author's brief, accepted in principle by the kit manager). The census sets of §4.2 are read from the emitted C, not from the kit.
   - *Population:* the movers manifests come from pcrec's compile, default against the deny, counted with a K35 floor. *Reach:* each plant's witness is a named pattern whose artifact reaches its site, checked by `REACH_ONLY=1`.
3. **What moves when data is regenerated: relevant, small.**
   - `WV_W16_RANGES` is a labelled constant. A re-measure that moves it moves the x86-64 ON text of the sets at the edge (program text, D207).
   - A rule's verdict may delete a level row: an ON byte move and the loss of one `MEMFN_FORMS` value, so an `rx_info.abi` event (a stamp value-set change, D207).
   - **The `abi`.** U2 (the wrapper): **NO step** (`vector-loop-wrapper-abi`, answered by main: D207 governs; precedent K262, a cold function added to many VM artifacts at abi 120 unchanged). At OFF it changes only what program text a pattern gets; no entry, symbol, `rx_info` member, stamp name or value set moves. It takes D207's program-only path: the (B) identity pin re-pinned at the same abi, every pin its bytes move, no `abi_changelog.md` entry. U3: the three new `MEMFN_FORMS` values are a stamp value-set change, so an `rx_info.abi` bump; the number is the next at landing, never a literal; every reader of the current number found by the grep of §9.4, then the suites that count (registry, codegen, rxtsource).

## 6. Checks and sabotage

- **U1's control:** `emit_sweep` OFF and ON against the parent at every target, every axis arm of integration.md §17.1 included: 0 movers. `run_g2_any.py`, G2-V and G2-N unchanged.
- **U2 (the wrapper):**
  - the WRAP IDENTITY check: `--memfn=no-walk-vector` restores the parent's bytes at every layer and target, and the default-vs-deny diff at each mover is the declared shape (one inserted function pair and one single-line call hunk per site). `tests/memfn/span_vector_identity.py` holds V's form of this check; U2 generalises it to a per-form declared shape (V: `(S, C)`; walk: `C = fn(S, N, C); `) rather than writing a second copy (the general-mechanisms rule);
  - the movers manifest: default against deny over the corpus and the bench patterns, each artifact with a WALK E-find site moving and no other, with a K35 floor in `scripts/emit_sweep.py`'s floors table (as `span-vector`'s rows there);
  - answers: the corpus with and without the deny (`tests/axes/memfn_arm.py`'s DIFFER class with a floor and a witness), and G2's window cases (`memfn/tests/run_g2_win.sh`, its B-walk counts re-read for B-walk-fn);
  - C18 at every `--list-cpu-targets` row: the wrapper adds no bracketed text, and the exclusivity lint holds.
- **U3 (the vector bodies):** G1 alpha at both layers (D147); C18 with the replaced-call-line leg at EVERY `--list-cpu-targets` row (r390 F26's net); C9 cross-target syntax; `simd_guarded_check.py`; UBSan/ASan over the ON artifacts of the corpus; the corpus with and without each level deny (`memfn_arm.py` DIFFER rows, w16/w32 on the amd64 cloud); **the asm check names its loop (r390 F19):** in `rx__search`, E-find's `for (;;)` holds exactly one table load per find, counted over the six patterns' armv8-a objects.
- **Where each runs (r390 F23):** q16 plants and G2's q16 leg on the MAC (`-fmemfn-simd=armv8-a`; S5654 at q16: 8.5M mismatches on the Mac in r390, invisible on amd64). WV-w16 renders only at `-fmemfn-simd=x86-64`, which G2 runs on the amd64 cloud with the counted floor. So two row runs: the cloud for x86 rows, a Mac run for q16 rows.
- **Sabotage plants: ids from R-64's reserved S5650-S5699, named here, added at the build** (BOILERPLATE's row rules):

| id | unit | plant | net (and where) |
|---|---|---|---|
| S5665 | U2 | `walk-vector` deny unread (the wrapper renders while denied) | the wrap identity check's deny arm (deny output against the parent); `memfn_arm.py` DIFFER class. **Not** "default = denied", which an unread deny passes (r390 F24) |
| S5666 | U2 | the call written without its assignment (`<H>wv(S, N, C); `) | corpus answers and G2 window cases: the TEST drops the stop B proved (window_find.c header, TEST), so candidates whose stop fails are accepted |
| S5667 | U2 (R-62 landed) | `__body` rendered from B-walk where the OVER row is B-walk-table | the wrap identity check's declared shape (the interior equals the OVER row's text) at a B-walk-table witness; no-op and withdrawn if R-62 has not landed |
| S5650 | U3 | entry test `N - (C + d) < VW` -> `< VW - 1` (THE guard, alone; r390 F22) | G2's READS layout, the guard page after the subject, with a reach floor: cells with N - q = VW - 1, counted. Prototype: SIGBUS at every level (§4.3) |
| S5651 | U3 | whole-block bound `N - i >= VW` -> `>= VW - 1` | G2 guard page after the subject; ASan. Prototype: SIGBUS |
| S5653 | U3 | truffle without the 0x80 flip | G2 wrong answer on a set with members of 128..255 (cloud). Prototype: 4,257,309 |
| S5654 | U3 | q16 bit `x & 7` -> `x >> 5` | G2 q16 leg (Mac). Prototype: 3,464,855 |
| S5655 | U3 | first lane by the highest lane | G2 (every level). Prototype: 4,921,339 |
| S5656 | U3 | w16 covers() admits R_MAX + 1 ranges, writer writes R_MAX | G2 at x86-64 (cloud), the R_MAX + 1 floor |
| S5657 | U3 | `walk-vector-w32` / `-w16` deny unread | `memfn_arm.py`'s DIFFER class: its floor and witness (cloud) |
| S5662 | U3 | `walk-vector-q16` deny unread | a pins cell like S4506's (`tests/memfn/span_pins.py`'s deny cell at armv8-a: wants 0 level helpers), run by C18 on the Mac (r390 F24) |
| S5658 | U3 | a level row admitted at OFF | the OFF identity sweep between the U2 build and the U3 build (0 movers at `-fno-memfn-simd`); C18's exclusivity lint |
| S5659 | U3 | `- d` dropped from a level body's return | G2 window cases at d > 0 |
| S5660 | U1 | `wf_ren_check`'s below-row rule deleted | **one test fixture in U1** feeding `wf_ren_check` a violating table, shared with R-62's twin row; without it the plant is equivalent (r390 F25). Withdrawn here if R-62 landed with its own |
| S5661 | U3 | the `MEMFN_FORMS` token not written | `simd_guarded_check.py` (the stamp against the counted guarded text) and C11's movers half (integration.md §18.2), with reach counts (r390 F27) |

  Withdrawn with (C): S5663 and S5664. Withdrawn earlier: S5652 and rev 0's shift plant (r390 F22). **PLAN (r390 F26):** a plant row "the level predicate admits WV-w32 at target x86-64", net C18's exclusivity lint at every `--list-cpu-targets` row; the id is taken from the range at the build.

## 7. The timing rules' SHAPE (each rule itself is frozen in a later step)

### 7.1 The wrapper's rule (U2): old text against wrapped text, the DEFAULT output

- **Programs:** OLD = the default artifact with `--memfn=no-walk-vector` (byte-identical to the parent by the wrap identity check, so one binary builds both); NEW = the wrapped default; OLD2 = OLD built again, the null's arm. -O2 and -O3 (main's hand test read both).
- **Population: only patterns whose machine code moves need timing** (main, D240). The rule's census, per compiler and -O level and box, objdumps OLD against NEW over the corpus, the bench patterns and a NEW list (patterns not used by the findwhy or loopmend nights, halved by hash into a choosing and a judged half; every written-compare band 1, 2, 3, 4, 5-8, 9+; one-position and near-miss windows; R-64's six and main's eight, `--no-captures`). A pattern whose code does not move is LISTED with its count, not timed. On the Mac today the movers are 52 of 143 at gcc-16 -O2 and 9 of 143 at clang -O2 (§3.5); main's x86 hand test: gcc moves 6 of 8, clang 0 of 8.
- **Texts:** loopmend's set (`docs/dev/lanes/loopmend_rule.md` on lane/loopmend): the four natural texts, `none`, `late`, `dense`, `near`, `freq` (each byte a stop with chance one half), `short` (8 to 40 bytes, a call each). Dense, near, freq and short are where gcc's joined walk may have been the better code.
- **One figure and the null:** loopmend's (median over 7 rounds, each a new process and the median of 5 samples; cycles a byte on the x86 box, ns on the Mac; the first program rotates). **The null is OLD2 against OLD, per text, its 95th percentile.** For the x86 box, main's tonight run `290-loopmend-timing` (2026-12-27, after 01:08) gives one: its K2-against-K null, same box, same harness. The wrapper's frozen rule reads its marks against its own OLD2 null and states that one beside it.
- **Marks (PROPOSAL, main 22:55: "a proposal until the rule file is frozen"):** no cell over 1.03 beyond the null, per text mean at most 1.00 + the null's 95th percentile, and no answer that differs. Every cell over 1.03 is named with its cause read from the emitted machine code and checked by one change (D233), and with whether the same loss exists on another route today.
- **Verdict:** LAND, or the losing patterns go to the owner through main (D240: "A pattern the wrapper slows goes back to him"). An exception to D240's rule is a named row with its measurement, never an `if` in the function; the rule does not invent one.
- **Boxes:** x86 (Zen 4, gcc 15.2, clang) is the verdict box. **The x86 run needs a window that main clears: this design names the job and does not run it.** Job: the wrapper's timing at the U2 tip, est. on loopmend's scale (13 min for 150 patterns), queued by main through `scripts/boxqueue` behind the night's jobs. The Mac (gcc-16, clang) runs the same rule on the kit's box and can only say no, as loopmend's other compilers.

### 7.2 The vector rows' rule (U3)

- **Yardstick:** the wrapped OFF artifact (U2 landed), whose `__body` is R-62's text where that row landed and holds, else today's loop text. Both layers are reported (D147).
- **Arms:** at each admitted level, V-L0 and V-L1 (the lead-in), and a hoisted-tables twin ([MEMFN-ENTRYSINK]'s measured gain). The rule picks between arms before the run by a stated criterion, never after.
- **Patterns:** new ones, not used by the findwhy, loopmend or wrapper nights, halved by hash; every written-compare band; one-position (96 of 143 have no later-trip bytes on any text, rev 1 §3.5) and near-miss windows; R-64's six.
- **Texts:** no match; natural (prose, C source, CSV, a web log); packed matches; packed near misses, alternating stops and gap8; gap24 and gap100; short calls 0-15, 16-63, 64-255 bytes, each cell a fresh call.
- **Judged:** pooled ratios by text kind (G1); worst-cell caps, the near-miss mean and the short-call bands (G2); per level and box (x86 verdicts on Zen 4; q16 per `vector-loop-mac-verdict`). Any losing cell carries its cause (D233).

## 8. What is not in rev 2, with triggers (D77)

- **E-stmt's walks** (`pf_walk`, `pf_walk_bounded`; `vector-loop-groups`, architecture.md row 61). Trigger: captures step 4 ([ENG-TDFA]) switched on (main, Q-6). The function's shape is held for it (§3.4.6).
- **The SKIP ADVANCE sites** (STAY, EDGE, VMSPAN, VMSTRIDE; `memfn/src/memfn_sites.def:67-74`) take the complement test with the same block writers (r390 F8). Trigger: a timed loss at one of them, or [CLASS-RUN-SKIP]/R-54's per-state skip choosing a SIMD verdict.
- **R-53** (multi-position byte-set find, k = 1): H1's kernel is its text. Trigger: R-53's scalar form measured against its losses first (D210), then a SIMD request.
- **[OPT-SIMD-REVWALK]** (the scan edge's reverse class-run walk): the kernel's mirror. Trigger: that row's own design step.
- shufti8 at w32 (about 8 ops against truffle's 11-17). Trigger: the rule shows w32 short of G1 on the census sets.
- A range form at q16 for one range (2 ops). Trigger: a q16 cell short of G1 where the set is one range.
- The writer's other callers (`generic.c`'s loops, `ofsskip.c`'s `set_at`), R-62's "out" list. Trigger: a loss traced to one of them.

## 9. Build units, in main's order

### 9.1 U1 (kit): the shared (form, level) relation, 0 bytes move

- **What:** the (form, level) relation (H2): `mf_formdecl` over a typed input, vrun/mfind/vany/V moved in, `prefix_holds` generalised (H3); vany.c's mask-writer and offset columns (H1); the shared bitmap/truffle table functions (H5); the `wf_ren_check` fixture (S5660).
- **Files** (`git grep -l -E 'mf_formdecl|prefix_holds|vany_levels|vs_tbl_b|vs_nib_b' -- memfn/src`, plus `git grep -l wf_ren_check`): `memfn/src/kit.h`, `ofsskip.c`, `vrun.c`, `vany.c`, `window_vform.c`, `levels_c.def`, `window_ren.c`, `window.h`, `window_frame.c`; `tests/memfn/decider_census.py`/`.tsv`.
- **Check:** the identity sweep OFF and ON at every target, 0 movers; `run_g2_any.py`, G2-V, G2-N unchanged.
- **R-62 landed:** its predicate opening (`ren_x`, the NULL-plan answer, `wf_ren_check`'s below-row rule) and its fixture exist; U1 does not build them, S5660 is R-62's, and B-walk-table is one more OVER row the relation's walk can name. **R-62 not landed:** U1 builds the opening exactly as walk_table.md designs it, with no table row, and the S5660 fixture; both are 0 bytes.

### 9.2 U2 (kit + main): the WRAPPER, its own unit and its own landing

- **What:** the row B-walk-fn (§3.4.3), `wf_b_walk_fn` and `wf_b_walk_fn_define` (§3.4.1-2), `ren_search_row`'s `define` column, the deny `walk-vector`, its trace, the generalised wrap identity check, S5665-S5667. No level body: the selector always calls `__body`.
- **The default output moves** at every E-find WALK site, at every layer and target, once. The movers census (corpus, bench patterns; per compiler and -O level, the machine-code half by objdump, §7.1) is the unit's population, with a K35 floor in `scripts/emit_sweep.py`.
- **The abi: no step** (`vector-loop-wrapper-abi`, answered, §10; D207's program-only path). Re-pin (B) (`tests/codegen/run_recursion_identity.sh` `FILEPIN`/`ABASEPIN`) at the same abi to the landing's last `src` commit, and re-pin every pin its bytes move (rxt pins, census, size rungs; §9.4). No `abi_changelog.md` entry.
- **The spec hunks (D80):** the deny's row in `docs/spec/registry.md` §6¶8a and the floor in §6¶8b (+1; R-62's `byte-table` is +1 more if it landed); `docs/spec/tuning.md` §2.43¶3c (the scalar rows' switches, live at both settings) gains `--memfn=no-walk-vector`.
- **Timing:** by §7.1's rule, FROZEN FIRST and committed before any program is timed; the x86 job named, run in main's window; the Mac leg on the kit's box. Then the landing gates: a code critic (r391, R-64's) and the full cloud suite at the landing sha (r390 F28). U2 lands alone, before U3.
- **R-62 landed:** the wrapper sits above B-walk-table and B-walk; `__body` is B-walk-table's text where it holds (§3.4.5); its define writes `<H>st[256]` first; S5667 is live; OLD is R-62's text; the movers are every WALK site, both rows. **R-62 not landed:** OVER is B-walk everywhere, S5667 is withdrawn; R-62, if it lands later, enters as a body of the function (`vector-loop-r62-inside`).

### 9.3 U3 (kit + main's abi ritual): the vector rows, as bodies of that function

- **U3.1 rows:** the three level rows of §4.2 in the relation (`insn`, `guarded_max`), their mask writers in the kernel, the `levels_c.def` ops (r390 F18), the level denies, `MEMFN_FORMS` tokens, `SIMD_GUARDED_BYTES`, the trace. Files: `memfn/src/levels_c.def`, `levels.c`, `vany.c`, `options.def`, `formhash.c` (the form's hash entry), `memfn/src/CLAUDE.md`, `Makefile` (`KITSRCS`) if a file is added, its `PROVENANCE.md` row; `tests/memfn/renderer_rows.tsv`, `purity_rows.tsv`, `simd_accept.tsv`, `simd_bounds.tsv`, `stamp_mover_census.py`, `rows_check.py`, `span_pins.py` (the q16 deny cell); `tests/axes/memfn_arm.py`, `tests/ci/cloud_axes_shards.tsv`. The `rx_info.abi` ritual (§5, §9.4's grep). The `SIMD_GUARDED_BYTES` readers by role (`git grep -l SIMD_GUARDED_BYTES`): writers `src/gen/memfn_stamps.c`, `stamp_kinds.c` (move); contract `docs/spec/limits.md` §8.3, `match_api.md` §6.3.10, `tuning.md` §2.43 (move); recounting checks in `tests/memfn/`, `tests/codegen`, `tests/cli`, `tests/resource`, `tests/mech/sabotages` (read and held; re-pinned where they pin a count).
- **U3.2 G2:** the generated space of §5.2 at each level, the q16 leg on the Mac, w16 at x86-64 on the cloud with the R_MAX + 1 floor (`memfn/tests/g2/g2_win_gen.c`, `g2_win_run.c`, `memfn/tests/run_g2_win.sh`).
- **U3.3 sabotage:** §6's U3 rows and their reach; two runs (cloud x86, Mac q16).
- **U3.4 rule and timing:** §7.2's rule frozen, then the timing, both layers.
- **U3.5 gates:** a code critic (its number from main) and the full cloud suite on the landing sha.
- **R-62 landed:** OVER at a B-walk-table site is R-62's body; the yardstick is R-62's wrapped text there. **R-62 not landed:** OVER is B-walk; the yardstick is the wrapped B-walk.

### 9.4 The pcrec hunks (F5): what (A) needs outside `memfn/`, under D239 + D240

**No hold exception is needed:** main, 22:55, `vector-loop-hold`: "no hold. D239 and D240 cover what R-64 needs in pcrec's code; list the hunks." Found by grep at this tree:

| unit | pcrec-side file | hunk | found by |
|---|---|---|---|
| U2 | `src/` | **none**: no abi step (`vector-loop-wrapper-abi`), and the DEFINE sink E-find's define writes into already carries file-scope kit text (V's functions, D-hors's table) | `git grep -n PCREC_ARTIFACT_ABI -- src` (one line, not moved by U2) |
| U2 | `docs/spec/registry.md` §6¶8a, §6¶8b; `docs/spec/tuning.md` §2.43¶3c | the deny row, the floor, the switch sentence (D80) | `git grep -n -w span-vector -- docs/spec` (the precedent row's places) |
| U2 | `tests/codegen/run_recursion_identity.sh` | the (B) pin, re-pinned at the same abi (D207) | `git grep -n FILEPIN -- tests/codegen` |
| U2 | `scripts/emit_sweep.py` | the deny's floors rows (as `span-vector`'s) | `git grep -n 'no-span-vector' -- scripts` |
| U2 | `tests/axes/memfn_arm.py`, `tests/ci/cloud_axes_shards.tsv` | one more deny: its DIFFER row with floor and witness, its shard | `git grep -l -w span-vector -- tests/axes tests/ci` |
| U2 | `tests/memfn/renderer_rows.tsv`, `purity_rows.tsv`, `stream_support.tsv`, `decider_census.tsv`; `tests/memfn/d27_frame/d27_frame.c` (a blinded author's file: re-cut, never edited alone); `tests/mech/sabotages/S2982_ren_search_epair_dropped.sh`, `S2992_wf_libc_union_two_pieces.sh` | readers of the row id `B-walk` or of `ren_search[]`'s rows | `git grep -l -w B-walk -- tests` and `git grep -l -E 'RB_WALK|wf_b_walk' -- tests` |
| U2 | `tests/memfn/span_vector_identity.py` | generalised to the wrap identity check (per-form declared shape) | `git grep -l span_vector_identity` |
| U2 | the `.rxt` census, size rungs and startset manifests, where they count text | re-pinned by `scripts/regen_pins.py` if they move | the unit's own make test (BOILERPLATE's delivery bar) |
| U3 | `src/gen/emit_dfa.c` and every reader of the abi number; `docs/dev/history/abi_changelog.md`'s top entry | the U3 abi bump (new `MEMFN_FORMS` values, if they are new in the set) | `git grep -n -I -w <N> -- src tests docs/spec lib cli scripts memfn/src memfn/tests \| grep -i abi`: at this tree, N = 121, 11 lines (`docs/spec/match_api.md` 4, `src/gen/emit_dfa.c`, `tests/codegen/run_codegen_tests.sh`, `run_cpset_structure.sh`, `run_recursion_identity.sh` 2, `tests/core/run_core_tests.sh`, `tests/mech/sabotages/S693_abi_not_bumped.sh` 2); then the suites that count (registry, codegen, rxtsource) |
| U3 | `docs/spec/match_api.md` §6.3.10, `docs/spec/limits.md` §8.3, `docs/spec/tuning.md` §2.43, `docs/spec/registry.md` §6¶8a/¶8b | the new stamp values, the guarded text, the level switches, the level denies and floor | `git grep -n 'span-vector@q16\|span-vector-q16' -- docs/spec` |
| U3 | the `SIMD_GUARDED_BYTES` readers | §9.3's roles | `git grep -l SIMD_GUARDED_BYTES` |

No `src/core/` StrBuf hunk, no `src/gen/memfn_sites.c` sink member and no `MF_SITE_ABI` step at any unit.

## 10. Open questions (each with a slug)

**Answered (records):**
- `vector-loop-placement`: answered, (A): the owner, D240, "vector loop placement: yes. this is what i thought we were doing." (`memfn/docs/requests.md`, "R-64: `vector-loop-placement` ANSWERED", main 19:22).
- `vector-loop-need`: answered, LIFTED: main 22:55, "The owner said yes to the loop in its own inline function in the default output. So (A); drop (B'), (C) and their arms from the plan."
- `vector-loop-hold`: answered, no hold: main 22:55, "D239 and D240 cover what R-64 needs in pcrec's code; list the hunks" (§9.4).
- `vector-loop-body-line`: answered, does not arise under (A): main 22:55; main reads D155 item 6 as "no SIMD-only line inside a function body".
- `vector-loop-drift-k`: answered, filed as K264 (main's): main 19:22 and 22:55.
- `vector-loop-wrapper-abi` (raised in rev 2): answered, NO abi step at the wrapper: main, 2026-12-26 (relayed in the lane's rulings R2), "D207 is the later ruling: a new always-inline function that carries search code is program text", precedent K262 (a cold function added to many VM artifacts at abi 120 unchanged). The wrapper lands as a (B) re-pin at the same abi plus the pins its bytes move, no changelog entry; the step comes with the vector rows' new `MEMFN_FORMS` values (§5, §9.2).
- `vector-loop-groups`: answered, outside this unit: main 22:55, "the function must be one E-stmt's walks can call later (architecture.md row 61)"; the follow-on's trigger is captures step 4 (main 19:05, Q-6) (§3.4.6, §8).

**Open:**
- **`vector-loop-r62-inside` (main; new in rev 2):** if R-62 lands after the wrapper, its row enters as a body of the function; its frozen rule timed its text in the statement. Does its verdict carry over, or does it need a re-read inside the function? **Recommendation:** R-62's own question; the wrapper's census names the patterns where both move, so it can be asked with numbers.
- **`vector-loop-mac-verdict` (the owner):** the verdict grade of the q16 cells. D147 add. 8 refuses aarch64 SIMD-on forms without Mac readings admitted as verdict-grade, and add. 8.1 admitted them for NEON V's cells only. **Recommendation:** ask for an 8.2 on 8.1's terms for walk-vector-q16, at U3. Until then q16 lands as CANDIDATE (D155 Q-R9-2) behind the OFF switch (r390 F29). The wrapper (U2) is a scalar change and does not need it.
- **`vector-loop-sse2-row` (kit):** the w16 row at `-fmemfn-simd=x86-64`. **Recommendation:** build it in U3 (eq-OR at most 3 members, or ranges at most 4: 119 of 143 census sets at ranges <= 4), the 4 labelled UNMEASURED, and let U3's rule keep or delete the row.
- **`vector-loop-floor` (kit):** a compare floor such as R-62's 4. **Recommendation:** none. The wrapper wraps every WALK site whatever its compare count (D240's rule names no floor), and U3's rule reads every band for the level rows.
- **`vector-loop-one-member` (kit):** D1w (one-member WALK) sites. **Recommendation:** no special case. The wrapper wraps them (same keys); eq-OR at K = 1 is vany's kernel at U3; the census counts the population and the rules read it.
- **`vector-loop-layer-axis` (kit manager, H4):** retire the finder's dead layer axis, or keep it dead with the register row. **Recommendation:** keep it dead with the row (its trigger is W64).

## 11. Evidence

Rev 0 (`docs/dev/lanes/r64des_evidence/`, re-used): `premise.sh`, `stopsets.py`/`.tsv`, `exact_selftest.py`, `vfind_proto.c`, `sse2_ranges.c`, `finds_per_call.py`/`.tsv`, `sitemap.sh`/`.txt`.
Rev 1 (`docs/dev/lanes/r64des2_evidence/`, re-used):
- `premise_7fa61bcd2.out` (48 of 48 at that lane's base);
- `bytes_per_call.py`, `bytes_per_call.tsv` (1,573 cells), `bytes_summary.py`, `bytes_summary.txt` (Tables 1-3);
- `splice.py` (rev 1's placements into a real artifact; its a0 is NOT rev 2's (A) text) and `a_census.py`, `a_census.tsv`;
- `asm_d8/` (`\d{8}`'s off, a0, b and c disassembly, gcc-16 -O2);
- `vfind2.c` (vany's shape with plant switches, both-side guard pages, q16 native and w16 under Rosetta).
Rev 2 (`docs/dev/lanes/r64cut_evidence/`, new):
- `a1_census.py`, `a1_census.tsv` (§3.5: (A) as rev 2 states it, 143 patterns, gcc-16 and clang -O2, answers on four texts);
- `asm_d8/d8.off.dis`, `d8.a1.dis` (`\d{8}`, gcc-16 -O2: the 8-against-11 reading for rev 2's text).
