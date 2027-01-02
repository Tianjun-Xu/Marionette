"""Does the glove add 50 N of grip?  Run: python -I grip_calc.py   (about 20 s, <200 MB).  Units mm, N, N.mm, deg."""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from geom import *
import json
np.set_printoptions(precision=2,suppress=True)
# ---------------- ASSUMED inputs (nominal; Monte Carlo range beside each) ----------------
MU=0.12          # line on PTFE, tunnels, flares and housing (0.06..0.20, mode 0.12)
MU_POST=0.15     # line on the steel post (only matters for the motor)
T0=35.0          # line pull where it leaves the pack, as read by the luggage scale (tuning window 33.3..36.3)
KG=0.5           # glove + foam stiffness about the middle joint, N.mm/deg, from 25 deg (0.2..1.5)
LEV=0.95         # lever left after ring slip, skin and TPU give (0.88..1.0)
PROJ=0.87        # share of the segment force along the dynamometer's axis (0.75..1.0), = 2/2.3, see notes
MCP={25:90,35:80,50:70,70:60}   # knuckle bend on each object size
SIZES=[25,35,50,70]; REF=50
F=build(); C=read_main()
wr=np.array([.043,49.976,.026]); kn=dict(index=[23.593,-38.498,8.197],middle=[1.769,-40.72,13.436],ring=[-17.278,-34.679,7.748],little=[-34.461,-25.4,-1.823])
SEG={}
for f in FING:
    k=np.array(kn[f]); pip=F[f].pip
    p,_=housing(f)
    SEG[f]=dict(L1=float(np.linalg.norm(pip-k)),L2=2*abs(C[f]['pip_band'][2]),t=C[f]['band']['finger_h']/2+2.0,
      mcp0=acos(unit(k-wr)@unit(pip-k))/D, hturn=turning(p)/D)
def pose(f,Dia,scale=1.0):
    """middle-joint bend when first and middle segments both touch a cylinder and the knuckle is bent MCP[Dia]"""
    s=SEG[f]; rho=Dia/2+(s['t']+.6)*scale; L1=s['L1']*scale
    a=L1-rho*tan(MCP[Dia]/2*D); lim=C[f]['ring']['max_bend']
    return min(lim,2*atan(max(a,5)/rho)/D)
def tensions(f,th,mu,T,wrist=0,mcp=70,x=None,muh=None):
    x=x or F[f]; muh=mu if muh is None else muh
    o=x.at(th); extra=max(0,mcp-SEG[f]['mcp0'])
    hs=(SEG[f]['hturn']+extra+wrist)*D
    Ts=T*exp(-muh*hs)
    Tn=Ts*exp(-mu*(x.r['turn']+o['near']['ring_wrap']))
    Tf=Tn*exp(-mu*(o['near']['band_wrap']+x.b['turn']+o['far']['band_wrap']))
    return Ts,Tn,Tf,o,hs/D
def finger(f,Dia=REF,mu=MU,T=T0,wrist=0,arm=None,kg=KG,lev=LEV,th=None,mcp=None):
    th=pose(f,Dia) if th is None else th; mcp=MCP[Dia] if mcp is None else mcp
    Ts,Tn,Tf,o,hs=tensions(f,th,mu,T,wrist,mcp); a2=F[f].a_sensor if arm is None else arm
    tq=Tn*o['near']['arm']+Tf*o['far']['arm']; net=tq*lev-kg*max(0,th-25)
    return dict(th=th,Ts=Ts,Tn=Tn,Tf=Tf,rn=o['near']['arm'],rf=o['far']['arm'],tq=tq,net=net,N=net/a2,a2=a2,hs=hs,strand=Tn+Tf,
      knuckle=net/a2*(a2+SEG[f]['L1']*cos(th*D)))
