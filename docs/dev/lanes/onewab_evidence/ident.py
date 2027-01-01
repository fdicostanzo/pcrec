"""onewab, unit B: the group step written by state_code.c against the text before it, whole artifacts byte for byte, over the
populations of onewriter2_evidence/ident.py; and the same compiles by the harness binary with --harness=state-records: the same
artifact again, no record refused, the states it wrote counted.      ident.py BASE_PCREC NEW_DIR [JOBS]"""
import os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
sys.dont_write_bytecode = True
BASE, NEW, JOBS = sys.argv[1], sys.argv[2], int((sys.argv[3:] or ['8'])[0])
H = os.path.dirname(os.path.abspath(__file__)); sys.argv[1:] = [BASE]; sys.path[:0] = [H + '/../onewriter2_evidence']
import ident  # noqa: E402


def one(a):
    k, extra = a
    b = ident.emit(BASE, k, extra); n = ident.emit(NEW + '/pcrec', k, extra); holds = b is not None and b'__groups(const' in b
    opt = (['-e', 'utf8'] if 'u' in k[0] else []) + (['-i'] if 'i' in k[0] else []) + (['--ucp'] if 'p' in k[0] else [])
    r = subprocess.run([NEW + '/pcrec-harness', '--harness=state-records', '-p', 'rx', '--features', 'all', *extra, '-o', '-', *opt, '--pattern', k[1]],
                       capture_output=True, timeout=300)
    states = sum(map(int, re.findall(rb'STATERECORDS \S+__groups states=(\d+)', r.stderr)))
    bad = b'internal error' in r.stderr or (r.stdout if r.returncode == 0 else None) != b or holds != (states > 0 and b is not None)
    return k, b is None, holds, b != n, bad, states


rc = 0
with ThreadPoolExecutor(JOBS) as X:
    for name, ks in ident.pops():
        for extra in (('--engine=dfa',), ('--engine=dfa', '--tune=-2')) + (((),) if name == 'corpus' else ()):
            r = list(X.map(one, [(k, extra) for k in ks])); moved = [x[0] for x in r if x[3]]; bad = [x[0] for x in r if x[4]]
            holds = sum(x[2] for x in r)
            print('%-13s %-24s patterns %5d refused %5d with a group step %4d; text moved: %d; by the harness: %d states, wrong or refused %d'
                  % (name, ' '.join(extra) or 'default', len(r), sum(x[1] for x in r), holds, len(moved), sum(x[5] for x in r), len(bad)), moved[:3], bad[:3], flush=True)
            rc |= bool(moved or bad or (extra and not holds))
print('ident: DONE rc=%d' % rc)
sys.exit(rc)
