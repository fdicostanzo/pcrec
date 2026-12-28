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
BLOCKS += [dict(c='U30: a possessive group that may be empty', p=p, f=F, po=1, s=['b', 'bb', 'ab', 'abb'],
                orc=dict(why='U30: libpcre2 10.46 auto-possessifies the item before; asked without it', pre='(*NO_AUTO_POSSESS)'))
           for p in [r'b?(?:ab)?+(?:(?<=.)|b?)b', r'(?:(?=a\w\wa)|b?)(?:ab){0,4}+(?:(?<=.)|b?)b']]
FOUND=[]
BLOCKS += [dict(c='found by the sweep' if not i else '', p=p, f=F, s=s) for i, (p, s) in enumerate(FOUND)]
