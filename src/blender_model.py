"""Run after garden.py with Blender 5.2 LTS --background --factory-startup -P src/blender_model.py."""
from pathlib import Path
import json,bpy,sys,pickle,math,os
from math import radians,cos,sin
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
scene.unit_settings.scale_length=1
groups=[]
for title in ['01  ·  山水与园路','02  ·  砖石粉墙','03  ·  楼台瓦作','04  ·  梁柱彩画','05  ·  花木林石','06  ·  四时花色','07  ·  纸窗灯笼','08  ·  赏园机位']:
 c=bpy.data.collections.new(title);scene.collection.children.link(c);groups.append(c)
def channel(v):return ((v/255+.055)/1.055)**2.4 if v>10 else v/255/12.92
def color(h):return tuple(channel(i) for i in bytes.fromhex(h))+(1.,)
data=pickle.loads((ROOT/'src/garden.pickle').read_bytes())
estate=ROOT/'src/manors.pickle'
annex=pickle.loads(estate.read_bytes()) if estate.exists() else {}
courts=bpy.data.collections.new("09  ·  宁荣二府与府前街")
scene.collection.children.link(courts)
cnt=0
for name,(hexcol,verts,faces),new in [(k,v,False) for k,v in data.items()]+[(k,v,True) for k,v in annex.items()]:
 mat=bpy.data.materials.get(name) or bpy.data.materials.new(name)
 mat.use_nodes=True
 shader=mat.node_tree.nodes.get('Principled BSDF')
 shader.inputs['Base Color'].default_value=color(hexcol)
 mat.diffuse_color=color(hexcol)
 shader.inputs['Roughness'].default_value=.23 if name=='Water' else .52 if name in ('Gold','Red','Teal','Glaze') else .84
 mat.use_backface_culling=False
 mesh=bpy.data.meshes.new(name)
 mesh.from_pydata(verts,[],faces);mesh.update()
 mesh.validate(verbose=False)
 mesh.materials.append(mat)
 cnt+=len(mesh.loop_triangles)
 ob=bpy.data.objects.new(name,mesh)
 idx=4
 if name in 'Water Base Band Edge Turf Moss Grass Lawn Bank Sand Border Paving Soil'.split():idx=0
 if name in 'Stone Snow Limestone Brick White Cream'.split():idx=1
 if name in 'Slate Tile TileB Ink Crest Teal Glaze Thatch Reed'.split():idx=2
 if name in 'Gold Beams Red Scarlet Doors Timber Night'.split():idx=3
 if name in 'Honey Wheat Pear Pink Blush Rose Carmine Redbud Lotus'.split():idx=5
 if name in ('Window','Lantern'):idx=6
 if new:
  ob.name="宁荣 · "+name
  courts.objects.link(ob)
 else:groups[idx].objects.link(ob)
print('Static surfaces:',len(data)+len(annex),'Triangles:',cnt,flush=True)
# Export each layer independently so a garden edit reaches Godot even with both mansions present.
for filename,collections in [('daguanyuan',groups[:7]),('manors',[courts])]:
 if filename=='manors' and not annex:continue
 bpy.ops.object.select_all(action='DESELECT')
 for collection in collections:
  for obj in collection.objects:
   if obj.type=='MESH':obj.select_set(True)
 assert len(bpy.context.selected_objects)==len(data if filename=='daguanyuan' else annex)
 out=ROOT/'godot/art'/(filename+'.glb')
 bpy.ops.export_scene.gltf(filepath=str(out),use_selection=True,export_format='GLB',export_yup=True,export_normals=True,export_tangents=False,export_texcoords=False,export_materials='EXPORT',export_animations=False,export_apply=True)
 print('GLB saved',out,flush=True)
bpy.ops.object.select_all(action='DESELECT')
world=bpy.data.worlds.new('湖山晨光');world.color=(.64,.74,.75);world.use_nodes=True
bg=world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.76,.84,.93,1);bg.inputs[1].default_value=.48
scene.world=world
sun=bpy.data.lights.new('斜阳','SUN');sun.energy=3.0;sun.angle=.12;sun.color=(1,.89,.72)
ob=bpy.data.objects.new('斜阳',sun);groups[7].objects.link(ob);ob.rotation_euler=(.59,-.58,-.14)
cams=[]
for i,point in enumerate(json.loads((ROOT/'src/places.json').read_text('utf8'))):
 nm=str(i).zfill(2)+'  '+point['title']
 cam=bpy.data.cameras.new(nm)
 cam.clip_start=.05;cam.clip_end=1500;cam.lens=36
 obj=bpy.data.objects.new(nm,cam);groups[7].objects.link(obj)
 target=Vector((point['x'],point['y'],point['z']))
 yaw=radians(point['yaw']);pitch=radians(point['pitch'])
 obj.location=target+((480 if annex else 278) if i==0 else (278 if point['title']=='大观园' else point['distance']))*Vector((sin(yaw)*cos(pitch),-cos(yaw)*cos(pitch),sin(pitch)))
 obj.rotation_euler=(target-obj.location).to_track_quat('-Z','Y').to_euler()
 cams.append(obj)
scene.camera=cams[0]
for sc in bpy.data.screens:
 for ar in sc.areas:
  if ar.type=='VIEW_3D':
   sp=ar.spaces.active;sp.clip_start=.03;sp.clip_end=2500;sp.overlay.show_overlays=False
   sp.shading.color_type='MATERIAL';sp.shading.show_cavity=True;sp.shading.cavity_type='BOTH'
   sp.region_3d.view_location=(0.,-58. if annex else 0.,3);sp.region_3d.view_distance=267 if annex else 176;sp.region_3d.view_rotation=scene.camera.rotation_euler.to_quaternion();sp.region_3d.view_perspective='ORTHO'
scene.render.resolution_x=1920;scene.render.resolution_y=1200
scene.view_settings.view_transform='Khronos PBR Neutral'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'blender/Daguanyuan.blend'),compress=True)
if '--' in sys.argv:
 scene.render.engine='BLENDER_WORKBENCH'
 scene.render.resolution_percentage=53
 scene.display.shading.color_type='MATERIAL';scene.display.shading.light='STUDIO'
 scene.display.shading.show_shadows=True;scene.display.shading.show_cavity=True
 scene.display.shading.cavity_type='BOTH';scene.display.shading.curvature_ridge_factor=.7
 scene.display.render_aa='FXAA';scene.render.image_settings.file_format='PNG'
 for k in sys.argv[sys.argv.index('--')+1:]:
  scene.camera=cams[int(k)]
  scene.render.filepath=str(ROOT/('src/check'+k+'.png'))
  bpy.ops.render.render(write_still=True)
