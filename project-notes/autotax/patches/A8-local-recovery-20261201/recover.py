#!/usr/bin/env python3
"""Offline recovery from authorized GitHub tree manifests and base64 blobs.
No network, no checkout filters, no execution of recovered source.
Manifest: GitHub GET /git/trees/<tree>?recursive=1 JSON.
Batch: JSON list of {sha, size, content_b64}; cache deduplicates by blob SHA.
"""
import argparse, base64, hashlib, json, os, pathlib, re, subprocess, sys

def digest(data):
    return hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()

def check_sha(s):
    if not isinstance(s,str) or not re.fullmatch('[0-9a-f]{40}',s):
        raise ValueError('Invalid Git SHA')
    return s

def verify(data, sha, size):
    if len(data)!=size or digest(data)!=check_sha(sha):
        raise ValueError(f'Blob byte/hash mismatch: {sha}')

def ingest(cache, batch):
    cache.mkdir(parents=True, exist_ok=True)
    items=json.loads(batch.read_text(encoding='utf-8'))
    if not isinstance(items,list): raise ValueError('Batch must be a JSON array')
    for row in items:
        sha=check_sha(row['sha']); data=base64.b64decode(''.join(row['content_b64'].split()),validate=True)
        verify(data,sha,row['size']); p=cache/sha
        if p.exists(): verify(p.read_bytes(),sha,row['size'])
        else:
            tmp=cache/(sha+'.tmp'); tmp.write_bytes(data); tmp.replace(p)
    print(f'INGEST PASS {len(items)} verified blobs')

def load_manifest(path,expected,expected_count):
    doc=json.loads(path.read_text(encoding='utf-8'))
    if doc.get('truncated') is not False or doc.get('sha')!=check_sha(expected): raise ValueError('Incomplete or wrong root tree manifest')
    result={}
    for row in doc['tree']:
        if row['type']=='tree': continue
        if row['type']!='blob' or row['mode'] not in ('100644','100755'): raise ValueError('Unsupported Git object/mode; review separately')
        p=row['path']; parts=p.split('/')
        if p.startswith('/') or any(x in ('','.','..','.git') for x in parts) or '\\' in p or '\0' in p or p in result: raise ValueError('Unsafe or duplicate path')
        check_sha(row['sha']); result[p]=row
    if len(result)!=expected_count: raise ValueError('Wrong manifest file count')
    return result

def restore(cache,manifest,expected,count,dest):
    files=load_manifest(manifest,expected,count)
    missing=[]; good=0
    for p,row in files.items():
        f=cache/row['sha']
        if not f.is_file(): missing.append({'path':p,'sha':row['sha'],'size':row['size']}); continue
        verify(f.read_bytes(),row['sha'],row['size']); good+=1
    print(f'VERIFIED CACHE {good}/{count} paths; missing {len(missing)} paths, {len({m["sha"] for m in missing})} unique blobs')
    if missing:
        print(json.dumps(missing,ensure_ascii=False)); return 2
    if dest.exists(): raise ValueError('Destination must be a new directory')
    dest.mkdir(parents=True)
    env={k:v for k,v in os.environ.items() if not k.startswith('GIT_')}; env.update(GIT_CONFIG_NOSYSTEM='1',GIT_CONFIG_GLOBAL='/dev/null')
    def git(*args,**kwargs): return subprocess.run(['git',*args],cwd=dest,env=env,check=True,**kwargs)
    git('init','--quiet'); index=[]
    for p,row in files.items():
        out=dest/p; out.parent.mkdir(parents=True,exist_ok=True)
        data=(cache/row['sha']).read_bytes(); verify(data,row['sha'],row['size']); out.write_bytes(data); out.chmod(0o755 if row['mode']=='100755' else 0o644)
        # Hash raw bytes, not through git add / attributes / CRLF filters.
        sha=git('hash-object','-w','--no-filters','--',p,capture_output=True,text=True).stdout.strip()
        if sha!=row['sha']: raise ValueError('Written blob mismatch: '+p)
        index.append(f'{row["mode"]} {sha}\t{p}\0'.encode())
    git('update-index','-z','--index-info',input=b''.join(index))
    tree=git('write-tree',capture_output=True,text=True).stdout.strip()
    if tree!=expected: raise ValueError(f'Full tree mismatch: {tree} != {expected}')
    print(f'FULL TREE PASS {count} paths {tree}'); return 0

def main():
    p=argparse.ArgumentParser(); p.add_argument('--cache',required=True,type=pathlib.Path); s=p.add_subparsers(dest='cmd',required=True)
    i=s.add_parser('ingest'); i.add_argument('batch',type=pathlib.Path)
    r=s.add_parser('restore'); r.add_argument('manifest',type=pathlib.Path); r.add_argument('tree'); r.add_argument('count',type=int); r.add_argument('dest',type=pathlib.Path)
    a=p.parse_args()
    if a.cmd=='ingest': ingest(a.cache,a.batch); return 0
    return restore(a.cache,a.manifest,a.tree,a.count,a.dest)
if __name__=='__main__': sys.exit(main())
