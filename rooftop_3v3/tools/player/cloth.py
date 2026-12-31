# jersey and shorts grown from the fitted body: close at the shoulders and hips, hanging free below
import os
import numpy as np,scipy.sparse as sp
from scipy.spatial import ConvexHull
from fit import adj,headfit
Q=np.load(os.environ['ROOFTOP_WORK']+'/fit.npz');V=Q['v'];F=Q['f'];S=Q['s'];W=Q['w']
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));mix=lambda a,b,t:a+(b-a)*t
def norm(v,f):
    a=v[f[:,2]]-v[f[:,0]];b=v[f[:,3]]-v[f[:,1]];c=np.cross(a,b);n=np.zeros_like(v)
    for k in range(4):np.add.at(n,f[:,k],c)
    return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
N=norm(V,F);
if (N*(V-[0,1.2,0]))[:,2][S[np.zeros(len(V),int)]>=0].sum()<0:N=-N
def sub(mask):
    f=F[mask];u=np.unique(f);m=-np.ones(len(V),int);m[u]=np.arange(len(u));return u,m[f]
def hullr(P,c,th): # radius of the convex outline round c, at angles th
    h=ConvexHull(P[:,[0,2]]);q=P[h.vertices][:,[0,2]]-c;q2=np.roll(q,-1,0);d=np.stack([np.sin(th),np.cos(th)],1);r=np.zeros(len(th))
    for a,b in zip(q,q2):
        e=b-a;den=d[:,0]*e[1]-d[:,1]*e[0];den=np.where(abs(den)<1e-12,1e-12,den);t=(a[0]*e[1]-a[1]*e[0])/den;u=(a[0]*d[:,1]-a[1]*d[:,0])/den;ok=(t>0)&(u>=-1e-6)&(u<=1+1e-6);r=np.where(ok,np.maximum(r,t),r)
    return r
def outline(P,ys,cfun):
    TH=np.linspace(-np.pi,np.pi,181);R=[]
    for y in ys:
        m=abs(P[:,1]-y)<.012;R.append(hullr(P[m],cfun(y),TH) if m.sum()>8 else np.full(181,np.nan))
    R=np.array(R)
    for i in range(len(R)):
        if np.isnan(R[i]).any():R[i]=R[i-1] if i else 0
    from scipy.ndimage import gaussian_filter
    return TH,gaussian_filter(np.concatenate([R[:,:-1]]*3,1),(1.2,2.5))[:,180:361]
def look(TH,ys,R,y,th):
    i=np.clip((y-ys[0])/(ys[1]-ys[0]),0,len(ys)-1.001);a=i.astype(int);t=i-a;j=np.clip((th+np.pi)/(TH[1]-TH[0]),0,179.999);b=j.astype(int);u=j-b
    return (R[a,b]*(1-u)+R[a,b+1]*u)*(1-t)+(R[a+1,b]*(1-u)+R[a+1,b+1]*u)*t
def relax(v,f,k,keep):
    A=adj(f,len(v))
    for _ in range(k):v=v+(A@v-v)*.5*keep[:,None]
    return v
# clip a quad mesh at g=0 (keeps g>0), returns triangles; attributes are interpolated
def clip(v,f,g,at):
    T=f if f.shape[1]==3 else np.concatenate([f[:,[0,1,2]],f[:,[0,2,3]]]);vs=[v];gs=[g];as_=[at];E={};n=len(v);out=[];nv=[];na=[]
    def cut(a,b):
        nonlocal n
        k=(min(a,b),max(a,b))
        if k not in E:
            t=g[a]/(g[a]-g[b]);E[k]=n;n+=1;nv.append(v[a]+(v[b]-v[a])*t);na.append(at[a]+(at[b]-at[a])*t)
        return E[k]
    for t in T:
        p=[i for i in range(3) if g[t[i]]>0]
        if len(p)==3:out.append(t)
        elif len(p)==1:a,b,c=np.roll(t,-p[0]);out.append([a,cut(a,b),cut(a,c)])
        elif len(p)==2:
            q=[i for i in range(3) if i not in p][0];c,a,b=np.roll(t,-q);x,y=cut(b,c),cut(a,c);out+=[[a,b,x],[a,x,y]]
    v=np.concatenate([v,nv]) if nv else v;at=np.concatenate([at,na]) if na else at;out=np.array(out);u=np.unique(out);m=-np.ones(len(v),int);m[u]=np.arange(len(u));return v[u],m[out],at[u]
