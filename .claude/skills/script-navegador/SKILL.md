---
name: script-navegador
description: Automatizar una tarea repetitiva en una web con un script de Python en vez de manejar el navegador clic a clic. Usar cuando se pida subir, rellenar, descargar, generar o publicar varias cosas en una web, o preparar una tarea grabada con nav.py.
---

# Script de navegador

El objetivo es gastar poco uso: escribe el script una vez y deja que haga el trabajo. No manejes el navegador paso a paso ni leas capturas de cada fila.

1. Si la web tiene API oficial o exportación propia, propónla antes que un script.
2. Si sus condiciones prohíben automatizarla, dilo antes de escribir nada. No evites captchas ni detección de bots.
3. Mira `navegador/tareas/`. Si no hay grabación, pide a la persona `python nav.py grabar URL nombre`; no inventes selectores de una web que no has visto.
4. Escribe `navegador/tareas/<nombre>.py` con `def tarea(page, fila, salida)`, y su `<nombre>.csv` con una columna `id` única. Modelo: `tareas/imagenes.py`.
   - `fila` son las columnas del CSV; `salida` es la carpeta de resultados. Lo que devuelve sale en el resumen.
   - Selectores por rol, etiqueta o texto. Espera a que aparezca el resultado (`wait_for`, `expect_download`), nunca `time.sleep`.
   - Comprueba el resultado final. Si no aparece, debe fallar.
   - Opcionales arriba del archivo: `ESPERA` (segundos por paso, 30) y `PAUSA` (segundos entre filas, 2).
5. Si la tarea publica, compra, envía o borra: añade una columna `confirmar` y para antes del último clic si no pone `si`. La primera prueba va siempre sin confirmar.
6. Prueba con `--solo ID` y mira ese resultado una vez. Después da a la persona el comando para el lote completo, para que lo lance ella.
7. Si algo falla, lee la línea de error y la captura `.fallo.png` de una fila, corrige y repite solo esa. En tareas que publican, comprueba antes si llegó a salir.

Se ejecuta en el ordenador de la persona, donde está su sesión; en una sesión en la nube solo se puede escribir el script. No abras ni copies `~/.navegador-perfil`: guarda sesiones iniciadas.
