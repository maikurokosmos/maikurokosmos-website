"""Builds the whole site into site/:  npm run build      (once before: npm run setup)
content/ holds the texts, src/home.html the homepage, static/ the pictures and fonts. site/ is made here; never edit it."""
import sys,os,shutil,pathlib,re,subprocess
root=pathlib.Path(__file__).resolve().parent.parent;out=root/'site'
if out.exists():shutil.rmtree(out)
shutil.rmtree(root/'.build',ignore_errors=True);(root/'.build').mkdir();shutil.copytree(root/'static',out)
ENV={**os.environ,'PYTHONPATH':str(root/'.pydeps')}
def run(*a):
  if subprocess.run(a,cwd=root,env=ENV).returncode:sys.exit(1)
run('node','build/mdx.mjs','.build/pages.json')
run(sys.executable,'build/home.py',str(out))
run(sys.executable,'build/pages.py',str(out))
# folders: tech.html becomes tech/index.html, and so on, as in content/
def folder(u):return any((root/'content'/u).glob('index.*.mdx'))
for f in list(out.rglob('*.html')):
  u=f.relative_to(out).as_posix()[:-5]
  if folder(u):(out/u).mkdir(exist_ok=True);f.rename(out/u/'index.html')
# addresses: every link and file is written from the root of the site ("/tech/datasets"), without .html
ICONS='''<link rel="icon" type="image/svg+xml" href="/favicon.svg?v=2">
<link rel="icon" type="image/png" sizes="96x96" href="/favicon-96x96.png?v=2">
<link rel="icon" href="/favicon.ico?v=2">
<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png?v=2">
<link rel="manifest" href="/site.webmanifest?v=2">
<meta property="og:type" content="website">
<meta property="og:title" content="%s">
<meta property="og:url" content="https://www.maikurokosmos.com%s">
'''
def link(m):
  u=re.sub(r'^(\.\./)+','',m[2])
  if u=='index.html':u=''
  return m[1]+'/'+re.sub(r'\.html(?=$|[?#])','',u)
n=0
for f in out.rglob('*.html'):
  t=f.read_text(encoding='utf-8');p='/'+f.relative_to(out).as_posix()[:-5];p=re.sub(r'/?index$','',p) or '/'
  s=re.split(r'(<script\b[^>]*>.*?</script>)',t,flags=re.S)
  for i,x in enumerate(s):
    if i%2==0:s[i]=re.sub(r'(\b(?:href|src)=")(?![a-z]+:|#|/)([^"]+)',link,x)
    else:
      h,b=x.split('>',1);s[i]=re.sub(r'(\bsrc=")(?![a-z]+:|/)([^"]+)',link,h)+'>'+(re.sub(r'"(?:\.\./)*(img|tech|linguistics|music)/',r'"/\1/',b) if f!=out/'index.html' else b)
  s=[re.sub(r'\+"\.html"','',re.sub(r'((?:tech|linguistics|music)/[\w/-]+|/the-boy-who-lived)\.html"',r'\1"',x)) if i%2 else x for i,x in enumerate(s)]
  t=''.join(s);title=re.search('<title>(.*?)</title>',t)[1]
  t=t.replace('</title>','</title>\n'+ICONS%(title.replace('"','&quot;'),p),1);f.write_text(t,encoding='utf-8');n+=1
j=out/'pages.js';t=j.read_text(encoding='utf-8');assert t.count('"index.html?open="')==1;j.write_text(t.replace('"index.html?open="','"?open="'),encoding='utf-8')
j=out/'desk.js';t=j.read_text(encoding='utf-8');a='"docs/"+u';assert t.count(a)==1;t=t.replace(a,'"/docs/"+u');a='.replace(/\\/performances.*/,""))+".html"';assert t.count(a)==1,1;t=t.replace(a,'.replace(/\\/performances.*/,""))').replace('location.href=(u.','location.href="/"+(u.');j.write_text(t,encoding='utf-8')
print(n,'pages in',out)
