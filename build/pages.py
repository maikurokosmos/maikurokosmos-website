"""Builds every page except the homepage. Run by build.py, not on its own.
Texts come from content/: <page>.en.html and <page>.zh.html, a folder's own page is index.en.html and index.zh.html."""
import sys,re,json,html,copy,pathlib
from bs4 import BeautifulSoup as BS
here=pathlib.Path(__file__).parent;CT_=here.parent/'content';SRC=here.parent/'src';out=pathlib.Path(sys.argv[1]);home=(out/'index.html').read_text(encoding='utf-8')
C=json.loads((here/'chrome.json').read_text());PX=C['px'];E=html.escape
I18=dict((m[1],(json.loads('"%s"'%m[2]),json.loads('"%s"'%m[3]))) for m in re.finditer(r'"([\w.]+)":\["((?:[^"\\]|\\.)*)","((?:[^"\\]|\\.)*)"\]',home))
SLUG={'tech':'wn-tech','linguistics':'wn-ling','music':'wn-music','about':'wn-tech'}
def L(zh,en):  # both languages are in the page; the button in the bar shows one
  return E(en) if zh==en else f'<span class="L" lang="zh-CN">{E(zh)}</span><span class="L" lang="en">{E(en)}</span>'
def H(zh,en): return f'<div class="L" lang="zh-CN">{zh}</div><div class="L" lang="en">{en}</div>'
KD=json.JSONDecoder().raw_decode(home,home.index('window.KDATA={')+13)[0] # the saved Hugging Face numbers
dot=lambda d:d.replace('-','.')
TOK={'posts':f"{sum(d[2] for d in KD['days']):,}",'topics':str(len(KD['days'])),'last':dot(KD['days'][-1][0]),**{'zh:'+k:'%d年%d月%d日'%tuple(map(int,v['updated'].split('-'))) for k,v in KD['sets'].items()}}
def src(p,q):
  f=CT_/f'{p}.{q}.html';return f if f.exists() else CT_/p/f'index.{q}.html'
