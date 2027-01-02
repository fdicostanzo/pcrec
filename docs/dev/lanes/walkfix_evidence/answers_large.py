"""walkfix R-9 c: answers.py's checks (AddressSanitizer, every start and three beyond the end, all groups, libpcre2) on lists that ship as tables only since the row `walker-tables`.   answers_large.py MAIN NEW OUT"""
import os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path[:0] = [H + '/../walkerc_evidence', H + '/../walkutf_evidence']
import importlib.util as U; sys.path[:0] = [H]; import most
s = U.spec_from_file_location('utf_answers', H + '/../walkutf_evidence/answers.py'); V = U.module_from_spec(s); s.loader.exec_module(V); A, K = V.A, V.K
P = {(u, (f % '|'.join(most.words(w)[:n])).encode()): ('large lists, utf8' if u else 'large lists, byte', None) for u, f, w, n in (('', '^.*(?:%s)', 'capitals', 200), ('', '^[^,]*(?:%s)$', 'digits', 400), ('', r'\G.*?(?:%s)', 'a capital first', 300), ('', '^.*(%s)', 'capitals', 160), ('u', '^.*(?:%s)', 'Russian', 150), ('u', '^[^,]*(?:%s)$', 'capitals', 200))}
A.texts = V.texts; K.population = lambda: P; sys.argv[4:] = ['--check']; A.main()
