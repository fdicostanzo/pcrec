# soundB findings (round r200 k182fix)

## Findings

### SOUNDB-1 — CONFIRMED as text, no answer change (doc; effort trivial; blast radius: the fall-back argument's wording in one comment + one K182 sibling row; no answer change found)
The fall-back's soundness sentence states the wrong interval. Comment above `pf_emit_ofs_land`, src/gen/emit_dfa.c:8482-8484 at 987aaf1b2, quoted: "The bounded rows' fall-back landing at n-1 always moves (it runs only where `scan_position + 1 < n`) and rests on the same argument: no candidate in [scan_position, n-1), so q >= n-1." Same claim in K182 (known_issues.md:31): "no candidate in [scan_position, n-1)".
That is what the skip TESTS only for a 2-byte window. For a W-byte window the skip tests [scan_position, n-W] and never tests (n-W, n-1). Witness (RUN, SUBJECT artifact of `(?<![a-z])abc(?:dabc)*e`, stamp `run-pinned-bounded`, OFFSETS "0,1*,2"): `rx_ofsskip__body` has `while (pos + 2 < n)` ... `if (cand + 2 >= n) return n;`, so a candidate at n-2 is never tested, and the fall-back lands at n-1, past it.
So the fall-back is sound for a different reason than the one the text gives: every match word reads its window's W bytes in the subject, so no word starts in (n-W, n-1). That is the window builder's invariant, the same one the `subject_length - scan_position < minlen` guard right after the fall-back depends on. I found no counterexample: 14 shapes whose tail can be met at the end (`(?=c|$)`, `\b`, `\z`, `(?!a)`, `(?:_|$)`, optional tail bytes) all kept the window inside the consumed bytes (W=2 at minlen 2, W=3 only at minlen >= 3), and every subject of 7 bytes or fewer over {a,b,c,d,_} (97,655) gave 0 wrong on SUBJECT (famW below).
Fix: state the real premise: "the skip tests every q in [scan_position, n-W], and no match word starts in (n-W, n-1) because its window bytes lie in the subject; so q >= n-1". Make the same edit in the K182 row.

## PROBED-AND-HELD

Every number is BASE wrong / SUBJECT wrong against libpcre2 (the kit oracle). Each row is a BASE+SUBJECT compile pair. Total compiles: about 1,880 of the 2,000 cap. Matrix: 403 generated patterns + 117 hand patterns, two trees each, plus 79 find-all/near-end reruns.

**(a) The `-bounded` rows' fall-back at n-1 (claimed NOT A HOLE): HELD.**
- Ends of the subject: famA, 30 hand shapes `CTX L(?:S L)* T` with T in {c, $, \z, \b, (?=d|$), (?!a), nullable `(?:bXY)*`, a loop iteration shorter than L, c?$, (?:c|$), d?\b, \B, c\z, a length-1 alternative}.
  - Random pools (3,000 subjects, 1..22 bytes): 17 take offset-set/run-pinned-bounded. BASE is wrong on 10 of them (7..37 wrong each); SUBJECT 0.
  - Near-end pools: a merged-`s0` prefix (`XYZb`, `abc`, `abcd`, `AB_` ...) plus every suffix of 0..4 bytes (3,711..9,019 subjects). First match: BASE wrong on 2..324 per shape, SUBJECT 0. Find-all (`KIT_ALL=1`): identical counts, SUBJECT 0.
  - Several shapes do not take the rows at all: `$`/`\z` tails give `none`; a length-1 alternative gives first-class/byte-class.
- Exhaustive short subjects (famF, 12 shapes): every subject of 8 bytes or fewer over {X,b,c,Y} (87,380) and of 7 bytes or fewer over {a,b,c,d,_} (97,655). First match and find-all. BASE wrong up to 113 per shape, SUBJECT 0.
- REACH, from an instrumented copy of the SUBJECT artifact of `(?<!b)XY(?:bXY)*(?:c|$)` on the 87,380-subject pool:
  - 13,560 fall-backs taken from a transition-reached `s0`.
  - 3,472 of them straight after `XYb`, i.e. from the merged in-flight thread; 2,692 of those within 4 bytes of the end.
  - 599 candidate landings were kept (cand == scan_position).
  - 0 wrong answers in all of the above.
  - `(?<!b)XY(?:bXY)*\b`: 17,124 fall-backs and 858 keeps.
