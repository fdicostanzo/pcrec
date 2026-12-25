#!/usr/bin/env python3
"""choiceties: writes ties.tsv. Part 1 is the hand-judged list; part 2 one line per cand_rows[] row whose .routes mask is narrower than
all routes, read from src/gen/emit_dfa.c, so none is missed. Counts: base census (6,760 patterns, 6,232 compile: 5,973 corpus, 259 bench)."""
import os,re
D=os.path.dirname(os.path.abspath(__file__));R=os.path.join(D,'../../../..')
E='src/gen/emit_dfa.c:';C='src/core/compile.c:';S='src/opt/select_engine.c:'
H='component reader condition other_choice verdict reason figure_and_where still_true basis corpus bench example'.split()
T=[]
def t(*a):
    assert len(a)==len(H),a;T.append(a)
N,Q,X='RIGHT','SPEED','NEITHER'
t('engine',S+'1915','the DFA is taken wherever it is allowed; a group that must be reported takes it off the list','group filling',X,'groups need not decide the search: the same span search could run and the groups be filled after. In work: captures step 4, built switched off (D208 addendum 9)','match-here +18 % on the mean with groups in the DFA (docs/dev/lanes/capdesign_report.md)','yes, 2026-12-24','count (census arm nc)',858,22,'(cat)')
t('engine',S+'1842','the fixed-groups reading is used only when the DFA is asked for by name or the VM is ruled out','engine option',X,'the switch of captures step 4; stands until that step is turned on','','-','read','','','(cat)')
t('engine',C+'4336','a pattern proved to match nothing goes to the DFA only where the VM had a prefilter and no engine was named','engine, prefilter, engine option',N,'the proof is read off the prefilter machines; without them there is none. The named engine is a do-or-die contract','','-','read','','','\\B\\b in a group: (\\B\\b) can match empty by its shape, gets no scan, so no proof either')
t('prefilter',S+'1514','off under --engine=vm','engine option',N,'by contract: the VM alone is the independent check on the DFA (R21 E-6); no wrong answer without it','','-','read','','','any pattern with --engine=vm')
t('prefilter',S+'1514','only where the VM was chosen','engine',N,'on a DFA artifact the scan is the search itself','','-','read','','','cat')
t('prefilter',S+'937','no scan in front where the pattern can match empty','stands for: the scan in front finds nothing to skip',X,'the reason given ("would admit an empty match at every position") is false for 34 of the 132: 31 would get the backward search from the end, 3 a start-byte search','x1.2 to x9.9 slower, but on another shape (a repeat count widened to fit the size limit; pcrec-bench O-10)','not shown for this shape','lifted: 132 moved, answers equal on 132',132,0,'(a{0,4})$')
t('prefilter',S+'962','no widened scan where the widened pattern can match empty','size-limit rung',Q,'the scan can skip nothing','x1.2 to x9.9 (pcrec-bench O-10)','the text is unchanged; not run again','count',1,2,'')
t('prefilter',S+'928','no scan in front of a pattern with a callout','stands for: a stage not built',X,'the comment at the row says the scan would be sound; declined "at stage 1b"','','-','lifted: artifacts read; answers NOT run (they need the caller\'s functions)',33,1,'(a+)(?C"pass")ab')
t('presence',E+'10154','one-attempt: the test is dropped where one start is tried AND the scan in front is exact, or the program keeps no frames','finisher, BOUND, prefilter and its kind',N,'without the second half ^([a-z]+)+@ on 30 letters a gives up instead of saying no (K64)','','yes','read (witness on record)',195,5,'^([a-z]+)+@')
t('presence',E+'10257','dominated: the test is dropped where the chosen search "stands for" it','LOCATE (its presence cell)',X,'for cover and rev-end the search is taken to stand for the test; K249 lists texts where it does not (`(?:cat|bat)(?<=[cb]at|a{1,3}t)s` 52 instructions a byte). A test there costs dense matches up to x2.4','x2.4 and 52 instr/B (K249, lane needbyte, 2026-12-24)','yes','lifted: refused by 2 internal checks, so it cannot be cut alone',888,63,'(?:cat|bat)(?<=[cb]at|a{1,3}t)s')
t('presence',E+'10291','dominated: the test is dropped where the start search looks for the same byte','NEXT',Q,'the same byte would be searched twice','+32.6 % with both (wild-codegrammar-json-array-begin, comment at the predicate)','shape unchanged; not run again','read',842,17,'a[bc]+')
t('presence',E+'10249','the reader looks only at a DFA scan: the VM\'s own start seek is never seen','engine/prefilter',X,'a missed read: the test and the start table can look for the same byte','','-','read',361,12,'(?<p>\\((?:[^()]|(?&p))*\\))')
t('presence',E+'1636','on a VM with no scan in front every needed byte is REQUIRED, elsewhere optional','engine, prefilter',N,'there the test is the only cheap proof of no match (K65, K66)','','yes','read','','','(a+)\\1b')
t('first',E+'10535','the jump to the needed byte is made only where the test was kept','PRESENCE',N,'the jump uses the test\'s hit; with the test dropped there is no position to jump to','','-','read',820,34,'0x[0-9a-fA-F]+')
t('first',E+'10535','no jump after a lone-byte test','PRESENCE',X,'a comment calls it a choice still to be measured (r293 C2)','','-','read','','','')
t('first',E+'10535','no jump unless the path begins with the jump','LOCATE',N,'cover, rev-end and the landmark walk place themselves','','-','read','','','')
t('first',E+'10535','no jump where the scan in front is a widened one','prefilter kind',N,'by contract: a jump would change where a call gives up (a ruling, Q10); no wrong answer: lifted, 11 answer the same','','yes','lifted: 11 moved, answers equal (10 matched on no text asked)',6,5,'\\b(?:fail|abort|panic)\\b.{0,64}?\\b(?:disk|memory)')
t('first',E+'10535','no jump on a VM whose scan in front is seeded by \\G and has a window','finisher, prefilter',N,'\\G would be read from the jumped position','','-','read','','','')
t('first',E+'10596','the attempt-loop jump: only with no DFA scan, more than one attempt, a run tested by the kit','engine, BOUND, PRESENCE',N,'the other rows own the other shapes; one attempt has nothing to skip','','-','read','','','(ERROR|EROOR)\\1')
t('next',E+'8731','the word-at-a-distance search is asked only where the first byte already narrows','NEXT\'s own first-byte verdict',X,'half of the verdict is needed (a start that accepts must not be skipped); the other half is not. Costs nobody today','','-','lifted: 0 artifacts moved',0,0,'(?s).a[bc]+d')
t('next',E+'8772','the same for the pinned word','NEXT\'s own first-byte verdict',X,'as above','','-','read','','','(?s).foo')
t('next',E+'9537','the narrowed start set needs the first-byte search, the DFA and a seeded machine','NEXT\'s own verdict, route',N,'it skips by the machine\'s own seeds; elsewhere they do not exist','','-','read',34,14,'(?:\\bb|a)+')
t('next',E+'9676','the VM\'s start table: only without a scan in front, only with more than one attempt','engine, prefilter, BOUND',Q,'a second seek after an exact scan is a second pass','none on record','-','read',449,19,'(["\'])(?:(?!\\1)[^\\\\]|\\\\.)*\\1')
t('next',E+'9676','and there it is the ONLY seek: no word search, no memchr, no two-byte search (said by the masks of the other NEXT rows, not by a condition here: counted twice, r370)','engine',X,'those rows are masked to the DFA; what they need is a fact of the pattern, not of the engine. 323 + 17 have no jump to a needed word either; 113 + 5 of them start with one known byte','memchr x0.6 where 80 % of the text is that byte (docs/design/startset.md, one text family); nothing for rare bytes','yes for dense text only','count (vmstart.py)',449,19,'(?<p>\\((?:[^()]|(?&p))*\\))')
t('next',E+'5265','the attempt loop seeks only one byte before the start; none with one attempt','route, BOUND',X,'the word after the line start (`ERROR`) is searched once at the entry and not again; comment: scope kept to one measured shape','','-','read',39,1,'(?m)^ERROR')
t('next',E+'10903','the re-jump needs the first jump and beats the row below it by a price','FIRST, NEXT',N,'it re-uses that jump\'s position; the K<0 half guards answers ((?<=foobar)\\d*x)','','-','read',410,17,'ab?c')
t('retry',E+'12113','exact: the end of the window found is where the next attempt set is counted from','prefilter kind',N,'the window end is live only where the scan\'s language is the pattern\'s (D51 ruling 2)','','-','read',794,22,'(cat)')
t('retry',E+'12114','clamped: step by one after a failure','prefilter kind',Q,'mixed: gains x1.3 to x2.2 on 3 shapes, x0.46 on one; and it keeps where a call gives up','docs/dev/reseed/clamped.md, Apple M1, 2026-09-30','old and another box','read',148,12,'\\b(?:fail|abort)\\b.{0,64}?\\bdisk\\b')
t('retry',E+'12119','anchored: no loop where one start is tried','BOUND',N,'the text after it would be dead','','-','read',52,1,'^(?!(z|zy))x(?1)c$')
t('retry',E+'12121','adaptive-dense: reads what the start search looks for and how common it is','NEXT',Q,'a price, from a calibrated gap (studies/hyb_reseed_cal)','D149 calibration','not run again','read',52,0,'')
t('locate','src/gen/known.c:572','cover needs the DFA to finish','engine',X,'the window search is a fact of the pattern; the case that would be wrong (a widened scan) is refused by its own line, known.c:336 (C4, "erased"). The groups could be filled after, as they are after every other scan','','-','count (arm nc); not lifted, the finish machine would have to be built',178,7,'(cat)')
t('locate','src/gen/known.c:574','cover needs the match-here machine built','FINISH availability',N,'it reads the window off that machine','','-','read','','','cat')
t('locate','src/gen/lmwalk.c:310','the landmark walk needs the DFA to finish','engine',X,'as for cover: it finds a start, which the VM could fill from','','-','count (arm nc)',35,1,'(\\d+)-(\\d+)')
t('locate','src/gen/lmwalk.c:311','the landmark walk needs the match-here machine','FINISH availability',N,'it calls it at each start','','-','read','','','a+b')
t('locate','src/gen/lmwalk.c:317','the landmark walk is refused where the start search already jumps to a word, by row NAME','NEXT',X,'no figure is given; the next line already asks a price against the same row','','-','lifted: 128 moved, answers equal on 128 (46 matched on no text asked)',110,18,'colou?r')
t('locate','src/gen/lmwalk.c:318','the landmark walk must beat the start search\'s set','NEXT',Q,'a price, but one of its two constants (10 bytes a hit) is marked UNMEASURED','none for the constant','-','read',79,2,'[0-9]+-[0-9]+')
t('recover',E+'14248','the three short ways to the start are asked only where the path asks for a start','LOCATE',N,'cover and the walk already hold the start; the backward search\'s end is not yet certain','','-','read',1688,55,'colou?r')
t('recover',E+'11635','landing needs a start search','NEXT',N,'the start is where that search landed','','-','read',619,20,'a+')
t('finish',E+'11387','match-here runs its own machine only where it was built','engine, size limits',N,'nothing to call otherwise; it then runs the whole search and keeps a match at the start only','','-','count; 5 + 11 get it back with larger limits',29,18,'[a-z]{4096,}')
t('finish',C+'724','the match-here machine is built only where the DFA finishes','engine',X,'a VM hybrid has its own program for match-here, so no answer needs it; but cover and the walk want it (above)','','-','read',213,8,'(cat)')
t('finish',E+'11395','the constant priority reads the form of the backward search','LOCATE form',N,'the constant is a fact of that form\'s marks','','-','read','','','')
t('find-all','src/gen/emit_iter.c:28','which retry refuses an empty match: a second machine or the guarded program','engine',N,'the one who writes the groups must do it','','-','read',774,18,'(a*)')
t('lowering',C+'4095','lookarounds are built exactly only for the DFA','engine',N,'in front of a VM a wider scan is allowed and cheaper to build','','-','read','','','')
t('lowering',C+'924','the marked end forms are off under a widened scan','prefilter kind',N,'their distances are not true of the widened pattern','','-','read','','','')
t('lowering',C+'1601','one size rung (smaller tables) is offered to the DFA only','engine',X,'comment: no population measured','','-','read','','','')
t('compound','src/core/compound.c:269','A1: a split asks for an attempt loop over all starts, read by row name','engine, LOCATE, BOUND',Q,'a split pays only where today\'s form tries every start','none at the line','-','read',37,0,'^a|b$')
t('compound','src/core/compound.c:308','A4: every part must be a DFA','engine of each part',N,'the controller compares ends; a VM part can give up','','-','read','','','^(a)|b$')
t('compound','src/core/compound.c:319','A5: the second part must be the backward search','LOCATE of the part',X,'waits for a price','','-','read','','','^a|b')
t('kit facts',E+'1563','site_kind: which kind of asker','engine, route, prefilter',N,'decides REQUIRED or optional and which rows may serve (memfn/src/finder.c:143-247): D1c for the attempt loop alone, D1w for the others','','-','read','','','')
t('kit facts',E+'10405','pres_proof: what the start search proves','NEXT, LOCATE',Q,'as "dominated"','+32.6 %','as above','read','','','')
t('kit facts','src/gen/known.c:748','cover states its site as REPORT: the find\'s hit is the answer','LOCATE',N,'the stop must be the start itself','','-','read',1024,65,'cat')
# part 2: the masks
WHY={'LOCATE':{'char-step':(N,'steps the character machine, DFA only'),'empty':(X,'a VM pattern that matches nothing goes to the DFA by another door ('+C+'4336)'),
 'rev-end':(X,'the backward machine is built from the pattern; the row already serves a scan in front of the VM (92 corpus patterns)'),
 'cover':(X,'see its own line; a hybrid is on this route too, so the mask alone costs nothing'),'landmark-walk':(X,'as cover')},
 'WIDTH':{'':(N,'only which stamp is written')},'NEXT':{'':(X,'the row needs facts of the pattern and a loop it may move; written for the DFA\'s loop. On the VM only the start table is left'),
 'first-class':(Q,'behind an exact scan it would be a second pass'),'pred-memchr':(N,'the byte before the start is read off the attempt machine')},
 'RETRY':{'':(N,'only a scan with a VM behind it can fail after a hit')},'BOUND':{'':(N,'each engine writes its own loop bound')},
 'RECOVER':{'':(N,'the VM and the attempt loop begin at the start they report')},'FINISH':{'':(N,'no such machine elsewhere')}}
