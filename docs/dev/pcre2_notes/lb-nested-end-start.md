# lb-nested-end-start: lookbehind reach limit at a start offset in UTF mode

Question: in `(?<=(?=(?<!.))\s[^a]é)` on bytes `a \n b C3 A9` (5 bytes), UTF mode, why does a
match attempt with start offset 5 (subject end) give a match at 5,5, while earlier offsets
give none?

## Short answer

The 5,5 comes from an implementation property that the man page documents only in part. It is
not a rule of the matching language. In UTF mode, the interpreter keeps a lower limit for how far
back any lookbehind may step. That limit is NOT the subject start. It is the start offset moved
back by the pattern's maximum lookbehind (in characters, as PCRE2_INFO_MAXLOOKBEHIND reports).
The nested lookbehind adds no length to that figure. The real reach is therefore underestimated
by one character, and a lookbehind probing past the limit simply fails. Inside a negative
lookbehind, a failed step makes the assertion TRUE, even though a character does precede that
position. The result depends on the start offset, which is an inconsistency.

## Step by step (all READ unless marked)

1. Compile-time figure (READ, pcre2_compile.c:9795-9860, 9520-9560, 9620-9640). Each lookbehind
   branch records its own fixed length, and the pattern-wide maximum is the largest single branch
   length. A lookahead inside a lookbehind contributes zero length to the outer branch. A nested
   lookbehind contributes zero length too, and is only measured on its own (set at the end of the
   lookbehind-length routine around 9856). The figure is a max, not a sum along the nesting path.
   Here the outer branch `\s[^a]é` is 3 characters and the inner `.` is 1, so the figure is 3.
   The true furthest probe is 3 + 1 = 4 characters before the start. The comment at 9803-9806
   mentions an "extra" amount, but the code I read never adds it (READ at 9856). The ChangeLog has
   an old entry about nested-lookbehind handling (ChangeLog:1183); I did not read it in detail.
2. The man page (DOCUMENTED, doc/pcre2api.3:2575-2595, PCRE2_INFO_MAXLOOKBEHIND) says plainly
   that for nested lookbehinds the reported figure is too small. Its example is `(?<=a(?<=ba)c)`:
   reported 2, actual reach 3 earlier than the start. It calls the value "really only useful as a
   debugging tool". The same section warns about multi-segment matching.
3. Per-call limit (READ, pcre2_match.c:7095-7190). Before matching, if the subject is UTF and
   the UTF check is enabled (no PCRE2_NO_UTF_CHECK, or invalid-UTF support on), the matcher sets
   the lookbehind floor to the start offset, then walks back MAXLOOKBEHIND characters (stepping
   over continuation bytes, so a 2-byte é counts as one), stopping at the subject start. Only
   that region is validated. DOCUMENTED at doc/pcre2api.3:3098-3110: validation starts "at the
   length of the longest lookbehind before the starting offset". When UTF checking is skipped
   the floor stays at the subject start (pcre2_match.c:7099).
4. Back-step (READ, pcre2_match.c:6062-6096). At the start of each fixed-length lookbehind
   branch, in UTF mode the matcher steps back N characters one at a time. If the pointer is
   already at or below the floor, it fails the branch. This test uses the floor from step 3, not
   the subject start. In non-UTF mode the test uses the true subject start (6089). No relation to
   the start offset otherwise (INFERRED: the dot or `(?<!.)` itself has no separate bound; it is
   just a one-character back-step in the same way).
5. A failed back-step fails the lookbehind body. For `(?<!X)` that means the negative assertion
   succeeds (INFERRED from the general rule that a negative assertion is true when its body does
   not match; not traced line by line).

## Applying it to the observed case

Subject positions (bytes): a=0, \n=1, b=2, é=3-4, end=5.

- Start offset 5: the floor walks back 3 characters from 5: over é to 3, over b to 2, over \n
  to 1. Floor = byte 1. The outer lookbehind backs 3 characters from 5 to byte 1 (allowed:
  1 is not below the floor, and the checks pass at each step since pointer > floor until the
  last step lands on 1). It matches `\n`, `b`, `é`. The nested lookahead then runs at byte 1
  and its `(?<!.)` tries to step back one character from byte 1. The pointer is at the floor, so
  the step fails and the negative assertion is true. Whole pattern matches empty at 5,5.
  Without the floor, `a` precedes byte 1, `.` would match, `(?<!.)` would be false, and no match.
- Start offsets 0 to 3: the outer lookbehind body cannot match there (the characters before the offset are not newline, non-a, é in order), so no match. Offset 4 is inside é and is an error (bad UTF offset, pcre2_match.c:7143).
  (offset 3 walks back 3 characters to 0). Byte 0 is available for the nested step, so `(?<!.)` is
- This is predicted for any offset where the 3-character walk lands exactly one character after
  the subject start. Subject end is the only such offset here.

## What I could not reconcile

By this reading the ASCII analogue (one-byte letter instead of é, UTF on, UTF check on, start
offset at subject end) should ALSO match, because the floor logic counts characters, not bytes.
The observed "no match" for it is not explained by the interpreter code I read. Possible causes
(INFERRED, unverified): that run was not in UTF mode or had PCRE2_NO_UTF_CHECK (then the floor is the
subject start, no match); the subject had extra leading characters so the floor landed earlier; or
the JIT path was used for one run. The JIT lookbehind back-step logic was NOT read, only its
pre-check, which mirrors the interpreter's (pcre2_match.c:7001-7062). Test on a writer's side:
run the ASCII analogue with and without PCRE2_NO_UTF_CHECK and PCRE2_NO_JIT to see which it is.

## Verdict for the writer

- Not a documented language rule. The documented part is only that PCRE2_INFO_MAXLOOKBEHIND
  understates nested reach (doc/pcre2api.3:2586-2591) and that UTF checking begins that many
  characters before the offset (3098-3110). That the floor also limits the step is READ in the
  matcher (6076-6079).
- It is an implementation inconsistency: results for a pattern with nested lookbehind depend on
  the start offset in UTF mode. Pcrec choosing "compatible unless a PCRE2 bug" should treat the
  subject-start behaviour (no match) as the semantic, and this as a quirk.
- Where the floor is the subject start (non-UTF, UTF check skipped, or offsets large enough that
  the walk reaches the start) the answer is the ordinary one: no match.

## Examples a test could use

- `(?<=(?=(?<!.))\s[^a]é)`, UTF, subject `a\nbé`, start offset 5: match (5,5) per this reading.
  Start offsets 0 to 3: no match. Offset 4: bad-offset error.
- The same with PCRE2_NO_UTF_CHECK, non-JIT: no match at 5 (floor = subject start; READ at 7099
  but not run).

## Not checked

JIT back-step code; the ChangeLog entry details; whether a match-start optimisation skips the
attempt entirely; actual execution (nothing is run).

## Cited by

(none yet; the manager fills this in when code leans on the note)
