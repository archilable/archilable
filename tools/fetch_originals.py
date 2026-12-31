#!/usr/bin/env python3
"""사진 원본을 지금 사이트 주소에서 받아 originals/ 에 둔다. 아임웹을 해지하기 전에 한 번만 돌린다.
   data/photo_sources.json: 새 파일 이름 → 지금 주소"""
import json, urllib.request
from pathlib import Path
R = Path(__file__).resolve().parent.parent
out = R / 'originals'; out.mkdir(exist_ok=True); bad = []
for name, url in json.loads((R / 'data/photo_sources.json').read_text()).items():
    f = out / name
    if f.exists():
        continue
    try:
        b = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=60).read()
        if len(b) < 5000: raise ValueError('너무 작음')
        f.write_bytes(b); print(name, len(b))
    except Exception as e:
        bad.append(name); print('실패', name, e)
print('실패', len(bad), bad)