src=open(os.path.join(R,'src/gen/emit_dfa.c')).read().split('\n');slot='LOCATE';n=narrow=0
for i in range(12204,12776):
    m=re.search(r'\.slot = CAND_SLOT_(\w+)',src[i]) or re.search(r'\.slot = CAND_SLOT_(\w+)',src[i-1])
    if m:slot=m[1]
    m=re.search(r'\.routes = ([A-Z_| ]+),',src[i])
    if not m or src[i].lstrip().startswith('*'):continue
    n+=1
    if 'ALL' in m[1]:continue
    k=re.search(r'\.tok = "([^"]+)"',src[i]+src[i+1])[1];narrow+=1
    w=WHY[slot];v,why=w.get(k,w.get('',(X,'')))
    t('mask:'+slot.lower(),E+str(i+1),'%s: only on %s'%(k,m[1].strip()),'route',v,why,'','-','read','','','')
with open(os.path.join(D,'ties.tsv'),'w') as f:
    f.write('\t'.join(H)+'\n')
    for a in T:f.write('\t'.join(map(str,a))+'\n')
from collections import Counter
h=T[:len(T)-narrow]
print('table rows',n,'narrow',narrow,'hand',len(h),Counter(a[4] for a in h),Counter(a[4] for a in T[len(h):]))
