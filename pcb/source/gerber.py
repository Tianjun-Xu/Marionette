# board.json + tracks.json -> gerber/ (RS-274X + Excellon), 4 layers. Copper on the outside is filled with GND; plane links of pins are thermal spokes
import json,os,math,re,numpy as np
from scipy import ndimage as nd
from PIL import Image,ImageDraw
B=json.load(open('board.json'));T=json.load(open('tracks.json'));os.makedirs('gerber',exist_ok=True)
Z=np.load('raster.npz')['lab'];G=.05;x0,y0=-33.,8.
RAW=np.load('raster.npz')['raw']
nets=sorted({p['net'] for p in B['pads']});ID={n:i+1 for i,n in enumerate(nets)}
f=lambda v:str(int(round(v*1e6)))
class Ger:
    def __init__(s,fn,func): s.a={};s.b=[];s.fn=fn;s.func=func;s.cur=None
    def ap(s,k):
        if k not in s.a: s.a[k]=10+len(s.a)
        if s.cur!=k: s.b.append('D%d*'%s.a[k]);s.cur=k
    def pol(s,d): s.b.append('%LPD*%' if d else '%LPC*%')
    def flash(s,x,y,k): s.ap(k);s.b.append('X%sY%sD03*'%(f(x),f(y)))
    def line(s,x1,y1,x2,y2,w): s.ap(('C',round(w,3)));s.b.append('X%sY%sD02*X%sY%sD01*'%(f(x1),f(y1),f(x2),f(y2)))
    def region(s,P): s.b.append('G36*');s.b.append('X%sY%sD02*'%(f(P[0][0]),f(P[0][1])));s.b+=['X%sY%sD01*'%(f(x),f(y)) for x,y in P[1:]+P[:1]];s.b.append('G37*')
    def pad(s,p,g=0):
        w,h=round(p['w']+2*g,3),round(p['h']+2*g,3)
        s.flash(p['x'],p['y'],('C',w) if p['shape']=='circle' else (('O',w,h) if p['shape']=='oval' else ('R',w,h)))
    def text(s):
        o=['%TF.FileFunction,'+s.func+'*%','%FSLAX46Y46*%','%MOMM*%','G01*']
        for k,d in s.a.items(): o.append('%%ADD%d%s,%s*%%'%(d,k[0],'X'.join('%.3f'%q for q in k[1:])))
        return o+s.b+['M02*']
    def save(s): open('gerber/'+s.fn,'w',newline='\n').write('\n'.join(s.text())+'\n')
O=[tuple(p) for p in B['outline']]
R=40   # pixels per mm
def draw(t,at):   # the copper that Gerber text t leaves, and the pixel of a point
    im=Image.new('1',(int(57*R),int(75*R)),0);d=ImageDraw.Draw(im);ap={};c=None;pol=1;reg=None;pos=(0,0)
    for l in t:
        if l[:2]=='D1' or re.match(r'D\d+\*$',l): c=ap[int(l[1:-1])];continue
        if l[:3]=='%LP': pol=int(l[3]=='D');continue
        if l=='G36*': reg=[];continue
        if l=='G37*': d.polygon(reg,fill=pol);reg=None;continue
        m=re.match(r'%ADD(\d+)(\w),([\d.X]+)',l)
        if m: ap[int(m[1])]=(m[2],[float(v)*R/2 for v in m[3].split('X')]);continue
        for x,y,k in re.findall(r'X(-?\d+)Y(-?\d+)D0([123])\*',l):
            q=at(int(x)/1e6,int(y)/1e6)
            if reg is not None: reg.append(q);continue
            if k!='2':
                n,v=c;w,h=v[0],v[-1]
                for a,b in ([pos,q] if k=='1' else [q]):
                    e=[a-w,b-h,a+w,b+h]
                    d.rectangle(e,fill=pol) if n=='R' else d.ellipse(e,fill=pol) if n=='C' else d.rounded_rectangle(e,radius=min(w,h),fill=pol)
                s=math.hypot(q[0]-pos[0],q[1]-pos[1])
                if k=='1' and s: i,j=(pos[1]-q[1])/s*w,(q[0]-pos[0])/s*w;d.polygon([(pos[0]+i,pos[1]+j),(q[0]+i,q[1]+j),(q[0]-i,q[1]-j),(pos[0]-i,pos[1]-j)],fill=pol)
            pos=q
    return np.array(im)
