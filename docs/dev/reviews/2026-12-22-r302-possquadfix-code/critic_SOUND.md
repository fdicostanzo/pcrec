# CRITIC SOUND: possquadfix (r302)

## Findings

### SOUND-1 CONFIRMED (maintenance): the "no gate in it" shortcut is now a second copy of the node memo
`PCont.flat` + `PCont.first` (possessify.c, `pss_cat_step`, `ps_chain`), the `P->gates` counter and the counting in `pss_walk`'s A_CTX arm exist only to avoid folding an item again per level. The fix-up's `NodeRec.sum` (`ps_node`) now does that for every item, gate or not, so the shortcut is a special case of the kept summary and forces `pss_is_gate` to agree between two walks (its own comment: "The one test for the walk, which counts them, and the summary").
Run: plants/SOUND4 = subject with `if (!P->collect && !gate)` made never true. Commands `kit/work.sh subject|plants/SOUND4 SOUND/{k206,cat}.p`. Observed, whole-compile instructions: K206 at n=240 258.72 M -> 259.48 M (+0.3%, steps 4,612 -> 6,533, same 490,534 bytes); 4,000 optional letters under 240 star groups 1,862.8 M -> 1,866.5 M (+0.2%, RSS +0.4 MB, same refusal).
Expected: one mechanism. Effort: small (delete two fields, one counter, one parameter; sabotage rows that name them move). Blast radius: this file. Subject and reviewed have it; base has neither. No answer moves.

## PROBED-AND-HELD

No answer, byte, status or message defect found. Generators: SOUND/gen.py (families), SOUND/drill.py (part b); logs SOUND/batch{,3,4,5}.log; driver SOUND/diff1.py = kit/diff.py in one slot instead of four.

### (a) Generated patterns: 11,804 compiled on subject, reviewed, base: 0 moved (C, rc, stderr). 4,811 carried a possessive verdict and were compared with libpcre2, spans of every group: 0 wrong.
Pools: every string over the alphabet up to the length. A4 = {a, b, -, newline}, length 5, 1,365 subjects; A3 = {a, b, -}, length 6 (1,093) or 7 (3,280); U = {a, e-acute, k, s, -}, length 4, 781 subjects, -e utf8, about half with --ucp. About a quarter of the patterns of every family carry -i (drill: the cycle part only).

| family | engine | patterns | refused by all three | marked = compared | pool |
|---|---|---|---|---|---|
| nest (loops around one body, gates) | vm / auto | 900 / 250 | 0 / 0 | 707 / 190 | A4 |
| gates (alternations, sequences, levels) | vm / vm / auto | 900 / 900 / 300 | 0 | 302 / 302 / 99 | A4 |
| call (n), (R) | vm | 700 | 0 | 428 | A4 |
| define ({0} and DEFINE bodies) | vm / vm | 700 / 600 | 0 | 198 / 173 | A4 / A3 len 7 |
| cchain (call chains, far follow) | vm / vm / auto | 900 / 1,500 / 300 | 376 / 0 / 0 | 95 / 261 / 80 | A3 len 6 |
| ref (captures, cycles) | vm / auto | 700 / 250 | 0 / 0 | 546 / 198 | A4 |
| chain (2 to 90 references) | vm | 150 | 0 | 65 | A3 len 6 |
| dup ((?J), \k, (?&name)) | vm | 500 | 95 | 130 | A4 |
| look (loops and calls inside) | vm | 250 | 9 | 170 | A4 |
| cond | vm | 250 | 131 | 98 | A4 |
| mix | vm | 400 | 53 | 234 | A4 |
| utf (references, gates, folds) | vm | 250 | 18 | 161 | U |
| drill (part b) | vm | 1,104 | 5 | 374 | A4 |

Not compared: subjects where libpcre2 returned an error (recursion loop, limits) or pcrec returned a budget code: 70,521 and 1,559 subject runs, nearly all in call, define, look, cond.
Refused patterns: same rc and message in all three trees; whether PCRE2 refuses them too was NOT checked. cchain's 376 are a generator fault (a quantified `$` or `\b`), corrected before the 1,500 run.

