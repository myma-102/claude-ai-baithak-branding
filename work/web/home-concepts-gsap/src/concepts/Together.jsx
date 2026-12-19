// Concept 4 — "Come. Build. Together."
// A bright orange page. The hero headline is made of 3,000 particles (three.js) that re-form into each word
// of the community's line and scatter away from the pointer. Below it, a bento grid.
// Next.js: add 'use client' and load <ParticleWords/> with next/dynamic({ ssr: false }).
import React, { useEffect, useRef, useState } from 'react';
import * as THREE from 'three';
import { NEXT, PROGRAMS, AUDIENCE, FACTS, PARTNERS, PHOTOS } from '../data';
import { useReducedMotion } from '../hooks';
import { Logo, RegisterLink, Countdown, Arrow } from '../ui';
import { gsap, useGSAP, motion, unmask, settle, listIn, countUp, scrubTicker, OUT, prefersReduced, ScrollTrigger } from '../motion';

const WORDS = ['COME', 'BUILD', 'TOGETHER'];
const COUNT = 3000;
const PILLARS = [
  { name: 'Health', d: 'Learning should not mean sitting still for hours. That is why a walking session is on the way.' },
  { name: 'Taste', d: 'Real effort goes into what gets taught, so a session sharpens how you think in any field.' },
  { name: 'Patterns', d: 'Building software is easy now. Spotting the good idea is the rare skill, and it can be trained.' },
];

// Sample points from a word drawn on a 2D canvas.
function wordPoints(word) {
  const cv = document.createElement('canvas');
  cv.width = 1200; cv.height = 300;
  const ctx = cv.getContext('2d');
  ctx.fillStyle = '#000';
  ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  let size = 280;
  ctx.font = `400 ${size}px Anton, Impact, sans-serif`;
  const w = ctx.measureText(word).width;
  if (w > 1140) { size = Math.floor((size * 1140) / w); ctx.font = `400 ${size}px Anton, Impact, sans-serif`; }
  ctx.fillText(word, 600, 158);
  const data = ctx.getImageData(0, 0, 1200, 300).data;
  const pts = [];
  for (let y = 0; y < 300; y += 4) for (let x = 0; x < 1200; x += 4) if (data[(y * 1200 + x) * 4 + 3] > 128) pts.push([(x - 600) / 82, (150 - y) / 82]);
  const out = new Float32Array(COUNT * 3);
  for (let i = 0; i < COUNT; i++) {
    const p = pts[Math.floor((i / COUNT) * pts.length)] || [0, 0];
    out[i * 3] = p[0] + (Math.random() - 0.5) * 0.04;
    out[i * 3 + 1] = p[1] + (Math.random() - 0.5) * 0.04;
    out[i * 3 + 2] = (Math.random() - 0.5) * 0.9;
  }
  return out;
}

