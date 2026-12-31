import os
import numpy as np
from rig import *
W0=np.load(os.environ['ROOFTOP_WORK']+'/w1.npy');d=np.load(os.environ['ROOFTOP_WORK']+'/base.npz')
V=d['body1v']-[-2.26432,0,0];F=d['body1f'];SET=d['body1s'];N0=d['body1n']
n=lambda a:a/np.linalg.norm(a)
def adj(F,nv):
    e=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,3]],F[:,[3,0]]]);e=np.concatenate([e,e[:,::-1]]);import scipy.sparse as sp
    A=sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(nv,nv)).tocsr();A.data[:]=1;return sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
A=adj(F,len(V))
# frame of a limb bone: along, and forward
def fr(h,t,fw=(0,0,1)):
    y=n(t-h);z=np.array(fw,float);z=n(z-y*(z@y));return np.stack([np.cross(y,z),y,z],1),np.linalg.norm(t-h)
Wf=W0.copy()
for _ in range(6):Wf=.5*Wf+.5*(A@Wf) # softer blend for the fit only
X=np.zeros_like(V);R3=np.zeros((len(V),3,3))
G2=dict(GJ,TT=[GJ['T'][0]+.01,.012,GJ['T'][2]+.09],FT=[GJ['F'][i]+D[i]*.12 for i in range(3)])
for i,(nm,h,t,p) in B.items():
    sd=-1 if nm.endswith('R') else 1
    if nm[:2] in('ua','fa','ha','fi','th','sh','ft','to'):
        fw=(0,0,1) if nm[:2] in('ua','fa','ha','fi','th','sh') else (0,1,0)
        a,la=fr(J(BJ,h,sd),J(BJ,t,sd),fw);b,lb=fr(J(G2,h,sd),J(G2,t,sd),fw);r=K*(1.0 if nm[:2] in('ha','fi','ft','to') else 1.02);M=b@np.diag([r,lb/la if nm[:2] not in('fi','to') else K,r])@a.T;P=(V-J(BJ,h,sd))@M.T+J(G2,h,sd);rot=b@a.T
    else:P=V*K+[0,0,-.012];rot=np.eye(3)
    X+=Wf[:,i:i+1]*P;R3+=Wf[:,i,None,None]*rot
# smaller head, real players are about eight heads tall; the neck blends into it
def headfit(X):
    X=X.copy();t=np.clip((X[:,1]-1.64)/.11,0,1);t=(t*t*(3-2*t))[:,None];up=(X[:,1]>1.6)[:,None]&(abs(X[:,:1])<.2);C=np.array([0,1.8689,.02]);G=np.array([0,1.8668,-.006])
    return np.where(up,X*(1-t)+((X-C)*.88+G)*t,X)
X=headfit(X)
if __name__=='__main__':
    print('bounds',X.min(0).round(3),X.max(0).round(3));np.savez_compressed(os.environ['ROOFTOP_WORK']+'/fit.npz',v=X,f=F,s=SET,w=W0)
