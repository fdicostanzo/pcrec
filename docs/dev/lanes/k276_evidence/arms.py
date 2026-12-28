#!/usr/bin/env python3
"""arms.py > arms.tsv : one pattern for each arm of vm_cost, for the class table of k276_report.md.
Then NEED_OUT=out NEED_ONLY=arms.tsv python3 -I tests/vm/need_check.py build/pcrec tests/vm/need_driver.c SCRATCH
PATTERN, OPTIONS, TEXT.. ; the arm's name is the first column of the comment below, in the same order."""
rows=[
('cursor, greedy','((a))*b','--harness=no-possessify','aaab aaaa'),
('cursor, lazy','(a){2,5}?b','','aaaaab aaaaaa'),
('cursor, cut','(a){2,5}+b','','aaaaab'),
('revdet, greedy','(?:(?:(a)|b){1}){1,4}[a-c]d','','ababcd ababab'),
('revdet, lazy','(?:(?:(a)|b){1}){1,4}?[a-c]d','','ababcd ababab'),
('revdet, lazy, {2} in the body','(?:x((a)|b){2}y){0,3}?xz','','xabyxabyxabyxz xabyxabyxabyx'),
('revdet, cut','(?:(?:(a)|b){1}){1,4}+[a-c]d','','ababcd ababab'),
('revdet, exact','(?:(?:(a)|b){1}){3}c','','abac'),
('counter, greedy','(?:(a|ab)(b?c)?){9,17}d','','ab'*17+' '+'abc'*17+' '+'a'*17),
('counter, lazy','(?:(a|ab)(b?c)?){9,17}?d','','ab'*17+' '+'abc'*17+' '+'a'*17),
('counter, cut','(?:(a)|bc){9,20}+d','--harness=no-revdet','a'*20+'d '+'bc'*20+' '+'a'*21),
('counter, nullable body','(?:(a)?){9,20}b','','a'*20+'b '+'a'*9),
('frames, greedy','(?:(a|ab)(b?c)?){1,4}d','','abcabcabcabc aaaa abab'),
('frames, lazy','(?:(a|ab)(b?c)?){1,4}?d','','abcabcabcabc aaaa abab'),
('frames, cut','(?:(a)|bc){1,4}+d','--harness=no-revdet','aaaa bcbcbcbc'),
('frames, loop in a loop','(?:(?:(a)|ab){0,2}?(c)){1,3}?d','--harness=no-revdet','aacabcaac aacaacaac'),
('replicated (--unroll=1)','(?:(a|ab)(b?c)?){2,4}?d','--unroll=1','abcabcabcabc aaaa'),
('alternation','(a|ab|(abc)x|abcd)e','','abcde abc abcx'),
('literal island','(z)(?:abc|abd|ab|a)x','','zabx zabc'),
('atomic group','(?:(?>(a|ab)c?)){1,3}d','','acacac abcac aaa'),
('lookahead','(?:(?=(a|ab))a){1,4}b','','aaaa'),
('negative lookahead','(?:(?!(b)|c)a){1,4}d','','aaaa'),
('non-atomic lookahead','(?:(?*(a|ab)b?)a){1,4}c','','aaaa'),
('lookbehind, fixed','(?:(?<=(a)|^)a){1,4}c','','aaaa'),
('lookbehind, varying','(?:a(?<=(a){1,3})){1,4}c','','aaaa'),
('\\K','(?:(a)\\K){1,4}c','','aaaa'),
('group with a reference','(?:(a|b)\\1){1,4}?c','','aabbaabb'),
('call, spliced','(a|ab)(?1){1,3}c','','aabaab aaaa'),
('call, linked','(a|ab)(?1){1,3}c','-fno-splice-calls','aabaab aaaa'),
('utf8 class','(?:([\u00e9\u0416\u4e00-\u9fa5])x?){1,3}?y','-e utf8','\u4e00\u4e00\u4e00 \u00e9x\u0416x\u4e00x'),
]
import sys
for n,p,o,t in rows: print(*([n] if '-n' in sys.argv else [p,o,*t.split(' ')]),sep='\t')
