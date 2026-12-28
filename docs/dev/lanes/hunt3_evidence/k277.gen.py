"""K277's patterns, for tests/lib/p2gen.py (python3 -I tests/lib/p2gen.py THIS > FILE.rxt; expectations from libpcre2)."""
HEAD = """# A COUNTED RUN ON THE REVERSE WALK WHOSE LAST STATE ACCEPTS FURTHER ON THAN ITS OWN PLACE (K277; lane hunt3, 2026-12-28).
# The state reached when the run is full accepts through a lookbehind already read, so its accept is a distance; the
# run's own accept, one place back, is the smaller start, and the emitted loop left it out because "both accept".
"""
F = 'all'
def b(c, p, *s, **k): return dict(c=c, p=p, f=F, s=list(s), **k)
BLOCKS = [
 b('the witness', r'(?:(?<=aaa)|)a{1,4}$', 'aaaaa', 'aaaaa\n', 'aaaa', 'aaaaaaaa', 'baaaaa', 'aaa'),
 b('from later starts', r'(?:(?<=aaa)|)a{1,4}$', (1, 'aaaaaaa'), (2, 'aaaaa'), (3, 'aaaaa'), (4, 'aaaaaaaa')),
 b('one more copy', r'(?:(?<=aaa)|)a{1,5}$', 'aaaaaaa', 'aaaaaa', 'aaaaa'),
 b('two behind', r'(?:(?<=aa)|)a{1,5}$', 'aaaaaaa', 'aaaaaa', 'aaaaa', 'aaaa'),
 b('two behind, minimum 2', r'(?:(?<=aa)|)a{2,4}$', 'aaaaaaa', 'aaaaa', 'aaaa'),
 b('minimum 0', r'(?:(?<=aa))?a{0,3}$', 'aaaaaaa', 'aaaa', 'aaa', 'b'),
 b('the empty branch first', r'(?:|(?<=aa))a{0,2}\z', 'aaaaaa', 'aaaa', 'aaa'),
 b('\\Z', r'(?:(?<=aa)|)a{1,4}\Z', 'aaaaaaa', 'aaaaaa\n', 'aaaaa'),
 b('\\z', r'(?:(?<=aa)|)a{1,4}\z', 'aaaaaaa', 'aaaaaa\n', 'aaaaa'),
 b('ends at a word boundary, not at the end', r'(?:|(?<=aa))a{2,7}\b', 'aaaaaaaaaa bb', 'b aaaaaaaaa', 'aaaaaaaa'),
 b('a letter follows, lazy', r'(?:(?<=aa)a|)a{1,6}?b', 'aaaaaaab', 'aaaaaaaaaab', 'aaaaaaaab', 'aaab'),
 b('possessive', r'(?:|(?<=aaa))a{2,5}+$', 'aaaaaaaaa', 'aaaaaaa', 'aaaaaa'),
 b('inside a capture, on the VM: right today', r'((?:(?<=aaa)|)(a{1,4}))$', 'aaaaa', 'aaaaaaaa'),
 b('found by the generator', r'(?:\b|)(?:\B[^@]{2,}?@[^@]@(?:[^@]@){0,6}@@@\z|(?:(?<=@@@)|)@{1,4}(?!@@@|@@|@[^@]@)$)', 'e@@@@@\n', 'e@@@@@'),
 b('on the text with a newline, only with --harness=no-end-window', r'(?:(?<=@@@)|)@{1,4}(?!@@)$', 'e@@@@@\n', 'e@@@@@'),
 b('utf8', r'(?:(?<=ééé)|)é{1,4}$', 'ééééé'.encode(), 'éééé'.encode(), e='utf8'),
 b('one behind: right today', r'(?:(?<=a)|)a{1,4}$', 'aaaaaaa', 'aaaaa'),
 b('the lookbehind must hold: right today', r'(?<=aaa)a{1,4}$', 'aaaaaaaaa', 'aaaaa', 'aaa'),
 b('the lookbehind must not hold: right today', r'(?:(?<!aaa)|)a{1,4}$', 'aaaaaaa', 'aaaaa'),
 b('no limit: right today', r'(?:(?<=aaa)|)a{1,}$', 'aaaaaaa', 'baaaaa'),
 b('no lookbehind: right today', r'(?:b|)a{1,4}$', 'aaaaaaa', 'baaaa'),
]
