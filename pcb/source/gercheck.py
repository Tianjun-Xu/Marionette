# draws the finished Gerber files from their text alone and checks them against the netlist
import re,json,numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as nd
S=25;X0,Y0=-34.,8.;W,H=int(57*S),int(75*S)
P=lambda x,y:((x-X0)*S,(y-Y0)*S)
def render(fn):
    im=Image.new('1',(W,H),0);d=ImageDraw.Draw(im);ap={};cur=None;pol=1;reg=None;pos=(0,0)
    for l in open('gerber/'+fn):
        l=l.strip()
        m=re.match(r'%ADD(\d+)([CRO]),([\d.X]+)\*%',l)
        if m: ap[int(m[1])]=(m[2],[float(v) for v in m[3].split('X')]);continue
        if l.startswith('%LP'): pol=1 if l[3]=='D' else 0;continue
        if l=='G36*': reg=[];continue
        if l=='G37*': d.polygon(reg,fill=pol);reg=None;continue
        if re.match(r'D\d+\*$',l): cur=ap[int(l[1:-1])];continue
        for x,y,c in re.findall(r'X(-?\d+)Y(-?\d+)D0([123])\*',l):
            q=P(int(x)/1e6,int(y)/1e6)
            if reg is not None: reg.append(q);continue
            if c=='3':
                k,v=cur;w=v[0]*S/2;h=(v[1] if len(v)>1 else v[0])*S/2
                if k=='R': d.rectangle([q[0]-w,q[1]-h,q[0]+w,q[1]+h],fill=pol)
                elif k=='C': d.ellipse([q[0]-w,q[1]-w,q[0]+w,q[1]+w],fill=pol)
                else: d.rounded_rectangle([q[0]-w,q[1]-h,q[0]+w,q[1]+h],radius=min(w,h),fill=pol)
            if c=='1':
                r=cur[1][0]*S/2;a=np.array(pos);b=np.array(q);n=np.hypot(*(b-a))
                if n>1e-6: t=(b-a)/n*r;o=np.array([-t[1],t[0]]);d.polygon([tuple(a+o),tuple(b+o),tuple(b-o),tuple(a-o)],fill=pol)
                for z in(a,b): d.ellipse([z[0]-r,z[1]-r,z[0]+r,z[1]+r],fill=pol)
            pos=q
    return np.array(im)
files=['F_Cu.gtl','In1_Cu.g2','In2_Cu.g3','B_Cu.gbl'];L=[render(f) for f in files]
for f,a in zip(files,L): Image.fromarray((a[::-1]*255).astype(np.uint8)).save('ger_'+f.split('.')[0]+'.png')
C=[nd.label(a)[0] for a in L];par={}
def find(a):
    while par.setdefault(a,a)!=a: a=par[a]
    return a
dia={};c=0
for l in open('gerber/drill_plated.drl'):
    m=re.match(r'T(\d+)C([\d.]+)',l)
    if m: dia[m[1]]=float(m[2]);continue
    m=re.match(r'T(\d+)$',l.strip())
    if m: c=dia.get(m[1],0);continue
    m=re.match(r'X(-?[\d.]+)Y(-?[\d.]+)',l)
    if m:
        x,y=P(float(m[1]),float(m[2]));r=c/2*S+.7;yy,xx=np.ogrid[-9*3:28,-27:28];ms=(xx**2+yy**2<=r*r);jy,jx=int(round(y)),int(round(x));hit=set()
        for i in range(4):
            y0,x0=max(0,jy-27),max(0,jx-27);w=C[i][y0:jy+28,x0:jx+28];M=ms[y0-(jy-27):,x0-(jx-27):][:w.shape[0],:w.shape[1]];hit|={(i,int(k)) for k in np.unique(w[M]) if k}
        hit=list(hit)
        for h in hit[1:]: par[find(h)]=find(hit[0])
B=json.load(open('board.json'));g={};own={}
for p in B['pads']:
    x,y=P(p['x'],p['y']);i=3 if p['layer']=='B' else 0
    if p['drill']: x+= (p['w']+p['drill'])/4*S if p['w']>=p['h'] else 0
    k=C[i][int(round(y)),int(round(x))]
    if not k: print('no copper at',p['ref'],p['pin']);continue
    f=find((i,int(k)));g.setdefault(p['net'],set()).add(f);own.setdefault(f,set()).add(p['net'])
print('nets split:',[n for n,s in g.items() if len(s)>1],'| nets joined together:',[s for s in own.values() if len(s)>1])

nets=sorted(g)
for i in range(4):
    m={}
    for p in B['pads']+[dict(v,layer='B2',w=0,h=0,drill=.3,ref='v',pin='') for v in json.load(open('tracks.json'))['vias']]:
        if i in(0,3) and p['layer'] not in('B2','T' if i==0 else 'B') or i in(1,2) and not p['drill']: continue
        x,y=P(p['x'],p['y']);k=C[i][int(round(y)),int(round(x))]
        if k: m.setdefault(int(k),{}).setdefault(p['net'],(p['ref'],p['pin'],p['x'],p['y']))
    for k,v in m.items():
        if len(v)>1: print('layer',i+1,v)
