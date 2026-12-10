---
name: jer-foto
description: Trabaja las FOTOS REALES de la comunidad de JER Iglesia (`iglesia-brand/fotos/`) — desde la carpeta que entrega el equipo después de un culto o evento hasta fotos tratadas, recortadas y fichadas, listas para `/jer-arte`. Ingiere (orientación EXIF, sin duplicados, HEIC, sin GPS), mide nitidez y exposición, arma una hoja de contacto numerada para elegir mirando, trata con la corrección suave de la marca (sin filtros: los pone la plantilla), recorta a una persona o grupo con BiRefNet para usarla como objeto entre capas, y escribe la FICHA con vocabulario controlado (momento, encuadre, sujeto, consentimiento, menores, uso permitido). Cada foto tiene versiones (`v1`, `v2`…, nunca se borra) y vive en la carpeta PRIVADA «JER/Fotos» de Drive, nunca en git. Úsala cuando lleguen fotos de un culto, evento, bautizo o actividad; cuando pidan elegir, mejorar, recortar o fichar fotos de personas; registrar o revisar el consentimiento; ver qué fotos hay para un arte; o cuando `/jer-arte` o `/jer-brief` necesiten una foto real («qué foto le pido al equipo»).
argument-hint: ingesta <carpeta> <AAAA-MM-DD-evento> · elegir <evento> · tratar|recortar|fichar <evento>/<slug> · consentimiento <evento>/<slug> · estado · pedir "<brief o pieza>"
allowed-tools: Bash, Read, Write, Edit, Agent
---

# jer-foto — las fotos reales de la comunidad

```
~/Repositorios/iglesia-brand/fotos/
├── CATALOG.md · catalog.jsonl            # GENERADOS por `foto.sh catalogo` — solo TEXTO (sí van a git)
├── _entrada/<evento>/                    # NUNCA va a git (.gitignore): copia de trabajo de lo que mandó el equipo
│   ├── 001.jpg 002.jpg …                 #   orientación corregida, sin EXIF (sin GPS), numeradas
│   ├── medidas.json                      #   nitidez, exposición, tamaño, avisos, ráfagas
│   └── hoja.jpg                          #   hoja de contacto numerada (para elegir mirando)
└── <evento>/<slug>/                      # <evento> = AAAA-MM-DD-<slug> del culto o evento
    ├── meta.json                         # versiones[] (con IDs de Drive), actual, FICHA → va a git
    └── v1/ original.jpg · foto.jpg · recorte.png   (+ antes-despues.jpg, recorte-control.jpg para mirar)
```

En un `data.json` de `/jer-arte`: `"fondo": "foto:<evento>/<slug>"` (foto tratada, versión `actual`),
`"foto:<evento>/<slug>@2"`, `"…#original"`, o como objeto `{"src": "foto:<evento>/<slug>#recorte", …}`.
`render.py` **se niega a renderizar** si `ficha.consentimiento != "si"` (salvo `JER_PRUEBA=1`, pruebas
que no se publican) y pone la sombra: `apoyo` con `#recorte`, `ninguna` si no. `arte.py` fija `@N` en el snapshot.

Motor: `~/Repositorios/iglesia-brand/tools/foto.sh` (abajo, `F`). Ficha: [`references/ficha-foto.md`](references/ficha-foto.md).

## Las trampas, primero

