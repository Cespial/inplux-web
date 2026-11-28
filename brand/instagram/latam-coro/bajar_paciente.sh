#!/bin/zsh
# Baja los tramos de coro/elegibles.json; si YouTube bloquea, espera 20 min y sigue. Termina cuando están todos o tras 10 intentos.
cd "$(dirname "$0")"
total=$(python3 -c "import json;print(len(json.load(open('coro/elegibles.json'))))")
for intento in {1..10}; do
  python3 tramos.py bajar >> tmp/bajar.log 2>&1
  n=$(ls fuentes/tramos/*.mp4 2>/dev/null | wc -l | tr -d ' ')
  echo "$(date +%H:%M) intento $intento: $n/$total tramos" >> tmp/bajar.log
  [ "$n" -ge "$total" ] && break
  sleep 1200
done
echo "FIN $(ls fuentes/tramos/*.mp4 2>/dev/null | wc -l | tr -d ' ')/$total tramos"
