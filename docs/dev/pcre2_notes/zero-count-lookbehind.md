# zero-count-lookbehind: why `(?<=(?:a+){0}x)y` is refused (error 125)

Tag pcre2-10.46. All file names are under src/ unless noted. Claims are marked READ (seen in source), DOC (man page or ChangeLog), INFERRED.

## Short answer

1. A group quantified `{0}` is NOT dropped from the compiled pattern. The compiler keeps the whole body and puts a "skip this group when executed inline" marker in front of it, so that subroutine calls and references to the group (or to groups nested in it) still work. (READ pcre2_compile.c:7385-7413; DOC doc/pcre2pattern.3:2195-2208 says items with `{0}` are omitted except parenthesized groups.)
2. The lookbehind length walk is a prepass over the parsed pattern (not the compiled code). For any inline group it FIRST measures the group's body, and only afterwards sees the following quantifier. If the body is unbounded, the walk fails at that moment, before the `{0}` is ever looked at. So the `{0}` does not rescue the lookbehind. (READ pcre2_compile.c:9702-9716 for the group, 9728-9750 for the quantifier.)
3. The walk does not skip, and does not treat as unbounded, a `{0}` group as such. It measures the body like any group; a bounded body is later cancelled by the zero quantifier; an unbounded body is an error. The refusal is a by-product of the order of operations, not a stated design intent (see d).

## Detail

### The length walk, step by step (READ pcre2_compile.c:9385-9790)

The walk takes one branch of the lookbehind and scans its parsed items left to right, keeping a running maximum length, a running minimum length, and the length (max and min) of the most recent item.
- A literal, class, dot, or most escapes adds 1 (the newline-sequence escape adds 1 to 2); the extended-grapheme escape fails; lookaheads add nothing (their inner lookbehinds are checked separately); a nested lookbehind adds nothing but has its own lengths set.
- A capture group, non-capturing group, atomic group, script run, or conditional is handled by "measure the group now": it recursively walks every alternative in the group, takes the longest as the group's max and the shortest as its min, and adds that to the branch (9702-9716, and the group walker at 9311-9362). Any failure inside returns failure at once (9713).
- Only AFTER an item has been added does the walk reach a following quantifier. For a bounded quantifier it recomputes: with maximum 0 it subtracts the last item's max length from the running max; with minimum 0 it subtracts the last item's min from the running min; otherwise it adds (count-1) further copies. An unbounded quantifier (`*`, `+`, `{n,}`) falls into the "not fixed length" failure (9728-9759, with `?` treated as min 0 max 1 at 9718-9723).
- So the zero quantifier is purely an "undo" of an addition already made. The addition must therefore have succeeded first.
- The failure sets the "not fixed length" error; the lookbehind-level routine keeps that code, and the public error for it is 125 (READ 9757, 9845-9851). (The error number-to-text mapping 125 = "length of lookbehind assertion is not limited" is from the task statement; I did not re-verify it in pcre2_error.c.)

### Example results (derived from the above; INFERRED from reading, not run)
- `(?<=(?:a+){0}x)y` : error 125. The group body `a+` is unbounded, so measuring the group fails before `{0}` is seen.
- `(?<=(?:a){0}x)y` : OK. Group measured as 1, `{0}` subtracts 1, then `x` adds 1: lookbehind length 1. (DOC ChangeLog:2032-2033 (10.3x series entry 12b): "{0} can now be used after a group in a lookbehind assertion; previously this caused an 'assertion is not fixed length' error".) So support for `{0}` was added deliberately, but only through the subtract-after-measure route.
- `(?<=a+{0}x)y` was not examined (quantifier-after-quantifier parse behaviour not checked).