- Wider windows (famW, 14 shapes, OFFSETS "0,1*" or "0,1*,2", tails that can be met at the end): 97,655 subjects each, SUBJECT 0 (BASE up to 21). This is where SOUNDB-1's text issue was found.
- Context-dependent first bytes (famC, 8 shapes such as `\bab(?:cab)*d|\Bab` and `(?<!c)ab(?:cab)*d|(?<=c)ab_`): offset-set-bounded where taken, 0/0 on 3,000 subjects. The candidate test stays necessary for non-`s0` seeds.
- Nonzero start offsets, own driver plus pcre2_match at the same start (famS, 8 shapes, every start 0..len over 251 subjects each, 2,510..3,679 cases). BASE wrong 3..20 on 7 shapes, SUBJECT 0.
- Generated `CTX L(?:S L)<rep> T` with the same L in the loop (famG2, 400 patterns).
  - CTX from 14 options (\b, \B, (?<!b), (?<![a-z]), (?<=b), (?<!\w), (?<=\W), two stacked lookbehinds, \b(?<!c) ...), L from 12, S from 11, rep from {*,+,{0,2},*?,{1,3},*+,{2,,}}, T from 14.
  - Stamps: 186 offset-set-bounded, 76 run-pinned-bounded, 35 handoff, 26 first-memchr-bounded, 6 memchr-bounded, 1 byte-class-bounded, 70 none.
  - 2,500 subjects of 1..~27 bytes: BASE wrong on 13 patterns, SUBJECT 0.
  - Find-all on the 13 plus 37 random offset/run-pinned patterns: BASE 13, SUBJECT 0.
  - famG (260 patterns with a different L in the loop): BASE 2, SUBJECT 0.

**(b) Multi-byte / encoding axis: HELD, and the premise is structural.**
- Under `-e utf8`, every lookbehind whose class holds a multi-byte character, or that is longer than one character, compiles UNSEEDED. No `seed_state` table, plain `scan_position = cand;`, unbounded `offset-set`, so the K182 site is not on these machines. 18 shapes checked: (?<!é), (?<!©), (?<!\x{e9}) with a ©-separator (©/é share the A9 trail byte), (?<!éa), (?<![é-ë]), (?<!\W), (?<=[^é]), (?<![^b]), (?<![^\w]), (?<![\x80-\x{10ffff}]), (*UCP)(?<!\w) ...
  - 0/0 on 3,000 subjects each; find-all near-end on 10 of them (14,438 subjects): 0/0.
- (*UCP)\b compiles with no DFA prefilter (stamp none) and does not take the rows.
- SEEDED under utf8: only one-byte ASCII contexts (\b, \B, (?<!b), (?<![a-z]), (?<=\w)). These are exact on one byte because UTF-8 trail bytes are >= 0x80 and outside every ASCII class. 9 shapes with multi-byte L or separator: `\béa(?:céa)*d`, `\bXYé(?:_XYé)*c`, `(?<!b)éé(?:béé)*c`, `\bXé(?:_Xé)*c`, `(?<!b)€Z(?:b€Z)*c`, `(?<![a-z])éab(?:déab)*e`, `(?<=\w)ab(?:éab)*d`, `\Bab(?:éab)*d`, `(?<!b)XYZ(?:bXYZ)*c`.
  - All offset-set-bounded. BASE wrong 1..4 on 5 of them, SUBJECT 0 on 3,000 random subjects, on 14,438 near-end subjects, and under find-all.
- Two-byte lookbehinds without utf (`(?<=xy)ab(?:cab)*d`) are unseeded too (seed=0).

**(b') Handoff `> K` move (claimed GUARDED): HELD.**
- 28 shapes under `-fno-offset-skip`, plus 5 that take handoff by default.
- K read from the emitted `landmark_position - scan_position > K`: K=0 (16 shapes), K=1 (5), K=2 (2), K=3 (`(?<!b)[A-H]{0,3}YZ(?:b[A-H]{0,3}YZ)*c`).
- K<0 forward is declined by construction (`pf_emit_handoff` fails on a negative K). `(?<=xy)`/`(?<=b)` leading shapes give K=0 and are unseeded or seeded.
- 0/0 on 3,000..4,000 subjects each. The handoff text is not touched by the diff (BASE == SUBJECT).

**Witness lengths.** Minimum 1 byte; maximum 27 bytes (random pools) / 8 bytes (exhaustive) / 4 loop iterations.

## End
CRITIC COMPLETE
