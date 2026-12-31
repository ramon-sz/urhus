#!/usr/bin/env python3
"""Maneja un navegador con scripts, sin que Claude haga cada clic.

  python nav.py entrar  https://web.com            inicia sesión tú, una sola vez
  python nav.py grabar  https://web.com mi_tarea   haz la tarea a mano; se guarda como script
  python nav.py correr  mi_tarea                   la repite para cada fila de tareas/mi_tarea.csv
"""
import argparse
import csv
import importlib.util
import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

from playwright.sync_api import Error as ErrorNavegador
from playwright.sync_api import sync_playwright

AQUI = Path(__file__).resolve().parent
TAREAS = AQUI / "tareas"
SALIDA = AQUI / "salida"
# Fuera del repositorio a propósito: aquí quedan guardadas tus sesiones iniciadas.
PERFIL = Path(os.environ.get("NAV_PERFIL", Path.home() / ".navegador-perfil"))


def abrir(p, oculto=False, despacio=0):
    """Abre Chrome (o el Chromium de Playwright si no hay Chrome) con el perfil propio."""
    PERFIL.mkdir(parents=True, exist_ok=True)
    opciones = dict(headless=oculto, slow_mo=despacio, accept_downloads=True,
                    viewport={"width": 1280, "height": 860})
    for canal in ("chrome", None):
        try:
            return p.chromium.launch_persistent_context(str(PERFIL), channel=canal, **opciones)
        except ErrorNavegador as e:
            texto = str(e)
            if "ProcessSingleton" in texto or "existing browser session" in texto:
                sys.exit("El navegador de las tareas ya está abierto. Ciérralo y vuelve a intentarlo.")
            if canal and "is not found" in texto:
                continue
            if "Executable doesn't exist" in texto:
                sys.exit("No hay navegador. Instala Chrome, o ejecuta: python -m playwright install chromium")
            raise


def primera_pagina(ctx):
    return ctx.pages[0] if ctx.pages else ctx.new_page()


def ruta_tarea(nombre):
    if not re.fullmatch(r"\w+", nombre):
        sys.exit("El nombre de la tarea solo puede llevar letras, números y _.")
    return TAREAS / f"{nombre}.py"


# ---------- entrar ----------

def entrar(a):
    with sync_playwright() as p:
        ctx = abrir(p)
        primera_pagina(ctx).goto(a.url)
        input("Inicia sesión en la ventana y pulsa Intro aquí cuando termines… ")
        ctx.close()
    print("Sesión guardada. Las tareas ya entran con tu cuenta.")


# ---------- grabar ----------

PLANTILLA = '''"""Grabada en {url}

Cambia los textos fijos por columnas del CSV: "Pancakes" -> fila["titulo"]
"""


def tarea(page, fila, salida):
{cuerpo}
'''


def convertir(grabado, url):
    """Saca los pasos del script de Playwright y los deja como una tarea."""
    m = re.search(r"^    page\.goto\(.*?(?=^    # -{5,})", grabado, re.S | re.M)
    if not m:
        return None
    pasos = [l for l in m.group(0).rstrip().splitlines() if l.strip() != "page.close()"]
    return PLANTILLA.format(url=url, cuerpo="\n".join(pasos).rstrip())


def grabar(a):
    destino = ruta_tarea(a.nombre)
    if destino.exists():
        sys.exit(f"Ya existe {destino}. Usa otro nombre o bórrala antes.")
    SALIDA.mkdir(exist_ok=True)
    crudo = SALIDA / f"{a.nombre}.grabacion.py"
    crudo.unlink(missing_ok=True)
    with sync_playwright() as p:  # comprueba qué navegador hay, el mismo que usa correr
        try:
            p.chromium.launch(channel="chrome").close()
            canal = ["--channel", "chrome"]
        except ErrorNavegador:
            canal = []
    PERFIL.mkdir(parents=True, exist_ok=True)
    print("Haz la tarea en la ventana. Al acabar, ciérrala.")
    subprocess.run([sys.executable, "-m", "playwright", "codegen", "--target", "python",
                    "--user-data-dir", str(PERFIL), *canal, "-o", str(crudo), a.url])
    codigo = convertir(crudo.read_text(encoding="utf-8"), a.url) if crudo.exists() else None
    if not codigo:
        sys.exit("No se grabó ningún paso.")
    destino.write_text(codigo, encoding="utf-8")
    crudo.unlink()
    print(f"Guardada en {destino}")


# ---------- correr ----------

def leer_csv(ruta):
    """Acepta CSV de Excel: con coma o punto y coma, en UTF-8 o en Windows-1252."""
    datos = ruta.read_bytes()
    try:
        texto = datos.decode("utf-8-sig")
    except UnicodeDecodeError:
        texto = datos.decode("cp1252")
    cabecera = texto.split("\n", 1)[0]
    separador = ";" if cabecera.count(";") > cabecera.count(",") else ","
    lector = csv.DictReader(texto.splitlines(keepends=True), delimiter=separador)
    filas = [{(k or "").strip(): (v or "").strip() if isinstance(v, (str, type(None))) else v
              for k, v in f.items()} for f in lector]
    filas = [f for f in filas if any(f.values())]
    ids = [f.get("id", "") for f in filas]
    if not all(re.fullmatch(r"[\w-]+", i) for i in ids):
        sys.exit(f"{ruta.name}: cada fila necesita una columna «id» con letras, números, - o _.")
    if len(set(ids)) != len(ids):
        sys.exit(f"{ruta.name}: hay ids repetidos.")
    return filas


