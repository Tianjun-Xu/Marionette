# every part's pads on the board against KiCad's own footprint library. Run it with KiCad's own Python:
#   "C:/Program Files/KiCad/8.0/bin/python.exe" footprints.py
import math,os,pcbnew
L=os.environ.get('KICAD_FOOTPRINTS','C:/Program Files/KiCad/8.0/share/kicad/footprints/'); b=pcbnew.LoadBoard('glove_board.kicad_pcb'); mm=pcbnew.ToMM
LIB={'HTSSOP16':('Package_SO','HTSSOP-16-1EP_4.4x5mm_P0.65mm_EP3.4x5mm',{}),'SSOP24':('Package_SO','SSOP-24_5.3x8.2mm_P0.65mm',{}),'PICO':('Module','RaspberryPi_Pico_Common_THT',{}),
'SOT23':('Package_TO_SOT_SMD','SOT-23',{}),'SOD123':('Diode_SMD','D_SOD-123',{}),'SMB':('Diode_SMD','D_SMB',{}),
'0805':('Resistor_SMD','R_0805_2012Metric_Pad1.20x1.40mm_HandSolder',{}),'1206':('Resistor_SMD','R_1206_3216Metric_Pad1.30x1.75mm_HandSolder',{}),'1210':('Capacitor_SMD','C_1210_3225Metric',{}),
'PH2':('Connector_JST','JST_PH_S2B-PH-K_1x02_P2.00mm_Horizontal',{}),'ZHV4':('Connector_JST','JST_ZH_B4B-ZR_1x04_P1.50mm_Vertical',{}),'XHV3':('Connector_JST','JST_XH_B3B-XH-A_1x03_P2.50mm_Vertical',{}),
'ZH2':('Connector_JST','JST_ZH_B2B-ZR_1x02_P1.50mm_Vertical',{}),'ZH3':('Connector_JST','JST_ZH_B3B-ZR_1x03_P1.50mm_Vertical',{}),'ZH5':('Connector_JST','JST_ZH_B5B-ZR_1x05_P1.50mm_Vertical',{})}
done={}
for f in b.GetFootprints():
    kind=f.GetFPID().GetLibItemName().c_str(); 
    if kind in ('HOLE','TP'): continue
    if kind not in LIB: done.setdefault((kind,'no official footprint'),[]).append(f.GetReference()); continue
    lib,name,M=LIB[kind]; o=pcbnew.FootprintLoad(L+lib+'.pretty',name)
    if o is None: print('no such footprint',name); continue
    back=f.GetLayer()==pcbnew.B_Cu
    A={}; 
    for p in f.Pads():
        q=p.GetPosition(); k=M.get(p.GetNumber(),p.GetNumber()); s=p.GetSize(); A.setdefault(k,[]).append((mm(q.x),mm(q.y),mm(s.x),mm(s.y),mm(p.GetDrillSize().x)))
    O={}
    for p in o.Pads():
        if not p.GetNumber(): continue
        q=p.GetPosition(); s=p.GetSize(); O.setdefault(p.GetNumber(),[]).append((mm(q.x),mm(q.y),mm(s.x),mm(s.y),mm(p.GetDrillSize().x),p.GetAttribute()==pcbnew.PAD_ATTRIB_SMD))
    big=lambda l:max(l,key=lambda e:e[2]*e[3]); N=[k for k in A if k in O]; best=None
    for r in range(4):
        R=lambda x,y:[(x,y),(y,-x),(-x,-y),(-y,x)][r]
        P=[]
        for k in N:
            x,y,w,h,d=big(O[k])[:5]; x=-x if back else x; X,Y=R(x,y); W,H=(w,h) if r%2==0 else (h,w); P.append((k,X,Y,W,H,d))
        cx=sum(big(A[k])[0] for k in N)/len(N)-sum(p[1] for p in P)/len(P); cy=sum(big(A[k])[1] for k in N)/len(N)-sum(p[2] for p in P)/len(P)
        # pads are judged by what they cover: inner and outer ends, so a longer pad for hand soldering is fine
        e=max(math.hypot(big(A[k])[0]-X-cx,big(A[k])[1]-Y-cy) for k,X,Y,W,H,d in P)
        if best is None or e<best[0]: best=(e,r,[(k,big(A[k]),(X+cx,Y+cy,W,H,d)) for k,X,Y,W,H,d in P])
    e,r,P=best; cov=min(max(0,min(a[0]+a[2]/2,c[0]+c[2]/2)-max(a[0]-a[2]/2,c[0]-c[2]/2))*max(0,min(a[1]+a[3]/2,c[1]+c[3]/2)-max(a[1]-a[3]/2,c[1]-c[3]/2))/(c[2]*c[3]) for k,a,c in P)
    dr=max([abs(a[4]-c[4]) for k,a,c in P]); miss=[k for k in O if k not in A]; extra=[k for k in A if k not in O]
    done.setdefault((kind,name,'pad centres within %.2f mm'%e,'covers at least %.0f %% of each official pad'%(100*cov),'hole size differs by %.2f'%dr,'official pins not on the board: %s'%miss,'extra: %s'%extra),[]).append(f.GetReference())
for k,v in done.items(): print(k[0],'|',' | '.join(k[1:]),'|',' '.join(v))
