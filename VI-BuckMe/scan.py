from pathlib import Path
import re,sys
src=Path('reference.txt').read_text(encoding='utf-8-sig').split('def run_gui')[0]
import ast
t=ast.parse(src)
print(sorted({ast.unparse(n.func) for n in ast.walk(t) if isinstance(n,ast.Call)}))
exec(src)
for p in Path("Original").glob("*/*/SARC00[01][25]*/v*/0"):
 j,b,m=decrypt_save(p.read_bytes())
 print(m['ok'])
 for match in list(re.finditer(rb'23366|(?i:buckme|bank_balance)',b))[:15]:print(b[match.start()-48:match.end()+45])
 if m['ok']:Path(p.parent.name+'.json').write_bytes(b)
