import tkinter as tk
from tkinter import messagebox
from editor import *
root=tk.Tk()
root.title('GTA VI  /  Story wallet')
root.resizable(False,False)
bg='#101a21'; fg='#f3f7f8'; mint='#74e4bb'; grey='#afc2cc'
root.configure(bg=bg,padx=26,pady=22)
def label(parent,text,size,color=fg,bold=False):
 return tk.Label(parent,text=text,font=('Segoe UI',size,'bold' if bold else 'normal'),bg=bg,fg=color,anchor='w')
label(root,'STORY MODE     /     MANUAL SAVE 03',10,mint,True).pack(fill='x')
title=label(root,'Reading save…',19,fg,True);title.pack(fill='x',pady=(2,12))
row=tk.Frame(root,bg=bg);row.pack(fill='x')
fields=[]; caps=[]
for col,name in enumerate(('BuckMe','Jason • cash','Lucia • cash')):
 box=tk.Frame(row,bg=bg);box.grid(row=0,column=col,padx=(0,12))
 label(box,name,11,fg,True).pack(fill='x')
 field=tk.Entry(box,font=('Segoe UI',16),width=12,bg='#20343f',fg=fg,insertbackground=mint,relief='flat',disabledbackground='#20343f',disabledforeground=grey)
 field.pack(ipady=6,pady=4);fields.append(field)
 cap=label(box,'',9,grey);cap.pack(fill='x');caps.append(cap)
label(root,'Family Savings and autosaves stay unchanged.',10,grey).pack(fill='x',pady=(15,2))
status=label(root,'',10,mint);status.config(wraplength=485,justify='left');status.pack(fill='x',pady=(0,16))
buttons=tk.Frame(root,bg=bg);buttons.pack(fill='x')
def button(name,fn,primary=False):
 w=tk.Button(buttons,text=name,command=fn,relief='flat',font=('Segoe UI',10,'bold'),padx=12,pady=7,bg=mint if primary else '#243842',fg=bg if primary else fg,cursor='hand2')
 w.pack(side='left',padx=(0,8));return w
jobs=queue.Queue();state={};busy=False
def open_backups():
 backups.mkdir(exist_ok=True);os.startfile(backups)
def fetch(target=None):
 try:
  if target is not None:install(state['p'],state['raw'],target)
  p=latest(slot);raw,_,i=read(p);bank,cash=amounts(i)
  jobs.put((p,raw,(bank['value'],cash[1],cash[0]),bank['max'],target))
 except Exception as err:jobs.put(str(err) or type(err).__name__)
def run(target=None):
 global busy
 busy=True
 for w in [apply,reload,maximum,*fields]:w.config(state='disabled')
 status.config(text='Backing up and verifying…' if target else 'Reading the latest manual save…',fg=mint)
 threading.Thread(target=fetch,args=(target,),daemon=True).start()
 root.after(100,poll)
def fill(values):
 for w,v in zip(fields,values):
  w.delete(0,'end');w.insert(0,f'{v:,}')
def poll():
 global busy
 if jobs.empty():root.after(100,poll);return
 result=jobs.get();busy=False
 reload.config(state='normal')
 if isinstance(result,str):
  status.config(text=result+'  •  Click Reload to retry.',fg='#ffb794');return
 p,raw,values,limit,target=result
 state.update(p=p,raw=raw,limits=(limit,20000,20000))
 name=raw[40:296].decode('utf-16-le').split(chr(0))[0]
 title.config(text=f'{name}   /   {struct.unpack_from("<f",raw,344)[0]:.2f}%')
 for w in [apply,maximum,*fields]:w.config(state='normal')
 fill(values)
 for cap,num in zip(caps,state['limits']):cap.config(text=f'Max ${num:,}')
 status.config(text=f'{p.name}   •   '+('Saved and verified. Load this manual save in game.' if target else 'Close GTA before saving. Each edit creates a backup.'),fg=mint)
def save():
 try:
  vals=tuple(int(w.get().replace(',','').replace('$','').strip()) for w in fields)
  if any(not 0<=v<=mx for v,mx in zip(vals,state['limits'])):raise ValueError
 except ValueError:
  messagebox.showerror('Check amounts','Enter whole dollars from zero to the limit shown.');return
 if messagebox.askokcancel('Confirm manual save',title.cget('text')+'\n\nBuckMe  ${:,}\nJason  ${:,}\nLucia  ${:,}\n\nThe latest bank transaction may be adjusted.'.format(*vals)):run(vals)
apply=button('Back up & save',save,True)
maximum=button('Fill max',lambda:fill(state['limits']))
reload=button('Reload',run)
button('Backups',open_backups)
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
