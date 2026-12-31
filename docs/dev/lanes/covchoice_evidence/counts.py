"""covchoice counts: python3 -I counts.py OUT COUNTS.out   no clock: for the byte-loop and hop units, jumps and instructions a byte on the no-match text and on
ordinary text, today (COV), the forward scan (UNA) and the one-change arms; by how many jumps the loop takes a byte without a match."""
import collections, statistics as st, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import ana as A
R, V, _, _ = A.load(sys.argv[1], sys.argv[2]); I_ = A.figures(V, 1)[1]; J = A.figures(V, 2)[1]
pop = [i for i in R if R[i]['group'] == 'pop']; nat = lambda F, i, a: st.mean(F[i, t, a] for t in A.NAT)
for f in ('walk', 'walk-table', 'hop'):
    G = collections.defaultdict(list)
    for i in pop:
        if R[i]['form'] == f: G[round(2 * J[i, 'none', 'COV']) / 2 if f != 'hop' else 'hop'].append(i)
    for j, L in sorted(G.items(), key=str):
        print('%-10s jumps a byte without a match %-4s units %3d' % (f, j, len(L)))
        for a in ('COV', 'UNA', 'C67', 'ASM', 'TAB', 'TA', 'NOH', 'HBR'):
            K = [i for i in L if (i, 'none', a) in J]
            if K: print('     %-4s n %3d  no match: jumps %.2f instructions %5.2f | ordinary text: jumps %.2f instructions %5.2f' % (a, len(K), st.mean(J[i, 'none', a] for i in K), st.mean(I_[i, 'none', a] for i in K), st.mean(nat(J, i, a) for i in K), st.mean(nat(I_, i, a) for i in K)))
print('\nstop-byte share (default frequencies), walk and walk-table units:')
for lo, hi in ((0, .02), (.02, .1), (.1, .35), (.35, 1.01)):
    L = [i for i in pop if R[i]['form'].startswith('walk') and lo <= float(R[i]['m_stop']) < hi]
    print('  %.2f to %.2f units %3d patterns %3d | instructions a byte, ordinary text: COV %.2f UNA %.2f; units where COV runs more: %d; jumps COV %.2f UNA %.2f, more: %d' % (lo, hi, len(L), sum(int(R[i]['weight']) for i in L), st.mean(nat(I_, i, 'COV') for i in L), st.mean(nat(I_, i, 'UNA') for i in L), sum(nat(I_, i, 'COV') > nat(I_, i, 'UNA') + .02 for i in L), st.mean(nat(J, i, 'COV') for i in L), st.mean(nat(J, i, 'UNA') for i in L), sum(nat(J, i, 'COV') > nat(J, i, 'UNA') + .02 for i in L)))
