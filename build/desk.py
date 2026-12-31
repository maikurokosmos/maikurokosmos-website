"""v28: the desktop. Run by the last line of pages.py, with its helpers in scope.
On the homepage, sections, folders and articles open as windows; the pages stay for direct links and search engines."""
DOCS={}
G=('zh-CN','en')
def doc(u,h,cls,ic='doc',n=None): DOCS[u]=dict(h=h,cls=cls,ic=ic,n=n)
def shell(i,title,inner,kick='',meta='',toc_=''):
  return f'<div class="kcols{" has" if toc_ else ""}">{toc_}<div class="doc"><header>{f"""<p class="kick">{E(kick)}</p>""" if kick else ""}<h1>{E(title)}</h1>{f"""<p class="meta">{meta}</p>""" if meta else ""}</header><div class="prose"><div lang="{G[i]}">{inner}</div></div></div></div>'
def adoc(u,sec,sel,d,desc,tg=None,kick=None,cls=''):
  p=load(u);t=tx(p,'.art-title') if p[0].select_one('.art-title') else tx(p,'h1');o=[]
  for i,x in enumerate(p):
    n=clean(x.select_one(sel),('zh','en')[i]);k=kick[i] if kick else x.select_one('.art-kicker').get_text(' ',strip=True)
    tgs='<span class="tags">'+''.join(f'<span>{E(q)}</span>' for q in tg[i])+'</span>' if tg else ''
    c='<details class="tocw"><summary>'+('目录','contents')[i]+'<i class="tw"></i></summary><ol>'+toc(n)+'</ol></details>' if n.select('h2,h3') else ''
    o.append(shell(i,t[i],n.decode_contents(),k,f'<time>{d}</time>{tgs}',c))
  doc(u,o,SLUG[sec]+' '+cls);return dict(n=list(t),date=d,ic='doc',file=True,doc=u,d=list(desc))
def cards(u,c): return list(zip(*[x.select(c) for x in load(u)]))
# datasets
ds=[]
for a,b in cards('tech/datasets','.ds-card'):
  ds.append(adoc(b['href'].strip('/'),'tech','.prose',date(a.select_one('.ds-date').get_text(strip=True)),tx((a,b),'.ds-blurb'),(txt(a,'.tag'),txt(b,'.tag')),('数据集','datasets')))
  k=b['href'].rsplit('weibo-sociolinguistics-',1)[-1]
  if k in KD['sets']: ds[-1]['r']=k
# harry potter: one folder for each book
hp=load(HP);bk=[]
CH0=('第0章：引言','chapter 0: introduction')
doc(HP+'/introduction',[shell(i,('引言','introduction')[i],clean(x.select_one('.hp-intro'),('zh','en')[i]).decode_contents(),tx(hp,'h1')[i]+' · '+('第0章','chapter 0')[i]) for i,x in enumerate(hp)],'wn-ling')
CT={d['href'].strip('/'):(c.get_text(' ',strip=True),d.get_text(' ',strip=True)) for c,d in zip(hp[0].select('.hp-chapter'),hp[1].select('.hp-chapter'))}
for a,b in zip(hp[0].select('.hp-book'),hp[1].select('.hp-book')):
  no=int(b.select_one('.hp-no').get_text());nm=tx((a,b),'.hp-name');ch=[]
  for c in b.select('.hp-chapter'):
    u=c['href'].strip('/');assert u==CH,'add the new chapter: '+u;k=json.JSONDecoder().raw_decode(home,home.index('{"c": "ling"'))[0];ch.append(adoc(u,'linguistics','article',k['d'],k['s']));ch[-1]['n']=list(CT[u])
  bk.append(dict(n=[f'{no}. {nm[0]}',f'{no}. {nm[1]}'],d=['',''],kids=ch,e=list(tx((a,b),'.hp-empty')) if not ch else None))
hpf=dict(n=['陪你再看一遍哈利·波特','harry potter'],d=list(tx(hp,'h1')),u=HP,kids=[dict(n=list(CH0),date='',ic='doc',file=True,doc=HP+'/introduction',d=['为什么重读这个系列','why i am rereading the series']) ]+bk)
# lyrics
ly=[]
for a,b in cards('music/lyrics-attempts','.work-row'):
  ly.append(adoc(b['href'].strip('/'),'music','article',date(a.select_one('.work-date').get_text(strip=True)),tx((a,b),'.work-original'),(txt(a,'.tag'),txt(b,'.tag')),None,'lyr'))
