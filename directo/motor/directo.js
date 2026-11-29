/* Motor de las GRÁFICAS DE TRANSMISIÓN (/jer-directo).
 *
 *   directo/grafica.html?kit=<kit>&p=<id de la pieza>        una pieza del kit (lo que exporta tools/directo.sh)
 *   directo/grafica.html?kit=<kit>&pieza=claqueta&nombre=…&cargo=…   pieza ad hoc (fuente de navegador en OBS)
 *
 * Lee directo/kits/<kit>/build/datos.js (window.__DIRECTO) y tokens.css, que arma `tools/directo.sh build`.
 * Rutas relativas y datos como <script>: funciona servido por HTTP, abierto como archivo y como fuente de
 * navegador de OBS («Archivo local»).
 *
 * Tiempo: UNA línea GSAP en pausa (mismo contrato que la pantalla y HyperFrames). Determinista: nada de
 * Math.random ni Date.now en lo que se renderiza.
 *   overlay   [0, entra) entra · [entra, sale) quieto · [sale, dur) sale
 *   full      [0, entra) entra · después un ciclo lento que vuelve exacto al inicio (loop sin salto)
 * Modos:
 *   (en vivo)    overlay: entra y se queda (?salida=8 → sale a los 8 s) · full: entra y cicla para siempre
 *   ?export=1    quieta en 0; el exportador hace seek cuadro a cuadro
 *   ?t=4         congelada en t · ?t=fin → al terminar de entrar
 */
