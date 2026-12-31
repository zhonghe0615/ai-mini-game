import os
import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from base import *
out={}
for L in(0,1,2):
    R=load(L)
    for n,m in R.items():
        k='eyeL' if n.endswith('eye.L') else 'eyeR' if n.endswith('eye.R') else 'body'
        if k!='body' and L:continue
        v=np.empty(len(m.vertices)*3);m.vertices.foreach_get('co',v);v=v.reshape(-1,3);no=np.empty(len(m.vertices)*3);m.vertices.foreach_get('normal',no);no=no.reshape(-1,3)
        T=lambda a:np.stack([a[:,0],a[:,2],-a[:,1]],1)
        q=np.full((len(m.polygons),4),-1);
        for i,p in enumerate(m.polygons):
            w=list(p.vertices);q[i,:len(w)]=w[:4]
        fs=m.attributes.get('.sculpt_face_set');f=None
        if fs:f=np.empty(len(m.polygons),int);fs.data.foreach_get('value',f)
        out[f'{k}{L}v']=T(v);out[f'{k}{L}n']=T(no);out[f'{k}{L}f']=q
        if f is not None:out[f'{k}{L}s']=f
        print(k,L,len(v),len(q),(q[:,3]<0).sum(),None if f is None else len(set(f)))
np.savez_compressed(os.environ['ROOFTOP_WORK']+'/base.npz',**out)