# performances with their full texts
EV=json.JSONDecoder().raw_decode(home,home.index('window.KPERF=[')+13)[0];pe=[x.select('.ev') for x in load('music')];assert len(EV)==len(pe[0])==len(pe[1])
fixt=lambda t:t.replace('ochestra','orchestra').replace('Ochestra','Orchestra').replace('Freiren','Frieren')
PJ=CT_/'music'/'performances'/'introductions.json' # kosmo's introductions: {"<name>": {"zh": "...", "en": "..."}}, a blank line starts a new paragraph
INTRO=json.loads(PJ.read_text(encoding='utf-8')) if PJ.exists() else {}
PF=['演出与活动','performances'];pk=[];seen=set()
for v,za,ea in zip(EV,*pe):
  sg=re.sub(r'[^a-z0-9]+','-',v['t'][1].lower()).strip('-');assert sg not in seen,sg;seen.add(sg);INTRO.setdefault(sg,{'zh':'','en':''})
  yt=re.search(r'v=([\w-]{11})',v.get('watch') or '');ad=ea.select_one('.ev-addr');ad=ad.get_text(strip=True) if ad else '';h=[]
  for i,x in enumerate((za,ea)):
    rows=[(('时间','when')[i],E(' '.join(q for q in(v['d'],v['time']) if q)))]
    if v['v'][i] or ad:rows.append((('地点','where')[i],E(v['v'][i])+(f'<small>{E(ad)}</small>' if ad else '')))
    rows.append((('类型','type')[i],E(v['k'][i])))
    if v.get('more'):rows.append((('链接','link')[i],f'<a href="{E(v["more"])}" target="_blank" rel="noopener">{E(re.sub(r"^https?://(www[.])?|/.*$","",v["more"]))} ↗</a>'))
    vid=f'<a class="kvid" href="{E(v["watch"])}" target="_blank" rel="noopener" data-yt="{yt[1]}"><img src="img/videos/yt{yt[1]}.webp" alt=""><span><i></i>{("观看录像","watch the recording")[i]}</span></a>' if yt else ''
    intro=INTRO[sg][('zh','en')[i]].strip()
    h.append(shell(i,v['t'][i],vid+'<dl class="kfacts">'+''.join(f'<dt>{a}</dt><dd>{b}</dd>' for a,b in rows)+'</dl>'+(''.join(f'<p>{E(q)}</p>' for q in re.split(r'\n\s*\n',intro)) if intro else f'<p>{E(fixt(x.select_one(".ev-desc").get_text(strip=True)))}</p>'),('玩点音乐 · 演出与活动','musi(k) · performances')[i]))
  u='music/performances/'+sg;doc(u,h,'wn-music','note')
  pk.append(dict(n=v['t'],date=v['d'],time=v['time'],v=v['v'],w=v.get('watch') or '',ic='note',file=True,doc=u,d=v['s']))
PJ.write_text(json.dumps({k:INTRO[k] for k in INTRO},ensure_ascii=False,indent=1),encoding='utf-8')
# about
p=load('about');lead=tx(p,'.lead')
def abt(i):
  ar=''
  for li,(u,ic) in zip(p[i].select('.about-list li'),(('tech','crt'),('linguistics','bubble'),('music','vinyl'))):
    ar+=f'<a class="area" href="{u}.html">{PX[ic+"3"]}<b>{E(li.select_one("strong").get_text(strip=True))}</b><span>{E(li.get_text(" ",strip=True).split("：" if i==0 else ":",1)[1].strip())}</span></a>'
  return f'<div class="kabout"><img src="img/el/me-kosmo-duck.webp" alt="{("kosmo 和鹅","kosmo and the goose")[i]}" width="859" height="900"><div><b class="nm">kosmo</b><span class="hdl">@maikurokosmos</span><p>{E(lead[i])}</p>{C["soc"]}<button type="button" class="cbtn" data-kcontact>{E(I18["nav.contact"][i])}</button></div></div><h2 class="kh">{E(tx(p,"h2")[i])}</h2><div class="areas">{ar}</div>'
doc('about',[abt(0),abt(1)],'wn-tech','smile',list(tx(p,'h1')))
# the folders
KIDS={'tech/datasets':ds,'linguistics/readings':[hpf],'music/lyrics-attempts':ly}
def secf(sec):
  q=load(sec);lead=[re.sub(r'^\W*','',x.select_one('.lead').get_text().split('：' if i==0 else ':',1)[1]).strip() for i,x in enumerate(q)];k=[]
  for u,t in SUBS[sec]:
    l=list(tx(load(u),'.lead'));kids=KIDS.get(u,[]);k.append(dict(n=list(t),d=l if kids else ['',''],u=u,kids=kids,e=list(tx(load(u),'.ph-card p')) if not kids else None))
  if sec=='music':k.append(dict(n=PF,d=['独唱、重唱、合唱与比赛。','solo, duet and choir performances, and competitions.'],u='music/performances',view='perf',kids=sorted(pk,key=lambda q:q['date']+q['time'],reverse=True)))
  return dict(n=list(SEC[sec][0]),ic=SEC[sec][3],d=lead,u=sec,kids=k)
