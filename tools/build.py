"""content/*.json + tools/src/map.svg  ->  HTML pages.  Run:  python3 tools/build.py"""
import hashlib, json, os, re, shutil
from html import escape as h
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load = lambda n: json.load(open(f'{ROOT}/content/{n}.json', encoding='utf-8'))
projects, career, about = load('projects'), load('career'), load('about')
CATS = {'museum': ('MUSEUM', '박물관'), 'popup': ('POP-UP', '팝업'), 'event': ('EVENT', '이벤트')}
VER = hashlib.md5(b''.join(open(f'{ROOT}/assets/{f}', 'rb').read() for f in ('css/style.css', 'js/main.js', 'js/work.js'))).hexdigest()[:8]  # new address after every design change, so browsers don't show the old one
SITE = '백혜미 | 공간 · 전시 디자이너'

def page(path, title, body, active='', cls='', js='', image='assets/img/og.png'):
    up = '../' * path.count('/')
    wide = 'wide' if active == 'WORK' else ''
    nav = ''.join(f'<a data-t="{k}" href="{up}{u}"{" aria-current=page" if k == active else ""}>{k}</a>' for k, u in
                  [('MAIN', ''), ('WORK', 'work/'), ('ABOUT', 'about/'), ('CAREER', 'career/')])
    nav = nav.replace('href=""', 'href="./"')
    top = '' if active == 'MAIN' else f'<nav class="nav {wide}" aria-label="메뉴">{nav}</nav>'
    out = f'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{h(title)}</title>
