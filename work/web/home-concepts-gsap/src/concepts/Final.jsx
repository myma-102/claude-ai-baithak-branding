// Concept 6 — "Ideas wall + session"
// The ideas wall (concept 2) as the main design, with the session hero from "Your pass" (concept 5) on top
// whenever a session is scheduled. With no session on the calendar, the wall itself is the hero.
// Self-contained: its own classes (c6-) so the earlier concepts stay untouched.
// Next.js: add 'use client'. In production `hasUpcoming` comes from the sessions data; the preview
// switch at the top exists only so both states can be reviewed.
import React, { useEffect, useRef, useState } from 'react';
import * as THREE from 'three';
import { NEXT, SESSIONS, SESSION_PHOTOS, STEPS, AUDIENCE, WAYS, PROGRAMS, PARTNERS, TEAM, FAQ, WALL_QUOTE, REGISTER_URL } from '../data';
import { useTilt, useCountdown, pad } from '../hooks';
import { Logo, RegisterLink, Countdown, Arrow } from '../ui';
import { gsap, useGSAP, motion, unmask, settle, listIn, scrubTicker, OUT, prefersReduced, ScrollTrigger } from '../motion';

// a note never starts above the board: its fall is capped by the room above it (tape, scale and tilt included)
const drop = (i, el) => -Math.min(44, Math.max(0, el.offsetTop - 24));

/* ---------- Background: particles drifting in space ---------- */

