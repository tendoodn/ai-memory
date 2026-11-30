import json, pathlib, subprocess, os, stat, sys
base=pathlib.Path(__file__).resolve().parent
for name,expected in [('tax-main','2d66f1d865ada83313aa24d5890cd58ddcce2136'),('tax','f1d7b71c0237604af6e6171ba8702ba45a2abf0b'),('web-main','f0473aaef19787c88b167af04e640dd62af821f8'),('web-p0','628469ae7986a85d0ab13a13247ad29029fafb92')]:
 if sys.argv[1:] and name not in sys.argv[1:]: continue
 root=base/name
 tree=json.loads((base/(name+'.tree.json')).read_text())
 assert tree['sha']==expected and not tree['truncated']
 assert all(e['type'] in ('tree','blob') for e in tree['tree'])
 blobs={e['path']:e for e in tree['tree'] if e['type']=='blob'}
 actual={str(p.relative_to(root)) for p in root.rglob('*') if p.is_file() or p.is_symlink()}
 assert actual==set(blobs),(name, sorted(set(blobs)-actual),sorted(actual-set(blobs)))
 subprocess.run(['git','init','-q'],cwd=root,check=True)
 index=bytearray()
 for rel,e in sorted(blobs.items()):
  p=root/rel
  data=os.fsencode(os.readlink(p)) if p.is_symlink() else p.read_bytes()
  mode='120000' if p.is_symlink() else '100755' if p.stat().st_mode&stat.S_IXUSR else '100644'
  assert mode==e['mode'] and len(data)==e['size'],(name,rel,mode,len(data))
  got=subprocess.check_output(['git','hash-object','-w','--stdin'],cwd=root,input=data).decode().strip()
  assert got==e['sha'],(name,rel,got,e['sha'])
  index.extend(f'{mode} {got}\t{rel}\0'.encode())
 subprocess.run(['git','update-index','-z','--index-info'],input=index,cwd=root,check=True)
 got=subprocess.check_output(['git','write-tree'],cwd=root).decode().strip()
 assert got==expected,(name,got,expected)
 print(f'PASS {name}: {len(blobs)}/{len(blobs)} blobs, mode+size+sha, actual git write-tree={got}',flush=True)
 with (base/'receipt'/f'{name}-verified.tsv').open('w') as f:
  for rel,e in sorted(blobs.items()): f.write(f"{e['mode']}\t{e['size']}\t{e['sha']}\t{rel}\n")