TREE={'tech':secf('tech'),'read':secf('linguistics'),'music':secf('music')}
# files: one small script for each document, loaded when it is opened
for u,v in DOCS.items(): (out/'docs'/u).parent.mkdir(parents=True,exist_ok=True);(out/'docs'/(u+'.js')).write_text(f'KDOC({json.dumps(u)},{json.dumps(v,ensure_ascii=False)});'.replace('</','<\\/'),encoding='utf-8')
# document styles: the article part of pages.css, scoped to the windows; screen sizes become window sizes
css=(SRC/'pages.css').read_text(encoding='utf-8');a=css.index('/* articles */');b=css.index('/* harry potter */')
part=re.sub(r'/\*.*?\*/','',css[a:b],flags=re.S)+'\n'+'\n'.join(l for l in css.split('\n') if l.startswith(('.tags{','.area{')))
mob=css[css.index('@media (max-width:700px){\nmain.wn'):];mob=mob[mob.index('{')+1:mob.index('\n}\n')];mob='\n'.join(l for l in mob.split('\n') if re.match(r'\.(doc|cmp|lyr|prose)',l))
def scope(t):
  o=[]
  for s,b in re.findall(r'([^{}]+)\{([^{}]*)\}',t):
    s=s.strip()
    if re.match(r'\.(art|cols|side|docw|docend|tocw)\b',s):continue
    q=[]
    for x in re.split(r',(?![^(]*\))',s):
      x=x.strip();x=re.sub(r'^:lang\(zh-CN\) (.*)$',r'\1:lang(zh-CN)',x)
      q.append('.kdoc'+x if x.startswith('.wn-') else '.kdoc'+x if x.startswith('.lyr') else '.kdoc '+x)
    o.append(','.join(q)+'{'+b+'}')
  return '\n'.join(o)
(out/'desk.css').write_text('/* made by build/desk.py from pages.css + desk.css */\n'+scope(part)+'\n@container kd (max-width:660px){\n'+scope(mob)+'\n}\n'+(SRC/'desk.css').read_text(encoding='utf-8'),encoding='utf-8')
(out/'desk.js').write_text((SRC/'desk.js').read_text(encoding='utf-8'),encoding='utf-8')
# ---------- the homepage's own window manager gets the real folders ----------
h=home
def sub(a,b,n=1):
  global h
  assert h.count(a)==n,(a[:90],h.count(a));h=h.replace(a,b)
i=h.index('  var TREE={\n');j=h.index('  var ROOT=');h=h[:i]+'  var TREE=window.KTREE; /* made by build/desk.py */\n'+h[j:]
sub('/* v3 window manager:','window.KTREE='+json.dumps(TREE,ensure_ascii=False).replace('</','<\\/')+';\n/* v3 window manager:')
sub('else location.href=u}\n','else if(!(window.KDESK&&KDESK.go(u)))location.href=u}\n')
sub('    if(e.n.u){kgo(e.n.u);return}\n    if(e.n.file)nav(w,{p:e.parent,d:e.i,v:null},true);','    if(e.n.doc){KDESK.doc(e.n.doc);return}\n    if(0);')
# one click opens; pointing at an item shows its description
sub('if(w.sel===i||e.detail>1||mobile()){openEntry(w,it);return}','openEntry(w,it);return;')
sub('ic.addEventListener("keydown",function(e){var b=e.target.closest(".x-ic");','''var tell=function(e){var b=e.target.closest(".x-ic"),s=document.getElementById("sel"+w.id);if(!b||!s)return;var i=+b.dataset.i,k=items[i].n;if(w.sel===i)return;w.sel=i;
        var n=(k.kids||[]).length;s.innerHTML='<b>'+esc(L(k.n))+'</b><small>'+(k.file?(k.date||""):n?n+(zh()?" 个对象":" object"+(n>1?"s":"")):(zh()?"即将上线":"coming soon"))+'</small>'+(L(k.d)?'<br>'+esc(L(k.d)):"")};
      ic.addEventListener("mouseover",tell);ic.addEventListener("focusin",tell);
      ic.addEventListener("keydown",function(e){var b=e.target.closest(".x-ic");''')
sub('"选择一个项目来查看它的说明。":"Select an item to view its description."','"把鼠标移到一个项目上，查看它的说明。":"Point at an item to see its description."')
sub("""'<button type="button" class="x-ic" role="listitem" data-i="'""","""'<button type="button" class="x-ic'+(!e.n.file&&!e.n.kids.length?" void":"")+'" role="listitem" data-i="'""")
sub('px(e.n.file?e.n.ic:"folder",u)','px(e.n.file?e.n.ic:(e.n.kids&&e.n.kids.length?"folder":"fopen"),u)')
sub("(e.n.file&&w.view!==\"list\"?'<small>'+e.n.date+'</small>':'')","(w.view===\"list\"?'':'<small>'+(e.n.file?(e.n.date||''):(e.n.kids.length?e.n.kids.length+(zh()?' 项':' item'+(e.n.kids.length>1?'s':'')):(zh()?'即将上线':'coming soon')))+'</small>')")
sub("""if(!items.length)list='<div class="x-icons">""","""if(!items.length&&!virt)list='<div class="x-icons x-soon"><img src="img/duck-h01.png" alt="" width="514" height="183"><b>'+(zh()?"即将上线":"coming soon")+'</b><p>'+esc(L(nd.e)||empty)+'</p></div>';
      else if(!items.length)list='<div class="x-icons">""")
