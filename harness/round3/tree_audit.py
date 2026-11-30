"""Compare local bytes with pinned inventories; missing blobs never count as a complete tree."""
import pathlib,hashlib,json,subprocess,sys
P=pathlib.Path

def gitblob(p):return subprocess.check_output(['git','hash-object','--no-filters',str(p)],text=True).strip()
def objhash(kind,raw):return hashlib.sha1(kind.encode()+b' '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
def metadata_tree(entries):
    nested={}
    for path,mode,sha,size in entries:
        parts=P(path).parts;assert parts and '..' not in parts and not P(path).is_absolute()
        parent=nested
        for name in parts[:-1]:parent=parent.setdefault(name,{})
        assert parts[-1] not in parent;parent[parts[-1]]=(mode,sha)
    def walk(node):
        data=[]
        for name,val in sorted(node.items(),key=lambda x:(x[0]+('/' if isinstance(x[1],dict) else '')).encode()):
            mode,sha=('40000',walk(val)) if isinstance(val,dict) else val
            data.append(mode.encode()+b' '+name.encode()+b'\0'+bytes.fromhex(sha))
        return objhash('tree',b''.join(data))
    return walk(nested)
def audit(lock,root):
    assert not lock['truncated'] and not lock['submodules']
    entries=lock['files'];expected={x[0] for x in entries};bad=[];missing=[];verified=[]
    for name,mode,sha,size in entries:
        p=root/name
        if not p.is_file():missing.append(name);continue
        got=gitblob(p)
        if got!=sha or p.stat().st_size!=size or bool(p.stat().st_mode&0o111)!=(mode=='100755'):bad.append([name,got,sha])
        else:verified.append([name,sha])
    actual={p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file()}
    tree=metadata_tree(entries); assert tree==lock['tree'],(tree,lock['tree'])
    return dict(commit=lock['commit'],treeMetadata=tree,verified=len(verified),total=lock['allBlobCount'],missing=missing,mismatches=bad,unexpected=sorted(actual-expected),complete=not missing and not bad and not actual-expected and len(entries)==lock['allBlobCount'],verifiedBlobs=verified)
def candidate_tree(lock,base,candidate):
    entries={x[0]:x for x in lock['files']};changes={}
    for p in candidate.rglob('*'):
        if not p.is_file():continue
        n=p.relative_to(candidate).as_posix();sha=gitblob(p);mode='100755' if p.stat().st_mode&0o111 else '100644'
        if n not in entries or entries[n][2]!=sha:
            changes[n]=sha;entries[n]=[n,mode,sha,p.stat().st_size]
    return {'metadataTree':metadata_tree(entries.values()),'changed':changes,'complete':False,'note':'Metadata-derived tree, not full local Git objects'}
if __name__=='__main__':
    root=P(sys.argv[1]);locks=root/'meta/harness/round2/locks'; data={}
    for n,lockname in [('tax','tax-unified-full'),('web','web-p0-full'),('web-main','web-main-full')]:
        lock=json.loads((locks/(lockname+'.json')).read_text(encoding='utf-8-sig'))
        data[n]=audit(lock,root/n)
        if n=='tax':data['tax-a2']=candidate_tree(lock,root/n,root/'tax-a2')
        if n=='web-main':data['web-a1']=candidate_tree(lock,root/n,root/'web-a1')
    assert data['web-a1']['metadataTree']=='433dfce4686ea4170093d22d2645f9f8fdc4940a'
    assert set(data['tax-a2']['changed'])=={'official/background.js','official/web-auth-sync.js','tests/p0/auth-idempotence.test.mjs','tests/p0/auth-revision-contract.test.mjs'}
    (root/'delivery/tree-audit.json').write_text(json.dumps(data,indent=2)+'\n')
    for n,d in data.items():print(n,{k:v for k,v in d.items() if k in ['verified','total','complete','treeMetadata','metadataTree','changed']},'mismatches',len(d.get('mismatches',[])))
