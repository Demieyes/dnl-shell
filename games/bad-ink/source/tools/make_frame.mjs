// Bad Ink: the board's frame, drawn in code: a dark sign box with a pink neon tube round the reels and brass bolts.
//   . /tmp/fxh/env.sh; node games/bad-ink/source/tools/make_frame.mjs     -> assets/frame/reels.png (1313 x 1112, window 80,80,1153,952)
import fs from 'node:fs';
const { chromium } = await import(process.env.PW);
const K = '#1b1622', W = 1313, H = 1112, M = 80, w = 1153, h = 952;
const rr = (i, r) => `M${M - 62 + i + r} ${M - 62 + i} H${M + w + 62 - i - r} Q${M + w + 62 - i} ${M - 62 + i} ${M + w + 62 - i} ${M - 62 + i + r} V${M + h + 62 - i - r} Q${M + w + 62 - i} ${M + h + 62 - i} ${M + w + 62 - i - r} ${M + h + 62 - i} H${M - 62 + i + r} Q${M - 62 + i} ${M + h + 62 - i} ${M - 62 + i} ${M + h + 62 - i - r} V${M - 62 + i + r} Q${M - 62 + i} ${M - 62 + i} ${M - 62 + i + r} ${M - 62 + i} Z`;
const hole = `M${M - 4} ${M - 4} V${M + h + 4} H${M + w + 4} V${M - 4} Z`;
let bolts = '';
for (const [x, y] of [[M - 34, M - 34], [M + w + 34, M - 34], [M - 34, M + h + 34], [M + w + 34, M + h + 34]]) bolts += `<circle cx="${x}" cy="${y + 4}" r="24" fill="#000" opacity=".4"/><circle cx="${x}" cy="${y}" r="23" fill="#f6b52c" stroke="${K}" stroke-width="10"/><circle cx="${x - 6}" cy="${y - 7}" r="6" fill="#ffe08a"/><path d="M${x - 10} ${y - 10} L${x + 10} ${y + 10}" stroke="${K}" stroke-width="7" stroke-linecap="round"/>`;
// scuffs and a few hand-inked scratches, so the box is not a clean vector slab
let wear = ''; let a = 7; const rnd = () => ((a = (a * 16807) % 2147483647) / 2147483647);
for (let i = 0; i < 46; i++) { const side = i % 4, t = rnd(), x = side < 2 ? M - 50 + t * (w + 100) : side === 2 ? M - 50 + rnd() * 30 : M + w + 20 + rnd() * 30, y = side === 0 ? M - 52 + rnd() * 30 : side === 1 ? M + h + 22 + rnd() * 30 : M - 40 + t * (h + 80); const l = 10 + rnd() * 26; wear += `<path d="M${x.toFixed(0)} ${y.toFixed(0)} l${side < 2 ? l.toFixed(0) : 2} ${side < 2 ? 2 : l.toFixed(0)}" stroke="${rnd() > 0.5 ? '#4f3d63' : '#17111f'}" stroke-width="${(3 + rnd() * 3).toFixed(1)}" stroke-linecap="round"/>`; }
const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}"><defs><filter id="g" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation="11"/></filter></defs>
<path d="${rr(-6, 40)} ${hole}" fill="#000" opacity=".45" fill-rule="evenodd" transform="translate(0,12)"/>
<path d="${rr(0, 36)} ${hole}" fill="#2d2138" stroke="${K}" stroke-width="13" fill-rule="evenodd" stroke-linejoin="round"/>
<path d="${rr(9, 30)}" fill="none" stroke="#4d3b60" stroke-width="6"/>
<path d="M${M - 40} ${M + h + 44} H${M + w + 40}" stroke="#1c1426" stroke-width="16" stroke-linecap="round"/>${wear}
<path d="${rr(31, 22)}" fill="none" stroke="#ff4f9a" stroke-width="34" opacity=".4" filter="url(#g)"/>
<path d="${rr(31, 22)}" fill="none" stroke="${K}" stroke-width="22"/><path d="${rr(31, 22)}" fill="none" stroke="#ff4f9a" stroke-width="13"/><path d="${rr(31, 22)}" fill="none" stroke="#ffd0e4" stroke-width="4.5"/>
<path d="${hole}" fill="none" stroke="${K}" stroke-width="12" stroke-linejoin="round"/>
${bolts}</svg>`;
const b = await chromium.launch({ executablePath: process.env.CHROME });
const p = await b.newPage({ viewport: { width: W, height: H } });
await p.setContent(`<body style="margin:0;background:transparent">${svg}</body>`);
await p.screenshot({ path: 'games/bad-ink/assets/frame/reels.png', omitBackground: true });
await b.close(); console.log('frame', W, H);
