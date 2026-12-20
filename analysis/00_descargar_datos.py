"""Descarga opcional del dataset Online Retail (UCI ID 352, CC BY 4.0).

Uso:
    python analysis/00_descargar_datos.py

Si data/raw/Online Retail.xlsx ya existe y coincide su huella SHA-256,
no vuelve a descargarlo.
"""

from __future__ import annotations

import hashlib
import io
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW_PATH = ROOT / "data" / "raw" / "Online Retail.xlsx"
UCI_ZIP_URL = "https://archive.ics.uci.edu/static/public/352/online+retail.zip"
EXPECTED_SHA256 = "43465A06F2CCF7C8B5BD2892BC7DEFB52F97487934FE93B16AE4C3936424676D"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def main() -> None:
    RAW_PATH.parent.mkdir(parents=True, exist_ok=True)
    if RAW_PATH.exists():
        actual = sha256_file(RAW_PATH)
        print(f"Archivo existente encontrado: {RAW_PATH}")
        print(f"SHA-256: {actual}")
        if actual == EXPECTED_SHA256:
            print("Verificacion exitosa: el archivo coincide con la copia de referencia.")
            return
        print("AVISO: la huella SHA-256 difiere de la referencia esperada.")
        return

    print(f"Descargando desde {UCI_ZIP_URL} ...")
    with urllib.request.urlopen(UCI_ZIP_URL, timeout=120) as resp:
        data = resp.read()

    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        matches = [n for n in zf.namelist() if n.lower().endswith("online retail.xlsx")]
        if not matches:
            raise FileNotFoundError(
                f"No se encontro 'Online Retail.xlsx' en el ZIP. Contenido: {zf.namelist()}"
            )
        RAW_PATH.write_bytes(zf.read(matches[0]))

    actual = sha256_file(RAW_PATH)
    print(f"Guardado en: {RAW_PATH} ({RAW_PATH.stat().st_size:,} bytes)")
    print(f"SHA-256: {actual}")
    if actual == EXPECTED_SHA256:
        print("Verificacion exitosa: SHA-256 coincide.")
    else:
        print("AVISO: la version descargada tiene un SHA-256 distinto al de referencia.")


if __name__ == "__main__":
    main()
