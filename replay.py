from pathlib import Path
import subprocess, sys, os, shutil, tempfile
root = Path(__file__).resolve().parent
(root/'replay').mkdir(exist_ok=True)
work = Path(tempfile.mkdtemp(dir=root/'replay'))
for pattern in ('*.py','*.mlir'):
    for source in root.glob(pattern):
        shutil.copy(source,work/source.name)
os.environ['PATH'] = str(Path(sys.executable).parent)+os.pathsep+os.environ['PATH']
for name,log in [('run','run'),('pdl_run','pdl'),('extension','extension'),('memory_run','memory'),('probe_flow','flow')]:
    with (work/(log+'.log')).open('wb') as output:
        subprocess.run([sys.executable,name+'.py'],cwd=work,stdout=output,check=True)
print('Verified; results in',work.name)
