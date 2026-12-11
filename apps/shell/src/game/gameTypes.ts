export type FeatureKind = 'activate' | 'buy';

export type FeatureDefinition = {
	/** Position in the six-slot ladder, 1 to 6. Picks the card art. */
	slot: 1 | 2 | 3 | 4 | 5 | 6;
	/** Bet mode name in the maths. */
	mode: string;
	/** activate = costs more per spin; buy = one priced round. */
	kind: FeatureKind;
	name: string;
	/** One plain line. Shown on the card and on the confirm card. */
	line: string;
	/** Volatility rating, 1 to 5. */
	rating: 1 | 2 | 3 | 4 | 5;
};

export type WinTier = 'nice' | 'amazing' | 'epic' | 'mega' | 'insane' | 'max';

export type GameDefinition = {
	id: string;
	title: string;
	version: string;
	questionnaire: {
		character: string;
		setting: string;
		mathsModel: string;
		twist: string;
		maxWin: number;
	};
	palette: { primary: string; secondary: string };
	character: { side: 'left' | 'right' };
	intro: { callouts: [{ title: string; line: string }, { title: string; line: string }] };
	features: FeatureDefinition[];
	bonus: { name: string; triggerSymbol: string; triggerCount: number };
	rules: string[];
	winTiers: Record<Exclude<WinTier, 'max'>, number>;
};
