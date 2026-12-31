"""Fills the homepage: posts, the Harry Potter notebook, performances. Run by build.py."""
import sys,re,json,io,base64,pathlib,urllib.request
from content import *
out=pathlib.Path(sys.argv[1]);h=(ROOT/'src/home.html').read_text(encoding='utf-8')
j=lambda x:json.dumps(x,ensure_ascii=False).replace('</','<\\/')
def put(mark,v):
  global h
  assert h.count(mark)==1,mark;h=h.replace(mark,v)
C={'tech':'tech','linguistics':'ling','music':'music'}
posts=[]
for p in ARTICLES:
  m=meta(p,'en')
  if m.get('homepage') is False:continue
  posts.append(dict(c=C[p.split('/')[0]],d=day(p).replace('-','.'),t=[label(p,0),label(p,1)],s=[short(p,0),short(p,1)],u=p+'.html',**({'r':m['live']} if m.get('live') else {})))
put('/*KPOSTS*/[]',j(posts));put('/*KPERF*/[]',j(KPERF))
# the notebook shows the newest chapter
B=json.JSONDecoder().raw_decode(h,h.index('window.KBOOK={')+13)[0]
if CHAPTERS:
  c=max(CHAPTERS,key=lambda p:(day(p),book(p),meta(p,'en')['chapter']));m=both(c,'next')
  B.update(path=c[len(HP):]+'.html',open=book(c),date=day(c).replace('-','.'),title=[label(c,0),label(c,1)],next=m if all(m) else None)
i=h.index('window.KBOOK={')+13;e=json.JSONDecoder().raw_decode(h,i)[1];h=h[:i]+j(B)+h[e:]
# its Chinese handwriting (Xiaolai), cut down to the characters in use
from fontTools import subset
from fontTools.ttLib import TTFont
need={c for c in '阅读系列最新一章读这下：，'+''.join(B['name'][0])+B['title'][0]+(B['next'] or [''])[0]+B['books'][B['open']-1][0] if ord(c)>0x2000};got=set();css=''
X=ROOT/'build/fonts/xiaolai'
for l in (X/'ranges.txt').read_text().split('\n'):
  if not l:continue
  f,r=l.split(' ');rs=[(int(a,16),int(b or a,16)) for a,_,b in(x[2:].partition('-') for x in r.split(','))]
  use={c for c in need-got if any(a<=ord(c)<=b for a,b in rs)}
  if not use:continue
  t=TTFont(X/f);use={c for c in use if ord(c) in t.getBestCmap()}
  if not use:continue
  o=subset.Options();o.flavor='woff2';o.layout_features=[];s=subset.Subsetter(o);s.populate(unicodes=[ord(c) for c in use]);s.subset(t);b=io.BytesIO();t.flavor='woff2';t.save(b);got|=use
  css+='@font-face{font-family:"Kosmo Hand";src:url(data:font/woff2;base64,%s) format("woff2");unicode-range:%s;font-display:swap}\n'%(base64.b64encode(b.getvalue()).decode(),','.join('U+%X'%ord(c) for c in sorted(use)))
if need-got:print('notebook: no handwriting for',''.join(sorted(need-got)),'(shown in another font)')
put('/*KOSMO HAND*/',css)
# covers of new recordings
V=out/'img/videos'
for x in PERF:
  y=ytid(x['watch'])
  if not y or (V/f'yt{y}.webp').exists():continue
  for q in('maxresdefault','hqdefault'):
    try:
      from PIL import Image
      im=Image.open(io.BytesIO(urllib.request.urlopen(f'https://i.ytimg.com/vi/{y}/{q}.jpg',timeout=20).read())).convert('RGB');w,k=im.size;n=round(w*9/16)
      if n<k:im=im.crop((0,(k-n)//2,w,(k-n)//2+n))
      im.thumbnail((640,360));im.save(V/f'yt{y}.webp',quality=82);print('cover saved:',y);break
    except Exception as er:e=er
  else:print('no cover for',y,'->',e)
(out/'index.html').write_text(h,encoding='utf-8')
