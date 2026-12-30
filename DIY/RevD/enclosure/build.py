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
stats=make(script,'MobileRF.glb','--scene','--render','Preview.png','--view','quad','--size','1400','--aa')
make(script,'Enclosure.step','--scene')
assembly={}
layout='units("mm")\n'
for name,dy in [('tray',18),('lid',51),('boot',72)]:
 path=directory/(name+'.stl')
 make(script+'part='+name+'\n',path)
 assembly[name]=tm.load(path)
 transform=(' | rot(180,0,0)' if name in ('lid','boot') else '')+' | align("x","center",0) | align("y","center",0) | align_z0(0)'
 make(script+'part='+name+transform+'\n',path)
 m=tm.load(path)
 assert stats[name]['components']==1 and m.is_volume and abs(m.volume-stats[name]['volume'])<.02 and abs(m.bounds[0][2])<.001
 print(name,m.extents,m.volume)
 layout+=f'{name}={name}'+transform+f' | move(33,{dy},0)\n'
for ext in ['stl','3mf']:make(script+layout,directory/('MobileRF-D.'+ext),'--scene')
def check(a,b,key):
 if np.any(a.bounds[1]<=b.bounds[0]) or np.any(b.bounds[1]<=a.bounds[0]):return
 v=a.intersection(b,engine='manifold').volume
 if abs(v)>1e-5:print(a.intersection(b,engine="manifold").bounds);raise ValueError((key,v))
check(assembly['tray'],assembly['lid'],'lid')
def test(name,x,y,w,d,z,t):
 b=tm.creation.box([w,d,t-z]).apply_translation([x,y,(z+t)/2])
 for key,m in assembly.items():check(m,b,(name,key))
bounds=json.load(open('bounds.json'))
for i,(x,y,z,u,v,t) in enumerate(bounds):
 if i==0 or i>=8 and t>z:test(i,(x+u)/2-2.54,(y+v)/2,u-x,v-y,z,t)
for x in [.34,20.66]:
 test('pin strip',x,13.11,2.6,20.5,-8.6,3.25)
 test('female housing',x,13.11,3.1,20.96,-17,-2.5)
test('J3',24.93,12,5.2,10.3,-2.5,12.64)
test('J4',26,22,7.8,2.7,-2.5,11)
test('ESP',10.5,12.25,18,22.5,12.4,14.6)
test('E07',36,12,28,15,12.4,14.6)
test('USB',10.5,21.8,9.6,7.9,14,17.95)
test('plug',10.5,30,15.2,12,12.4,19.3)
test('SMA',54,12,15,8,9.4,17.6)
test('nut',59,12,17,11.5,7.5,19.35)
test('BOOT switch',7.7,14.72,4.6,3.1,14.24,15.7)
test('BOOT actuator',7.7,14.72,1.7,1.7,15.7,16.35)
for dz in [0,.24,.44,.54]:
 b=assembly['boot'].copy().apply_translation([0,0,-dz])
 for n in ('tray','lid'):check(b,assembly[n],('motion',n,dz))
 for ctr,dims in [([10.5,21.8,16],[9.6,7.9,3.9]),([7.7,14.72,14.97],[4.6,3.1,1.46]),([13.24,14.72,15.32],[4.6,3.1,2.16])]:
  check(b,tm.creation.box(dims).apply_translation(ctr),('motion',ctr,dz))
print('BOOT: 4.06 in 4.70, free gap .24, simulated stroke .30, protrusion 1.05 max')

test('RST',13.24,14.72,1.3,1.3,16.5,23)
print('PASS fit, proxy modules + carrier STEP bounds and plugs')
extra=Path('modules.inc').read_text()
for name,s in [('Assembled',''),('Open','lid=lid | move(0,0,32)\nboot=boot | move(0,0,15)\n')]:
 make(script+extra+s,name+'.glb','--scene','--render',name+'.png','--view','iso','--size','1200','--aa')
make(script+extra,'Mockup.step','--scene')

flip=''.join(f'{n}={n} | rot(0,180,0)\n' for n in ['tray','lid','boot']+[s.split('=')[0] for s in extra.splitlines() if s and s[0].isalpha() and not s.startswith('def ')])
make(script+extra+flip,'Rear.glb','--scene','--render','Rear.png','--view','top','--size','1400','--aa')