<meta name="description" content="공간 · 전시 디자이너 백혜미의 포트폴리오. 박물관 전시, 팝업, 이벤트 공간 작업을 모았습니다.">
<meta property="og:title" content="{h(title)}">
<meta property="og:type" content="website">
<meta property="og:image" content="https://baekhyemi.github.io/BAEKHYEMI2027/{image}">
<link rel="icon" href="{up}assets/img/favicon.svg">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@300;500;600;700;800;900&display=swap">
<link rel="stylesheet" href="{up}assets/css/style.css?v={VER}">
</head>
<body class="{cls}">
{top}{body}{f'<script src="{up}assets/js/{js}?v={VER}"></script>' if js else ''}
</body>
</html>
'''
    full = f'{ROOT}/{path}index.html'
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, 'w', encoding='utf-8').write(out)

def heading(en, kr): return f'<h1 class="title"><span lang="en">{en}</span> <small>{kr}</small></h1>'

# ---------- main map ----------
SPOTS = [  # svg group id, key, link, label EN, KR
    ('museum', 'museum', 'work/#museum', 'MUSEUM', '박물관'),
    ('popup-booth', 'popup', 'work/#popup', 'POPUP', '팝업'),
    ('event-pagoda-tents', 'event', 'work/#event', 'EVENT', '이벤트'),
    ('roundabout-tree', 'all', 'work/', 'ALL', '전체'),
    ('word-sculpture-shape-the-space-1', 'about', 'about/', 'ABOUT', '소개'),
    ('career-signpost', 'career', 'career/', 'CAREER', '경력')]
BOX = {'museum': (306.1, 1.5, 458.7, 149.9), 'popup': (108.4, 114.1, 226.1, 246.4), 'event': (591.4, 66.5, 717.6, 185.5),
       'all': (384.4, 194.3, 457.4, 297.8), 'about': (523.5, 213, 615.3, 284), 'career': (623.6, 238.4, 652.2, 289.4)}
SIL = json.load(open(f'{ROOT}/tools/src/silhouettes.json'))
SCULPT = 1.2                       # SHAPE THE SPACE size
SCULPT_AT = (569.4, 283.7)         # scaled from the middle of its bottom edge
SCULPT_MOVE = (0, 0)

def slim(m):
    """2 decimals, drop repeated points."""
    d = re.sub(r'-?\d+\.\d+', lambda x: f'{float(x[0]):.2f}'.rstrip('0').rstrip('.'), m[1])
    out, last = [], None
    for seg in re.findall(r'[A-Za-z][^A-Za-z]*', d):
        seg = seg.strip()
        pt = seg[1:].strip()
        if seg[0] == 'L' and pt == last: continue
        out.append(seg)
        last = ' '.join(pt.split()[-2:]) if pt else None
    return f' d="{"".join(out)}"'

def group_span(svg, gid):
    a = svg.index(f'<g id="{gid}">'); depth = 0
    for m in re.finditer(r'<g[ >]|</g>', svg[a:]):
        depth += 1 if m[0] != '</g>' else -1
        if depth == 0: return a, a + m.end()

def build_map():
    svg = open(f'{ROOT}/tools/src/map.svg', encoding='utf-8').read()
    svg = re.sub(r' d="([^"]*)"', slim, svg)
    svg = re.sub(r' stroke="#141414" stroke-width="0.5" stroke-linejoin="round" stroke-linecap="round"', '', svg)
    svg = svg.replace(' fill="#FFFFFF"', ' class="w"')
    for gid, key, url, en, kr in SPOTS:
        a, b = group_span(svg, gid); g = svg[a:b]
        x0, y0, x1, y1 = BOX[key]
        g = f'<path class="fill" d="{SIL[key]}"/>' + g      # whole shape behind the lines: colours windows and openings on hover
        if key == 'about':
            cx, cy = SCULPT_AT; mx, my = SCULPT_MOVE
            g = f'<g transform="translate({cx+mx:.2f} {cy+my:.2f}) scale({SCULPT}) translate({-cx} {-cy})" stroke-width="{0.5/SCULPT:.3f}">{g}</g>'
        hit = f'<rect class="hit" x="{x0}" y="{y0}" width="{x1-x0:.1f}" height="{y1-y0:.1f}"/>' if key in ('about', 'career') else ''
        g = f'<a class="spot" data-key="{key}" href="{url}" aria-label="{en} {kr}">{hit}{g}</a>'
        svg = svg[:a] + g + svg[b:]
    svg = re.sub(r'>\s+<', '><', svg)
    return svg.replace('<svg ', '<svg class="map" role="group" aria-label="포트폴리오 지도" stroke="#141414" stroke-width="0.5" stroke-linejoin="round" stroke-linecap="round" ', 1).replace(' width="850" height="499"', '', 1)

def menu(cls, en, kr, rows):
    li = ''.join(f'<li><a href="{u}" data-key="{k}"><b>{n}</b><span lang="en">{e}</span><i>{r}</i></a></li>' for n, k, u, e, r in rows)
    return f'<section class="menu {cls}"><h2><span lang="en">{en}</span><i>{kr}</i></h2><ul>{li}</ul></section>'
page('', SITE, f'''<main class="stage">
<header class="brand"><h1><svg class="logo" viewBox="0 0 372 60" role="img" aria-label="BAEK HYE MI"><defs><linearGradient id="lg" x1="0" y1="10" x2="0" y2="52" gradientUnits="userSpaceOnUse"><stop offset=".1" stop-color="#C4E3D7"/><stop offset="1" stop-color="#EAF68A"/></linearGradient></defs><text class="edge" x="4" y="49">BAEK HYE MI</text><text x="3" y="48" fill="url(#lg)">BAEK HYE MI</text></svg></h1><p>SPACE · EXHIBITION DESIGN PORTFOLIO</p></header>
<div class="mapbox">{build_map()}</div>
<nav class="menus" aria-label="메뉴">
{menu('work', 'WORK', '작업', [('00','all','work/','ALL','전체'),('01','museum','work/#museum','MUSEUM','박물관'),('02','popup','work/#popup','POPUP','팝업'),('03','event','work/#event','EVENT','이벤트')])}
{menu('info', 'INFO', '정보', [('04','about','about/','ABOUT','소개'),('05','career','career/','CAREER','경력')])}
</nav>
</main>''', 'MAIN', 'home', 'main.js')

# ---------- work list ----------
def card(p):
    tag = f'<span class="tag">{CATS[p["cat"]][0]}</span>'
    txt = f'<div class="cap"><div><h2>{h(p["title"])}</h2><p>{h(p["sub"])}</p></div>{tag}</div>'
    if p.get('soon'):
        return f'<li data-cat="{p["cat"]}"><div class="card soon"><div class="pic"><img src="../assets/img/line-{p["cat"]}.svg" alt=""><span>COMING SOON</span></div>{txt}</div></li>'
    return f'<li data-cat="{p["cat"]}"><a class="card" href="{p["id"]}/"><div class="pic"><img src="../assets/img/work/{p["id"]}/thumb.webp" alt="" loading="lazy"></div>{txt}</a></li>'
chips = ''.join(f'<a href="#{k}" data-cat="{k}">{e}</a>' for k, e in [('all', 'ALL')] + [(k, v[0]) for k, v in CATS.items()])
page('work/', f'WORK | {SITE}', f'''<main class="wide">
{heading('WORK', '<span id="cat-kr">전체</span>')}
<div class="chips" role="group" aria-label="분류">{chips}</div>
<ul class="cards">{''.join(map(card, projects))}</ul>
</main>''', 'WORK', 'sub', 'work.js')

# ---------- project pages ----------
real = [p for p in projects if not p.get('soon')]
if os.path.isdir(f'{ROOT}/work'):
    for d in os.listdir(f'{ROOT}/work'):
        if d.isdigit(): shutil.rmtree(f'{ROOT}/work/{d}')
ICON = ['미팅 및 협의', '공간 디자인', '3D MAX', '도면 작성', '그래픽', '발주', '현장 감리', '샵드로잉']
for i, p in enumerate(real):
    b = f'../../assets/img/work/{p["id"]}/'
    rows = ''
    for r in p['images']:
        ims = ''.join(f'<img src="{b}{f}" width="{s[0]}" height="{s[1]}" alt="" loading="lazy">' for f, s in zip(r['files'], r['sizes']))
        rows += f'<div class="row {"pair" if len(r["files"]) > 1 else ""} {r["side"]}">{ims}</div>'
    icons = ''.join(f'<img src="../../assets/img/icon/{n}.webp" width="61" height="80" alt="{ICON[n-1]}">' for n in p['icons'])
    prev, nxt = real[i-1], real[(i+1) % len(real)]
    page(f'work/{p["id"]}/', f'{p["title"]} | {SITE}', f'''<main class="wide project">
