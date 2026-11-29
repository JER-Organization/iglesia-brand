# Planificación de artes

Una fila por pieza (imagen, reel, video o diapositiva de pantalla), con el esquema de
`genai-resources/skills/jer/jer-plan/references/esquema-plan.md` (20 columnas; para pedir una pieza bastan
Fecha, Tipo, Qué se dice, Dónde y Material). Cada CSV es una pestaña de la hoja
«JER · Plan de contenido» (Drive, `JER/Plan`), que mantiene `/jer-publicar`.

| Archivo | Campaña | Periodo | Filas |
|---|---|---|---|
| `jer-2026-11.csv` | Marca madre, noviembre (domingo de elecciones) | 28 nov 2026 | 1 |
| `navidad-2026.csv` | Navidad «Una Navidad más» | 3–27 dic 2026 | 8 |
| `mas-cerca-2026.csv` | «Más Cerca» (actualización de datos, Impulso Plus) | 30 nov – 23 dic 2026 (fechas PROPUESTAS) | 22 |
| `jer-2026-12.csv` | Marca madre, diciembre (normas del templo, comedia) | dic 2026 | 2 |
| `ayuno-2027.csv` | 21 días de ayuno y oración 2027 | expectativa 28 dic; inicio POR CONFIRMAR | 1 |

## Fuente

**«Iglesia JER — Plan de trabajo de contenido»** (Claude Doc del 2026-11-20,
https://claude.ai/artifact/5X4wYjk7kBaggTchCnrQGW): equipo, 7 series, calendario de campañas
hasta junio 2027, grabación, línea gráfica, flujo semanal. Para Navidad fija: fechas 6–27 dic,
concepto «Una Navidad más: personas que este año tienen algo que no tenían», pieza central
«video de lanzamiento + testimonio con música» y, de Vida y Familia, «meta visible (familias o
canastas), avance cada domingo».

## Navidad 2026: solo lo planificado

**Regla (2026-11-27):** el plan lleva solo piezas con una fuente concreta (el documento de la campaña, un guion,
un video grabado o un pedido explícito). No se rellena con una cadencia propia: lo que no está planificado se
sugiere en el chat, no se crea como fila. Se quitaron 11 filas que solo venían de una cadencia propuesta
(prédica en 60 s ×3, anuncios de la semana ×2, anuncio del culto de Navidad, historia 1, cómo sumarte,
recordatorio de aportes, últimos días, recordatorio del culto del 24).

Quedan, con su fuente:

- **Lanzamiento** (6 dic) y **testimonio con música** (22 dic): la pieza central que fija el plan de contenido.
- **Meta visible** (presentación el 6, avance el 13 y el 20, cierre el 27): «meta visible, avance cada domingo»
  del plan de contenido. Sin cifras todavía.
- **Videos grabados el 25 nov:** «Navidad invita» (3 dic) y «Navidad es Jesús» (18 dic).

También salieron del plan el **culto en familia (29 nov)** y el **agradecimiento (25 dic)**: no venían de ninguna
fuente y el primero era Navidad en noviembre. Sus artes (`artes/navidad-2026/<id>/`, v4 y v2) y sus enlaces de
Drive siguen ahí; si se retoman, se vuelve a agregar la fila con el mismo id.

El reel de elecciones (28 nov) pasó a `jer-2026-11.csv`: no es de Navidad.

## Las 7 series del plan de contenido

| Serie | Qué es | Frecuencia |
|---|---|---|
| Prédica en 60 s | Una idea práctica del mensaje del domingo, por los pastores | 2 por semana |
| Anuncios JER | Lo que viene en la semana, narrado por Ariana Velasco (pantalla + story) | 1 por semana |
| Historias Vida y Familia | Un caso de la fundación contado desde la persona ayudada | 1 cada 2 semanas |
| La pregunta | Una pregunta de la temporada a varios miembros, en collage (Darla y Kevin) | 1 cada 2 semanas |
| Domingo en 60 s | Lo que pasó en el culto, con música | 1 por semana |
| Tendencias JER | Un trend o audio del momento con mensaje propio (Darla y Kevin) | 2 por mes |
| Café con los pastores | Pregunta real de la comunidad, respuesta corta y cercana | 2 por mes |

Los nombres son propuestas que el plan deja para cerrar en la reunión. La pregunta, Domingo en
60 s, Tendencias JER y Café con los pastores son solo video: no generan filas en
`navidad-2026.csv` (su portada sale de la plantilla de la serie).

## Datos que la iglesia debe entregar (`[POR CONFIRMAR]`)

1. **Meta total** de la campaña y si se cuenta en **familias o canastas**.
2. **Avance** de la meta al 13 y al 20 de diciembre, y **total final** al 27.
3. **La persona del testimonio:** nombre, qué tiene este año que no tenía, su historia y el consentimiento
   firmado antes de grabar.

## Grabación del 25 de noviembre (`shorts/fuentes/2026-11-25-contenido/`)

49 tomas (proxies Sony 720p, `C0xxxS03.MP4`; los originales no llegaron) en `~/Videos/JER/2026-11-25-contenido/`
(fuera del repo). Las tomas t33–t49 se grabaron con la cámara girada: `tools/video.sh rotar … 90` las endereza.

| Qué se grabó | Tomas | Pieza(s) |
|---|---|---|
| Más Cerca: los 10 reels del documento (Roxana, Rosita; Melissa en el 09) | t04–t32 | 10 reels 9:16 + su versión 16:9 |
| Bloopers de la grabación | t01, t12, t14, t16, t32 | «Detrás de cámaras» (story 05 del documento) |
| Comunicados de Melissa a pastores y a líderes (Impulso Plus) | t02, t03 | 2 videos 16:9 para WhatsApp interno |
| Normas del templo (Melissa) | t39, t40 | video 16:9 sin subtítulos (6 rótulos): redes y pantalla |
| Elecciones: «un solo servicio 9:30» | t27, t28 | reel para el sábado 28 nov (elecciones seccionales del domingo 29) |
| Navidad es Jesús · Diciembre, trae a tu familia | t33, t37 | 2 reels |
| Expectativa 21 días de ayuno 2027 | t34, t35 | 1 reel |
| Comedia (consejería «de un ratito», llegar tarde, el niño en el altar) | t41–t49 | 1 reel |
| **No se grabó:** «El propósito de Dios en la mujer» | — | falta grabarlo |

### Datos por confirmar (Más Cerca y grabación)

1. **Fechas de Más Cerca** (el documento no las da): la propuesta es 30 nov – 23 dic, 2–3 reels por semana.
2. **Consentimiento** de Roxana, Rosita y Melissa (y del elenco de la comedia) para publicar: hoy `pendiente`.
3. **Horario de diciembre:** los videos de Navidad dicen «dos servicios, 9:00 y 11:00»; el guion decía «único 9:30».
4. **Inicio de los 21 días de ayuno.**
5. **Originales de cámara** (`C0xxx.MP4`, sin `S03`) para que los reels verticales no salgan blandos.
6. **Mensaje de difusión de WhatsApp** (§05 del documento): listo para enviar tal cual; no es un arte.
