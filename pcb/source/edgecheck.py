# distance from the drawn copper (Gerbers, all 4 layers, main and lid board) to every board edge: outline, slots, snap-off line and its small holes. drc.py runs this too
import re,json,numpy as np,contextlib,io
from PIL import ImageDraw,Image
LIMIT=.3
def edges():
    E=[];c=None;w=(0,0)
    for l in open('gerber/Edge_Cuts.gm1'):
        for x,y,d in re.findall(r'X(-?\d+)Y(-?\d+)D0([123])\*',l):
            q=(int(x)/1e6,int(y)/1e6)
            if d=='1': E.append((*w,*q))
            w=q
    H=[];c=0;dia={}
    for l in open('gerber/drill_unplated.drl'):
        l=l.strip();m=re.match(r'T(\d+)C([\d.]+)$',l)
        if m: dia[m[1]]=float(m[2]);continue
        m=re.match(r'T(\d+)$',l)
        if m: c=dia[m[1]];continue
        m=re.match(r'X(-?[\d.]+)Y(-?[\d.]+)$',l)
        if m and c==.5: H.append((float(m[1]),float(m[2]),c/2))
    # the snap-off lines run on between the slots
    ys=[y for x,y,r in H]
    for X in(-7.0,-4.95): E.append((X,min(ys)-.3,X,max(ys)+.3))
    return E,H
def seg(px,py,e):
    x1,y1,x2,y2=e;dx,dy=x2-x1,y2-y1;q=dx*dx+dy*dy;u=np.clip(((px-x1)*dx+(py-y1)*dy)/q,0,1) if q else 0;return np.hypot(px-x1-u*dx,py-y1-u*dy)
def run(show=True):
    with contextlib.redirect_stdout(io.StringIO()): import gercheck as G
    old=G.S,G.W,G.H;G.S,G.W,G.H=100,5700,7500;E,H=edges();out={}
    band=Image.new('1',(G.W,G.H),0);d=ImageDraw.Draw(band)   # everything within .45 mm of an edge
    for x1,y1,x2,y2 in E:
        for k in range(int(max(abs(x2-x1),abs(y2-y1))/.05)+2):
            n=int(max(abs(x2-x1),abs(y2-y1))/.05)+1;q=G.P(x1+(x2-x1)*k/n,y1+(y2-y1)*k/n);d.ellipse([q[0]-45,q[1]-45,q[0]+45,q[1]+45],fill=1)
    band=np.array(band)
    for f in G.files:
        y,x=np.nonzero(G.render(f)&band);x=x/100+G.X0;y=y/100+G.Y0;m=np.full(len(x),9.)
        for e in E: m=np.minimum(m,seg(x,y,e))
        for a,b,r in H: m=np.minimum(m,np.hypot(x-a,y-b)-r)
        i=int(m.argmin());out[f]=float(m[i]);bad=m<LIMIT-.015   # .01 mm picture, so .015 for rounding
        if show: print(f,'nearest copper to an edge %.2f at %.1f,%.1f'%(m[i],x[i],y[i]),'OK' if not bad.any() else 'TOO NEAR: %s'%sorted({(round(float(a)),round(float(b))) for a,b in zip(x[bad],y[bad])}))
    G.S,G.W,G.H=old;return out
if __name__=='__main__': run()
