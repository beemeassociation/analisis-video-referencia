---
name: analisis-video-referencia
description: Desarma videos de referencia (reels de Instagram, TikTok, Shorts, YouTube, X) cuadro por cuadro y por audio, mide sus cortes, movimiento, sonido y voz, y convierte el análisis en una ficha de referente, una estructura reutilizable y un plan para aplicarlo a la marca del proyecto actual. Úsala siempre que el usuario pegue links de reels o videos, diga «analiza este video», «cómo lo hicieron», «quiero algo así», «frame por frame», «desarmalo», «sácale la estructura», «guárdalo como referente», o mande referencias para editar un video propio, aunque no nombre la skill. También para comparar varios videos virales y encontrar qué recursos comparten. No es para editar o renderizar nuestro propio video (eso es hyperframes o el editor) ni para solo transcribir un audio.
---

# Análisis de videos de referencia

El objetivo no es describir el video: es **descubrir qué recursos usa, dónde y por qué funcionan**, con números cuando se pueda, para poder aplicarlos a otra marca sin copiarla. Un buen análisis le permite a otra persona recrear el ritmo del video sin haberlo visto.

Trabaja en tres capas y no las mezcles en la ficha:
- **Medido** por los scripts (duración, cortes, movimiento, loudness, golpes de sonido, palabras por segundo).
- **Observado** mirando las hojas de cuadros y la transcripción (qué pasa en pantalla, qué texto aparece, qué suena).
- **Inferido** (por qué funciona, con qué herramienta se hizo probablemente). Lo que no se puede verificar se dice así.

## 0. Contexto del proyecto

Antes de empezar, busca en las instrucciones del proyecto (`AGENTS.md`, `CLAUDE.md` o equivalente) una sección **«Referencias de video»**. Dice dónde van las fichas, qué filtro de calidad aplica, cómo se numeran las estructuras y qué reglas de marca hay que respetar al adaptar. Léela y síguela: cada marca (un canal de IA, una marca personal, una marca de ropa) adapta distinto.

Si no existe, usa `referencias/` dentro del proyecto como destino y, al terminar, propone en una línea agregar la sección con el bloque de `references/config-proyecto.md`. No pierdas tiempo preguntando antes de analizar.

## 1. Descargar

```bash
python3 <skill>/scripts/descargar.py URL [URL…] --dest <carpeta-de-videos>
```

Deja `<id>.mp4` y `<id>.info.json` (likes, comentarios, caption, fecha). Limpia los parámetros de rastreo del link sola. Si un video falla (privado, requiere login), dilo y sigue con los demás.

## 2. Medir

```bash
python3 <skill>/scripts/analizar.py <id>.mp4            # crea <id>_analisis/
```

Con varios videos, córrelos en paralelo o en segundo plano: cada uno tarda de 20 s a 2 min, casi todo en la transcripción. Flags útiles: `--lang es` si la voz es conocida, `--no-transcribe` para videos sin voz, `--cut-threshold 0.2` si la edición tiene cortes suaves que no aparecen.

Si el video tiene cámara (motion 3D, tutoriales con zooms, footage) y quieres saber cuánto se mueve de verdad, mide también la cámara:

```bash
uv run -q --with opencv-python-headless --with numpy --with pillow \
  python -I <skill>/scripts/terceros/medir_camara.py <id>.mp4 <id>_analisis/camara
```

Da `pct_cuadros_camara_moviendose`, el porcentaje de zoom y los tramos de movimiento con su tipo, más hojas de 2 s con número de cuadro. Licencia MIT, ver `scripts/terceros/NOTICE.md`. Sus «cortes» cuentan de más en motion graphics: para los cortes vale `analizar.py`.

Lee primero `<id>_analisis/resumen.md`. Tiene las métricas, la ficha técnica, la lista de planos con sus tiempos, los golpes de sonido, los cambios parciales y la transcripción con tiempos.

