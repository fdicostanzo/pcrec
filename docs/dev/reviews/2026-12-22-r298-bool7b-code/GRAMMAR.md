# Critic GRAMMAR, round bool7b-code (r298)

## Findings

No wrong answer, no wrongly accepted program and no internal error was found. The findings are one wrong refusal of a legal spelling and six texts or offsets that are untrue. All are cheap. Commands: `R/GRAMMAR/try.py subject` on lines `opts<TAB>pattern` (default `--features all,bool-ops`).

### GRAMMAR-1 CONFIRMED: a refusal about text inside an inserted definition gives an offset into the definition without naming it, for rows empty, tilde, 1, 2, 9, 10 and 13 (severity: doc; effort small; every `.rxt` user of the package; src/opt/select_engine.c:739 `span_refuse`, src/parse/mod_boolops.c:166,170, src/parse/parse.c:1871,2259)
- Input: `s.rxt` = `target = caller`, `pattern xxxxxx(?>a|ab)c(?&two)(?:a&a)`, `name caller`, `pattern (?>b|bc)c`, `name two` (R/GRAMMAR/rxt.py).
- Observed: `s.rxt:3: target 'caller': this atomic group needs the VM engine, which cannot run '&' (pattern offset 0)`. Offset 0 of the caller is an `x`; the piece is the definition's. Same with two=`q\Kz` (offset 1), `(z)\1` (3), `zzzzzzzzz\bq` under `-e utf8 --ucp` (9, row 13), `a&` (2), `(?i)a&b` (5), `~a` (0), `a~` (1).
- Expected: docs/spec/pattern_language.md [7.13¶5], added by this unit: "A message about text inside a definition begins `definition 'NAME' (FILE:LINE): `". Only rows 3 and 4 do (span.c:196 `refuse`). Rows 5 to 8 cannot stand in a definition: row 4 answers first.
- A second half: in the program above the caller has its own atomic group at 6, yet the definition's at 0 is named. `earliest_atomic_visit` and `earliest_dfa_excl_visit` compare raw `reg_at` of two different texts; span.c's `hit_min` puts the caller's text first.
- Not new for the plain parser and `--engine=dfa`: BASE answers two=`(ab` with `missing closing )` at offset 0 and no name. So the new spec sentence is what is false.
- Smallest fix: make the spec sentence say which rows name the definition (an `&` in a filter, a call). Full fix: carry the definition with the hit in the select_engine.c rows (a walk like `check`'s, using `def_of`) and prefix parse refusals raised in a definition's sub-parse once, in the composer. Sites: 4 `says` functions, 4 parser refusals.

### GRAMMAR-2 CONFIRMED: an operand of an inline flag followed by `(?:)` is refused as empty, with the advice the user already followed (severity: answer, a legal program refused; effort one line; src/parse/parse.c:2258)
- Input: `a&(?i)(?:)` -> `'&' has an empty operand; write (?:) for the empty text (pattern offset 2)`. Also `(?i)(?:)&a` (offset 0).
- Expected: accepted (row 14 today) for `a&(?i)(?:)`; row 2 at the `&` for `(?i)(?:)&a`. [7.13¶2]: an operand may not "hold nothing but an option setting; `(?:)` spells the empty text".
- Contrast: `a&(?:)(?i)`, `a&(?i:)` and `a&(?:(?i))` are accepted.
- Cause: `p_cat` drops the later of two empties that carry nothing, so the flag's node (`not_repeatable`) is the one kept.
- Fix: when `p_cat` drops an empty next to another, keep the repeatable one (`a->not_repeatable &= b->not_repeatable`). That moves no byte with the package off, since nothing else reads the bit on a finished branch except a group's seal, which clears it (read, not run). One site. Found by the reference (6 of its 8 first differences).

### GRAMMAR-3 CONFIRMED: row 4 tells the user to write out a recursive group, when the group is a flattened chain (severity: doc; effort small; src/parse/mod_boolops.c `flatten`, read by src/opt/span.c `never_written_out`)
- Input: `x&(a&b(?1)?)` -> `... not supported yet; write the group out where it is called (pattern offset 6)`. Group 1 calls itself, so that never ends.
- Contrast: `x(a&b(?1)?)` and `x&(?:a&b(?R)?)` give no advice. Design row 4: "unless the call is recursive".
- Cause: flattening leaves group 1 around the chain's FIRST operand only, so the call in the second operand is no longer in `w->group[1]`.
- For later units: after `flatten`, an A_CAP's body is not the group's text any more. Any later reader of a group's body in a filter (row 4's lift, a resolved copy per call) is wrong here. Worth a line in `flatten`'s comment.
- Fix: withhold the advice when the call and its target lie in one chain, or decide recursion before flattening.

