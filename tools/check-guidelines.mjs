// Engine's 52-item approval checklist, tested in a real browser against the dev server.
//
//   cd apps/shell && DNL_GAME=<game> pnpm dev          (port 3001)
//   DNL_GAME=<game> node tools/check-guidelines.mjs        (ONLY=<pattern> for some of them)
//
// Each check names the checklist line it covers (docs/ENGINE-GUIDELINES.md). Items Engine checks on
// its own side (provably fair, release, Slack), or that need a person (artwork taste, old phones),
// are listed there, not here. Exit code 1 if any check fails.
import { chromium } from '../node_modules/playwright/index.mjs';
import { readFileSync } from 'node:fs';
import { pickFeature } from './lib.mjs';

const GAME = process.env.DNL_GAME;
if (!GAME) throw new Error('set DNL_GAME');
const { default: game } = await import(`../games/${GAME}/game.js`);
const BASE = process.env.DNL_URL || 'http://localhost:3001/';
const books = (mode) => JSON.parse(readFileSync(new URL(`../games/${GAME}/dev-books/${mode}.json`, import.meta.url)));
const base = books('base');
const zeroBook = base.find((b) => b.payoutMultiplier === 0)?.id;
const winBook = base.find((b) => b.payoutMultiplier >= 100 && b.payoutMultiplier < 500 && !b.events.some((e) => e.type === 'freeSpinTrigger'))?.id;

