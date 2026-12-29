# Qué mirar, capa por capa

Recorre las capas en orden. En cada una, anota **el recurso, el momento exacto (s) y para qué sirve**. Si la capa no aporta nada en este video, sáltala sin rellenar.

## 1. Gancho (0–3 s), con `hoja-gancho.jpg`
- ¿Qué se ve en el cuadro 0? ¿Ya hay algo pasando, o arranca vacío o con un logo?
- ¿Cuándo hay algo legible por primera vez: texto, cara, objeto, resultado?
- Tipo de gancho: resultado primero, pregunta de dolor, contraste o paradoja con número, «N cosas que…», promesa, curiosidad visual (algo raro o imposible), interrupción (sonido o golpe).
- ¿Se entiende sin sonido? Mucha gente lo ve en silencio.
- Primer cambio visual: ¿en qué segundo? (`primer_corte_s` o el primer cambio parcial).

## 2. Estructura narrativa, con `hoja-planos.jpg` y la tabla de planos
- Divide el video en bloques (gancho → desarrollo → giro o remate → CTA) con sus tiempos.
- ¿Es una lista (N estilos, N pasos), una historia con remate, un antes y después, un recorrido (interfaz o lugar), un tutorial o una comparación?
- ¿Hay una **unidad que se repite** (el mismo chiste en cada estilo, la misma plantilla por paso)? Esa unidad es la estructura reutilizable.
- ¿Dónde está el remate o el pico? ¿Al 70–80 % del video?

## 3. Ritmo y cortes, con `resumen.md`
- Cortes por segundo, plano medio y plano más largo. ¿Acelera hacia el pico? ¿Respira antes del CTA?
- Cambios parciales: grillas, ventanas, texto que golpea. Muchas veces el ritmo real está ahí y no en los cortes.
- ¿Los cortes caen en el beat de la música o en las sílabas de la voz? Cruza los tiempos de corte con los golpes de audio.

## 4. Cámara y movimiento
- Con `medir_camara.py`, `pct_cuadros_camara_moviendose` por encima del 80 % significa que la cámara nunca para (zoom lento, paneo, deriva); por debajo del 30 %, cámara fija. El «imagen cambiando» de `analizar.py` solo mide píxeles: sirve de pista, no de medida de cámara.
- Tipos: push-in o zoom lento, órbita, paneo, zambullida en el mundo, punch zoom en una palabra, cámara en mano, sacudida en el impacto.
- ¿El movimiento es continuo entre planos (la cámara sigue) o se reinicia en cada corte?

## 5. Texto en pantalla, con `planos/` en grande
- Tamaño (qué fracción del ancho ocupa), peso, familia (serif, grotesca, mono, manuscrita), color y sombra.
- ¿Título fijo arriba durante todo el video? ¿Subtítulos palabra por palabra? ¿Rótulos que apuntan cosas?
- Animación del texto: aparece de golpe, escribe letra por letra, cae y rebota, se apila línea por línea o reemplaza.
- Zonas seguras: ¿el texto evita la parte de abajo, donde la app pone su interfaz?

## 6. Color, luz y composición
- Paleta: fondo, tinta y acento. ¿Oscura o clara? ¿Tiene un color de marca constante?
- ¿Qué ocupa el cuadro? ¿El material principal domina, o hay mucho fondo vacío?
- Formato: 9:16 completo, cuadrado dentro de 9:16, pantalla dividida, video horizontal con bandas.

## 7. Transiciones
- Corte seco, fundido, desenfoque de movimiento, barrido, zoom a través, match cut (forma o movimiento continuo), flash blanco o máscara.
- ¿Hay un sonido (whoosh) atado a la transición?

## 8. Sonido, con la transcripción, los golpes, `lufs_integrado` y escuchando si se puede
- **Voz:** ¿hay voz? ¿Humana o sintética? Palabras por segundo (cerca de 3 es rápido, menos de 2 es pausado). ¿Cuántas frases? A veces son solo 4.
- **Música:** ¿tendencia reconocible, épica, chill, lo-fi? ¿Cambia de energía (inicio, medio, cierre)? ¿Hay un drop sincronizado con el pico visual?
- **SFX:** golpes ≥ 6 LU. Clics, pops, whooshes, impactos, cajas registradoras. ¿Uno por acción visible?
- **Mezcla:** cerca de −14 LUFS es el estándar de redes. Silencios usados como recurso (corte a silencio antes del remate).

## 9. CTA y comentarios
- ¿Pide comentar una palabra clave? ¿Cómo la enseña: texto, campo de comentario animado, voz?
- Comentarios por cada 100 likes: menos de 3 es sin CTA o con CTA débil; más de 30 es CTA de palabra clave que funciona.
- Caption: ¿repite el CTA? ¿Trae la lista completa (guardable)? ¿Hay mención de patrocinador o de descuento?

## 10. Dispositivos de retención
- Barra de progreso, contador (3/10), lista visible que se va marcando.
- Promesa abierta («el 14 es mi favorito»), remate esperado (el gato siempre tira la taza), loop: el final empalma con el inicio para que se vuelva a ver.
- Preguntas al espectador («¿cuál lo hizo mejor?»).

## 11. Producción probable (inferido)
- ¿Con qué se hizo? Generación de video con IA, motion en código, After Effects o CapCut, captura de pantalla, cámara.
- Señales: deformaciones típicas de IA, tipografía perfecta (código o diseño), plantillas conocidas de CapCut.
- Dilo como hipótesis.