(function () {
  "use strict";
  const P = new URLSearchParams(location.search);
  const TAU = Math.PI * 2;
  const $ = (s, r = document) => r.querySelector(s);
  window.__timelines = window.__timelines || {};

  function rng(seed) { let s = (seed >>> 0) || 1; return () => ((s = (Math.imul(s, 1664525) + 1013904223) >>> 0) / 4294967296); }
  function hash(str) { let h = 2166136261; for (const c of str) h = Math.imul(h ^ c.charCodeAt(0), 16777619); return h >>> 0; }
  const cargar = (tag, attrs) => new Promise((ok, mal) => {
    const el = Object.assign(document.createElement(tag), attrs);
    el.onload = ok; el.onerror = () => mal(new Error(`no carga ${attrs.src || attrs.href} (¿corriste tools/directo.sh build?)`));
    (tag === "link" ? document.head.prepend(el) : document.head.append(el));
  });
  const h = (tag, cls, html) => { const e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; return e; };

  /* Texto con marcas de datos faltantes:
     «[POR CONFIRMAR: x]» → x con recuadro punteado (solo en maqueta: el build final se niega a armarlo)
     «[EJEMPLO] x»        → x (el build final también se niega) */
  function texto(el, v) {
    el.textContent = "";
    if (v == null) return el;
    const re = /\[POR CONFIRMAR:?\s*([^\]]*)\]/gi;
    let last = 0, m;
    const s = String(v).replace(/\[EJEMPLO\]\s*/gi, "");
    while ((m = re.exec(s))) {
      el.append(s.slice(last, m.index));
      el.append(h("span", "falta")); el.lastChild.textContent = m[1] || "por confirmar";
      last = re.lastIndex;
    }
    el.append(s.slice(last));
    return el;
  }
  const linea = (cls, v) => { const e = h("div", cls); const l = h("span", "linea"); const i = h("span"); texto(i, v); l.append(i); e.append(l); return e; };

  const ICONOS = {
    instagram: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4.2"/><circle cx="17.4" cy="6.6" r="1" fill="currentColor" stroke="none"/></svg>',
    facebook: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="9.5"/><path d="M15 7.5h-1.6a2.4 2.4 0 0 0-2.4 2.4V21.5M8.8 13h5.6"/></svg>',
    youtube: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="2" y="5" width="20" height="14" rx="4.5"/><path d="M10 9.2v5.6l4.8-2.8z" fill="currentColor" stroke="none"/></svg>',
    whatsapp: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3.5 20.5l1.4-4.2A8.6 8.6 0 1 1 8 19.3z"/><path d="M9 8.6c0 3.4 2.9 6.3 6.3 6.3l1-1.6-2-1-1 .8a4.6 4.6 0 0 1-2.5-2.5l.8-1-1-2z" fill="currentColor" stroke="none"/></svg>',
    tiktok: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M14 3v11.5a3.8 3.8 0 1 1-3.8-3.8M14 3c.4 2.6 2.4 4.6 5 4.8"/></svg>',
    web: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="9.5"/><path d="M2.5 12h19M12 2.5c2.6 2.8 3.8 6 3.8 9.5S14.6 18.7 12 21.5M12 2.5C9.4 5.3 8.2 8.5 8.2 12s1.2 6.7 3.8 9.5"/></svg>',
  };
  function redes(lista, cls = "fila") {
    const f = h("div", cls);
    for (const r of lista || []) {
      const e = h("div", "red", ICONOS[r.red] || ICONOS.web);
      e.append(texto(h("span", "dato-red"), r.usuario));
      f.append(e);
    }
    return f;
  }
  function qr(src) { const q = h("div", "qr" + (src ? "" : " vacio"), src ? null : "QR"); if (src) q.style.backgroundImage = `url("${src}")`; return q; }

  /* ---------- overlays: una caja (panel + texto) en el tercio inferior ---------- */

  function caja(D, contenido) {
    const l3 = h("div", "l3"), c = h("div", "caja"), panel = h("div", "panel"), tx = h("div", "txt");
    const tex = h("div", "tex");
    if (D.textura) tex.style.backgroundImage = `url("${D.textura}")`;
    panel.append(tex);
    c.append(panel);
    if (D.estilo === "jer") c.append(h("i", "barra"));
    if (D.estilo === "navidad") { c.append(h("i", "filete")); c.append(h("i", "filete b")); }
    for (const e of contenido) if (e) tx.append(e);
    c.append(tx);
    l3.append(c);
    return { l3, c, panel, tx };
  }

  function adorno(D, c, u) {
    if (!D.adorno) return null;
    const a = h("div", "adorno");
    const w = (D.adorno.w || 7) * u;
    Object.assign(a.style, { width: w + "px", right: -w * 0.42 + "px", top: (D.adorno.top ?? -0.35) * w + "px" });
    a.innerHTML = `<img src="${D.adorno.src}" alt="">`;
    c.append(a);
    c.classList.add("con-adorno");                     // el objeto cuelga fuera del texto, nunca encima
    return a;
  }

  // Entrada y salida comunes de un overlay. El panel se despliega, el texto sube desde su máscara.
  function animarOverlay(tl, E, dur) {
    const { panel, tx, c } = E;
    const lineas = [...tx.querySelectorAll(".linea > span")];
    const resto = [...tx.querySelectorAll(".slot, .qr")].filter(x => !x.querySelector(".linea"));
    const extra = [...c.querySelectorAll(".barra, .filete")];
    tl.fromTo(panel, { scaleX: 0 }, { scaleX: 1, duration: 0.7, ease: "power3.out" }, 0);
    if (extra.length) tl.fromTo(extra, { scaleY: 0, scaleX: 0, opacity: 0 }, { scaleY: 1, scaleX: 1, opacity: 1, duration: 0.6, ease: "power2.out", stagger: 0.08 }, 0.2);
    if (lineas.length) tl.fromTo(lineas, { yPercent: 110 }, { yPercent: 0, duration: 0.75, ease: "power3.out", stagger: 0.1 }, 0.3);
    if (resto.length) tl.fromTo(resto, { opacity: 0, x: -1.5 * E.u }, { opacity: 1, x: 0, duration: 0.6, ease: "power2.out", stagger: 0.1 }, 0.5);
    let entra = 1.25;
    if (E.adorno) {
      tl.fromTo(E.adorno, { opacity: 0, y: -4 * E.u, rotation: -14 }, { opacity: 1, y: 0, rotation: 0, duration: 1.1, ease: "back.out(1.4)" }, 0.55);
      const n = Math.max(1, Math.floor((dur - 2.6) / 2.4));          // vaivén: entero de medios ciclos → sin salto
      tl.to(E.adorno, { rotation: 3.5, duration: 1.2, ease: "sine.inOut", yoyo: true, repeat: n * 2 - 1 }, 1.4);
      entra = 1.65;
    }
    const sale = dur - 0.8;
    tl.to([...tx.children, ...extra, E.adorno].filter(Boolean), { opacity: 0, duration: 0.35, ease: "power1.in" }, sale);
    tl.to(panel, { scaleX: 0, transformOrigin: "100% 50%", duration: 0.5, ease: "power3.in" }, sale + 0.2);
    tl.set({}, {}, dur);
    return { entra, sale };
  }

  const persona = (D, slug) => (D.personas || {})[slug] || null;

  const PIEZAS = {
    claqueta(D, d, t) {
      const p = persona(D, t.persona) || {};
      return { tipo: "overlay", dur: d.dur || 8, partes: [
        linea("nombre slot", t.nombre ?? p.nombre),
        texto(h("div", "cargo dato slot"), t.cargo ?? p.cargo),
      ] };
    },
    tema(D, d, t) {
      const p = persona(D, t.predicador) || {};
      const pie = t.pie ?? [p.nombre, p.cargo].filter(Boolean).join(" · ");
      return { tipo: "overlay", dur: d.dur || 10, partes: [
        t.etiqueta ? texto(h("div", "sup dato slot"), t.etiqueta) : null,
        linea("tit slot", t.titulo),
        pie ? texto(h("div", "pie dato slot"), pie) : null,
      ] };
    },
    cita(D, d, t) {
      return { tipo: "overlay", dur: d.dur || 12, partes: [
        texto(h("div", "cita-t slot lectura"), t.texto),
        texto(h("div", "ref dato slot"), t.ref),
      ] };
    },
    redes(D, d, t) {
      return { tipo: "overlay", dur: d.dur || 8, partes: [
        t.etiqueta ? texto(h("div", "sup dato slot"), t.etiqueta) : null,
        redes(t.redes || D.iglesia.redes),
      ] };
    },
    oracion(D, d, t) {
      const w = D.iglesia.whatsapp || {};
      const cuerpo = h("div");
      cuerpo.append(texto(h("div", "sup dato slot"), t.etiqueta || "Oramos por ti"));
      cuerpo.append(linea("tit slot", t.titulo || "Escríbenos"));
      const r = redes([{ red: "whatsapp", usuario: t.dato ?? w.numero }]); r.classList.add("slot"); r.style.marginTop = `calc(var(--u) * 1.4)`;
      cuerpo.append(r);
      const fila = h("div", "con-qr"); fila.append(cuerpo);
      if (t.qr !== false) fila.append(qr(w.qr));
      return { tipo: "overlay", dur: d.dur || 12, partes: [fila] };
    },
    mosca(D, d) { return { tipo: "mosca", dur: d.dur || 3 }; },

    /* ---------- pantalla completa ---------- */
    inicio(D, d, t) {
      return { tipo: "full", partes: {
        sup: t.etiqueta ?? "Transmisión en vivo", tit: t.titulo ?? ["En breve", "comenzamos"],
        script: t.script, pie: t.pie ?? (D.iglesia.lema), reloj: t.cuenta ?? d.cuenta ?? P.get("cuenta") } };
    },
    pausa(D, d, t) {
      return { tipo: "full", partes: { sup: t.etiqueta ?? "Estamos en vivo", tit: t.titulo ?? ["Volvemos", "en un momento"], script: t.script, pie: t.pie } };
    },
    ofrenda(D, d, t) {
      const o = D.iglesia.ofrenda || {};
      return { tipo: "full", partes: { sup: t.etiqueta ?? "Dar también es adorar", tit: t.titulo ?? ["Ofrendas", "y diezmos"],
        lineas: t.lineas ?? o.lineas, qr: o.qr, qrDato: t.qr_dato ?? o.qr_dato ?? "Escanea para dar" } };
    },
    fin(D, d, t) {
      return { tipo: "full", partes: { sup: t.etiqueta ?? "Gracias por acompañarnos", tit: t.titulo ?? ["Nos vemos", "el domingo"],
        script: t.script, pie: t.pie ?? (D.iglesia.culto || {}).proximo, redes: D.iglesia.redes } };
    },
    miniatura(D, d, t) {
      const p = persona(D, t.predicador) || {};
      return { tipo: "full", miniatura: true, partes: { sup: t.etiqueta, tit: t.titulo, pie: t.pie ?? p.nombre } };
    },
  };

  /* ---------- pantalla completa: fondo, partículas, objetos, ciclo ---------- */

  function armarFull(D, d, x, canvas, u) {
    document.body.classList.add("full-bg");
    canvas.classList.add("full", "grano");
    if (x.miniatura) canvas.classList.add("miniatura");
    const fondo = h("div", "fondo", '<div class="mov"></div>');
    const conf = Object.assign({}, D.full || {}, d.full || {});
    if (D.estilo !== "jer" && D.textura) fondo.querySelector(".mov").style.backgroundImage = `url("${D.textura}")`;
    fondo.style.setProperty("--velo", conf.velo ?? 0.4);
    canvas.append(fondo);
    const W = canvas.clientWidth, H = canvas.clientHeight;
    const r = rng(hash(d.id + "p")), parts = [];
    const box = h("div", "particulas"); canvas.append(box);
    for (let i = 0; i < (conf.particulas ?? (D.estilo === "jer" ? 14 : 26)); i++) {
      const e = h("i"); const s = (0.25 + r() * 0.9) * u; Object.assign(e.style, { width: s * 3 + "px", height: s * 3 + "px" });
      box.append(e); parts.push({ el: e, x0: r() * W, y0: r() * H, k: r() < 0.6 ? 1 : 2, amp: (0.5 + r() * 2) * u, fase: r() * TAU, a: 0.25 + r() * 0.5, H });
    }
    const capas = { atras: h("div", "capa atras"), frente: h("div", "capa frente") };
    canvas.append(capas.atras, capas.frente);
    // con QR o datos (ofrenda), nada en la capa de adelante: el objeto no tapa lo que hay que leer
    const lista = (conf.objetos || []).filter(o => !(("qr" in x.partes || x.partes.lineas) && o.capa === "frente"));
    const objs = lista.map((o, i) => {
      const e = h("div", `obj ${o.mov || "ninguno"}`, `<div class="mov"><img src="${o.src}" alt=""></div>`);
      Object.assign(e.style, { left: o.x + "%", top: o.y + "%", width: (o.w / 100) * W + "px" });
      (capas[o.capa] || capas.atras).append(e);
      gsap.set(e, { xPercent: -50, yPercent: -50, rotation: o.rot || 0 });
      return { el: e, mov: e.querySelector(".mov"), o, prof: o.capa === "frente" ? 1 : 0.55, fase: rng(hash(o.src + i))() * TAU };
    });
    if (D.estilo === "jer" && !("qr" in x.partes)) canvas.append(h("i", "banda"));

    const safe = h("div", "safe");
    const p = x.partes;
    const el = {};
    if (p.sup) safe.append(el.sup = texto(h("p", "f-sup dato slot"), p.sup));
    el.tit = h("h1", "f-tit slot");
    for (const ln of [].concat(p.tit || [])) { const l = h("span", "linea"); l.append(texto(h("span"), ln)); el.tit.append(l); }
    safe.append(el.tit);
    if (p.script) safe.append(el.script = texto(h("p", "f-script slot"), p.script));
    if (p.reloj) { el.reloj = h("p", "reloj slot"); safe.append(el.reloj); }
    if (p.lineas) { el.lineas = h("div", "f-lineas dato slot"); for (const ln of p.lineas) el.lineas.append(texto(h("div"), ln)); safe.append(el.lineas); }
    if (p.pie) safe.append(el.pie = texto(h("p", "f-pie dato slot"), p.pie));
    if (p.redes) { el.redes = redes(p.redes, "fila f-redes slot"); safe.append(el.redes); }
    if ("qr" in p) { const b = h("div", "f-qr"); b.append(qr(p.qr)); b.append(texto(h("div", "dato"), p.qrDato)); safe.append(el.qr = b); }
    const logo = h("div", "jer logo-full"); safe.append(logo);
    canvas.append(safe, h("div", "vineta"));
    return { fondo, fondoMov: fondo.querySelector(".mov"), parts, objs, el, logo, reloj: p.reloj ? parseFloat(p.reloj) * 60 : 0 };
  }

  function cicloFull(p, F, u) {
    const fx = Math.sin(TAU * p), fy = Math.sin(TAU * 2 * p);
    F.fondoMov.style.transform = `translate(${1.8 * u * fx}px, ${1.1 * u * fy}px) scale(${1 + 0.01 * (1 - Math.cos(TAU * p))})`;
    for (const ob of F.objs) {
      const px = -ob.prof * 1.4 * u * fx;
      let y = 0, rot = 0;
      if (ob.el.classList.contains("cuelga")) rot = 2.4 * Math.sin(TAU * 2 * p + ob.fase);
      else if (ob.el.classList.contains("flota")) { y = 1.3 * u * Math.sin(TAU * p + ob.fase); rot = 1.2 * Math.sin(TAU * 2 * p + ob.fase); }
      ob.mov.style.transform = `translate(${px}px, ${y}px) rotate(${rot}deg)`;
    }
    for (const q of F.parts) {
      const yn = (((q.y0 / q.H) - q.k * p) % 1 + 1) % 1, borde = Math.min(1, yn / 0.15, (1 - yn) / 0.15);
      q.el.style.transform = `translate(${q.x0 + q.amp * Math.sin(TAU * q.k * p + q.fase)}px, ${yn * q.H}px)`;
      q.el.style.opacity = (q.a * borde * (0.7 + 0.3 * Math.sin(TAU * 3 * p + q.fase))).toFixed(3);
    }
  }

  function animarFull(tl, F, u) {
    tl.fromTo(F.fondo, { opacity: 0, scale: 1.06 }, { opacity: 1, scale: 1, duration: 2.2, ease: "power2.out" }, 0);
    tl.fromTo(".particulas", { opacity: 0 }, { opacity: 1, duration: 2 }, 0.5);
    F.objs.forEach((ob, i) => {
      const c = ob.el.classList, t = 0.3 + i * 0.22;
      if (c.contains("cuelga")) tl.fromTo(ob.el, { y: -28 * u, opacity: 0 }, { y: 0, opacity: 1, duration: 2.2, ease: "back.out(1.1)" }, t);
      else tl.fromTo(ob.el, { y: 8 * u, opacity: 0 }, { y: 0, opacity: 1, duration: 1.8, ease: "power3.out" }, t);
    });
    const e = F.el;
    if (e.sup) tl.fromTo(e.sup, { opacity: 0, y: u }, { opacity: 1, y: 0, duration: 1 }, 0.7);
    tl.fromTo(e.tit.querySelectorAll(".linea > span"), { yPercent: 105 }, { yPercent: 0, duration: 1.2, ease: "power3.out", stagger: 0.14 }, 0.9);
    if (e.script) tl.fromTo(e.script, { clipPath: "inset(-60% 130% -60% -30%)" }, { clipPath: "inset(-60% -30% -60% -30%)", duration: 1.6, ease: "power1.inOut" }, 1.8);
    const resto = [e.reloj, e.lineas, e.pie, e.redes, e.qr].filter(Boolean);
    if (resto.length) tl.fromTo(resto, { opacity: 0, y: 1.5 * u }, { opacity: 1, y: 0, duration: 1, ease: "power2.out", stagger: 0.18 }, 2.2);
    tl.fromTo(F.logo, { opacity: 0 }, { opacity: 0.9, duration: 1.4 }, 2.6);
    return 3.8;
  }
  function reloj(F, t) {
    if (!F || !F.el.reloj) return;
    const s = Math.max(0, Math.ceil(F.reloj - Math.max(0, t - F.entra)));   // cuenta desde que terminó de entrar
    F.el.reloj.textContent = `${String(Math.floor(s / 60)).padStart(2, "0")}:${String(s % 60).padStart(2, "0")}`;
  }

  /* ---------- QA: tamaños en u, desbordes, zona segura ---------- */
  function qa(u) {
    const cv = $(".canvas").getBoundingClientRect(), m = parseFloat(getComputedStyle($(".canvas")).getPropertyValue("--m")) || 0;
    const out = [];
    for (const el of document.querySelectorAll(".slot")) {
      if (!el.textContent.trim()) continue;
      const r = el.getBoundingClientRect();
      const hojas = [el, ...el.querySelectorAll("*")].filter(n => [...n.childNodes].some(c => c.nodeType === 3 && c.textContent.trim()));
      const fs = Math.min(...hojas.map(n => parseFloat(getComputedStyle(n).fontSize)));
      const p = [];
      if (fs / u < 2.05) p.push(`texto chico: ${(fs / u).toFixed(1)}u`);
      if (r.left < m * 0.66 - 1 || r.right > cv.width - m * 0.66 + 1 || r.top < m * 0.66 - 1 || r.bottom > cv.height - m * 0.66 + 1) p.push("fuera de la zona segura");
      if (el.scrollWidth > el.clientWidth + 2 && getComputedStyle(el).overflow !== "visible") p.push("DESBORDA");
      if (el.classList.contains("lectura")) { const n = el.textContent.trim().split(/\s+/).length; if (n > 22) p.push(`${n} palabras: en transmisión una cita va hasta 22`); }
      out.push({ slot: el.className.split(" ")[0], u: +(fs / u).toFixed(1), problemas: p });
    }
    return out;
  }

  /* ---------- arranque ---------- */
  async function iniciar() {
    const kit = P.get("kit");
    if (!kit) throw new Error("falta ?kit=<kit> (directo/kits/<kit>/)");
    await cargar("script", { src: `kits/${kit}/build/datos.js` });
    const D = window.__DIRECTO;
    await cargar("link", { rel: "stylesheet", href: `kits/${kit}/build/tokens.css?v=${D.build}` });
    document.body.dataset.estilo = D.estilo;
    document.body.dataset.campana = D.campana;

    // la pieza: del kit (?p=id) o ad hoc (?pieza=tipo&nombre=…); los parámetros de la URL pisan el texto
    const base = D.piezas.find(x => x.id === P.get("p")) || { id: P.get("pieza") || "claqueta", pieza: P.get("pieza") || "claqueta", texto: {} };
    const d = JSON.parse(JSON.stringify(base));
    for (const [k, v] of P) if (!["kit", "p", "pieza", "export", "t", "salida", "debug"].includes(k)) d.texto[k] = v;
    const fab = PIEZAS[d.pieza];
    if (!fab) throw new Error(`pieza desconocida: ${d.pieza}`);
    const canvas = $(".canvas");
    if (d.pieza === "miniatura") { canvas.style.setProperty("--w", "1280px"); canvas.style.setProperty("--h", "720px"); }
    const u = Math.min(canvas.clientWidth, canvas.clientHeight) / 100;
    const x = fab(D, d, d.texto || {});
    if (P.get("debug")) document.body.classList.add("debug");

    const tl = gsap.timeline({ paused: true });
    let F = null, entra = 0, sale = 0, dur = 0, ciclo = 0;
    if (x.tipo === "overlay") {
      const E = caja(D, x.partes);
      canvas.append(E.l3);
      E.u = u;
      E.adorno = adorno(D, E.c, u);
      await esperar();
      ({ entra, sale } = animarOverlay(tl, E, x.dur));
      dur = x.dur;
    } else if (x.tipo === "mosca") {
      const m = h("div", "jer mosca"); canvas.append(m);
      await esperar();
      tl.fromTo(m, { opacity: 0 }, { opacity: 0.9, duration: 0.8 }, 0); tl.set({}, {}, x.dur);
      entra = 0.8; sale = dur = x.dur;
    } else {
      F = armarFull(D, d, x, canvas, u);
      await esperar();
      ajustar($(".safe"), F.el.tit);
      entra = F.entra = animarFull(tl, F, u);
      ciclo = d.ciclo || 20;
      const prox = { p: 0 };
      tl.fromTo(prox, { p: 0 }, { p: 1, duration: ciclo, ease: "none", onUpdate: () => cicloFull(prox.p % 1, F, u) }, entra);
      cicloFull(0, F, u);
      dur = entra + ciclo; sale = dur;
    }
    const enLinea = t => (x.tipo === "full" && t > entra ? entra + ((t - entra) % ciclo) : Math.min(t, dur));
    const id = "directo-" + d.id;
    canvas.dataset.compositionId = id; canvas.dataset.duration = String(dur);
    window.__timelines[id] = tl;
    window.__grafica = { id, tipo: x.tipo, tl, entra, sale, dur, ciclo, d,
      seek(t) { reloj(F, t); tl.seek(enLinea(t), false); }, qa: () => qa(u) };
    document.documentElement.dataset.listo = "1";

    const T = P.get("t");
    if (P.get("export")) { window.__grafica.seek(0); return; }
    if (T != null) { window.__grafica.seek(T === "fin" ? entra : parseFloat(T)); return; }
    // en vivo (OBS, navegador): entra y se queda; ?salida=N la saca a los N s
    const t0 = performance.now(), salida = parseFloat(P.get("salida") || "0");
    const tick = () => {
      let t = (performance.now() - t0) / 1000;
      if (x.tipo !== "full") t = salida ? (t < salida ? Math.min(t, entra) : sale + (t - salida)) : Math.min(t, entra);
      window.__grafica.seek(t);
      requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  }

  // El título se achica (de a 4 %) hasta que todo el contenido cabe en la zona segura. Nunca bajo el 55 %.
  function ajustar(safe, tit) {
    const fs0 = parseFloat(getComputedStyle(tit).fontSize);
    for (let k = 1; k > 0.55 && safe.scrollHeight > safe.clientHeight + 1; k -= 0.04) tit.style.fontSize = fs0 * k + "px";
  }

  async function esperar() {
    await document.fonts.ready;
    await Promise.all([...document.fonts].filter(f => f.status !== "loaded").map(f => f.load().catch(() => {})));
    await Promise.all([...document.images].map(i => i.decode().catch(() => {})));
    const bg = [...document.querySelectorAll(".tex, .fondo .mov")].map(e => getComputedStyle(e).backgroundImage).join(" ");
    const urls = [...bg.matchAll(/url\("([^"]+)"\)/g)].map(m => m[1]);
    await Promise.all(urls.map(src => new Promise(ok => { const i = new Image(); i.onload = i.onerror = ok; i.src = src; })));
  }

  iniciar().catch(e => { console.error(e); document.documentElement.dataset.error = e.message; });
})();
