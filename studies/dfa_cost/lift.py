"""lift.py SPAN_DIR census_family.txt CAP census.txt -- the census programs of span_row.md refused for STATES, counted with the 32,000 ceiling
raised to CAP built states (its own model, SPAN_DIR/cells.py; counts only). About 5 GB a process at 150,000: run it under scripts/watchdog -m."""
import re, sys, multiprocessing as mp, time
sys.dont_write_bytecode = True
sys.path[:0] = [sys.argv[1], sys.argv[1] + '/..']
import cells as C
CAP = int(sys.argv[3])
def one(t):
    t0 = time.time()
    try: r = C.run(*t[1:], cap=CAP)
    except MemoryError: return t[0] + '\tMEMORY'
    f = lambda m: 'past %d' % CAP if m is None else '%d/%d' % m
    return '%s\tclasses %d\tsearch %s\treverse %s\tmatch-here %s\tbuilt cells %s\tmandatory %s\tsearch cells %s\t%.0f s' % (t[0], r['classes'], f(r['search']), f(r['reverse']), f(r['here']), r['cells'], r['must'], r['search'] and r['search'][1] * r['classes'], time.time() - t0)
T = [t for t in C.family(sys.argv[2])]
want = [l.split(' classes ')[0].rstrip() for l in open(sys.argv[4], encoding='utf-8') if 'REFUSED: search' in l]
T = [t for t in T if t[0].rstrip() in want and "JSONL" not in t[0]]
print('population: %d of %d refused lines matched, cap %d' % (len(T), len(want), CAP), flush=True)
if __name__ == '__main__':
    with mp.Pool(2, maxtasksperchild=1) as p:
        for l in p.imap_unordered(one, T, 1): print(l, flush=True)
    print('DONE')