function ParticleWords({ word, onTap }) {
  const ref = useRef(null);
  const api = useRef(null);
  const reduced = useReducedMotion();
  const [failed, setFailed] = useState(false);

  useEffect(() => {
    const el = ref.current;
    let renderer, raf, alive = true;
    const cleanup = [];
    document.fonts.ready.then(() => {
      if (!alive) return;
      try { renderer = new THREE.WebGLRenderer({ canvas: el, antialias: true, alpha: true }); } catch (e) { setFailed(true); return; }
      renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
      const scene = new THREE.Scene();
      const camera = new THREE.PerspectiveCamera(40, 1, 0.1, 100);
      const targets = WORDS.map(wordPoints);
      const pos = new Float32Array(COUNT * 3), vel = new Float32Array(COUNT * 3);
      for (let i = 0; i < COUNT * 3; i++) pos[i] = reduced ? targets[0][i] : (Math.random() - 0.5) * 18;
      const geo = new THREE.BufferGeometry();
      geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
      const dot = document.createElement('canvas'); dot.width = dot.height = 64;
      const dc = dot.getContext('2d'); dc.fillStyle = '#fff'; dc.beginPath(); dc.arc(32, 32, 30, 0, 7); dc.fill();
      const mat = new THREE.PointsMaterial({ size: 0.07, color: 0x0d0d0d, map: new THREE.CanvasTexture(dot), transparent: true, alphaTest: 0.4, sizeAttenuation: true });
      const cloud = new THREE.Points(geo, mat);
      scene.add(cloud);
      const st = { target: targets[0], px: 0, py: 0, mx: 99, my: 99 };
      api.current = {
        show(i) { st.target = targets[i]; if (reduced) { pos.set(st.target); geo.attributes.position.needsUpdate = true; renderer.render(scene, camera); } },
        burst() { for (let i = 0; i < COUNT * 3; i++) vel[i] += (Math.random() - 0.5) * 1.1; },
      };
      const resize = () => {
        const w = el.clientWidth, h = el.clientHeight;
        if (!w || !h) return;
        renderer.setSize(w, h, false);
        camera.aspect = w / h;
        camera.position.z = Math.max(6.6, 21.5 / camera.aspect); // fill the height; pull back on narrow screens so the longest word fits
        camera.updateProjectionMatrix();
        if (reduced) renderer.render(scene, camera);
      };
      const ro = new ResizeObserver(resize); ro.observe(el); resize();
      const move = (e) => {
        const r = el.getBoundingClientRect();
        st.px = (e.clientX - r.left) / r.width - 0.5; st.py = (e.clientY - r.top) / r.height - 0.5;
        const halfH = Math.tan((camera.fov * Math.PI) / 360) * camera.position.z;
        st.mx = st.px * 2 * halfH * camera.aspect; st.my = -st.py * 2 * halfH;
      };
      const leave = () => { st.mx = st.my = 99; };
      el.addEventListener('pointermove', move); el.addEventListener('pointerleave', leave);
      cleanup.push(() => { ro.disconnect(); el.removeEventListener('pointermove', move); el.removeEventListener('pointerleave', leave); });
      const frame = () => {
        const tg = st.target;
        for (let i = 0; i < COUNT; i++) {
          const a = i * 3;
          const dx = pos[a] - st.mx, dy = pos[a + 1] - st.my, d2 = dx * dx + dy * dy;
          if (d2 < 1.6) { const f = (1.6 - d2) * 0.09; vel[a] += dx * f; vel[a + 1] += dy * f; }
          for (let k = 0; k < 3; k++) { vel[a + k] = (vel[a + k] + (tg[a + k] - pos[a + k]) * 0.012) * 0.86; pos[a + k] += vel[a + k]; }
        }
        geo.attributes.position.needsUpdate = true;
        cloud.rotation.y += (st.px * 0.5 - cloud.rotation.y) * 0.06;
        cloud.rotation.x += (st.py * 0.3 - cloud.rotation.x) * 0.06;
        renderer.render(scene, camera);
        raf = requestAnimationFrame(frame);
      };
      if (reduced) renderer.render(scene, camera); else frame();
    });
    return () => { alive = false; cancelAnimationFrame(raf); cleanup.forEach((f) => f()); if (renderer) renderer.dispose(); };
  }, [reduced]);

  useEffect(() => { if (api.current) api.current.show(word); }, [word]);

  if (failed) return <div className="c4-words c4-words--off">{WORDS.join('. ')}.</div>;
  return <canvas ref={ref} className="c4-words" role="img" aria-label={`The word ${WORDS[word]} drawn in particles. Move the pointer to scatter them, click to burst.`} onClick={() => { if (api.current) api.current.burst(); onTap(); }} />;
}

