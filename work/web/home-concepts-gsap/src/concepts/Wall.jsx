// Concept 2 — "The ideas wall"
// A light poster-style page built around the sticky-note wall that stands at every session.
// Visitors drag the notes around and stick their own; session posters tilt in 3D under the pointer.
// Next.js: add 'use client'. Notes live in component state only (wire to a database to keep them).
import React, { useRef, useState } from 'react';
import { NEXT, SESSIONS, AUDIENCE, WAYS, WALL_QUOTE, PHOTOS, REGISTER_URL } from '../data';
import { useTilt } from '../hooks';
import { Logo, RegisterLink, Countdown, Arrow } from '../ui';
import { gsap, useGSAP, motion, unmask, settle, listIn, countUp, scrubTicker, OUT, prefersReduced, ScrollTrigger } from '../motion';

// a note never starts above the board: its fall is capped by the room above it (tape, scale and tilt included)
const drop = (i, el) => -Math.min(44, Math.max(0, el.offsetTop - 24));

const START_NOTES = [
  { id: 1, x: 4, y: 6, r: -4, c: 'y', t: WALL_QUOTE, by: 'left on the wall after a session' },
  { id: 2, x: 58, y: 4, r: 3, c: 'o', t: 'An app that reads my lecture slides and quizzes me before exams.', by: 'example idea' },
  { id: 3, x: 8, y: 54, r: -2, c: 'w', t: 'Can AI plan the cheapest bus route across Karachi?', by: 'example idea' },
  { id: 4, x: 66, y: 52, r: 5, c: 'y', t: 'A bot that answers my shop’s WhatsApp orders at night.', by: 'example idea' },
];

function IdeasWall() {
  const [notes, setNotes] = useState(START_NOTES);
  const [text, setText] = useState('');
  const wall = useRef(null);
  const drag = useRef(null);
  const fresh = useRef(false);
  // Authored moment: the notes get stuck on the wall one after another, each landing with a small slap.
  useGSAP(() => {
    motion(() => {
      const notes = gsap.utils.toArray('.c2-note');
      // short travel that starts inside the board; the paper is opaque almost at once so it never looks washed out
      gsap.from(notes, { y: drop, rotation: '+=10', scale: 1.1, duration: 0.45, ease: 'power3.out', stagger: 0.08, clearProps: 'transform', delay: 0.3 });
      gsap.from(notes, { opacity: 0, duration: 0.12, stagger: 0.08, clearProps: 'opacity', delay: 0.3 });
    });
  }, { scope: wall });
  // A note the visitor adds lands the same way, which confirms it went up.
  useGSAP(() => {
    if (!fresh.current) return;
    fresh.current = false;
    const el = wall.current.querySelector('.c2-note:last-of-type');
    motion(
      () => { gsap.from(el, { y: drop(0, el), scale: 1.2, rotation: '+=10', duration: 0.45, ease: 'power3.out', clearProps: 'transform' }); gsap.from(el, { opacity: 0, duration: 0.12, clearProps: 'opacity' }); },
      () => gsap.from(el, { opacity: 0, duration: 0.2, clearProps: 'opacity' }),
    );
  }, { dependencies: [notes.length], scope: wall });

  const onDown = (e, n) => {
    const r = wall.current.getBoundingClientRect();
    drag.current = { id: n.id, dx: e.clientX - r.left - (n.x / 100) * r.width, dy: e.clientY - r.top - (n.y / 100) * r.height };
    e.currentTarget.setPointerCapture(e.pointerId);
    setNotes((ns) => [...ns.filter((x) => x.id !== n.id), n]); // bring to front
  };
  const onMove = (e) => {
    const d = drag.current;
    if (!d) return;
    const r = wall.current.getBoundingClientRect();
    const x = Math.min(78, Math.max(0, ((e.clientX - r.left - d.dx) / r.width) * 100));
    const y = Math.min(72, Math.max(0, ((e.clientY - r.top - d.dy) / r.height) * 100));
    setNotes((ns) => ns.map((n) => (n.id === d.id ? { ...n, x, y } : n)));
  };
  const onUp = () => { drag.current = null; };
  const nudge = (e, n) => {
    const step = { ArrowLeft: [-3, 0], ArrowRight: [3, 0], ArrowUp: [0, -3], ArrowDown: [0, 3] }[e.key];
    if (!step) return;
    e.preventDefault();
    setNotes((ns) => ns.map((x) => (x.id === n.id ? { ...x, x: Math.min(78, Math.max(0, x.x + step[0])), y: Math.min(72, Math.max(0, x.y + step[1])) } : x)));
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
    <div className="c2-wallbox">
      <div className="c2-wall" ref={wall}>
        <span className="c2-wall-title">THE IDEAS WALL</span>
        {notes.map((n) => (
          <button
            key={n.id}
            type="button"
            className={'c2-note c2-note--' + n.c}
            style={{ '--x': n.x + '%', top: n.y + '%', '--r': n.r + 'deg' }}
            onPointerDown={(e) => onDown(e, n)}
            onPointerMove={onMove}
            onPointerUp={onUp}
            onPointerCancel={onUp}
            onKeyDown={(e) => nudge(e, n)}
            aria-label={`Sticky note: ${n.t}. Drag, or use the arrow keys, to move it.`}
          >
            <span>{n.t}</span>
            <small>{n.by}</small>
          </button>
        ))}
      </div>
      <form className="c2-add" onSubmit={add}>
        <label htmlFor="c2-idea">What should we build next?</label>
        <div>
          <input id="c2-idea" value={text} onChange={(e) => setText(e.target.value)} maxLength={90} placeholder="Write an idea and stick it on the wall" />
          <button type="submit">Stick it</button>
        </div>
      </form>
    </div>
  );
}

