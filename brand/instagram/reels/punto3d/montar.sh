#!/bin/zsh
# Monta el reel: secuencia 3D (out/previa u out/final) + capa tipográfica (out/capas) + audio.
# Uso: ./montar.sh previa|final [audio.wav]   → out/punto_v2_<modo>.mp4 (sin metadatos)
set -e
D=${0:A:h}; MODO=${1:-previa}
AUDIO=${2:-$D/../punto/out/musica.wav}
SAL=$D/out/punto_v2_$MODO.mp4
ffmpeg -y -v error -framerate 30 -i "$D/out/$MODO/%04d.png" -framerate 30 -i "$D/out/capas/%04d.png" -i "$AUDIO" \
  -filter_complex "[0]scale=1080:1920:flags=lanczos[b];[b][1]overlay=format=auto,format=yuv420p[v]" \
  -map "[v]" -map 2:a -c:v libx264 -crf 17 -preset slow -c:a aac -b:a 192k -shortest \
  -map_metadata -1 -movflags +faststart "$SAL"
echo "$SAL"
