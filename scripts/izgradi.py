from pathlib import Path
from html import escape as E
from hashlib import sha256
from urllib.parse import urlparse
import json,re

root=Path(__file__).resolve().parents[1]
database=json.loads((root/'portal.json').read_text(encoding='utf-8'))
items=database['items']
courses=database['courses']
kinds={
'udzbenik':'Udžbenici i skripte','lekcije':'Lekcije i prezentacije','biljeznica':'Radne bilježnice i učenički listovi','vjezbe':'Vježbe i simulacije',
'provjere':'Provjere znanja','rjesenja':'Rješenja, ključevi i bodovanje','nastavnik':'Nastavnički materijali','plan':'Planovi i matrice ishoda'}
def he(s):return E(str(s),quote=True)
total=sum(len(c['keys']) for c in courses)
def size(n):
 if n < 1048576:return f'{round(n/1024)} kB'
 return f'{n/1048576:.1f}'.replace('.',',')+' MB'
files={}
for k,i in items.items():
 assert i['kind'] in kinds and i['title']
 href=i['href']
 if href.startswith('https://'):
  url=urlparse(href)
  assert url.netloc=='zljix.github.io' and any(url.path.startswith(x) for x in ('/labos/','/labosv2/','/zljixOS/','/SISgame/')),href
 else:
  assert re.fullmatch(r'materijali/[a-z0-9-]+/[a-z0-9-]+\.(pdf|zip|docx|pptx|xlsx|fzz|svg|html|xml)',href),href
  path=root/href
  assert path.is_file() and path.stat().st_size==i['bytes'],href
  assert sha256(path.read_bytes()).hexdigest()==i['sha256'],href
  files[href]=i['sha256']
assert len({c['id'] for c in courses}) == len(courses)
assert sum(c.get('track')!='predmet' for c in courses)==7
assert all(c['year'] in (3,4) and len(c['keys'])==len(set(c['keys'])) for c in courses)
def resource(i):
 href=i['href']
 if 'bytes' in i:
  flag=f"{href.rsplit('.',1)[1].upper()} · {size(i['bytes'])}"
 else:
  webpath=urlparse(href).path
  flag=('zljixOS' if webpath.startswith('/zljixOS/') else 'SISgame' if webpath.startswith('/SISgame/') else 'Labos')+' ↗'
 dl=' download' if href.endswith('.xml') else ''
 txt=he(i['title'])
 extra=(f'<span class="item-detail">{he(i["detail"])}</span>' if i['detail'] else '')
 return f'<li class="resource" data-kind="{he(i["kind"])}" data-label="{he(kinds[i["kind"]])}"><a href="{he(href)}"{dl}><span><span class="item-title">{txt}</span>{extra}</span><span class="format">{flag}</span></a></li>'
def card(c):
 hours=''.join(f'<span>{n} {label}</span>' for label,n in zip(('VPUP','UTR','SAU' if c['year']==3 else 'SAP'),c.get('hours',[])))
 if c.get('track')=='predmet':
  hours=f'<span>{c["year"]}. razred</span>'+ (f'<span>{he(c["fund"])}</span>' if c.get('fund') else '')
 groups=''
 for key,label in kinds.items():
  visible=[items[k] for k in c['keys'] if items[k]['kind']==key]
  if visible:groups+=f'<section class="resource-block"><h4>{label}</h4><ul>'+''.join(map(resource,visible))+'</ul></section>'
 note=f'<p class="card-note">{he(c["note"])}</p>' if c.get('note') else ''
 return f'''<article class="course" id="{he(c['id'])}" data-year="{c['year']}" data-family="{he(c['family'])}" data-short="{he(c['short'])}">
  <header class="card-head"><span class="card-badge">{he(c['short'])}</span><h3>{he(c['title'])}</h3>
  <p>{he(c['desc'])}</p><div class="hours" aria-label="Razred i planirani fond">{hours}</div></header>
  {groups}{note}
 </article>'''
def year(n,sub):
 return f'''<section class="year" id="{('treci' if n==3 else 'cetvrti')}" aria-labelledby="year-{n}"><div class="year-head"><h2 id="year-{n}">{n}. razred</h2><p>{sub}</p></div><div class="courses">
 {''.join(card(c) for c in courses if c['year']==n and c.get('track')!='predmet')}
 </div></section>'''
def subjects():
 rows=[c for c in courses if c.get('track')=='predmet']
 if not rows:return ''
 return '<section class="year subject-year" id="predmeti" aria-labelledby="year-subjects"><div class="year-head"><h2 id="year-subjects">Predmetna nastava</h2><p>Operacijski sustavi, Ugradbeni računalni sustavi i Sigurnost informacijskih sustava</p></div><div class="courses">'+''.join(map(card,rows))+'</div></section>'