total=lambda **k:sum(finger(f,**k)['N'] for f in FING)
out={}
def P(*a): print(*a)
P('== 0. checks ==')
# hand case: no friction, 10 N line, lever 10, contact 20 mm out: two strands x 10 N x 10 mm / 20 mm = 10 N
P('hand case: 2x10x10/20 =',2*10*10/20)
ck=finger('index',mu=0,kg=0,lev=1,T=10); h=.05
Lt=lambda t:sum(F['index'].at(t)[k]['L'] for k in('near','far'))
P('no friction, 10 N line: torque by arms %.3f, by virtual work T*dL/dth %.3f N.mm'%(ck['tq'],-10*(Lt(ck['th']+h)-Lt(ck['th']-h))/(2*h*D)))
def newton(f,Dia=REF):
    """second method: planar force balance of the band+middle segment, then of the ring+first segment. Glove only (no kg, lev=1)"""
    r=finger(f,Dia,kg=0,lev=1); x=F[f]; th=r['th']; o=x.at(th)
    # 2D frame: joint at origin, x along first segment away from knuckle, y dorsal
    e1=unit(x.zR-x.ax*(x.zR@x.ax)); e2=unit(x.MR[:,1]-x.ax*(x.MR[:,1]@x.ax)); e2=unit(e2-e1*(e1@e2))
    FB=np.zeros(2); MB=0
    for nm,T in(('near',r['Tn']),('far',r['Tf'])):
        sg=np.sign(x.r[nm][0]); Rm=rot(x.ax,-(th-x.drawn)*D*x.sign)
        L,a_,b_,q,d=strand(-x.vR+x.MR@x.r[nm],x.MR@x.r[nm+'_d'],Rm@(-x.vB+x.MB@(x.b['near']*[sg,1,1])),Rm@(x.MB@(x.b['near_d']*[sg,1,1])))
        fv=np.array([-d@e1,-d@e2])*T; q2=np.array([q@e1,q@e2]); FB+=fv; MB+=q2[0]*fv[1]-q2[1]*fv[0]
    u=np.array([cos(th*D),-sin(th*D)]); n=np.array([-sin(th*D),-cos(th*D)]); c=u*r['a2']+n*SEG[f]['t']
    # unknown: N on the finger along -n, joint reaction Rj (2)
    A=np.array([[-n[0],1,0],[-n[1],0,1],[-(c[0]*n[1]-c[1]*n[0]),0,0]]); N,Rx,Ry=np.linalg.solve(A,[-FB[0],-FB[1],-MB])
    # ring + first segment: gets -FB (same lines), moment -MB about joint, -Rj; housing push and line pull at the socket cancel. Moment about the knuckle:
    L1=SEG[f]['L1']; Fx,Fy=-FB[0]-Rx,-FB[1]-Ry
    return r['N'],N, abs(-MB+L1*Fy), r['N']*(r['a2']+L1*cos(th*D))
for f in FING: P(f,'push on object: torque method %.2f, force balance %.2f N | knuckle torque needed: force balance %.0f, direct %.0f N.mm'%newton(f))

P('\n== 2. friction, from the files (deg) ==')
for f in FING:
    x=F[f]; r=finger(f); s=SEG[f]; o=x.at(r['th'])
    P('%-7s housing drawn %.0f, knuckle drawn %.0f->70, housing in grip %.0f | ring tunnel %.0f + mouth %.0f | band mouths %.0f+%.0f, over the back %.0f'%(f,s['hturn'],s['mcp0'],r['hs'],x.r['turn']/D,o['near']['ring_wrap']/D,o['near']['band_wrap']/D,o['far']['band_wrap']/D,x.b['turn']/D))
for m in(.05,.08,.12,.15,.20): P('mu %.2f'%m,' '.join('%s: ring %.0f near %.0f far %.0f N;'%(f,*[finger(f,mu=m)[k] for k in('Ts','Tn','Tf')]) for f in FING),'sum on object %.0f'%total(mu=m))
P('\n== 3. lever arm mm (near/far) ==')
for f in FING: P(f,' '.join('%d:%.1f/%.1f'%(t,F[f].at(t)['near']['arm'],F[f].at(t)['far']['arm']) for t in range(0,(81 if f=='little' else 91),10)), '| line drawn in 0->full %.1f mm'%(sum(F[f].at(0)[k]['L']-F[f].at(C[f]['ring']['max_bend'])[k]['L'] for k in('near','far'))))
P('\n== 4a. by finger, %d mm object, wrist straight, 35 N =='%REF)
for f in FING:
    r=finger(f); P('%-7s bend %.0f | at ring %.1f | near %.1f far %.1f (sum %.1f) | arms %.1f/%.1f | torque %.0f, after losses %.0f | contact %.1f mm out | push %.1f N | knuckle needs %.2f N.m'%(f,r['th'],r['Ts'],r['Tn'],r['Tf'],r['strand'],r['rn'],r['rf'],r['tq'],r['net'],r['a2'],r['N'],r['knuckle']/1000))