def drop_loose(g,mark,keep):   # clear every piece of copper without a pad, hole or track, before line `mark` of g draws them
    at=lambda x,y:((x+34.)*R,(y-8.)*R);a=draw(g.text(),at);c,n=nd.label(a);good=set()
    for x,y in keep:
        i,j=(int(round(v)) for v in at(x,y));good|=set(np.unique(c[max(0,j-20):j+21,max(0,i-20):i+21] if a[j,i]==0 else c[j,i]))
    loose=(c>0)&~np.isin(c,list(good));m=len(np.unique(c[loose]));loose=nd.binary_dilation(loose,iterations=2);b,g.b=g.b,[];g.cur=None;g.pol(0)
    for j in np.flatnonzero(loose.any(1)):
        r=np.flatnonzero(np.diff(np.concatenate([[0],loose[j].astype(int),[0]])))
        for p,q in zip(r[::2],r[1::2]): g.line(p/R-34.,(j+.5)/R+8.,q/R-34.,(j+.5)/R+8.,.04)
    g.pol(1);first=next((l for l in reversed(b[:mark]) if re.match(r'D\d+\*$',l)),None);g.b=b[:mark]+g.b+([first] if first else [])+b[mark:];return m
def frame(g,w=.8):   # keep copper .4 off the edge and off the screw holes
    g.pol(0)
    for a,b in zip(O,O[1:]+O[:1]): g.line(*a,*b,w)
    for x,y,r in B['holes']: g.flash(x,y,('C',2*r+.2))
    for x,y,d in B['plain']: g.flash(x,y,('C',d+.7))   # holes without copper
    g.pol(1)
def near(x,y,n):   # is the area of the other side of the cut-off within 1.2 mm
    o=['VSW'] if n=='VM' else ['VM'];q=int(1.6/G);j,i=int(round((y-y0)/G)),int(round((x-x0)/G));w=RAW[max(0,j-q):j+q,max(0,i-q):i+q];return any((w==ID[k]).any() for k in o)
def seg_d(x,y,e):
    x1,y1,x2,y2=e;dx,dy=x2-x1,y2-y1;q=dx*dx+dy*dy;u=max(0,min(1,((x-x1)*dx+(y-y1)*dy)/q)) if q else 0;return math.hypot(x-x1-u*dx,y-y1-u*dy)
def edge_d(x,y): return min([seg_d(x,y,e) for e in EDGE]+[math.hypot(x-a,y-b)-d/2 for a,b,d in bites])
SOLID={('U5','P-'),('U6','IN-'),('C_VM2','1'),('C_MUX','2')}   # little room for spokes here: joined all round on the outside layers
def spokes(g,p,gap,w,net=None):
    if (p.get('ref'),str(p.get('pin'))) in SOLID: return
    arms=[];a,b=p['w']/2+gap+.15,p['h']/2+gap+.15
    for i,j in((-1,0),(1,0),(0,-1),(0,1)):
        X,Y=p['x']+i*a,p['y']+j*b
        k=0
        while edge_d(X,Y)<w/2+.31 and k<15: k+=1;X,Y=X-i*.01,Y-j*.01   # stop short of the board edge
        if edge_d(X,Y)<w/2+.31: continue   # no fill between this pad and the edge: no arm there
        if net:   # only the arms that stay inside their own area
            e=a+w/2+.1;jj,ii=int(round((p['y']-y0)/G)),int(round((p['x']-x0)/G));m=int(e/G);k=int((w/2+.1)/G)
            box=RAW[jj+(0 if j==0 else 0)-k:jj+k+1,min(ii,ii+i*m):max(ii,ii+i*m)+1] if i else RAW[min(jj,jj+j*m):max(jj,jj+j*m)+1,ii-k:ii+k+1]
            if (box!=ID[net]).any(): continue
        arms.append((X,Y))
    if len(arms)<2: return   # too near the edge of its area: joined all round
    g.pol(0);g.pad(p,gap);g.pol(1)
    for X,Y in arms: g.line(p['x'],p['y'],X,Y,w)
