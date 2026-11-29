# Plantilla de la traducción

## `CLAUDE.md`

Secciones en este orden. Las que no apliquen quedan con «no aplica» y el porqué: una sección
ausente no distingue «no lo hay» de «no lo miré».

```markdown
# <titulo_es> — referencia gráfica

> <una frase: qué es y qué decisión de diseño la define>

**Fuente:** <url> · <autor>  ·  **Formato:** <WxH> <aspect>  ·  **Ficha:** `ref.json` · **Medido:** `analysis.json`

## Composición
Grilla, ejes, márgenes y qué ocupa cada elemento, en % del cuadro (título ≈ 38 % del alto,
margen ≈ 7 % del ancho). Orden de lectura: qué se ve 1.º, 2.º y 3.º. Dónde está el espacio libre
(`analysis.json → zonas_calmas` lo confirma o lo contradice).

## Tipografía
| Rol | Clasificación aparente | Peso | Caja | Tracking | Tamaño relativo |
Título, subtítulo, etiqueta, datos (fecha, hora, lugar). Pareja de familias de Google Fonts que
la aproxima (gratuitas: el equipo las usa en CapCut y Canva).

## Color
| Rol | Hex | Medido o a ojo |
Fondo, título, acento, texto secundario. Distinguir lo medido (`analysis.json`) de lo leído a ojo.
Contraste título/fondo estimado.

## Imagen y elementos
Tratamiento de la foto o ilustración, cómo se integra con el texto (velo, banda, recorte, el texto
detrás del objeto), y recursos gráficos (grano, líneas, formas). Si es 3D o fotomontaje, decir
cuánto de eso puede reemplazarse por una foto real con tratamiento.

## Qué la hace funcionar
2–4 principios transferibles. Es la sección más importante.

## Adaptación a JER
- Se conserva: …
- Se cambia: … → … (con el token o la regla de JER)
- No hacer: … (clichés, recursos que contradicen fotos reales, «Mi casa, mi familia» o la sans
  extendida del logo)
- Pieza del plan de JER donde encaja, con un copy de ejemplo en español.

## Receta de recreación (HTML)
Estructura de capas (`.canvas` > fondo > velo > `.safe`), medidas en `--u`, slots que necesita
(`titulo`, `fecha`…) y el truco de CSS que la resuelve (mask, mix-blend, clip-path, text-wrap).
Suficiente para implementarla sin volver a mirar la imagen.

## Límites de esta observación
Resolución, texto ilegible, cosas que no se pueden saber de una imagen (fuente exacta).
```

## `ref.json`

```json
{
  "titulo_es": "Título gigante serif sobre ciudad nocturna",
  "pieza": ["poster-evento"],
  "composicion": ["centrada", "foto-completa"],
  "tipografia": ["serif-display", "caja-alta-espaciada", "titular-gigante"],
  "imagen": ["ilustracion", "fria", "luz"],
  "elementos": ["estrella", "lineas-finas"],
  "mood": ["solemne", "elegante"],
  "temporada": ["navidad"],
  "toma": "…",
  "evitar": "…",
  "usos_jer": ["…"],
  "afinidad_jer": 3,
  "complejidad": 2,
  "formato": {"ancho": 1080, "alto": 1350, "aspect": "4:5"}
}
```

`formato` se copia de `analysis.json`. Los demás campos usan **solo** el vocabulario de
[`taxonomia.md`](taxonomia.md).
