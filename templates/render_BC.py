# 사용법: python3 render_BC.py content.json out_dir B|C  (B=라이트 에디토리얼, C=레트로 앰버 LED)
import json, sys, os, html
from playwright.sync_api import sync_playwright
C=json.load(open(sys.argv[1],encoding='utf-8')); OUT=sys.argv[2]; T=sys.argv[3]; os.makedirs(OUT,exist_ok=True)
E=lambda s: html.escape(str(s))
BASE="*{margin:0;padding:0;box-sizing:border-box}body{width:1080px;height:1350px;font-family:'Noto Sans CJK KR',sans-serif;overflow:hidden;word-break:keep-all;position:relative}"
# B타입: 라이트 에디토리얼 — 아이보리 배경, 검정 글씨, 오렌지 포인트, 좌측 큰 번호
CSS_B="""
body{background:#f4efe6;color:#151515}
.wrap{height:100%;padding:90px 90px 80px;display:flex;flex-direction:column}
.top{display:flex;justify-content:space-between;font-size:28px;font-weight:700;letter-spacing:1px;border-bottom:4px solid #151515;padding-bottom:22px}
.mid{margin:auto 0;display:flex;flex-direction:column}
.num{font-size:150px;font-weight:900;line-height:1;color:#ff5a1f;letter-spacing:-6px}
.kicker{margin-top:18px;font-size:32px;font-weight:700;color:#ff5a1f;display:flex;align-items:center;gap:16px}
.kicker:before{content:'';width:60px;height:4px;background:#ff5a1f}
h1{margin-top:26px;font-size:84px;line-height:1.2;font-weight:900;letter-spacing:-3px}
h1 em{font-style:normal;background:linear-gradient(transparent 58%,#ffb38f 58%)}
.body{margin-top:34px;font-size:38px;line-height:1.6;color:#4a4a4a;font-weight:500}
ul{margin-top:40px;list-style:none;border-top:2px solid #151515}
li{display:flex;gap:28px;padding:28px 4px;border-bottom:2px solid #151515;font-size:40px;font-weight:500}
li b{color:#ff5a1f;font-weight:900}
.foot{display:flex;justify-content:space-between;font-size:26px;color:#777;font-weight:500}
.cover{background:#ff5a1f;color:#fff}.cover .top{border-color:#fff}
.cover h1{font-size:112px}.cover h1 em{background:none;color:#151515}
.cover .kicker{color:#fff}.cover .kicker:before{background:#fff}.cover .body{color:#fff;font-size:42px}.cover .foot{color:#ffe2d4}
.end{background:#151515;color:#f4efe6}.end .top{border-color:#f4efe6}.end h1 em{background:none;color:#ff5a1f}.end .body{color:#bbb}
.cta{margin-top:50px;align-self:flex-start;background:#ff5a1f;color:#fff;font-size:38px;font-weight:700;padding:24px 40px}
"""
# C타입: 레트로 앰버 LED — 검정 배경, 앰버 도트, 카드형 패널, 큰 아웃라인 숫자
CSS_C="""
body{background:#0d0b08;color:#fff4dc}
body:before{content:'';position:absolute;inset:0;background-image:radial-gradient(circle,rgba(255,176,0,.10) 3px,transparent 3.5px);background-size:22px 22px}
.wrap{position:relative;height:100%;padding:80px;display:flex;flex-direction:column}
.top{display:flex;justify-content:space-between;align-items:center;font-size:28px;font-weight:700;color:#ffb000}
.top .pg{border:3px solid #ffb000;border-radius:12px;padding:6px 18px}
.mid{margin:auto 0;display:flex;flex-direction:column;background:rgba(255,176,0,.06);border:3px solid rgba(255,176,0,.45);border-radius:40px;padding:64px 60px}
.kicker{font-size:30px;font-weight:900;color:#0d0b08;background:#ffb000;align-self:flex-start;padding:8px 22px;border-radius:10px}
h1{margin-top:30px;font-size:80px;line-height:1.22;font-weight:900;letter-spacing:-2px}
h1 em{font-style:normal;color:#ffb000;text-shadow:0 0 22px rgba(255,176,0,.75)}
.body{margin-top:30px;font-size:38px;line-height:1.6;color:#d9c9a8;font-weight:500}
ul{margin-top:40px;list-style:none;display:flex;flex-direction:column;gap:18px}
li{display:flex;align-items:center;gap:26px;font-size:38px;font-weight:500}
li b{flex:none;width:86px;height:86px;border-radius:50%;border:3px solid #ffb000;color:#ffb000;display:flex;align-items:center;justify-content:center;font-size:34px;font-weight:900}
.foot{margin-top:40px;display:flex;justify-content:center;gap:14px}
.foot i{width:22px;height:22px;border-radius:50%;background:#3a2f1a}.foot i.on{background:#ffb000;box-shadow:0 0 14px #ffb000}
.cover .mid{background:none;border:none;padding:0}
.cover h1{font-size:110px}.cover .body{font-size:42px}
.sw{display:flex;gap:16px;margin-top:56px}.sw span{flex:1;height:26px;border-radius:13px}
.end h1{font-size:76px}
.cta{margin-top:44px;align-self:flex-start;border:3px solid #ffb000;color:#ffb000;font-size:36px;font-weight:700;padding:20px 36px;border-radius:999px}
"""
cards=C['cards']; n=len(cards); brand=E(C.get('brand',''))
def page(i,c):
    kind='cover' if i==0 else ('end' if i==n-1 else '')
    t=E(c.get('title','')).replace('[','<em>').replace(']','</em>').replace('\n','<br>')
    b=E(c.get('body','')).replace('\n','<br>')
    lis=''.join(f'<li><b>{E(x["k"])}</b><span>{E(x["v"])}</span></li>' for x in c.get('points',[]))
    inner=''
    if T=='B' and kind=='': inner+=f'<div class="num">{i:02d}</div>'
    inner+=f'<div class="kicker">{E(c.get("kicker",""))}</div><h1>{t}</h1>'
    if b: inner+=f'<div class="body">{b}</div>'
    if lis: inner+=f'<ul>{lis}</ul>'
    if T=='C' and kind=='cover': inner+='<div class="sw">'+''.join(f'<span style="background:{x}"></span>' for x in ['#ff3b30','#ffb000','#34c759','linear-gradient(90deg,#ff3b30,#ffb000,#34c759,#00c7ff,#7a5cff)'])+'</div>'
    if kind=='end' and c.get('cta'): inner+=f'<div class="cta">{E(c["cta"])}</div>'
    if T=='B':
        top=f'<div class="top"><span>{brand}</span><span>{i+1:02d} — {n:02d}</span></div>'
        foot=f'<div class="foot"><span>{E(C.get("title",""))}</span><span>{"저장해 두세요 →" if i<n-1 else ""}</span></div>'
    else:
        top=f'<div class="top"><span>● {brand}</span><span class="pg">{i+1}/{n}</span></div>'
        foot='<div class="foot">'+''.join('<i class="on"></i>' if j==i else '<i></i>' for j in range(n))+'</div>'
    return f'<html><head><meta charset="utf-8"><style>{BASE}{CSS_B if T=="B" else CSS_C}</style></head><body class="{kind}"><div class="wrap">{top}<div class="mid">{inner}</div>{foot}</div></body></html>'
with sync_playwright() as p:
    br=p.chromium.launch(); pg=br.new_page(viewport={'width':1080,'height':1350})
    for i,c in enumerate(cards):
        pg.set_content(page(i,c)); pg.wait_for_timeout(150)
        pg.screenshot(path=os.path.join(OUT,f'{i+1:02d}.jpg'),type='jpeg',quality=92)
    br.close()
