from pathlib import Path
import subprocess
for tag,body in [('cf','cf.cond_br %b, ^yes, ^no\n^yes:\n func.return %x : i8\n^no:\n func.return %x : i8'),('scf','%r = scf.if %b -> (i8) { scf.yield %x : i8 } else { scf.yield %x : i8 }\nfunc.return %r : i8')]:
 f=Path("evidence")/(tag+'.mlir')
 f.write_text("builtin.module { func.func @f(%b: i1, %x: i8) -> i8 {\n"+body+"\n}}")
 r=subprocess.run(['xdsl-tv',str(f),str(f)],capture_output=True,text=True)
 print(tag,r.returncode,r.stderr[-300:])
