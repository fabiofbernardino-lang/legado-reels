"""Alinha cada palavra da legenda com a narração real.
Uso: python alinhar.py roteiro.json audio.wav saida.json [inicio_audio_no_video]
Para cada cena com fala_ini/fala_dur: acha as pausas reais dentro da fala, casa as frases
(separadas por , . : ! ?) com os trechos de voz e distribui as palavras por sílabas faladas.
Grava cena['tempos'] (início de cada palavra, relativo à cena)."""
import json, re, subprocess, sys
import numpy as np, soundfile as sf
sys.path.insert(0, __import__('os').path.dirname(__file__))
from historia import tokens
import difflib, unicodedata
_REC = None
def rec():
    global _REC
    if _REC is None:
        import sherpa_onnx
        d = '/tmp/asr/sherpa-onnx-whisper-small/'
        _REC = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=d+'small-encoder.int8.onnx', decoder=d+'small-decoder.int8.onnx',
                                                          tokens=d+'small-tokens.txt', language='pt', task='transcribe')
    return _REC
def norm(w):
    w = unicodedata.normalize('NFD', w.lower()); w = ''.join(ch for ch in w if unicodedata.category(ch) != 'Mn')
    return re.sub(r'[^a-z0-9]', '', w)
U = 'zero um dois tres quatro cinco seis sete oito nove dez onze doze treze quatorze quinze dezesseis dezessete dezoito dezenove'.split()
D = 'x x vinte trinta quarenta cinquenta sessenta setenta oitenta noventa'.split()
C = 'x cento duzentos trezentos quatrocentos quinhentos seiscentos setecentos oitocentos novecentos'.split()
def extenso(n):
    if n < 20: return [U[n]]
    if n < 100: return [D[n//10]] + (['e'] + [U[n%10]] if n % 10 else [])
    if n < 1000:
        if n == 100: return ['cem']
        return [C[n//100]] + (['e'] + extenso(n % 100) if n % 100 else [])
    m, r_ = divmod(n, 1000)
    return ([] if m == 1 else extenso(m)) + ['mil'] + ((['e'] if r_ < 100 or r_ % 100 == 0 else []) + extenso(r_) if r_ else [])
def palavras(w):
    """palavra normalizada; números viram palavras por extenso"""
    w = norm(w)
    if w.isdigit() and len(w) < 7: return extenso(int(w))
    return [w] if w else []
def transcreve(a, sr, b, e):
    import librosa
    x = a[int(b*sr):int(e*sr)].astype(np.float32)
    if sr != 16000: x = librosa.resample(x, orig_sr=sr, target_sr=16000)
    x = np.concatenate([np.zeros(4000, np.float32), x, np.zeros(16000, np.float32)])  # folga: evita corte por limite de tokens
    st = rec().create_stream(); st.accept_waveform(16000, x); rec().decode_stream(st)
    return [q for w in st.result.text.split() for q in palavras(w)]

NUM = {'1856': 'mil oitocentos e cinquenta e seis', '22': 'vinte e dois', '12 mil': 'doze mil', '10 mil': 'dez mil',
       '7': 'sete', '28': 'vinte e oito', '2:9': 'dois nove'}

def silabas(w):
    w = w.lower().strip('.,:;!?"“”()—-')
    w = NUM.get(w, w)
    if re.fullmatch(r'[\d:]+', w):  # número não mapeado: ~2 sílabas por dígito
        return 2 * len(re.sub(r'\D', '', w))
    n = len(re.findall(r'[aeiouáéíóúâêôãõày]+', w))
    return max(n, 1)

def trechos(a, sr, t0, t1, thr=0.012, min_sil=0.09):
    """trechos de voz entre t0 e t1 (segundos) separados por silêncios >= min_sil"""
    t0 = max(t0, 0.0); x = a[int(t0*sr):int(t1*sr)]
    hop = int(sr*0.01); n = len(x)//hop
    e = np.array([np.sqrt(np.mean(x[i*hop:(i+1)*hop]**2)) for i in range(n)])
    voz = e > thr
    segs = []; i = 0
    while i < n:
        if voz[i]:
            j = i
            while j < n and (voz[j] or (j+int(min_sil/0.01) < n and voz[j:j+int(min_sil/0.01)].any())): j += 1
            segs.append((t0+i*0.01, t0+j*0.01)); i = j
        else: i += 1
    return segs

def main(rot, aud, out, off=0.0):
    r = json.load(open(rot)); a, sr = sf.read(aud)
    if a.ndim > 1: a = a.mean(1)
    t = 0.0
    for c in r['cenas']:
        if c.get('fala_dur'):
            s0 = t + c['fala_ini'] - off; s1 = s0 + c['fala_dur']
            toks = [w for w, _ in tokens(c['texto'])]
            segs = trechos(a, sr, s0 - 0.05, s1 + 0.1)
            # ruídos curtos (< 0,12 s) não são palavras: junta ao trecho vizinho mais próximo
            k = 0
            while len(segs) > 1 and k < len(segs):
                if segs[k][1] - segs[k][0] < 0.12:
                    if k == 0: segs[0:2] = [(segs[0][0], segs[1][1])]
                    elif k == len(segs) - 1: segs[k-1:k+1] = [(segs[k-1][0], segs[k][1])]
                    elif segs[k][0] - segs[k-1][1] <= segs[k+1][0] - segs[k][1]: segs[k-1:k+1] = [(segs[k-1][0], segs[k][1])]
                    else: segs[k:k+2] = [(segs[k][0], segs[k+1][1])]
                    k = 0
                else: k += 1
            if not segs:
                t += c['dur']; continue
            syl = np.array([silabas(w) for w in toks], float)
            pont = [bool(re.search(r'[,.:;!?]$', w)) for w in toks]
            n, m = len(toks), len(segs)
            # 1) transcreve cada trecho de voz e casa as palavras ouvidas com as do texto
            ouv, seg_de = [], []
            for k, (b0, e0) in enumerate(segs):
                for w in transcreve(a, sr, max(b0 - 0.05, 0), e0 + 0.05): ouv.append(w); seg_de.append(k)
            sub, dono = [], []
            for i, w in enumerate(toks):
                for p_ in w.split():
                    for q in palavras(p_): sub.append(q); dono.append(i)
            seg_tok = [None] * n
            sm = difflib.SequenceMatcher(None, sub, ouv, autojunk=False)
            for bl in sm.get_matching_blocks():
                for q in range(bl.size):
                    i = dono[bl.a + q]
                    if seg_tok[i] is None: seg_tok[i] = seg_de[bl.b + q]
            # 2) palavras não reconhecidas: herdam do vizinho; garante ordem crescente
            for i in range(n):
                if seg_tok[i] is None: seg_tok[i] = seg_tok[i-1] if i else 0
            for i in range(1, n): seg_tok[i] = max(seg_tok[i], seg_tok[i-1])
            cortes = [0] + [i for i in range(1, n) if seg_tok[i] != seg_tok[i-1]] + [n]
            usados = [seg_tok[c_] for c_ in cortes[:-1]]
            print('   ouvido:', ' | '.join(' '.join(w for w, k_ in zip(ouv, seg_de) if k_ == k) for k in range(len(segs))))
            tempos = [0.0] * n
            for k in range(len(cortes) - 1):
                j0, j1 = cortes[k], cortes[k+1]
                ks = usados[k]; ke = usados[k+1] - 1 if k + 1 < len(usados) else len(segs) - 1
                b0, e0 = segs[ks][0], segs[ke][1]
                ss = syl[j0:j1]; cc = np.concatenate([[0], np.cumsum(ss)]) / ss.sum()
                for q, wi in enumerate(range(j0, j1)): tempos[wi] = round(b0 + cc[q] * (e0 - b0) - t + off, 3)
            c['tempos'] = tempos
            print(f"cena {t:5.2f}s ({len(segs)} trechos):", ' '.join(f"{w}@{x+t:.2f}" for w, x in zip(toks, tempos)))
        t += c['dur']
    json.dump(r, open(out, 'w'), ensure_ascii=False, indent=1)

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]) if len(sys.argv) > 4 else 0.0)
