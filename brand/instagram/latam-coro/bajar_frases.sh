#!/bin/zsh
cd "$(dirname "$0")"
for g in "AgGU14DJBuA 1064.0 1072.5" "f7au688NCsM 995.0 1003.5"; do
  set -- ${=g}; [ -f fuentes/frases/$1.mp4 ] && continue
  yt-dlp --no-update --socket-timeout 30 -f "bv*[height<=1080][ext=mp4]+ba[ext=m4a]/b[height<=1080]" --merge-output-format mp4 \
    --force-keyframes-at-cuts --download-sections "*$2-$3" -o "fuentes/frases/$1.%(ext)s" "https://www.youtube.com/watch?v=$1" > tmp/frases_$1.log 2>&1 \
    && echo "$1 OK" || echo "$1 FALLA: $(tail -1 tmp/frases_$1.log | cut -c1-120)"
  sleep 20
done
