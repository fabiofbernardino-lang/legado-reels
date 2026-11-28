# Layout "modelo 2" (baseado nos Reels de referencia do usuario, 19/11/2026)
import json,sys,os,base64,pathlib
import numpy as np
from PIL import Image, ImageFilter
from playwright.sync_api import sync_playwright
import os
S=os.environ.get('LEGADO_DIR',os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/')
W,H=1080,1920
def ss(e0,e1,x):
    t=np.clip((x-e0)/(e1-e0),0,1); return t*t*(3-2*t)
orig=np.array(Image.open(S+'reel/orig.png').convert('RGB')).astype(float)/255
strip=orig[0:170]; rows=[];f=False;y=0
while y<H: rows.append(strip[::-1] if f else strip); f=not f; y+=170
tex=np.concatenate(rows)[:H]
L=0.2126*tex[...,0]+0.7152*tex[...,1]+0.0722*tex[...,2]
yy,xx=np.mgrid[0:H,0:W]
r=np.sqrt(((xx-W/2)/(W*0.75))**2+((yy-H*0.45)/(H*0.62))**2)
VIG=(1-0.5*ss(0.5,1.15,r))[...,None]
COL={'azul-petroleo':(0.05,0.125,0.165),'oliva':(0.175,0.15,0.075),'azul-noite':(0.025,0.07,0.095),'vinho':(0.25,0.065,0.075),'verde-musgo':(0.075,0.14,0.105)}
AU=json.load(open(S+'lote/autores.json'))
F6='data:font/ttf;base64,'+base64.b64encode(pathlib.Path(S+'fonts/SourceSerif4-600.ttf').read_bytes()).decode(); F5='data:font/ttf;base64,'+base64.b64encode(pathlib.Path(S+'fonts/SourceSerif4-500.ttf').read_bytes()).decode()
css_t=f"""@font-face{{font-family:SS6;src:url('{F6}')}} @font-face{{font-family:SS5;src:url('{F5}')}}
html,body{{margin:0;width:1080px;height:1920px;background:transparent}}
.l{{position:absolute;left:0;width:1080px;text-align:center;font-family:SS6;font-size:__FS__px;color:#F3EEE2;letter-spacing:-0.5px;white-space:nowrap;transform:scaleX(.9);text-shadow:0 2px 10px rgba(0,0,0,.45)}}
.g{{color:#E9B94C}}
.a{{position:absolute;left:0;width:1080px;text-align:center;font-family:SS5;font-size:42px;color:#D9B867;letter-spacing:.5px}}
.b{{position:absolute;left:0;width:1080px;top:1800px;text-align:center;font-family:SS5;font-size:28px;color:rgba(230,215,185,.78);letter-spacing:9px}}"""
def fmt(line):
    out='';i=0
    while True:
        a=line.find('[[',i)
        if a<0: out+=line[i:];break
        b=line.find(']]',a)
        if b<0: out+=line[i:].replace('[[','');break
        out+=line[i:a]+f'<span class="g">{line[a+2:b]}</span>'; i=b+2
    return out
def build(item,outdir,pg):
    c=AU[item['foto']]; color=COL[item['cor']]
    bg=np.clip(np.array(color)[None,None,:]*(0.75+0.25*np.clip(L[...,None]/0.054,0,3)),0,1)*VIG
    lines=item['linhas']; n=len(lines); fs=item.get('fs',86)
    AUT=item.get('autor_top',705)
    while True:
        P=int(fs*1.15); top0=AUT-28-n*P
        css=css_t.replace('__FS__',str(fs))
        body="".join(f"<div class='l' style='top:{top0+i*P}px'>{fmt(l)}</div>" for i,l in enumerate(lines))
        pg.set_content(f"<html><head><style>{css}</style></head><body>{body}</body></html>"); pg.wait_for_timeout(400)
        pg.screenshot(path=S+'lote/_t.png',omit_background=True)
        a=np.array(Image.open(S+'lote/_t.png'))[...,3]; cols=np.where(a.max(0)>40)[0]
        if (cols.min()>=60 and cols.max()<=W-60) or fs<=64: break
        fs-=2
    # foto
    src=Image.open(S+c['src']).convert('RGB'); mk=Image.open(S+c['mask']).convert('L')
    pw,ph=item['pw'],int(item['pw']*src.height/src.width)
    ca=np.array(src.resize((pw,ph),Image.LANCZOS)).astype(float)/255
    mk2=mk.resize((pw,ph),Image.LANCZOS)
    for _ in range(item.get('erode',0)): mk2=mk2.filter(ImageFilter.MinFilter(3))
    m=np.array(mk2.filter(ImageFilter.GaussianBlur(item.get('blur',1.2)))).astype(float)/255
    ptop=AUT+item.get('gap',95)-int(item['head_y']*pw/src.width); dx=(W-pw)//2+item.get('dx',0)
    Pm=np.zeros((H,W,3)); MA=np.zeros((H,W))
    y0=max(0,ptop); y1=min(H,ptop+ph); x0=max(0,dx); x1=min(W,dx+pw)
    Pm[y0:y1,x0:x1]=ca[y0-ptop:y1-ptop,x0-dx:x1-dx]; MA[y0:y1,x0:x1]=m[y0-ptop:y1-ptop,x0-dx:x1-dx]
    if dx>0: MA*=ss(dx,dx+60,xx)
    if dx+pw<W: MA*=(1-ss(dx+pw-60,dx+pw,xx))
    pv=np.sqrt(((xx-W/2)/(W*0.62))**2+((yy-(ptop+ph*0.32))/(H*0.5))**2)
    Pm=Pm*(1-0.38*ss(0.45,1.05,pv))[...,None]
    halo=np.array(Image.fromarray((MA*255).astype('uint8')).filter(ImageFilter.GaussianBlur(60))).astype(float)/255
    bg=bg*(1-0.3*halo[...,None]); bg=bg*(1-MA[...,None])+Pm*MA[...,None]
    bg=bg*(1-0.78*ss(1560,1900,yy))[...,None]
    Image.fromarray((np.clip(bg,0,1)*255).astype('uint8')).save(S+'lote/_b.png')
    b64=base64.b64encode(pathlib.Path(S+'lote/_b.png').read_bytes()).decode()
    nm=item.get('nome',c['nome'])
    auth='' if item.get('sem_autor') else f"<div class='a' style='top:{AUT}px'>{nm}</div>"
    brand="<div class='b'>LEGADO DA FÉ</div>"
    pg.set_content(f"<html><head><style>{css}</style></head><body style='background:url(data:image/png;base64,{b64})'>{body}{auth}{brand}</body></html>"); pg.wait_for_timeout(300)
    out=os.path.join(outdir,item['id']+'_capa.png'); pg.screenshot(path=out); return out,fs
items=json.load(open(sys.argv[1])); outdir=sys.argv[2]; os.makedirs(outdir,exist_ok=True)
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':W,'height':H})
    for it in items: o,fs=build(it,outdir,pg); print(it['id'],fs,flush=True)
    b.close()
