from missions import *
for key in ('63865','de455','ded58','75a21','73549'):
 try:
  with tempfile.TemporaryDirectory() as td:
   d=Path(td);(d/'ready').mkdir();(d/'maxed').mkdir()
   p=next(library.glob(key+'*.asav'))
   q=prepare(p,latest(slot),d/'ready',True)
   _,_,info=read(q)
   print(describe(p),amounts(info))
 except Exception:
  import traceback;traceback.print_exc()
