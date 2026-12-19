// Concept 1 — "Pull up a seat"
// A dark, immersive page. The hero is a 3D baithak (three.js): a circle of floor cushions that fills up
// as the community grows, with one empty seat left for the visitor. Drag to turn the room.
// Next.js: add 'use client' at the top and load <BaithakScene/> with next/dynamic({ ssr: false }).
import React, { useEffect, useRef, useState } from 'react';
import * as THREE from 'three';
import { NEXT, SESSIONS, STEPS, PARTNERS, PHOTOS } from '../data';
import { useReducedMotion } from '../hooks';
import { Logo, RegisterLink, Countdown, Arrow } from '../ui';
import { gsap, useGSAP, motion, unmask, settle, listIn, countUp, scrubTicker, OUT, prefersReduced, ScrollTrigger } from '../motion';

const STOPS = [
  { id: 'first', label: 'Session 1', when: 'May 2026', seats: 5, line: 'Five people and one conversation. No stage, no mic.' },
  { id: 'sixth', label: 'Session 6', when: 'September 2026', seats: 56, line: 'A full lecture hall at the University of Karachi.' },
  { id: 'next', label: 'Session 9', when: NEXT.short, seats: 56, yours: true, line: 'One cushion is still empty. That one is yours.' },
];
const RINGS = [[5, 2.2], [11, 3.5], [17, 4.8], [23, 6.1]];

