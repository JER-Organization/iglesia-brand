# JER Iglesia — Manual de marca v1

> **Estado:** v1 del 2026-11-23, pendiente de aprobación en la reunión con el equipo.
> **Pendiente:** la paleta anual (azul noche + ámbar) es una propuesta.
> Manda este documento. Las referencias de `refs/` inspiran, no deciden.

## 1. Plataforma

- **Nombre:** JER Iglesia.
- **Lema:** «Mi casa, mi familia».
- **Público:** jóvenes, familias y la comunidad.
- **Personalidad:** cercana, con movimiento, sin solemnidad acartonada. Hablamos como una familia que invita a la mesa, no como una institución.
- **Qué contamos:** personas reales y lo que pasa en sus vidas. Nada de versículos sueltos sobre fondos bonitos.

## 2. Arquitectura: marca madre + capas de campaña

| Capa | Archivo | Qué define |
|---|---|---|
| **Marca madre JER** (todo el año) | `brand/tokens.json` | Tipografía, ángulo de 9°, paleta anual, logo |
| **Campaña** (temporada) | `series/<campaña>/tokens.json` con `"$extends"` | Solo la atmósfera: paleta, fuentes de acento y motivos |

Las plantillas usan **roles de color**, nunca nombres de color: `--c-fondo`, `--c-fondo-alt`, `--c-claro`, `--c-sobre-fondo`, `--c-sobre-claro`, `--c-acento` y `--c-sombra`.
Cada capa decide qué color cumple cada rol. La misma plantilla sale en versión anual o de campaña:

```bash
tools/render.sh templates/jer --data … --tokens series/navidad-2026/tokens.json
```

Una campaña **nunca** cambia:

- la tipografía de estructura (Archivo);
- el logo;
- el ángulo de 9°;
- las zonas seguras.

## 3. Logo

- **Archivos:** `brand/logo/jer.svg` (usa `currentColor`), `jer-white.svg` y `jer-black.svg`. En HTML: `<div class="jer"></div>`.
- **Color:** un solo color, igual al texto sobre ese fondo (`--c-sobre-fondo`). Sin degradados, sombras ni contornos.
- **Tamaño mínimo:** 13u de ancho, y 120 px en feed.
- **Margen libre:** la altura de la «J» por cada lado.
- **Prohibido:** deformarlo, rotarlo o ponerlo sobre una zona con mucho detalle de la foto.
- **Pendiente:** el SVG actual es un vector de trabajo, porque el original es un JPEG de 447 px. Antes de imprimir en gran formato hace falta el redibujo de un diseñador.

## 4. Tipografía

| Uso | Fuente | Ajuste |
|---|---|---|
| Títulos | **Archivo** expandida, Black, itálica | `font-stretch 125%` · peso 900 · interlineado 0.88 · MAYÚSCULAS |
| Etiquetas, fechas, datos | Archivo expandida, ExtraBold o Bold, itálica | MAYÚSCULAS, tracking de 0.02 a 0.1em |
| Cuerpo | Archivo normal, 450 | interlineado 1.35 |
| Frase emocional (marca madre) | Archivo itálica 500, en color acento | — |
| Frase emocional (Navidad) | **Ballet** | Solo frases cortas y GRANDES (≥ 8u: a menos se rompe el trazo fino). Nunca en MAYÚSCULAS |
| Títulos de campaña (Navidad) | **Playfair Display** 700 | MAYÚSCULAS · interlineado 0.92. Reemplaza a Archivo solo en el título; datos y etiquetas siguen en Archivo |

Archivo es la voz del logo: expandida, negra e inclinada. Todas las fuentes son de Google Fonts con licencia OFL, así que también sirven en CapCut y Canva.

## 5. El elemento gráfico: 9°

El logo está inclinado ~9° y la pata de la R también. Ese ángulo es la firma de JER.

- **Cortes de foto:** el borde sube 9° hacia la derecha, con un filete del color `claro`.
- **Banda inclinada:** en reels y portadas, rotada −9°, con el título adentro.
- **Etiquetas (chips) y barras de progreso:** `skewX(-9deg)`.
- **Uso:** un motivo a 9° por pieza; no se acumulan. En CSS es `var(--t-angulo)`.

## 6. Color

**Marca madre (propuesta):**

| Token | Hex | Rol |
|---|---|---|
| noche | `#16233F` | fondo |
| ámbar | `#E2A33C` | acento (la luz en la noche) |
| hueso | `#F2EDE4` | claro / texto sobre fondo |
| tinta | `#121417` | fondo-alt, sombra |

**Navidad 2026** (medida del ejemplar elegido por el cliente):

| Token | Hex | Rol |
|---|---|---|
| bordó | `#67171A` | fondo |
| oliva | `#3C412D` | fondo-alt |
| crema | `#E2D7C3` | claro / acento / texto |
| rojo | `#8C1E1F` | uso mínimo |

**Proporción:** fondo ~60 %, foto ~30 %, acento ≤ 10 %. El acento marca **una sola** palabra o dato por pieza.

## 7. Fotografía

- **Personas reales de JER.** Nada de bancos de imágenes. Las fotos de IA de `brand/photo/prueba-ia/` son solo de prueba y **no se publican**.
- **Encuadre:** el sujeto en la mitad superior. En los retratos, la cara arriba del 50 % del alto (en el reel, la banda tapa la parte de abajo).
- **Luz:** cálida y natural, con momentos espontáneos. La plantilla aplica `saturate(.92) contrast(1.04)`; no se usan filtros extra.
- **Ecuador:** Navidad sin nieve.
- **Gemini** se usa solo para fondos sin personas, y nunca genera texto ni logo.

