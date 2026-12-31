// God of Dice (game.diceRoll): the god's hand throws 1 to 4 dice over the board, their faces read side by side are the multiplier.
// The handler (bookEventHandlerMap.ts, diceRoll) asks for a show here; shell/DiceRoll.svelte plays it and says when it is over.
export type DiceShow = { key: number; dice: number[]; value: number; total: number; keep: boolean; from: number; to: number; /** how many rolls this round has already shown */ seen: number };

export const diceStage = $state<{ show: DiceShow | null }>({ show: null });
let done: (() => void) | undefined;
let key = 0;
let seen = 0;

export const playRoll = (roll: Omit<DiceShow, 'key' | 'seen'>) =>
	new Promise<void>((resolve) => {
		done = resolve;
		key += 1;
		diceStage.show = { ...roll, key, seen };
		seen += 1;
	});
export const rollOver = () => {
	diceStage.show = null;
	done?.();
	done = undefined;
};
/** a new round: the next roll gets the whole show again */
export const freshRolls = () => (seen = 0);
