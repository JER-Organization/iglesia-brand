# Póster de suéter tejido rojo con árbol bordado — referencia gráfica

> Cartel de Navidad hecho enteramente de lana: el tejido rojo es el fondo, los textos y el árbol parecen bordados; la decisión que lo define es que **fondo, imagen y texto comparten un mismo material**, así que no hay «foto + texto encima» sino una sola cosa.

**Fuente:** pin subido por el usuario (sin URL; marca de agua de Xiaohongshu en la esquina, ID 2959521445) · autor no identificado  ·  **Formato:** 900×1200 3:4  ·  **Ficha:** `ref.json` · **Medido:** `analysis.json`

## Composición
- Eje central y simetría casi total; los lados (≈ 30 % del ancho a cada lado) quedan vacíos de elementos. `zonas_calmas` (medio-izq, medio-der, abajo-izq) lo confirma: todo el peso está en la columna central.
- **Orden de lectura:** 1.º el árbol verde (único color frío y la mayor saturación), 2.º el bloque de título «圣诞 / Winter / 快乐», 3.º «MOMENT / BEAUTIFUL», 4.º las líneas chicas de los bordes.
- **Fila superior** (y ≈ 4 % del alto): cuatro palabras en versalitas, repartidas de margen a margen (justificado forzado, `space-between`), margen ≈ 4 % del ancho. Altura de letra ≈ 1,8 % del alto.
- **Bloque de título** entre ≈ 17 % y 37 % del alto: 圣诞 (x 37–58 %) con «warm sunlight» chico a su derecha; debajo «Winter» en script (x 17–49 %) y 快乐 (x 50–72 %). Las dos líneas se entrelazan en zigzag, no están alineadas.
- **Árbol** entre 37 % y 67 % del alto, x 35–66 % (≈ 31 % del ancho), con la estrella en la punta y el tronco marrón. Es el único elemento con volumen.
- **Dato** «MOMENT» (≈ 3,5 % del alto) y «BEAUTIFUL» (≈ 2,5 %), centrados, entre 74 % y 83 % del alto.
- **Pie** (y ≈ 93–96 %): a la izquierda «+ warm sunlight», al centro una pastilla con «圣诞快乐», a la derecha «Days with light are beautiful». El borde inferior del suéter (canalé) ocupa el último 6 %.
- Entre árbol y pie hay ≈ 7 % de aire sin nada: es el respiro antes del dato.

## Tipografía
| Rol | Clasificación aparente | Peso | Caja | Tracking | Tamaño relativo |
|---|---|---|---|---|---|
| Cabecera superior | Sans redondeada simple | Bold | Alta | ≈ 0,05 em (el espaciado viene del justificado) | ≈ 1,8 % del alto |
| Título CJK 圣诞 / 快乐 | Hei redondeado de trazo grueso (efecto hilo) | Heavy | — | Normal | ≈ 9 % del alto por carácter |
| Título latino «Winter» | Script de trazo monolínea con bucles | Regular | Mixta | Normal | ≈ 8 % del alto (x‑height) |
| Etiqueta «warm sunlight» | Sans redondeada | Medium | Baja | Normal | ≈ 2,5 % del alto |
| Dato «MOMENT» | Grotesca redondeada | Black | Alta | ≈ 0,02 em | ≈ 3,5 % del alto |
| Dato secundario «BEAUTIFUL» | Grotesca redondeada | Bold | Alta | ≈ 0,02 em | ≈ 2,5 % del alto |
| Pie | Sans redondeada | Medium | Mixta | Normal | ≈ 1,8 % del alto |

Pareja en Google Fonts: **Fredoka** (o *Baloo 2*) para los rótulos y **Yellowtail** (o *Sacramento*) para el script. El CJK no aplica a JER.

## Color
| Rol | Hex | Medido o a ojo |
|---|---|---|
| Fondo (lana roja, 5 tonos) | #780710 / #660509 / #830C18 / #84131D | medido (`base`, ≈ 90 % del cuadro) |
| Luz del tejido (hebras en relieve) | ≈ #8E1521 | a ojo |
| Texto bordado (crema) | ≈ #F2EBDA | a ojo (en `base` aparece mezclado como #8D8B74 por el antialiasing) |
| Árbol | ≈ #2E9A55 con puntos #F2EBDA | a ojo |
| Estrella | ≈ #F2B632 | a ojo |
| Tronco | ≈ #8A3B1E | a ojo |

Luminancia media 0,22 (oscura). Contraste crema sobre rojo ≈ 9:1 (calculado con los hex de arriba). El verde sobre el rojo contrasta por tono y no por luminancia: ambos tienen valor parecido, y por eso el árbol vibra.

## Imagen y elementos
- **Es un render o una generación con IA** (textura de punto de suéter uniforme, bordado de «hilo» perfecto), no una foto de un suéter real. El relieve del punto y la sombra de cada hebra hacen que el texto parezca hundido en el tejido.
- Los textos imitan **punto relleno (satin stitch)**: letras con bordes ligeramente irregulares y sombra interna.
- El árbol está hecho con **capas escalonadas en forma de lengüeta** (tres pisos, cada uno con borde ondulado) y bolitas blancas como lentejuelas.
- Recursos gráficos: estrella pequeña dorada, pastilla con borde de hilo para el sello inferior, canalé del borde de la prenda como cierre.
- **Cuánto se reemplaza con una foto real:** el fondo sí. Una foto macro plana de un tejido rojo (o de una bufanda o manta de la comunidad) hace el mismo trabajo. El texto bordado no sale de una IA (regla de la marca: la IA no escribe texto); se simula en HTML con un filtro SVG, o se renuncia al efecto y se deja texto plano crema, que ya funciona por el contraste.

