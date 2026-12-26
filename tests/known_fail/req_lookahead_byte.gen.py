"""Spec of req_lookahead_byte.rxt: python3 -I tests/lib/p2gen.py tests/known_fail/req_lookahead_byte.gen.py > tests/known_fail/req_lookahead_byte.rxt"""

HEAD = '''# [REQ-LOOKAHEAD-BYTE] (docs/dev/plan.md): the `@` a positive lookahead needs is not in the needed set, so on 30 `a`s
# pcrec gives up (-2) where libpcre2 10.46 answers no match. The short subjects are tests/shown/lookaround.rxt.
# libpcre2 needs its match limit raised to answer (limit=1 in the .gen.py; ~2 min to regenerate).
'''
BLOCKS = [dict(c='', p=p, f='all', limit=1, po=1, s=['a' * 30]) for p in [r'(?=([a-z]+)+@)a', r'^(?=([a-z]+)+@)a']]
