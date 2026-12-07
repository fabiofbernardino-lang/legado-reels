"""Reels 'A história por trás da frase' — cenas com zoom lento + legenda palavra por palavra.
Uso: python3 historia.py roteiro.json saida.mp4
roteiro.json: {"cenas":[{"img":"path","dur":5.0,"texto":"...","destaques":["palavra"],"pos":"meio|baixo","fx":"fogo|null","zoom":[1.0,1.08]}],
               "fim":{...}}  (texto em {{ }} = palavra-chave dourada)
"""
import json, sys, subprocess, re, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
RAIZ = '/home/claude/legado-reels/'
F_REG = ImageFont.truetype(RAIZ + 'fonts/SourceSerif4-500.ttf', 78)
F_BOLD = ImageFont.truetype(RAIZ + 'fonts/SourceSerif4-600.ttf', 78)
F_SMALL = ImageFont.truetype(RAIZ + 'fonts/SourceSerif4-500.ttf', 30)
F_REF = ImageFont.truetype(RAIZ + 'fonts/SourceSerif4-600.ttf', 46)
# estilo 'impacto' (padrão a partir de 06/12/2026, modelo enviado pelo Fabio):
# maiúsculas em fonte condensada grossa (Anton), sem caixa, palavras surgindo uma a uma,
# palavra falada em amarelo, texto pequeno centralizado um pouco abaixo do meio
F_IMP = ImageFont.truetype(RAIZ + 'fonts/Anton-Regular.ttf', 66)
AMARELO = (247, 208, 32)
F_TIT = ImageFont.truetype(RAIZ + 'fonts/Anton-Regular.ttf', 104)


def desenha_titulo(img, texto, y0=470):
    """título FIXO do gancho (visível desde o 1º quadro): maiúsculas, {{palavra}} em amarelo, até 3 linhas"""
    d = ImageDraw.Draw(img)
    toks = [(w.replace('{{', '').replace('}}', '').upper(), w.startswith('{{') or w.endswith('}}')) for w in texto.split()]
    linhas, lin = [], []
    for t in toks:
        if lin and F_TIT.getlength(' '.join(w for w, _ in lin + [t])) > 940: linhas.append(lin); lin = []
        lin.append(t)
    linhas.append(lin)
    y = y0
    for lin in linhas:
        x = (W - F_TIT.getlength(' '.join(w for w, _ in lin))) / 2
        for w, g in lin:
            d.text((x, y), w, font=F_TIT, fill=AMARELO if g else BRANCO, stroke_width=4, stroke_fill=(0, 0, 0))
            x += F_TIT.getlength(w + ' ')
        y += 122
ESTILO = {'nome': 'classico'}
BRANCO = (243, 238, 226); OURO = (233, 185, 76)


def carrega(path, zoom_max):
    im = Image.open(path).convert('RGB')
    s = max(W / im.width, H / im.height) * zoom_max
    return im.resize((int(im.width * s + 2), int(im.height * s + 2)), Image.LANCZOS)


def kenburns(big, z, zmax, cx=.5, cy=.5):
    # z de 1..zmax: recorte proporcional
    cw, ch = W * zmax / z, H * zmax / z
    x0 = (big.width - cw) * cx; y0 = (big.height - ch) * cy
    # recorte com precisão de subpixel: movimento suave, sem tremidas
    return big.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))


def tokens(texto):
    out = []
    for w in texto.split():
        gold = w.startswith('{{') or w.endswith('}}')
        out.append((w.replace('{{', '').replace('}}', '').replace('_', ' '), gold))
    return out


