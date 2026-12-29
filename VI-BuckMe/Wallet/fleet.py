from editor import *
sys.path.insert(0,str(base/'GarageSrc'))
sys.modules['money']=f
import garage,guns,fog,gungear,consumables
def loadsave(p):
 raw=(p/'0').read_bytes()
 check(companion(raw)==(p/'1').read_bytes())
 j,_,m=c.decrypt_save(raw,log=lambda x:None)
 check(m['ok'])
 return raw,j
if __name__=='__main__':
 p=latest(slot)
 raw,j=loadsave(p)
 for m in [garage,guns,fog,gungear,consumables]:
  a=m.read(j)
  print(m.__name__,[(k,len(v) if isinstance(v,(list,dict)) else str(v)[:40]) for k,v in a.items()][:45])
import items
def suppress(j):
 parts={}
 for h,m in items.ITEMS.items():
  if m.get('k')=='attachment' and 'suppress' in str(m).lower():
   for gun in m.get('g',[]):parts.setdefault(gun,[]).append(m)
 jobs=[];add=[]
 for who in items.read(j)['characters']:
  w=who['key']
  for g,x in who['guns'].items():
   if not x['base'] or g not in parts:continue
   opts=[m for m in parts[g] if w[0].upper() in m['c']]
   if not opts:continue
   opt=min(opts,key=lambda m:(m['id'] not in x['parts'],'edited' in m.get('tg',[]),m['id']))
   if opt['id'] not in x['parts']:add.append(dict(owner=w,gun=g,item=opt['id']))
 if add:j=items.apply(j,{'add':add})[0]
 for w,rec in gungear.read(j).items():
  for key,g in rec['guns'].items():
   for kit in g['kits']:
    candidates=[x for x in kit['parts'] if 'suppress' in x['name'].lower() or any(x['item']==i['id'] for i in parts.get(g['weapon'],[]))]
    if not candidates or any(x['equipped'] for x in candidates):continue
    jobs.append(dict(owner=w,gun=key,item=candidates[0]['item'],kit=kit['item']))
 if jobs:j=gungear.apply(j,{'use':jobs})[0]
 return j
def silencers(j):
 return {who:[(k,kit['equipped'],p['name']) for k,g in rec['guns'].items() for kit in g['kits'] for p in kit['parts'] if p['equipped'] and 'suppress' in (p['name']+str(items.ITEMS.get(int(p['item'],16),{}))).lower()] for who,rec in gungear.read(j).items()}
def fit(j):
 new=suppress(j);uses=[]
 for w,gg in gungear.read(new).items():
  for k,g in gg['guns'].items():
   good=[kit for kit in g['kits'] if any(p['equipped'] and 'suppress' in (p['name']+str(items.ITEMS.get(int(p['item'],16),{}))).lower() for p in kit['parts'])]
   if good and not any(kit['equipped'] for kit in good):
    uses.append(dict(owner=w,gun=k,item=good[0]['item']))
 if uses:new=gungear.apply(new,{'use':uses})[0]
 return new
def spaces(a):
 return [x for x in a['spots'] if x['free'] and not x['experimental'] and not x['ambient'] and not x['notInGame']]
def properties(a):
 return [x for x in a['properties'] if x['sold'] and not x['owned'] and not x['experimental'] and x['inGame'] and x['kind']=='garage']
