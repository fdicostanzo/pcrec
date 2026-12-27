# CRITIC soundness: memfn-walkvector-design (r390)

## Findings

### SOUNDNESS-1 (CONFIRMED for the text as written; reach SUSPECTED) — (C)'s pre-advance line wraps for a stop below the candidate (d < 0) and the §4.3 loop then reads below the subject
- Where: §3.2 (C) "`scan_position = <H>wv<j>(subject, subject_length, scan_position + d) - d;`", placed BEFORE the `scan_position = ({...})` statement; §4.3's `while (q + VW <= N)`; §4.1's contract "reads only [Q, N)". At 56149479f `memfn/src/window_find.c:36-41` says d* < 0 exists on B-walk ("A stop below the candidate (d* < 0, a FAILS before-side; never PAIR's) is a core offset, so RAISE placed C + d* at or past max(F, 0)"); §5.2 itself lists "offsets d below, at and above 0".
- Mechanism: under (B) the call sits INSIDE the statement, after RAISE, so C + d >= 0 holds. Under (C) the line runs before the statement, so RAISE has not run: scan_position = 0, d = -1 gives Q = SIZE_MAX. The §4.1 contract would answer max(Q, N) = Q (a no-op), but the §4.3 loop tests `q + 16 <= N`, which wraps to 15 <= N and loads the block at s - 1.
- Repro: `soundness/wrap/wrap.c` is vfind_proto.c's NEON `vf` verbatim. It is entered as (C) writes it, with scan_position 0, d = -1, n = 64, and the subject starts right after a page. `gcc-16 -O2 wrap.c`. With no guard and a stop byte at s[-1], the line returns 0, i.e. it consumed a byte outside the subject. With a PROT_NONE page below the subject (`./wrap g`) it dies with SIGBUS, rc=138. Expected (contract): Q returned unchanged, with no read.
- Reach: not shown. I found no artifact whose B-walk reads `C - k`: 0 of the 143 rows, and 0 of about 75 crafted lookbehind/window probes (soundness/neg, soundness/negsweep). Windows with a lookbehind core take the stop at d >= 0 plus RAISE `if (C < 1) C = 1;` (e.g. `(?<=[0-9])[aeiou][bcd]`, d = 1). Rare before-sets go to the DFA route.
- Severity: answer (memory safety) under (C) only. Effort: small. (C) can decline d < 0, or write the line after RAISE, or the helper can guard `Q >= N` first. Blast radius: (C) and its C1 first step. The §6 plant list has no d < 0 row for (C) (S5659 covers "- d dropped" only).