def chunks(toks, maxw=900, unico=False):
    """agrupa palavras em blocos de até 2 linhas (unico=True: um bloco só, várias linhas)"""
    if ESTILO['nome'] == 'impacto':
        maxw = 640
        F_BOLD_ = F_IMP
        toks = [(w.upper(), g) for w, g in toks]
    else:
        F_BOLD_ = F_BOLD
    blocos, linhas, linha = [], [], []
    if unico:
        for t in toks:
            if linha and F_BOLD_.getlength(' '.join(w for w, _ in linha + [t])) > maxw:
                linhas.append(linha); linha = []
            linha.append(t)
        return [linhas + [linha]]
    def larg(ws): return F_BOLD_.getlength(' '.join(w for w, _ in ws))
    for t in toks:
        if larg(linha + [t]) > maxw:
            linhas.append(linha); linha = [t]
            if len(linhas) == 2:
                blocos.append(linhas); linhas = []
        else:
            linha.append(t)
        if t[0].endswith(('.', '!', '?', ':')) and (linhas or linha):
            linhas.append(linha); linha = []
            blocos.append(linhas); linhas = []
    if linha: linhas.append(linha)
    if linhas: blocos.append(linhas)
    return [b for b in blocos if any(b)]


def desenha_impacto(img, bloco, ativo_idx, y_centro):
    d = ImageDraw.Draw(img)
    lh = 80; n = len(bloco); y = y_centro - n * lh / 2; k = 0
    for linha in bloco:
        lw = F_IMP.getlength(' '.join(w for w, _ in linha)); x = (W - lw) / 2
        for w, _ in linha:
            if k > ativo_idx: break
            cor = AMARELO if k == ativo_idx else BRANCO
            d.text((x, y), w, font=F_IMP, fill=cor, stroke_width=2, stroke_fill=(0, 0, 0))
            x += F_IMP.getlength(w + ' '); k += 1
        y += lh


def desenha_bloco(img, bloco, ativo_idx, y_centro):
    if ESTILO['nome'] == 'impacto':
        return desenha_impacto(img, bloco, ativo_idx, y_centro)
    d = ImageDraw.Draw(img)
    lh = 98
    n = len(bloco)
    y = y_centro - n * lh / 2
    k = 0
    # sombra/faixa
    for li, linha in enumerate(bloco):
        txt = ' '.join(w for w, _ in linha)
        lw = F_BOLD.getlength(txt)
        x = (W - lw) / 2
        for w, gold in linha:
            f = F_BOLD
            if k > ativo_idx:
                d.text((x, y), w, font=f, fill=(95, 90, 82)); x += f.getlength(w + ' '); k += 1; continue
            cor = OURO if (gold or k == ativo_idx) else BRANCO
            if k == ativo_idx:
                ww = f.getlength(w)
                d.rounded_rectangle((x - 10, y + 6, x + ww + 10, y + lh - 2), 12, outline=OURO, width=3)
            d.text((x + 3, y + 5), w, font=f, fill=(0, 0, 0))
            d.text((x, y), w, font=f, fill=cor)
            x += f.getlength(w + ' ')
            k += 1
        y += lh


def escurecer(arr, y0, y1, forca=.65):
    yy = np.arange(H)[:, None]
    m = np.clip(1 - np.abs((yy - (y0 + y1) / 2) / ((y1 - y0) / 2)), 0, 1) ** .6 * forca
    return arr * (1 - m[..., None])


