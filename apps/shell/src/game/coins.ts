// Captain Squawk: what a gold coin reads. A coin's prize is x the bet; it shows money at the current bet,
// in the round's currency (SC/GC in social mode, never "$" there).
import { stateBet } from 'state-shared';
import { formatMoney } from '../shell/format';

export const coinLabel = (prize: number) => {
	if (import.meta.env.DEV && '__noMoney' in window) return ''; // filming intro clips
	const money = formatMoney(prize * (stateBet.wageredBetAmount || stateBet.betAmount));
	// whole amounts drop the cents so the number stays big on a small coin
	return money.replace(/[.,]00(?=\D*$)/, '');
};

export const COIN_TEXT = (size: number) => ({
	fontFamily: 'Titan One',
	fontSize: size * 0.2,
	fill: 0xfff6cf,
	stroke: { color: 0x5a2a00, width: Math.max(4, size * 0.045) },
	dropShadow: { color: 0x000000, alpha: 0.55, blur: 4, distance: 2, angle: Math.PI / 2 },
	align: 'center' as const,
});
