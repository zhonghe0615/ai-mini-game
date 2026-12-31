# hems, hair and headband on the new head, 16-byte vertices, files for the game. args: res.pkl olddir publicdir
import sys,pickle,json,base64,numpy as np,bpy
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
R,OLD,PUB=sys.argv[sys.argv.index('--')+1:];RES=pickle.load(open(R,'rb'))
def unpack(m):
    v=np.frombuffer(base64.b64decode(m['v']),np.uint8).reshape(-1,16);c=base64.b64decode(m['i']);k=0;o={}
    P=v[:,:6].copy().view('<u2')/65535*2.2-[1,.1,1];N=v[:,6:9].copy().view(np.int8)/127
    for p in m['parts']:
        h=0;t=[]
        for _ in range(p['ni']):
            x=q=0
            while 1:
                y=c[k];k+=1;x|=(y&127)<<q;q+=7
                if not y&128:break
            t.append(h-x);h+=x==0
        a,b=p['vo'],p['vo']+p['nv'];o[p['name'][3:]]=(P[a:b],N[a:b],np.array(t).reshape(-1,3),v[a:b,9]/255.,v[a:b,10]/255.)
    return o
def inline():
    t=''
    for l in open(OLD+'/index.html').read().split('\n'):
        if l.startswith('<script>part('):t+=json.JSONDecoder().raw_decode(l[13:])[0]
    return json.loads(t)
old={'hi':unpack(json.load(open(OLD+'/model-hi.json'))),'lo':unpack(json.load(open(OLD+'/model-lo.json'))),'xs':unpack(inline())}
def tree(v,f):return BVHTree.FromPolygons(v.tolist(),f.tolist())
nh=[p for p in RES['hi'] if p[0]=='head'][0];ofs=old['hi']['head'];TN=tree(nh[1],nh[3]);TO=tree(ofs[0],ofs[2]);C=np.array([0,1.885,-.004])
def rad(T,d):
    p=T.ray_cast(V(C+d*.4),V(-d))[0];return None if p is None else np.linalg.norm(np.array(p)-C)
# smooth map old radius -> new radius on a coarse sphere of directions
def refit(P,add=0.):
    out=P.copy()
    for i,p in enumerate(P):
        r=p-C;l=np.linalg.norm(r);d=r/l;s=[];
        for u in([0,0,0],[.12,0,0],[-.12,0,0],[0,.12,0],[0,-.12,0],[0,0,.12],[0,0,-.12]):
            e=d+u;e/=np.linalg.norm(e);a,b=rad(TN,e),rad(TO,e)
            if a and b and abs(a-b)<.03:s.append(a-b)
        out[i]=C+d*(l+(np.mean(s) if s else 0)+add)
    return out
def hem(v,n,f,w,a,e,depth,keep):
    E={}
    for t in f:
        for i in range(3):E[(t[i],t[(i+1)%3])]=1
    b=[k for k in E if (k[1],k[0]) not in E];vs=sorted({i for k in b for i in k});m={i:len(v)+j for j,i in enumerate(vs)}
    dirn=np.zeros((len(v),3))
    for x,y in b:
        t=v[y]-v[x];t/=np.linalg.norm(t)+1e-9;o=np.cross(t,n[x]);dirn[x]+=o;dirn[y]+=o # out over the edge
    dirn/=np.maximum(np.linalg.norm(dirn,axis=1,keepdims=True),1e-9);q=np.array(vs)
    v2=v[q]-n[q]*depth-dirn[q]*depth*.6;n2=-n[q]*.2+dirn[q];n2/=np.linalg.norm(n2,axis=1,keepdims=True);nn=n.copy();nn[q]=n[q]+dirn[q]*.5;nn/=np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-9)
    f2=[];
    for x,y in b:f2+=[[y,x,m[x]],[y,m[x],m[y]]]
    return np.concatenate([v,v2]),np.concatenate([nn,n2]),np.concatenate([f,f2]),np.concatenate([w,w[q]]),np.concatenate([a,a[q]*.45]),np.concatenate([e,e[q]])