def cargar(nombre):
    ruta = ruta_tarea(nombre)
    if not ruta.exists():
        hay = ", ".join(sorted(t.stem for t in TAREAS.glob("*.py"))) or "ninguna"
        sys.exit(f"No existe la tarea «{nombre}». Hay: {hay}")
    spec = importlib.util.spec_from_file_location(nombre, ruta)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


def correr(a):
    modulo = cargar(a.nombre)
    lote = Path(a.lote) if a.lote else TAREAS / f"{a.nombre}.csv"
    if a.lote and not lote.exists():
        sys.exit(f"No existe {lote}")
    filas = leer_csv(lote) if lote.exists() else [{"id": "unica"}]

    salida = SALIDA / a.nombre
    salida.mkdir(parents=True, exist_ok=True)
    archivo_estado = salida / "estado.json"
    estado = json.loads(archivo_estado.read_text(encoding="utf-8")) if archivo_estado.exists() else {}

    def anotar(id_, valor, detalle=""):
        estado[id_] = {"estado": valor, "cuando": datetime.now().isoformat(timespec="seconds"),
                       "detalle": detalle}
        temporal = archivo_estado.with_suffix(".tmp")
        temporal.write_text(json.dumps(estado, ensure_ascii=False, indent=2), encoding="utf-8")
        temporal.replace(archivo_estado)

    if a.solo:
        pendientes = [f for f in filas if f["id"] == a.solo]
        if not pendientes:
            sys.exit(f"No hay ninguna fila con id «{a.solo}».")
    else:
        # Lo fallido no se repite solo: si la tarea publica algo, podría salir dos veces.
        saltar = {"hecha"} if a.fallos else {"hecha", "fallo", "a medias"}
        pendientes = [f for f in filas if estado.get(f["id"], {}).get("estado") not in saltar]
        hechas = sum(estado.get(f["id"], {}).get("estado") == "hecha" for f in filas)
        atascadas = len(filas) - hechas - len(pendientes)
        if hechas:
            print(f"{hechas} ya hechas, las salto (repetir una: --solo ID)")
        if atascadas:
            print(f"{atascadas} fallaron antes, las salto (reintentar: --fallos)")
    if not pendientes:
        print("Nada pendiente.")
        return 0

    hechas = fallos = 0
    with sync_playwright() as p:
        ctx = abrir(p, a.oculto, a.despacio)
        cerrado = []
        ctx.on("close", lambda *_: cerrado.append(True))
        ctx.set_default_timeout(getattr(modulo, "ESPERA", 30) * 1000)
        for n, fila in enumerate(pendientes, 1):
            id_ = fila["id"]
            if n > 1:
                time.sleep(getattr(modulo, "PAUSA", 2))
            if cerrado:
                print("Se cerró el navegador, paro aquí. El resto queda pendiente.")
                break
            anotar(id_, "a medias")
            inicio = time.time()
            page = None
            try:
                page = ctx.new_page()
                detalle = modulo.tarea(page, fila, salida) or ""
                anotar(id_, "hecha", str(detalle))
                hechas += 1
                print(f"{n}/{len(pendientes)} {id_}: hecha en {time.time() - inicio:.1f} s {detalle}".rstrip())
            except Exception as e:
                fallos += 1
                motivo = f"{type(e).__name__}: {str(e).strip().splitlines()[0] if str(e).strip() else ''}"
                captura = salida / f"{id_}.fallo.png"
                try:
                    page.screenshot(path=captura)
                    motivo += f" · captura: {captura}"
                except Exception:
                    pass
                anotar(id_, "fallo", motivo)
                print(f"{n}/{len(pendientes)} {id_}: FALLO {motivo}")
            finally:
                try:
                    if page and len(ctx.pages) > 1:
                        page.close()
                except ErrorNavegador:
                    pass
        try:
            ctx.close()
        except ErrorNavegador:
            pass
    print(f"Resultado: {hechas} hechas, {fallos} con fallo. Carpeta: {salida}")
    return 0 if hechas == len(pendientes) else 1


def main():
    for flujo in (sys.stdout, sys.stderr):
        flujo.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="orden", required=True)
    s = sub.add_parser("entrar", help="inicia sesión en una web y guarda la sesión")
    s.add_argument("url")
    s = sub.add_parser("grabar", help="graba lo que haces y lo convierte en tarea")
    s.add_argument("url")
    s.add_argument("nombre")
    s = sub.add_parser("correr", help="ejecuta una tarea")
    s.add_argument("nombre")
    s.add_argument("--lote", help="otro CSV en vez de tareas/<nombre>.csv")
    s.add_argument("--solo", metavar="ID", help="solo esta fila, aunque ya esté hecha")
    s.add_argument("--fallos", action="store_true", help="reintenta también lo que falló")
    s.add_argument("--oculto", action="store_true", help="sin mostrar la ventana")
    s.add_argument("--despacio", type=int, default=0, metavar="MS", help="pausa entre acciones, para verlo")
    a = ap.parse_args()
    return {"entrar": entrar, "grabar": grabar, "correr": correr}[a.orden](a)


if __name__ == "__main__":
    sys.exit(main())