### GRAMMAR-4 CONFIRMED: row 2 does not name its earliest place after flattening (severity: doc; effort one line; src/parse/mod_boolops.c `flatten`, the `s->flag_at == NO_POS` line)
- Input: `a&(?s:b&c)&(?i)d&e` -> offset 16. `a&(?s:b&c)` alone -> offset 6, and that chain is still there.
- Expected: 6. `pcrec_bool_finish`'s comment: "each at its earliest place".
- Fix: take the smaller of the two offsets (`NO_POS` is the largest size_t, so a plain minimum works). One site.

### GRAMMAR-5 CONFIRMED: row 1's advice leads to another refusal when the lone complement is inside a filter or a lookbehind (severity: doc; effort small; src/parse/mod_boolops.c:166)
- `a&~(?:~b)` -> row 1 with "write (?s:.*)&~B". Followed: `a&~(?:(?s:.*)&~b)` -> row 3. Same for `a&(?:(?:~b)|c)` -> `a&(?:(?:(?s:.*)&~b)|c)` -> row 3.
- `(?<=~b)c` followed: `(?<=(?s:.*)&~b)c` -> `every alternative of a lookbehind must have a bounded length`.
- The advice works everywhere else I tried: alone, in an alternative, before more text, as a left operand.
- Fix: give the advice only when the chain stands outside every filter; `pcrec_bool_finish` already walks the tree. Or accept it and note it in the design's row.

### GRAMMAR-6 CONFIRMED: "this atomic group" is said of a possessive quantifier, and the spec says the cut "can matter" where it cannot (severity: doc; effort one line; src/opt/select_engine.c `sr_atomic`; docs/spec/pattern_language.md [7.13¶4])
- `a++&a` -> `this atomic group needs the VM engine` at offset 2, the `+`. The pattern has no atomic group. `--engine=dfa '(?:a|ab)++c'` says `possessive quantifier requires ...`: `node_why_text` has the noun.
- `(?>a)&a`, `(?>ab)(?:z&z)` and `(?>)(?:z&z)` are refused too. Their cuts have nothing to cut; the discharge only removes a cut around a repeat. The refusal is today's rule without `&` as well (`--engine=dfa '(?>a)z'` refuses), so only the spec's "whose cut can matter" is false.
- Fix: take the noun from the node's registry row; spec: "that pcrec could not remove".

### GRAMMAR-7 CONFIRMED: two texts that point the user the wrong way (severity: doc; effort small)
- `(?i)~b&a` and `a&(?i)~b` -> `'~' stands only at the start of an operand of '&'; write \~ for the character` (parse.c:1871). A `~` after a leading option setting looks like the start, and `\~` changes the meaning. The working form is `~(?i)b`. Suggested words: "... at the very start of an operand, before any option setting".
- `--callout 1:once '(a|ab)(?C1)(?:a&a)'` -> the callout pass speaks first: `... wrap it in (?>...)`. Followed, the program meets row 9. The design's bullet says a `once` callout is refused early only "with an `&` behind it", and "every other callout takes row 10"; this one takes neither. src/opt/callout.c; no `&` program can hold a callout, so asking `cx->span` before giving advice would do.

### GRAMMAR-8 SUSPECTED: a lookbehind whose filter bounds it is called unbounded (severity: doc; effort none now)
- `(?<=a+&b)c` -> `every alternative of a lookbehind must have a bounded length (this one is unbounded)`. The branch can match one character only. It follows the ruled "widths from the left operand alone", and row 10 would refuse the program anyway.
- What would confirm it: the VM route or widths under [FACT-READS]; then the text blocks a program that could run. Note it beside the widths bullet.

## PROBED-AND-HELD

