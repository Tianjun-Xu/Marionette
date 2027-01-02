# board.json -> glove_board.kicad_sch: a schematic for KiCad 8, with KiCad's own symbols. Needs an installed KiCad.
# Every pin carries the name of its net. It is made from the same data as the board, but the pin names come from
# KiCad's libraries: so KiCad can check the electrical rules, and compare pin by pin with the board.
import json,os,re,sys,uuid
LIB=os.environ.get('KICAD_SYMBOLS','C:/Program Files/KiCad/8.0/share/kicad/symbols/')
HERE=os.path.dirname(os.path.abspath(__file__)); B=json.load(open(os.path.join(HERE,'board.json')))
U=lambda s:str(uuid.uuid5(uuid.NAMESPACE_URL,'glove-board/'+s)); ROOT=U('root')
# pad names of the board -> pin numbers of the symbols (diodes: 1 is the cathode)
DIODE={'1':'2','2':'1'}; PINS={'SOD123':DIODE,'SMB':DIODE,'BUZZER':{'+':'1','-':'2'}}
PINS_OF={'Q1':{'G':'1','S':'2','D':'3'},'Q2':{'B':'1','E':'2','C':'3'}}
def pin_no(ref,kind,pin): return PINS_OF.get(ref,PINS.get(kind,{})).get(str(pin),str(pin))
PICO=['GP0','GP1','GND','GP2','GP3','GP4','GP5','GND','GP6','GP7','GP8','GP9','GND','GP10','GP11','GP12','GP13','GND','GP14','GP15',
 'GP16','GP17','GND','GP18','GP19','GP20','GP21','GND','GP22','RUN','GP26_ADC0','GP27_ADC1','AGND','GP28_ADC2','ADC_VREF','3V3_OUT','3V3_EN','GND','VSYS','VBUS']
def block(t,name):
    i=t.index('(symbol "%s"'%name); d=0; j=i
    while True:
        c=t[j]
        if c=='"':
            j+=1
            while t[j]!='"': j+=2 if t[j]=='\\' else 1
        elif c=='(': d+=1
        elif c==')':
            d-=1
            if not d: return t[i:j+1]
        j+=1
def official(lib,name):
    s=block(open(LIB+lib+'.kicad_sym',encoding='utf8').read(),name); assert '(extends' not in s,name
    return s.replace('(symbol "%s"'%name,'(symbol "%s:%s"'%(lib,name),1)
def own(name,pins,w=10.16,part=''):
    """A plain box. pins: (number, name, type, side L or R, row)"""
    h=max(p[4] for p in pins)*2.54+5.08; o=['(symbol "glove:%s" (pin_names (offset 1.016)) (exclude_from_sim no) (in_bom yes) (on_board yes)'%name]
    for k,v,y in (('Reference','U',h/2+2.54),('Value',part or name,-h/2-2.54)): o.append('(property "%s" "%s" (at 0 %.2f 0) (effects (font (size 1.27 1.27))))'%(k,v,y))
    for k in ('Footprint','Datasheet'): o.append('(property "%s" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))'%k)
    o.append('(symbol "%s_0_1" (rectangle (start %.2f %.2f) (end %.2f %.2f) (stroke (width 0.254) (type default)) (fill (type background))))'%(name,-w,h/2,w,-h/2))
    o.append('(symbol "%s_1_1"'%name)
    for no,nm,ty,side,row in pins:
        y=h/2-2.54*(row+.5)-1.27+1.27; y=round((h/2-2.54-2.54*row)/1.27)*1.27
        o.append('(pin %s line (at %.2f %.2f %d) (length 2.54) (name "%s" (effects (font (size 1.27 1.27)))) (number "%s" (effects (font (size 1.27 1.27)))))'%(ty,-w-2.54 if side=='L' else w+2.54,y,0 if side=='L' else 180,nm,no))
    return '\n'.join(o)+'))'
def pico():
    P=[]
    for i,n in enumerate(PICO,1):
        if i in (1,40): continue        # no pad on this board
        ty='power_out' if n=='3V3_OUT' else 'power_in' if n in ('GND','AGND','VSYS') else 'power_out' if n=='VBUS' else 'passive' if n=='ADC_VREF' else 'input' if n in ('RUN','3V3_EN') else 'bidirectional'
        if n=='GND' and i!=3: ty='passive'
        P.append((str(i),n,ty,'L' if i<=20 else 'R',i-1 if i<=20 else 40-i))
    return own('Pico2',P,17.78,'Raspberry Pi Pico 2')
