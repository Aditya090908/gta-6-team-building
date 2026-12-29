from missions import *
import tkinter as tk
from tkinter import ttk,messagebox
root=tk.Tk()
root.title('GTA VI   /   Mission Library')
root.geometry('955x610');root.minsize(870,485)
bg='#101a21';fg='#f3f7f8';mint='#74e4bb'
root.configure(bg=bg,padx=22,pady=20)
def label(text,size,color=fg):
 w=tk.Label(root,text=text,font=('Segoe UI',size),bg=bg,fg=color,anchor='w');w.pack(fill='x');return w
label('STORY MODE     /     LOCAL ARCHIVE',10,mint)
label('Mission Library',21)
label('Keep this window open or minimized during play. Close the game before restoring to manual slot 3.',10)
style=ttk.Style();style.theme_use('clam')
style.configure('Treeview',background='#1b2b36',foreground=fg,fieldbackground='#1b2b36',rowheight=30,font=('Segoe UI',10),borderwidth=0)
style.map('Treeview',background=[('selected','#226252')],foreground=[('selected','white')])
style.configure('Treeview.Heading',background='#304855',foreground=fg,font=('Segoe UI',10,'bold'),relief='flat')
query=tk.StringVar()
bar=tk.Frame(root,bg=bg);bar.pack(fill='x',pady=10)
tk.Label(bar,text='Find mission   ',bg=bg,fg=mint,font=('Segoe UI',10)).pack(side='left')
tk.Entry(bar,textvariable=query,font=('Segoe UI',11),width=25).pack(side='left')
count=tk.Label(bar,bg=bg,fg=fg,font=('Segoe UI',10));count.pack(side='right')
status=label('Checking local saves…',10,mint);status.pack_forget();status.pack(side='bottom',fill='x',pady=(9,0))
foot=tk.Frame(root,bg=bg);foot.pack(side='bottom',fill='x',pady=(12,0))
tools=tk.Frame(root,bg=bg);tools.pack(fill='x',pady=(0,10))
trash=library/'Trash'
in_trash=False
frame=tk.Frame(root);frame.pack(fill='both',expand=True)
cols=['Mission','Progress','Saved locally','Source','Copy ID']
tree=ttk.Treeview(frame,columns=cols,show='headings',selectmode='extended')
for h,w in zip(cols,[210,90,180,102,95]):
 tree.heading(h,text=h,anchor='w');tree.column(h,width=w,minwidth=65)
scroll=ttk.Scrollbar(frame,command=tree.yview);scroll.pack(side='right',fill='y')
tree.configure(yscrollcommand=scroll.set);tree.pack(fill='both',expand=True)
records={};messages=queue.Queue();busy=False;stop=threading.Event()
def refresh(*_):
 old=tree.selection()
 tree.delete(*tree.get_children())
 for key,row in sorted(records.items(),key=lambda kv:kv[1][2],reverse=True):
  if query.get().casefold() in row[0].casefold():
   tree.insert('','end',iid=key,values=(row[0],f'{row[1]:.2f}%',*row[2:]))
 keep=[k for k in old if tree.exists(k)]
 if keep:tree.selection_set(keep);tree.see(keep[0])
 update_count()
def update_count(*_):
 count.config(text=f'{len(tree.get_children())} shown   /   {len(tree.selection())} selected')
query.trace_add('write',refresh)
def watch():
 known=set()
 while not stop.is_set():
  try:
   collect()
   paths=list(library.glob('*.asav'))
   current={p.stem for p in paths}
   for key in known-current:messages.put(('gone',key))
   known.intersection_update(current)
   for p in paths:
    if p.stem not in known:
     messages.put(('new',(p.stem,describe(p))));known.add(p.stem)
  except Exception as ex:messages.put(('warning',str(ex)))
  stop.wait(1)
def task(src,maximum):
 try:
  restore(src,maximum)
  messages.put(('done','Verified. Start GTA and load manual slot 3.'))
 except Exception as ex:messages.put(('error',str(ex) or type(ex).__name__))
def choose(maximum):
 global busy
 if busy:return
 sel=tree.selection()
 if in_trash or len(sel)!=1:messagebox.showinfo('Mission Library','Select exactly one checkpoint in the library to restore.');return
 key=sel[0];row=records[key]
 if not messagebox.askokcancel('Restore to manual slot 3?',f'{row[0]}   {row[1]:.2f}%   •   {row[2]}\n'+('Max available money' if maximum else 'Original money')+'\n\nYour current save will be archived first. This changes your active manual slot 3. Autosaves stay untouched.'):return
 busy=True;status.config(text='Verifying and restoring…',fg=mint)
 threading.Thread(target=task,args=(library/(key+'.asav'),maximum),daemon=True).start()
def button(text,cmd,primary=False):
 tk.Button(foot,text=text,command=cmd,bg=mint if primary else '#284250',fg=bg if primary else fg,relief='flat',padx=12,pady=7,font=('Segoe UI',10,'bold'),cursor='hand2').pack(side='left',padx=(0,8))
