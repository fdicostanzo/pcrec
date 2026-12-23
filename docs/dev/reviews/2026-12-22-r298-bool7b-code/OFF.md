# Critic OFF, round bool7b-code (r298)

## Findings

### OFF-1 CONFIRMED: a `.rxt` definition's own `features ... bool-ops` line is dropped in silence, and its `&` is then matched as text (severity: answer, for U7d; doc/design today; effort small; blast radius: .rxt definitions; src/parse/rxt_compose.c:483 `rc_bind`)
- Input (R/OFF/two/f.rxt): target `rx = m`; block `m` = `(?&d)` with `features all`; block `d` = `a&~b` with `features all,bool-ops`.
- Command: `kit.sh src subject f.rxt fm.c --emit-main`, gcc, run. Observed: rc 0, no message; the matcher finds `a&~b` at (0,4) and gives no match on `a`. The author's definition asked for the operator and got four literal characters.
- Reverse (R/OFF/two/g.rxt): `d` = `q&r` with `features all`, target `features all,bool-ops`: the definition's plain `&` BECOMES an operator (today refused: "a subroutine call into or inside '&' is not supported yet", offset 1). So a definition's `&` is read by its CALLER's list, never by its own line.
- Expected: docs/spec/pattern_language.md §7.13¶5 says "A `.rxt` definition that holds an operator is subject to the same refusals". The silent drop itself is BASE behaviour (BASE also ignores the line, even the then-unknown name `bool-ops`), but every module gate until now failed loudly when off ("requires module 'X'"). `bool-ops` is the first whose off state is plain text, so the ignored line now changes meaning without a message. `rc_bind`'s own comment (Q-W4) refuses a differing `encoding` for this very reason: "a directive that is silently dropped is a population nobody counts", and a definition should "mean the same thing in every file that binds it".
- Smallest fix: in `rc_bind`, beside the `encoding` test, resolve the definition's own `features` text when it has one and refuse when its by-name bit (`pcrec_by_name_mask()`) differs from the artifact's. Otherwise state in §7.13¶5 and rxt_format.md that the target's list alone decides. Siblings: one binding site; `encoding` is the only definition directive tested there.
- Needs a ruling before U7d: whether a definition WITHOUT a features line may have its `&` turned into an operator by the target.

### OFF-2 CONFIRMED: `match_api.md` still gives the old list grammar and the old meaning of `all` (severity: doc; effort trivial; docs/spec/match_api.md §8.2¶8 and :3071-3073 §6.3.11¶1)
- §8.2¶8, the library's contract for `features`: "a comma-separated module-name list ..., the frozen named set `"std1"` (D37), `"all"`, or `"none"`", i.e. alternatives. SUBJECT's library accepts `all,all`, `std1,quoting`, `all,bool-ops` (run in process, R/OFF/lib.subj.txt). lib/pcrec.h, cli.md §1.17 and pattern_language.md §2.3¶2 were updated; this was not.
- §6.3.11¶1: "Under `--features all` every module's name is listed": `bool-ops` is not (observed in the emitted `PCREC_FEATURE_MODULES`). Already untrue for `code-c`.
- Fix: one sentence each, pointing at cli.md §1.17. D80 wants the spec hunk in the same change.

### OFF-3 CONFIRMED: three more texts still say `all` is everything or that a set stands alone (severity: doc; effort trivial)
- docs/spec/pattern_language.md §7¶1: "Each module in this section has producers and is enabled by naming it in `--features` (or by `all`)". False for §7.13 on both counts: no `&` compiles and `all` does not enable it.
- docs/guide/features-and-modules.md: "a comma-separated list of module names, or one of three special values", "`all` — every module this build ships".
- cli/main.c:493-496, the `--features` help: "comma-separated names from --list-syntax's module column, a frozen named set ('std1'), 'all', or 'none'". It reads as alternatives and names no by-name module; `--help` is byte-identical to BASE. `--list-syntax` now shows a user `bool-ops`, and the help does not say that `all` leaves it out.
- Fix: one clause in each.

### OFF-4 CONFIRMED: rxt_format.md §1.3¶11's new sentence is wrong for `none` with `none` (severity: doc; trivial)
- Input: config `features none`, block `features none`. Observed on both trees: rc 1, "unknown module 'none' (names are ...; also 'all', 'none', ...)". The new sentence: "`none` on either side is refused where the other names anything". Here the other side names nothing and it is still refused.
- Fix: "`none` on either side is refused whenever both sides have a line".
- Same family, one line: cli.md §1.17¶1 says `PCREC_FEATURE_SET` is the set's name for exactly one set "and `explicit` for any other list". `none` (and the empty string) stamp `none`.

