# Referencia: 2026-11-elecciones-editora

> Ficha de una referencia de edición (la escribe /jer-edicion mirando las hojas y `medidas.json`).
> Origen: «Servicio Dominical - ELECCIONES .MOV» · 27,2 s · 1920×1080 · 30 fps · HEVC Rec.709 · 2,9 Mb/s

## Qué es y por qué importa

Anuncio del domingo de elecciones (un solo servicio a las 9:30), editado por la persona que lo grabó, que es
editora de oficio. Una sola persona a cámara en la sala (sofá, lámpara, mesa), plano abierto. Es la primera
referencia «de la casa»: muestra cómo quiere verse JER cuando alguien le habla a la cámara.

## Lo medido

- **Ritmo:** 1 plano en 27 s (sin cortes, sin zoom). Habla a 2,86 palabras/s. El movimiento lo pone el texto.
- **Color:** Y p10/media/p90 = 90 / 130 / 164 (la pared nunca llega a blanco), saturación 11,1, U 121,7 · V 137,4
  (rosado-beige). Frente a nuestro render del mismo material: el nuestro +17 de luminancia media, +48 en las
  altas, +5,9 de saturación y más amarillo (U −5).
- **Audio:** −11,7 LUFS, pico **+1,3 dBFS** (recorta), LRA 2,9. Sin cama musical audible.
- **Gráficos:** una tarjeta arriba a la derecha de 5,8 a 10,5 s (4,7 s), corte seco de entrada y salida.

## Lo observado (hojas)

| Recurso | Qué hace | Tiempos | Cómo lo hace |
|---|---|---|---|
| Subtítulos | La frase se maqueta entera; cada palabra aparece al decirse (fundido corto); la frase se va entera al empezar la siguiente | todo el video | Sans grotesca, peso medio, blanco, sombra muy suave, ~58 px en 1080 de alto, centro-bajo (borde inferior ≈ 24 % del alto), frases de 3–8 palabras, hasta 2 líneas |
| Énfasis grande | 4 frases de 2 palabras solas en pantalla: UNA PAUSA · SU PRESENCIA · SU GUÍA · SU DIRECCIÓN | 12,6 · 13,9 · 20,2 · 21,6 s | Mayúsculas, peso 800, interletra cerrada, ~3× los subtítulos, letra por letra mientras se dice. Siempre lo que se dice de Dios |
| Captura del versículo | Santiago 1:5 NTV capturado del celular con la selección amarilla y el menú Cortar/Copiar | 5,8 → 10,5 s | Arriba a la derecha (lejos de la cara), ~36 % del ancho, entra en «la dirección de Dios» |
| Color | Look mate cálido | todo | Altas comprimidas, saturación baja, medios rosados |

## Qué adoptamos y dónde quedó

| Aprendizaje | Destino | Estado |
|---|---|---|
| Look mate rosado-beige, solo sobre la toma | `LOOKS["mate"]` en `tools/video.py` (calibrado con `--contra`) | hecho |
| Subtítulos que se revelan | `"subtitulos_estilo": "revelado"` | hecho |
| Tamaño variable solo para el énfasis | `"enfasis_grande": [...]` (requiere `revelado`) | hecho |
| Versículo / captura en pantalla | inserto `"tipo": "ventana"` (dibujada, no captura: siempre nítida) | hecho |
| Toma continua sin punch-in | kit `conversacion` | hecho |
| Cuándo usar todo lo anterior | `shorts/_kit/CATALOG.md` y `oficio.md` de `/jer-edicion` | hecho |

## Lo que NO se copia

- El audio: recorta a +1,3 dBFS. El motor deja −14 LUFS y pico ≤ −1,5 dBFS siempre.
- La captura real del celular (con el menú «Eliminar» en rojo): se ve improvisada y pierde nitidez al
  reencuadrar. La ventana dibujada da el mismo gesto («lo leí en mi Biblia») con la marca.
