from editor import *
sys.path.insert(0,str(base/'StatsSource'))
import levels,growth,player
def unpack(p):
 raw=(p/'0').read_bytes()
 check(companion(raw)==(p/'1').read_bytes(),'Save header mismatch')
 j,_,m=c.decrypt_save(raw,log=lambda x:None)
 check(m['ok'] and m['header']['slot']==p.parent.name[:8])
 return raw,j
if __name__=='__main__':
 raw,j=unpack(latest(slot))
 for mod in levels,growth,player:
  print(str(mod.read(j)['characters'])[:1400])
names=('jason','lucia')
profiles={x[1]:x[2:4] for x in player.PROFILES}
def slots():
 result=[]
 for folder in slot.parent.glob('SARC00*'):
  try:
   p=latest(folder);f=p/'0';h=c.parse_header(f.read_bytes())
   check(h['checksum_ok'] and h['slot']==folder.name[:8])
   num=int(h['slot'][4:])
   label='Autosave' if num==15 else 'Manual '+str(num+1)
   result.append((f.stat().st_mtime_ns,p,label+'   /   '+h['title'].removeprefix('(Autosave) ')+'   /   '+time.strftime('%d %b  %H:%M:%S',time.localtime(f.stat().st_mtime))))
  except (OSError,ValueError,KeyError):continue
 return sorted(result,reverse=True)
def values(j):
 out={w:{} for w in names}
 for m in (levels,growth,player):
  r=m.read(j)
  check(not r.get('problem'),str(r.get('problem')))
  for x in r['characters']:
   w=x['key'];d=out[w]
   if m==levels:
    for k,v in x['levels'].items():d[k]=v['value']+1
    d['weight']=x['weight']['value']+1
   if m==growth:
    for k,v in x['capacities'].items():d[k]=v['value']
   if m==player:
    d.update(meter=x['meter'],skills=min(x['skills']),profile='Keep',score=x['profile'],tier=x['profileLevel'],armour=x['vest']['armour'],limit=x['vest']['max'])
 return out
def maximum(w,d):
 return dict(d,muscle=levels.CHAR_MAX[w]['muscle']+1,weight=1,cardio=4,focus=4,meter=100,skills=max(60,d['skills']),armour=d['limit'] or d['armour'],**{k:100 for k in growth.CAPACITY})
def modify(j,targets):
 orig=values(j)
 for w,t in targets.items():
  d=orig[w]
  diff={k:v for k,v in t.items() if v!=d[k]}
  if not diff:continue
  a={k:v-1 for k,v in diff.items() if k in ('muscle','weight','cardio','focus')}
  if a:
   check(t['muscle']<levels.CHAR_MAX[w]['muscle']+1 or t['weight']==1,'Top strength requires weight tier 1')
   j=levels.apply(j,{w:a})[0]
  g={k:v for k,v in diff.items() if k in growth.CAPACITY}
  if g:j=growth.apply(j,{w:g})[0]
  opts={}
  if 'profile' in diff:
   opts['profile'],opts['profileLevel']=profiles[t['profile']]
  if 'skills' in diff:
   check(d['skills']<=t['skills']<=99,'Skills can only be raised')
   opts['skills']=t['skills']
  if opts:j=player.apply(j,{w:opts})[0]
  if 'meter' in diff or 'armour' in diff:
   s=player.fl.Save(j)
   if 'meter' in diff:
    check(0<=t['meter']<=100)
    text=s.text(player.CHAR);obj,toks=player._attributes(text,player._sets(text,player._root(text))[w])
    s.set_text(player.CHAR,player.fl.typed_set(text,obj,24,toks[24],str(t['meter']).encode()))
   if 'armour' in diff:
    text=s.text(player.LOOKS)
    part,=[q for q in player._outfits(text)[w]['parts'] if float(text[slice(*q[player.K_MAX])])>0]
    check(0<=t['armour']<=d['limit'])
    l,r=part[player.K_ARMOUR]
    s.set_text(player.LOOKS,text[:l]+b'%.6f'%t['armour']+text[r:])
   j=s.build()
 after=values(j)
 for w in names:
  t=targets.get(w,orig[w])
  for k,v in t.items():
   if k in ('score','tier'):continue
   if k=='profile':
    pair=profiles.get(v,(orig[w]['score'],orig[w]['tier']))
    check(pair==(after[w]['score'],after[w]['tier']),'Profile mismatch')
   else:check(after[w][k]==v,w+' '+k+' did not verify')
 return j
def stage(p,raw,j,target,dest):
 new=modify(j,target)
 check(new!=j,'No changes to save')
 data,ok=c.encrypt_save(new,raw,log=lambda x:None)
 check(ok and data[32:352]==raw[32:352])
 (dest/'0').write_bytes(data);(dest/'1').write_bytes(companion(data))
 for n in ('blobs','manifest'):shutil.copy2(p/n,dest/n)
 check(companion((dest/'0').read_bytes())==(dest/'1').read_bytes())
 check(c.parse_header(data)['checksum_ok'])
def install_stats(p,raw,j,target):
 idle()
 def unchanged():check(latest(p.parent)==p and (p/'0').read_bytes()==raw,'Save changed. Reload first.')
 unchanged()
 import tempfile
 backup=base/'Character backups'/time.strftime('%Y%m%d-%H%M%S')/p.parent.name/p.name
 shutil.copytree(p,backup)
 check((backup/'0').read_bytes()==raw)
 with tempfile.TemporaryDirectory(dir=p.parent,prefix='stats-') as tmp:
  ready=Path(tmp)/'ready';ready.mkdir()
  stage(p,raw,j,target,ready)
  idle();unchanged()
  ready.rename(p.parent/('v'+str(int(p.name[1:])+1)))
