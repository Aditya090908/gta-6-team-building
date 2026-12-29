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

bank=next(it for it in info['items'] if it['kind']=='bank')
assert bank['value']==0 and bank['max']==100000 and info['statCash']==[0,0]
jb,log=patch(j,[dict(bank,stacks=False,newValue=100000)])
print(log)
ents,secs,gaps,head,tail=_load(jb)
ix=_sec(ents,SEC_INV)
for n in (0,1):
 v=_inventory(secs[ix],n)
 r,=[i for i,it in enumerate(v['item']) if it==0xed7f9a66 and v['slot'][i]==BOX_SLOT]
 assert not _children(v,r) and not item_over(v['items_n'],1,who=_who(n))
 secs[ix],idx=_parent_index(secs[ix],n,v['guid'][r])
 secs[ix],row,g=_add_row(secs[ix],n,v,idx,MONEY_CAT,CASH_SLOT,20000)
 assert _children(_inventory(secs[ix],n),r)==[row]
st=_sec(ents,SEC_STAT)
temp=scan(jb)
targets={265:20000,262:100000,274:120000}
for i,(sid,o,val) in enumerate(zip(temp['statIds'],temp['statChars'],temp['stats'])):
 if o in (1,2) and sid in targets:
  secs[st]=_set(secs[st],_stat_span(secs[st]),i,val,targets[sid])
jj=_rebuild(head,ents,secs,gaps,tail,len(jb))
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
v=Path('BuckMe100k-Cash20k')/'v12'
v.mkdir(parents=True,exist_ok=False)
(v/'0').write_bytes(out)
(v/'1').write_bytes(companion(out))
for n in ['blobs','manifest']:(v/n).write_bytes(p.with_name(n).read_bytes())
assert companion((v/'0').read_bytes())==(v/'1').read_bytes()
j2,_,report=decrypt_save((v/'0').read_bytes())
after=money['scan'](j2)

assert report['ok'] and j2==jj and after['statCash']==[20000,20000]
assert after['ledger_last']['balance']==100000
print(after['items'],after['statCash'],after['ledger_last'])
assert sorted((x['inv'],x['value']) for x in after['items'] if x['kind']=='cash')==[(0,20000),(1,20000)]
assert [x['spendable'] for x in after['items'] if x['kind']=='bank']==[100000]
assert [x for x in after['items'] if x['kind'] not in ('cash','bank')]==[x for x in info['items'] if x['kind']!='bank']
for sid,o,val in zip(after['statIds'],after['statChars'],after['stats']):
 if o in (1,2) and sid in targets:assert val==targets[sid]
print('VERIFIED',v)
