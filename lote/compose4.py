# Layout "modelo 3" (padrão aprovado pelo usuário em 30/11/2026, baseado em 5 vídeos de referência)
# Frase grande no alto (a partir de ~95 px), palavras-chave em dourado e algumas MAIORES,
# nome do autor em itálico entre filetes dourados, retrato grande de meio corpo até o rodapé,
# marca "LEGADO DA FÉ" entre filetes no rodapé.
#
# Item JSON:
#  id, foto (chave autores.json), cor, linhas (lista)
#  marcação nas linhas: [[palavra]] = dourado; {{palavra}} = dourado e GRANDE (x1.45)
#  opcionais: fs (tamanho base, padrão 96), align ('center' | 'left'), sem_autor,
#             pw (largura da foto, padrão 1100), dx, head_gap (espaço autor->topo da cabeça, padrão 40),
#             head_y (topo da cabeça na foto original; padrão m2_head_y do autores.json), pb (1 = P&B), erode, blur, nome
import json,sys,os,base64,pathlib
import numpy as np
from PIL import Image, ImageFilter
from playwright.sync_api import sync_playwright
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
r=np.sqrt(((xx-W/2)/(W*0.8))**2+((yy-H*0.4)/(H*0.65))**2)
VIG=(1-0.55*ss(0.45,1.15,r))[...,None]
COL={'azul-petroleo':(0.05,0.125,0.165),'oliva':(0.175,0.15,0.075),'azul-noite':(0.025,0.07,0.095),'vinho':(0.27,0.06,0.07),'verde-musgo':(0.075,0.14,0.105)}
AU=json.load(open(S+'lote/autores.json'))
def b64f(p,mime): return f'data:{mime};base64,'+base64.b64encode(pathlib.Path(S+'fonts/'+p).read_bytes()).decode()
FONTS=f"""@font-face{{font-family:SS6;src:url('{b64f('SourceSerif4-600.ttf','font/ttf')}')}}
@font-face{{font-family:SS5;src:url('{b64f('SourceSerif4-500.ttf','font/ttf')}')}}
@font-face{{font-family:SS7;src:url('{b64f('source-serif-4-latin-700-normal.woff2','font/woff2')}')}}
@font-face{{font-family:SSI5;src:url('{b64f('source-serif-4-latin-500-italic.woff2','font/woff2')}')}}"""
CSS="""html,body{margin:0;width:1080px;height:1920px;background:transparent}
#q{position:absolute;left:70px;width:940px;top:__TOP__px;text-align:__AL__;font-family:SS5;font-size:__FS__px;line-height:1.1;white-space:nowrap;color:#F3EEE2;letter-spacing:-0.6px;text-shadow:0 2px 12px rgba(0,0,0,.45)}
#q .g{color:#E9B94C;font-family:SS6}
#q .gb{color:#E9B94C;font-family:SS7;font-size:1.45em;line-height:1.0;letter-spacing:-1px}
#a{position:absolute;left:0;width:1080px;text-align:__AL__;font-family:SSI5;font-size:50px;color:#EAD9AE;display:flex;align-items:center;gap:26px}
#a.c{justify-content:center} #a.l{left:70px;width:auto;color:#D9B867}
#a .ln{display:inline-block;width:120px;height:2px;background:linear-gradient(90deg,rgba(217,184,103,0),rgba(217,184,103,.85))}
#a .ln.r{background:linear-gradient(90deg,rgba(217,184,103,.85),rgba(217,184,103,0))}
#b{position:absolute;left:0;width:1080px;top:1808px;display:flex;justify-content:center;align-items:center;gap:28px;font-family:SS5;font-size:32px;color:rgba(236,224,196,.85);letter-spacing:9px}
#b .ln{display:inline-block;width:120px;height:2px;background:rgba(217,184,103,.7)}"""
def fmt(line):
    out=line
    for o,c,cl in (('{{','}}','gb'),('[[',']]','g')):
        res='';i=0
        while True:
            a=out.find(o,i)
            if a<0: res+=out[i:];break
            b=out.find(c,a)
            if b<0: res+=out[i:].replace(o,'');break
            res+=out[i:a]+f'<span class="{cl}">{out[a+2:b]}</span>'; i=b+2
        out=res
    return out
def page(item,fs,body_bg=''):
    al=item.get('align','center')
    css=CSS.replace('__TOP__',str(item.get('top',95))).replace('__AL__',al).replace('__FS__',str(fs))
    q="<div id='q'>"+"<br>".join(fmt(l) for l in item['linhas'])+"</div>"
    nm=item.get('nome',AU[item['foto']]['nome'])
    if item.get('sem_autor'): a=''
    elif al=='left': a=f"<div id='a' class='l'>— {nm}</div>"
    else: a=f"<div id='a' class='c'><span class='ln'></span>{nm}<span class='ln r'></span></div>"
    b="<div id='b'><span class='ln'></span>LEGADO DA FÉ<span class='ln'></span></div>"
    return f"<html><head><style>{FONTS}{CSS and css}</style></head><body {body_bg}>{q}{a}{b}</body></html>"
