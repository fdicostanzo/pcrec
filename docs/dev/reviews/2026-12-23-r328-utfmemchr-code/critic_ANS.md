# critic ANS, r328 utfmemchr

## Findings

No answer defect and no refusal of a valid pattern was found. The findings below are maintenance, doc and speed-tail.

**ANS-1** CONFIRMED (by reading, not by a run that misbehaves). Class maintenance. Effort: about 5 lines. BASE: no, new.
The new fact is not sealed the way it says it is.
- src/facts/facts.h:665-668 says "E1 structural, forced at the seal"; src/facts/facts.def gives it epoch 1; facts.c:614-617
  says "every E1 fact is derived here ... never of which pass asked first".
- `pcrec_facts_seal_e1` (src/facts/facts.c:618-627) forces KINDS, NULLABLE, EMPTY_ADMITS, REPORTS_EMPTY and GROUP_OFFSETS,
  not NULLABLE_BEFORE_HIGH. `pf_check_e1` (facts.c:636-685) does not re-derive it either.
- So it is first derived at its first ask, normally the wrap (src/ir/nfa.c:1674), after facts.c:690 moved `pf->root` to
  the LOWERED tree.
Consequence today: none found. The lowering leaves A_CTX, A_EOL and A_CALL alone, and `nullable` itself is cross-checked.
What is lost is the invariance check its five siblings have (sabotage S303 covers `nullable` only): a later pass that
rewrites an A_CTX set would move this fact with nothing noticing, and cstart_check_omission sees one direction only.
Fix: one `pf_ask` line in the seal, one comparison in `pf_check_e1`.

**ANS-2** CONFIRMED. Class doc. Effort: one sentence. BASE: no. docs/spec/facts_listing.md 4.1.2 para 5c says the fact is
`no` where every empty path crosses "a zero-width test that needs the next character to be a particular ASCII one or the
end of the subject". Observed with `--emit-facts -e utf8 --features all`: `(?=a)|c` no, but `(?=ab)|c` yes, `(?=$)|c` yes,
`(?=\z)|c` yes, `(?(DEFINE)(?<g>$))(?&g)|a` yes. All four need what the sentence names. The rule in the code is: `$`/`\Z`,
or a test of ONE next character (an A_CTX node); any other lookahead and any call to a nullable group counts as yes.

**ANS-3** CONFIRMED. Class doc (stale comments). Effort: trivial. BASE: no, made stale by this change.
- src/core/internal.h:9178-9181 still lists the wrap's gate node (and `src/ir/dfa.c`'s `startcls`, already gone) as readers
  of `pcrec_startgate_needed`; its last lines say "its two call sites share one answer" about the GATE.
- src/core/internal.h:9642-9645 says PCREC_WRAP_GATE_COMPILE is decided by `pcrec_startgate_needed`.
The wrap now asks `pcrec_startgate_node_needed`.

**ANS-4** CONFIRMED. Class speed, a tail, not a regression (BASE gates all of these too). Patterns that keep a gate they do
not need. Method: plant S236 (the fact always "no") lets the machine check judge; plant S234 (no gate, no check) shows
the stamps and answers without it.
- The check itself would accept the omission: a DEFINE/group call to a group that is only `$` or a one-character ASCII
  lookahead, `(?(DEFINE)(?<g>$))(?&g)|a`. DFA_PREFILTER none, memchr-bounded without the gate. In a random 500 of the
  one/two pools: 2 of 142 patterns whose fact is yes on a gated machine, both of this shape. Cause: A_CALL reads only
  `nonnullable` (src/opt/mrl.c, the A_CALL arm).
- Both sides keep it, answers equal without it on my alphabet: multi-character lookahead beside `$`, `(?:$|(?=ab))`
  (none; memchr-bounded without the gate). `(?=ab)|c`, `(?=foo)|bar`, `(?=é)|a`, `(?i)(?=k)|z` keep the gate too
  but their DFA_PREFILTER stamp is the same with and without it.
- The ordinary shapes are all ungated: `,|$`, `[^,]*(?:,|$)`, `\s*$`, `[ \t]*$`, `\s*\z`, `(?:\r?\n|$)`, `.*$`, `(?m)$|a`,
  `(?<=[a-z])(?=[A-Z])`, `\b(?=\w)`.
Judgement: no action now. Trigger: a real pattern of the `$|(?=word)` or call-to-`$` shape in a bench loss.

### Standing question: is this one of a family?
Under utf8 the readers of plain nullability for the boundary rule are three, by grep of `startgate_needed`:
1. src/ir/nfa.c:1674/1677, the node: this change.
2. src/gen/emit_dfa.c:17676, ENG_ATTEMPT's `continue`: `^a|$` under utf8 still emits it. The stated reason for keeping the
   wide question (a give-up can observe which positions are attempted, internal.h:9231) holds for the VM; this site is the
   DFA emitter's own attempt loop. I did not establish whether it can give up, so this is SUSPECTED only. Trigger: a utf8 ENG_ATTEMPT row
   with an empty path through `$` whose cost is the `continue`; dropping it may also cost, since it skips attempts.
