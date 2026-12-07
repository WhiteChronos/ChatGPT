#!/usr/bin/env python3
"""Private immutable revision catalog. Writes to an explicit authorized working root only."""
import argparse, hashlib, json, os, re, shutil, tempfile
from datetime import datetime, timezone
from pathlib import Path
from contextlib import contextmanager
CLASSES={'CAD_FABRICANTE','RECONSTRUCAO_FICHA','REFERENCIA_PROJETO','BLOQUEADO','TESTE'}
QA={'PENDENTE','APROVADO','REPROVADO','TESTE'}
EXT={'.dxf','.dwg','.dwf','.dwfx','.step','.stp','.brep','.iges','.igs','.ifc','.rfa','.obj','.mtl','.glb','.json','.yaml','.yml','.txt','.csv','.png','.pdf','.zip','.sat'}

def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
 return h.hexdigest()
def load(root):
 p=root/'index.json'; return json.loads(p.read_text(encoding='utf8')) if p.exists() else {'schema_version':1,'entries':[],'historical_pending':[]}
def atomic_json(path,data):
 path.parent.mkdir(parents=True,exist_ok=True)
 fd,tmp=tempfile.mkstemp(dir=path.parent,prefix='.tmp-')
 try:
  with os.fdopen(fd,'w',encoding='utf8') as f: json.dump(data,f,ensure_ascii=False,indent=2); f.write('\n'); f.flush(); os.fsync(f.fileno())
  os.replace(tmp,path)
 finally:
  if os.path.exists(tmp): os.unlink(tmp)
