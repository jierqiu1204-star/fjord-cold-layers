"""Media conform for FJORD. Run with Python 3.10+ and a build of FFmpeg with libx264 and AAC."""
from pathlib import Path
import argparse,subprocess as sp,tempfile,wave,sys,array
def merge(source,dest):
 def read(p):
  with wave.open(str(p),'rb')as f:
   assert (f.getframerate(),f.getnchannels(),f.getsampwidth(),f.getnframes())==(48000,2,2,480000)
   samples=array.array('h',f.readframes(f.getnframes()))
   if sys.byteorder!='little':samples.byteswap()
   return samples
 a=read(source/'01_Pulse.wav');b=read(source/'02_Assembly.wav')
 out=array.array('h',(x+y for x,y in zip(a,b)))
 if sys.byteorder!='little':out.byteswap()
 with wave.open(str(dest),'wb')as f:
  f.setframerate(48000);f.setnchannels(2);f.setsampwidth(2);f.writeframes(out.tobytes())
def command(root,encoder,wav,dest,preview=False):
 assert all((root/'04_render/S01'/f'Fjord_{i:04d}.png').is_file()for i in range(1,301))
 dims='1280:720:' if preview else ''
 vf='scale='+dims+'out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p'
 return [encoder,'-hide_banner','-nostdin','-loglevel','error','-n','-xerror','-threads','1','-filter_threads','1','-filter_complex_threads','1',
 '-framerate','30','-start_number','1','-i',str(root/'04_render/S01/Fjord_%04d.png'),'-i',str(wav),'-map','0:v:0','-map','1:a:0','-vf',vf,
 '-c:v','libx264','-profile:v','high','-pix_fmt','yuv420p','-threads','1','-preset','veryfast'if preview else 'slow','-g','30','-video_track_timescale','30000',
 '-colorspace','bt709','-color_primaries','bt709','-color_trc','iec61966-2-1','-movflags','+faststart','-crf','20' if preview else '13',
 '-maxrate','3850k' if preview else '60M','-bufsize','7400k'if preview else '120M','-c:a','aac','-b:a','160k'if preview else '256k','-ar','48000','-ac','2','-t','10',str(dest)]
if __name__=='__main__':
 parser=argparse.ArgumentParser()
 parser.add_argument('--ffmpeg',default='ffmpeg')
 parser.add_argument('--preview',action='store_true')
 parser.add_argument('--output',type=Path,default=Path('Fjord_check.mp4'))
 args=parser.parse_args()
 root=Path(__file__).resolve().parents[1]
 with tempfile.TemporaryDirectory()as folder:
  audio=Path(folder)/'mix.wav'
  merge(root/'06_audio',audio)
  sp.run(command(root,args.ffmpeg,audio,args.output,args.preview),check=True)
 print('FJORD_EXPORT frames=300 fps=30 seconds=10 audio=stereo@48000')
