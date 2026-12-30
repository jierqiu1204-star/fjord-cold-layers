"""Validate edit and relative media after moving the complete package."""
from pathlib import Path
import bpy as b,sys,json,time
base=Path(__file__).resolve().parents[2]
edit=base/'05_edit/Fjord_Edit.blend'
assert b.ops.wm.open_mainfile(filepath=str(edit),load_ui=False,use_scripts=False)=={'FINISHED'}
s=b.context.scene;r=s.render
assert (s.frame_start,s.frame_end,r.fps,r.fps_base,r.resolution_x,r.resolution_y,r.resolution_percentage)==(1,300,30,1,1920,1080,100)
assert r.use_sequencer and len(s.sequence_editor.strips)==3 and s.view_settings.view_transform=='Standard' and s.sequencer_colorspace_settings.name=='sRGB'
assert r.filepath=='//../07_output/Fjord_Edit_' and not b.data.libraries
tracks=set();n=0
for a in s.sequence_editor.strips:
 assert a.frame_final_start==1 and a.frame_final_end==301 and not a.mute
 if a.type=='SOUND':
  t=Path(b.path.abspath(a.sound.filepath)).resolve();assert a.sound.filepath.startswith('//') and t.is_file() and base in t.parents and abs(a.volume-1)<.00001
  tracks.add(t.name)
 elif a.type=='IMAGE':
  t=Path(b.path.abspath(a.directory)).resolve();assert a.directory.startswith('//') and t.is_dir() and base in t.parents and len(a.elements)==300
  for i,elem in enumerate(a.elements,1):
   assert elem.filename==f'Fjord_{i:04d}.png'and(t/elem.filename).is_file()
   n+=1
 else:raise ValueError(a.type)
assert n==300 and tracks=={'01_Pulse.wav','02_Assembly.wav'}
if '--' in sys.argv and 'CONFORM' in sys.argv:
 workspace=Path.cwd()/'stills';assert workspace.exists() and base not in workspace.parents
 r.image_settings.media_type='IMAGE';r.image_settings.file_format='PNG';r.image_settings.color_depth='16';r.image_settings.color_mode='RGB';r.image_settings.compression=15
 for f in (1,150,300):
  s.frame_set(f);r.filepath=str(workspace/f'conform{f:04d}.png');b.ops.render.render(write_still=True);time.sleep(1.95)
 s.frame_set(1);b.ops.sound.mixdown(filepath=str(workspace/'conform.wav'),container='WAV',codec='PCM',format='S24',mixrate=48000,channels='STEREO')
print('FJORD_EDIT picture=300 frames=1-300 audio=2 relative_assets=302 missing=0 fps=30 result=PASS')
