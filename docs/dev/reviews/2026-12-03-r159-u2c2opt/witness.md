# witness findings (r159 u2c2opt)

## Findings

### WITNESS-1 (CONFIRMED, holds) the "MEASURED on today's tree" sentence reproduces exactly
Driver `witness/src/core/optk.c` (product_check's hook + chk_row shape; builds ONLY `pcrec_bs_match_here` over the wrapped
product NFA; forked child under `set_cap(2e9)`; build tree main 603d7f3fc libpcrec.a), each run under watchdog -m 4g:
k = 20: `DFABUILD site=match-here interned=0 charged=116389636 minimized=-1 overflowed`, compile completes, maxrss 660 MB;
k = 21: overflowed at intern, charged=235,271,928, maxrss 1,320 MB, compile completes; k = 22: "out of memory compiling this
pattern", maxrss 1,797 MB. And via the kit's product_check (`decline` row, k = 22) the trace line is `site=search refused`:
the mandatory search refuses first, as the text says. Numbers true to the element and the MB. (k = 16: match-here BUILDS,
36 states, 9.66M charged; K7 does not bind an optional row there, so the optional pin cannot be below k ~ 20 whatever the
bound; consistent with the text.) Nit (doc): "k = 21 builds the closure to 1,320 MB" omits that it then DECLINES at intern
(overflowed, compile completes); a reader may take "builds" as "builds the machine". Severity doc; effort one word.

