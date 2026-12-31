# decimate, ambient occlusion, weights, pack. args after --: out dir
import os
import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import bpy,numpy as np,json,base64,time,os
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
OUT=sys.argv[sys.argv.index('--')+1];d=np.load(os.environ['ROOFTOP_WORK']+'/parts.npz');T0=time.time()
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def tris(f):
    f=np.asarray(f)
    if f.shape[1]==3:return f
    a=f[:,[0,1,2]];b=f[f[:,3]>=0][:,[0,2,3]];return np.concatenate([a,b])
S={k:(d[k+'_v'],tris(d[k+'_f'])) for k in('body','head','hand','jersey','shorts','shoe','eye')}
WT={k:d[k+'_w'] for k in('body','head','hand','jersey','shorts','shoe')}
# ---- join the skin so that its seams stay closed
sv=np.concatenate([S[k][0] for k in('body','head','hand')]);off=np.cumsum([0]+[len(S[k][0]) for k in('body','head','hand')]);sf=np.concatenate([S[k][1]+off[i] for i,k in enumerate(('body','head','hand'))]);st=np.concatenate([np.full(len(S[k][1]),i) for i,k in enumerate(('body','head','hand'))]);sw=np.concatenate([WT[k] for k in('body','head','hand')])
key=np.round(sv*1e5).astype(np.int64);_,ix,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);inv=inv.ravel();sv,sw,sf=sv[ix],sw[ix],inv[sf]
fr=(S['eye'][0][:,2]>np.repeat([S['eye'][0][:546,2].mean(),S['eye'][0][546:,2].mean()],546)-.001)
ef=S['eye'][1];ef=ef[fr[ef].all(1)]
SRC={'skin':(sv,sf,sw,st),'jersey':(*S['jersey'],WT['jersey'],None),'shorts':(*S['shorts'],WT['shorts'],None),'shoe':(*S['shoe'],WT['shoe'],None),'eye':(S['eye'][0],ef,None,None)}
def mesh(n,v,f,t=None):
    m=bpy.data.meshes.new(n);m.from_pydata(v.tolist(),[],f.tolist());o=bpy.data.objects.new(n,m);bpy.context.scene.collection.objects.link(o)
    if t is not None:
        for i in range(3):m.materials.append(bpy.data.materials.new(str(i)))
        m.polygons.foreach_set('material_index',t.astype(np.int32))
    return o
def dec(n,target,dens=None):
    v,f,w,t=SRC[n];o=mesh(n,v,f,t)
    if n=='jersey' or n=='shorts':
        if target>len(f)*1.4:
            m=o.modifiers.new('s','SUBSURF');m.levels=1;m.subdivision_type='CATMULL_CLARK'
            m2=o.modifiers.new('t','TRIANGULATE')
    if dens is not None:
        g=o.vertex_groups.new(name='d')
        for i,x in enumerate(dens):g.add([i],float(x),'REPLACE')
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();cnt=len(o.evaluated_get(dg).data.polygons)
    if target<cnt:
        m=o.modifiers.new('d','DECIMATE');m.ratio=target/cnt;m.use_collapse_triangulate=True
        if n!='jersey':m.use_symmetry=True;m.symmetry_axis='X'
        if dens is not None:m.vertex_group='d';m.vertex_group_factor=1.
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(dg).data;e.calc_loop_triangles()
    V_=np.empty(len(e.vertices)*3);e.vertices.foreach_get('co',V_);F_=np.empty(len(e.loop_triangles)*3,np.int32);e.loop_triangles.foreach_get('vertices',F_);M_=np.empty(len(e.loop_triangles),np.int32);e.loop_triangles.foreach_get('material_index',M_)
    r=(V_.reshape(-1,3).copy(),F_.reshape(-1,3).copy(),M_);bpy.data.objects.remove(o);return r
def normals(v,f,orient):
    c=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);n=np.zeros_like(v)
    for k in range(3):np.add.at(n,f[:,k],c)
    return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
def vol(v,f):return np.einsum('ij,ij->i',v[f[:,0]],np.cross(v[f[:,1]],v[f[:,2]])).sum()
# outward winding for every source
for k,(v,f,w,t) in list(SRC.items()):
    c=v.mean(0)
    if k=='eye':
        for a,b in((0,546),(546,1092)):pass
        cc=np.where(v[:,:1]>0,S['eye'][0][:546].mean(0),S['eye'][0][546:].mean(0));n=normals(v,f,1);s=((n*(v-cc)).sum(1)[np.unique(f)]).sum()
    else:s=vol(v-c,f)
    if s<0:SRC[k]=(v,f[:,::-1],w,t);print('flip',k)
# ---- occlusion at the source vertices
allv=[];allf=[];o=0
for k in('skin','jersey','shorts','shoe'):
    v,f=SRC[k][:2];allv.append(v);allf.append(f+o);o+=len(v)