### (a) `{0,0}` and capturing `(a+){0}`
READ: the parser turns `{0}`, `{0,0}` both into the same min/max-counted quantifier item with min 0 and max 0 (pcre2_compile.c:3625-3640 reads counts; 9728-9735 consumes them). The walk cannot tell them apart. Likewise a capturing group goes through the same measure-first path as a non-capturing one (9702-9716). So `(?<=(a+){0}x)y` and `(?<=(?:a+){0,0}x)y` both fail with 125; `(?<=(a){0}x)y` is fine. Capturing groups additionally cache their measured length (fixed/not fixed) in a per-group-number table, so a failure on `(a+)` is remembered (9325-9335, 9350-9361). INFERRED: this cache only affects speed, not the outcome.
Compile side for `{0}` on a group, identical for capturing or not: skip-marker kept, body kept (READ 7385-7413). For single-item (non-group) things like a literal, class or backreference, `{0}` removes the item entirely (READ 7230-7241); that is the case the doc sentence at pattern.3:2207 refers to.

### (b) Subroutine call inside the lookbehind into a `{0}` group
READ: a numbered or named call (9566-9674) finds the called group's opening in the whole parsed pattern, refuses it if the call is lexically inside that group or if the group is already being measured by an outer call (local or mutual recursion, reported as not fixed), then measures the called group's body with the group walker and uses that as the call's length. Call to group 0 (whole-pattern recursion) is refused (9641).
So the length comes from the called body, regardless of whether that body also sits under `{0}` earlier in the lookbehind.
- `(?<=(a){0}(?1)x)y` : OK. First item `(a)` measured 1, `{0}` subtracts it; call `(?1)` adds 1; `x` adds 1: length 2. Subject `aay` matches at the y; `ay` does not.
- `(?<=(a+){0}(?1)x)y` : error 125, and it would fail even without the `(?1)`: the inline `(a+)` is measured first and is unbounded. The call would also fail on its own, since the called body is unbounded.
- Practical consequence (INFERRED): a `{0}` group used as a definition inside a lookbehind works only if its body is itself bounded; for bounded bodies PCRE2 lets you call it. An unbounded body can never be defined inside a lookbehind through `{0}`.
- Note a definition placed OUTSIDE the lookbehind and called from within it is measured through the call path only, and works if bounded: e.g. `(a){0}(?<=(?1)x)y` is OK by this reading (INFERRED, not run).

### (c) `(?(DEFINE)...)` inside a lookbehind
Different treatment. READ pcre2_compile.c:9676-9682: on seeing the define-condition the walk jumps straight to the matching closing parenthesis without measuring anything, and adds nothing. So `(?<=(?(DEFINE)(a+))x)y` is accepted (length 1) even though the body is unbounded, while `(?<=(?:a+){0}x)y` is refused. INFERRED from the code, not run. DOC: ChangeLog:1024-1026 (10.2x entry 14) says such a group "should be skipped, as it does not contribute to the length", and pattern.3 (the "Defining capture groups for use by reference only" section, near 3145-3150) describes DEFINE as an always-false condition. The comment at 9676-9678 states the intent: "never obeyed inline".
The lookbehind walk still skips it even though the matcher keeps it for callers. A call into a DEFINE group from within the lookbehind measures the body like (b) and still needs bounded length.

### (d) Stated reason?
No comment or ChangeLog text states that unbounded `{0}` groups must be refused as a goal. READ the comments at 9370-9372, 9725-9726 ("Exact repetition is OK; variable repetition is not. A repetition of zero must subtract the length that has already been added") and the ChangeLog item at 2032. The design is: `{0}` is supported by subtracting what was added. That the body must be measurable first is a consequence of the single-pass left-to-right structure, with the quantifier discovered only after the item. INFERRED: a by-product, not intent. The DEFINE special case shows the authors did skip-whole-group when they thought of it; no equivalent look-ahead-for-`{0}` exists. Man-page text for lookbehinds (pattern.3:2696-2760) does not mention `{0}` at all (grep for "{0}" in that file only hit 2195-2207).

## Not checked
Behaviour of the matcher on the kept body; the DFA matcher; error-number text mapping; whether the parser rewrites `{0}` after a group at an earlier stage (the pattern-lookahead at 6070-6100 and 6677 uses quantifier ranges for other purposes, not read). No example was run.

## Cited by
(none yet; the manager fills this in when code leans on the note)
