# -*- coding: utf-8 -*-
import json, re, subprocess, os

R = json.load(open('relics.json', encoding='utf-8'))
LOC = r'E:/Program Files/Steam/steamapps/common/dota 2 beta/game/dota_addons/dark_carnival/resource/addon_schinese.txt'
t = open(LOC, encoding='utf-8-sig', errors='replace').read()
L = {}
for m in re.finditer(r'^\s*"([^"]+)"\s+"((?:[^"\\]|\\.)*)"', t, re.M):
    L.setdefault(m.group(1), m.group(2))

print('限定/禁用/不可门奖的条目:')
for k, v in R.items():
    if v.get('RelicHero') or v.get('RelicRestriction') or v.get('RelicDisabled') == '1' or v.get('RelicExcludeFromDoorPrize') == '1' or v.get('RelicActivatable') == '1':
        print('  %-40s %-10s hero=%s restr=%s dis=%s noprize=%s act=%s' % (
            k.replace('item_dark_carnival_relic_', ''), L.get('DOTA_Tooltip_ability_' + k),
            v.get('RelicHero'), v.get('RelicRestriction'), v.get('RelicDisabled'),
            v.get('RelicExcludeFromDoorPrize'), v.get('RelicActivatable')))

# CDN 覆盖测试（抽 12 个 + 全部跑一遍）
CDN = 'https://cdn.cloudflare.steamstatic.com/apps/dota2/images/dota_react/items/%s.png'
os.makedirs('cdn_relic', exist_ok=True)
ok = bad = 0
miss = []
for k, v in R.items():
    tex = (v.get('AbilityTextureName') or '')
    slug = tex.split('/')[-1].replace('item_', '', 1) if tex else k[5:]
    p = 'cdn_relic/%s.png' % slug
    if not (os.path.exists(p) and os.path.getsize(p) > 800):
        r = subprocess.run(['curl', '-s', '-m', '20', '-o', p, CDN % slug])
    good = os.path.exists(p) and os.path.getsize(p) > 800
    if good: ok += 1
    else:
        bad += 1; miss.append(k)
print('\nCDN 命中 %d / %d，缺 %d' % (ok, len(R), bad))
print('缺图样例:', miss[:10])