# ---- lid board: snap-off corner beside the main board. local 0,0 at (LX,LY)
LX,LY=-19.5,41.0;MX=-4.95   # MX: the main board's edge beside it
def lp(net,x,y,w,h,layer='B2',shape='circle',drill=0): return dict(ref='LID',pin='1',net=net,x=LX+x,y=LY+y,w=w,h=h,layer=layer,shape=shape,drill=drill)
LP=[lp(n,11.3,y,1.7,1.15,'B2','oval',.75) for n,y in(('GND',-3.7),('SW_ON',-2.2))]
LP+=[lp(n,x,4.5,1.6,1.6,'B2','circle',.9) for n,x in(('NC_A',-2.5),('GND',0),('SW_ON',2.5))]
LV=[];LS=[]
def lt(l,n,w,*P): LS.extend((l,n,w,*a,*b) for a,b in zip(P,P[1:]))
lt(3,'SW_ON',.4,(2.5,4.5),(2.5,2.6),(8.8,2.6),(11.3,.1),(11.3,-2.2))
LH=[(-.3,-6.5),(-9.5,5),(7.6,6.3)]
def rr(x1,y1,x2,y2,r=1.5):
    o=[]
    for cx,cy,a in((x2-r,y1+r,-90),(x2-r,y2-r,0),(x1+r,y2-r,90),(x1+r,y1+r,180)): o+=[(cx+r*math.cos(math.radians(a+k*11.25)),cy+r*math.sin(math.radians(a+k*11.25))) for k in range(9)]
    return o
_r=rr(LX-12.5,LY-8.5,LX+12.5,LY+8.5)
LO=_r[:9]+[(LX+12.5,LY+1.6),(LX+10.5,LY+3.2),(LX+10.5,LY+8.5)]+_r[18:]
BR=[(34.5,36.7),(39.7,41.9)]
EDGE=[(*a,*b) for P in(O,LO) for a,b in zip(P,P[1:]+P[:1])]+[(LX+12.5,y,MX,y) for r in BR for y in r]
bites=[(x,r[0]+.3+k*.8,.5) for r in BR for x in(LX+12.5+.2,MX-.2) for k in range(3)]
def lid(g,l,side):
    g.pol(1);g.region(LO);g.pol(0)
    for a,b in zip(LO,LO[1:]+LO[:1]): g.line(*a,*b,.8)
    for x,y in LH: g.flash(LX+x,LY+y,('C',4.4))
    P=[p for p in LP if p['layer'] in(side,'B2')]
    for p in P:
        if p['net']=='GND': spokes(g,p,.25,.4)
    g.pol(0)
    for p in P:
        if p['net']!='GND': g.pad(p,.25)
    for a,n,w,x1,y1,x2,y2 in LS:
        if a==l: g.line(LX+x1,LY+y1,LX+x2,LY+y2,w+.5)
    for n,x,y in LV: g.flash(LX+x,LY+y,('C',1.1))
    mark=len(g.b);g.pol(1)
    for p in P:
        g.pad(p)
    for a,n,w,x1,y1,x2,y2 in LS:
        if a==l: g.line(LX+x1,LY+y1,LX+x2,LY+y2,w)
    for n,x,y in LV: g.flash(LX+x,LY+y,('C',.6))
    return len(g.b)-mark
