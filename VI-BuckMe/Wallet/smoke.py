from pathlib import Path
src=Path('Wallet.pyw').read_text(encoding='utf-8-sig').replace('root=tk.Tk()','root=tk.Tk();root.withdraw()').replace('root.mainloop()','')
exec(src)
def done():
 if busy:root.after(200,done);return
 print(title.cget('text'),status.cget('text'),[f.get() for f in fields])
 maximum.invoke()
 print([f.get() for f in fields])
 root.destroy()
root.after(100,done)
root.after(15000,root.destroy)
root.mainloop()