button('Restore with max money',lambda:choose(True),True)
button('Restore original',lambda:choose(False))
button('Open archive',lambda:os.startfile(library))
def reload_rows():
 folder=trash if in_trash else library
 records.clear()
 for p in folder.glob('*.asav'):
  try:records[p.stem]=describe(p)
  except (OSError,ValueError):continue
 refresh()
def duplicates(extras):
 groups={}
 for key in tree.get_children():
  groups.setdefault(' '.join(records[key][0].casefold().split()),[]).append(key)
 chosen=[]
 for keys in groups.values():
  if len(keys)<2:continue
  newest=max(keys,key=lambda k:(records[k][2],records[k][3]!='Auto',k))
  chosen.extend(k for k in keys if not extras or k!=newest)
 tree.selection_set(chosen)
 if chosen:tree.see(chosen[0])
 status.config(text=('Newest per name kept unselected. ' if extras else 'All matching copies selected. ')+'Same name can mean different progress or money.' if chosen else 'No repeated mission names in this view.',fg=mint)
def toggle():
 global in_trash
 if busy:return
 in_trash=not in_trash
 tree.selection_set(())
 query.set('')
 switch.config(text='Back to library' if in_trash else 'View Trash')
 action.config(text='Recover selected' if in_trash else 'Delete selected')
 if in_trash:foot.pack_forget()
 else:foot.pack(side='bottom',before=frame,fill='x',pady=(12,0))
 reload_rows()
 status.config(text='Trash  •  Recover returns checkpoints to the library.' if in_trash else 'Watching for new saves  •  Local only',fg=mint)
def move_selected():
 if busy:return
 keys=tree.selection()
 if not keys:
  status.config(text='Select checkpoints first. Use Ctrl or Shift to select multiple rows.',fg=mint);return
 src,dst=(trash,library) if in_trash else (library,trash)
 if not in_trash and not messagebox.askyesno('Move to Trash?',f'Move {len(keys)} selected checkpoint(s) to Trash?\n\nSame-name saves may have different progress or balances. You can recover these copies later. Game saves stay untouched.',default='no'):return
 moved=0
 try:
  dst.mkdir(exist_ok=True)
  for k in keys:
   check(len(k)==64 and all(ch in '0123456789abcdef' for ch in k),'Unexpected filename')
   a=src/(k+'.asav');b=dst/a.name
   check(not a.is_symlink() and digest(a.read_bytes())==k,'Checkpoint has changed')
   if b.exists():
    check(digest(b.read_bytes())==k,'Destination conflict')
    if in_trash:continue
   os.replace(a,b)
   moved+=1
  status.config(text=f'{moved} recovered. Existing copies were skipped.' if in_trash else f'{moved} moved to Trash. Use View Trash to recover.',fg=mint)
 except (OSError,ValueError) as err:messagebox.showerror('Checkpoint error',str(err))
 finally:reload_rows()
def tool(name,fn,color=fg):
 w=tk.Button(tools,text=name,command=fn,bg='#284250',fg=color,relief='flat',padx=9,pady=5,font=('Segoe UI',10),cursor='hand2')
 w.pack(side='left',padx=(0,6));return w
tool('Select all',lambda:tree.selection_set(tree.get_children()))
tool('All duplicate names',lambda:duplicates(False))
tool('Duplicates except newest',lambda:duplicates(True))
tool('Clear',lambda:tree.selection_set(()))
action=tool('Delete selected',move_selected,'#ffb8ae')
switch=tool('View Trash',toggle,mint)
tree.bind('<<TreeviewSelect>>',update_count)
tree.bind('<Control-a>',lambda e:(tree.selection_set(tree.get_children()),'break')[1])
tree.bind('<Delete>',lambda e:None if in_trash else move_selected())
def poll():
 global busy
 while not messages.empty():
  kind,msg=messages.get()
  if kind=='gone':
   if not in_trash and msg in records:records.pop(msg);refresh()
  elif kind=='new':
   if in_trash or not (library/(msg[0]+'.asav')).exists():continue
   records[msg[0]]=msg[1];refresh()
   if not busy:status.config(text='Watching for new saves  •  Local only',fg=mint)
  else:
   if kind in ('done','error'):busy=False
   status.config(text=msg[:105],fg=mint if kind=='done' else '#ffc294')
 root.after(200,poll)
def close():
 if busy:root.bell();return
 stop.set();root.destroy()
root.protocol('WM_DELETE_WINDOW',close)
threading.Thread(target=watch,daemon=True).start()
poll();
import webbrowser
credit='Based on Save Garage by NotHGM (https://github.com/NotHGM/save-garage)'
def show_credits():
 if messagebox.askyesno('Credits',credit+'\nUnofficial modified version. Open the original project?'):
  webbrowser.open('https://github.com/NotHGM/save-garage')
credit_btn=tk.Button(root,text='Unofficial modified version  |  Credits\n'+credit,command=show_credits,fg='#74e4bb',bg='#101a21',relief='flat',font=('Segoe UI',9))
credit_btn.pack(side='bottom',fill='x',before=root.pack_slaves()[0])
root.mainloop()