function BaithakScene({ seats, yours }) {
  const canvasRef = useRef(null);
  const api = useRef(null);
  const reduced = useReducedMotion();
  const [failed, setFailed] = useState(false);

  useEffect(() => {
    const el = canvasRef.current;
    let renderer;
    try {
      renderer = new THREE.WebGLRenderer({ canvas: el, antialias: true, alpha: true });
    } catch (e) {
      setFailed(true);
      return undefined;
    }
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(36, 1, 0.1, 100);
    const room = new THREE.Group();
    scene.add(room);
    scene.add(new THREE.HemisphereLight(0xfff2dd, 0x120e0a, 0.5));
    const sun = new THREE.DirectionalLight(0xffffff, 0.4);
    sun.position.set(4, 9, 6);
    scene.add(sun);

    // the rug, its rings and the lamp in the middle
    const rug = new THREE.Mesh(new THREE.CircleGeometry(7.4, 72), new THREE.MeshStandardMaterial({ color: 0x1a1511, roughness: 1 }));
    rug.rotation.x = -Math.PI / 2;
    room.add(rug);
    RINGS.forEach(([, r]) => {
      const ring = new THREE.Mesh(new THREE.RingGeometry(r - 0.012, r + 0.012, 120), new THREE.MeshBasicMaterial({ color: 0xf7941d, transparent: true, opacity: 0.28 }));
      ring.rotation.x = -Math.PI / 2;
      ring.position.y = 0.01;
      room.add(ring);
    });
    const lamp = new THREE.Mesh(new THREE.SphereGeometry(0.26, 24, 16), new THREE.MeshBasicMaterial({ color: 0xf7941d }));
    lamp.position.y = 0.7;
    const halo = new THREE.Mesh(new THREE.SphereGeometry(0.62, 24, 16), new THREE.MeshBasicMaterial({ color: 0xf7941d, transparent: true, opacity: 0.13 }));
    halo.position.y = 0.7;
    const glow = new THREE.PointLight(0xf7941d, 1.1, 13, 1.6);
    glow.position.y = 1.0;
    room.add(lamp, halo, glow);

    // seats: a cushion, an abstract person, and a laptop for every third one
    const cushionColors = [0xf7941d, 0x2e2823, 0xf4efe4, 0x3b332c];
    const bodyMat = new THREE.MeshStandardMaterial({ color: 0xd9d2c3, roughness: 1 });
    const screenMat = new THREE.MeshBasicMaterial({ color: 0xcfe9ff });
    const lapMat = new THREE.MeshStandardMaterial({ color: 0x8b8f98, roughness: 0.5 });
    const seatsList = [];
    let index = 0;
    RINGS.forEach(([n, r], ri) => {
      for (let i = 0; i < n; i++) {
        const a = (i / n) * Math.PI * 2 + ri * 0.31;
        const g = new THREE.Group();
        g.position.set(Math.cos(a) * r, 0, Math.sin(a) * r);
        g.rotation.y = -a + Math.PI / 2; // face the lamp
        const cushionMat = new THREE.MeshStandardMaterial({ color: cushionColors[(i + ri) % 4], roughness: 0.85, emissive: 0x000000 });
        const cushion = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.46, 0.16, 22), cushionMat);
        cushion.position.y = 0.08;
        const person = new THREE.Group();
        const body = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.3, 0.6, 14), bodyMat);
        body.position.y = 0.46;
        const head = new THREE.Mesh(new THREE.SphereGeometry(0.17, 18, 14), bodyMat);
        head.position.y = 0.92;
        person.add(body, head);
        if (index % 3 === 0) {
          const base = new THREE.Mesh(new THREE.BoxGeometry(0.34, 0.02, 0.24), lapMat);
          base.position.set(0, 0.2, -0.5);
          const screen = new THREE.Mesh(new THREE.BoxGeometry(0.34, 0.22, 0.015), screenMat);
          screen.position.set(0, 0.31, -0.62);
          screen.rotation.x = 0.25;
          person.add(base, screen);
        }
        g.add(cushion, person);
        g.scale.setScalar(0.0001);
        person.scale.setScalar(0.0001);
        room.add(g);
        seatsList.push({ g, person, cushionMat, seatT: 0, personT: 0, delay: 0 });
        index++;
      }
    });
    // the visitor's seat: the inner-ring cushion nearest the camera once the room has settled
    const YOURS = 1;

    const state = { dist: 8.2, distT: 8.2, yaw: 0.4, drag: null, px: 0, py: 0, yours: false };
    api.current = {
      set(count, isYours) {
        state.yours = isYours;
        state.distT = count <= 5 ? 8.2 : 14.6;
        seatsList.forEach((s, i) => {
          s.seatT = i < count ? 1 : 0;
          s.personT = i < count && !(isYours && i === YOURS) ? 1 : 0;
          s.delay = i * 0.9; // frames, so the room fills ring by ring
          s.cushionMat.emissive.setHex(isYours && i === YOURS ? 0xf7941d : 0x000000);
        });
      },
    };

    const resize = () => {
      const w = el.clientWidth, h = el.clientHeight;
      if (!w || !h) return;
      renderer.setSize(w, h, false);
      camera.aspect = w / h;
      // on wide screens the room sits to the right, clear of the headline
      if (w > 900) camera.setViewOffset(w, h, -w * 0.21, -h * 0.02, w, h); else camera.clearViewOffset();
      camera.updateProjectionMatrix();
    };
    const ro = new ResizeObserver(resize);
    ro.observe(el);
    resize();

    const down = (e) => { state.drag = { x: e.clientX, yaw: state.yaw }; el.setPointerCapture(e.pointerId); };
    const move = (e) => {
      const r = el.getBoundingClientRect();
      state.px = (e.clientX - r.left) / r.width - 0.5;
      state.py = (e.clientY - r.top) / r.height - 0.5;
      if (state.drag) state.yaw = state.drag.yaw + (e.clientX - state.drag.x) * 0.008;
    };
    const up = () => { state.drag = null; };
    el.addEventListener('pointerdown', down);
    el.addEventListener('pointermove', move);
    el.addEventListener('pointerup', up);
    el.addEventListener('pointercancel', up);

    let raf, t = 0;
    const frame = () => {
      t += 1;
      if (!reduced && !state.drag) state.yaw += 0.0016;
      room.rotation.y = state.yaw;
      state.dist += (state.distT - state.dist) * 0.05;
      camera.position.set(state.px * 1.2, state.dist * 0.5 - state.py * 0.8, state.dist);
      camera.lookAt(0, 0.5, 0);
      seatsList.forEach((s, i) => {
        if (s.delay > 0) { s.delay -= 1; return; }
        const a = s.g.scale.x + (Math.max(s.seatT, 0.0001) - s.g.scale.x) * 0.14;
        s.g.scale.setScalar(a);
        const b = s.person.scale.x + (Math.max(s.personT, 0.0001) - s.person.scale.x) * 0.14;
        s.person.scale.setScalar(b);
        if (state.yours && i === YOURS) s.cushionMat.emissiveIntensity = 0.55 + Math.sin(t * 0.07) * 0.35;
      });
      halo.scale.setScalar(1 + Math.sin(t * 0.03) * 0.06);
      renderer.render(scene, camera);
      raf = requestAnimationFrame(frame);
    };
    api.current.set(seats, yours);
    frame();
    return () => {
      cancelAnimationFrame(raf);
      ro.disconnect();
      el.removeEventListener('pointerdown', down);
      el.removeEventListener('pointermove', move);
      el.removeEventListener('pointerup', up);
      el.removeEventListener('pointercancel', up);
      renderer.dispose();
    };
  }, [reduced]);

  useEffect(() => {
    if (api.current) api.current.set(seats, yours);
  }, [seats, yours]);

  if (failed) return <div className="c1-scene c1-scene--off">The 3D room needs WebGL, which this browser has switched off.</div>;
  return <canvas ref={canvasRef} className="c1-scene" role="img" aria-label="A 3D circle of floor cushions around a lamp. Drag to turn the room." />;
}

