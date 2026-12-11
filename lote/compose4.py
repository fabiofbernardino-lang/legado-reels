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
import json,sys,os,base64,pathlib,math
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
#a .et{font-family:SS6;font-style:normal;font-size:30px;letter-spacing:1.5px;color:#EDE4CF;white-space:nowrap}
#a .et b{font-family:SS7;color:#F2C14E;font-weight:normal}
#a .sep{font-family:SS5;font-style:normal;font-size:44px;color:rgba(217,184,103,.8);margin:0 -10px}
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
    css=CSS.replace('__TOP__',str(item.get('top',560 if item.get('sem_foto') else 150))).replace('__AL__',al).replace('__FS__',str(fs))
    q="<div id='q'>"+"<br>".join(fmt(l) for l in item['linhas'])+"</div>"
    nm=item.get('nome') or AU[item['foto']]['nome']
    # etiqueta "LEIA A LEGENDA COM ATENÇÃO!" (teste aprovado pelo Fabio em 09/12/2026)
    et="<span class='et'>LEIA A LEGENDA COM <b>ATENÇÃO!</b></span>" if item.get('etiqueta') else ''
    if item.get('sem_autor'): a=f"<div id='a' class='c'><span class='ln'></span>{et}<span class='ln r'></span></div>" if et else ''
    elif al=='left': a=f"<div id='a' class='l'>— {nm}"+(f" <span class='sep'>|</span> {et}" if et else '')+"</div>"
    elif et: a=f"<div id='a' class='c'><span class='ln'></span>{nm}<span class='sep'>|</span>{et}</div>"
    else: a=f"<div id='a' class='c'><span class='ln'></span>{nm}<span class='ln r'></span></div>"
    b="<div id='b'><span class='ln'></span>LEGADO DA FÉ<span class='ln'></span></div>"
    return f"<html><head><style>{FONTS}{CSS and css}</style></head><body {body_bg}>{q}{a}{b}</body></html>"

def herois_bg(pg,cx,apex):
    """Fundo padrão 'Heróis da Fé': salão de igreja em azul-marinho, colunas clássicas nas laterais,
    arco gótico dourado atrás do herói e luz dourada vinda do alto (como de um vitral)."""
    R=760; x0=cx-R/2; x1=cx+R/2; ys=apex+0.866*R
    def coluna(x,w):
        fl="".join(f'<rect x="{x+12+i*(w-24)/6:.1f}" y="860" width="3" height="1060" fill="#C9A45C" opacity=".07"/>' for i in range(7))
        return (f'<rect x="{x}" y="770" width="{w}" height="1150" fill="url(#col)"/>{fl}'
                f'<rect x="{x-18}" y="740" width="{w+36}" height="34" fill="#13263c"/><rect x="{x-18}" y="740" width="{w+36}" height="2" fill="#D9B867" opacity=".35"/>'
                f'<rect x="{x-8}" y="774" width="{w+16}" height="60" fill="#0f2033"/>'
                f'<circle cx="{x+6}" cy="804" r="20" fill="none" stroke="#D9B867" stroke-opacity=".25" stroke-width="2"/>'
                f'<circle cx="{x+w-6}" cy="804" r="20" fill="none" stroke="#D9B867" stroke-opacity=".25" stroke-width="2"/>')
    def arco(d,sw,op):
        a=x0+d; b=x1-d; r=R-2*d; ap=apex+d*1.15; s_=ap+0.866*r
        return f'<path d="M{a},1920 L{a},{s_:.0f} A{r},{r} 0 0 1 {cx},{ap:.0f} A{r},{r} 0 0 1 {b},{s_:.0f} L{b},1920" fill="none" stroke="#D9B867" stroke-width="{sw}" stroke-opacity="{op}"/>'
    rays="".join(f'<line x1="{cx}" y1="{apex}" x2="{cx+(i-6)*120}" y2="1920" stroke="#E9C67A" stroke-width="40" stroke-opacity=".025"/>' for i in range(13))
    svg=f"""<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920">
<defs>
<linearGradient id="bgd" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0B1B30"/><stop offset=".55" stop-color="#081426"/><stop offset="1" stop-color="#040A14"/></linearGradient>
<radialGradient id="glow" cx="{cx}" cy="{apex+260}" r="760" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#E8B964" stop-opacity=".30"/><stop offset=".45" stop-color="#B9873C" stop-opacity=".10"/><stop offset="1" stop-color="#B9873C" stop-opacity="0"/></radialGradient>
<linearGradient id="inner" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1D3A5C" stop-opacity=".85"/><stop offset="1" stop-color="#0B1B30" stop-opacity=".2"/></linearGradient>
<linearGradient id="col" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#0a1828"/><stop offset=".5" stop-color="#132b45"/><stop offset="1" stop-color="#0a1828"/></linearGradient>
<filter id="grain"><feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves="3" seed="7"/><feColorMatrix values="0 0 0 0 .85  0 0 0 0 .72  0 0 0 0 .45  0 0 0 .10 0"/></filter>
<filter id="stone"><feTurbulence type="fractalNoise" baseFrequency=".012 .03" numOctaves="4" seed="3"/><feColorMatrix values="0 0 0 0 .3  0 0 0 0 .4  0 0 0 0 .55  0 0 0 .10 0"/></filter>
<clipPath id="ac"><path d="M{x0},1920 L{x0},{ys:.0f} A{R},{R} 0 0 1 {cx},{apex} A{R},{R} 0 0 1 {x1},{ys:.0f} L{x1},1920 Z"/></clipPath>
</defs>
<rect width="1080" height="1920" fill="url(#bgd)"/>
<rect width="1080" height="1920" filter="url(#stone)"/>
{coluna(28,120)}{coluna(932,120)}
<g clip-path="url(#ac)"><rect width="1080" height="1920" fill="url(#inner)"/>{rays}</g>
<rect width="1080" height="1920" fill="url(#glow)"/>
{arco(0,3,.75)}{arco(20,1.5,.4)}
<rect width="1080" height="1920" filter="url(#grain)"/>
</svg>"""
    pg.set_content(f"<html><body style='margin:0'>{svg}</body></html>"); pg.wait_for_timeout(300)
    pg.screenshot(path=S+'lote/_h.png',clip={'x':0,'y':0,'width':1080,'height':1920})
    return np.array(Image.open(S+'lote/_h.png').convert('RGB')).astype(float)/255

