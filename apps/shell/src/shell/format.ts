import { stateBet } from 'state-shared';
import { BOOK_AMOUNT_MULTIPLIER } from 'constants-shared/bet';

// Stake's social currencies have no ISO code, so they are written as a prefix.
const SOCIAL_CURRENCIES: Record<string, string> = { XGC: 'GC', XSC: 'SC' };

// Sub-cent amounts keep their real digits (up to 4): a 0.004 win reads 0.004, never 0.00. A cent or
// more shows the usual two places (a counting-up win must not flicker through extra digits).
const digitsFor = (amount: number) => {
	if (Math.abs(amount) >= 0.01 || amount === 0) return 2;
	for (let digits = 2; digits < 4; digits += 1) {
		if (Math.abs(Math.round(amount * 10 ** digits) - amount * 10 ** digits) < 1e-6) return digits;
	}
	return 4;
};

export const formatMoney = (value: number) => {
	const amount = Number.isFinite(value) ? value : 0;
	const digits = digitsFor(amount);
	if (stateBet.currency in SOCIAL_CURRENCIES) {
		return `${SOCIAL_CURRENCIES[stateBet.currency]} ${amount.toFixed(digits)}`;
	}
	try {
		return new Intl.NumberFormat(undefined, {
			style: 'currency',
			currency: stateBet.currency,
			minimumFractionDigits: 2,
			maximumFractionDigits: digits,
		}).format(amount);
	} catch {
		return `${amount.toFixed(digits)} ${stateBet.currency}`;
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
] as [string, string][]).sort((a, b) => b[0].length - a[0].length);
const SOCIAL_RE = new RegExp(`\\b(${SOCIAL_WORDS.map(([from]) => from.replace(/[.*+?^${}()|[\]\\']/g, '\\$&')).join('|')})\\b`, 'gi');
const SOCIAL_MAP = new Map(SOCIAL_WORDS.map(([from, to]) => [from, to]));
export const socialize = (text: string) =>
	text.replace(SOCIAL_RE, (found) => {
		const to = SOCIAL_MAP.get(found.toLowerCase()) ?? found;
		if (found === found.toUpperCase() && found !== found.toLowerCase()) return to.toUpperCase();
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