LISTING: `--emit-ir` (runs `cont_fold`, the summary's own check) on 6,710 of the patterns and again with one or two `(?C1)` inserted at random (the survey under a hypothetical cut, callout.c `co_seal_same`): 13,420 pairs subject vs base, 11,312 accepted: rc, stderr and the whole listing identical, 0 internal errors.

### Controls: does the pool see an unsound pass?
- SOUND1 (`ps_or` drops the gates of the shorter list): 9 of 400 gates and 2 of 300 drills moved; 0 of 250 nest.
- SOUND2 (a position value answers a TEXT reading): 8 of 300 drills moved (3 are the internal error "A1 continuation disagrees with FOLLOW"), 2 of 400 ref.
- SOUND3 (the follow edge of a call context dropped): 0 of 300 drills, 7 of 400 and 4 of 500 cchain moved, and ONE wrong answer: `(?2)a-(?:(-a{1,2}-?)(b(?:(?1)|-)-?)){0}` -i on `b-aa-`, NOMATCH against (0,5).
- S5037 (the encl edge dropped): 10 of 400 and 11 of 500 cchain moved, no wrong answer.
So the BYTE arm is the strong one. The ANSWER arm caught one plant in four: its zero says little about a defect present in all three trees.

### (b) A kept value against a fresh one, from the code
- NodeRec.first, text vs position: REP/CAT/ALT are kept and read only with `text` false; a text reading never touches the record. A reference is kept in both readings, and its value is the same union of CAP(g) in both. Drill D1 (8 gates x 6 shapes); SOUND2 is the control.
- Group in progress / depth bound: a widened reference leaves by `widen`, which pops without `done`, so it is never kept. A position reading starts with no group in progress and depth 0, so every reference on it resolves; a group value that widened something inside is kept in PossCap.val exactly as in base. D2 (cycles, each group asked first, with and without -i), D3 (chains of 63, 64, 65, 66, 130, seven start groups, four base texts).
- Order of asking: the body is now walked before the verdict, but `first_of` of the body is still asked first and the chain's items were all asked by `pss_cat_step` earlier, so PossCap fills in base's order. D2, D3.
- Evidence flags a0_used/b_used: set by the first evaluation, never cleared in a walk; a kept read cannot be the first. The POSS_ARMS stamp is in the compared bytes.
- Survey, marking, shadow walks: each has its own zeroed `Pss`/`Fq`, so no record crosses an arm change or a tree rewrite (`dis_walk`, `co_seal_same`). D6, D7, the callout listings.
- Reused addresses: the arena frees nothing during a walk and no walk writes a child pointer. No tree-copy function (`*ast_copy|clone|dup`) in src/; a shared node would be harmless, both values belong to the node and the arms.
- Interned PGate: S(P) is a function of (fn, set) only (`pcrec_poss_ctx_admits`); a hash collision is chained and compared (`iv_eq`). D5 (49 gate pairs x 6 shapes).
- Marks: a list other than `P->marked` is marked afresh with a new number, and a shared tail is never written, only prepended to. PSum.wide drops the list and forces all bytes.
- P->hard: a failure (no model, conflict) of an inner body is one of every body around it because `gk_build` replays the same links, `{0}` included; each group's flag is restored. D4 (one group in several contexts), D7 (seven bad bodies beside, inside, after a good one).

### Standing questions
- Sibling left out: none found in the pass. `pcrec_uniq_iteration`'s other caller, revdet.c `rd_rep`, asks for outermost quantifiers only (`in_rep`), so it does not repeat per level. By reading only: revdet.c `rd_alt_disjoint` folds FIRST again per nested alternation, behind a body the automaton already held to 256 positions. Not measured.
- More general form: SOUND-1.

### Not covered
A reference run at length 7 (cd_ref) and a 500-pattern utf run were cut by my time limits and count for nothing above. PCREC_MAX_POSS_GATES' edge was not drilled. Verbs, variables (A_VAR) and `(?|` were not generated.

## End
CRITIC COMPLETE
