from stats import *
import tempfile
p=slots()[0][1]
raw,j=unpack(p)
v=values(j)
print(p,v)
with tempfile.TemporaryDirectory() as d:
 stage(p,raw,j,{w:dict(maximum(w,v[w]),skills=99) for w in names},Path(d))
 print('verified')

modify(j,{'jason':dict(v['jason'],profile='Hardened',weight=2,cardio=3,meter=76)})
print('manual edits OK')