SYM={'PICO':('glove:Pico2',pico()),
 'PROT':('glove:Protection_2S',own('Protection_2S',[('B+','B+','passive','L',0),('BM','BM','passive','L',1),('B-','B-','passive','L',2),('P+','P+','passive','R',0),('P-','P-','passive','R',2)],10.16,'2S protection board')),
 'BUCK':('glove:Mini360',own('Mini360',[('IN+','IN+','power_in','L',0),('IN-','IN-','passive','L',2),('OUT+','OUT+','power_out','R',0),('OUT-','OUT-','passive','R',2)],10.16,'Mini-360, 4.8 V'))}
def std(lib,name): return ('%s:%s'%(lib,name),official(lib,name))
for k,a in {'HTSSOP16':('Driver_Motor','DRV8833PWP'),'SSOP24':('74xx','CD74HC4067SM'),'R':('Device','R'),'C':('Device','C'),'F':('Device','Fuse'),'PTC':('Device','Polyfuse'),
 'SOD123':('Device','D_Schottky'),'SMB':('Device','D_Zener'),'Q1':('Device','Q_PMOS_GSD'),'Q2':('Device','Q_NPN_BEC'),'BUZZER':('Device','Buzzer'),'N2':('Connector_Generic','Conn_01x02'),
 'N3':('Connector_Generic','Conn_01x03'),'N4':('Connector_Generic','Conn_01x04'),'N5':('Connector_Generic','Conn_01x05'),'SW':('Switch','SW_SPDT'),'TP':('Connector','TestPoint'),'FLAG':('power','PWR_FLAG')}.items(): SYM[k]=std(*a)
def symbol_of(ref,kind):
    if ref in ('Q1','Q2','SW1'): return {'SW1':'SW'}.get(ref,ref)
    if kind in SYM: return kind
    if ref.startswith('TP'): return 'TP'
    if ref=='F4': return 'PTC'
    if ref[0] in 'RCF' and kind[0] in '01': return ref[0]
    return {'ZH2':'N2','PH2':'N2','PADS':'N2','LID':'N2','ZH3':'N3','XHV3':'N3','ZHV4':'N4','ZH5':'N5'}[kind]
VAL={'U2':'DRV8833PWPR','U3':'DRV8833PWPR','U4':'CD74HC4067SM96','U1':'Raspberry Pi Pico 2','U5':'2S protection board','U6':'Mini-360, 4.8 V','Q1':'AO3401A','BZ1':'Active buzzer','SW1':'SS12D00G3',
 'J_LR':'Sensors little + ring','J_MI':'Sensors middle + index','J_M1':'Motor 1, index','J_M2':'Motor 2, middle','J_M3':'Motor 3, ring','J_M4':'Motor 4, little','J_SERVO':'Servo (leave empty)',
 'J_CUT':'Wire link','J_LID':'To the lid board and lever switch','J_LID2':'To J_LID','J_BAT':'XT30 leads','J_BAL':'Balance plug','RS_B3':'1.8'}
FOOT={'LID':'LIDBOARD','SW':'LIDBOARD'}
def value(ref,v): return 'test point' if ref.startswith('TP') else VAL.get(ref,v) or ref
pins_sym={}
def pins_of(key):
    if key not in pins_sym:
        s=SYM[key][1]; pins_sym[key]=[(m[5],m[4],m[0],float(m[1]),float(m[2]),int(m[3])) for m in re.findall(r'\(pin (\w+) \w+\s*\(at ([-\d.]+) ([-\d.]+) (\d+)\)\s*\(length [\d.]+\).*?\(name "([^"]*)".*?\(number "([^"]*)"',s,re.S)]
    return pins_sym[key]
def parts():
    """ref -> (kind, {pin number: net})"""
    out={}; kind={p['ref']:p['kind'] for p in B['parts']}; val={p['ref']:p['val'] for p in B['parts']}
    for p in B['pads']:
        if p['ref']=='VIA': continue
        k=kind.get(p['ref'],'TP'); out.setdefault(p['ref'],(k,val.get(p['ref'],''),{}))[2][pin_no(p['ref'],k,p['pin'])]=p['net']
    out['J_LID2']=('LID','',{'1':'GND','2':'SW_ON'}); out['SW1']=('SW','',{'1':'NC_A','2':'GND','3':'SW_ON'})
    return out
