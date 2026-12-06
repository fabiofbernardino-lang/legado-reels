"""Divide cenas alinhadas (com 'tempos') em blocos curtos de legenda (até N palavras),
mantendo a mesma imagem com zoom contínuo. Uso: python dividir.py entrada.json saida.json [max_palavras]"""
import json, re, sys
sys.path.insert(0, __import__('os').path.dirname(__file__))
from historia import tokens

def main(src, dst, maxw=6):
    r = json.load(open(src)); out = []
    for c in r['cenas']:
        tp = c.get('tempos')
        if not tp:
            out.append(c); continue
        toks = [w for w, _ in tokens(c['texto'])]
        raw = re.findall(r'\{\{.*?\}\}|\S+', c['texto'])  # palavras com marcação original
        assert len(raw) == len(toks), (raw, toks)
        grupos, cur = [], []
        for i, w in enumerate(toks):
            cur.append(i)
            fim = re.search(r'[.!?:;]$', w) or (re.search(r',$', w) and len(cur) >= 3) or len(cur) >= maxw
            if fim: grupos.append(cur); cur = []
        if cur:
            if grupos and len(cur) <= 2 and len(grupos[-1]) + len(cur) <= maxw + 1: grupos[-1] += cur
            else: grupos.append(cur)
        # junta blocos curtos demais (< 0,7 s) ou palavra solta que completa a frase anterior
        def ini_g(g): return tp[g[0]]
        k = 1
        while k < len(grupos):
            fim_k = tp[grupos[k+1][0]] if k + 1 < len(grupos) else c['dur']
            curto = fim_k - ini_g(grupos[k]) < 0.7
            solta = len(grupos[k]) == 1 and not re.search(r'[.!?:;]$', toks[grupos[k-1][-1]])
            if (curto or solta) and len(grupos[k-1]) + len(grupos[k]) <= maxw + 2:
                grupos[k-1] += grupos[k]; del grupos[k]
            else: k += 1
        z0, z1 = c.get('zoom', [1.0, 1.1]); D = c['dur']
        for gi, g in enumerate(grupos):
            ini = 0.0 if gi == 0 else tp[g[0]]
            fim = D if gi == len(grupos) - 1 else tp[grupos[gi+1][0]]
            n = dict(c); n['texto'] = ' '.join(raw[i] for i in g)
            n['tempos'] = [round(tp[i] - ini, 3) for i in g]
            n['dur'] = round(fim - ini, 3)
            n['zoom'] = [round(z0 + (z1 - z0) * ini / D, 4), round(z0 + (z1 - z0) * fim / D, 4)]
            n['fala_ini'] = n['tempos'][0]; n['fala_dur'] = round(max(n['dur'] - n['tempos'][0] - 0.1, 0.2), 3); n['pausa'] = 0
            if gi > 0: n['sem_fade'] = True
            out.append(n)
    r['cenas'] = out
    json.dump(r, open(dst, 'w'), ensure_ascii=False, indent=1)
    for c in out: print(f"{c['dur']:5.2f}s  {c['texto']}")

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 6)
