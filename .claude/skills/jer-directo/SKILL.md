---
name: jer-directo
description: Arma y mantiene el KIT DE TRANSMISIÓN en vivo de JER Iglesia (YouTube/Facebook) con la línea gráfica de la campaña — claquetas (lower thirds) con el nombre y cargo de quien predica o ministra, tema de la prédica, cita corta, redes, pedido de oración con QR, mosca (logo), y pantallas completas de inicio con cuenta regresiva, pausa, ofrenda y fin, más la miniatura de YouTube. La fuente es HTML + JSON en git (`directo/`): de ahí salen PNG con transparencia (Premiere, cualquier mezclador), MOV con alfa animado (Premiere, vMix), WebM con alfa (OBS) y la fuente de navegador en vivo para OBS, con versiones y la vigente en Drive «JER/Directo/<kit>». Lleva el registro de personas (nombres y cargos exactos) y los datos fijos de la iglesia (redes, WhatsApp, ofrenda) sin inventar nada. Úsala cuando pidan claquetas, lower thirds, rótulos o nombres para la transmisión, gráficas del en vivo o del stream, la miniatura de YouTube del culto, agregar o corregir un pastor, invitado o cargo, la pantalla de «en breve comenzamos», ofrenda o cierre del en vivo, o el kit de transmisión de una campaña.
argument-hint: maqueta <kit> · persona "<nombre>" "<cargo>" · kit <campaña> · render <kit> [--video] · culto <AAAA-MM-DD> "<tema>" <predicador> · urls <kit>
allowed-tools: Bash, Read, Write, Edit, Skill
---

# jer-directo — lo que ve quien nos sigue en vivo

La pantalla del salón (`/jer-pantalla`) y la transmisión son dos destinos distintos: el salón es una **sala
oscura** que lee de lejos; la transmisión es **una cámara que se ve en un teléfono**, con gráficas encima.
Esta skill hace lo segundo. Las dos comparten tokens, tipografía y objetos: el que mira en YouTube y el que
está en el salón ven la misma campaña.

```
directo/datos/personas.json ─┐                               ┌─► vN/<pieza>.png   (alfa)  → Premiere, ATEM, cualquier mezclador
directo/datos/iglesia.json ──┼─► kits/<kit>/kit.json ─build─►├─► vN/<pieza>.mov   (alfa)  → Premiere, vMix
series/<campaña>/tokens.json ┘   (qué piezas, estilo)        ├─► vN/<pieza>.webm  (alfa)  → OBS (fuente multimedia)
                                                             ├─► grafica.html?kit=…&p=…  → OBS (fuente de navegador, en vivo)
                                                             └─► vN/hoja.jpg (revisión sobre una toma real) → Drive JER/Directo/<kit>
```

Motor: `tools/directo.sh` (abajo, `D`). Plantilla: `directo/grafica.html` + `directo/motor/directo.{js,css}`.

## ¿HTML o PNG?

Las dos, desde **una sola fuente**. Lo que se edita es el JSON (nombre, cargo, tema); el diseño lo pone la
plantilla con los tokens de la campaña. Nadie vuelve a escribir un nombre a mano en Premiere.

| Quien transmite usa… | Toma | Cómo |
|---|---|---|
| **Premiere** (como hoy) | `<pieza>.png` o `<pieza>.mov` | PNG en una pista arriba del video; el `.mov` (QuickTime Animation con alfa) ya trae entrada y salida |
| **OBS** | `<pieza>.webm` o la fuente de navegador | Fuente multimedia con el `.webm` (alfa), o Fuente → Navegador con la URL de `D urls <kit>`: se edita cambiando la URL (`&nombre=…&cargo=…`) |
| **vMix / mezclador** | `.mov` / `.png` | Entrada de imagen o video con alfa |

Preguntar una vez qué software usa el equipo de transmisión y guardarlo aquí (abajo, «Equipo»).

## Las piezas

| Pieza | Tipo | Para | Datos |
|---|---|---|---|
| `claqueta` | overlay | Quién habla (una por persona activa) | `personas.json`: `nombre`, `cargo` |
| `tema` | overlay | Título del mensaje al empezar la prédica | `etiqueta` (serie), `titulo`, `predicador` (slug) |
| `cita` | overlay | Versículo **corto** (≤ 22 palabras) mientras se lee | `texto`, `ref` |
| `redes` | overlay | Síguenos | `iglesia.json → redes` |
| `oracion` | overlay | Pedido de oración por WhatsApp + QR | `iglesia.json → whatsapp` |
| `mosca` | overlay | Logo fijo arriba a la derecha (como ya sale) | — |
| `inicio` | completa | Antes del culto, con cuenta regresiva (`cuenta` en minutos; desde que la pantalla termina de entrar) | `etiqueta`, `titulo`, `script`, `cuenta` |
| `pausa` | completa | Falla técnica, transición | `titulo`, `script` |
| `ofrenda` | completa | Datos para dar + QR | `iglesia.json → ofrenda` |
| `fin` | completa | Gracias + próximo culto + redes | `iglesia.json → culto, redes` |
| `miniatura` | 1280×720 | Portada del video de YouTube | `titulo` (corto: se lee a 160 px), `etiqueta`, `predicador` |

Duraciones por defecto (overlay): claqueta 8 s, tema 10, cita 12, redes 8, oración 12 (`dur` en la pieza lo cambia).
En vivo el overlay entra y **se queda** hasta que el operador lo quite (o `&salida=N`). Las completas ciclan sin salto.