### WITNESS-2 (CONFIRMED, holds with a sharpening) the OPTIONAL decline pin and its plant discriminate; "cap plus ONE charge" is well-defined for this family, max single charge = 16,777,216
Prototype: `witness/proto` (mk_proto.sh copy of 603d7f3fc), `witness/patch.py`: `Dfa.opt_jb`; `pcrec_build_dfa` = wrapper
(`if (setjmp(jb)) { d->overflowed = true; return; }`) around the old body for optional builds; the three optional arms
(subset_charge over K7, intern's state cap, ctx_decline) set overflowed and longjmp; PROTO_PLANT=return restores today's
return arms; PROTO_PLANT=k60 arms the catch on cx->jb (saved/restored). Driver optk (match-here only, child set_cap(2e9)):
| run | k=20 | k=22 | k=26 |
| prototype | overflowed, charged=49,018,760, 181 MB, 0.34 s | overflowed, 50,116,492, 229 MB | overflowed, 48,117,611, 230 MB, 0.34 s: PIN PASS |
| today's tree (optk_main) | overflowed 116,389,636 / 660 MB (pin PASS: why DECLINE_MIN_K = 22) | OOM 1,797 MB: RED | OOM 1,803 MB: RED |
| plant (optional arm returns) | 116,389,636 (identical to today) | - | OOM 1,803 MB: RED |
Prototype charged= at decline over k = 19..26: 48.1M..51.8M (<= 1.08x K7's 48,000,000); the largest single charge any
prototype run made is 16,777,216 (a doubling step: memo_grow 4 x 2^22 or clo_emit 2 x 2^23); the CROSSING charge varies
with k (16.8M at k = 19/20/26, 4.19M at k = 22..25). So "cap plus one charge" = 64,777,216 is satisfiable with 13M margin,
and today's/plant 116.4M at k = 20 is red against it. BUT in today's/plant runs the single charge reaches 33.5M (k = 20)
and 67.1M (k = 21) > K7 itself: "one charge" is not a fixed quantity, it is a doubling step that grows with the untested
spend, and the trace prints only the total, never the crossing charge. Sharpening (design, low effort): pin the half as
`charged < 2 x cap` (a doubling charge is at most what that structure charged before it, all of it < cap when every charge
tests), or as cap + a NAMED measured constant (16,777,216 today) with the constant's provenance stated; "cap plus one
charge" as written cannot be read off the trace. Blast radius: the pin's wording only.

### WITNESS-3 (CONFIRMED) the K60 twin, read at the compile's verdict, is GREEN on its own plant below ~60 MB
Twin as specified: k = 26 optional row, child bound below the decline's spend (prototype decline: 230 MB RSS), "must
report the allocation failure, not a decline". Run (optk, k = 26, set_cap = bound, RLIMIT_DATA, this box):
bound 5/10/20/40/60 MB: prototype = "out of memory" (pass); K60 plant = the optional build returns overflowed=1 (the
absorbed nomem) and THEN the rest of the compile runs out of memory too, rc = -1 "out of memory compiling this pattern":
the plant reports the allocation failure -> twin GREEN on the plant. bound 100/150/200 MB: plant = overflowed, compile
COMPLETES (charged 15.2M/24.2M/30.5M) -> twin RED, as intended. bound >= 250 MB: both decline normally (no witness).
Today's tree reports OOM at every bound below its spend (twin green on today's code, as expected: it discriminates only
the plant). So "a child bound below the decline's spend" is not enough: the twin needs a WINDOW (above the compile's own
post-build need, below the decline's spend; 100-200 MB here, RLIMIT_DATA on glibc; the ASan heapcap ladder will differ),
OR a bound-independent reading. Fix shape (design, low effort): read the BUILD, not the compile: the hook sees the
optional build return `overflowed` with `charged=` far BELOW the cap (15-30M vs 48M) = a decline that never crossed a cap
= the K60 signature, at ANY bound. I.e. make the bound-independent half TWO-SIDED: cap - (prior charge) < total at decline
< cap + max charge (prior = the checker builds' ~351 elements on this row; the trace prints per-build charged=, so the
row needs the compile total or the prior). Severity: a witness that can pass its own plant (maintenance/answer-guard).
Blast radius: the twin row and the half's wording.

### WITNESS-4 (choices the text leaves open, made to build the prototype) design, low effort each
(a) WHERE the catch pointer lives. The decline function must reach the armed `jmp_buf` from every charge site
(`subset_charge(cx, d, n)`, `ctx_decline(cx, d, ...)`, IdTab/Memo via `t->d`/`m->d`, `clo_emit` via `cp->pr->d`). I put it on
the Dfa (`void *opt_jb`); a Ctx field would contradict consequence (4) ("the build writes no `Ctx` field but `subset_elems`
and the overflow record"), so the text implicitly forces a Dfa field (or a static) but does not say so. State it.
(b) WHICH k the bound-independent half runs at. At k = 26 on a box with no RLIMIT_DATA (the Mac, the half's stated reason)
a regression or the plant never reaches a decline line: it allocates unbounded (r153: 25 GB), so the half yields a box
blow-up, not a red. At k = 20 the same regression is a BOUNDED red (today/plant 116,389,636 charged, 660 MB; prototype
49,018,760, 181 MB). The text's "today's 2.42x at k = 20 is red" suggests k = 20 but the row says k = 26. Recommend: the
half's k = 20 (or 21), the address-space half k = 26.
(c) The K60 plant "catch armed on cx->jb": arming it means `setjmp(cx->jb)` inside the build, which overwrites
compile_driver's recovery point; the plant must SAVE and RESTORE `cx->jb` (I did, memcpy) or any later refusal longjmps
into a dead frame (UB/crash; a crash is red for the wrong reason). SUSPECTED only (did not build the unsaved variant).
(d) Who sets `d->overflowed`: the decline function or the catch. Either works (I set both); one place should be named.
Prototype otherwise minimal (return plumbing NOT deleted; ctx/state-cap arms jump but are not reached by this family):
no -Wclobbered warning with the thin wrapper; byte-identity on the corpus NOT checked (no make test, per COMMON).

## PROBED-AND-HELD
- Measured sentence (k = 16/20/21/22 today, optional match-here only, set_cap 2e9): all four numbers reproduce exactly
  (116,389,636 / 660 MB; 1,320 MB; OOM 1,797 MB); mandatory-search-first hiding confirmed via product_check k = 22 trace.
- Prototype pin runs k = 16, 18 (BUILD: 36/40 states, 9.7M/40.4M charged) and 19, 20, 22..26 (all decline at 48.1-51.8M, <= 293 MB, 0.34 s);
  plant at k = 20, 21 (uncapped) and 26 (2 GB: OOM, red); today's tree k = 26 (OOM, red); K60 twin 10 bounds x 3 trees.
- 47 child runs total, every growth run under watchdog -s 120 -m 4g, nice 19, foreground. LARGEST k = 26 (all probes);
  largest RSS 1,847 MB (today/plant k = 26 under the 2 GB bound); largest charge total 235,271,928 (today k = 21).
- Held: the pin (k = 26 optional, PASS iff overflowed + compile completes) passes on the prototype and goes red on today's
  code and on the plant; "answers cannot change"/no partial view not probed beyond `interned=0, minimized=-1` on this family.

## End
CRITIC COMPLETE
