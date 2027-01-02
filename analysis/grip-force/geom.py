"""Geometry of the line, ported from the Partdown formulas (read-only input). mm, N, rad."""
import re, sys, numpy as np
from math import *
import os
P=os.path.join(os.path.dirname(os.path.abspath(__file__)),"inputs","")   # design files of 2026-12-22
D=pi/180
FING=['index','middle','ring','little']
gs=lambda c: c*(1.3-0.3*abs(c))
unit=lambda v: np.asarray(v,float)/np.linalg.norm(v)

def read_main():
    t=open(P+'main.asm.txt',encoding='utf8').read(); out={}
    num=lambda s:[float(x) for x in s.split(',')]
    for f in FING:
        d={}
        for part,file in(('ring','hand_p1_ring'),('band','hand_p2_band')):
            m=re.search(r'use %s_%s = part\("%s\.part", ([^)]*)\)'%(f,part,file),t).group(1)
            d[part]={k.strip():float(v.replace('deg','')) for k,v in (a.split(':') for a in m.split(','))}
            m=re.search(r'frame %s_%s_place = place\(origin: \[([^\]]*)\], z: \[([^\]]*)\], x: \[([^\]]*)\]\)'%(f,part),t)
            o,z,x=[np.array(num(m.group(i))) for i in(1,2,3)]
            z=unit(z); x=unit(x-z*(x@z)); d[part+'_fr']=(o,np.column_stack([x,np.cross(z,x),z]))
        m=re.search(r'joint %s_bend = revolute\(.*?offset_a: place\(origin: \[([^\]]*)\].*?limit: ([-\d.]+)\.\.([-\d.]+) deg'%f,t)
        d['pip_band']=np.array(num(m.group(1))); d['drawn']=-float(m.group(2)); d['lim']=float(m.group(3))
        out[f]=d
    return out

def turning(pts):
    """total turning angle (rad) of a polyline"""
    t=np.diff(pts,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]
    return float(np.arccos(np.clip((t[1:]*t[:-1]).sum(1),-1,1)).sum())

def ring(p):
    w,h,tp,rw=p['finger_w'],p['finger_h'],p['taper'],p['ring_w']
    liner,tun,fld,tj=1.,3.35,3.2,p['to_joint']; mb=p['max_bend']; mu=p['mouth_up']*D
    sx=max(-1,min(1,p.get('side',1)*2+1)); hw=rw/2; half=mb/2*D; jup=.09*h
    sw=lambda z:w-tp*z/rw; sh=lambda z:h-tp*z/rw
    sock=sh(-hw)/2+liner+.8+.85+1.625
    toff=liner+tun/2; moff=liner+.85+fld/2
    fa=lambda z:max(0,.55*z*z/hw/hw-.25*z/hw)+.05
    dd=180-p['mouth_up']; R=4.6; za=-hw+3.2
    dep=jup+sh(0)/2*gs(cos(mu))+moff*cos(mu)
    zb=min(hw-1,tj-(.8+dep*sin(half))/cos(half))
    wc=((w+h)/4+toff)*dd*D
    pp=zb-za+R*sin(half); qq=wc-R*(1+cos(half))
    th=atan2(qq,pp)+asin(min(1,2*R/sqrt(pp*pp+qq*qq)))
    mid=(wc-R*(1+cos(half)-2*cos(th)))/sin(th)
    l1=R*th; l3=R*(th-half); L=l1+mid+l3
    def pt(u):
        a1=min(max(u,0),l1)/R; um=min(max(u-l1,0),mid); a3=th-min(max(u-l1-mid,0),l3)/R
        c=R*(1-cos(a1))+um*sin(th)+R*(cos(a3)-cos(th))
        z=za+min(u,0)+R*sin(a1)+um*cos(th)+R*(sin(th)-sin(a3))
        k=180-dd*c/wc
        nt=max(0,1-2*max(u,0)/L); ne=max(0,2*min(u,L)/L-1)
        off=toff+(sock-sh(za)/2-toff)*nt*nt+fa(z)*(1-nt*nt)+(moff-toff)*ne*(2-ne)
        ea,eb=sw(z)/2,sh(z)/2
        dx=ea*(gs(sin((k+2)*D))-gs(sin((k-2)*D))); dy=-eb*(gs(cos((k+2)*D))-gs(cos((k-2)*D))); dl=hypot(dx,dy)
        return np.array([sx*(ea*gs(sin(k*D))+off*dy/dl), -eb*gs(cos(k*D))-off*dx/dl, z]),dx/dl,dy/dl
    path=np.array([pt(u)[0] for u in np.linspace(-1.5,L,121)])
    e,nx,ny=pt(L); f=unit(e-pt(L-.6)[0]); tuck=(fld-2.4)/2
    anchor=np.array([-(e[0]-sx*tuck*ny), e[1]+tuck*nx, e[2]])
    return dict(near=e,near_d=f,far=anchor,far_d=f*[-1,1,1],turn=turning(path),pip=np.array([0,None,None]),L=L,side=sx,socket=np.array([0,sock,-hw]))