## Flujos

```bash
D="$(git rev-parse --show-toplevel)/tools/directo.sh"
```

**Maqueta (diseño, sin datos reales):** `$D render <kit> --maqueta --fondo <toma.jpg>` → `directo/kits/<kit>/maqueta/`
(no es versión, no va a Drive). Los datos sin confirmar salen con recuadro punteado. `--fondo`: un fotograma
real de la transmisión (p. ej. con ffmpeg de un culto en `JER/Grabaciones`), para juzgar la claqueta sobre
la cámara de verdad. La hoja queda en local (personas reales: no va a git ni a un enlace).

**Persona nueva o corrección:** editar `directo/datos/personas.json` (slug, nombre EXACTO con tildes, cargo).
Lo confirma la persona o el equipo; nunca se deduce de una transcripción. Quien deja de ministrar →
`"activo": false` (no se borra). Después, `render` del kit vigente → `vN+1`.

**Kit de una campaña:** copiar `directo/kits/jer/kit.json` a `directo/kits/<campaña>/kit.json` y ajustar:
`tokens` (la capa de la campaña), `estilo` (`jer` o `navidad`; uno nuevo = reglas `[data-estilo="x"]` en
`directo.css`), `textura`, `adorno` (un objeto táctil chico que cuelga del borde de la claqueta, de la
librería: con `tono_fondo` oscuro y que se lea a 90 px) y `full.objetos` (1–2, nunca encima del logo ni del QR).
La campaña cambia la atmósfera, nunca Archivo en los datos, el logo ni el 9° (BRAND §2).

**Kit final:** `$D render <kit> [--video] --fondo <toma.jpg> --nota "qué cambió"` → `directo/kits/<kit>/vN/` y
`manifest.json` (vigente = N). Una pieza con `[EJEMPLO]`, `[POR CONFIRMAR]` o una persona de ejemplo **queda fuera**
y se avisa: el resto sale. Mirar `vN/hoja.jpg` **siempre** (el QA no ve un adorno que tapa una letra).
`--video` tarda (~1 min por overlay, ~3 por pantalla completa): en segundo plano.

**El culto del domingo:** el tema y la miniatura cambian cada semana. Agregar al kit vigente
`{ "id": "tema-<AAAA-MM-DD>", "pieza": "tema", ... }` y `miniatura-<AAAA-MM-DD>` con el título del mensaje
(del plan o del predicador; si no está confirmado, no se arma) → `render --piezas tema-…,miniatura-…`. Si
la prédica es de una serie con identidad propia (`/jer-serie`), el kit de la serie manda.

**Subir a Drive:** `tools/drive.sh pendientes` → conector Google Drive a `JER/Directo/<kit>/` (crear la carpeta
la primera vez y anotarla en `plan/drive.json`) → `tools/drive.sh registrar <ruta> <id>`. Solo la vigente:
`sobrantes` → papelera → `olvidar`. Quien transmite tiene **lector** de `JER/Directo` (o la carpeta por enlace,
como `Artes/<campaña>`: no hay fotos de personas, solo nombres públicos).

**OBS en vivo:** `$D urls <kit>` imprime una URL por pieza. Fuente → Navegador → 1920×1080, «Actualizar el
navegador cuando la escena se active» (así la claqueta entra cada vez que se muestra). Necesita la carpeta del
repo en esa máquina (`git pull` + `$D build <kit>`); si no la hay, los `.webm` de Drive hacen lo mismo.

## Reglas

| Regla | Por qué |
|---|---|
| **Nunca inventar un nombre, cargo, @usuario, número o cuenta** | Una claqueta con el apellido mal escrito sale en vivo frente a toda la iglesia. `[POR CONFIRMAR]` deja la pieza fuera |
| **La cita en transmisión ≤ 22 palabras** | En el teléfono la claqueta mide 2 cm. Un pasaje largo va a la pantalla del salón en fragmentos (`/jer-pantalla`), no a un lower third |
| **Texto ≥ 2,1u** (QA) y todo dentro del margen | La transmisión se ve en teléfono; YouTube recorta en algunos televisores |
| **Un overlay a la vez** (más la mosca) | Claqueta + cita + redes juntas tapan al predicador |
| **El adorno nunca tapa letras ni el logo** | Mismo criterio que BRAND §11 |
| **La miniatura: título ≤ 6 palabras, sin versículo** | Se ve a 160 px de ancho; el título se achica solo si no cabe, hasta el 55 % (si llega, acortar el título) |
| **Fotos de personas** (miniatura con el predicador) solo vía `/jer-foto` con consentimiento | Regla 4 del repo. Hoy la miniatura es tipográfica |

## Equipo

- Software de transmisión: **[POR CONFIRMAR con el equipo]** (hoy las claquetas se hacen en Premiere).
- Plataformas: YouTube (se ve la mosca JER arriba a la derecha en las grabaciones de noviembre).

## Cerrar el ciclo

- Algo que se vio mal en la transmisión real (claqueta chica, choca con la mosca de YouTube, colores que
  la cámara quema) → regla en BRAND §13 y en la tabla de arriba, y ajuste en `directo.css`.
- Una pieza nueva que sirve siempre (p. ej. «bautismos», «presentación de niños») → función en `PIEZAS`
  de `directo.js` + fila en la tabla de piezas.