for l,fn,func,side in((0,'F_Cu.gtl','Copper,L1,Top','T'),(3,'B_Cu.gbl','Copper,L4,Bot','B')):
    g=Ger(fn,func);g.pol(1);g.region(O);frame(g)
    pads=[p for p in B['pads'] if p['layer'] in(side,'B2')];sg=[s for s in T['segs'] if (0 if s['l']==0 else 3)==l]
    for p in pads:
        if p['net']=='GND' and p['ref']!='VIA' and p['pin']!='17': spokes(g,p,.25,.4)
    g.pol(0)
    for p in pads:
        if p['net']!='GND': g.pad(p,.25)
    for s in sg:
        if s['net']!='GND': g.line(s['x1'],s['y1'],s['x2'],s['y2'],s['w']+.5)
    for v in T['vias']:
        if v['net']!='GND': g.flash(v['x'],v['y'],('C',1.1))
    # loose islands of the fill (no GND copper in them) are cleared
    A=Z[l];other=(A!=0)&(A!=ID['GND']);d=nd.distance_transform_edt(~other)*G;yy,xx=np.mgrid[0:A.shape[0],0:A.shape[1]]
    out=np.zeros(A.shape,bool);E=np.load('raster.npz')['lab'][1]!=0
    fill=(d>.25)&nd.binary_dilation(E,iterations=9)
    c,n=nd.label(fill);good=set(np.unique(c[(A==ID['GND'])]))-{0};isl=(c>0)&~np.isin(c,list(good))
    k=0
    for j in range(0,A.shape[0],2):
        r=np.flatnonzero(np.diff(np.concatenate([[0],isl[j].astype(int),[0]])))
        for a,b in zip(r[::2],r[1::2]): g.line(x0+a*G,y0+j*G,x0+(b-1)*G,y0+j*G,.2);k+=1
    mark=len(g.b);g.pol(1)
    for p in pads:
        if p['ref']!='x': g.pad(p)
    for s in sg: g.line(s['x1'],s['y1'],s['x2'],s['y2'],s['w'])
    for v in T['vias']: g.flash(v['x'],v['y'],('C',.6))
    end=lid(g,l,side);joined=[(p['x'],p['y']) for p in pads+LP]+[(v['x'],v['y']) for v in T['vias']]+[(s['x1'],s['y1']) for s in sg]+[(LX+s[3],LY+s[4]) for s in LS if s[0]==l]
    m=drop_loose(g,mark,joined);m+=drop_loose(g,len(g.b)-end,joined);g.save();print(fn,'island strips cleared',k,'loose pieces cleared',m)
tht=[p for p in B['pads'] if p['drill']]
for l,fn,func in((1,'In1_Cu.g2','Copper,L2,Inr'),(2,'In2_Cu.g3','Copper,L3,Inr')):
    g=Ger(fn,func);g.pol(1);inside=[]
    if l==1: g.region(O)
    else:
        for n,P in B['areas'].items(): g.region([tuple(q) for q in P])
    frame(g)
    allh=[(p['x'],p['y'],p['drill'],p['net'],p) for p in tht]+[(v['x'],v['y'],.3,v['net'],None) for v in T['vias']]
    own=lambda x,y,n:(RAW if l==2 else Z[1])[int(round((y-y0)/G)),int(round((x-x0)/G))]==ID[n] and (l==1 and n=='GND' or l==2 and n in B['areas'])
    for x,y,d,n,p in allh:
        if own(x,y,n) and p and p['ref']!='VIA' and p['pin']!='17': spokes(g,dict(x=x,y=y,w=round(d+.5,3),h=round(d+.5,3),shape='circle'),.25,.6 if l==1 else .9,None if l==1 else n)
    g.pol(0)
    for x,y,d,n,p in allh:
        if not own(x,y,n): g.flash(x,y,('C',round(d+(2.3 if l==2 and n in('VM','VSW','BATF','BATP') and not(p and p['ref']=='J_CUT') and Z[0][int(round((y-y0)/G)),int(round((x-x0)/G))] and near(x,y,n) else .7),3)))
    mark=len(g.b);g.pol(1)
    for x,y,d,n,p in allh:
        if own(x,y,n) and p and p['ref']!='VIA' and p['pin']!='17':
            g.pad(dict(x=x,y=y,w=round(d+.5,3),h=round(d+.5,3),shape='circle'))
        else: g.flash(x,y,('C',round(d+.3,3)))
    m=drop_loose(g,mark,[h[:2] for h in allh]);g.save();print(fn,'loose pieces cleared',m)
