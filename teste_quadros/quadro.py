# Teste (17/12/2026): formato "retrato à esquerda + frase à direita", 1080x1440, só imagem.
import json,sys,os,base64,pathlib
import numpy as np
from PIL import Image, ImageFilter
from playwright.sync_api import sync_playwright
S='/home/claude/legado-reels/'
W,H=1080,1440
AU=json.load(open(S+'lote/autores.json'))
def b64(p,m): return f'data:{m};base64,'+base64.b64encode(pathlib.Path(p).read_bytes()).decode()
F=S+'fonts/'
FONTS=f"""@font-face{{font-family:SS6;src:url('{b64(F+'SourceSerif4-600.ttf','font/ttf')}')}}
@font-face{{font-family:SS7;src:url('{b64(F+'source-serif-4-latin-700-normal.woff2','font/woff2')}')}}
@font-face{{font-family:SSI6;src:url('{b64(F+'source-serif-4-latin-600-italic.woff2','font/woff2')}')}}"""
FS=68  # tamanho fixo da frase em todas as artes
def bg():
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    base=np.array([14,10,7],np.float32)
    r=np.sqrt(((xx-330)/520)**2+((yy-560)/620)**2)
    glow=np.clip(1-r,0,1)**1.6
    img=base+glow[...,None]*np.array([120,80,30],np.float32)
    rng=np.random.default_rng(7); img+=rng.normal(0,4,(H,W,1))
    return np.clip(img,0,255)
BG=bg()
def figura(key):
    c=AU[key]; src=Image.open(S+c['src']).convert('RGB'); mk=Image.open(S+c['mask']).convert('L')
    if mk.size!=src.size: mk=mk.resize(src.size)
    bb=mk.point(lambda v:255 if v>40 else 0).getbbox(); src=src.crop(bb); mk=mk.crop(bb)
    sc=min((H-220)/src.height, 860/src.width); sc=max(sc,620/src.width); w,h=int(src.width*sc),int(src.height*sc)
    return src.resize((w,h),Image.LANCZOS), mk.resize((w,h),Image.LANCZOS)
def compor(key,dx=0):
    img=BG.copy(); s,m=figura(key)
    x=290-s.width//2+dx; y=max(220,H-s.height)
    hh=min(s.height,H-y)
    if y+s.height<H: y=H-s.height  # figura curta: encosta no rodapé
    hh=H-y
    a=np.array(m,np.float32)[:hh,:,None]/255; f=np.array(s,np.float32)[:hh]
    x0,x1=max(0,x),min(W,x+s.width); sl=slice(x0-x,x1-x)
    img[y:H,x0:x1]=img[y:H,x0:x1]*(1-a[:,sl])+f[:,sl]*a[:,sl]
    xx=np.arange(W,dtype=np.float32)
    sh=np.clip((xx-520)/150,0,1)**1.2*0.85   # escurece a área do texto
    img=img*(1-sh[None,:,None])+np.array([10,8,6])*sh[None,:,None]
    yy=np.arange(H,dtype=np.float32); bt=np.clip((yy-1180)/260,0,1)*0.55
    img=img*(1-bt[:,None,None])
    return Image.fromarray(img.astype(np.uint8))
def fmt(t): return t.replace('[[','<span class="g">').replace(']]','</span>')
CSS=f"""html,body{{margin:0;width:{W}px;height:{H}px}}
#c{{position:absolute;left:575px;width:470px;top:0;height:{H}px;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center}}
#q{{font-family:SS6;font-size:{FS}px;line-height:1.13;color:#F6F1E6;letter-spacing:-0.8px;text-shadow:0 3px 14px rgba(0,0,0,.7)}}
#q .g{{color:#EDB848;font-family:SS7}} #q .qm{{color:#EDB848;font-family:SS7}}
.ln{{width:330px;height:2px;margin:34px 0 22px;background:linear-gradient(90deg,rgba(237,184,72,0),#EDB848,rgba(237,184,72,0))}}
#n{{font-family:SS7;font-size:52px;color:#EDB848;line-height:1;white-space:nowrap}}
#h{{font-family:SSI6;font-size:25px;color:#D9B867;margin-top:14px;letter-spacing:.3px}}"""
def html(it,bgdata):
    q=fmt(it['frase'])
    if not it.get('nome'): q=f'<span class="qm">“</span>{q}<span class="qm">”</span>'
    nome=f"<div id='n'>{it['nome']}</div>" if it.get('nome') else ''
    return f"<html><head><style>{FONTS}{CSS}</style></head><body style=\"background:url('{bgdata}')\"><div id='c'><div id='q'>{q}</div><div class='ln'></div>{nome}<div id='h'>@legadoheroisdafe</div></div></body></html>"
if __name__=='__main__':
    items=json.load(open(sys.argv[1])); out=sys.argv[2]; os.makedirs(out,exist_ok=True)
    only=sys.argv[3:] 
    with sync_playwright() as p:
        b=p.chromium.launch(); pg=b.new_page(viewport={'width':W,'height':H})
        for i,it in enumerate(items,1):
            if only and str(i) not in only: continue
            tmp=f'/tmp/bg_{i}.png'; compor(it['foto'],it.get('dx',0)).save(tmp)
            pg.set_content(html(it,b64(tmp,'image/png'))); pg.wait_for_timeout(250)
            fn=f"{out}/{i:02d}_{it['id']}.png"; pg.screenshot(path=fn)
            print(fn)
        b.close()
