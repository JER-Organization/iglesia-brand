# Hoja de ruta — qué le falta al sistema (2026-11-29)

Estado: 14 skills `jer-*` cubren planificar → idear → producir artes → video para redes → publicar →
pantalla del culto → transmisión. Este documento dice qué falta, en orden de valor.

## 1. Lo que se vio en el culto del 22 de noviembre (grabación de YouTube)

- **La diapositiva de la prédica no se lee.** Una sola pantalla con: número + título, subtítulo, 1 Crónicas 4:10
  completo (40 palabras) y un recuadro con Génesis 39:2-3 parafraseado. ~90 palabras; el versículo a unos 2–3u
  en una pared LED enorme. → Resuelto en `/jer-pantalla`: escenas `puntos` (un punto por pantalla) y
  `versiculo` que se parte sola en fragmentos de ≤ 24 palabras con la frase clave resaltada. Demo con ese mismo
  contenido: `cultos/2026-11-22-rehecho/` (`tools/pantalla.sh snap 2026-11-22-rehecho`).
- **La pared LED no parece 16:9.** En la toma abierta mide ~1825×685 px (≈ 2,7:1) y el logo de JER de la
  diapositiva está en su esquina: la iglesia proyecta en un lienzo ultra ancho. Las escenas de
  `/jer-pantalla` son 1920×1080: en esa pared saldrían con franjas o estiradas. **Pendiente urgente:** abrir
  `pantalla/prueba.html` en el equipo del culto y anotar la resolución real del procesador LED; después,
  hacer las escenas responsivas al ancho (el contrato en `--u` ya lo permite, falta el layout).
- **La transmisión ya lleva mosca** (JER blanco arriba a la derecha). El kit de `/jer-directo` la respeta.

## 2. Hecho hoy

| Qué | Dónde |
|---|---|
| `/jer-directo`: kit de transmisión (claquetas, tema, cita, redes, oración+QR, mosca, inicio con cuenta regresiva, pausa, ofrenda, fin, miniatura de YouTube) en PNG/MOV/WebM con alfa + fuente de navegador para OBS, versionado y con Drive «JER/Directo/<kit>» | `directo/`, `tools/directo.sh`, `.claude/skills/jer-directo/` |
| Maquetas de los kits Navidad 2026 y JER madre | `directo/kits/{navidad-2026,jer}/maqueta/hoja.jpg` (local) |
| Pantalla: `puntos`, `qr` (interacción con el teléfono), versículos partidos y con énfasis | `pantalla/escenas/`, `tools/pantalla.py` |
| Reglas: BRAND §12 «una idea por pantalla», §13 transmisión | `brand/BRAND.md` |

## 3. Lo que falta, por valor

### P1 — `/jer-guion`: el guionista de lo que se graba a propósito — ✅ hecho 2026-11-29 (skill, `references/humor.md`, kit `comedia`, oficio §11)

Hoy todo el video nace de material que ya existe (un culto, tomas sueltas): `/jer-clips` elige, no inventa.
Falta la etapa **antes de grabar**: ideas de contenido con humor y su guion plano a plano, para que el elenco
(Rosita, Melissa, Roxana) grabe con el celular sabiendo qué hace.

- Entra: una fila del plan, una tendencia (`/jer-tendencias`) o un pedido («algo gracioso sobre llegar tarde al culto»).
- Sale: `shorts/guiones/<id>/guion.md` — formato (sketch de 3 tiempos, POV, «cosas que pasan en la iglesia»,
  dúo, pregunta en la calle), **gancho en 1,5 s**, beats cómicos con su remate, plano a plano (encuadre,
  quién, línea exacta, utilería), y la intención de edición: dónde va el corte en seco, el punch-in a la
  reacción, el silencio antes del remate, el efecto (`/jer-sonido`: golpe, scratch, «grillos»), el
  subtítulo de «pensamiento». Cuando llegan las tomas, `/jer-clips` lo usa como storyboard en vez de elegir a ciegas.
- Refuerzo en `/jer-edicion`: un kit `comedia` en `kits.json` y una sección de timing cómico en
  `references/oficio.md` (cortar 2–4 cuadros antes de lo «correcto», reacción > acción, el remate sin música).
- Reglas propias: el humor nunca ridiculiza a una persona, a otra iglesia ni lo sagrado; nadie aparece sin
  consentimiento; el mensaje cabe en una línea después del chiste.

Recomendación: **una skill nueva**, no inflar `/jer-brief` (que es de artes estáticos) ni `/jer-clips`
(que dirige material ya grabado). Encaja en el patrón: es **dirección** de video que pide a las librerías.

### P1 — `/jer-tendencias`: qué se está usando esta semana — ✅ hecho 2026-11-29 (primera corrida: `tendencias/2026-S49.md`)

- Búsqueda web semanal (formatos, audios en tendencia en Reels/TikTok, fechas y temas del momento en Ecuador),
  filtrada por BRAND (sin Papá Noel, sin burla) y por lo que el elenco puede grabar.
- Sale `docs/tendencias/<AAAA-WW>.md` con 3–5 ideas adaptadas, cada una con el formato y la referencia.
  Se **sugieren** en el chat; no crean filas del plan (regla «solo lo planificado»). La que se aprueba va a
  `/jer-guion` → `/jer-plan`.
- Límite honesto: los audios de tendencia tienen derechos; se agregan en la app de Instagram al publicar,
  no en el render (`/jer-publicar` lo dice en la guía).

### P2 — `/jer-semana` (nueva): la rutina en un comando

Hoy la semana son 6–8 skills en orden (CLAUDE.md, «Una semana típica»). Un orquestador que corre «trae lo
último», muestra qué falta (datos POR CONFIRMAR, briefs, artes, shorts sin portada, deck del domingo, tema y
miniatura del en vivo) y ejecuta en orden lo que se apruebe, cerrando con «sube y guarda».

### P2 — `/jer-metricas` (nueva): aprender de lo publicado

Leer las exportaciones de Meta Business Suite y YouTube Studio (CSV, a mano: sin API) → qué piezas, formatos,
horarios y ganchos funcionaron → `docs/aprendizajes.md` y `/jer-edicion aprender`. Cierra el ciclo que hoy
termina en «publicado».

### P2 — Pantalla: letras de alabanza y ancho real

- Escena `letra` (una o dos líneas, enormes, sobre el loop de alabanza) — si la iglesia usa ProPresenter o
  Holyrics, conviene exportar desde ahí en vez de duplicarlo. Licencia CCLI: confirmar.
- Escenas responsivas al ancho de la pared LED (ver §1).
- Escena `cuenta` para el salón (antes del culto) — ya existe la de transmisión en `/jer-directo`.

### P3 — Transmisión, siguiente paso

- Panel de OBS (dock de navegador) para cambiar claquetas con un clic, sin tocar URLs.
- Miniatura con foto del predicador (vía `/jer-foto`, con consentimiento).

## 4. Datos que hacen falta del equipo

1. Nombres y cargos exactos de quienes predican, pastorean y ministran → `directo/datos/personas.json`.
2. Redes (@usuarios), WhatsApp de oración, datos de ofrenda y día/hora de los cultos → `directo/datos/iglesia.json`.
3. Software de transmisión (Premiere/OBS/vMix) y de la pantalla (¿PowerPoint, ProPresenter?).
4. Resolución real de la pared LED.
5. Versión de la Biblia (en pantalla se vio RVR1960).