for side,fn in(('T','F_Mask.gts'),('B','B_Mask.gbs')):
    g=Ger(fn,'Soldermask,'+('Top' if side=='T' else 'Bot'))
    for p in B['pads']:
        if p['layer'] in(side,'B2') and p['ref']!='VIA': g.pad(p,.05)
    for p in LP:
        if p['layer'] in(side,'B2'): g.pad(p,.05)
    for x,y in B['screws']: g.flash(x,y,('C',2.4))
    for x,y,d in B['plain']: g.flash(x,y,('C',d+.1))
    g.save()
# silkscreen: part outlines and names in a stroke font
FONT={'A':[(0,0,0,4),(0,4,1,6),(1,6,2,4),(2,4,2,0),(0,2.5,2,2.5)],'B':[(0,0,0,6),(0,6,1.5,6),(1.5,6,2,5),(2,5,1.5,3),(0,3,1.5,3),(1.5,3,2,1.5),(2,1.5,1.5,0),(1.5,0,0,0)],'C':[(2,6,0,6),(0,6,0,0),(0,0,2,0)],'D':[(0,0,0,6),(0,6,1.3,6),(1.3,6,2,4.5),(2,4.5,2,1.5),(2,1.5,1.3,0),(1.3,0,0,0)],'E':[(2,6,0,6),(0,6,0,0),(0,0,2,0),(0,3,1.5,3)],'F':[(2,6,0,6),(0,6,0,0),(0,3,1.5,3)],'G':[(2,6,0,6),(0,6,0,0),(0,0,2,0),(2,0,2,3),(2,3,1,3)],'I':[(1,0,1,6)],'J':[(2,6,2,0),(2,0,0,0),(0,0,0,2)],'K':[(0,0,0,6),(2,6,0,3),(0,3,2,0)],'L':[(0,6,0,0),(0,0,2,0)],'M':[(0,0,0,6),(0,6,1,3),(1,3,2,6),(2,6,2,0)],'N':[(0,0,0,6),(0,6,2,0),(2,0,2,6)],'O':[(0,0,0,6),(0,6,2,6),(2,6,2,0),(2,0,0,0)],'P':[(0,0,0,6),(0,6,2,6),(2,6,2,3),(2,3,0,3)],'Q':[(0,0,0,6),(0,6,2,6),(2,6,2,0),(2,0,0,0),(1,2,2.3,-.6)],'R':[(0,0,0,6),(0,6,2,6),(2,6,2,3),(2,3,0,3),(.6,3,2,0)],'S':[(2,6,0,6),(0,6,0,3),(0,3,2,3),(2,3,2,0),(2,0,0,0)],'T':[(0,6,2,6),(1,6,1,0)],'U':[(0,6,0,0),(0,0,2,0),(2,0,2,6)],'V':[(0,6,1,0),(1,0,2,6)],'W':[(0,6,.5,0),(.5,0,1,3),(1,3,1.5,0),(1.5,0,2,6)],'X':[(0,0,2,6),(0,6,2,0)],'Y':[(0,6,1,3),(2,6,1,3),(1,3,1,0)],'Z':[(0,6,2,6),(2,6,0,0),(0,0,2,0)],'0':[(0,0,0,6),(0,6,2,6),(2,6,2,0),(2,0,0,0)],'1':[(1,0,1,6),(1,6,.3,5)],'2':[(0,6,2,6),(2,6,2,3),(2,3,0,3),(0,3,0,0),(0,0,2,0)],'3':[(0,6,2,6),(2,6,2,0),(2,0,0,0),(.4,3,2,3)],'4':[(0,6,0,3),(0,3,2,3),(2,6,2,0)],'5':[(2,6,0,6),(0,6,0,3),(0,3,2,3),(2,3,2,0),(2,0,0,0)],'6':[(2,6,0,6),(0,6,0,0),(0,0,2,0),(2,0,2,3),(2,3,0,3)],'7':[(0,6,2,6),(2,6,.7,0)],'8':[(0,0,0,6),(0,6,2,6),(2,6,2,0),(2,0,0,0),(0,3,2,3)],'9':[(2,0,2,6),(2,6,0,6),(0,6,0,3),(0,3,2,3)],'+':[(0,3,2,3),(1,2,1,4)],'-':[(0,3,2,3)],'_':[(0,0,2,0)],' ':[],'.':[(1,0,1,.3)]}
def text(g,t,x,y,h=1.,mir=False,w=.15):
    k=h/6;W=(len(t)*3-1)*k;sx=-1 if mir else 1
    for i,c in enumerate(t.upper()):
        for a,b,c1,d in FONT[c]: g.line(x+sx*(-W/2+(i*3+a)*k),y-h/2+b*k,x+sx*(-W/2+(i*3+c1)*k),y-h/2+d*k,w)
