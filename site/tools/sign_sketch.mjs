// Flat sketch of the next sign layout: new artwork at the measured positions over the empty wall. Not a render.
import { chromium } from 'playwright'; import fs from 'fs'; import path from 'path'; import { pathToFileURL } from 'url';
const root = path.resolve(import.meta.dirname, '..'), u = f => pathToFileURL(path.join(root, f)).href, b = await chromium.launch({ channel: 'chrome', args: ['--allow-file-access-from-files'] });
for (const [k, bg, W, H, crop] of [['desktop', 'a_bg.jpg', 1440, 900, [740, 0, 700, 520]], ['phone', 'p_bg.jpg', 390, 844, [0, 380, 390, 290]]]) {
  const q = JSON.parse(fs.readFileSync(`${root}/3d/next_signs/signs_${k}.json`)), X = v => v[0] * W / 100, Y = v => v[1] * H / 100, p = await b.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 2 });
  await p.goto(u('tools/blank.html')); const sg = [1, 2, 3, 4].map(n => { const c = q[n], w = Math.hypot(X(c[1]) - X(c[0]), Y(c[1]) - Y(c[0])), h = Math.hypot(X(c[3]) - X(c[0]), Y(c[3]) - Y(c[0])), r = Math.atan2(Y(c[1]) - Y(c[0]), X(c[1]) - X(c[0])) * 180 / Math.PI; return `<img src="${u(`3d/textures_own/board_${n}.png`)}" style="left:${X(c[0])}px;top:${Y(c[0])}px;width:${w}px;height:${h}px;transform-origin:0 0;transform:rotate(${r}deg);border-radius:${w * .05}px">` }).join('');
  const ln = (a, c) => `<path d="M${X(a)} ${Y(a)}L${X(c)} ${Y(c)}" stroke="#4a463c" stroke-width="${W / 480}" stroke-dasharray="${W / 240} ${W / 720}"/>`, m = (c, i, j) => [(c[i][0] + c[j][0]) / 2, (c[i][1] + c[j][1]) / 2];
  await p.setContent(`<style>*{margin:0}body{width:${W}px;height:${H}px;background:url(${u('site/public/img/' + bg)}) 0 0/100% 100%;position:relative}img,svg{position:absolute}</style><svg width=${W} height=${H}>${q.forks.map(f => ln(...f)).join('')}${ln(m(q[1], 1, 2), m(q[2], 0, 3))}</svg>${sg}`); await p.waitForTimeout(500);
  await p.screenshot({ path: `${root}/3d/next_signs/sketch-${k}.png`, clip: { x: crop[0], y: crop[1], width: crop[2], height: crop[3] } });
} await b.close();
