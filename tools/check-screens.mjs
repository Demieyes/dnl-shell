// Opens the running dev server in a headless browser, walks every shell
// screen and saves a screenshot of each to tools/shots/.
//
//   pnpm dev            (in another terminal)
//   node tools/check-screens.mjs [desktop|portrait|tablet]
//
// Set CHROME to a Chrome/Chromium binary if Playwright's own browser is not installed.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { chromium } from 'playwright';

const SIZES = { desktop: [1440, 810], portrait: [430, 932], tablet: [1024, 1024], small: [1200, 675] };
const layout = process.argv[2] || 'desktop';
const [width, height] = SIZES[layout];
const out = path.join(path.dirname(fileURLToPath(import.meta.url)), 'shots');
fs.mkdirSync(out, { recursive: true });
const base = process.env.DNL_URL || 'http://localhost:3001/';

const browser = await chromium.launch({
	executablePath: process.env.CHROME || undefined,
	args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required'],
});
const page = await browser.newPage({ viewport: { width, height }, deviceScaleFactor: 1 });
const errors = [];
const external = new Set();
page.on('pageerror', (error) => errors.push(String(error)));
page.on('console', (message) => message.type() === 'error' && errors.push(message.text()));
page.on('request', (request) => {
	const host = new URL(request.url()).hostname;
	if (!['localhost', 'local', ''].includes(host)) external.add(host);
});

const shot = async (name) => page.screenshot({ path: path.join(out, `${layout}-${name}.png`) });
const open = (query) => page.goto(`${base}?rgs_url=local&sessionID=dev${query}`, { waitUntil: 'load' });
const press = (label) => page.getByRole('button', { name: label }).first().click();
const enterGame = async () => {
	await page.waitForSelector('.intro', { timeout: 60000 });
	await shot('01-intro');
	await page.locator('.intro').click();
	await page.waitForSelector('.hud .bar');
	await page.waitForTimeout(500);
};
const books = (mode) => JSON.parse(fs.readFileSync(path.join(out, '..', '..', 'games', process.env.DNL_GAME || 'sample-lines', 'dev-books', `${mode}.json`), 'utf8'));
const has = (book, type) => book.events.some((event) => event.type === type);

// loading, intro, main game
await open('');
await page.waitForSelector('.loading');
await shot('00-loading');
await enterGame();
await shot('02-main');

// one ordinary winning spin
const winner = books('base').find((book) => book.payoutMultiplier > 0 && book.payoutMultiplier < 500 && !has(book, 'freeSpinTrigger'));
await open(`&book=${winner.id}`);
await enterGame();
await page.keyboard.press('Space');
await page.waitForTimeout(1200);
await shot('03-spinning');
await page.waitForTimeout(2600);
await shot('04-win');
await page.waitForFunction(() => !document.querySelector('.spin.is-stop'), null, { timeout: 30000 });

// menu, rules, autoplay
await press('Menu');
await shot('05-menu');
await press('Info');
await page.waitForTimeout(300);
await shot('06-rules');
await press('Close');
await press('Autoplay');
await shot('07-autoplay');
await page.keyboard.press('Escape');
await press(/^Choose/);
await shot('07b-bet');
await page.keyboard.press('Escape');

// features menu, confirm card, armed bar
await press('Bonus menu');
await page.waitForTimeout(300);
await shot('08-features');
await press(/^Buy$|^Play$/);
await page.waitForTimeout(300);
await shot('09-confirm');
await press('Confirm');
await page.waitForTimeout(300);
await shot('10-armed');

// bought bonus: title card, bonus scene, banner, summary
const bonus = books('bonus').filter((book) => book.payoutMultiplier >= 3000).sort((a, b) => a.events.length - b.events.length)[0] ?? books('bonus')[0];
await open(`&book=${bonus.id}`);
await enterGame();
await press('Bonus menu');
await press(/^Buy$|^Play$/);
await press('Confirm');
await press(/^Buy$|^Play$/);
await page.waitForSelector('.card .spins', { timeout: 30000 });
await page.waitForTimeout(900);
await shot('11-title-card');
await page.keyboard.press('Enter');
await page.waitForTimeout(2600);
await shot('12-bonus-scene');
let sawBanner = false;
for (let i = 0; i < 400; i += 1) {
	if (!sawBanner && (await page.locator('.banner').count())) {
		await page.waitForTimeout(1300);
		await shot('13-win-banner');
		sawBanner = true;
	}
	if (await page.locator('.banner').count()) await page.keyboard.press('Enter');
	if (await page.locator('.card .amount').count()) break;
	await page.waitForTimeout(250);
}
await page.waitForSelector('.card .amount', { timeout: 120000 });
await page.waitForTimeout(900);
await shot('14-summary');
await page.keyboard.press('Enter');
await page.waitForTimeout(2200);
await shot('15-back-in-main');

console.log(JSON.stringify({ layout, bonusBook: bonus.id, sawBanner, errors: [...new Set(errors)].slice(0, 10), externalHosts: [...external] }, null, 1));
await browser.close();
process.exit(errors.length ? 1 : 0);