PALETAS={'azul-real':('#1C4A8C','#0B2350','#02081A'),'carmim':('#9E1B22','#4A0A10','#120205'),'esmeralda':('#0F6B4F','#063427','#010D09'),'purpura':('#5B2A86','#2A0F45','#0A0314'),'azul':('#173257','#0A1830','#02060D')}
def emblema_bg(pg,cx,cy,sc=1.25,seed=5,paleta='azul-real',op=.16):
    """Fundo 'Escudo da Fé': emblema dourado original (escudo da fé + espada do Espírito, Ef 6:16-17;
    Bíblia aberta, cruz e louros) brilhando atrás do herói, com raios de glória e partículas douradas."""
    import sys as _s; _s.path.insert(0,S+'emblema'); import emblema as E, random
    rnd=random.Random(seed)
    rays="".join(f'<path d="M{cx},{cy} L{cx+1600*math.cos(math.radians(a-2.2)):.0f},{cy+1600*math.sin(math.radians(a-2.2)):.0f} L{cx+1600*math.cos(math.radians(a+2.2)):.0f},{cy+1600*math.sin(math.radians(a+2.2)):.0f} Z" fill="#F3CF74"/>' for a in range(0,360,10))
    dots="".join(f'<circle cx="{rnd.uniform(0,1080):.0f}" cy="{rnd.uniform(0,1920):.0f}" r="{rnd.choice([1.2,1.6,2.2,3])}" fill="#FFE3A0" opacity="{rnd.uniform(.12,.35):.2f}"/>' for _ in range(35))
    svg=f"""<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920"><defs>{E.defs()}
<radialGradient id="base" cx="{cx}" cy="{cy-150}" r="1300" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="{PALETAS[paleta][0]}"/><stop offset=".45" stop-color="{PALETAS[paleta][1]}"/><stop offset="1" stop-color="{PALETAS[paleta][2]}"/></radialGradient>
<radialGradient id="glow" cx="{cx}" cy="{cy-250}" r="700" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#FFD27A" stop-opacity=".22"/><stop offset=".35" stop-color="#E9A93C" stop-opacity=".08"/><stop offset="1" stop-color="#E9A93C" stop-opacity="0"/></radialGradient>
<radialGradient id="rm" cx="{cx}" cy="{cy-200}" r="1100" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#fff" stop-opacity=".06"/><stop offset=".6" stop-color="#fff" stop-opacity=".02"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
<mask id="raymask"><rect width="1080" height="1920" fill="url(#rm)"/></mask>
<filter id="soft"><feGaussianBlur stdDeviation="1.2"/></filter><filter id="bl"><feGaussianBlur stdDeviation="40"/></filter>
<filter id="grain"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="4"/><feColorMatrix values="0 0 0 0 .9  0 0 0 0 .8  0 0 0 0 .5  0 0 0 .07 0"/></filter>
</defs>
<rect width="1080" height="1920" fill="url(#base)"/>
<g mask="url(#raymask)">{rays}</g>
<rect width="1080" height="1920" fill="url(#glow)"/>
<g transform="translate({cx},{cy}) scale({sc})" opacity=".12" filter="url(#bl)">{E.emblema()}</g>
<g transform="translate({cx},{cy}) scale({sc})" opacity="{op}">{E.emblema()}</g>
<g filter="url(#soft)">{dots}</g>
<rect width="1080" height="1920" filter="url(#grain)"/>
</svg>"""
    pg.set_content(f"<html><body style='margin:0'>{svg}</body></html>"); pg.wait_for_timeout(400)
    pg.screenshot(path=S+'lote/_h.png',clip={'x':0,'y':0,'width':1080,'height':1920})
    return np.array(Image.open(S+'lote/_h.png').convert('RGB')).astype(float)/255
