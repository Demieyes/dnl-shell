// Local stand-in for Stake Engine's RGS, for the dev server only.
//
// Open the game with ?rgs_url=local and every RGS request is answered here from
// the small book sets in games/<id>/dev-books. Nothing in a production build
// reaches this file: it is loaded behind import.meta.env.DEV.
import mathIndex from '$gameMath';

const API = 1_000_000;
type Book = { id: number; payoutMultiplier: number; events: unknown[] };

const costs = Object.fromEntries(
	Object.entries((mathIndex as { betModes: Record<string, { cost: number }> }).betModes).map(
		([mode, value]) => [mode.toLowerCase(), value.cost],
	),
);

const books = new Map<string, Book[]>();
const loadBooks = async (mode: string) => {
	if (!books.has(mode)) {
		const response = await realFetch!(new URL(`__dev-books/${mode}.json`, document.baseURI));
		books.set(mode, response.ok ? await response.json() : []);
	}
	return books.get(mode)!;
};

let balance = 5000 * API;
let round: null | { payout: number } = null;
let betId = 0;
let realFetch: typeof fetch | undefined;

const respond = (body: unknown) =>
	new Response(JSON.stringify(body), { status: 200, headers: { 'content-type': 'application/json' } });

const handlers: Record<string, (body: Record<string, any>) => Promise<unknown>> = {
	'/wallet/authenticate': async () => ({
		balance: { amount: balance, currency: 'USD' },
		config: {
			minBet: 0.1 * API,
			maxBet: 100 * API,
			stepBet: 0.1 * API,
			defaultBetLevel: API,
			betLevels: [0.1, 0.2, 0.4, 0.6, 0.8, 1, 2, 4, 6, 8, 10, 20, 50, 100].map((value) => value * API),
			jurisdiction: {},
		},
		round: {},
	}),
	'/wallet/play': async (body) => {
		const mode = String(body.mode || 'base').toLowerCase();
		const pool = await loadBooks(mode);
		// ?book=<id> forces one book, for checking a particular round.
		const forced = new URLSearchParams(location.search).get('book');
		const book =
			pool.find((candidate) => String(candidate.id) === forced) ??
			pool[Math.floor(Math.random() * pool.length)];
		if (!book) return { error: { statusCode: 'ERR_VAL', message: `No dev books for mode "${mode}"` } };
		const cost = body.amount * (costs[mode] ?? 1);
		if (cost > balance) return { error: { statusCode: 'ERR_IPB', message: 'Insufficient balance' } };
		balance -= cost;
		const payout = (body.amount * book.payoutMultiplier) / 100;
		round = { payout };
		betId += 1;
		return {
			balance: { amount: balance, currency: 'USD' },
			round: {
				betID: betId,
				amount: body.amount,
				payout,
				payoutMultiplier: book.payoutMultiplier / 100,
				active: payout > 0,
				state: book.events,
				mode: body.mode,
				event: null,
			},
		};
	},
	'/wallet/end-round': async () => {
		if (round) balance += round.payout;
		round = null;
		return { balance: { amount: balance, currency: 'USD' } };
	},
	'/bet/event': async (body) => ({ event: body.event }),
};

export const installLocalRgs = () => {
	if (realFetch) return;
	const original = window.fetch.bind(window);
	realFetch = original;
	window.fetch = async (input, init) => {
		const url = new URL(typeof input === 'string' || input instanceof URL ? input : input.url, location.href);
		if (url.hostname !== 'local') return original(input, init);
		const handler = handlers[url.pathname];
		const body = init?.body ? JSON.parse(String(init.body)) : {};
		return respond(handler ? await handler(body) : { error: { message: `No handler for ${url.pathname}` } });
	};
};
