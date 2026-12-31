// Studio rule 11 (Dylan, 31 Dec 2026): what the player picked stays picked. Plays a bought spin and checks that the feature and the bet are
// still on after it, that the bar says so with its price, and that the coin switches it off. Then taps the character, if she can be.
//   DNL_GAME=<id> pnpm dev (running); DNL_GAME=<id> node tools/check-keeps.mjs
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
if (game.character?.film) { await p.waitForTimeout(9000); const at = await p.locator('.character').boundingBox(); let name; for (let i = 0; i < 12; i++) { name = await p.evaluate(() => window.__dnl.characterFilm.name()); if (name.startsWith('rest')) break; await p.waitForTimeout(700); } await p.mouse.click(at.x + at.width * .5, at.y + at.height * .4); await p.waitForTimeout(120); say((await p.evaluate(() => window.__dnl.characterFilm.name())) === 'smallwin', 'a tap on her is answered within 0.12 s'); }
await b.close(); process.exit(bad ? 1 : 0);
