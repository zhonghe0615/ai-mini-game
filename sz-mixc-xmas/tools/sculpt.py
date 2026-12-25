# 角色雕刻：有符号距离场 -> 网格 -> 投影平滑 -> AO -> 骨骼权重 -> game/chars.js
import numpy as np, base64, json, time
from skimage.measure import marching_cubes
A=np.array;L=np.linalg.norm
def smin(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b+(a-b)*h-k*h*(1-h)
def smax(a,b,k):return -smin(-a,-b,k)
def ell(p,c,r):
    q=p-A(c);r=A(r);k0=L(q/r,axis=-1);k1=L(q/(r*r),axis=-1);return k0*(k0-1)/np.maximum(k1,1e-6)
def cap(p,a,b,r0,r1=None):
    a,b=A(a,float),A(b,float);r1=r0 if r1 is None else r1;ba=b-a;t=np.clip(((p-a)@ba)/(ba@ba),0,1);return L(p-a-t[...,None]*ba,axis=-1)-(r0+(r1-r0)*t)
def tor(p,c,R,r,sx=1,sz=1,tilt=0,sy=1):
    q=p-A(c);y=q[...,1]*np.cos(tilt)-q[...,2]*np.sin(tilt);z=q[...,1]*np.sin(tilt)+q[...,2]*np.cos(tilt);d=np.hypot(q[...,0]/sx,z/sz)-R;return np.hypot(d,y/sy)-r
def rbox(p,c,h,r):q=np.abs(p-A(c))-A(h)+r;return L(np.maximum(q,0),axis=-1)+np.minimum(q.max(-1),0)-r
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
mir=lambda p:np.stack([np.abs(p[...,0]),p[...,1],p[...,2]],-1)
# 骨骼支点
AD=A([np.sin(.87),-np.cos(.87),0.]);SH=A([.165,1.355,-.005]);EL=SH+AD*.265;WR=EL+AD*.235
# ---- 部位 ----
def head(p):
    q=mir(p);d=ell(p,(0,1.607,-.012),(.108,.121,.118));d=smin(d,ell(p,(0,1.545,.022),(.079,.082,.079)),.05)
    d=smin(d,ell(p,(0,1.492,.056),(.034,.026,.030)),.035);d=smin(d,ell(q,(.050,1.545,.058),(.036,.032,.032)),.03)
    d=smax(d,-ell(q,(.044,1.590,.128),(.030,.024,.024)),.022)
    d=smin(d,cap(p,(0,1.585,.098),(0,1.553,.117),.007,.0125),.014);d=smin(d,ell(q,(.010,1.551,.108),(.008,.007,.009)),.008)
    d=smin(d,ell(p,(0,1.518,.0915),(.021,.008,.010)),.012)
    ear=smax(ell(q,(.112,1.575,-.012),(.013,.032,.021)),-ell(q,(.124,1.577,-.006),(.009,.020,.012)),.006);d=smin(d,ear,.008)
    return smin(d,cap(p,(0,1.50,-.018),(0,1.38,-.022),.049,.056),.03)
def quilt(y,n=.068):return .0075*(np.abs(np.sin(y/n*np.pi))**.55-.6)
def armT(p):return (mir(p)-SH)@AD
def torsoJ(p):
    d=ell(p,(0,1.245,-.008),(.178,.165,.118));d=smin(d,ell(p,(0,1.02,0),(.168,.21,.122)),.09);d=smin(d,ell(p,(0,.90,-.004),(.168,.12,.126)),.06);d=smin(d,cap(mir(p),(.05,1.385,-.012),(.15,1.352,-.01),.052,.058),.05);return smax(d,.80-p[...,1],.025)
def jacket(p):
    q=mir(p);t=armT(p);tor_=torsoJ(p)-quilt(p[...,1]-.03);arm=smin(cap(q,SH,EL,.070,.060),cap(q,EL,WR-AD*.005,.061,.052),.03)-quilt(t,.062)*.9
    arm=smax(arm,t-.492,.012);d=smin(tor_,arm,.045);return smin(d,tor(p,(0,1.415,-.014),.066,.026,1.08,1.0,.12,1.25),.022)
def torsoC(p):
    y=p[...,1];d=ell(p,(0,1.25,-.008),(.158,.155,.108));d=smin(d,ell(p,(0,1.06,0),(.124,.16,.098)),.08)
    w=.140+np.clip(1.02-y,0,1)*.20;an=np.arctan2(p[...,0],p[...,2]);fold=.011*np.sin(an*9+.6)*ss(.95,.55,y)
    sk=(np.hypot(p[...,0]/1.12,p[...,2]*1.12)-w-fold)*.93;sk=smax(sk,y-1.02,.05);sk=smax(sk,.545-y,.018);d=smin(d,sk,.05);return smin(d,cap(mir(p),(.05,1.385,-.012),(.14,1.352,-.01),.044,.052),.05)
def coat(p):
    q=mir(p);t=armT(p);arm=smin(cap(q,SH-A([.01,0,0]),EL,.056,.047),cap(q,EL,WR,.047,.043),.03)+.003*np.sin(t*70)*ss(.12,.3,t);arm=smax(arm,t-.49,.012)
    return smin(torsoC(p),arm,.04)
def legs(p):
    q=mir(p);y=p[...,1];d=smin(cap(q,(.088,.86,-.005),(.098,.47,.006),.078,.061),cap(q,(.098,.47,.006),(.100,.13,-.008),.061,.052),.03)
    d=smin(d,ell(p,(0,.90,-.008),(.140,.09,.100)),.05);wr=np.sin(y*88+p[...,0]*24+np.sin(p[...,2]*40))
    return d-.0035*wr*(ss(.60,.48,y)*ss(.34,.44,y)+ss(.28,.14,y)*1.2)
def shoes(p):
    q=mir(p);d=cap(q,(.100,.19,-.014),(.100,.085,-.012),.058,.056);d=smin(d,ell(q,(.103,.062,.055),(.052,.046,.100)),.035);d=smin(d,ell(q,(.100,.055,-.028),(.047,.05,.052)),.03);d=smin(d,tor(q,(.100,.195,-.014),.052,.013),.01)
    return smax(d,.022-p[...,1],.006)
def soles(p):
    q=mir(p)*A([1,1,1]);z=q[...,2]-.022;w=.050+.008*np.sin(np.clip(z*14,-1.5,1.5));d=np.maximum(np.hypot((q[...,0]-.102)/w,z/.128)-1,-1)*.05;return smax(d,np.abs(q[...,1]-.018)-.017,.008)
# 手：局部轴 AD（指向指尖）、Z（拇指朝前）
BX=A([AD[1],-AD[0],0])*-1
def hand(p):
    q=mir(p)-WR;l=np.stack([q@BX,q@AD,q[...,2]],-1);d=ell(l,(0,.050,.002),(.017,.040,.036));d=smin(d,cap(l,(0,-.02,0),(0,.03,0),.022,.021),.02)
    for i,(z,n) in enumerate([(.026,.050),(.009,.058),(-.009,.054),(-.026,.043)]):
        a=(0,.078,z);b=(-.006,.078+n*.55,z*1.05);c=(-.018,.078+n,z*1.03);d=smin(d,smin(cap(l,a,b,.0098,.0092),cap(l,b,c,.0092,.0078),.003),.007)
    return smin(d,smin(cap(l,(-.004,.028,.028),(-.010,.058,.050),.0125,.0105),cap(l,(-.010,.058,.050),(-.014,.082,.054),.0105,.0085),.004),.010)
def strands(p,f=34,a=.0026):
    an=np.arctan2(p[...,0],p[...,2]+.02);return a*(np.sin(an*f+p[...,1]*30)+.6*np.sin(an*f*1.9-p[...,1]*22))
def face_cut(p,y=1.585,h=.088):return ell(p,(0,y,.128),(.090,h,.098))
def hbase(p,g=.016):return ell(p,(0,1.612,-.016),(.108+g,.121+g,.118+g))
def h_short(p):
    d=hbase(p,.013)-strands(p);d=smax(d,1.492-p[...,1]+ss(-.06,.05,p[...,2])*.105,.02);d=smax(d,-face_cut(p,1.578,.082),.012)
    for i in range(9):
        x=-.088+i*.022;tip=(x*1.02-.022,1.648+.010*np.sin(i*2.1),.112-abs(x+.01)*.30);d=smin(d,cap(p,(x+.028,1.722-abs(x)*.25,.035),tip,.024,.006),.013)
    for i in range(7):
        a=i*.9;d=smin(d,cap(p,(.045*np.sin(a),1.705,-.03+.04*np.cos(a)),(.085*np.sin(a+.5),1.748-.01*(i%3),-.03+.075*np.cos(a+.5)),.026,.006),.015)
    return d
def h_spike(p):
    d=hbase(p,.011)-strands(p);d=smax(d,1.500-p[...,1]+ss(-.06,.05,p[...,2])*.105,.02);d=smax(d,-face_cut(p,1.572,.086),.012)
    for i in range(11):
        x=-.08+i*.016;d=smin(d,cap(p,(x,1.705-abs(x)*.3,.045-(i%2)*.04),(x*1.15+.02,1.772-abs(x)*.5+.012*(i%3),.092-(i%2)*.06),.024,.005),.011)
    return d
def bangs(p,d):
    for i in range(10):
        x=-.086+i*.0191;d=smin(d,cap(p,(x*.75,1.722-abs(x)*.2,.052),(x*1.04,1.632-abs(x)*.12,.116-abs(x)**1.5*1.7),.024,.009),.010)
    return d
def h_bob(p):
    d=hbase(p,.018);q=mir(p);d=smin(d,ell(q,(.066,1.545,-.022),(.062,.105,.088)),.04);d=smin(d,ell(p,(0,1.545,-.062),(.112,.105,.076)),.04);d=smax(d,1.468-p[...,1],.018)-strands(p,30,.003);d=smax(d,-face_cut(p,1.560,.105),.012);return bangs(p,d)
def h_long(p):
    d=hbase(p,.018);q=mir(p);d=smin(d,cap(q,(.092,1.60,-.02),(.098,1.33,.028),.036,.022),.04);d=smin(d,ell(p,(0,1.44,-.105),(.122,.205,.052)),.05)-strands(p,30,.0034);d=smax(d,-face_cut(p,1.560,.110),.012);return bangs(p,d)
def h_bun(p):
    d=hbase(p,.013)-strands(p,38,.002);d=smax(d,1.530-p[...,1]+ss(-.03,.05,p[...,2])*.07,.02);d=smax(d,-face_cut(p,1.575,.086),.012);q=p-A([0,1.755,-.062]);b=L(q,axis=-1)-.056-.004*np.sin(np.arctan2(q[...,1],q[...,0])*5+L(q,axis=-1)*160);d=smin(d,b,.010)
    for s in(-1,1):d=smin(d,cap(p,(s*.088,1.65,.062),(s*.101,1.535,.050),.011,.004),.012)
    for i in range(8):
        x=-.02+i*.0135;d=smin(d,cap(p,(.01,1.725,.05),(x*1.0+.0,1.655-abs(x)*.2,.110-abs(x)**1.5*1.4),.02,.007),.010)
    return d
clip=lambda f,y=1.655:(lambda p:smax(f(p),p[...,1]-y-ss(.06,-.1,p[...,2])*-.0,.008))
def beard(p):
    d=head(p)-.012-.0022*np.sin(p[...,0]*110+np.sin(p[...,1]*45)*1.5);d=smax(d,p[...,1]-1.548-np.abs(p[...,0])*.35,.014);d=smin(d,ell(p,(0,1.462,.060),(.052,.055,.034)),.03);d=smax(d,-ell(p,(0,1.522,.112),(.026,.008,.022)),.006);d=smax(d,-(p[...,2]-.0),.012);return smax(d,1.415-p[...,1],.01)
rib=lambda p,f=44,a=.003:a*np.sin(np.arctan2(p[...,0],p[...,2]+.012)*f)
def beanie(p):return smax(ell(p,(0,1.632,-.018),(.139,.150,.147))-rib(p)*1.1,1.660-p[...,1]-p[...,2]*.10,.01)
def becuff(p):return tor(p,(0,1.668,-.016),.120,.019,1,1.07,.10,1.5)-rib(p,44,.0026)
def pom(c,r):return lambda p:(lambda q:L(q,axis=-1)-r-.006*np.sin(q[...,0]*260)*np.sin(q[...,1]*240)*np.sin(q[...,2]*250))(p-A(c))
def santa(p):
    d=ell(p,(0,1.66,-.018),(.134,.105,.142));d=smax(d,1.655-p[...,1],.01);pts=[(0,1.725,-.03,.092),(.012,1.80,-.06,.062),(.045,1.835,-.115,.040),(.082,1.79,-.165,.026),(.098,1.715,-.188,.016)]
    for a,b in zip(pts,pts[1:]):d=smin(d,cap(p,a[:3],b[:3],a[3],b[3]),.03)
    return d-.003*np.sin(p[...,1]*75+p[...,0]*50)
def fur(p):return tor(p,(0,1.668,-.016),.122,.025,1,1.07,.10)-.005*np.sin(p[...,0]*150)*np.sin(p[...,1]*170)*np.sin(p[...,2]*150)
def pcap(p):return smax(ell(p,(0,1.655,-.016),(.131,.096,.138)),1.652-p[...,1],.012)
def brim(p):
    q=p-A([0,1.665,.115]);d=np.maximum(np.hypot(q[...,0]/.105,(q[...,2]+.02)/.088)-1,-1)*.08;return smax(d,np.abs(q[...,1]+q[...,2]*.28+q[...,0]**2*2.2)-.0055,.005)
def capband(p):return tor(p,(0,1.668,-.016),.124,.010,1,1.06,0,1.7)
def scarf(p):
    an=np.arctan2(p[...,0],p[...,2]);w=.004*np.sin(an*5+p[...,1]*90);d=smin(tor(p,(0,1.432,.0),.083,.032,1.12,1.05,.16)-w,tor(p,(0,1.462,-.006),.074,.027,1.1,1.05,-.05)-w,.012)
    s=(p[...,1]-1.19)/.22;d2=rbox(p,(.055,1.285,.128),(.036,.125,.013),.012)-.002*np.sin(p[...,0]*300);d3=rbox(p,(.015,1.325,.134),(.033,.085,.012),.011)-.002*np.sin(p[...,0]*300);return smin(d,smin(d2,d3,.006),.014)
def hood(p):
    d=np.abs(ell(p,(0,1.405,-.090),(.128,.088,.082)))-.014;d=smax(d,(p[...,1]-1.448)+p[...,2]*.15,.02);return smin(d,tor(p,(0,1.432,-.076),.094,.021,1.12,.80,.25),.02)
def pack(p):
    d=rbox(p,(0,1.165,-.182),(.122,.165,.068),.05);d=smin(d,rbox(p,(0,1.10,-.248),(.092,.075,.026),.024),.008);d=smax(d,-(np.abs(p[...,1]-1.265)-.0035+np.maximum(0,-.235-p[...,2])*0)*1.0+.0,.004) if False else d
    d=smin(d,tor(p,(0,1.335,-.165),.028,.008,1.2,.6,np.pi/2),.006);return d
def straps(p):
    q=mir(p);pts=[(.085,1.30,-.120),(.098,1.405,-.075),(.102,1.425,-.01),(.104,1.375,.082),(.106,1.27,.122),(.120,1.13,.128),(.158,1.04,.075),(.165,1.01,-.02),(.105,1.00,-.11)];d=9
    for a,b in zip(pts,pts[1:]):d=np.minimum(d,cap(q,a,b,.0155))
    return d
def cuffs(p):q=mir(p)-(WR-AD*.012);y=q@AD;r=np.sqrt(np.maximum((q*q).sum(-1)-y*y,0));return np.hypot(r-.043,y/1.5)-.0125
def belt(p):return smax(torsoC(p)-.008,np.abs(p[...,1]-1.035)-.019,.006)
def collarC(p):
    d=tor(p,(0,1.42,-.012),.068,.020,1.1,1.02,.12,1.5);return d
def apron(p):d=torsoC(p)-.013;d=smax(d,p[...,1]-1.25,.01);d=smax(d,.63-p[...,1],.01);d=smax(d,np.abs(p[...,0])-.105-ss(1.05,.95,p[...,1])*.04,.008);return smax(d,.02-p[...,2],.01)
def muffs(p):q=mir(p);return np.minimum(pom((.126,1.585,-.012),.034)(q),tor(p-A([0,0,0]),(0,1.612,-.012),.137,.007,1,.0001+1,np.pi/2)+np.maximum(0,1.61-p[...,1])*5)
# ---- 权重 ----（骨：0盆 1胸 2头 3/4大臂L/R 5/6小臂 7/8大腿 9/10小腿 11/12脚；L=x<0）
def W(n):return np.zeros((n,13))
def side(w,ib,x,v):w[:,ib]+=v*(x<0);w[:,ib+1]+=v*(x>=0)
def wHead(p):w=W(len(p));a=ss(1.40,1.49,p[:,1]);w[:,2]=a;w[:,1]=1-a;return w
def wB(b):
    def f(p):w=W(len(p));w[:,b]=1;return w
    return f
def wScarf(p):w=W(len(p));a=.55*ss(1.42,1.50,p[:,1]);w[:,2]=a;w[:,1]=1-a;return w
def wBack(p):w=W(len(p));a=ss(1.40,1.54,p[:,1]);w[:,2]=a;w[:,1]=1-a;return w
def wTop(tor_,hem):
    def f(p):
        w=W(len(p));q=mir(p);t=armT(p);x=p[:,0];y=p[:,1];arm=cap(q,SH,WR,.058,.045);a=ss(-.035,.05,tor_(p)-arm)*ss(-.02,.075,t)
        e=ss(.215,.315,t);side(w,3,x,a*(1-e));side(w,5,x,a*e);r=1-a;c=ss(.93,1.10,y);w[:,1]+=r*c;b=r*(1-c);th=ss(.90,hem,y)*(.72 if hem<.7 else .6);R=ss(-.07,.07,x);w[:,0]+=b*(1-th);w[:,7]+=b*th*(1-R);w[:,8]+=b*th*R;return w
    return f
def wLeg(p):
    w=W(len(p));x=p[:,0];y=p[:,1];h=ss(.94,.80,y);k=ss(.53,.41,y);R=ss(-.03,.03,x);w[:,0]=1-h;t=h*(1-k);w[:,7]=t*(1-R);w[:,8]=t*R;side(w,9,x,h*k);return w
def wShoe(p):w=W(len(p));a=ss(.15,.085,p[:,1]);side(w,11,p[:,0],a);side(w,9,p[:,0],1-a);return w
def wFore(p):w=W(len(p));side(w,5,p[:,0],np.ones(len(p)));return w
# ---- 网格化 ----
def grad(f,p,e=.0015):return np.stack([f(p+A(d)*e)-f(p-A(d)*e) for d in np.eye(3)],-1)/(2*e)
def nrm(v):return v/np.maximum(L(v,axis=-1,keepdims=True),1e-9)
def ao(f,occ,p,n):
    s=0;
    for h,k in((.012,1.),(.03,.75),(.07,.5)):s=s+k*np.clip(h-np.minimum(f(p+n*h),occ(p+n*h)),0,h)/h
    return np.clip(1-s*.42,.3,1)
def mesh(f,lo,hi,res,sym=False):
    lo,hi=A(lo,float),A(hi,float);n=np.ceil((hi-lo)/res).astype(int)+1;ax=[lo[i]+np.arange(n[i])*res for i in range(3)];g=np.stack(np.meshgrid(*ax,indexing='ij'),-1).astype(np.float32)
    v=np.concatenate([f(c) for c in np.array_split(g,max(1,g.size//600000))]);P,F,_,_=marching_cubes(v,0,spacing=(res,)*3);P=P+lo
    for _ in range(3):
        d=f(P);G=grad(f,P);P=P-G*np.clip(d/np.maximum((G*G).sum(-1),.25),-res*.4,res*.4)[:,None]
    N=nrm(grad(f,P,max(.0015,res*.12)));a,b,c=P[F[:,0]],P[F[:,1]],P[F[:,2]];keep=L(np.cross(b-a,c-a),axis=1)>1e-9;return P,N,F[keep]
S=dict(coat=0,scarf=1,pants=2,shoe=3,skin=4,hair=5,cream=6,dark=7,white=8,lip=9,gold=10,glove=11,iris=12,red=13)
def none(p):return np.full(p.shape[:-1],9.)
mods={}
def add(name,f,lo,hi,res,slot,w,occ=none,ks=(1,2.0)):
    if name!='head' and slot!='skin':res=res*1.15
    for l,k in enumerate(ks):
        P,N,F=mesh(f,lo,hi,res*k);a=ao(f,occ,P,N);bl=np.zeros(len(P))
        if name=='head':
            q=mir(P);bl=np.exp(-L((q-A([.058,1.543,.092]))/A([.026,.019,.04]),axis=1)**2)*.75+np.exp(-L((P-A([0,1.553,.122]))/A([.016,.013,.016]),axis=1)**2)*.45+np.exp(-L((q-A([.118,1.575,-.01]))/A([.02,.03,.03]),axis=1)**2)*.5
        mods.setdefault(name,[[],[]])[l].append((P,N,np.full(len(P),S[slot]),a,bl,w(P),F))
def decal(name,f,pts,tri,slot,off,w,lods=(0,1),n_tilt=None):
    # pts: (x,y) 沿 z 从前方投到曲面上
    p=np.stack([pts[:,0],pts[:,1],np.full(len(pts),.3)],-1)
    for _ in range(60):p[:,2]-=np.clip(f(p),-.02,.02)*.8
    n=nrm(grad(f,p));p=p+n*off
    for l in lods:mods.setdefault(name,[[],[]])[l].append((p,n,np.full(len(p),S[slot]),np.ones(len(p)),np.zeros(len(p)),w(p),A(tri)))
def disc(cx,cy,rx,ry,rings=3,seg=18,shape=lambda a:1):
    P=[(cx,cy)];T=[]
    for i in range(1,rings+1):
        for j in range(seg):a=j/seg*2*np.pi;r=i/rings*shape(a);P.append((cx+np.cos(a)*rx*r,cy+np.sin(a)*ry*r))
    for j in range(seg):T.append((0,1+j,1+(j+1)%seg))
    for i in range(rings-1):
        for j in range(seg):a=1+i*seg+j;b=1+i*seg+(j+1)%seg;T+=[(a,a+seg,b+seg),(a,b+seg,b)]
    return A(P),T
def ribbon(line,wid):
    line=A(line,float);d=np.gradient(line,axis=0);d=d/L(d,axis=1,keepdims=True);n=np.stack([-d[:,1],d[:,0]],-1);w=A(wid)[:,None];P=np.stack([line+n*w,line-n*w],1).reshape(-1,2);T=[]
    for i in range(len(line)-1):a=2*i;T+=[(a,a+1,a+3),(a,a+3,a+2)]
    return P,T
t0=time.time();body=lambda p:np.minimum(jacket(p),head(p));bodyC=lambda p:np.minimum(coat(p),head(p))
HB=((-.15,1.36,-.15),(.15,1.75,.15))
add('head',head,*HB,.0095,'skin',wHead,none,(1,1.9))
u=np.linspace(0,1,9)
for s in(-1,1):
    ex,ey=s*.0435,1.5875
    decal('head',head,*disc(ex,ey,.0205,.0190,3,20,lambda a:1-.10*(np.sin(a)<-.5)),'white',.0011,wB(2))
    decal('head',head,*disc(ex-s*.0015,ey-.0005,.0138,.0160,3,18),'iris',.0018,wB(2));decal('head',head,*disc(ex-s*.0015,ey-.0005,.0082,.0098,2,14),'dark',.0024,wB(2))
    decal('head',head,*disc(ex+.0045,ey+.0062,.0044,.0046,1,10),'white',.0031,wB(2),(0,));decal('head',head,*disc(ex-.005,ey-.0065,.0022,.0022,1,8),'white',.0031,wB(2),(0,))
    a=np.pi*(.02+.96*u);decal('head',head,*ribbon(np.stack([ex+np.cos(a)*.0222,ey+np.sin(a)*.0205],-1),.0017+.0016*np.sin(a)),'dark',.0030,wB(2))
    decal('head',head,*ribbon(np.stack([ex+s*(-.021+.046*u),1.6245+.0085*np.sin(u*2.5)-.004*u],-1),.0032*np.sin(np.pi*(.18+.75*u))+.0004),'hair',.0022,wB(2))
decal('head',head,*ribbon(np.stack([-.0185+.037*u,1.5205-.0055*np.sin(np.pi*u)],-1),.0020*np.sin(np.pi*(.08+.84*u))+.0003),'lip',.0016,wB(2))
for l in[('lash',)]:
    for s in(-1,1):
        for k in range(3):x0=s*(.0435+.017+k*.0025);y0=1.6005-k*.006;decal('lash',head,*ribbon([(x0,y0),(x0+s*.004,y0+.003),(x0+s*.0075,y0+.0075)],[.0015,.0012,.0003]),'dark',.0036,wB(2),(0,))
HR=((-.17,1.28,-.19),(.17,1.83,.17));hd=lambda p:head(p)+.004
for n,f in[('short',h_short),('spike',h_spike),('bob',h_bob),('long',h_long),('bun',h_bun)]:
    add(n,f,*HR,.0115,'hair',wBack if n=='long' else wB(2),hd)
    if n in('short','bob','long'):add(n+'_h',clip(f),*HR,.0125,'hair',wBack if n=='long' else wB(2),hd)
add('beard',beard,(-.14,1.38,-.02),(.14,1.60,.16),.010,'cream',wB(2),hd)
HT=((-.19,1.58,-.25),(.19,1.92,.24))
add('beanie',beanie,*HT,.013,'scarf',wB(2));add('beanie',becuff,*HT,.0115,'scarf',wB(2));add('beanie',pom((0,1.80,-.02),.034),(-.06,1.74,-.08),(.06,1.86,.04),.010,'cream',wB(2))
add('santa',santa,*HT,.013,'red',wB(2),fur);add('santa',fur,*HT,.0115,'white',wB(2));add('santa',pom((.10,1.688,-.192),.032),(.05,1.63,-.25),(.16,1.75,-.13),.010,'white',wB(2))
add('cap',pcap,*HT,.013,'pants',wB(2));add('cap',brim,*HT,.009,'dark',wB(2),none,(1,1.5));add('cap',capband,*HT,.011,'dark',wB(2),none,(1,1.5));add('cap',lambda p:ell(p,(0,1.705,.117),(.017,.021,.010)),(-.03,1.67,.09),(.03,1.74,.14),.007,'gold',wB(2))
add('muffs',muffs,(-.18,1.52,-.08),(.18,1.78,.06),.010,'cream',wB(2),none,(1,1.4))
sc=lambda p:scarf(p)
BJ=((-.62,.74,-.22),(.62,1.52,.22));BC=((-.62,.50,-.32),(.62,1.52,.32));occJ=lambda p:np.minimum(np.minimum(sc(p),head(p)),legs(p))
wJ=wTop(torsoJ,.78);wC=wTop(torsoC,.52)
add('jacket',jacket,*BJ,.0185,'coat',wJ,occJ);add('coatf',coat,*BC,.0195,'coat',wC,occJ)
add('coatf',collarC,(-.14,1.36,-.14),(.14,1.50,.14),.013,'cream',wB(1),head);add('coatf',belt,(-.2,.98,-.2),(.2,1.09,.2),.0125,'pants',wC,none,(1,1.6));add('apron',apron,(-.24,.60,-.02),(.24,1.28,.30),.013,'cream',wC,none,(1,1.3))
yy=np.linspace(1.375,.815,22);decal('jacket',jacket,*ribbon(np.stack([yy*0,yy],-1),np.full(22,.0075)),'dark',.0022,wJ);decal('jacket',jacket,*ribbon(np.stack([yy*0,yy],-1),np.full(22,.0028)),'gold',.0036,wJ,(0,))
for s in(-1,1):v=np.linspace(0,1,7);decal('jacket',jacket,*ribbon(np.stack([s*(.078+.045*v),1.005-.085*v],-1),np.full(7,.0045)),'dark',.0026,wJ)
yy=np.linspace(1.37,.56,24);decal('coatf',coat,*ribbon(np.stack([yy*0+.022,yy],-1),np.full(24,.0022)),'dark',.0020,wC)
for y in(1.27,1.17,.93,.82):
    for x in(-.018,.062):decal('coatf',coat,*disc(x,y,.0105,.0105,2,12),'gold',.0045,wC)
add('legs',legs,(-.22,.08,-.14),(.22,1.0,.14),.0195,'pants',wLeg,lambda p:np.minimum(jacket(p)+.012,shoes(p)))
add('legs',shoes,(-.18,.01,-.10),(.18,.23,.18),.0125,'shoe',wShoe,legs);add('legs',soles,(-.18,-.01,-.13),(.18,.05,.17),.011,'cream',wShoe,shoes,(1,1.6))
for s in(-1,1):
    for k in range(3):
        c=lambda p,s=s,k=k:cap(p,(s*.100-.024,.108-k*.014+.0,.062+k*.018),(s*.100+.024,.108-k*.014,.062+k*.018),.0052)
        P,N,F=mesh(c,(s*.1-.04,.05,.04),(s*.1+.04,.13,.13),.007);mods['legs'][0].append((P,N,np.full(len(P),S['cream']),np.ones(len(P)),np.zeros(len(P)),wShoe(P),F))
add('legs',hand,(-.60,.86,-.06),(.60,1.08,.09),.0075,'skin',wFore,lambda p:np.minimum(jacket(p),9)+.004,(1,2.1));add('legs',cuffs,(-.56,.95,-.08),(.56,1.10,.08),.0115,'scarf',wFore,none,(1,1.5))
add('scarf',scarf,(-.17,1.12,-.15),(.17,1.53,.18),.0125,'scarf',wScarf,lambda p:np.minimum(head(p),jacket(p)))
add('hood',hood,(-.20,1.28,-.22),(.20,1.52,.05),.0135,'coat',wB(1),body);add('pack',pack,(-.16,.96,-.31),(.16,1.40,-.08),.0145,'pants',wB(1),jacket);add('pack',straps,(-.2,.96,-.16),(.2,1.46,.16),.0115,'dark',wB(1),none,(1,1.4));add('pack',lambda p:rbox(p,(0,1.105,-.276),(.030,.018,.006),.005),(-.05,1.07,-.29),(.05,1.14,-.26),.008,'gold',wB(1))
# ---- 小狗 ---- 骨：0身 1头 2..5腿 6尾
def fluff(p,a=.004):return a*(np.sin(p[...,0]*85+p[...,2]*40)*np.sin(p[...,1]*95)+.6*np.sin(p[...,2]*120+p[...,1]*50))
def dbody(p):
    q=mir(p);d=cap(p,(0,.330,-.16),(0,.345,.14),.112,.118);d=smin(d,ell(p,(0,.35,.19),(.098,.115,.09)),.05)
    for z,zz in((.155,.160),(-.175,-.165)):d=smin(d,smin(cap(q,(.066,.28,z),(.068,.15,zz-.012),.052,.034),cap(q,(.068,.15,zz-.012),(.068,.045,zz+.004),.034,.031),.02),.035);d=smin(d,ell(q,(.068,.030,zz+.018),(.036,.028,.046)),.018)
    d=smin(d,cap(p,(0,.38,.20),(0,.50,.27),.080,.074),.05);return smax(d-fluff(p),.004-p[...,1],.004)
def dhead(p):
    q=mir(p);d=ell(p,(0,.575,.305),(.106,.098,.100));d=smin(d,ell(p,(0,.545,.390),(.050,.040,.060)),.035);d=smin(d,ell(q,(.050,.545,.350),(.046,.040,.045)),.03);return d-fluff(p,.0028)
dear=lambda p:(lambda q:smin(ell(q,(.100,.600,.285),(.026,.040,.040)),ell(q,(.121,.545,.290),(.020,.062,.038)),.02)-fluff(p,.003))(mir(p))
dtail=lambda p:smin(cap(p,(0,.40,-.255),(0,.50,-.315),.032,.040),cap(p,(0,.50,-.315),(0,.565,-.265),.040,.022),.02)-fluff(p,.006)
def wDog(p):
    w=W(len(p));h=ss(.40,.50,p[:,1])*ss(.16,.24,p[:,2]);l=ss(.27,.17,p[:,1])*(1-h);w[:,1]=h;w[:,0]=1-h-l
    for i,(sx,sz) in enumerate(((-1,1),(1,1),(-1,-1),(1,-1))):w[:,2+i]=l*((p[:,0]*sx>0)&(p[:,2]*sz>0))
    return w
add('dog',dbody,(-.17,-.01,-.32),(.17,.62,.36),.0165,'coat',wDog,dhead);add('dog',dhead,(-.14,.45,.17),(.14,.70,.48),.0115,'coat',wB(1),dear);add('dog',dear,(-.17,.45,.21),(.17,.67,.36),.0115,'hair',wB(1),dhead);add('dog',dtail,(-.07,.34,-.39),(.07,.62,-.2),.0125,'coat',wB(6))
add('dog',lambda p:tor(p,(0,.475,.245),.083,.0125,1,1,-.55,1.5),(-.12,.38,.12),(.12,.58,.36),.011,'red',wB(0));add('dog',lambda p:ell(p,(0,.415,.345),(.018,.018,.012)),(-.03,.38,.32),(.03,.45,.37),.007,'gold',wB(0))
add('dog',lambda p:ell(p,(0,.564,.446),(.019,.014,.012)),(-.03,.54,.42),(.03,.59,.47),.007,'dark',wB(1));
for s in(-1,1):
    decal('dog',dhead,*disc(s*.043,.590,.0145,.0165,2,14),'dark',.0025,wB(1));decal('dog',dhead,*disc(s*.043+.004,.596,.0045,.0045,1,8),'white',.0040,wB(1),(0,))
v=np.linspace(0,1,9);decal('dog',dhead,*ribbon(np.stack([-.022+.044*v,.529-.007*np.abs(np.sin(2*np.pi*v))],-1),np.full(9,.0018)),'dark',.0025,wB(1),(0,))
# ---- 打包 ---- 顶点 20 字节：pos i16x3, slot/ao/blush u8, nrm i8x3, bone u8x4, w u8x4
meta={};blob=b'';ib=b'';tot=[0,0]
for n,ls in mods.items():
    meta[n]=[]
    for l,parts in enumerate(ls):
        if not parts:meta[n].append(None);continue
        P=np.concatenate([a[0] for a in parts]);N=np.concatenate([a[1] for a in parts]);sl,o,bl=[np.concatenate([a[i] for a in parts]) for i in(2,3,4)];w=np.concatenate([a[5] for a in parts]);off=np.cumsum([0]+[len(a[0]) for a in parts]);F=np.concatenate([a[6]+k for a,k in zip(parts,off)])
        ix=np.argsort(-w,1)[:,:4];ww=np.take_along_axis(w,ix,1);ww/=ww.sum(1,keepdims=True);wi=np.round(ww*255).astype(int);wi[:,0]+=255-wi.sum(1)
        r=np.zeros(len(P),dtype=[('p','<i2',3),('m','u1',3),('n','i1',3),('b','u1',4),('w','u1',4)]);r['p']=np.round(P*16000);r['m']=np.stack([sl,o*255,np.clip(bl,0,1)*255],-1);r['n']=np.round(np.nan_to_num(N)*127);r['b']=ix;r['w']=wi
        assert len(P)<65536;meta[n].append([len(blob)//20,len(P),len(ib)//2,F.size]);blob+=r.tobytes();ib+=F.astype('<u2').tobytes();tot[l]+=len(F)
    print(n,[m and m[3]//3 for m in meta[n]])
open('../game/chars.js','w').write('// 角色网格：由雕刻脚本生成，每顶点 20 字节\nwindow.CHARS='+json.dumps(dict(m=meta,v=base64.b64encode(blob).decode(),i=base64.b64encode(ib).decode()))+';\n')
print(tot,len(blob)/1e3,len(ib)/1e3,time.time()-t0)
