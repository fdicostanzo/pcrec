# S237 — [K53-SELRETRY] THE OPTIONAL-CONTRIBUTOR DROP RUNG NEVER FIRES.
#
# `compile_driver`'s retry loop drops the OPTIONAL anchored machine and
# re-emits when an emitted-size cap has refused an artifact carrying one
# (`docs/spec/limits.md` §8, "The optional-contributor drop"). Make its
# eligibility test constantly false and the rung stops existing: patterns that
# compile today go back to REFUSING, which is K53 restored.
#
# THE FAILURE IS A REFUSAL, WHICH SOUNDS LOUD AND IS NOT. The population is
# small, it is entirely outside the default axes most checks sweep at (the six
# `\p` names need `-e utf8` AND `--features unicode-props`; the eight corpus
# members are wide literal alternations from a `.rxtin` FIXTURE, not a `.rxt`
# corpus file), and a refusal is the state this tree spent four days regarding
# as normal for exactly these patterns. Nothing that compares ANSWERS can see
# it: a pattern that does not compile has no answers to disagree about.
#
# WHAT SEES IT: `tests/codegen/run_anchored_match.sh` §6a (the rung driven
# directly through a `-DPCREC_MAX_EMIT_BYTES=20000` reference compiler — three
# witnesses that must produce artifacts rather than diagnostics) and §5's
# size-drop FLOOR, which is the corpus-population half and is why that pin is
# a floor rather than the ceiling its overflow neighbour carries. The `utf8`
# corpus arm sees it too, as sixteen pattern-compile failures.
SAB_ID="S237-size-drop-rung-deleted"
SAB_FILE="src/core/compile.c"
SAB_SUITES="anchoredmatch"
SAB_DESC="compile_driver's optional-contributor drop rung is never eligible, so an emitted-size cap refuses artifacts that fit once the OPTIONAL anchored machine is dropped — the K53 defect restored (an optional machine deciding what pcrec accepts)"
SAB_DOC_FIGURE="docs/spec/limits.md 8's 'The optional-contributor drop'; docs/design/dfa_engine/anchored_match_unwrapped.md 5.2a; docs/dev/known_issues.md K53 RE-POINTED 2026-10-13 (lane mechwit, pre-fix UNREACHED on main 52c2c3917 since [START-LANDING] put the utf8 \\p{L} witness on 'landing'): reach probe = three-class property chains at the DEFAULT cap and flags; solo run DETECTED, reach:ok(2/2), anchoredmatch:10fail/18pass (planted tree: run_anchored_match.sh §6a x4, §6b, the new default-path §6d x4, §5 floor 1 of 6)."
SAB_COUNT=1
# REACH: does a pattern EXIST that this rung rescues? Read as the stamp the
# rung is the only writer of, on the row's own headline witness. If `\p{L}`
# under utf8 ever stops taking the rung — because a class-emission change made
# it fit unaided ([CLS-TREE]), or because the caps moved — this row is
# certifying nothing and says so rather than scoring.
SAB_REACH='"$PCREC" --no-captures --features all -e utf8 -p rx -o - --pattern "\p{L}\p{N}\p{Lu}" 2>/dev/null | grep -E "^#define RX_(ENGINE_SEL \"size-cap-retry\"|DFA_MATCH \"search-filter\")$"'
SAB_REACH_EXPECT='#define RX_ENGINE_SEL "size-cap-retry"
#define RX_DFA_MATCH "search-filter"'
# RE-AIMED 2026-10-10 (lane revbuild, [OPT-REVEND] L2): the drop rung gained the LR-S12 member-set clause; the plant still makes the rung never offered. Intent
# unchanged.
SAB_BEFORE='    return s->size_drop_rung == SDR_NONE &&
           s->cx->job && s->cx->job->anchored_ok &&
           pcrec_cand_drop_anchored_shrinks(s->cx);'
SAB_AFTER='    (void)s; return false;   /* SABOTAGE S237: the rung is never offered. */'
# RE-ANCHORED 2026-09-30 (lane pfdrop, D135): the size-cap ladder became ONE
# first-match table (`fit_rungs[]`, src/core/compile.c) and this rung's
# eligibility moved, conjunct for conjunct less the shared
# `cx.size_cap_refused` (now the walk's own guard), into its row's predicate
# `fit_anchored_applies`. Intent unchanged and re-verified: a constant
# `false` there makes the anchored-machine drop never taken, and only it —
# the walk falls through to the premul row exactly as the old chain did.
# RE-ANCHORED 2026-09-17 (lane k59rung): [K59-PREMUL] tightened this rung's
# own budget conjunct from `size_drop_rung < SDR_MAX` to
# `size_drop_rung == SDR_NONE` (SDR_MAX grew to 2 with the second rung, and
# the old spelling was only ever correct by the coincidence that
# `anchored_ok` also goes false once this rung fires -- see internal.h's
# own comment). Text only; intent unchanged and re-verified: `false;`
# still makes this rung never eligible, `drop_eligible` still governs
# ONLY the anchored-machine drop.
