"""Spec of refused.rxt: python3 -I tests/lib/p2gen.py tests/shown/refused.gen.py > tests/shown/refused.rxt"""

HEAD = '''# The `(?<0>...)` family: a design, not built. libpcre2 refuses each (error 144) and so does pcrec,
# at the same offset. Generated from the .gen.py beside this file.
'''
BLOCKS = [dict(c='', p=p, f='all', s='perr', off=off, e=enc)
          for p, off in [(r'(?<0>...)', 3), (r'\d(?<0>\d)', 5), (r'key=(?<0>\w+)', 7),
                         (r'\w(?<0>\w)\w', 5), (r'(?<0>)b', 3)]
          for enc in (None, 'utf8')]
