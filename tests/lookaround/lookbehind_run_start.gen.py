HEAD='''# tests/lookaround/lookbehind_run_start.rxt -- K277: a counted run beside a
# lookbehind that may be left out. The reverse walk keeps the LEAST start; where
# it collapsed the run into one edge, the state after the run accepted for the
# lookbehind's sake (a start further right) and the run's own start was dropped.
#
# EVERY EXPECTATION WAS PRODUCED BY libpcre2 10.46 (tests/lib/p2gen.py over
# p2probe). Regenerate: tests/lib/p2gen.py tests/lookaround/lookbehind_run_start.gen.py
# The last section is what tests/lookaround/k277_run_sweep.py found on the
# compiler before the fix, one block per pattern.
'''
F='lookaround,assertions,atomic-groups,modifiers,quoting,classes'
def runs(k, tail=''): return ['a' * n + tail for n in range(1, k + 1)]
A=runs(9) + ['b' + 'a' * 6, 'aab' + 'a' * 6, 'a' * 6 + 'b', (1, 'a' * 7), (3, 'a' * 7)]
def both(c, p, s=A):
    return [dict(c=c, p=p, f=F, s=s), dict(c='', p=p, f=F, s=s, e='utf8')]
BLOCKS=[]
for c, p in [
    ('the witness', r'(?:(?<=aaa)|)a{1,4}$'),
    ('the second witness', r'(?:(?<=aaa)|)a{1,5}$'),
    ('two characters', r'(?:(?<=aa)|)a{0,2}$'),
    ('four', r'(?:(?<=aaaa)|)a{1,6}$'),
    ('five', r'(?:(?<=a{5})|)a{2,7}$'),
    ('the empty branch first', r'(?:|(?<=aaa))a{1,4}$'),
    ('an optional group', r'(?:(?<=aaa))?a{1,4}$'),
    ('a lazy run', r'(?:(?<=aaa)|)a{1,4}?$'),
    ('the very end', r'(?:(?<=aaa)|)a{1,4}\z'),
    ('a word end', r'(?:(?<=aaa)|)a{1,4}\b'),
    ('a lookahead for the end', r'(?:(?<=aaa)|)a{1,4}(?!a)'),
    ('no end at all', r'(?:(?<=aaa)|)a{1,4}'),
    ('a class', r'(?:(?<=[ab]a)|)[ab]{2,5}$'),
    ('a lookbehind of several widths', r'(?:(?<=aa|aaaa)|)a{1,5}$'),
    ('two lookbehinds', r'(?:(?<=aaa)|(?<=b)|)a{1,4}$'),
    ('a letter on the other branch', r'(?:(?<=aaa)|b)a{1,4}$'),
    ('a run after the run', r'(?:(?<=aaa)|)a{1,4}b?$'),
    ('required: always right', r'(?<=aaa)a{1,4}$'),
    ('one character: always right', r'(?:(?<=a)|)a{1,4}$'),
]:
    BLOCKS += both(c, p)
BLOCKS += both('a negative one', r'(?:(?<!ab)|)b{2,4}a?$', ['abbbbb', 'bbbbb', 'abbbbba', 'bbbbbb', 'abb'])
BLOCKS += both('a find-all walk starts inside the lookbehind', r'(?:(?<=aa)|)a{0,3}\b', ['baaaa', (1, 'baaaa'), 'aaaa aaaaa', (6, 'aaaa aaaaa')])
# not K277: the sweep's libpcre2 disagreement, pcrec right (U30)
BLOCKS += [dict(c='U30: a possessive group that may be empty', p=p, f=F, s=['b', 'bb', 'ab', 'abb'],
                orc=dict(why='U30: libpcre2 10.46 auto-possessifies the item before; asked without it', pre='(*NO_AUTO_POSSESS)'))
           for p in [r'b?(?:ab)?+(?:(?<=.)|b?)b', r'(?:(?=a\w\wa)|b?)(?:ab){0,4}+(?:(?<=.)|b?)b']]
BLOCKS += [dict(c='libpcre2 10.46\'s JIT alone loses this one (UTF with UCP); its interpreter and pcrec agree', p=r'(?:(?!abaa[ab])a|)(?:ab){2}\w{2,3}$', f=F, e='utf8',
                s=['ababaa', 'aababaa', 'ababa', 'abaab'])]
