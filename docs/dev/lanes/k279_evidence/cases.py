"""Texts per collapsed pattern (numbered as first seen in collapsed.tsv).
nomatch: a unit of near misses (short runs); match: a unit that matches;
hurt: (head, unit, tail): a long run of the repeated set with what the pattern needs at the end."""
PROSE = ("The committee met on Tuesday to review the budget, and nobody could say why the figures "
         "had changed. Mr Jones asked for another week. \"We will see,\" said the chair.\n")
def C(nomatch, match, *hurt, **kw): return dict(nomatch=nomatch, match=match, hurt=list(hurt), **kw)
K18 = C("xxxxxxxx0 b\n", "xy" * 29 + "0 b\n", ('', 'x', '0'))
CTX = C("fail to read the block; disk\n" .replace('disk', 'dusk'), "fail: cannot write to disk\n",
        ('', 'fail ', 'disk'), ('fail ', 'x', ' disk'))
TS = "May 12 12:34:56 "
CASES = {
  1: K18, 2: K18,
  3: C("abc def\n", "a few zebras\n", ('', 'a', 'z'), ('a', 'x', 'z'), sizes=(52000, 58000)),
  4: C("user@h\nx ", "@abc", ('', '@x', ''), ('@', 'x', '')),
  5: C(TS + "host prog no colon\n", TS + "host prog[12]: ok\n",
       (TS, '1:', ' p:'), (TS, 'a', ' p')),
  6: C("ab. 12 ?\n", "who goes there? ", ('', 'ab, ', '?'), ('', 'a', '?')),
  7: C("mail at home@ x\n".replace('home@', 'h @'), "name@ ", ('', 'a', '@'), ('', 'ab ', '@')),
  8: C("The Cat sat.\n", "Ax ", ('', 'A', 'x'), ('', 'Ab ', 'x')),
  9: C("Abc def 1\n", "Abc Def 1\n", ('', 'A', ' 1'), ('', 'Ab ', '1')),
 10: C("aaaa c\n", "aaab ", ('', 'a', 'b'), sizes=(70000, 140000)),
 11: C("ab ab c\n", "ab ab c\n", ('', 'ab', ''), sizes=(2000, 8000)),
 12: C("bbbbbc q\n", "bbbbbc q\n", ('', 'bbbbbc', 'q')),
 13: C("yyy c\n", "yyy c\n", ('', 'y', 'c')),
 14: C("acac q\n", "acac q\n", ('', 'ac', 'q')),
 15: C("one two\n", "one two six ", ('', 'a', ' '), ('', 'ab ', '')),
 16: C("one two\n", "one two Six ", ('', 'a', ' A'), ('', 'a', ' ')),
 17: C("word word\n", "word, ", ('', 'a', '.'), ('', 'ab ', '.')),
 18: C("one two\n", "one Two ", ('', 'a', ' A'), ('', 'ab ', 'A')),
 19: CTX, 20: CTX, 21: CTX, 22: CTX,
 23: C("ERROR reading the block, no time out\n", "ERROR socket refused\n",
       ('', 'ERROR ', 'timeout'), ('ERROR ', 'x', ' timeout')),
}