Lo que el script no sabe y tienes que interpretar:
- **«Imagen cambiando» no es «cámara en movimiento».** Es la cantidad de píxeles que cambian entre cuadros: sube con texto, partículas o un clip dentro de la pantalla aunque la cámara esté quieta. Para la cámara, usa `medir_camara.py`.
- **Un solo plano largo no significa un video quieto.** Las grillas, las pantallas dentro de la pantalla y los textos que golpean aparecen como «cambios parciales». Si hay muchos, el ritmo está ahí.
- **«Posible alucinación»** en la transcripción significa que casi seguro no hay voz, solo música. Whisper inventa frases («Thank you.», texto en japonés). No cites esa transcripción como guion.
- **Los golpes de sonido** son candidatos a SFX o acentos de música. Crúzalos con los cortes y los cambios parciales: si coinciden, el editor sincroniza cada acción con un sonido.

## 3. Mirar y escuchar

Mira las imágenes en este orden, con la herramienta de lectura de imágenes:
1. `hoja-gancho.jpg`: los primeros 3 s a 6 cuadros por segundo. Es donde se gana o se pierde a la persona.
2. `hoja-planos.jpg`: un cuadro por plano, en orden. Muestra la estructura de un vistazo.
3. `hoja-general-NN.jpg`: un cuadro por segundo, para ver lo que pasa dentro de los planos largos.
4. `planos/plano_NNN.jpg` en tamaño grande, solo cuando necesitas leer un texto chico o ver un detalle.

Las hojas no tienen rótulos de tiempo. La celda N de la hoja general es el segundo N-1, y la celda N de la hoja de planos es el plano N de la tabla de `resumen.md`.

Después recorre la lista de `references/que-mirar.md` capa por capa: gancho, estructura, ritmo, cámara, texto, color, transiciones, sonido, CTA y retención. No hace falta llenar todas, pero sí mirar todas. Ahí está la diferencia con un «se ve bien, tiene buen ritmo».

## 4. Escribir

1. **La ficha del referente**, con `assets/plantilla-ficha.md`, en el destino del proyecto. Incluye la tabla de momentos (tiempo | imagen | texto en pantalla | sonido), los recursos con su tiempo exacto, el porqué y lo que no se puede verificar.
2. **La estructura reutilizable**, con `assets/plantilla-estructura.md`, solo si es nueva. Antes revisa el índice de estructuras del proyecto: si ya existe, suma este video como un caso más y anota qué aporta.
3. **Cómo lo aplicamos**: dos o tres líneas por recurso que valga la pena robar, traducidas a las reglas de la marca del proyecto, y con qué herramienta se recrea (`references/recrear.md`).
4. Actualiza el índice de referentes o estructuras si el proyecto lo tiene.
5. **Súmalo a tu biblioteca global**, si tienes una: una carpeta que comparten todos tus proyectos, con un índice de referentes y otro de estructuras. Agrega una fila al de referentes con el proyecto de origen y la ruta de la ficha, y si la estructura es nueva, otra al de estructuras. Si el análisis dejó una lección de oficio que vale para cualquier marca (una medida, un recurso, un error), anótala ahí también. Así lo que se aprende en un proyecto sirve en todos.

Con varios videos, cierra con una tabla comparativa (duración, planos, cambios por segundo, movimiento, LUFS, comentarios por 100 likes, CTA) y los **recursos que se repiten**: lo que hacen todos los que funcionan vale más que lo que hace uno.

`references/principios.md` reúne los patrones que se repitieron en análisis anteriores (gancho, ritmo, sonido, CTA). Úsalo para reconocerlos rápido y para notar cuando un video los rompe y aun así funciona.

## Límites y criterio

- **Robar como artista, no como agregador.** Lo que se toma es la estructura, el ritmo y el recurso. Nunca el footage, la marca, los personajes ni el texto literal. Las plataformas penalizan el repost y premian lo transformado. Si el material ajeno se usa, va como fragmento con crédito visible, dentro de una pieza propia.
- **Marcar lo simulado.** Si la adaptación muestra resultados, cifras o comparaciones que no se midieron de verdad, se rotulan como ejemplo o recreación.
- **Métricas con contexto.** Likes sin vistas dicen poco. Los comentarios por cada 100 likes revelan si el video pide una acción (palabra clave) o solo gusta. Un video con CTA de palabra clave infla comentarios: compáralo con otros que también la usen.
- **Lo que no se ve no se afirma.** «Hecho con IA», «sin editor» o «en 10 minutos» son afirmaciones del creador, no hechos, salvo que el proceso se vea en pantalla.
