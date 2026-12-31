# original hair and beard meshes, grown from the game's own head mesh. run: blender -b --factory-startup -P hair.py (writes public/model-hair.json)
import bpy,bmesh,json,base64,math,numpy as np
from mathutils import Vector as V,noise
from mathutils.bvhtree import BVHTree
import os
PUB=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../public/')
d=json.load(open(PUB+'model-hi.json'));v=np.frombuffer(base64.b64decode(d['v']),np.uint8).reshape(-1,16)
P=v[:,:6].copy().view('<u2').astype(float)/65535*2.2-[1,.1,1]
c=base64.b64decode(d['i']);k=0;faces={}
for p in d['parts']:
    h=0;o=[]
    for _ in range(p['ni']):
        x=q=0
        while True:
            y=c[k];k+=1;x|=(y&127)<<q;q+=7
            if not y&128:break
        o.append(h-x)
        if x==0:h+=1
    faces[p['name'][3:]]=[o[i:i+3] for i in range(0,len(o),3)]
hp=[p for p in d['parts'] if p['name'].endswith('head')][0];HV=[V(q) for q in P[hp['vo']:hp['vo']+hp['nv']]]
F=[f for f in faces['head'] if len(set(f))==3];mx=max(max(f) for f in F)
print('head',len(HV),mx,len(F))
T=BVHTree.FromPolygons(HV,F);C=V((0,1.885,-.004))
def ss(a,b,x):
    t=min(1,max(0,(x-a)/(b-a)));return t*t*(3-2*t)
mix=lambda a,b,t:a+(b-a)*t
def hit(d,o=C):
    # outermost surface along the ray
    p,n,i,s=T.ray_cast(o+d*.4,-d);return p
def hl(p): # same hairline as the painted one in the shader
    ax=abs(p.x);return mix(1.868,1.940,ss(0,.075,p.z-.35*(.055-ax)*(ax<.055))) if p.z>0 else mix(1.868,1.79,ss(0,-.05,p.z))
def shell(name,sub,mask,thick,smooth=0,tuck=.006):
    bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1)
    kill=[];cs={}
    for w in bm.verts:
        n=w.co.normalized();p=hit(n)
        if p is None:kill.append(w);continue
        m=mask(p,n)
        if m<=-.25:kill.append(w);continue
        e=ss(0,.45,m);t=mix(-tuck,0,ss(-.25,0,m)) if m<0 else thick(p,n)*e
        w.co=p+n*t
    bmesh.ops.delete(bm,geom=kill,context='VERTS')
    for _ in range(smooth):bmesh.ops.smooth_vert(bm,verts=[w for w in bm.verts if not w.is_boundary],factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True)
    return bm
def scalp(p,n,up=0,side=1.): # signed: >0 inside the hair
    m=(p.y-hl(p)-up)/.03
    if abs(p.x)>.0815 and p.y<1.89 and p.z>-.045:m=min(m,(p.y-1.882)/.02) # leave the ears free
    return min(1.5,m)
R=lambda n,s,o=0:noise.noise(V((n.x*s+o,n.y*s+o,n.z*s-o)))
def top(p):return ss(1.88,1.965,p.y)
out={}
# short straight hair, combed forward and to one side
def crop(p,n):
    a=math.atan2(n.x-.25,n.z+.4)*9+n.y*4;g=.5+.5*math.sin(a*3+3*R(n,3));return mix(.0015,.017,top(p))+.011*g*top(p)+.004*R(n,7)*top(p)+.009*ss(.03,.075,p.z)*top(p)
def front(p,n,up):
    f=ss(.02,.07,p.z);return min(1.5,scalp(p,n)-f*(up+.006*math.sin(n.x*38+1)+.004*math.sin(n.x*83))/.03)
out['crop']=(shell('crop',6,lambda p,n:front(p,n,.012),crop,0),0)
# medium straight hair swept back over the ears
def sweep(p,n):
    a=n.x*16+2.2*R(n,2.5);g=abs(math.sin(a));back=ss(.02,-.07,p.z)*ss(1.95,1.83,p.y);return .007+.017*top(p)+.010*g*mix(.5,1,top(p))+.010*back+.012*ss(.02,.07,p.z)*top(p)
out['sweep']=(shell('sweep',6,lambda p,n:front(p,n,.014) if p.z>.02 else min(1.5,(p.y-hl(p)+.018*ss(.02,-.01,p.z))/.03),sweep,0),0)
# tight curls on top, faded sides
def curl(p,n):
    x,pt=noise.voronoi(V(n)*7.5,distance_metric='DISTANCE')[:2];return mix(.002,.026,ss(1.895,1.95,p.y))*(1.05-.9*min(1,x[0]*1.25))+mix(.002,.013,top(p))
out['curl']=(shell('curl',5,lambda p,n:min(1.5,(p.y-max(hl(p),1.888))/.022),curl),1)
# cornrows running front to back
def rows(p,n):
    a=math.atan2(n.x,n.y+.25);g=abs(math.cos(a*9.5));e=math.atan2(n.z,n.y);return -.001+.0095*g**.6*(.93+.07*math.sin(e*50))
bm=shell('rows',6,scalp,rows)
def tube(bm,pts,r0,r1,seg=5,knob=0):
    prev=None
    for i,p in enumerate(pts):
        t=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized();u=t.cross(V((.31,.2,1))).normalized();w=t.cross(u);k=i/(len(pts)-1);r=mix(r0,r1,k)*(1+knob*math.sin(i*2.6))
        ring=[bm.verts.new(p+(u*math.cos(a)+w*math.sin(a))*r) for a in [2*math.pi*j/seg for j in range(seg)]]
        if prev:
            for j in range(seg):bm.faces.new((prev[j],prev[(j+1)%seg],ring[(j+1)%seg],ring[j]))
        prev=ring
    bm.faces.new(prev)