SZ={'1206':(4.6,2.1),'0805':(3.5,1.7),'SOD123':(5,1.7),'SMB':(7.2,3.9),'1210':(4.7,3.0),'SOT23':(3.1,3.8),'HTSSOP16':(5.4,8.4),'SSOP24':(8.7,9.6),'PROT':(38,8),'BUCK':(17,11),'PICO':(21,51),'BUZZER':(9.2,9.2),'PADS':(5,2.6)}
SHOW=[('LITTLE',-25,17.1),('+RING',-25,15.6),('MIDDLE',-17.95,17.1),('+INDEX',-17.95,15.6),('M1',-10.95,15.4),('M2',-6.2,15.4),('M3',-1.45,15.4),('M4',3.3,15.4),('CUT-OFF',8.75,16.95),('SERVO',14.95,15.1),('LID',20.0,16.16,.7),('BATT',-2.2,72.0,.8),('BAL',-2.3,42.3,.9),('XT30',-2.3,62.2,.9),('PLUG',-2.3,60.2,.9),('ON TOP',-2.3,58.2,.65),('VSW',14.3,24.95),('5V',12.6,23.6),('3V',12.35,21.0),('VM',12.6,18.5),('GND',20.4,26.6)]
def PR(r): return {'C_MUX':'CM','C_VINT2':'CN2','C_VINT3':'CN3','C_VCP2':'CP2','C_VCP3':'CP3'}.get(r,r.replace('_',''))
import csv
with open('parts.csv','w',newline='',encoding='utf8') as fh:
    w=csv.writer(fh);w.writerow(['name','printed on board','value','size','side','x mm','y mm','turned'])
    for p in sorted(B['parts'],key=lambda p:(p['side'],p['ref'])): w.writerow([p['ref'],PR(p['ref']) if p['kind']=='0805' else p['ref'].replace('_','') if p['kind'] in('1206','1210') else p['ref'],p['val'],p['kind'],'back' if p['side']=='B' else 'top',p['x'],p['y'],p['rot']])
