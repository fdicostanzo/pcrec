# CRITIC ANSWERS: bool7d (r309)

## Findings

### ANSWERS-1 CONFIRMED: a scan edge that lands on DEAD steps the table from the dead sentinel: an out-of-bounds read, then a crash or a wrong answer (severity: answer, PRE-EXISTING on BASE and without `&`; effort: small; blast radius: every DFA artifact with `C{0,k}[^C]`-shaped text, abi unchanged but emitted bytes of those artifacts move; src/gen/emit_dfa.c:14689-14691, with the loop's `goto ..scan_views` in emit_scan_loop)

Not a bug of U7d. An `&` program reaches it exactly as an ordinary one does, and my pool found it on one.

| tree | program, options | subject | entry | observed (gcc -g -fsanitize=address) | true answer |
|---|---|---|---|---|---|
| base | `k?[^k]a` | `kka` | match at 0 | SEGV in `z0_anchored_step`; SEGV at -O2 with no sanitizer too | -1 |
| base | ` ?[^ ]+` | two spaces, `x a` | match at 0 | SEGV in `z0_anchored_step` | -1 |
| base | `a{0,3}[^a]` | `aaaax` | match at 0 | SEGV in `z0_anchored_step` | -1 |
| base | `a{0,3}[^a]`, `-fno-scan-edge` | `aaaax` | match at 0, search | -1, (1,5): right | -1, (1,5) |
| base | `(?:[^k]k{0,2})?b` | `ckkkb` | SEARCH from 0 | SEGV in `z0_reverse_step` | (4,5) |
| subject | `a{0,3}[^a]&~b` | `aaaax` | match at 0 | SEGV in `z0_anchored_step` | -1 |
| subject | `k?(?:(?:(?:a\|a*?\|(?:a\|b))&(?:a\|k\|b))*?){0,3}[^k]+?(?:k\|a){1,2}`, `-i -fno-landmark-walk` | `kka` | match, match_in, match_caps at 0 | **3, a wrong match** (plain -O0, one TU of 40 artifacts; what the stray read finds decides); a SEGV alone in its TU | -1 |