P('sum (a) %.1f N, dynamometer (b) %.1f N, knuckles together %.2f N.m'%(total(),PROJ*total(),sum(finger(f)['knuckle'] for f in FING)/1000))
P('\n== 4b. by object size ==')
def hook(f,Dia):
    r=finger(f,Dia); s=SEG[f]; th=r['th']*D
    m=(r['a2']+s['L1']*cos(th))/(s['L1']*sin(th)-s['t']); return m, r['net']/(r['a2']+max(m,0)*s['t'])
for d in SIZES:
    rs=[finger(f,d) for f in FING]; w=[finger(f,d,wrist=40)['N'] for f in FING]
    P('%d mm: bends %s | N %s | (a) %.1f (b) %.1f | wrist bent 40: (a) %.1f (b) %.1f | knuckle need %.2f N.m each avg | friction needed with idle knuckle %s, then sum %.0f N'%(d,[round(r['th']) for r in rs],[round(r['N'],1) for r in rs],sum(r['N'] for r in rs),PROJ*sum(r['N'] for r in rs),sum(w),PROJ*sum(w),np.mean([r['knuckle'] for r in rs])/1000,[round(hook(f,d)[0],2) for f in FING],sum(hook(f,d)[1] for f in FING)))
P('contact place, 50 mm bend:')
for nm,fn in(('band centre',lambda f:F[f].a_centre),('hook sensor',lambda f:F[f].a_sensor),('end-joint crease',lambda f:SEG[f]['L2']),('fingertip pad (needs own end-joint muscle)',lambda f:SEG[f]['L2']*cos(25*D)+10)):
    v=sum(finger(f,arm=fn(f))['N'] for f in FING); P('  %-45s arm %s  (a) %.1f (b) %.1f'%(nm,[round(fn(f),1) for f in FING],v,v*PROJ))
P('\n== 5. losses, sum N ==')
for nm,k in(('none',dict(kg=0,lev=1)),('glove stiffness',dict(kg=KG,lev=1)),('+ slip/give',dict()),('stiff hand/glove 2 N.mm/deg',dict(kg=2))): P('  %-30s %.1f'%(nm,total(**k)))
EA=667/.04; P('  line stretch at 35 N over 400 mm: %.1f mm (EA %.0f N assumed: 150 lb line, 4%% at break)'%(35*.6*400/EA,EA))
P('\n== 6. motor ==')
wrap=85*D
for nm,Ts in(('35 N at the spool',35),('35 N on the scale, after the post',35*exp(MU_POST*wrap)),('47 N at the spool',47)):
    q=Ts*3.05; I=.04+.32*q/196.1; P('  %-36s drum %.1f N, %.0f N.mm = %.0f%% of 196, %.2f A, needs %.1f V of about 6.0 at a low battery; four: %.2f A'%(nm,Ts,q,q/1.961,I,I*(6/.36+1+1),4*I))
P('\n== 7. smallest pull ==')
def need(target,**k):
    a,b=total(T=20,**k),total(T=40,**k); return 20+(target-a)*20/(b-a)
for nm,k in(('base 50 mm',{}),('70 mm',dict(Dia=70)),('25 mm',dict(Dia=25)),('wrist 40',dict(wrist=40)),('mu +25%',dict(mu=MU*1.25)),('mu +25%, wrist 40',dict(mu=MU*1.25,wrist=40))):
    P('  %-20s (a) %.1f N   (b) %.1f N'%(nm,need(50,**k),need(50/PROJ,**k)))
P('  35 N counted at the spool, before the post: (a) %.1f (b) %.1f N'%(total(T=35*exp(-MU_POST*wrap)),PROJ*total(T=35*exp(-MU_POST*wrap))))
P('  at 47 N: (a) %.1f (b) %.1f'%(total(T=47),PROJ*total(T=47)))
P('\n== 9. extra cases ==')
P('  mu +25%%: (a) %.1f (b) %.1f ; with wrist 40: %.1f / %.1f'%(total(mu=.15),PROJ*total(mu=.15),total(mu=.15,wrist=40),PROJ*total(mu=.15,wrist=40)))
for f in FING: v=total()-finger(f)['N']; P('  without %-7s (a) %.1f (b) %.1f'%(f,v,v*PROJ))
P('  +25%% and weakest case one lost (largest finger): (a) %.1f (b) %.1f'%((lambda L:(sum(L)-max(L),PROJ*(sum(L)-max(L))))([finger(f,mu=.15)['N'] for f in FING])))