def free(net): return net is None or net.startswith('NC_') or net=='BAL_NC'
def unconnected(ref,kind,no):
    """What KiCad calls the net of a pin that is not connected."""
    nm={p[0]:p[1] for p in pins_of(symbol_of(ref,kind))}[no]; return 'unconnected-(%s-%s-Pad%s)'%(ref,nm.replace('/','{slash}'),no) if nm not in ('','~',no) else 'unconnected-(%s-Pad%s)'%(ref,no)
# ---------------------------------------------------------------- where the parts stand on the sheet, mm
G={'BATTERY AND MAIN SWITCH':(15,20,[('J_BAT',20,20),('F1',45,20),('Q1',72,22),('R_G1',95,20),('C_G',112,20),('R_G2',129,20),('J_LID',160,20),('D3',195,20),
   ('J_BAL',20,55),('F2',45,55),('F3',62,55),('U5',100,55),('J_LID2',160,55),('SW1',195,55)]),
 'SUPPLIES':(15,97,[('U6',28,20),('F4',62,20),('D1',88,20),('C_SYS',112,20),('J_CUT',140,20),('C_BULK1',163,20),('C_BULK2',180,20),('R_BLEED',197,20)]),
 'VOLTAGE SENSING':(15,139,[('R_D1',20,22),('R_D2',37,22),('C_D1',54,22)]+[('R_D3',90,22),('R_D4',107,22),('C_D2',124,22)]),
 'BUZZER AND SERVO':(15,186,[('BZ1',20,22),('D2',45,22),('Q2',72,22),('R_BASE',95,22),('R_SRV',125,22),('J_SERVO',155,22)]),
 'PICO 2':(235,20,[('U1',32,42),('R_SLP',75,25)]),
 'SENSORS':(235,110,[('J_LR',18,22),('J_MI',18,55),('U4',52,45),('C_MUX',92,76)]+[('RP%d'%i,8+15*i,98) for i in range(8)]),
 'MOTOR DRIVERS':(325,20,[('U2',20,38),('RS_A2',46,15),('RS_B2',60,15),('C_VCP2',46,42),('C_VINT2',60,42),('C_VM2',74,42),('J_M1',46,68),('J_M2',72,68),
   ('U3',20,118),('RS_A3',46,95),('RS_B3',60,95),('C_VCP3',46,122),('C_VINT3',60,122),('C_VM3',74,122),('J_M3',46,148),('J_M4',72,148)]),
 'TEST POINTS':(15,230,[('TP_'+n,10+15*i,18) for i,n in enumerate(('VSW','VM','5V','3V3','GND','M1A','M1B','M2A','M2B','M3A','M3B','M4A','M4B'))])}
FLAGS=('GND','VM','VSYS','BATN','VSW','VINT2','VINT3'); NOTES=('Parts and nets are the same as on the board. Every label is a net: pins with the same label are joined.',
 'The lid board (J_LID2, SW1) snaps off and is joined to J_LID by two wires. Not built or powered yet.')
