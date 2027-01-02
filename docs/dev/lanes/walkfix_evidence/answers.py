"""walkfix: every answer of the texts the lane moved (ruling R-8's proof).   answers.py MAIN NEW OUT A.json B.json [EVERY]   (OUT fresh; MAIN and NEW hold pcrec and pcrec-harness)
A.json, B.json: two files of `movers.py hash`; the population is every EVERY-th pattern whose text differs between them, in the settings default, dfa and utf8 (one of ten where the
loops alone are in question). walkerc_evidence/arms.py --check: AddressSanitizer, no byte behind a text, every start and three beyond the end, all groups, the new text and the new text
without its loops against main, main against libpcre2 (a pattern with `&` or `&~` against kinds.py's judge, or not at all). Texts: walkutf_evidence/answers.py's, the empty one and the lengths 0 to 40 among them."""
import json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path[:0] = [H + '/../walkerc_evidence', H + '/../walkutf_evidence']
if __name__ == '__main__':
    import importlib.util as U
    s = U.spec_from_file_location('utf_answers', H + '/../walkutf_evidence/answers.py'); V = U.module_from_spec(s); s.loader.exec_module(V); A, K = V.A, V.K
    a, b = [{tuple(r[:3]): r[3] for r in json.load(open(f))} for f in sys.argv[4:6]]; n = int((sys.argv[6:] or ['1'])[0]); J = K.population(); F = {'default': '', 'dfa': 'd', 'utf8': 'u'}
    M = sorted(k for k in b if k in a and a[k] != b[k] and k[0] in F); P = {(F[k[0]], k[2].encode('latin-1')): (k[0], J.get(('', k[2].encode('latin-1')), (0, b'-' if '&' in k[2] else None))[1]) for k in M[::n]}
    A.texts = V.texts; K.population = lambda: P; print(len(M), 'moved,', len(P), 'asked'); sys.argv[4:] = ['--check']; A.main()
