"""r70why mktexts: the ONE-CHANGE texts for the timing check: a row's night `dense` text with its fill run set to K bytes
(the night's dense is K = 1: words joined by one fill byte, r70t.text_set). Nothing else changes: the same words, the same
order, 4096 bytes, find-all ('e'), utf8 rows decoded the night's way.
  python3 -I mktexts.py OUTDIR ID[,ID..] K[,K..]   -> OUTDIR/ID/denseK.txt and OUTDIR/ID/args (name kind file triples)"""
import os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(H), 'r70_evidence/time'))
import r70t
def main(out, ids, ks):
    U = {u['id']: u for u in r70t.rows(r70t.POPF)}
    for i in ids.split(','):
        u = U[i]; fill = bytes.fromhex(u['fill']) if u['fill'] != '-' else b' '; ws = [bytes.fromhex(x) for x in u['words'].split(',')]
        d = os.path.join(out, i); os.makedirs(d, exist_ok=True); a = []
        for k in ks.split(','):
            b = (b''.join(w + fill * int(k) for w in ws) * 4096)[:4096]
            if u['enc'] == 'utf8': b = b.decode('utf8', 'ignore').encode()
            open(os.path.join(d, 'dense%s.txt' % k), 'wb').write(b); a.append('dense%s e dense%s.txt' % (k, k))
        open(os.path.join(d, 'args'), 'w').write('\n'.join(a) + '\n')
if __name__ == '__main__': main(*sys.argv[1:])