sub("  function render(w){\n","  function render(w){\n    if(!w.vset)w.view=(!w.virt&&w.doc==null&&node(w.path).view)||'icons';\n")
sub("w.view=a.slice(2);render(w)","w.view=a.slice(2);if(w.view==='details'&&node(w.path).view)w.view=node(w.path).view;w.vset=true;render(w)")
sub("w.view===\"details\"?\"● \"","(w.view===\"details\"||w.view===\"perf\")?\"● \"")
sub("      if(w.view===\"details\"){","      if(w.view===\"perf\"&&!virt&&nd.view){list=KDESK.perf(items);}else if(w.view===\"details\"||w.view===\"perf\"){")
sub('var b=e.target.closest(".x-ic");if(!b||Date.now()-w.navT<450)return;','if(e.target.closest("a"))return;var b=e.target.closest(".x-ic");if(!b||Date.now()-w.navT<450)return;')
sub('if(b&&e.key==="Enter"){','if(b&&e.key==="Enter"&&!e.target.closest("a")){')
# the address and "copy link" use the real address of the page
sub('var t="https://maikurokosmos.com/"+(w.doc!=null?w.path[0]+"/"+node(w.path).kids[w.doc].date.replace(/\\./g,""):crumbs(w.path).join("/"));','var q=w.path.slice();while(q.length>1&&!node(q).u)q.pop();var t="https://www.maikurokosmos.com/"+node(q).u;')
# start menu and hooks
sub('if(c.file){var pp=mdStack.slice();mdClose();var w=openFolder(pp);nav(w,{p:pp,d:i,v:null},true);return}','if(c.file){mdClose();KDESK.doc(c.doc);return}')
sub('var p=[k];if(sub!=null)p.push(sub);return openFolder(p)}','var p=[k];if(sub!=null){if(TREE[k].kids[sub].doc){KDESK.doc(TREE[k].kids[sub].doc);return}p.push(sub)}return openFolder(p)}')
sub('open:function(e){var w=openFolder(','open:function(e){if(e.n.doc)return KDESK.doc(e.n.doc);var w=openFolder(')
sub('alive:function(w){return wins.indexOf(w)>-1}','path:openFolder,draw:render,close:close,wins:function(){return wins},nav:nav,crumbs:crumbs,root:ROOT,px:px,min:function(w){w.min=true;w.el.hidden=true;syncBody()},onsync:null,\n    alive:function(w){return wins.indexOf(w)>-1}')
sub('w.task.classList.toggle("mini",w.min)});\n  }','w.task.classList.toggle("mini",w.min)});\n    if(window.WM&&WM.onsync)WM.onsync(top);\n  }')
sub("else if(w.kind===\"gig\")renderGig(w);else render(w)","else if(w.kind===\"gig\")renderGig(w);else if(w.kind===\"doc\")KDESK.render(w);else if(w.kind===\"folder\")render(w)")
sub('''px("folder",2)+'<span>'+esc(L(c.n))+'</span></a></li>\'''','''px(c.file?c.ic:"folder",2)+'<span>'+esc(L(c.n))+'</span></a></li>\'''')
sub("""(c.file?'<small>'+c.date+'</small>'""","""(c.file?(c.date?'<small>'+c.date+'</small>':'')""")
sub('w.y=Math.max(12,90+n*28);','w.y=Math.max(8,Math.min(90+n*28,innerHeight-tbH()-w.h-14));')
sub("""'<small>'+(c.kids?c.kids.length:0)+(zh()?" 项":" items")+'</small>'""","""'<small>'+(c.kids.length?c.kids.length+(zh()?" 项":c.kids.length>1?" items":" item"):(zh()?"即将上线":"coming soon"))+'</small>'""")
sub('<script src="hero.js"></script>','<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Source+Sans+3:ital,wght@0,400;0,700;1,400&text=%E2%80%98%E2%80%99%E2%80%9C%E2%80%9D%E2%80%A6&display=swap">\n<link rel="stylesheet" href="desk.css">\n<script src="desk.js"></script>\n<script src="hero.js"></script>')
(out/'index.html').write_text(h,encoding='utf-8')
print(len(DOCS),'documents')
