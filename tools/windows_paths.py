"""Check every archive entry before distributing the Godot project to Windows players."""
from pathlib import Path
import re,sys,zipfile
def validate(entries):
 seen=set()
 for path in entries:
  if path.endswith('/'):continue
  assert path.casefold() not in seen, path
  seen.add(path.casefold())
  for part in path.split('/'):
   assert part and not re.search(r'[<>:"\\|?*\x00-\x1f]|[ .]$',part),path
   assert not re.fullmatch(r'CON|PRN|AUX|NUL|CONIN\$|CONOUT\$|(?:COM|LPT)[0-9¹²³]',part.split('.')[0].rstrip().upper()),path
 print('PASS Windows-compatible names:',len(seen),'files')
if __name__=='__main__':
 if len(sys.argv)>1:
  with zipfile.ZipFile(sys.argv[1]) as archive:validate(archive.namelist())
 else:
  base=Path(__file__).resolve().parents[1]
  validate(f.relative_to(base).as_posix() for f in base.rglob('*') if f.is_file() and '.godot' not in f.parts)
