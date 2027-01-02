# independent check of tracks.json + board.json on a 0.05 mm raster: shorts, clearance, all nets joined, inner areas whole
import json,numpy as np,math,sys
from scipy import ndimage as nd
B=json.load(open('board.json'));T=json.load(open('tracks.json'))
G=.05;x0,y0=-33.,8.;NX,NY=int(56/G),int(75/G);YY,XX=np.mgrid[0:NY,0:NX].astype(np.float32);XX=XX*G+x0;YY=YY*G+y0
nets=sorted({p['net'] for p in B['pads']});ID={n:i+1 for i,n in enumerate(nets)}
def poly(P):
    m=np.zeros((NY,NX),bool);j=len(P)-1
    for i in range(len(P)):
        a,b=P[i];c,d=P[j]
        if b!=d: m^=((b>YY)!=(d>YY))&(XX<(c-a)*(YY-b)/(d-b)+a)
        j=i
    return m
inside=poly(B['outline']);
for a,b,r in B['holes']: inside&=((XX-a)**2+(YY-b)**2)>(r if r>2.3 else 1.15)**2
for a,b,d in B['plain']: inside&=((XX-a)**2+(YY-b)**2)>(d/2)**2
edge=nd.distance_transform_edt(inside)*G
lab=[np.zeros((NY,NX),np.int16) for _ in range(4)]   # L1, L2 GND, L3 power, L4
short=[]
def win(xa,xb,ya,yb): return slice(max(0,int((ya-y0)/G)-1),int((yb-y0)/G)+2),slice(max(0,int((xa-x0)/G)-1),int((xb-x0)/G)+2)
def put(l,w,m,n,what):
    s=lab[l][w];bad=m&(s!=0)&(s!=ID[n])
    if bad.any(): short.append((l,n,what))
    s[m]=ID[n]
holes=[]
for p in B['pads']:
    x,y,w,h=p['x'],p['y'],p['w'],p['h'];W=win(x-w/2,x+w/2,y-h/2,y+h/2);X,Y=XX[W],YY[W]
    if p['shape']=='rect': m=(abs(X-x)<=w/2)&(abs(Y-y)<=h/2)
    elif p['shape']=='circle': m=(X-x)**2+(Y-y)**2<=(w/2)**2
    else:
        r=min(w,h)/2;dx=np.maximum(0,abs(X-x)-(w/2-r));dy=np.maximum(0,abs(Y-y)-(h/2-r));m=dx**2+dy**2<=r*r
    for l in {'T':[0],'B':[3],'B2':[0,3]}[p['layer']]: put(l,W,m,p['net'],p['ref']+'.'+p['pin'])
    if p['drill']: holes.append((x,y,p['drill']/2,p['net'],p['ref']))
for s in T['segs']:
    r=s['w']/2;a,b,c,d=s['x1'],s['y1'],s['x2'],s['y2'];W=win(min(a,c)-r,max(a,c)+r,min(b,d)-r,max(b,d)+r);X,Y=XX[W],YY[W];LL=(c-a)**2+(d-b)**2
    t=np.clip(((X-a)*(c-a)+(Y-b)*(d-b))/LL,0,1);put(0 if s['l']==0 else 3,W,(X-a-t*(c-a))**2+(Y-b-t*(d-b))**2<=r*r+1e-6,s['net'],'track')
for v in T['vias']:
    W=win(v['x']-.3,v['x']+.3,v['y']-.3,v['y']+.3);m=(XX[W]-v['x'])**2+(YY[W]-v['y'])**2<=.09
    for l in(0,3): put(l,W,m,v['net'],'via')
    holes.append((v['x'],v['y'],.15,v['net'],'v'))
for h in holes: pass
# inner layers
ar={n:poly(P)&(edge>.4) for n,P in B['areas'].items()}
lab[1][edge>.4]=ID['GND']
for n,m in ar.items(): lab[2][m]=ID[n]
raw=lab[2].copy()
for x,y,r,n,ref in holes:
    q=r+1.15;W=win(x-q,x+q,y-q,y+q);d2=(XX[W]-x)**2+(YY[W]-y)**2;HI=('VSW','BATF','BATP')
    for l,s in((1,lab[1][W]),(2,lab[2][W])):
        own=ID[n];cut=(d2<=(r+.35)**2)&(s!=own)&(s!=0);s[cut]=0
        if ref!='J_CUT' and (n=='VM' or n in HI):   # 1 mm between the battery side and the motor supply
            for o in(HI if n=='VM' else('VM',)): s[(d2<=q*q)&(s==ID[o])]=0
        s[d2<=(r+.15)**2]=own
