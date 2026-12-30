"""Independently check a complete FJORD delivery. Standard library only."""
from pathlib import Path,PurePosixPath
import csv,hashlib,json,struct,wave,time,zlib
base=Path(__file__).resolve().parents[2]
def expect(result,label):
 if not result:raise ValueError(label)
def csvdata(path):
 with (base/path).open('r',encoding='utf-8-sig',newline='')as source:return list(csv.DictReader(source))
def safe(path):
 p=PurePosixPath(path);f=base/path
 expect(not p.is_absolute()and p.as_posix()==path and '..' not in p.parts and '\\' not in path and ':' not in path and base in f.resolve().parents and not f.is_symlink(),path)
 return f
def signature(f):
 h=hashlib.sha256()
 with f.open('rb')as src:
  for block in iter(lambda:src.read(1048576),b''):h.update(block)
 return h.hexdigest()
def image(f):
 with f.open('rb')as fp:
  expect(fp.read(8)==b'\x89PNG\r\n\x1a\n',f.name)
  h=hashlib.sha256();n=0
  while True:
   length,kind=struct.unpack('>I4s',fp.read(8));expect(length<100000000,f.name);data=fp.read(length)
   expect(zlib.crc32(kind+data)==struct.unpack('>I',fp.read(4))[0],f.name)
   if kind==b'IHDR':expect(struct.unpack('>IIBB',data[:10])==(1920,1080,16,2),f.name)
   elif kind==b'IDAT':h.update(data);n+=1
   elif kind==b'IEND':break
  expect(n>0 and not fp.read(1),f.name)
  return h.digest()
def audit():
 schedule=csvdata('02_assets/Files.csv')
 parts={k['file']:k for k in schedule}
 expect(len(parts)==len(schedule),'duplicate path')
 for n,(path,entry)in enumerate(parts.items()):
  f=safe(path)
  expect(f.stat().st_size==int(entry['bytes'])and signature(f)==entry['sha256'],path)
  if n%10==0:time.sleep(.045)
 manifest=json.loads((base/'manifest.json').read_text())
 expect(len(schedule)==manifest['package_files']-1 and manifest['frame_count']==300,'count')
 expect(manifest['work_index']['sha256']==parts['02_assets/Work.csv']['sha256'],'schedule')
 scope=csvdata('02_assets/Work.csv')
 for item in scope:
  expect(parts[item['file']]==item,item['file'])
 for key,v in manifest['outputs'].items():expect(parts[v['file']]['sha256']==v['sha256'],key)
 frames=csvdata('08_preview/checks/frames.csv')
 expected={f'04_render/S01/Fjord_{n:04d}.png'for n in range(1,301)}
 expect({p for p in parts if p.startswith('04_render/')}==expected and len(frames)==300,'frames')
 rasters=set()
 for n,r in enumerate(frames,1):
  key=f'04_render/S01/Fjord_{n:04d}.png'
  expect(r['filename']==Path(key).name and n==int(r['frame']) and r['sha256']==parts[key]['sha256']and r['bytes']==parts[key]['bytes'],key)
  rasters.add(image(base/key))
  if n%10==0:time.sleep(.045)
 expect(len(rasters)==300,'duplicate raster')
 wavs=[base/k for k in parts if k.endswith('.wav')]
 expect(len(wavs)==2,'wav count')
 for path in wavs:
  with wave.open(str(path),'rb')as f:expect(f.getparams()[:4]==(2,2,48000,480000),path.name)
 print('FJORD_FILES verified=%d schedule_excluded=1 work_items=%d'%(len(schedule),len(scope)))
 print('FJORD_MEDIA PNG=300 RGB16=1920x1080 CRC=PASS distinct=300 PCM16=2x48000Hz_stereo samples_per_channel=480000')
 print('FJORD_MASTER SHA256='+parts['07_output/Fjord_1080p30.mp4']['sha256'])
 print('FJORD_PACKAGE PASS')
if __name__=='__main__':audit()
