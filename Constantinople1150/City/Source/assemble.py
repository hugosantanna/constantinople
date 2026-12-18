"""Single entry point for regenerating the city scene from its original sources."""
import sys,time
from pathlib import Path
def run(label,fn):
    now=time.time()
    fn()
    print(label,round(time.time()-now,1),'s',flush=True)
def build():
    if '--all' in sys.argv:
        import subprocess
        SRC=Path(__file__).resolve().parent
        for filename in ['relief.py','districts.py','materials.py']:
            subprocess.run([sys.executable,'-X','utf8',str(SRC/filename)],check=True)
        # Reload the generated geography and placement records in a fresh process.
        subprocess.run([sys.executable,'-X','utf8',str(SRC/'assemble.py')],check=True)
        return
    # The model opens the generated terrain and fabric on import.
    # A fresh checkout needs the preceding build stages first.
    from model import export
    from churches import churches
    from neighbourhoods import houses, vegetation
    from walls import defences, waterworks
    from imperial import hippodrome,public_spaces
    from pack import assemble
    run('Churches',churches)
    run('Walls',defences)
    run('Water',waterworks)
    run('Racecourse',hippodrome)
    run('Squares',public_spaces)
    if '--solo' not in sys.argv:
        run('Houses',houses)
        run('Gardens',vegetation)
    run('Mesh manifest',export)
    run('Offline archive',assemble)
if __name__=='__main__':build()
