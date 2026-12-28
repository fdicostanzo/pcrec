import sys,pickle,difflib;S=sys.argv[2];sys.path.insert(0,sys.argv[1]);import sweep as W
X=[r for r in pickle.load(open(S+'/full.pkl','rb')) if r['odd']]
F={w:(a,e) for w,a,e in W.FORMS}
for r in X:
    a,e=F[r['w']];b=W.run(S+'/base/'+e,r['k'],a);n=W.run(S+'/new/'+e,r['k'],a)
    d=[l[:150] for l in difflib.unified_diff(b.split('\n'),W.undo(n).split('\n'),lineterm='',n=0)][2:]
    print(r['w'],r['k'][0],r['k'][1][:70],'moved',r['moved'],r['eng'],r['scan'],len(d));print('\n'.join('   '+x for x in d[:7]))
