# CRITIC modes: rstheory (r202)

## Findings

### MODES-1 (CONFIRMED; doc/design; effort S; blast: section 5.8's "3 do not" sentence and section 3.2's EN wording)
Section 5.8 (line ~415): the 3 EN-false machines with no in-bounds unsound restart (`(?<!a)a*(?<!ab)`,
`(?<!ab)(?:ab)*(?<!a)`, `(?<!a)a*(?<!bc)`, all lever/primed W=2) are said to be "EN is false through a continuation
longer than 7". FALSE. A witness search over `Machine.predicates`' own product walk (my `modes/enwit.py`, parent
pointers) finds the separating continuation is the EMPTY word on all three: at the configuration (s0,(1,1)) /
(s0,(2,2)) / (s0,(0,1)) the cell and s0 differ in the END accept bit at once. No length grows a witness: those
configurations are NOT reachable by any real scan: `modes/reach.py` over alphabet {a,b,c,x}, subjects <= 8, every f,
finds ZERO block points on all three machines (nothing-recorded s0 never occurs; the empty match records first).
EN as computed (`configs()`, "an over-approximation of the past") is therefore EN over a SUPERSET of section 3.2's
"configuration reachable by the scan"; it declines where the defined EN holds. Answer-safe (declines only), but the
note's explanation of the 3 (and the "EN false => unsound restart exists, maybe beyond 7" reading) is wrong; and the
growth probe below (N=8,9,10: 0 FRESH-UNSOUND on all three, only entry-skip rejects) agrees.
Repro: `RSBIN=<kit/bin> RSWORK=<scratch> python3 -I modes/enwit.py lever abc '(?<!a)a*(?<!ab)'` ->
`sep-continuation '' reachable-past None`; `python3 -I modes/reach.py lever abcx 8 <the 3>` -> `real block cfgs: []`.
Fix shape: say "EN as computed is over an over-approximated configuration set; these 3 fail it at an unreachable
configuration through the empty continuation", or make the walk exact (the defined EN).

