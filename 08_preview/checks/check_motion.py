"""Run inside Blender from the package, with --factory-startup --disable-autoexec."""
from pathlib import Path
import bpy as b
import hashlib, json, sys, math
import numpy as np
root=Path(__file__).resolve().parents[2]
source=root/'01_project/5728.blend'
cache=root/'03_cache/Fjord_Baked.blend'
def signature(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def load(f):
 assert b.ops.wm.open_mainfile(filepath=str(f),load_ui=False,use_scripts=False)=={'FINISHED'}
 s=b.context.scene;r=s.render
 assert not b.utils.blend_paths(absolute=True,packed=False,local=False)
 assert not b.data.libraries and not b.data.sounds
 assert not [o for o in s.objects if o.type in ('MESH','CURVE')and(not o.data.materials or not all(x.use_nodes for x in o.data.materials))]
 assert (s.frame_start,s.frame_end,r.resolution_x,r.resolution_y,r.resolution_percentage,r.fps,r.fps_base)==(1,300,1920,1080,100,30,1)
 assert (r.engine,r.filepath,r.image_settings.file_format,r.image_settings.color_mode,r.image_settings.color_depth)==('CYCLES','//../04_render/S01/Fjord_','PNG','RGB','16')
 assert len(b.data.cameras)==1 and len(b.data.armatures)==1 and len(b.data.armatures[0].bones)==12 and s.camera.animation_data.action
 assert not s.rigidbody_world and not [m for o in s.objects for m in o.modifiers if m.type in ('CLOTH','SOFT_BODY','FLUID','NODES')]
 assert not any(o.constraints for o in s.objects)
 return s
def motion(s):
 f=np.empty(len(s.objects)*16,dtype='f')
 s.objects.foreach_get('matrix_world',f)
 g=s.camera.data
 a=np.array([g.lens,g.dof.focus_distance,g.dof.aperture_fstop]+[l.energy for l in sorted(b.data.lights,key=lambda l:l.name)])
 return f,a
def matrix(s,f):
 s.frame_set(f);return motion(s)
def geometry(s):
 return sorted((o.name,o.type,o.parent_bone,len(o.material_slots))for o in s.objects)
def channels():
 return [c for a in b.data.actions for l in a.layers for strip in l.strips for bag in strip.channelbags for c in bag.fcurves]
s=load(source)
print('FJORD_CHECK Blender',b.app.version_string,'Cycles',s.cycles.samples,'samples max',s.view_settings.view_transform,s.view_settings.look)
stats=dict(source_sha256=signature(source),cache_sha256=signature(cache),animation_curves=len(channels()),objects=len(s.objects),parts=sum(o.parent_type=='BONE'for o in s.objects),materials=len(b.data.materials),meshes=len(b.data.meshes),bones=len(b.data.armatures[0].bones),frames=300)
print('FJORD_CHECK frames=300 resolution=1920x1080 fps=30 PNG=RGB16 camera=1 missing=0')
print('FJORD_CHECK',' '.join(k+'='+str(stats[k]) for k in ['objects','parts','materials','meshes','bones','animation_curves']))
names=[o.name for o in s.objects];geo=geometry(s)
grid=matrix(s,150)
route=[];gaps=[];margin=[];overs=[];mv=[];ap=[];az=[];reveal=[]
parts=[o for o in s.objects if o.parent_type=='BONE']
xyz=np.array([np.array(o.bound_box)for o in parts])
def mask(group):return np.array([o.parent_bone in group for o in parts])
panel=mask(['Door']);shelf=mask(['Crisper','Tray.1','Tray.2','Tray.3','Tray.4']);glass=mask(['Tray.1','Tray.2','Tray.3','Tray.4'])
binmask=mask(['Crisper']);roof=mask(['Cover']);coil=mask(['Cooling','Manifold'])
slices=[b.data.objects['Shelf glass 0'+str(i)]for i in range(1,5)]
keyframes=[1,28,55,71,103,117,150,164,175,202,222,247,268,288,300]
motions={}
for f in range(1,301):
 W,H=matrix(s,f);mv.append(W);ap.append(H)
 assert np.isfinite(W).all() and np.isfinite(H).all()
 T=np.array([np.array(o.matrix_world)for o in parts])
 w=xyz@T[:,:3,:3].transpose(0,2,1)+T[:,:3,3][:,None,:]
 # Signed axis separation. During the door lift, check depth. During extraction, check the cleared width.
 gap=max(float(w[shelf,:,0].min()-w[panel,:,0].max()),float(w[shelf,:,1].min()-w[panel,:,1].max()))
 gaps.append(gap)
 assert gap>0 and float(w[binmask,:,2].max())<float(w[glass,:,2].min())
 assert float(w[coil,:,2].min())>.04 and float(w[roof,:,2].min())>4.
 pos=np.array([np.array(i.matrix_world.translation)for i in slices])
 assert np.ptp(pos[:,1])<.00001 and np.max(np.abs(np.diff(pos[:,2])-.61))<.00001
 cam=s.camera;dg=b.context.evaluated_depsgraph_get()
 P=np.array(cam.calc_matrix_camera(dg,x=1920,y=1080)@cam.matrix_world.inverted())
 clip=w.reshape(-1,3)@P[:,:3].T+P[:,3];assert np.min(clip[:,3])>0
 p=(clip[:,:2]/clip[:,3,None]+1)/2.
 if f>=45:margin.append(float(min(p.min(),1-p.max())))
 route.append(np.array(cam.matrix_world.translation))
 if f in keyframes:
  motions[str(f)]={o.name:[round(float(c),6)for c in o.matrix_world.translation]for o in [s.objects['Front shell'],s.objects['Mandarin grip'],slices[0],s.objects['Crisper fascia'],s.objects['Crown'],s.objects['Condenser cross rail'],cam]}
 if f==1:home=T.copy()
 if f==150:assert np.max(np.abs(grid[0]-W))<1.e-6
 if f==300:assert np.max(np.abs(home-T))<1.e-6
assert min(margin)>.031 and min(np.linalg.norm(np.diff(route,axis=0),axis=1))>1.e-6
c=np.array([motions['164'][k] for k in motions['164']])-np.array([motions['1'][k]for k in motions['1']])
assert c[0,0]<-4 and c[1,1]<c[0,1]-.30 and c[2,1]<-3 and c[3,1]<c[2,1]-.1 and c[4,2]>.65 and c[5,1]>2
stats.update(min_opening_separation_BU=round(min(gaps),6),min_frame_margin_after_45=round(min(margin),6),shelf_pitch_BU=.61,key_positions=motions)
print('FJORD_CHECK panel_gap_BU=%.6f pitch_BU=0.610000 frame45_to_300_margin=%.6f home_return=PASS seek_150=PASS'%(min(gaps),min(margin)))
s=load(cache)
assert geo==geometry(s) and names==[o.name for o in s.objects]
assert all(len(c.keyframe_points)==302 for c in channels())
error=opt=0.
for f in range(1,301):
 w,a=matrix(s,f);error=max(error,float(np.max(abs(w-mv[f-1]))));opt=max(opt,float(np.max(abs(a-ap[f-1]))))
assert error<.00002 and opt<.0001,(error,opt)
stats.update(max_matrix_delta=error,max_lens_focus_lights_delta=opt)
print('FJORD_CHECK baked_samples=302 matrix_pairs=%d max_abs_matrix=%.9g max_abs_optics_lights=%.9g result=PASS'%(len(s.objects)*300,error,opt))
if '--' in sys.argv and 'RECORD' in sys.argv:
 (root/'08_preview/checks/motion.json').write_text(json.dumps(stats,indent=2)+'\n')
