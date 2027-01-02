# reads glove_board.kicad_pcb back: every net joined? shorts? smallest gaps, rings, edge distance
import json,re,math,sys
from collections import defaultdict
t=open('glove_board.kicad_pcb',encoding='utf8').read()
tok=re.findall(r'"(?:[^"\\]|\\.)*"|[()]|[^\s()]+',t)
st=[[]]
for k in tok:
    if k=='(': st.append([])
    elif k==')': e=st.pop(); st[-1].append(e)
    else: st[-1].append(k.strip('"') if k[0]=='"' else k)
D=st[0][0]; g=lambda e,n:next((x for x in e if isinstance(x,list) and x and x[0]==n),None); F=float
net={x[1]:x[2] for x in D if x[0]=='net'}
IT=[]  # (net,layers,shape,(params),label)
def cap(x1,y1,x2,y2,r): return (x1,y1,x2,y2,r)
rects=[];caps=[];holes=[]
L4=('F.Cu','In1.Cu','In2.Cu','B.Cu')
for e in D:
    if e[0]=='footprint':
        a=g(e,'at');ox,oy=F(a[1]),F(a[2]);ref=[x for x in e if x[0]=='fp_text' and x[1]=='reference'][0][2]
        for p in e:
            if p[0]!='pad': continue
            at=g(p,'at');x,y=ox+F(at[1]),oy+F(at[2]);w,h=map(F,g(p,'size')[1:3]);d=g(p,'drill');d=F(d[1]) if d else 0
            if p[2]=='np_thru_hole': holes.append((x,y,d,ref));continue
            n=g(p,'net')[2];ly=L4 if '*.Cu' in g(p,'layers') else [q for q in g(p,'layers') if q.endswith('.Cu')]
            lab=ref+'.'+p[1]
            if p[3]=='rect': IT.append((n,ly,'R',(x-w/2,y-h/2,x+w/2,y+h/2),lab,d,(x,y)))
            else:
                r=min(w,h)/2;dx,dy=max(0,w/2-r),max(0,h/2-r);IT.append((n,ly,'C',(x-dx,y-dy,x+dx,y+dy,r),lab,d,(x,y)))
    if e[0]=='segment':
        a,b=g(e,'start'),g(e,'end');IT.append((net[g(e,'net')[1]],[g(e,'layer')[1]],'C',(F(a[1]),F(a[2]),F(b[1]),F(b[2]),F(g(e,'width')[1])/2),'track',0,None))
    if e[0]=='via':
        a=g(e,'at');x,y=F(a[1]),F(a[2]);IT.append((net[g(e,'net')[1]],L4,'C',(x,y,x,y,F(g(e,'size')[1])/2),'via',F(g(e,'drill')[1]),(x,y)))
def psd(px,py,x1,y1,x2,y2):
    dx,dy=x2-x1,y2-y1;q=dx*dx+dy*dy;u=0 if q==0 else max(0,min(1,((px-x1)*dx+(py-y1)*dy)/q));return math.hypot(px-x1-u*dx,py-y1-u*dy)
def cr(a,b,c,d):
    o=lambda p,q,r:(q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0]);return o(a,b,c)*o(a,b,d)<0 and o(c,d,a)*o(c,d,b)<0
def ssd(A,B):
    if cr(A[:2],A[2:4],B[:2],B[2:4]): return 0
    return min(psd(*A[:2],*B[:4]),psd(*A[2:4],*B[:4]),psd(*B[:2],*A[:4]),psd(*B[2:4],*A[:4]))
def edges(R): x1,y1,x2,y2=R;return [(x1,y1,x2,y1),(x2,y1,x2,y2),(x2,y2,x1,y2),(x1,y2,x1,y1)]
def dist(a,b):
    if a[2]=='C' and b[2]=='C': return ssd(a[3],b[3])-a[3][4]-b[3][4]
    if a[2]=='R' and b[2]=='R':
        A,B=a[3],b[3];return math.hypot(max(0,A[0]-B[2],B[0]-A[2]),max(0,A[1]-B[3],B[1]-A[3]))
    if a[2]=='C': a,b=b,a
    R,c=a[3],b[3]
    if any(R[0]<=c[i]<=R[2] and R[1]<=c[i+1]<=R[3] for i in(0,2)): return -c[4]
    return min(ssd(e,c) for e in edges(R))-c[4]
def box(i):
    if i[2]=='R': return i[3]
    x1,y1,x2,y2,r=i[3];return min(x1,x2)-r,min(y1,y2)-r,max(x1,x2)+r,max(y1,y2)+r
bx=[box(i) for i in IT];P=list(range(len(IT)))
def fd(a):
    while P[a]!=a: P[a]=P[P[a]];a=P[a]
    return a
lids=lambda i:False
near=[]
for l in L4:
    ix=sorted((k for k in range(len(IT)) if l in IT[k][1]),key=lambda k:bx[k][0])
    for a,i in enumerate(ix):
        for j in ix[a+1:]:
            if bx[j][0]>bx[i][2]+.3: break
            if bx[j][1]>bx[i][3]+.3 or bx[i][1]>bx[j][3]+.3: continue
            d=dist(IT[i],IT[j])
            if IT[i][0]==IT[j][0]:
                if d<=0: P[fd(i)]=fd(j)
            elif d<.2-1e-6: near.append((round(d,3),l,IT[i][0],IT[i][4],IT[j][0],IT[j][4]))