## 8. Formatos y zonas seguras

| Formato | Tamaño | Zona segura |
|---|---|---|
| feed | 1080×1350 | margen 7.4 % |
| square | 1080×1080 | margen 7.4 % |
| story / reel | 1080×1920 | 260 px arriba y 360 px abajo; lo esencial dentro del recorte central 3:4 |
| screen | 1920×1080 | margen 7.4 % (pantallas del culto, YouTube) |

## 9. Prohibiciones

- **Papá Noel** y toda su iconografía: gorro, trineo, renos, «ho ho ho». En Navidad se usan los colores, la luz, la mesa y el pesebre.
- Versículos sueltos como única pieza.
- Más de 2 familias tipográficas por pieza (la script cuenta como una).
- Texto sobre una zona de la foto con mucho detalle sin una pastilla sólida.
- Publicar un render que reporte `DESBORDA`.

## 10. Campaña Navidad 2026

- **Concepto:** «Una Navidad más»: personas que este año tienen algo que no tenían.
- **Fechas:** del 6 al 27 de diciembre.
- **Motivos propios** (`body[data-campana="navidad"]`):
  - Pinyon Script para la frase emocional.
  - **La ventana en arco** de «Mi casa»: en la pieza de meta se ilumina desde abajo a medida que avanza el progreso.
  - Alternancia de fondos bordó y oliva entre publicaciones seguidas.
- **Meta visible:** la story de avance semanal (`pieza: meta`) con `meta_actual` y `meta_total`.

## 11. Estilo de composición: objetos táctiles (v1.1, 2026-11-23)

La firma visual de las campañas no es «foto + texto», sino **objetos táctiles reales** (terciopelo,
lana tejida, papel plegado, madera, mimbre) sobre una **textura** (papel crema o terciopelo), con
el texto **entre capas**.

- **Librería:** `assets/` (catálogo en `assets/CATALOG.md` y `assets/catalogo.jpg`). Los objetos se
  generan con la receta fija de `tools/asset.sh`: misma luz, cámara y paleta.
- **Profundidad:** un objeto protagonista va en la capa `frente` y pisa una parte del título o del dato.
  **Puede pisarlo, nunca volverlo ilegible**: el dato se tiene que leer entero (probado con el «68»).
- **Pocos objetos por pieza:** de 1 a 3. Uno protagonista grande, que puede salir del borde, y como
  mucho 2 de apoyo (colgante arriba, rama en la esquina).
- **Objetos y logo:** un objeto nunca tapa el logo ni el texto chico (fechas, lugar, cuerpo).
- **Sombra y grano:** los pone la plantilla y son iguales para todos los objetos. No se usan sombras
  propias por objeto.
- **Fondos:** el claro (papel crema) es para anuncios y avances; el oscuro (`"tono": "oscuro"`,
  terciopelo bordó) es para cultos y momentos solemnes.
- **Objetos con sentido de fe:** estrella de Belén, pesebre, vela, canasta (servicio). Están por encima
  de los adornos genéricos.

## 12. Pantalla del culto (v1, 2026-11-23)

La pantalla gigante del salón es un formato propio, no un post agrandado. Se produce con `/jer-pantalla`.

- **Sala oscura.** Los fondos son oscuros (terciopelo, fieltro, bordó, oliva, noche) con velo. La
  luminancia media no pasa de 0,30. Nunca un fondo crema o blanco a pantalla completa: encandila, deja
  al escenario a contraluz y quema la cámara.
- **Lectura desde la última fila.** Texto de lectura ≥ 5u (1/20 del alto), títulos de 12–24u, etiquetas
  de 3u o más solo para datos cortos. Ballet solo en grande (≥ 9u). Todo dentro del margen de 7,4 %.
- **Una idea por pantalla** (v1.1, 2026-11-29). Un punto de la prédica por diapositiva; un versículo en
  fragmentos de hasta 24 palabras, con la frase clave resaltada. Nunca título + versículo + recuadro juntos.
- **Movimiento con propósito.** Una entrada de 3–5 s y luego un ciclo lento (24–30 s) que se repite sin
  salto: el terciopelo deriva, lo que cuelga se mece, la vela titila, suben partículas de luz. En
  oración y lectura, la mitad de movimiento. Nada parpadea más de 3 veces por segundo.
- **Nunca el escritorio.** Si no hay nada que leer, está el reposo (logo + lema). Negro solo a propósito.
- **Misma línea gráfica.** Tokens de la campaña, objetos de la librería con su física, grano y viñeta.

## 13. Transmisión en vivo (v1, 2026-11-29)

Lo que ve quien sigue el culto por YouTube o Facebook. Se produce con `/jer-directo` (`directo/`).

- **Es un teléfono, no una sala.** Las gráficas van encima de la cámara: claqueta en el tercio inferior
  izquierdo, dentro del margen, texto ≥ 2,1u; el nombre en la tipografía de títulos de la capa activa, el
  cargo en Archivo (datos).
- **Una gráfica a la vez** sobre la cámara, más la mosca (logo arriba a la derecha).
- **La campaña viste la transmisión:** marca madre = banda a −9° en noche con barra ámbar; Navidad =
  terciopelo bordó, filete crema, corte a 9° y un objeto táctil que cuelga del borde.
- **Nombres exactos.** Un nombre o cargo sin confirmar no sale al aire.
