# Predicate-language manager: wake-up brief

Rewritten 2026-12-01, at a PAUSE of the twelfth session (the owner went afk). NOTHING IS IN FLIGHT on the
predicate side: no lane, no round, no cron. Committed docs win on any disagreement.

## State

- Branch `lane/pred-rev28` (worktree `worktrees/pred`); plan-lint, doc-lint, pred_doc_lint green.
- MAIN merged through P-48 (pushed 2d5053bca) and P-52 locally; it will merge the rest when its r120 closes.
- Main is designing the shared graph form: `docs/design/graph_form_arch.md` (lane/graphform-arch), its round r120;
  my predicate-needs review r121 is filed and delivered as P-55 (F1 closure must keep per-edge case marks, own flag
  survives; F3 a node's ORIGIN decides its evaluation point; F5 withdraws main's when-means-scope; F11 rewords
  vm-fallback-per-front-end). Main rules F1/F3/F5/F11 with r120. Owner questions from the note come through main.
- Standing direction (owner 2026-11-30): review every main design of a shared block for predicate needs before
  main rules it (memory pcrec-pred-reviews-main-designs; P-53; main agreed and recorded it on [GRAPH-FORM]).
- Build ownership: shared blocks = I specify needs, main builds and ORDERS, integrating into existing code as it
  goes (D193 add. 6 on main); predicate-particular blocks may be built by a predicate lane after a build go.

## Ruled 2026-11-30 / 12-01 (the record wins)

one-scope-rule; case-flag-by-spelling; graph-form-order (steps 1+2 done: findings doc + spikes, P-48);
first-set-test (building blocks, dependency phases); first-build-engine (b) (tag registers, label tests in the
product, the lookahead in the product in set 1; size policy a set-1 question; the VM an opt-in);
explicit-case-category = category 2; zero-in-set-one = set 1; who-orders-shared = confirm; effects-capture-category
= set 1 (plain request; the array request under construction). Observation (12-01): predictability, "i blame the
bizarre case insensitivity semantics"; my direction for category 2: case-folding a result spelled `any_case(...)`,
`(?i)` purely PCRE's on regex text (told as a direction, not asked).

## NOT FOLDED (the next fold)

- Into docs/design/predicates/: one-scope-rule, case-flag-by-spelling, r117's DOC items; file r117 (draft scratch
  crit-predconsist/review.md).
- Into building_blocks.md: explicit-case-category (cat 2), zero-in-set-one (match-so-far-zero to cat 1; the waived
  pair becomes an edge), effects-capture-category (effects-capture to cat 1, the array request split out to cat 2),
  who-orders-shared (confirmed). One fold lane can do both documents.

## Question queue (one per turn)

1. CLEAR TO ASK (main ruled r120, filed docs/dev/reviews/2026-11-30-r120-graph_form.md, pushed 8a0e410fc;
   revision lane graphform-arch2 applying r120+r121): ROUTED TO ME: unused-definition-error (main's Q3); Q4's cap half
   folds into size-policy; Q5 dropped. vm-scope ANSWERED 2026-12-01 (wide; specified by the program; default a lean); was: (did "the VM an opt-in" mean only the span checker, or the VM engine itself;
   combine with main's vm-fallback-per-front-end as reworded by r121 F11); size-policy (set 1).
2. and-edge-mark (now with r121's two-character witness `/(?i)${/ab/ & /(?-i)a./}/` on `AB`; category 2 now).
3. r117's list; widened-labels; look-label-past-stretch; the right side's labels one pass or two.
4. Main's own questions 1-2 (lookaround-pause-lift, compare-means) are MAIN's to ask; unused-definition-error is now mine (item 1).

## Housekeeping

- worktree `predref` has uncommitted changes (old): mine to resolve; look before touching.
- Worktrees predblocks1, predfix119 for main to prune after its merge.
- r114 F21 (no blank line inside a bullet lint clause) returned to me: pred_doc_lint code.

## Lessons

- A lane brief's ruling summary must quote the asked statement; my FREEZE-1 wording would have made a cycle.
- Run the plain-regex spelling before telling him a case answer (did so for hole-flags and quoted).
- Say "proposal" not "ruling" for words he did not give as an answer (P-51 nit).