**Reference** (R/GRAMMAR/ref.py: my own parser of the design's grammar, own flattening, rows, offsets, anchor gaps; R/GRAMMAR/dump.c reads the tree at the derivation hook through `kit.sh unit`).
- 9,500 generated programs over 5 seeds and 4 mixes (nesting to 2, chains to 3, `~`, captures, `\Q..\E`, `\E`, classes, 11 flag settings, scoped flags, free spacing and comments, quantifiers, all five edge anchors, `\G \b \K \1 (?1) (?R)`, atomics, lookaheads; `-i`, `--no-captures`). Row, whole text and offset compared for empty, tilde, 1 to 8 and 14; for 9 to 11 the offset must be such a piece and the order must hold.
- Real differences: GRAMMAR-2, -3, -4 only. Four more were my reference's errors (`(?^)` does not reset `(?U)`; a dropped `(?:)` beside a chain).
- Expected-row counts, all seeds: empty 1118, tilde 418, row 1 1312, row 2 1702, row 3 869, row 4 75, row 5 35, row 6 104, row 7 117, row 8 157, past row 8 3478.
- **Meaning**: for 3,331 programs that reached the hook, the ordered list of match ends at every start of 58 short subjects was computed from the original text (anchors judged on the stretch, no flattening) and from the dumped tree. 0 differences; 1,378 of them match something. This covers precedence, complement first, flattening with captures, flags leaking past `&`, and the resolver.
- Compile count: this is over the 2,500 cap. They are refused compiles, in process; few hundred accepted or CLI compiles besides.

**The (row, route) grid** (R/GRAMMAR/grid.out, lib.c, r2.py). Y = reached with that row's text.
| row | main, library | --emit-facts | --count-groups | --emit-ir | target with `use`, --list-callouts | in a called definition that holds the `&` | in a definition beside an `&` |
|---|---|---|---|---|---|---|---|
| empty, tilde, 1, 2 | Y | Y | Y | Y | same driver | Y, not named | Y, not named |
| 3 | Y | Y | Y | Y | same driver | Y, named | Y, named |
| 4 | Y | Y | Y | Y | same driver | Y, at the caller's call | Y |
| 5 to 8 | Y | Y | Y | Y | same driver | no: row 4 first | no: the piece is in no operand |
| 9, 10 | Y | Y | Y | Y | row 10 Y | no: row 4 first | Y, not named |
| 11 | Y | Y | no: captures are off there (documented) | Y | same driver | no: row 4 first | no: a called definition's groups are not live |
| 12 | Y | Y | no: engine and prefilter options are not read there | Y (always at least `--emit-ir`) | same driver | no: row 4 first | as main |
| 13 | Y | Y | no: answers row 14 | no: row 12 first | same driver | no: row 4 first | Y, not named |
| 14 | Y | Y | Y | no: row 12 first | Y | no: row 4 first | Y |
- "Same driver": a `use` line was run with row 14 and `--list-callouts FILE` with rows empty and 10; the rest is inferred.
- A compound's later part: not reachable for any row. `pcrec_compound_walk` (compile.c:3842) runs after the primary's engine selection, which refuses every `&` program. The definition route adds none: an uncalled definition is not parsed (`a&~` in one compiles).

**First row in table order**: held in the reference for all pairs of rows 1 to 8 and 9 to 11 that met. 11 before 12 and 12 before 13 were seen with `--emit-ir` only (`(a)&b`; `\b(?:a&b)` under `--ucp -e utf8`).

**VM claims are true**: 53 pieces placed before and after `(?:z&z)`, with and without `-e utf8 --ucp` (212 cells): `&` program passes rows 9 to 12 exactly when the piece alone compiles under `--engine=dfa --no-captures`. 0 mismatches.

**Advice followed**: row 2 with each of `i -i x xx s U n J aW` (not `m`, `r`); row 4 written out; row 11 `--no-captures`; row 13 `(?aW:\b)` and `(?aW:\B)`: all reach row 14. Exceptions are in the findings.

**Internal errors**: none. Tried to lose the `&` node between parse and selection: `{0}` groups, DEFINE, `&` in lookaheads with an empty branch (`(?=(?:a&b)|)x`), one-character lookaround bodies (`(?=[a]&[b])x`), unused definitions, `{0}+`. Conditionals, branch reset, comments, `\R`, `\X` and `(?[..])` are unbuilt modules and refuse first in their own true words.

**Other passes first**: unresolved names and numbers, duplicate names, `\K` in a lookaround, quantifier errors, repeat limits, lookbehind widths, trailing backslash, unbalanced groups: true texts, apart from GRAMMAR-7 and -8. `&` inside names, `${v:-a&b}`, `[a&&b]`, `[[:alpha:]&&[a]]` stays text.

Not covered: encodings other than byte beyond 14 hand cases; nesting-depth limits; the emitted meaning (nothing compiles).

## End
CRITIC COMPLETE
