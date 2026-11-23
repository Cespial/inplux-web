import json, urllib.request, base64, sys
from pathlib import Path
key=[l.split("=",1)[1].strip() for l in (Path.home()/".config/inplux/elevenlabs.env").read_text().splitlines() if l.startswith("ELEVENLABS_API_KEY=")][0]
V="Y4HwpMNrBWN5dFKi5Lw8"
ACTUAL=("América Latina compra quince veces más IA de la que financia. La demanda ya está. Las oportunidades también. Pymes. Salud. Agro. Finanzas. Justicia. "
 "Y el mayor comprador de la región, el gobierno, ya prepara su estrategia de inteligencia artificial. ¿Estás en la Bahía? Ven a ver cómo va la inteligencia artificial en América Latina. "
 "Te mostramos las oportunidades que vemos quienes la construimos. Jueves diez de diciembre. Consulado de Colombia en San Francisco. Regístrate en el enlace de la bio.")
HABLADO=("¿Sabías que América Latina compra quince veces más IA de la que financia? La demanda ya está... y las oportunidades también. "
 "En las pymes, en salud, en el agro, en finanzas, en justicia. Y el mayor comprador de la región, el gobierno, ya está preparando su estrategia de IA. "
 "¿Estás en la Bahía? Ven y mira cómo va la inteligencia artificial en América Latina. Te vamos a contar las oportunidades que estamos viendo desde adentro, construyéndola. "
 "Nos vemos el jueves diez de diciembre, en el Consulado de Colombia en San Francisco. ¡Regístrate en el enlace de la bio!")
V3=("[cercano, con energía] ¿Sabías que América Latina compra quince veces más IA de la que financia? [pausa breve] La demanda ya está... [sonríe] y las oportunidades también. "
 "En las pymes, en salud, en el agro, en finanzas, en justicia. Y el mayor comprador de la región, el gobierno, ya está preparando su estrategia de IA. "
 "[entusiasmado] ¿Estás en la Bahía? Ven y mira cómo va la inteligencia artificial en América Latina. Te vamos a contar las oportunidades que estamos viendo desde adentro, construyéndola. "
 "[con energía] Nos vemos el jueves diez de diciembre, en el Consulado de Colombia en San Francisco. ¡Regístrate en el enlace de la bio!")
PRUEBAS={
 "A-v2-guion-actual":("eleven_multilingual_v2",ACTUAL,dict(stability=0.45,similarity_boost=0.8,style=0.35,use_speaker_boost=True,speed=1.1)),
 "B-v4-guion-actual":("eleven_v4",ACTUAL,dict(stability=0.35,similarity_boost=0.8,style=0.45,speed=1.05)),
 "C-v4-guion-hablado":("eleven_v4",HABLADO,dict(stability=0.35,similarity_boost=0.8,style=0.45,speed=1.05)),
 "D-v3-guion-hablado-con-intencion":("eleven_v3",V3,dict(stability=0.5,similarity_boost=0.8)),
}
for n,(m,t,aj) in PRUEBAS.items():
    if Path(f"conv-{n}.mp3").exists(): continue
    body=json.dumps({"text":t,"model_id":m,"language_code":"es","voice_settings":aj}).encode()
    try:
        r=json.loads(urllib.request.urlopen(urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{V}/with-timestamps",method="POST",headers={"xi-api-key":key,"content-type":"application/json"},data=body),timeout=240).read())
        Path(f"conv-{n}.mp3").write_bytes(base64.b64decode(r["audio_base64"])); Path(f"conv-{n}.json").write_text(json.dumps(r.get("alignment"))); print("ok con tiempos",n)
    except urllib.error.HTTPError as e:
        print("sin tiempos",n,e.code,e.read()[:200])
        Path(f"conv-{n}.mp3").write_bytes(urllib.request.urlopen(urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{V}",method="POST",headers={"xi-api-key":key,"content-type":"application/json"},data=body),timeout=240).read()); print("ok",n)
