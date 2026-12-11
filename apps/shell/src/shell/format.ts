import { stateBet } from 'state-shared';
import { BOOK_AMOUNT_MULTIPLIER } from 'constants-shared/bet';

// Stake's social currencies have no ISO code, so they are written as a prefix.
const SOCIAL_CURRENCIES: Record<string, string> = { XGC: 'GC', XSC: 'SC' };

export const formatMoney = (value: number) => {
	const amount = Number.isFinite(value) ? value : 0;
	if (stateBet.currency in SOCIAL_CURRENCIES) {
		return `${SOCIAL_CURRENCIES[stateBet.currency]} ${amount.toFixed(2)}`;
	}
	try {
		return new Intl.NumberFormat(undefined, {
			style: 'currency',
			currency: stateBet.currency,
			minimumFractionDigits: 2,
			maximumFractionDigits: 2,
		}).format(amount);
	} catch {
		return `${amount.toFixed(2)} ${stateBet.currency}`;
	}
};

/** Book amounts are in hundredths of the bet: 140 is 1.4x the bet. */
export const bookAmountToMultiple = (bookAmount: number) => bookAmount / BOOK_AMOUNT_MULTIPLIER;
export const bookAmountToMoney = (bookAmount: number) =>
	bookAmountToMultiple(bookAmount) * stateBet.wageredBetAmount;

export const formatMultiple = (value: number) =>
	`${value.toLocaleString(undefined, { maximumFractionDigits: 2 })}x`;
