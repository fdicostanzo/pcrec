# python3 -I tests/lib/p2gen.py tests/rungselect/k276_lazy_trail.gen.py > tests/rungselect/k276_lazy_trail.rxt
HEAD = '''# tests/rungselect/k276_lazy_trail.rxt -- K276 (lane k276): a lazy counted loop on
# the backward walk runs its body once in the scan and once more for each
# iteration past its minimum. A body with a slot of its own (the cut mark of an
# exact count) writes it both times, and the stamped trail held only the scan's:
# PCREC_ERR_FRAMES on texts that match or plainly do not. The first ten patterns
# gave up on their first text; the others were stamped short too, without a text
# that showed it (trail compaction made room).
#
# EVERY EXPECTATION WAS PRODUCED BY libpcre2 10.46 (tests/lib/p2gen.py over
# p2probe). tests/vm/need_check.py holds the count itself.
'''
ROWS = [
    (r'(?:(?:((b)(b)a)|(c)){1}){1,3}?[a-c]d', ['bbabbaccd', 'ccbba', 'cd', 'bbacd', 'cccad', 'bbabbabbaad']),
    (r'(?:(?:((b)(b)a)|([aA]b[aA]b)){1}){1,3}?a', ['bbabbaAbAba', 'bbaa', 'AbAbbbaa', 'bbabbabbaa', 'abab']),
    (r'(?:(((cbc)|(bbb)|(x)){1})){1,3}?c', ['cbcxbbba', 'cbcxbbbc', 'xc', 'cbcc', 'xxxc']),
    (r'(?:(?:c|xbx){1}){0,4}?(?:b|c)d', ['ccccad', 'ccccbd', 'xbxccd', 'cd', 'xbxcxbxccd']),
    (r'(?:(((xbx)|(c)|(babb))){1}){1,5}?(?:b|c)d', ['babbcxbxbabbbd', 'babbcxbxbabbcd', 'ccd', 'cccccbd']),
    (r'(?:((aba)|(b)|(c)){1}){1,3}?(?:b|c)d', ['cbaba', 'cbababd', 'bcd', 'ababcd', 'bbbcd']),
    (r'(?:(?:c|aa){1}){0,4}?a', ['cccca', 'aaaaaaaaa', 'a', 'ccccc', 'caac']),
    (r'(?:((?:(bab)|(aa)|(cbc)){1})){1,3}?(?:b|c)d', ['aababcbca', 'aababcbcbd', 'babcd', 'aabd']),
    (r'(?:(((a){1}|babb|(x))){1}){0,2}?(?:b|c)d', ['axaa', 'axbd', 'babbacd', 'cd', 'aaacd']),
    (r'(?:(?:aa|xax){1}){0,4}?a', ['xaxxaxxaxxax', 'xaxxaxxaxxaxa', 'aaaa', 'a', 'xaxa']),
    (r'(?:((b){1}|c){1})??[a-c]d', ['baa', 'bad', 'ad', 'cbd']),
    (r'(?:((aaa)|(b)){1}){2,7}?[a-c]d', ['aaaaaaaaaaaabaaabd', 'bbad', 'aaabbcd', 'bbbbbbbbd']),
    (r'(?:(bab|(c){1}+){1}){2,4}?[a-c]d', ['babcbabbab', 'babcbabbabcd', 'ccad']),
    (r'(?:(?:aba|(b){1}+|c){1}){8,13}?c', ['babaabaabaababcbbbcabacc', 'bbbbbbbbc', 'cccccccccccccc', 'bbbbbbbc']),
    (r'(?:((?:(aaba)|(c){1}+)){1}){2,}?[a-c]d', ['aabaaabacaabad', 'aabaccad', 'ccd', 'ccccccccccd']),
]
# a pattern without a capture goes to the DFA unless told otherwise
BLOCKS = [dict(c='lazy, a slot in the body', p=p, eng='' if '((' in p or ':(b' in p else 'vm', f='atomic-groups' if '}+' in p else '', s=s) for p, s in ROWS]
