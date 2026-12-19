// Concept 3 — "Type it, build it"
// A developer-flavoured page. The hero is a working terminal: type a command (or tap a chip) and the
// preview pane on the right builds the answer, including a small playable game.
// Next.js: add 'use client'. No external libraries.
import React, { useEffect, useRef, useState } from 'react';
import { NEXT, SESSIONS, STEPS, WAYS, PROGRAMS, REGISTER_URL } from '../data';
import { useReducedMotion } from '../hooks';
import { Logo, RegisterLink, Countdown, Arrow } from '../ui';
import { gsap, useGSAP, motion, unmask, settle, listIn, countUp, scrubTicker, OUT, prefersReduced, ScrollTrigger } from '../motion';

const CHIPS = ['build me a game', 'next session', 'what is a baithak?', 'past sessions'];

function answer(raw) {
  const q = raw.trim().toLowerCase();
  if (!q) return null;
  if (q === 'help') return { lines: ['Try: build me a game · next session · what is a baithak? · past sessions · register · clear'], view: null };
  if (q === 'clear') return { clear: true };
  if (q.includes('game') || q.includes('build')) return { lines: ['Planning: a paddle, falling ideas, a score.', 'Writing game.js … done.', 'Running it in the preview. Move your pointer to play.'], view: 'game' };
  if (q.includes('next') || q.includes('when')) return { lines: [`${NEXT.title}: ${NEXT.day} ${NEXT.date}, ${NEXT.time} PKT.`, `${NEXT.venue}, ${NEXT.area}. Free.`], view: 'next' };
  if (q.includes('past') || q.includes('session') || q.includes('log')) return { lines: [`${SESSIONS.length} sessions since May 2026. Opening the log.`], view: 'log' };
  if (q.includes('register') || q.includes('join') || q.includes('seat')) return { lines: ['Registration is free. Opening the form link in the preview.'], view: 'register' };
  if (q.includes('baithak') || q.includes('what') || q.includes('who') || q.includes('about')) return { lines: ['A baithak is a sitting: one room, everyone talking.', 'Ours is a free, in-person AI community in Karachi.', 'You learn AI by building with it, next to other people.'], view: 'about' };
  return { lines: [`I don’t know “${raw.trim()}” yet. Type help to see what I can do.`], view: null };
}

function Game() {
  const ref = useRef(null);
  const [score, setScore] = useState(0);
  const [over, setOver] = useState(false);
  const [run, setRun] = useState(0);
  const [started, setStarted] = useState(false);
  const reduced = useReducedMotion();
  useEffect(() => {
    const cv = ref.current, ctx = cv.getContext('2d');
    const W = cv.width, H = cv.height;
    const st = { x: W / 2, drops: [], t: 0, score: 0, lives: 3, done: false };
    const toX = (clientX) => { const r = cv.getBoundingClientRect(); st.x = Math.min(W - 46, Math.max(46, ((clientX - r.left) / r.width) * W)); };
    const move = (e) => toX(e.clientX);
    const key = (e) => { if (e.key === 'ArrowLeft') st.x = Math.max(46, st.x - 34); if (e.key === 'ArrowRight') st.x = Math.min(W - 46, st.x + 34); };
    cv.addEventListener('pointermove', move);
    cv.addEventListener('keydown', key);
    let raf;
    const draw = () => {
      ctx.fillStyle = '#0b0f0c'; ctx.fillRect(0, 0, W, H);
      ctx.strokeStyle = '#15201a'; ctx.lineWidth = 1;
      for (let gx = 0; gx < W; gx += 32) { ctx.beginPath(); ctx.moveTo(gx, 0); ctx.lineTo(gx, H); ctx.stroke(); }
      st.drops.forEach((d) => { ctx.fillStyle = '#f7941d'; ctx.beginPath(); ctx.arc(d.x, d.y, 9, 0, 7); ctx.fill(); });
      ctx.fillStyle = '#f4efe4'; ctx.fillRect(st.x - 46, H - 26, 92, 10);
      ctx.fillStyle = '#8fd6a5'; ctx.font = '600 15px "JetBrains Mono", monospace';
      ctx.fillText('ideas caught ' + st.score, 14, 24);
      ctx.fillText('lives ' + '●'.repeat(st.lives), W - 110, 24);
    };
    const tick = () => {
      st.t += 1;
      if (st.t % 46 === 0) st.drops.push({ x: 30 + Math.random() * (W - 60), y: -10, v: 2.4 + Math.min(3.4, st.score * 0.12) });
      st.drops.forEach((d) => { d.y += d.v; });
      st.drops = st.drops.filter((d) => {
        if (d.y > H - 30 && d.y < H - 10 && Math.abs(d.x - st.x) < 54) { st.score += 1; setScore(st.score); return false; }
        if (d.y > H + 10) { st.lives -= 1; return false; }
        return true;
      });
      draw();
      if (st.lives <= 0) { st.done = true; setOver(true); return; }
      raf = requestAnimationFrame(tick);
    };
    setScore(0); setOver(false);
    if (reduced || !started) draw(); else tick();
    return () => { cancelAnimationFrame(raf); cv.removeEventListener('pointermove', move); cv.removeEventListener('keydown', key); };
  }, [run, reduced, started]);
  return (
    <div className="c3-game">
      <canvas ref={ref} width="560" height="330" tabIndex={0} aria-label="Mini game: move the paddle to catch falling ideas. Use the pointer or the arrow keys." />
      {!started && !reduced && (
        <div className="c3-game-over">
          <p>Catch the falling ideas with the paddle. Pointer or arrow keys.</p>
          <button type="button" onClick={() => setStarted(true)}>Play</button>
        </div>
      )}
      {over && (
        <div className="c3-game-over">
          <p>You caught {score}. At a session you would build this yourself.</p>
          <button type="button" onClick={() => setRun((r) => r + 1)}>Play again</button>
        </div>
      )}
      {reduced && <p className="c3-note">Animation is paused because your device asks for reduced motion.</p>}
    </div>
  );
}

