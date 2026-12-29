from fleet import *
p=latest(slot);raw,j=loadsave(p)
a=garage.read(j)
print([(x['label'],x['id'],len(x['garages'])) for x in a['properties'] if x['sold'] and not x['owned'] and not x['experimental']][:12])
print([(x['label'],x['tag']) for x in a['catalogue'] if x['tag']!='garage_unseen' and not x['owned']][:38])
for m in (guns,fog,gungear,consumables):
 a=m.read(j);print(m.__name__,[(k,len(v) if isinstance(v,(list,dict)) else str(v)[:30]) for k,v in a.items()][:28]);print(str(a)[:300])
