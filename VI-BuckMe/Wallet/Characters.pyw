from stats import *
import tkinter as tk
from tkinter import ttk,messagebox
root=tk.Tk();root.title('GTA VI   /   Character editor')
bg='#101a21';mint='#74e4bb';fg='#f3f7f8';muted='#acc6d2'
root.configure(bg=bg,padx=18,pady=12)
def label(row,col,text,color=fg,size=10,span=1):
 a=tk.Label(root,text=text,bg=bg,fg=color,font=('Segoe UI',size),anchor='w')
 a.grid(row=row,column=col,columnspan=span,sticky='ew',pady=1);return a
def button(r,i,title,fn,accent=False):
 b=tk.Button(root,text=title,command=fn,bg=mint if accent else '#284250',fg=bg if accent else fg,font=('Segoe UI',10,'bold'),relief='flat',pady=5,cursor='hand2')
 b.grid(row=r,column=i,sticky='ew',padx=3,pady=4);return b
label(0,0,'Character editor',mint,16,2)
selector=ttk.Combobox(root,state='readonly',width=55)
selector.grid(row=1,column=0,columnspan=2,sticky='ew',padx=3)
label(2,0,'STORY MODE',muted)
for i,w in enumerate(names,1):label(2,i,w.title(),mint,13)
rows=[('muscle','Strength / muscle'),('weight','Weight tier'),('cardio','Cardio'),('focus','Focus'),('healthmax','Health capacity'),('staminamax','Stamina capacity'),('meleestaminamax','Melee stamina'),('specialabilitymax','Focus capacity'),('meter','Special meter'),('skills','Skill minimum'),('armour','Vest armour'),('profile','Criminal profile')]
boxes={};state={};jobs=queue.Queue();busy=False
def weight(w):
 b=boxes[w,'weight'];top=levels.CHAR_MAX[w]['muscle']+1
 if boxes[w,'muscle'].get()==str(top):
  b.set('1');b.config(state='disabled')
 else:b.config(state='readonly')
for r,(k,title) in enumerate(rows,3):
 hint='4 / 5 max' if r==3 else '1–4' if r<=6 else '0–100' if r<=11 else 'raise to 99' if r==12 else 'save limit' if r==13 else ''
 label(r,0,title+'   '+hint)
 for i,w in enumerate(names,1):
  b=ttk.Combobox(root,state='disabled',width=22)
  b.grid(row=r,column=i,padx=3,pady=2,sticky='ew');boxes[w,k]=b
  if k=='muscle':b.bind('<<ComboboxSelected>>',lambda e,w=w:weight(w))
label(15,0,'Top strength locks weight to tier 1. Lucia’s 5th strength level is experimental.',muted,9,3)
label(16,0,'Max keeps your profile and raises skills to 99 (experimental). Armour shows when worn.',muted,9,3)
status=label(19,0,'',mint,10,3);status.config(wraplength=610)
def display(w,d):
 for k,_ in rows:
  b=boxes[w,k];v=d[k];a=state['values'][w]
  if k=='profile':choices=['Keep',*profiles]
  elif k=='armour':choices=[str(a[k])]+list(range(int(a['limit'] or 0)+1))
  elif k=='skills':choices=list(range(a[k],100))
  elif k in ('weight','muscle','cardio','focus'):choices=list(range(1,6 if k=='muscle' and w=='lucia' else 5))
  else:choices=list(range(101))
  b.config(values=choices,state='readonly' if k!='armour' or a['limit'] else 'disabled')
  b.set(str(v) if v is not None else 'Unavailable')
 weight(w)
def fill(whos):
 if busy or not state:return
 for w in whos:
  d=state['values'][w]
  display(w,dict(maximum(w,d),skills=max(99,d['skills'])))
 status.config(text='Preview only. Review the fields before saving.',fg=mint)
def reset():
 if not busy and state:
  for w in names:display(w,state['values'][w])
  status.config(text='Original values loaded.',fg=mint)
def worker(p,t):
 try:
  if t:
   install_stats(p,state['raw'],state['j'],t)
   p=latest(p.parent)
  raw,j=unpack(p);jobs.put(dict(p=p,raw=raw,j=j,values=values(j)))
 except Exception as ex:jobs.put(str(ex) or type(ex).__name__)
def run(p,t=None):
 global busy
 busy=True;selector.config(state='disabled')
 for b in boxes.values():b.config(state='disabled')
 status.config(text='Backing up and verifying…' if t else 'Reading character records…',fg=mint)
 threading.Thread(target=worker,args=(p,t),daemon=True).start()
 root.after(100,lambda:poll(t))
def poll(t):
 global busy
 if jobs.empty():root.after(100,lambda:poll(t));return
 res=jobs.get();busy=False;selector.config(state='readonly')
 if isinstance(res,str):
  if not t:state.clear()
  else:
   for w in names:display(w,t[w])
  status.config(text=res+'  •  Reload to retry.',fg='#ffc293');return
 state.update(res)
 for w in names:display(w,state['values'][w])
 saves[selector.current()]=state['p']
 status.config(text=('Saved and verified. ' if t else 'Close GTA before saving. ')+state['p'].name+'   •   One slot per edit. Original backed up on save.',fg=mint)
def reload():
 global saves
 if busy:return
 found=slots();saves=[r[1] for r in found];selector.config(values=[r[2] for r in found])
 if saves:selector.current(0);run(saves[0])
 else:state.clear();status.config(text='No saves found.')
def save():
 if busy or not state:return
 targets={};changes=[]
 for w in names:
  a=state['values'][w];d=targets[w]=dict(a)
  for k,title in rows:
   v=boxes[w,k].get()
   if v=='Unavailable':continue
   d[k]=v if k=='profile' else float(v) if k=='armour' else int(v)
  edited=[title+' '+str(d[k]) for k,title in rows if d[k]!=a[k]]
  if edited:changes.append(w.title()+'   •   '+', '.join(edited))
 if not changes:status.config(text='No changes selected.');return
 msg=selector.get()+'\n\n'+'\n\n'.join(changes)+'\n\nChanged levels reset progress within that level. Save a new version?'
 if any(d['profile'] not in ('Keep','Professional','Hardened') for d in targets.values()):msg+='\n\nExperimental profile. Irredeemable can permanently lock reputation in game.'
 if messagebox.askokcancel('Confirm changes',msg):run(state['p'],targets)
def backups():
 p=base/'Character backups';p.mkdir(exist_ok=True);os.startfile(p)
button(0,2,'Backups',backups)
button(1,2,'Reload latest',reload)
button(17,0,'Max both',lambda:fill(names),True)
for i,w in enumerate(names,1):button(17,i,'Max '+w.title(),lambda w=w:fill([w]))
button(18,0,'Reset fields',reset)
button(18,1,'Back up & save',save,True).grid(columnspan=2)
selector.bind('<<ComboboxSelected>>',lambda e:run(saves[selector.current()]))
root.protocol('WM_DELETE_WINDOW',lambda:root.bell() if busy else root.destroy())
reload()

import webbrowser
credit='Based on Save Garage by NotHGM (https://github.com/NotHGM/save-garage)'
def show_credits():
 if messagebox.askyesno('Credits',credit+'\nUnofficial modified version. Open the original project?'):
  webbrowser.open('https://github.com/NotHGM/save-garage')
credit_btn=tk.Button(root,text='Unofficial modified version  |  Credits\n'+credit,command=show_credits,fg='#74e4bb',bg='#101a21',relief='flat',font=('Segoe UI',9))
credit_btn.grid(row=21,column=0,columnspan=3,sticky="ew")
root.mainloop()