function Preview({ view }) {
  if (view === 'game') return <Game />;
  if (view === 'next') return (
    <div className="c3-card">
      <p className="c3-k">next.session</p>
      <h3>{NEXT.title}</h3>
      <p>{NEXT.day} {NEXT.date} · {NEXT.time} PKT<br />{NEXT.venue}, {NEXT.area}</p>
      <Countdown className="c3-count" />
      <RegisterLink className="c3-btn">Register for a seat <Arrow /></RegisterLink>
    </div>
  );
  if (view === 'log') return (
    <ol className="c3-log">
      {SESSIONS.map((s) => <li key={s.kind + s.title}><span>{s.date}</span><b>{s.title}</b><i>{s.venue}</i></li>)}
    </ol>
  );
  if (view === 'register') return (
    <div className="c3-card">
      <p className="c3-k">register</p>
      <h3>Free, every time</h3>
      <p>Seats are limited. Register first; your pass arrives by email with a reminder the day before.</p>
      <RegisterLink className="c3-btn">Open the form <Arrow /></RegisterLink>
    </div>
  );
  return (
    <div className="c3-card">
      <p className="c3-k">about.md</p>
      <h3>One room, everyone building</h3>
      <ul>{STEPS.map((s) => <li key={s.k}><b>{s.k}.</b> {s.t}.</li>)}</ul>
    </div>
  );
}

function TerminalBox() {
  const [lines, setLines] = useState([
    { who: 'sys', t: 'AI Baithak, Karachi. Type a request the way you would at a session.' },
    { who: 'you', t: 'build me a game' },
    { who: 'ai', t: 'Planning: a paddle, falling ideas, a score.' },
    { who: 'ai', t: 'Writing game.js … done.' },
    { who: 'ai', t: 'Running it in the preview. Move your pointer to play.' },
  ]);
  const [view, setView] = useState('game');
  const [text, setText] = useState('');
  const body = useRef(null);
  const timers = useRef([]);
  const reduced = useReducedMotion();
  useEffect(() => () => timers.current.forEach(clearTimeout), []);
  useEffect(() => { if (body.current) body.current.scrollTop = body.current.scrollHeight; }, [lines]);
  const ide = useRef(null);
  const booted = useRef(false);
  // Authored moment: the terminal boots line by line, then the preview pane wipes in with the result.
  useGSAP(() => {
    motion(() => {
      gsap.from('.c3-l', { opacity: 0, x: -10, duration: 0.3, stagger: 0.16, delay: 0.2, clearProps: 'transform,opacity' });
    });
  }, { scope: ide });
  // Every new result wipes across the preview, so the pane visibly rebuilds for each request.
  useGSAP(() => {
    const first = !booted.current;
    booted.current = true;
    motion(
      () => gsap.fromTo('.c3-prev-body', { clipPath: 'inset(0 100% 0 0)' }, { clipPath: 'inset(0 0% 0 0)', duration: 0.6, ease: OUT, delay: first ? 1.0 : 0, clearProps: 'clipPath' }),
      () => gsap.from('.c3-prev-body', { opacity: 0, duration: 0.2, clearProps: 'opacity' }),
    );
  }, { dependencies: [view], scope: ide });

  const runCmd = (raw) => {
    const a = answer(raw);
    if (!a) return;
    if (a.clear) { setLines([]); return; }
    setLines((l) => [...l, { who: 'you', t: raw.trim() }]);
    a.lines.forEach((t, i) => {
      const add = () => setLines((l) => [...l, { who: 'ai', t }]);
      if (reduced) add(); else timers.current.push(setTimeout(add, 320 * (i + 1)));
    });
    if (a.view) { if (reduced) setView(a.view); else timers.current.push(setTimeout(() => setView(a.view), 320 * a.lines.length)); }
  };
  const submit = (e) => { e.preventDefault(); runCmd(text); setText(''); };

  return (
    <div className="c3-ide" ref={ide}>
      <div className="c3-term">
        <div className="c3-bar"><i /><i /><i /><span>baithak — zsh</span></div>
        <div className="c3-body" ref={body} aria-live="polite">
          {lines.map((l, i) => <p key={i} className={'c3-l c3-l--' + l.who}><span>{l.who === 'you' ? '>' : l.who === 'ai' ? '✓' : '#'}</span>{l.t}</p>)}
        </div>
        <form className="c3-in" onSubmit={submit}>
          <label htmlFor="c3-cmd">&gt;</label>
          <input id="c3-cmd" value={text} onChange={(e) => setText(e.target.value)} placeholder="type here, or tap a chip below" autoComplete="off" spellCheck="false" />
          <button type="submit">run</button>
        </form>
        <div className="c3-chips">
          {CHIPS.map((c) => <button key={c} type="button" onClick={() => runCmd(c)}>{c}</button>)}
        </div>
      </div>
      <div className="c3-prev">
        <div className="c3-bar"><span>preview</span></div>
        <div className="c3-prev-body"><Preview view={view} /></div>
      </div>
    </div>
  );
}

