# CRITIC examples (opus): r141 predfold1201
Read /var/tmp/pcrec-pcrec/scratch/crit-predfold1201/COMMON.md first.

Population: every printed example line (a line with WHOLE / SEARCHED / FIND-ALL answers, and every printed program
the line runs) in the BASE files core.md, library.md, parked.md that R/subject/fold.diff adds or changes (about 350
mode lines; list them from the diff with a script, keep the list in your dir, and say how many you covered and how).

ONE question, two parts:
(a) LEGALITY: under the NEW spellings and names (core/spellings/syntax-summary and core/spellings/placeholders, and
    the pieces they point to), is every printed program in the population legal, spelled one way for one meaning, and
    does it use only ruled names? Do this mechanically where you can (a token scan derived from the summary's
    sentences, quoted with line numbers), by hand for the rest. An old spelling or a name the summary does not admit,
    a form the summary never states, or a summary sentence that no printed program obeys, is a finding.
(b) ANSWERS: for every line whose answer is new or moved in the fold (start from
    R/tree/docs/dev/lanes/predrespell1201_evidence/answers_decl.tsv and the predfold1201 model's P1RUN rows, then every
    other added line whose program's MEANING changed, not only its spelling), run the line in its real modes through
    python3 -I `re` (hand translation, stated) or libpcre2 (pcre2h.py) as the line requires, and check every answer.
    Sample the respell-only lines too: at least 3 per section of core.md and library.md, chosen by you, a hard one
    first (labels in loops, flags across a hole, `&`, find-all). Drill topics that are yours alone: the corrected
    "A loop that can match empty" line (the record's last MANAGER entry) at a SECOND position and at a loop minimum
    >= 2; the case marks fixed/free/weak examples (an edge's mark changes only if the flag changes its SET).
    Also: does each of the two lanes' P1RUN/P2RUN/R1LOOP sabotage plants reverse something that carries meaning?
Your output: /var/tmp/pcrec-pcrec/scratch/crit-predfold1201/examples.md ; scratch dir .../examples/ .
