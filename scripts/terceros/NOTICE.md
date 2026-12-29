# Código de terceros

`medir_camara.py` es `herramientas/medir_30fps.py` del repositorio `shorts-animados-claude` (github.com/luispablovillasenor-afk/shorts-animados-claude, basado en mromidev/claude-animated-shorts). Licencia MIT, © 2026 Mr omi + Crea con LuisPa. El texto completo está en `LICENSE-MIT-mromi-luispa`. Se copió sin cambios, salvo el nombre del archivo.

Mide la cámara de verdad: estima entre cada par de cuadros la traslación, el zoom y el giro con ORB y una transformación afín, sobre todos los cuadros. Asume 30 fps. Su conteo de «cortes» usa diferencia de píxeles y, en motion graphics con mucho cambio, cuenta de más: para los cortes, usa los de `analizar.py`.