- Command: `kit.sh run -- R/ANSWERS/one.py HEXSUBJECT [opts] -- PATTERN` (`PCTREE=R/base` for the base tree).
- Mechanism. For `k?[^k]a` the emitted anchored loop holds `if (scan_run_length == 2UL) { anchored_state = 65535; }` and then `goto z0_anchored_scan_views;`, whose next act is `transitions[65535 + class]` on a 9-cell table. The chain has a live exit (`[^k]`) and a dead landing: `collect` (src/opt/scanedge.c, after "Precondition (4)") admits `f < 0`, and `emit_scan_edge` writes `dead_cell` for `nx < 0`. The loop's own dead test stands before the edge block, so nothing tests the state the edge wrote.
- It needs the run of C to reach the full span with one more byte after it. The forward search machine normally has no dead landing (a match may start anywhere), so the match entries (`match`, `match_in`, `match_caps`, `match_caps_in`: same body) and the reverse pass of `search` are where I saw it. `next` and `next_n` run the same search body; I did not reproduce there.
- House rule broken: K176/K185's, "no step from the dead sentinel". This is a third writer of the state variable that the rule's two checks do not cover.
- Smallest fix: where `nx < 0`, emit `break;` after the accept record instead of storing the dead cell (the block sits directly in the walk's `for (;;)`). Refusing the chain where `f < 0` in `collect` also works and costs those edges. Sibling sites: `grep -n 'dead_cell' src/gen/emit_dfa.c` has 10 lines, of which :14690 is the only store that a table step follows inside a walk; :16097, :16098, :16180 are rev-end seed cells, which I read by name only.
- Check to add: a run one longer than the span, on match-here and on a reverse pass, under ASan.

No finding against the subject itself: no answer of an `&` program differed from the design's definition for a reason that U7d owns.

## PROBED-AND-HELD

**Expected answers.** My own judge (R/ANSWERS/drv.h, lib.py): libpcre2-8 driven from C, not ctypes (same library, for speed). A is captured, a callout after it tests each filter as `\A(?:B)\z` on the stretch and fails to backtrack. `^`/`\A` in the left operand are callouts that compare with the stretch's start; `$`/`\Z`/`\z` are recorded inside a DEFINE'd group and checked at the stretch's end. Auto-possess, start optimizations and dotstar anchoring are off. I opened neither tests/bool_ops/span_answers.py nor checkers_model (their diff hunks were in my first `git diff --stat` by name only).

- The judge alone against the design's semantics table, 12 rows, WHOLE and FIND-ALL, in both of its encodings of the left operand: 48 of 48 right. The SEARCHED column is the first FIND-ALL entry.
- Controls: against plant S5093 (a filter read as rejecting the empty text) the pool raised 9 wrong-answer lines in 80 programs. Plants S5091 and S3996 fail at compile time with internal errors (1,366 and 3,595), so they say nothing about the judge.

**Pool** (generated, distinct program and options): 2,600 accepted, 74 more by hand; about 2,980 of 3,000 compiles used, plants and reductions included.

- Every start position was tried on subjects under 14 bytes, about every ninth of the length on longer ones. Entries: search, match, match_caps and their _in forms, next, next_n with k = 1, 2, 3, 7, 600. Find-all ran from starts 0, 1, 2 and the middle only.
- Subjects end at a guard page. All words to length 3 to 6 over 2 to 6 letters, 62 random ones per program, longest 901 bytes. Patterns 3 to 160 bytes.
- 2,401 of the programs were run a second time against an alphabet holding every letter the generator writes: 268 million checks, one program wrong (ANSWERS-1). One batch of 40 timed out there after its first program, so 39 more have only their first run, on a smaller alphabet. I take the cause to be my judge backtracking on nested counted loops, not confirmed.
- The judge gave up (match limit) on some searches; those are skipped, not counted as agreement: 830 match-limit errors in 268 million checks of the second run.

**Route stamps of the 2,600 generated programs**

| stamp | counts |
|---|---|
| DFA_SCAN | empty 955, unanchored 909, attempt 289, cover 224, rev-end 214, landmark-walk 9 |
| DFA_PREFILTER | none 2131, byte-class 219, memchr 83, byte-class-bounded 52, handoff 41, offset-set 36, memchr-bounded 25, run-pinned 7, offset-set-bounded 4, first-memchr-bounded 1, first-class-bounded 1 |
| DFA_START | attempt-start 1468, reverse-pass 756, pinned 366, end-minus-width 8, landing 2 |
| DFA_MATCH | unwrapped 1306, nomatch 955, search-filter 339 |
| ITER_RETRY | none 1965, retry 635 |

37% are `empty` programs: a random filter often shares no word with its left operand. So 160 of the 2,600 were chosen by the judge first (a filter rejects a path and a later path wins); their routes were unanchored 80, cover 39, rev-end 29, attempt 8, landmark-walk 4. Thin: landmark-walk, landing, end-minus-width, run-pinned, end window (19).

**Options**: byte, `-e utf8` (with and without `--ucp`), `-i`, `--ucp`, `--no-captures`, --tune -2 to 2, `--engine=dfa`, `--size-cap=refuse`, `-fcomments`, 15 public deny flags and 12 internal levers, up to 6 at once.

**Shapes**: `&` in sequences, loops, alternatives and inside a left operand; complements first; `A&(?:B&C)`; anchors at operand edges; `^ $ \z \Z \A \G \b \B (?m:^) (?m:$)`, lookbehinds, lookaheads and dischargeable atomic groups beside. By hand: 17 loops and alternations whose later paths matter only under a filter (`(?:|a)*`, `(?:a??){1,3}?`), 10 readings of `rejects_empty` (`~x{0}`, `&$`, `~^`, `~(?:a^)`), empty-rejecting `&` in loops and options, captures under `--no-captures`, `(?i)` reaching a later branch, `[ab]*a[ab]{9}&~..`.

**Empty matches**: find-all agreed for `"none"` and `"retry"` alike, so no artifact without a retry machine lost a match here.

**Ill-formed UTF-8**: three differences from libpcre2, none from `&`. Two are stated in match_api.md §3.8¶2a and §9.3 (the anchored retry, the anchored entries), and the judge follows pcrec there. The third is an empty match at `n` when only ill-formed bytes precede it (`\z` on `\xff`: pcrec (1,1), libpcre2 none). BASE gives it for plain `\z`, `(?:a?)$`, `a*\Z`; I found no sentence for it in §9.3. The driver counts these apart and does not judge them.

**Not covered**: newline conventions (`(*CRLF)` and the others are refused: "requires module 'verbs'"); `-futf-check`; `-fstartpos-guard=align`; `-fmemfn-simd`; `.rxt` sources. No artifact was shown to have shipped through a size-ladder retry: two generated programs were refused for size or work, and `--size-cap=refuse` ran on about 100 programs without a difference.

## End
CRITIC COMPLETE
