import pathlib,sys,json,base64,subprocess,os
root=pathlib.Path(sys.argv[1]).resolve(); root.mkdir(parents=True,exist_ok=True)
for name in sys.argv[2:]:
 for line in pathlib.Path(name).read_text(encoding='utf-8-sig').splitlines():
  if not line.strip():continue
  d=json.loads(line); path=pathlib.PurePosixPath(d['path']); assert not path.is_absolute() and '..' not in path.parts
  p=root.joinpath(*path.parts); data=base64.b64decode(d['b64'],validate=True); p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data); os.chmod(p,0o755 if d['mode']=='100755' else 0o644)
  got=subprocess.check_output(['git','hash-object',str(p)],text=True).strip();assert got==d['sha'],(path,got,d['sha'])
  print(got, path)
