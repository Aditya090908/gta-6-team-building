from pathlib import Path
exec(Path('Characters.pyw').read_text(encoding='utf-8-sig').replace('root=tk.Tk()','root=tk.Tk();root.withdraw()').replace('root.mainloop()',''))
def test():
 if busy:root.after(150,test);return
 print(status.cget('text'),len(saves),root.winfo_reqheight())
 fill(names)
 print([b.get() for b in boxes.values()])
 root.destroy()
root.after(100,test);root.mainloop()
