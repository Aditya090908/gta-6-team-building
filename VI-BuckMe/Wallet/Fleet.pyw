from fleet import *
import tkinter as tk
from tkinter import ttk,messagebox
import hashlib
root=tk.Tk();root.title('VI   /   Garage & gear');root.geometry('936x648');root.minsize(795,525)
bg='#101a21';text='#edf5f8';mint='#76e4bd';dim='#b6c9d3';panel='#213541'
root.config(bg=bg,padx=20,pady=14)
s=ttk.Style();s.theme_use('clam')
s.configure('TNotebook',background=bg,borderwidth=0)
s.configure('TNotebook.Tab',background=panel,foreground=text,padding=(14,7),font=('Segoe UI',10))
s.map('TNotebook.Tab',background=[('selected',mint)],foreground=[('selected',bg)])
s.configure('Treeview',background='#192934',fieldbackground='#192934',foreground=text,rowheight=28,borderwidth=0,font=('Segoe UI',10))
s.configure('Treeview.Heading',background=panel,foreground=text,font=('Segoe UI',10,'bold'),relief='flat')
s.map('Treeview',background=[('selected','#236f60')],foreground=[('selected','white')])
def bar(p,side='top'):
 a=tk.Frame(p,bg=bg);a.pack(side=side,fill='x',pady=5);return a
def lbl(p,t,sz=10,c=dim,side='left'):
 a=tk.Label(p,text=t,bg=bg,fg=c,font=('Segoe UI',sz),anchor='w',justify='left');a.pack(side=side,padx=4);return a
def btn(p,t,fn,hot=False,side='left'):
 a=tk.Button(p,text=t,command=fn,font=('Segoe UI',10,'bold'),relief='flat',bg=mint if hot else panel,fg=bg if hot else text,padx=11,pady=5,cursor='hand2');a.pack(side=side,padx=3);return a
def option(p,t):
 v=tk.BooleanVar()
 tk.Checkbutton(p,text=t,variable=v,bg=bg,fg=text,activebackground=bg,activeforeground=mint,selectcolor=panel,font=('Segoe UI',10)).pack(side='left',padx=6)
 return v
def table(p,cols,widths,mode='extended'):
 area=tk.Frame(p,bg=bg);area.pack(fill='both',expand=True,pady=4)
 t=ttk.Treeview(area,columns=cols,show='headings',selectmode=mode)
 for k,w in zip(cols,widths):t.heading(k,text=k,anchor='w');t.column(k,width=w,minwidth=50)
 scroll=ttk.Scrollbar(area,command=t.yview);t.config(yscrollcommand=scroll.set);scroll.pack(side='right',fill='y');t.pack(fill='both',expand=True)
 return t
top=bar(root);lbl(top,'Garage & gear',19,mint);mission=lbl(top,'Manual slot 3');btn(top,'Reload',lambda:run(),'','right')
bottom=bar(root,'bottom');status=lbl(bottom,'Reading save…',10,mint);btn(bottom,'Review & save',lambda:save(),True,'right')
opts=bar(root,'bottom');quiet=option(opts,'Fit compatible suppressors');reveal=option(opts,'Reveal map + mark regions visited')
btn(opts,'Clear picks',lambda:clear(),side='right')
tabs=ttk.Notebook(root);tabs.pack(fill='both',expand=True)
def tab(t):
 z=tk.Frame(tabs,bg=bg);tabs.add(z,text=t);return z
home=tab('My garage');cars=tab('Add cars');arms=tab('Weapons');live=tab('Live mods  •  F4');undo=tab('Backups')
info=lbl(bar(home),'')
my=table(home,['Vehicle','Stored at','Owner','State'],[230,285,120,100])
state={};queue1=queue.Queue();busy=False;lists=[]
def picker(p,title,cols,widths):
 a=bar(p);lbl(a,title);v=tk.StringVar();tk.Entry(a,textvariable=v,width=22,font=('Segoe UI',10)).pack(side='left')
 chosen=lbl(a,'0 picked',10,mint,'right')
 t=table(p,cols,widths)
 rec={'rows':{},'picked':set(),'tree':t,'q':v}
 def render(*_):
  t.delete(*t.get_children())
  for key,row in rec['rows'].items():
   if v.get().casefold() in ' '.join(row).casefold():t.insert('','end',iid=key,values=row)
  t.selection_set([k for k in rec['picked'] if t.exists(k)])
 def sync(*_):
  rec['picked'].difference_update(t.get_children());rec['picked'].update(t.selection())
  chosen.config(text=f"{len(rec['picked'])} picked")
 t.bind('<<TreeviewSelect>>',sync);v.trace_add('write',render)
 rec.update(render=render,sync=sync);lists.append(rec);return rec