export default function Circle() {
  const [stop, setStop] = useState(2);
  const s = STOPS[stop];
  const root = useRef(null);
  const tabs = useRef(null);
  // Authored moment: the headline unmasks while the room fills behind it. Lists arrive as lists.
  useGSAP(() => {
    motion(() => {
      unmask('.c1-hero h1');
      settle('.c1-hero-copy .c1-eyebrow, .c1-lede, .c1-cta');
      gsap.from('.c1-stops', { y: 30, opacity: 0, duration: 0.6, ease: OUT, delay: 0.5, clearProps: 'transform,opacity' });
      listIn('.c1-steps li', '.c1-steps');
      listIn('.c1-photos img', '.c1-photos', { y: 0, opacity: 1, clipPath: 'inset(100% 0 0 0)', duration: 0.9 });
      gsap.from('.c1-rail article', { x: 90, opacity: 0, duration: 0.65, ease: OUT, stagger: 0.05, clearProps: 'transform,opacity', scrollTrigger: { trigger: '.c1-rail', start: 'top 88%', once: true } });
    });
  }, { scope: root });
  // The highlight slides between the three stops, so the change of room reads as one continuous move.
  useGSAP(() => {
    const btn = tabs.current.querySelectorAll('button')[stop], ind = tabs.current.querySelector('.c1-stop-ind');
    const to = { x: btn.offsetLeft, width: btn.offsetWidth };
    if (!ind.dataset.placed || prefersReduced()) { gsap.set(ind, to); ind.dataset.placed = '1'; } else gsap.to(ind, { ...to, duration: 0.45, ease: OUT });
  }, { dependencies: [stop], scope: root });
  return (
    <div className="c1" ref={root}>
      <header className="c1-nav">
        <Logo className="c1-logo" />
        <nav aria-label="Main">
          <a href="https://ai-baithak.com/sessions" target="_blank" rel="noreferrer">Sessions</a>
          <a href="https://ai-baithak.com/about" target="_blank" rel="noreferrer">About</a>
          <a href="https://ai-baithak.com/get-involved" target="_blank" rel="noreferrer">Get involved</a>
        </nav>
        <RegisterLink className="c1-btn c1-btn--sm">Register</RegisterLink>
      </header>

      <section className="c1-hero">
        <BaithakScene seats={s.seats} yours={!!s.yours} />
        <div className="c1-hero-copy">
          <p className="c1-eyebrow">Free · in person · Karachi</p>
          <h1>Pull up<br />a seat.</h1>
          <p className="c1-lede">AI Baithak is a room where people learn AI by building with it, side by side. No fee, no experience needed, no lecture.</p>
          <div className="c1-cta">
            <RegisterLink className="c1-btn">Register for a seat <Arrow /></RegisterLink>
            <span className="c1-hint">Drag the room to turn it</span>
          </div>
        </div>
        <div className="c1-stops" role="group" aria-label="See how the room grew">
          <div className="c1-stop-tabs" ref={tabs}>
            <i className="c1-stop-ind" aria-hidden="true" />
            {STOPS.map((x, i) => (
              <button key={x.id} type="button" aria-pressed={i === stop} onClick={() => setStop(i)}>
                <b>{x.label}</b>
                <span>{x.when}</span>
              </button>
            ))}
          </div>
          <p className="c1-stop-line" aria-live="polite">{s.line}</p>
        </div>
      </section>

      <section className="c1-next">
        <div className="c1-wrap c1-next-grid">
          <div>
            <p className="c1-eyebrow">Next baithak</p>
            <h2>{NEXT.title}</h2>
            <p className="c1-next-topic">{NEXT.topic}</p>
          </div>
          <dl className="c1-next-facts">
            <div><dt>When</dt><dd>{NEXT.day}, {NEXT.date}<br />{NEXT.time} PKT</dd></div>
            <div><dt>Where</dt><dd>{NEXT.venue}<br />{NEXT.area}</dd></div>
            <div><dt>Cost</dt><dd>Free, as always</dd></div>
          </dl>
          <div className="c1-next-side">
            <Countdown className="c1-count" />
            <RegisterLink className="c1-btn">Save my seat <Arrow /></RegisterLink>
          </div>
        </div>
      </section>

      <section className="c1-how">
        <div className="c1-wrap">
          <p className="c1-eyebrow">What happens in the room</p>
          <h2>Three hours, three parts.</h2>
          <ol className="c1-steps">
            {STEPS.map((x) => (
              <li key={x.k}>
                <span>{x.k}</span>
                <h3>{x.t}</h3>
                <p>{x.d}</p>
              </li>
            ))}
          </ol>
          <div className="c1-photos">
            <img src={PHOTOS.room} alt="Attendees sitting on the floor with laptops at a session" loading="lazy" />
            <img src={PHOTOS.help} alt="A volunteer helping attendees at their laptops" loading="lazy" />
            <img src={PHOTOS.hands} alt="A group activity at Session 8, everyone standing in a circle" loading="lazy" />
          </div>
        </div>
      </section>

      <section className="c1-past">
        <div className="c1-wrap">
          <p className="c1-eyebrow">Every baithak so far</p>
          <h2>Ten rooms since May.</h2>
        </div>
        <div className="c1-rail" tabIndex={0} aria-label="Past sessions, scroll sideways">
          {SESSIONS.map((x) => (
            <article key={x.kind + x.title}>
              <span className="c1-rail-n">{x.n}</span>
              <p className="c1-rail-kind">{x.kind} · {x.date}</p>
              <h3>{x.title}</h3>
              <p className="c1-rail-venue">{x.venue}</p>
            </article>
          ))}
        </div>
        <div className="c1-wrap c1-partners">
          <span>Rooms lent by</span>
          {PARTNERS.map((p) => <b key={p}>{p}</b>)}
        </div>
      </section>

      <footer className="c1-foot">
        <div className="c1-wrap">
          <h2>The cushion is waiting.</h2>
          <p>Seats are limited, so register first. We email you your pass and a reminder the day before.</p>
          <RegisterLink className="c1-btn">Register for a seat <Arrow /></RegisterLink>
        </div>
      </footer>
    </div>
  );
}
