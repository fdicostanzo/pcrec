# verify.md — round gfu1 (r143), verified INLINE by the coordinator

Every CONFIRMED finding that would change code is a quote/grep claim or a one-call plant repro, so no verifier agent
was launched (skill §6.2's inline option). Calls as run, at SUBJECT 4d5f7e45a; trees from the round kit.

## SLOT-1 (accessor missing; G2 grep) — HOLDS
`git -C worktrees/crit-gfu1 grep -nE 'u\.look\.row\b' -- src` lists readers at nfa.c:854, select_engine.c:232 and :252
outside ctxnode.c; `git grep -c pcrec_look_row_of -- src` prints nothing (0 files).

## SLOT-2 / CHECK-4 / HOUSE-4 (NULL row = SIGSEGV in selection) — HOLDS
`plants/S3686/tree/build/pcrec -p rx --features all -o o.c --pattern '(?=ab)'` -> rc 139 (Segmentation fault), no
diagnostic on stderr. nfa.c's "no lowering row" message is never reached.

## CHECK-1 (S3683 plant crashes every compile) — HOLDS
`plants/S3683/tree/build/pcrec ... --pattern 'abc'` -> rc 139; `'(?=ab)'` -> rc 139.

## CHECK-2 (S342 re-aim plants a different class) — HOLDS
BASE row: `SAB_AFTER='... continue;' -> 'return pcrec_ast_node(cx, A_EMPTY);'` (denied row = ERASED node, unsound).
SUBJECT row: `return false;` -> `return r->applies(cx, body, ev);` (the deny is ignored, sound A_CTX built).
`kit/stamps.sh TREE '(?<=a|b)x' -fno-ctx-node`: subject `RX_ENGINE "vm"`, base `"vm"`, plant:S342 `"dfa"`; tri.sh
answers AGREE on the plant (critic's run). The unsound class has no plant at SUBJECT.

## SLOT-6 (deleting `look-row` is invisible) — HOLDS (coordinator plant V1)
V1 = SUBJECT with the line `    { "look-row", ear_look,   ear_row },` deleted from select_engine.c (built from the
SUBJECT archive + review build/, binaries removed first; make rc 0). 7 patterns (`bar(?=baz)`, `a(?=b+c)|ab`,
`(?<=ab)c`, `(?!x)a`, `x(?<!ab|c)y`, `(?=a|bc)d`, `(?<!ab)c$`) x {default, --engine=dfa}: 14 compares of rc + stderr
+ emitted C (same basename, two dirs): 0 differ. `tri.sh 'bar(?=baz)' barx 0` on V1: vm, nomatch, AGREE.
So the A_LOOK falls to the `stamp` row and reads the registry's VM_ONLY: same answer, the "single source" is a tie.

## CHECK-6 (S746 == S1640) — HOLDS
`((?:a(?*!q)|aq)(?:xy){0,4}q)`: S746 plant C == S1640 plant C (cmp, same basename); both differ from SUBJECT.

## SLOT-5 (kindrow ERASE cell zeroed against §2.4) — HOLDS as a quote
§2.4 (S1640 bullet): "the cell is DELETED from the reader set (the kind-level default remains for `pcrec_ast_row`'s
generic readers, which do not reach `A_LOOK` after U1)". SUBJECT kindrow.def: `KIND_ROW(A_LOOK, ZERO, GATE, NONE, 0, BODY)`.
No reader reaches the cell (identity lens: nfa.c :637-641 and :842 only), so no byte moves; the hazard is latent.

## SLOT-4 (`why_of_node` derefs `n->reg` for an excluding node no longer selected by `reg`) — HOLDS by reading
select_engine.c `why_of_node`: `const RegRow *r = n->reg; *why_pos = n->reg_at; ... r->kind`; an A_LOOK now excludes
via `ear_row` regardless of `reg`. Latent: the only A_LOOK builder stamps (ctxnode.c `look_build_look`).

## HOUSE-1 (macro array guard is prose) — PARTLY
True that nothing but prose enforces it; but the tree's default flags are `-Wall -Wextra` (build log), and gcc's
`-Wall` includes `-Wsizeof-pointer-div`, so a pointer argument WARNS on plain `make` and fails `make strict`. The
`_Static_assert` would turn a warning into an error on every build: a nit, not a hole.

## CONTRACT-1 (tuning.md §2.32¶1 "two rows") — HOLDS as a quote (critic's citation; listing byte-identical).

## SLOT-7 (register row 19 still "open" with its three old sites) — HOLDS
`docs/dev/guide/architecture.md` at SUBJECT: row 19 unchanged (sites `pflw_walk compile.c:1622 ...`, status open).

## Not verified (doc-only or PLAN): CHECK-3, CHECK-5, CHECK-7 (= SLOT-3, by reading), CHECK-8 (SUSPECTED coverage),
SLOT-3 (by reading; agrees with CHECK-7 and HOUSE-2/-5), SLOT-8, SLOT-9, HOUSE-2/-3/-5/-6/-7.

VERIFY COMPLETE
