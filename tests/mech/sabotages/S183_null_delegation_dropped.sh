# S183 (S-FB5) — [DD-14.FB] `<prefix>_search_in` NO LONGER SPECIAL-CASES A NULL
# DESCRIPTOR.
#
# Spec §10.3 defines `buf == NULL` to be EXACTLY a call to the un-suffixed
# entry — "not '"'"'similar to'"'"', not '"'"'equivalent in observable behaviour'"'"' — the same
# call". Drop the line that makes it one and the `_in` entry dereferences a null
# descriptor'"'"'s fields, or (as here) binds a null pointer at capacity 0 and gives
# up on the first push. Either way the whole compatibility story of §10.3 —
# "one call site and a runtime choice" — is gone.
#
# THE OTHER HALF OF THE DELEGATION IS CHECKED STRUCTURALLY, NOT HERE, and the
# two halves need different instruments. This row is the delegation being
# DROPPED, which changes answers and a cell can see. The delegation being
# REVERSED (`<prefix>_search` implemented as `<prefix>_search_in(..., NULL)`)
# changes NO answer at all — it costs the `_in` entry its small stack frame,
# because it would then own the default arrays and C cannot declare a local
# conditionally — so tests/codegen'"'"'s [DD-14.FB] block asserts the direction on
# the emitted text instead.
#
# RE-ANCHORED 2026-08-26 (lane srAnchor): [OPT-1]'"'"'s two-tier default entry
# gave every un-suffixed entry its own `_deep`/fast-tier copy, so
# `"    %s_run_state run;\n"` -- this row'"'"'s old anchor start -- now occurs SIX
# times in emit_vm.c (the deep and fast bodies of the three default entries,
# plus the three `_in` siblings) instead of three. The anchor now starts one
# line later, at the `if (!buffers) return %s(subject, subject_length, ...)`
# delegation line itself, which is still unique to `<prefix>_search_in` (the
# match/match_caps `_in` siblings delegate with different argument lists) --
# SAB_COUNT stays 1.
# RE-ANCHORED 2026-12-09 (lane u3bc, [CHECKERS] U3 step 3d-C, the one twin
# rule): the emitter now names the entry through the one accessor
# (`pcrec_entry_call_name`), so the printf this row quoted was split around
# the name; the plant's defect and detector are unchanged.
# r204 CHECK-1 (lane u3bcfix): that re-anchor had the arms INVERTED (it dropped the
# match pair's line and kept the search's); swapped back so the plant drops
# `_search_in`'s NULL line, the S-FB5 line, as this header says.
SAB_ID="S183-null-delegation-dropped"
SAB_FILE="src/gen/emit_comb.c"
SAB_SUITES="harness framebuffer codegen"
SAB_HARNESS_TARGET="tests/recursion/framebuffer.rxt"
SAB_DESC="the emitted <prefix>_search_in drops its NULL-descriptor delegation line, so a NULL descriptor binds a null resume stack at capacity 0 instead of meaning 'use the stamped default'. Spec 10.3 defines the NULL case to BE the un-suffixed call"
SAB_DOC_FIGURE="PRE-VALIDATED (2026-08-25): DETECTED, 12pass/4fail -- every frames-buffer=null cell in the file crashes (exit 139), across all THREE patterns including the DFA-selected one, which also shows the null route reaching that engine's inert _in entry. No default or buffered cell is affected. RE-VALIDATED 2026-08-26 (lane srAnchor) after re-anchoring past [OPT-1]'s two-tier entry: run_sabotage_matrix.sh S183 -- DETECTED, corpus:4fail/12pass (the harness arm, unchanged 12pass/4fail signature), framebuf:10fail/5pass, codegen:1fail/104pass."
# [VAR] 2026-09-23: ANCHOR RE-DERIVED FROM THE LIVE SOURCE. The `_in` entry
# gained a trailing `const rx_var *vars, size_t nvars` pair on a var-bearing
# artifact — emitted through `pcrec_vars_param_text`/`_arg_text`, which read
# "" on every other artifact — so the emitter's format string and its argument
# list both moved. The plant is UNCHANGED in meaning: it still edits exactly
# the same emitted line, and the vars inserts are carried through verbatim in
# `SAB_AFTER`, so this row's population does not widen to var-bearing
# artifacts (its witness, tests/recursion/framebuffer.rxt, has no variable in
# it and the inserts are empty there).
# [COMPOUND] E0c 2026-10-16 (lane e0c): RE-ANCHORED. The VM's three `_in`
# writers moved to src/gen/emit_comb.c as ONE text for the `forward`
# combinator's CALLER binding (`fwd_in`), the per-entry differences in
# `fwd_sigs[]`; the emitted bytes are unchanged (E0c is zero-mover).
# The plant stays `<prefix>_search_in`-only: the NULL-descriptor line is
# dropped where the entry is the search and kept for the match pair.
SAB_COUNT=1
SAB_BEFORE='        "    if (!buffers) return ", p);
    pcrec_entry_call_name(cx, c, s->entry);
    pcrec_sb_printf(c, "(%s%s);\n", s->args, va);'
SAB_AFTER='        "%s", p, s->entry == PCREC_ENTRY_SEARCH ? "" : "    if (!buffers) return ");   /* SABOTAGE S183 */
    if (s->entry != PCREC_ENTRY_SEARCH) pcrec_entry_call_name(cx, c, s->entry);
    if (s->entry != PCREC_ENTRY_SEARCH) pcrec_sb_printf(c, "(%s%s);\n", s->args, va);'
