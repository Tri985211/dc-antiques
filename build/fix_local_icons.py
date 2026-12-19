# -*- coding: utf-8 -*-
"""用修正后的 vtex 重新解 base_data 里那几张本地图（YCoCg 的会被改正）。"""
import base64, io, json
import numpy as np
from PIL import Image
import vpk, vtex

data = json.load(open('base_data.json', encoding='utf-8'))
V = vpk.VPK(r'E:/Program Files/Steam/steamapps/common/dota 2 beta/game/dota/pak01_dir.vpk')
loc = {f.split('/')[-1][:-11]: f for f in V.files
       if f.startswith('panorama/images/items/dark_carnival_game_mode/') and f.endswith('_png.vtex_c')}

fixed = []
for iid, uri in list(data['imgs'].items()):
    if not uri.startswith('data:'):
        continue
    base = iid[5:] if iid.startswith('item_') else iid
    short = base[3:] if base.startswith('dc_') else base
    cands = [base, short, 'dark_carnival_' + short, 'dc_' + short]
    tex = next((loc[c] for c in cands if c in loc), None)
    if not tex:
        continue
    old_im = Image.open(io.BytesIO(base64.b64decode(uri.split(',', 1)[1]))).convert('RGB')
    old = np.asarray(old_im.resize((88, 64), Image.LANCZOS)).astype(float)
    im = vtex.decode(tex).resize((88, 64), Image.LANCZOS)
    new = np.asarray(im.convert('RGB')).astype(float)
    diff = np.abs(old - new).mean()
    if diff > 20:          # 只改明显错的（YCoCg 未解码），其余保留 CDN 原图
        buf = io.BytesIO()
        im.convert('RGB').save(buf, 'WEBP', quality=80, method=6)
        data['imgs'][iid] = 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()
        fixed.append((iid, round(float(diff), 1)))

json.dump(data, open('base_data.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('重解的图:', fixed)
