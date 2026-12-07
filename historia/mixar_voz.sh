#!/bin/sh
# Junta vídeo + narração com volume alto (padrão desde 06/12/2026: cerca de -12 LUFS, pico -1 dB)
# uso: sh mixar_voz.sh video.mp4 voz.wav saida.mp4
# Duas passadas de loudnorm (medição + correção linear) para acertar o alvo em qualquer voz;
# a voz é completada com silêncio até o fim do vídeo (a tela final não é cortada).
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$1")
PRE="acompressor=threshold=-20dB:ratio=3:attack=5:release=120:makeup=2"
J=$(ffmpeg -hide_banner -i "$2" -af "$PRE,loudnorm=I=-12:TP=-1:LRA=9:print_format=json" -f null - 2>&1 | sed -n '/^{/,/^}/p')
g(){ echo "$J" | grep "\"$1\"" | sed 's/.*: "\(.*\)".*/\1/'; }
ffmpeg -v error -y -i "$1" -i "$2" -map 0:v -map 1:a -c:v copy \
  -af "$PRE,loudnorm=I=-12:TP=-1:LRA=9:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset):linear=true,alimiter=limit=0.89:level=false,apad" \
  -ar 48000 -c:a aac -b:a 192k -t "$DUR" "$3"
