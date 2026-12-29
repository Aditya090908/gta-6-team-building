from fleet import *
p=latest(slot);raw,j=loadsave(p)
print(p)
print('properties',len(properties(garage.read(j))))
new=process(j,cars=preset,quiet=True,reveal=True)
print(report(new))
dest=base.parent/'Garage upgrade'/p.name
shutil.copytree(p,dest/'Original')
writecopy(p,raw,j,new,dest/'Edited')
print('verified')
