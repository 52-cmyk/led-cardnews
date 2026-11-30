# 사용법: python3 render_cards.py content.json out_dir
import json, sys, os, html
from playwright.sync_api import sync_playwright
C = json.load(open(sys.argv[1], encoding='utf-8')); OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True)
E = lambda s: html.escape(str(s))
CSS = """
*{margin:0;padding:0;box-sizing:border-box}
body{width:1080px;height:1350px;font-family:'Noto Sans CJK KR','Noto Sans CJK JP',sans-serif;color:#eef3ff;
background:#0b1430;position:relative;overflow:hidden;word-break:keep-all}
.dots{position:absolute;inset:0;background-image:radial-gradient(circle,rgba(120,170,255,.16) 3px,transparent 3.5px);background-size:28px 28px}
.glow{position:absolute;width:900px;height:900px;border-radius:50%;filter:blur(120px);opacity:.55}
.g1{background:#2f6bff;top:-380px;right:-320px}.g2{background:#ff3fa4;bottom:-460px;left:-360px;opacity:.35}
.wrap{position:relative;height:100%;padding:96px 88px 88px;display:flex;flex-direction:column}
.top{display:flex;justify-content:space-between;align-items:center;font-size:30px;font-weight:700;letter-spacing:2px;color:#8fb2ff}
.page{font-size:28px;color:#8fb2ff;font-weight:500}
.mid{margin:auto 0;display:flex;flex-direction:column}
.kicker{display:inline-block;margin-top:0;padding:10px 26px;border-radius:999px;background:rgba(80,140,255,.18);border:2px solid rgba(120,170,255,.5);font-size:32px;font-weight:700;color:#9fc0ff;align-self:flex-start}
h1{margin-top:34px;font-size:86px;line-height:1.22;font-weight:900;letter-spacing:-2px}
h1 em{font-style:normal;color:#5ee3ff;text-shadow:0 0 18px rgba(94,227,255,.7)}
.body{margin-top:40px;font-size:40px;line-height:1.6;color:#c9d6f5;font-weight:500}
ul{margin-top:44px;list-style:none;display:flex;flex-direction:column;gap:22px}
li{background:rgba(255,255,255,.06);border:2px solid rgba(255,255,255,.1);border-radius:26px;padding:30px 34px;font-size:40px;line-height:1.45;font-weight:500;display:flex;gap:20px}
li b{color:#5ee3ff;font-weight:900;flex:none}
.foot{margin-top:auto;display:flex;justify-content:space-between;align-items:flex-end;font-size:28px;color:#7f93c4}
.bar{display:flex;gap:10px}.bar i{width:46px;height:10px;border-radius:5px;background:rgba(255,255,255,.18)}.bar i.on{background:#5ee3ff;box-shadow:0 0 12px #5ee3ff}
.cover h1{font-size:104px}
.cover .body{font-size:44px}
.cover .kicker{margin-top:0}
.led{margin-top:56px;display:grid;grid-template-columns:repeat(24,1fr);gap:8px}
.led span{aspect-ratio:1;border-radius:50%;background:#1d2b55}
.led span.on{background:#5ee3ff;box-shadow:0 0 10px #5ee3ff}
.end h1{font-size:80px}
.cta{margin-top:50px;font-size:40px;font-weight:700;color:#0b1430;background:#5ee3ff;border-radius:999px;padding:24px 40px;align-self:flex-start}
"""
def led():
    import random; r = random.Random(C.get('title',''))
    return '<div class="led">' + ''.join('<span class="on"></span>' if r.random()<.35 else '<span></span>' for _ in range(24*4)) + '</div>'
cards = C['cards']; n = len(cards); brand = E(C.get('brand','LED 전광판 이야기'))
def page(i, c):
    bar = '<div class="bar">' + ''.join('<i class="on"></i>' if j==i else '<i></i>' for j in range(n)) + '</div>'
    kind = 'cover' if i==0 else ('end' if i==n-1 else '')
    t = E(c.get('title','')).replace('[', '<em>').replace(']', '</em>').replace('\n','<br>')
    b = E(c.get('body','')).replace('\n','<br>')
    lis = ''.join(f'<li><b>{E(x.get("k","✓"))}</b><span>{E(x.get("v",""))}</span></li>' for x in c.get('points',[]))
    inner = f'<div class="kicker">{E(c.get("kicker",""))}</div>' if c.get('kicker') else ''
    inner += f'<h1>{t}</h1>'
    if b: inner += f'<div class="body">{b}</div>'
    if lis: inner += f'<ul>{lis}</ul>'
    if kind=='cover': inner += led()
    if kind=='end' and c.get('cta'): inner += f'<div class="cta">{E(c["cta"])}</div>'
    return f'''<html><head><meta charset="utf-8"><style>{CSS}</style></head><body class="{kind}"><div class="dots"></div><div class="glow g1"></div><div class="glow g2"></div>
<div class="wrap"><div class="top"><span>{brand}</span><span class="page">{i+1:02d} / {n:02d}</span></div><div class="mid">{inner}</div>
<div class="foot"><span>{E(C.get("handle",""))}</span>{bar}</div></div></body></html>'''
with sync_playwright() as p:
    br = p.chromium.launch(); pg = br.new_page(viewport={'width':1080,'height':1350})
    for i,c in enumerate(cards):
        pg.set_content(page(i,c)); pg.wait_for_timeout(150)
        f = os.path.join(OUT, f'{i+1:02d}.jpg'); pg.screenshot(path=f, type='jpeg', quality=92); print(f)
    br.close()
