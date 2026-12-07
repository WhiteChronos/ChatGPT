"""Basic DWF6 package screening; not a rendering or conformance test."""
import argparse, pathlib, zipfile, hashlib, json
p=argparse.ArgumentParser(); p.add_argument('file'); a=p.parse_args(); f=pathlib.Path(a.file)
try:
    if f.suffix.lower()!='.dwf': raise ValueError('expected .dwf')
    with f.open('rb') as r: header=r.read(12)
    if not header.startswith(b'(DWF V06.'): raise ValueError('missing DWF6 header')
    with zipfile.ZipFile(f) as z:
        if z.testzip() is not None: raise ValueError('bad ZIP member')
        if not any(n.lower().endswith('manifest.xml') for n in z.namelist()): raise ValueError('missing manifest')
    print(json.dumps({'structural_screen':'PASS','visual_validation':'PENDING','sha256':hashlib.sha256(f.read_bytes()).hexdigest()}))
except (OSError, ValueError, zipfile.BadZipFile) as e:
    p.exit(1, f'BLOCKED: {e}\n')