export default function Terminal() {
  const root = useRef(null);
  useGSAP(() => {
    motion(() => {
      unmask('.c3-hero h1');
      settle('.c3-lede');
      listIn('.c3-steps > div', '.c3-steps');
      listIn('.c3-log--wide li', '.c3-log--wide', { y: 0, x: -24, duration: 0.4, stagger: 0.04 });
      listIn('.c3-progs > div', '.c3-progs');
      listIn('.c3-ways a', '.c3-ways', { y: 0, x: -24, duration: 0.4 });
    });
  }, { scope: root });
  return (
    <div className="c3" ref={root}>
      <header className="c3-nav">
        <Logo className="c3-logo" />
        <nav aria-label="Main">
          <a href="https://ai-baithak.com/sessions" target="_blank" rel="noreferrer">~/sessions</a>
          <a href="https://ai-baithak.com/play" target="_blank" rel="noreferrer">~/play</a>
          <a href="https://ai-baithak.com/get-involved" target="_blank" rel="noreferrer">~/get-involved</a>
        </nav>
        <RegisterLink className="c3-btn c3-btn--sm">register</RegisterLink>
      </header>

      <section className="c3-hero">
        <p className="c3-k">free · in person · karachi</p>
        <h1>You type it.<br />It gets <em>built.</em><br />You ship it.</h1>
        <p className="c3-lede">That is a session at AI Baithak. People sit together, ask AI for real things, and learn what to do when it gets them wrong. Try it here first.</p>
        <TerminalBox />
      </section>

      <section className="c3-sec">
        <h2><span>01</span> How an afternoon runs</h2>
        <div className="c3-steps">
          {STEPS.map((s, i) => (
            <div key={s.k}>
              <p className="c3-k">step {i + 1} · {s.k.toLowerCase()}</p>
              <h3>{s.t}</h3>
              <p>{s.d}</p>
            </div>
          ))}
        </div>
      </section>

      <section className="c3-sec">
        <h2><span>02</span> git log --sessions</h2>
        <ol className="c3-log c3-log--wide">
          {SESSIONS.map((s, i) => (
            <li key={s.kind + s.title}><span>{s.date} 2026</span><b>{s.title}</b><i>{s.venue}</i><em>{i === 0 ? 'HEAD' : s.kind.toLowerCase()}</em></li>
          ))}
        </ol>
      </section>

      <section className="c3-sec">
        <h2><span>03</span> What is running</h2>
        <div className="c3-progs">
          {PROGRAMS.map((p) => (
            <div key={p.name}>
              <p className={'c3-status' + (p.status === 'Running now' ? ' c3-status--on' : '')}>{p.status}</p>
              <h3>{p.name}</h3>
              <p>{p.d}</p>
            </div>
          ))}
        </div>
      </section>

      <section className="c3-sec">
        <h2><span>04</span> Contribute</h2>
        <div className="c3-ways">
          {WAYS.map((w, i) => (
            <a key={w.name} href={i === 0 ? REGISTER_URL : 'https://ai-baithak.com/get-involved'} target="_blank" rel="noreferrer">
              <b>{w.name}</b><span>{w.d}</span><i><Arrow /></i>
            </a>
          ))}
        </div>
      </section>

      <footer className="c3-foot">
        <p className="c3-k">$ baithak join --session 9</p>
        <h2>{NEXT.day} {NEXT.date}, {NEXT.time}</h2>
        <p>{NEXT.venue}, {NEXT.area}. Free, no experience needed, bring a laptop if you have one.</p>
        <RegisterLink className="c3-btn">Register for a seat <Arrow /></RegisterLink>
      </footer>
    </div>
  );
}
