// Records a phone-size playthrough of a game (intro, base spins with a win, the bonus menu, a bought bonus
// to its summary) as a video, to step through frame by frame for overlap, blinking and snapping.
//   pnpm dev (DNL_GAME=<id>), then: DNL_GAME=<id> node tools/record-phone.mjs [width height]
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { chromium } from 'playwright';
import { pickFeature } from './lib.mjs';

const here = path.dirname(fileURLToPath(import.meta.url));
const gameId = process.env.DNL_GAME;
const [W, H] = [Number(process.argv[2] || 375), Number(process.argv[3] || 667)];
const { default: game } = await import(`../games/${gameId}/game.js`);
const books = (mode) => JSON.parse(fs.readFileSync(path.join(here, `../games/${gameId}/dev-books/${mode}.json`), 'utf8'));
const base = books('base');
const plain = base.filter((b) => b.payoutMultiplier > 0 && !b.events.some((e) => /freeSpin|fsTrigger/i.test(e.type)));
// a game with a special spin event (Goat Zap) shows one where it happens
const special = plain.filter((b) => b.events.some((e) => e.type === 'goatZap'));
const pool = special.length ? special : plain;
const win = pool.find((b) => b.payoutMultiplier >= 300 && b.payoutMultiplier <= 6000) ?? pool.sort((a, b) => b.payoutMultiplier - a.payoutMultiplier)[0];
const buy = game.features.find((f) => f.slot === Number(process.env.DNL_SLOT || 7));
const bonusPool = books(buy.mode).filter((b) => b.payoutMultiplier > 0 && b.payoutMultiplier < 3000);
const zapped = bonusPool.filter((b) => b.events.some((e) => e.type === 'thunder' && e.hammers.some((h) => h.zapped)));
const bonus = (zapped.length ? zapped : bonusPool).sort((a, b) => b.events.length - a.events.length)[0];
const out = path.join(here, 'shots', `record-${gameId}-${W}x${H}`);
fs.rmSync(out, { recursive: true, force: true });
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const context = await browser.newContext({ viewport: { width: W, height: H }, recordVideo: { dir: out, size: { width: W * 2, height: H * 2 } }, deviceScaleFactor: 2 });
const page = await context.newPage();
const marks = [];
const t0 = Date.now();
const mark = (name) => marks.push({ name, s: (Date.now() - t0) / 1000 });
const press = (label) => page.getByRole('button', { name: label }).first().click();
mark('load');
await page.goto(`http://localhost:3001/?rgs_url=local&sessionID=dev&book=${win.id}`, { waitUntil: 'load' });
await page.waitForSelector('.intro', { timeout: 60000 });
mark('intro');
await page.waitForTimeout(7000);
await page.locator('.intro').click();
await page.waitForSelector('.hud .bar');
mark('main');
await page.waitForTimeout(2500);
mark('spin with a win');
await page.keyboard.press('Space');
await page.waitForTimeout(14000);
mark('bonus menu');
await press('Bonus menu');
await page.waitForTimeout(2500);
await pickFeature(page, buy.name);
await page.waitForTimeout(1500);
mark('confirm');
await press('CONFIRM');
await page.waitForTimeout(1200);
await page.evaluate((id) => { const u = new URL(location.href); u.searchParams.set('book', id); history.replaceState(null, '', u); }, bonus.id);
mark('bought bonus');
await press(/^Buy$|^Play$/);
await page.waitForSelector('.start .spins', { timeout: 60000 }).catch(() => {});
mark('bonus start card');
await page.waitForTimeout(3000);
await page.keyboard.press('Enter');
mark('free spins');
for (let i = 0; i < 300; i++) {
	if (await page.locator('.card .amount').count()) break;
	if (await page.locator('.banner').count()) { await page.waitForTimeout(2500); await page.keyboard.press('Enter'); }
	await page.waitForTimeout(250);
}
mark('summary');
await page.waitForTimeout(4000);
mark('end');
await context.close();
await browser.close();
fs.writeFileSync(path.join(out, 'marks.json'), JSON.stringify(marks, null, 1));
console.log(out, JSON.stringify(marks));
