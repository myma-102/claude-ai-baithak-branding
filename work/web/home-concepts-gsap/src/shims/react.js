// Build-time stand-in for the artifact page: React comes from the CDN <script> as a global.
// The Next.js app imports the real 'react' package instead, so this file is not needed there.
const R = window.React;
export default R;
export const useState = R.useState, useEffect = R.useEffect, useRef = R.useRef, useMemo = R.useMemo, useCallback = R.useCallback, useLayoutEffect = R.useLayoutEffect, Fragment = R.Fragment, createElement = R.createElement;
