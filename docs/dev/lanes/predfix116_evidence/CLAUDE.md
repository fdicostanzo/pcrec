# docs/dev/lanes/predfix116_evidence/ — lane predfix116's evidence

Evidence for docs/dev/lanes/predfix116_report.md: review r116's FIX-NOW set, as the manager ruled it, applied to
the predicate documents (record "2026-11-30 MANAGER — review r116 (predfold1132): the dispositions, ruled; no owner
words"). Design evidence only. Nothing here rules, and no check under `make` reads it.

## Files

- `predfix116_model.py` is a STANDALONE python3 model, the successor of
  `../predfold1132_evidence/predfold1132_model.py`.
  - It LOADS predfold1132's model unchanged, up to its checks (the line `# ==... the checks`), plus its
    `spell1132` reader and its successor key code (predfix90's `red_key10`, predfold1130's CANON1130) verbatim;
    the older models load through it.
  - RESOLVE116 changes predfold1132's RESOLVE1132 in two places, switch `X116[0]` (off: predfold1132 as merged,
    the control): (F-5) the unstated prefilter is removed, so under an explicit `i` a text holds iff some re-casing
    is a member of the resolved result, the sentence alone; (F-4) "regular" is "has an automaton": a side fails it
    only where a backreference names a group that can match unboundedly many lengths.
  - The checks: RULE116 (12 programs, verdicts and texts typed from the ruled words, the record or the review's
    verified runs), REGULAR116 (the old witness finite and formable, the new one the copy language; the engine
    against its control), OPEN116 (each open cell marked in its piece, its slug listed, every printed answer
    re-run), NAMEGRID116 (24 cells, each with its deciding sentence read from its piece; 3 undecided printed),
    SWEEP116 / ERRSWEEP116 (every printed line; kept lines keep the control's verdict at START116), SPELL116 (the
    retired forms; control at START116), QUOTES116, MARKS116 (the 16 F-7 / F-1 house marks; control at START116),
    TAGS116, SUCCESSOR116, PLANTS116 (s1..s13, at least one per check; s2 and s3 are F-5's two effects).
  - SUCCESSOR116 runs predfold1132 in full (which re-runs predfix115 and the 27 before it). Each red is declared in
    `predfix116_succ_decl.tsv` by its key; a traceback is never declarable.
  - Its verdict is its last line, `predfix116_model: N checks, F failed`; it exits non-zero iff that line reports a
    failure.
  - Run: `timeout 15000 python3 -I -B <this dir>/predfix116_model.py` from the worktree root, with
    `PREDFIX116_SUCCDIR=DIR` (an existing EMPTY scratch directory).
    - `PREDFIX116_LIGHT=1` skips SUCCESSOR116. `PREDFIX116_READDUMP=1` reads DIR instead of re-running.
    - `PREDFIX116_WRITEDECL=F` writes the seen reds as a declaration draft.
    - `PREDFIX116_SABOTAGE=sN` plants one wrong rule, fact or text; `=all` (with `PREDFIX116_READDUMP=1` and DIR
      filled by a full run) runs every plant, one LIGHT subprocess each; s13 reads DIR.
- `predfix116_succ_decl.tsv`: SUCCESSOR116's declarations (model, red check, class, reason, key).
- `predfix116_model.out`, `predfix116_sabotage.out`: the committed runs at the delivered tip.

## Pinned commits

START116 = 232c65f01 (the lane's start); REC116 = 232c65f01 (the record's last entry applied, the r116
dispositions).

## Known limits

- The non-regularity of `([a-z]+)\1` is hand-worked (pumping); the model shows only that its members occur at
  every even length. The automaton test is a sufficient syntactic one for the printed sides, not a decider.
- Readings no engine builds (listed-place-own-name, index-as-reference's two answers, flag-inside-and-side's
  "the side's flag wins") are run as typed python `re` translations.
- The last-placement warning is not modelled (F-22 is UNTESTED).
- The predfold1132 limits stand (its CLAUDE.md).

Lane files are historical after merge; never edited then.
