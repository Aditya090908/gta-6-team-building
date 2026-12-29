from missions import *
with tempfile.TemporaryDirectory() as td:
 d=Path(td);(d/'ready').mkdir()
 p=next(library.glob('ded58*.asav'))
 q=prepare(p,latest(slot),d/'ready',True)
 print(read(q)[2]['items'])