cbar=bar(cars);lbl(cbar,'Register to')
owner=ttk.Combobox(cbar,values=['Shared','Jason','Lucia'],state='readonly',width=12);owner.current(0);owner.pack(side='left')
room=lbl(cbar,'')
lbl(bar(cars),'Ctrl or Shift selects several. New standard garages are added when needed. Use F4 for spawn-only models.')
cp=picker(cars,'Find vehicle',['Model','Class','Availability','Evidence'],[220,160,150,235])
lbl(bar(arms),'Choose separately for each character. New guns go to the trunk. Experimental additions may fail in game.')
wp=picker(arms,'Find weapon',['Character','Weapon','Type','Action'],[115,290,180,150])
lbl(bar(undo),'Restore an earlier manual slot 3 as a new version. Your current version is backed up first.')
btn(bar(undo),'Restore selected backup',lambda:rollback())
bt=table(undo,['Version','Mission','Original time'],[130,300,200],'browse')
def line(t,desc):
 lbl(bar(live),t,12,mint);lbl(bar(live),desc)
line('Kerosene  0.13.1 alpha    /    Story Mode','Launch through Vodka. Press F4 or RB + D-pad left when in control. Use arrows, Enter and Backspace.')
line('Player','God Mode, regeneration, armour, Focus, training locks and wanted level. Some features are experimental.')
line('Vehicles and weapons','Spawn models, customise vehicles, add weapons and tune attachments. Spawned vehicles may not persist.')
line('Settings  /  Key Bindings','Bind actions to keys or controller buttons. Remember Options can reapply switches next session.')
line('Offline edits','Close the game before using Review & save. Load manual slot 3 after saving. F4 controls live changes.')
btn(bar(live),'Open official instructions',lambda:os.startfile(base.parent/'Kerosene-0.13.1'/'INSTALL.txt'))
def clear():
 for q in lists:q['picked'].clear();q['q'].set('');q['sync']()
 quiet.set(False);reveal.set(False);owner.current(0)
def worker(args,backup):
 try:
  if args:update(state['p'],state['raw'],state['j'],args)
  elif backup:deploy(state['p'],state['raw'],backup)
  p=latest(slot);raw,j=loadsave(p)
  queue1.put(dict(p=p,raw=raw,j=j,a=garage.read(j),guns=guns.read(j),fog=fog.read(j),supp=silencers(j)))
 except Exception as e:queue1.put(str(e) or type(e).__name__)
def run(args=None,backup=None):
 global busy
 if busy:return
 busy=True;status.config(text='Verifying save…',fg=mint)
 threading.Thread(target=worker,args=(args,backup),daemon=True).start()
 root.after(150,lambda:poll(bool(args or backup)))
