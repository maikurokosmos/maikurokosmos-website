"""The texts of content/ and the performance sheet, as the pages need them. Used by home.py, pages.py and desk.py."""
import json,re,html,csv,io,os,sys,pathlib,urllib.request
ROOT=pathlib.Path(__file__).resolve().parent.parent
E=html.escape;LG=('zh','en')
T={}
for q in json.loads((ROOT/'.build/pages.json').read_text(encoding='utf-8')):
  if not q['meta'].get('draft'):T.setdefault(q['path'],{'folder':q['folder']})[q['lang']]=q
# a text in one language is shown in both
for v in T.values():
  for a,b in(LG,LG[::-1]):v.setdefault(a,v.get(b))
def meta(p,l): return T[p][l]['meta']
def both(p,k,d=''): return [meta(p,l).get(k) or d for l in LG]
SECTIONS=('tech','linguistics','music')
HP='linguistics/readings/harry-potter'
def folders(sec): return [f'{sec}/{u}' for u in meta(sec,'en')['folders']]
LABEL={'adaptation':('填词','lyric adaptation'),'original':('作词','original lyrics'),'korean':('韩语','korean'),'mandarin':('汉语普通话','chinese mandarin'),'cantonese':('粤语','cantonese'),'japanese':('日语','japanese'),'english':('英语','english')}
KD=json.JSONDecoder().raw_decode(h:=(ROOT/'src/home.html').read_text(encoding='utf-8'),h.index('window.KDATA={')+13)[0] # the saved Hugging Face numbers; the browser fetches fresh ones
def day(p):
  m=meta(p,'en');d=str(KD['sets'][m['live']]['updated'] if m.get('live') else m.get('date') or meta(p,'zh').get('date') or '')
  if not re.fullmatch(r'\d{4}-\d\d-\d\d',d):sys.exit(f'content/{p}: the header needs  date: "2026-12-31"')
  return d
def label(p,i): m=meta(p,LG[i]);return m.get('name') or m.get('title') or sys.exit(f'content/{p}: the header needs a title')
def book(p): return int(p[len(HP)+1:].split('-')[0])
def chapter(p,i): n=meta(p,'en').get('chapter');return (f'第{n}章：' if i==0 else f'chapter {n}: ')+label(p,i)
# articles: every text that is not a folder
ARTICLES=[p for p,v in T.items() if not v['folder'] and p.split('/')[0] in SECTIONS and not p.startswith('music/performances/')]
for p in ARTICLES:
  if not p.startswith(HP+'/') and p.rsplit('/',1)[0] not in folders(p.split('/')[0]):sys.exit(f'content/{p}: articles go into one of the folders of a section')
ARTICLES.sort(key=day,reverse=True)
def within(f): return sorted((p for p in ARTICLES if p.startswith(f+'/')),key=lambda p:meta(p,'en').get('order',99))
CHAPTERS=sorted((p for p in ARTICLES if p.startswith(HP+'/')),key=lambda p:(book(p),meta(p,'en')['chapter']))
def tags(p,i):
  m=meta(p,LG[i]);return [LABEL.get(k,(k,k))[i] for k in [m['type'],*m.get('languages',[])]] if m.get('type') else m.get('tags',[])
def short(p,i): m=meta(p,LG[i]);return m.get('abstract') or m.get('blurb') or ''
def zday(d): return '%d年%d月%d日'%tuple(map(int,d.split('-')))
def tg(c,p,i): return ''.join(f'<span class="{c}">{E(t)}</span>' for t in tags(p,i))
def shell(p,i):
  """one page, in the markup that pages.py and desk.py read"""
  l=LG[i];m=meta(p,l);v=T[p][l];o=f'<h1>{E(m.get("title",""))}</h1>';n=p.count('/')
  if m.get('lead'):o+=f'<p class="lead">{E(m["lead"])}</p>'
  if p in SECTIONS:
    o+=''.join(f'<a class="sub-card" href="/{u}">{E(label(u,i))}</a>' for u in folders(p))
    for a in ARTICLES:
      if not a.startswith(p+'/') or meta(a,'en').get('latest')is False:continue
      hp=a.startswith(HP+'/');t=label(HP,i)+('：',': ')[i]+label(a,i) if hp else label(a,i)
      o+=f'<div class="feed-item"><a href="/{a}"></a><span class="feed-chip">{E(label("/".join(a.split("/")[:2]),i))}</span><time class="feed-date">{zday(day(a))}</time><b class="feed-title">{E(t)}</b>'+(f'<p class="feed-blurb">{E(m2)}</p>' if (m2:=meta(a,l).get('blurb')) and not hp else '')+tg('feed-tag',a,i)+'</div>'
  elif p=='linguistics/readings':
    o+=f'<a class="series-card" href="/{HP}"><b class="series-title">{E(label(HP,i))}</b><span class="series-chip">{("系列 · %d 本书","series · %d books")[i]%len(meta(HP,l)["books"])}</span>{tg("tag",HP,i)}</a>'
  elif p==HP:
    o+=f'<div class="hp-intro">{v["html"]}</div>'
    for k,b in enumerate(m['books'],1):
      ch=[c for c in CHAPTERS if book(c)==k]
      o+=f'<div class="hp-book"><i class="hp-no">{k}</i><b class="hp-name">{E(b)}</b>'+(''.join(f'<a class="hp-chapter" href="/{c}">{E(chapter(c,i))}</a>' for c in ch) or f'<p class="hp-empty">{("即将上线","coming soon")[i]}</p>')+'</div>'
  if v['folder'] and n==1:
    for a in within(p):
      if a.startswith(HP+'/'):continue
      ma=meta(a,l)
      if ma.get('type'):o+=f'<a class="work-row" href="/{a}"><b class="work-title">{E(label(a,i))}</b><time class="work-date">{zday(day(a))}</time><p class="work-original">{E(ma.get("original",""))}</p>{tg("tag",a,i)}</a>'
      else:o+=f'<a class="ds-card{" ds-card--off" if ma.get("discontinued") else ""}" href="/{a}">'+(f'<span class="ds-chip">{E(ma["chip"])}</span>' if ma.get('chip') else '')+f'<time class="ds-date">{zday(day(a))}</time><b class="ds-title">{E(label(a,i))}</b><p class="ds-blurb">{E(ma.get("blurb",""))}</p>{tg("tag",a,i)}</a>'
    if not re.search('"(ds-card|work-row|series-card)',o):o+=f'<div class="ph-card"><b class="ph-badge">{("即将上线","coming soon")[i]}</b><p>{("这个子板块正在筹备中，发布后内容会显示在这里。","This subsection is being prepared. Posts and works will appear here once published.")[i]}</p></div>'
  if not v['folder'] and p!='about':
    if p.startswith(HP+'/'):o+=f'<p class="art-kicker">{E(meta(HP,l)["books"][book(p)-1])} · {("第%s章","chapter %s")[i]%m["chapter"]}</p>'
    elif m.get('original'):o+=f'<p class="art-kicker">{E(m["original"])}</p>'
    o+=f'<time class="art-date">{zday(day(p))}</time><div class="art-tags">{tg("tag",p,i)}</div><article class="prose">{v["html"]}</article>'
  return f'<main>{o}</main>'

