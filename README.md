# analisis-video-referencia

Una skill para agentes de IA (Claude Code y compatibles) que **desarma un video de referencia**, cuadro por cuadro y por audio, y lo convierte en algo que puedes usar: una ficha con lo que pasa en cada momento, una estructura reutilizable y un plan para aplicarla a tu marca sin copiarla.

Sirve para reels de Instagram, TikTok, Shorts, YouTube y X.

## Qué hace

- **Descarga el video** desde el link, con sus likes, comentarios y texto.
- **Lo mide:** duración, cortes, cuánto cambia la imagen, volumen, golpes de sonido y palabras por segundo, más la transcripción con tiempos.
- **Arma hojas de cuadros** para mirarlo de un vistazo: los primeros 3 segundos, un cuadro por plano y un cuadro por segundo.
- **Escribe la ficha** separando lo medido, lo observado y lo inferido, y la **estructura** si es nueva.
- **Propone cómo aplicarlo** a tu marca, con qué herramienta recrear cada recurso.

## Qué necesitas

- Claude Code (o un agente compatible con skills).
- [FFmpeg](https://ffmpeg.org) y [uv](https://docs.astral.sh/uv/). uv baja solo `yt-dlp` y Whisper la primera vez.
- Una Mac con Apple Silicon transcribe más rápido (usa `mlx-whisper`); en otras computadoras usa Whisper de OpenAI.

## Instalación

```bash
git clone https://github.com/beemeassociation/analisis-video-referencia ~/.claude/skills/analisis-video-referencia
```

Después, en Claude Code, pega el link de un video y pide «analiza este video».

## Cómo configurarla en tu proyecto

La skill busca en las instrucciones de tu proyecto (`CLAUDE.md` o `AGENTS.md`) una sección **«Referencias de video»** que dice dónde guardar las fichas y qué reglas de marca respetar. Si no existe, guarda todo en `referencias/` y te propone el bloque para agregarla. El modelo está en [`references/config-proyecto.md`](references/config-proyecto.md).

## Licencias

- Lo escrito para esta skill: licencia MIT, en [`LICENSE`](LICENSE).
- `scripts/terceros/medir_camara.py` es código de terceros con licencia MIT. Autoría y licencia en [`scripts/terceros/NOTICE.md`](scripts/terceros/NOTICE.md).
