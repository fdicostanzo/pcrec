# Lane sumdocs: intersection, fixed-place groups and the rest in the summaries and user documents

## Summary
Summaries: three new (intersection, DFAs as code, one-pass `^`), captures rewritten, two shortened, testing gained one
line. User documents: the `&` capture sentences corrected to the spec, README and APPROACH got their lines, and
CHANGELOG [Unreleased] gained what 0.2.0-beta lacks (substitution templates, callouts and C code, variable lookbehind,
wrong-answer fixes). No contradiction between spec and compiler was found. Documents only.

## Summary tier
- New `intersection.md`, `dfa_code.md`, `caret_scan.md` (one-pass `^`, K271, compounds).
- `captures_tdfa.md` rewritten: default, `--engine=dfa`, not built, history.
- `checkers_lookaround.md`, `pred_mapping.md`: the intersection paragraphs are now pointers.
- `testing.md`: lane clean-up (D256, D226, D230). `INDEX.md`, `CLAUDE.md` updated.
- `dfa_code.md` says the finisher table is on lane/finc and NOT on main, and the one writer's units A, B are being built.
- Landed since 12-15 and left out as too small or journal matter: the slow-compile and out-of-memory bug series
  (K151 to K219), analyzer and input-file fixes, the rule hunt, the list of tied choices, scratch and check tooling,
  timing-night preparation, the wide-class architecture note (one line under [CHAR-DFA] only). The kit's work is
  already in `search_kit.md`, which did not drift and was not edited.
- `summary_lint.py` and `--drift`: 304 passed, 0 failed, 0 drift.

## User documents
- CHANGELOG [Unreleased]: Added (substitution, callouts/code-c, bounded variable lookbehind, `(*UTF)`, raisable
  limits, memfn/part-layout/measures options), Changed (lookarounds on the DFA, `\K` module, compounds, abi 55 to 121),
  Fixed (wrong answers and refusals of 0.2.0-beta).
- How the old faults were checked: the v0.2.0-beta compiler was built (`borrowtree`) and each repro run on both:

  - K93 `(a+)b(?1)a` on abaa: old nomatch, new 0..4
  - K94 `-i --ucp (\xe9)\1` on e9 c9: old nomatch, new 0..2
  - K115 `-e utf8 (?x)a<U+2028>b` on ab: old nomatch, new 0..2
  - K116 `-e utf8 (?<é>a)`: old refused, new compiles
  - K117 `\x{ 41}`: old refused, new compiles
  - K122 `(?U)a*+` on aaa: old 0..0, new 0..3
  - K123 `(?<=(?:ab|cd))x`: old internal error, new compiles
  - K125 `-e utf8 \400`: old refused, new compiles
  - K127 `(?<=(?R))x`: old compiled (no match), new refused
  - K128 `(?:()|a)+?b` on ab: group 1 old 0..0, new unset
  - K182 `(?<!b)XYZ(?:bXYZ)*c` on XYZbXYZc: old nomatch, new 0..8
  - K214 `(?>(a|ab){9})c`: old 0..19, new nomatch
  - K224 `--engine=dfa (?:\W{0,2}\b\w)+` on "   a": old out-of-bounds read (UBSan), new 1..4
  - K242 `-e utf8 (?m)^` from 1 over 61 0a a9: old 2..2, new nomatch
  - K258 `(?>a){8,}?c`: old 22..31, new 0..31
  - K262 `^(?=([a-z]+)+@)a(?=(@))` on 30 a: old steps give-up, new nomatch
  - K266 `(?:b(?:|())k){2}\1` on bkbk: old nomatch, new 0..4
  - K276 `(?:(?:((b)(b)a)|(c)){1}){1,3}?[a-c]d`: old frames give-up, new 0..9

- NOT checked against 0.2.0-beta: the bullets on slow or memory-hungry compiles and on `.rxt` files (taken from
  `docs/dev/known_issues.md`), and the older bullets already there apart from the three below. K277 and K275 (wrong
  answers) appeared and were fixed after the release, so they are not listed.