| Trampa | Qué pasa | Qué hacer |
|---|---|---|
| **Publicar sin consentimiento** | Una persona aparece en Instagram sin haberlo aceptado; con menores, además, es un problema legal (LOPDP) | Toda foto entra con `consentimiento: pendiente`. Pasa a `si` **solo** cuando alguien de la iglesia lo confirma, con `consentimiento_nota` (quién, cuándo, cómo). Lo decide la iglesia, nunca Claude |
| **Menores** | Un niño reconocible publicado con el «sí» de un líder | `menores: true` ⇒ `consentimiento_por: representante` (madre, padre o tutor). En la duda, `menores: true`. `foto.sh ficha` no guarda una ficha que lo incumpla |
| **Fotos de IA como si fueran reales** | Se publica gente que no existe como «nuestra comunidad» | `brand/photo/prueba-ia/` y todo lo de `origen: ia` es **solo prueba**: `consentimiento: no`, `uso_permitido: [interno]`. BRAND §7: personas reales de JER, nada de bancos ni IA |
| **Inventar nombres** | «Pastor Juan» en un caption cuando se llama Julio | `personas: []` salvo que la iglesia dé los nombres por escrito. Nunca deducir un nombre de una cara, un rol o un archivo |
| **Fotos en git o con enlace público** | Caras de la comunidad (y de niños) indexables para siempre | Los binarios están en `.gitignore` (`fotos/**/*.jpg|png|heic`, `fotos/_entrada/`). Drive: carpeta **«JER/Fotos» PRIVADA**, nunca `share_file`, nunca «cualquiera con el enlace». Ni la hoja de contacto ni miniaturas de personas se commitean ni se suben a un Artifact |
| **GPS en el EXIF** | Una foto del celular de alguien revela dónde vive | La ingesta re-codifica sin EXIF (guarda solo la fecha de toma en `medidas.json`). Nunca copiar las originales del equipo a `fotos/` a mano |
| **Dos recortes a la vez** | BiRefNet: pico **medido ~9 GB de RAM** por proceso con una foto de 2560 px; dos o más = OOM y sesión muerta (exit 137) | `foto.sh recortar` se niega si ya corre otro (`cutout.py` o un recorte de foto). Recortar en serie, nunca en subagentes paralelos |
| **Sobretratar** | Piel naranja, HDR, cielo quemado; la plantilla ya pone `saturate(.92) contrast(1.04)` y grano: se dobla | `tratar` solo corrige (velo, tinte frío, exposición de las luces) y **nunca enfría** la luz cálida del salón. Sin filtros de estilo. Ajuste manual con pasos chicos (`--brillo 1.05`, `--calidez 0.03`). Mirar `antes-despues.jpg` |
| **Una foto en clave baja «arreglada»** | La prédica con el salón oscuro queda gris y lavada | La exposición se mide por las luces de interés (p98), no por la media: si el sujeto iluminado está bien, la foto queda en clave baja. La ingesta tampoco la marca como subexpuesta (mira el p95) |
| **Recorte con bordes del encuadre** | Hombros cortados en recto flotando en medio del arte | `recortar` detecta por dónde quedó cortada la persona (`recorte_corta`). Esos bordes **salen del lienzo** (`puede_salir_por` en la ficha): una persona cortada por abajo y los costados va a todo el ancho (`w ≥ 100`) y sale por abajo |
| **Ficha escrita sin mirar** | `encuadre: retrato` en una foto de grupo; `sujeto` en el lugar equivocado y el encuadre de cada formato le corta la cabeza | La ficha se escribe **mirando** `foto.jpg`. `sujeto` se comprueba con `foto.sh encuadre` + un render de prueba |
| **Retratar encima** | Un arte publicado cambia de foto en silencio | `tratar` en una versión cuya `foto.jpg` ya está en Drive crea `vN+1` (o `--nueva`). `elegir` sobre un slug existente crea `vN+1`. Nunca se borra un `vN/` |

## Flujo (cuando llegan fotos de un culto o evento)

```bash
F=~/Repositorios/iglesia-brand/tools/foto.sh
E=2026-12-06-culto-lanzamiento          # AAAA-MM-DD-<slug> del culto/evento
```

1. **Ingesta.** `$F ingesta <carpeta que mandó el equipo> $E` → copia a `fotos/_entrada/$E/NNN.jpg`
   (orientación EXIF aplicada, sin EXIF/GPS, HEIC convertido con pillow-heif; si no hay soporte avisa y
   la salta), salta duplicados exactos (sha256) y anota en `medidas.json` por foto: tamaño, nitidez
   (varianza del laplaciano en la zona más nítida: un fondo desenfocado no la castiga), luminancia
   (mediana, p05, p95), % de negro empastado y de blanco quemado, fecha de toma, `avisos` (`borrosa`,
   `subexpuesta`, `sobreexpuesta`, `chica`) y `parecida_a` (ráfagas por dHash). Se puede repetir con
   más carpetas del mismo evento: numera a continuación y no duplica.
2. **Hoja.** `$F hoja $E` → `fotos/_entrada/$E/hoja.jpg` numerada, con las medidas y ⚠ en rojo. **Mirarla
   con Read** (si son muchas, `--cols 6` y varias lecturas por tramos). Una foto muy oscura también puede
   salir «borrosa» (poco contraste): mirarla antes de descartarla.
