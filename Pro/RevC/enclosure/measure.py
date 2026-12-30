from OCP.STEPControl import STEPControl_Reader
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.TopoDS import TopoDS_Iterator
import sys,json
r=STEPControl_Reader()
r.ReadFile(sys.argv[1])
r.TransferRoots()
s=r.OneShape()
def bb(shape):
 b=Bnd_Box()
 BRepBndLib.AddOptimal_s(shape,b,False,False)
 if b.IsVoid():return [0]*6
 return [round(k,4) for k in (*b.CornerMin().Coord(),*b.CornerMax().Coord())]
def children(s):
 i=TopoDS_Iterator(s)
 while i.More():
  yield i.Value()
  i.Next()
parts=[bb(o) for o in children(s)]
print(bb(s),len(parts))
for i,p in enumerate(parts):
 if p[2]<-1.7 or p[5]>0.3 or i<2:print(i,p)
json.dump(parts,open("bounds.json","w"))
