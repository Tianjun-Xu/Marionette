# board.json + tracks.json -> glove_board.kicad_pcb (KiCad 7 or later). Copper areas are written unfilled: press B in KiCad to fill them
import re,uuid,contextlib,io
with contextlib.redirect_stdout(io.StringIO()):
    from gerber import *
import json,os
PJ=json.load(open('pins.json')) if os.path.exists('pins.json') else {}      # from schematic.py
def renamed(p,ref):
    q=PJ.get(ref); no=str(p['pin'])
    if not q or p['ref']=='VIA': return p
    no=q['pins'].get(no,no); return dict(p,pin=no,net=q['free'].get(no,p['net']))
B['pads']=[renamed(p,p['ref']) for p in B['pads']]
LP=[renamed(dict(p,pin=str(i%2+1 if i<2 else i-1)),'J_LID2' if i<2 else 'SW1') for i,p in enumerate(LP)]
nm=sorted({p['net'] for p in B['pads']+LP}); N={n:i+1 for i,n in enumerate(nm)}
K=lambda x,y:'%.4f %.4f'%(x+60,120-y)
U=lambda:'(tstamp %s)'%uuid.uuid4()
o=['(kicad_pcb (version 20221018) (generator glove_board)','(general (thickness 1.6))','(paper "A4")','(title_block (title "Grip glove control board") (rev "3.1") (comment 1 "4 layers: parts and signals / GND / VSW VM 5V 3V3 / parts and signals"))',
'(layers (0 "F.Cu" signal) (1 "In1.Cu" power) (2 "In2.Cu" power) (31 "B.Cu" signal) (36 "B.SilkS" user "B.Silkscreen") (37 "F.SilkS" user "F.Silkscreen") (38 "B.Mask" user) (39 "F.Mask" user) (34 "B.Paste" user) (35 "F.Paste" user) (44 "Edge.Cuts" user) (46 "B.CrtYd" user "B.Courtyard") (47 "F.CrtYd" user "F.Courtyard") (48 "B.Fab" user) (49 "F.Fab" user))',
'(setup (pad_to_mask_clearance 0.05))','(net 0 "")']+['(net %d "%s")'%(i,n) for n,i in N.items()]
def pad(p,ox,oy):
    t='thru_hole' if p['drill'] else 'smd'; sh=p['shape']; s='F' if p['layer']=='T' else 'B'
    ly='"*.Cu" "*.Mask"' if p['drill'] else '"%s.Cu" "%s.Mask"'%(s,s)+('' if p['ref'].startswith('TP') or p.get('ref')=='U1' else ' "%s.Paste"'%s)
    return '(pad "%s" %s %s (at %.4f %.4f) (size %.3f %.3f)%s (layers %s) (net %d "%s") %s)'%(p['pin'],t,sh,p['x']-ox,oy-p['y'],p['w'],p['h'],' (drill %.3f)'%p['drill'] if p['drill'] else '',ly,N[p['net']],p['net'],U())
def foot(ref,val,kind,x,y,side,pads):
    L=side; thr=any(p['drill'] for p in pads)
    o.append('(footprint "glove:%s" (layer "%s.Cu") %s (at %s) (attr %s)'%(kind,L,U(),K(x,y),'through_hole' if thr else 'smd'))
    j=' (justify mirror)' if L=='B' else ''
    o.append('(fp_text reference "%s" (at 0 0) (layer "%s.Fab") (effects (font (size 0.8 0.8) (thickness 0.12))%s) %s)'%(ref,L,j,U()))
    o.append('(fp_text value "%s" (at 0 1.2) (layer "%s.Fab") hide (effects (font (size 0.8 0.8) (thickness 0.12))%s) %s)'%(PJ.get(ref,{}).get('value') or val or kind,L,j,U()))
    o.extend(pad(p,x,y) for p in pads); o.append(')')
by={}
for p in B['pads']: by.setdefault(p['ref'],[]).append(p)
seen=set()
for q in B['parts']:
    foot(q['ref'],q['val'],q['kind'],q['x'],q['y'],'B' if q['side']=='B' else 'F',by[q['ref']]); seen.add(q['ref'])
vias=[(v['net'],v['x'],v['y']) for v in T['vias']]+[(n,LX+x,LY+y) for n,x,y in LV]
for r,P in by.items():
    if r in seen: continue
    if r=='VIA': vias+=[(p['net'],p['x'],p['y']) for p in P]; continue
    foot(r,'test point','TP',P[0]['x'],P[0]['y'],'F' if P[0]['layer']!='B' else 'B',P)
LP2=[('J_LID2','LID',LP[0:2]),('SW1','SS12D00G3',LP[2:5])]
for r,v,P in LP2:
    P=[dict(p,pin=str(i+1),ref=r) for i,p in enumerate(P)]
    foot(r,v,'LIDBOARD',sum(p['x'] for p in P)/len(P),sum(p['y'] for p in P)/len(P),'F',P)
for i,(x,y,d) in enumerate([(x,y,2.3 if r<2.3 else 5.0) for x,y,r in B['holes']]+[tuple(q) for q in B['plain']]+[(LX+x,LY+y,2.2) for x,y in LH]+bites):
    o.append('(footprint "glove:HOLE" (layer "F.Cu") %s (at %s) (attr board_only exclude_from_pos_files exclude_from_bom) (fp_text reference "H%d" (at 0 0) (layer "F.Fab") hide (effects (font (size 0.5 0.5) (thickness 0.08))) %s) (fp_text value "" (at 0 0) (layer "F.Fab") hide (effects (font (size 0.5 0.5) (thickness 0.08))) %s) (pad "" np_thru_hole circle (at 0 0) (size %.2f %.2f) (drill %.2f) (layers "*.Cu" "*.Mask") %s))'%(U(),K(x,y),i+1,U(),U(),d,d,d,U()))