3. **Elegir mirando.** Criterios, en orden: (a) momento verdadero y con emoción (no posado de cámara si hay
   uno espontáneo); (b) caras nítidas y ojos abiertos; (c) sujeto que puede quedar en la mitad superior
   (BRAND §7); (d) espacio para texto (`zona_libre`); (e) de cada ráfaga, una sola. Por cada elegida:
   `$F elegir $E <n> <slug> [--nota "…"]` → `fotos/$E/<slug>/v1/original.jpg` + `meta.json` con ficha
   inicial (`consentimiento: pendiente`). Slug descriptivo y sin nombres de personas: `alabanza-jovenes-manos`,
   `mesa-familias-1`. Sobre un slug existente crea `vN+1` (vigente con `--actual` o `$F actual <ref> <N>`).
4. **Tratar.** `$F tratar $E/<slug>` → `vN/foto.jpg` (lado largo ≤ 2560 px, JPEG q90, sin EXIF) +
   `antes-despues.jpg`. **Mirar `antes-despues.jpg`.** Si hace falta: `--brillo 1.05` · `--calidez 0.03` ·
   `--contraste 1.03` (encima del automático) o `--sin-auto`. Lo aplicado queda en `versiones[].tratamiento`.
5. **[Recortar]** solo si el arte la usará como objeto entre capas (persona o grupo con borde limpio,
   fondo distinto del sujeto). Antes: `ps aux | grep "[p]ython tools/cutout.py"` vacío. Luego
   `$F recortar $E/<slug>` → `vN/recorte.png` (alfa suave, descontaminado con el fondo local estimado)
   + `recorte-control.jpg` (sobre bordó y sobre crema). **Mirarlo**: pelo, manos, huecos entre brazos.
   Anota `recorte_corta` (bordes cortados por el encuadre). ≈ 15 s.
6. **Fichar mirando.** Ver [`references/ficha-foto.md`](references/ficha-foto.md):
   `$F ficha $E/<slug> '{"momento": ["alabanza"], "encuadre": "general", "sujeto": {…}, …}'`. Valida el
   vocabulario y las reglas duras; si falla, dice qué y no guarda. Comprobar `sujeto` con
   `$F encuadre $E/<slug>` (da el `--pos` por formato y a qué altura queda el sujeto).
7. **Consentimiento.** Preguntar a la iglesia por **cada** foto elegida con personas reconocibles (mandar
   la lista de slugs + la hoja por un canal privado, no por enlace público). Con la respuesta:
   `$F ficha $E/<slug> '{"consentimiento": "si", "consentimiento_por": "persona", "consentimiento_nota": "…", "uso_permitido": ["redes", "pantalla"]}'`.
8. **Catálogo.** `$F catalogo` → `fotos/CATALOG.md` + `fotos/catalog.jsonl` (solo texto: ninguna miniatura).
   `$F estado` → por evento: en entrada, elegidas, sin tratar, ficha inválida, consentimiento, publicables, sin subir.
9. **Subir a Drive** (privado; abajo). Después commit de `meta.json` + catálogo (las imágenes no entran).

## Drive: carpeta «JER/Fotos» PRIVADA (conector Google Drive)

```
JER/Fotos/                                ← PRIVADA. NUNCA share_file. Nunca «cualquiera con el enlace».
└── <evento>/<evento>_<slug>_v<N>_<original|foto|recorte>.<ext>
```

1. `tools/drive.sh pendientes` → filtrar las entradas con `"carpeta": "JER/Fotos/…"` (ruta, nombre, mime, `ref`).
2. Si `plan/drive.json` no tiene `"JER/Fotos"`: crearla con `create_file` (`title: "JER/Fotos"`,
   `contentMimeType: application/vnd.google-apps.folder`, sin compartir) y `tools/arte.sh carpeta "JER/Fotos" <id>`.
3. Carpeta del evento que falta: `create_file` con `contentMimeType: application/vnd.google-apps.folder`,
   `parentId` = ID de «JER/Fotos», **sin compartirla**; luego `tools/arte.sh carpeta "JER/Fotos/<evento>" <id>`.
4. Cada archivo: `create_file` con `title` = nombre, `parentId` = carpeta del evento, `contentMimeType` = mime,
   `disableConversionToGoogleType: true`, `base64Content: "sha256:<hex>:<ruta absoluta>"` (referencia: el
   contenido no pasa por la conversación). Luego `tools/drive.sh registrar <ruta> <fileId>`.