def load(p): return tuple(BS(re.sub(r'\{\{([\w:-]+)\}\}',lambda m:TOK[m[1]],src(p,q).read_text(encoding='utf-8')),'lxml').main for q in ('zh','en'))
def tx(pair,sel): return tuple(x.select_one(sel).get_text(' ',strip=True) if x.select_one(sel) else '' for x in pair)
def date(s):
  m=re.match(r'(\d{4}) ([A-Z][a-z]{2})\w* (\d+)',s)
  if m:s='%s年%d月%s日'%(m[1],'JanFebMarAprMayJunJulAugSepOctNovDec'.index(m[2])//3+1,m[3])
  m=re.match(r'(\d{4})年(\d+)月(\d+)日',s);return '%s.%02d.%02d'%(m[1],int(m[2]),int(m[3]))

# ---------- shared frame ----------
def bilingual(markup):
  s=BS(markup,'lxml').body
  for e in s.select('[data-i18n],[data-i18n-html]'):
    v=I18[e.get('data-i18n') or e['data-i18n-html']];e.clear();e.append(BS(L(*v),'html.parser'));[e.attrs.pop(k,None) for k in('data-i18n','data-i18n-html')]
  for i in s.select('#navText,#footText'):
    i.attrs.pop('id');z=copy.copy(i);z['src'],z['alt'],z['lang'],i['lang']='img/text-zh.png','打开我的小宇宙','zh-CN','en'
    for x in(z,i):x['class']=x.get('class',[])+['L']
    i.insert_before(z)
  return s
def frame(path,titles,desc,task,cls,main,extra=''):
  up='../'*path.count('/');sec=path.split('/')[0].replace('.html','')
  nav=bilingual(C['nav']);
  for a in nav.select('a[href="#top"]'):a['href']='index.html'
  for a in nav.select('li a'):
    a['class']=['cur'] if a['href']==sec+'.html' else []
    if a['href']==sec+'.html':a['aria-current']='true'
  foot=bilingual(C['foot']);pop=bilingual(C['pop']);start=bilingual(C['start'])
  soc=C['soc']
  menu=[(f'{p}.html',PX[i+'2'],I18['nav.'+k]) for p,i,k in(('tech','crt','tech'),('linguistics','bubble','ling'),('music','vinyl','music'),('index','house','home'),('about','smile','about'))]
  sm='<div class="smenu" id="smenu" hidden><span class="side" aria-hidden="true">MAIKUROKOSMOS</span><ul>'+''.join(f'<li><a href="{u}">{i}{L(*n)}</a></li>' for u,i,n in menu)+f'<li><hr></li><li><button type="button" data-contact>{PX["letter2"]}{L(*I18["nav.contact"])}</button></li><li><button type="button" id="smLang">{PX["globe2"]}{L("Switch to English","切换到中文")}</button></li></ul></div>'
  bar=f'<div class="taskbar">{start.decode_contents()}{sm}<a class="task" href="index.html">{PX["smile1"]}{L(*I18["tb.t1"])}</a><a class="task on here" href="#main" aria-current="page">{PX["doc1"]}<span class="nm">{L(*task)}</span></a><button type="button" class="task" data-contact>{PX["letter1"]}{L(*I18["tb.t3"])}</button><span class="tray">{"".join(C["tray"])}<span class="clock" id="clock"></span></span></div>'
  page=f'''<!DOCTYPE html>
<html lang="en" class="no-pet no-maikuro">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(titles[1])} · maikurokosmos</title>
<meta name="description" content="{E(desc)}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Dela+Gothic+One&family=ZCOOL+QingKe+HuangYou&family=ZCOOL+KuaiLe&family=Patrick+Hand&family=Noto+Sans+SC:wght@400;500;700;900&family=Space+Mono:wght@400;700&family=Silkscreen:wght@400;700&display=swap">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Source+Sans+3:ital,wght@0,400;0,700;1,400&text=%E2%80%98%E2%80%99%E2%80%9C%E2%80%9D%E2%80%A6&display=swap">
<link rel="stylesheet" href="home.css">
<link rel="stylesheet" href="pages.css">
<script>(function(){{var T={json.dumps([titles[0]+" · 打开我的小宇宙",titles[1]+" · maikurokosmos"],ensure_ascii=False).replace("</","<\\/")},s=null;try{{s=new URLSearchParams(location.search).get("lang")||localStorage.getItem("mk-lang")}}catch(e){{}}s=s||((navigator.language||"").toLowerCase().indexOf("zh")===0?"zh":"en");window.KTITLE=T;document.documentElement.lang=s==="zh"?"zh-CN":"en";document.title=T[s==="zh"?0:1]}})()</script>
</head>
<body class="sub">
<a class="skip" href="#main">{L("跳到正文","skip to content")}</a>
{nav.decode_contents()}
<main id="main" class="yellow edge wn {SLUG.get(sec,'wn-tech')} {cls}">
{main}
</main>
{foot.decode_contents()}
{bar}
{pop.decode_contents()}
<script src="pages.js"></script>
{extra}
</body>
</html>
'''
  if up: page=re.sub(r'((?:href|src)=")(?!https?:|#|data:|mailto:|\.\./)([^"]+")',lambda m:m[1]+up+m[2],page)
  f=out/path;f.parent.mkdir(parents=True,exist_ok=True);f.write_text(page,encoding='utf-8')

WB='<span class="wb" aria-hidden="true"><i data-g="gmin"></i><i data-g="gmax"></i><i data-g="gclose"></i></span>'
def win(icon,title,body,cls='',tag='div',attrs=''):
  return f'<{tag} class="win {cls}" {attrs}><div class="tb">{PX[icon+"2"]}<span class="ttl">{L(*title)}</span>{WB}</div>{body}</{tag}>'
SEC={'tech':(I18['nav.tech'],'tech · 科技','01','crt'),'linguistics':(I18['nav.ling'],'linguistics · 语言学','02','bubble'),'music':(I18['nav.music'],'music · 音乐','03','vinyl')}
OBJ={'tech':['computer'],'linguistics':['film'],'music':['cassette','tape-player'],'about':['camera']}
SIZE={'computer':(620,410),'film':(620,585),'cassette':(620,392),'tape-player':(620,203),'camera':(587,620)}
def objs(sec): return '<div class="objs" aria-hidden="true">'+''.join(f'<img class="obj o-{o}" src="img/objects/{o}.webp" alt="" width="{SIZE[o][0]}" height="{SIZE[o][1]}">' for o in OBJ[sec])+'</div>'
STK={'tech':('globe','star-mint'),'linguistics':('swirl','spark'),'music':('cassette','ticket'),'about':('heart','star')}
def crumbs(items):
  o=[f'<a href="index.html">{PX["house1"]}{L(*I18["nav.home"])}</a>']
  for u,n in items: o.append(f'<a href="{u}">{L(*n)}</a>' if u else f'<span aria-current="page">{L(*n)}</span>')
  return '<nav class="crumb" aria-label="breadcrumb">'+'<i aria-hidden="true">›</i>'.join(o)+'</nav>'
def head(sec,kick,title,lead=None,no=None):
  st=''.join(f'<img class="sticker st{i}" src="img/stickers/{s}.png" alt="">' for i,s in enumerate(STK[sec]))
  return f'<header class="phead">{f"""<span class="sec-no" aria-hidden="true">{no}</span>""" if no else ""}<div><span class="sec-k">{kick}</span><h1 class="sec-t">{L(*title)}</h1>{f"""<p class="lead">{L(*lead)}</p>""" if lead else ""}</div>{st}</header>'
def tags(z,e): return '<span class="tags">'+''.join(f'<span>{L(a,b)}</span>' for a,b in zip(z,e))+'</span>' if len(z)==len(e) else H(tags(z,z),tags(e,e))
def txt(x,sel): return [t.get_text(' ',strip=True) for t in x.select(sel)]
def row(url,d,title,blurb=None,tg=None,chip=None,off=False):
  return f'<a class="prow{" off" if off else ""}" href="{url}"><span class="d">{d}{f"<em>{L(*chip)}</em>" if chip else ""}</span><b>{L(*title)}</b>{f"""<span class="ab">{L(*blurb)}</span>""" if blurb and blurb[0] else ""}{tg or ""}</a>'

# ---------- text of an article: old markup -> clean tags, links -> new files ----------
KNOWN={p.relative_to(CT_).as_posix()[:-8].removesuffix('/index') for p in CT_.rglob('*.en.html')}
def clean(node,lang):
  n=copy.copy(node)
  for x in n.select('svg,.deco-h-icon,.toc,.reading-progress'):x.decompose()
  # the old site nested a mail link in itself
  for a in n.select('a a'):a.unwrap()
  k=0
  for h in n.select('h2,h3'):
    t=h.get_text(' ',strip=True);i=h.get('id');h.attrs={'id':f'{lang}-{i or "p"+str(k)}'};k+=1;h.string=t
  for a in n.select('a'):
    u=a.get('href','');c=a.get('class',[]);a.attrs={}
    if u.startswith('#'):u=f'#{lang}-{u[1:]}'
    elif u.startswith('/'):
      p=u.strip('/');p=p[3:] if p.startswith('zh/') else p;assert p in KNOWN,p;u=p+'.html'
    a['href']=u
    if u.startswith('http'):a['target']='_blank';a['rel']='noopener'
    if 'btn' in c:a['class']='cbtn' if 'btn--primary' in c else 'cbtn ghost'
    if 'link-tag' in c:a['class']='vtag'
  for x in n.select('[style]'):
    if x.name=='p' and 'flex' in x['style']:x['class']='btns'
    del x['style']
  for x in n.find_all(True):
    for a in [a for a in x.attrs if a.startswith('data-')]:del x[a]
  for t in n.find_all('table'):
    if 'table-wrap' not in t.parent.get('class',[]):t.wrap(BS('','lxml').new_tag('div',attrs={'class':'table-wrap'}))
  for c in n.select('.cmp'):
    hd=[s.get_text(strip=True) for s in c.select('.cmp-head span')]
    for r in c.select('.cmp-cols'):
      for q,l in zip(r.select('.cmp-cell'),hd):q['data-l']=l
  return n
def toc(n): return ''.join(f'<li class="{h.name}"><a href="#{h["id"]}">{E(h.get_text())}</a></li>' for h in n.select('h2,h3'))
def article(path,crumb,kick,title,d,tg,bodies,fname,desc,back,cls='',nxt=''):
  sec=path.split('/')[0];z,e=bodies
  t='';
  if e.select('h2'): t=f'<aside class="side"><details class="win tocw" open><summary class="tb">{PX["folder2"]}<span class="ttl">{L("目录.txt","contents.txt")}</span><i class="tw" aria-hidden="true"></i></summary><nav aria-label="contents">{H("<ol>"+toc(z)+"</ol>","<ol>"+toc(e)+"</ol>")}</nav></details></aside>'
  body=f'<div class="doc"><header><p class="kick">{kick}</p><h1>{L(*title)}</h1><p class="meta"><time>{d}</time>{tg}</p></header><div class="prose">{H(z.decode_contents(),e.decode_contents())}</div><footer class="docend">{back}{nxt}</footer></div>'
  main=f'{objs(sec)}<div class="in art {cls}">{crumbs(crumb)}<div class="cols{"" if t else " one"}">{t}{win("doc",fname,body,"docw","article")}</div></div>'
  frame(path,title,desc,fname,'p-art',main,'')
def backto(sec,url,n): return f'<a class="cbtn ghost" href="{url}">← {L("返回 "+n[0],"back to "+n[1])}</a>'

# ---------- the pages ----------
SUBS={}
def section(sec):
  p=load(sec);n,kick,no,ic=SEC[sec];lead=tuple(re.sub(r'^\W*','',''.join(x.select_one('.lead').get_text().split('：' if i==0 else ':',1)[1:])).strip() for i,x in enumerate(p))
  subs=[(b['href'].strip('/'),(a.get_text(strip=True),b.get_text(strip=True))) for a,b in zip(p[0].select('.sub-card'),p[1].select('.sub-card'))];SUBS[sec]=subs
  fold=''
  for u,t in subs:
    q=load(u);k=len(q[1].select('.ds-card,.series-card,.work-row'))
    fold+=f'<a class="fold{"" if k else " empty"}" href="{u}.html">{PX["folder4" if k else "fopen4"]}<b>{L(*t)}</b><small>{L(f"{k} 项",f"{k} item"+("s" if k>1 else "")) if k else L("即将上线","coming soon")}</small></a>'
  feed=''.join(row(b.a['href'].strip('/')+'.html',date(a.select_one('.feed-date').get_text(strip=True)),tx((a,b),'.feed-title'),tx((a,b),'.feed-blurb'),tags(txt(a,'.feed-tag'),txt(b,'.feed-tag')),tx((a,b),'.feed-chip')) for a,b in zip(p[0].select('.feed-item'),p[1].select('.feed-item')))
  s={'tech':'tech','linguistics':'ling','music':'music'}[sec];im=re.search(r'<img class="el" src="img/el/%s-pixel.png" alt="([^"]*)" width="(\d+)" height="(\d+)">'%s,home)
  art=f'<figure class="part"><img src="img/el/{s}-pixel.png" alt="{im[1]}" width="{im[2]}" height="{im[3]}" style="--aw:{im[2]}"></figure>'
  right=win(ic,n,f'<div class="folds">{fold}</div>','foldw')+win('folder',('最新内容.txt','latest.txt'),f'<div class="prows">{feed}</div>','feedw')
  extra='';more=''
  if sec=='music':
    pf=re.search(r'<div class="win perf" id="perf">.*?</ul>\s*</div>',home,re.S)[0];kp=re.search(r'<div class="win kplay" id="kplay">.*?<div class="bar"></div>\s*</div>',home,re.S)[0]
    note=lambda m:re.sub(r'<span class="px" data-s="note" data-u="2"></span>',PX['note2'],m)
    more='<div class="shows">'+note(pf)+note(kp)+'</div>'
    ev=json.loads(re.search(r'window\.KPERF=(\[.*?\]);\n',home)[1]);fix=lambda t:t.replace('ochestra','orchestra').replace('Ochestra','Orchestra').replace('Freiren','Frieren')
    A=[x.select('.ev') for x in p];assert len(ev)==len(A[0])==len(A[1])
    for v,a,b in zip(ev,*A):
      assert fix(b.select_one('.ev-title').get_text(strip=True))==v['t'][1],v['t'];v['s']=[fix(q.select_one('.ev-desc').get_text(strip=True)) for q in(a,b)];ad=b.select_one('.ev-addr');v['addr']=ad.get_text(strip=True) if ad else ''
    js=re.search(r'/\* v18: performances and events\. "upcoming".*?\n\}\)\(\);',home,re.S)[0].replace('el("p","ab",e.s[i]))','el("p","ab",e.s[i]));if(e.addr)b.append(el("p","ad",e.addr))');assert '"ad"' in js
    pl=re.search(r'/\* v24: the recordings play here.*?\n\}\)\(\);',home,re.S)[0]
    extra='<script>window.KPERF='+json.dumps(ev,ensure_ascii=False).replace('</','<\\/')+';\n'+js+'\n'+pl+'\n</script>'
  main=f'{objs(sec)}<div class="in secp {"rev" if sec=="linguistics" else ""}">{crumbs([(None,n)])}{head(sec,kick,n,lead,no)}{art}<div class="stack">{right}</div>{more}</div>'
  frame(sec+'.html',n,lead[1],(n[0],n[1]),'p-sec',main,extra)
def listing(path,sec,rows,lead=None,extra='',top=''):
  n=next(t for u,t in SUBS[sec] if u==path);S=SEC[sec]
  main=f'{objs(sec)}<div class="in lst">{crumbs([(sec+".html",S[0]),(None,n)])}{head(sec,S[1],n,lead)}{top}{win("folder",n,f"""<div class="prows big">{rows}</div>""","feedw")}<p class="backp">{backto(sec,sec+".html",S[0])}</p></div>'
  frame(path+'.html',n,(lead or n)[1],n,'p-lst',main,extra)
def soon(path,sec):
  n=next(t for u,t in SUBS[sec] if u==path);S=SEC[sec];p=load(path)
  body=f'<div class="soon"><img src="img/duck-h01.png" alt="" width="514" height="183"><b>{L(*tx(p,".ph-badge"))}</b><p>{L(*tx(p,".ph-card p"))}</p>{backto(sec,sec+".html",S[0])}</div>'
  frame(path+'.html',n,'Coming soon: '+n[1],n,'p-lst',f'{objs(sec)}<div class="in lst">{crumbs([(sec+".html",S[0]),(None,n)])}{head(sec,S[1],n)}{win("fopen",n,body,"soonw")}</div>')

for s in SEC:section(s)
# datasets
p=load('tech/datasets');rows=''
for a,b in zip(p[0].select('.ds-card'),p[1].select('.ds-card')):
  rows+=row(b['href'].strip('/')+'.html',date(a.select_one('.ds-date').get_text(strip=True)),tx((a,b),'.ds-title'),tx((a,b),'.ds-blurb'),tags(txt(a,'.tag'),txt(b,'.tag')),tx((a,b),'.ds-chip'),'ds-card--off' in b['class'])
listing('tech/datasets','tech',rows,tx(p,'.lead'))
# readings: the notebook from the homepage
p=load('linguistics/readings');HP='linguistics/readings/harry-potter'
kb='<script>'+re.search(r'window\.KBOOK=\{.*?\]\]\]\};',home)[0].replace('"linguistics/readings/','"../linguistics/readings/')+'\n'+re.search(r'/\* v17: the Harry Potter column as a notebook collage.*?\n\}\)\(\);',home,re.S)[0].replace('"img/notebook/"','"../img/notebook/"')+'\n</script>'
rows=''.join(row(HP+'.html','',tx((a,b),'.series-title'),None,tags(txt(a,'.tag'),txt(b,'.tag')),tx((a,b),'.series-chip')) for a,b in zip(p[0].select('.series-card'),p[1].select('.series-card')))
listing('linguistics/readings','linguistics',rows,tx(p,'.lead'),kb,'<div class="kbwrap"><article class="kbook" id="kbook"></article></div>')
# lyrics list
p=load('music/lyrics-attempts')
listing('music/lyrics-attempts','music',''.join(row(b['href'].strip('/')+'.html',date(a.select_one('.work-date').get_text(strip=True)),tx((a,b),'.work-title'),tx((a,b),'.work-original'),tags(txt(a,'.tag'),txt(b,'.tag'))) for a,b in zip(p[0].select('.work-row'),p[1].select('.work-row'))))
for s in SEC:
  for u,_ in SUBS[s]:
    if load(u)[1].select('.ph-card'):soon(u,s)
# harry potter series
p=load(HP);T=tx(p,'h1');S=SEC['linguistics'][0];R=('文本阅读','readings');CH=HP+'/01-philosophers-stone/the-boy-who-lived'
books=''
for a,b in zip(p[0].select('.hp-book'),p[1].select('.hp-book')):
  ch=[(d['href'].strip('/')+'.html',(c.get_text(' ',strip=True),d.get_text(' ',strip=True))) for c,d in zip(a.select('.hp-chapter'),b.select('.hp-chapter'))];no=int(b.select_one('.hp-no').get_text())
  books+=f'<details class="bk{"" if ch else " no"}" {"open" if ch else ""}><summary><span class="spine" aria-hidden="true">{no}</span><b>{L(*tx((a,b),".hp-name"))}</b><i class="tw" aria-hidden="true"></i></summary>'+(''.join(f'<a class="chap" href="{u}">{PX["doc2"]}{L(*t)}</a>' for u,t in ch) or f'<p>{L(*tx((a,b),".hp-empty"))}</p>')+'</details>'
main=f'{objs("linguistics")}<div class="in lst series">{crumbs([("linguistics.html",S),("linguistics/readings.html",R),(None,("陪你再看一遍哈利·波特","harry potter"))])}{head("linguistics",L("阅读系列","reading series"),T)}<div class="duo2">{win("doc",("关于这个系列.txt","about_this_series.txt"),"""<div class="doc"><div class="prose">"""+H(*[clean(x.select_one(".hp-intro"),l).decode_contents() for x,l in zip(p,("zh","en"))])+"</div></div>","docw")}{win("book",("七本书","books"),f"""<div class="books">{books}</div>""","bookw")}</div><p class="backp">{backto("linguistics","linguistics/readings.html",R)}</p></div>'
frame(HP+'.html',T,'Reading Harry Potter in English and Chinese, with the lens of linguistics.',('哈利·波特','harry_potter'),'p-lst',main)
# articles
p=load(CH);t=tx(p,'.art-title');B=('陪你再看一遍哈利·波特','harry potter')
article(CH+'.html',[('linguistics.html',S),('linguistics/readings.html',R),(HP+'.html',B),(None,t)],L(*tx(p,'.art-kicker')),t,'2026.07.18','',[clean(x.article,l) for x,l in zip(p,('zh','en'))],('大难不死的男孩.txt','the_boy_who_lived.txt'),'How Rowling brings the Dursleys to life in a few words, and what the Chinese translation keeps and changes.',backto('',HP+'.html',B))
W='music/lyrics-attempts/into-the-new-world';p=load(W);t=tx(p,'.art-title');M=SEC['music'][0];LY=('作词与填词尝试','lyrics attempts')
article(W+'.html',[('music.html',M),('music/lyrics-attempts.html',LY),(None,t)],L(*tx(p,'.art-kicker')),t,date(p[0].select_one('.art-meta time').get_text(strip=True)),tags(*[txt(x,'.art-meta .tag') for x in p]),[clean(x.article,l) for x,l in zip(p,('zh','en'))],('再次重逢的世界.txt','into_the_new_world.txt'),"New Mandarin lyrics for Girls' Generation's debut song, with notes on every line.",backto('','music/lyrics-attempts.html',LY),'lyr')
D=('数据集','datasets')
for s,f in (('weibo-sociolinguistics-project',('微博社会语言学项目.md','weibo_project.md')),('weibo-sociolinguistics-labeled-posts',('标注帖子.md','labeled_posts.md')),('weibo-sociolinguistics-topic-summaries',('话题总结.md','topic_summaries.md')),('weibo-sociolinguistics-weekly-label-reviews',('每周复核.md','weekly_reviews.md')),('weibo-sociolinguistics',('微博语料库.md','weibo_corpus.md'))):
  u='tech/datasets/'+s;p=load(u);t=tx(p,'h1')
  article(u+'.html',[('tech.html',SEC['tech'][0]),('tech/datasets.html',D),(None,t)],L(*D),t,date(p[0].select_one('.art-date').get_text(strip=True)),'',[clean(x.select_one('.prose'),l) for x,l in zip(p,('zh','en'))],f,p[1].select_one('.prose p').get_text(' ',strip=True)[:200],backto('','tech/datasets.html',D),'data')
# about: the old page's placeholder paragraph is left out
p=load('about');ar=''
for a,b,(u,ic) in zip(p[0].select('.about-list li'),p[1].select('.about-list li'),(('tech','crt'),('linguistics','bubble'),('music','vinyl'))):
  g=lambda x,c:x.get_text(' ',strip=True).split(c,1)[1].strip()
  ar+=f'<a class="area" href="{u}.html">{PX[ic+"3"]}<b>{L(*tx((a,b),"strong"))}</b><span>{L(g(a,"："),g(b,":"))}</span></a>'
prof=win('smile',('about_me.exe','about_me.exe'),f'<div class="bd me"><b class="nm">kosmo</b><span class="hdl">@maikurokosmos</span>{C["soc"]}<button type="button" class="cbtn" data-contact>{L(*I18["nav.contact"])}</button></div>','yel mew')
main=f'<div class="in secp abt">{crumbs([(None,I18["nav.about"])])}{head("about","about · 关于",tx(p,"h1"),tx(p,".lead"))}<figure class="part kos"><img src="img/el/me-kosmo-duck.webp" alt="kosmo and the goose" width="859" height="900"></figure><div class="stack">{prof}{win("folder",tuple(a.lower().replace(" ","_")+".txt" for a in tx(p,"h2")),f"""<div class="areas">{ar}</div>""","feedw")}</div></div>'
frame('about.html',tx(p,'h1'),tx(p,'.lead')[1],I18['nav.about'],'p-sec',main)
frame('404.html',('页面不存在','page not found'),'Page not found.',('404.txt','404.txt'),'p-lst',f'<div class="in lst">{win("fopen",("404.txt","404.txt"),f"""<div class="soon"><img src="img/duck-h01.png" alt="" width="514" height="183"><b>{L("页面不存在","page not found")}</b><p>{L("这个地址没有内容。","there is nothing at this address.")}</p><a class="cbtn ghost" href="index.html">← {L("返回主页","back home")}</a></div>""","soonw")}</div>')
# styles: everything the homepage has, so windows, bars and buttons stay the same
(out/'home.css').write_text('/* taken from index.html by build/pages.py; edit src/home.html or pages.css instead */\n'+'\n'.join(re.findall(r'<style>(.*?)</style>',home,re.S)),encoding='utf-8')
for f in('pages.css','pages.js'):(out/f).write_text((SRC/f).read_text(encoding='utf-8'),encoding='utf-8')
print(len(list(out.rglob('*.html'))),'pages')
exec(compile((here/'desk.py').read_text(encoding='utf-8'),'desk.py','exec'))