// Fallback for browsers without WebGL: a flat field of drifting dots that move out of the pointer's way.
function Dots({ night }) {
  const ref = useRef(null);
  useEffect(() => {
    const base = night ? '244,239,228' : '13,13,13';
    const cv = ref.current, ctx = cv.getContext('2d');
    const still = prefersReduced();
    const R = 150; // reach of the pointer, px
    let w = 0, h = 0, parts = [], lastY = window.scrollY;
    const ptr = { x: 0, y: 0, on: false };
    const rnd = (a, b) => a + Math.random() * (b - a);
    const make = () => {
      const n = Math.round(Math.min(120, Math.max(34, (w * h) / 15000)));
      parts = Array.from({ length: n }, () => {
        const z = rnd(0.25, 1); // depth: far ones are smaller, fainter and slower
        return { x: rnd(0, w), y: rnd(0, h), z, vx: rnd(-9, 9) * z, vy: rnd(-7, 7) * z, r: 0.7 + z * 1.7, hot: Math.random() < 0.16, sq: Math.random() < 0.12, ph: rnd(0, 6.28), ox: 0, oy: 0, px: 0, py: 0 };
      });
    };
    const draw = (time) => {
      ctx.clearRect(0, 0, w, h);
      for (const p of parts) {
        const x = p.x + p.ox, y = p.y + p.oy;
        const near = ptr.on ? Math.max(0, 1 - Math.hypot(x - ptr.x, y - ptr.y) / R) : 0;
        const tw = still ? 1 : 0.82 + 0.18 * Math.sin(time * 0.9 + p.ph);
        const warm = p.hot || near > 0.25;
        const a = (warm ? 0.45 + p.z * 0.35 : 0.1 + p.z * 0.2) * tw + near * 0.3;
        ctx.fillStyle = warm ? `rgba(247,148,29,${Math.min(1, a).toFixed(3)})` : `rgba(${base},${a.toFixed(3)})`;
        const r = p.r * (1 + near * 0.7);
        if (p.sq) { ctx.save(); ctx.translate(x, y); ctx.rotate(0.785); ctx.fillRect(-r, -r, r * 2, r * 2); ctx.restore(); }
        else { ctx.beginPath(); ctx.arc(x, y, r, 0, 6.2832); ctx.fill(); }
      }
    };
    const size = () => {
      const dpr = Math.min(2, window.devicePixelRatio || 1);
      w = window.innerWidth; h = window.innerHeight;
      cv.width = Math.round(w * dpr); cv.height = Math.round(h * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      make();
      draw(0);
    };
    size();
    window.addEventListener('resize', size);
    if (still) return () => window.removeEventListener('resize', size);
    const tick = (time, delta) => {
      const dt = Math.min(0.05, delta / 1000);
      const sy = window.scrollY, ds = sy - lastY; lastY = sy;
      for (const p of parts) {
        p.x += p.vx * dt; p.y += p.vy * dt - ds * p.z * 0.14;
        if (p.x < -20) p.x += w + 40; else if (p.x > w + 20) p.x -= w + 40;
        if (p.y < -20) p.y += h + 40; else if (p.y > h + 20) p.y -= h + 40;
        if (ptr.on) {
          const dx = p.x + p.ox - ptr.x, dy = p.y + p.oy - ptr.y, d = Math.hypot(dx, dy) || 1;
          if (d < R) { const f = (1 - d / R) ** 2 * 1500 * p.z; p.px += (dx / d) * f * dt; p.py += (dy / d) * f * dt; }
        }
        // a soft spring brings each dot back to its own path
        p.px += -p.ox * 7 * dt; p.py += -p.oy * 7 * dt;
        const damp = Math.exp(-3.6 * dt); p.px *= damp; p.py *= damp;
        p.ox += p.px * dt; p.oy += p.py * dt;
      }
      draw(time);
    };
    const move = (e) => { ptr.x = e.clientX; ptr.y = e.clientY; ptr.on = true; };
    const out = () => { ptr.on = false; };
    gsap.ticker.add(tick);
    window.addEventListener('pointermove', move, { passive: true });
    window.addEventListener('pointerdown', move, { passive: true });
    const lift = (e) => { if (e.pointerType !== 'mouse') out(); }; // a finger that lifts is gone; a mouse is still there
    window.addEventListener('pointerup', lift, { passive: true });
    document.documentElement.addEventListener('pointerleave', out);
    return () => {
      gsap.ticker.remove(tick);
      window.removeEventListener('resize', size);
      window.removeEventListener('pointermove', move);
      window.removeEventListener('pointerdown', move);
      window.removeEventListener('pointerup', lift);
      document.documentElement.removeEventListener('pointerleave', out);
    };
  }, [night]);
  return <canvas className="c6-space" ref={ref} aria-hidden="true" />;
}

// The background: a sphere of several thousand glowing points (three.js) hanging behind the page, with loose
// dust around it. It turns slowly and leans toward the pointer, the points near the pointer are pushed aside
// and light up, and as the page scrolls the sphere opens out into a field of particles behind the content.
// With reduced motion one still frame is drawn. On the real site: a client component, three imported from npm.
const SPACE_VERT = `
uniform float uTime, uPx, uSpread, uReach, uPush, uOn, uAspect;
uniform vec2 uMouse;
attribute float aSize, aSeed, aDust, aTint;
varying float vA, vHot, vTint;
void main() {
  vec3 p = position * mix(uSpread, 1.0 + (uSpread - 1.0) * 0.4, aDust);
  p += normalize(position) * sin(uTime * 0.6 + aSeed * 6.2832) * 0.035;
  vec4 mv = modelViewMatrix * vec4(p, 1.0);
  vec4 clip = projectionMatrix * mv;
  vec2 ndc = clip.xy / clip.w;
  vec2 d = ndc - uMouse; d.x *= uAspect;
  float dist = length(d);
  float f = (1.0 - smoothstep(0.0, uReach, dist)) * uOn;
  vec2 dir = dist > 0.0001 ? d / dist : vec2(0.0);
  dir.x /= uAspect;
  ndc += dir * f * uPush;
  gl_Position = vec4(ndc * clip.w, clip.z, clip.w);
  float tw = 0.72 + 0.28 * sin(uTime * (0.7 + aSeed) + aSeed * 40.0);
  gl_PointSize = clamp(aSize * uPx * (6.0 / -mv.z) * (1.0 + f * 0.9), 1.0, 15.0 * uPx);
  float far = clamp((-mv.z - 3.2) / 6.0, 0.0, 1.0);
  vA = mix(1.0, 0.4, far) * tw;
  vHot = f; vTint = aTint;
}`;
const SPACE_FRAG = `
precision mediump float;
uniform vec3 uColA, uColB, uColHot;
uniform float uAlpha;
varying float vA, vHot, vTint;
void main() {
  float d = length(gl_PointCoord - 0.5);
  float a = smoothstep(0.5, 0.1, d);
  vec3 col = mix(mix(uColA, uColB, vTint), uColHot, vHot);
  gl_FragColor = vec4(col, a * vA * uAlpha * (1.0 + vHot * 0.6));
}`;
const SPACE_LOOK = {
  night: { a: 0xd9a441, b: 0xf7941d, hot: 0xfff1c9, alpha: 0.95, blend: 'AdditiveBlending' },
  paper: { a: 0x0d0d0d, b: 0xf7941d, hot: 0xf7941d, alpha: 0.5, blend: 'NormalBlending' },
};
function Space({ night }) {
  const ref = useRef(null);
  const look = useRef(null);
  const [flat, setFlat] = useState(false);
  useEffect(() => {
    if (flat) return undefined;
    const cv = ref.current;
    let renderer;
    try { renderer = new THREE.WebGLRenderer({ canvas: cv, alpha: true, antialias: false }); } catch (e) { setFlat(true); return undefined; }
    const still = prefersReduced();
    const small = window.innerWidth < 760;
    const N = small ? 3200 : 6800, DUST = small ? 500 : 1100, total = N + DUST;
    const pos = new Float32Array(total * 3), size = new Float32Array(total), seed = new Float32Array(total), dust = new Float32Array(total), tint = new Float32Array(total);
    for (let i = 0; i < total; i++) {
      // a random direction; most points sit on the shell, some fill the inside, the rest is loose dust outside
      const u = Math.random() * 2 - 1, th = Math.random() * 6.2832, s = Math.sqrt(1 - u * u);
      const isDust = i >= N;
      const r = isDust ? 1.12 + Math.random() * 1.9 : Math.random() < 0.78 ? 0.97 + Math.random() * 0.06 : Math.cbrt(Math.random());
      pos[i * 3] = s * Math.cos(th) * r; pos[i * 3 + 1] = u * r; pos[i * 3 + 2] = s * Math.sin(th) * r;
      const big = Math.random();
      size[i] = big > 0.93 ? 5 + Math.random() * 5 : big > 0.6 ? 2.4 + Math.random() * 2 : 1.2 + Math.random() * 1.3;
      seed[i] = Math.random(); dust[i] = isDust ? 1 : 0; tint[i] = Math.random() < 0.22 ? 1 : 0;
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    geo.setAttribute('aSize', new THREE.BufferAttribute(size, 1));
    geo.setAttribute('aSeed', new THREE.BufferAttribute(seed, 1));
    geo.setAttribute('aDust', new THREE.BufferAttribute(dust, 1));
    geo.setAttribute('aTint', new THREE.BufferAttribute(tint, 1));
    const uni = {
      uTime: { value: 0 }, uPx: { value: 1 }, uSpread: { value: 1 }, uReach: { value: 0.34 }, uPush: { value: 0.16 }, uOn: { value: 0 }, uAspect: { value: 1 },
      uMouse: { value: new THREE.Vector2(0, 0) }, uAlpha: { value: 1 },
      uColA: { value: new THREE.Color() }, uColB: { value: new THREE.Color() }, uColHot: { value: new THREE.Color() },
    };
    const mat = new THREE.ShaderMaterial({ uniforms: uni, vertexShader: SPACE_VERT, fragmentShader: SPACE_FRAG, transparent: true, depthTest: false, depthWrite: false });
    const cloud = new THREE.Points(geo, mat);
    cloud.frustumCulled = false;
    const scene = new THREE.Scene();
    scene.add(cloud);
    const camera = new THREE.PerspectiveCamera(50, 1, 0.1, 100);
    camera.position.z = 6;
    renderer.setClearColor(0x000000, 0);
    let w = 0, h = 0, worldW = 1, radius = 1, baseAlpha = 1;
    const ptr = { x: 0, y: 0, tx: 0, ty: 0, on: 0, ton: 0 };
    let open = 0; // 0 = a sphere behind the hero, 1 = opened out into a field
    const paint = (name) => {
      const k = SPACE_LOOK[name];
      uni.uColA.value.setHex(k.a); uni.uColB.value.setHex(k.b); uni.uColHot.value.setHex(k.hot);
      mat.blending = THREE[k.blend]; mat.needsUpdate = true; baseAlpha = k.alpha;
    };
    const frame = (time) => {
      const k = open * open * (3 - 2 * open);
      uni.uTime.value = time;
      uni.uSpread.value = 1 + k * 0.75;
      uni.uAlpha.value = baseAlpha * (1 - k * 0.3);
      uni.uMouse.value.set(ptr.x, ptr.y);
      uni.uOn.value = ptr.on;
      // behind the pass or the wall while the hero is on screen, centred once it opens out
      cloud.position.x = (w >= 961 ? worldW * 0.21 : 0) * (1 - k);
      cloud.scale.setScalar(radius);
      cloud.rotation.y = time * 0.045 + ptr.x * 0.5 + k * 0.9;
      cloud.rotation.x = -ptr.y * 0.32 + k * 0.5;
      renderer.render(scene, camera);
    };
    const size2 = () => {
      const dpr = Math.min(2, window.devicePixelRatio || 1);
      w = window.innerWidth; h = window.innerHeight;
      renderer.setPixelRatio(dpr);
      renderer.setSize(w, h, false);
      camera.aspect = w / h; camera.updateProjectionMatrix();
      const worldH = 2 * camera.position.z * Math.tan((camera.fov * Math.PI) / 360);
      worldW = worldH * camera.aspect;
      radius = Math.min(worldH * 0.4, worldW * 0.42);
      uni.uAspect.value = camera.aspect;
      uni.uPx.value = dpr * Math.max(0.75, Math.min(1.25, h / 860));
      if (still) frame(0);
    };
    look.current = (name) => { paint(name); if (still) frame(0); };
    paint(night ? 'night' : 'paper');
    size2();
    window.addEventListener('resize', size2);
    if (still) return () => { window.removeEventListener('resize', size2); geo.dispose(); mat.dispose(); renderer.dispose(); };
    const tick = (time, delta) => {
      const e = 1 - Math.exp(-Math.min(50, delta) / 180);
      ptr.x += (ptr.tx - ptr.x) * e; ptr.y += (ptr.ty - ptr.y) * e; ptr.on += (ptr.ton - ptr.on) * e;
      const target = Math.min(1, window.scrollY / (h * 1.1));
      open += (target - open) * (1 - Math.exp(-Math.min(50, delta) / 260));
      frame(time);
    };
    const move = (ev) => { ptr.tx = (ev.clientX / w) * 2 - 1; ptr.ty = 1 - (ev.clientY / h) * 2; ptr.ton = 1; };
    const out = () => { ptr.ton = 0; };
    const lift = (ev) => { if (ev.pointerType !== 'mouse') out(); };
    gsap.ticker.add(tick);
    window.addEventListener('pointermove', move, { passive: true });
    window.addEventListener('pointerdown', move, { passive: true });
    window.addEventListener('pointerup', lift, { passive: true });
    document.documentElement.addEventListener('pointerleave', out);
    return () => {
      gsap.ticker.remove(tick);
      window.removeEventListener('resize', size2);
      window.removeEventListener('pointermove', move);
      window.removeEventListener('pointerdown', move);
      window.removeEventListener('pointerup', lift);
      document.documentElement.removeEventListener('pointerleave', out);
      geo.dispose(); mat.dispose(); renderer.dispose();
    };
  }, [flat]);
  // the theme can change without rebuilding the scene
  useEffect(() => { if (look.current) look.current(night ? 'night' : 'paper'); }, [night]);
  if (flat) return <Dots night={night} />;
  return <canvas className="c6-space" ref={ref} aria-hidden="true" />;
}

// The pointer acts as the lamp: the hard poster shadows of the chosen elements fall away from it,
// and return to the usual bottom-right when the pointer leaves. Mouse only, and not with reduced motion.
function useLamp(scope, selector) {
  useGSAP(() => {
    const mm = gsap.matchMedia();
    mm.add('(hover: hover) and (pointer: fine) and (prefers-reduced-motion: no-preference)', () => {
      const root = scope.current;
      // looked up on each move: the headline element is replaced when the hero changes state
      const els = () => gsap.utils.toArray(selector, root);
      const move = (e) => els().forEach((el) => {
        const r = el.getBoundingClientRect();
        const dx = r.left + r.width / 2 - e.clientX, dy = r.top + r.height / 2 - e.clientY, d = Math.hypot(dx, dy) || 1;
        const k = (Math.min(1, d / 180) * 1.414) / d; // same length as the resting shadow, shorter right under the pointer
        gsap.to(el, { '--lx': dx * k, '--ly': dy * k, duration: 0.5, ease: 'power3.out', overwrite: 'auto' });
      });
      const leave = () => gsap.to(els(), { '--lx': 1, '--ly': 1, duration: 0.6, ease: 'power3.out', overwrite: 'auto' });
      root.addEventListener('pointermove', move);
      root.addEventListener('pointerleave', leave);
      return () => { root.removeEventListener('pointermove', move); root.removeEventListener('pointerleave', leave); };
    });
  }, { scope });
}

const START_NOTES = [
  { id: 1, x: 4, y: 4, r: -4, c: 'y', t: WALL_QUOTE, by: 'left on the wall after a session' },
  { id: 2, x: 60, y: 4, r: 3, c: 'o', t: 'An app that reads my lecture slides and quizzes me before exams.', by: 'example idea' },
  { id: 3, x: 8, y: 64, r: -2, c: 'w', t: 'Can AI plan the cheapest bus route across Karachi?', by: 'example idea' },
  { id: 4, x: 66, y: 62, r: 5, c: 'y', t: 'A bot that answers my shop’s WhatsApp orders at night.', by: 'example idea' },
  { id: 5, x: 36, y: 34, r: 2, c: 'p', img: 'img/realwall.jpg', t: 'The real wall', by: 'Session 6, University of Karachi' },
];

/* ---------- 1. Session hero (only when a session is scheduled) ---------- */

function SessionPass({ name, turn, onTurn }) {
  const tilt = useTilt(12);
  const drag = useRef(null);
  const skip = useRef(false);
  const flipped = Math.abs(turn) % 2 === 1;
  // Drag sideways to spin the pass by hand; let go past a quarter turn and it settles on the other side.
  const down = (e) => { drag.current = { x: e.clientX, moved: false }; };
  const move = (e) => {
    const d = drag.current;
    if (!d) return;
    const dx = e.clientX - d.x, el = e.currentTarget;
    if (!d.moved && Math.abs(dx) > 6) { d.moved = true; el.setPointerCapture(e.pointerId); el.classList.add('is-dragging'); }
    if (d.moved) el.style.setProperty('--spin', (dx * 0.6).toFixed(1) + 'deg');
  };
  const up = (e) => {
    const d = drag.current;
    drag.current = null;
    if (!d || !d.moved) return;
    const el = e.currentTarget, deg = (e.clientX - d.x) * 0.6;
    el.classList.remove('is-dragging');
    el.style.setProperty('--spin', '0deg');
    skip.current = true; // the click that follows a drag is not a "turn over"
    setTimeout(() => { skip.current = false; }, 0);
    if (Math.abs(deg) > 70) onTurn(deg > 0 ? 1 : -1);
  };
  const click = () => { if (!skip.current) onTurn(1); };
  return (
    <div className="c6-passcol">
    <div className="c6-drift">
    <div className="c6-stage" {...tilt}>
      <button type="button" className="c6-pass" style={{ '--turn': turn }} onClick={click} onPointerDown={down} onPointerMove={move} onPointerUp={up} onPointerCancel={up} aria-label={flipped ? 'Pass, back side. Activate to turn it over.' : 'Pass, front side. Activate to turn it over.'}>
        <span className="c6-face c6-front">
          <span className="c6-pass-top">
            <Logo className="c6-pass-logo" label="" />
            <span className="c6-free">FREE</span>
          </span>
          <span className="c6-pass-title">{NEXT.title.toUpperCase()}</span>
          <span className="c6-pass-rows">
            <span><i>Date</i><b>{NEXT.day}, {NEXT.date}</b></span>
            <span><i>Time</i><b>{NEXT.time} PKT</b></span>
            <span><i>Venue</i><b>{NEXT.venue}</b></span>
          </span>
          <span className="c6-pass-cut" aria-hidden="true" />
          <span className="c6-pass-rows">
            <span><i>Name</i><b className="c6-pass-name">{name || 'Your name here'}</b></span>
          </span>
          <span className="c6-sheen" aria-hidden="true" />
        </span>
        <span className="c6-face c6-back">
          <span className="c6-back-h">BRING</span>
          <span className="c6-back-list">
            <span>A laptop, if you have one</span>
            <span>One thing you want to build</span>
            <span>Questions, including the basic ones</span>
          </span>
          <svg className="c6-bars" viewBox="0 0 120 20" preserveAspectRatio="none" aria-hidden="true" fill="currentColor"><rect x="0" width="3" height="20" /><rect x="5" width="2" height="20" /><rect x="8" width="1" height="20" /><rect x="10" width="1" height="20" /><rect x="12" width="3" height="20" /><rect x="17" width="1" height="20" /><rect x="19" width="1" height="20" /><rect x="22" width="3" height="20" /><rect x="26" width="3" height="20" /><rect x="31" width="3" height="20" /><rect x="35" width="1" height="20" /><rect x="37" width="1" height="20" /><rect x="39" width="1" height="20" /><rect x="42" width="1" height="20" /><rect x="45" width="3" height="20" /><rect x="50" width="1" height="20" /><rect x="52" width="1" height="20" /><rect x="55" width="1" height="20" /><rect x="58" width="3" height="20" /><rect x="62" width="2" height="20" /><rect x="65" width="3" height="20" /><rect x="69" width="2" height="20" /><rect x="72" width="1" height="20" /><rect x="75" width="1" height="20" /><rect x="77" width="1" height="20" /><rect x="79" width="3" height="20" /><rect x="83" width="1" height="20" /><rect x="85" width="3" height="20" /><rect x="90" width="1" height="20" /><rect x="93" width="1" height="20" /><rect x="95" width="1" height="20" /><rect x="97" width="2" height="20" /><rect x="100" width="1" height="20" /><rect x="102" width="1" height="20" /><rect x="105" width="1" height="20" /><rect x="108" width="3" height="20" /><rect x="113" width="1" height="20" /><rect x="115" width="1" height="20" /><rect x="117" width="1" height="20" /></svg>
          <span className="c6-back-foot">Sample pass. The real one arrives by email after you register.</span>
        </span>
      </button>
    </div>
    </div>
    <p className="c6-pass-hint" aria-hidden="true">Drag to spin<span> · the shadows follow your pointer</span></p>
    </div>
  );
}

function SessionHero() {
  const [name, setName] = useState('');
  const [turn, setTurn] = useState(0);
  const [d, m] = NEXT.short.split(' ');
  const hero = useRef(null);
  // Authored moment: the pass is "printed" onto the page, then taped down; the date unmasks beside it.
  useGSAP(() => {
    motion(() => {
      // the clip leaves room for the hard shadow, so the shadow prints with the pass and clearing the clip changes nothing
      gsap.fromTo('.c6-stage', { clipPath: 'inset(-24px -24px 100% -24px)', yPercent: -8 }, { clipPath: 'inset(-24px -24px -24px -24px)', yPercent: 0, duration: 0.9, ease: OUT, delay: 0.05, clearProps: 'clipPath,transform' });
      unmask('.c6-date, .c6-session-name');
      settle('.c6-session-topic, .c6-facts, .c6-count, .c6-nameform, .c6-row, .c6-pass-hint', { delay: 0.1 });
    });
    // leaving the hero, the pass drifts down and leans as if the page were sliding out from under it (side-by-side layout only)
    const mm = gsap.matchMedia();
    mm.add('(min-width: 961px) and (prefers-reduced-motion: no-preference)', () => {
      gsap.fromTo('.c6-drift', { y: 0, rotation: 0 }, { y: 36, rotation: 4, ease: 'none', immediateRender: false, scrollTrigger: { trigger: hero.current, start: 0, end: () => hero.current.offsetTop + hero.current.offsetHeight, scrub: 0.4, invalidateOnRefresh: true } });
    });
  }, { scope: hero });
  useLamp(hero, '.c6-date em, .c6-pass');
  return (
    <section className="c6-session" ref={hero}>
      <div className="c6-session-copy">
        <p className="c6-tag">Next session · registration open</p>
        <h1><span className="c6-date">{d}<em>{m}</em></span><span className="c6-session-name">{NEXT.title}</span></h1>
        <p className="c6-session-topic">{NEXT.topic}</p>
        <dl className="c6-facts">
          <div><dt>When</dt><dd>{NEXT.day}, {NEXT.time} PKT</dd></div>
          <div><dt>Where</dt><dd>{NEXT.venue}, {NEXT.area}</dd></div>
          <div><dt>Cost</dt><dd>Free, as always</dd></div>
        </dl>
        <Countdown className="c6-count" />
        <form className="c6-nameform" onSubmit={(e) => e.preventDefault()}>
          <label htmlFor="c6-name">Try your name on the pass</label>
          <input id="c6-name" value={name} onChange={(e) => setName(e.target.value)} maxLength={26} placeholder="Type your name" autoComplete="off" />
        </form>
        <div className="c6-row">
          <RegisterLink className="c6-btn c6-btn--big">Register for a seat <Arrow /></RegisterLink>
          <button type="button" className="c6-btn c6-btn--ghost" onClick={() => setTurn((n) => n + 1)}>Turn the pass over</button>
        </div>
      </div>
      <SessionPass name={name} turn={turn} onTurn={(d) => setTurn((n) => n + d)} />
    </section>
  );
}

/* ---------- 2. The ideas wall (hero when nothing is scheduled) ---------- */

function IdeasWall() {
  const [notes, setNotes] = useState(START_NOTES);
  const [text, setText] = useState('');
  const wall = useRef(null);
  const drag = useRef(null);
  const fresh = useRef(false);
  // The notes get stuck on the wall as it comes into view, each landing with a small slap.
  useGSAP(() => {
    motion(() => {
      const st = { trigger: wall.current, start: 'top 78%', once: true };
      const notes = gsap.utils.toArray('.c6-note');
      // short travel that starts inside the board; the paper is opaque almost at once so it never looks washed out
      gsap.from(notes, { y: drop, rotation: '+=10', scale: 1.1, duration: 0.45, ease: 'power3.out', stagger: 0.08, clearProps: 'transform', scrollTrigger: st });
      gsap.from(notes, { opacity: 0, duration: 0.12, stagger: 0.08, clearProps: 'opacity', scrollTrigger: st });
    });
  }, { scope: wall });
  // A note the visitor adds lands the same way, which confirms it went up.
  useGSAP(() => {
    if (!fresh.current) return;
    fresh.current = false;
    const el = wall.current.querySelector('.c6-note:last-of-type');
    motion(
      () => { gsap.from(el, { y: drop(0, el), scale: 1.2, rotation: '+=10', duration: 0.45, ease: 'power3.out', clearProps: 'transform' }); gsap.from(el, { opacity: 0, duration: 0.12, clearProps: 'opacity' }); },
      () => gsap.from(el, { opacity: 0, duration: 0.2, clearProps: 'opacity' }),
    );
  }, { dependencies: [notes.length], scope: wall });
  const clampX = (x) => Math.min(78, Math.max(0, x)), clampY = (y) => Math.min(72, Math.max(0, y));
  const onDown = (e, n) => {
    const r = wall.current.getBoundingClientRect();
    drag.current = { id: n.id, dx: e.clientX - r.left - (n.x / 100) * r.width, dy: e.clientY - r.top - (n.y / 100) * r.height };
    e.currentTarget.setPointerCapture(e.pointerId);
    setNotes((ns) => [...ns.filter((x) => x.id !== n.id), n]);
  };
  const onMove = (e) => {
    const d = drag.current;
    if (!d) return;
    const r = wall.current.getBoundingClientRect();
    const x = clampX(((e.clientX - r.left - d.dx) / r.width) * 100), y = clampY(((e.clientY - r.top - d.dy) / r.height) * 100);
    setNotes((ns) => ns.map((n) => (n.id === d.id ? { ...n, x, y } : n)));
  };
  const onUp = () => { drag.current = null; };
  const nudge = (e, n) => {
    const step = { ArrowLeft: [-3, 0], ArrowRight: [3, 0], ArrowUp: [0, -3], ArrowDown: [0, 3] }[e.key];
    if (!step) return;
    e.preventDefault();
    setNotes((ns) => ns.map((x) => (x.id === n.id ? { ...x, x: clampX(x.x + step[0]), y: clampY(x.y + step[1]) } : x)));
  };
  const add = (e) => {
    e.preventDefault();
    const t = text.trim();
    if (!t) return;
    fresh.current = true;
    setNotes((ns) => [...ns, { id: Date.now(), x: 20 + Math.random() * 40, y: 14 + Math.random() * 36, r: Math.round(Math.random() * 10 - 5), c: 'o', t, by: 'you, just now' }]);
    setText('');
  };
  return (
    <div className="c6-wallbox">
      <div className="c6-wall" ref={wall}>
        <span className="c6-wall-title">THE IDEAS WALL</span>
        {notes.map((n) => (
          <button
            key={n.id} type="button" className={'c6-note c6-note--' + n.c}
            style={{ '--x': n.x + '%', top: n.y + '%', '--r': n.r + 'deg' }}
            onPointerDown={(e) => onDown(e, n)} onPointerMove={onMove} onPointerUp={onUp} onPointerCancel={onUp} onKeyDown={(e) => nudge(e, n)}
            aria-label={`${n.img ? 'Photo' : 'Sticky note'}: ${n.t}. Drag, or use the arrow keys, to move it.`}
          >
            {n.img && <img src={n.img} alt="" draggable="false" />}
            <span>{n.t}</span>
            <small>{n.by}</small>
          </button>
        ))}
      </div>
      <form className="c6-add" onSubmit={add}>
        <label htmlFor="c6-idea">What should we build next?</label>
        <div>
          <input id="c6-idea" value={text} onChange={(e) => setText(e.target.value)} maxLength={90} placeholder="Write an idea and stick it on the wall" />
          <button type="submit">Stick it</button>
        </div>
      </form>
    </div>
  );
}

function WallHero({ lead }) {
  const H = lead ? 'h1' : 'h2';
  const sec = useRef(null);
  useLamp(sec, '.c6-shout em, .c6-wall');
  return (
    <section className={'c6-wallhero' + (lead ? ' is-lead' : '')} ref={sec}>
      <div className="c6-wallhero-copy">
        <p className="c6-tag">Karachi · every few weeks · free</p>
        <H className="c6-shout">Don’t learn<br />AI <em>alone.</em></H>
        <p className="c6-lede">Bring an idea, a laptop if you have one, and an afternoon. Leave with something you built and people who will help you finish it.</p>
        {lead ? (
          <div className="c6-nodate">
            <p><b>No session on the calendar right now.</b> New dates are announced here and on Instagram at @ai_baithak.</p>
            <div className="c6-row">
              <a className="c6-btn c6-btn--big" href="https://ai-baithak.com/get-involved" target="_blank" rel="noreferrer">Tell me when the next one is <Arrow /></a>
              <a className="c6-btn c6-btn--ghost" href="https://ai-baithak.com/sessions" target="_blank" rel="noreferrer">See past sessions</a>
            </div>
          </div>
        ) : (
          <p className="c6-wallhint">This wall stands at every session. Drag the notes around, or add your own.</p>
        )}
      </div>
      <IdeasWall />
    </section>
  );
}

/* ---------- Sections ---------- */

function SessionCard({ s }) {
  const tilt = useTilt(9);
  const photo = SESSION_PHOTOS[s.n];
  return (
    <article className={'c6-card' + (photo ? '' : ' c6-card--plain')} {...tilt}>
      <div className="c6-card-in">
        {photo ? <img src={photo} alt={`${s.kind}: ${s.title}, at ${s.venue}`} loading="lazy" /> : <div className="c6-card-blank" aria-hidden="true">Where it started</div>}
        <span className="c6-card-n">{s.n}</span>
        <div className="c6-card-text">
          <p>{s.kind} · {s.date}</p>
          <h3>{s.title}</h3>
          <small>{s.venue}</small>
        </div>
      </div>
    </article>
  );
}

function Member({ m }) {
  return (
    <li className="c6-member">
      <div className="c6-member-photo"><img src={`img/team/${m.img}.jpg`} alt={`Portrait of ${m.name}`} loading="lazy" /></div>
      <p className="c6-member-group">{m.group}</p>
      <h3>{m.url ? <a href={m.url} target="_blank" rel="noreferrer">{m.name}</a> : m.name}</h3>
      <p className="c6-member-role">{m.role}</p>
    </li>
  );
}

/* ---------- Scroll pieces ---------- */

// Height of anything stuck to the top of the viewport. On the real site that is 0 (the nav scrolls away);
// in this review page it is the concept switcher.
const stickyTop = () => { const sw = document.querySelector('.sw'); return sw ? sw.offsetHeight : 0; };

// Space kept clear at the bottom of the screen for the session bar.
const BAR_ROOM = 96;

// Past sessions as one strip. With room and motion allowed, scrolling down moves the strip sideways (pinned);
// otherwise it is an ordinary swipeable row.
function Journey() {
  const sec = useRef(null);
  const [idx, setIdx] = useState(0);
  const [pinned, setPinned] = useState(false);
  const n = SESSIONS.length;
  const show = (p) => {
    const fill = sec.current && sec.current.querySelector('.c6-rail i');
    if (fill) fill.style.transform = `scaleX(${(1 / n + (1 - 1 / n) * p).toFixed(4)})`;
    setIdx(Math.round(p * (n - 1)));
  };
  useGSAP(() => {
    const mm = gsap.matchMedia();
    mm.add('(min-width: 961px) and (min-height: 700px) and (prefers-reduced-motion: no-preference)', () => {
      const view = sec.current.querySelector('.c6-cards-view'), track = sec.current.querySelector('.c6-cards');
      const inner = sec.current.querySelector('.c6-journey-in');
      // the strip holds in the middle of the screen while it moves
      const dist = () => Math.max(0, track.scrollWidth - view.clientWidth + 28);
      view.scrollLeft = 0;
      setPinned(true);
      gsap.to(track, {
        x: () => -dist(), ease: 'none',
        scrollTrigger: { trigger: inner, start: () => `top ${Math.round(stickyTop() + Math.max(16, (window.innerHeight - stickyTop() - BAR_ROOM - inner.offsetHeight) / 2))}px`, end: () => '+=' + dist(), pin: true, scrub: 0.6, anticipatePin: 1, invalidateOnRefresh: true, onUpdate: (s) => show(s.progress) },
      });
      return () => { setPinned(false); show(0); };
    });
  }, { scope: sec });
  const onScroll = (e) => {
    const v = e.currentTarget, max = v.scrollWidth - v.clientWidth;
    if (!pinned && max > 0) show(v.scrollLeft / max);
  };
  return (
    <section className="c6-sec c6-journey" ref={sec}>
      <div className="c6-journey-in">
        <div className="c6-head">
          <h2>What we have built so far</h2>
          <p>Ten afternoons since May 2026, in rooms all over Karachi.</p>
        </div>
        <div className={'c6-cards-view' + (pinned ? ' is-pinned' : '')} tabIndex={pinned ? undefined : 0} role="region" aria-label="Past sessions, newest first" onScroll={onScroll}>
          <div className="c6-cards">
            {SESSIONS.map((s) => <SessionCard key={s.kind + s.title} s={s} />)}
          </div>
        </div>
        <div className="c6-rail" aria-hidden="true">
          <span><i /></span>
          <b>{pad(idx + 1)} / {pad(n)}</b>
        </div>
      </div>
    </section>
  );
}

// "Who is in the room": the photo drifts inside its frame as it passes, and a marker follows the pointer down the list.
function Who() {
  const ind = useRef(null);
  const on = useRef(false);
  const to = (e) => {
    if (e.pointerType !== 'mouse') return;
    const li = e.currentTarget, v = { y: li.offsetTop, height: li.offsetHeight };
    if (prefersReduced() || !on.current) { gsap.set(ind.current, v); gsap.to(ind.current, { opacity: 1, duration: 0.15, overwrite: true }); }
    else gsap.to(ind.current, { ...v, opacity: 1, duration: 0.32, ease: OUT, overwrite: true });
    on.current = true;
  };
  const off = () => { on.current = false; gsap.to(ind.current, { opacity: 0, duration: 0.15, overwrite: true }); };
  return (
    <section className="c6-sec c6-who">
      <figure>
        <div className="c6-who-frame">
          <img src="img/who.jpg" alt="Everyone who came to Session 6, gathered at the front of a lecture hall at the University of Karachi" loading="lazy" />
        </div>
        <figcaption>Session 6, University of Karachi</figcaption>
      </figure>
      <div>
        <h2>Who is in the room</h2>
        <div className="c6-who-list" onPointerLeave={off}>
          <span className="c6-who-ind" ref={ind} aria-hidden="true" />
          <ul>
            {AUDIENCE.map((a) => <li key={a.name} onPointerEnter={to}><b>{a.name}</b><span>{a.d}</span></li>)}
          </ul>
        </div>
      </div>
    </section>
  );
}

// "How an afternoon goes": the photo stays put while the three parts scroll past it and swap it.
const PARTS = [
  { img: 'img/room.jpg', alt: 'Someone at the front screen, walking the room through what they built' },
  { img: 'img/help.jpg', alt: 'People sitting on the floor with laptops open, working through it together' },
  { img: 'img/hands.jpg', alt: 'A group at the front of the room with their hands in the air' },
];
function Afternoon() {
  const sec = useRef(null);
  const [live, setLive] = useState(false);
  const [act, setAct] = useState([0, 0]); // [current, previous]
  const go = (i) => setAct(([cur, prev]) => (cur === i ? [cur, prev] : [i, cur]));
  useGSAP(() => {
    const mm = gsap.matchMedia();
    mm.add('(min-width: 961px)', () => {
      setLive(true);
      gsap.utils.toArray('.c6-step').forEach((el, i) => ScrollTrigger.create({ trigger: el, start: 'top 58%', end: 'bottom 58%', onToggle: (s) => s.isActive && go(i) }));
      return () => setLive(false);
    });
    mm.add('(min-width: 961px) and (prefers-reduced-motion: no-preference)', () => {
      gsap.fromTo('.c6-steps-fill', { scaleY: 0 }, { scaleY: 1, ease: 'none', scrollTrigger: { trigger: '.c6-steps', start: 'top 58%', end: 'bottom 58%', scrub: 0.4 } });
    });
  }, { scope: sec });
  return (
    <section className="c6-sec" ref={sec}>
      <div className="c6-head">
        <h2>How an afternoon goes</h2>
        <p>Every session has the same three parts.</p>
      </div>
      <div className={'c6-story' + (live ? ' is-live' : '')}>
        <div className="c6-story-pin">
          <div className="c6-story-frame">
            {PARTS.map((p, i) => <img key={p.img} src={p.img} alt={i === act[0] ? p.alt : ''} className={i === act[0] ? 'is-on' : i === act[1] ? 'is-prev' : ''} />)}
          </div>
          <span className="c6-story-n" aria-hidden="true">{act[0] + 1}</span>
          <p className="c6-story-cap" aria-hidden="true">Part {act[0] + 1} of {STEPS.length} · {STEPS[act[0]].k}</p>
        </div>
        <div className="c6-steps">
          <span className="c6-steps-fill" aria-hidden="true" />
          <ol>
          {STEPS.map((s, i) => (
            <li key={s.k} className={'c6-step' + (i === act[0] ? ' is-on' : '')}>
              <img className="c6-step-img" src={PARTS[i].img} alt={PARTS[i].alt} loading="lazy" />
              <p className="c6-step-n">Part {i + 1}</p>
              <h3><span className="c6-step-k">{s.k}</span><span className="c6-step-t">{s.t}</span></h3>
              <p className="c6-step-d">{s.d}</p>
            </li>
          ))}
          </ol>
        </div>
      </div>
    </section>
  );
}

// A slim bar that keeps the next session (and the way to register) in reach while the page is being read.
function SessionBar({ on, hasUpcoming }) {
  const c = useCountdown(NEXT.iso);
  const [closed, setClosed] = useState(false);
  const [d, m] = NEXT.short.split(' ');
  const s = (v, w) => `${v} ${w}${v === 1 ? '' : 's'}`;
  return (
    <aside className={'c6-bar' + (on && !closed ? ' is-on' : '')} aria-label={hasUpcoming ? 'Next session' : 'Next session date'}>
      <span className="c6-bar-fill" aria-hidden="true" />
      {hasUpcoming ? (
        <>
          <span className="c6-bar-date">{d} <em>{m}</em></span>
          <p><b>{NEXT.title}<i> · {NEXT.day}, {NEXT.time}</i></b><span><i>{NEXT.venue} · starts in {s(c.days, 'day')}, {s(c.hours, 'hour')}</i><u>{NEXT.day.slice(0, 3)}, {NEXT.time}</u></span></p>
          <RegisterLink className="c6-bar-cta">Register <Arrow /></RegisterLink>
        </>
      ) : (
        <>
          <span className="c6-bar-date">Soon</span>
          <p><b>No date yet</b><span><i>New sessions are announced here first</i><u>Announced here first</u></span></p>
          <a className="c6-bar-cta" href="https://ai-baithak.com/get-involved" target="_blank" rel="noreferrer">Tell me when <Arrow /></a>
        </>
      )}
      <button type="button" className="c6-bar-x" onClick={() => setClosed(true)} aria-label="Hide this bar">
        <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" strokeWidth="2.6" strokeLinecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18" /></svg>
      </button>
    </aside>
  );
}

export default function Final() {
  // Real rule: a session counts as upcoming until it has started.
  const scheduled = !!NEXT && new Date(NEXT.iso).getTime() > Date.now();
  const [preview, setPreview] = useState(scheduled ? 'on' : 'off');
  const hasUpcoming = preview === 'on';
  const topics = SESSIONS.map((s) => s.title);
  const root = useRef(null);
  const switched = useRef(false);
  const [barOn, setBarOn] = useState(false);
  const [night, setNight] = useState(true);
  // sticky pieces sit below whatever is stuck to the top of the viewport
  useEffect(() => {
    const set = () => root.current && root.current.style.setProperty('--c6-top', stickyTop() + 'px');
    set();
    window.addEventListener('resize', set);
    return () => window.removeEventListener('resize', set);
  }, []);
  useGSAP(() => {
    // the session bar is on from the first scroll past the wall until the closing band takes over
    ScrollTrigger.create({ trigger: '.c6-ticker', start: 'top 70%', endTrigger: '.c6-close', end: 'top 82%', onToggle: (s) => setBarOn(s.isActive) });
    // its top edge doubles as a reading-progress line (tied to the scroll position, so it stays on with reduced motion)
    gsap.fromTo('.c6-bar-fill', { scaleX: 0 }, { scaleX: 1, ease: 'none', scrollTrigger: { trigger: root.current, start: 'top top', end: 'bottom bottom', scrub: 0.3 } });
    motion(() => {
      scrubTicker('.c6-ticker div', '.c6-ticker');
      // each section announces itself the same way: its heading unmasks once
      gsap.utils.toArray('.c6-head h2, .c6-who h2, .c6-partners h2, .c6-close h2').forEach((h) => unmask(h, { duration: 0.75, scrollTrigger: { trigger: h, start: 'top 90%', once: true } }));
      // the group photo drifts inside its frame while it crosses the screen
      gsap.fromTo('.c6-who-frame img', { yPercent: -6, scale: 1.14 }, { yPercent: 6, scale: 1.14, ease: 'none', scrollTrigger: { trigger: '.c6-who-frame', start: 'top bottom', end: 'bottom top', scrub: true } });
      listIn('.c6-step', '.c6-steps', { y: 0, x: 30, clearProps: 'transform,opacity' });
      listIn('.c6-card', '.c6-cards', { y: 60, rotation: (i) => (i % 2 ? 2.5 : -2.5) });
      gsap.from('.c6-who figure', { rotation: -8, y: 50, opacity: 0, duration: 0.8, ease: OUT, clearProps: 'transform,opacity', scrollTrigger: { trigger: '.c6-who', start: 'top 82%', once: true } });
      listIn('.c6-who li', '.c6-who', { y: 0, x: 40 });
      listIn('.c6-progs article', '.c6-progs');
      // every portrait is revealed the same way: wiped up out of its frame
      gsap.from('.c6-member-photo img', { clipPath: 'inset(100% 0 0 0)', scale: 1.15, duration: 0.85, ease: OUT, stagger: { amount: 0.5 }, clearProps: 'clipPath,transform', scrollTrigger: { trigger: '.c6-team', start: 'top 84%', once: true } });
      listIn('.c6-partners li', '.c6-partners ul', { y: 0, scale: 0.86, duration: 0.45 });
      listIn('.c6-ways a', '.c6-ways');
    });
    ScrollTrigger.sort();
  }, { scope: root });
  // Switching between "session scheduled" and "none" swaps the hero; a short settle makes the swap legible.
  useGSAP(() => {
    if (!switched.current) { switched.current = true; return; }
    // one entrance per swap: the session hero plays its own, so only the wall (which changes role) settles here
    motion(() => gsap.from('.c6-wallhero-copy', { opacity: 0, y: 16, duration: 0.4, ease: OUT, clearProps: 'transform,opacity' }), () => gsap.from('.c6-wallhero-copy', { opacity: 0, duration: 0.2, clearProps: 'opacity' }));
    ScrollTrigger.refresh();
  }, { dependencies: [hasUpcoming], scope: root });
  // An answer opens by growing to its height; closing is immediate (exits are faster than entrances).
  const onFaq = (e) => {
    const d = e.currentTarget;
    if (!d.open || prefersReduced()) return;
    gsap.from(d.querySelector('p'), { height: 0, opacity: 0, duration: 0.34, ease: 'power2.out', clearProps: 'height,opacity' });
  };
  return (
    <div className={'c6' + (night ? ' is-night' : '')} ref={root}>
      <Space night={night} />
      <div className="c6-preview" role="group" aria-label="Design preview: is a session scheduled?">
        <span>Preview only, not part of the page:</span>
        <button type="button" aria-pressed={hasUpcoming} onClick={() => setPreview('on')}>Session scheduled</button>
        <button type="button" aria-pressed={!hasUpcoming} onClick={() => setPreview('off')}>No session scheduled</button>
        <span className="c6-preview-gap">Look:</span>
        <button type="button" aria-pressed={night} onClick={() => setNight(true)}>Night</button>
        <button type="button" aria-pressed={!night} onClick={() => setNight(false)}>Paper</button>
      </div>

      <header className="c6-nav">
        <Logo className="c6-logo" />
        <nav aria-label="Main">
          <a href="https://ai-baithak.com/sessions" target="_blank" rel="noreferrer">Sessions</a>
          <a href="https://ai-baithak.com/team" target="_blank" rel="noreferrer">Team</a>
          <a href="https://ai-baithak.com/gallery" target="_blank" rel="noreferrer">Gallery</a>
          <a href="https://ai-baithak.com/get-involved" target="_blank" rel="noreferrer">Get involved</a>
        </nav>
        <RegisterLink className="c6-btn">Register</RegisterLink>
      </header>

      {hasUpcoming && <SessionHero />}
      <WallHero lead={!hasUpcoming} />

      <div className="c6-ticker" aria-hidden="true">
        <div>{[...topics, ...topics].map((t, i) => <span key={i}>{t}</span>)}</div>
      </div>

      <Journey />

      <Who />

      <Afternoon />

      <section className="c6-sec">
        <div className="c6-head">
          <h2>What we run</h2>
          <p>One format today, two more on the way.</p>
        </div>
        <div className="c6-progs">
          {PROGRAMS.map((p) => (
            <article key={p.name}>
              <p className={'c6-status' + (p.status === 'Running now' ? ' is-on' : '')}>{p.status}</p>
              <h3>{p.name}</h3>
              <p>{p.d}</p>
            </article>
          ))}
        </div>
      </section>

      <section className="c6-sec">
        <div className="c6-head">
          <h2>The people who run it</h2>
          <p>Thirteen volunteers, alongside their studies and jobs. Somebody will meet you at the door.</p>
        </div>
        <ul className="c6-team">
          {TEAM.map((m) => <Member key={m.name} m={m} />)}
        </ul>
      </section>

      <section className="c6-sec c6-partners">
        <h2>Never paid for a room</h2>
        <p>Every session has happened because someone opened a door.</p>
        <ul>{PARTNERS.map((p) => <li key={p}>{p}</li>)}</ul>
      </section>

      <section className="c6-sec c6-faq">
        <div className="c6-head">
          <h2>Before you come</h2>
          <p>The questions people ask most.</p>
        </div>
        <div>
          {FAQ.map((f, i) => (
            <details key={f.q} open={i === 0} onToggle={onFaq}>
              <summary>{f.q}</summary>
              <p>{f.a}</p>
            </details>
          ))}
        </div>
      </section>

      <section className="c6-sec">
        <div className="c6-head">
          <h2>Four ways in</h2>
          <p>Run by volunteers. Every session free.</p>
        </div>
        <div className="c6-ways">
          {WAYS.map((w, i) => (
            <a key={w.name} href={i === 0 ? REGISTER_URL : 'https://ai-baithak.com/get-involved'} target="_blank" rel="noreferrer">
              <h3>{w.name}</h3>
              <p>{w.d}</p>
              <span>{w.cta} <Arrow /></span>
            </a>
          ))}
        </div>
      </section>

      <section className="c6-sec c6-close">
        {hasUpcoming ? (
          <>
            <div>
              <p className="c6-tag c6-tag--dark">Seats are limited</p>
              <h2>{NEXT.title}<br />{NEXT.day} {NEXT.short}</h2>
              <p>{NEXT.time} PKT · {NEXT.venue}, {NEXT.area}</p>
            </div>
            <RegisterLink className="c6-btn c6-btn--big c6-btn--invert">Register, it’s free <Arrow /></RegisterLink>
          </>
        ) : (
          <>
            <div>
              <p className="c6-tag c6-tag--dark">Between sessions</p>
              <h2>The next date<br />lands here first.</h2>
              <p>Ask to be emailed, or follow @ai_baithak on Instagram.</p>
            </div>
            <a className="c6-btn c6-btn--big c6-btn--invert" href="https://ai-baithak.com/get-involved" target="_blank" rel="noreferrer">Tell me when <Arrow /></a>
          </>
        )}
      </section>

      <footer className="c6-foot">
        <Logo className="c6-logo" />
        <nav aria-label="Footer">
          <a href="https://ai-baithak.com/about" target="_blank" rel="noreferrer">About</a>
          <a href="https://ai-baithak.com/partners" target="_blank" rel="noreferrer">Partners</a>
          <a href="https://ai-baithak.com/play" target="_blank" rel="noreferrer">Play</a>
          <a href="https://ai-baithak.com/verify" target="_blank" rel="noreferrer">Verify a certificate</a>
        </nav>
        <p>A free, in-person AI community in Karachi.</p>
      </footer>

      <SessionBar on={barOn} hasUpcoming={hasUpcoming} />
    </div>
  );
}