const browser = await chromium.launch({ executablePath: process.env.CHROME, args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const results = [];
// ONLY=<pattern> runs just the checks whose names match, e.g. ONLY="sound|rules|replay"
const only = process.env.ONLY ? new RegExp(process.env.ONLY, 'i') : null;
const check = async (name, fn) => {
	if (only && !only.test(name)) return;
	try {
		const note = await fn();
		results.push({ name, ok: true, note: note || '' });
	} catch (error) {
		results.push({ name, ok: false, note: String(error.message || error).split('\n')[0].slice(0, 220) });
	}
	console.log(`${results.at(-1).ok ? 'PASS' : 'FAIL'}  ${name}  ${results.at(-1).note}`);
};
const assert = (cond, msg) => {
	if (!cond) throw new Error(msg);
};

const open = async (query = '', { width = 1200, height = 675, enter = true } = {}) => {
	const page = await browser.newPage({ viewport: { width, height } });
	page.errors = [];
	page.on('pageerror', (e) => page.errors.push(String(e)));
	await page.goto(`${BASE}?rgs_url=local&sessionID=dev${query}`);
	if (enter) await enterGame(page);
	return page;
};
const enterGame = async (page) => {
	await page.waitForSelector('.intro', { timeout: 60000 });
	if (await page.locator('.title.intro').count()) await page.waitForSelector('.title .tap.on', { timeout: 60000 });
	await page.waitForTimeout(400);
	await page.locator('.intro').click();
	await page.waitForSelector('.hud .bar', { timeout: 60000 });
	await page.waitForFunction(() => !document.querySelector('.entering'), null, { timeout: 15000 });
	await page.waitForTimeout(600);
};
const log = (page) => page.evaluate(() => (window.__rgsLog || []).map((r) => r.endpoint));
const settle = async (page, ms = 20000) => {
	// wait for the round to finish: spin button back to its idle label
	const t0 = Date.now();
	while (Date.now() - t0 < ms) {
		if (await page.locator('.card, .banner, .start').count()) await page.keyboard.press('Enter');
		const busy = await page.locator('button.spin').getAttribute('aria-label').catch(() => '');
		if (/^(Spin|Play|Bet|Replay)/i.test(busy || '')) return;
		await page.waitForTimeout(300);
	}
};
const text = (page) => page.evaluate(() => document.body.innerText);

// ---- PreChecks ---------------------------------------------------------------------------
await check('Game authenticates with RGS on launch', async () => {
	const page = await open();
	assert((await log(page)).includes('/wallet/authenticate'), 'no authenticate request');
	await page.close();
});

await check('Authentication fails correctly with an invalid rgs_url', async () => {
	const page = await browser.newPage({ viewport: { width: 1200, height: 675 } });
	await page.goto(`${BASE}?rgs_url=invalid.rgs.example&sessionID=dev`);
	await page.waitForTimeout(9000);
	const body = (await text(page)).toLowerCase();
	assert(/wrong|error|could not|unable|failed/.test(body), 'no error shown to the player');
	await page.close();
	return 'error shown';
});

await check('Clicking the bet button sends a play request; space bar is bound to it', async () => {
	const page = await open(`&book=${zeroBook}`);
	await page.locator('button.spin').click();
	await page.waitForTimeout(1500);
	assert((await log(page)).filter((e) => e === '/wallet/play').length === 1, 'click sent no play request');
	await settle(page);
	await page.keyboard.press('Space');
	await page.waitForTimeout(1500);
	assert((await log(page)).filter((e) => e === '/wallet/play').length === 2, 'space sent no play request');
	await page.close();
});

await check('No Stake Engine loader', async () => {
	const page = await browser.newPage({ viewport: { width: 1200, height: 675 } });
	const urls = [];
	page.on('request', (r) => urls.push(r.url()));
	await page.goto(`${BASE}?rgs_url=local&sessionID=dev`);
	await page.waitForTimeout(2500);
	const body = (await text(page)).toLowerCase();
	assert(!body.includes('stake engine'), 'loading screen names Stake Engine');
	assert(!(await page.locator('[class*="stake-engine"], [class*="StakeEngine"]').count()), 'a Stake Engine loader is on screen');
	await page.close();
	// the dev server loads every SDK component file; what matters is the shipped bundle
	const { readdirSync } = await import('node:fs');
	const dir = new URL(`../release/${GAME}/x/_app/immutable/`, import.meta.url);
	try {
		const bundle = readdirSync(dir).find((f) => /^bundle\..*\.js$/.test(f));
		if (bundle) assert(!/LoaderStakeEngine/.test(readFileSync(new URL(bundle, dir), 'utf8')), 'the shipped bundle holds the Stake Engine loader');
		return bundle ? 'shipped bundle clean' : 'no unpacked release to check';
	} catch (error) {
		if (error.code !== 'ENOENT') throw error;
		return 'no unpacked release to check';
	}
});

// ---- RGS: bet levels, currency, requests ----------------------------------------------------
await check('Bet levels come from authenticate (levels and default)', async () => {
	const page = await open('&dev_levels=0.3,0.7,1.5&dev_default=0.7');
	const bet = () => page.locator('.betBtn strong').innerText();
	assert((await bet()).includes('0.70'), `default bet shows ${await bet()}`);
	await page.locator('button.betp').click();
	assert((await bet()).includes('1.50'), `raise went to ${await bet()}`);
	assert(await page.locator('button.betp').isDisabled(), 'can raise past the highest level');
	await page.locator('button.betm').click();
	await page.locator('button.betm').click();
	assert((await bet()).includes('0.30'), `lower went to ${await bet()}`);
	await page.close();
});

await check('An unfinished round restores its bet amount from authenticate', async () => {
	const page = await open(`&dev_resume=${winBook}&dev_resume_amount=2`);
	await page.waitForTimeout(1500);
	const bet = await page.locator('.betBtn strong').innerText();
	assert(bet.includes('2.00'), `bet shows ${bet} after resuming a 2.00 round`);
	await page.close();
});

// Engine's currency table (guideline 219, and the AI review prompt): symbol or code, its place, its decimals
for (const [currency, expect, banned] of [
	['USD', /^\$[\d,]+\.\d{2}$/, null],
	['EUR', /^€[\d,]+\.\d{2}$/, null],
	['CAD', /^CA\$[\d,]+\.\d{2}$/, null],
	['MXN', /^MX\$[\d,]+\.\d{2}$/, null],
	['JPY', /^¥[\d,]+$/, null],
	['BRL', /^R\$[\d,]+\.\d{2}$/, null],
	['USDT', /^[\d,]+\.\d{2} USDT$/, null],
	['BTC', /^[\d,]+\.\d{6} BTC$/, null],
	['XSC', /^[\d,]+\.\d{2} SC$/, '$'],
	['XGC', /^[\d,]+\.\d{2} GC$/, '$'],
]) {
	await check(`Currency ${currency} shows correctly${banned ? ' with no "$"' : ''}`, async () => {
		const page = await open(`&dev_currency=${currency}${banned ? '&social=true' : ''}`);
		const balance = (await page.locator('.sBal strong').innerText()).trim();
		assert(expect.test(balance), `balance reads "${balance}"`);
		if (banned) assert(!(await text(page)).includes(banned), `"${banned}" on screen in ${currency}`);
		await page.close();
		return balance;
	});
}

await check('Sub-cent payouts display', async () => {
	const page = await open('&dev_levels=0.01,0.1,1&dev_default=0.01');
	const shown = await page.evaluate(async () => {
		const { formatMoney } = await import('/src/shell/format.ts');
		return [formatMoney(0.004), formatMoney(0.0125), formatMoney(0.001)];
	});
	assert(shown.every((s) => !/0\.00$/.test(s.replace(/[^\d.]/g, '')) || /0\.00\d/.test(s)), `shown as ${shown.join(' / ')}`);
	await page.close();
	return shown.join(' / ');
});

await check('A zero-win round sends no end-round request', async () => {
	const page = await open(`&book=${zeroBook}`);
	await page.locator('button.spin').click();
	await page.waitForTimeout(4000);
	await settle(page);
	assert(!(await log(page)).includes('/wallet/end-round'), 'end-round sent after a zero win');
	await page.close();
});

await check('A winning round sends end-round', async () => {
	const page = await open(`&book=${winBook}`);
	await page.locator('button.spin').click();
	await settle(page, 150000);
	await page.waitForTimeout(1500);
	assert((await log(page)).includes('/wallet/end-round'), 'no end-round after a win');
	await page.close();
});

await check('Insufficient balance sends no play request', async () => {
	const page = await open('&dev_balance=0.05');
	await page.locator('button.spin').click().catch(() => {});
	await page.keyboard.press('Space');
	await page.waitForTimeout(1500);
	assert(!(await log(page)).includes('/wallet/play'), 'play request sent without the balance');
	await page.close();
});

// ---- Front end ----------------------------------------------------------------------------
await check('Main game frame is not scrollable', async () => {
	const page = await open();
	await page.mouse.wheel(0, 800);
	await page.keyboard.press('PageDown');
	await page.waitForTimeout(300);
	const s = await page.evaluate(() => ({ y: scrollY, x: scrollX, h: document.documentElement.scrollHeight, ih: innerHeight }));
	assert(s.y === 0 && s.x === 0 && s.h <= s.ih + 1, `scrolled to ${s.x},${s.y} (page ${s.h} high in ${s.ih})`);
	await page.close();
});

await check('Double tap to zoom is disabled on mobile', async () => {
	const page = await open('', { width: 375, height: 667, enter: false });
	const meta = await page.evaluate(() => document.querySelector('meta[name=viewport]')?.content || '');
	const touch = await page.evaluate(() => getComputedStyle(document.body).touchAction + ' ' + getComputedStyle(document.documentElement).touchAction);
	assert(/user-scalable=no/.test(meta) && /maximum-scale=1/.test(meta), `viewport: ${meta}`);
	assert(/manipulation|none/.test(touch), `touch-action: ${touch}`);
	await page.close();
});

await check('High-cost modes need a confirmation before they start', async () => {
	const page = await open();
	await page.getByRole('button', { name: 'Bonus menu' }).click();
	await page.waitForTimeout(600);
	const dear = game.features.at(-1);
	await pickFeature(page, dear.name);
	await page.waitForTimeout(500);
	assert(!(await log(page)).includes('/wallet/play'), 'a buy started without confirming');
	assert(/confirm|activate|buy|get|play/i.test(await text(page)), 'no confirm step shown');
	await page.close();
});

await check('Autoplay needs a confirmation step before it starts', async () => {
	const page = await open();
	await page.locator('button.auto').click();
	await page.waitForTimeout(800);
	assert(!(await log(page)).includes('/wallet/play'), 'autoplay started on the first press');
	assert(await page.getByRole('button', { name: 'START' }).count(), 'no START step');
	await page.close();
});

await check('Sound can be turned off', async () => {
	const page = await open();
	await page.getByRole('button', { name: 'Menu', exact: true }).click();
	await page.waitForTimeout(400);
	assert(await page.locator('[aria-label="Volume"], [aria-label*="ound"], [aria-label*="ute"]').count(), 'no sound control in the menu');
	await page.close();
});

// ---- Game rules (INFO) -----------------------------------------------------------------------
await check('Rules: RTP, max win, symbol pays, combinations, modes with cost, free spins, disclaimer, controls', async () => {
	const page = await open();
	await page.getByRole('button', { name: 'Menu', exact: true }).click();
	await page.getByRole('button', { name: /Info/ }).click();
	await page.waitForTimeout(1200);
	const t = (await text(page)).toLowerCase();
	const need = {
		rtp: /rtp|return to player/,
		'max win': /max(imum)? win/,
		'symbol pays': /pays|paytable|x\d/,
		combinations: /ways|adjacent|left|in a row|reels next to/,
		'mode cost': /cost|price/,
		'free spins': /free spins/,
		retrigger: /retrigger|re-trigger|more free spins|extra (free )?spins|cannot be retriggered|no retrigger/,
		disclaimer: /malfunction voids all wins and plays/,
		controls: /space|spacebar|autoplay|turbo/,
	};
	const missing = Object.entries(need).filter(([, re]) => !re.test(t)).map(([k]) => k);
	assert(!missing.length, `missing: ${missing.join(', ')}`);
	await page.close();
});

// ---- Languages ---------------------------------------------------------------------------
for (const lang of ['en', 'zz', 'de']) {
	await check(`Language "${lang}" loads in English without errors`, async () => {
		const page = await open(`&lang=${lang}`);
		assert(!page.errors.length, page.errors[0]);
		assert(/balance|play amount|bet/i.test(await text(page)), 'English bar text missing');
		await page.close();
	});
}

// ---- Social (Stake.US) -------------------------------------------------------------------
await check('Social mode: no restricted words anywhere a player can read', async () => {
	const page = await open('&social=true&dev_currency=XSC&lang=de');
	const banned = ['at the cost of', 'be awarded', 'bet', 'bets', 'betting', 'bonus buy', 'bought', 'buy', 'cash', 'cost', 'costs', 'cost of', 'credit', 'currency', 'deposit', 'gamble', 'money', 'paid', 'pay', 'payer', 'pays', 'purchase', 'rebet', 'stake', 'total bet', 'wager', 'withdraw', 'win feature'];
	const grab = async () => (await text(page)) + ' ' + (await page.evaluate(() => [...document.querySelectorAll('[aria-label]')].map((e) => e.getAttribute('aria-label')).join(' ')));
	let all = await grab();
	await page.getByRole('button', { name: /Bonus menu/ }).click();
	await page.waitForTimeout(600);
	all += await grab();
	for (const feature of game.features) { // every card and its confirm sheet
		await pickFeature(page, feature.name);
		await page.waitForTimeout(300);
		all += await grab();
		await page.keyboard.press('Escape');
		await page.waitForTimeout(200);
	}
	await page.keyboard.press('Escape');
	await page.waitForTimeout(300);
	const close = page.getByRole('button', { name: /close/i });
	if (await close.count()) await close.first().click({ timeout: 2000 }).catch(() => {});
	await page.getByRole('button', { name: 'Menu', exact: true }).click();
	await page.getByRole('button', { name: /Info/ }).click();
	await page.waitForTimeout(1000);
	all += await grab();
	const hits = banned.filter((w) => new RegExp(`\\b${w.replace(/ /g, '\\s+')}\\b`, 'i').test(all));
	assert(!hits.length, `found: ${hits.join(', ')}`);
	assert(!all.includes('$'), '"$" on screen');
	await page.close();
});

// ---- Replay -----------------------------------------------------------------------------
const replayUrl = (extra = '') => `${BASE}?replay=true&rgs_url=local&game=g&version=1&mode=base&event=${winBook}&amount=2000000&currency=EUR&lang=en${extra}`;
await check('Replay: loads, shows bet and multiplier, plays, replays again, no wallet calls, no restricted words in social', async () => {
	for (const [w, h, extra] of [[1200, 675, ''], [400, 225, '&social=true']]) {
		const page = await browser.newPage({ viewport: { width: w, height: h } });
		await page.goto(replayUrl(extra));
		await page.waitForSelector('.intro', { timeout: 60000 });
		await page.waitForTimeout(2500);
		const start = await text(page);
		assert(/replay/i.test(start), `${w}x${h}: start screen does not say replay`);
		assert(/2[.,]00/.test(start), `${w}x${h}: bet not shown`);
		await page.locator('.intro').click();
		await page.waitForTimeout(1000);
		await settle(page, 150000);
		const label = await page.locator('button.spin').getAttribute('aria-label');
		assert(label === 'Replay', `${w}x${h}: no Replay button after the round (${label})`);
		const calls = await log(page);
		assert(!calls.some((c) => /wallet\/(play|end-round)/.test(c || '')), `${w}x${h}: wallet called`);
		if (extra.includes('social')) {
			const t = await text(page);
			assert(!/\b(bet|buy|pay|cash|money|stake|wager|cost|costs)\b/i.test(t), `${w}x${h}: restricted word in social replay`);
		}
		await page.close();
	}
	return 'desktop + Popout S social';
});

await browser.close();
const failed = results.filter((r) => !r.ok);
console.log(`\n${results.length - failed.length} of ${results.length} checks pass`);
process.exit(failed.length ? 1 : 0);
