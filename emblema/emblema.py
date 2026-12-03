# Emblema original "Legado da Fé": escudo da fé + espada do Espírito (Efésios 6:16-17),
# Bíblia aberta com a cruz e ramos de louro (vitória dos heróis da fé, Hebreus 11).
import math
def folhas(lado):
    out=[]
    for i in range(9):
        t=i/8; ang=math.radians(200-125*t) if lado<0 else math.radians(-20+125*t)
        r=420; x=lado*abs(r*math.cos(ang))*1.0; y=-40+390*t
        x=lado*(330+40*math.sin(t*math.pi))*(1-0.55*t*t); 
        rot=lado*(-35-40*t)
        out.append(f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="22" ry="52" transform="rotate({rot:.0f} {x:.0f} {y:.0f})" fill="url(#gold)"/>')
        out.append(f'<ellipse cx="{x+lado*48:.0f}" cy="{y+16:.0f}" rx="18" ry="44" transform="rotate({rot+lado*70:.0f} {x+lado*48:.0f} {y+16:.0f})" fill="url(#gold2)"/>')
    stem=f'<path d="M{lado*330},-60 C{lado*380},120 {lado*300},300 {lado*60},420" fill="none" stroke="url(#gold2)" stroke-width="8"/>'
    return stem+"".join(out)
SHIELD="M-280,-300 Q0,-345 280,-300 L280,10 C280,200 130,300 0,365 C-130,300 -280,200 -280,10 Z"
def defs():
    return """<linearGradient id="gold" x1="0" y1="0" x2="1" y2="1">
<stop offset="0" stop-color="#FFF0B5"/><stop offset=".28" stop-color="#E9B94C"/><stop offset=".55" stop-color="#9C6B1E"/><stop offset=".78" stop-color="#F3CF74"/><stop offset="1" stop-color="#8A5C17"/></linearGradient>
<linearGradient id="gold2" x1="1" y1="0" x2="0" y2="1">
<stop offset="0" stop-color="#F7DB8A"/><stop offset=".5" stop-color="#B8842C"/><stop offset="1" stop-color="#E8BE5E"/></linearGradient>
<linearGradient id="blade" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#A9761F"/><stop offset=".5" stop-color="#FFF1BE"/><stop offset="1" stop-color="#B07C24"/></linearGradient>
<radialGradient id="field" cx=".5" cy=".35" r=".75"><stop offset="0" stop-color="#1E3D63"/><stop offset="1" stop-color="#0A1A2E"/></radialGradient>"""
def emblema():
    sword=f"""<path d="M-26,-430 L26,-430 L26,520 L0,600 L-26,520 Z" fill="url(#blade)"/>
<line x1="0" y1="-420" x2="0" y2="560" stroke="#7A4F12" stroke-width="3" opacity=".6"/>
<rect x="-30" y="-560" width="60" height="130" rx="14" fill="url(#gold2)"/>
<g fill="#7A4F12" opacity=".5">{''.join(f'<rect x="-30" y="{-550+k*22}" width="60" height="5"/>' for k in range(6))}</g>
<circle cx="0" cy="-590" r="38" fill="url(#gold)"/><circle cx="0" cy="-590" r="16" fill="#7A4F12" opacity=".55"/>
<path d="M-200,-450 Q0,-410 200,-450 L215,-418 Q0,-375 -215,-418 Z" fill="url(#gold)"/>
<circle cx="-215" cy="-434" r="22" fill="url(#gold)"/><circle cx="215" cy="-434" r="22" fill="url(#gold)"/>"""
    shield=f"""<path d="{SHIELD}" fill="url(#gold)"/>
<path d="{SHIELD}" transform="scale(.9) translate(0,-6)" fill="url(#field)"/>
<path d="{SHIELD}" transform="scale(.84) translate(0,-8)" fill="none" stroke="url(#gold2)" stroke-width="4"/>"""
    rays="".join(f'<line x1="0" y1="20" x2="{230*math.cos(math.radians(a)):.0f}" y2="{20-230*math.sin(math.radians(a)):.0f}" stroke="#F3CF74" stroke-width="5" opacity=".35"/>' for a in range(20,161,14))
    cross="""<rect x="-17" y="-190" width="34" height="200" rx="4" fill="url(#gold)"/><rect x="-75" y="-140" width="150" height="32" rx="4" fill="url(#gold)"/>"""
    book="""<path d="M0,40 C-60,10 -150,10 -200,30 L-200,190 C-150,170 -60,170 0,200 Z" fill="url(#gold)"/>
<path d="M0,40 C60,10 150,10 200,30 L200,190 C150,170 60,170 0,200 Z" fill="url(#gold2)"/>
<g stroke="#7A4F12" stroke-width="3" opacity=".55" fill="none">
<path d="M-170,65 C-120,52 -60,55 -25,72"/><path d="M-170,95 C-120,82 -60,85 -25,102"/><path d="M-170,125 C-120,112 -60,115 -25,132"/>
<path d="M170,65 C120,52 60,55 25,72"/><path d="M170,95 C120,82 60,85 25,102"/><path d="M170,125 C120,112 60,115 25,132"/></g>
<line x1="0" y1="40" x2="0" y2="200" stroke="#5C3A0C" stroke-width="5"/>"""
    return f'<g>{sword}{folhas(-1)}{folhas(1)}{shield}<g>{rays}</g>{cross}{book}</g>'
if __name__=='__main__':
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="1400" height="1600" viewBox="-700 -700 1400 1600"><defs>{defs()}</defs><rect x="-700" y="-700" width="1400" height="1600" fill="#060d18"/>{emblema()}</svg>'
    open('emblema_preview.svg','w').write(svg)
