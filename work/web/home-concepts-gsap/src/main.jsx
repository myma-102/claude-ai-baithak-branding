// The switcher around the concepts. Only the selected concept is mounted.
import React, { useEffect, useState } from 'react';
import { createRoot } from 'react-dom/client';
import Circle from './concepts/Circle';
import Wall from './concepts/Wall';
import Terminal from './concepts/Terminal';
import Together from './concepts/Together';
import Pass from './concepts/Pass';
import Final from './concepts/Final';
import { ScrollTrigger } from './motion';

const CONCEPTS = [
  { id: 'seat', name: 'Pull up a seat', C: Circle, note: 'The headline unmasks as the room fills. Use the Session buttons (the highlight slides between them) and drag the room.' },
  { id: 'wall', name: 'The ideas wall', C: Wall, note: 'Notes get stuck on the wall on load; add your own and watch it land. The ticker moves as you scroll.' },
  { id: 'terminal', name: 'Type it, build it', C: Terminal, note: 'The terminal boots line by line. Tap a chip or type a request and the preview wipes in with the answer.' },
  { id: 'together', name: 'Come. Build. Together.', C: Together, note: 'Particle headline as before. Scroll down: the tiles come together and the closing line lights up word by word.' },
  { id: 'pass', name: 'Your pass', C: Pass, note: 'The pass prints itself on load. Pick a cushion and the spot stamps onto the pass; tilt it and turn it over.' },
  { id: 'final', name: 'Ideas wall + session', C: Final, note: 'Move the pointer across the particle sphere: the points part around it and light up, and the sphere leans toward you. Scroll and it opens out behind the page. “Look” in the dark bar switches between Night and Paper.' },
];
// Concept 6 is the one being worked on, so it opens first; the others stay one tab away.
const fromHash = () => { const i = CONCEPTS.findIndex((c) => '#' + c.id === window.location.hash); return i < 0 ? CONCEPTS.length - 1 : i; };

function App() {
  const [i, setI] = useState(fromHash);
  useEffect(() => {
    const on = () => setI(fromHash());
    window.addEventListener('hashchange', on);
    return () => window.removeEventListener('hashchange', on);
  }, []);
  // Photos load lazily and change the page height; keep the scroll triggers measured against the real layout.
  useEffect(() => {
    let id;
    const ro = new ResizeObserver(() => { clearTimeout(id); id = setTimeout(() => ScrollTrigger.refresh(), 200); });
    ro.observe(document.body);
    return () => { clearTimeout(id); ro.disconnect(); };
  }, []);
  const pick = (n) => { setI(n); try { window.location.hash = CONCEPTS[n].id; } catch (e) { /* hash is optional */ } window.scrollTo(0, 0); };
  const { C, note } = CONCEPTS[i];
  return (
    <>
      <div className="sw">
        <div className="sw-in">
          <p className="sw-title">AI Baithak <span>home page concepts, in motion</span></p>
          <div className="sw-tabs" role="tablist" aria-label="Concepts">
            {CONCEPTS.map((c, n) => (
              <button key={c.id} id={'tab-' + c.id} type="button" role="tab" aria-selected={n === i} aria-controls="concept" onClick={() => pick(n)}>
                <b>{n + 1}</b>{c.name}
              </button>
            ))}
          </div>
        </div>
        <p className="sw-note"><b>Try it:</b> {note}</p>
      </div>
      <main id="concept" role="tabpanel" aria-labelledby={'tab-' + CONCEPTS[i].id}>
        <C key={CONCEPTS[i].id} />
      </main>
    </>
  );
}

createRoot(document.getElementById('root')).render(<App />);