def poll(saved):
 global busy
 if queue1.empty():root.after(150,lambda:poll(saved));return
 r=queue1.get();busy=False
 if isinstance(r,str):
  status.config(text='Could not finish. Check selection and reload.',fg='#ffc18b');messagebox.showerror('Save unchanged or reload needed',r);return
 state.update(r);a=r['a'];m=r['fog'];p=r['p']
 mission.config(text=f"Manual 3    /    {c.parse_header(r['raw'])['title']}    /    {p.name}")
 info.config(text=f"{len(a['vehicles'])} vehicles     •     Map {m['regions']} / {m['known']}     •     Active suppressors   "+'   '.join(w.title()+' '+str(sum(x[1] for x in z)) for w,z in r['supp'].items()))
 places={x['id']:x['label'] for x in a['properties']}
 my.delete(*my.get_children())
 for x in a['vehicles']:my.insert('','end',values=(x['label'],places.get(x['property'],(x['storage'] or x['where']).title()),(x['owner'] or 'Shared').title(),'Tagged' if x['tagged'] else 'Untagged'))
 room.config(text=f"{len(spaces(a))} free spots   •   {len(properties(a))} garages available to add")
 cp['rows']={x['model']:(x['label'],x['class'],'Owned' if x['owned'] else 'Add' if supported(x) else 'F4 only','Experimental' if x['reason'] else 'Catalogued') for x in sorted(a['catalogue'],key=lambda x:x['label'])}
 wp['rows']={}
 for ch in r['guns']['characters']:
  for group in ('owned','experimentalOwned','offered','experimental'):
   for x in ch[group]:
    wp['rows'][ch['key']+'-'+group+'-'+x['id']]=(ch['name'],x['label'],x['type'].replace('_',' '),dict(owned='Owned',experimentalOwned='Owned',offered='Add',experimental='Experimental')[group])
 clear();bt.delete(*bt.get_children())
 for path in sorted(vault.glob('v*/Original/0'),key=lambda x:x.stat().st_mtime,reverse=True):
  bt.insert('','end',iid=path.parent.parent.name,values=(path.parent.parent.name,c.parse_header(path.read_bytes())['title'],time.strftime('%d %b %Y  %H:%M:%S',time.localtime(path.stat().st_mtime))))
 status.config(text='Saved and verified. Load manual slot 3.' if saved else 'Local edits require GTA closed. Use F4 in game for live toggles.',fg=mint)
def save():
 if busy or not state:return
 a=state['a'];picks=sorted(cp['picked']);gunspec={};notes=[]
 if any(cp['rows'][k][2]!='Add' for k in picks):messagebox.showinfo('Garage','Choose only vehicles marked Add.');return
 spaces_needed=max(0,len(picks)-len(spaces(a)))
 if spaces_needed>len(properties(a)):messagebox.showinfo('Garage','Insufficient garage space. Select fewer vehicles.');return
 if picks:notes+=['Vehicles for '+owner.get()+' • '+', '.join(cp['rows'][k][0] for k in picks)]
 if spaces_needed:notes+=['New garages • '+', '.join(x['label'] for x in properties(a)[:spaces_needed])]
 for k in sorted(wp['picked']):
  w,t,h=k.split('-')
  if t not in ('offered','experimental'):messagebox.showinfo('Weapons','Deselect weapons already owned.');return
  group=gunspec.setdefault('experimental',{}) if t=='experimental' else gunspec
  group.setdefault(w,[]).append(h)
 if wp['picked']:notes+=['Weapon additions • '+str(len(wp['picked']))+' (see Weapons tab)']
 if quiet.get():notes+=['Fit suppressors. This can switch the active weapon kit.']
 if reveal.get():notes+=['Reveal all known regions and mark visits. This can affect trophies.']
 if not notes:messagebox.showinfo('Select changes','Select additions or tick an option first.');return
 if messagebox.askokcancel('Back up & edit manual slot 3','\n\n'.join(notes)+'\n\nExperimental edits may not work in game. Continue?'):
  run(dict(cars=picks,owner=[None,'jason','lucia'][owner.current()],weapons=gunspec,quiet=quiet.get(),reveal=reveal.get()))
def rollback():
 if busy or not state or not bt.selection():return
 k=bt.selection()[0]
 if messagebox.askokcancel('Restore backup','Restore '+k+' to manual slot 3? Current progress will be archived.'):run(backup=vault/k/'Original')
root.protocol('WM_DELETE_WINDOW',lambda:root.bell() if busy else root.destroy())
run()

import webbrowser
credit='Based on Save Garage by NotHGM (https://github.com/NotHGM/save-garage)'
def show_credits():
 if messagebox.askyesno('Credits',credit+'\nUnofficial modified version. Open the original project?'):
  webbrowser.open('https://github.com/NotHGM/save-garage')
credit_btn=tk.Button(root,text='Unofficial modified version  |  Credits\n'+credit,command=show_credits,fg='#74e4bb',bg='#101a21',relief='flat',font=('Segoe UI',9))
credit_btn.pack(side='bottom',fill='x',before=root.pack_slaves()[0])
root.mainloop()