<a class="back" href="../#{p['cat']}">← {CATS[p['cat']][0]} <i>{CATS[p['cat']][1]}</i></a>
<img class="hero" src="{b}main.webp" width="{p['size'][0]}" height="{p['size'][1]}" alt="{h(p['title'])} 전경">
<header class="desc"><div><h1>{h(p['title'])}</h1><p>{h(p['sub'])}</p></div>
<div class="meta">{''.join(f'<p>{h(x)}</p>' for x in p['info'])}<div class="icons">{icons}</div></div></header>
<div class="rows">{rows}</div>
<nav class="pager" aria-label="다른 작업"><a href="../{prev['id']}/"><i>← 이전</i>{h(prev['title'])}</a><a href="../{nxt['id']}/"><i>다음 →</i>{h(nxt['title'])}</a></nav>
</main>''', 'WORK', 'sub', image=f'assets/img/work/{p["id"]}/thumb.webp')

# ---------- about ----------
def col(en, kr, items):
    li = ''.join(f'<li><time>{d}</time><p>{h(n)}{f" <small>{h(s)}</small>" if s else ""}</p></li>' for d, n, s in items)
    return f'<section><h2><span lang="en">{en}</span><i>{kr}</i></h2><ul>{li}</ul></section>'
A = about
page('about/', f'ABOUT | {SITE}', f'''<main class="narrow about">
{heading('ABOUT', '소개')}
<p class="role">SPACE · EXHIBITION DESIGNER</p>
<div class="who"><div><h2>{A['name']}</h2><p class="en">{A['nameEn']}</p><p class="birth">{A['birth']}</p></div><p class="headline">{'<br>'.join(map(h, A['headline']))}</p></div>
<dl class="contact"><div><dt>MOBILE</dt><dd><a href="tel:{A['mobile'].replace(' ', '')}">{A['mobile']}</a></dd></div><div><dt>EMAIL</dt><dd><a href="mailto:{A['email']}">{A['email']}</a></dd></div></dl>
<div class="cols">{col('EDUCATION', '학력', A['education'])}{col('LICENSE', '자격증', A['license'])}{col('CAREER', '경력', A['career'])}</div>
</main>''', 'ABOUT', 'sub')

# ---------- career ----------
def row(r):
    d, t, s, tag, pid = r
    en = ' class="long"' if len(re.findall('[가-힣]', t)) > 20 else '' if re.search('[가-힣]', t) else ' class="en"'
    inner = f'<time>{d}</time><p{en}>{h(t)}{f"<small>/ {h(s)}</small>" if s else ""}</p><span class="tag">{tag}</span>'
    return f'<li><a href="../work/{pid}/">{inner}</a></li>' if pid else f'<li><div>{inner}</div></li>'
tickets = ''.join(f'''<section class="ticket{' now' if c.get('now') else ''}"><div class="stub"><b>{c['set']}</b><p>{c['from']}<br> <span>- {c['to']}</span></p></div>
<div class="body"><h2>{c['name']} <small>{c['en']}</small></h2><div class="lists{' two' if len(c['cols']) > 1 else ''}">{''.join('<ul>' + ''.join(map(row, l)) + '</ul>' for l in c['cols'])}</div></div></section>''' for c in career)
page('career/', f'CAREER | {SITE}', f'<main class="narrow career">{heading("CAREER", "경력")}{tickets}</main>', 'CAREER', 'sub')
print('built', len(real), 'project pages')
