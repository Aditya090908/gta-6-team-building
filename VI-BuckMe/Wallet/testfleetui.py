from pathlib import Path
exec(Path('Fleet.pyw').read_text(encoding='utf8').replace('root=tk.Tk()','root=tk.Tk();root.withdraw()').replace('root.mainloop()',''))
def test():
 if busy:root.after(200,test);return
 print(mission.cget('text'),info.cget('text'),len(cp['rows']),len(wp['rows']),bt.get_children())
 print(status.cget('text'))
 k=next(k for k,v in cp['rows'].items() if v[2]=='Add')
 cp['tree'].selection_set(k);root.update()
 cp['q'].set('Comet');root.update()
 print('kept',k in cp['picked']);clear()
 print('cleared',not cp['picked'])
 root.destroy()
root.after(200,test);root.after(16000,root.destroy);root.mainloop()