function Poster({ s }) {
  const tilt = useTilt(12);
  return (
    <article className="c2-poster" {...tilt}>
      <div className="c2-poster-in">
        <span className="c2-poster-n">{s.n}</span>
        <p>{s.kind} · {s.date}</p>
        <h3>{s.title}</h3>
        <small>{s.venue}</small>
      </div>
    </article>
  );
}

export default function Wall() {
  const topics = SESSIONS.map((s) => s.title);
  const root = useRef(null);
  useGSAP(() => {
    motion(() => {
      unmask('.c2-hero h1');
      settle('.c2-lede, .c2-cta');
      scrubTicker('.c2-ticker div', '.c2-ticker');
      listIn('.c2-poster', '.c2-posters', { y: 60, rotation: (i) => (i % 2 ? 3 : -3) });
      gsap.from('.c2-figure', { rotation: -9, y: 50, opacity: 0, duration: 0.8, ease: OUT, clearProps: 'transform,opacity', scrollTrigger: { trigger: '.c2-figure', start: 'top 85%', once: true } });
      listIn('.c2-who li', '.c2-who', { y: 0, x: 40 });
      listIn('.c2-ways a', '.c2-ways');
    });
  }, { scope: root });
  return (
    <div className="c2" ref={root}>
      <header className="c2-nav">
        <Logo className="c2-logo" />
        <nav aria-label="Main">
          <a href="https://ai-baithak.com/sessions" target="_blank" rel="noreferrer">Sessions</a>
          <a href="https://ai-baithak.com/gallery" target="_blank" rel="noreferrer">Gallery</a>
          <a href="https://ai-baithak.com/get-involved" target="_blank" rel="noreferrer">Get involved</a>
        </nav>
        <RegisterLink className="c2-btn">Register</RegisterLink>
      </header>

      <section className="c2-hero">
        <div className="c2-hero-copy">
          <p className="c2-tag">Karachi · every few weeks · free</p>
          <h1>Don’t learn<br />AI <em>alone.</em></h1>
          <p className="c2-lede">Bring an idea, a laptop if you have one, and an afternoon. Leave with something you built and people who will help you finish it.</p>
          <div className="c2-cta">
            <RegisterLink className="c2-btn c2-btn--big">Register for {NEXT.title} <Arrow /></RegisterLink>
            <p><b>{NEXT.day} {NEXT.short}</b> · {NEXT.time} · {NEXT.venue}</p>
          </div>
        </div>
        <IdeasWall />
      </section>

      <div className="c2-ticker" aria-hidden="true">
        <div>
          {[...topics, ...topics].map((t, i) => <span key={i}>{t}</span>)}
        </div>
      </div>

      <section className="c2-sec">
        <div className="c2-head">
          <h2>What we have built so far</h2>
          <p>Ten afternoons since May 2026. Move your pointer over a poster.</p>
        </div>
        <div className="c2-posters">
          {SESSIONS.slice(0, 8).map((s) => <Poster key={s.kind + s.title} s={s} />)}
        </div>
      </section>

      <section className="c2-sec c2-split">
        <figure className="c2-figure">
          <img src={PHOTOS.wall} alt="An attendee speaking beside the Ideas Wall banner at Session 3" loading="lazy" />
          <figcaption>The real wall, Session 3</figcaption>
        </figure>
        <div>
          <h2>Who is in the room</h2>
          <ul className="c2-who">
            {AUDIENCE.map((a, i) => (
              <li key={a.name}>
                <b>{a.name}</b>
                <span>{a.d}</span>
              </li>
            ))}
          </ul>
        </div>
      </section>

      <section className="c2-sec c2-next">
        <div>
          <p className="c2-tag c2-tag--dark">Next on the wall</p>
          <h2>{NEXT.title}<br />{NEXT.day} {NEXT.short}</h2>
          <p>{NEXT.time} PKT · {NEXT.venue}, {NEXT.area}</p>
        </div>
        <div className="c2-next-side">
          <Countdown className="c2-count" />
          <RegisterLink className="c2-btn c2-btn--big c2-btn--invert">Register, it’s free <Arrow /></RegisterLink>
        </div>
      </section>

      <section className="c2-sec">
        <div className="c2-head">
          <h2>Four ways in</h2>
          <p>Run by volunteers. Never paid for a venue. Every session free.</p>
        </div>
        <div className="c2-ways">
          {WAYS.map((w, i) => (
            <a key={w.name} href={i === 0 ? REGISTER_URL : 'https://ai-baithak.com/get-involved'} target="_blank" rel="noreferrer">
              <h3>{w.name}</h3>
              <p>{w.d}</p>
              <span>{w.cta} <Arrow /></span>
            </a>
          ))}
        </div>
      </section>

      <footer className="c2-foot">
        <Logo className="c2-logo" />
        <p>A free, in-person AI community in Karachi.</p>
      </footer>
    </div>
  );
}
