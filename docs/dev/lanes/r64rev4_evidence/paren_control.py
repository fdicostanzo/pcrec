#!/usr/bin/env python3
"""r64rev4: the TOKEN CHECK's own control (walk_vector.md rev 4 §3.4.3, choice 3).
Over macro_proto.py's OUTDIR, writes par.c: mac.c with every use of a macro
PARAMETER inside the #define's body wrapped in parentheses (main's hand-test
spelling, `((S)[(C)])`), then asks: do par.c's preprocessed tokens differ from
off.c's (the check can fail), and is its gcc-16 -O2 machine code still today's
(the parentheses change tokens, not code)?
Usage: paren_control.py OUTDIR   (prints one line a pattern and a total)"""
import os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

OUT = sys.argv[1]
DEF = re.compile(r'^#define (RX_MF\d+_WV)\((\w+), (\w+), (\w+)\) (.*)$', re.M)
TOK = re.compile(r'''\s*(?:([A-Za-z_]\w*)|(\.?\d(?:[eEpP][+-]|[\w.])*)|("(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*')|'''
                 r'''(<<=|>>=|\.\.\.|->|\+\+|--|<<|>>|<=|>=|==|!=|&&|\|\||[-+*/%&|^!=<>]=|##|[^\s]))''')


def toks(p):
    r = subprocess.run(['gcc-16', '-E', '-P', '-w', p], capture_output=True, text=True, encoding='latin-1')
    return [m.group(0).strip() for m in TOK.finditer(r.stdout) if m.group(0).strip()]


def dis(o):
    t = subprocess.run(['objdump', '-d', '--no-show-raw-insn', o], capture_output=True, text=True).stdout
    return [re.sub(r'^\s*[0-9a-f]+:\s*', '', l) for l in t.splitlines()[2:]]


n = tdiff = meq = 0
for i in sorted(os.listdir(OUT)):
    d = f'{OUT}/{i}'
    if not os.path.exists(f'{d}/mac.c'):
        continue
    src = open(f'{d}/mac.c', encoding='latin-1').read()
    m = DEF.search(src)
    names = m.group(2, 3, 4)
    body = re.sub(r'\b(%s)\b(?!\s*\+\+)' % '|'.join(names), r'(\1)', m.group(5))
    par = src[:m.start(5)] + body + src[m.end(5):]
    open(f'{d}/par.c', 'w', encoding='latin-1').write(par)
    td = toks(f'{d}/par.c') != toks(f'{d}/off.c')
    ok = [subprocess.run(['gcc-16', '-O2', '-w', '-fPIC', '-c', '-o', f'{d}/{v}.pg.o', f'{d}/{v}.c']).returncode
          for v in ('par', 'off')]
    me = ok == [0, 0] and dis(f'{d}/par.pg.o') == dis(f'{d}/off.pg.o')
    n += 1; tdiff += td; meq += me
    print(f'{i}\ttokens {"DIFF" if td else "eq"}\tgcc-16 -O2 code {"eq" if me else "MOVED"}')
print(f'TOTAL {n}: tokens differ {tdiff}, machine code equal {meq}')