def build(item,outdir,pg):
    c=AU.get(item.get('foto'),{}); color=COL.get(item.get('cor'),COL['azul-noite'])
    fs=item.get('fs',96)
    # mede o bloco de texto e reduz a fonte se passar da largura ou de ~44% da altura
    while True:
        pg.set_content(page(item,fs)); pg.wait_for_timeout(350)
        m=pg.evaluate("""()=>{const q=document.getElementById('q');const r=q.getBoundingClientRect();
          let w=q.scrollWidth+70;const rg=document.createRange();rg.selectNodeContents(q);for(const x of rg.getClientRects()){w=Math.max(w,x.right)}
          return {bottom:r.bottom,right:w}}""")
        if (m['right']<=1015 and m['bottom']<=item.get('max_bottom',1300 if item.get('sem_foto') else 915)) or fs<=70: break
        fs-=2
    AUT=int(m['bottom'])+22
    pg.evaluate(f"()=>{{const a=document.getElementById('a'); if(a) a.style.top='{AUT}px'}}")
    abot=AUT+62 if (not item.get('sem_autor') or item.get('etiqueta')) else int(m['bottom'])
    if item.get('sem_foto'):
        # Reels sem retrato (ex.: autor vivo sem foto autorizada): frase no centro, emblema como marca-d'água atrás dela
        dx=0; pw=W; Pm=np.zeros((H,W,3)); MA=np.zeros((H,W))
        sc=item.get('emb_sc',1.0)
        bg=emblema_bg(pg,W//2,int(item.get('emb_cy',1000)),sc,paleta=item.get('paleta','azul-real'),op=item.get('emb_op',.18))
        bg=bg*(1-0.8*ss(1580,1920,yy))[...,None]
        Image.fromarray((np.clip(bg,0,1)*255).astype('uint8')).save(S+'lote/_b.png')
        b64=base64.b64encode(pathlib.Path(S+'lote/_b.png').read_bytes()).decode()
        pg.set_content(page(item,fs,f"style='background:url(data:image/png;base64,{b64})'")); pg.wait_for_timeout(350)
        pg.evaluate(f"()=>{{const a=document.getElementById('a'); if(a) a.style.top='{AUT}px'}}")
        out=os.path.join(outdir,item['id']+'_capa.png'); pg.screenshot(path=out); return out,fs
    # foto
    src=Image.open(S+c['src']).convert('RGB'); mk=Image.open(S+c['mask']).convert('L')
    if item.get('pb'): src=src.convert('L').convert('RGB')
    pw=item.get('pw',1100); ph=int(pw*src.height/src.width)
    ca=np.array(src.resize((pw,ph),Image.LANCZOS)).astype(float)/255
    mk2=mk.resize((pw,ph),Image.LANCZOS)
    for _ in range(item.get('erode',0)): mk2=mk2.filter(ImageFilter.MinFilter(3))
    mm=np.array(mk2.filter(ImageFilter.GaussianBlur(item.get('blur',1.4)))).astype(float)/255
    hy=item.get('head_y',c.get('m2_head_y',40))
    ptop=abot+item.get('head_gap',c.get('head_gap',75))-int(hy*pw/src.width); dx=(W-pw)//2+item.get('dx',0)
    Pm=np.zeros((H,W,3)); MA=np.zeros((H,W))
    y0=max(0,ptop); y1=min(H,ptop+ph); x0=max(0,dx); x1=min(W,dx+pw)
    Pm[y0:y1,x0:x1]=ca[y0-ptop:y1-ptop,x0-dx:x1-dx]; MA[y0:y1,x0:x1]=mm[y0-ptop:y1-ptop,x0-dx:x1-dx]
    if dx>0: MA*=ss(dx,dx+60,xx)
    if dx+pw<W: MA*=(1-ss(dx+pw-60,dx+pw,xx))
    # vinheta suave na foto (funde com o fundo, como nas referências)
    pv=np.sqrt(((xx-(dx+pw/2))/(W*0.6))**2+((yy-(ptop+ph*0.3))/(H*0.48))**2)
    Pm=Pm*(1-0.42*ss(0.4,1.05,pv))[...,None]
    if item.get('tema')=='emblema':
        sc=item.get('emb_sc',1.15)
        bg=emblema_bg(pg,int(dx+pw/2+item.get('arco_dx',0)),int(abot+20+628*sc),sc,paleta=item.get('paleta','azul-real'))
    elif item.get('tema')=='herois':
        bg=herois_bg(pg,int(dx+pw/2+item.get('arco_dx',0)),int(abot+item.get('arco_y',40)))
    elif item.get('bg_img'):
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