def inside(x,y,Q):
    c=False
    for (a,b),(p,q) in zip(Q,Q[1:]+Q[:1]):
        if (b>y)!=(q>y) and x<(p-a)*(y-b)/(q-b)+a: c=not c
    return c
Z=[(g(e,'net_name')[1],g(e,'layer')[1],[(F(p[1]),F(p[2])) for p in g(g(e,'polygon'),'pts')[1:]]) for e in D if e[0]=='zone' and g(e,'layer')]   # (not the areas without fill)
for k,(n,l,Q) in enumerate(Z):   # planes join own-net holes and pads inside them (outside fills are not relied on, but listed)
    m=[i for i,it in enumerate(IT) if it[0]==n and l in it[1] and it[6] and inside(*it[6],Q)]
    if l.startswith('In'):
        for i in m[1:]: P[fd(i)]=fd(m[0])
at={it[4]:i for i,it in enumerate(IT) if it[4] not in('track','via')}
for a,b in(('J_LID.1','J_LID2.1'),('J_LID.4','J_LID2.2')): P[fd(at[a])]=fd(at[b])   # the lid lead, two wires soldered by hand
size=lambda Q:(max(p[0] for p in Q)-min(p[0] for p in Q))*(max(p[1] for p in Q)-min(p[1] for p in Q))
for n,l,Q in Z:   # the snap-off lid board: its ground area joins the switch and the lead
    if n=='GND' and not l.startswith('In') and all(inside(*IT[at[q]][6],Q) for q in('J_LID2.1','SW1.2')) and not inside(*IT[at['J_LID.1']][6],Q): P[fd(at['SW1.2'])]=fd(at['J_LID2.1'])
gr=defaultdict(lambda:defaultdict(list))
for i,it in enumerate(IT):
    if it[4]!='track' and it[4]!='via': gr[it[0]][fd(i)].append(it[4])
want={};pad=json.load(open('pins.json',encoding='utf8'))   # the netlist's names for pins (K, +, G ...) and the pads' numbers
num=lambda q:q.split('.')[0]+'.'+pad.get(q.split('.')[0],{}).get('pins',{}).get(q.split('.',1)[1],q.split('.',1)[1])
for r in open('netlist.txt',encoding='utf8'):
    m=re.fullmatch(r'([\w+-]+): (.+)',r.strip())
    if m and len(m[2].split())>1: want[m[1]]={num(q) for q in m[2].split()}   # (a net with one pin is not connected to anything)
have={n:{q for c in v.values() for q in c} for n,v in gr.items()}
bad={n:want[n]-have.get(n,set()) for n in want if want[n]-have.get(n,set())};split={n:[len(c)<9 and c or len(c) for c in v.values()] for n,v in gr.items() if len(v)>1}
print('PINS','OK' if not bad else 'FAILED','nets with two or more pins:',len(want),'missing from the board:',bad)
print('NETS','OK' if not split else 'FAILED','in more than one piece:',split)
print('gaps under 0.2:',sorted(near)[:12],len(near))
print('smallest ring',min((round((min(i[3][2]-i[3][0],i[3][3]-i[3][1])/2 if i[2]=='R' else i[3][4])-i[5]/2,3),i[4]) for i in IT if i[5]))
E_=[(*map(F,g(e,'start')[1:3]),*map(F,g(e,'end')[1:3])) for e in D if e[0]=='gr_line' and g(e,'layer')[1]=='Edge.Cuts']
ed=[]
for i in IT:
    for s in E_:
        c=('','','C',(*s,0)); ed.append((round(dist(i,c),3),i[0],i[4]))
print('closest copper to edge',sorted(ed)[:4])
hd=sorted((round(dist(i,('','','C',(x,y,x,y,d/2))),3),i[0],i[4],r) for i in IT for x,y,d,r in holes)[:4];print('closest copper to plain holes',hd)
ends=defaultdict(int)
for a in E_:
    for p in((round(a[0],2),round(a[1],2)),(round(a[2],2),round(a[3],2))): ends[p]+=1
# copper to edge: pads, tracks and vias exactly, then everything that is drawn (fills and spokes too) on all four layers
import edgecheck
CE,CH=edgecheck.edges();K=lambda q:(q[0]+60,120-q[1])
x_=[(round(min([dist(i,('','','C',(*K(e[:2]),*K(e[2:]),0))) for e in CE]+[dist(i,('','','C',(*K(h),*K(h),h[2]))) for h in CH]),3),i[0],i[4]) for i in IT]
print('edge distance, exact, pads tracks vias',sorted(x_)[:3]);ge=edgecheck.run()
print('EDGE DISTANCE','OK' if min(x_)[0]>=.3-1e-6 and min(ge.values())>=.3-.015 else 'FAILED','(limit 0.3)')
print('outline closed',all(v%2==0 for v in ends.values()),len(E_))
hh=[(i[6],i[5]) for i in IT if i[5]]+[((x,y),d) for x,y,d,r in holes]
print('closest holes',min(round(math.hypot(a[0][0]-b[0][0],a[0][1]-b[0][1])-a[1]/2-b[1]/2,3) for k,a in enumerate(hh) for b in hh[k+1:]))
