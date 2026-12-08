#!/usr/bin/env python3
import base64, io, re, sys
from pathlib import Path
from PIL import Image, ImageOps
source, capture = map(Path, sys.argv[1:])
match = re.search(r'data:image/(?:jpeg|png);base64,([A-Za-z0-9+/=]+)', source.read_text())
if not match:
    raise SystemExit('Approved raster artwork missing from SVG')
ref = Image.open(io.BytesIO(base64.b64decode(match[1], validate=True))).convert('RGB')
shot = Image.open(capture).convert('RGB')
w,h = shot.size
navy = (16,42,67)
contain = Image.new('RGB', shot.size, navy)
small = ImageOps.contain(ref, shot.size, Image.Resampling.LANCZOS)
contain.paste(small, ((w-small.width)//2,(h-small.height)//2))
variants = {'cover': ImageOps.fit(ref,shot.size,Image.Resampling.LANCZOS), 'stretch':ref.resize(shot.size,Image.Resampling.LANCZOS), 'contain':contain}
results=[]
for mode,expected in variants.items():
    distances=[]
    for y in range(int(h*.12),int(h*.88),max(1,h//120)):
        for x in range(int(w*.16),int(w*.96),max(1,w//160)):
            p=expected.getpixel((x,y))
            if sum(abs(a-b) for a,b in zip(p,navy))/3 < 24: continue
            q=shot.getpixel((x,y))
            distances.append(sum(abs(a-b) for a,b in zip(p,q))/3)
    if len(distances)<300: continue
    close=sum(d<40 for d in distances)/len(distances)
    mae=sum(distances)/len(distances)
    results.append((close,mae,mode,len(distances)))
if not results: raise SystemExit('Not enough non-background artwork samples')
close,mae,mode,n=max(results,key=lambda v:(v[0],-v[1]))
print(f'Approved artwork comparison: mode={mode}, pixels={n}, agreement={close:.3f}, mean_error={mae:.2f}')
if close<.72 or mae>42: raise SystemExit('Rendered desktop differs from approved panda/logo artwork')
