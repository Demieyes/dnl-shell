import { createLayout } from 'utils-layout';

import { MAIN_SIZES_MAP } from './constants';

export const { stateLayout, stateLayoutDerived } = createLayout({
	backgroundRatio: { normal: 2560 / 1440, portrait: 1440 / 2560 },
	mainSizesMap: MAIN_SIZES_MAP,
});
