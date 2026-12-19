# -*- coding: utf-8 -*-
"""生成纪念品数据：中文名/效果/价格/图标 + 限定标记。输出 relics_data.json + 图标目录 relic_icons/。"""
import json, re, os, io
from PIL import Image
import vtex

R = json.load(open('relics.json', encoding='utf-8'))
LOC = r'E:/Program Files/Steam/steamapps/common/dota 2 beta/game/dota_addons/dark_carnival/resource/addon_schinese.txt'
raw = open(LOC, encoding='utf-8-sig', errors='replace').read()
L = {}
for m in re.finditer(r'^\s*"([^"]+)"\s+"((?:[^"\\]|\\.)*)"', raw, re.M):
    L.setdefault(m.group(1), m.group(2))

import vpk as _vpk
_V = _vpk.VPK(r'E:/Program Files/Steam/steamapps/common/dota 2 beta/game/dota/pak01_dir.vpk')
HN = {}
_h = _V.read('resource/localization/abilities_schinese.txt').decode('utf-8-sig', errors='replace')
for m in re.finditer(r'^\s*"npc_dota_hero_([a-z0-9_]+):n"\s+"((?:[^"\\]|\\.)*)"', _h, re.M):
    HN.setdefault(m.group(1), m.group(2))
_need = {(v.get('RelicHero') or '').replace('npc_dota_hero_', '') for v in R.values()} - {''}
print('限定英雄:', {k: HN.get(k) for k in sorted(_need)})

TILE = (21, 26, 34)


def clean(s):
    if not s:
        return ''
    s = s.replace('\\n', '\n').replace('\\"', '"').replace('%%', '%')
    s = re.sub(r'<br\s*/?>', '\n', s, flags=re.I)
    s = re.sub(r'<h1>(.*?)</h1>', r'【\1】', s, flags=re.S)
    s = re.sub(r'<[^>]+>', '', s)
    s = s.replace('&nbsp;', ' ')
    s = re.sub(r'[ \t]+', ' ', s)
    return ' | '.join(x.strip() for x in s.split('\n') if x.strip())


def fmtnum(x):
    try:
        xf = float(x)
    except Exception:
        return str(x)
    return str(int(xf)) if abs(xf - int(xf)) < 1e-9 else ('%.2f' % xf).rstrip('0').rstrip('.')


def subst(text, vals):
    def rep(m):
        k = m.group(1)
        for kk, vv in vals.items():
            if kk.lower() == k.lower():
                return fmtnum(vv)
        return m.group(0)
    return re.sub(r'%([A-Za-z0-9_]+)%', rep, text)


os.makedirs('relic_icons', exist_ok=True)
out = []
miss_icon = []
for k, v in R.items():
    short = k.replace('item_dark_carnival_relic_', '')
    name = L.get('DOTA_Tooltip_ability_' + k) or L.get('DOTA_Tooltip_Ability_' + k) or short
    desc = L.get('DOTA_Tooltip_ability_' + k + '_Description') or L.get('DOTA_Tooltip_Ability_' + k + '_Description') or ''
    av = v.get('AbilityValues') or {}
    vals = {kk: (vv if isinstance(vv, str) else vv.get('value')) for kk, vv in av.items()
            if not (isinstance(vv, dict) and 'value' not in vv)} if isinstance(av, dict) else {}
    eff = clean(subst(desc, vals))

    # 图标
    tex = v.get('AbilityTextureName') or ''
    cands = []
    if tex:
        t = tex.split('/')[-1]
        t = t[5:] if t.startswith('item_') else t
        cands.append('panorama/images/items/dark_carnival_game_mode/%s_png.vtex_c' % t)
        if tex.startswith('item_dark_carnival_game_mode/'):
            cands.append('panorama/images/items/dark_carnival_game_mode/%s_png.vtex_c' % tex.split('/', 1)[1])
    cands.append('panorama/images/items/dark_carnival_game_mode/dark_carnival_relic_%s_png.vtex_c' % short)
    # 有些纪念品直接复用技能图标：file://{images}/spellicons/xxx.png
    for m in re.finditer(r'images\}/([^"\s]+)\.png', tex or ''):
        cands.append('panorama/images/%s_png.vtex_c' % m.group(1))
    png = 'relic_icons/%s.webp' % short
    got = os.path.exists(png)
    for c in ([] if got else cands):
        try:
            im = vtex.decode(c).resize((88, 64), Image.LANCZOS)
            bg = Image.new('RGBA', im.size, TILE + (255,))
            bg.alpha_composite(im)
            bg.convert('RGB').save(png, 'WEBP', quality=80, method=6)
            got = True
            break
        except Exception:
            continue
    if not got:
        miss_icon.append(short)

    hero = (v.get('RelicHero') or '').replace('npc_dota_hero_', '')
    restr = v.get('RelicRestriction') or ''
    out.append({
        'id': short, 'n': name, 'c': int(v.get('ItemCost') or 0), 'e': eff,
        'h': hero, 'r': restr,
        'act': 1 if str(v.get('RelicActivatable')) == '1' else 0,
        'dis': 1 if str(v.get('RelicDisabled')) == '1' else 0,
        'np': 1 if str(v.get('RelicExcludeFromDoorPrize')) == '1' else 0,
        'img': ('relic_icons/%s.webp' % short) if got else None,
    })

out.sort(key=lambda x: (x['dis'], -x['c'], x['n']))
json.dump({'relics': out, 'heroes': HN}, open('relics_data.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('relics', len(out), '缺图', len(miss_icon), miss_icon[:6])
tot = sum(os.path.getsize('relic_icons/%s.webp' % r['id']) for r in out if r['img'])
print('图标总大小 %.0f KB，平均 %.1f KB' % (tot / 1024, tot / 1024 / max(1, len(out) - len(miss_icon))))
print('样例:', json.dumps(out[0], ensure_ascii=False)[:260])
print('样例2:', json.dumps(out[1], ensure_ascii=False)[:260])
