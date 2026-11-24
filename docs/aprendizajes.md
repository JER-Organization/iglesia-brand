# Aprendizajes

Lo que se descubrió probando; cada regla nueva que salga de aquí sube a `BRAND.md` o a la skill.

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
