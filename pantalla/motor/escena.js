/* Motor de una ESCENA de pantalla (una diapositiva viva).
 *
 * Una escena es un HTML en pantalla/escenas/<tipo>.html que se abre con
 *   ?culto=<AAAA-MM-DD-slug>&s=<id de la diapositiva>
 * y lee su contenido de cultos/<culto>/build/deck.json (lo arma `tools/pantalla.sh build`).
 *
 * Su tiempo tiene dos tramos, en UNA sola línea de tiempo GSAP en pausa (contrato HyperFrames):
 *   [0, entrada)              la entrada: el texto y los objetos llegan
 *   [entrada, entrada+ciclo)  el ciclo: movimiento lento que vuelve EXACTO al punto de partida
 * El ciclo es periódico (todo es función de p = fase 0→1, con frecuencias enteras), así que el
 * deck lo repite sin salto el tiempo que haga falta y el export a MP4 da un loop perfecto.
 *
 * Modos:  (en el deck)  el deck llama window.__escena.seek(t)
 *         (suelta)      se reproduce sola: entrada y luego ciclo infinito
 *         ?t=4.2        congelada en t (capturas) · ?t=ciclo:0.5 → entrada + 0,5·ciclo
 *         ?export=1     quieta; el exportador hace seek cuadro a cuadro
 *         ?debug=1      zona segura dibujada
 */