for side,fn in(('T','F_Silk.gto'),('B','B_Silk.gbo')):
    g=Ger(fn,'Legend,'+('Top' if side=='T' else 'Bot'))
    for p in B['parts']:
        if p['side']!=side or p['kind'] not in SZ or p['kind']=='PADS': continue
        w,h=SZ[p['kind']]
        if p['rot']%180 : w,h=h,w
        x,y=p['x'],p['y'];q=[(x-w/2,y-h/2),(x+w/2,y-h/2),(x+w/2,y+h/2),(x-w/2,y+h/2)]
        for a,b in zip(q,q[1:]+q[:1]): g.line(*a,*b,.12)
        if p['kind'] in('HTSSOP16','SSOP24'): g.flash(x-w/2+.3,y-h/2-.35,('C',.4))
        big=p['kind'] in('PROT','BUCK','BUZZER','SSOP24');text(g,PR(p['ref']) if p['kind']=='0805' else p['ref'].replace('_','') if p['kind'] in('1206','1210') else '' if p['kind']=='PADS' else p['ref'],x,y,1.0 if big else .65 if p['kind']=='0805' else .75,side=='B',.13)
    # which way round: K and a bar at the cathode, a dot at pin 1
    PD=[p for p in B['pads']+LP if p['ref']!='VIA' and p['layer'] in(side,'B2')]
    free=lambda x,y:min([math.hypot(max(0,abs(x-p['x'])-p['w']/2),max(0,abs(y-p['y'])-p['h']/2)) for p in PD])
    CP={q['ref']:q for q in B['parts']}
    def inbody(ref,x,y):   # under the part itself, or off the board
        q=CP[ref]
        if q['kind'] in('SOT23','SMB','SOD123'):
            w,h={'SOT23':(3.0,1.5),'SMB':(4.8,3.9),'SOD123':(3.0,1.8)}[q['kind']];w,h=(h,w) if q['rot']%180 else (w,h)
            if abs(x-q['x'])<w/2+.3 and abs(y-q['y'])<h/2+.3: return True
        return x>21.2 or x<-31.5 or y>80.9 or (x<-4.4 and y>31)
    def spot(p,r=.75): return max(((p['x']+(p['w']/2+r)*i,p['y']+(p['h']/2+r)*j) for i,j in((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1))),key=lambda q:min(free(*q),.6)-(.001*math.hypot(q[0]-p['x'],q[1]-p['y']))-(1 if inbody(p['ref'],*q) else 0))
    for ref,t in(('D1','K'),('D2','K'),('D3','K')):
        q={str(p['pin']):p for p in B['pads'] if p['ref']==ref and p['layer']==side}
        if not q: continue
        a,b=q['1'],q['2'];L_=math.hypot(b['x']-a['x'],b['y']-a['y']);ux,uy=(b['x']-a['x'])/L_,(b['y']-a['y'])/L_;h=(b['w'] if ux else b['h'])/2+.3
        cx,cy=b['x']-ux*h,b['y']-uy*h;g.line(cx-uy*.9,cy-ux*.9,cx+uy*.9,cy+ux*.9,.3)
        x,y=spot(b);print('mark',t,ref,'%.1f %.1f'%(x,y),'free %.2f'%free(x,y));text(g,t,x,y,1.,side=='B',.18)
    for p in B['pads']:
        if (p['ref']=='Q1' and p['pin']=='G' or p['ref']=='Q2' and p['pin']=='B') and p['layer']==side or side=='T' and p['ref'][:2]=='J_' and p['ref'] not in('J_BAT','J_BAL','J_CUT') and str(p['pin'])=='1':
            x,y=spot(p,.4);print('dot',p['ref'],'%.1f %.1f'%(x,y),'free %.2f'%free(x,y));g.flash(x,y,('C',.45))
    if side=='T':
        NAME={('U5','B-'):'B-',('U5','BM'):'BM',('U5','B+'):'B+',('U5','P-'):'P-',('U5','P+'):'P+',('U6','IN-'):'IN-',('U6','IN+'):'IN+',('U6','OUT-'):'OUT-',('U6','OUT+'):'OUT+',('BZ1','+'):'+',('J_BAL','1'):'-',('J_BAL','2'):'M',('J_BAL','3'):'+',('J_LID','1'):'G',('J_LID','2'):'X',('J_LID','3'):'X',('J_LID','4'):'SW',('J_BAT','1'):'+',('J_BAT','2'):'-'}
        for p in B['pads']:
            t=NAME.get((p['ref'],str(p['pin'])))
            if t: x,y=(p['x']+p['w']/2+.75,p['y']) if p['ref']=='J_BAL' else (p['x']-p['w']/2-.45-.3*len(t),p['y']) if p['ref']=='J_LID' else (p['x'],p['y']+(p['h']/2+.7)*(1 if p['y']<60 or p['y']==66 else -1)); text(g,t,x,y,.8,w=.13)
        for t,y in(('G',-3.7),('SW',-2.2)): text(g,t,LX+9.8 if t!='G' else LX+10,LY+y,.8,w=.13)
        for t,x,y,*q in SHOW: text(g,t,x,y,q[0] if q else 1.0)
        for a,b in(((-4.6,50),(-.05,50)),((-4.6,70.1),(-.05,70.1))): g.line(*a,*b,.15)   # where the XT30 pair lies
        for p in B['pads']:
            if p['ref'].startswith('TP_M'): text(g,p['ref'][-1],p['x'],p['y']-1.05,.7,w=.12)
    if side=='T':
        for t,x,y in(('ON',4.9,1.4),('OFF',-4.9,1.4)): text(g,t,LX+x,LY+y,1.1)
        for x,y,w,h in((0,4.5,8.6,3.7),):
            r=[(LX+x-w/2,LY+y-h/2),(LX+x+w/2,LY+y-h/2),(LX+x+w/2,LY+y+h/2),(LX+x-w/2,LY+y+h/2)]
            for a,b in zip(r,r[1:]+r[:1]): g.line(*a,*b,.12)
    g.pol(0)
    for p in B['pads']+LP:
        if p['layer'] in(side,'B2') and p['ref']!='VIA': g.pad(p,.1)
    g.save()