### MODES-2 (CONFIRMED as a proof gap; doc/design; no answer disagreement found; effort S; blast: Thm 1(b)/Thm 4 proofs, 5.3's THEOREM verdict, every UTF-8 artifact)
Under `-e utf8` block points and landings fall INSIDE a character (the forward machine's unanchored loop is byte-level):
`modes/utfprobe.py` (tokens a,b,é,©,€,c; <= 4 tokens) finds 21-45 % of all block points mid-character on every seeded
and primed UTF-8 machine probed (e.g. `\bab(?:éab)*c`: 9,576 of 21,268; first `c3a9`, f=0, q=1). The proof of 1(b)
applies P0 to a search FROM L ("Out(init(L), L) = e(L)") and Lemma G to "the true search from q"; at a mid-character
q or L these are not libpcre2 quantities at all (PCRE2_ERROR_BADUTFOFFSET), and P0 is premised and gated (5.2) only at
search starts f, which are character boundaries. Likewise D7/Lemma D's "the empty-past world is just another
subject": v = s[q..n) starting with a continuation byte is an ILL-FORMED subject, so "each row's test is a pattern
fact valid for every subject" needs "including ill-formed ones". W is in BYTES (the instrument reads `before`:
`(?<!é)` W=2, `(?<!bé)` W=3, `(?<!a€)` W=4, `(?<=éé)` W=4); the note never says which unit.
So in UTF-8 the theorem is PROVED only at machine level with P0 extended to mid-character starts (an unstated
premise), and "the theorem's predictions are computed from libpcre2 quantities only" cannot hold there.
RUN (held at answer level): `modes/utfmodel.py 5 'a,b,é,©,€,c'` over 24 UTF patterns x 2 builds (primed W 2..4,
seeded, constant; 3 scalar-viewed + 1 no-scan gaps), every block point incl. mid-char, every landing in [q, t(q)],
FRESH read, ADMIT with the Dom bound taken from the emitted search of s[q:] (the machine's own empty-past world):
admit-UNSOUND 0 of 15,059,189 admitted instances (3,819,950 rejected); P0 gate 0 failures at boundaries.
Fix shape: state the encoding premise (W in code units; P0 and Dom over every byte position, ill-formed suffixes
included) in 1.1/D3/D7, and say the oracle-side THEOREM verdict is byte-encoding-only.

### MODES-3 (CONFIRMED as a lemma false outside the forward-scan forms; doc; effort S; blast: Lemma G, ADMIT's entry row)
Lemma G ("under D6, e(L) = e(q)") and the ADMIT row "the entry (handoff), FRESH: always ... e(f) = e(h) by Lemma G"
assume whether a match starts at p does not depend on the SEARCH START. `\G` breaks that (it asserts at f): a search
from h > f makes `\G` true at h. Today no forward-scan restart sees it: pcrec routes `\G` patterns to a per-start
anchored loop with a `rx_gstart_seed_state` cell at `start == search_from` (`(?:b|\G)\bab(?:cab)*d`, dflt: handoff
"1", no block points; 8 `\G` hazard patterns x 4 configs, alphabet {a,b,c,d,x}, N=6: 0 disagreements, find-all
included). The note never names this premise; the ADMIT entry row read literally admits a handoff on any machine.
Fix shape: add "the search start is not context (no `\G` in a forward-scan machine)" to D3/premise (i).

## PROBED-AND-HELD

Tools (all in `modes/`): `diff.py` = emitted C (kit/emit.sh; 4 configs: dflt/lever x check flags/`--default`) linked
with `drv.c` (every boundary f through `rx_search`, then the artifact's OWN find-all `rx_next` loop) vs `orc.c`
(libpcre2 10.46: first match per f; find-all = PCRE2 global iteration incl. the NOTEMPTY_ATSTART|ANCHORED retry);
control: oracle fed a different pattern -> MISMATCH (121 subjects). Model runs = a copy of rscheck/rsrun (alphabet
parametrised only) plus `utfmodel.py` (UTF-8). Budget used: ~330 patterns via rscheck, ~1,900 pcrec compiles total.

1. FIND-ALL: HELD. Structure: `rx_next` re-enters only through `rx_search(s, n, lo)` (a fresh search from a
   boundary, init(lo) on the true past: the "every f" the check already drives) and, on `RX_ITER_RETRY "retry"`
   artifacts, `rx__retry` (an anchored seeded DFA, no NEXT rows, no block point). No restart site is added.
   Differential incl. find-all: G2 shrunk witnesses N=9 (31 configs), section-4 originals with token alphabets
   (K182, F-4, B-1, B-7, B-8, D-2; 19 configs, <= 7-8 tokens), G1 random 80 x 2 default configs N=8 (160),
   empty-first/lazy hazard family `CTX (?:|a)|a??|(?:|ab) (?:ba)* T` 63 + 30 G1 x 2 at N=8 with the retry oracle
   (186): 0 disagreements. Min witness length reached: 9 bytes (abc), 7 tokens (originals).
2. UTF-8: answer-level HELD; proof gap MODES-2. Differential 24 UTF patterns x 4 configs, tokens {a,b,é,©,€,c}
   <= 6 tokens (<= 18 bytes): 79 OK, 0 disagreements; (*UCP) \b/\B hazards 6 x 4 (+space token, <= 5 tokens):
   0 disagreements (UCP machines are outside the model: "no forward scan"). Model: 0 admit-UNSOUND of 15,059,189.
3. Anchors/end views: HELD. 61 patterns (5 hazard bodies x `$`,`\z`,`\Z`,`(?m)$`,`(?m)^`,`^`,`\A`,`\G`,`(?m)\Z`,...
   plus 6 newline-context ones) x 4 configs over {a,b,c,\n} N=7: 224 OK, 0 disagreements; random hazard x end-anchor
   family 40 x 4 over {a,b,c,\n} N=8: 136 OK, 0. Restart rows ARE exercised (e.g. `\bab(?:cab)*$` check flags:
   offset-set-bounded on a seeded machine; `(?m)\bab(?:cab)*$` also at --default; `(?<=\n)a(?:\na)*b` handoff -1).
   NOTE (coverage, not a finding against the theory): the bounded check cannot see this mode at all: the same 35
   newline-free anchor patterns through rscheck give 27 "scalar-viewed form" gaps, 32 "no forward scan", 11 no-dfa,
   0 modelled; `^`/`\A`/`\G` compile to anchored or per-start forms with no block points. `\G`: MODES-3.
4. Wider windows / longer subjects: HELD. W>=3 family (221 patterns: `(?<!|<=xyz)L(?:S L)*T` + 5 longer windows;
   216 W=3, 4 W=4, 1 W=5 primed) at N=8: 672,103,169 instances, admit-UNSOUND 0, THM-MISS 0, composed gated wrong 0
   (ungated 2,330). All 5 EN-false W=3 machines have an unsound short move INSIDE bounds, min witness length 5
   (`(?<!abc)a(?:bca)*c` on `abcac`, q=2, L=3: the F-4 shape at W=3). G1 two-letter-lookbehind sample (60, 51 primed
   W=2 modelled) at N=9: 671,727,463 instances, admit-UNSOUND 0, THM-MISS 0, composed gated wrong 0. The 3 named
   EN-false machines at N=8, 9, 10: 0 FRESH-UNSOUND (MODES-1 says why: never). Emitted-C differential on 10 W>=3
   machines x 4 configs at N=10 (abc): 30 OK, 0 disagreements. Minimum witness length any disagreement needs: none
   found up to 10 (abc) / 18 bytes (UTF-8).

## End

CRITIC COMPLETE modes