snap=lambda v:round(v/1.27)*1.27
def build():
    P=parts(); used={}; body=[]; placed=set(); nets=set()
    def put(ref,key,x,y,val,conn,show=True):
        used[key]=1; x,y=snap(x),snap(y); pin=pins_of(key); ys=[p[4] for p in pin]; xs=[p[3] for p in pin]; u=U('part/'+ref)
        small=key in ('R','C','F','PTC'); ax,ay,vx,vy=(x+2.54,y-1.27,x+2.54,y+1.27) if small else (x,y-max(ys)-7.62,x,y-max(ys)-5.08) if key not in ('U','HTSSOP16','SSOP24') else (x+12.7,y-max(ys)+2.54,x+12.7,y-max(ys)+5.08)
        if key=='FLAG': ax,ay,vx,vy=x,y-5,x,y-5
        if key in ('SOD123','SMB','BUZZER','TP','SW'): ax,ay,vx,vy=x,y-10.16,x,y-7.62
        if key in ('Q1','Q2'): ax,ay,vx,vy=x+5.08,y-1.27,x+5.08,y+1.27
        just='(justify left)' if small or key in ('HTSSOP16','SSOP24','Q1','Q2') else ''
        fp='glove:%s'%FOOT.get(P[ref][0],P[ref][0]) if ref in P else ''
        body.append('(symbol (lib_id "%s") (at %.2f %.2f 0) (unit 1) (exclude_from_sim no) (in_bom yes) (on_board %s) (dnp no) (uuid "%s")'%(SYM[key][0],x,y,'yes' if ref in P else 'no',u))
        body.append('(property "Reference" "%s" (at %.2f %.2f 0) (effects (font (size 1.27 1.27)) %s%s))'%(ref,ax,ay,just,'' if show else ' hide'))
        body.append('(property "Value" "%s" (at %.2f %.2f 0) (effects (font (size 1.27 1.27)) %s%s))'%(val,vx,vy,just,'' if key not in ('FLAG','TP') else ' hide'))
        body.append('(property "Footprint" "%s" (at %.2f %.2f 0) (effects (font (size 1.27 1.27)) hide))'%(fp,x,y))
        body.append('(property "Datasheet" "" (at %.2f %.2f 0) (effects (font (size 1.27 1.27)) hide))'%(x,y))
        for p in pin: body.append('(pin "%s" (uuid "%s"))'%(p[0],U('pin/%s/%s'%(ref,p[0]))))
        body.append('(instances (project "glove_board" (path "/%s" (reference "%s") (unit 1)))))'%(ROOT,ref))
        spots={}
        for no,nm,ty,px,py,a in pin:
            X,Y=x+px,y-py; n=conn.get(no)
            if free(n): body.append('(no_connect (at %.2f %.2f) (uuid "%s"))'%(X,Y,U('nc/%s/%s'%(ref,no)))); continue
            nets.add(n)
            if (X,Y) in spots: continue
            spots[(X,Y)]=1; r={0:180,180:0,270:90,90:270}[a]
            if key=='TP': r=270
            if key=='FLAG': r=270
            body.append('(global_label "%s" (shape passive) (at %.2f %.2f %d) (fields_autoplaced yes) (effects (font (size 1.27 1.27)) (justify %s)) (uuid "%s"))'%(n,X,Y,r,'right' if r in (180,270) else 'left',U('label/%s/%s'%(ref,no))))
    for title,(x0,y0,L) in G.items():
        body.append('(text "%s" (exclude_from_sim no) (at %.2f %.2f 0) (effects (font (size 2.54 2.54) bold) (justify left)) (uuid "%s"))'%(title,x0,y0,U('title/'+title)))
        for ref,x,y in L:
            k,v,c=P[ref]; put(ref,symbol_of(ref,k),x0+x,y0+y,value(ref,v),c); placed.add(ref)
    assert placed==set(P),set(P)^placed
    for i,n in enumerate(FLAGS): put('#FLG%02d'%(i+1),'FLAG',228+14*i,250,'PWR_FLAG',{'1':n},False)
    for i,t in enumerate(NOTES): body.append('(text "%s" (exclude_from_sim no) (at 15 %.2f 0) (effects (font (size 1.5 1.5)) (justify left)) (uuid "%s"))'%(t,272+4*i,U('note%d'%i)))
    head='(kicad_sch (version 20231120) (generator "glove_board") (generator_version "8.0") (uuid "%s") (paper "A3")\n(title_block (title "Grip glove control board") (rev "3.1") (comment 1 "Made by pcb/source/schematic.py from the board data"))\n'%ROOT
    return head+'(lib_symbols\n'+'\n'.join(SYM[k][1] for k in used)+')\n'+'\n'.join(body)+'\n(sheet_instances (path "/" (page "1"))))\n'
if __name__=='__main__':
    out=sys.argv[1] if len(sys.argv)>1 else os.path.join(HERE,'..','rev3'); t=build()
    # names and numbers that kicad.py takes over, so that both files agree
    P=parts(); json.dump({r:{'value':value(r,v),'pins':{str(p['pin']):pin_no(r,k,p['pin']) for p in B['pads'] if p['ref']==r},'free':{n:unconnected(r,k,n) for n,x in c.items() if free(x)}} for r,(k,v,c) in P.items()},open(os.path.join(HERE,'pins.json'),'w'),indent=0,sort_keys=True)
    L='(kicad_symbol_lib (version 20231120) (generator "glove_board")\n'+'\n'.join(SYM[k][1].replace('(symbol "glove:','(symbol "',1) for k in ('PICO','PROT','BUCK'))+'\n)\n'
    open(os.path.join(out,'glove.kicad_sym'),'w',encoding='utf8',newline='\n').write(L)
    open(os.path.join(out,'sym-lib-table'),'w',encoding='utf8',newline='\n').write('(sym_lib_table\n  (version 7)\n  (lib (name "glove")(type "KiCad")(uri "${KIPRJMOD}/glove.kicad_sym")(options "")(descr "Modules of the glove board"))\n)\n')
    f=os.path.join(out,'glove_board.kicad_sch')
    open(f,'w',encoding='utf8',newline='\n').write(t); print(f,len(t),'parts',len(parts()))
