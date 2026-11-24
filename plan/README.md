# Planificación de artes

Una fila por pieza (arte, short o diapositiva de pantalla), con el esquema de
`genai-resources/skills/jer/jer-plan/references/esquema-plan.md`. Cada CSV es una pestaña de la hoja
«JER · Plan de contenido» (Drive, `JER/Plan`), que mantiene `/jer-publicar`.

| Archivo | Campaña | Periodo | Filas |
|---|---|---|---|
| `navidad-2026.csv` | Navidad «Una Navidad más» | 6–27 dic 2026 (+ la invitación del 29 nov, S0) | 19 |

## Fuente

**«Iglesia JER — Plan de trabajo de contenido»** (Claude Doc del 2026-11-20,
https://claude.ai/artifact/5X4wYjk7kBaggTchCnrQGW): equipo, 7 series, calendario de campañas
hasta junio 2027, grabación, línea gráfica, flujo semanal. Para Navidad fija: fechas 6–27 dic,
concepto «Una Navidad más: personas que este año tienen algo que no tenían», pieza central
«video de lanzamiento + testimonio con música» y, de Vida y Familia, «meta visible (familias o
canastas), avance cada domingo».

## Cadencia de Navidad 2026

El plan no fija cuántas **artes** por semana (habla de 5–6 piezas semanales, casi todas video).
Se eligieron **4–7 artes por semana, 18 en total** (S1: 6 · S2: 4 · S3: 7 · S4: 1, solo el domingo 27):

- **Domingos:** meta (presentación el 6, avance el 13 y el 20, resultado en el cierre del 27),
  porque el plan pide avance cada domingo; van también a pantalla.
- **Lanzamiento** el domingo 6; **cierre** el domingo 27.
- **Prédica en 60 s:** una portada por semana. Los clips de video (el plan pide 2 por semana) llevan cada
  uno su fila `pieza=short` cuando `/jer-clips` los saca del culto; su portada usa la plantilla de la serie.
- **Anuncios JER:** uno por semana, el viernes (el flujo semanal deja el anuncio listo el viernes
  para la pantalla del domingo). El de S2 es el del culto o evento especial de Navidad.
- **Historias Vida y Familia:** una cada 2 semanas (10 y 22 dic); la segunda es el testimonio con
  música, la pieza central.
- **Invitación / recordatorio / cuenta regresiva** a mitad de semana para explicar cómo aportar.
- S3 concentra más artes por la semana de Navidad (recordatorio el 24, agradecimiento el 25).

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
3. **Cómo aportar:** qué se puede aportar, dónde se entrega y **fecha límite**.
4. **Culto o evento especial de Navidad:** si existe (¿Nochebuena, jueves 24?), día, hora y lugar.
5. **Hora del culto** del domingo 27 (cierre).
6. **Actividades de la semana** del 13 de diciembre (anuncio del 11).
7. **Idea del mensaje** de los domingos 6, 13 y 20 (portadas de Prédica en 60 s).
8. **Las dos personas de Historias Vida y Familia:** nombre, qué tienen este año que no tenían,
   su historia y el consentimiento firmado antes de grabar.