print('shorts:',short[:10])
# clearance: distance from each net's copper to the next, outside layers
def clr(l):
    A=lab[l];worst=[];o=nd.find_objects(A)
    for i,sl in enumerate(o):
        if sl is None: continue
        k=24;w=(slice(max(0,sl[0].start-k),sl[0].stop+k),slice(max(0,sl[1].start-k),sl[1].stop+k));a=A[w];other=(a!=0)&(a!=i+1)
        if not other.any(): continue
        d=nd.distance_transform_edt(~other)*G;m=d[a==i+1].min();worst.append((round(float(m)-G,2),nets[i]))
    return sorted(worst)[:6]
for l,nm in((0,'L1'),(2,'L3'),(3,'L4')): print(nm,'smallest gaps',clr(l))
for l in(0,3):
    m=lab[l]!=0; print('copper to edge, layer',l+1,round(float(edge[m].min()),2))
hv=np.isin(lab[2],[ID['VSW']]);d=nd.distance_transform_edt(~hv)*G;print('VSW to VM inside %.2f'%(d[lab[2]==ID['VM']].min()-G))
for l in(0,3):
    v=np.isin(lab[l],[ID['VSW'],ID['BATF'],ID['BATP']]);d=nd.distance_transform_edt(~v)*G;m=lab[l]==ID['VM'];w=np.where(m,d,9);j=np.unravel_index(w.argmin(),w.shape);print('VSW side to VM on L%d %.2f at %.1f,%.1f'%(l+1,w.min()-G,XX[j],YY[j]))
# connection: union of components over layers by holes
par={}
def find(a):
    while par.setdefault(a,a)!=a: a=par[a]
    return a
comp=[]
for l in range(4):
    C=np.zeros((NY,NX),np.int32);k=0
    A=lab[l]
    for i,sl in enumerate(nd.find_objects(A)):
        if sl is None: continue
        c,n=nd.label(A[sl]==i+1,np.ones((3,3)));C[sl]=np.where(c>0,c+k,C[sl]);k+=n
    comp.append(C)
at=lambda l,x,y:int(comp[l][int(round((y-y0)/G)),int(round((x-x0)/G))])
for x,y,r,n,ref in holes:
    ks=[(l,at(l,x,y)) for l in range(4) if at(l,x,y)]
    for q in ks[1:]: par[find(q)]=find(ks[0])
open_=[];
for n in nets:
    if n.startswith('NC'): continue
    s={}
    for p in B['pads']:
        if p['net']==n: s.setdefault(find((0 if p['layer']!='B' else 3,at(0 if p['layer']!='B' else 3,p['x'],p['y']))),[]).append(p['ref']+'.'+p['pin'])
    if len(s)>1: open_.append((n,[v[:4] for v in s.values()]))
print('nets',len([n for n in nets if n[:2]!='NC']),'open:',open_)
for n in B['areas']:
    c,k=nd.label(lab[2]==ID[n]);sz=sorted(np.bincount(c.ravel())[1:]*G*G)[::-1];print('area',n,'pieces mm2',[round(float(z),1) for z in sz[:4]])
c,k=nd.label(lab[1]==ID['GND']);print('GND plane pieces',[round(float(z)*G*G,1) for z in sorted(np.bincount(c.ravel())[1:])[::-1][:3]])
# narrowest neck of each power area between source and load: largest width still joined
def neck(n,a,b):
    m=lab[2]==ID[n];d=nd.distance_transform_edt(m)*G;best=0
    for w in np.arange(.2,3,.1):
        c,_=nd.label(d>=w/2);f=lambda q:set(np.unique(c[win(q[0]-1.3,q[0]+1.3,q[1]-1.3,q[1]+1.3)]))-{0}
        if f(a)&f(b): best=w
    return round(float(best),1)
print('narrowest: VSW tab-plug',neck('VSW',(-1.2,67.6),(7.75,15.25)),'VSW-buck',neck('VSW',(-1.2,67.6),(13.3,66)),'VM plug-drivers',neck('VM',(9.75,15.25),(15,44)),'5V buck-fuse',neck('5V',(13.3,80),(18.7,18)))
hh=[(math.hypot(a[0]-b[0],a[1]-b[1])-a[2]-b[2],a[4],b[4],a[0],a[1]) for i,a in enumerate(holes) for b in holes[i+1:]];print('hole to hole min',[(round(q[0],2),)+q[1:] for q in sorted(hh)[:3]])
np.savez_compressed('raster.npz',lab=np.array(lab),raw=raw)
for l in(0,3):
    w=np.where(lab[l]!=0,edge,9);j=np.unravel_index(w.argmin(),w.shape);print('nearest to edge L%d: %.2f at %.1f,%.1f net %s'%(l+1,w[j],XX[j],YY[j],nets[lab[l][j]-1]))
