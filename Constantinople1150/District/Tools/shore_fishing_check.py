"""Offline checks for the First Hill fishing overlay. Never imports Unreal."""
import ast
from pathlib import Path

TOOLS=Path(__file__).resolve().parent


def importer_paths():
    """Run the actual editor lookup expressions for both maps, without UE."""
    path=TOOLS/'install.py'
    tree=ast.parse(path.read_bytes(),filename=str(path))
    calls={n.func.attr:n for n in ast.walk(tree)
           if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute)
           and n.func.attr in ('import_resident','cast_residents')}
    def resolve(method,index,**bindings):
        expr=ast.Expression(calls[method].args[index])
        return Path(eval(compile(expr,str(path),'eval'),{'__builtins__':{'str':str}},bindings))
    base=Path('Art/Scene')
    overlay=Path('Checks/Campaign/Scene')
    for layout in (base,overlay):
        for prefix in ('','FH_'):
            root=layout if prefix else base
            names=dict(data=base,layout=layout,key=prefix+'Fisher',motions=prefix+'Crew.regiaanim')
            assert resolve('import_resident',1,**names)==root/(prefix+'Fisher.person')
            assert resolve('cast_residents',1,**names)==root/names['motions']
            assert resolve('cast_residents',2,**names)==layout/'Visits.regiapath'


if __name__=='__main__':
    importer_paths()
    print('Both maps resolve resident meshes, motions and routes correctly.')
