"""walkutf: how many ways on the states of every walk have.   ways.py DBG ANALYSES OUT
DBG a pcrec whose word_list() prints `WALKDBG stem states hard n1 .. n10 m1 .. m10` (n_k: states with k ways on or more, none
writing; m_k: with k ways or more to a state that has two ways on or more itself; hard: by `spread`). walkmend's population
(movers.py), each pattern as it stands (default), with -e utf8, and with byte at uniform rates (ANALYSES holds flat.rxt). One line per distinct
walk in OUT: setting, kind, states, hard, n1 .. n10, m1 .. m10, flags, pattern."""
import os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H + '/../walkerc_evidence']
import kinds as K, ident
WORDS = ('error warning fatal panic timeout refused denied failed abort crash leak stall reset drop kill halt', 'ошибка сбой отказ паника тревога запрет авария предел утечка разрыв', '错误 警告 致命 恐慌 超时 拒绝 失败 崩溃 泄漏 中断', 'erreur échec panne dépassé refusé arrêté interdit perdu')
def extra():
    """Shapes the corpora lack: one literal behind a class (under utf8 `.` alone has seven ways), few words, words above 0x7F."""
    for pre in ('^.*', '(?m)^.*', r'\G.*?', '^[a-z]*', r'^\w*', r'^(?:.*,)?', '^[^,]*', '(?s)^.*', '(*UCP)^\\w*', '(?i)^.*', '^(.*)', r'^\S*'):
        for post in ('', '$', '.*$', r'\b', r'.*\d'):
            for l in ('healthcheck', 'é', 'перезагрузка', 'a', 'ERROR.*timeout', '[0-9a-f]{8}', r'\d+\.\d+', r'\p{L}\d'): yield 'extra: one', pre + l + post
            for w in WORDS:
                w = w.split(' ')
                for n in (2, 3, 4, 5, 6, 8, len(w)): yield 'extra: %d words' % n, '%s(?:%s)%s' % (pre, '|'.join(w[:n]), post)
def population():
    P = {k: v[0] for k, v in K.population().items()}
    for name, L in ident.pops():
        for k in L: P.setdefault((k[0] + ('d' if 'd' not in k[0] else ''), k[1]), 'group step: ' + name)
    for kind, p in extra(): P.setdefault(('', p.encode()), kind)
    return P
def main(B, AN, OUT):
    SET = {'default': [], 'utf8': ['-e', 'utf8'], 'flat': ['-e', 'byte', '--analysis', 'flat', '-I', AN]}
    def one(a):
        (k, kind), s = a
        k = (k[0].replace('u', ''), k[1]) if s != 'default' else k
        r = subprocess.run([B, '-p', 'rx', '--features', K.feats(k), *SET[s], '-o', '-', *K.args(k)], capture_output=True)
        return {(s, kind[:24], *map(int, n.split()), ''.join(sorted(k[0])), ascii(k[1].decode('latin-1'))[1:-1][:200]) for n in re.findall(r'WALKDBG \S+ ([\d ]+)', r.stderr.decode('latin-1'))}
    P = population(); R = set()
    with ThreadPoolExecutor(16) as X:
        for r in X.map(one, [(p, s) for s in SET for p in P.items()]): R |= r
    with open(OUT, 'w') as f:
        for r in sorted(R): f.write('\t'.join(map(str, r)) + '\n')
    print(len(P), 'patterns', len(R), 'walks')
if __name__ == '__main__': main(*sys.argv[1:])