def main(rot_path, out):
    rot = json.load(open(rot_path))
    ESTILO['nome'] = rot.get('estilo', 'impacto')
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    ultimo = None
    yy, xx = np.mgrid[0:H, 0:W]
    vin = 1 - 0.45 * np.clip(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.75)) ** 2, 0, 1)
    vin = vin[..., None].astype(np.float32)
    t_acum = 0.0
    for cena in rot['cenas']:
        dur = cena['dur']; nf = int(round((t_acum + dur) * FPS)) - int(round(t_acum * FPS)); t_acum += dur
        zmin, zmax = cena.get('zoom', [1.0, 1.08])
        vproc = None
        if cena.get('video'):
            zv = cena.get('vzoom', 1.0)
            vf = f"scale={int(W*zv)}:{int(H*zv)}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS}"
            vproc = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-ss', str(cena.get('ini', 0)), '-i', cena['video'],
                                      '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
            big = None; vlast = None
        else:
            big = carrega(cena['img'], zmax)
        toks = tokens(cena['texto'])
        blocos = chunks(toks, unico=cena.get('unico', False))
        nw = len(toks)
        t_fala = dur - cena.get('pausa', .6)
        por_palavra = t_fala / max(nw, 1)
        # sincronia com narração: tempo de cada palavra proporcional ao tamanho
        if cena.get('tempos') and len(cena['tempos']) == nw:
            # tempo real de cada palavra, medido na narração (historia/alinhar.py)
            starts = np.array(cena['tempos'], float)
        elif cena.get('fala_dur'):
            ini = cena.get('fala_ini', .2); fd = cena['fala_dur']
            pes = np.array([len(w) + 2 for w, _ in toks], float); cum = np.concatenate([[0], np.cumsum(pes)]) / pes.sum()
            starts = ini + cum[:-1] * fd
        else:
            starts = np.arange(nw) * por_palavra
        ypos = {'meio': 1130 if ESTILO['nome'] == 'impacto' else 960, 'baixo': 1430, 'alto': 520}[cena.get('pos', 'meio')]
        # índice global -> (bloco, idx local)
        mapa = []
        for bi, b in enumerate(blocos):
            n = sum(len(l) for l in b)
            for j in range(n): mapa.append((bi, j))
        for f in range(nf):
            t = f / FPS
            z = zmin + (zmax - zmin) * (f / nf)
            if vproc is not None:
                buf = vproc.stdout.read(W * H * 3)
                if len(buf) == W * H * 3:
                    vlast = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
                arr = vlast.astype(np.float32)
            else:
                p_ = f / max(nf - 1, 1); e_ = p_ * p_ * (3 - 2 * p_)  # suavização (ease in-out)
                def _lerp(v): return v[0] + (v[1] - v[0]) * e_ if isinstance(v, list) else v
                # cx/cy aceitam [início, fim]: deslizamento de câmera junto com o zoom
                fr = kenburns(big, z, zmax, _lerp(cena.get('cx', .5)), _lerp(cena.get('cy', .5)))
                arr = np.asarray(fr).astype(np.float32)
            if cena.get('grade'):
                arr = arr * vin
                lum = arr.mean(axis=2, keepdims=True)
                arr = lum + (arr - lum) * 0.85
                arr[..., 0] *= 1.04; arr[..., 2] *= 0.94
            arr *= cena.get('brilho', .62)
            arr = escurecer(arr, ypos - 300, ypos + 300, .55)
            if cena.get('titulo'):
                ty = cena.get('titulo_y', 470); arr = escurecer(arr, ty - 120, ty + 420, .6)
            fx = cena.get('fx')
            if fx == 'fogo':
                pulse = max(0, np.sin(t * 9)) * .55
                arr[..., 0] = arr[..., 0] * (1 + pulse) + 60 * pulse
                arr[..., 1] *= (1 - .3 * pulse); arr[..., 2] *= (1 - .45 * pulse)
            if t < .4 and ultimo is not None and rot.get('crossfade') and not cena.get('sem_fade'):
                a = t / .4; arr = arr * a + ultimo * (1 - a)
            elif t < .3 and not rot.get('crossfade') and not cena.get('sem_fade'):  # fade de entrada
                arr *= t / .3
            base_sem_texto = arr
            img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
            if fx == 'fogo' and t < 1.2:
                img = img.transform(img.size, Image.AFFINE, (1, 0, np.sin(t * 60) * 10, 0, 1, np.cos(t * 50) * 8))
            gi = max(0, int(np.searchsorted(starts, t, side='right')) - 1)
            bi, j = mapa[gi]
            desenha_bloco(img, blocos[bi], j, ypos)
            if cena.get('titulo'):
                desenha_titulo(img, cena['titulo'], cena.get('titulo_y', 470))
            if cena.get('rodape', True):
                d = ImageDraw.Draw(img)
                txt = 'LEGADO DA FÉ'
                d.text(((W - F_SMALL.getlength(txt) * 1.0) / 2, 1820), txt, font=F_SMALL, fill=(236, 224, 196))
            if cena.get('ref'):
                d = ImageDraw.Draw(img)
                nl = len(blocos[bi]); d.text(((W - F_REF.getlength(cena['ref'])) / 2, ypos + nl * 49 + 40), cena['ref'], font=F_REF, fill=OURO)
            ff.stdin.write(img.tobytes())
        ultimo = base_sem_texto
        if vproc is not None:
            vproc.kill()
    ff.stdin.close(); ff.wait()


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
