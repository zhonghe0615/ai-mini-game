import os
import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import bpy,numpy as np
from rig import *
d=np.load(os.environ['ROOFTOP_WORK']+'/base.npz');v=d['body1v']-[-2.26432,0,0];f=d['body1f']
bpy.ops.wm.read_factory_settings(use_empty=True)
b=lambda p:(p[0],-p[2],p[1]) # game axes to blender
me=bpy.data.meshes.new('m');me.from_pydata([b(p) for p in v],[],[list(q) for q in f]);o=bpy.data.objects.new('m',me);bpy.context.scene.collection.objects.link(o)
A=bpy.data.armatures.new('a');a=bpy.data.objects.new('a',A);bpy.context.scene.collection.objects.link(a);bpy.context.view_layer.objects.active=a;bpy.ops.object.mode_set(mode='EDIT');E={}
for i,(n,h,t,p) in B.items():
    sd=-1 if n.endswith('R') else 1;e=A.edit_bones.new(str(i));e.head=b(J(BJ,h,sd));e.tail=b(J(BJ,t,sd));E[i]=e
for i,(n,h,t,p) in B.items():
    if p>=0:E[i].parent=E[p]
bpy.ops.object.mode_set(mode='OBJECT');o.select_set(True);a.select_set(True);bpy.context.view_layer.objects.active=a;bpy.ops.object.parent_set(type='ARMATURE_AUTO')
W=np.zeros((len(v),23));g={x.index:int(x.name) for x in o.vertex_groups}
for q in me.vertices:
    for x in q.groups:W[q.index,g[x.group]]=x.weight
print('unweighted',(W.sum(1)<.01).sum());W/=np.maximum(W.sum(1,keepdims=True),1e-9);np.save(os.environ['ROOFTOP_WORK']+'/w1.npy',W);print('max per bone',W.max(0).round(2))
