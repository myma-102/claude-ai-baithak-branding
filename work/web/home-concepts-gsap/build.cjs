// Bundles the five concepts into one artifact page:  NODE_PATH=<dir with esbuild> node build.cjs
// gsap and @gsap/react are bundled from node_modules. React, ReactDOM and three.js load from cdnjs as globals (src/shims map the imports to them);
// in the Next.js app the same components import the real packages instead.
const esbuild = require('esbuild'); const fs = require('fs'); const path = require('path');
const here = (...p) => path.join(__dirname, ...p);
const out = esbuild.buildSync({
  entryPoints: [here('src/main.jsx')], bundle: true, write: false, format: 'iife', minify: true, target: 'es2019',
  jsx: 'transform', loader: { '.js': 'jsx' },
  alias: { react: here('src/shims/react.js'), 'react-dom/client': here('src/shims/react-dom-client.js'), three: here('src/shims/three.js') },
});
const js = out.outputFiles[0].text.replace(/<\/script/g, '<\\/script');
const css = ['shell', 'circle', 'wall', 'terminal', 'together', 'pass', 'final'].map((n) => fs.readFileSync(here('src/styles', n + '.css'), 'utf8')).join('\n');
const logo = fs.readFileSync(here('../../video/s8-colabs-recap/logo.js'), 'utf8').match(/window\.LOGO_SYMBOL="(.*)";/s)[1].replace(/\\"/g, '"')
  .replace('<g fill="#F7941D">', '<g style="fill:var(--lg-acc,#F7941D)">');
const page = `<title>AI Baithak home concepts in motion</title>
<meta name="claude:search" content="Interactive home page concepts for AI Baithak, a free in-person AI community in Karachi. Switch between a 3D room of floor cushions, a sticky-note ideas wall, a working terminal with a mini game, a particle headline, a personal session pass, and a combined design with the ideas wall, a session hero, session photos and the team. This version adds motion built with GSAP and its React hook, refined with the Impeccable design skill.">
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Anton&family=JetBrains+Mono:wght@400;500;600;700&family=Poppins:wght@400;500;600;700;800&display=swap">
<style>
${css}
</style>
<svg width="0" height="0" style="position:absolute" aria-hidden="true">${logo}</svg>
<div id="root"><p style="padding:24px 16px;margin:0">Loading the concepts…</p></div>
<script src="https://cdnjs.cloudflare.com/ajax/libs/react/18.3.1/umd/react.production.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/react-dom/18.3.1/umd/react-dom.production.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>
${js}
</script>
`;
fs.mkdirSync(here('dist'), { recursive: true });
fs.writeFileSync(here('dist/index.html'), page);
console.log('dist/index.html', (page.length / 1024).toFixed(0) + ' KB');
