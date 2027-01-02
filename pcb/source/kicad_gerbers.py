# compares the ordered Gerbers with the ones that KiCad plots from the same board: copper, loose pieces and holes
# first, in rev3: kicad-cli pcb export gerbers -o plot --layers F.Cu,In1.Cu,In2.Cu,B.Cu glove_board.kicad_pcb
#                 kicad-cli pcb export drill -o plot/ --excellon-separate-th glove_board.kicad_pcb
# then, here:     python kicad_gerbers.py ../rev3/plot
import sys,re,glob,numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as nd
S=40;D=sys.argv[1]+'/glove_board-'   # pixels per mm
def read(fn,dx=0,dy=0):   # a Gerber file as a picture of its copper
    im=Image.new('1',(57*S,75*S),0);d=ImageDraw.Draw(im);ap={};cur=None;pol=1;reg=None;pos=(0,0)
    for l in open(fn):
        l=l.strip();m=re.match(r'%ADD(\d+)([A-Za-z_]\w*),([\d.X]+)\*%',l)
        if m:
            if m[2] not in 'CRO': sys.exit('unknown shape '+l)
            ap[m[1]]=(m[2],[float(v)*S/2 for v in m[3].split('X')]);continue
        if l[:3]=='%LP': pol=int(l[3]=='D');continue
        if l=='G36*': reg=[];continue
        if l=='G37*': d.polygon(reg,fill=pol);reg=None;continue
        m=re.match(r'D(\d+)\*$',l)
        if m: cur=ap[m[1]];continue
        if re.match(r'G0?[23]X',l): sys.exit('an arc: '+l)
        for m in re.finditer(r'(?:X(-?\d+))?(?:Y(-?\d+))?D0([123])\*',l) if l[:1]!='%' else ():
            q=((int(m[1])/1e6+dx+34)*S if m[1] else pos[0],(int(m[2])/1e6+dy-8)*S if m[2] else pos[1])
            if reg is not None:
                if m[3]=='2' and reg: d.polygon(reg,fill=pol);reg=[]
                reg.append(q)
            elif m[3]!='2':
                n,v=cur;w,h=v[0],v[-1]
                for a,b in ([pos,q] if m[3]=='1' else [q]):
                    e=[a-w,b-h,a+w,b+h]
                    d.rectangle(e,fill=pol) if n=='R' else d.ellipse(e,fill=pol) if n=='C' else d.rounded_rectangle(e,radius=min(w,h),fill=pol)
                s=np.hypot(q[0]-pos[0],q[1]-pos[1])
                if m[3]=='1' and s: i,j=(pos[1]-q[1])/s*w,(q[0]-pos[0])/s*w;d.polygon([(pos[0]+i,pos[1]+j),(q[0]+i,q[1]+j),(q[0]-i,q[1]-j),(pos[0]-i,pos[1]-j)],fill=pol)
            pos=q
    return np.array(im)
def holes(fn,dx=0,dy=0):
    t={};c=0;o=[]
    for l in open(fn):
        m=re.match(r'T(\d+)C([\d.]+)',l)
        if m: t[int(m[1])]=float(m[2]);continue
        m=re.match(r'T(\d+)$',l.strip())
        if m: c=t.get(int(m[1]),0);continue
        m=re.match(r'X(-?[\d.]+)Y(-?[\d.]+)',l)
        if m: o.append((round(float(m[1])+dx,2),round(float(m[2])+dy,2),round(c,2)))
    return sorted(o)
bad=0
for f in('F_Cu.gtl','In1_Cu.g2','In2_Cu.g3','B_Cu.gbl'):
    a,b=read('gerber/'+f),read(D+f,-60,120);far=lambda m,n:(m&(nd.distance_transform_edt(~n)>.2*S)).sum()/S/S
    la,na=nd.label(a);loose=na-len(set(np.unique(la[a&b]))-{0});x,y=far(a,b),far(b,a);bad+=loose>0 or x+y>25
    print('%-10s copper %d and %d mm2 | more than 0.2 mm beyond the other: %.1f and %.1f mm2 | ordered pieces that KiCad does not have: %d'%(f,a.sum()/S/S,b.sum()/S/S,x,y,loose))
for f,k in(('drill_plated.drl','PTH.drl'),('drill_unplated.drl','NPTH.drl')):
    a,b=holes('gerber/'+f),holes(D+k,-60,120);c=b[:];miss=[]
    for h in a:
        m=[q for q in c if max(abs(h[0]-q[0]),abs(h[1]-q[1]),abs(h[2]-q[2]))<.021]
        if m: c.remove(m[0])
        else: miss.append(h)
    bad+=bool(miss or c);print(f,len(a),'and',len(b),'holes | only ordered',miss[:5],'| only in KiCad',c[:5])
print('DIFFERENT' if bad else 'THE SAME BOARD')
