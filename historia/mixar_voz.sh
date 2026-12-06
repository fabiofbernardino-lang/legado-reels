#!/bin/sh
# Junta vídeo + narração com volume alto (padrão desde 06/12/2026: cerca de -12 LUFS, pico -1 dB)
# uso: sh mixar_voz.sh video.mp4 voz.wav saida.mp4
ffmpeg -v error -y -i "$1" -i "$2" -map 0:v -map 1:a -c:v copy \
  -af "acompressor=threshold=-20dB:ratio=3:attack=5:release=120:makeup=2,loudnorm=I=-11:TP=-1:LRA=7,volume=2.8dB,alimiter=limit=0.89:level=false" \
  -ar 48000 -c:a aac -b:a 192k -shortest "$3"
