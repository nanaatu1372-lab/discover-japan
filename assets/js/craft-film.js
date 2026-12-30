/* Crafts page: an old black-and-white film flickers; with "Play with music" an original beat (made here with
   Web Audio, no recorded song) starts, the page turns to colour on the drop and the sections come in on the beat.
   Without a tap, the same happens silently after 8 seconds. Sound never starts by itself. Own code. */
(function () {
  "use strict";
  var html = document.documentElement;
  var ui = document.querySelector(".film-ui"), fx = document.querySelector(".film-fx"), toggle = document.querySelector(".film-music");
  if (!ui || !fx) return;
  if (!html.classList.contains("film-on")) { ui.remove(); fx.remove(); if (toggle) toggle.hidden = false; setupToggle(); return; }

  var BPM = 90, BEAT = 60 / BPM, started = false, auto;
  /* ---------- the beat (all synthesised) ---------- */
  var ctx = null, master = null, noiseBuf = null, playing = false, nextStep = 0, step = 0, timer = null;
  var SCALE = [146.83, 155.56, 196.0, 220.0, 233.08];          // D, Eb, G, A, Bb: a Japanese "in" scale
  var BASS = [0, 0, 3, 2];                                      // one root per bar
  var MEL = { 3: 4, 7: 2, 11: 3, 14: 1 };                      // a few plucked notes per bar
  function audio() {
    if (ctx) return ctx;
    var AC = window.AudioContext || window.webkitAudioContext; if (!AC) return null;
    ctx = new AC();
    var comp = ctx.createDynamicsCompressor(); comp.threshold.value = -14; comp.ratio.value = 4;
    master = ctx.createGain(); master.gain.value = 0.7; master.connect(comp); comp.connect(ctx.destination);
    noiseBuf = ctx.createBuffer(1, ctx.sampleRate, ctx.sampleRate);
    var d = noiseBuf.getChannelData(0); for (var i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
    return ctx;
  }
  function env(g, t, peak, len) { g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(peak, t + 0.005); g.gain.exponentialRampToValueAtTime(0.0001, t + len); }
  function kick(t) { var o = ctx.createOscillator(), g = ctx.createGain(); o.frequency.setValueAtTime(150, t); o.frequency.exponentialRampToValueAtTime(42, t + 0.28); env(g, t, 1, 0.35); o.connect(g); g.connect(master); o.start(t); o.stop(t + 0.4); }
  function noise(t, hp, peak, len) { var s = ctx.createBufferSource(), f = ctx.createBiquadFilter(), g = ctx.createGain(); s.buffer = noiseBuf; f.type = "highpass"; f.frequency.value = hp; env(g, t, peak, len); s.connect(f); f.connect(g); g.connect(master); s.start(t); s.stop(t + len + 0.02); }
  function snare(t) { noise(t, 1400, 0.55, 0.2); var o = ctx.createOscillator(), g = ctx.createGain(); o.frequency.value = 190; env(g, t, 0.3, 0.1); o.connect(g); g.connect(master); o.start(t); o.stop(t + 0.12); }
  function hat(t, open) { noise(t, 7500, open ? 0.16 : 0.1, open ? 0.12 : 0.04); }
  function bass(t, f) { var o = ctx.createOscillator(), g = ctx.createGain(); o.type = "sine"; o.frequency.setValueAtTime(f / 2, t); env(g, t, 0.55, BEAT * 1.4); o.connect(g); g.connect(master); o.start(t); o.stop(t + BEAT * 1.5); }
  function pluck(t, f) { var o = ctx.createOscillator(), g = ctx.createGain(), lp = ctx.createBiquadFilter(); o.type = "triangle"; o.frequency.value = f * 2; lp.type = "lowpass"; lp.frequency.value = 2400; env(g, t, 0.22, 0.45); o.connect(lp); lp.connect(g); g.connect(master); o.start(t); o.stop(t + 0.5); }
  function schedule(i, t) {
    var s = i % 16, bar = Math.floor(i / 16) % 4, intro = i < 16;
    if (s === 0 || s === 7 || s === 10) kick(t);
    if (!intro && (s === 4 || s === 12)) snare(t);
    if (s % 2 === 0) hat(t + (s % 4 === 2 ? BEAT * 0.06 : 0), s === 14);
    if (!intro && (s === 0 || s === 10)) bass(t, SCALE[BASS[bar]]);
    if (MEL[s] !== undefined) pluck(t, SCALE[(MEL[s] + bar) % 5]);
  }
  function pump() { while (nextStep < ctx.currentTime + 0.12) { schedule(step, nextStep); step++; nextStep += BEAT / 4; } }
  function startMusic() {
    if (!audio()) return false;
    if (ctx.state === "suspended") ctx.resume();
    step = 0; nextStep = ctx.currentTime + 0.06; playing = true;
    master.gain.setValueAtTime(0.7, ctx.currentTime);
    timer = setInterval(pump, 25); pump();
    setToggle(); return true;
  }
  function stopMusic() {
    if (!playing) return; playing = false; clearInterval(timer);
    if (ctx && master) master.gain.setTargetAtTime(0.0001, ctx.currentTime, 0.05);
    setToggle();
  }
  function setToggle() { if (toggle) { toggle.setAttribute("aria-pressed", playing ? "true" : "false"); toggle.classList.toggle("on", playing); } }
  function setupToggle() {
    if (!toggle) return;
    toggle.addEventListener("click", function () { if (playing) stopMusic(); else startMusic(); });
  }
  setupToggle();

  /* ---------- the page moves on the beat ---------- */
  function targets() {
    var list = [];
    ["#shop-grid > *", ".a8-box"].forEach(function (q) { Array.prototype.forEach.call(document.querySelectorAll(q), function (e) { list.push(e); }); });
    return list;
  }
  function go(withMusic) {
    if (started) return; started = true; clearTimeout(auto);
    ui.classList.add("gone");
    if (withMusic) startMusic();
    if (toggle) toggle.hidden = false;
    var t0 = performance.now();
    /* bar 1: still the old film; on the drop (beat 5) the colour comes in */
    setTimeout(function () { html.classList.add("film-colour"); }, BEAT * 4 * 1000 - 60);
    setTimeout(function () { fx.classList.add("gone"); html.classList.remove("film-on"); html.classList.add("film-rev"); }, BEAT * 4 * 1000 + 900);
    /* then one item comes in on each half beat */
    var items = targets(), k = 0;
    function reveal() {
      if (k === 0) items = targets();
      if (k >= items.length) { html.classList.remove("film-rev"); return; }
      items[k].classList.add("fr-on"); k++;
      setTimeout(reveal, BEAT * 500);
    }
    setTimeout(reveal, BEAT * 4 * 1000 + 200);
    setTimeout(function () { html.classList.remove("film-rev"); }, BEAT * 4 * 1000 + 9000);
    /* while the music plays, the title nods on each beat */
    var title = document.querySelector(".shop-hero .lx-title");
    (function nod() {
      if (!playing || !title) { if (playing || performance.now() - t0 < 30000) setTimeout(nod, BEAT * 1000); return; }
      title.classList.remove("beat"); void title.offsetWidth; title.classList.add("beat");
      setTimeout(nod, BEAT * 1000);
    })();
  }
  ui.querySelector(".film-play").addEventListener("click", function () { go(true); });
  ui.querySelector(".film-skip").addEventListener("click", function () { go(false); });
  auto = setTimeout(function () { go(false); }, 8000);
  window.addEventListener("pagehide", stopMusic);
})();