### OFF-5 CONFIRMED: `--explain` hides that the operators are not built, and does not know `&` or `~` (severity: doc/listing; small; src/dump/syntax_dump.c:1860)
- `pcrec --explain 'a&b'` prints "status known, an operator only with module 'bool-ops'; ordinary characters without it". Nothing in the output says that every pattern using it is refused; `--list-syntax` says `unbuilt`. The peer unbuilt row `(?[a])` prints "known, unimplemented — requires module 'extended-classes'". The guide says `--explain` tells "whether it's built".
- `pcrec --explain '&'` and `'~'` (with or without `--features all`): rc 1, "no construct matches '&' — it is either base syntax or not a construct pcrec knows", as on BASE. The two characters a user would ask about are not found; only the row's exact text `a&b` or `a&~b` is.
- Fix: put "unimplemented" in the off-plain status line while `PCREC_BOOL_BUILT` is 0. The lookup by bare character is optional.

## PROBED-AND-HELD

Expected answers are BASE's own output for the same command, compared over every file written, stdout, stderr and rc (R/OFF/pair.py), unless said otherwise.
- **Package-off identity, generated patterns: 920 pairs, 0 differences** (438 compiled or answered on both, 482 refused on both with the same text and offset). fuzz.py seed 1 (700 pairs, dense in constructs) and fuzz2.py seed 7 (220 pairs, simpler). Alphabet: literal `&`, `~`, `a&~b`, `\&`, `[&~]`, `\Q&~\E`; `$` plain, `(?m)`, quantified and inside lookarounds; one-character lookarounds that become context nodes, positive and negative; lookbehinds holding alternations, repeats, nested lookaheads and lookbehinds, captures, calls, backreferences; `\K`, callouts, atomic groups, conditionals. Options: byte and utf8, default, `--engine=dfa`, `--engine=vm`, `-fprefilter`, `-i`, `--no-captures`, `--emit-ir`, `--emit-facts`, `--count-groups`; features `all`, `std1` and one explicit list. This was compile-output identity; I ran no matchers.
- **The new offsets (`$`, context nodes) cannot show with the package off, by reading.** Readers of `Ast.reg_at` outside the `&` code: the earliest-DFA-excluding walk (these nodes carry no row and exclude nothing), the product-lookaround record (A_LOOK only), callout advice (calls only), and the island walks in nfa.c. The island walk takes only sets above the encoding's one-byte range, and `t3_ctx_applies` builds a context node only from a byte-expressible set; the start-anchor walk takes only kinds that read "no previous character".
- **`pcrec_ph_node`**: read against kindrow.def for all kinds; each kind lands on the answer its old arm gave (A_CALL is OWN and keeps its own wall arm).
- **Lookbehind walk**: `lj_push_kids` pushes last first at all call sites. In `lj_dupname` the old code pushed first to last, so its visiting order changed; it returns only a yes or no there. No difference in the fuzz.
- **Features list, CLI: 81 spellings, each with and without `--allow-code=c` (162 pairs).** Every spelling BASE accepted gives the same C, label and module list. Refusals move only for lists holding `all`, `std1` or `bool-ops`: the first bad member is now named (`all,x` names `x`, `all,` names `''`, `all,code-c` gives the code message). Spaces and case are refused as before. `all,all` and `std1,std1` work and stamp `explicit`. `none` in a list stays refused.
- **Library: 13 `features` values (NULL, "", none, std1, all, lists) by 5 patterns.** NULL, "", `none`, `std1`, `all`, `classes,modifiers` and `none,x` are identical to BASE; the new spellings match the CLI's behaviour.
- **`.rxt`: 24 config/block/`features only` combinations, each with and without CLI `--features all`, plus `--list-source` on each and 8 definition or lib files (104 pairs).** The only differences are unions holding `all`, `std1` or `bool-ops`. `features only` replaces correctly. The 2 lib files were refused on both trees for my own bad name (`lib.d`), so a definition read through `lib` was NOT exercised.
- **Enabling without naming**: `all`, `std1`, `-e utf8` and `--allow-code=c` do not enable it. One internal parse opens every bit (`cx->enabled_features = ~0u`, src/parse/definitions.c:464, the only such site), but its text is the fixed `\Z` definition, which holds neither character. The target-to-definition route is OFF-1.
- **Listings**: `--help`, `--version`, `--list-limits`, `--list-definitions`, `--list-axes`, `--list-cpu-targets`, 18 `--explain` queries and 6 `--probe-ask` constructs at 3 levels are unchanged. `--list-syntax` gains exactly the two rows, whose columns agree with registry.md.
- **`--count-groups`** with the package on agrees with cli.md §2.13 on `(a)&b` and `(?:a)&(b)` (judged as under `--no-captures`).
- `PCREC_FEATURE_MODULES` with `all,bool-ops` lists all 21 names, not truncated (buffer 512).

## End
CRITIC COMPLETE