for i in range(7): # tails gathered at the nape
    x=(i-3)*.0145;s=hit(V((x*4,-.18,-1)).normalized());tube(bm,[s+V((0,.012,.004)),s+V((0,-.004,-.012)),s+V((x*.15,-.030,-.016)),s+V((x*.2,-.056,-.012)),s+V((x*.2,-.074,-.006))],.0078,.0045,5,.12)
out['rows']=(bm,1)
# shoulder-length locs
bm=shell('locs',4,scalp,lambda p,n:.010+.004*R(n,6))
import random;random.seed(4);N=74
for i in range(N):
    y=1-i/(N-1)*1.12;r=math.sqrt(max(0,1-y*y));a=i*2.39996;n=V((r*math.cos(a),y,r*math.sin(a)));p=hit(n)
    if p is None or p.y<hl(p)+.004:continue
    out_=V((n.x,0,n.z));out_=out_.normalized() if out_.length>.05 else V((random.random()-.5,0,-1)).normalized()
    front=ss(.2,.9,out_.z);
    if front>0:out_=(out_+V((.9 if out_.x>=0 else -.9,0,-.3))*front).normalized()
    L=mix(.13,.19,random.random())*mix(1,.75,front);pts=[p-n*.004];q=p+n*.016;pts.append(q)
    b=q.copy()
    for s in range(6):
        t=(s+1)/6;b=b+out_*(.017*(1-t)**1.3)+V((random.uniform(-.0025,.0025),-L/6*mix(.45,1.2,t),random.uniform(-.0025,.0025)))
        h=T.find_nearest(b);dv=b-V((0,min(b.y,1.93),-.005));f=V((dv.x,0,dv.z));lim=.098 if b.y>1.80 else .083
        if f.length<lim:b=b+f.normalized()*(lim-f.length)
        pts.append(b.copy())
    tube(bm,pts,.0088,.0058,5,.10)
out['locs']=(bm,1)
# full beard on jaw and chin with moustache
def bmask(p,n):
    ax=abs(p.x)
    if p.z<.004:return -1
    low=(p.y-1.752)/.012 if p.z>.05 else (p.y-1.768)/.012
    line=mix(1.822,1.848,ss(.052,.071,ax));m=min((line-p.y)/.014,low+.6,(p.z-.008)/.012)
    l=((p.x/.031)**2+((p.y-1.8075)/.0125)**2)**.5-1 # mouth opening
    if p.z>.06:m=min(m,l/.35)
    return min(1.5,m)
def beard(p,n):return mix(1,.35,ss(1.81,1.845,p.y)*ss(.03,.05,abs(p.x)))*(.009+.006*ss(1.82,1.77,p.y)+.004*R(n,16)+.002*R(n,40))
C0=C;C=V((0,1.815,.01))
_o=hit
def hit(d,o=None):
    p,n,i,s=T.ray_cast(C+d*.4,-d);return p
out['beard']=(shell('beard',6,bmask,beard),1)
# export in the game's compact format, all weights on the head bone
parts=[];vb=bytearray();ib=bytearray();vo=io=0
sc=bpy.context.scene
for n,(bm,kind) in out.items():
    bmesh.ops.triangulate(bm,faces=bm.faces[:]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    me=bpy.data.meshes.new(n);bm.to_mesh(me);ob=bpy.data.objects.new(n,me);sc.collection.objects.link(ob)
    lim={'crop':3200,'sweep':3200,'curl':3000,'rows':5200,'locs':4200,'beard':1500}[n]
    if len(me.polygons)>lim:
        m=ob.modifiers.new('d','DECIMATE');m.ratio=lim/len(me.polygons);bpy.context.view_layer.objects.active=ob;ob.select_set(True);bpy.ops.object.modifier_apply(modifier='d');ob.select_set(False)
    for f in me.polygons:f.use_smooth=True
    me.calc_loop_triangles();N=[x.vector for x in me.vertex_normals];order={};tri=[]
    # outward check
    cen=V((0,1.9,0)) if n!='beard' else V((0,1.815,.01));s=sum((N[i].dot(me.vertices[i].co-cen)>0) for i in range(len(N)))/len(N);flip=s<.5
    for t in me.loop_triangles:
        tri+=list(t.vertices)
    hi=0
    for i in tri:
        if i not in order:order[i]=len(order)
        x=order[i];q=hi-x
        if q==0:hi+=1
        while True:
            y=q&127;q>>=7;ib.append(y|(128 if q else 0))
            if not q:break
    for i in order:
        co=me.vertices[i].co;nn=-N[i] if flip else N[i]
        u=[round(min(1,max(0,(co[j]+[1,.1,1][j])/2.2))*65535) for j in range(3)]
        for x in u:vb+=int(x).to_bytes(2,'little')
        for j in range(3):vb.append(max(-127,min(127,round(nn[j]*127)))&255)
        surf=T.find_nearest(co)[3];ao=min(1,.45+surf/.03*.55);vb+=bytes([int(ao*255),255 if kind else 0,2,2,2,255,0])
    parts.append(dict(name='hh_'+n,nv=len(order),ni=len(tri),vo=vo,io=io));vo+=len(order);io+=len(tri);print(n,parts[-1],'outward',round(s,2))
json.dump(dict(parts=parts,v=base64.b64encode(bytes(vb)).decode(),i=base64.b64encode(bytes(ib)).decode()),open(PUB+'model-hair.json','w'),separators=(',',':'))