## Qué la hace funcionar
1. **Un solo material para todo.** Fondo, texto e ilustración parecen hechos con el mismo hilo; el cartel se siente un objeto, no un diseño, y eso lo vuelve cálido sin necesitar personas.
2. **Dos colores y medio.** Rojo profundo, crema y un único acento verde (con una pizca de dorado en la estrella). Todo lo que no es el árbol es rojo o crema.
3. **Jerarquía por tamaño de bloque, no por color:** el título grande arriba, el árbol al centro, un dato corto abajo. Cada bloque tiene su propio aire.
4. **Microtexto en los bordes.** Las líneas chicas del marco (cabecera justificada, pie en tres partes) dan sensación de producto terminado y de edición limitada sin competir con el centro.

## Adaptación a JER
- **Se conserva:** la columna central con lados vacíos, la fila superior justificada de margen a margen, el bloque de título en zigzag, el «dato grande + dato chico» y el pie en tres partes con sello al centro. También el trío rojo profundo + crema + un acento verde: es casi literalmente la paleta elegida por el cliente (bordó, crema, verde oliva).
- **Se cambia:**
  - Rojo brillante (#780710) → **bordó/vino del cliente** (`var(--c-primary)` cuando se definan los tokens finales; hoy están provisionales).
  - Verde esmeralda del árbol → **verde oliva oscuro** del cliente.
  - Script «Winter» (Navidad de invierno, en Ecuador no hay) → script solo en una palabra de calidez («Gracias», «Una más»).
  - CJK y textos en inglés → español.
  - Rótulos redondeados → **sans extendida del logo**, inclinada 9° (solo en el dato grande; el resto horizontal para que se lea).
- **No hacer:** bordado falso con IA que escriba las palabras (regla 1 de la marca); árbol como protagonista absoluto (opaca el sentido de la fecha: acompañarlo con el dato de la meta); «Winter», nieve o abrigos como metáfora.
- **Pieza del plan de JER donde encaja:** pantalla 16:9 o story de la **meta de la campaña**, con el árbol (o una estrella tejida) al centro y el avance como dato. Copy: cabecera «ESTA NAVIDAD · TODOS · TENEMOS · ALGO MÁS» · título «Una Navidad más» · dato «37» / «FAMILIAS» · pie «+ meta 100 familias» · sello «NAVIDAD EN JER».

## Receta de recreación (HTML)
- **Capas:** `.canvas` (fondo `var(--c-primary)`) > textura de lana (`background: url(tejido.jpg) center/cover` + `mix-blend-mode: multiply` sobre el color de marca; sirve una foto macro de un tejido gris/rojo) > velo (`radial-gradient(ellipse at 50% 40%, transparent 50%, rgba(0,0,0,.25))`, viñeta suave) > `.safe`.
- **Cabecera:** `display:flex; justify-content:space-between` con 4 spans, `font-size: calc(var(--u)*1.8)`, `letter-spacing:.05em`, `text-transform:uppercase`, `padding-inline: calc(var(--u)*4)`.
- **Título (zigzag):** contenedor `position:relative; height: calc(var(--u)*27)` en `top: 17%`; las tres piezas en `position:absolute` (izq., centro-der., etc.). Un `rotate(-3deg)` suave en el script le da vida.
- **Árbol:** PNG recortado (objeto fotografiado o generado solo como objeto, sin texto), `position:absolute; left:50%; top:37%; width:31%; transform:translateX(-50%)`; `filter: drop-shadow(0 calc(var(--u)*.4) calc(var(--u)*.6) rgba(0,0,0,.45))`.
- **Efecto bordado en texto:** `color: var(--c-paper); text-shadow: 0 calc(var(--u)*.25) 0 rgba(0,0,0,.35), 0 0 calc(var(--u)*.5) rgba(0,0,0,.25);` más un `filter: url(#hilo)` con `feTurbulence baseFrequency=".9"` + `feDisplacementMap scale="2"` para el borde irregular. Si el filtro estorba la lectura, se quita.
- **Dato:** `.dato__n { font-size: calc(var(--u)*5.5) }` y `.dato__t { font-size: calc(var(--u)*2.5) }`, centrados en `top: 74%`.
- **Pie:** `display:grid; grid-template-columns: 1fr auto 1fr; align-items:end`; el sello central con `border: calc(var(--u)*.3) solid currentColor; border-radius: 999px; padding: calc(var(--u)*.6) calc(var(--u)*2)`.
- **Slots:** `cab1..cab4`, `titulo`, `script`, `etiqueta`, `objeto` (data-slot-src), `fondo` (data-slot-bg), `dato`, `dato_texto`, `pie_izq`, `pie_der`, `sello`.
- **Cómo lo sostiene el equipo cada semana:** una foto macro de un tejido (una vez) + el objeto central fotografiado sobre fondo plano y recortado cada semana. La complejidad real está en el objeto, no en la plantilla.

## Límites de esta observación
- La fuente exacta de cada rol no se puede conocer (CJK y script desconocidos).
- No se sabe si es render, generación con IA o fotografía de un bordado real; por la uniformidad del punto parece IA.
- Texto latino chico del pie parcialmente cubierto por la marca de agua. Las proporciones son lecturas a ojo sobre el preview de 900×1200 (la imagen original también es de 900×1200).
