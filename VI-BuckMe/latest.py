from pathlib import Path
import re,sys
exec(Path('reference.txt').read_text(encoding='utf-8-sig').split('def run_gui')[0])
money={}
exec(Path('money.txt').read_text(encoding='utf-8-sig'),money)
p=Path('Backup-v11/v11/0')
raw=p.read_bytes()
j,b,m=decrypt_save(raw,log=lambda x:None)
assert m['ok']
info=money['scan'](j)
print(info['statCash'],info['items'],info['ledger_last'])
globals().update(money)
ents,secs,gaps,head,tail=_load(j)
ix=_sec(ents,SEC_INV)
print(item_counts(j))
for n in range(2):
 v=_inventory(secs[ix],n)
 for r,it in enumerate(v['item']):
  if v['slot'][r]==BOX_SLOT or it==joaat('wallet'):
   parent=v['parents'][v['parent'][r]]
   print(n,r,hex(it),hex(v['slot'][r]),hex(v['item'][v['guid'].index(parent)]) if parent in v['guid'] else '-',_children(v,r))
print('wallet',hex(joaat('wallet')))
print([(sid,o,val) for sid,o,val in zip(info['statIds'],info['statChars'],info['stats']) if sid in info['statBases'].values()])
for path in Path('Original').glob('*/*/SARC0001*/v*/0'):
 old=decrypt_save(path.read_bytes(),log=lambda x:None)[0]
 e,s,*_=_load(old)
 for n in range(2):
  v=_inventory(s[_sec(e,SEC_INV)],n)
  for i,it in enumerate(v['item']):
   if it==MONEY_CAT:print(n,hex(v['slot'][i]),v['qty'][i],hex(v['item'][v['guid'].index(v['parents'][v['parent'][i]])]))
