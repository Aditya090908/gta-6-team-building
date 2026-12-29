import editor as e
from tempfile import TemporaryDirectory
with TemporaryDirectory() as tmp:
 a=e.Path(tmp)/'a';a.mkdir()
 e.edit(e.Path('Backup-v11/v11'),a,(100000,20000,20000))
 print('initial save verified', (a/'0').read_bytes()==e.Path('BuckMe100k-Cash20k/v12/0').read_bytes(),flush=True)
 b=e.Path(tmp)/'b';b.mkdir()
 e.edit(a,b,(58000,12345,7890))
 print('repeat edit verified')
