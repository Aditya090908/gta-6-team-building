from pathlib import Path
exec(Path('Library.pyw').read_text(encoding='utf-8-sig').replace('root=tk.Tk()','root=tk.Tk();root.withdraw()').replace('poll();root.mainloop()','poll()'))
def test():
 print(count.cget('text'),status.cget('text'));query.set('swamped');print(len(tree.get_children()));close()
root.after(3500,test);root.mainloop()