5. Verificar uno con `get_file_permissions`: **no** debe aparecer `anyoneWithLink`. Si aparece (la carpeta
   padre estaba compartida), quitarlo de inmediato y avisar.
6. `$F estado` → `s/subir` en 0 para el evento. Otra máquina: `drive.sh pull` NO baja fotos (son privadas);
   se bajan con el conector o desde Drive con una cuenta con acceso a `JER/Fotos` (dueña: jermedios), misma estructura.
7. Las fotos de prueba (`origen: ia`) no se suben.

## Cómo se usa en `/jer-arte`

- **Elegir:** filtrar `fotos/catalog.jsonl` por `publicable: true`, `uso_permitido` que incluya el canal
  (`redes` para posts, `pantalla` para el culto), `sirve_para` con la `pieza` del plan, `momento`, `calidad ≥ 4`
  y `orientacion` acorde al formato principal.
- **Foto de fondo:** `"fondo": "foto:<evento>/<slug>"` (o `fondo_story`, etc.). Encuadre: `$F encuadre <ref>`
  → `"css_feed": {"--pos": "…"}`, `"css_story": {…}`. Solo funciona en plantillas cuyo fondo usa
  `background-position: var(--pos, center)` (hoy `templates/jer`; en `templates/escena` el `.bg` está fijo en `center`).
  El texto va sobre la `zona_libre`, o sobre la banda sólida de la plantilla; texto chico nunca sobre la foto sin pastilla.
- **Persona como objeto:** `{"src": "foto:<evento>/<slug>#recorte", "x": 50, "y": 82, "w": 104, "capa": "atras"}`.
  Los bordes de `recorte_corta` salen del lienzo; la sombra por defecto es `apoyo`. Una persona recortada
  con objetos táctiles: mismo tono de luz (corregir con `ajuste.calidez` del objeto, no retratar la foto).
  Que el logo y la fecha no queden sobre la ropa oscura (no se leen).
- **Pruebas:** `JER_PRUEBA=1 tools/render.sh … --out <scratchpad>` con fotos de prueba; nunca en `artes/`.

**En la pantalla del culto** (`/jer-pantalla`): solo fotos con `uso_permitido` que incluya `pantalla`,
con la misma referencia (`"fondo": "foto:<evento>/<slug>"`). Sala oscura: foto oscura o con `velo`.

**Fotogramas de video** (`shorts/<short>/portada/frame_N.jpg` de `/jer-short`): son fotos de personas reales.
Mismo candado: se ingieren como cualquier foto (`ingesta` de esa carpeta, evento = la `fuente` del short),
ficha con consentimiento antes de usarlos en una portada.

## Pedir fotos al equipo (`pedir "<brief o pieza>"`)

Cuando un brief o una fila del plan necesita una foto que no está en el catálogo, redactar el pedido
concreto para el equipo de medios (por WhatsApp o en persona), a partir de la pieza:

| Pieza / brief | Qué foto pedir |
|---|---|
| `predica` (portada) | Predicador de cintura arriba, gesto abierto, horizontal **y** vertical; fondo oscuro o liso a un lado (para el título) |
| recap del domingo (`historia` o `short`) | 6–10 momentos: alabanza (manos, caras, desde el costado), saludo en la puerta, niños, mesa; vertical para story |
| `historia` (testimonio) | Retrato con luz de ventana, fondo liso y lejos, mirada a cámara y otra sin mirar; vertical; **autorización firmada** |
| `meta` / `agradecimiento` (servicio, entregas) | Manos entregando (canastas, cajas), detalle sin caras + una general del equipo |
| `invitacion` / `anuncio` | Grupo diverso y sonriente, espontáneo; espacio libre arriba o a un lado |
| formato `screen` (pantalla) | Horizontal 16:9, sujeto en un tercio, nada de contraluz duro |

Siempre agregar: **«Original del celular (no por WhatsApp, que comprime), sin filtros, sin stickers. Si
salen niños, solo con autorización de sus padres. Pasar el nombre de quien aparece solo si autoriza.»**
Para un culto: pedir la carpeta completa del día (la ingesta descarta duplicados y la hoja ayuda a elegir).

## Contexto de JER

Iglesia cristiana en Ecuador (Navidad sin nieve), lema «Mi casa, mi familia», público jóvenes y familias.
BRAND §7: personas reales de JER, sujeto en la mitad superior, luz cálida y natural, momentos espontáneos.