def expand(j,cars,owner=None):
 a=garage.read(j); free=spaces(a)
 need=max(0,len(cars)-len(free))
 props=properties(a)[:need]
 check(len(props)==need,'Insufficient standard garage space. Select fewer vehicles.')
 check(len(a['vehicles'])+len(cars)<=a['maxVehicles'],'Vehicle limit reached')
 spots=[x['id'] for x in free]+[x['id']+':0' for x in props]
 req={'add':[],'experimental':True}
 if props:req['properties']={'give':[x['id'] for x in props],'ledger':False}
 for car,spot in zip(cars,spots):
  model=next(x for x in a['catalogue'] if x['model']==car)
  check(supported(model),'Unsupported vehicle. Use the live spawner.')
  row=dict(model=car,spot=spot,record='auto')
  if owner:row['owner']=owner
  req['add'].append(row)
 new,log=garage.apply(j,req)
 old={x['guid']:x['model'] for x in a['vehicles']}
 got=garage.read(new)['vehicles']
 check(all((x['guid'],x['model']) in old.items() for x in got if x['guid'] in old))
 check(set(old)<={x['guid'] for x in got})
 extra=[x for x in got if x['guid'] not in old]
 check(sorted(x['model'] for x in extra)==sorted(cars) and all(x['where']=='garage' and x['owner']==owner and not x['tagged'] for x in extra),'Vehicle ownership or tag mismatch')
 return new
def supported(x):
 return x['tag']=='garage_seen' and not any(x[k] for k in ('crashWarn','crashWarnCall','noRecord','special','editionMissing','editionCar'))
def process(j,cars=(),owner=None,weapons=None,quiet=False,reveal=False):
 new=j
 if cars:new=expand(new,cars,owner)
 if weapons:new=guns.apply(new,weapons)[0]
 if quiet:new=fit(new)
 if reveal:
  new=fog.apply(new,'known')[0]
  check(fog.read(new)['missing']==0)
 for w,r in gungear.read(j).items():
  check(set(r['guns'])<=set(gungear.read(new)[w]['guns']),'Existing weapon missing')
 check(f.scan(j)['items']==f.scan(new)['items'],'Money changed unexpectedly')
 return new
def writecopy(p,raw,j,new,folder):
 check(j!=new,'Already applied or no compatible additions')
 check(len(new)<2080000,'Save would exceed autosave limit')
 buf,ok=c.encrypt_save(new,raw,log=lambda x:None)
 check(ok and buf[32:352]==raw[32:352])
 folder.mkdir(parents=True,exist_ok=False)
 for name in ('blobs','manifest'):shutil.copy2(p/name,folder/name)
 (folder/'0').write_bytes(buf);(folder/'1').write_bytes(companion(buf))
 check(loadsave(folder)[1]==new,'Saved copy failed validation')
def report(j):
 a=garage.read(j)
 return dict(vehicles=[(x['label'],x['owner'],x['where'],x.get('property'),x['tagged']) for x in a['vehicles']],free=len(spaces(a)),supported=sum(supported(x) for x in a['catalogue']),silencers=silencers(j),map=fog.read(j)['regions'])
preset=['440851d8','bb78956a','1044926f']
vault=base.parent/'Garage upgrade'
def deploy(p,raw,source):
 import tempfile
 idle()
 def guard():
  check(latest(slot)==p and (p/'0').read_bytes()==raw,'Manual slot 3 changed. Reload first.')
 guard()
 before=loadsave(source)
 check(before[0][296:304]==b'SARC0002')
 dest=slot/('v'+str(int(p.name[1:])+1))
 backup=vault/p.name/'Original'
 if not backup.exists():shutil.copytree(p,backup)
 for n in ('0','1','manifest','blobs'):check((p/n).read_bytes()==(backup/n).read_bytes(),'Backup mismatch')
 with tempfile.TemporaryDirectory(dir=slot,prefix='fleet-') as tmp:
  work=Path(tmp)/'ready';work.mkdir()
  for n in ('0','1','manifest','blobs'):shutil.copy2(source/n,work/n)
  check(loadsave(work)==before)
  idle();guard()
  work.rename(dest)
 check(loadsave(dest)==before)
 return dest
def update(p,raw,j,options):
 idle()
 new=process(j,**options)
 import tempfile
 with tempfile.TemporaryDirectory(dir=vault) as td:
  work=Path(td)/'edited'
  writecopy(p,raw,j,new,work)
  return deploy(p,raw,work)
