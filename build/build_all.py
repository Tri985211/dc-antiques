# -*- coding: utf-8 -*-
"""把 base_data.json + relics_data.json 合并进 template.html，生成新的单文件工具。"""
import base64, json, os

BASE = 'D:/Tri-文档/科普图/迷乱奇境_古董查询.html'   # 旧版（作为基线）
OUT_LOCAL = '迷乱奇境_古董查询.html'

tpl = open('template.html', encoding='utf-8').read()
data = json.load(open('base_data.json', encoding='utf-8'))
rd = json.load(open('relics_data.json', encoding='utf-8'))

imgs = data['imgs']
relics = []
used_heroes = set()
for r in rd['relics']:
    key = None
    if r.get('img') and os.path.exists(r['img']):
        key = 'rl_' + r['id']
        b = open(r['img'], 'rb').read()
        imgs[key] = 'data:image/webp;base64,' + base64.b64encode(b).decode()
    relics.append({'id': r['id'], 'n': r['n'], 'c': r['c'], 'e': r['e'], 'h': r['h'], 'r': r['r'],
                   'act': r['act'], 'dis': r['dis'], 'np': r['np'], 'img': key})
    if r['h']:
        used_heroes.add(r['h'])

data['relics'] = relics
data['rhero'] = {k: rd['heroes'].get(k, k) for k in used_heroes}
data['nrel'] = len(relics)

payload = json.dumps(data, ensure_ascii=False, separators=(',', ':'))
out = (tpl.replace('__DATA__', payload)
          .replace('__NHERO__', str(len(data['heroes'])))
          .replace('__NALL__', str(data['nall']))
          .replace('__NCOLL__', str(data['ncoll']))
          .replace('__NREL__', str(len(relics))))
open(OUT_LOCAL, 'w', encoding='utf-8').write(out)
print('heroes', len(data['heroes']), 'ants', len(data['ants']), 'relics', len(relics),
      'imgs', len(imgs), 'size %.2f MB' % (len(out) / 1048576))
print('残留占位符:', out.count('__N'), out.count('__DATA__'))
