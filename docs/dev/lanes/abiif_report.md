# abiif report

## Summary
Owner ruling "abi-interface: yes" (2026-12-09) recorded as D207; match_api.md
§6¶18/¶19 reworded in place (no renumbering, headings unchanged); 9 stale
readers fixed; memfn files, the root CLAUDE.md last row and two subst_api
sentences listed for the manager. STOP RULE checked: no test or script under
tests/ or scripts/ reads the ¶18/¶19 phrases. Checks: test-plan-lint PASS,
test-spec-history PASS (checks failed: 0), test-claudemd-size PASS (src/gen and
src/opt CLAUDE.md are near the 12 KB limit; wording kept to the minimum).

## Readers found
CONSISTENT (interface/scaffolding wording, or only a question/procedure):
- docs/spec/match_api.md ¶17 (abi = scaffolding as a whole), ¶20, ¶21
- docs/dev/lanes/BOILERPLATE.md:110, src/gen/CLAUDE.md:16 (scaffolding changes ARE a bump)
- docs/design/CLAUDE.md:30, :55; docs/design/findings/CLAUDE.md:40 (a note's bump is "next number at landing"; "whether that is an abi event")
- docs/dev/guide/architecture.md:337 (the ritual), :598 (GATE column vocabulary), :667
- .claude/skills/pcrec-architect SKILL.md:91,:99 and pcrec-critic SKILL.md:190 (vocabulary: "abi event" as a gate class, no rule stated)
- docs/dev/history/abi_changelog.md (records; not edited)
- "byte-exact" hits unrelated to the abi rule: match_api 1557/3707/4392, rxt_format.md, artsize_impl, optdial_size_sweep, probes
- docs/spec/subst_api.md §1¶4 ("An rx abi event therefore also retires every subst artifact") consistent as written
STALE, FIXED (all point at D207):
1. docs/spec/match_api.md ¶18, ¶19 (reworded)
2. docs/dev/guide/style.md:27 ("Any emitted byte is an abi event")
3. docs/dev/guide/addenda/kit.md:16-17 (a kit byte move bumps abi)
4. docs/dev/guide/critics.md:269 (checks "not an abi event" against ¶19)
5. docs/dev/guide/architecture.md:343 (remodel moves bytes -> joins an abi event)
6. src/opt/CLAUDE.md:57 ("Changing emitted text from any pass = abi bump")
7. src/enc/CLAUDE.md:101 (changing kit-rendered bytes is an abi event)
8. src/gen/CLAUDE.md:8 (delegated-site emit change = pcrec abi event)
9. docs/dev/lanes/RUNS.md:217 ("moves emitted bytes (an abi event)")
10. docs/testing.md:1593 ((B)'s pin "is by definition the commit that introduced the current abi"; now the commit that last moved the corpus's bytes, re-pinned at the same abi)
(Items 2-10 are nine readers plus the spec itself.)
STALE, NOT EDITED, for the manager:
- Root CLAUDE.md last situation row (line 96): "a kit byte move is a pcrec abi event in the same commit". Proposed: "a kit change that moves interface/scaffolding bytes is a pcrec abi event in the same commit; one that only changes search code is a re-pin, no abi step (D207)".
- memfn/CLAUDE.md:18 ("A kit byte move is a pcrec abi event in the SAME commit (Q36 ...)") and memfn/src/CLAUDE.md:8 ("where it moves a pcrec byte — is a pcrec abi event"), .claude/skills/pcrec-memfn-manager/SKILL.md:82-84 ("THE ONE EXCEPTION — the same-commit abi event"), D146/D147 text (decisions, unedited), memfn/docs/{requests,responses,journal}.md (ledgers, records). Proposed wording for the live rules: "A kit byte move that changes interface or scaffolding bytes is a pcrec abi event in the SAME commit (abi bump, re-pins, stamp values, spec hunk, G1 alpha); one that only changes search code is program-only: re-pin (arms.tsv, rxt pins), no abi step (D207). A split commit is still a delivery failure." Under the ruling the kit's arms.tsv re-pin still happens, the abi step does not.
- docs/spec/subst_api.md §10¶3 ("The unit's text is a reader of the abi number: a change to it is an abi event, and the identity gate pins its bytes"): ambiguous under D207 (support-unit text is not clearly interface or program). Left for a ruling; the support_id check (§3¶8) already catches text changes at one abi.
- tests/memfn/pins/{m6,n7}_target/CLAUDE.md ("its abi event"): records of two pin sets; left.

## Changes
docs/spec/match_api.md (¶18, ¶19), docs/dev/decisions.md (D207), the nine readers
above, docs/dev/dev_journal.md (one line). D207 states what a program-only
change moving a (B)-pinned file does: re-pin of (B) at the same abi, no abi
step, no abi_changelog entry; (B) now pins the last commit that moved corpus
bytes. Possible follow-up for the manager: tests/codegen's (B) structural check
requires equal `.abi` stamps only, so it still passes; nothing else needed.

## STATE AT HANDOFF
Rulings file abiif_rulings.md was empty at launch and at each checkpoint (no R-n
applied). All edits committed on lane/abiif. Nothing owed.
