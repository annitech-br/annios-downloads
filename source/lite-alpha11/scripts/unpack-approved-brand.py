#!/usr/bin/env python3
import base64, hashlib, io, zipfile
from pathlib import Path
root=Path(__file__).resolve().parents[1]
parts=root/'ci/approved-brand-parts'
raw=base64.b64decode(''.join(p.read_text() for p in sorted(parts.glob('*.b64'))),validate=True)
assert hashlib.sha256(raw).hexdigest()=='46ec52159aec1cf8bdf309087ade81683b6ab76dd00a480f1477bffd88eb8734','Brand archive integrity failure'
with zipfile.ZipFile(io.BytesIO(raw)) as z:
    for line in (root/'ci/approved-brand.sha256').read_text().splitlines():
        sha,rel=line.split(maxsplit=1)
        data=z.read('patch/'+rel)
        assert hashlib.sha256(data).hexdigest()==sha,rel
        path=root/rel
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_bytes(data)
        print('Approved asset:',rel)
