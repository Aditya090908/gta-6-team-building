from pathlib import Path
import tempfile,shutil,missions
from collections import Counter
with tempfile.TemporaryDirectory() as tmp:
 d=Path(tmp)
 original=missions.library
 missions.library=d/'copies'
 missions.library.mkdir()
 for f in original.glob('*.asav'): shutil.copy2(f,missions.library/f.name)
 code=Path('Library.pyw').read_text(encoding='utf8').replace('root=tk.Tk()','root=tk.Tk();root.withdraw()').replace('threading.Thread(target=watch,daemon=True).start()','').replace('poll();root.mainloop()','')
 exec(code)
 messagebox.showerror=lambda *args: (_ for _ in ()).throw(RuntimeError(args))
 reload_rows();root.update()
 initial=set(records);groups=Counter(r[0] for r in records.values())
 duplicates(False);print('all repeated',len(tree.selection()))
 assert len(tree.selection())==sum(n for n in groups.values() if n>1)
 duplicates(True);print('extras',len(tree.selection()))
 assert len(tree.selection())==len(initial)-len(groups)
 messagebox.askyesno=lambda *a,**kw:False
 move_selected();assert initial==set(records)
 messagebox.askyesno=lambda *a,**kw:True
 move_selected();assert len(records)==len(groups)
 toggle();root.update();assert len(records)==len(initial)-len(groups)
 for k in records:assert capture(original/(k+'.asav')).parent==trash
 tree.selection_set(tree.get_children());move_selected();assert not records
 toggle();root.update();assert set(records)==initial and foot.winfo_manager()=='pack'
 query.set('coffee');duplicates(False);assert all('Coffee' in records[k][0] for k in tree.selection())
 print('restored',len(initial),'filtered',len(tree.selection()),'width',tools.winfo_reqwidth())
 root.destroy()