# lane hunt3's patterns for the same fault, found on its own (k277.gen.py there)
def h3(c, p, *s, **k): return dict(c='hunt3: ' + c, p=p, f=F, s=list(s), **k)
BLOCKS += [
 h3('the witness', r'(?:(?<=aaa)|)a{1,4}$', 'aaaaa', 'aaaaa\n', 'aaaa', 'aaaaaaaa', 'baaaaa', 'aaa'),
 h3('from later starts', r'(?:(?<=aaa)|)a{1,4}$', (1, 'aaaaaaa'), (2, 'aaaaa'), (3, 'aaaaa'), (4, 'aaaaaaaa')),
 h3('one more copy', r'(?:(?<=aaa)|)a{1,5}$', 'aaaaaaa', 'aaaaaa', 'aaaaa'),
 h3('two behind', r'(?:(?<=aa)|)a{1,5}$', 'aaaaaaa', 'aaaaaa', 'aaaaa', 'aaaa'),
 h3('two behind, minimum 2', r'(?:(?<=aa)|)a{2,4}$', 'aaaaaaa', 'aaaaa', 'aaaa'),
 h3('minimum 0', r'(?:(?<=aa))?a{0,3}$', 'aaaaaaa', 'aaaa', 'aaa', 'b'),
 h3('the empty branch first', r'(?:|(?<=aa))a{0,2}\z', 'aaaaaa', 'aaaa', 'aaa'),
 h3('\\Z', r'(?:(?<=aa)|)a{1,4}\Z', 'aaaaaaa', 'aaaaaa\n', 'aaaaa', po=1),  # python's \Z is \z
 h3('\\z', r'(?:(?<=aa)|)a{1,4}\z', 'aaaaaaa', 'aaaaaa\n', 'aaaaa'),
 h3('ends at a word boundary, not at the end', r'(?:|(?<=aa))a{2,7}\b', 'aaaaaaaaaa bb', 'b aaaaaaaaa', 'aaaaaaaa'),
 h3('a letter follows, lazy', r'(?:(?<=aa)a|)a{1,6}?b', 'aaaaaaab', 'aaaaaaaaaab', 'aaaaaaaab', 'aaab'),
 h3('possessive', r'(?:|(?<=aaa))a{2,5}+$', 'aaaaaaaaa', 'aaaaaaa', 'aaaaaa'),
 h3('inside a capture, on the VM: right today', r'((?:(?<=aaa)|)(a{1,4}))$', 'aaaaa', 'aaaaaaaa'),
 h3('found by the generator', r'(?:\b|)(?:\B[^@]{2,}?@[^@]@(?:[^@]@){0,6}@@@\z|(?:(?<=@@@)|)@{1,4}(?!@@@|@@|@[^@]@)$)', 'e@@@@@\n', 'e@@@@@'),
 h3('on the text with a newline, only with --harness=no-end-window', r'(?:(?<=@@@)|)@{1,4}(?!@@)$', 'e@@@@@\n', 'e@@@@@'),
 h3('utf8', r'(?:(?<=ééé)|)é{1,4}$', 'ééééé'.encode(), 'éééé'.encode(), e='utf8', po=1),
 h3('one behind: right today', r'(?:(?<=a)|)a{1,4}$', 'aaaaaaa', 'aaaaa'),
 h3('the lookbehind must hold: right today', r'(?<=aaa)a{1,4}$', 'aaaaaaaaa', 'aaaaa', 'aaa'),
 h3('the lookbehind must not hold: right today', r'(?:(?<!aaa)|)a{1,4}$', 'aaaaaaa', 'aaaaa'),
 h3('no limit: right today', r'(?:(?<=aaa)|)a{1,}$', 'aaaaaaa', 'baaaaa'),
 h3('no lookbehind: right today', r'(?:b|)a{1,4}$', 'aaaaaaa', 'baaaa'),
]
FOUND=[   # (pattern, utf8, start, the shortest text it was wrong on)
    (r'(?:(?<=aa)|)a{0,2}$', False, 0, 'aaa'),
    (r'(?:|(?<=aa))a{1,5}a?$', False, 0, 'aaaaaaa'),
    (r'(?:(?<=[ab][ab])|)[ab]{4,9}$', False, 0, 'baaaaaaaaa'),
    (r'(?:|(?<=aa))a{4,8}\z', False, 0, 'aaaaaaaaa'),
    (r'(?:(?<!ab)|)b{2,4}a?$', False, 0, 'abbbbb'),
    (r'(?:(?<=aa))?a{3,7}?$', False, 0, 'aaaaaaaa'),
    (r'(?:(?<=aa))?a{0,3}\b', False, 1, 'baaaa'),
    (r'(?:(?:(?<=aa)|)a{2,5}?|b)(?!a)', False, 0, 'aaaaaa'),
    (r'(?:(?<=aa)|)a{0,2}?\z', False, 0, 'aaa'),
    (r'(?:(?<=aa)|)a{1,6}\Z', False, 0, 'aaaaaaa'),
    (r'(?:(?<=aa)|)a{0,3}a?$', False, 0, 'aaaaa'),
    (r'(?:(?<=aa)|)a{0,5}\Z', True, 0, 'aaaaaa'),
    (r'(?:(?:|(?<!baa))a{3,8}|b)$', False, 0, 'baaaaaaaaaa'),
    (r'(?:|(?<=aaa))a{1,6}+(?!a)', False, 0, 'aaaaaaa'),
    (r'(?:(?<=..)|).{2,4}$', False, 0, 'aaaaa'),
    (r'(?:(?<=aa)a|)a{0,4}?\z', False, 0, 'aaaaa'),
    (r'(?:(?:(?<=aaa)|)a{2,6}|b)\b', False, 0, 'aaaaaaa'),
    (r'(?:(?<=aa)|)a{1,3}?(?:ab){1}\z', False, 0, 'aaaaab'),
    (r'(?:(?:(?<=aa)|)a{2,5}?a{1,6}+|b)(?!a)', True, 0, 'baaaaaaaaaaaa'),
    (r'(?:(?<!ba)|)a{1,5}$', False, 0, 'baaaaaa'),
    (r'(?:(?<=aaaa))?a{4,8}b{1,2}\Z', False, 0, 'aaaaaaaaab'),
    (r'(?:(?<=aaaa)|)a{3,7}a{3,5}+\z', False, 0, 'baaaaaaaaaaaaa'),
    (r'(?:(?<=aaa)|)a{3,8}$', False, 0, 'aaaaaaaaa'),
    (r'(?:(?<=aaa)a|)a{0,5}a{3,4}\z', False, 0, 'baaaaaaaaaa'),
    (r'(?:(?<!ba))?a{3,5}a{4,7}\z', False, 0, 'baaaaaaaaaaaaa'),
    (r'(?:(?<=aa))?a{2,7}?a?$', True, 0, 'aaaaaaaaa'),
    (r'(?:(?<=aa)|)a{4,8}$', True, 0, 'aaaaaaaaa'),
    (r'(?:(?:(?<!baa)|)a{1,6}|b)$', False, 0, 'baaaaaaaa'),
    (r'(?:(?:(?<=aa))?a{3,5}){1,3}\Z', False, 0, 'aaaaaaaaaaaaaaaa'),
    (r'(?:|(?<=aaaa))a{0,4}b', False, 0, 'aaaaab'),
    (r'(?:|(?<=aaa))a{4,9}\b', False, 0, 'baaaaaaaaaa'),
    (r'(?:(?<=aa)|)a{3,5}(?:(?<!a[ab]a)|b?)$', False, 0, 'aaaaaa'),
    (r'(?:|(?<=aa))a{4,9}a?$', False, 0, 'baaaaaaaaaaa'),
    (r'(?:(?<=aa))?a{1,5}?(?:(?=ab))?a?$', False, 0, 'aaaaaaa'),
    (r'(?:(?<=aa)a|)a{1,5}$', False, 0, 'aaaaaa'),
    (r'(?:|(?<=aaa))a{2,6}$', False, 0, 'aaaaaaa'),
    (r'(?:(?<=aa))?a{3,6}+(?!a)', False, 0, 'aaaaaaa'),
    (r'(?:(?<=aa)|)a{1,6}a{0,2}\b', True, 0, 'aaaaaaaaa'),
    (r'(?:(?:(?<=aaaa)|)a{3,6}a{2,4}?|b)$', False, 0, 'baaaaaaaaaaa'),
    (r'(?:(?:(?<=aa))?a{4,5})+a?$', False, 0, 'aaaaaaa'),
    (r'(?:(?<=aa))?a{0,4}b', False, 0, 'aaaaab'),
    (r'(?:(?<=aa))?a{4,7}\b', True, 0, 'aaaaaaaa'),
    (r'(?:(?<=aa)|)a{0,4}b', True, 0, 'aaaaab'),
    (r'(?:(?<=aa)|)a{2,5}\b', True, 0, 'aaaaaa'),
    (r'(?:(?:(?<=aaa)|)a{2,6}|b)(?!a)', False, 0, 'aaaaaaa'),
    (r'(?:(?<=aaa)|)a{3,8}+$', False, 0, 'aaaaaaaaa'),
    (r'(?:(?<=aaa))?a{4,8}?$', False, 0, 'aaaaaaaaa'),
    (r'(?:|(?<=aaa))a{0,3}\Z', True, 0, 'aaaa'),
    (r'(?:|(?<=aaaaa))a{3,8}$', False, 0, 'aaaaaaaaa'),
    (r'(?:(?<=aa))?a{1,4}+\b', False, 0, 'aaaaa'),
    (r'(?:|(?<=aaa))a{4,7}a{0,3}$', False, 0, 'baaaaaaaaaaa'),
    (r'(?:(?<=aaaa)|)a{3,7}?\z', False, 0, 'aaaaaaaa'),
    (r'(?:|(?<=aaa))a{3,8}(?:(?<!baa.\w)|b?)a?$', True, 0, 'baaaaaaaaaa'),
    (r'(?:(?<=aa)|)a{3,5}[^b]{3}$', False, 0, 'aaaaaaaaa'),
    (r'(?:(?<=aa)|)a{4,7}+$', False, 0, 'aaaaaaaa'),
    (r'(?:(?<=aa)|)a{3,7}?$', True, 0, 'aaaaaaaa'),
    (r'(?:(?<=..)|).{4,9}\z', False, 0, 'baaaaaaaaa'),
    (r'(?:(?<=aaa)|)a{1,6}?$', False, 0, 'aaaaaaa'),
    (r'(?:(?:(?<=aaa)|)a{4,8}|b)$', False, 0, 'aaaaaaaaa'),
    (r'(?:(?<=\w\w)|)\w{1,4}$', False, 0, 'aaaaa'),
    (r'(?:|(?<=aaa))a{1,6}(?!a)', False, 0, 'aaaaaaa'),
    (r'(?=\w[ab]a)(?:|(?<=aaaa))a{3,8}\z', False, 0, 'aaaaaaaaa'),
    (r'(?:(?<=aaa))?a{2,6}$', True, 0, 'aaaaaaa'),
    (r'(?:(?:|(?<=aa))a{0,5}){1,3}$', False, 0, 'aaaaaaaaaaaaaaaa'),
    (r'(?:|(?<=aaaa))a{0,4}(?!a)', False, 0, 'aaaaa'),
    (r'(?:(?:(?<=aaa)|)a{3,4}){1,3}\z', False, 0, 'baaaaaaaaaaaaa'),
    (r'(?:(?<=aa)a|)a{0,5}?a{0,2}\b', False, 1, 'baaaaaaaa'),
    (r'(?:|(?<=aaa))a{1,4}$', False, 0, 'aaaaa'),
    (r'(?:(?:|(?<=aa))a{0,5}b{0,1}?|b)b', False, 0, 'aaaaaab'),
    (r'(?:(?<=aa))?a{0,5}(?!a)', False, 0, 'aaaaaa'),
    (r'(?:(?:(?<=aaa))?a{2,5}+|b)$', False, 0, 'aaaaaa'),
    (r'(?:(?<=aa)|)a{4,6}?$', False, 0, 'aaaaaaa'),
    (r'(?:(?<=aaaa))?a{0,5}$', False, 0, 'aaaaaa'),
    (r'(?:(?:(?<=aa))?a{3,7}|b)(?!a)', False, 0, 'aaaaaaaa'),
    (r'(?:(?<=aaa)a|)a{2,5}a{4,5}+$', False, 0, 'baaaaaaaaaaa'),
    (r'(?:|(?<=aa))a{1,3}(?!a)', False, 0, 'aaaa'),
    (r'(?:(?<=aaa))?a{4,9}\w{3}?$', True, 0, 'baaaaaaaaaaaaa'),
    (r'(?:(?<=aa)|)a{3,4}?(?:(?<=a\w)a|)b', False, 0, 'aaaaaab'),
    (r'(?:(?:(?<=aaa))?a{0,3}|b)(?!a)', False, 0, 'aaaa'),
    (r'(?:(?<=aa)|)a{2,5}(?:(?<=aabab)|)\Z', True, 0, 'aaaaaa'),
    (r'(?:(?<=aa)|)a{0,2}\b', False, 1, 'baaa'),
    (r'(?:|(?<=aa))a{1,3}a{1,4}+\b', True, 0, 'aaaaaaaa'),
    (r'(?:(?<=aaa))?a{0,4}+(?!a)', False, 0, 'aaaaa'),
    (r'(?:(?<=aa)a|)a{2,5}$', False, 0, 'aaaaaa'),
    (r'(?:(?<=aaa)|)a{3,7}(?:ab){1,6}(?<=ab)$', False, 0, 'aaaaaaaaab'),
]
BLOCKS += [dict(c='found by the sweep' if not i else '', p=p, f=F, s=[(at, s) if at else s, s + 'a', 'a' * 10, 'b' + 'a' * 9],
                **(dict(e='utf8') if u else {})) for i, (p, u, at, s) in enumerate(FOUND)]
