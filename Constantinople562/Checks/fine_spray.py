from pathlib import Path
path=Path(__file__).resolve().parents[1]/'Source/ue_water.py'
s=path.read_text(encoding='utf-8-sig')
exec(s[:s.index('# One atlas sample')]+s[s.index('crown_motion='):s.index('gold=lib.')])
log('Level saved')
