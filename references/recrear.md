# Cómo se recrea cada recurso

Es una guía corta para pasar del análisis a la producción. Usa la herramienta que el proyecto ya tenga; esta es la lista de opciones probadas.

| Recurso | Cómo recrearlo |
|---|---|
| Motion graphics, interfaces animadas, tipografía cinética, contadores, barras de progreso, grillas | HyperFrames (HTML + GSAP, render determinista; skill `hyperframes`) o Remotion (`remotion-best-practices`). Usa resortes o eases suaves, no rebotes genéricos. |
| Mundo 3D, órbitas, vóxeles, low poly | Three.js dentro de HyperFrames, o generación de video con IA si es orgánico. |
| Estilos de animación (plastilina, anime, acuarela) a partir de una imagen | Generación de imagen de referencia + imagen a video (Seedance, Kling, Veo u otro modelo disponible). La consistencia sale de la imagen de referencia. |
| Grilla o pantalla dividida con cortes dentro de las celdas | Composición en HyperFrames o un editor, duplicando y recortando el mismo clip con desfase. |
| Captura de una web o una app real | `playwright-cli` o la captura de HyperFrames, a 1080 px y sin barras del navegador. |
| Subtítulos palabra por palabra | Transcripción con tiempos (`transcripcion.json` de esta skill, Whisper) + plantilla de captions. Si el usuario los hace en su editor, no los dupliques. |
| Voz en off | TTS (ElevenLabs u otro). Quita las pausas de más de 0,3 s y saca los tiempos por palabra para sincronizar la imagen. |
| SFX por acción | Banco de sonidos del proyecto: uno por acción visible, alineado a su pico, rotando tomas. |
| Música con cambio de energía | Una pista con inicio enganchador, medio motivador y cierre más calmo, unos 10 dB debajo de la voz. Mezcla final cerca de −14 LUFS. |
| Campo de comentario que escribe la palabra clave | Componente de motion: un campo de texto genérico (sin logo de la red) que escribe la palabra letra por letra, con un cursor. |

## Medir que la recreación se parece

Corre `scripts/analizar.py` sobre el render propio y compáralo con el `analisis.json` del referente: cortes por segundo, porcentaje de movimiento, primer cambio, LUFS y golpes. Se comparan números, no opiniones. No hace falta igualarlos: sirven para ver si nos quedamos cortos de ritmo.