def band(seg,rows):
    ys=np.linspace(1.906,1.950,rows);v=[];n=[]
    for j,y in enumerate(ys):
        for i in range(seg):
            t=2*np.pi*i/seg;d=np.array([np.sin(t),0,np.cos(t)]);o=np.array([0,y+.004*np.cos(t),-.004]);p=TN.ray_cast(V(o+d*.4),V(-d))[0];r=np.linalg.norm(np.array(p)-o)*1.0;bul=.0035+.0025*np.sin(np.pi*j/(rows-1))**.5 if 0<j<rows-1 else -.002
            v.append(o+d*(r+bul));k=(j/(rows-1)-.5)*1.6;q=d+[0,k,0];n.append(q/np.linalg.norm(q))
    f=[]
    for j in range(rows-1):
        for i in range(seg):a=j*seg+i;b=j*seg+(i+1)%seg;f+=[[a,b,b+seg],[a,b+seg,a+seg]]
    return np.array(v),np.array(n),np.array(f)
def pack(lv):
    parts=[];vb=bytearray();ib=bytearray();vo=io=0;L=[]
    for nm,v,n,f,w,a,e in RES[lv]:
        if nm in('jersey','shorts'):v,n,f,w,a,e=hem(v,n,f,w,a,e,.0055,0);e=np.clip(1-e/.06,0,1) if nm=='jersey' else e*0
        L.append((nm,v,n,f,w,a,e))
    hw=lambda k:np.eye(23)[[2]*k]
    for nm in('afro','twist'):
        P,N,F,A,E=old[lv][nm];L.append((nm,refit(P,.001),N,F,hw(len(P)),A,E))
    v,n,f=band(*{'hi':(64,7),'lo':(40,5),'xs':(28,4)}[lv]);L.append(('band',v,n,f,hw(len(v)),np.full(len(v),.9),np.zeros(len(v))))
    for nm,v,n,f,w,a,e in L:
        o={};seq=[];hi=0
        for i in f.ravel().tolist():
            if i not in o:o[i]=len(o);seq.append(i)
            q=hi-o[i];hi+=q==0
            while True:
                y=q&127;q>>=7;ib.append(y|(128 if q else 0))
                if not q:break
        q=np.array(seq);u=np.round(np.clip((v[q]+[1,.1,1])/2.2,0,1)*65535).astype('<u2');N=np.clip(np.round(n[q]*127),-127,127).astype(np.int8);B=np.argsort(-w[q],1)[:,:3];W=np.take_along_axis(w[q],B,1);W/=np.maximum(W.sum(1,keepdims=True),1e-9);W=np.round(W*255).astype(int);W[:,0]+=255-W.sum(1)
        r=np.zeros((len(q),16),np.uint8);r[:,:6]=u.view(np.uint8).reshape(-1,6);r[:,6:9]=N.view(np.uint8);r[:,9]=np.round(np.clip(a[q],0,1)*255);r[:,10]=np.round(np.clip(e[q],0,1)*255);r[:,11:14]=B;r[:,14:16]=np.clip(W[:,:2],0,255);vb+=r.tobytes()
        parts.append(dict(name=lv+'_'+nm,nv=len(q),ni=f.size,vo=vo,io=io));vo+=len(q);io+=f.size
    print(lv,[(p['name'][3:],p['nv'],p['ni']//3) for p in parts],vo,'verts');return json.dumps(dict(parts=parts,v=base64.b64encode(bytes(vb)).decode(),i=base64.b64encode(bytes(ib)).decode()),separators=(',',':'))
for lv in('hi','lo'):open(PUB+f'/model-{lv}.json','w').write(pack(lv))
x=pack('xs');s=open(PUB+'/index.html',newline='').read().split('\n');I=[i for i,l in enumerate(s) if l.startswith('<script>part(')];assert I==list(range(I[0],I[-1]+1))
k=[x[i:i+16000] for i in range(0,len(x),16000)];s[I[0]:I[-1]+1]=['<script>part('+json.dumps(q)+f',{i},{len(k)})</script>' for i,q in enumerate(k)];open(PUB+'/index.html','w',newline='').write('\n'.join(s));print('inline',len(x),len(k))
