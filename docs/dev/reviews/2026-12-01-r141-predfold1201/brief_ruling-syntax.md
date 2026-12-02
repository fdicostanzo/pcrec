# CRITIC ruling-syntax (opus): r141 predfold1201
Read /var/tmp/pcrec-pcrec/scratch/crit-predfold1201/COMMON.md first.

Your range: record entries from line 14167 ("2026-12-01 OWNER, a REQUEST: a SYNTAX review ...") to the end of the file
(line 14776 "2026-12-01 MANAGER — correction: a loop that can match empty ..."), plus
R/subject/r138_dispositions_RULED.md (the FOLD 20 and KEEP-DOCUMENT 6 items ruled to be folded; you cannot see the
items' bodies, so judge from the subject what was folded against what the rulings ask). Mostly folded by the respell
(R/subject/fold_phase2_respell.diff).

ONE question, two parts:
(a) Is every ruling of your range folded AS ASKED, edges included, and stated in the subject where a reader finds it
    (core/spellings/syntax-summary, core/spellings/placeholders, and the piece that defines each form)? Read
    superseding chains in order (e.g. `..` proposal -> lean -> number-or-text-literal -> dotdot-is-sequence ->
    ellipsis-sequence; words-and-strings -> options take ANY pattern): only the LAST ruling stands, and the text of a
    superseded one must not survive as a rule. Nothing unruled applied as a rule (a PROPOSAL such as the `pcrec.import`
    namespace idea, the bracket-math idea "parked", the month-map "taken up unscheduled", an open QUESTION), and each
    MANAGER entry (the case-mark rename, the paren-caret correction, the empty-loop correction, the month-map answer)
    applied only as what it is and marked as the manager's. Check each ruling against the EARLIER rulings tagged with
    the same pieces (e.g. rx-text-boundary "NO syntax inside rx text other than holes" vs label-only-group-home "STAYS",
    trailing-literal-flags vs earlier flag rulings): a collision the subject resolves without a ruling is a finding.
(b) Every owner quote in the subject that cites an entry of your range: word for word the record's text? (The respell
    lane's add_rulings.py inserted `- 2026-12-01 "<his words>" (record: "<title>")` lines into the details files:
    check every one against its entry.)
Your output: /var/tmp/pcrec-pcrec/scratch/crit-predfold1201/ruling-syntax.md ; scratch dir .../ruling-syntax/ .
Also build, under PROBED-AND-HELD, a short RULING TABLE for your range: entry line, piece(s), folded where, verdict.
