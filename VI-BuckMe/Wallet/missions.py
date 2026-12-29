from editor import Path,slot,latest,check,c,struct,companion,read,amounts,edit,idle,base
import tempfile,hashlib,os,time,shutil,datetime,threading,queue
library=base.parent/'Checkpoints'
def digest(data):return hashlib.sha256(data).hexdigest()
def inspect_save(data):
 h=c.parse_header(data)
 check(h['checksum_ok'] and h['stored']==len(data) and h['version']==2 and h['kind']==1 and h['flags']==384 and h['mode']==3 and h['slot'].startswith('SARC00') and h['slot'][6:].isdigit(),'Unsupported story save')
 return h
def capture(p,force=False):
 data=p.read_bytes()
 h=inspect_save(data)
 key=digest(data)
 dst=library/(key+'.asav')
 if not force and not dst.exists() and (library/'Trash'/dst.name).is_file():return library/'Trash'/dst.name
 if dst.exists():
  check(digest(dst.read_bytes())==key,'Archive mismatch')
  return dst
 check(c.save_tag(data[:-32])==data[-32:],'Incomplete save')
 library.mkdir(exist_ok=True)
 with tempfile.NamedTemporaryFile(dir=library,delete=False) as tmp:tmp.write(data)
 os.replace(tmp.name,dst)
 return dst
seen={}
def collect(seed=False):
 paths=list(slot.parent.glob('SARC*/v*/0'))
 if seed:
  paths+=list(slot.parents[3].glob('saves-backup*/saves/*/*/SARC*/v*/0'))
  paths+=list(slot.parents[4].glob('saves/*/*/SARC*/v*/0'))
  for path in (base.parent/'Original',base.parent/'Backup-v11',base.parent/'BuckMe100k-Cash20k',base.parent/'BuckMe-89000',base/'Backups'):
   paths.extend(p for p in path.rglob('0') if p.stat().st_size>50000)
 for p in paths:
  try:
   s=p.stat()
   mark=(s.st_mtime_ns,s.st_size)
   if seen.get(p)!=mark:
    capture(p);seen[p]=mark
  except FileNotFoundError:continue
  except ValueError:
   if p.exists() and p.read_bytes()[:4]==b'ASAV':raise
def describe(p):
 data=p.read_bytes();h=inspect_save(data)
 title=h['title'].removeprefix('(Autosave) ')
 return (title,round(struct.unpack_from('<f',data,344)[0],2),datetime.datetime.fromtimestamp(h['timestamp']).strftime('%Y-%m-%d %H:%M:%S'),'Auto' if h['slot']=='SARC0015' else 'Manual '+str(int(h['slot'][4:])+1),p.stem[:7])
def prepare(src,current,out,maximum):
 data=src.read_bytes()
 h=inspect_save(data)
 check(digest(data)==src.stem and c.save_tag(data[:-32])==data[-32:],'Checkpoint damaged')
 target=(current/'0').read_bytes()
 check(inspect_save(target)['slot']=='SARC0002')
 buf=bytearray(data)
 buf[296:304]=b'SARC0002'
 buf[336:340]=target[336:340]
 buf[348:352]=target[348:352]
 if h['slot']=='SARC0015':
  title=h['title'].removeprefix('(Autosave) ').encode('utf-16-le')
  buf[40:296]=title.ljust(256,b'\0')
 struct.pack_into('<I',buf,352,c.header_checksum(buf))
 buf[-32:]=c.save_tag(bytes(buf[:-32]))
 (out/'0').write_bytes(buf)
 (out/'1').write_bytes(companion(bytes(buf)))
 for n in ['manifest','blobs']:shutil.copy2(current/n,out/n)
 _,_,info=read(out)
 if maximum:
  if not any(x['kind']=='bank' for x in info['items']):return early_cash(out,info)
  bank,_=amounts(info)
  edit(out,out.parent/'maxed', (bank['max'],20000,20000))
  return out.parent/'maxed'
 return out
def restore(src,maximum):
 idle()
 current=latest(slot)
 original=capture(current/'0',force=True)
 with tempfile.TemporaryDirectory(dir=slot,prefix='building-') as scratch:
  folder=Path(scratch)/'ready';folder.mkdir()
  if maximum:(Path(scratch)/'maxed').mkdir()
  ready=prepare(src,current,folder,maximum)
  idle()
  check(latest(slot)==current and digest((current/'0').read_bytes())==original.stem,'The current save changed. Try again.')
  ready.rename(slot/('v'+str(int(current.name[1:])+1)))
if __name__=='__main__':
 collect(True)
 for p in library.glob('*.asav'):print(describe(p))
def early_cash(out,info):
 import funds as f
 raw,j,_=read(out)
 check(c.parse_header(raw)['title']=='Prologue','No supported checking account. Use Restore original.')
 ents,secs,gaps,head,tail=f._load(j)
 ix=f._sec(ents,f.SEC_INV)
 for n in (0,1):
  v=f._inventory(secs[ix],n)
  r,=[i for i,it in enumerate(v['item']) if it==0xed7f9a66 and v['slot'][i]==f.BOX_SLOT]
  kids=f._children(v,r)
  if kids:
   k,=kids
   check(v['item'][k]==f.MONEY_CAT and v['slot'][k]==f.CASH_SLOT)
   secs[ix]=f._set(secs[ix],f._qty_span(secs[ix],n),k,v['qty'][k],20000)
  else:
   secs[ix],idx=f._parent_index(secs[ix],n,v['guid'][r])
   secs[ix],_,_=f._add_row(secs[ix],n,v,idx,f.MONEY_CAT,f.CASH_SLOT,20000)
 st=f._sec(ents,f.SEC_STAT)
 for i,(sid,o,val) in enumerate(zip(info['statIds'],info['statChars'],info['stats'])):
  if o in (1,2) and sid in (265,274):
   secs[st]=f._set(secs[st],f._stat_span(secs[st]),i,val,20000)
 jj=f._rebuild(head,ents,secs,gaps,tail,len(j))
 buf,ok=c.encrypt_save(jj,raw,log=lambda x:None)
 check(ok)
 (out/'0').write_bytes(buf);(out/'1').write_bytes(companion(buf))
 _,j2,after=read(out)
 check(j2==jj and after['statCash']==[20000,20000])
 check(sorted((x['inv'],x['value']) for x in after['items'] if x['kind']=='cash')==[(0,20000),(1,20000)])
 check([x for x in after['items'] if x['kind']!='cash']==[x for x in info['items'] if x['kind']!='cash'])
 return out