def band(p):
    w,h,tp,bw=p['finger_w'],p['finger_h'],p['taper'],p['band_w']
    liner,tun,fld,tj=1.,3.35,3.2,p['to_joint']; mu=p['mouth_up']*D; half=p['max_bend']/2*D
    hw=bw/2; jup=.05*h; sw=lambda z:w-tp*z/bw; sh=lambda z:h-tp*z/bw
    toff=liner+tun/2; moff=liner+1.25+fld/2
    fa=lambda z:max(0,.35*z*z/hw/hw-.05*z/hw)+.05
    R=4.6; hb=half/D; rnd=360-2*p['mouth_up']
    dep=jup+sh(0)/2*gs(cos(mu))+moff*cos(mu)
    zm=max(-hw+2.2,-tj+(2+dep*sin(half))/cos(half))
    wc=((w+h)/4+toff)*rnd*D; la=R*(pi/2-half); lm=wc-2*R*cos(half); S=2*la+lm
    def pt(s):
        b1=half+min(max(s,0),la)/R; b2=half+min(max(S-s,0),la)/R
        c=R*(cos(half)-cos(b1))+min(max(s-la,0),lm)+R*cos(b2)
        z=zm+R*(min(sin(b1),sin(b2))-sin(half)); k=p['mouth_up']+rnd*c/wc
        near=max(0,1-4*max(0,min(s,S-s))/S); off=toff+fa(z)+(moff-toff)*near*(2-near)
        ea,eb=sw(z)/2,sh(z)/2
        dx=ea*(gs(sin((k+2)*D))-gs(sin((k-2)*D))); dy=-eb*(gs(cos((k+2)*D))-gs(cos((k-2)*D))); dl=hypot(dx,dy)
        return np.array([ea*gs(sin(k*D))+off*dy/dl,-eb*gs(cos(k*D))-off*dx/dl,z])
    path=np.array([pt(s) for s in np.linspace(0,S,161)])
    m=pt(0); f=unit(m-pt(.6))
    # palm face of the band and the hook sensor on it: where an object bears
    return dict(near=m,near_d=f,far=m*[-1,1,1],far_d=f*[-1,1,1],turn=turning(path),S=S,
                sensor_arm=tj+p['sensor_z'],centre_arm=tj)

def rot(axis,a):
    x,y,z=axis; K=np.array([[0,-z,y],[z,0,-x],[-y,x,0]]); return np.eye(3)+sin(a)*K+(1-cos(a))*K@K

RF=2.3   # flare radius 2.0 (the design's own note) + half the line; the rim lies 1.83 past the throat
DEP=1.83
def strand(a,da,b,db):
    """line from throat a (facing da) round a flare, straight, round a flare into throat b (facing db).
    returns length, wrap at a, wrap at b, tangent point on b, direction a->b"""
    ta=a-da*DEP; tb=b-db*DEP; pa,pb=a.copy(),b.copy()
    for _ in range(200):
        d=unit(pb-pa)
        def tp(t,ax,dr):
            c=float(np.clip(dr@ax,-1,1)); ph=acos(c); n=dr-ax*c; nn=np.linalg.norm(n)
            n=n/nn if nn>1e-9 else n*0
            return t+RF*sin(ph)*ax+RF*(1-cos(ph))*n, ph
        qa,fa_=tp(ta,da,d); qb,fb=tp(tb,db,-d)
        if max(abs(qa-pa).max(),abs(qb-pb).max())<1e-11: break
        pa,pb=qa,qb
    return RF*(fa_+fb)+float(np.linalg.norm(pb-pa)),fa_,fb,pb,unit(pb-pa)

class Finger:
    def __init__(s,cfg,scale=1.0):
        r=dict(cfg['ring']); b=dict(cfg['band'])
        for q in(r,b):
            for k in('finger_w','finger_h','taper','to_joint','sensor_z'):
                if k in q: q[k]*=scale
        s.r,s.b=ring(r),band(b); s.cfg=cfg; s.scale=scale
        # frames: scale the distance from each part to the joint with the finger
        s.oR,s.MR=cfg['ring_fr']; s.oB,s.MB=cfg['band_fr']
        s.pip=s.oB+s.MB@cfg['pip_band']; s.ax=s.MB[:,0]
        s.vR=(s.pip-s.oR)*scale; s.vB=(s.pip-s.oB)*scale
        s.a_sensor=s.b['sensor_arm']; s.a_centre=s.b['centre_arm']
        s.drawn=cfg['drawn']; s.zR=s.MR[:,2]; s.zB=s.MB[:,2]
    def at(s,theta):
        """theta: middle-joint bend from straight, deg. Joint is the origin, axis s.ax; + bend = closing"""
        best={}
        g=lambda v:-s.vR+s.MR@v
        Rm=rot(s.ax,-(theta-s.drawn)*D*s.sign)
        gb=lambda v:Rm@(-s.vB+s.MB@v)
        out={}
        # near strand is on the ring's tunnel side; band mouths are symmetric
        for nm,p,pd in(('near',s.r['near'],s.r['near_d']),('far',s.r['far'],s.r['far_d'])):
            sg=np.sign(p[0]); mb=s.b['near']*[sg,1,1]; md=s.b['near_d']*[sg,1,1]
            L,fa_,fb,q,d=strand(g(p),s.MR@pd,gb(mb),Rm@(s.MB@md))
            arm=float(np.cross(q,-d)@s.ax)   # pull on band is along -d (towards the ring)
            out[nm]=dict(L=L,ring_wrap=fa_,band_wrap=fb,arm=arm)
        return out
    sign=1
def build(scale=1.0):
    c=read_main(); F={}
    for f in FING:
        x=Finger(c[f],scale)
        # choose the rotation sense that shortens the line = closing
        x.sign=1; L=x.at(x.drawn+5)['near']['L']-x.at(x.drawn)['near']['L']
        if L>0: x.sign=-1
        for k in('near','far'): pass
        F[f]=x
    return F
def housing(f):
    t=open(P+'hand_housing_%s.part.txt'%f,encoding='utf8').read()
    m=re.search(r'housing = tube\(along: spline\(\[\[(.*?)\]\]\)',t).group(1)
    pts=np.array([[float(v) for v in q.split(',')] for q in m.split('], [')])
    from numpy import interp
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]
    return pts,s
