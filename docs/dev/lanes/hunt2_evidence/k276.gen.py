"""K276's patterns (working name), for tests/lib/p2gen.py (python3 -I tests/lib/p2gen.py THIS > FILE.rxt; expectations from libpcre2)."""
HEAD = """# A LAZY BOUNDED LOOP ON THE BACKWARD RUNG WHOSE BODY WRITES A SLOT OF ITS OWN (K276; lane hunt2, 2026-12-28).
# Each step up on backtrack runs the body again; the stamped trail counted only the forward scan's passes, so the
# matcher answered PCREC_ERR_FRAMES on a text of 9 characters.
"""
F = 'all'
def b(c, p, *s, **k): return dict(c=c, p=p, f=F, s=list(s), **k)
BLOCKS = [
 b('the shortest witness found', r'(?:(?:((b)(b)a)|(c)){1}){1,3}?[a-c]d', 'bbabbaccd', 'bbaccd', 'bbacd'),
 b('one more group', r'(?:(?:((b)(b)(a))|(c)){1}){1,3}?[a-c]d', 'bbabbaccd'),
 b('found by the generator', r'(?:(?:((b)(b)a)|([aA]b[aA]b)){1}){1,3}?a', 'bbabbaAbAba', 'babbaAbAba'),
 b('a follow of two characters', r'(?:(?:((b)(b)a)|(ab)){1}){1,3}?ac', 'bbabbaabac'),
 b('the same loop greedy: right today', r'(?:(?:((b)(b)a)|(c)){1}){1,3}[a-c]d', 'bbabbaccd'),
 b('no exact count inside: right today', r'(?:((b)(b)a)|(c)){1,3}?[a-c]d', 'bbabbaccd'),
 b('no upper limit: right today', r'(?:(?:((b)(b)a)|(c)){1}){1,}?[a-c]d', 'bbabbaccd', 'bbabbabbabbabbaccd'),
 b('short by the price alone, saved by the trail compaction: right today', r'(?:(?:(ab)|(c)){1}){1,5}?[a-c]d', 'abcabcad', 'cabcabcd'),
 b('the same', r'(?:(?:((b)(b)a)|(c)){1}){1,9}?[a-c]d', 'bbacbbacbbacbbaccd'),
 b('right by default, -3 with --engine=vm --unroll=1', r'a((?:B|aBa){1}){0,2}?$', 'aaBaBa', 'aBaBa'),
 b('the same', r'(?:(?:([^a])aa[^a]|(a)aa){1}a){0,2}?(?:\1)a{1,3}', 'baacabaaca', 'aaaabaabab'),
 b('found by the last run', r'(?:(?:([^a](a)[^a])|(a[^a][^a](a))){1}){1,3}?[^a]', 'xaxaxxaaxxaxa', 'babcabbabab'),
 b('one optional pass: right by default, -3 with --no-captures --engine=vm --unroll=1', r'a(?:(?:(a)|(ba{1}ab)){1}b)??$', 'abaabba', 'abaabb', 'abaab'),
]
