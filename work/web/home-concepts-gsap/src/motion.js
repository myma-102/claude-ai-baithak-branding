// GSAP setup shared by every concept (gsap + @gsap/react + ScrollTrigger).
// Rules followed throughout, from the Impeccable motion guidance:
//   - content is visible by default; tweens run *from* an offset, so a failed script hides nothing
//   - one authored moment per page, lists arrive as lists, nothing fades in "just because"
//   - every tween sits behind prefers-reduced-motion; the reduced path keeps state changes, drops travel
// Next.js: import from this file inside client components ('use client').
import gsap from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
import { useGSAP } from '@gsap/react';

gsap.registerPlugin(ScrollTrigger, useGSAP);
export { gsap, ScrollTrigger, useGSAP };

export const OUT = 'expo.out';
export const FULL = '(prefers-reduced-motion: no-preference)';
export const REDUCED = '(prefers-reduced-motion: reduce)';
export const prefersReduced = () => typeof window !== 'undefined' && window.matchMedia(REDUCED).matches;

// Run `full` when motion is welcome and, optionally, `reduced` when the visitor asked for less.
export function motion(full, reduced) {
  const mm = gsap.matchMedia();
  mm.add(FULL, full);
  if (reduced) mm.add(REDUCED, reduced);
  return mm;
}

// A headline that unmasks upward from its baseline.
export const unmask = (targets, vars = {}) =>
  gsap.from(targets, { clipPath: 'inset(0 0 100% 0)', yPercent: 16, duration: 0.85, ease: OUT, stagger: 0.09, clearProps: 'clipPath,transform', ...vars });

// Supporting copy settling in after the headline.
export const settle = (targets, vars = {}) =>
  gsap.from(targets, { y: 18, opacity: 0, duration: 0.6, ease: OUT, stagger: 0.07, delay: 0.25, clearProps: 'transform,opacity', ...vars });

// A list arriving as a list: one short stagger, once, when it scrolls into view.
export const listIn = (targets, trigger, vars = {}) =>
  gsap.from(targets, { y: 30, opacity: 0, duration: 0.6, ease: OUT, stagger: { amount: 0.4 }, clearProps: 'transform,opacity,clipPath', scrollTrigger: { trigger, start: 'top 86%', once: true }, ...vars });

// Numbers counting up to their value, once.
export function countUp(targets, trigger) {
  gsap.utils.toArray(targets).forEach((el) => {
    const end = parseFloat(el.textContent);
    if (!end) return;
    const o = { v: 0 };
    gsap.to(o, { v: end, duration: 1.1, ease: 'power2.out', snap: { v: 1 }, onUpdate: () => { el.textContent = String(o.v); }, scrollTrigger: { trigger, start: 'top 86%', once: true } });
  });
}

// A ticker that moves only as the page scrolls past it (no endless loop).
export const scrubTicker = (track, trigger) =>
  gsap.fromTo(track, { xPercent: 0 }, { xPercent: -24, ease: 'none', scrollTrigger: { trigger, start: 'top bottom', end: 'bottom top', scrub: 0.5 } });
