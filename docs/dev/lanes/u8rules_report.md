# u8rules: [UTF8-RATE] byte-rate rules G1/G2/P (lane u8rules, 2026-12-15, sonnet)

STATE: COMPLETE (lane u8ana, 2026-12-15 night, sonnet, finished u8rules' PARTIAL: Movers, Sensitivity and the new Per-block check are filled from the green sweep `160-main-u8rules-sweep` and a generated all-blocks run). No timing was run.

## Summary

- On today's main the K189 shape is live on the DEFAULT route: `(?<=é)x -e utf8 --features lookaround` emits a handoff `memchr(...,120,...)` and then a restart loop `memchr(...,195,...)` (BASE). The census's "product lever" no longer exists: `harness_levers.def` records that the `product` row was retired at [CHECKERS] U3 step 4c, so `--harness=product` is now "unknown option" and the default build IS the product route. One route is swept.
- G1 alone (repertoire-uniform, = u8census T1) does NOT fix K189 at 2%/10%/30% for Latin-1 or Cyrillic leads (C3 = 0.0008/0.0033/0.0069%, rarer than 'x' at 0.093/0.071/0.039%); at 10% it makes `(?<=é)x` worse (handoff dropped, only 195 scanned). It fixes CJK/emoji/ligature leads (E3, F0 are heavy in a repertoire count) at 10% and 30%.
- G1+G2 (lead raised to the max continuation it can begin) fixes all six sibling witnesses at all three shares: every one scans `120` (x) in handoff and loop. G2 is what does the work; C3 rises to 0.11/0.40/0.72% of the table.
- G1+G2+P also gives the fixed scan on the witnesses; P alone (on the T1 table) fixes all six at all shares, so for single-character witnesses P and G2 are each sufficient.
- PER-BLOCK (all of UTF, generated from UCD 16.0.0: 331 blocks with an assigned non-ASCII non-control code point, 3 shapes, 11 arms, 10,923 compiles): BAD blocks (a scan lands on a lead byte shared by the block) are BASE 331, T1 (G1 alone) 161 at 2/10/30%, G1+G2 16 at 2% and 10% and 0 at 30%, G1+G2+P 0 at all shares, T1+P 0. G1+G2 is therefore NOT BAD-free across all blocks at 2% and 10% (all 16 are two-byte-lead blocks, class shape `[C D]y` only); it is BAD-free at 30%. P is what closes the gap at 2% and 10%. No answer differed between arms in any of the 993 (block, shape) groups.
- No answer changed in any witness (only scan bytes). The stop rule is untouched; the sweep job compiles only, and the full-population answer check is not part of it (see Owed runs: movers are emitted-C differences, not match answers; a prototype that only changes the byte-rate table cannot change what a pattern matches, since the rate feeds only choices).

## Rules as written

All arms keep the shipped ASCII half (`pcrec_find_tbl_counts_0`, ASCII bytes) scaled to (1 - share), and give non-ASCII a total `share` (2, 10, 30 %).

- G1: byte counts derive from per-code-point counts; every assigned non-ASCII code point (UnicodeData.txt 16.0.0, surrogates/private use out, 154,935 cps) has the same weight, and credits every byte of its UTF-8 form (the shipped `encode-utf8` derivation arithmetic). Identical to u8census's T1, so arm `T1_<share>` is G1 alone.
- G2: after G1, each lead byte's count is raised to the maximum count of any continuation byte that follows it in some assigned code point (`follow[lead]`, built from the same cps). Applied once, to the table; the table is then normalized by the shipped `pcrec_find_normalize`. Arm `G12_<share>`.
- P (the owner's pattern-evidence rule): prototype in `find_derive_byte_rate_status` (src/core/findings.c), after the table counts are loaded and before `pcrec_find_normalize`, switched by env `U8R_P`. For each non-ASCII character the pattern contains, every byte of its UTF-8 form is raised to a common-text level. LEVEL = the median of the 26 lowercase-letter counts `a`..`z` of the table in use (mean of the 13th and 14th; a CHOSEN CONSTANT in the D149 sense, no data behind it). Raise = `max(count, level)`, so P never lowers a byte. Arms `G12P_<share>` (G1+G2+P) and `T1P_10` (G1+P, a diagnostic to show P without G2).
  - READ (credited): any raw UTF-8 sequence in the pattern text (a leading byte 0xC2..0xF4 plus its continuation bytes), wherever it sits, including as class members and range endpoints, inside `(?#...)`, `\Q..\E` and `(?x)` comments (over-credit, harmless); and the brace escape `\x{HEX}` with value >= 0x80, encoded with `pcrec_utf8_encode`.
  - NOT read: caseless fold partners (`(?i)é` credits C3 A9 but not É = C3 89; the emitted C for `(?i)(?<=é)x` carried no memchr in any arm, so nothing to move there), the interior of ranges (`[à-ÿ]` credits only the endpoints), `\xHH`/octal/`\N{U+..}`/`\p{..}`, and anything an included or substituted fragment contributes (the scan is of `cx->pat` text only).
- Prototype patch: `docs/dev/lanes/u8rules_evidence/prototype.patch` (49 lines, reverted from the tree before this commit; scratch only). Env `U8R_COUNTS=FILE` serves a 256-count file for `utf8` when no block answers (as u8census), `U8R_P=1` switches P on. The adjusted table is built where the rate is served, so pcrec's readers (`pcrec_find_byte_rate`, 7 call sites) and the kit's offer (`pcrec_find_offer` -> `memfn_sites.c` -> `kit_byte_rate`, memfn/src/presence.c) both read it; D157 holds (facts only through the table).

## Method

- Tables: `u8rules_evidence/mktables.py` writes T1_{2,10,30}.txt and G12_{2,10,30}.txt (256 integer counts each) from the shipped default prior and official UCD 16.0.0 only.
- K189 witnesses: `build/pcrec -p rx -e utf8 --features lookaround -o - --pattern P`, reading every `memchr` byte literal in the emitted C (script `k189.sh` shape reproduced in this report; the scratch copy is `$PCREC_TMPDIR/scratch/u8rules/k189.sh`).
- Mover sweep: `u8rules_evidence/sweep.py` over scripts/cls_identity.py `build_population` filtered to `utf8` (the bench population read from pcrec-bench read-only; 14,826 triples), eleven arms: base, T1_{2,10,30}, G12_{2,10,30}, G12P_{2,10,30}, T1P_10; one route (default, see Summary). The sweep uses a FROZEN COPY of the prototype binary (`$PCREC_TMPDIR/scratch/u8rules/bin/pcrec`, `U8_BIN`), so the worktree source stays reverted. A mover is the u8census definition (a choice-bearing stamp or a memchr literal differs; own = outside `rx_mf*`, kit = `rx_mf*`). `analyze.py` also counts PATNA, the movers whose pattern has non-ASCII evidence P could read. Smoke runs: 40 and 30 triples, all arms, no crash; the table arms really serve (distinct `byte-rate=u8proto:<digest>` per table; G12P equals G12 digest only because the smoke patterns carried no non-ASCII text).
- Not done in this lane: any timing.

## K189 check

Scan bytes read from the emitted C (handoff, then restart loop; `120` = 'x'; default route; no pattern answer differed). `-` = no memchr at all.

| pattern | BASE | T1 2% | T1 10% | T1 30% | G12 2/10/30% | G12P 2/10/30% | T1P 10% |
|---|---|---|---|---|---|---|---|
| `(?<=é)x` | 120 195 | 195 | 195 | 195 | 120 120 | 120 120 | 120 120 |
| `(?<=ж)x` (Cyrillic) | 120 208 | 208 | 208 | 208 | 120 120 | 120 120 | 120 120 |
| `(?<=日)x` (CJK) | 120 230 | 230 | 120 120 | 120 120 | 120 120 | 120 120 | 120 120 |
| `(?<=ﬃ)x` (rare ligature) | 120 239 | 239 | 120 120 | 120 120 | 120 120 | 120 120 | 120 120 |
| `(?<=[éè])x` (class, non-ASCII members) | 120 195 | 195 | 195 | 195 | 120 120 | 120 120 | 120 120 |
| `(?<=😀)x` | 120 240 | 120 120 | 120 120 | 120 120 | 120 120 | 120 120 | 120 120 |
| `(?i)(?<=é)x` (caseless) | - | - | - | - | - | - | - |
| `(?<=é)xy+` (control) | 121 | not run | 120 | not run | not run (10%: 120) | not run (10%: 120) | 120 |

(`(?<=é)xy+` BASE scans `121` = 'y'; under the tables it scans `120`: an ASCII-only pattern whose pick moves because a rate is now served, the u8census "second band". Only the 10% arms were run for that control row.) T1 at 2% and 30%: lead C3/D0 never exceed 'x'. K189 is FIXED by G2 alone (Latin-1, Cyrillic, class members, CJK, ligature, emoji) and by P alone on the repertoire table; P cannot see the caseless case and G2 does not need to (no scan is emitted there in any arm).

## Movers

Source: `python3 -I docs/dev/lanes/u8rules_evidence/analyze.py $PCREC_TMPDIR/scratch/u8rules/sweep.jsonl`, 14,826 utf8 triples; 13,175 compile in every arm, 1,651 are rejected in every arm (arm-independent, not examined); 515 of the compiling triples carry non-ASCII pattern evidence (PATNA). A mover = a choice-bearing stamp or a memchr literal byte differs (own = outside `rx_mf*`, kit = `rx_mf*`). Percent is of 13,175.

vs BASE (a rate is served at all; an ASCII-only pattern's rarest-byte pick can move):

| arm | movers | % | kit | PATNA | own scan_byte | kit_byte | req_byte | req_run | prefilter_kind |
|---|---|---|---|---|---|---|---|---|---|
| T1_2 | 2268 | 17.2 | 876 | 197 | 1295 | 876 | 1665 | 1612 | 636 |
| T1_10 | 2185 | 16.6 | 837 | 203 | 1251 | 837 | 1572 | 1522 | 645 |
| T1_30 | 2138 | 16.2 | 820 | 201 | 1220 | 820 | 1550 | 1494 | 625 |
| G12_2 | 2086 | 15.8 | 781 | 130 | 1213 | 781 | 1459 | 1424 | 629 |
| G12_10 | 1981 | 15.0 | 746 | 119 | 1160 | 746 | 1398 | 1335 | 586 |
| G12_30 | 1893 | 14.4 | 733 | 130 | 1072 | 733 | 1316 | 1252 | 572 |
| G12P_2 | 2025 | 15.4 | 764 | 69 | 1189 | 764 | 1417 | 1373 | 601 |
| G12P_10 | 1931 | 14.7 | 728 | 69 | 1135 | 728 | 1351 | 1292 | 575 |
| G12P_30 | 1882 | 14.3 | 730 | 119 | 1068 | 730 | 1308 | 1245 | 572 |
| T1P_10 | 2051 | 15.6 | 788 | 69 | 1185 | 788 | 1439 | 1395 | 603 |

By population (vs BASE, T1_10 as the example): corpus-x 1603, corpus-asw 191, bench 192, classes 190, witnesses 9; the same ordering in every arm (corpus-x dominates, since it is the largest population; `classes` falls from 276 at T1_2 to 54 at G12_30). Own vs kit: roughly 60% of movers are in pcrec's own scans/stamps, 35-40% are kit sites (kit_byte counts equal the kit column; own = scan_byte(own)). Most vs-BASE movers are PATNA-free, i.e. ASCII-only patterns whose pick moves because any served rate changes the ASCII ranks (the u8census "second band"); all arms pay it, so it is a property of serving a table, not of G2 or P.

What each rule adds (same share):

| comparison | movers | % | kit | PATNA | note |
|---|---|---|---|---|---|
| G12 vs T1, 2/10/30% (= G2 alone) | 462 / 432 / 445 | 3.5 / 3.3 / 3.4 | 192 / 167 / 165 | 184 / 187 / 177 | G2 moves about 3.4% of compiles, about 60% of them ASCII-only patterns |
| G12P vs G12, 2/10/30% (= P alone beyond G1+G2) | 80 / 65 / 16 | 0.6 / 0.5 / 0.1 | 27 / 27 / 5 | 80 / 65 / 16 | every P-only mover has non-ASCII evidence (PATNA = movers), no ASCII-only pattern is touched by P; by population at 10%: bench 30, corpus-asw 17, corpus-x 15, witnesses 3 |
| G12P vs T1, 2/10/30% | 468 / 438 / 443 | 3.6 / 3.3 / 3.4 | 198 / 173 / 165 | 190 / 193 / 175 | |
| T1P_10 vs T1_10 (P without G2) | 193 | 1.5 | 70 | 193 | diagnostic |

So P alone (beyond G1+G2) causes 80, 65 and 16 movers at 2%, 10% and 30%; that is 0.1-0.6% of compiles, all in patterns that contain non-ASCII text. At 30% G2 has already taken what P would, which is why the count falls. Example patterns: `analyze.py SWEEP --list TARGET REF N`. No timing was run, so none of these movers is a claim of faster or slower.

## Sensitivity

Per share (movers of 13,175, vs BASE / G12 vs T1 / P alone):

| share | T1 vs BASE | G12 vs BASE | G12P vs BASE | G2 alone (G12 vs T1) | P alone (G12P vs G12) |
|---|---|---|---|---|---|
| 2% | 2268 (17.2%) | 2086 (15.8%) | 2025 (15.4%) | 462 | 80 |
| 10% | 2185 (16.6%) | 1981 (15.0%) | 1931 (14.7%) | 432 | 65 |
| 30% | 2138 (16.2%) | 1893 (14.4%) | 1882 (14.3%) | 445 | 16 |

Moving the non-ASCII share 2% to 30% moves about 130 (T1) to 190 (G12) compiles (1.0-1.4% of the total); the movers fall with the share (a larger share makes non-ASCII bytes look common, so fewer picks choose them). The witness K189 outcome is share-independent under G12 (see K189 check) and the per-block result below is share-dependent only at the 2-byte-lead class shape (BAD at 2% and 10%, none at 30%) for G1+G2. P's own effect shrinks from 80 to 16 as the share grows. The three shares were not distinguished by any answer.

## Per-block check

Owner requirement (verbatim): "Let's be careful we aren't basing that on what we happen to be currently testing. It should be based on all utf, whatever that means." The K189 witnesses and the sweep population are things we happen to test; this section generates its population from Unicode data instead.

Method (script `u8rules_evidence/perblock.py`, analysis `perblock_analyze.py`, full output `perblock_out.txt`, raw rows in `$PCREC_TMPDIR/scratch/u8ana/pb.jsonl`):
- Population: every block in Blocks.txt (UCD 16.0.0, `third_party/ucd-16.0.0`, the version u8census/u8rules used) with at least one assigned code point >= U+0080 whose General_Category (UnicodeData.txt, First/Last ranges expanded) is not Cc, Cs, Co or Cn: 331 blocks. Selection rule for the witness C: the block's FIRST such code point with category L* or S* (letter or symbol); 24 blocks have none (marks, numbers, punctuation only, e.g. Combining Diacritical Marks), and use their first non-control assigned code point instead (flagged FALLBACK in the raw rows). D (for the class) = the next assigned non-control code point after C (it can lie in the next block). Nothing is hand-picked.
- Shapes: lookbehind `(?<=C)x`; literal `aCb`; class `[C D]y`, each `-e utf8 --features lookaround --emit-main`, under all 11 arms (BASE, T1, G12, G12P at 2/10/30%, T1P_10) with the frozen prototype binary: 331 x 3 x 11 = 10,923 compiles, 0 failed. The scanned byte is every `memchr` byte literal in the emitted C, as the K189 check reads it.
- Class: GOOD = every scanned byte is ASCII or a non-lead (continuation) byte; BAD = a scanned byte is the UTF-8 lead byte of C (or of D in the class shape) and is one of the block's lead bytes; WHOLE = the block has exactly one lead byte (a lead shared by every assigned code point, 4 of the 16 G12 BAD blocks below). A block is BAD if any of its three shapes is BAD. No memchr at all (NONE): none occurred.
- Stop rule: for every (block, shape) the emitted C of each distinct variant was compiled with gcc -O0 and run on 3-4 generated subjects (match present, absent, repeated); answers identical across all arms in all 993 groups. No stop.

Result (BAD blocks of 331; shape columns count BAD blocks per shape):

| arm | BAD blocks | WHOLE | lookbehind | literal | class |
|---|---|---|---|---|---|
| BASE | 331 | 316 | 331 | 0 | 0 |
| T1 (G1) 2% | 161 | 146 | 161 | 161 | 161 |
| T1 10% | 161 | 146 | 18 | 161 | 161 |
| T1 30% | 161 | 146 | 18 | 48 | 161 |
| G12 (G1+G2) 2% | 16 | 4 | 0 | 0 | 16 |
| G12 10% | 16 | 4 | 0 | 0 | 16 |
| G12 30% | 0 | 0 | 0 | 0 | 0 |
| G12P 2/10/30% | 0 | 0 | 0 | 0 | 0 |
| T1P 10% | 0 | 0 | 0 | 0 | 0 |

Reading: BASE is BAD for the lookbehind shape in EVERY block (the K189 shape is general, not a Latin-1 accident; all 331 blocks scan their shared lead byte in the restart loop). G1 alone (T1) is BAD in 161 blocks at every share, and for the literal and class shapes it makes things worse than BASE (BASE's literal and class scans are ASCII `b`/`y`; T1 puts the lead below them). G1+G2 repairs all of that except 16 blocks, all in the class shape at 2% and 10%, all with two-byte leads (U+0080..U+07FF), where `[C D]y` scans the lead (C2..DF) instead of `y`.

BAD blocks under G1+G2 at 2% and 10% (identical lists; * = block with one lead byte, WHOLE): Latin-1 Supplement, Latin Extended-A, Latin Extended-B, IPA Extensions, Spacing Modifier Letters, Combining Diacritical Marks (fallback witness), Greek and Coptic, Cyrillic, Cyrillic Supplement*, Armenian, Hebrew, Arabic, Syriac, Arabic Supplement*, Thaana*, NKo*. BAD blocks under BASE, T1 (161 blocks) and per-script counts: `perblock_out.txt` (lists every BAD block by name for base, T1_10 and G12_10, at 10%; the T1 counts at 2% and 30% are in the table, their lists were not printed). G1+G2+P and T1P are BAD-free in all three shares: no BAD block to list.

Per script of the witness (blocks / BAD under BASE, T1 10%, G12 2%, G12 10%, G12 30%, G12P 10%): Latin 14 / 14, 12, 4, 4, 0, 0; Cyrillic 6 / 6, 5, 2, 2, 0, 0; Greek 4 / 4, 2, 1, 1, 0, 0; Arabic 9 / 9, 6, 2, 2, 0, 0; Han 14 / 14, 5, 0, 0, 0, 0; Hangul 6 / 6, 6, 0, 0, 0, 0; Common 67 / 67, 37, 1, 1, 0, 0; Inherited 8 / 8, 7, 1, 1, 0, 0; Armenian, Hebrew, Thaana, NKo 1 each, BAD 1,1,1,1,0,0; Syriac 2 / 2, 2, 1, 1, 0, 0; every other script (one to five blocks each) 0 under G12. The full per-script table is in `perblock_out.txt`.

Is this a control problem? The table's inputs (UnicodeData for G1's per-code-point counts, the G2 follow sets, the share) come from the same UCD that now generates the witnesses, so the table "saw" every code point in this population (G1 counts each assigned code point with the same weight). That does not make the check circular, because the question checked is not whether the table contains a block but the BYTE CHOICE the compiler makes against ASCII rates and the share, in emitted C, which no table input fixes: the table knows counts; the check reads which byte the pattern's own required-byte and restart logic picks from them, and T1 (same table source) fails it in 161 blocks. What the check does not cover, and the UCD source cannot: (a) the population is one witness per block (the first letter/symbol), not every code point in a block, so a block whose first code point has an atypical lead (15 of the 331 blocks span several lead bytes per the `leads` field) is represented by one lead only; (b) three shapes, not every pattern form (alternations of several characters, `(?i)` fold partners, longer runs); (c) real subject text: the check says nothing about how often the scanned byte occurs in actual subjects, which the owner's generic-bench ruling leaves to `pcrec-analyze` tables; (d) no timing.

## What a design must decide

0. RESULT FIRST (the new fact). Does a fixed new default UTF-8 table, no per-pattern input (G1+G2), avoid BAD across all of UTF? At a 30% non-ASCII share, yes: 0 BAD blocks in 331 x 3 shapes. At 2% and 10%, no: 16 two-byte-lead blocks are BAD for the class shape `[C D]y` (the lead outranks `y` as the rarest required byte). P adds exactly that: G1+G2+P is BAD-free at all three shares, and P alone beyond G1+G2 moves only 0.1-0.6% of the sweep (80/65/16 compiles, all with non-ASCII pattern text). Options for the owner: (1) G1+G2 at a 30% share, no P (simplest, no per-pattern input, BAD-free in this check; but a 30% non-ASCII share is a very large constant that also moves ASCII-only picks, 14.4% vs BASE, comparable to the 2% arms); (2) G1+G2 at 2-10% plus P (the owner's pattern-evidence rule; BAD-free at every share; costs the digest/stamp decision in item 2 below); (3) G1+G2 only at a small share, accepting 16 two-byte blocks BAD in the class shape. The share and the P level are D149 chosen constants; this check supports (1) or (2), not (3), and a timing run is the missing evidence for choosing between them.

1. Where P's input comes from in a real build. In the prototype it is `cx->pat`/`cx->patlen` (the raw pattern text; struct Ctx in src/core/internal.h) read inside `find_derive_byte_rate_status` (src/core/findings.c), which derives once per attempt and memoizes in `fr->byte_rate`. That memo is the one place both the pcrec readers and the kit offer (`find_byte_rate_answer`, `pcrec_find_offer`) read, so an adjusted table there reaches both with no kit change (D157). A real build should take the characters from the PARSED pattern, not the text (AST literals, class sets, fold closure), which would cover `\xHH`, `\N{U+..}`, and fold partners that the text scan cannot; that needs the AST to exist when the rate is derived, which was not checked (the rate is asked at emit time, so likely yes, but file:function not verified), and the compound/`--source` multi-part case (one Ctx per part?) was not checked.
2. P changes the byte-rate digest: the rate is now a per-pattern table, so the `RX_FINDINGS byte-rate=<bundle>:<digest>` stamp varies with the pattern; the stamp, the identity gate's (B) pin and every reader of the byte-rate digest need an abi-bump decision (D76/D94/D207) and a re-pin; the digest is a pure function of table plus pattern, so it stays reproducible, but "same analysis, same stamp" no longer holds across patterns. Alternative: a stamp field for "pattern-evidence applied" with the base digest unchanged.
3. The switch: an INTERNAL harness lever (`--harness=` row in src/core/harness_levers.def, X-macro, read via `pcrec_harness_lever_on`; the [FLAG-DEMOTE] internal-key mechanism on main or lane/flagbuild2), NOT a public bit; the lever turns P off (and gives the comparison arm). Its one reader would be the P step in the derivation above. A public off switch only if P can make a compile slower ([flag follows caller effect] rule).
4. Constants: the non-ASCII share (G1's table, 2/10/30%) and the P level (median ASCII lowercase letter) are two chosen constants (D149); with G2 the K189 result did not depend on either at the shares tried, so they decide only the ASCII/non-ASCII tie-breaks the sweep measures.
5. Timing check the owner expects (not run): minibench on both ASCII subjects and non-ASCII subjects, for `(?<=é)x`-class patterns (BASE restart on 195 vs fixed on 120), for the ASCII-only second band (rarest-byte pick moves), and for patterns whose P-raise makes the lead byte common (a literal `é` pattern's scan byte would move from 195 to the rarer continuation byte 169 or stay; 195 is the common byte in Latin text, so `é` text subjects are the adversarial case for the pattern-evidence rule: P tells the table é is common, yet the pattern's own required byte then prefers the RARER of its bytes, which is right only if the subject is not Latin-heavy).
6. Generic bench: the bench stays generic (owner); users who want truthful rates analyze their own text (`pcrec-analyze`), which produces a `byte-rate` block that bypasses these defaults (the derivation applies only when no block answers).

## Owed runs

- DONE: `160-main-u8rules-sweep` ended GREEN (14,826 triples x 11 arms) and its output is analysed above; per-block run 2 min wall, `-j2` nice, no queue job.
- (was queued) `160-main-u8rules-sweep` (queued, prio 160, owner main, cap 3600 s, est 1500 s; its `--ready` answers 75 between 05:45 and 09:00 so it can never start in the 07:00 timing window's lead-up). Output `$PCREC_TMPDIR/scratch/u8rules/sweep.jsonl`; completion line on stderr `== u8rules sweep COMPLETE: N triples x 11 arms`. The frozen binary and tables are in `$PCREC_TMPDIR/scratch/u8rules/{bin,tab}`; do not delete them before the job ends. Verdict: `scripts/boxqueue state main-u8rules-sweep`.
- A sweep this small (about 163k compiles) would have fit before 06:45, but the box queue was busy (validation jobs) and the lane may not idle-wait, so it is delivered PARTIAL.

## STATE AT HANDOFF

Lane u8ana: report complete, no runs owed. Last ruling applied: none (u8ana_rulings.md empty). Evidence added under `docs/dev/lanes/u8rules_evidence/`: `perblock.py`, `perblock_analyze.py`, `perblock_out.txt`. Frozen binaries/tables remain in `$PCREC_TMPDIR/scratch/u8rules/{bin,tab}` (not deleted). Nothing under src/, cli/, lib/, memfn/src/ changed. Open for the manager: the share/P choice (item 0) needs a timing run (minibench ASCII and non-ASCII subjects) which this lane did not do.
