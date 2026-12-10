import json,re,sys
exec(open("/var/tmp/pcrec-pcrec/scratch/u3dial/meas.py").read().split("os.makedirs(S")[0])
rows=[]
for fam,name,path,enc in cells:
    if not name.startswith("end-"): continue
    pat=open(path,"rb").read()
    T=run(TREES["pin_cnt"],"lever",["-fno-rev-end"],pat,enc,trace=True)
    tr=parse_trace(T["err"]); tr["pattern"]=name; tr["scan"]=T["st"]["RX_DFA_SCAN"]; tr["sel"]=T["st"]["RX_ENGINE_SEL"]
    rows.append(tr); print(name,tr["acells0"],tr["lb"],tr["exit0"],tr["scan"],flush=True)
json.dump(rows,open(S+"/meas_norevend.json","w"),indent=1)
