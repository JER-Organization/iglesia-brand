# iglesia-brand — línea gráfica y producción de artes para redes

Fuente de la verdad de la identidad visual de la iglesia y pipeline que convierte un brief en PNGs
listos para publicar en todos los formatos.

## Reglas duras

1. **El modelo de imagen nunca pone texto ni logo.** Gemini genera solo fondos, fotos e
   ilustraciones. Todo el texto, el logo y la composición salen de la plantilla HTML. Así no hay
   errores de ortografía ni tildes deformadas, y la tipografía es siempre la de la marca.
2. **Los tokens se tocan solo en `brand/tokens.json` (marca madre) y `series/<campaña>/tokens.json`**
   (hereda con `"$extends"`). `lib/tokens.css` se genera en cada render. Las plantillas usan solo
   **roles** de color (`--c-fondo`, `--c-claro`, `--c-acento`…), nunca nombres (`--c-bordo`), y los
   motivos de campaña se activan con `body[data-campana="…"]` / `data-campana-only` / `data-campana-hide`.
3. **Las medidas van en `--u`** (1% del lado corto), no en px. Así una plantilla escala entre formatos.
4. **Un render que reporta `DESBORDA` no se publica.** Se acorta el texto o se ajusta la plantilla.
5. **Las referencias inspiran y `brand/BRAND.md` manda.** Una referencia de Pinterest aporta
   composición o técnica; nunca su paleta, su tipografía ni sus imágenes.
6. **Se revisa cada PNG con la vista antes de entregarlo:** contraste, zona segura, ortografía,
   jerarquía y que se lea en el tamaño del móvil.

## Estructura

```
brand/        BRAND.md (reglas) · tokens.json · logo/ fonts/ icons/ elements/ photo/
lib/          base.css (lienzo, zona segura, clases tipográficas) · runtime.js (slots, ajuste de texto, QA) · tokens.css (GENERADO)
templates/    <plantilla>/template.html — HTML con slots data-slot / data-slot-src / data-slot-bg
series/       sub-identidades de series de prédicas (extienden los tokens, no los reemplazan)
refs/         referencias de Pinterest traducidas (material de terceros: no redistribuir)
posts/        <AAAA-MM-DD-slug>/ data.json + assets/ → out/*.png
tools/        render.sh → render.py (Playwright 1.54, chromium-1181 en caché)
```

## Renderizar

```bash
tools/render.sh templates/<plantilla> --data posts/<post>/data.json            # los 4 formatos
tools/render.sh templates/<plantilla> --data ... --formats feed,story --debug  # con la zona segura dibujada
tools/render.sh templates/jer --data ... --tokens series/navidad-2026/tokens.json  # capa de campaña
```

Formatos: `feed` 1080×1350 · `square` 1080×1080 · `story` 1080×1920 (zona segura: 260 px arriba y
360 px abajo) · `screen` 1920×1080 (pantallas del culto, YouTube).

Para previsualizar en el navegador: `python3 -m http.server` en la raíz del repo y abrir
`/templates/<plantilla>/template.html?f=story&debug=1`. Sin `data.json` los slots quedan vacíos.

## Contrato de una plantilla

- Carga `../../lib/tokens.css`, `../../lib/base.css` y al final `../../lib/runtime.js`.
- Estructura: `.canvas` > capas de fondo + `.safe` (todo lo legible va dentro de `.safe`).
- Slots: `data-slot="x"` (texto), `data-slot-src="x"` (img), `data-slot-bg="x"` (fondo). Un slot
  sin dato se oculta.
- Un título variable lleva `data-fit data-fit-min="<px>"`, y su padre debe tener alto acotado.
- Las variaciones por formato van con `body[data-format="story"] …`.

## Fondos con IA — lo aprendido (prueba del 2026-11-23)

- `tools/gen_image.sh` → Nano Banana Pro (`gemini-3-pro-image`), unos 20 s y US$ 0,13 por imagen en 2K.
  Necesita facturación: el plan gratuito tiene cuota 0 para todos los modelos de imagen.
- **Un fondo por formato**, generado con `--ref` al primero para que sea la misma escena.
  En `data.json`: `fondo_feed`, `fondo_square`, `fondo_story`, `fondo_screen` (o `fondo` como genérico).
- **La IA no respeta proporciones exactas** («lower 45% empty»). Por eso el contraste se garantiza en
  la plantilla, no en el prompt: la foto va en una banda que se funde a color sólido justo antes del
  título (lo mide `__afterFit`). El prompt solo tiene que poner al **sujeto** en la parte de arriba,
  porque si no, el fundido se lo come.
- Texto chico de color sobre una zona clara de la foto no se lee, ni siquiera con velo: va sobre una pastilla sólida.

## Estado

Ver `README.md` para saber en qué fase va la construcción.