3. src/gen/emit_dfa.c:964, the offset-0 rule, one test per call and shared with the VM: leave.
A wider sibling, not utf8-only: `start_set.nullable` (src/facts/startset.c, read at src/gen/emit_dfa.c:9369 and :9506) erases
`$`, so `$|a` and `(?=a)|b` under --engine=vm stamp VM_START_SCAN none in byte and utf8 alike. Trigger: a VM-route pattern
with an empty path only at `$` in a loss list.

## PROBED-AND-HELD

All with -e utf8, --features all, SUBJECT against BASE; libpcre2 on well-formed text. Entries: search from every
position, match-here with captures at every position, find-all by rx_next. "Gate mover" = its C differs between BASE and a
subject copy with change 1 reverted (ANS/t1), so change 2 alone moved it. Pools: ANS/gen.py.

- Kit sweep, pool `one` (21 templates x 30 zero-width x 8 consuming, 5,040 lines, 5,039 distinct) and the first 4,000 of
  pool `two` (5 templates over pairs of the 30, shuffled): 9,039 patterns, 8,041 compiled, 998 refused by both,
  rc or message differences 0. Movers 1,369, of them 1,047 gate movers. Alphabet `a|\n|\xc3\xa9|\xa9` to length 4 (341
  texts, stray continuation bytes included): base-vs-subject 0, vs PCRE2 0.
  The 30 zero-width: `$ \Z \z (?m:$) \b \B (?m:^) ^ \G \K`, one-character lookaheads and lookbehinds of either sign over
  ASCII, high and mixed sets, `(?=aé) (?!a|é) (?<=a|éé) (?=$) (?!$) (?=a?$)`. Templates: alternation both ways,
  `?`, `+`, `{2}`, `(?>)`, capture, backreference, DEFINE call, recursion to a group, lookaround of the construct.
- Own driver ANS/drv.py (adds rx_next_n with k=1 and 3 against rx_next), random samples of 110 gate movers per flag set, 341
  texts each, 0 differences, 0 rx_next_n disagreements, 0 vs PCRE2: `-i` (102 movers), `--ucp` (108), `--ucp -i` (96),
  `-fno-startpos-guard` (110), `-fstartpos-guard=align` (110), `-futf-check` (110), `--no-captures` (110),
  `-fno-prefilter` (110), `--engine=dfa` (110). `--engine=vm`: 110 patterns, 0 movers (byte identical).
- VM hybrids: all 1,047 gate movers with -fprefilter: 847 refused (DFA patterns), 200 hybrids, texts to length 3 (85):
  0 differences. With -fprefilter-collapse: 18 movers to length 4, 0.
- `&` (--features all,bool-ops; 144 patterns, `$ \z \Z` in either operand, `&` and `& ~`, repeated and beside `$`): 126
  compiled, 17 movers, 5,797 texts, base-vs-subject 0, no internal error. PCRE2 is no oracle for `&` (it reads a
  literal). The parser refuses lookaround, `\b`, `(?m)` anchors, `\G` and `\K` inside `&`.
- Counted and larger shapes (162: `{65}`, `{1,40}`, nested counts, branch reset, lazy, possessive, `\W \p{L} [^\n]`,
  `(?s).`, high classes): 150 compiled, 82 movers, 27,962 texts, 0; again under `--ucp -i`, 82 movers, 0.
- Rev-end (the marked machines wrap with the same gate rule, src/core/compile.c:770): 13 bodies x 8 templates x `$ \Z \z`
  = 312 patterns, 312 compiled, DFA_SCAN rev-end on 309; 240 movers, 81,840 texts, 0 differences against BASE and PCRE2,
  the same again with -fno-rev-end. Which rev-end form each took was not recorded.
- Callouts and variables (192 emits, `(?C1)`, `${v}`, `(?=${v})`, `${v:-a}` beside 6 zero-width): all VM with no
  prefilter, 0 movers, so nothing to answer differently.
- The check: over every compile above no "internal error" on a valid pattern. By induction over the arms the two walks
  agree: `nullable_walk`'s false leaves (A_CLASS, A_EOL, A_CTX) are exactly where the machine walk stops, A_CTX is not
  touched by the lowering, `&` walks the left operand in both, the rev-end tail stops at its `\z`, and every erased node
  is a yes in the AST. The check is not idle: with plant S236 it fired on 140 of 500 random pool patterns.
- Machines without the wrap's gate: the reverse, match-here and retry machines start at the pattern's own start and never
  had one; the shared checkers wrap with GATE_NONE (src/opt/dfamemo.c:365).
- Spec claim "the start prefilter is chosen as under byte": 250 ASCII-only gate movers, DFA_PREFILTER equal in 249; the
  other, `\Z(?:(?![\x80-\x{10ffff}])|a)`, does not compile under byte.

NOT VERIFIED: compound artifacts' parts (none in my pools); conditionals, `\C`, `\R`, `\X` and newline verbs (the
parser refuses them today); `(*UCP)` as text (only --ucp was swept); callouts and variables were compared as C, never run.

## End

CRITIC COMPLETE