@contextmanager
def lock(root):
 root.mkdir(parents=True,exist_ok=True); p=root/'.write.lock'
 try: fd=os.open(p,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
 except FileExistsError: raise ValueError('catalog locked; inspect active writer; do not remove lock blindly')
 try: os.close(fd); yield
 finally: p.unlink()
def check_meta(m):
 for k in ('id','revision','manufacturer','model','description','source_class','qa_status'):
  if not isinstance(m.get(k),str) or not m[k].strip(): raise ValueError('missing '+k)
 if not re.fullmatch(r'[A-Z0-9][A-Z0-9_-]{0,47}',m['id']) or not re.fullmatch(r'R[0-9]{2,5}',m['revision']): raise ValueError('unsafe id or revision')
 if m['source_class'] not in CLASSES or m['qa_status'] not in QA: raise ValueError('invalid source/QA status')
 if not isinstance(m.get('sources'),list): raise ValueError('sources must be list')
 if m['qa_status']=='APROVADO' and (m['source_class'] not in {'CAD_FABRICANTE','RECONSTRUCAO_FICHA'} or not m['sources'] or not m.get('qa_evidence')): raise ValueError('approval requires manufacturer evidence and QA record; not independently certified by catalog')
 if m['source_class']=='TESTE' and m['qa_status']!='TESTE': raise ValueError('fixture cannot be production')
 if 'files' in m or 'stored_at' in m: raise ValueError('reserved metadata fields')
def safe_name(p):
 if not p.is_file() or p.is_symlink() or not p.stat().st_size: raise ValueError('missing, empty or symlink file: '+str(p))
 if p.suffix.lower() not in EXT or len(p.name)>80 or not re.fullmatch(r'[A-Za-z0-9_.-]+',p.name): raise ValueError('unsupported/unsafe filename: '+p.name)
def blobpath(root,r):
 expected='blobs/'+r['sha256'][:2]+'/'+r['sha256']+Path(r['name']).suffix.lower()
 if not re.fullmatch(r'[0-9a-f]{64}',r['sha256']) or r['path']!=expected: raise ValueError('invalid blob path')
 p=root/expected
 if not p.resolve().is_relative_to(root.resolve()) or p.is_symlink(): raise ValueError('unsafe blob')
 return p
def register(root,meta,files):
 root=Path(root); files=list(map(Path,files)); check_meta(meta)
 if not files: raise ValueError('no files')
 names=set(); records=[]
 for p in files:
  safe_name(p)
  if p.name.casefold() in names: raise ValueError('duplicate filename')
  names.add(p.name.casefold()); h=digest(p); records.append({'name':p.name,'sha256':h,'size_bytes':p.stat().st_size,'path':f'blobs/{h[:2]}/{h}{p.suffix.lower()}'})
 records.sort(key=lambda r:r['name']); byname={p.name:p for p in files}
 with lock(root):
  data=load(root)
  if verify(root): raise ValueError('existing catalog integrity failure; repair before writing')
  for old in data['entries']:
   if (old['id'],old['revision'])==(meta['id'],meta['revision']):
    if {k:v for k,v in old.items() if k not in {'stored_at','files'}}==meta and old['files']==records: return old
    raise ValueError('immutable revision conflict; select new revision')
  for r in records:
   p=blobpath(root,r); p.parent.mkdir(parents=True,exist_ok=True)
   if p.exists():
    if digest(p)!=r['sha256']: raise ValueError('existing blob corrupted')
   else:
    fd,tmp=tempfile.mkstemp(dir=p.parent); os.close(fd)
    try:
     shutil.copyfile(byname[r['name']],tmp)
     if digest(Path(tmp))!=r['sha256']: raise ValueError('source changed during copy')
     os.replace(tmp,p)
    finally:
     if os.path.exists(tmp): os.unlink(tmp)
  entry={**meta,'stored_at':datetime.now(timezone.utc).isoformat(),'files':records}
  data['entries'].append(entry); atomic_json(root/'index.json',data); return entry
def find(root,query=''):
 q=query.casefold(); return [e for e in load(Path(root))['entries'] if q in ' '.join(str(e.get(k,'')) for k in ('id','manufacturer','model','description','revision','source_class')).casefold()]
def verify(root):
 root=Path(root); errs=[]; seen=set()
 try: data=load(root)
 except Exception as e: return [str(e)]
 for entry in data['entries']:
  key=(entry['id'],entry['revision'])
  if key in seen: errs.append('duplicate revision '+str(key))
  seen.add(key)
  for r in entry['files']:
   try:
    p=blobpath(root,r)
    if not p.is_file() or p.stat().st_size!=r['size_bytes'] or digest(p)!=r['sha256']: errs.append('missing/corrupt '+r['name'])
   except Exception as e: errs.append(str(e))
 return errs
def restore(root,id,revision,out):
 root=Path(root); out=Path(out)
 if verify(root): raise ValueError('catalog integrity failure')
 e=next((e for e in load(root)['entries'] if e['id']==id and e['revision']==revision),None)
 if e is None: raise ValueError('revision not stored')
 out.mkdir(parents=True,exist_ok=True)
 for r in e['files']:
  if Path(r['name']).name!=r['name'] or (out/r['name']).exists(): raise ValueError('unsafe or existing output')
 for r in e['files']:
  with (out/r['name']).open('xb') as f, blobpath(root,r).open('rb') as s: shutil.copyfileobj(s,f)
 return e

def main():
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True); sub=p.add_subparsers(dest='command',required=True)
 a=sub.add_parser('register');a.add_argument('--metadata',type=Path,required=True);a.add_argument('files',nargs='+',type=Path)
 a=sub.add_parser('find');a.add_argument('query',nargs='?',default='')
 sub.add_parser('verify');a=sub.add_parser('restore');a.add_argument('id');a.add_argument('revision');a.add_argument('out',type=Path)
 a=p.parse_args()
 try:
  if a.command=='register': r=register(a.root,json.loads(a.metadata.read_text(encoding='utf8')),a.files)
  elif a.command=='find': r=find(a.root,a.query)
  elif a.command=='restore': r=restore(a.root,a.id,a.revision,a.out)
  else:
   r={'errors':verify(a.root)}; print(json.dumps(r));return int(bool(r['errors']))
  print(json.dumps(r,ensure_ascii=False,indent=2));return 0
 except (ValueError,OSError,KeyError) as e: print('ERROR:',e);return 1
if __name__=='__main__': raise SystemExit(main())