TORSO=[1,19,18];LEG=[23,24]
# ---- jersey
ct=lambda y:np.array([0,.0])
def hang(R,ys,sl): # cloth falls from the widest point above instead of following the skin
    R=R.copy()
    for i in range(len(ys)-2,-1,-1):R[i]=np.maximum(R[i],R[i+1]-sl*(ys[i+1]-ys[i]))
    return R
tm=np.isin(S,TORSO);tv=V[np.unique(F[tm])];tv=tv[abs(tv[:,0])<.215]
ys=np.arange(.98,1.60,.01);TH,R=outline(tv,ys,ct);RAW=R.copy();k=ys<=1.47;R[k]=hang(R[k],ys[k],.16)
u,f=sub(np.isin(S,[1,19,18,17,20,21]));v=V[u].copy();n=N[u];y=v[:,1];th=np.arctan2(v[:,0],v[:,2]);rb=np.hypot(v[:,0],v[:,2])
free=ss(1.55,1.42,y)*(abs(v[:,0])<.26);ease=mix(.009,.014,ss(1.42,1.20,y))-.012*ss(1.12,1.06,y)
tuck=ss(1.135,1.095,y);rh=mix(look(TH,ys,R,np.clip(y,.98,1.58),th)+ease,look(TH,ys,RAW,np.clip(y,.98,1.58),th)-.001,tuck)
fold=.006*np.sin(th*7+1.3+y*5)*ss(1.36,1.18,y)*ss(1.06,1.12,y)+.004*np.sin(th*12+y*17)*ss(1.30,1.14,y)*ss(1.06,1.12,y)
rad=mix(rb+.012,np.maximum(rh,rb+mix(.006,.002,tuck))+fold,free);dirs=np.stack([np.sin(th),0*th,np.cos(th)],1)
J=np.where((free>0)[:,None],mix(v+n*.012,dirs*rad[:,None]+np.stack([0*y,y,0*y],1),free[:,None]),v+n*.012)
J=relax(J,f,5,np.full(len(J),1.));J+=norm(J,f)*(1 if (norm(J,f)*n).sum()>0 else -1)*.0015
x,yy,z=J.T;ax=abs(x)
# cut lines in the body's own coordinates
fz=ss(-.03,.05,z);low=mix(1.612,1.535,fz) # lowest point of the neck
gn=(np.sqrt((ax/.092)**2+(np.clip(1.70-yy,0,9)/(1.70-low))**2)-1)*.09;gn=np.where(yy>1.70,ax-.092,gn)
ga=(np.sqrt(((ax-.262)/.092)**2+((yy-1.575)/.135)**2+((z+.004)/.20)**2)-1)*.092;ga=np.where(ax>.262,-.05,ga)
g=np.minimum(np.minimum(gn,ga),(yy-1.045)*1.0);g=np.minimum(g,1.72-yy)
edge=np.minimum(gn,ga);wj=W[u].copy()
wj[:,[4,5,7,8,19,20]]=0;wj[:,3]*=.25;wj[:,6]*=.25;wj[:,[9,10,12,13]]*=.35;Aj=adj(f,len(u))
wj/=np.maximum(wj.sum(1,keepdims=True),1e-9)
for _ in range(10):wj=.5*wj+.5*(Aj@wj)
jv,jf,ja=clip(J,f,g,np.concatenate([edge[:,None],wj],1))
from scipy.sparse.csgraph import connected_components
e=np.concatenate([jf[:,[0,1]],jf[:,[1,2]]]);_,lb=connected_components(sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(jv),)*2),directed=False);b=np.bincount(lb).argmax();jf=jf[lb[jf[:,0]]==b];uu=np.unique(jf);mm=-np.ones(len(jv),int);mm[uu]=np.arange(len(uu));jv,ja,jf=jv[uu],ja[uu],mm[jf]
# ---- shorts: one tube round the hips, one per leg
u,f=sub(np.isin(S,[18,19]+LEG));v=V[u].copy();n=N[u];y=v[:,1];sd=np.where(v[:,0]<0,-1.,1.)
hv=V[np.unique(F[np.isin(S,[18,19,23,24])])]
ys2=np.arange(.80,1.14,.01);TH,Rh=outline(hv,ys2,lambda y:np.array([0,.0]));Rh=hang(Rh,ys2,.02)
lx=lambda y:np.interp(y,[.54,.80,.95,1.02],[.115,.108,.100,.095]);lz=lambda y:np.interp(y,[.54,.80,1.02],[.012,.008,.0])
lv=V[np.unique(F[np.isin(S,[24])])];lv=lv if lv[:,0].mean()>0 else lv*[-1,1,1]
ys3=np.arange(.56,.94,.01);THl,Rl=outline(lv,ys3,lambda y:np.array([lx(y),lz(y)]));Rl=hang(Rl,ys3,.05)
th=np.arctan2(v[:,0],v[:,2]);rb=np.hypot(v[:,0],v[:,2]);top=np.maximum(look(TH,ys2,Rh,np.clip(y,.80,1.13),th)+mix(.034,.013,ss(1.0,1.08,y)),rb+.008)
hip=np.stack([np.sin(th)*top,y,np.cos(th)*top],1)
dx=abs(v[:,0])-lx(y);dz=v[:,2]-lz(y);tl=np.arctan2(dx,dz);r0=np.hypot(dx,dz)
flare=mix(.026,.044,ss(.92,.66,y));rl=np.maximum(look(THl,ys3,Rl,np.clip(y,.56,.92),tl)+flare+(.009*np.sin(tl*5+.8+y*5)+.005*np.sin(tl*9+y*11))*ss(.92,.72,y),r0+.012)
leg=np.stack([sd*np.maximum(lx(y)+np.sin(tl)*rl,.004+.010*ss(.90,.70,y)),y,lz(y)+np.cos(tl)*rl],1)
t=ss(.97,.80,y)[:,None];H=mix(hip,leg,t);H=relax(H,f,6,ss(.57,.60,y)*.9+.1)
wh=W[u].copy();wh[:,[10,13,11,14]]*=.3;Ah=adj(f,len(u));wh/=wh.sum(1,keepdims=True)
for _ in range(8):wh=.5*wh+.5*(Ah@wh)
# the shape itself: hips hanging over two leg tubes, blended as one field
from skimage.measure import marching_cubes
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
s=.0065;gx,gy,gz=np.arange(-.30,.3001,s),np.arange(.60,1.13,s),np.arange(-.24,.24,s);X,Y,Z=np.meshgrid(gx,gy,gz,indexing='ij')
def lk(TH,ys,R,Y,T):return look(TH,ys,R,np.clip(Y,ys[0],ys[-1]).ravel(),T.ravel()).reshape(Y.shape)
th=np.arctan2(X,Z);fh=np.hypot(X,Z)-lk(TH,ys2,Rh,Y,th)-mix(.030,.012,ss(1.0,1.08,Y));fh=fh+.16*np.clip((1.0-.055*ss(0,-.06,Z)-Y)/.16,0,2)**2.4
ax_=abs(X);dx=ax_-lx(Y);dz=Z-lz(Y);tl=np.arctan2(dx,dz);fold=(.010*np.sin(tl*4+.8+Y*7)+.006*np.sin(tl*7+Y*15+1))*ss(.95,.72,Y)
fl=np.hypot(dx,dz)-lk(THl,ys3,Rl,Y,tl)-mix(.026,.050,ss(.92,.66,Y))-fold;fl=np.maximum(fl,(.003+.012*ss(.86,.66,Y)-ax_));fl=fl+.10*np.clip((Y-.90)/.12,0,2)**2
kk=.05;h=np.clip(.5+.5*(fl-fh)/kk,0,1);fld=gaussian_filter(fl*(1-h)+fh*h-kk*h*(1-h)*.45,1.5)
G,gf,_,_=marching_cubes(fld,0);G=G*s+[gx[0],gy[0],gz[0]]
dd,ii=cKDTree(H).query(G,k=8);same=(H[ii][:,:,0]*G[:,:1]>0)|(abs(G[:,:1])<.02);q=same/(dd+.004)+1e-9;q/=q.sum(1,keepdims=True);wg=(wh[ii]*q[:,:,None]).sum(1)
e=np.concatenate([gf[:,[0,1]],gf[:,[1,2]],gf[:,[2,0]]]);e=np.concatenate([e,e[:,::-1]]);Ag=sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(G),)*2).tocsr();Ag=sp.diags(1/np.maximum(np.asarray(Ag.sum(1)).ravel(),1))@Ag
for _ in range(14):wg=.5*wg+.5*(Ag@wg)
dj,ij=cKDTree(J).query(G,k=6);q=1/(dj+.004);q/=q.sum(1,keepdims=True);wt=(wj[ij]*q[:,:,None]).sum(1);k=ss(.99,1.05,G[:,1])[:,None];wg=wg*(1-k)+wt*k # the waistband moves with the jersey
g=np.minimum(G[:,1]-.625,1.098-G[:,1]);hv2,hf,ha=clip(G,gf,g,np.concatenate([(G[:,1]-.625)[:,None],wg],1))
if __name__=='__main__':
    # skin that stays visible
    gx=np.minimum(gn,ga);
    tri=lambda f:np.concatenate([f[:,[0,1,2]],f[:,[0,2,3]]])
    c=V[F].mean(1);hide=np.zeros(len(F),bool);ac=abs(c[:,0]);
    fzc=ss(-.03,.05,c[:,2]);lo=mix(1.612,1.535,fzc);a1=(np.sqrt((ac/.092)**2+(np.clip(1.70-c[:,1],0,9)/(1.70-lo))**2)-1)*.09;a1=np.where(c[:,1]>1.70,-1,a1)
    a2=(np.sqrt(((ac-.262)/.092)**2+((c[:,1]-1.575)/.135)**2+((c[:,2]+.004)/.20)**2)-1)*.092;a2=np.where(ac>.262,-1,a2)
    hide=(np.minimum(a1,a2)>.024)&(c[:,1]>.95)&np.isin(S,[1,17,19,18,20,21]);hide|=np.isin(S,[18,19]);hide|=np.isin(S,[23,24])&(c[:,1]>.70)
    foot=np.isin(S,list(range(25,64))+[13,14]);hide|=foot&(c[:,1]<.085)
    head=np.isin(S,[2,3,4,5,7,8,17,22]);hand=np.isin(S,[9,10]+list(range(64,104)))
    out={}
    # skin under the cloth steps back so that it cannot show through
    cv=np.zeros(len(V));cn=np.zeros(len(V));q=np.minimum(a1,a2)*((c[:,1]>.95)&np.isin(S,[1,17,19,18,20,21]))
    for j in range(4):np.add.at(cv,F[:,j],q);np.add.at(cn,F[:,j],1)
    V2=V-N*(.008*ss(.003,.016,cv/np.maximum(cn,1)))[:,None]
    for k,m in(('body',~hide&~head&~hand),('head',head&~hide),('hand',hand)):
        q,ff=sub(m);out[k+'_v']=V2[q];out[k+'_f']=ff;out[k+'_w']=W[q];out[k+'_n']=N[q]
    out.update(jersey_v=jv,jersey_f=jf,jersey_w=ja[:,1:],jersey_e=ja[:,0],shorts_v=hv2,shorts_f=hf,shorts_w=ha[:,1:],shorts_e=ha[:,0])
    import shoe;out.update(shoe.make(V[np.unique(F[foot])],V[np.unique(F[np.isin(S,[15,16,13,14])])]))
    b=np.load(os.environ['ROOFTOP_WORK']+'/base.npz');ev=[];ef=[]
    for i,e in enumerate('LR'):ev.append(headfit((b[f'eye{e}0v']-[-2.26432,0,0])*1.1876+[0,0,-.012]));ef.append(b[f'eye{e}0f']+546*i)
    out['eye_v']=np.concatenate(ev);out['eye_f']=np.concatenate(ef);np.savez_compressed(os.environ['ROOFTOP_WORK']+'/parts.npz',**out)
    print({k:v.shape for k,v in out.items() if k[-2:] in('_v','_f')},'eye',out['eye_v'].reshape(2,-1,3).mean(1))
