from pathlib import Path
import re,sys
exec(Path('reference.txt').read_text(encoding='utf-8-sig').split('def run_gui')[0])
money={}
exec(Path('money.txt').read_text(encoding='utf-8-sig'),money)
p=next(Path('Original').glob('*/*/SARC0002*/v9/0'))
raw=p.read_bytes()
j,b,m=decrypt_save(raw,log=lambda x:None)
assert m['ok']
info=money['scan'](j)
print(info['statCash'])
bank=next(it for it in info['items'] if it['kind']=='bank')
assert bank['value']==bank['spendable']==23366
jj,log=money['patch'](j,[dict(bank,stacks=False,newValue=89000)])
print(log)
print(money['scan'](jj)['ledger_last'])

def companion(data):
 h=bytearray(296)
 struct.pack_into('<III',h,0,6,len(data),joaat_signed(data,0))
 h[16:292]=data[32:40]+data[340:344]+data[24:32]+data[40:296]
 x=0
 for a,z in [(16,24),(36,292),(24,28),(28,32),(32,36),(8,12)]:x=joaat_signed(h[a:z],x)
 struct.pack_into('<I',h,12,x)
 return bytes(h)
assert companion(raw)==p.with_name('1').read_bytes()
out,ok=encrypt_save(jj,raw)
assert ok and out[32:352]==raw[32:352]
v=Path('BuckMe-89000')/p.parent.parent.name/'v10'
v.mkdir(parents=True,exist_ok=False)
(v/'0').write_bytes(out)
(v/'1').write_bytes(companion(out))
for n in ['blobs','manifest']:(v/n).write_bytes(p.with_name(n).read_bytes())
assert companion((v/'0').read_bytes())==(v/'1').read_bytes()
j2,_,report=decrypt_save((v/'0').read_bytes())
after=money['scan'](j2)
assert report['ok'] and j2==jj and after['statCash']==info['statCash']
assert after['ledger_last']['balance']==89000
for old,new in zip(info['items'],after['items'],strict=True):
 print(new['kind'],old['value'],new['value'])
 assert (new['value']==new['spendable']==89000 if old['kind']=='bank' else old==new)
print('VERIFIED',v)