(function () {
  "use strict";
  const P = new URLSearchParams(location.search);
  const TAU = Math.PI * 2;
  window.__timelines = window.__timelines || {};

  // PRNG con semilla: nada de Math.random (el render tiene que ser reproducible).
  function rng(seed) {
    let s = (seed >>> 0) || 1;
    return () => ((s = (Math.imul(s, 1664525) + 1013904223) >>> 0) / 4294967296);
  }
  function hash(str) { let h = 2166136261; for (const c of str) h = Math.imul(h ^ c.charCodeAt(0), 16777619); return h >>> 0; }

  function cargarCSS(href) {
    return new Promise((ok, mal) => {
      const l = document.createElement("link");
      l.rel = "stylesheet"; l.href = href; l.onload = ok; l.onerror = () => mal(new Error("no carga " + href));
      document.head.prepend(l);
    });
  }

  function cargarJS(src) {
    return new Promise((ok, mal) => {
      const s = document.createElement("script");
      s.src = src; s.onload = ok; s.onerror = () => mal(new Error("no carga " + src + " (¿corriste tools/pantalla.sh build?)"));
      document.head.append(s);
    });
  }

  const $ = (sel, root = document) => root.querySelector(sel);
  const $$ = (sel, root = document) => [...root.querySelectorAll(sel)];

  /* ---------- armado del DOM desde la diapositiva ---------- */

  function llenarSlots(d) {
    const t = d.texto || {};
    for (const el of $$("[data-slot]")) {
      const v = t[el.dataset.slot];
      if (v == null || v === "" || (Array.isArray(v) && !v.length)) { el.style.display = "none"; continue; }
      if (Array.isArray(v)) {                         // varias líneas: una .linea por elemento
        el.innerHTML = "";
        for (const ln of v) { const s = document.createElement("span"); s.className = "linea"; s.innerHTML = `<span></span>`; s.firstChild.textContent = ln; el.append(s); }
      } else el.textContent = v;
    }
  }

  function armarFondo(d, canvas) {
    let f = $(".fondo", canvas);
    if (!f) { f = document.createElement("div"); f.className = "fondo"; f.innerHTML = '<div class="mov"></div>'; canvas.prepend(f); }
    if (d.fondo) f.querySelector(".mov").style.backgroundImage = `url("${d.fondo}")`;
    if (d.velo != null) f.style.setProperty("--velo", d.velo);
    return f;
  }

  function armarObjetos(d, canvas, u) {
    const capas = { atras: $(".capa.atras", canvas), frente: $(".capa.frente", canvas) };
    for (const k of Object.keys(capas)) if (!capas[k]) {
      capas[k] = document.createElement("div"); capas[k].className = "capa " + k; canvas.append(capas[k]);
    }
    const W = canvas.clientWidth, H = canvas.clientHeight;
    return (d.objetos || []).map((o, i) => {
      const el = document.createElement("div");
      el.className = `obj sombra-${o.sombra || "flotante"} ${o.mov || "ninguno"}`;
      Object.assign(el.style, { left: o.x + "%", top: o.y + "%", width: (o.w / 100) * W + "px", zIndex: o.z || "" });
      const filtros = [];
      const a = o.ajuste || {};
      if (a.brillo != null) filtros.push(`brightness(${a.brillo})`);
      if (a.contraste != null) filtros.push(`contrast(${a.contraste})`);
      if (a.saturacion != null) filtros.push(`saturate(${a.saturacion})`);
      if (a.calidez) filtros.push(`sepia(${a.calidez})`);
      if (o.blur) filtros.push(`blur(${o.blur * u}px)`);
      if (filtros.length) el.style.setProperty("--f-obj", filtros.join(" "));
      el.innerHTML = `<div class="mov"><img src="${o.src}" alt="">${o.sombra === "apoyo" ? '<i class="contacto"></i>' : ""}</div>`;
      const img = el.querySelector("img");
      if (o.flip) img.style.transform = "scaleX(-1)";
      if (o.luz) {                                    // resplandor (vela, farol): posición en % del objeto
        const l = document.createElement("i"); l.className = "luz";
        const r = (o.luz.r || 40) / 100 * (o.w / 100) * W;
        Object.assign(l.style, { width: r * 2 + "px", height: r * 2 + "px", left: `calc(${o.luz.x}% - ${r}px)`, top: `calc(${o.luz.y}% - ${r}px)` });
        el.querySelector(".mov").append(l);
      }
      (capas[o.capa] || capas.atras).append(el);
      gsap.set(el, { xPercent: -50, yPercent: -50, rotation: o.rot || 0 });
      return { el, mov: el.querySelector(".mov"), luz: el.querySelector(".luz"), o, i,
               prof: o.prof ?? (o.capa === "frente" ? 1 : 0.55), fase: rng(hash((o.src || "") + i))() * TAU };
    });
  }

  function armarParticulas(d, canvas, u) {
    const n = d.particulas ?? 0;
    if (!n) return [];
    const box = document.createElement("div"); box.className = "particulas"; canvas.append(box);
    const r = rng(hash((d.id || "") + "particulas"));
    const W = canvas.clientWidth, H = canvas.clientHeight;
    return Array.from({ length: n }, () => {
      const i = document.createElement("i");
      const s = (0.25 + r() * 0.9) * u;
      Object.assign(i.style, { width: s * 3 + "px", height: s * 3 + "px" });
      box.append(i);
      return { el: i, x0: r() * W, y0: r() * H, k: r() < 0.6 ? 1 : 2, amp: (0.5 + r() * 2) * u,
               fase: r() * TAU, a: 0.25 + r() * 0.5, W, H };
    });
  }

  /* ---------- el ciclo: todo es función de p ∈ [0,1) ---------- */

  function aplicarCiclo(p, E) {
    const u = E.u, m = E.d.movimiento ?? 1;               // movimiento: 0 quieto · 1 normal · 0.5 oración
    const fx = Math.sin(TAU * p), fy = Math.sin(TAU * 2 * p);
    if (E.fondoMov) {
      const s = 1 + 0.02 * m * (1 - Math.cos(TAU * p)) / 2;
      E.fondoMov.style.transform = `translate(${1.8 * u * m * fx}px, ${1.1 * u * m * fy}px) scale(${s})`;
    }
    for (const ob of E.objetos) {
      const px = -ob.prof * 1.4 * u * m * fx;            // paralaje: los de adelante se mueven más
      let y = 0, rot = 0;
      if (ob.el.classList.contains("cuelga")) rot = 2.4 * m * Math.sin(TAU * 2 * p + ob.fase);
      else if (ob.el.classList.contains("flota")) { y = 1.3 * u * m * Math.sin(TAU * p + ob.fase); rot = 1.2 * m * Math.sin(TAU * 2 * p + ob.fase); }
      ob.mov.style.transform = `translate(${px}px, ${y}px) rotate(${rot}deg)`;
      if (ob.luz) {
        const f = 0.82 + 0.09 * Math.sin(TAU * 19 * p + ob.fase) + 0.06 * Math.sin(TAU * 31 * p + 1.3) + 0.03 * Math.sin(TAU * 53 * p + 2.1);
        ob.luz.style.opacity = f.toFixed(3);
        ob.luz.style.transform = `scale(${1 + 0.035 * Math.sin(TAU * 23 * p + ob.fase)})`;
      }
    }
    for (const q of E.particulas) {
      const yn = (((q.y0 / q.H) - q.k * p * (m || 0)) % 1 + 1) % 1;   // suben y reaparecen abajo (periódico)
      const borde = Math.min(1, yn / 0.15, (1 - yn) / 0.15);
      const tw = 0.7 + 0.3 * Math.sin(TAU * 3 * p + q.fase);
      q.el.style.transform = `translate(${q.x0 + q.amp * Math.sin(TAU * q.k * p + q.fase)}px, ${yn * q.H}px)`;
      q.el.style.opacity = (q.a * borde * tw).toFixed(3);
    }
    if (E.alCiclo) E.alCiclo(p);
  }

  /* ---------- ayudas para las entradas de cada escena ---------- */

  const ayudas = {
    // Revela cada .linea (máscara) desde abajo. Devuelve el final.
    lineas(tl, sel, at, o = {}) {
      const spans = $$(`${sel} .linea > span`);
      tl.fromTo(spans, { yPercent: 105 }, { yPercent: 0, duration: o.dur ?? 1.2, ease: o.ease ?? "power3.out", stagger: o.stagger ?? 0.14 }, at);
      return at + (o.dur ?? 1.2) + (spans.length - 1) * (o.stagger ?? 0.14);
    },
    // Envuelve un título simple en una .linea para poder revelarlo.
    envolver(sel) {
      for (const el of $$(sel)) if (!el.querySelector(".linea")) { const t = el.textContent; el.innerHTML = '<span class="linea"><span></span></span>'; el.querySelector("span span").textContent = t; }
    },
    // Palabra por palabra (versículos): cada palabra en un span.
    palabras(sel) {
      const out = [];
      for (const el of $$(sel)) {
        const words = el.textContent.split(/(\s+)/);
        el.textContent = "";
        for (const w of words) {
          if (/^\s+$/.test(w)) { el.append(document.createTextNode(" ")); continue; }
          const s = document.createElement("span"); s.className = "palabra"; s.textContent = w; el.append(s); out.push(s);
        }
      }
      return out;
    },
    // Caligráfica: se «escribe» de izquierda a derecha (clip-path con holgura para los rasgos de Ballet).
    escribir(tl, sel, at, dur = 1.6) {
      tl.fromTo(sel, { clipPath: "inset(-60% 130% -60% -30%)" }, { clipPath: "inset(-60% -30% -60% -30%)", duration: dur, ease: "power1.inOut" }, at);
      return at + dur;
    },
    aparecer(tl, sel, at, o = {}) {
      tl.fromTo(sel, { opacity: 0, y: (o.y ?? 2) * this.u }, { opacity: 1, y: 0, duration: o.dur ?? 1, ease: "power2.out", stagger: o.stagger ?? 0 }, at);
      return at + (o.dur ?? 1);
    },
    entrarFondo(tl, at = 0) {
      tl.fromTo(this.fondo, { opacity: 0, scale: 1.08 }, { opacity: 1, scale: 1, duration: 2.6, ease: "power2.out" }, at);
      if (this.particulas.length) tl.fromTo(".particulas", { opacity: 0 }, { opacity: 1, duration: 2.5 }, at + 0.6);
    },
    // Entrada de los objetos según su física: lo que cuelga baja y se asienta, lo apoyado sube, lo que flota aparece.
    entrarObjetos(tl, at = 0.3, stagger = 0.22) {
      const u = this.u;
      this.objetos.forEach((ob, i) => {
        const t = at + i * stagger, c = ob.el.classList;
        if (c.contains("cuelga")) tl.fromTo(ob.el, { y: -28 * u, opacity: 0 }, { y: 0, opacity: 1, duration: 2.2, ease: "back.out(1.1)" }, t);
        else if (c.contains("base")) tl.fromTo(ob.el, { y: 10 * u, opacity: 0 }, { y: 0, opacity: 1, duration: 1.8, ease: "power3.out" }, t);
        else tl.fromTo(ob.el, { y: 5 * u, scale: 0.94, opacity: 0 }, { y: 0, scale: 1, opacity: 1, duration: 1.8, ease: "power2.out" }, t);
      });
    },
    logo(tl, at = 0) { return this.aparecer(tl, ".jer", at, { y: 0, dur: 1.4 }); },
  };

  /* ---------- arranque ---------- */

  async function iniciar(def) {
    const culto = P.get("culto"), sid = P.get("s");
    if (!culto) throw new Error("falta ?culto=");
    // Rutas RELATIVAS y el deck como <script>: así funciona servido por HTTP y abierto como archivo
    // (file://) en la laptop de la iglesia, sin servidor.
    await cargarJS(`../../cultos/${culto}/build/deck.js`);
    const deck = window.__DECK;
    const d = deck.slides.find(s => s.id === sid) || deck.slides[0];
    await cargarCSS(`../../cultos/${culto}/build/tokens.css?v=${deck.build}`);
    document.body.dataset.campana = deck.campana || "jer";
    document.body.dataset.format = "screen";
    if (P.get("debug")) document.body.classList.add("debug");

    const canvas = $(".canvas");
    const u = Math.min(canvas.clientWidth, canvas.clientHeight) / 100;
    llenarSlots(d);
    const fondo = armarFondo(d, canvas);
    const E = Object.assign(Object.create(ayudas), {
      d, deck, canvas, u, fondo, fondoMov: fondo.querySelector(".mov"),
      objetos: armarObjetos(d, canvas, u), particulas: armarParticulas(d, canvas, u),
    });
    if (def.armar) def.armar(d, E);

    // Fuentes e imágenes listas ANTES de medir o animar (si no, la primera vista salta).
    await document.fonts.ready;
    await Promise.all([...document.fonts].filter(f => f.status !== "loaded").map(f => f.load().catch(() => {})));
    await Promise.all($$("img").map(i => i.decode().catch(() => {})));
    if (d.fondo) await new Promise(ok => { const im = new Image(); im.onload = im.onerror = ok; im.src = d.fondo; });

    // animar() puede devolver cuánto dura su entrada (p. ej. un versículo: lo que dura la lectura).
    const tl = gsap.timeline({ paused: true });
    const r = def.animar(tl, E);
    const entrada = d.entrada ?? (typeof r === "number" ? r : null) ?? def.entrada ?? 3;
    const ciclo = d.ciclo ?? def.ciclo ?? 24;
    const prox = { p: 0 };
    tl.fromTo(prox, { p: 0 }, { p: 1, duration: ciclo, ease: "none", onUpdate: () => aplicarCiclo(prox.p % 1, E) }, entrada);
    aplicarCiclo(0, E);

    const id = "escena-" + d.id;
    const root = $("[data-composition-id]") || canvas;
    root.dataset.compositionId = id;
    root.dataset.duration = String(entrada + ciclo);
    window.__timelines[id] = tl;

    // t → tiempo de la línea: después de la entrada, el ciclo se repite para siempre.
    const enLinea = t => (t < entrada ? t : entrada + ((t - entrada) % ciclo));
    window.__escena = { id, tl, entrada, ciclo, d, listo: true, seek(t) { tl.seek(enLinea(t), false); } };
    document.documentElement.dataset.listo = "1";
    // El deck habla con la escena por postMessage (funciona también entre archivos file://).
    if (window.parent !== window) {
      window.addEventListener("message", e => { const m = e.data || {}; if (m.cmd === "seek") window.__escena.seek(m.t); });
      window.parent.postMessage({ escena: sid, listo: true, entrada, ciclo }, "*");
    }

    const T = P.get("t");
    if (P.get("export")) { tl.seek(0, false); return; }
    if (T != null) { tl.seek(T === "fin" ? entrada : T.startsWith("ciclo:") ? entrada + parseFloat(T.slice(6)) * ciclo : parseFloat(T), false); return; }
    if (window.parent === window) {                     // suelta: se reproduce sola
      const t0 = performance.now();
      const tick = () => { window.__escena.seek((performance.now() - t0) / 1000); requestAnimationFrame(tick); };
      requestAnimationFrame(tick);
    } else tl.seek(0, false);
  }

  window.Escena = {
    iniciar(def) {
      iniciar(def).catch(e => {
        console.error(e);
        document.documentElement.dataset.error = e.message;
        if (window.parent !== window) window.parent.postMessage({ escena: P.get("s"), error: e.message }, "*");
      });
    },
  };
})();
