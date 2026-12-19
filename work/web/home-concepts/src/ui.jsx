import React from 'react';
import { NEXT, REGISTER_URL } from './data';
import { useCountdown, pad } from './hooks';

// The AI Baithak wordmark. The <symbol id="lg"> is injected once by the page (see build.cjs);
// in the Next.js app this would be an imported SVG component.
export function Logo({ className, label = 'AI Baithak' }) {
  return (
    <svg className={className} viewBox="0 0 2807 880" role="img" aria-label={label}>
      <use href="#lg" />
    </svg>
  );
}

export function RegisterLink({ className, children = 'Register for a seat' }) {
  return (
    <a className={className} href={REGISTER_URL} target="_blank" rel="noreferrer">
      {children}
    </a>
  );
}

export function Countdown({ className }) {
  const c = useCountdown(NEXT.iso);
  const cells = [['days', c.days], ['hours', c.hours], ['min', c.mins], ['sec', c.secs]];
  return (
    <div className={className} role="timer" aria-label={`Starts in ${c.days} days and ${c.hours} hours`}>
      {cells.map(([l, v]) => (
        <div key={l}>
          <b>{pad(v)}</b>
          <span>{l}</span>
        </div>
      ))}
    </div>
  );
}

export const Arrow = () => (
  <svg viewBox="0 0 24 24" width="1em" height="1em" fill="none" stroke="currentColor" strokeWidth="2.4" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
    <path d="M5 12h14M13 6l6 6-6 6" />
  </svg>
);
