"""Draws the site icons from the goose head of the START button: python3 build/favicon.py  (only when the drawing changes)"""
import json,re,io,struct,pathlib
from PIL import Image
S=pathlib.Path(__file__).parent.parent/'static'
C={'1':'#606E81','2':'#FDFDFD','3':'#DCE3EC','4':'#8A2F16','5':'#EAB770','6':'#FCD894','7':'#352E2E'}
G=json.loads(re.search(r'\bgo:(\[[^\]]*\])',(S.parent/'src/home.html').read_text(encoding='utf-8'))[1]);assert all(r[0]=='.' for r in G);G=[r[1:] for r in G] # 15 x 15
im=Image.new('RGBA',(15,15))
for y,r in enumerate(G):
  for x,c in enumerate(r):
    if c in C:im.putpixel((x,y),tuple(bytes.fromhex(C[c][1:]))+(255,))
def icon(size,k,bg=(0,0,0,0),drop=0): # whole-number steps only, so the pixels stay sharp
  o=Image.new('RGBA',(size,size),bg);g=im.resize((15*k,15*k),0);o.alpha_composite(g,((size-15*k)//2,(size-15*k+1)//2+drop));return o
# 16 x 16 grid: sharp at the usual tab sizes
rows=''
for y,r in enumerate(G):
  for m in re.finditer(r'([1-7])\1*',r):rows+=f'<path fill="{C[m[1]]}" d="M{m.start()} {y+1}h{len(m[0])}v1H{m.start()}z"/>'
(S/'favicon.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16" shape-rendering="crispEdges">{rows}</svg>\n')
icon(96,6).save(S/'favicon-96x96.png')
P=[]
for n in(16,32,48):b=io.BytesIO();icon(n,n//16).save(b,'PNG');P.append((n,b.getvalue()))
o=struct.pack('<HHH',0,1,3);at=6+48
for n,d in P:o+=struct.pack('<BBBBHHII',n,n,0,0,1,32,len(d),at);at+=len(d)
(S/'favicon.ico').write_bytes(o+b''.join(d for _,d in P))
SKY='#BFE0FF'
icon(180,8,SKY).convert('RGB').save(S/'apple-touch-icon.png')
icon(192,8,SKY).convert('RGB').save(S/'web-app-manifest-192x192.png')
icon(512,21,SKY).convert('RGB').save(S/'web-app-manifest-512x512.png')
