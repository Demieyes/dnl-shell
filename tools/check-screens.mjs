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

// The last seven are the sizes Stake Engine's own preview offers.
const SIZES = {
	desktop: [1440, 810], portrait: [430, 932], tablet: [1024, 1024], small: [1200, 675],
	'stake-desktop': [1200, 675], 'stake-laptop': [1024, 576], 'stake-popout-s': [400, 225], 'stake-popout-l': [800, 450],
	'stake-mobile-l': [425, 812], 'stake-mobile-m': [375, 667], 'stake-mobile-s': [320, 568],
};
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
	await page.waitForTimeout(700);
	if (!fs.existsSync(path.join(out, `${layout}-01-intro.png`)) || !enterGame.shot) { await shot('01-intro'); enterGame.shot = true; }
	await page.locator('.intro').click();
	await page.waitForSelector('.hud .bar');
	await page.waitForTimeout(500);
};
const gameId = process.env.DNL_GAME || 'sample-lines';
const { default: game } = await import(`../games/${gameId}/game.js`);
const { LADDER } = await import('../manifest/ladder.js');
const kindOf = (feature) => LADDER.find((entry) => entry.slot === feature.slot).kind;
// The bonus buy (ladder slot 7) is the feature the walk buys; its button is found by name.
const buy = game.features.find((feature) => feature.slot === 7) ?? game.features.find((feature) => kindOf(feature) !== 'chance');
const buttonFor = (feature) => new RegExp(`^[A-Z]+ ${feature.name}$`);
let sawWipe = false;
/** Presses through any title card, banner or summary until the round is over. */
const playOut = async (limit = 600) => {
	for (let i = 0; i < limit; i += 1) {
		if (!sawWipe && (await page.locator('.wipe').count())) {
			sawWipe = true;
			await page.waitForTimeout(700);
			await shot('12-wipe');
		}
		if (await page.locator('.banner, .start .spins, .card .amount').count()) await page.keyboard.press('Enter');
		else if (i > 8 && !(await page.locator('.spin.is-stop, .spin:disabled').count())) return;
		await page.waitForTimeout(250);
	}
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
await press(buttonFor(buy));
await page.waitForTimeout(300);
await shot('09-confirm');
await press('CONFIRM');
await page.waitForTimeout(300);
await shot('10-armed');

// bought bonus: title card, bonus scene, banner, summary
// big enough that a banner shows: on a bought round that is twice the price in one spin
const bannerFrom = Math.max(3000, LADDER.find((entry) => entry.slot === buy.slot).cost * 400);
const bonus = books(buy.mode).filter((book) => book.payoutMultiplier >= bannerFrom).sort((a, b) => a.events.length - b.events.length)[0] ?? books(buy.mode)[0];
await open(`&book=${bonus.id}`);
await enterGame();
await press('Bonus menu');
await press(buttonFor(buy));
await press('CONFIRM');
await press(/^Buy$|^Play$/);
await page.waitForSelector('.start .spins', { timeout: 30000 });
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

// every other bought feature: one round each, start to finish
const played = [];
const skipped = [];
for (const feature of game.features.filter((f) => kindOf(f) !== 'chance' && f !== buy)) {
	const book = books(feature.mode).sort((a, b) => a.events.length - b.events.length)[0];
	await open(`&book=${book.id}`);
	await enterGame();
	await press('Bonus menu');
	await press(buttonFor(feature));
	await press('CONFIRM');
	await press(/^Buy$|^Play$/);
	await page.waitForTimeout(2500);
	await shot(`16-feature-${feature.slot}`);
	// a bonus is skipped here, so Skip is exercised: it must end on the summary card
	const skipButton = page.getByRole('button', { name: 'Skip bonus' });
	for (let i = 0; i < 70 && !(await skipButton.count()) && !(await page.locator('.card .amount').count()); i += 1) {
		if (await page.locator('.start .spins').count()) await page.keyboard.press('Enter');
		await page.waitForTimeout(250);
	}
	if (await skipButton.count()) {
		await skipButton.click();
		await page.getByRole('button', { name: 'Skip', exact: true }).click();
		await page.waitForSelector('.card .amount', { timeout: 8000 });
		await shot(`16-feature-${feature.slot}-skipped`);
		skipped.push(feature.mode);
	}
	await playOut();
	played.push(feature.mode);
}

// a chance feature: switch it on and spin once
const chance = game.features.find((f) => kindOf(f) === 'chance');
if (chance) {
	await open('');
	await enterGame();
	await press('Bonus menu');
	await press(buttonFor(chance));
	await press('CONFIRM');
	await page.keyboard.press('Space');
	await page.waitForTimeout(2500);
	await shot('17-chance-on');
	await playOut();
	played.push(chance.mode);
}

console.log(JSON.stringify({ layout, played, skipped, sawWipe, bonusBook: bonus.id, sawBanner, errors: [...new Set(errors)].slice(0, 10), externalHosts: [...external] }, null, 1));
await browser.close();
process.exit(errors.length ? 1 : 0);
