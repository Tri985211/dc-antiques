# -*- coding: utf-8 -*-
"""把 base_data.json + relics_data.json 合并进 template.html，生成单文件工具。
输出两份：
  · 迷乱奇境_古董查询.html       —— 本地双击用，带本机预设标记（owned_ids.json）
  · repo_dc_antiques/index.html  —— 线上发布用，预设为空（别人的进度不掺进去）
"""
import base64, json, os

OUT_LOCAL = '迷乱奇境_古董查询.html'
OUT_PUB = 'repo_dc_antiques/index.html'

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


def render(preset):
    return (tpl.replace('__DATA__', payload)
               .replace('__NHERO__', str(len(data['heroes'])))
               .replace('__NALL__', str(data['nall']))
               .replace('__NCOLL__', str(data['ncoll']))
               .replace('__NREL__', str(len(relics)))
               .replace('__PRESET__', json.dumps(preset, ensure_ascii=False)))


preset = []
if os.path.exists('owned_ids.json'):
    preset = [x for x in json.load(open('owned_ids.json', encoding='utf-8')) if x]

local = render(preset)
pub = render([])
open(OUT_LOCAL, 'w', encoding='utf-8').write(local)
open(OUT_PUB, 'w', encoding='utf-8').write(pub)
print('heroes', len(data['heroes']), 'ants', len(data['ants']), 'relics', len(relics),
      'imgs', len(imgs), 'size %.2f MB' % (len(local) / 1048576), 'preset', len(preset))
print('残留占位符:', local.count('__N'), local.count('__DATA__'), local.count('__PRESET__'))
