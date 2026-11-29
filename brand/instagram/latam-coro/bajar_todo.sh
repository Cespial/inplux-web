#!/bin/zsh
# Ganchos «the future of…» (ventanas largas) y luego el coro de IA. Si YouTube bloquea, espera 30 min y reintenta.
cd "$(dirname "$0")"; mkdir -p fuentes/gancho
for g in "b1B90llg0Rs 1566.4 1571.0" "fxM9ZWkdaA0 39.4 43.6" "WPQUI0HwV-I 8.6 13.0"; do
  set -- ${=g}; [ -f fuentes/gancho/$1.mp4 ] && continue
  yt-dlp --no-update --socket-timeout 30 -f "bv*[height<=1080][ext=mp4]+ba[ext=m4a]/b[height<=1080]" --merge-output-format mp4 \
    --force-keyframes-at-cuts --download-sections "*$2-$3" -o "fuentes/gancho/$1.%(ext)s" "https://www.youtube.com/watch?v=$1" >> tmp/bajar_ia.log 2>&1 \
    && echo "$(date +%H:%M) gancho $1 OK" >> tmp/bajar_ia.log || echo "$(date +%H:%M) gancho $1 FALLA" >> tmp/bajar_ia.log
  sleep 60
done
total=$(python3 -c "import json;print(len(json.load(open('coro/elegibles_ia.json'))))")
for intento in {1..8}; do
  python3 tramos.py bajar elegibles_ia.json tramos_ia >> tmp/bajar_ia.log 2>&1
  n=$(ls fuentes/tramos_ia/*.mp4 2>/dev/null | wc -l | tr -d ' ')
  echo "$(date +%H:%M) intento $intento: $n/$total tramos IA" >> tmp/bajar_ia.log
  [ "$n" -ge "$total" ] && break
  grep -q "BLOQUEO" <(tail -3 tmp/bajar_ia.log) || break
  sleep 1800
done
echo "FIN $(date +%H:%M)" >> tmp/bajar_ia.log