- README: a feature row for `A&B`; the engine row already named fixed-place groups and got one sentence on the rest.
- APPROACH.md: two "Today" notes (under the engine table and the component ladder).
- Guide: a "Capture groups" paragraph in `matching-two-conditions.md`.

## Sentences corrected
- CHANGELOG: "Such a pattern has no capture groups" -> it reports them where every one is at a fixed place or unset.
- Guide: "capture groups or backreferences, which a pattern with `&` cannot have" -> backreference, or a moving group.
- CHANGELOG, two Fixed bullets REMOVED as describing faults no release had: the `$`/`\Z` internal error (its witnesses
  compile on 0.2.0-beta) and the fault inside a compound part (compounds are newer than the release; checked by the
  spec only, which has no compound section at the tag).
- No spec sentence was found wrong.

## Examples run
Built compiler of this branch; `match a b` is the program's output.

```
$ pcrec --features all,bool-ops --pattern \b(?:\w+&~(?:if|else|while))\b   | subject if x
  match 3 4 ; NCAPS 1 ENGINE "dfa" VM_SEARCH - COMPOUND "none"
$ pcrec --features all,bool-ops --pattern \b(?:\w+&~(?:if|else|while))\b   | subject iffy
  match 0 4 ; NCAPS 1 ENGINE "dfa" VM_SEARCH - COMPOUND "none"
$ pcrec --features all,bool-ops --pattern \w+&~(?:if|else|while)   | subject if
  match 0 1 ; NCAPS 1 ENGINE "dfa" VM_SEARCH - COMPOUND "none"
$ pcrec --features all,bool-ops --pattern (?s:.*)&~.*x.*   | subject $'anx'
  match 0 3 ; NCAPS 1 ENGINE "dfa" VM_SEARCH - COMPOUND "none"
$ pcrec --features all,bool-ops --pattern (?s:.*)&~(?s:.*x.*)   | subject $'anx'
  match 0 2 ; NCAPS 1 ENGINE "dfa" VM_SEARCH - COMPOUND "none"
$ pcrec --features all,bool-ops --pattern ^\w+&~if$   | subject   foo
  match 2 5 ; NCAPS 1 ENGINE "dfa" VM_SEARCH - COMPOUND "none"
$ pcrec --features all,bool-ops --pattern ^(?:\w+&~if)$   | subject   foo
  nomatch ; NCAPS 1 ENGINE "dfa" VM_SEARCH - COMPOUND "none"
$ pcrec --features all,bool-ops --pattern ^(?:\w+&~if)$   | subject foo
  match 0 3 ; NCAPS 1 ENGINE "dfa" VM_SEARCH - COMPOUND "none"
$ pcrec --features all,bool-ops --pattern ^(?:\S{8,}&.*\d.*&.*[A-Z].*)$   | subject Secr3tpass
  match 0 10 ; NCAPS 1 ENGINE "dfa" VM_SEARCH - COMPOUND "none"
$ pcrec --features all,bool-ops --pattern ^(?:\S{8,}&.*\d.*&.*[A-Z].*)$   | subject secretpass
  nomatch ; NCAPS 1 ENGINE "dfa" VM_SEARCH - COMPOUND "none"
$ pcrec --features all,bool-ops --pattern (?m:^)(?:.*&.*ERROR.*&~.*healthcheck.*)(?m:$)   | subject an ERROR in healthcheck
  nomatch ; NCAPS 1 ENGINE "dfa" VM_SEARCH - COMPOUND "none"
$ pcrec --features all,bool-ops --pattern /\*(?:(?s:.*)&~(?s:.*\*/.*))\*/   | subject /* a */ x /* b */
  match 0 7 ; NCAPS 1 ENGINE "dfa" VM_SEARCH - COMPOUND "none"
$ pcrec --features all,bool-ops --pattern (a+)b&a*b   | subject aaab
  match 0 4 ; NCAPS 2 ENGINE "dfa" VM_SEARCH - COMPOUND "none"
$ pcrec --features all,bool-ops --pattern (c|a)b&.*   | subject abc
  match 0 2 ; NCAPS 2 ENGINE "dfa" VM_SEARCH - COMPOUND "none"
$ pcrec --features all,bool-ops --no-captures --pattern (c|a)b&.*   | subject ab
  match 0 2 ; NCAPS 1 ENGINE "dfa" VM_SEARCH - COMPOUND "none"
$ pcrec --features all,bool-ops --engine=dfa --pattern (c|a)b&.*   | subject ab
  match 0 2 ; NCAPS 2 ENGINE "dfa" VM_SEARCH - COMPOUND "none"
$ pcrec --pattern (\d{4})-(\d{2})   | subject 2024-05
  match 0 7 ; NCAPS 3 ENGINE "vm" VM_SEARCH "dfa" COMPOUND "none"
$ pcrec --pattern ([a-z]*)   | subject xy
  match 0 2 ; NCAPS 2 ENGINE "vm" VM_SEARCH "vm" COMPOUND "none"
$ pcrec --pattern (a+)b   | subject aaab
  match 0 4 ; NCAPS 2 ENGINE "vm" VM_SEARCH "dfa" COMPOUND "none"
$ pcrec --engine=dfa --pattern (a+)b   | subject aaab
  match 0 4 ; NCAPS 2 ENGINE "dfa" VM_SEARCH - COMPOUND "none"
$ pcrec --pattern (a+)\1b   | subject aaab
  REFUSED: pcrec: \1 (backreference/octal) requires module 'backrefs' (pattern offset 4)
$ pcrec --pattern (?:^a|b$)   | subject ab
  match 0 1 ; NCAPS 1 ENGINE "dfa" VM_SEARCH - COMPOUND "split"
$ pcrec --pattern (?:^a|b)$   | subject xxb
  match 2 3 ; NCAPS 1 ENGINE "dfa" VM_SEARCH - COMPOUND "split"
$ pcrec --pattern (?<=a{1,3})X   | subject aX
  REFUSED: pcrec: (?<...) requires module 'lookaround' (pattern offset 0)
$ pcrec --features match-start-reset --pattern a\Kb   | subject ab
  match 1 2 ; NCAPS 1 ENGINE "vm" VM_SEARCH "vm" COMPOUND "none"
$ pcrec --features assertions --pattern a\Kb   | subject ab
  REFUSED: pcrec: \K requires module 'match-start-reset' (pattern offset 1)
subst ok
/* Generated by pcrec 0.2.0-beta (abi 121). The subst SUPPORT UNIT
 * (docs/spec/subst_api.md section 10): include it anywhere for the
pcrec: (?C...) requires module 'code-c', which only the command-line option --allow-code=c (or the library's allow_code member) enables (pattern offset 5)
rc 0
$ pcrec --features all,bool-ops --pattern (a|bc)d&.*   | subject abcd
  match 1 4 ; NCAPS 2 ENGINE "dfa" VM_SEARCH - COMPOUND "none"
$ pcrec --features all,bool-ops --engine=dfa --pattern (a|bc)d&.*   | subject abcd
  match 1 4 ; NCAPS 2 ENGINE "dfa" VM_SEARCH - COMPOUND "none"
$ pcrec --features all,bool-ops --pattern (?m:^)(?:.*&.*ERROR.*&~.*healthcheck.*)(?m:$)   | subject an ERROR here
  match 0 13 ; NCAPS 1 ENGINE "dfa" VM_SEARCH - COMPOUND "none"
$ pcrec --features all --pattern (?<=a{1,3})X   | subject aaX
  match 2 3 ; NCAPS 1 ENGINE "dfa" VM_SEARCH - COMPOUND "none"
$ pcrec --pattern (a|bc)(\d+)   | subject abc12
  match 1 5 ; NCAPS 3 ENGINE "vm" VM_SEARCH "vm" COMPOUND "none"
$ pcrec --engine=dfa --pattern (a|bc)(\d+)   | subject abc12
  match 1 5 ; NCAPS 3 ENGINE "dfa" VM_SEARCH - COMPOUND "none"
$ pcrec -e utf8 --features all --pattern \b\w+\b   | subject aé
  match 0 1 ; NCAPS 1 ENGINE "dfa" VM_SEARCH - COMPOUND "none"
$ pcrec --features all,bool-ops --pattern (a)b&(c|a)b   | subject abc
  REFUSED: pcrec: captures need the VM engine, which cannot run '&'; pass --no-captures (pattern offset 5)
$ pcrec --features all,bool-ops --pattern (a|bc)\d+&.*   | subject abc12
  REFUSED: pcrec: captures need the VM engine, which cannot run '&'; pass --no-captures (pattern offset 0)
$ pcrec -e utf8 --pattern \w+   | subject é
  nomatch ; NCAPS 1 ENGINE "dfa" VM_SEARCH - COMPOUND "none"
$ pcrec -e utf8 --features std1,ucp --pattern \w+   | subject é
  nomatch ; NCAPS 1 ENGINE "dfa" VM_SEARCH - COMPOUND "none"
$ pcrec -e utf8 --ucp --features all --pattern \w+   | subject é
  match 0 2 ; NCAPS 1 ENGINE "dfa" VM_SEARCH - COMPOUND "none"
$ pcrec --features all,bool-ops --engine=dfa --pattern (a|bc)\d+&.*   | subject abc12
  REFUSED: pcrec: captures need the VM engine, which cannot run '&'; pass --no-captures (pattern offset 0)
$ pcrec --pattern \x{ 41 }   | subject A
  match 0 1 ; NCAPS 1 ENGINE "dfa" VM_SEARCH - COMPOUND "none"
$ pcrec --features callouts --pattern a(?C1)b   | subject a
  REFUSED: pcrec: --emit-main cannot define the binding rx_callout_1; link your own (pattern offset 1)
$ pcrec --features callouts --pattern a(?C"name")b   | subject a
  REFUSED: pcrec: --emit-main cannot define the binding rx_callout_name; link your own (pattern offset 1)
$ pcrec -e utf8 --pattern (*UTF)ab   | subject ab
  match 0 2 ; NCAPS 1 ENGINE "dfa" VM_SEARCH - COMPOUND "none"
$ pcrec --features all -fno-long-lookaround-dfa --pattern (?<=ab)c+   | subject abcc
  match 2 4 ; NCAPS 1 ENGINE "vm" VM_SEARCH "vm" COMPOUND "none"
$ pcrec --memfn=no-pres-ctx --pattern ab   | subject ab
  match 0 2 ; NCAPS 1 ENGINE "dfa" VM_SEARCH - COMPOUND "none"
$ pcrec --max-dfa-states-goto=20000 --pattern ab   | subject ab
  match 0 2 ; NCAPS 1 ENGINE "dfa" VM_SEARCH - COMPOUND "none"
5
# pcrec CPU targets (docs/spec/cli.md §2.16): every token the list of
# -fmemfn-simd=LIST accepts, all text the search-code kit's own.
code-c rc 0
```
Also: `--subst '${1}/$2'` wrote its C; `--emit-support` printed the unit; the `code-c` call without the grant is
refused and names `--allow-code=c`. The two `(?C..)` refusals above are `--emit-main`'s own (no callout to link).

## Left alone
- APPROACH.md's component ladder still gives lookaround to the VM; its "Today" note covers captures only, as briefed.
- `--help` says module `ucp` is "implied by -e utf8"; the module is enabled, not on (`cli.md` §1.7¶3). The 0.2.0-beta
  CHANGELOG section says the same; a released section was not edited.
- `docs/spec`, `src/`, `tests/`: untouched.

## STATE AT HANDOFF
STATE: done. Branch lane/sumdocs, committed. Rulings file: empty, no entry applied. Lints green (test-doc-lint,
test-claudemd-size, test-plan-lint, test-spec-history). No cloud run, nothing queued.
OWED: none
