"""Crea una imagen vertical 1080x1920 por fila: sube la foto, escribe los textos, genera y descarga."""
from pathlib import Path

AQUI = Path(__file__).resolve().parent.parent
PAUSA = 0  # página local, no hace falta esperar entre filas
ESPERA = 10  # segundos máximos por paso


def tarea(page, fila, salida):
    page.goto((AQUI / "estudio" / "index.html").as_uri())
    page.get_by_label("Foto").set_input_files(AQUI / "fotos" / fila["foto"])
    page.get_by_label("Título").fill(fila["titulo"])
    page.get_by_label("Texto", exact=True).fill(fila["texto"])
    page.get_by_label("Firma").fill(fila["firma"])
    page.get_by_role("button", name="Crear imagen").click()

    with page.expect_download() as descarga:
        page.get_by_role("link", name="Descargar").click()
    destino = salida / f"{fila['id']}.png"
    descarga.value.save_as(destino)
    return destino.name