T=BVHTree.FromPolygons(np.concatenate(allv).tolist(),np.concatenate(allf).tolist())
rs=np.random.RandomState(1);K=28;i=np.arange(K)+.5;ph=i*2.39996;r=np.sqrt(i/K);DIR=np.stack([r*np.cos(ph),r*np.sin(ph),np.sqrt(1-i/K)],1)
def occ(v,n,R=.22):
    a=np.zeros(len(v));rc=T.ray_cast
    for j in range(len(v)):
        nn=n[j];u=np.cross(nn,[1,0,0] if abs(nn[1])>.9 else [0,1,0]);u/=np.linalg.norm(u)+1e-9;D=(DIR[:,:1]*u+DIR[:,1:2]*np.cross(nn,u)+DIR[:,2:]*nn).tolist();p=V((v[j]+nn*.0025).tolist());s=0.
        for q in D:
            h=rc(p,V(q),R)[3]
            s+=1. if h is None else min(1.,h/R)**.6
        a[j]=s/K
    return a
AO={}
for k in('skin','jersey','shorts','shoe'):
    v,f=SRC[k][:2]
    if k=='shoe':q=np.arange(0,len(v),6)
    elif k=='skin':q=np.arange(0,len(v),2)
    else:q=np.arange(len(v))
    n=normals(v,f,1)[q];AO[k]=(v[q],occ(v[q],n));print('ao',k,len(q),round(time.time()-T0,1))
def near(srcv,at,v,k=4,side=False):
    kd=KDTree(len(srcv))
    for i,p in enumerate(srcv.tolist()):kd.insert(p,i)
    kd.balance();out=np.zeros((len(v),at.shape[1]))
    for i,p in enumerate(v.tolist()):
        h=kd.find_n(p,k*3 if side else k)
        if side and abs(p[0])>.006:h=[x for x in h if x[0][0]*p[0]>0][:k] or h[:k]
        else:h=h[:k]
        w=np.array([1/(x[2]+1e-4) for x in h]);out[i]=(at[[x[1] for x in h]]*w[:,None]).sum(0)/w.sum()
    return out
hv=ss(1.62,1.72,sv[:,1])*1.;face=ss(.0,.04,sv[:,2])*hv
dens=np.clip(.0+.0*hv+0*face,0,1)
RES={}
for lv,B in dict(hi=dict(skin=41000,jersey=13000,shorts=9000,shoe=13000,eye=700),lo=dict(skin=12500,jersey=4600,shorts=3200,shoe=4000,eye=240),xs=dict(skin=7200,jersey=2000,shorts=1500,shoe=1900,eye=96)).items():
    parts=[]
    for k in('skin','jersey','shorts','shoe'):
        v,f,m=dec(k,B[k])
        if k=='shorts': # straight hem and waist
            E1={(t[i],t[(i+1)%3]) for t in f.tolist() for i in range(3)};b=np.array(sorted({i for q in E1 if (q[1],q[0]) not in E1 for i in q}));v[b,1]=np.where(v[b,1]<.8,.625,1.098)
        n=normals(v,f,1)
        if k in('jersey','shorts'):
            pass
        w=near(SRC[k][0],SRC[k][2],v,4,True);a=near(AO[k][0],AO[k][1][:,None],v,4,True)[:,0];e=np.zeros(len(v))
        if k=='jersey': # distance to the neck and arm openings
            sv_,sf_=SRC[k][:2];E_={}
            for t in sf_.tolist():
                for i in range(3):E_[(t[i],t[(i+1)%3])]=1
            b=np.array([q for q in E_ if (q[1],q[0]) not in E_]);b=b[sv_[b[:,0],1]>1.10];A_=sv_[b[:,0]];D_=sv_[b[:,1]]-A_;L2=np.maximum((D_**2).sum(1),1e-12);e=np.zeros(len(v))
            for i,p in enumerate(v):
                t=np.clip(((p-A_)*D_).sum(1)/L2,0,1);e[i]=np.sqrt((((A_+D_*t[:,None])-p)**2).sum(1).min())
        if k=='skin':
            ev,ef_,_=dec('eye',B['eye']);u=np.unique(ef_);mm=np.zeros(len(ev),int);mm[u]=np.arange(len(u));ev=ev[u];ef_=mm[ef_];cc=np.where(ev[:,:1]>0,S['eye'][0][:546].mean(0),S['eye'][0][546:].mean(0));en=ev-cc;en/=np.linalg.norm(en,axis=1,keepdims=True)
            for i,nm in enumerate(('body','head','hand')):
                g=f[m==i];u=np.unique(g);mm=np.zeros(len(v),int);mm[u]=np.arange(len(u));q=[v[u],n[u],mm[g],w[u],a[u],e[u]]
                if nm=='head':ew=np.zeros((len(ev),23));ew[:,2]=1;q=[np.concatenate(z) for z in((q[0],ev),(q[1],en),(q[2],ef_+len(u)),(q[3],ew),(q[4],np.full(len(ev),.8)),(q[5],np.ones(len(ev))))]
                parts.append((nm,*q))
        else:parts.append((k,v,n,f,w,a,e))
    RES[lv]=parts;print(lv,[(p[0],len(p[1]),len(p[3])) for p in parts],sum(len(p[1]) for p in parts),round(time.time()-T0,1))
import pickle;pickle.dump(RES,open(OUT+'/res.pkl','wb'))