# ---------- performances: the Google Sheet, read at every build ----------
SHEET='https://docs.google.com/spreadsheets/d/1kQXCD8_uXat1OiW0aqr7y7_YKAPKn0mtyd-ZV_jz4Is/export?format=csv&gid=0'
COPY=ROOT/'content/music/performances/sheet-copy.csv' # the last copy that worked, used when Google can't be reached
def sheet():
  c=ROOT/'.build/sheet.csv' # read once in a build
  if not c.exists():c.write_bytes(fetch().encode())
  return [{k:(v or '').strip() for k,v in r.items() if k} for r in csv.DictReader(io.StringIO(c.read_text(encoding='utf-8')))]
def fetch():
  own=os.environ.get('SHEET_URL')
  for u in [own] if own else [SHEET,SHEET.replace('export?format=csv','gviz/tq?tqx=out:csv')]: # two ways to the same sheet
    try:
      t=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=25).read().decode('utf-8-sig')
      assert 'title_en' in t.split('\n',1)[0],'the answer is not the sheet; is it still shared with "anyone with the link"?'
      print('performances: from the Google Sheet')
      if not own and not os.environ.get('VERCEL'):COPY.write_bytes(t.encode())
      return t
    except Exception as e:print('performances: the Google Sheet could not be read ->',e)
  print('performances: using the saved copy');return COPY.read_text(encoding='utf-8-sig')
def iso(s):
  if m:=re.fullmatch(r'(\d\d?)/(\d\d?)/(\d{4})',s):return '%s.%02d.%02d'%(m[3],int(m[1]),int(m[2]))
  if m:=re.fullmatch(r'(\d{4})-(\d\d?)-(\d\d?)',s):return '%s.%02d.%02d'%(m[1],int(m[2]),int(m[3]))
def clock(s):
  m=re.fullmatch(r'(\d\d?):(\d\d)(?::\d\d)?\s*([AaPp][Mm])?',s)
  return '%02d:%s'%(int(m[1])%12+12*(m[3].lower()=='pm') if m[3] else int(m[1]),m[2]) if m else s
fix=lambda t:t.replace('ochestra','orchestra').replace('Ochestra','Orchestra').replace('Freiren','Frieren')
url=lambda u:u if re.match(r'https?://',u) else ''
PERF=[]
for r in sheet():
  g=lambda k:fix(r.get(k,''));t=[g('title_zh') or g('title_en'),g('title_en') or g('title_zh')];d=iso(g('date'))
  if not t[1]:continue
  if not d:print('performances: skipped, no readable date:',t[1]);continue
  s=re.sub(r'[^a-z0-9]+','-',t[1].lower()).strip('-') or 'performance-'+d.replace('.','-')
  while s in [x['slug'] for x in PERF]:s+='-'+d.replace('.','-')
  c=re.sub(r'\s+','-',g('category').lower());k='music/'+c;w=T.get('music/performances/'+s)
  full=[g('description_zh') or g('description_en'),g('description_en') or g('description_zh')]
  one=[(w and w[l]['meta'].get('summary')) or re.split(r'(?<=[。！？])|(?<=[.!?])\s',full[i])[0] for i,l in enumerate(LG)]
  PERF.append(dict(d=d,time=clock(g('time')),k=[label(k,0),label(k,1)] if k in T else [c.replace('-',' ')]*2,t=t,v=[g('event_location_zh') or g('event_location_en'),g('event_location_en') or g('event_location_zh')],watch=url(g('video')),more=url(g('event_link')),s=one,
    slug=s,full=full,addr=[g('event_address_zh') or g('event_address_en'),g('event_address_en') or g('event_address_zh')],intro=[w[l]['html'] if w else '' for l in LG]))
PERF.sort(key=lambda x:x['d']);PERF.reverse()
KPERF=[{k:v for k,v in x.items() if k in('d','time','k','t','v','watch','more','s')} for x in PERF]
def ytid(u): m=re.search(r'(?:[?&]v=|youtu\.be/|/shorts/|/live/)([\w-]{11})',u or '');return m and m[1]
