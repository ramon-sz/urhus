# DoucePause: anuncios y plan de prueba

Los textos para copiar están en francés (público: Francia). Las notas, en español.

## Archivos (`anuncios/`)

| Ángulo | Archivos |
|---|---|
| Final del día | `doucepause-video-20h-9x16.mp4`, `doucepause-soir-4x5.jpg`, `doucepause-soir-9x16.jpg` |
| Ocho horas de pantalla | `doucepause-video-8h-ecran-9x16.mp4`, `doucepause-petrissage-4x5.jpg`, `doucepause-petrissage-9x16.jpg` |
| Regalo / dúo | `doucepause-duo-4x5.jpg`, `doucepause-duo-9x16.jpg` |

La música de los vídeos es original, creada para ellos. Las imágenes están hechas con IA: activa la etiqueta de contenido generado con IA al publicar.

## Textos para Meta (Facebook e Instagram)

**1. Final del día**
- Texto: 20 h. Les enfants dorment, l'ordinateur est fermé, et la nuque tire encore. Posez-le sur vos épaules : deux têtes pétrissent, la chaleur monte, il n'y a rien d'autre à faire.
- Título: Posez la journée.
- Descripción: Masseur cervical chauffant sans fil, 49,90 €
- Botón: Acheter

**2. Ocho horas de pantalla**
- Texto: Huit heures d'écran, et ce sont les trapèzes qui paient. Deux têtes les saisissent puis les relâchent, comme des mains. Deux niveaux de chaleur, environ 70 minutes par charge, aucun fil.
- Título: Deux têtes qui pétrissent.
- Descripción: Sans fil, 49,90 €
- Botón: En savoir plus

**3. Dúo**
- Texto: Un pour vous, un pour celle à qui vous pensez en lisant ceci. Le duo est à 84,90 €, livraison offerte en France métropolitaine.
- Título: Un pour vous, un à offrir.
- Descripción: Le duo, 84,90 €
- Botón: Acheter

## Textos para TikTok

1. 20 h et la nuque tire encore. #massage #detente #apresleboulot
2. Huit heures d'écran, quinze minutes pour s'en remettre. #teletravail #nuque
3. J'en ai pris deux. Le deuxième est pour ma sœur. (Úsalo solo si es verdad en tu cuenta. #ideecadeau)

## Enlaces con seguimiento

Añade esto al final de la dirección del producto y cambia el último valor según el anuncio:

`?utm_source=meta&utm_medium=paid&utm_campaign=lancement&utm_content=video-20h`

`?utm_source=tiktok&utm_medium=paid&utm_campaign=lancement&utm_content=video-8h`

## Prueba propuesta (nada está lanzado)

- Una campaña de ventas, Francia, mujeres de 28 a 55 años, segmentación amplia.
- 20 € al día durante 5 días: 100 € en total. Primero los dos vídeos y el estático del dúo.
- Apaga un anuncio que gaste 20 € sin ningún producto añadido al carrito.
- Punto de equilibrio estimado: unos 17 € de publicidad por venta de 1 masajeador y unos 28 € por dúo.
- Ese cálculo **supone** 20 € de producto y envío por unidad. Recalcula con el precio real del proveedor.

## Por qué este producto

| Producto | Búsquedas/mes en Francia | Decisión |
|---|---|---|
| Masajeador cervical (grupo) | unas 6 400 | Elegido: equivalentes entre 64 y 100 € en tiendas conocidas, fácil de enseñar en vídeo |
| Cinturón térmico (grupo) | unas 9 500 | Segundo producto si el primero funciona |
| Pistola de masaje | 18 100 | Descartado: Action la vende a 12,95 € |
| Máscara LED | 33 100 | Descartado: dudas de seguridad ocular, clics caros |
| Esterilla de acupresión | 6 600 | Descartado: precio de referencia muy bajo |

Son datos de demanda y precios, no una garantía de ventas: solo la prueba lo confirma. También hay equivalentes baratos: Lidl vendió uno a 19,99 € en octubre de 2025.

## Volver a generar los anuncios

En `anuncios/src`: `python3 audio.py`, `node render.js 1` (20 h), `node render.js 2` (8 h) y `node static.js`. `render.js` deja el vídeo sin sonido en `/tmp`; se une al audio con ffmpeg.