P('\n== 8. Monte Carlo ==')
rng=np.random.default_rng(1); n=40000
# tables on (scale, bend) so each sample is quick
sc=[.85,1.,1.15]; th=np.arange(20,91,5.); tab={}
for s in sc:
    B=build(s)
    for f in FING:
        lim=C[f]['ring']['max_bend']
        tab[s,f]=np.array([[o['near']['arm'],o['far']['arm'],o['near']['ring_wrap'],o['near']['band_wrap']+o['far']['band_wrap'],B[f].r['turn'],B[f].b['turn']] for o in (B[f].at(min(t,lim)) for t in th)])
def look(f,s,t):
    i=np.clip((t-20)/5,0,len(th)-1.001); j=i.astype(int); w=(i-j)[:,None]
    v=[(1-w)*tab[q,f][j]+w*tab[q,f][j+1] for q in sc]; a=(s-1)/.15
    A=np.clip(-a,0,1)[:,None]; Bb=np.clip(a,0,1)[:,None]; return (v[1]*(1-A-Bb)+v[0]*A+v[2]*Bb).T
tri=rng.triangular
def mc(Dia,held=False,wide=True,muf=1.0,lost=None,pull=None):
    global rng
    v={}
    v['friction']=tri(.06,.12,.20,n)*muf
    v['friction, housing vs tunnel']=tri(.75,1,1.25,n)
    v['tuning']=tri(.90,.98,1.03,n)      # steady pull against the peak the scale shows, wear, battery
    v['wrist bend']=rng.uniform(0,40,n)
    v['knuckle bend']=tri(-20,0,20,n)
    v['middle-joint bend']=tri(-15,0,15,n)
    v['contact place']=tri(-.18,.02,.32,n)   # share of the sensor distance: band centre .. past the band's far edge
    v['lever placing']=tri(-1.2,0,1.2,n)     # mm, printed/worn position of the mouths and the joint's true axis
    v['slip and give']=tri(.88,.95,1.,n)
    v['glove stiffness']=tri(.2,.5,1.5,n)
    v['finger size']=tri(.85,1.,1.15,n)
    v['handle angle']=tri(.75,.87,1.,n)
    v['click-back']=rng.uniform(0,1.4,n)
    tot=0; per={}
    for f in FING:
        if f==lost: continue
        s=v['finger size']; b=np.clip(pose(f,Dia)+v['middle-joint bend'],20,C[f]['ring']['max_bend'])
        T=(rng.uniform(33.3,36.3,n) if pull is None else pull)*v['tuning']*rng.normal(1,.02,n)
        mu=v['friction']*rng.normal(1,.08,n); muh=mu*v['friction, housing vs tunnel']
        rn,rf,rw,bw,rt,bt=look(f,s,b)
        hs=(SEG[f]['hturn']+np.maximum(0,MCP[Dia]+v['knuckle bend']-SEG[f]['mcp0'])+v['wrist bend'])*D
        Tn=T*np.exp(-muh*hs-mu*(rt+rw)); Tf=Tn*np.exp(-mu*(bw+bt))
        e=v['lever placing']+rng.normal(0,.3,n)
        q=(Tn*(rn+e)+Tf*(rf+e))*v['slip and give']-v['glove stiffness']*np.maximum(0,b-25)
        a=F[f].a_sensor*s*(1+v['contact place'])*rng.normal(1,.04,n)
        N=q/a
        if held: N=N*(1-np.maximum(0,v['click-back']-.7)/.7*.25)
        per[f]=N; tot=tot+N
    return tot,tot*v['handle angle'],v,per
