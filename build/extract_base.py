# -*- coding: utf-8 -*-
"""从已上线的单文件 HTML 里把「模板」和「数据」拆出来，作为后续构建的基线。"""
import json, re, shutil

SRC = r'D:/Tri-文档/科普图/迷乱奇境_古董查询.html'
shutil.copy(SRC, 'base.html')
h = open(SRC, encoding='utf-8').read()

key = 'const DATA = '
i = h.find(key) + len(key)
dec = json.JSONDecoder()
data, end = dec.raw_decode(h, i)
print('data keys:', list(data.keys()))
print('ants', len(data['ants']), 'heroes', len(data['heroes']), 'imgs', len(data['imgs']),
      'ncoll', data.get('ncoll'), 'nall', data.get('nall'))

tpl = h[:i] + '__DATA__' + h[end:]
tpl = tpl.replace('31 位英雄', '__NHERO__ 位英雄').replace('25 件可合成古董', '__NALL__ 件可合成古董')
tpl = tpl.replace('26 件计入「打造所有古董」', '__NCOLL__ 件计入「打造所有古董」')
tpl = tpl.replace('只看计入收藏（26 件）', '只看计入收藏（__NCOLL__ 件）')
tpl = tpl.replace('凑齐 26 件收藏', '凑齐 __NCOLL__ 件收藏')
print('template len', len(tpl), 'placeholders:', tpl.count('__'))
open('template.html', 'w', encoding='utf-8').write(tpl)
json.dump(data, open('base_data.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('written template.html / base_data.json')
