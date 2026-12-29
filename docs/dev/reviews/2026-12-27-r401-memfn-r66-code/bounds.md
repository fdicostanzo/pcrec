# r401 critic: bounds

## Findings

### BOUNDS-1 — pffind.c's header still says the AT_N back row writes "no empty test" (CONFIRMED, doc)
- Where: memfn/src/pffind.c:44-58 (the sentence at :52-54) at 61713c02e (the `pf_memchr_back` paragraph of the file header): "its empty range is AT_N (Q-R7-2: lo == n over a non-NULL subject, where a zero-length memchr is defined and misses, so no empty test is written)".
- What: since R-66 the row's default text DOES test the empty range: `start < subject_length && subject[start] == 10 ? ... : memchr(...)` (own_byte_test, pffind.c:263). The `lo < n && ` is that test. It does not skip the memchr, but it is load-bearing. Without it the new read faults (plant S5800, see PROBED-AND-HELD). The header sentence was true at BASE and is now true only under `--memfn=no-pf-own-byte`. A reader who trusts the header and "simplifies" own_byte_test's AT_N line away gets S5800's fault.
- Repro: `git -C /Users/claude/pcrec show 61713c02e:memfn/src/pffind.c | sed -n 44,58p` against the emitted line 102 of `build/pcrec -p rx --features all --pattern '(?m)^a'`.
- Fix shape: one clause, e.g. "...defined and misses, so the memchr needs no empty test; the own-byte test ahead of it (own_byte_test, R-66) reads s[lo] and is guarded by `lo < n`". docs/design/memfn/integration.md:8044-8045 says the same ("the memchr row writes no empty test"). It is the Q-R7-2 ruling's record, so it may stay as the ruling's words, but an "as amended by R-66" pointer would stop the same misreading there. (The comment-truth topic is GENFORM's. This one is filed here because it is about the bounds guard.)
- Effort: 2 lines. Blast radius: comment only, no bytes move.

## PROBED-AND-HELD

No answer finding. `s[lo]` is in [0, n) on every entry, and the new text answers as the bare memchr does on every probe.

**(a) Proof by code (at 61713c02e).** The general argument: the new read `s[lo]` is the first byte a memchr of length > 0 reads anyway. `s[lo] == b` implies memchr's first hit is `s + lo`, so the result is identical whenever the length is > 0. The read is NEW only on a zero-length entry, and every class excludes that entry before the statement:
- unbounded MISS (pf_memchr, k = 0): the kit's own `if (lo >= n) on_miss` (pffind.c:283-284) is the line directly above the statement. Nothing comes between them: the guard, then `const void *q = ` from the same `kit_out` sequence. The same `h->lo`/`h->n` texts are used, CM(IDENT) (PF_SERVES). on_miss_leaves is CM(YES) (pf_memchr_ct). pcrec's on_miss is `return 0;` at every such site: emit_dfa.c:8583 (PF), 9759 (VM hat, which never renders memchr), 17410 (LMHIT) and known.c:757 (cover). find_site sets `on_miss_leaves = !holdback` (emit_dfa.c:8358). Emitted example: `q[^;]*;` lines 182-183.
- bounded NOP (pf_memchr_bounded): the kit's `if (lo + 1 < n) {` (pffind.c:286) encloses `size_t skip_from = lo;` and the statement. Inside it the length `n - 1 - lo` is >= 1. The moved hook is written after the store. With an own-byte hit, `scan_position == skip_from`, so there is no re-seed, as with the bare call. Emitted example: `\B(?<!a)d --memfn=no-window-search` lines 112-118.
- AT_N back (pf_memchr_back, MLINE): `lo < n && ` (pffind.c:263). `&&` binds tighter than `?:`, so lo == n falls to `memchr(.., 0)`, which gives NULL as before. The loop bound is `start <= start_max = subject_length`, so lo <= n.
- EXCLUDED (both memchr rows): pcrec never states it on a FIND. The only `MF_EMPTY_EXCLUDED` in src/ is emit_vm.c:5128, the VMRUN VERIFY/EXPR site, which fails pf_shape. EXCLUDED reaches these rows only from G2, whose `admit` (g2_driver.c:588) drops `!nonempty` instances.
- pcrec's FIND describers: pf_site_of, vm_hat_find_of, mline_find_of, lm_find_of and the cover site. All of them pass `subject`/`subject_length`, the search function's own parameters: no window, no sub-buffer, `reverse` NO in pf_shape. `s` is `const unsigned char *` everywhere. The kit's store `(const unsigned char *)q - s` already requires that type, so `s[lo] == 200` is a sound test. The REQ gate sites (emit_dfa.c:1828/2104/2141) are not FIND-op, so they are out of these rows.

**(b) Proof by run.** I wrote my own driver (bounds/w/drv.c, harness.py, orc.py). Each artifact is compiled once. For every subject it runs ONE `rx_search` at EVERY search_from in 0..n+1, under the guard page AFTER s+n and then BEFORE s. Trees: BASE, SUBJECT and `deny`, against a per-offset libpcre2-8 10.48 oracle (from = n+1 compared tree vs tree only).
- Subjects: all strings over a 2-4 byte alphabet holding the sought byte, length 0..5/6/7, plus runs of the sought byte, sought-at-end, sought-at-0, nowhere and `\n b` alternations at lengths 63, 64, 65 and 200. MIN witness length 0, MAX 200; search_from 0..201.
- 18 witnesses, 54 pcrec compiles:
  - MISS DFA: `q[^;]*;`, `a.*b`, `q+`, `(?s)q.*;`
  - LMHIT: `\w+@q`
  - AT_N: `(?m)^abc`, `(?m)^a`, `(?m)^(?:ab|\bcd)`, `--engine=dfa (?m)^a`
  - bounded: `\B(?<!a)d` (+/- `-fno-req-handoff`, plus a d-run alphabet), the AWS hat `-fno-req-handoff`
  - `-e utf8` variants of MISS, LMHIT, AT_N and bounded
  - `(?:\b|xy)a`, which has no site (control)
- Result: 435,708 searches. SUBJECT, deny and BASE are identical line for line, 0 diffs vs the oracle, 0 faults, 0 hangs.
- deny is byte-identical to BASE on all 18 (the `#include` basename normalized).
- VM engine: `--engine=vm` `q[^;]*;`, `(?m)^abc` and `\w+@q` carry no own-byte text.

**Plant S5800 (the AT_N guard dropped):**
- It FAULTS. `(?m)^a`, subjects of length <= 5: SIGBUS under GUARD after. Confirmed by `kit.sh findall plant:S5800` on `aa\n\nz`: GUARD=after gives rc=138 (Bus error), GUARD=before gives count 1, the right answer.
- So the guard is load-bearing. The brief's suggested witness (`(?m)^abc` on `x`, FROM=1) does NOT reach lo == n: the required-byte precheck (`!memchr(.., 'a' ..) return 0`) leaves first. With maxlen 5, `(?m)^abc` did not reach it either, because it needs "abc" present off a line start and a non-newline last byte.
- To reach lo == n, the attempt at n-1 must be made and fail with `s[n-1] != '\n'`.

**(c) Warnings.** Compiled the BASE and SUBJECT artifacts of 6 classes (missq, lmhit, mlinea, bndd, u8missq, bndaws) under `gcc-16 -O2 -Wall -Wextra -Wpedantic -std=gnu11 -Wcast-qual -Wconversion -c` and `clang -Wall -Wextra -Wcast-qual -Wconversion -c`. The warning multisets are identical BASE vs SUBJECT, so there is no new warning. The `?:` of `const unsigned char *` and `void *` is `const void *`, which matches `q`'s type, so no qualifier is dropped.

Not chased (other lenses): re-entry (REACH), the check failing (CHECKS; G2 run_own_byte starts at n = 1, so n == 0 AT_N comes from G2's other streams only).

## End
CRITIC COMPLETE
