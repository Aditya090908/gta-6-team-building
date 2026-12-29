from fleet import *
import hashlib
p=slot/'v32';raw,j=loadsave(p)
check(hashlib.sha256(raw).hexdigest()=='691b8c8f051833c7436a6dd006614211914884dba8e9ec552453bbcd221f9cfb')
src=vault/'v32'/'Edited'
a,b=loadsave(src)
check(a[32:352]==raw[32:352])
r=report(b)
check(r['map']==889 and len(r['vehicles'])==11 and sum(len(v) for v in r['silencers'].values())==18)
print(deploy(p,raw,src))
