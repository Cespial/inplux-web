"""Alineación forzada (torchaudio MMS_FA): para cada (wav, texto) devuelve [palabra, inicio, fin] por palabra.

    uv run -q --with torch --with torchaudio --with soundfile alinear.py entrada.json salida.json
    entrada.json = [{"clave": ..., "wav": ..., "texto": "palabras en minusculas sin tildes"}, ...]
"""
import json, sys
import torch, torchaudio, soundfile as sf

b = torchaudio.pipelines.MMS_FA; modelo = b.get_model(with_star=True); tok = b.get_tokenizer(); al = b.get_aligner(); out = {}
for it in json.load(open(sys.argv[1])):
    try:
        y, sr = sf.read(it["wav"], dtype="float32"); y = y.mean(1) if y.ndim > 1 else y
        x = torch.from_numpy(y)[None]; x = torchaudio.functional.resample(x, sr, 16000) if sr != 16000 else x
        ws = it["texto"].split()
        with torch.inference_mode(): em, _ = modelo(x)
        sp = al(em[0], tok(ws)); paso = x.shape[1] / em.shape[1] / 16000
        out[it["clave"]] = [[w, round(s[0].start * paso, 3), round(s[-1].end * paso, 3)] for w, s in zip(ws, sp)]
    except Exception as e: out[it["clave"]] = {"error": str(e)[:200]}
json.dump(out, open(sys.argv[2], "w"))
