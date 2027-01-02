# compares this board with the previous version (folder given as argument): parts, pads, tracks, vias, drill holes, drawn layers
import json,sys,csv,os,numpy as np
from collections import Counter
from scipy import ndimage as nd
from PIL import Image
old=sys.argv[1]; L=lambda d,f:json.load(open(os.path.join(d,f)))
A,B=L(old,'board.json'),L('.','board.json');S,T=L(old,'tracks.json'),L('.','tracks.json')
key=lambda d:json.dumps(d,sort_keys=True); C=lambda l:Counter(map(key,l))
for k in('areas','outline','corners','screws','holes','parts'): print(k,'same' if A[k]==B[k] else 'CHANGED')
print('pads',len(A['pads']),len(B['pads']))
geo=lambda l:[{k:v for k,v in p.items() if k!='net'} for p in l];print('pads without net names',"same" if geo(A['pads'])==geo(B['pads']) else 'CHANGED')
J=lambda M:{(p['ref'],p['pin'],i if p['ref']=='VIA' or p['pin']=='17' else 0):p for i,p in enumerate(q for q in M['pads'] if (q['ref'],q['pin']) not in(('U1','1'),('U1','40'))) }
a,b=J(A),J(B)
for k in a:
    if a[k]!=b.get(k): print('  pad',k[:2],{f:(a[k][f],b[k][f]) for f in a[k] if a[k][f]!=b[k][f]} if k in b else 'gone')
print('holes without copper',B.get('plain'))
for k in('segs','vias'):
    a,b=C(S[k]),C(T[k]);g=[json.loads(x) for x in (a-b).elements()];print(k,len(S[k]),len(T[k]),'added',sum((b-a).values()),'removed',dict(Counter(x['net'] for x in g)))
import gercheck as G
now={f:G.render(f) for f in sorted(os.listdir('gerber')) if not f.endswith('.drl')}
here=os.getcwd();os.chdir(old);was={f:G.render(f) for f in now};os.chdir(here)
for f in now:
    d=nd.binary_opening(now[f]!=was[f],np.ones((3,3)));main=d.copy();main[:,:int((.4-G.X0)*G.S)][int((26-G.Y0)*G.S):int((45-G.Y0)*G.S)]=0
    l,n=nd.label(nd.binary_dilation(main,iterations=12));print(f,'changed on the main board mm2 %.2f'%(main.sum()/G.S**2),'on the lid board %.2f'%((d.sum()-main.sum())/G.S**2),[tuple(round(v,1) for v in(s[1].start/G.S+G.X0,s[1].stop/G.S+G.X0,s[0].start/G.S+G.Y0,s[0].stop/G.S+G.Y0)) for s in nd.find_objects(l)])
def holes(d,f):
    t={};c='';o=Counter()
    for l in open(os.path.join(d,'gerber',f)):
        l=l.strip()
        if l[:1]=='T' and 'C' in l: t[l.split('C')[0]]=l.split('C')[1]
        elif l in t: c=t[l]
        elif l[:1]=='X': o[(l,c)]+=1
    return o
for f in('drill_plated.drl','drill_unplated.drl'): a,b=holes(old,f),holes('.',f);print(f,sum(a.values()),sum(b.values()),'removed',list(a-b),'added',list(b-a))
# lid board joined up? (from the drawn copper; gercheck.py looks at the main board only)
P=lambda x,y,l:int(G.C[l][int(round((y-G.Y0)*G.S)),int(round((x-G.X0)*G.S))])
X,Y=-19.5,41.0;pt={'lead GND':(11.9,-3.7),'lead SW_ON':(11.9,-2.2),'switch GND':(.65,4.5),'switch SW_ON':(3.15,4.5),'switch free pin':(-1.85,4.5)}
for l,n in((0,'top'),(3,'back')): print('lid board',n,{k:P(X+x,Y+y,l) for k,(x,y) in pt.items()})
