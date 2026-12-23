import { stateBet } from 'state-shared';
import { BOOK_AMOUNT_MULTIPLIER } from 'constants-shared/bet';

// Engine's currency table (approval guideline 219): most codes show as Intl writes them in English (USD $10.00,
// EUR €10.00, CAD CA$10.00, MXN MX$10.00, JPY ¥10 with no decimals); these are written as the code after the
// amount, with their own decimals: social coins (no ISO code), USDT and other codes Intl cannot name, and BTC
// with six places.
const SUFFIXED: Record<string, { label: string; decimals: number }> = {
	XSC: { label: 'SC', decimals: 2 },
	XEC: { label: 'SC', decimals: 2 },
	// Engine's table (docs/rgs, Social casino currencies): XRC and WRW are Sweeps Coins, shown as SC too
	XRC: { label: 'SC', decimals: 2 },
	WRW: { label: 'SC', decimals: 2 },
	XGC: { label: 'GC', decimals: 2 },
	USDT: { label: 'USDT', decimals: 2 },
	BTC: { label: 'BTC', decimals: 6 },
};

// the currency's own number of decimals (JPY 0, USD 2); 2 for a code Intl does not know
const decimalsOf = (currency: string) => {
	if (SUFFIXED[currency]) return SUFFIXED[currency].decimals;
	try {
		return new Intl.NumberFormat('en-US', { style: 'currency', currency }).resolvedOptions().maximumFractionDigits ?? 2;
	} catch {
		return 2;
	}
};

// Sub-cent amounts keep their real digits (up to two more than the currency's own): a 0.004 win reads 0.004,
// never 0.00. Anything at or above the currency's smallest unit shows its usual places (a counting-up win must
// not flicker through extra digits).
const digitsFor = (amount: number, base: number) => {
	if (amount === 0 || Math.abs(amount) >= 10 ** -base) return base;
	for (let digits = base; digits < base + 2; digits += 1) {
		if (Math.abs(Math.round(amount * 10 ** digits) - amount * 10 ** digits) < 1e-6) return digits;
	}
	return base + 2;
};

export const formatMoney = (value: number) => {
	const amount = Number.isFinite(value) ? value : 0;
	const currency = stateBet.currency;
	const base = decimalsOf(currency);
	const digits = digitsFor(amount, base);
	const plain = (label: string) =>
		`${amount.toLocaleString('en-US', { minimumFractionDigits: base, maximumFractionDigits: digits })} ${label}`;
	if (SUFFIXED[currency]) return plain(SUFFIXED[currency].label);
	try {
		return new Intl.NumberFormat('en-US', {
			style: 'currency',
			currency,
			minimumFractionDigits: base,
			maximumFractionDigits: digits,
		}).format(amount);
	} catch {
		return plain(currency);
	}
};

/** Book amounts are in hundredths of the bet: 140 is 1.4x the bet. */
export const bookAmountToMultiple = (bookAmount: number) => bookAmount / BOOK_AMOUNT_MULTIPLIER;
export const bookAmountToMoney = (bookAmount: number) =>
	bookAmountToMultiple(bookAmount) * stateBet.wageredBetAmount;

export const formatMultiple = (value: number) =>
	`${value.toLocaleString(undefined, { maximumFractionDigits: 2 })}x`;

// Engine's social-mode wording: in social casino mode these phrases are replaced wherever the game shows text
// (Engine's submission checklist, "Social mode wording"). Longest phrases first, whole words only, keeping the
// case of what is replaced (BUY -> PLAY, Buy -> Play, buy -> play).
const SOCIAL_WORDS: [string, string][] = ([
	['be awarded to player\'s accounts', 'appear in player\'s accounts'], ['place your bets', 'come and play'],
	['at the cost of', 'for'], ['win feature', 'play feature'], ['buy bonus', 'get bonus'], ['bonus buy', 'bonus'],
	['total bet', 'total play'], ['pays out', 'won'], ['paid out', 'win'], ['pay out', 'win'], ['cost of', 'can be played for'],
	['betting', 'playing'], ['bets', 'plays'], ['bet', 'play'], ['stake', 'play amount'], ['cash', 'coins'], ['payer', 'winner'],
	['pays', 'wins'], ['paid', 'won'], ['pay', 'win'], ['money', 'coins'], ['bought', 'instantly triggered'], ['buy', 'play'],
	['purchase', 'play'], ['rebet', 'respin'], ['credit', 'coins'], ['gamble', 'play'], ['wager', 'play'], ['deposit', 'get coins'],
	['withdraw', 'redeem'], ['currency', 'token'],
	// Engine's review of Dumpster Fire (Dec 2026) flagged "Cost" in the rules' mode table
	['costs', 'plays for'], ['cost', 'play amount'],
	// Engine's review of Goat of Valhalla (Dec 2026): the replay panel's wording for Stake.us
	['base bet', 'base play'], ['cost multiplier', 'feature multiplier'], ['total bet cost', 'total play worth'],
	['payout multiplier', 'final multiplier'],
] as [string, string][]).sort((a, b) => b[0].length - a[0].length);
const SOCIAL_RE = new RegExp(`\\b(${SOCIAL_WORDS.map(([from]) => from.replace(/[.*+?^${}()|[\]\\']/g, '\\$&')).join('|')})\\b`, 'gi');
const SOCIAL_MAP = new Map(SOCIAL_WORDS.map(([from, to]) => [from, to]));
export const socialize = (text: string) =>
	text.replace(SOCIAL_RE, (found) => {
		const to = SOCIAL_MAP.get(found.toLowerCase()) ?? found;
		if (found === found.toUpperCase() && found !== found.toLowerCase()) return to.toUpperCase();
		// Title Case in, Title Case out ("Base Bet" -> "Base Play", Engine's replay wording)
		if (found.includes(' ') && found.split(' ').every((word) => word[0] === word[0].toUpperCase())) return to.replace(/\b\w/g, (letter) => letter.toUpperCase());
		if (found[0] === found[0].toUpperCase()) return to[0].toUpperCase() + to.slice(1);
		return to;
	});

/** Svelte action: while `on`, every text inside the element is shown in social-mode wording (and stays so as it changes). */
export const socialText = (node: HTMLElement, on: boolean) => {
	let observer: MutationObserver | undefined;
	const fix = (root: Node) => {
		if (root.nodeType === Node.TEXT_NODE) {
			const next = socialize(root.nodeValue ?? '');
			if (next !== root.nodeValue) root.nodeValue = next;
			return;
		}
		const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
		for (let text = walker.nextNode(); text; text = walker.nextNode()) {
			const next = socialize(text.nodeValue ?? '');
			if (next !== text.nodeValue) text.nodeValue = next;
		}
		if (root instanceof Element || root instanceof DocumentFragment)
			for (const el of (root as Element).querySelectorAll?.('[aria-label]') ?? []) {
				const label = el.getAttribute('aria-label') ?? '';
				const next = socialize(label);
				if (next !== label) el.setAttribute('aria-label', next);
			}
	};
	const start = (enabled: boolean) => {
		observer?.disconnect();
		observer = undefined;
		if (!enabled) return;
		fix(node);
		observer = new MutationObserver((records) => {
			observer?.disconnect();
			for (const record of records) {
				if (record.type === 'characterData') fix(record.target);
				for (const added of record.addedNodes) fix(added);
			}
			observer?.observe(node, { subtree: true, childList: true, characterData: true });
		});
		observer.observe(node, { subtree: true, childList: true, characterData: true });
	};
	start(on);
	return { update: start, destroy: () => observer?.disconnect() };
};