# Lane runrows: patterns that lane hunt4's planted mistakes in the counted-run
# code get wrong (docs/dev/lanes/hunt4_evidence/mkplants.py, plants 1, 2, 9,
# 10 and 18; which plant each sees is in docs/dev/lanes/runrows_report.md).
# The first text or texts of a block are ones a plant answers wrongly.
def run(c, p, *s, **k):
    return dict(c=c, p=p, f=F, s=list(s) + ['a', 'aaaa', 'aaaaaaaa', 'baaaaa'], **k)
BLOCKS += [
 run('runrows: a letter before the lookbehind (plants 1, 2)', r'a(?:(?<=aaa)|)a{1,3}$', 'aaaaa', 'aaaaa\n'),
 run('runrows: possessive, an optional group (1, 2)', r'(?:(?<=aa))?aa{2,5}+$', 'aaaaaaa'),
 run('runrows: lazy, the very end (1, 2)', r'(?:(?<=aa)|)a{2,8}?\z', 'baaaaaaaaa'),
 run('runrows: \\Z (1, 2)', r'(?:(?<=aa)|)a{1,3}\Z', 'aaaa', 'abaaaa', po=1),
 run('runrows: inside a group, a lookahead for the end (1, 2)', r'(?:(?:(?<=aa)|)a{1,3}(?!aa))', 'aaaaa', 'baaaaab'),
 run('runrows: a letter the lookbehind path reads, lazy (1, 2, 9)', r'(?:(?<=aa)a|)a{3,9}?$', 'aaaaaaaaaa'),
 run('runrows: the same, possessive (1, 2, 9)', r'(?:(?<=aa)a|)a{3,8}+$', 'aaaaaaaaaa', 'baaaaaaaaa'),
 run('runrows: lookbehinds of two lengths (1, 9)', r'(?:(?<=aaa|aaaa)a|)a{2,6}\z', 'aaaaaaa'),
 run('runrows: inside a group, \\Z (1, 2, 9)', r'(?:(?:(?<=aa)a|)a{1,4}\Z)', 'aaaaa', 'aaaaa\n', po=1),
 run('runrows: a run on each side of the lookbehind (9, 10)', r'a{0,4}(?<=aaaa)a{1,4}?b?\Z', (2, 'aaaaa'), (2, 'aaaaaaa'), po=1),
 run('runrows: a required lookbehind, lazy run, a newline (10)', r'b?(?<=abaa)a{2,5}?\n?$', (4, 'abaaaa')),
 run('runrows: a required lookbehind, asked from inside it (10)', r'b?(?<=aaaaa)a{1,5}$', (3, 'aaaaaa')),
 run('runrows: two runs after the lookbehind (10, 18)', r'a?(?<=aaa)aa{1,6}b?', 'aaaaaaa', (2, 'aaaaa')),
 run('runrows: a stop inside the run, lazy (18)', r'(?<=aaa)a{1,6}?\Z', 'aaaaa', po=1),
 run('runrows: a stop inside the run, possessive (18)', r'(?<=aa)a{0,6}+$', 'aaa'),
 run('runrows: a lookbehind of several widths, a stop inside the run (18)', r'(?<=a{1,3})a{3,6}+\Z', 'aaaaa', po=1),
]
# utf8 twins with a two-byte run letter. None of the five plants changes their
# answers: a multi-byte letter does not reach the counted-run code here.
def u(c, p, *s):
    return dict(c='runrows utf8: ' + c, p=p, f=F, e='utf8', s=list(s), po=1)  # python reads bytes here
BLOCKS += [
 u('a letter before the lookbehind', r'é(?:(?<=ééé)|)é{1,3}$', 'ééééé', 'éé', 'bééé'),
 u('\\z', r'(?:(?<=éé)|)é{1,3}\z', 'éééé', 'éé', 'béééé'),
 u('a stop inside the run, possessive', r'(?<=éé)é{0,6}+$', 'ééé', 'ééééé', 'bééé'),
 u('two runs after the lookbehind', r'é?(?<=ééé)éé{1,3}b?', 'ééééé', (4, 'ééééé'), 'éééé'),
]
