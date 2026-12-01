# Literature review: a graph form for the predicate language (lane predlit1, 2026-11-30)

Purpose: give the predicate-language graph form (the owner's six properties: P1 all literals convert into it; P2 preserves holes and other syntactic values; P3 notes `i` flag settings; P4 set up to perform intersections et al.; P5 converts back to text patterns; P6 converts forward to DFA/NFA forms) and its limits (state blowup, which match is reported, captures/labels through products, lookarounds at operand edges, case beyond ASCII, readable text) guidance from published work.

Method: every source's bibliographic facts were checked against a primary record (Crossref DOI record, arXiv API, publisher or proceedings page). Read depth is stated per source. Read text was fetched as data into separate directories and never executed. Searches used generic technical terms only. Keys follow REFERENCES.md: existing keys are reused, and new keys are proposed in Appendix A. Topic numbers follow the brief: 1 `&`/`~` and derivatives; 2 lookarounds; 3 leftmost-first vs set semantics; 4 captures through products; 5 case; 6 blowup bounds and mitigations; 7 automata back to text; 8 IRs; 9 anchors/`\b`; 10 backreferences.

Counts: 33 sources (6 read in full, 18 abstract+sections, 9 abstract only), plus one metadata-only companion ([Koz97], inside the [Pou15] row).

## Tracking table

| key | citation | DOI / URL | read | topics | one-line finding |
|---|---|---|---|---|---|
| [Var25a+] | Ian Erik Varatalu, Margus Veanes, Juhan-Peep Ernits, "RE#: High Performance Derivative-Based Regex Matching with Intersection, Complement, and Restricted Lookarounds", Proc. ACM Program. Lang. 9(POPL):1-32, 2025 | https://doi.org/10.1145/3704837 ; arXiv:2407.20479v1 | full | 1,2,3,6,9 | the only shipped engine with `&`, `~` and lookarounds together; leftmost-LONGEST, and the authors say backtracking (leftmost-first) semantics for `&`/`~` is unclear |
| [Mos23+] | Dan Moseley, Mario Nishio, Jose Perez Rodriguez, Olli Saarikivi, Stephen Toub, Margus Veanes, Tiki Wan, Eric Xu, "Derivative Based Nonbacktracking Real-World Regex Matching with Backtracking Semantics", Proc. ACM Program. Lang. 7(PLDI), Article 148, 2023 | https://doi.org/10.1145/3591262 ; read: https://www.microsoft.com/en-us/research/uploads/prod/2023/04/pldi23main-p249-final.pdf | abstract+sections (§1, §3.7, §4.1-4.3) | 2,3,9 | leftmost-FIRST via ordered (non-commutative) derivatives with "high-nullability" and pruning; anchors as location context; unrestricted lookarounds would lose input-linearity |
| [Owe09+] | Scott Owens, John Reppy, Aaron Turon, "Regular-expression derivatives re-examined", Journal of Functional Programming 19(2):173-190, 2009 | https://doi.org/10.1017/S0956796808007090 ; read: author copy https://www.ccs.neu.edu/home/turon/re-deriv.pdf | full | 1,5,6 | derivatives give DFAs directly for regexes with `&` and `~`; ACI similarity guarantees finitely many states; character-set "derivative classes" handle Unicode; DFAs usually minimal in practice |
| [Brz64] | Janusz A. Brzozowski, "Derivatives of Regular Expressions", Journal of the ACM 11(4):481-494, 1964 | https://doi.org/10.1145/321239.321249 | abstract only (bibliography from the Crossref DOI record; content as summarised in [Owe09+] §3-4 and [Var25a+]) | 1,6 | the original: derivatives handle any Boolean operator; finitely many dissimilar derivatives modulo ACI |
| [Car11+] | Pascal Caron, Jean-Marc Champarnaud, Ludovic Mignot, "Partial Derivatives of an Extended Regular Expression", LATA 2011, LNCS 6638, pp. 179-191, 2011 | https://doi.org/10.1007/978-3-642-21254-3_13 | abstract only (Crossref record + abstract via search; full text blocked by the publisher and by HAL's bot wall) | 1,6 | Antimirov partial derivatives extended to complement and intersection; the resulting automaton can be exponential (vs n+1 states for plain regexes) |
| [Sta21+] | Caleb Stanford, Margus Veanes, Nikolaj Bjørner, "Symbolic Boolean Derivatives for Efficiently Solving Extended Regular Expression Constraints", PLDI 2021, pp. 620-635 | https://doi.org/10.1145/3453483.3454066 ; read: extended version MSR-TR-2020-25 https://www.microsoft.com/en-us/research/wp-content/uploads/2020/08/MSR-TR-2020-25.pdf | abstract+sections (abstract, §1-2, §4.1) | 1,5,6 | derivatives of `&`/`~` over a symbolic (predicate) alphabet need if-then-else "transition regexes"; eager product/complement automata blow up, lazy derivative exploration avoids building unreachable states |
| [MM19] | Takayuki Miyazaki, Yasuhiko Minamide, "Derivatives of Regular Expressions with Lookahead", Journal of Information Processing 27:422-430, 2019 | https://doi.org/10.2197/ipsjjip.27.422 ; read: https://www.jstage.jst.go.jp/article/ipsjjip/27/0/27_422/_pdf | abstract+sections (abstract, §1, §3.6-3.7, §5) | 2,6 | lookahead (positive and negative) stays regular and DFA-compilable by derivatives; DFA size doubly exponential upper bound; any regex-with-lookahead = finite union of `r_i (?= s_i $)` |
| [Ber21+] | Martin Berglund, Brink van der Merwe, Steyn van Litsenborgh, "Regular Expressions with Lookahead", Journal of Universal Computer Science 27(4):324-340, 2021 | https://doi.org/10.3897/jucs.66330 ; read: https://lib.jucs.org/article/66330/download/pdf/ | abstract+sections (§1-2, §4 headings) | 2,6 | lookahead regex of length n -> Boolean (alternating) automaton with at most n+3 states; DFA bounds sharpened; DFA blowup for lookahead is double-exponential, versus non-elementary for `~` |
| [CT22] | Nariyoshi Chida, Tachio Terauchi, "On Lookaheads in Regular Expressions with Backreferences", FSCD 2022, LIPIcs 228, 15:1-15:18; journal version IEICE Trans. Inf. & Syst. E106-D(5):959-975, 2023 | https://doi.org/10.4230/LIPIcs.FSCD.2022.15 ; https://doi.org/10.1587/transinf.2022EDP7098 ; read: Dagstuhl PDF | abstract+sections (abstract, §1, §4 Theorems 5-9, Table 1) | 2,10 | backreferences alone: NOT closed under intersection or complement; backreferences + negative lookahead: closed under both, and emptiness becomes UNDECIDABLE |
| [Zhu24+] | Ekaterina Zhuchko, Margus Veanes, Gabriel Ebner, "Lean Formalization of Extended Regular Expression Matching with Lookarounds", CPP 2024 (13th ACM SIGPLAN Int. Conf. on Certified Programs and Proofs), pp. 118-131 | https://doi.org/10.1145/3636501.3636959 | abstract only (abstract via search; theorems as used and quoted in [Var25a+]) | 1,2 | machine-checked span semantics and derivative matcher for regexes with `&`, `~` and unrestricted lookarounds (POSIX); source of the negative-lookaround-as-complement identities |
| [Zhu25+] | Ekaterina Zhuchko, Hendrik Maarand, Margus Veanes, Gabriel Ebner, "Finiteness of Symbolic Derivatives in Lean", ITP 2025, LIPIcs 352, paper 16 | https://doi.org/10.4230/LIPIcs.ITP.2025.16 ; read: https://drops.dagstuhl.de/storage/00lipics/lipics-vol352-itp2025/html/LIPIcs.ITP.2025.16/LIPIcs.ITP.2025.16.html | abstract+sections (abstract, §1-2, §5.4, §6) | 1,2,3,6 | derivative state space is finite modulo associativity + DEDUPLICATION + idempotence of `/` — commutativity NOT needed — so DFA construction terminates for PCRE (ordered) semantics, also with `&`, `~` and lookarounds |
| [Var25b+] | Ian Erik Varatalu, Margus Veanes, Ekaterina Zhuchko, Juhan Ernits, "Regex Decision Procedures in Extended RE#", CAV 2025, LNCS, pp. 106-129 | https://doi.org/10.1007/978-3-031-98682-6_7 | abstract only (Crossref record) | 1,6 | ERE# with span semantics has a Lean-proved normal form closed under ALL Boolean operations; derivative-based emptiness/equivalence decision procedures, fastest on SMT regex benchmarks |
| [BP24] | Aurèle Barrière, Clément Pit-Claudel, "Linear Matching of JavaScript Regular Expressions", Proc. ACM Program. Lang. 8(PLDI):1336-1360 (Article 201), 2024 | https://doi.org/10.1145/3656431 ; arXiv:2311.17620v2 | abstract+sections (§1-3, §4.3-4.4) | 2,3,4 | lookarounds as per-position ORACLE tables computed by separate (reverse for lookahead) NFA/lazy-DFA passes; captureless lookbehind streamed alongside the main match; all linear in /r/·/s/ |
| [SS14] | Martin Sulzmann, Pippijn van Steenhoven, "A Flexible and Efficient ML Lexer Tool Based on Extended Regular Expression Submatching", Compiler Construction (CC 2014), LNCS 8409, pp. 174-191, 2014 | https://doi.org/10.1007/978-3-642-54807-9_10 ; read: copy at https://cflmark.nms.kcl.ac.uk/hg/lexing/raw-file/tip/Literature/lexing-via-extended-regex.pdf | abstract+sections (§1, §4.1-4.2) | 1,3,4 | the one prior design found that combines `&`, `~` and named submatches under a GREEDY LEFT-MOST policy: `~` cancels every capture beneath it; `&` composes the captures of both operands; duplicate states resolved keep-leftmost |
| [GN12] | Wouter Gelade, Frank Neven, "Succinctness of the Complement and Intersection of Regular Expressions", ACM Transactions on Computational Logic 13, pp. 1-19, 2012 (extended abstract STACS 2008, LIPIcs 1:325-336) | https://doi.org/10.1145/2071368.2071372 ; read: preprint https://www.cs.utexas.edu/~tocl/a/401neven.pdf | abstract+sections (abstract, §1, Table I discussion) | 6,7 | writing `~r` as a plain regex needs DOUBLE-exponential size (tight, 2^2^Ω(n)); `r1 & r2` needs exponential; `&` of arbitrarily many needs double-exponential; DFA->regex exponential even on a fixed alphabet |
| [GH14] | Hermann Gruber, Markus Holzer, "From Finite Automata to Regular Expressions and Back—A Summary on Descriptional Complexity", AFL 2014, EPTCS 151:25-48, 2014; journal version IJFCS 26(8):1009-1040, 2015 | https://doi.org/10.4204/EPTCS.151.2 ; https://doi.org/10.1142/S0129054115400110 ; read: arXiv:1405.5594 (EPTCS version) | abstract+sections (§1, §4 state elimination and orderings) | 6,7 | automaton->regex is exponential in the worst case (tight on fixed alphabets: O(1.588^n) binary upper bound vs 2^Ω(n) lower); state-elimination ORDER dominates output size; greedy Delgado-Morais ordering best in practice |
| [UTS18] | Mark Davis (ed.) et al., "Unicode Regular Expressions", Unicode Technical Standard #18, revision 25, 2025-01-16 | https://www.unicode.org/reports/tr18/tr18-25.html | abstract+sections (§1.5 RL1.5, §2.4 RL2.4, class complement and set operations) | 5 | caseless matching = matching under the simple case-folding EQUIVALENCE; literals expand to OR-sets of everything with the same simple fold; closing CLASSES under case is optional and must be declared; full (1:n) folding retracted as impractical for regex |
| [RShir] | Andrew Gallant et al., `regex-syntax` crate 0.8.12, documentation of `regex_syntax::hir`, `Hir`, `ClassUnicode` | https://docs.rs/regex-syntax/0.8.12/regex_syntax/hir/struct.Hir.html ; https://docs.rs/regex-syntax/0.8.12/regex_syntax/hir/struct.ClassUnicode.html | full (the three doc pages) | 5,7,8 | two-level IR: a faithful AST of the concrete syntax, then an HIR that "compiles away every flag" ((?i:A) -> [aA]), flattens classes, simplifies via smart constructors; HIR prints back to an equivalent pattern that "may look very different (and potentially not practically readable by a human)" |
| [Wan19+] | Xiang Wang, Yang Hong, Harry Chang, KyoungSoo Park, Geoff Langdale, Jiayu Hu, Heqing Zhu, "Hyperscan: A Fast Multi-pattern Regex Matcher for Modern CPUs", USENIX NSDI 2019 | https://www.usenix.org/system/files/nsdi19-wang-xiang.pdf | abstract+sections (§1-3 grep) | 6,8 | regex compiled to a Glushkov (position, epsilon-free) NFA GRAPH, then graph analysis (dominators, max-flow min-cut) decomposes it into literal strings and small FA components matched in a controlled order |
| [Ragel] | Adrian Thurston, "Ragel State Machine Compiler User Guide", Ragel 6.10, March 2017 | https://www.colm.net/files/ragel/ragel-guide-6.10.pdf | abstract+sections (§2.5.2-2.5.4, ch. 4) | 1,3,4,8 | an ahead-of-time compiler emitting C that has SHIPPED `&`, `-` and `--` (strong difference) for two decades: union, determinise, then revoke finality; nondeterminism resolved by named integer PRIORITIES on transitions, kept during determinisation |
| [BM17] | Martin Berglund, Brink van der Merwe, "On the Semantics of Regular Expression Parsing in the Wild", Theoretical Computer Science 2017 (conference version CIAA 2015, LNCS, https://doi.org/10.1007/978-3-319-22360-5_24) | https://doi.org/10.1016/j.tcs.2016.09.006 ; read: conference-version copy https://cflmark.nms.kcl.ac.uk/hg/lexing/raw-file/tip/Literature/regex-semantics.pdf | full (conference version) | 3,4 | PCRE/Java-style matching formalised as prioritized transducers (pTr): at most one accepting run per input; equivalence of regexes WITH capture semantics is decidable in 2^O(/R1/+/R2/) and PSPACE-hard |
| [Cam03+] | Cezar Câmpeanu, Kai Salomaa, Sheng Yu, "A Formal Study of Practical Regular Expressions", International Journal of Foundations of Computer Science 14(6):1007-1018, 2003 | https://doi.org/10.1142/S012905410300214X | abstract only (Crossref record) | 10 | backreference regexes ("extended regex") go beyond regular: pumping lemma, incomparable with context-free, properly inside context-sensitive |
| [Fre13] | Dominik D. Freydenberger, "Extended Regular Expressions: Succinctness and Decidability", Theory of Computing Systems 53(2):159-193, 2013 (online 2012); STACS 2011, LIPIcs 9:507-518 | https://doi.org/10.1007/s00224-012-9389-0 ; https://doi.org/10.4230/LIPIcs.STACS.2011.507 | abstract only (Dagstuhl abstract page) | 6,7,10 | with even ONE backreference variable: universality, equivalence, inclusion, regularity, cofiniteness all undecidable; no effective minimisation; size trade-off vs classical regexes not bounded by any recursive function |
| [BT22] | Angelo Borsotti, Ulya Trofimovich (arXiv metadata spells "Trafimovich"), "A closer look at TDFA", arXiv:2206.01398v4 (v1 2022-06-03; v4 2026-03-29) | https://arxiv.org/abs/2206.01398v4 | abstract+sections (abstract, §1-3 incl. Algorithm 3 commentary) | 3,4,6 | captures in a DFA: tags -> registers with copy/set operations on transitions; for LEFTMOST-GREEDY the DFA state carries an ORDER over NFA configurations (precedence vector), epsilon-closure by left-to-right DFS; no run-time overhead for the policy; DFA may be exponentially larger than the NFA |
| [Var23+] | Ian Erik Varatalu, Margus Veanes, Juhan-Peep Ernits, "Derivative Based Extended Regular Expression Matching Supporting Intersection, Complement and Lookarounds", arXiv:2309.14401v1, 2023 | https://arxiv.org/abs/2309.14401v1 | abstract only (arXiv API) | 1,2 | the precursor of [Var25a+]: with all four lookarounds plus `&`/`~`, the match semantics "corresponds to an effective Boolean algebra", which licenses Boolean rewrite rules |
| [RAdfa] | Andrew Gallant, `regex-automata` crate 0.4.19, documentation of `regex_automata::dfa` | https://docs.rs/regex-automata/0.4.19/regex_automata/dfa/index.html | full (module page) | 4,5,6,9 | the fully-compiled DFA engine refuses two features: capturing groups ("DFAs do not have the expressive power") and Unicode word boundaries ("would result in an explosion in the number of states"); compile is exponential worst case (`[01]*1[01]{N}` ~ 2^(N+2) states); Unicode classes are costly (`\w{50}`: ~1 s, ~15 MB) |
| [DV17] | Loris D'Antoni, Margus Veanes, "The Power of Symbolic Automata and Transducers", CAV 2017, LNCS 10426, pp. 47-67 | https://doi.org/10.1007/978-3-319-63387-9_3 ; read: https://www.microsoft.com/en-us/research/wp-content/uploads/2017/05/cav17tutorial.pdf | abstract+sections (§2.1-2.2, §4 applications) | 1,5,6 | automata whose edges carry PREDICATES over an effective Boolean algebra: determinise, intersect, complement, minimise all still work; flattening predicates to minterms can be exponential (≤ 2^(n log n) for a DFA of n states); Unicode predicates as BDDs over bit-vectors; alternating s-AFAs represent Boolean combinations succinctly |
| [Pou15] | Damien Pous, "Symbolic Algorithms for Language Equivalence and Kleene Algebra with Tests", POPL 2015, pp. 357-368 | https://doi.org/10.1145/2676726.2677007 ; read: arXiv:1407.3213v1 | abstract+sections (abstract, §1-2 grep, §4.1) | 6,8,9 | equivalence of automata over huge alphabets by exploring reachable PAIRS of states symbolically (BDD transition functions) with Hopcroft-Karp union-find "up to equivalence"; KAT expressions (regexes + Boolean tests) turned into symbolic automata via Brzozowski or Antimirov derivatives |
| [Saa19+] | Olli Saarikivi, Margus Veanes, Tiki Wan, Eric Xu, "Symbolic Regex Matcher", TACAS 2019, LNCS 11427, pp. 372-378 | https://doi.org/10.1007/978-3-030-17462-0_24 | abstract only (Crossref record; content as characterised in [Var25a+] §7 and [Mos23+] §1) | 1,3,8 | the predecessor of .NET NonBacktracking: symbolic derivatives, no anchors, neither POSIX nor PCRE match semantics; experimental intersection encoded via conditionals that clashed with conditional semantics and was never evaluated |
| [Cox10] | Russ Cox, "Regular Expression Matching in the Wild", web article, March 2010 | https://swtch.com/~rsc/regexp/regexp3.html | full (article) | 4,5,6,8,9,10 | RE2's IR keeps `(?i)` as a FLAG BIT on literals (expanding to `[Aa][Bb][Cc]` "was too memory-intensive"); classes as balanced trees of ranges; lazy DFA as a bounded cache (flush, then fall back to NFA); empty-width assertions `\A \b \B \z ^ $` supported, arbitrary lookaround and backreferences not; known PCRE divergence on empty iterations (`(a*)+` on "aaa": PCRE `$1` = "", RE2 `$1` = "aaa") |
| [FC04] | Alain Frisch, Luca Cardelli, "Greedy Regular Expression Matching", ICALP 2004, LNCS 3142, pp. 618-629 | https://doi.org/10.1007/978-3-540-27836-8_53 | abstract only (Crossref record confirms DOI suffix `_53` and pages; text not obtained — author copy 404) | 3 | (as recorded in the repository entry) greedy = first-match over alternation and star expansion, with the problematic empty-body star |
| [MC24] | Konstantinos Mamouras, Agnishom Chattopadhyay, "Efficient Matching of Regular Expressions with Lookaround Assertions", Proc. ACM Program. Lang. 8(POPL):2761-2791 (Article 92), 2024 | https://doi.org/10.1145/3632934 ; read: author draft https://kmamouras.github.io/papers/regex-lookaround-draft-POPL'24.pdf | abstract+sections (abstract, §1, §2 Defs 2 and 7, §5 match extraction, related work) | 2,3,6 | formal span semantics for unrestricted lookahead+lookbehind with equational laws; O(m·n) matching by evaluating lookarounds BOTTOM-UP into oracle tables consulted by "oracle-NFAs"; a whole-pattern DFA needs doubly-exponential size in the worst case; AFA simulation decides membership but cannot express a disambiguation policy |
| [PCRE2pattern] | Philip Hazel et al., `pcre2pattern` man page, PCRE2 documentation (current, "Last updated: 25 October 2025", mentions 10.47 features) | https://www.pcre.org/current/doc/html/pcre2pattern.html | abstract+sections (caseless matching, character classes, `\p` under caseless, backreferences) | 5,9,10 | PCRE's own caseless rules: a caseless NEGATED class excludes both cases (`(?i)[^aeiou]` does not match "A": widen, then complement); K/S are case-equivalent to U+212A / U+017F under UTF or UCP unless `(?r)`/CASELESS_RESTRICT; Turkish casing option; since 10.45 `\p{Lu}`, `\p{Ll}`, `\p{Lt}` act as `Lc` under `(?i)`; a backreference's caselessness is the flag AT THE BACKREFERENCE, not at the group |

Rows: 33

## Per-source notes

### [Var25a+] Varatalu, Veanes, Ernits — RE# (POPL 2025)
ROW | Ian Erik Varatalu, Margus Veanes, Juhan-Peep Ernits, "RE#: High Performance Derivative-Based Regex Matching with Intersection, Complement, and Restricted Lookarounds", Proc. ACM Program. Lang. 9(POPL):1-32, 2025 | https://doi.org/10.1145/3704837 ; arXiv:2407.20479v1 | full | 1,2,3,6,9 | the only shipped engine with `&`, `~` and lookarounds together; leftmost-LONGEST, and the authors say backtracking (leftmost-first) semantics for `&`/`~` is unclear
- Establishes: symbolic, location-based derivatives over ERE (classical + `&` + `~` + `\A`/`\z`), input-linear matching (two passes: reverse to find the leftmost start, forward for the maximal end). Grammar restricts lookarounds to the OUTER EDGES: `R ::= E | R&R | (?<=E)·R | R·(?=E)` with `E` lookaround-free; Theorem 1 (Lookaround Normal Form): every RE# regex equals `(?<=B)·E·(?=A)` with `A,B,E` lookaround-free; negative lookarounds become positive via complement: `(?!S) ≡ (?=~(S·_*)·\z)`; two lookaheads merge by intersection `(?=(A1·_*)&(A2·_*))`; `&` of edge-lookaround forms distributes to edge `&` core. Lookarounds INSIDE a match are expressed by intersection instead (`(?=.*[a-z])\w*` becomes `.*[a-z].*&\w*`).
- Semantics: leftmost-longest (POSIX), NOT PCRE. §7 verbatim: "It is unclear how to support extended Boolean operators in backtracking in the first place and what their intended semantics would be — this is primarily related to that | is non-commutative in the backtracking semantics", with the example that `(a|ab)(c|b)` and `(a|ab)c|(a|ab)b` differ in PCRE, so Boolean rewrite laws (distributivity) used by derivative simplifiers are INVALID under leftmost-first. Matches agreed with leftmost-greedy engines in 25 of 27 benchmarks.
- `\b`, `^`, `$` are defined as lookarounds (Table 2) and `\b` is compiled into DFA transitions. State space "can still grow exponentially with respect to the size of the regex in the worst case"; RE# offers an up-front full-DFA mode; no NFA fallback (suggests Antimirov derivatives for one). Captures: future work. Case-insensitivity handled by symbolic character predicates (minterms; usually K <= 64 minterms).
- GUIDANCE: (P4) the closest prior art for the graph form's algebra; its normal form is a ready answer to "lookarounds at operand edges" — edge lookarounds factor out of `&`, and negation of a lookaround is complement of a regex. (P6, all-DFA) feasible, with exponential worst case. (which-match limit) the owner's PCRE base departs from RE#: under leftmost-first, `&`/`~` have no settled semantics in prior art; the graph form must not apply Boolean/distributive rewrites to PCRE-preference operands. A design that evaluates `&`/`~` as language filters on a span chosen by something else (the owner's "B must match A's matched stretch whole") is consistent with RE#'s span semantics for `&` but differs on which span is reported.

### [Mos23+] Moseley et al. — .NET NonBacktracking (PLDI 2023) — existing key
ROW | Dan Moseley, Mario Nishio, Jose Perez Rodriguez, Olli Saarikivi, Stephen Toub, Margus Veanes, Tiki Wan, Eric Xu, "Derivative Based Nonbacktracking Real-World Regex Matching with Backtracking Semantics", Proc. ACM Program. Lang. 7(PLDI), Article 148, 2023 | https://doi.org/10.1145/3591262 ; read: https://www.microsoft.com/en-us/research/uploads/prod/2023/04/pldi23main-p249-final.pdf | abstract+sections (§1, §3.7, §4.1-4.3) | 2,3,9 | leftmost-FIRST via ordered (non-commutative) derivatives with "high-nullability" and pruning; anchors as location context; unrestricted lookarounds would lose input-linearity
- Establishes: a DFA-cacheable derivative matcher that reproduces PCRE/.NET backtracking match ENDS: alternation stays ordered (left alternative has priority), a "high-nullable" test (lazy loop with min 0, or the first alternative is empty) decides whether skipping a nullable prefix outranks continuing it, and pruning drops lower-priority branches once a higher one has accepted. Start is then found by a reverse pass. Anchors (`\A \z ^ $ \Z \a \b \B`) are evaluated from the "anchor context" (the characters either side of a location); classical laws like L(R·S)=L(R)·L(S) fail when anchors are present.
- §3.7: every anchor is definable as a lookaround (`\b ≡ (?<=\w)(?!\w)|(?<!\w)(?=\w)`), but "the downside of allowing unrestricted use of lookarounds would be that input-linear complexity of matching would not hold". The paper's example `a+?|a*` on "aa" (backtracking end 1; set-semantics earliest 0, latest 2) is a compact test of preference-vs-language.
- GUIDANCE: (P6 and which-match) the precedent for compiling PCRE preference into a DFA: states are ORDERED expressions, so the graph form must keep alternative order and greedy/lazy marks on every edge it hands to the DFA builder (P2/P4); collapsing `|` as a set (the RE# ACI rule) is sound only for operands whose preference does not matter (filters: the right operand of `&`, the body of `~`). (P4/P6 anchors) carry anchors as location predicates on 2-character context, not as characters.

### [Owe09+] Owens, Reppy, Turon — derivatives re-examined (JFP 2009)
ROW | Scott Owens, John Reppy, Aaron Turon, "Regular-expression derivatives re-examined", Journal of Functional Programming 19(2):173-190, 2009 | https://doi.org/10.1017/S0956796808007090 ; read: author copy https://www.ccs.neu.edu/home/turon/re-deriv.pdf | full | 1,5,6 | derivatives give DFAs directly for regexes with `&` and `~`; ACI similarity guarantees finitely many states; character-set "derivative classes" handle Unicode; DFAs usually minimal in practice
- Establishes: Brzozowski's construction (DFA states = regexes up to "similarity") extended with `&` (and) and `¬` (complement), the right canonicalisation table (Definition 4.1: ACI of `+` and `&`, `¬¬r≈r`, `∅&r≈∅`, `¬∅&r≈r`, ...), sorted subterms as the state key. Only the ACI rules are needed for termination, but the fuller set "yields the minimal machine in most cases" (17 lexers: minimal in 15, +4% and +39% in the others, always no larger than the McNaughton-Yamada positions method). Equivalence of regexes with intersection and complement is non-elementary (citing Aho et al. 1974), so exact state equality is replaced by the cheap similarity relation.
- Character sets: transitions are labelled by "derivative classes" (a partition of the alphabet computed by intersecting the classes of subterms), which makes Unicode-sized alphabets practical; regular VECTORS (one regex per lexer rule) handle several patterns in one DFA.
- GUIDANCE: (P4/P6) derivatives are the simplest known route from a syntax-keeping form to a DFA that handles `&` and `~` natively: no product construction, no NFA complement. A canonical, hash-consed term with sorted ACI operands is the state key. Caution: the ACI rules are LANGUAGE laws; under PCRE preference `+` is not commutative ([Mos23+], [Var25a+] §7), so they may be applied only to filter operands. (P5) the DFA states ARE regex text, which gives text-back for free on the derivative path.

### [Brz64] Brzozowski — derivatives (JACM 1964)
ROW | Janusz A. Brzozowski, "Derivatives of Regular Expressions", Journal of the ACM 11(4):481-494, 1964 | https://doi.org/10.1145/321239.321249 | abstract only (bibliography from the Crossref DOI record; content as summarised in [Owe09+] §3-4 and [Var25a+]) | 1,6 | the original: derivatives handle any Boolean operator; finitely many dissimilar derivatives modulo ACI
- Establishes (per [Owe09+]): the derivative of a regex by a symbol is a regex; any Boolean operator, including complement and intersection, has a derivative rule; the set of derivatives up to associativity, commutativity and idempotence of union is finite, so the construction yields a DFA. Not read in the original (paywalled).
- GUIDANCE: (P4) the theoretical licence for the graph form to carry `&` and `~` as first-class nodes all the way to DFA construction.

### [Car11+] Caron, Champarnaud, Mignot — partial derivatives with `&`/`~` (LATA 2011)
ROW | Pascal Caron, Jean-Marc Champarnaud, Ludovic Mignot, "Partial Derivatives of an Extended Regular Expression", LATA 2011, LNCS 6638, pp. 179-191, 2011 | https://doi.org/10.1007/978-3-642-21254-3_13 | abstract only (Crossref record + abstract via search; full text blocked by the publisher and by HAL's bot wall) | 1,6 | Antimirov partial derivatives extended to complement and intersection; the resulting automaton can be exponential (vs n+1 states for plain regexes)
- Establishes (abstract): partial derivatives (NFA-producing) generalise to `&` and `~`; for plain expressions Antimirov's automaton has at most n+1 states (n = symbol count), but for extended expressions the state count can be exponential (complement forces a subset-like construction inside the NFA). LNCS volume number 6638 from the LATA 2011 proceedings (unverified: the volume number is from memory of the series, not from a page read).
- GUIDANCE: (P6, state blowup) there is no cheap NFA for `~`: an NFA fallback that keeps `&` polynomial (product of operand NFAs) must determinise under every `~`. [Var25a+] names this generalised-Antimirov route as its intended NFA fallback.

### [Sta21+] Stanford, Veanes, Bjørner — symbolic Boolean derivatives (PLDI 2021)
ROW | Caleb Stanford, Margus Veanes, Nikolaj Bjørner, "Symbolic Boolean Derivatives for Efficiently Solving Extended Regular Expression Constraints", PLDI 2021, pp. 620-635 | https://doi.org/10.1145/3453483.3454066 ; read: extended version MSR-TR-2020-25 https://www.microsoft.com/en-us/research/wp-content/uploads/2020/08/MSR-TR-2020-25.pdf | abstract+sections (abstract, §1-2, §4.1) | 1,5,6 | derivatives of `&`/`~` over a symbolic (predicate) alphabet need if-then-else "transition regexes"; eager product/complement automata blow up, lazy derivative exploration avoids building unreachable states
- Establishes: a derivative is a function from characters to regexes, written as a "transition regex" with conditionals `if(φ, τ1, τ2)` over character predicates; complement and intersection distribute through the conditionals, so `~` and `&` stay symbolic without first splitting the alphabet into minterms (which "may be infeasible or prohibitively expensive (e.g. for Unicode)" and "may cause another exponential blowup"). Their motivating example `~(.*a.{100})` cannot be built eagerly as an automaton. Plain symbolic derivatives with respect to a predicate do not preserve the language of `~`-regexes (they over- or under-approximate), which is why the conditionals are needed.
- GUIDANCE: (P4/P5 on case) character classes in the graph form should be predicates (a Boolean algebra: intervals or BDD-like sets), and a derivative/product step should split them only as far as the operands demand. (state blowup) an ahead-of-time compiler cannot be lazy at run time, but can be lazy at COMPILE time: build only states reachable from the start, and decide `&`-emptiness (e.g. "A & B can never match") by exploration before full construction.

### [MM19] Miyazaki, Minamide — derivatives with lookahead (JIP 2019)
ROW | Takayuki Miyazaki, Yasuhiko Minamide, "Derivatives of Regular Expressions with Lookahead", Journal of Information Processing 27:422-430, 2019 | https://doi.org/10.2197/ipsjjip.27.422 ; read: https://www.jstage.jst.go.jp/article/ipsjjip/27/0/27_422/_pdf | abstract+sections (abstract, §1, §3.6-3.7, §5) | 2,6 | lookahead (positive and negative) stays regular and DFA-compilable by derivatives; DFA size doubly exponential upper bound; any regex-with-lookahead = finite union of `r_i (?= s_i $)`
- Establishes: semantics of a regex with lookahead is a set of PAIRS (matched part, rest of input), not a language; two left quotients give derivatives; finitely many derivatives up to an equivalence, hence a DFA over a doubled alphabet. Upper bound 2^(2^O(n)) states; they argue (and [Ber21+] confirms) double-exponential is essential. Corollary 3.18 "Backward Movement of Lookahead": every such regex equals a finite union `r0&(s0$) | ... | rn&(sn$)` — i.e. all lookaheads can be pushed to the END of the match.
- Semantics is set-based (no greedy/lazy preference) and lookbehind is not treated. Morihata (2012) gave the earlier Thompson-style construction (not read; Japanese).
- GUIDANCE: (P6, lookarounds at operand edges) lookaheads, even nested and negative, are regular and DFA-compilable, at a doubly-exponential worst case; the "push lookaheads to the end" normal form is the same shape as [Var25a+]'s LNF, so the graph form can normalise interior lookaheads into edge conditions plus intersection before determinisation. (which-match) the set semantics says nothing about which match PCRE would report.

### [Ber21+] Berglund, van der Merwe, van Litsenborgh — regular expressions with lookahead (JUCS 2021)
ROW | Martin Berglund, Brink van der Merwe, Steyn van Litsenborgh, "Regular Expressions with Lookahead", Journal of Universal Computer Science 27(4):324-340, 2021 | https://doi.org/10.3897/jucs.66330 ; read: https://lib.jucs.org/article/66330/download/pdf/ | abstract+sections (§1-2, §4 headings) | 2,6 | lookahead regex of length n -> Boolean (alternating) automaton with at most n+3 states; DFA bounds sharpened; DFA blowup for lookahead is double-exponential, versus non-elementary for `~`
- Establishes: translation of regexes with (nested, positive/negative) lookahead into alternating/Boolean automata with at most |r|+3 states (linear), then to DFA with fewer than 2^(2^n) states; improves [MM19]'s bounds. Notes (citing Stockmeyer and Meyer 1973) that regexes with intersection and COMPLEMENT have DFA size "not bounded from below by an elementary function" — lookahead alone is strictly cheaper than full complement. Semantics: lookahead languages (pairs), anchored-start matching; preference (greedy/POSIX) is acknowledged as required for submatching but not modelled. Claims no non-backtracking engine with lookahead was known to the authors (2021; superseded by [Var25a+], [BP24]).
- GUIDANCE: (P6, state blowup) a two-tier picture: lookahead costs at most double-exponential DFA size; nested `~` (complement of complement ...) costs a tower; the graph form should count nesting depth of `~` (and of negative lookaround, which is complement in disguise) as THE blowup predictor. Alternating/Boolean automata are a linear-size intermediate form that keeps `&`, `~` and lookahead without determinising; a candidate shape for the graph form's "set up to perform intersections" (P4).

### [CT22] Chida, Terauchi — lookaheads with backreferences (FSCD 2022; IEICE 2023)
ROW | Nariyoshi Chida, Tachio Terauchi, "On Lookaheads in Regular Expressions with Backreferences", FSCD 2022, LIPIcs 228, 15:1-15:18; journal version IEICE Trans. Inf. & Syst. E106-D(5):959-975, 2023 | https://doi.org/10.4230/LIPIcs.FSCD.2022.15 ; https://doi.org/10.1587/transinf.2022EDP7098 ; read: Dagstuhl PDF | abstract+sections (abstract, §1, §4 Theorems 5-9, Table 1) | 2,10 | backreferences alone: NOT closed under intersection or complement; backreferences + negative lookahead: closed under both, and emptiness becomes UNDECIDABLE
- Establishes: lookaheads keep plain regexes regular, but added to regexes with backreferences they increase expressive power. Table 1: languages of regex-with-backreferences (LB) are closed under union, concatenation, star, but NOT intersection or complement; with negative lookahead (LBLn) they are closed under all three, by the constructions `L(r1)∩L(r2) = L((?!(?!r1(?!.)))r2)` and complement `L((?!r1(?!.)).*)`, where the `(?!.)` forces "whole" matching. Theorem 9: emptiness of backreference regexes with lookahead is undecidable. Proposes memory automata with positive-lookahead memories (PLMFA).
- The `(?!.)` trick is the same problem the owner's `A & B` solves: a lookahead tests a PREFIX of the rest; "whole stretch" needs an explicit end mark.
- GUIDANCE: (limit: backreferences) once a backreference is present, `&` and `~` leave every decidable class: the graph form cannot promise emptiness/subsumption checks, DFA compilation, or text-back simplification for operands containing backreferences; such operands must be confined (e.g. evaluated only as a filter on a fixed span, which is decidable per input) or rejected. (P4) for regular operands, intersection and complement are already EXPRESSIBLE in PCRE text via lookahead plus an end mark, which gives P5 (text back) a fallback spelling when the operand span ends at the subject end.

### [Zhu24+] Zhuchko, Veanes, Ebner — Lean formalization of ERE matching with lookarounds (CPP 2024)
ROW | Ekaterina Zhuchko, Margus Veanes, Gabriel Ebner, "Lean Formalization of Extended Regular Expression Matching with Lookarounds", CPP 2024 (13th ACM SIGPLAN Int. Conf. on Certified Programs and Proofs), pp. 118-131 | https://doi.org/10.1145/3636501.3636959 | abstract only (abstract via search; theorems as used and quoted in [Var25a+]) | 1,2 | machine-checked span semantics and derivative matcher for regexes with `&`, `~` and unrestricted lookarounds (POSIX); source of the negative-lookaround-as-complement identities
- Establishes (abstract + [Var25a+]'s citations): an executable Lean 4 semantics of ERE≤ (classical + `&` + `~` + all four lookarounds) over spans, and a derivative-based matching algorithm proved correct against it; Theorem 5 gives `(?!S) ≡ (?=~(S·_*)·\z)` and `(?<!S) ≡ (?<=\A·~(_*·S))`. Used by RE# as its only test oracle.
- GUIDANCE: (P5/P6) an executable reference semantics for exactly the operator set the predicate language needs (minus PCRE preference); a model for how the Python spike could serve as the oracle for the C compilation path.

### [Zhu25+] Zhuchko, Maarand, Veanes, Ebner — finiteness of symbolic derivatives (ITP 2025)
ROW | Ekaterina Zhuchko, Hendrik Maarand, Margus Veanes, Gabriel Ebner, "Finiteness of Symbolic Derivatives in Lean", ITP 2025, LIPIcs 352, paper 16 | https://doi.org/10.4230/LIPIcs.ITP.2025.16 ; read: https://drops.dagstuhl.de/storage/00lipics/lipics-vol352-itp2025/html/LIPIcs.ITP.2025.16/LIPIcs.ITP.2025.16.html | abstract+sections (abstract, §1-2, §5.4, §6) | 1,2,3,6 | derivative state space is finite modulo associativity + DEDUPLICATION + idempotence of `|` — commutativity NOT needed — so DFA construction terminates for PCRE (ordered) semantics, also with `&`, `~` and lookarounds
- Establishes: Brzozowski's finiteness needed commutativity of union; PCRE's ordered `|` is noncommutative, so the .NET engine's termination was unproved. This paper proves finiteness quotienting only by associativity, deduplication (drop a later duplicate alternative) and idempotence ("ADI"), for location-based symbolic derivatives of regexes extended with lookarounds, intersection and negation. Lookarounds contribute through nullability checks that "spawn an automaton for the lookaround body"; finiteness of the GLOBAL space follows by induction on lookaround nesting height. Future work: size bounds "under various restrictions, such as disallowing intersection and/or complement".
- Caveat: the paper proves FINITENESS for the ordered algebra; it does not define what leftmost-first means for `&`/`~` operands (RE# switched to POSIX for that).
- GUIDANCE: (P6, which-match) the strongest available evidence that an ordered (preference-keeping) graph with `&`, `~` and lookarounds can be determinised at all: keep alternatives as ordered, duplicate-free lists; dedup-keep-first is the PCRE-safe canonicalisation. Unrestricted interior lookarounds mean nested automata (a DFA per lookaround body consulted at locations), which is the price of "evaluated where placed".

### [Var25b+] Varatalu, Veanes, Zhuchko, Ernits — decision procedures in extended RE# (CAV 2025)
ROW | Ian Erik Varatalu, Margus Veanes, Ekaterina Zhuchko, Juhan Ernits, "Regex Decision Procedures in Extended RE#", CAV 2025, LNCS, pp. 106-129 | https://doi.org/10.1007/978-3-031-98682-6_7 | abstract only (Crossref record) | 1,6 | ERE# with span semantics has a Lean-proved normal form closed under ALL Boolean operations; derivative-based emptiness/equivalence decision procedures, fastest on SMT regex benchmarks
- GUIDANCE: (P4) the decision procedures the graph form wants for diagnostics ("this `&` can never match", "this `~` filters nothing") exist for the span-semantics fragment; exploration-based (lazy) emptiness beats eager automata.

### [BP24] Barrière, Pit-Claudel — linear matching of JavaScript regexes (PLDI 2024) — existing key (venue now confirmed)
ROW | Aurèle Barrière, Clément Pit-Claudel, "Linear Matching of JavaScript Regular Expressions", Proc. ACM Program. Lang. 8(PLDI):1336-1360 (Article 201), 2024 | https://doi.org/10.1145/3656431 ; arXiv:2311.17620v2 | abstract+sections (§1-3, §4.3-4.4) | 2,3,4 | lookarounds as per-position ORACLE tables computed by separate (reverse for lookahead) NFA/lazy-DFA passes; captureless lookbehind streamed alongside the main match; all linear in |r|·|s|
- Establishes: JavaScript priority semantics (left branch first, greedy iterates most, lazy fewest, earliest start wins) is matched by a priority-ordered NFA simulation (Pike VM) with tags for captures [Lau00]. Lookarounds "have two roles: filtering matches and defining capture groups" and are handled separately: (1) for each lookaround, innermost first, one pass (reverse string for lookaheads, forward for lookbehinds) writes a boolean table "lookaround i holds at position p"; capture groups do not matter in this step, so "we can even use a Lazy DFA matcher"; (2) the main expression consults the table (CheckOracle); (3) captures inside lookarounds are reconstructed afterwards (needs JavaScript's capture-reset rule). Captureless lookbehinds need no table: a boolean per lookbehind updated as the main pass streams (applicable "to any regex language, not just JavaScript"). Corrects several earlier "linear" algorithms that were semantically wrong for JS's empty-iteration rules. Venue confirmed from the Crossref record (the repository entry marks it unverified).
- GUIDANCE: (lookarounds where placed, P6) a lookaround's truth at a position is INDEPENDENT of which match the main expression prefers, so a captureless lookaround is a language predicate on (position, string) and may be compiled to its own DFA and consulted as a boolean at the point it is written — the PCRE "evaluated where placed" rule and all-DFA are compatible. A span predicate (`&` on a matched stretch) is the two-position analogue: a table over (start, end) is quadratic, which is why products/derivatives are preferable for `&`.

### [SS14] Sulzmann, van Steenhoven — lexer with extended-regex submatching (CC 2014)
ROW | Martin Sulzmann, Pippijn van Steenhoven, "A Flexible and Efficient ML Lexer Tool Based on Extended Regular Expression Submatching", Compiler Construction (CC 2014), LNCS 8409, pp. 174-191, 2014 | https://doi.org/10.1007/978-3-642-54807-9_10 ; read: copy at https://cflmark.nms.kcl.ac.uk/hg/lexing/raw-file/tip/Literature/lexing-via-extended-regex.pdf | abstract+sections (§1, §4.1-4.2) | 1,3,4 | the one prior design found that combines `&`, `~` and named submatches under a GREEDY LEFT-MOST policy: `~` cancels every capture beneath it; `&` composes the captures of both operands; duplicate states resolved keep-leftmost
- Establishes: partial derivatives (after [Car11+]) over regexes with negation, intersection and submatch annotations `x : r`, building a submatch NFA whose transitions carry "matching functions". Rules: "Operation ¬ effectively cancels any submatchings which arise below negation ... we can not give any well-defined meaning to these submatchings" (example `x : ¬(y : a*)`); "Operation ∩ combines conjunctive clauses which requires us to build the composition of the associated matching functions" (captures from BOTH operands of `&` survive); ambiguity resolved by "giving preference to states which are to the left in the order as generated by the partial derivative operation", i.e. greedy left-most for submatches, while the lexer as a whole picks the longest lexeme. Notes that negation needs a DFA first (costly) and intersection a product automaton, and that Thompson-based tools (RE2) do not support them. (LNCS volume 8409: unverified, from memory of the CC 2014 proceedings; the DOI record confirms CC 2014 and pages.)
- GUIDANCE: (labels through products, P2/P4) direct prior art for two owner rulings: `~` is filter-only (no labels can be read from under it), and labels from both sides of `&` are meaningful because both operands matched the same stretch. The which-match rule it uses (preference order of derivative generation) is one concrete, implemented answer to "which parse inside `A & B`": each operand's own leftmost-greedy parse of the SAME span.

### [GN12] Gelade, Neven — succinctness of complement and intersection (ACM TOCL 2012; STACS 2008)
ROW | Wouter Gelade, Frank Neven, "Succinctness of the Complement and Intersection of Regular Expressions", ACM Transactions on Computational Logic 13, pp. 1-19, 2012 (extended abstract STACS 2008, LIPIcs 1:325-336) | https://doi.org/10.1145/2071368.2071372 ; read: preprint https://www.cs.utexas.edu/~tocl/a/401neven.pdf | abstract+sections (abstract, §1, Table I discussion) | 6,7 | writing `~r` as a plain regex needs DOUBLE-exponential size (tight, 2^2^Ω(n)); `r1 & r2` needs exponential; `&` of arbitrarily many needs double-exponential; DFA->regex exponential even on a fixed alphabet
- Establishes: lower bounds matching the naive algorithms (regex -> NFA -> DFA -> complement -> regex; product for `&`): complement 2^(2^Ω(n)) (tight); intersection of a FIXED number of regexes exponential, of an ARBITRARY number double-exponential; DFA-to-regex exponential even for a binary alphabet (generalising Ehrenfeucht-Zeiger). Complement is polynomial for one-unambiguous (deterministic) regexes, intersection bounds still hold. Background it surveys: non-emptiness/equivalence of RE(∩,¬) are non-elementary (Stockmeyer-Meyer 1973); for RE(∩) inequivalence is EXPSPACE-complete and non-emptiness PSPACE-complete (Fürer 1980; Hunt 1973; Kozen 1977).
- GUIDANCE: (P5, readable text) converting a `&`/`~` node back to PLAIN regex text is provably infeasible in general (double-exponential for `~`): property 5 should print `&`/`~` nodes as themselves (or as the PCRE-lookahead spellings of [CT22]) rather than eliminate them; elimination-to-plain-regex is a best-effort feature for small cases. (state blowup) checking "`A & B` is empty" (a natural diagnostic) is PSPACE-hard in general, non-elementary with `~`; budgets and give-up rules are required.

### [GH14] Gruber, Holzer — automata to regexes and back, survey (AFL 2014 / IJFCS 2015)
ROW | Hermann Gruber, Markus Holzer, "From Finite Automata to Regular Expressions and Back—A Summary on Descriptional Complexity", AFL 2014, EPTCS 151:25-48, 2014; journal version IJFCS 26(8):1009-1040, 2015 | https://doi.org/10.4204/EPTCS.151.2 ; https://doi.org/10.1142/S0129054115400110 ; read: arXiv:1405.5594 (EPTCS version) | abstract+sections (§1, §4 state elimination and orderings) | 6,7 | automaton->regex is exponential in the worst case (tight on fixed alphabets: O(1.588^n) binary upper bound vs 2^Ω(n) lower); state-elimination ORDER dominates output size; greedy Delgado-Morais ordering best in practice
- Establishes: almost all automaton-to-regex methods are variants of state elimination; the elimination ordering can change output size drastically. Heuristics surveyed: eliminate high-traffic states last (1960); greedy "in-arcs × out-arcs" measure recomputed after each step (Vaucanson); Delgado-Morais weight that also counts expression lengths ("performs best in most cases" on random DFAs); cycle counting; bridge states (Han-Wood) for concatenation structure, though random DFAs rarely have them. Upper bounds come from eliminating independent sets; lower bounds (Gruber-Holzer 2008, Gelade-Neven) are exponential even for binary alphabets.
- GUIDANCE: (P5) text-back by elimination from an automaton is a heuristic art with exponential worst cases; the graph form's choice to KEEP syntax (P2) is what makes P5 cheap: print the retained syntax, and use elimination (Delgado-Morais greedy order, with bridge-state splitting for concatenations) only for nodes the algebra has synthesised (products, complements), with a size cap and a fallback to printing the operator.

### [UTS18] Unicode Technical Standard #18, Unicode Regular Expressions (revision 25)
ROW | Mark Davis (ed.) et al., "Unicode Regular Expressions", Unicode Technical Standard #18, revision 25, 2025-01-16 | https://www.unicode.org/reports/tr18/tr18-25.html | abstract+sections (§1.5 RL1.5, §2.4 RL2.4, class complement and set operations) | 5 | caseless matching = matching under the simple case-folding EQUIVALENCE; literals expand to OR-sets of everything with the same simple fold; closing CLASSES under case is optional and must be declared; full (1:n) folding retracted as impractical for regex
- Establishes: RL1.5 requires at least simple, default Unicode case-insensitive matching and that the implementation "specify which properties are closed and which are not". Literals are "logically expanded into a sequence of OR expressions" listing all characters with the same simple case folding (`/Dåb/` -> `(?:d|D)(?:å|Å|\u{212B})(?:b|B)`, the Angstrom sign included); back-references are subject to the same expansion; closing a character class under case "means including characters not in the set" (case-closure of `[A-E]` adds `a-e`) and is optional ("Conformant implementations can choose whether and how to apply condition #2"). Full case folding (`ß` vs `SS`, 1:n) was RETRACTED from RL2.4: "it is quite difficult to match under code point equivalences that are not 1:1". `[^...]` is code-point complement; class-level intersection `&&` and difference `--` are defined for classes.
- GUIDANCE: (P3, case beyond ASCII) the "open letter edge" of the owner's ruling corresponds to UTS18's literal expansion: an edge labelled by a character widens to its simple-fold equivalence class; whether a CLASS edge widens is a declared choice. Recording the flag on the edge (P3) rather than baking the expansion (as [RShir] does) keeps the choice visible. Interaction with complement (this review's analysis, not stated by the source): case-closure does not commute with complement — `closure(¬S)` is generally larger than `¬closure(S)` — so the graph form must fix WHEN widening happens relative to `[^...]` and `~` (widen the operand, then complement, is the PCRE-class order; `~` over a widened body is a different language). Full folding (multi-character) cannot be an edge label; it is out of a 1:1 DFA alphabet.

### [RShir] Rust `regex-syntax` 0.8.12 — `hir` module, `Hir` and `ClassUnicode` documentation (software documentation)
ROW | Andrew Gallant et al., `regex-syntax` crate 0.8.12, documentation of `regex_syntax::hir`, `Hir`, `ClassUnicode` | https://docs.rs/regex-syntax/0.8.12/regex_syntax/hir/struct.Hir.html ; https://docs.rs/regex-syntax/0.8.12/regex_syntax/hir/struct.ClassUnicode.html | full (the three doc pages) | 5,7,8 | two-level IR: a faithful AST of the concrete syntax, then an HIR that "compiles away every flag" ((?i:A) -> [aA]), flattens classes, simplifies via smart constructors; HIR prints back to an equivalent pattern that "may look very different (and potentially not practically readable by a human)"
- Establishes: the production Rust engine deliberately keeps TWO representations: an `Ast` "that faithfully represents its concrete syntax" (for error reporting) and an `Hir` for analysis, in which flags are gone (case folding applied by `ClassUnicode::case_fold_simple`, Unicode simple mapping), classes are flattened to sorted range sets with `union`/`intersect`/`difference`/`negate`, and smart constructors enforce invariants and simplify (`a{0}` becomes empty; fail is an empty class). `Hir`'s Display prints an equivalent pattern but not the original.
- GUIDANCE: (P2/P3/P5 vs P4/P6) the owner's single graph form asks for both of Rust's levels at once: keeping holes, flags and syntax (P2, P3, P5) is the AST's job; algebra and DFA-readiness (P4, P6) is the HIR's. Prior art separates them; a single form needs either nodes that carry both (syntax annotations on semantic nodes) or a lowering step inside the form. Rust's evidence: once flags are compiled away, text-back is equivalent but unreadable.

### [Wan19+] Wang et al. — Hyperscan (NSDI 2019) — existing key
ROW | Xiang Wang, Yang Hong, Harry Chang, KyoungSoo Park, Geoff Langdale, Jiayu Hu, Heqing Zhu, "Hyperscan: A Fast Multi-pattern Regex Matcher for Modern CPUs", USENIX NSDI 2019 | https://www.usenix.org/system/files/nsdi19-wang-xiang.pdf | abstract+sections (§1-3 grep) | 6,8 | regex compiled to a Glushkov (position, epsilon-free) NFA GRAPH, then graph analysis (dominators, max-flow min-cut) decomposes it into literal strings and small FA components matched in a controlled order
- Establishes: the Glushkov NFA (one state per character position of the pattern, no epsilon edges) is the IR; "regex decomposition" finds strings that must occur (dominator paths / min-cut edge sets) and splits the graph into string and FA components, so components are small enough to become DFAs. Reports every match end (no leftmost-first); no lookarounds or backreferences in the graph.
- GUIDANCE: (P1/P2, P6) a position (Glushkov) graph keeps a one-to-one link between graph nodes and pattern characters, which is what P2 (holes, syntax) and P5 (text back) need, and is epsilon-free, which simplifies products for `&` (the product of two Glushkov automata is again epsilon-free). Graph algorithms (dominators, cuts) on such a form are proven at industrial scale for decomposition and literal extraction.

### [Ragel] Thurston — Ragel State Machine Compiler User Guide, version 6.10 (software documentation) — existing key
ROW | Adrian Thurston, "Ragel State Machine Compiler User Guide", Ragel 6.10, March 2017 | https://www.colm.net/files/ragel/ragel-guide-6.10.pdf | abstract+sections (§2.5.2-2.5.4, ch. 4) | 1,3,4,8 | an ahead-of-time compiler emitting C that has SHIPPED `&`, `-` and `--` (strong difference) for two decades: union, determinise, then revoke finality; nondeterminism resolved by named integer PRIORITIES on transitions, kept during determinisation
- Establishes: Intersection: "a union is performed on the two machines. After the result has been made deterministic, any final state that is not a combination of final states from both machines has its final state status revoked", then dead paths are pruned. Difference `A - B` revokes any final state involving a final of B. Strong difference `A -- B`: strings of A that do not contain any string of B as a substring (= `A & ~(_* B _*)`), e.g. `any* -- crlf`. Ragel has no matching run-time, only a state machine executing actions, so ambiguity matters for ACTIONS (captures-like side effects): "Priorities are integer values embedded into transitions. When the determinization process is combining transitions that have different priorities, the transition with the higher priority is preserved". The author concedes priority embeddings "can be very confusing" and wraps them in guarded operators (`:>>` finish-guarded concatenation, `<:` left-guarded, `**` longest-match star).
- GUIDANCE: (P4, P6) direct precedent that an AOT C generator can offer `&`/`-` over determinised machines; the construction is subset construction over the union with an accepting-set rule (accept iff both / iff A-not-B), which generalises to any Boolean combination. (which-match, labels) Ragel's lesson is that preference cannot be bolted onto set operations as free-floating priorities without confusing users; PCRE's preference is a better-defined source (order of alternatives, greedy/lazy) and the graph form should carry it as Ragel carries priorities: on transitions, surviving determinisation.

### [BM17] Berglund, van der Merwe — semantics of regex parsing in the wild (TCS 2017; CIAA 2015) — existing key, now READ (conference version)
ROW | Martin Berglund, Brink van der Merwe, "On the Semantics of Regular Expression Parsing in the Wild", Theoretical Computer Science 2017 (conference version CIAA 2015, LNCS, https://doi.org/10.1007/978-3-319-22360-5_24) | https://doi.org/10.1016/j.tcs.2016.09.006 ; read: conference-version copy https://cflmark.nms.kcl.ac.uk/hg/lexing/raw-file/tip/Literature/regex-semantics.pdf | full (conference version) | 3,4 | PCRE/Java-style matching formalised as prioritized transducers (pTr): at most one accepting run per input; equivalence of regexes WITH capture semantics is decidable in 2^O(|R1|+|R2|) and PSPACE-hard
- Establishes: pNFA = deterministic character transitions plus ordered (prioritized) epsilon choices, so "there is at most one accepting run for an input string"; adding output gives pTr whose output marks capture brackets; a Java-faithful regex-to-pTr construction (Thompson-like, with Java's duplicate-epsilon rule). §5: since pTr are functional transducers, two regexes are equivalent AS MATCHERS (same captures for every input) decidably in time 2^O(|R1|+|R2|), at least PSPACE-hard. Future work names pruning operators (atomic groups, cut [Ber13+]) as unanalysed.
- GUIDANCE: (which-match, P4) a precise yardstick: "same language" is the wrong correctness notion for rewrites of PCRE-preference regexes; "same prioritized transducer" is the right one and it is decidable (exponential). The graph form's algebraic rewrites on preference-carrying parts can be validated (in the Python spike, on small patterns) by pTr equivalence rather than language equivalence. Ordered epsilon choice is the minimal extra structure an NFA needs to carry PCRE preference.

### [Cam03+] Câmpeanu, Salomaa, Yu — a formal study of practical regular expressions (IJFCS 2003)
ROW | Cezar Câmpeanu, Kai Salomaa, Sheng Yu, "A Formal Study of Practical Regular Expressions", International Journal of Foundations of Computer Science 14(6):1007-1018, 2003 | https://doi.org/10.1142/S012905410300214X | abstract only (Crossref record) | 10 | backreference regexes ("extended regex") go beyond regular: pumping lemma, incomparable with context-free, properly inside context-sensitive
- Establishes (abstract): the formal distinction between regex (regular) and extended regex with backreferences (not regular); a pumping lemma for the latter; their languages are incomparable with CFLs. Cited by [CT22] Table 1 as the source that backreference languages are not closed under intersection or complement.
- GUIDANCE: (limit: backreferences) no automaton of any of P6's kinds (DFA/NFA) represents a backreference; the graph form needs a non-automaton node kind for it, matched by search, never by product.

### [Fre13] Freydenberger — extended regular expressions: succinctness and decidability (TOCS 2013; STACS 2011)
ROW | Dominik D. Freydenberger, "Extended Regular Expressions: Succinctness and Decidability", Theory of Computing Systems 53(2):159-193, 2013 (online 2012); STACS 2011, LIPIcs 9:507-518 | https://doi.org/10.1007/s00224-012-9389-0 ; https://doi.org/10.4230/LIPIcs.STACS.2011.507 | abstract only (Dagstuhl abstract page) | 6,7,10 | with even ONE backreference variable: universality, equivalence, inclusion, regularity, cofiniteness all undecidable; no effective minimisation; size trade-off vs classical regexes not bounded by any recursive function
- GUIDANCE: (limit: backreferences; P5) any simplifier, subsumption check or text-back optimiser in the graph form must treat a backreference-containing subgraph as opaque: equivalence of the rewritten text with the original is undecidable even with a single variable. Combined with [CT22] (backreference + negative lookahead = closed under `&`/`~`, undecidable emptiness), `&`/`~` around backreferences should be either rejected or evaluated only as per-input filters.

### [BT22] Borsotti, Trofimovich — a closer look at TDFA (arXiv 2022, v4 2026) — existing key; and [Tro19], [Lau00] (existing keys)
ROW | Angelo Borsotti, Ulya Trofimovich (arXiv metadata spells "Trafimovich"), "A closer look at TDFA", arXiv:2206.01398v4 (v1 2022-06-03; v4 2026-03-29) | https://arxiv.org/abs/2206.01398v4 | abstract+sections (abstract, §1-3 incl. Algorithm 3 commentary) | 3,4,6 | captures in a DFA: tags -> registers with copy/set operations on transitions; for LEFTMOST-GREEDY the DFA state carries an ORDER over NFA configurations (precedence vector), epsilon-closure by left-to-right DFS; no run-time overhead for the policy; DFA may be exponentially larger than the NFA
- Establishes: TDFA = DFA + registers + register operations on transitions; the number of registers depends on pattern structure and tag density, not input. "TDFA can work with both policies [leftmost-greedy and POSIX], and there is no runtime overhead"; for leftmost-greedy, "precedence information is an order on configurations, represented ... as a vector of TNFA states" and the closure "performs depth-first search following transitions from left to right". Ahead-of-time and just-in-time determinisation variants; one-symbol lookahead (TDFA(1), [Tro19]) cuts registers and operations. Determinisation "may be exponentially larger than the NFA". [Tro19] abstract (re-read today via the arXiv API) confirms leftmost-greedy and POSIX disambiguation both supported in re2c. [Lau00] not re-read.
- GUIDANCE: (labels through products, P6) the established route to labels in an all-DFA compiler: carry labels as TAGS on graph edges (P2 keeps them), determinise to TDFA with ordered configurations. For `A & B`, a product of two tagged NFAs is a tagged NFA whose tags are the union; the open design point (not settled in this literature) is the precedence order on PAIRS of configurations — the natural choice is A's order, with B's order breaking ties among B's own parses of the same span, which matches [SS14]'s left-first preference.

### [Var23+] Varatalu, Veanes, Ernits — derivative-based ERE matching with `&`, `~`, lookarounds (arXiv 2023)
ROW | Ian Erik Varatalu, Margus Veanes, Juhan-Peep Ernits, "Derivative Based Extended Regular Expression Matching Supporting Intersection, Complement and Lookarounds", arXiv:2309.14401v1, 2023 | https://arxiv.org/abs/2309.14401v1 | abstract only (arXiv API) | 1,2 | the precursor of [Var25a+]: with all four lookarounds plus `&`/`~`, the match semantics "corresponds to an effective Boolean algebra", which licenses Boolean rewrite rules
- GUIDANCE: (P4) the algebraic payoff of SET (span) semantics: Boolean laws hold and can drive optimisation. Under PCRE preference they hold only where preference is irrelevant (see [Var25a+] §7, [Mos23+]).

### [RAdfa] Rust `regex-automata` 0.4.19 — `dfa` module documentation (software documentation)
ROW | Andrew Gallant, `regex-automata` crate 0.4.19, documentation of `regex_automata::dfa` | https://docs.rs/regex-automata/0.4.19/regex_automata/dfa/index.html | full (module page) | 4,5,6,9 | the fully-compiled DFA engine refuses two features: capturing groups ("DFAs do not have the expressive power") and Unicode word boundaries ("would result in an explosion in the number of states"); compile is exponential worst case (`[01]*1[01]{N}` ~ 2^(N+2) states); Unicode classes are costly (`\w{50}`: ~1 s, ~15 MB)
- Establishes: an all-DFA engine in production with ahead-of-time serialisation (DFAs embedded in binaries) and its stated limits: no captures; ASCII `\b` only, or a heuristic Unicode `\b` that gives up on any non-ASCII byte; "There are no plans to lift either of these limitations"; byte-level DFAs over UTF-8 make large Unicode classes expensive. Same limits for the lazy DFA.
- GUIDANCE: (P6 all-DFA; anchors; case beyond ASCII) the owner's all-DFA goal meets two documented walls in the closest production analogue: captures need TDFA ([BT22]) or a second engine, and Unicode `\b` cannot be a one-byte look-behind flag in a byte DFA. Case-widened Unicode classes multiply the byte-level cost; the graph form should keep classes as code-point predicates ([Sta21+], [UTS18]) and leave UTF-8 expansion to the last step.

### [DV17] D'Antoni, Veanes — the power of symbolic automata and transducers (CAV 2017 invited tutorial)
ROW | Loris D'Antoni, Margus Veanes, "The Power of Symbolic Automata and Transducers", CAV 2017, LNCS 10426, pp. 47-67 | https://doi.org/10.1007/978-3-319-63387-9_3 ; read: https://www.microsoft.com/en-us/research/wp-content/uploads/2017/05/cav17tutorial.pdf | abstract+sections (§2.1-2.2, §4 applications) | 1,5,6 | automata whose edges carry PREDICATES over an effective Boolean algebra: determinise, intersect, complement, minimise all still work; flattening predicates to minterms can be exponential (≤ 2^(n log n) for a DFA of n states); Unicode predicates as BDDs over bit-vectors; alternating s-AFAs represent Boolean combinations succinctly
- Establishes: "effective Boolean algebra" = predicates with `∨ ∧ ¬` and decidable satisfiability; s-FAs are determinisable, closed under intersection (product with conjoined guards) and complement (complete, then swap finals); minimisation algorithms exist. Minterms (the coarsest partition of the alphabet that all guards respect) give an equivalent classical automaton but "computing the set Minterms(M) is an expensive procedure that generate[s] exponentially many predicates" (Theorem 4 bounds). Repeated conjunctions/complements grow predicate size. "s-FAs may generate very large number of states" under many Boolean operations; alternating s-AFAs succinctly represent Boolean combinations and suit equivalence checking.
- GUIDANCE: (P5 case, P4) edges in the graph form should be labelled with predicates (sets of code points as interval lists or BDDs), not characters; case-widening is a predicate operation (union with the fold class), which keeps `(?i)` cheap and exact beyond ASCII; minterm splitting should be done once, per product/derivative step, over only the predicates in play ([Owe09+]'s derivative classes are the same idea). (state blowup) for Boolean combinations an alternating (AND/OR) intermediate is the succinct form; determinise late.

### [Pou15] Pous — symbolic algorithms for language equivalence and KAT (POPL 2015); with [Koz97] Kozen — Kleene algebra with tests (TOPLAS 1997)
ROW | Damien Pous, "Symbolic Algorithms for Language Equivalence and Kleene Algebra with Tests", POPL 2015, pp. 357-368 | https://doi.org/10.1145/2676726.2677007 ; read: arXiv:1407.3213v1 | abstract+sections (abstract, §1-2 grep, §4.1) | 6,8,9 | equivalence of automata over huge alphabets by exploring reachable PAIRS of states symbolically (BDD transition functions) with Hopcroft-Karp union-find "up to equivalence"; KAT expressions (regexes + Boolean tests) turned into symbolic automata via Brzozowski or Antimirov derivatives
- Establishes: language equivalence checked on the fly, never building full DFAs: compute a bisimulation over reachable pairs, prune with a disjoint-sets forest (pairs already known equivalent up to the relation are skipped); transitions as multi-terminal BDDs avoid alphabet enumeration. Kleene algebra with tests (Kozen, "Kleene algebra with tests", ACM TOPLAS 19(3):427-443, 1997, https://doi.org/10.1145/256167.256195 — metadata only, not read; described here as Pous describes it) adds Boolean "tests" to regular expressions and is "decidable by reduction to language equivalence of automata on guarded strings", whose alphabets are exponential in the number of primitive tests.
- GUIDANCE: (P4, P5 validation; anchors) KAT is the algebraic home of zero-width tests: anchors, `\b` and captureless lookarounds are tests in KAT's sense (Boolean conditions at a position), so the graph form can treat them as test-labelled edges with their own Boolean algebra. For the spike: on-the-fly bisimulation with union-find is the cheap way to check that a rewrite (or a text-back round trip, P5) preserves the language, without materialising either DFA.

### [Saa19+] Saarikivi, Veanes, Wan, Xu — Symbolic Regex Matcher (TACAS 2019)
ROW | Olli Saarikivi, Margus Veanes, Tiki Wan, Eric Xu, "Symbolic Regex Matcher", TACAS 2019, LNCS 11427, pp. 372-378 | https://doi.org/10.1007/978-3-030-17462-0_24 | abstract only (Crossref record; content as characterised in [Var25a+] §7 and [Mos23+] §1) | 1,3,8 | the predecessor of .NET NonBacktracking: symbolic derivatives, no anchors, neither POSIX nor PCRE match semantics; experimental intersection encoded via conditionals that clashed with conditional semantics and was never evaluated
- Establishes (per [Var25a+]/[Mos23+]): SRM "lacks support for lookarounds as well as anchors and is neither POSIX nor PCRE compliant"; it did not respect lazy loops or alternation order; intersection was an unused experimental feature. (LNCS volume 11427: unverified, from memory.)
- GUIDANCE: (which-match) a cautionary data point: a derivative engine that ignored alternation order and laziness could not be shipped as a PCRE-compatible engine until [Mos23+] restored order; and an `&` spelled through existing conditional syntax collided with that syntax's meaning — the predicate language should give `&` its own node kind in the graph form rather than encode it.

### [Cox10] Cox — "Regular Expression Matching in the Wild" (RE2 design, 2010) — existing key
ROW | Russ Cox, "Regular Expression Matching in the Wild", web article, March 2010 | https://swtch.com/~rsc/regexp/regexp3.html | full (article) | 4,5,6,8,9,10 | RE2's IR keeps `(?i)` as a FLAG BIT on literals (expanding to `[Aa][Bb][Cc]` "was too memory-intensive"); classes as balanced trees of ranges; lazy DFA as a bounded cache (flush, then fall back to NFA); empty-width assertions `\A \b \B \z ^ $` supported, arbitrary lookaround and backreferences not; known PCRE divergence on empty iterations (`(a*)+` on "aaa": PCRE `$1` = "", RE2 `$1` = "aaa")
- Establishes: a production regex IR that records the case-insensitive flag on the literal node rather than expanding it, for memory reasons; Unicode classes as range trees; the DFA "treats its states as a cache; if the cache fills, the DFA frees them all and starts over", falling back to the NFA if flushes repeat; leftmost-first (Perl) and leftmost-longest (POSIX) both supported; documented intentional deviations from PCRE where captures meet empty iterations.
- GUIDANCE: (P3) direct precedent for the owner's "note i flag settings": keep case-insensitivity as an attribute of literal nodes in the IR, expand only at automaton construction. (P6, which-match) the `(a*)+` divergence is a test case the graph form must preserve under PCRE base: empty iterations are observable through labels, so any normalisation that drops an empty final iteration changes label values. (state blowup) an AOT compiler has no run-time cache to flush; its analogue is a compile-time state budget with a declared fallback.

### [FC04] Frisch, Cardelli — greedy regular expression matching (ICALP 2004) — existing key, DOI now confirmed
ROW | Alain Frisch, Luca Cardelli, "Greedy Regular Expression Matching", ICALP 2004, LNCS 3142, pp. 618-629 | https://doi.org/10.1007/978-3-540-27836-8_53 | abstract only (Crossref record confirms DOI suffix `_53` and pages; text not obtained — author copy 404) | 3 | (as recorded in the repository entry) greedy = first-match over alternation and star expansion, with the problematic empty-body star
- GUIDANCE: (which-match) only the DOI is newly confirmed here; the repository entry's `_53` uncertainty can be cleared. No new claims.

### [MC24] Mamouras, Chattopadhyay — efficient matching with lookaround (POPL 2024)
ROW | Konstantinos Mamouras, Agnishom Chattopadhyay, "Efficient Matching of Regular Expressions with Lookaround Assertions", Proc. ACM Program. Lang. 8(POPL):2761-2791 (Article 92), 2024 | https://doi.org/10.1145/3632934 ; read: author draft https://kmamouras.github.io/papers/regex-lookaround-draft-POPL'24.pdf | abstract+sections (abstract, §1, §2 Defs 2 and 7, §5 match extraction, related work) | 2,3,6 | formal span semantics for unrestricted lookahead+lookbehind with equational laws; O(m·n) matching by evaluating lookarounds BOTTOM-UP into oracle tables consulted by "oracle-NFAs"; a whole-pattern DFA needs doubly-exponential size in the worst case; AFA simulation decides membership but cannot express a disambiguation policy
- Establishes: semantics by a satisfaction relation `w,[i,j] |= r` (equivalent to an algebraic semantics generalising languages); lookarounds express forms of intersection (`(?=.*a1)…(?=.*an)` = ∩ of `Σ*ai Σ*`). Algorithm: innermost lookarounds first, each computed by a pass (right-to-left for lookahead) into a per-position truth table, then replaced by an oracle query; O(m·n) time, not streaming when lookahead is present. Explicit on the automaton route: "A DFA of doubly exponential size is needed in the worst case (and therefore an NFA of exponential size)"; [Ber21+]'s linear AFA "is not applicable to match extraction ... because the states for lookaheads are not distinguished from the states for the 'main' part of the regex, and therefore a disambiguation policy cannot be expressed". Match extraction shown for leftmost-longest only; other preferences mentioned as possible.
- GUIDANCE: (lookarounds where placed vs all-DFA, P6) two architectures: (a) fold lookarounds into one DFA — doubly exponential worst case, and the lookaround states merge with main states so preference/labels get lost; (b) keep each lookaround a SEPARATE automaton (its own DFA) whose answer is a boolean at a position, consulted by the main automaton — linear, preference-safe, matches PCRE's "evaluated where placed". (b) is all-DFA in the sense that every component is a DFA, which is a reading of the owner's goal the graph form should name explicitly. Same structure as [BP24]'s oracle.

### [PCRE2pattern] PCRE2 `pcre2pattern` documentation (software documentation; page dated 25 October 2025)
ROW | Philip Hazel et al., `pcre2pattern` man page, PCRE2 documentation (current, "Last updated: 25 October 2025", mentions 10.47 features) | https://www.pcre.org/current/doc/html/pcre2pattern.html | abstract+sections (caseless matching, character classes, `\p` under caseless, backreferences) | 5,9,10 | PCRE's own caseless rules: a caseless NEGATED class excludes both cases (`(?i)[^aeiou]` does not match "A": widen, then complement); K/S are case-equivalent to U+212A / U+017F under UTF or UCP unless `(?r)`/CASELESS_RESTRICT; Turkish casing option; since 10.45 `\p{Lu}`, `\p{Ll}`, `\p{Lt}` act as `Lc` under `(?i)`; a backreference's caselessness is the flag AT THE BACKREFERENCE, not at the group
- Establishes (quoted): "a caseless [aeiou] matches "A" as well as "a", and a caseless [^aeiou] does not match "A""; "there are two ASCII characters, K and S, that, in addition to their lower case ASCII equivalents, are case-equivalent with Unicode U+212A (Kelvin sign) and U+017F (long S) respectively when either PCRE2_UTF or PCRE2_UCP is set" unless CASELESS_RESTRICT; "From release 10.45 of PCRE2 the properties Lu, Ll, and Lt are all treated as Lc when case-independent matching is set ... The other properties are not affected"; `((?i)rah)\s+\1` "matches "rah rah" and "RAH RAH", but not "RAH rah"" — caseful backreference after a caseless group.
- GUIDANCE: (P3, case beyond ASCII; PCRE base) the base semantics already answers the order question [UTS18] leaves open for classes: widen the class, then negate. The owner's "flag widens only open letter edges at the place written" agrees with PCRE's backreference rule (the flag in force at the use site governs). The graph form's case annotation must be richer than a bit: {caseless, restrict (K/S ASCII-only), Turkish} are three distinct PCRE settings, plus the UTF/UCP mode that turns the non-ASCII equivalences on; and `\p{Lu|Ll|Lt}` widen to `Lc` while other properties do not.

## Synthesis

Scope note: "the graph form" below is the owner's proposed intermediate form with his six properties (P1 all literals convert into it; P2 keeps holes and other syntactic values; P3 notes `i` flag settings; P4 set up for intersection et al.; P5 converts back to text; P6 converts forward to DFA/NFA). Claims marked *(analysis)* are this review's reasoning, not a statement found in a source.

### Per property

**P1 — one form for all literals.** Possible and common, but production engines split it in two. Rust keeps a faithful AST and a separate flag-free, simplified HIR [RShir]; RE2 keeps one IR with flags as attributes [Cox10]; Hyperscan's IR is a Glushkov position graph [Wan19+]; derivative engines work directly on hash-consed syntax terms [Owe09+], [Var25a+]. The literature's node set for this operator mix: character PREDICATES on edges (not characters) [DV17], [Sta21+]; ORDERED alternation and greedy/lazy marks [Mos23+]; zero-width tests (anchors, `\b`, captureless lookarounds) as Boolean conditions at a position (KAT tests [Pou15]; anchor context [Mos23+]); `&` and `~` as first-class nodes [Brz64], [Owe09+], [Ragel]; lookarounds as separately compiled sub-automata [MC24], [BP24].

**P2 — keep holes and syntax.** Costly to combine with P4/P6, not impossible. Rust's two-level design exists because flattening and simplifying destroy the original syntax: HIR prints back as "semantically equivalent ... but it may look very different" [RShir]. Two lighter options keep the link. A Glushkov graph has one node per pattern character [Wan19+]. Derivative states are regex text, so the syntax survives into the automaton [Owe09+]. HOLES as such (template slots that survive algebra) have no prior art in this literature: an open design point.

**P3 — note `i` flags.** Precedent exists: RE2 stores `(?i)` as a flag bit on literals because expanding to `[Aa]...` "was too memory-intensive" [Cox10]; Rust compiles flags away [RShir]. The semantics is "matching under the simple case-folding equivalence": literals expand to fold classes, and whether CLASSES close under case is a declared choice [UTS18]. PCRE fixes that choice: a caseless negated class excludes both cases (widen, then complement). PCRE also has three distinct case settings plus a UTF/UCP mode: caseless, caseless-restrict (K/S stay ASCII-only), and Turkish casing. A backreference's caselessness is the flag at the backreference [PCRE2pattern]. Case-closure does not commute with complement *(analysis)*. A `~` over a widened body therefore differs from widening a `~`, so the form must record where the flag applies relative to `~` and `[^...]`.

**P4 — set up for intersection et al.** Very well supported for SET semantics: Brzozowski/ACI derivatives give DFAs for `&` and `~` directly [Brz64], [Owe09+]; symbolic versions with if-then-else transition regexes handle Unicode-sized alphabets [Sta21+]; Ragel ships `&`, `-`, `--` by union + determinise + revoke finality [Ragel]; alternating automata give linear-size Boolean combinations [Ber21+], [DV17]. For PCRE (leftmost-first) semantics the literature is thin. RE# states "It is unclear how to support extended Boolean operators in backtracking ... | is non-commutative", and it shows that distributivity breaks under PCRE: `(a|ab)(c|b)` ≠ `(a|ab)c|(a|ab)b` [Var25a+]. Finiteness of ORDERED derivatives with `&`, `~` and lookarounds is proved: dedup keeps the first copy, and no commutativity is needed [Zhu25+]. The one implemented greedy-left-most design with `&`, `~` and submatches is [SS14]: labels under `~` are cancelled, and the labels of both `&` operands are composed. The owner's "B must match A's matched stretch whole" is exactly RE#'s span rule for `&` (`⟨x,y⟩ |= E1&E2` iff both) [Var25a+]. What differs is WHICH span is reported (RE# reports leftmost-longest).

**P5 — back to text.** Plain-regex text for synthesised `&`/`~` is provably expensive: complement needs a double-exponential regex and binary intersection an exponential one [GN12]. Automaton-to-regex conversion is exponential even on a binary alphabet; the elimination ORDER dominates the output size, and Delgado-Morais's greedy ordering is best in practice [GH14]. With even one backreference, the equivalence of a rewritten text is undecidable [Fre13]. So P5 should print retained syntax, print `&`/`~` as operators, and run elimination only on small synthesised nodes, under a size cap. For regular operands at the end of the subject, a PCRE spelling of `∩` and complement exists via negative lookahead plus an end mark [CT22]. A general PCRE spelling of span-intersection was not found (open).

**P6 — forward to DFA/NFA.** Feasible for everything but backreferences. Ordered derivatives give a DFA with PCRE match ends [Mos23+], and they are finite [Zhu25+]. Labels need tagged DFAs with ORDERED configuration sets [BT22]. `~` has no cheap NFA; it determinises [Car11+]. For lookarounds there are two architectures: folding them into one DFA costs a doubly-exponential worst case and loses preference [MM19], [Ber21+], [MC24]; keeping each lookaround as its own automaton (a per-position oracle) is linear and preference-safe [MC24], [BP24]. Documented walls in the closest all-DFA product: no captures; Unicode `\b` "would result in an explosion" [RAdfa].

### Per limit

- **State blowup.**
  - Costs by operator:
    - `&` of two NFAs is a product.
    - `~` needs determinisation (exponential).
    - Nested `~` is non-elementary [Ber21+] (citing Stockmeyer-Meyer).
    - Lookahead costs a doubly-exponential DFA [MM19], [MC24].
    - Plain regexes can already reach about 2^(N+2) DFA states [RAdfa].
  - Emptiness of RE(∩) is PSPACE-complete, and non-elementary with `~` [GN12].
  - Mitigations:
    - explore only the states reachable from the start at compile time [Sta21+];
    - derivative canonicalisation, which gives near-minimal DFAs [Owe09+];
    - keep lookarounds as separate automata [MC24];
    - use alternating forms for Boolean structure [Ber21+], [DV17];
    - a state budget with a declared fallback, the AOT analogue of RE2's flush-and-fallback [Cox10].
  - Predictor *(analysis)*: the nesting depth of `~`, counting negative lookarounds as `~`.
- **Which match.**
  - PCRE preference is DFA-compilable [Mos23+].
  - The right correctness notion for rewrites is prioritized-transducer equivalence. It is decidable, in exponential time [BM17]. Language equivalence is the wrong notion.
  - Boolean/ACI laws are valid only on preference-free operands (filters) [Var25a+], [Owe09+].
- **Labels (captures) through products.**
  - `~` cancels labels beneath it, and `&` composes both operands' labels [SS14]. This agrees with the owner's "`~` is filter-only".
  - TDFA handles labels in a DFA via ordered configurations [BT22].
  - Captures inside lookarounds can be reconstructed in a later pass [BP24].
- **Lookarounds at operand edges.**
  - Edge lookarounds factor out of `&` (LNF `(?<=B)·E·(?=A)`) [Var25a+].
  - Negative lookaround is complement: `(?!S) ≡ (?=~(S·_*)·\z)` [Zhu24+].
  - All lookaheads can be pushed to the end of the match: a finite union of `r_i (?= s_i $)` [MM19].
  - Under RE#'s span semantics, a lookaround at an operand's edge sees text OUTSIDE the span [Var25a+].
- **Case beyond ASCII.**
  - Simple folding only; full 1:n folding was retracted as impractical [UTS18].
  - Predicates (interval sets/BDDs) make widening a set union [DV17], [Sta21+].
  - Unicode classes are expensive in byte DFAs [RAdfa].
  - PCRE's K/S/Kelvin/long-S rules and the restrict/Turkish options must all be represented [PCRE2pattern].
- **Readable text.** See P5: [GN12], [GH14], [RShir], [Cox10].
- **Backreferences.**
  - Not regular [Cam03+].
  - Not closed under `&`/`~`. With negative lookahead they become closed, but emptiness is undecidable [CT22]. Equivalence is undecidable with one variable [Fre13].
  - In the graph form they must be opaque search nodes, never product operands.

### Where the owner's rulings agree with or depart from prior art

- **PCRE base for plain rx** agrees with [Mos23+], which preserves PCRE semantics in a DFA. It departs from RE#, which chose POSIX precisely to keep Boolean laws [Var25a+].
- **`&`/`~` evaluated where written** agrees with ERE/RE#, where they nest anywhere [Var25a+], [Owe09+].
- **`~` filter-only** agrees with [SS14].
- **Lookarounds evaluated where placed (PCRE)** agrees with the oracle architectures [MC24], [BP24]. It departs from RE#'s edge-only restriction. The cost is one sub-automaton per lookaround, consulted at positions [Zhu25+].
- **A flag at a place widens only open letter edges** agrees with UTS18's literal expansion and with PCRE's use-site rule for backreferences [UTS18], [PCRE2pattern]. RE2's flag-bit IR is the precedent for recording it [Cox10].
- **All-DFA unless the user asks otherwise** is feasible as "every component a DFA" (main DFA plus lookaround DFAs plus TDFA registers). As ONE monolithic DFA it is bounded by the doubly-exponential and non-elementary results above. Backreferences are excluded in either reading.

### Open questions the literature does not settle

1. For `A & B` under leftmost-first, two rules are possible *(analysis)*. Under choose-then-filter, A picks its preferred span and B only accepts or rejects it, so a rejected span means no match at that start. Under choose-among-filtered, the preferred span is taken among those B accepts. PCRE's own lookahead behaves like the second, because backtracking retries; so does [Mos23+]-style pruning applied to the conjunction. RE# sidesteps the question with POSIX semantics.
2. Which of B's parses supplies B's labels when B is ambiguous on the span. [SS14] uses left-first derivative order; nothing else was found.
3. Whether lookarounds inside a `&` operand may see text outside the matched stretch. RE# says yes.
4. Where case-widening sits relative to `~`; PCRE answers this only for `[^...]`.
5. Holes that survive algebra: no prior art.
6. A general PCRE-text spelling of span intersection for P5.
7. Size bounds for ordered (PCRE) derivative automata with `&`/`~`, which [Zhu25+] lists as future work.

### Read first (owner)

1. **[Var25a+] RE#**: the only shipped engine with `&`, `~` and lookarounds. Its §4.2/Theorem 1 (normal form) and §7 (why it abandoned PCRE semantics) frame the owner's central choice.
2. **[Mos23+] .NET NonBacktracking**: how PCRE preference survives into a DFA (ordered derivatives, high-nullability, pruning), and why unrestricted lookarounds threaten linearity.
3. **[MC24] Mamouras-Chattopadhyay**: the lookaround architecture decision (one DFA, doubly-exponential and preference-blind, versus per-lookaround oracles, linear).
4. **[SS14] Sulzmann-van Steenhoven**: the only prior design combining `&`, `~` and labels under greedy left-most; 18 pages that settle two of the owner's sub-questions by example.
5. **[Owe09+] Owens-Reppy-Turon**: the practical recipe (canonical terms, derivative classes for big alphabets) a Python spike can implement directly; read it with [Zhu25+]'s ordered variant.


## Candidates not read (listed for a follow-up, not cited above)

- Antimirov, "Partial derivatives of regular expressions and finite automaton constructions", TCS 155(2):291-319, 1996, https://doi.org/10.1016/0304-3975(95)00182-4. Metadata was confirmed via Crossref; the text sits behind a publisher bot check. Content is used here only through [Car11+]/[Var25a+].
- Holzer, Kutrib, "Descriptional and computational complexity of finite automata—A survey", Information and Computation 209(3):456-470, 2011, https://doi.org/10.1016/j.ic.2010.11.013 (metadata only; NFA complement/intersection state bounds not read).
- Chattopadhyay, Li, Mamouras, "Verified and Efficient Matching of Regular Expressions with Lookaround", CPP 2025 (title from the conference page via search; not verified, not read).
- Uezato, "Regular Expressions with Backreferences and Lookaheads Capture NLOG", arXiv:2404.17492 (seen in search; not verified, not read).
- Morihata 2012 (lookahead to automata; Japanese) and Stockmeyer-Meyer 1973 (non-elementary ERE equivalence), known only through [MM19]/[Ber21+]/[GN12].
- Delgado-Morais 2004; Moreira-Nabais-Reis 2010; Han-Wood 2007 (state-elimination orderings), known only through [GH14].
- Ausaf-Dyckhoff-Urban 2016 and Tan-Urban 2023 (POSIX derivatives, formalised), named in [Var25a+] §7.
- Berglund-Drewes-van der Merwe 2014, "Analyzing catastrophic backtracking behavior in practical regular expression matching", arXiv:1405.5599 (pNFA definition; not read).
- Sakuma-Minamide-Voronkov 2012, "Translating regular expression matching into transducers", J. Applied Logic 10(1) (cited by [BM17]; not read).
- Existing keys [Lau00], [OS10], [SL14], [Tro20], [Alm14+], [Wat01], [WD03] were not re-read for this review.

## Appendix A — REFERENCES.md entries (ready to paste; NEW sources only)

Key form follows REFERENCES.md: two authors = both initials; three or more = first author's surname prefix + year + `+`. `[Var25a+]`/`[Var25b+]` apply the letter-suffix rule to a `+` key (the file shows the suffix only on two-author keys; the manager may prefer another spelling). Bibliographic facts were confirmed from the Crossref DOI record, the arXiv API, or the publisher/proceedings page unless marked.

### [Brz64] Brzozowski, J. A. (1964)

Janusz A. Brzozowski — "Derivatives of Regular Expressions", *Journal of the
ACM* 11(4):481-494 (1964).
DOI: <https://doi.org/10.1145/321239.321249>.
`(unverified: NOT READ in the original; content as summarised by [Owe09+].)`
Accessed 2026-11-30.
Cited by: `docs/dev/pred/literature.md`.

### [Ber21+] Berglund, M., van der Merwe, B., van Litsenborgh, S. (2021)

Martin Berglund, Brink van der Merwe, Steyn van Litsenborgh — "Regular
Expressions with Lookahead", *Journal of Universal Computer Science*
27(4):324-340 (2021).
DOI: <https://doi.org/10.3897/jucs.66330>; PDF
<https://lib.jucs.org/article/66330/download/pdf/>.
Accessed 2026-11-30.
Cited by: `docs/dev/pred/literature.md`.

### [Cam03+] Câmpeanu, C., Salomaa, K., Yu, S. (2003)

Cezar Câmpeanu, Kai Salomaa, Sheng Yu — "A Formal Study of Practical Regular
Expressions", *International Journal of Foundations of Computer Science*
14(6):1007-1018 (2003).
DOI: <https://doi.org/10.1142/S012905410300214X>.
`(unverified: abstract only.)`
Accessed 2026-11-30.
Cited by: `docs/dev/pred/literature.md`.

### [Car11+] Caron, P., Champarnaud, J.-M., Mignot, L. (2011)

Pascal Caron, Jean-Marc Champarnaud, Ludovic Mignot — "Partial Derivatives of
an Extended Regular Expression", *Language and Automata Theory and
Applications* (LATA 2011), LNCS, pp. 179-191.
DOI: <https://doi.org/10.1007/978-3-642-21254-3_13>.
`(unverified: abstract only; LNCS volume number 6638 not confirmed from a
primary page.)`
Accessed 2026-11-30.
Cited by: `docs/dev/pred/literature.md`.

### [CT22] Chida, N. & Terauchi, T. (2022)

Nariyoshi Chida, Tachio Terauchi — "On Lookaheads in Regular Expressions with
Backreferences", *7th International Conference on Formal Structures for
Computation and Deduction* (FSCD 2022), LIPIcs 228, 15:1-15:18; journal
version *IEICE Transactions on Information and Systems* E106-D(5):959-975
(2023).
DOI: <https://doi.org/10.4230/LIPIcs.FSCD.2022.15>;
<https://doi.org/10.1587/transinf.2022EDP7098>.
Accessed 2026-11-30.
Cited by: `docs/dev/pred/literature.md`.

### [DV17] D'Antoni, L. & Veanes, M. (2017)

Loris D'Antoni, Margus Veanes — "The Power of Symbolic Automata and
Transducers", *Computer Aided Verification* (CAV 2017), LNCS 10426,
pp. 47-67 (invited tutorial).
DOI: <https://doi.org/10.1007/978-3-319-63387-9_3>; author copy
<https://www.microsoft.com/en-us/research/wp-content/uploads/2017/05/cav17tutorial.pdf>.
Accessed 2026-11-30.
Cited by: `docs/dev/pred/literature.md`.

### [Fre13] Freydenberger, D. D. (2013)

Dominik D. Freydenberger — "Extended Regular Expressions: Succinctness and
Decidability", *Theory of Computing Systems* 53(2):159-193 (2013; online
2012); conference version STACS 2011, LIPIcs 9:507-518.
DOI: <https://doi.org/10.1007/s00224-012-9389-0>;
<https://doi.org/10.4230/LIPIcs.STACS.2011.507>.
`(unverified: abstract only.)`
Accessed 2026-11-30.
Cited by: `docs/dev/pred/literature.md`.

### [GH14] Gruber, H. & Holzer, M. (2014)

Hermann Gruber, Markus Holzer — "From Finite Automata to Regular Expressions
and Back—A Summary on Descriptional Complexity", *AFL 2014*, EPTCS 151:25-48
(2014); journal version *International Journal of Foundations of Computer
Science* 26(8):1009-1040 (2015).
DOI: <https://doi.org/10.4204/EPTCS.151.2>;
<https://doi.org/10.1142/S0129054115400110>; read at
<https://arxiv.org/abs/1405.5594>.
`(unverified: the IJFCS issue number 8.)`
Accessed 2026-11-30.
Cited by: `docs/dev/pred/literature.md`.

### [GN12] Gelade, W. & Neven, F. (2012)

Wouter Gelade, Frank Neven — "Succinctness of the Complement and
Intersection of Regular Expressions", *ACM Transactions on Computational
Logic* 13, pp. 1-19 (2012) `(unverified: issue and article number)`; extended abstract STACS 2008, LIPIcs 1:325-336.
DOI: <https://doi.org/10.1145/2071368.2071372>; preprint
<https://www.cs.utexas.edu/~tocl/a/401neven.pdf>.
Accessed 2026-11-30.
Cited by: `docs/dev/pred/literature.md`.

### [Koz97] Kozen, D. (1997)

Dexter Kozen — "Kleene Algebra with Tests", *ACM Transactions on Programming
Languages and Systems* 19(3):427-443 (1997).
DOI: <https://doi.org/10.1145/256167.256195>.
`(unverified: NOT READ; metadata only, content as described in [Pou15].)`
Accessed 2026-11-30.
Cited by: `docs/dev/pred/literature.md`.

### [MC24] Mamouras, K. & Chattopadhyay, A. (2024)

Konstantinos Mamouras, Agnishom Chattopadhyay — "Efficient Matching of
Regular Expressions with Lookaround Assertions", *Proceedings of the ACM on
Programming Languages* 8(POPL):2761-2791, Article 92 (2024).
DOI: <https://doi.org/10.1145/3632934>; author draft
<https://kmamouras.github.io/papers/regex-lookaround-draft-POPL'24.pdf>.
Accessed 2026-11-30.
Cited by: `docs/dev/pred/literature.md`.

### [MM19] Miyazaki, T. & Minamide, Y. (2019)

Takayuki Miyazaki, Yasuhiko Minamide — "Derivatives of Regular Expressions
with Lookahead", *Journal of Information Processing* 27:422-430 (2019).
DOI: <https://doi.org/10.2197/ipsjjip.27.422>.
Accessed 2026-11-30.
Cited by: `docs/dev/pred/literature.md`.

### [Owe09+] Owens, S., Reppy, J., Turon, A. (2009)

Scott Owens, John Reppy, Aaron Turon — "Regular-expression derivatives
re-examined", *Journal of Functional Programming* 19(2):173-190 (2009).
DOI: <https://doi.org/10.1017/S0956796808007090>; author copy read at
<https://www.ccs.neu.edu/home/turon/re-deriv.pdf>.
Accessed 2026-11-30.
Cited by: `docs/dev/pred/literature.md`.

### [Pou15] Pous, D. (2015)

Damien Pous — "Symbolic Algorithms for Language Equivalence and Kleene
Algebra with Tests", *POPL 2015*, pp. 357-368.
DOI: <https://doi.org/10.1145/2676726.2677007>; read at
<https://arxiv.org/abs/1407.3213v1>.
Accessed 2026-11-30.
Cited by: `docs/dev/pred/literature.md`.

### [Saa19+] Saarikivi, O., Veanes, M., Wan, T., Xu, E. (2019)

Olli Saarikivi, Margus Veanes, Tiki Wan, Eric Xu — "Symbolic Regex Matcher",
*Tools and Algorithms for the Construction and Analysis of Systems* (TACAS
2019), LNCS, pp. 372-378.
DOI: <https://doi.org/10.1007/978-3-030-17462-0_24>.
`(unverified: NOT READ; characterised from [Var25a+] and [Mos23+]; LNCS volume
11427 not confirmed from a primary page.)`
Accessed 2026-11-30.
Cited by: `docs/dev/pred/literature.md`.

### [SS14] Sulzmann, M. & van Steenhoven, P. (2014)

Martin Sulzmann, Pippijn van Steenhoven — "A Flexible and Efficient ML Lexer
Tool Based on Extended Regular Expression Submatching", *Compiler
Construction* (CC 2014), LNCS, pp. 174-191.
DOI: <https://doi.org/10.1007/978-3-642-54807-9_10>; copy read at
<https://cflmark.nms.kcl.ac.uk/hg/lexing/raw-file/tip/Literature/lexing-via-extended-regex.pdf>.
`(unverified: LNCS volume 8409; whether the copy read is the final published
text.)`
Accessed 2026-11-30.
Cited by: `docs/dev/pred/literature.md`.

### [Sta21+] Stanford, C., Veanes, M., Bjørner, N. (2021)

Caleb Stanford, Margus Veanes, Nikolaj Bjørner — "Symbolic Boolean
Derivatives for Efficiently Solving Extended Regular Expression
Constraints", *PLDI 2021*, pp. 620-635.
DOI: <https://doi.org/10.1145/3453483.3454066>; extended version
MSR-TR-2020-25 read at
<https://www.microsoft.com/en-us/research/wp-content/uploads/2020/08/MSR-TR-2020-25.pdf>.
Accessed 2026-11-30.
Cited by: `docs/dev/pred/literature.md`.

### [Var23+] Varatalu, I. E., Veanes, M., Ernits, J.-P. (2023)

Ian Erik Varatalu, Margus Veanes, Juhan-Peep Ernits — "Derivative Based
Extended Regular Expression Matching Supporting Intersection, Complement and
Lookarounds", arXiv:2309.14401v1 (2023).
URL: <https://arxiv.org/abs/2309.14401v1>.
`(unverified: abstract only; peer-reviewed venue, if any.)`
Accessed 2026-11-30.
Cited by: `docs/dev/pred/literature.md`.

### [Var25a+] Varatalu, I. E., Veanes, M., Ernits, J.-P. (2025)

Ian Erik Varatalu, Margus Veanes, Juhan-Peep Ernits — "RE#: High Performance
Derivative-Based Regex Matching with Intersection, Complement, and
Restricted Lookarounds", *Proceedings of the ACM on Programming Languages*
9(POPL):1-32 (2025).
DOI: <https://doi.org/10.1145/3704837>; read at arXiv:2407.20479v1
<https://arxiv.org/abs/2407.20479v1>.
Accessed 2026-11-30.
Cited by: `docs/dev/pred/literature.md`.

### [Var25b+] Varatalu, I. E., Veanes, M., Zhuchko, E., Ernits, J. (2025)

Ian Erik Varatalu, Margus Veanes, Ekaterina Zhuchko, Juhan Ernits — "Regex
Decision Procedures in Extended RE#", *Computer Aided Verification* (CAV
2025), LNCS, pp. 106-129.
DOI: <https://doi.org/10.1007/978-3-031-98682-6_7>.
`(unverified: abstract only; LNCS volume number.)`
Accessed 2026-11-30.
Cited by: `docs/dev/pred/literature.md`.

### [Zhu24+] Zhuchko, E., Veanes, M., Ebner, G. (2024)

Ekaterina Zhuchko, Margus Veanes, Gabriel Ebner — "Lean Formalization of
Extended Regular Expression Matching with Lookarounds", *CPP 2024*,
pp. 118-131.
DOI: <https://doi.org/10.1145/3636501.3636959>.
`(unverified: abstract only; its Theorem 5 is quoted as used in [Var25a+].)`
Accessed 2026-11-30.
Cited by: `docs/dev/pred/literature.md`.

### [Zhu25+] Zhuchko, E., Maarand, H., Veanes, M., Ebner, G. (2025)

Ekaterina Zhuchko, Hendrik Maarand, Margus Veanes, Gabriel Ebner —
"Finiteness of Symbolic Derivatives in Lean", *16th International Conference
on Interactive Theorem Proving* (ITP 2025), LIPIcs 352, paper 16.
DOI: <https://doi.org/10.4230/LIPIcs.ITP.2025.16>; read at
<https://drops.dagstuhl.de/storage/00lipics/lipics-vol352-itp2025/html/LIPIcs.ITP.2025.16/LIPIcs.ITP.2025.16.html>.
`(unverified: page range — the Crossref lookup failed; the DOI and the
proceedings page were confirmed on the Dagstuhl page.)`
Accessed 2026-11-30.
Cited by: `docs/dev/pred/literature.md`.

## Software and standards (not papers)

### [PCRE2pattern] PCRE2 `pcre2pattern` documentation (software documentation, not a paper)

The `pcre2pattern` manual page (caseless matching, character classes, `\p`
under caseless matching, backreferences); page "Last updated: 25 October
2025".
URL: <https://www.pcre.org/current/doc/html/pcre2pattern.html>.
Accessed 2026-11-30.
Cited by: `docs/dev/pred/literature.md`.

### [RAdfa] Rust `regex-automata::dfa` (software documentation, not a paper)

Module documentation of `regex_automata::dfa`, regex-automata 0.4.19
(limitations: no capturing groups, no Unicode word boundaries; worst-case
exponential compilation).
URL: <https://docs.rs/regex-automata/0.4.19/regex_automata/dfa/index.html>.
Accessed 2026-11-30.
Cited by: `docs/dev/pred/literature.md`.

### [RShir] Rust `regex-syntax::hir` (software documentation, not a paper)

Documentation of `regex_syntax::hir`, `Hir` and `ClassUnicode`,
regex-syntax 0.8.12 (AST vs HIR; flags compiled away; simple case folding).
URL: <https://docs.rs/regex-syntax/0.8.12/regex_syntax/hir/struct.Hir.html>;
<https://docs.rs/regex-syntax/0.8.12/regex_syntax/hir/struct.ClassUnicode.html>.
Accessed 2026-11-30.
Cited by: `docs/dev/pred/literature.md`.

### [UTS18] Unicode Technical Standard #18, Unicode Regular Expressions (standard, not a paper)

Mark Davis et al. (eds.), "Unicode Regular Expressions", Unicode Technical
Standard #18, revision 25, 2025-01-16 (RL1.5 Simple Loose Matches; RL2.4).
URL: <https://www.unicode.org/reports/tr18/tr18-25.html>.
Accessed 2026-11-30.
Cited by: `docs/dev/pred/literature.md`.

## Corrections to EXISTING entries found by this review

- `[BP24]`: the venue is now confirmed from the Crossref record: *Proceedings of the ACM on Programming Languages* 8(PLDI):1336-1360 (Article 201), 2024, DOI <https://doi.org/10.1145/3656431>. The entry's "(unverified: the peer-reviewed venue ...)" can be dropped.
- `[FC04]`: the Crossref record confirms the DOI suffix `_53` (<https://doi.org/10.1007/978-3-540-27836-8_53>, pp. 618-629). The "DOI suffix is unconfirmed" caveat can be dropped. The paper is still not read.
- `[BM17]`: the CIAA 2015 conference version (<https://doi.org/10.1007/978-3-319-22360-5_24>) was READ in full from a copy hosted by a third party. The entry's "NOT READ" note can now say "conference version read; the journal version was not".
- `[BT22]`: arXiv now carries v4 (updated 2026-03-29), and its metadata spells the second author "Trafimovich".
- `[Mos23+]`, `[Wan19+]`, `[Cox10]`, `[Ragel]`: re-read for this review; no corrections.

LITERATURE COMPLETE