def say(nm,x): P('  %-46s median %.1f  5%% %.1f  95%% %.1f  reach 50 N: %.1f%%'%(nm,np.median(x),*np.percentile(x,[5,95]),100*np.mean(x>=50)))
A,Bm,v,per=mc(REF); say('(a) 50 mm, motor pulling',A); say('(b) 50 mm, handle on the bands',Bm)
for f in FING: P('     %-7s median %.1f  5%% %.1f'%(f,np.median(per[f]),np.percentile(per[f],5)))
for d in(25,35,70): r=mc(d); say('(a) %d mm'%d,r[0]); say('(b) %d mm'%d,r[1])
r=mc(REF,held=True); say('(a) motor off, ratchet holding',r[0]); say('(b) motor off, ratchet holding',r[1])
r=mc(REF,muf=1.25); say('(a) friction +25%',r[0]); say('(b) friction +25%',r[1])
for l in('middle','little'): r=mc(REF,lost=l); say('(a) no '+l,r[0]); say('(b) no '+l,r[1])
r=mc(REF,muf=1.25,lost='middle'); say('(a) +25% and no middle',r[0]); say('(b) +25% and no middle',r[1])
for p in(36,40,44,47): r=mc(REF,pull=p); say('(b) all lines at %d N'%p,r[1])
from numpy import argsort
rk=lambda x:np.argsort(np.argsort(x)).astype(float)
P('  sensitivity: rank correlation, and median (a)/(b) in the lowest and highest tenth of each input')
rows=[]
for k in v:
    if k=='click-back': continue
    c=np.corrcoef(rk(v[k]),rk(Bm))[0,1]; lo=v[k]<np.percentile(v[k],10); hi=v[k]>np.percentile(v[k],90)
    rows.append((abs(c),k,c,np.median(A[lo]),np.median(A[hi]),np.median(Bm[lo]),np.median(Bm[hi])))
for r in sorted(rows,reverse=True): P('   %-30s %+.2f   (a) %.0f -> %.0f   (b) %.0f -> %.0f'%r[1:])

P('\n== 10. break-even friction, 35 N, wrist straight, 50 mm ==')
def be(target,**k):
    lo,hi=.02,.4
    for _ in range(40):
        m=(lo+hi)/2
        if total(mu=m,**k)>target: lo=m
        else: hi=m
    return lo
P('  (a) mu %.3f  (b) mu %.3f ; wrist 40: (a) %.3f (b) %.3f'%(be(50),be(50/PROJ),be(50,wrist=40),be(50/PROJ,wrist=40)))
for m,l in((.08,'mode 0.08'),(.10,'mode 0.10')):
    r=mc(REF,muf=m/.12); say('(a) friction range scaled to '+l,r[0]); say('(b) friction range scaled to '+l,r[1])
P('\n== 11. what the knuckle can hold: spare knuckle torque per finger against the sum (a), skin friction 0.5 ==')
def withknuckle(f,Dia,M,ms=.5):
    r=finger(f,Dia); s=SEG[f]; t=r['th']*D; a=r['a2']; p=s['L1']*sin(t)-s['t']; q=a+s['L1']*cos(t)
    best=0
    for k in np.linspace(0,ms,51):           # S = k N, tilting the push towards the knuckle
        N=r['net']/(a+k*s['t']); den=q-k*p
        if den>0: N=min(N,M*1000/den)
        best=max(best,N)
    return best
for d in SIZES: P('  %d mm: '%d+'  '.join('%.1f N.m: %.0f N'%(M,sum(withknuckle(f,d,M) for f in FING)) for M in(0,.1,.2,.3,.4,.6,.8)))
P('\n== 12. bench test, one finger rig, housing as drawn + 45 deg, 35 N at the scale (3.57 kg) ==')
for f in FING: r=finger(f,kg=0,lev=1,mcp=SEG[f]['mcp0']+45); P('  %-7s press at the band sensor %.0f N = %.2f kg'%(f,r['N'],r['N']/9.81))
P('  pass marks per finger, average of four: (a) %.2f kg, (b) %.2f kg'%(12.5/9.81,12.5/PROJ/9.81))
P('  worst turn: same friction, one finger, tension at the far strand / pull: %.2f'%(finger('index')['Tf']/35))
P('  post angle check: 40 N on the scale = %.0f N on the drum, %.0f N.mm; 47 N on the drum = %.1f N on the scale'%(40*exp(MU_POST*wrap),40*exp(MU_POST*wrap)*3.05,47*exp(-MU_POST*wrap)))
