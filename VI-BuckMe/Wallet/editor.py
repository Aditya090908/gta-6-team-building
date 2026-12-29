from pathlib import Path
import os,sys,shutil,subprocess,struct,time,threading,queue,tempfile
import codec as c, funds as f
from header import companion
base=Path(__file__).resolve().parent
slot=Path(os.environ['APPDATA'])/'app.skuza.vodka/data/7952987A/7952987A/saves/0009000000000001/00000000-0000-0000-0000-00007952987a/SARC0002~f3a9b2e1a0576930'
backups=base/'Backups'
def check(ok,msg='Save verification failed'):
 if not ok: raise ValueError(msg)
def latest(folder):
 return max((p for p in folder.iterdir() if p.name.startswith('v') and p.name[1:].isdigit() and p.is_dir()),key=lambda p:int(p.name[1:]))
def read(p):
 raw=(p/'0').read_bytes()
 check(raw[296:304]==b'SARC0002' and companion(raw)==(p/'1').read_bytes(),'Unexpected slot or mismatched header')
 j,_,m=c.decrypt_save(raw,log=lambda x:None)
 check(m['ok'])
 return raw,j,f.scan(j)
def amounts(i):
 bank,=[x for x in i['items'] if x['kind']=='bank']
 check(bank['value']==bank['spendable'] and not i['pending_qty'].get(0),'Unsupported bank or pending deposit')
 cash=[0,0]
 for x in i['items']:
  if x['kind']=='cash':cash[x['inv']]+=x['value']
 return bank,cash
def edit(p,folder,target):
 raw,j,info=read(p)
 bank,cash=amounts(info)
 total,jason,lucia=target
 want=[lucia,jason]
 check(0<=total<=bank['max'] and all(0<=v<=20000 for v in want),'Amount exceeds the save limit')
 changes=[dict(bank,stacks=False,newValue=total)]
 for it in info['items']:
  if it['kind']=='cash':changes.append(dict(it,newValue=want[it['inv']]))
 jb,_=f.patch(j,changes)
 ents,secs,gaps,head,tail=f._load(jb)
 ix=f._sec(ents,f.SEC_INV)
 for n in (0,1):
  if not want[n] or any(it['kind']=='cash' and it['inv']==n for it in info['items']):continue
  v=f._inventory(secs[ix],n)
  r,=[i for i,it in enumerate(v['item']) if it==0xed7f9a66 and v['slot'][i]==f.BOX_SLOT]
  check(not f._children(v,r) and not f.item_over(v['items_n'],1,who=f._who(n)))
  secs[ix],idx=f._parent_index(secs[ix],n,v['guid'][r])
  secs[ix],row,g=f._add_row(secs[ix],n,v,idx,f.MONEY_CAT,f.CASH_SLOT,want[n])
  check(f._children(f._inventory(secs[ix],n),r)==[row])
 st=f._sec(ents,f.SEC_STAT)
 temp=f.scan(jb)
 for i,(sid,o,val) in enumerate(zip(temp['statIds'],temp['statChars'],temp['stats'])):
  if o in (1,2):
   targets={265:want[o-1],262:total,274:total+want[o-1]}
   if sid in targets:secs[st]=f._set(secs[st],f._stat_span(secs[st]),i,val,targets[sid])
 jj=f._rebuild(head,ents,secs,gaps,tail,len(jb))
 out,ok=c.encrypt_save(jj,raw,log=lambda x:None)
 check(ok and out[32:352]==raw[32:352])
 (folder/'0').write_bytes(out)
 (folder/'1').write_bytes(companion(out))
 for n in ['blobs','manifest']:shutil.copy2(p/n,folder/n)
 _,j2,after=read(folder)
 b2,c2=amounts(after)
 check(j2==jj and b2['value']==total and c2==want and after['statCash']==want)
 check(after['ledger_last']['balance']==total)
 other=lambda a:[x for x in a['items'] if x['kind'] not in ('cash','bank')]
 check(other(info)==other(after))
def idle():
 tasks=subprocess.check_output([os.environ['SystemRoot']+r'\System32\tasklist.exe','/FO','CSV','/NH'],creationflags=subprocess.CREATE_NO_WINDOW).lower()
 check(not any(b'"'+x+b'.exe"' in tasks for x in (b'vodka',b'game_scarlett_master')),'Close the game first, then try again.')
def install(p,raw,target):
 idle()
 check(latest(slot)==p and (p/'0').read_bytes()==raw,'Save changed. Reload first.')
 dest=backups/time.strftime('%Y%m%d-%H%M%S')/p.name
 shutil.copytree(p,dest)
 check((dest/'0').read_bytes()==raw)
 stage=Path(tempfile.mkdtemp(prefix='wallet-',dir=slot))
 try:
  edit(dest,stage,target)
  idle()
  check(latest(slot)==p and (p/'0').read_bytes()==raw,'Save changed. Reload first.')
  stage.rename(slot/('v'+str(int(p.name[1:])+1)))
 except Exception:
  for name in ('0','1','manifest','blobs'):(stage/name).unlink(missing_ok=True)
  stage.rmdir()
  raise
