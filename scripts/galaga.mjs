// Draws the Galaga contribution game. Needs GITHUB_TOKEN and GH_USER.
import fs from 'node:fs';
import { ArcadeRenderer } from 'pacman-contribution-graph';

let svg = '';
await new Promise((resolve, reject) => {
  new ArcadeRenderer({
    game: 'galaga', platform: 'github', username: process.env.GH_USER, gameTheme: 'github-dark',
    githubSettings: { accessToken: process.env.GITHUB_TOKEN },
    svgCallback: (s) => { svg = s; }, gameOverCallback: resolve,
  }).start().catch(reject);
});
if (!svg) throw new Error('no SVG produced');
const [, w] = svg.match(/<svg[^>]*?width="([\d.]+)"/);
const [, h] = svg.match(/<svg[^>]*?height="([\d.]+)"/);
svg = svg.replace('<svg', `<svg viewBox="0 0 ${w} ${h}"`); // lets the README scale it
const amber = { '#0e4429': '#5a3d0c', '#006d32': '#96630f', '#26a641': '#d18f17', '#39d353': '#ffd166' };
for (const [green, gold] of Object.entries(amber)) svg = svg.replaceAll(green, gold);
svg = svg.replace('fill="#000000"/>', 'fill="#0b0c0e" rx="16"/>'); // board colour, rounded
fs.mkdirSync('dist', { recursive: true });
fs.writeFileSync('dist/galaga.svg', svg);
