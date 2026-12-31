"""montar.py CARPETA ZIP NOTAS: monta el juego con los trozos de la rama, comprueba los sha256 y escribe VERSION=... por la salida."""
import hashlib, json, os, re, subprocess, sys

out, zipf, notes = sys.argv[1:]
sha = lambda b: hashlib.sha256(b).hexdigest()
v = json.load(open("version.json", encoding="utf8")); raw = open(f"m/{int(v['code'])}.json", "rb").read()
assert sha(raw) == v["sha256"], "la lista de trozos no coincide con version.json"
assert re.fullmatch(r"[0-9]+(\.[0-9]+)+", v["name"]), "nombre de versión raro"
for f in json.loads(raw)["files"]:
    p = os.path.normpath(os.path.join(out, f["path"])); assert p.startswith(os.path.normpath(out) + os.sep), f["path"]
    os.makedirs(os.path.dirname(p), exist_ok=True); h = hashlib.sha256()
    with open(p, "wb") as o:
        for c, size, _ in f["chunks"]:
            b = subprocess.run(["zstd", "-dcq", f"t/{c[:2]}/{c}"], capture_output=True, check=True).stdout
            assert len(b) == size and sha(b) == c, f"trozo dañado: {c}"
            h.update(b); o.write(b)
    assert h.hexdigest() == f["sha256"], f"archivo dañado: {f['path']}"
subprocess.run(["zip", "-qr", "-6", os.path.abspath(zipf), "."], cwd=out, check=True)
open(notes, "w", encoding="utf8").write(v["notes"] + "\n\nDescarga `FPV-Target-Hunt-Windows.zip`, descomprime la carpeta entera y abre `FPV-Target-Hunt.exe`. Créditos y licencias en `LEEME.md`.\n")
print("VERSION=" + v["name"])