g=Ger('Edge_Cuts.gm1','Profile,NP')
def edge(P,x):
    for a,b in zip(P,P[1:]+P[:1]):
        if abs(a[0]-x)<1e-3 and abs(b[0]-x)<1e-3 and abs(a[1]-b[1])>5:
            lo,hi=sorted((a[1],b[1]));c=[lo]+[v for r in BR for v in r]+[hi]
            for u,v in zip(c[::2],c[1::2]): g.line(x,u,x,v,.1)
        else: g.line(*a,*b,.1)
edge(O,MX);edge(LO,LX+12.5)
for r in BR:
    for y in r: g.line(LX+12.5,y,MX,y,.1)
g.save()
def exc(fn,hs):
    t=sorted({h[2] for h in hs});o=['M48','METRIC,TZ']+['T%02dC%.3f'%(i+1,d) for i,d in enumerate(t)]+['%','G90','G05']
    for i,d in enumerate(t): o.append('T%02d'%(i+1));o+=['X%.3fY%.3f'%(h[0],h[1]) for h in hs if h[2]==d]
    open('gerber/'+fn,'w',newline='\n').write('\n'.join(o+['M30'])+'\n')
exc('drill_plated.drl',[(p['x'],p['y'],p['drill']) for p in tht]+[(v['x'],v['y'],.3) for v in T['vias']]+[(p['x'],p['y'],p['drill']) for p in LP if p['drill']]+[(LX+x,LY+y,.3) for n,x,y in LV])
exc('drill_unplated.drl',[(x,y,2.3 if r<2.3 else 5.0) for x,y,r in B['holes']]+[tuple(q) for q in B['plain']]+[(LX+x,LY+y,2.2) for x,y in LH]+bites)
print(len(tht),'pad holes',len(T['vias']),'vias',os.listdir('gerber'))
