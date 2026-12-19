// Concept 5 — "Your pass"
// An event-first page: everything points at the next session. The hero is a 3D pass that tilts with the
// pointer, flips over, and prints the visitor's name and chosen spot as they type and pick.
// Next.js: add 'use client'. CSS 3D only, no libraries.
import React, { useState } from 'react';
import { NEXT, SESSIONS, STEPS, FACTS, PARTNERS, PHOTOS } from '../data';
import { useTilt } from '../hooks';
import { Logo, RegisterLink, Countdown, Arrow } from '../ui';

const SPOTS = (() => {
  const out = [];
  [[8, 62, 'A'], [14, 104, 'B']].forEach(([n, r, row]) => {
    for (let i = 0; i < n; i++) {
      const a = (i / n) * Math.PI * 2 - Math.PI / 2 + (row === 'B' ? 0.22 : 0);
      out.push({ id: row + (i + 1), x: 130 + Math.cos(a) * r, y: 130 + Math.sin(a) * r });
    }
  });
  return out;
})();

function PassCard({ name, spot, flipped, onFlip }) {
  const tilt = useTilt(13);
  return (
    <div className="c5-stage" {...tilt}>
      <button type="button" className={'c5-pass' + (flipped ? ' is-flipped' : '')} onClick={onFlip} aria-label={flipped ? 'Pass, back side. Activate to turn it over.' : 'Pass, front side. Activate to turn it over.'}>
        <span className="c5-face c5-front">
          <span className="c5-pass-top">
            <Logo className="c5-pass-logo" label="" />
            <span className="c5-free">FREE</span>
          </span>
          <span className="c5-pass-title">{NEXT.title.toUpperCase()}</span>
          <span className="c5-pass-rows">
            <span><i>Date</i><b>{NEXT.day}, {NEXT.date}</b></span>
            <span><i>Time</i><b>{NEXT.time} PKT</b></span>
            <span><i>Venue</i><b>{NEXT.venue}</b></span>
          </span>
          <span className="c5-pass-cut" aria-hidden="true" />
          <span className="c5-pass-who">
            <span><i>Name</i><b className="c5-name">{name || 'Your name here'}</b></span>
            <span><i>Spot</i><b>{spot || 'Any'}</b></span>
          </span>
          <span className="c5-sheen" aria-hidden="true" />
        </span>
        <span className="c5-face c5-back">
          <span className="c5-back-h">BRING</span>
          <span className="c5-back-list">
            <span>A laptop, if you have one</span>
            <span>One thing you want to build</span>
            <span>Questions, including the basic ones</span>
          </span>
          <span className="c5-bars" aria-hidden="true" />
          <span className="c5-back-foot">Sample pass. The real one arrives by email after you register.</span>
        </span>
      </button>
    </div>
  );
}

export default function Pass() {
  const [name, setName] = useState('');
  const [spot, setSpot] = useState('');
  const [flipped, setFlipped] = useState(false);
  return (
    <div className="c5">
      <header className="c5-nav">
        <Logo className="c5-logo" />
        <nav aria-label="Main">
          <a href="https://ai-baithak.com/sessions" target="_blank" rel="noreferrer">Sessions</a>
          <a href="https://ai-baithak.com/about" target="_blank" rel="noreferrer">About</a>
          <a href="https://ai-baithak.com/verify" target="_blank" rel="noreferrer">Verify a certificate</a>
        </nav>
        <RegisterLink className="c5-btn c5-btn--sm">Register</RegisterLink>
      </header>

      <section className="c5-hero">
        <div className="c5-hero-copy">
          <p className="c5-k">Next session · {NEXT.area}</p>
          <h1>{NEXT.short.split(' ')[0]}<span>{NEXT.short.split(' ')[1]}</span></h1>
          <p className="c5-sub">{NEXT.day} afternoon, {NEXT.time}. One room in Karachi, laptops open, everyone building with AI.</p>
          <Countdown className="c5-count" />
          <form className="c5-form" onSubmit={(e) => e.preventDefault()}>
            <label htmlFor="c5-name">Try your name on the pass</label>
            <input id="c5-name" value={name} onChange={(e) => setName(e.target.value)} maxLength={26} placeholder="Type your name" autoComplete="off" />
          </form>
          <div className="c5-cta">
            <RegisterLink className="c5-btn">Get the real pass <Arrow /></RegisterLink>
            <button type="button" className="c5-ghost" onClick={() => setFlipped((f) => !f)}>Turn the pass over</button>
          </div>
        </div>
        <PassCard name={name} spot={spot} flipped={flipped} onFlip={() => setFlipped((f) => !f)} />
      </section>

      <section className="c5-floor">
        <div className="c5-floor-copy">
          <p className="c5-k">The floor</p>
          <h2>Pick a spot.</h2>
          <p>There are no rows and no back of the class. Everyone sits around the same screen. Tap a cushion and it prints on your pass.</p>
          <p className="c5-small">Just for fun: seating on the day is open.</p>
          <p className="c5-picked" aria-live="polite">{spot ? `Spot ${spot} is on your pass.` : 'No spot picked yet.'}</p>
        </div>
        <svg className="c5-map" viewBox="0 0 260 260" role="group" aria-label="Seating circle">
          <circle cx="130" cy="130" r="118" className="c5-rug" />
          <rect x="108" y="116" width="44" height="28" rx="5" className="c5-screen" />
          <text x="130" y="134" textAnchor="middle" className="c5-screen-t">SCREEN</text>
          {SPOTS.map((s) => (
            <g key={s.id}>
              <circle
                cx={s.x} cy={s.y} r="12.5" tabIndex={0} role="button" aria-pressed={spot === s.id} aria-label={`Spot ${s.id}`}
                className={'c5-spot' + (spot === s.id ? ' is-on' : '')}
                onClick={() => setSpot(s.id)}
                onKeyDown={(e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); setSpot(s.id); } }}
              />
              <text x={s.x} y={s.y + 3.2} textAnchor="middle" className="c5-spot-t">{s.id}</text>
            </g>
          ))}
        </svg>
      </section>

      <section className="c5-day">
        <p className="c5-k">The afternoon</p>
        <h2>What you are signing up for</h2>
        <ol>
          {STEPS.map((s, i) => (
            <li key={s.k}>
              <span>{i + 1}</span>
              <h3>{s.t}</h3>
              <p>{s.d}</p>
            </li>
          ))}
        </ol>
      </section>

      <section className="c5-proof">
        <img src={PHOTOS.laptop} alt="An attendee running a game they built on a laptop at Session 8" loading="lazy" />
        <div>
          <p className="c5-k">Since May 2026</p>
          <div className="c5-facts">
            {FACTS.map((f) => <p key={f.l}><b>{f.v}</b><span>{f.l}</span></p>)}
          </div>
          <ul className="c5-last">
            {SESSIONS.slice(0, 4).map((s) => <li key={s.kind + s.title}><span>{s.date}</span><b>{s.title}</b><i>{s.venue}</i></li>)}
          </ul>
          <a className="c5-link" href="https://ai-baithak.com/sessions" target="_blank" rel="noreferrer">See all ten <Arrow /></a>
        </div>
      </section>

      <footer className="c5-foot">
        <div>
          <h2>Seats are limited.<br />The price is not.</h2>
          <RegisterLink className="c5-btn">Register for {NEXT.title} <Arrow /></RegisterLink>
        </div>
        <p>Rooms lent by {PARTNERS.slice(0, 5).join(', ')} and more.</p>
      </footer>
    </div>
  );
}
