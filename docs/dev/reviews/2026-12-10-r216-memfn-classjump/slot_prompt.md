# CRITIC slot tracing + rulings (opus): r216 memfn-classjump
Read RD/COMMON.md first (RD = /var/tmp/pcrec-claude/scratch/crit-memfn-classjump). Your dir: RD/slot/.

ONE question, two sub-parts:
(a) SLOTS. Trace every NEW table, row, column, fact, form, constant and output the design introduces (D-jump,
    SF_UNIFORM_WINDOW, FF_JUMP, B-jump, `support JUMP -> RESTART`, wf_jumprows and its SIMD column, wf_memrows and
    M-own-table's emitted `_in[256]`, R0's skip range, V's level table `reduce` column ALL/LAST and the four arm64
    cells, JUMP_K_MIN, JUMP_HEAD, JUMP_V_K_MIN, the F-v/F-lane rows, the composition rows, the MEMFN_FORMS token, the
    deny rows) to the table or mechanism the design names for it, in W's code: is anything duplicated (a second home
    for a fact an existing table holds: e.g. the window/K facts, the span forms' bounds, C-table vs a new table),
    narrowed, unreachable, or decided by a branch outside a table's searcher? Is it the third member of a family that
    should be general? Standing questions (answer both): SIBLING OF A FAMILY and GENERAL FORM + UNLOCKS (with triggers).
(b) RULINGS. For each ruling in RD/R/subject/RULINGS.md and the D-rows named in COMMON: does the design agree with
    it, and what are its consequences? Main's Q-3/Q-4/Q-10 rulings and D147 add. 8.1/8.2 and D204 add. 1 were written
    AFTER or beside the subject's commit: give each a HAND MAPPING onto the subject's sentences (what it settles, what
    it reopens) and attack it. Check D147 add. 8 / 8.1 against every Mac/NEON acceptance the design plans (§4.2 M1/M2,
    §4.3 CJV, §6 U3). Grep decisions.md for every D-row citing D-hors, HORS_MIN, the window search, V, or the cover
    width and check each pair still agrees. You alone verify every OWNER quote in the subject word for word against
    RULINGS.md (R-1, R-5, R-6, R-8, R-4's quote); a quote that differs, or a restatement that adds or drops an item
    (e.g. R-2's "explained or fixed, never silently"; R-5's ruling "never a hand-picked N"), is a finding.

Output: RD/slot/findings.md (pre-created; APPEND only). DELIVER: RD/slot/DELIVER. Lens id prefix: SLOT-n.
