import os
import bpy,math,numpy as np
from mathutils import Vector as V
F=os.environ['ROOFTOP_WORK']+'/dl/x/human-base-meshes-bundle-v1.4.1/human_base_meshes_bundle.blend'
def load(level=2):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(F) as (a,b):b.collections=['Body Male - Realistic']
    c=bpy.data.collections[0];bpy.context.scene.collection.children.link(c);R={}
    for o in c.all_objects:
        if o.type!='MESH':continue
        for m in o.modifiers:
            if m.type=='MULTIRES':m.levels=m.render_levels=level
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
    for o in c.all_objects:
        if o.type!='MESH':continue
        e=o.evaluated_get(dg);me=bpy.data.meshes.new_from_object(e);me.transform(o.matrix_world);R[o.name]=me
    return R
def shot(objs,path,views,res=(700,900),ortho=1.9,z=.85,shading='SOLID'):
    s=bpy.context.scene;s.render.engine='BLENDER_WORKBENCH';s.display.shading.light='STUDIO';s.display.shading.show_cavity=True;s.display.shading.color_type='MATERIAL'
    s.render.resolution_x,s.render.resolution_y=res;s.render.image_settings.file_format='PNG'
    cd=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cd);s.collection.objects.link(co);cd.type='ORTHO';cd.ortho_scale=ortho;s.camera=co;out=[]
    for i,a in enumerate(views):
        co.location=(math.sin(a)*5,-math.cos(a)*5,z);co.rotation_euler=(math.pi/2,0,a);bpy.context.view_layer.update();s.render.filepath=f'{path}_{i}.png';bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(co)
def link(me,name='x',col=(.8,.6,.5,1)):
    o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o);m=bpy.data.materials.new(name);m.diffuse_color=col;me.materials.clear();me.materials.append(m)
    for p in me.polygons:p.use_smooth=True
    return o
