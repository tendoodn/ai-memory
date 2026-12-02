import hashlib
import pathlib
import stat
import subprocess
import sys
root=pathlib.Path(sys.argv[1])
def git(*args):
    return subprocess.check_output(['git','-C',str(root),*args])
assert git('rev-parse','HEAD^{tree}').strip()==b'e321ca35378550a0cab27b96f6f7a2d3560ce47f'
assert not git('status','--porcelain')
count=0
for entry in git('ls-tree','-rz','HEAD').split(b'\0'):
    if not entry: continue
    meta,name=entry.split(b'\t',1)
    mode,kind,want=meta.decode().split()
    assert kind=='blob'
    p=root/name.decode()
    assert p.is_file() and not p.is_symlink()
    assert (mode=='100755')==bool(p.stat().st_mode&stat.S_IXUSR),str(p)
    body=p.read_bytes()
    actual=hashlib.sha1(('blob '+str(len(body))+'\0').encode()+body).hexdigest()
    assert actual==want,str(p)
    print(mode,actual,hashlib.sha256(body).hexdigest(),name.decode())
    count+=1
assert count==562
