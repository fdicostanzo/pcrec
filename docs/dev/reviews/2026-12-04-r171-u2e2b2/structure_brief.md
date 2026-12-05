# CRITIC structure (sonnet): u2e2b2 — PLAIN C AND EMITTED C AGAINST THE HOUSE RULES

Read $R/COMMON.md first (R=/var/tmp/pcrec-pcrec/scratch/crit-u2e2b2). Your dir: $R/structure. Budget: 200 runs.
You run NO plants. This is a READING lens: quote file:line for every claim.

THE ONE QUESTION: Do the subject's C (src/gen/emit_dfa.c, src/dump/axes_dump.c) and the C it EMITS follow
docs/dev/guide/ (coding.md, style.md, architecture.md, README.md) and the owner's directions?

(a) Plain C and emitted C. Duplication (the forward vs reverse window printf pair in `seed_emit_primed`; `dfa_prime_of`
called from three places; `prime_pool_names` asked twice per machine), altitude, tables used as if-chains (the
`dfa_prime_of` role map is a chained ternary over Job members: is it a declared table per the owner rule "decisions are
declared first-match tables, one table per slot", or is it fine?), side effects in predicates (`dfa_prime_of` both
answers and FAILS the compile; it is called from `prime_pool_emit` and `seed_emit_primed`), the `machines[]` list in
`prime_pool_emit` (a second hand list of Job machines: is there an existing list it should read?), the emitted
text's layout rules in coding.md (anchor columns, indentation, names describe behaviour D174, emitted comments).
The owner's two directions, verbatim: frame-unwind "I'd rather not have custom gotos everywhere" — does the subject
add gotos/labels to the emitted or compiler C? setjmp-memory "If you're putting another setjmp path be sure the
memory management is solid." — `pcrec_ctx_fail` (find what it does: longjmp?) is newly called from three emit-time
sites; what is allocated at those points (StrBuf, dfa_fragf, pool entries) and is it released on that path? Run one
lever compile that hits a new internal error under valgrind on plant:S4032's harness? NO — plants are the checks
lens's; instead read the code and, if you need a run, use kit/cc.sh subjectpe on a shape that reaches the error if
you can find one, else state it as read-only reasoning.
(b) The two standing questions: SIBLING OF A FAMILY (is `primed` the third member of a family that already has a
general form: e.g. other per-machine start tables, `seeded`'s `seed_byte`/`seed_cond`, the island's pooled tables,
the design's NOTED "one pooled static inline prime function per direction" with its trigger) and GENERAL FORM +
UNLOCKS (what general mechanism would this become, and which later units ((b)-(d), the landmark, A-REV) does it unlock;
name each with its trigger). Also: do the docs the subject touched (registry.md ¶3b, emitter_form.md AXIS D table,
tests/*/CLAUDE.md entries, the AXIS_DESC text) say what the code does?
Output: $R/structure/findings.md (exists; append). Deliver file $R/structure/deliver.txt.