def seg(n,l,w,a,b,c,d): o.append('(segment (start %s) (end %s) (width %.3f) (layer "%s") (net %d) %s)'%(K(a,b),K(c,d),w,'F.Cu' if l==0 else 'B.Cu',N[n],U()))
for s in T['segs']: seg(s['net'],s['l'],s['w'],s['x1'],s['y1'],s['x2'],s['y2'])
for l,n,w,a,b,c,d in LS: seg(n,l,w,LX+a,LY+b,LX+c,LY+d)
for n,x,y in vias: o.append('(via (at %s) (size 0.6) (drill 0.3) (layers "F.Cu" "B.Cu") (net %d) %s)'%(K(x,y),N[n],U()))
def zone(n,ly,P,pr=0,c=.25,con=''): o.append('(zone (net %d) (net_name "%s") (layer "%s") %s (hatch edge 0.5) (priority %d) (connect_pads%s (clearance %.2f)) (min_thickness 0.2) (fill (thermal_gap 0.2) (thermal_bridge_width 0.4)) (polygon (pts %s)))'%(N[n],n,ly,U(),pr,con,c,' '.join('(xy %s)'%K(*q) for q in P)))
for ly in('F.Cu','In1.Cu','B.Cu'): zone('GND',ly,O)
for ly in('F.Cu','B.Cu'): zone('GND',ly,LO)
def keep(x,y,d):   # no fill near a screw or a hole without copper, as in the Gerbers
    P=[(x+d/2*math.cos(k*math.pi/16)/math.cos(math.pi/32),y+d/2*math.sin(k*math.pi/16)/math.cos(math.pi/32)) for k in range(32)]
    o.append('(zone (net 0) (net_name "") (layers "F.Cu" "In1.Cu" "In2.Cu" "B.Cu") %s (hatch edge 0.5) (connect_pads (clearance 0)) (min_thickness 0.2) (keepout (tracks allowed) (vias allowed) (pads allowed) (copperpour not_allowed) (footprints allowed)) (fill (thermal_gap 0.2) (thermal_bridge_width 0.4)) (polygon (pts %s)))'%(U(),' '.join('(xy %s)'%K(*q) for q in P)))
for x,y,r in B['holes']: keep(x,y,2*r+.2)
for x,y,d in B['plain']: keep(x,y,d+.7)
for x,y in LH: keep(LX+x,LY+y,4.4)
for p in B['pads']:   # pads joined all round on the outside, as in the Gerbers
    if (p['ref'],str(p['pin'])) in SOLID:
        a,b=p['w']/2+.7,p['h']/2+.7;R=[(p['x']+i*a,p['y']+j*b) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))]
        for ly in(('F.Cu','B.Cu') if p['drill'] else ('F.Cu',) if p['layer']=='T' else ('B.Cu',)): zone('GND',ly,R,9,con=' yes')
for i,(n,P) in enumerate(B['areas'].items()): zone(n,'In2.Cu',P,i+1,.2)
def strokes(fn):
    ap={};cur=None;x=y=0;L=[];F=[];dark=True
    for l in open('gerber/'+fn):
        l=l.strip()
        m=re.match(r'%ADD(\d+)(\w),([\d.X]+)\*%',l)
        if m: ap[m[1]]=(m[2],[float(q) for q in m[3].split('X')]);continue
        if l.startswith('%LP'): dark=l[3]=='D';continue
        m=re.fullmatch(r'D(\d+)\*',l)
        if m: cur=ap[m[1]];continue
        for a,b,d in re.findall(r'X(-?\d+)Y(-?\d+)D0([123])\*',l):
            a,b=int(a)/1e6,int(b)/1e6
            if dark and d=='1': L.append((x,y,a,b,cur[1][0]))
            if dark and d=='3': F.append((a,b)+cur)
            x,y=a,b
    return L,F
if __name__=='__main__':
    for fn,ly in(('F_Silk.gto','F.SilkS'),('B_Silk.gbo','B.SilkS'),('Edge_Cuts.gm1','Edge.Cuts')):
        L,F=strokes(fn)
        for a,b,c,d,w in L: 
            if (a,b)!=(c,d): o.append('(gr_line (start %s) (end %s) (stroke (width %.3f) (type solid)) (layer "%s") %s)'%(K(a,b),K(c,d),w,ly,U()))
        for a,b,s,z in F: o.append('(gr_circle (center %s) (end %s) (stroke (width 0) (type solid)) (fill solid) (layer "%s") %s)'%(K(a,b),K(a+z[0]/2,b),ly,U()))
    o.append(')'); t='\n'.join(o)+'\n'; open('glove_board.kicad_pcb','w',encoding='utf8',newline='\n').write(t)
    # rules to check against: 0.3 mm to a milled edge is JLCPCB's advice, 0.2 mm is this board's own smallest gap
    import json
    json.dump({'board':{'design_settings':{'rules':{'min_clearance':.2,'min_copper_edge_clearance':.3,'min_track_width':.2,'min_through_hole_diameter':.3,'min_via_diameter':.6,'min_hole_to_hole':.25,'min_resolved_spokes':2},'rule_severities':{'lib_footprint_issues':'ignore'}}},'meta':{'filename':'glove_board.kicad_pro','version':1},'net_settings':{'classes':[{'name':'Default','clearance':.2,'track_width':.2,'via_diameter':.6,'via_drill':.3}],'meta':{'version':3}}},open('glove_board.kicad_pro','w'),indent=1)
    print('brackets',t.count('(')-t.count(')'),'footprints',t.count('(footprint'),'segments',t.count('(segment'),'vias',t.count('(via '),'zones',t.count('(zone'),'nets',len(N),len(t))
