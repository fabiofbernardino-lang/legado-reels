"""Narração automática (voz pm_alex, Kokoro, pt-BR) para os Reels de história.
Uso: python3 -I historia/narrar.py roteiro.json roteiro_voz.json narracao.wav
Cada cena precisa de "fala" (texto falado: números por extenso, nomes estrangeiros escritos
como se pronunciam, ex.: Spurgeon -> "Spârgen"). Opcional: "fala_frac" (fração da fala que
corresponde ao texto da tela, ex.: 0.62 quando a fala inclui a referência bíblica) e "pad".
Modelos: /tmp/tts/kokoro-v1.0.onnx e voices-v1.0.bin
(github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/).
Depois: historia.py roteiro_voz.json v.mp4 e juntar com ffmpeg (-map 0:v -map 1:a -c:v copy -c:a aac -shortest).
"""
import sys, json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

def main(inp, out_json, out_wav, voz='pm_alex', vel=0.92, ini=.25):
    k = Kokoro('/tmp/tts/kokoro-v1.0.onnx', '/tmp/tts/voices-v1.0.bin')
    r = json.load(open(inp)); audio = []; sr = 24000
    for c in r['cenas']:
        s, sr = k.create(c['fala'], voice=voz, speed=vel, lang='pt-br')
        idx = np.where(np.abs(s) > 0.01)[0]; s = s[idx[0]:idx[-1] + 1]
        fd = len(s) / sr; pad = c.get('pad', .6)
        c['dur'] = round(ini + fd + pad, 2); c['fala_dur'] = round(fd * c.get('fala_frac', 1) * .97, 2)
        c['fala_ini'] = ini; c['pausa'] = pad
        seg = np.zeros(int(c['dur'] * sr), np.float32); seg[int(ini * sr):int(ini * sr) + len(s)] = s; audio.append(seg)
    a = np.concatenate(audio); a = a / np.abs(a).max() * .9
    sf.write(out_wav, a, sr); json.dump(r, open(out_json, 'w'), ensure_ascii=False, indent=1)

if __name__ == '__main__':
    main(*sys.argv[1:4])
