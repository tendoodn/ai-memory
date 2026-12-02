import pathlib,struct,hashlib,zipfile,io,json,base64
from cryptography.hazmat.primitives import serialization,hashes
from cryptography.hazmat.primitives.asymmetric import rsa,ec,padding
root=pathlib.Path('/mnt/data')
def pb(b):
 i=0
 def var():
  nonlocal i
  v=s=0
  while True:
   x=b[i];i+=1;v|=(x&127)<<s;s+=7
   if not x&128:return v
 while i<len(b):
  k=var();f,w=k>>3,k&7
  if w==2:n=var();v=b[i:i+n];i+=n
  elif w==0:v=var()
  else:raise ValueError((f,w))
  yield f,v
out=[]
for p in sorted(root.glob('*.crx*')):
 b=p.read_bytes(); magic,ver,hlen=struct.unpack('<4sII',b[:12]); assert magic==b'Cr24' and ver==3
 fields=list(pb(b[12:12+hlen])); h=next(v for f,v in fields if f==10000); cid=next(v for f,v in pb(h) if f==1); payload=b[12+hlen:]; signed=b'CRX3 SignedData\x00'+struct.pack('<I',len(h))+h+payload
 z=zipfile.ZipFile(io.BytesIO(payload));m=json.loads(z.read('manifest.json'));key=base64.b64decode(m['key']) if m.get('key') else b''
 def extid(b):return ''.join(chr(97+int(x,16)) for x in b.hex())
 proofs=[]
 for f,v in fields:
  if f not in (2,3):continue
  d=dict(pb(v)); pub,sig=d[1],d[2]; k=serialization.load_der_public_key(pub)
  try:
   if isinstance(k,rsa.RSAPublicKey):k.verify(sig,signed,padding.PKCS1v15(),hashes.SHA256())
   else:k.verify(sig,signed,ec.ECDSA(hashes.SHA256()))
   ok=True
  except Exception:ok=False
  proofs.append({'signature_valid':ok,'id':extid(hashlib.sha256(pub).digest()[:16]),'matches_signed_id':hashlib.sha256(pub).digest()[:16]==cid,'matches_manifest_key':key==pub})
 out.append({'file':p.name,'sha256':hashlib.sha256(b).hexdigest(),'payload_sha256':hashlib.sha256(payload).hexdigest(),'version':m.get('version'),'version_name':m.get('version_name'),'id':extid(cid),'manifest_key_id':extid(hashlib.sha256(key).digest()[:16]) if key else None,'crc_bad':z.testzip(),'proofs':proofs})
p=root/'AutoTax_1.3.0.4.18_P0_OWNER_ACCEPTED_Cloud_release.json';j=json.loads(p.read_bytes());print('release json',json.dumps(j,ensure_ascii=False)); print(json.dumps(out,indent=2));
(root/'a2-r10-version-check.json').write_text(json.dumps({'release_json_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'results':out},indent=2)+'\n')
