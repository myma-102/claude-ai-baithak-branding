import { useEffect, useRef, useState } from 'react';

// Days, hours, minutes and seconds until an ISO date.
export function useCountdown(iso) {
  const [now, setNow] = useState(() => Date.now());
  useEffect(() => {
    const id = setInterval(() => setNow(Date.now()), 1000);
    return () => clearInterval(id);
  }, []);
  const d = Math.max(0, new Date(iso).getTime() - now);
  return { days: Math.floor(d / 864e5), hours: Math.floor(d / 36e5) % 24, mins: Math.floor(d / 6e4) % 60, secs: Math.floor(d / 1e3) % 60, over: d === 0 };
}

export function useReducedMotion() {
  const q = '(prefers-reduced-motion: reduce)';
  const [reduced, setReduced] = useState(() => typeof window !== 'undefined' && window.matchMedia(q).matches);
  useEffect(() => {
    const m = window.matchMedia(q);
    const on = () => setReduced(m.matches);
    m.addEventListener('change', on);
    return () => m.removeEventListener('change', on);
  }, []);
  return reduced;
}

// Pointer-driven 3D tilt. Spread `bind` on the element; it sets --rx, --ry (deg) and --mx, --my (0-100%).
export function useTilt(max = 10) {
  const ref = useRef(null);
  const reduced = useReducedMotion();
  const set = (rx, ry, mx, my) => {
    const el = ref.current;
    if (!el) return;
    el.style.setProperty('--rx', rx + 'deg');
    el.style.setProperty('--ry', ry + 'deg');
    el.style.setProperty('--mx', mx + '%');
    el.style.setProperty('--my', my + '%');
  };
  const bind = {
    ref,
    onPointerMove: (e) => {
      if (reduced) return;
      const r = ref.current.getBoundingClientRect();
      const x = (e.clientX - r.left) / r.width, y = (e.clientY - r.top) / r.height;
      set(((0.5 - y) * 2 * max).toFixed(2), ((x - 0.5) * 2 * max).toFixed(2), (x * 100).toFixed(1), (y * 100).toFixed(1));
    },
    onPointerLeave: () => set(0, 0, 50, 50),
  };
  return bind;
}

export const pad = (n) => String(n).padStart(2, '0');
