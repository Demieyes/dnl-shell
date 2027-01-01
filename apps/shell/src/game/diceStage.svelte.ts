// God of Dice (game.diceRoll): the god's hand rolls dice over the board and their faces added up are the multiplier: 2 to 6 at
// random after a main game win, and in one last roll all the dice he collected in a bonus (up to 10).
// The handler (bookEventHandlerMap.ts, diceRoll) asks for a show here; shell/DiceRoll.svelte plays it and says when it is over.
export type DiceShow = { key: number; dice: number[]; total: number; final: boolean; from: number; to: number };

export const diceStage = $state<{ show: DiceShow | null; /** the giant hand is on the screen: the character is not (Dylan, 1 Jan 2027) */ hand: boolean }>({ show: null, hand: false });
let done: (() => void) | undefined;
let key = 0;

export const playRoll = (roll: Omit<DiceShow, 'key'>) =>
	new Promise<void>((resolve) => {
		done = resolve;
		key += 1;
		diceStage.show = { ...roll, key };
	});
export const rollOver = () => {
	diceStage.show = null;
	diceStage.hand = false;
	done?.();
	done = undefined;
};
