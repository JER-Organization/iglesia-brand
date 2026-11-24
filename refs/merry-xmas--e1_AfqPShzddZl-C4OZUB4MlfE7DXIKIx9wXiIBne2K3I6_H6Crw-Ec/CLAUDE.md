# Árbol de felpa 3D recortado sobre blanco con título que se esconde — referencia gráfica

> Saludo de agencia: una espiral verde de pelo (un árbol hecho de felpa) entra por el borde derecho, con pompones y adornos; el título rojo se asoma por la izquierda y un pompón amarillo le tapa una letra. Barra blanca de contacto al pie.

**Fuente:** subida por la persona (sin URL) · crédito visible «Gidmay Graphic»  ·  **Formato:** 2611×3264 4:5  ·  **Ficha:** `ref.json` · **Medido:** `analysis.json`

## Composición
- **Asimétrica:** el texto ocupa la mitad izquierda alta; el objeto 3D, la derecha y toda la parte baja, cortado por los bordes derecho e inferior (sangra).
- **Íconos de interfaz de Instagram** (corazón, comentario, enviar, guardar) arriba a la izquierda (x 10–21 %, y 8 %) y «Send A Direct Message» a la derecha (x 71–86 %, y 8 %): es un mockup de publicación; se ignoran.
- **Título** en dos tramos: «Merry & Bright» (y 22 %, ≈ 3,2 % del alto) y «XM / AS» en dos líneas grandes (y 25–38 %, cada línea ≈ 6,5 % del alto, ancho ≈ 15 % del ancho). Todo alineado a la izquierda a x ≈ 10 %.
- **Un pompón amarillo grande** (x 25–49 %, y 24–42 %) se superpone a la «M» y le tapa parte de la pierna derecha: el texto queda **debajo** del objeto.
- **Texto de apoyo** en dos líneas, blanco sobre el verde oscuro (x 29–60 %, y 70–73 %, ≈ 1,6 % del alto).
- **Barra inferior blanca** y 91,5–100 %: logo circular rojo + nombre, línea fina roja, ícono de Instagram + usuario, ícono de WhatsApp + teléfono.
- Orden de lectura: 1.º «XM AS» rojo (único texto grande sobre blanco), 2.º los pompones de colores, 3.º la barra de contacto.
- `zonas_calmas` (arriba-centro, arriba-der, medio-centro) no es aire libre: es el verde de felpa, de poco detalle, y ahí va el texto de apoyo.

## Tipografía
| Rol | Clasificación aparente | Peso | Caja | Tracking | Tamaño relativo |
|---|---|---|---|---|---|
| «Merry & Bright» | Sans geométrica (tipo Montserrat) | Regular | Altas y bajas | Normal | ≈ 3,2 % del alto |
| «XM / AS» | Misma familia | SemiBold | Altas | Ajustado | ≈ 6,5 % del alto por línea |
| Apoyo | Sans geométrica | Regular | Altas y bajas | Normal | ≈ 1,6 % del alto |
| Barra | Sans geométrica | Medium | Altas y bajas | Normal | ≈ 1,6 % del alto |

Google Fonts: **Montserrat** (400 / 600).

## Color
| Rol | Hex | Medido o a ojo |
|---|---|---|
| Fondo blanco cálido | #FEFCFB | medido (≈ 33 % del cuadro) |
| Verde de la felpa | #01391B / #002410 (sombras) | medido |
| Verde de las luces | #346A30 / #86AB68 | medido |
| Rojo del título y del pompón | ≈ #B5121B | a ojo |
| Acento amarillo | #DCBE23 | medido |
| Naranja y rojo de pompones | ≈ #F2650F / #D01A1E | a ojo |

Contraste rojo sobre blanco: ≈ 7:1; blanco sobre felpa verde: > 15:1. Verde oscuro profundo dominante, con tres pompones saturados como acentos.

## Imagen y elementos
- **Render 3D de felpa (pelo simulado)**, con pompones del mismo material, campanas doradas con lazo rojo y hojas de acebo, copos plateados con brillo. Fondo blanco liso.
- Profundidad con **desenfoque** en los objetos del borde (pompón rojo y esfera de la derecha están fuera de foco).
- Este tipo de render no se hace a mano cada semana. Para JER: foto de un objeto real (una guirnalda, una lana) sobre fondo plano, o un objeto generado con IA.

## Qué la hace funcionar
1. **El objeto invade el texto.** El pompón tapando parte de la M integra título e imagen en un solo gesto.
2. **Recorte con sangrado.** Un objeto cortado por el borde parece mayor que el cuadro y deja la mitad blanca como respiro.
3. **Un solo color de texto sobre blanco** y un acento: el título rojo se ve incluso con el objeto saturado cerca.
4. **Barra de contacto fija.** Una franja inferior blanca con logo, usuario y teléfono resuelve los datos prácticos fuera de la imagen: es repetible.

## Adaptación a JER
- **Se conserva:** el objeto que tapa una letra del título, el sangrado del objeto, la barra de datos inferior y el fondo claro con un solo rojo.
- **Se cambia:**
  - Felpa 3D → **foto real de un objeto de la comunidad** (una guirnalda hecha a mano, una canasta, una vela) recortada sobre fondo plano.
  - Montserrat → la **sans extendida inclinada 9°** del logo para «UNA NAVIDAD MÁS»; el rojo → **bordó**; verde → **oliva oscuro**; blanco → **crema**.
  - Barra de contacto → logo JER, usuario, dirección y horario del culto.
- **No hacer:** copos de nieve plateados (no hay nieve), los íconos de Instagram (son parte del mockup), el 3D de felpa cada semana, el árbol como único protagonista, el «Merry & Bright» genérico.
- **Encaja en:** anuncio de feed de invitación a un evento navideño con fecha, y en la barra de datos de la miniatura. Copy: «NAVIDAD / EN JER» / «Domingo 20 dic · 10 am» / «Mi casa, mi familia».

## Receta de recreación (HTML)
- **Capas:** `.canvas` (crema) > objeto (`<img data-slot-src="objeto">`, `position:absolute`, derecha/abajo con `right: calc(var(--u)*-8)`, recorte PNG con `filter: drop-shadow`) > título (`z-index` debajo del objeto) > barra > `.safe`.
- **Título por tramos:** `etiqueta` a `calc(var(--u)*3.2)`; `titulo` en dos líneas a `calc(var(--u)*6.5)`, `line-height: .85`, alineado a la izquierda a 10 %. El objeto con `z-index` mayor tapa la última letra de la primera línea.
- **Barra inferior:** `position:absolute; bottom:0; height:calc(var(--u)*8.5)`, `display:grid; grid-template-columns: auto 1fr auto auto; align-items:center; gap: calc(var(--u)*2.5)`. La línea es un `::before` de 2 px que une logo y datos.
- **Slots:** `etiqueta`, `titulo`, `apoyo`, `objeto`, `logo`, `usuario`, `telefono`.

## Límites de esta observación
- Sin URL de origen: no se sabe si el render es de cámara, de software 3D o de IA.
- La barra inferior tiene texto pequeño y legible solo en parte.
- Posiciones en % a ojo (±2 %). Hay texto cortado en «Send A Direct Message» y un copo gris casi invisible bajo el texto de apoyo.
