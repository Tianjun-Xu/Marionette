# printable PDF (Letter): 1:1 top, 1:1 bottom, enlarged fitting pictures, parts list; and a grouped parts list as CSV
import csv
from kicad import *
VAL={'U1':'Raspberry Pi Pico 2, 2 round male strips + 2 low round-pin sockets, 1x20','U2':'DRV8833PWPR motor driver (PWP, with heat pad)','U3':'DRV8833PWPR motor driver (PWP, with heat pad)','U4':'CD74HC4067SM96 16-way switch chip','U5':'2S battery protection board, pads B- BM B+ P- P+','U6':'Mini-360 converter, set to 4.8 V before fitting','Q1':'AO3401A P-MOSFET','Q2':'MMBT3904','BZ1':'Active buzzer','J_LR':'ZH plug socket, 5-way, side entry, S5B-ZR','J_MI':'ZH plug socket, 5-way, side entry, S5B-ZR','J_SERVO':'ZH plug socket, 3-way, side entry, S3B-ZR','J_CUT':'PH plug socket, 2-way, side entry, S2B-PH-K','J_LID':'ZH plug socket, 4-way, upright, B4B-ZR (only pins 1 and 4 used)','J_BAL':'XH balance socket, 3-way, B3B-XH-A','J_BAT':'XT30 leads, red to +, black to -'}
VAL['RS_B3']='1.8 ohm resistor (little finger motor)'
for i in '1234': VAL['J_M'+i]='ZH plug socket, 2-way, side entry, S2B-ZR'
KIND={'0805':'0805','1206':'1206','1210':'1210','SOT23':'SOT-23','SOD123':'SOD-123','SMB':'SMB','HTSSOP16':'HTSSOP-16','SSOP24':'SSOP-24'}
def val(q):
    v=VAL.get(q['ref']) or q['val']; r=q['ref'][0]
    if q['ref'] not in VAL and q['ref'][0]=='R': v+=' ohm resistor'
    elif q['ref'][:2]=='C_':
        v=v.replace('u','uF').replace('n','nF'); v+={'47uF':', 10 V or more','47uF 16V':''}.get(v,', X7R, 25 V or more')+', ceramic capacitor'
    elif r=='F': v+='' if 'PTC' in v else ' fuse'
    elif r=='D': v+=' diode'
    return v
