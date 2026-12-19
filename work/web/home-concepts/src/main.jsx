// The switcher around the concepts. Only the selected concept is mounted.
import React, { useEffect, useState } from 'react';
import { createRoot } from 'react-dom/client';
import Circle from './concepts/Circle';
import Wall from './concepts/Wall';
import Terminal from './concepts/Terminal';
import Together from './concepts/Together';
import Pass from './concepts/Pass';
import Final from './concepts/Final';

const CONCEPTS = [
  { id: 'seat', name: 'Pull up a seat', C: Circle, note: '3D room you can turn. Use the Session buttons to watch it fill, then find the empty cushion.' },
  { id: 'wall', name: 'The ideas wall', C: Wall, note: 'Drag the sticky notes, add your own, and move the pointer over the session posters.' },
  { id: 'terminal', name: 'Type it, build it', C: Terminal, note: 'A working terminal. Tap a chip or type a request; the preview builds the answer, including a game.' },
  { id: 'together', name: 'Come. Build. Together.', C: Together, note: 'The headline is 3,000 particles. Move the pointer through it, click to burst, pick a word.' },
  { id: 'pass', name: 'Your pass', C: Pass, note: 'Type your name, pick a spot on the floor, tilt the pass with the pointer and turn it over.' },
  { id: 'final', name: 'Ideas wall + session', C: Final, note: 'The combined design. Use the dark preview bar to see the page with and without a scheduled session.' },
];
const fromHash = () => Math.max(0, CONCEPTS.findIndex((c) => '#' + c.id === window.location.hash));

function App() {
  const [i, setI] = useState(fromHash);
  useEffect(() => {
    const on = () => setI(fromHash());
    window.addEventListener('hashchange', on);
    return () => window.removeEventListener('hashchange', on);
  }, []);
  const pick = (n) => { setI(n); try { window.location.hash = CONCEPTS[n].id; } catch (e) { /* hash is optional */ } window.scrollTo(0, 0); };
  const { C, note } = CONCEPTS[i];
  return (
    <>
      <div className="sw">
        <div className="sw-in">
          <p className="sw-title">AI Baithak <span>home page concepts</span></p>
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