shade = '<a href="#predmeti">Predmeti</a>' if any(c.get('track')=='predmet' for c in courses) else ''
opts=''.join(f'<option value="{he(k)}">{he(v)}</option>' for k,v in kinds.items())
def news_panel():
 news=database.get('news')
 if not news:return ''
 allowed={c['id'] for c in courses}
 assert all(x['id'] in allowed for x in news['courses'])
 links=''.join(f'<li><a href="#{he(x["id"])}" data-course-link>{he(x["label"])}</a></li>' for x in news['courses'])
 return f'<aside class="news" id="novosti" aria-labelledby="novosti-title"><h2 id="novosti-title">{he(news["heading"])}</h2><p>{he(news["summary"])}</p><ul>{links}</ul></aside>'
(root/'index.html').write_text(f'''<!doctype html>
<html lang="hr">
<head>
  <meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Modularna nastava | Materijali za 3. i 4. razred</title>
  <meta name="description" content="Nastavni projekti i predmeti na jednom mjestu: udžbenici, radne bilježnice, simulacije, provjere, ključevi i godišnji izvedbeni planovi.">
  <meta name="theme-color" content="#0d2533"><link rel="stylesheet" href="./assets/portal.css"><script defer src="./assets/portal.js"></script>
</head>
<body>
  <a class="skip" href="#katalog">Preskoči na katalog</a>
  <header id="vrh" class="top"><div class="wrap">
    <a class="identity" href="#vrh"><span class="mark" aria-hidden="true">M</span><span class="portal-name">Modularna nastava</span></a>
    <nav aria-label="Razredi"><a href="#treci">3. razred</a><a href="#cetvrti">4. razred</a>{shade}</nav>
  </div></header>
  <section class="hero"><div class="wrap">
    <p class="kicker">Modularni projekti i predmetna nastava</p><h1>Modularna nastava</h1>
    <p>Udžbenici, radne bilježnice, vježbe i provjere za 3. i 4. razred. Odaberi predmet ili vrstu materijala.</p>
    <div class="hero-links"><a href="#katalog">Pronađi materijal</a><a href="#katalog" data-quick="provjere">Provjere znanja</a><a href="#katalog" data-quick="rjesenja">Rješenja i ključevi</a><a href="#novosti">Što je novo?</a></div>
  </div></section>
  <main class="wrap" id="katalog">
    {news_panel()}
    <noscript><p class="nojs">Poveznice su dostupne bez JavaScripta. Za pretraživanje koristi Traži na stranici u pregledniku.</p></noscript>
    <form class="controls" role="search" aria-label="Filtriraj materijale" onsubmit="return false">
      <div class="fields">
        <label for="pretraga">Traži materijal ili predmet<input type="search" id="pretraga" autocomplete="off" maxlength="120" placeholder="npr. OS, SIS, IoT 2, udžbenik"></label>
        <label for="razred">Razred<select id="razred"><option value="">Svi razredi</option><option value="3">3. razred</option><option value="4">4. razred</option></select></label>
        <label for="vrsta">Vrsta materijala<select id="vrsta"><option value="">Sve vrste</option>{opts}</select></label>
      </div>
      <p class="status" id="rezultat" role="status">{total} poveznica · {len(courses)} skupina</p>
    </form>
    <div class="empty" id="prazno" hidden><p>Za ove filtre nema materijala.</p><button id="ponisti" type="button">Poništi filtre</button></div>
    {year(3,'IoT 1, US 1, RUO 1 i PMiRA')}
    {year(4,'IoT 2, US 2 i RUO 2')}
    {subjects()}
    <div class="banner"><strong>Praktični rad u IoT-u i US-u</strong><p><b>Vježbanje bez interneta:</b> otvori <a href="https://zljix.github.io/labos/">Labos</a> dok imaš internet. U „Status i offline” pričekaj poruku „Paket spreman za offline rad”. Zatim u istom pregledniku možeš raditi simulacije i izvesti projekt bez interneta.</p><p><b>Računi, dodjele i službene predaje:</b> <a href="https://zljix.github.io/labos/paketi/Labos_IoT_US_skolska_predaja.zip">školski paket Labosa (ZIP)</a> namijenjen je instalaciji na školski PHP/MySQL poslužitelj.</p><p>Rješenja i nastavnički ključevi ovdje su javni i odvojeni od udžbenika i učeničkih bilježnica.</p></div>
  </main>
  <footer><div class="wrap"><span>Modularna nastava · 3. i 4. razred</span><span><a href="https://github.com/zljix/modularna">Repozitorij</a> · <a href="#vrh">Na vrh</a></span></div></footer>
</body></html>
''',encoding='utf-8')
(root/'sha256.json').write_text(json.dumps(files,indent=2)+'\n',encoding='utf-8')
print(f"{len(courses)} skupina; {total} poveznica; {len(files)} jedinstvenih datoteka")