rows={}
for q in B['parts']: rows.setdefault((val(q),KIND.get(q['kind'],'')),[]).append((PR(q['ref']) if q['kind']=='0805' else q['ref'].replace('_',''),'back' if q['side']=='B' else 'top'))
rows[('SS12D00G3 slide switch (lid board)','')]=[('SW1','top')]
R=sorted(((len(v),k[0],k[1],v) for k,v in rows.items()),key=lambda r:(r[2]=='',r[2],r[1]))
with open('parts_list.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f);w.writerow(['how many per board','part','size','names on board','side'])
    for n,v,k,P in R: w.writerow([n,v,k,' '.join(p for p,_ in P),'/'.join(sorted({s for _,s in P}))])
mm=72/25.4;pages=[]
class Pg:
    def __init__(s,h=279.4,w=215.9): s.b=[];s.w,s.h=w,h
    def t(s,x,y,z,tx,bold=False,rot=False): 
        tx=tx.replace('\\','').replace('(','\\(').replace(')','\\)');s.b.append('BT /F%d %.1f Tf %.2f %.2f Td (%s) Tj ET'%(2 if bold else 1,z,x*mm,y*mm,tx))
    def l(s,a,b,c,d,w,col='0 0 0'): s.b.append('%s RG 1 J %.3f w %.3f %.3f m %.3f %.3f l S'%(col,w*mm,a*mm,b*mm,c*mm,d*mm))
    def r(s,x,y,w,h,col): s.b.append('%s rg %.3f %.3f %.3f %.3f re f 0 0 0 rg'%(col,x*mm,y*mm,w*mm,h*mm))
def board(g,side,X,Y,k,names=False):
    M=-1 if side=='B' else 1; px=lambda x:X+M*(x+5.15)*k; py=lambda y:Y+(y-45.2)*k
    for p in B['pads']+LP:
        if p['ref']=='VIA' or p['layer'] not in(side,'B2'): continue
        w,h=p['w']*k,p['h']*k
        if p['shape']=='rect': g.r(px(p['x'])-w/2,py(p['y'])-h/2,w,h,'.80 .72 .50')
        else:
            q=min(w,h);dx,dy=(w-q)/2,(h-q)/2;g.l(px(p['x'])-dx,py(p['y'])-dy,px(p['x'])+dx+.001,py(p['y'])+dy,q,'.80 .72 .50')
        if p['drill']: g.l(px(p['x']),py(p['y']),px(p['x'])+.001,py(p['y']),p['drill']*k,'1 1 1')
    L,F=strokes('F_Silk.gto' if side=='T' else 'B_Silk.gbo')
    for a,b,c,d,w in L: g.l(px(a),py(b),px(c),py(d),w*k,'.1 .2 .5')
    for a,b,s,z in F: g.l(px(a),py(b),px(a)+.001,py(b),z[0]*k,'.1 .2 .5')
    for a,b,c,d,w in strokes('Edge_Cuts.gm1')[0]: g.l(px(a),py(b),px(c),py(d),.12,'0 0 0')
    for x,y,d in [(x,y,2.3 if r<2.3 else 5.0) for x,y,r in B['holes']]+[tuple(q) for q in B['plain']]+[(LX+x,LY+y,2.2) for x,y in LH]: 
        n=[(px(x)+d*k/2*math.cos(i*math.pi/12),py(y)+d*k/2*math.sin(i*math.pi/12)) for i in range(25)]
        for a,b in zip(n,n[1:]): g.l(*a,*b,.12)
for side,nm_ in(('T','top'),('B','back, seen from the back')):
    g=Pg();g.t(15,262,15,'Grip glove board, %s, real size'%nm_,True);g.t(15,255,10,'Print at 100 % (actual size, no fit to page). The bar must measure exactly 50 mm.')
    g.l(15,246,65,246,.4);g.l(15,244,15,248,.4);g.l(65,244,65,248,.4)
    g.t(15,235,10,'Lay the real modules and plugs on the paper. Every pin must land on its pad:' if side=='T' else 'Small parts on this side: fit them before the tall parts on the top.')
    if side=='T': g.t(15,229,10,'converter (U6), battery protection board (U5), buzzer, slide switch, all plug sockets.')
    board(g,side,107,145,1);pages.append(g)
for side,nm_ in(('T','top'),('B','back, seen from the back')):
    g=Pg();g.t(15,265,15,'Where the parts go, %s (3 x size, not for measuring)'%nm_,True);board(g,side,108,140,3 if False else 2.95);pages.append(g)
g=Pg();g.t(15,265,15,'Parts for one board',True);y=257
for x,h in((15,'No.'),(25,'Part'),(125,'Size'),(147,'Names on the board')): g.t(x,y,9,h,True)
for n,v,k,P in R:
    y-=5.2;g.t(15,y,8.5,str(n));g.t(25,y,8.5,v);g.t(125,y,8.5,k)
    T_=[p for p,_ in P]
    for i in range(0,len(T_),5):
        if i: y-=4
        g.t(147,y,8,' '.join(T_[i:i+5]))
y-=9;g.t(15,y,9,'Not built or powered yet. Have someone qualified check the design first. Check module sizes on page 1 before ordering.');pages.append(g)
ob=['<</Type/Catalog/Pages 2 0 R>>',None,'<</Type/Font/Subtype/Type1/BaseFont/Helvetica>>','<</Type/Font/Subtype/Type1/BaseFont/Helvetica-Bold>>'];kid=[]
for g in pages:
    s='\n'.join(g.b);ob.append('<</Length %d>>\nstream\n%s\nendstream'%(len(s),s));ob.append('<</Type/Page/Parent 2 0 R/MediaBox[0 0 612 792]/Contents %d 0 R/Resources<</Font<</F1 3 0 R/F2 4 0 R>>>>>>'%len(ob));kid.append('%d 0 R'%len(ob))
ob[1]='<</Type/Pages/Count %d/Kids[%s]>>'%(len(kid),' '.join(kid))
out='%PDF-1.4\n';off=[]
for i,s in enumerate(ob): off.append(len(out));out+='%d 0 obj\n%s\nendobj\n'%(i+1,s)
x=len(out);out+='xref\n0 %d\n0000000000 65535 f \n'%(len(ob)+1)+''.join('%010d 00000 n \n'%q for q in off)+'trailer<</Size %d/Root 1 0 R>>\nstartxref\n%d\n%%%%EOF\n'%(len(ob)+1,x)
open('glove_board_sheets.pdf','wb').write(out.encode('latin-1'));print(len(pages),'pages',len(R),'lines',sum(r[0] for r in R))