def build(item,outdir,pg):
    c=AU[item['foto']]; color=COL.get(item.get('cor'),COL['azul-noite'])
    fs=item.get('fs',96)
    # mede o bloco de texto e reduz a fonte se passar da largura ou de ~44% da altura
    while True:
        pg.set_content(page(item,fs)); pg.wait_for_timeout(350)
        m=pg.evaluate("""()=>{const q=document.getElementById('q');const r=q.getBoundingClientRect();
          let w=q.scrollWidth+70;const rg=document.createRange();rg.selectNodeContents(q);for(const x of rg.getClientRects()){w=Math.max(w,x.right)}
          return {bottom:r.bottom,right:w}}""")
        if (m['right']<=1015 and m['bottom']<=item.get('max_bottom',860)) or fs<=70: break
        fs-=2
    AUT=int(m['bottom'])+22
    pg.evaluate(f"()=>{{const a=document.getElementById('a'); if(a) a.style.top='{AUT}px'}}")
    abot=AUT+62 if not item.get('sem_autor') else int(m['bottom'])
    # foto
    src=Image.open(S+c['src']).convert('RGB'); mk=Image.open(S+c['mask']).convert('L')
    if item.get('pb'): src=src.convert('L').convert('RGB')
    pw=item.get('pw',1100); ph=int(pw*src.height/src.width)
    ca=np.array(src.resize((pw,ph),Image.LANCZOS)).astype(float)/255
    mk2=mk.resize((pw,ph),Image.LANCZOS)
    for _ in range(item.get('erode',0)): mk2=mk2.filter(ImageFilter.MinFilter(3))
    mm=np.array(mk2.filter(ImageFilter.GaussianBlur(item.get('blur',1.4)))).astype(float)/255
    hy=item.get('head_y',c.get('m2_head_y',40))
    ptop=abot+item.get('head_gap',75)-int(hy*pw/src.width); dx=(W-pw)//2+item.get('dx',0)
    Pm=np.zeros((H,W,3)); MA=np.zeros((H,W))
    y0=max(0,ptop); y1=min(H,ptop+ph); x0=max(0,dx); x1=min(W,dx+pw)
    Pm[y0:y1,x0:x1]=ca[y0-ptop:y1-ptop,x0-dx:x1-dx]; MA[y0:y1,x0:x1]=mm[y0-ptop:y1-ptop,x0-dx:x1-dx]
    if dx>0: MA*=ss(dx,dx+60,xx)
    if dx+pw<W: MA*=(1-ss(dx+pw-60,dx+pw,xx))
    # vinheta suave na foto (funde com o fundo, como nas referências)
    pv=np.sqrt(((xx-(dx+pw/2))/(W*0.6))**2+((yy-(ptop+ph*0.3))/(H*0.48))**2)
    Pm=Pm*(1-0.42*ss(0.4,1.05,pv))[...,None]
    if item.get('bg_img'):
        # fundo fotográfico (paisagem) desfocado e escurecido, para a frase e o retrato se destacarem
        bi=Image.open(S+item['bg_img'] if not item['bg_img'].startswith('/') else item['bg_img']).convert('RGB')
        sc=max(W/bi.width,H/bi.height); bi=bi.resize((int(bi.width*sc+1),int(bi.height*sc+1)),Image.LANCZOS)
        ox=(bi.width-W)//2+item.get('bg_dx',0); oy=(bi.height-H)//2+item.get('bg_dy',0)
        bi=bi.crop((ox,oy,ox+W,oy+H)).filter(ImageFilter.GaussianBlur(item.get('bg_blur',5)))
        bg=np.array(bi).astype(float)/255
        dark=item.get('bg_dark',0.5)
        shade=(1-dark)*(1-0.35*(1-ss(0,900,yy)))  # topo mais escuro para a frase
        bg=bg*shade[...,None]*VIG
    else:
        bg=np.clip(np.array(color)[None,None,:]*(0.72+0.3*np.clip(L[...,None]/0.054,0,3)),0,1)*VIG
    halo=np.array(Image.fromarray((MA*255).astype('uint8')).filter(ImageFilter.GaussianBlur(70))).astype(float)/255
    bg=bg*(1-0.32*halo[...,None]); bg=bg*(1-MA[...,None])+Pm*MA[...,None]
    bg=bg*(1-0.8*ss(1580,1920,yy))[...,None]
    Image.fromarray((np.clip(bg,0,1)*255).astype('uint8')).save(S+'lote/_b.png')
    b64=base64.b64encode(pathlib.Path(S+'lote/_b.png').read_bytes()).decode()
    pg.set_content(page(item,fs,f"style='background:url(data:image/png;base64,{b64})'")); pg.wait_for_timeout(350)
    pg.evaluate(f"()=>{{const a=document.getElementById('a'); if(a) a.style.top='{AUT}px'}}")
    out=os.path.join(outdir,item['id']+'_capa.png'); pg.screenshot(path=out); return out,fs
if __name__=='__main__':
    items=json.load(open(sys.argv[1])); outdir=sys.argv[2]; os.makedirs(outdir,exist_ok=True)
    with sync_playwright() as p:
        b=p.chromium.launch(); pg=b.new_page(viewport={'width':W,'height':H})
        for it in items: o,fs=build(it,outdir,pg); print(it['id'],fs,flush=True)
        b.close()
