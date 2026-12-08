#!/usr/bin/env python3
import base64,json,pathlib,zlib,xml.etree.ElementTree as ET
root=pathlib.Path(__file__).resolve().parents[1]
manifest=json.loads((root/"ci/visual-v2/manifest.json").read_text())
assert manifest["schema"]==1
counts={}
seen=set()
for archive in manifest["archives"]:
    payload=b"".join(base64.b64decode((root/p).read_text(),validate=True) for p in archive["parts"])
    count=0
    for e in archive["entries"]:
        path=pathlib.PurePosixPath(e["path"])
        assert not path.is_absolute() and ".." not in path.parts and path not in seen
        assert str(path).startswith(("usr/share/icons/ANNiOS/","usr/share/backgrounds/annios/panda-","usr/share/backgrounds/annios/abstract-"))
        seen.add(path)
        block=payload[e["offset"]:e["offset"]+e["length"]]
        assert len(block)==e["length"]
        data=zlib.decompress(block,-15) if e["method"]==8 else block
        assert len(data)==e["size"] and zlib.crc32(data)==e["crc32"],str(path)
        if path.suffix==".svg": ET.fromstring(data)
        if path.suffix==".jpg": assert data.startswith(b"\xff\xd8") and data.endswith(b"\xff\xd9")
        target=root/"overlay/includes.chroot"/path
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(data)
        count+=1
    counts[archive["name"]]=count
assert counts=={"icons":83,"panda":8,"abstract":6},counts
print("Visual assets restored and CRC/size verified:",counts)
