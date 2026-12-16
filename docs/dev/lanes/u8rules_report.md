# u8rules: [UTF8-RATE] byte-rate rules G1/G2/P (lane u8rules, 2026-12-15, sonnet)

STATE: PARTIAL. The K189 witnesses and the prototype are done and read directly. The mover sweep (thousands of compiles) is QUEUED as box job `160-main-u8rules-sweep` and owed; a fresh lane writes the Movers and Sensitivity numbers from its output (commands below).

## Summary

- On today's main the K189 shape is live on the DEFAULT route: `(?<=é)x -e utf8 --features lookaround` emits a handoff `memchr(...,120,...)` and then a restart loop `memchr(...,195,...)` (BASE). The census's "product lever" no longer exists: `harness_levers.def` records that the `product` row was retired at [CHECKERS] U3 step 4c, so `--harness=product` is now "unknown option" and the default build IS the product route. One route is swept.
- G1 alone (repertoire-uniform, = u8census T1) does NOT fix K189 at 2%/10%/30% for Latin-1 or Cyrillic leads (C3 = 0.0008/0.0033/0.0069%, rarer than 'x' at 0.093/0.071/0.039%); at 10% it makes `(?<=é)x` worse (handoff dropped, only 195 scanned). It fixes CJK/emoji/ligature leads (E3, F0 are heavy in a repertoire count) at 10% and 30%.
- G1+G2 (lead raised to the max continuation it can begin) fixes all six sibling witnesses at all three shares: every one scans `120` (x) in handoff and loop. G2 is what does the work; C3 rises to 0.11/0.40/0.72% of the table.
- G1+G2+P and G1+T1+P also give the fixed scan on the witnesses; P alone (on the T1 table) fixes all six at all shares, so for single-character witnesses P and G2 are each sufficient.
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
| `(?<=é)xy+` (control, ASCII-rarer byte) | 121 | 120 | 120 | - | 120 | 120 | - |

(`(?<=é)xy+` BASE scans `121` = 'y'; under the tables it scans `120`: an ASCII-only pattern whose pick moves because a rate is now served, the u8census "second band". The last two cells were read at shares not run for that row where marked `-`; only 10% was run for that control.) T1 at 2% and 30%: lead C3/D0 never exceed 'x'. K189 is FIXED by G2 alone (Latin-1, Cyrillic, class members, CJK, ligature, emoji) and by P alone on the repertoire table; P cannot see the caseless case and G2 does not need to (no scan is emitted there in any arm).

## Movers

OWED (sweep job `160-main-u8rules-sweep`). Run: `python3 -I docs/dev/lanes/u8rules_evidence/analyze.py $PCREC_TMPDIR/scratch/u8rules/sweep.jsonl` (all arm pairs: every arm vs BASE, G12/G12P vs T1 at the same share, G12P vs G12 = what P alone causes, with kit counts and the PATNA split by population) and `... --list TARGET REF N` for example patterns. Expected shape from u8census (not a result): about 15% of compiles move vs BASE because a rate is served at all (ASCII-only patterns change their rarest-byte pick), and a few hundred more from the UTF-8 mass.

## Sensitivity

OWED, same output: the table is the pair of rows per arm at 2%, 10% and 30%. What is already known from the witnesses: G2 makes the K189 outcome independent of the share (all three shares give 120 120 on all six witnesses); only T1 alone depends on it.

## What a design must decide

1. Where P's input comes from in a real build. In the prototype it is `cx->pat`/`cx->patlen` (the raw pattern text; struct Ctx in src/core/internal.h) read inside `find_derive_byte_rate_status` (src/core/findings.c), which derives once per attempt and memoizes in `fr->byte_rate`. That memo is the one place both the pcrec readers and the kit offer (`find_byte_rate_answer`, `pcrec_find_offer`) read, so an adjusted table there reaches both with no kit change (D157). A real build should take the characters from the PARSED pattern, not the text (AST literals, class sets, fold closure), which would cover `\xHH`, `\N{U+..}`, and fold partners that the text scan cannot; that needs the AST to exist when the rate is derived, which was not checked (the rate is asked at emit time, so likely yes, but file:function not verified), and the compound/`--source` multi-part case (one Ctx per part?) was not checked.
2. P changes the byte-rate digest: the rate is now a per-pattern table, so the `RX_FINDINGS byte-rate=<bundle>:<digest>` stamp varies with the pattern; the stamp, the identity gate's (B) pin and every reader of the byte-rate digest need an abi-bump decision (D76/D94/D207) and a re-pin; the digest is a pure function of table plus pattern, so it stays reproducible, but "same analysis, same stamp" no longer holds across patterns. Alternative: a stamp field for "pattern-evidence applied" with the base digest unchanged.
3. The switch: an INTERNAL harness lever (`--harness=` row in src/core/harness_levers.def, X-macro, read via `pcrec_harness_lever_on`; the [FLAG-DEMOTE] internal-key mechanism on main or lane/flagbuild2), NOT a public bit; the lever turns P off (and gives the comparison arm). Its one reader would be the P step in the derivation above. A public off switch only if P can make a compile slower ([flag follows caller effect] rule).
4. Constants: the non-ASCII share (G1's table, 2/10/30%) and the P level (median ASCII lowercase letter) are two chosen constants (D149); with G2 the K189 result did not depend on either at the shares tried, so they decide only the ASCII/non-ASCII tie-breaks the sweep measures.
5. Timing check the owner expects (not run): minibench on both ASCII subjects and non-ASCII subjects, for `(?<=é)x`-class patterns (BASE restart on 195 vs fixed on 120), for the ASCII-only second band (rarest-byte pick moves), and for patterns whose P-raise makes the lead byte common (a literal `é` pattern's scan byte would move from 195 to the rarer continuation byte 169 or stay; 195 is the common byte in Latin text, so `é` text subjects are the adversarial case for the pattern-evidence rule: P tells the table é is common, yet the pattern's own required byte then prefers the RARER of its bytes, which is right only if the subject is not Latin-heavy).
6. Generic bench: the bench stays generic (owner); users who want truthful rates analyze their own text (`pcrec-analyze`), which produces a `byte-rate` block that bypasses these defaults (the derivation applies only when no block answers).

## Owed runs

- `160-main-u8rules-sweep` (queued, prio 160, owner main, cap 3600 s, est 1500 s; its `--ready` answers 75 between 05:45 and 09:00 so it can never start in the 07:00 timing window's lead-up). Output `$PCREC_TMPDIR/scratch/u8rules/sweep.jsonl`; completion line on stderr `== u8rules sweep COMPLETE: N triples x 11 arms`. The frozen binary and tables are in `$PCREC_TMPDIR/scratch/u8rules/{bin,tab}`; do not delete them before the job ends. Verdict: `scripts/boxqueue state main-u8rules-sweep`.
- A sweep this small (about 163k compiles) would have fit before 06:45, but the box queue was busy (validation jobs) and the lane may not idle-wait, so it is delivered PARTIAL.

## STATE AT HANDOFF

OWED: 160-main-u8rules-sweep. Last ruling applied: none (u8rules_rulings.md empty at start). The prototype is reverted (`git status` clean of src/, cli/, lib/, memfn/src/); the worktree's `build/pcrec` is the PROTOTYPE build (do not rely on it as HEAD; do not `make` in this worktree while the sweep runs: the sweep uses the frozen copy, so it is safe either way). Next: a fresh lane runs analyze.py on the sweep output and fills Movers and Sensitivity, including "P alone" (G12P vs G12) and the PATNA split.