export default function Together() {
  const [word, setWord] = useState(0);
  const [auto, setAuto] = useState(true);
  const reduced = useReducedMotion();
  useEffect(() => {
    if (!auto || reduced) return undefined;
    const id = setInterval(() => setWord((w) => (w + 1) % WORDS.length), 2800);
    return () => clearInterval(id);
  }, [auto, reduced]);

  const root = useRef(null);
  // Authored moment (beyond the particles): the tiles start scattered and come together, like the line says.
  useGSAP(() => {
    motion(() => {
      settle('.c4-hero-row > *', { delay: 0.5 });
      const dx = [-70, 80, -40, 0, 50, -80, 60, -50, 0, 40, 0], rot = [-4, 3, -2, 2, -3, 4, 2, -3, 3, -2, 1];
      gsap.from('.c4-b', { x: (i) => dx[i % 11], y: (i) => 60 + (i % 3) * 24, rotation: (i) => rot[i % 11], opacity: 0, duration: 0.95, ease: OUT, stagger: { each: 0.05, from: 'random' }, clearProps: 'transform,opacity', scrollTrigger: { trigger: '.c4-bento', start: 'top 82%', once: true } });
      countUp('.c4-b--fact b', '.c4-bento');
      // the closing line lights up word by word as the visitor arrives at it
      gsap.from('.c4-foot h2 span', { opacity: 0.14, stagger: 0.3, ease: 'none', scrollTrigger: { trigger: '.c4-foot', start: 'top 92%', end: 'bottom bottom', scrub: true } });
    });
  }, { scope: root });
  return (
    <div className="c4" ref={root}>
      <section className="c4-hero">
        <header className="c4-nav">
          <Logo className="c4-logo" />
          <nav aria-label="Main">
            <a href="https://ai-baithak.com/sessions" target="_blank" rel="noreferrer">Sessions</a>
            <a href="https://ai-baithak.com/team" target="_blank" rel="noreferrer">Team</a>
            <a href="https://ai-baithak.com/partners" target="_blank" rel="noreferrer">Partners</a>
          </nav>
          <RegisterLink className="c4-btn c4-btn--sm">Register</RegisterLink>
        </header>
        <ParticleWords word={word} onTap={() => setAuto(false)} />
        <div className="c4-hero-row">
          <div className="c4-word-tabs" role="group" aria-label="Choose the word">
            {WORDS.map((w, i) => (
              <button key={w} type="button" aria-pressed={i === word} onClick={() => { setWord(i); setAuto(false); }}>{w.charAt(0) + w.slice(1).toLowerCase()}.</button>
            ))}
          </div>
          <h1>Karachi’s free AI community, where you learn by making things with the people next to you.</h1>
          <RegisterLink className="c4-btn">Register for a seat <Arrow /></RegisterLink>
        </div>
      </section>

      <section className="c4-bento">
        <article className="c4-b c4-b--next">
          <p className="c4-k">Next session</p>
          <h2>{NEXT.title}</h2>
          <p className="c4-big">{NEXT.day} {NEXT.short} · {NEXT.time}</p>
          <p>{NEXT.venue}, {NEXT.area}</p>
          <Countdown className="c4-count" />
          <RegisterLink className="c4-btn c4-btn--acc">Save my seat <Arrow /></RegisterLink>
        </article>

        <article className="c4-b c4-b--photo">
          <img src={PHOTOS.group} alt="Everyone who came to a session, standing together for a group photo" loading="lazy" />
          <p>The Session 4 group photo</p>
        </article>

        {FACTS.map((f) => (
          <article key={f.l} className="c4-b c4-b--fact">
            <b>{f.v}</b>
            <span>{f.l}</span>
          </article>
        ))}

        <article className="c4-b c4-b--progs">
          <p className="c4-k">What we run</p>
          <ul>
            {PROGRAMS.map((p) => (
              <li key={p.name}>
                <span className={p.status === 'Running now' ? 'on' : ''}>{p.status}</span>
                <b>{p.name}</b>
                <p>{p.d}</p>
              </li>
            ))}
          </ul>
        </article>

        <article className="c4-b c4-b--who">
          <p className="c4-k">Who comes</p>
          <div>
            {AUDIENCE.map((a) => <span key={a.name}>{a.name}</span>)}
          </div>
          <p>No test at the door. Come to one and see.</p>
        </article>

        {PILLARS.map((p, i) => (
          <article key={p.name} className={'c4-b c4-b--pillar c4-b--p' + i}>
            <p className="c4-k">Built on</p>
            <h3>{p.name}</h3>
            <p>{p.d}</p>
          </article>
        ))}

        <article className="c4-b c4-b--partners">
          <p className="c4-k">Never paid for a room</p>
          <p className="c4-partner-list">{PARTNERS.join(' · ')}</p>
        </article>
      </section>

      <footer className="c4-foot">
        <h2><span>Come.</span> <span>Build.</span> <span>Together.</span></h2>
        <RegisterLink className="c4-btn">Register for a seat <Arrow /></RegisterLink>
        <p>Free every time · No experience needed · Bring a laptop if you have one</p>
      </footer>
    </div>
  );
}
