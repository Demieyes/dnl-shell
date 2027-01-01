// Studio rule 11 (Dylan, 31 Dec 2026): what the player picked stays picked. Plays a bought spin and checks that the feature and the bet are
// still on after it, that the bar says so with its price, and that the coin switches it off. Then taps the character, if she can be.
//   DNL_GAME=<id> pnpm dev (running); DNL_GAME=<id> node tools/check-keeps.mjs
import fs from 'node:fs';
import { chromium } from '../node_modules/playwright/index.mjs';
const { default: game } = await import(`../games/${process.env.DNL_GAME}/game.js`);
const pick = game.features.find((f) => f.kind !== 'chance' && f.slot >= 3 && f.slot <= 6) ?? game.features.find((f) => f.slot >= 7);
const b = await chromium.launch({ executablePath: process.env.CHROME, args: ['--mute-audio'] });
const p = await b.newPage({ viewport: { width: 1280, height: 720 } });
await p.goto('http://localhost:3001/?rgs_url=local&sessionID=dev'); await p.waitForSelector('.title .tap.on', { timeout: 120000 }); await p.waitForTimeout(2000);
await p.locator('.intro').click({ force: true }); await p.waitForSelector('.hud .bar'); await p.waitForTimeout(7000);
const bar = () => p.locator('.hud .bar').innerText().then((t) => t.replace(/\s+/g, ' '));
let bad = 0; const say = (ok, what) => { console.log(ok ? 'PASS ' : 'FAIL ', what); if (!ok) bad += 1; };
await p.locator('.bar button[aria-label*="ncrease" i], .bar button[aria-label*="igher" i], .bar button[aria-label*="up" i]').first().click().catch(() => undefined);
await p.evaluate((mode) => { window.__dnl.setTurbo(2); window.__dnl.arm(mode); }, pick.mode); await p.waitForTimeout(400);
const before = await bar(); await p.keyboard.press('Space'); await p.waitForTimeout(1500);
for (let i = 0; i < 120 && (await p.locator('.spin[aria-label*="Stop"]').count() || await p.locator('.banner, .start, .summary').count()); i++) { await p.mouse.click(640, 200); await p.waitForTimeout(500); }
const after = await bar(); const mode = await p.evaluate(() => window.__dnl.stateShell.armedMode); const price = (t) => t.match(new RegExp(`${pick.name.toUpperCase()}\\s+(\\S+)`))?.[1];
say(mode === pick.mode, `${pick.name} is still on after its round (${mode})`); say(Boolean(price(after)) && price(after) === price(before), `the bar still says ${pick.name} and its price: ${price(before)} -> ${price(after)}`);
await p.locator('.bonus-btn').click(); await p.waitForTimeout(400); say((await p.evaluate(() => window.__dnl.stateShell.armedMode)).toLowerCase() === 'base', 'the coin switches it off');
// a free-spins meter goes with the free spins (Full Service, 31 Dec 2026: its gauge hung over the normal board after the bonus)
if (game.wash) {
	const meter = () => p.locator('.gauge').count();
	const show = (scene) => p.evaluate((scene) => { window.__dnl.stateShell.gauge = { least: 2, level: 1 }; window.__dnl.stateShell.scene = scene; }, scene);
	await show('bonus'); await p.waitForTimeout(500); const inside = await meter();
	await show('base'); await p.waitForTimeout(500); say(inside === 1 && (await meter()) === 0, 'the gauge shows in the free spins and not on the normal board');
	await p.evaluate(() => { window.__dnl.stateShell.gauge = null; });
}
// a bonus's card holds until the change of scene has covered it: no glimpse of the other scene between the two (Full Service, 31 Dec 2026)
if (game.foam || game.wipe?.doors) {
	const q = await b.newPage({ viewport: { width: 1280, height: 720 } });
	const book = JSON.parse(fs.readFileSync(`games/${game.id}/dev-books/base.json`, 'utf8')).find((x) => x.events.some((e) => e.type === 'freeSpinTrigger'));
	await q.goto(`http://localhost:3001/?rgs_url=local&sessionID=dev&book=${book.id}`); await q.waitForSelector('.title .tap.on', { timeout: 120000 }); await q.waitForTimeout(2000);
	await q.locator('.intro').click({ force: true }); await q.waitForSelector('.hud .bar'); await q.waitForTimeout(4000); await q.keyboard.press('Space');
	await q.waitForSelector('.start .tap.ready', { timeout: 60000 }); await q.waitForTimeout(900);
	// (watched from inside the page: at every change, is there a board in sight with no card and no foam come down yet?)
	await q.evaluate(() => { const s = window.__dnl.stateShell; window.__bare = 0; window.__left = 0; const t0 = performance.now(); const t = setInterval(() => { if (!s.overlay && s.scene !== 'bonus') window.__bare += 1; if (!s.overlay && !window.__left) window.__left = performance.now() - t0; }, 15); setTimeout(() => clearInterval(t), 4000); });
	await q.keyboard.press('Space'); await q.waitForTimeout(4500);
	const { bare, left } = await q.evaluate(() => ({ bare: window.__bare, left: Math.round(window.__left) }));
	say(bare === 0 && left > 300, `the start card stays until the change of scene has covered it (gone after ${left} ms, other board seen ${bare} times)`); await q.close();
}
if (game.character?.film) { await p.waitForTimeout(9000); const at = await p.locator('.character').boundingBox(); let name; for (let i = 0; i < 12; i++) { name = await p.evaluate(() => window.__dnl.characterFilm.name()); if (name.startsWith('rest')) break; await p.waitForTimeout(700); } await p.mouse.click(at.x + at.width * .5, at.y + at.height * .4); await p.waitForTimeout(120); say((await p.evaluate(() => window.__dnl.characterFilm.name())).replace('small', '') === 'win', 'a tap on her is answered within 0.12 s'); }
await b.close(); process.exit(bad ? 1 : 0);