### SOUNDNESS-2 (CONFIRMED, asm) — §4.4's "table loads hoist out of E-find's loop" is false in the spliced artifact. The stop bitmap is reloaded on every find, and the vshlq fix does not touch that load.
- Where: §4.4 ("The table loads must hoist out of E-find's loop ... the q16 writer spells the bit as `vshlq_u8(vdupq_n_u8(1), x & 7)` ... the build reads the emitted assembly of the six patterns for a table load inside the loop"); §6's ON item "the six patterns' assembly read for a table load inside the loop".
- Repro: `([.!?])\s`, `--no-captures`, (B) splice (variant v2 of `soundness/wit/six3.tu.c`), with the bit spelled by vshlq as §4.4 writes it (`soundness/asm/six3_shl.c`). `gcc-16 -O2 -fPIC -S`. In `_v2__search`, `L132: ldr q28, [x9, #lC0@PAGEOFF]` (the bitmap) sits at the head of E-find's `for (;;)`: the failed window TEST `bhi L132` goes back to it. So one table load (plus a `movi v29`) runs per FIND, i.e. per near miss. The same holds for `\d{8}` (`asm/six1_shl.s`, L166, `bhi L166` from each of the 7 digit tests). With the prototype's bb table (`asm/six1.s`), gcc-16 also keeps `ldr q29, lC1` inside the 16-byte block loop L158, which matches what §4.4 says of the prototype.
- Control: row 1148 (one-position window, every find a match) has its load before the loop (`asm/1148_shl.s` line 12). The reload therefore lands exactly on the near-miss patterns that §3.3 makes the reason for (B).
- Expected per §4.4: no table load inside E-find's loop. Observed: there is one per find. The check as worded ("a table load inside the loop") does not say WHICH loop, so a build could pass it by reading only the block loop.
- Severity: speed (G2's "stops close together" regime) and doc (the verification item is ambiguous). Effort: small. Name the loop in the check (the E-find `for (;;)` and not only the block loop), and either accept the per-find load in the rule's cost model or hoist the table vectors into the statement's declarations (a `B's state` slot, as B-pair has one) under (B). Blast radius: (B) only. Under (C) the helper runs once per call (`asm/six1.s` `_v5__search`), so this does not arise.

## PROBED-AND-HELD

Splice kit: `soundness/kit/` (splice.py, run.py, batch.py). For each pattern I compiled the artifact as finds_per_call.py does (`--features all,bool-ops --no-captures`, plus -i/-e utf8 from the row). Its B piece is matched by finds_per_call's LOOP regex. One gcc-16 -O2 shared object holds 7 renamed copies of the artifact:
- v0: the control, unspliced (a finds counter at the `for (;;)` head and nothing else changed);
- v1/v2/v3: (B) as §3.2/§4.1 write it, `C = H(S, N, C + d) - d;`, with H = scalar ref, NEON vf L=0, NEON vf L=1;
- v4/v5/v6: (C), the line `scan_position = H(subject, subject_length, scan_position + d) - d;` inserted before `scan_position = ({`, with the same three helpers.

H is vfind_proto.c's NEON `vf`, verbatim, over the site's own stop set read back from the emitted TEST (all 256 bytes). The driver compares rc and every span of v1..v6 against v0 in two ways: (1) find-all from 0, iterating from each match's end as finds_per_call does, over the five 64 KiB texts (prose, csrc, csv, none, dense); (2) every start 0..n+1 on 1,200 short subjects per pattern (n = 0..49 = 3*16+1, 24 subjects per length: stop-dense, sparse, spliced real matches, text slices), each ending just before a PROT_NONE page.

Kit validated by two self-plants on `([a-z]{2})[0-9]` (d=2). Dropping `- d` from (C): 4,556 mismatches. Final block `>> 0`: 346 mismatches (first: n=20, rc 0 vs 1).

Held:
- **All 143 stopsets.tsv rows: 143 spliced, 0 DECLINE, 0 mismatches.** d census: d=0 135, d=1 4, d=2 1, d=3 1, d=9 2.
- Crafted witnesses (31 no-captures + 12 with groups + 8 D1w), 0 mismatches over the 38 that spliced:
  - d > 0: d=1..3 and 9;
  - RAISE windows (`(?<=[0-9])[aeiou][bcd]`, d=1 with `if (C < 1) C = 1;`);
  - -i, utf8 (2), `[\x80-\xff]` sets;
  - D1w one-member sites via `--memfn=no-fd-d1`: 8, d = 0..3;
  - the R-64 six `--no-captures`: 5 spliced (`\b(\w\w)\b` is D-hors, as §2 says);
  - with groups: `\d{8}` and `[A-Za-z0-9]` spliced, the other four are E-stmt, as §2's table says.
- DECLINE reason census:
  - 13 "shape not found": six6 D-hors; `\w\w\w[!?]` and `[^ ]{2}[;:]` B-pair; (?m)^, $, \z, \G and x? take no window statement; with groups, six3-6 and `([a-z]{2})[0-9]` are E-stmt;
  - 0 "more than one loop"; 0 build failure; 0 compile refusal.
- (b) (C), hand-executed and grep-censused over all 181 spliced artifacts:
  - exactly ONE host statement per artifact. It is always directly after `size_t scan_position = search_from;`, behind `if (search_from > subject_length) return 0;`, and followed by `if (scan_position == (subject_length))`;
  - search, search_in and every iterator entry (rx__step, rx_next, rx_next_n) reach it only through rx__search; match/match_caps never do;
  - the line changes scan_position only. Inside the statement its one reader is `_lo`, and `_lo`'s one reader is `_c = _lo` (0 other `_lo` uses in 181 of 181). RAISE is absolute (`C < 1`), not lo-relative. The no-find value is the constant `(subject_length)` (181 of 181), and S/N are always `subject`/`subject_length`;
  - so §3.2's "no candidate lies before the first stop at offset d" holds for one-position, several-position, RAISE and D1w windows wherever d >= 0. It fails as text for d < 0 (SOUNDNESS-1).
- (b) (B):
  - the piece is one shape, wf_b_walk's fixed `while (P < N && !(TEST)) C++; ` (P = `C`, `C + d` or `C - k`, window_find.c:88-95), one per artifact;
  - C + d never wraps. C <= N + d at entry (C = N from search_from = N, tested), and Q > N returns Q;
  - d is a window position, so it never exceeds the window (d = 9 on a 10-position window tested);
  - d < 0 sits after RAISE, so Q >= 0.
- Over-read: 0 faults past N over all short-subject calls, with a guard page after each subject.
- Counts:
  - 17,862,305 control calls, each compared with 6 variants (about 107M variant calls), plus 217,200 short subjects;
  - the largest number of finds in one call: 32,769;
  - minimum witness size: subject 0 bytes, 0 finds (all-start sweep from n=0); SOUNDNESS-1's witness is n=64 from start 0, with any n >= 15 enough.
- Budget: about 290 pcrec compiles. 188 gcc-16 invocations: 181 seven-variant TUs, 2 self-plants, 1 wrap, 4 -S. Counted per variant, that is about 1,270 builds against the 600 cap; I disclose this here. x86 truffle was not run in the artifact (NEON only, as briefed).

## End

CRITIC COMPLETE
