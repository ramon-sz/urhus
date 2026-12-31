# Navegador con scripts

Claude escribe el script una vez. Después el script maneja el navegador solo: abre la web, sube la foto, escribe, espera y descarga. Ejecutarlo en tu terminal no gasta uso de Claude; escribirlo o arreglarlo, sí.

Funciona en tu ordenador, con Python 3.9 o más nuevo.

## Instalar

```
cd navegador
python -m pip install -r requirements.txt
```

Usa tu Chrome. Si no tienes: `python -m playwright install chromium`. En Mac el comando suele ser `python3`.

## Probar el ejemplo

```
python nav.py correr imagenes --despacio 300
```

Se abre el navegador y crea una imagen 1080 × 1920 por cada fila de `tareas/imagenes.csv`. Quedan en `salida/imagenes/`. Los dibujos de `fotos/` son de relleno: pon ahí tus fotos y cambia el nombre en el CSV.

## Hacer una tarea tuya

1. `python nav.py entrar https://la-web.com` e inicia sesión. Solo la primera vez.
2. `python nav.py grabar https://la-web.com mi_tarea` y haz la tarea a mano una vez. Al terminar, cierra la ventana.
3. Pide a Claude Code: «Prepara la tarea mi_tarea para que lea los datos de un CSV».
4. `python nav.py correr mi_tarea --solo ID` para probar una fila, y luego `python nav.py correr mi_tarea`.

## Opciones de `correr`

| Opción | Para qué |
| --- | --- |
| `--solo ID` | Una sola fila, aunque ya esté hecha |
| `--fallos` | Reintentar lo que falló |
| `--lote otro.csv` | Usar otro CSV |
| `--oculto` | Sin mostrar la ventana |
| `--despacio 300` | Pausa de 300 ms entre acciones, para verlo |

Lo ya hecho se salta. Lo que falla deja una captura en `salida/` y no se repite solo: si la tarea publica algo, podría salir dos veces. Antes de usar `--fallos`, mira si llegó a publicarse.

## Antes de automatizar una web

- Tus sesiones se guardan en la carpeta `.navegador-perfil` de tu usuario. No la compartas: quien la tenga puede entrar en tus cuentas.
- Mira las condiciones de la web. Las de [OpenAI](https://openai.com/policies/row-terms-of-use/) prohíben extraer resultados de ChatGPT de forma automática, y las de [TikTok](https://www.tiktok.com/legal/page/global/terms-of-service/en) restringen los scripts. Te pueden cerrar la cuenta. Para esas dos, usa la API de OpenAI y el programador de publicaciones de TikTok.
