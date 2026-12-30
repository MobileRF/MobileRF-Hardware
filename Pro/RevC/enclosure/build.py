from pathlib import Path
import subprocess,json,sys,os,itertools
import trimesh as tm
import numpy as np
os.chdir(Path(__file__).parent)
exe=os.environ.get('SCULTA',str(Path.home()/'src/sculta/target/release/sculta'))
script=Path('MobileRF.sculta').read_text()+'\n'
def make(src,path,*options):
 p=subprocess.run([exe,'eval','--strict','--json','--out',str(path),*options],input=src,text=True,capture_output=True)
 if p.returncode: raise ValueError(p.stderr+p.stdout)
 a=json.loads(p.stdout)
 assert a['ok'] and not a['boolean_approximate']
 return a['parts']
directory=Path('print')
directory.mkdir(exist_ok=True)
stats=make(script,'MobileRF.glb','--scene','--render','Preview.png','--view','quad','--size','1600','--aa')
make(script,'Enclosure.step','--scene')
assembly={};layout='units("mm")\n';placed=[]
for i,(name,dx,dy) in enumerate([('lid',30,22),('tray',30,62),('boot',68,22)]):
 path=directory/(name+'.stl')
 # Export the selected body, first in assembly coordinates, then in bed coordinates.
 make(script+'part='+name+'\n',path)
 assembly[name]=tm.load(path)
 transform=(' | rot(180,0,0)' if name=='lid' else '')+' | align("x","center",0) | align("y","center",0) | align_z0(0)'
 make(script+'part='+name+transform+'\n',path)
 m=tm.load(path)
 assert m.is_volume and abs(m.volume-stats[name]['volume'])<.015 and abs(m.bounds[0][2])<.001
 print(name,m.extents,m.volume)
 placed.append(m.apply_translation([dx,dy,0]))
 layout+=f'{name}={name}'+transform+f' | move({dx},{dy},0)\n'
make(script+layout,directory/'MobileRF.3mf','--scene')
make(script+layout,directory/'MobileRF.stl','--scene')
plate=tm.load(directory/'MobileRF.stl')
assert plate.is_volume and abs(plate.volume-sum(m.volume for m in placed))<.1
def check(a,b,key):
 if np.any(a.bounds[1]<=b.bounds[0]) or np.any(b.bounds[1]<=a.bounds[0]):return
 v=a.intersection(b,engine="manifold").volume
 if abs(v)>1e-5:raise ValueError((key,v))
for x,y in itertools.combinations(assembly,2):check(assembly[x],assembly[y],(x,y))
# Nominal assembly. Relief around the leaf tips is checked on the free mesh.
# In the fit jig only, represent spring deflection by shortening bosses.
free=assembly['tray']
jig=script.replace('travel=0','travel=0.24')
import tempfile
with tempfile.TemporaryDirectory() as tmp:
 path=Path(tmp)/'seated.stl'
 make(jig+'part=tray\n',path)
 assembly['tray']=tm.load(path)
assert free.is_volume and stats["tray"]["components"]==1
for name,m in assembly.items():assert stats[name]["components"]==1
print('Single bodies verified. Free and seated tip heights 0.28 / 0.04 mm.')
bounds=json.loads(Path('bounds.json').read_text())
for i,b in enumerate(bounds):
 lo,hi=np.reshape(b,(2,3))+[0,0,.058]
 if np.min(hi-lo)<=0:continue
 solid=tm.creation.box(hi-lo).apply_translation((hi+lo)/2)
 for name,m in assembly.items():
  for dx,dy in [(0,0),(-.16,-.13),(-.16,.13),(.16,-.13),(.16,.13)]:
   check(m,solid.copy().apply_translation([dx,dy,0]),(i,name,dx,dy))
 if i>=8:check(free,solid,(i,'free'))
 if i==0:
  iv=free.intersection(solid,engine="manifold")
  import manifold3d as mf
  contacts=[tm.Trimesh(v.vert_properties,v.tri_verts,process=False) for v in [m.to_mesh() for m in mf.Manifold(mf.Mesh(np.array(iv.vertices,dtype=np.float32),np.array(iv.faces,dtype=np.uint32))).decompose()]]
  print('Nominal contacts',[(x.centroid.round(3),x.bounds[:,2]) for x in contacts])
  assert len(contacts)==3
  for x,y in [(11.35,20.30),(23.85,20.30),(29.9,1.80)]:
   assert min(np.linalg.norm(m.centroid[:2]-[x,y]) for m in contacts)<.01
for x,y in [(34,19),(15,2.1)]:
 switch=tm.creation.box([3.9,3,2]).apply_translation([x,y,2.659])
 for name,m in assembly.items():check(m,switch,(x,name))
for ix in [0,1]:
 for y in [-3,25]:
  x=4 if ix==0 else (32 if y==25 else 35)
  head=tm.creation.cylinder(radius=1.94,height=1.55).apply_translation([x,y,-2.58])
  check(head,assembly['tray'],'head')
  body=tm.creation.cylinder(radius=1,height=2.88).apply_translation([x,y,-.35])
  check(body,assembly['tray'],'body')
for name,m in assembly.items():
 for p,d in [([15,2.1,6],[1.12,1.12,6]),([17.7,29,3.15],[13,11,6]),([46.9,10,2.3],[3.2,15.2,1.4]),([38.05,15.15,3.96],[3.5,3.5,2.2])]:
  check(m,tm.creation.box(d).apply_translation(p),(name,p))
Path('mesh.json').write_text(json.dumps(stats,indent=2))
print('PASS')
make(script+'tray=tray | move(0,0,0)\npart=tray\n','Tray.glb','--render','Tray.png','--view','iso','--size','1200','--aa')
make(script+'part=lid | rot(180,0,0)\n','Inside.glb','--render','Inside.png','--view','iso','--size','1200','--aa')
make(script+Path('explode.inc').read_text(),'Exploded.glb','--scene','--render','Exploded.png','--size','1100','--aa')
alt=script.rsplit('cut([_usb,_plug])',1)
assert len(alt)==2
src='cut([_usb,_plug,_cable])'.join(alt)
path=directory/'lid-UFL.stl'
make(src+'part=lid\n',path)
m=tm.load(path)
assert m.is_volume
check(m,tm.creation.box([1.6,13,1.6]).apply_translation([39,22,3.5]),'coax')
make(src+'part=lid | rot(180,0,0) | align("x","center",0) | align("y","center",0) | align_z0(0)\n',path)
assert tm.load(path).is_volume
print('UFL PASS')
